"""Diagnostik: problemregister med kvittens och tystnad.

Konfigureras i YAML under nyckeln `diagnostik:` (packages/system/diagnostik_regler.yaml).
Se docs/system_diagnostik/PLAN_PROBLEMREGISTER.md.
"""

from __future__ import annotations

import logging
import time
from datetime import timedelta
from typing import Any

import voluptuous as vol

from homeassistant.const import EVENT_HOMEASSISTANT_STARTED, EVENT_STATE_CHANGED, Platform
from homeassistant.core import Event, HomeAssistant, ServiceCall, ServiceResponse, SupportsResponse, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import (
    config_validation as cv,
    device_registry as dr,
    discovery,
    entity_registry as er,
)
from homeassistant.helpers.debounce import Debouncer
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.storage import Store
from homeassistant.helpers.typing import ConfigType
from homeassistant.util import dt as dt_util

from .const import (
    ETIKETT_KRITISK,
    DEBOUNCE_SEKUNDER,
    DOMAIN,
    INTERVALL_SEKUNDER,
    OMRADEN,
    SIGNAL_UPPDATERAD,
    STORAGE_KEY,
    STORAGE_VERSION,
)
from .lifecycle import NIVAER, TYSTNADER, DiagnostikFel, Liggare
from .rules import REGLER, Kontext

_LOGGER = logging.getLogger(__name__)

# Plattformar vars givare räknas fram ur andra entiteter. Färskhetsregeln hoppar
# över dem: de rapporterar bara vid ändring, och källorna övervakas direkt.
STANDARD_BERAKNADE_PLATTFORMAR = (
    "template",
    "statistics",
    "min_max",
    "filter",
    "derivative",
    "integration",
    "utility_meter",
    "group",
    "threshold",
    "trend",
    "mold_indicator",
)

NIVA =vol.In(NIVAER)
NIVA_ELLER_OK = vol.In((*NIVAER, "ok"))
OMRADE = vol.In(OMRADEN)

DELSYSTEM_SCHEMA = vol.Schema(
    {
        vol.Required("entity"): cv.string,
        vol.Required("omrade"): OMRADE,
        vol.Optional("namn"): cv.string,
        vol.Optional("attribut"): cv.string,
        vol.Optional("lagen", default={}): {cv.string: NIVA_ELLER_OK},
        vol.Optional("borjar_med", default={}): {cv.string: NIVA_ELLER_OK},
        vol.Optional("detalj"): cv.string,
        vol.Optional("lank"): cv.string,
        vol.Optional("kritisk", default=False): cv.boolean,
    }
)

REGLER_SCHEMA = vol.Schema(
    {
        vol.Optional("tillganglighet", default={}): vol.Schema(
            {
                vol.Optional("aktiv", default=True): cv.boolean,
                vol.Optional("domaner", default=["light", "switch", "camera", "sensor", "binary_sensor"]): [cv.string],
                vol.Optional("kraver_rum", default=True): cv.boolean,
                vol.Optional("efter_minuter", default=10): vol.Coerce(int),
                vol.Optional("niva", default="info"): NIVA,
                vol.Optional("domanomraden", default={}): {cv.string: OMRADE},
                vol.Optional("integrationsomraden", default={}): {cv.string: OMRADE},
            }
        ),
        vol.Optional("farskhet", default={}): vol.Schema(
            {
                vol.Optional("aktiv", default=True): cv.boolean,
                # illuminance ingår inte: 0 lux står still hela natten.
                vol.Optional("device_classes", default=["temperature", "humidity"]): [cv.string],
                vol.Optional(
                    "undanta_plattformar", default=list(STANDARD_BERAKNADE_PLATTFORMAR)
                ): [cv.string],
                vol.Optional("max_minuter", default=60): vol.Coerce(int),
                vol.Optional("kraver_rum", default=True): cv.boolean,
                vol.Optional("ta_med_oregistrerade", default=True): cv.boolean,
                vol.Optional("niva", default="varning"): NIVA,
            }
        ),
        vol.Optional("natverk", default={}): vol.Schema(
            {
                vol.Optional("aktiv", default=True): cv.boolean,
                vol.Optional("efter_minuter", default=5): vol.Coerce(int),
                vol.Optional("niva", default="varning"): NIVA,
                vol.Optional("integrationer", default=["esphome"]): [cv.string],
            }
        ),
        vol.Optional("batteri", default={}): vol.Schema(
            {
                vol.Optional("aktiv", default=True): cv.boolean,
                vol.Optional("info_under", default=20): vol.Coerce(float),
                vol.Optional("varning_under", default=10): vol.Coerce(float),
                vol.Optional("kraver_rum", default=True): cv.boolean,
            }
        ),
        vol.Optional("lackage", default={}): vol.Schema({vol.Optional("aktiv", default=True): cv.boolean}),
        vol.Optional("uppdatering", default={}): vol.Schema(
            {vol.Optional("aktiv", default=True): cv.boolean, vol.Optional("niva", default="info"): NIVA}
        ),
        vol.Optional("automation_av", default={}): vol.Schema(
            {vol.Optional("aktiv", default=True): cv.boolean, vol.Optional("niva", default="info"): NIVA}
        ),
        vol.Optional("delsystem", default=[]): [DELSYSTEM_SCHEMA],
    }
)

