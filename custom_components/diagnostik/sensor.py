"""Sensorer för problemregistret (§4.4)."""

from __future__ import annotations

import time
from datetime import datetime, timezone
from typing import Any

from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.typing import ConfigType, DiscoveryInfoType

from .const import DOMAIN, OMRADEN, SIGNAL_UPPDATERAD
from .lifecycle import NIVA_RANG

STORA_ATTRIBUT = frozenset(
    {"problem", "tystade", "foreslas_havas", "utvarderad", "regelfel", "nya", "kvitterade", "tystade_entiteter"}
)


def _iso(ts: float | None) -> str | None:
    if ts is None:
        return None
    return datetime.fromtimestamp(ts, tz=timezone.utc).isoformat()


def _rad(rad: dict[str, Any]) -> dict[str, Any]:
    """Gör en problemrad läsbar i gränssnittet."""
    ut = dict(rad)
    for key in ("sedan", "tystat_till"):
        if key in ut:
            ut[key] = _iso(ut[key])
    return ut


async def async_setup_platform(
    hass: HomeAssistant,
    config: ConfigType,
    async_add_entities: AddEntitiesCallback,
    discovery_info: DiscoveryInfoType | None = None,
) -> None:
    if discovery_info is None:
        return
    diag = hass.data[DOMAIN]
    async_add_entities([ProblemSensor(diag)] + [OmradeSensor(diag, o) for o in OMRADEN])


class _Bas(SensorEntity):
    _attr_should_poll = False
    _attr_has_entity_name = False

    def __init__(self, diag) -> None:
        self.diag = diag

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(async_dispatcher_connect(self.hass, SIGNAL_UPPDATERAD, self._uppdatera))
        self._uppdatera()

    @callback
    def _uppdatera(self) -> None:
        self._berakna(time.time())
        self.async_write_ha_state()

    def _berakna(self, nu: float) -> None:
        raise NotImplementedError


class ProblemSensor(_Bas):
    """Antal aktiva, icke-tystade problem. Hela listan i attributen."""

    _attr_name = "Diagnostik problem"
    _attr_unique_id = "diagnostik_problem"
    _attr_icon = "mdi:clipboard-alert-outline"
    _attr_native_unit_of_measurement = "problem"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _unrecorded_attributes = STORA_ATTRIBUT

    def __init__(self, diag) -> None:
        super().__init__(diag)
        self.entity_id = f"sensor.{DOMAIN}_problem"

    @property
    def available(self) -> bool:
        return self.diag.utvarderad is not None

    def _berakna(self, nu: float) -> None:
        lista = self.diag.liggare.problemlista(nu)
        tystade = self.diag.liggare.tystade(nu)
        self._attr_native_value = len(lista)
        self._attr_extra_state_attributes = {
            "antal_fel": sum(r["niva"] == "fel" for r in lista),
            "antal_varning": sum(r["niva"] == "varning" for r in lista),
            "antal_info": sum(r["niva"] == "info" for r in lista),
            "antal_nya": sum(r["lage"] == "nytt" for r in lista),
            "antal_tystade": len(tystade),
            "problem": [_rad(r) for r in lista],
            "tystade": [_rad(r) for r in tystade],
            "foreslas_havas": [r["id"] for r in tystade if r["foreslas_havas"]],
            "tystade_entiteter": self.diag.liggare.tystade_entiteter(nu),
            "utvarderad": _iso(self.diag.utvarderad),
            "regelfel": self.diag.regelfel or None,
        }


class OmradeSensor(_Bas):
    """Högsta nivån bland områdets aktiva, icke-tystade problem."""

    _attr_icon = "mdi:clipboard-list-outline"
    _unrecorded_attributes = STORA_ATTRIBUT

    def __init__(self, diag, omrade: str) -> None:
        super().__init__(diag)
        self.omrade = omrade
        self._attr_name = f"Diagnostik {omrade}"
        self._attr_unique_id = f"diagnostik_{omrade}"
        self.entity_id = f"sensor.{DOMAIN}_{omrade}"

    @property
    def available(self) -> bool:
        return self.diag.utvarderad is not None

    def _berakna(self, nu: float) -> None:
        lista = [r for r in self.diag.liggare.problemlista(nu) if r["omrade"] == self.omrade]
        hogsta = max((r["niva"] for r in lista), key=NIVA_RANG.__getitem__, default="ok")
        self._attr_native_value = hogsta
        self._attr_extra_state_attributes = {
            "antal": len(lista),
            "antal_nya": sum(r["lage"] == "nytt" for r in lista),
            "problem": [_rad(r) for r in lista],
        }