CONFIG_SCHEMA = vol.Schema(
    {
        DOMAIN: vol.Schema(
            {
                vol.Optional("sasong_brytare"): cv.entity_id,
                vol.Optional("lankar", default={}): {OMRADE: cv.string},
                vol.Optional("regler", default={}): REGLER_SCHEMA,
            }
        )
    },
    extra=vol.ALLOW_EXTRA,
)

STANDARD_DOMANOMRADEN = {
    "light": "belysning",
    "camera": "kameror",
    "switch": "system",
    "sensor": "givare",
    "binary_sensor": "givare",
}

STANDARD_INTEGRATIONSOMRADEN = {
    "frigate": "kameror",
    "reolink": "kameror",
    "esphome": "natverk",
}

PROBLEM_ID = vol.All(cv.ensure_list, [cv.string])

EGNA_PREFIX = (f"sensor.{DOMAIN}_", f"binary_sensor.{DOMAIN}_")
DELSYSTEM_PREFIX = ("sensor.diagnostics_", "sensor.lights_debug_")


class Diagnostik:
    """Kör reglerna, håller liggaren och sparar den."""

    def __init__(self, hass: HomeAssistant, conf: dict[str, Any]) -> None:
        self.hass = hass
        self.conf = conf
        self.store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, STORAGE_KEY)
        self.liggare = Liggare()
        self.utvarderad: float | None = None
        self.regelfel: dict[str, str] = {}
        self._debouncer = Debouncer(
            hass, _LOGGER, cooldown=DEBOUNCE_SEKUNDER, immediate=False, function=self.async_utvardera
        )
        regler = conf["regler"]
        regler["tillganglighet"]["domanomraden"] = {
            **STANDARD_DOMANOMRADEN,
            **regler["tillganglighet"]["domanomraden"],
        }
        regler["tillganglighet"]["sasong_brytare"] = conf.get("sasong_brytare")
        regler["tillganglighet"]["integrationsomraden"] = {
            **STANDARD_INTEGRATIONSOMRADEN,
            **regler["tillganglighet"]["integrationsomraden"],
        }

    async def async_ladda(self) -> None:
        self.liggare = Liggare.fran_lagring(await self.store.async_load())

    def _spara(self) -> None:
        self.store.async_delay_save(self.liggare.till_lagring, 10)

    async def async_utvardera(self) -> None:
        ctx = Kontext(
            hass=self.hass,
            ent_reg=er.async_get(self.hass),
            dev_reg=dr.async_get(self.hass),
            lankar=self.conf["lankar"],
            nu=dt_util.utcnow(),
        )
        aktiva = []
        self.regelfel = {}
        for namn, regel in REGLER.items():
            cfg = self.conf["regler"][namn]
            if isinstance(cfg, dict) and not cfg.get("aktiv", True):
                continue
            try:
                aktiva.extend(regel(ctx, cfg))
            except Exception as err:  # en trasig regel får inte stoppa de andra
                _LOGGER.exception("Regeln %s misslyckades", namn)
                self.regelfel[namn] = str(err)
        nu = time.time()
        self.liggare.uppdatera(aktiva, nu)
        finns = set(self.hass.states.async_entity_ids()) | set(er.async_get(self.hass).entities)
        self.liggare.rensa_entiteter(finns)
        self.utvarderad = nu
        self._spara()
        async_dispatcher_send(self.hass, SIGNAL_UPPDATERAD)

    @callback
    def async_paborja_utvardering(self, _event: Event | None = None) -> None:
        self._debouncer.async_schedule_call()

    @callback
    def async_relevant(self, data: dict[str, Any]) -> bool:
        """Filtrera tillståndsändringar så att egna sensorer inte startar en loop."""
        eid: str = data["entity_id"]
        if eid.startswith(EGNA_PREFIX):
            return False
        old, new = data.get("old_state"), data.get("new_state")
        if old is None or new is None or old.state != new.state:
            return True
        # Attributändringar räknas bara för delsystemens sensorer.
        return eid.startswith(DELSYSTEM_PREFIX)

    # ------------------------------------------------------------- tjänster
    async def _efter_atgard(self) -> None:
        self._spara()
        async_dispatcher_send(self.hass, SIGNAL_UPPDATERAD)

    async def async_kvittera(self, call: ServiceCall) -> None:
        for pid in call.data["id"]:
            self._kor(self.liggare.kvittera, pid, time.time())
        await self._efter_atgard()

    async def async_kvittera_alla(self, call: ServiceCall) -> ServiceResponse:
        antal = self.liggare.kvittera_alla(time.time())
        await self._efter_atgard()
        return {"kvitterade": antal}

    async def async_tysta(self, call: ServiceCall) -> None:
        nu = time.time()
        tid, anledning = call.data["tid"], call.data.get("anledning", "")
        for pid in call.data.get("id", []):
            self._kor(self.liggare.tysta, pid, tid, anledning, nu)
        ent_reg = er.async_get(self.hass)
        for eid in call.data.get("entity_id", []):
            post = ent_reg.async_get(eid)
            kritisk = post is not None and ETIKETT_KRITISK in post.labels
            self._kor(self.liggare.tysta_entitet, eid, tid, anledning, nu, kritisk)
        await self._efter_atgard()

    async def async_hav(self, call: ServiceCall) -> None:
        for pid in call.data.get("id", []):
            if pid.startswith("entitet."):
                self._kor(self.liggare.hav_entitet, pid.removeprefix("entitet."))
            else:
                self._kor(self.liggare.hav, pid)
        for eid in call.data.get("entity_id", []):
            self._kor(self.liggare.hav_entitet, eid)
        await self._efter_atgard()

    @staticmethod
    def _kor(func, *args) -> None:
        try:
            func(*args)
        except DiagnostikFel as err:
            raise ServiceValidationError(str(err)) from err


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    conf = config.get(DOMAIN)
    if conf is None:
        return True

    diag = Diagnostik(hass, conf)
    await diag.async_ladda()
    hass.data[DOMAIN] = diag

    hass.services.async_register(DOMAIN, "kvittera", diag.async_kvittera, vol.Schema({vol.Required("id"): PROBLEM_ID}))
    hass.services.async_register(
        DOMAIN, "kvittera_alla", diag.async_kvittera_alla, vol.Schema({}), supports_response=SupportsResponse.OPTIONAL
    )
    hass.services.async_register(
        DOMAIN,
        "tysta",
        diag.async_tysta,
        vol.All(
            vol.Schema(
                {
                    vol.Optional("id"): PROBLEM_ID,
                    vol.Optional("entity_id"): cv.entity_ids,
                    vol.Required("tid"): vol.In(list(TYSTNADER)),
                    vol.Optional("anledning", default=""): cv.string,
                }
            ),
            cv.has_at_least_one_key("id", "entity_id"),
        ),
    )
    hass.services.async_register(
        DOMAIN,
        "hav",
        diag.async_hav,
        vol.All(
            vol.Schema({vol.Optional("id"): PROBLEM_ID, vol.Optional("entity_id"): cv.entity_ids}),
            cv.has_at_least_one_key("id", "entity_id"),
        ),
    )
    async def _utvardera(_call: ServiceCall) -> None:
        await diag.async_utvardera()

    hass.services.async_register(DOMAIN, "utvardera", _utvardera, vol.Schema({}))

    for platform in (Platform.SENSOR, Platform.BINARY_SENSOR):
        hass.async_create_task(discovery.async_load_platform(hass, platform, DOMAIN, {}, config))

    @callback
    def _intervall(_now) -> None:
        diag.async_paborja_utvardering()

    async def _start(_event: Event | None = None) -> None:
        await diag.async_utvardera()
        hass.bus.async_listen(
            EVENT_STATE_CHANGED, diag.async_paborja_utvardering, event_filter=diag.async_relevant
        )
        async_track_time_interval(hass, _intervall, timedelta(seconds=INTERVALL_SEKUNDER))

    if hass.is_running:
        hass.async_create_task(_start())
    else:
        hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STARTED, _start)
    return True
