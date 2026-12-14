"""Regler som väljer ut entiteter och returnerar aktiva problem (§4.3).

Reglerna räknar aldrig upp enheter. Urvalet görs med domän, device_class,
rum och etiketter. Etiketten diagnostik_ignorera tar bort en entitet från
alla regler, kritisk höjer nivån och gör att problemet inte kan tystas
tills vidare.
"""

from __future__ import annotations

import fnmatch
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Callable, Iterator

from homeassistant.const import STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import HomeAssistant, State
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.helpers.entity import entity_sources
from homeassistant.util import dt as dt_util

from .const import (
    ETIKETT_NATVERKSNOD,
    ETIKETT_IGNORERA,
    ETIKETT_KRITISK,
    ETIKETT_MEDVETET_AV,
    ETIKETT_SASONG,
)
from .lifecycle import Problem

SAKNAS = (STATE_UNAVAILABLE, STATE_UNKNOWN)


@dataclass
class Kontext:
    """Det reglerna behöver veta om en entitet, hämtat en gång per körning."""

    hass: HomeAssistant
    ent_reg: er.EntityRegistry
    dev_reg: dr.DeviceRegistry
    lankar: dict[str, str]
    nu: datetime

    def post(self, entity_id: str) -> er.RegistryEntry | None:
        return self.ent_reg.async_get(entity_id)

    def etiketter(self, entity_id: str) -> set[str]:
        post = self.post(entity_id)
        return set(post.labels) if post else set()

    def rum(self, entity_id: str) -> str | None:
        post = self.post(entity_id)
        if post is None:
            return None
        if post.area_id:
            return post.area_id
        if post.device_id and (enhet := self.dev_reg.async_get(post.device_id)):
            return enhet.area_id
        return None

    def namn(self, state: State) -> str:
        return state.name or state.entity_id

    def lank(self, omrade: str) -> str | None:
        return self.lankar.get(omrade)

    def tid(self, when: datetime) -> str:
        lokal = dt_util.as_local(when)
        if lokal.date() == dt_util.as_local(self.nu).date():
            return lokal.strftime("%H:%M")
        return lokal.strftime("%Y-%m-%d %H:%M")


def _ignoreras(ctx: Kontext, entity_id: str) -> bool:
    if ETIKETT_IGNORERA in ctx.etiketter(entity_id):
        return True
    # Entiteter utan registerpost (äldre plattformar) kan inte få etiketter.
    # För dem gäller attributet diagnostik_ignorera: true i customize.yaml.
    state = ctx.hass.states.get(entity_id)
    return state is not None and state.attributes.get(ETIKETT_IGNORERA) is True


def _sasong_av(ctx: Kontext, entity_id: str, brytare: str | None) -> bool:
    """Säsongsutrustning bevakas bara när säsongsbrytaren är på."""
    if ETIKETT_SASONG not in ctx.etiketter(entity_id):
        return False
    if not brytare:
        return True
    return ctx.hass.states.get(brytare) is None or ctx.hass.states.is_state(brytare, "off")


def _ar_grupp(ctx: Kontext, state: State) -> bool:
    post = ctx.post(state.entity_id)
    if post is not None and post.platform == "group":
        return True
    return isinstance(state.attributes.get("entity_id"), (list, tuple))


def _omrade_for(ctx: Kontext, state: State, cfg: dict[str, Any]) -> str:
    """Område i första hand efter integration (frigate → kameror), annars efter domän."""
    post = ctx.post(state.entity_id)
    if post is not None and post.platform in cfg["integrationsomraden"]:
        return cfg["integrationsomraden"][post.platform]
    return cfg["domanomraden"].get(state.domain, "system")


# ---------------------------------------------------------------- reglerna
DOMANORDNING = ("light", "camera", "switch", "sensor", "binary_sensor")


def tillganglighet(ctx: Kontext, cfg: dict[str, Any]) -> Iterator[Problem]:
    """Ett problem per enhet (eller per entitet utan enhet), inte per entitet.

    En bil eller en givare som tappar kontakten gör alla sina entiteter
    unavailable. Att rapportera dem var för sig ger bara brus.
    """
    efter = cfg["efter_minuter"] * 60
    grupper: dict[str, list[State]] = {}
    for state in ctx.hass.states.async_all(cfg["domaner"]):
        if state.state != STATE_UNAVAILABLE:
            continue
        eid = state.entity_id
        if (ctx.nu - state.last_changed).total_seconds() < efter:
            continue
        post = ctx.post(eid)
        if post is None or post.entity_category is not None:
            continue
        if cfg["kraver_rum"] and not ctx.rum(eid):
            continue
        if _ignoreras(ctx, eid) or _ar_grupp(ctx, state) or _sasong_av(ctx, eid, cfg.get("sasong_brytare")):
            continue
        nyckel = f"enhet.{post.device_id}" if post.device_id else eid
        grupper.setdefault(nyckel, []).append(state)

    for nyckel, states in grupper.items():
        states.sort(key=lambda s: (DOMANORDNING.index(s.domain) if s.domain in DOMANORDNING else 99, s.entity_id))
        forsta = states[0]
        kritisk = any(ETIKETT_KRITISK in ctx.etiketter(s.entity_id) for s in states)
        omrade = _omrade_for(ctx, forsta, cfg)
        sedan = min(s.last_changed for s in states)
        if nyckel.startswith("enhet."):
            enhet = ctx.dev_reg.async_get(nyckel.removeprefix("enhet."))
            namn = (enhet.name_by_user or enhet.name) if enhet else ctx.namn(forsta)
            detalj = f"{len(states)} entiteter unavailable sedan {ctx.tid(sedan)}" if len(states) > 1 \
                else f"unavailable sedan {ctx.tid(sedan)}"
        else:
            namn = ctx.namn(forsta)
            detalj = f"unavailable sedan {ctx.tid(sedan)}"
        yield Problem(
            id=f"tillganglighet.{nyckel}",
            regel="tillganglighet",
            omrade=omrade,
            niva="fel" if kritisk else cfg["niva"],
            titel=f"{namn or forsta.entity_id} svarar inte",
            detalj=detalj,
            entity_id=forsta.entity_id,
            lank=ctx.lank(omrade),
            kritisk=kritisk,
            entiteter=[s.entity_id for s in states],
        )


def farskhet(ctx: Kontext, cfg: dict[str, Any]) -> Iterator[Problem]:
    maxalder = cfg["max_minuter"] * 60
    # Beräknade givare (template, statistics m.fl.) rapporterar bara när värdet
    # ändras; deras färskhet följer källgivarna, som övervakas direkt.
    kallor = entity_sources(ctx.hass)
    undantag = set(cfg["undanta_plattformar"])
    for state in ctx.hass.states.async_all("sensor"):
        if state.attributes.get("device_class") not in cfg["device_classes"]:
            continue
        if state.state in SAKNAS:
            continue  # hanteras av tillganglighet
        eid = state.entity_id
        if kallor.get(eid, {}).get("domain") in undantag:
            continue
        alder = (ctx.nu - state.last_reported).total_seconds()
        if alder < maxalder:
            continue
        if cfg["kraver_rum"] and not ctx.rum(eid):
            # Äldre plattformar (t.ex. Tellstick) kan inte få registerpost och
            # därmed inte rum. De tas med om de har device_class.
            if not (cfg["ta_med_oregistrerade"] and ctx.post(eid) is None):
                continue
        if _ignoreras(ctx, eid):
            continue
        kritisk = ETIKETT_KRITISK in ctx.etiketter(eid)
        yield Problem(
            id=f"farskhet.{eid}",
            regel="farskhet",
            omrade="givare",
            niva="fel" if kritisk else cfg["niva"],
            titel=f"{ctx.namn(state)} rapporterar inte",
            detalj=f"senaste värde {ctx.tid(state.last_reported)} ({int(alder // 60)} min sedan)",
            entity_id=eid,
            lank=ctx.lank("givare"),
            kritisk=kritisk,
        )


NATVERK_NERE = ("Offline", "off", "not_home", STATE_UNAVAILABLE, STATE_UNKNOWN)


def natverk(ctx: Kontext, cfg: dict[str, Any]) -> Iterator[Problem]:
    """Nätverksnoder: entiteter märkta natverksnod, plus noder från vissa integrationer.

    En natverksnod räknas som nere när den är Offline/off/not_home/unavailable.
    För integrationer (t.ex. esphome) räknas en enhet som nere när alla dess
    entiteter är unavailable.
    """
    efter = cfg["efter_minuter"] * 60
    for eid in sorted(e.entity_id for e in ctx.ent_reg.entities.values() if ETIKETT_NATVERKSNOD in e.labels):
        state = ctx.hass.states.get(eid)
        if state is None or state.state not in NATVERK_NERE:
            continue
        if (ctx.nu - state.last_changed).total_seconds() < efter:
            continue
        kritisk = ETIKETT_KRITISK in ctx.etiketter(eid)
        yield Problem(
            id=f"natverk.{eid}",
            regel="natverk",
            omrade="natverk",
            niva="fel" if kritisk else cfg["niva"],
            titel=f"{ctx.namn(state)} är nere",
            detalj=f"{state.state} sedan {ctx.tid(state.last_changed)}",
            entity_id=eid,
            lank=ctx.lank("natverk"),
            kritisk=kritisk,
        )

    enheter: dict[str, list[er.RegistryEntry]] = {}
    for post in ctx.ent_reg.entities.values():
        if post.platform in cfg["integrationer"] and post.device_id and not post.disabled_by:
            enheter.setdefault(post.device_id, []).append(post)
    for device_id, poster in enheter.items():
        states = [ctx.hass.states.get(p.entity_id) for p in poster]
        states = [s for s in states if s is not None]
        if not states or any(s.state != STATE_UNAVAILABLE for s in states):
            continue
        if all(_ignoreras(ctx, s.entity_id) for s in states):
            continue
        sedan = min(s.last_changed for s in states)
        if (ctx.nu - sedan).total_seconds() < efter:
            continue
        enhet = ctx.dev_reg.async_get(device_id)
        namn = (enhet.name_by_user or enhet.name) if enhet else device_id
        yield Problem(
            id=f"natverk.enhet.{device_id}",
            regel="natverk",
            omrade="natverk",
            niva=cfg["niva"],
            titel=f"{namn} är nere",
            detalj=f"{poster[0].platform}, unavailable sedan {ctx.tid(sedan)}",
            entity_id=states[0].entity_id,
            lank=ctx.lank("natverk"),
            entiteter=[s.entity_id for s in states],
        )


def batteri(ctx: Kontext, cfg: dict[str, Any]) -> Iterator[Problem]:
    for state in ctx.hass.states.async_all("sensor"):
        if state.attributes.get("device_class") != "battery":
            continue
        try:
            niva_pct = float(state.state)
        except ValueError:
            continue
        if niva_pct >= cfg["info_under"] or _ignoreras(ctx, state.entity_id):
            continue
        if cfg["kraver_rum"] and not ctx.rum(state.entity_id):
            continue
        yield Problem(
            id=f"batteri.{state.entity_id}",
            regel="batteri",
            omrade="system",
            niva="varning" if niva_pct < cfg["varning_under"] else "info",
            titel=f"{ctx.namn(state)} lågt batteri",
            detalj=f"{niva_pct:.0f} %",
            entity_id=state.entity_id,
            lank=ctx.lank("system"),
        )


def lackage(ctx: Kontext, cfg: dict[str, Any]) -> Iterator[Problem]:
    for state in ctx.hass.states.async_all("binary_sensor"):
        if state.attributes.get("device_class") != "moisture" or state.state != "on":
            continue
        if _ignoreras(ctx, state.entity_id):
            continue
        yield Problem(
            id=f"lackage.{state.entity_id}",
            regel="lackage",
            omrade="system",
            niva="fel",
            titel=f"Läckage: {ctx.namn(state)}",
            detalj=f"vatten sedan {ctx.tid(state.last_changed)}",
            entity_id=state.entity_id,
            lank=ctx.lank("system"),
            kritisk=True,
        )


def uppdatering(ctx: Kontext, cfg: dict[str, Any]) -> Iterator[Problem]:
    for state in ctx.hass.states.async_all("update"):
        if state.state != "on" or _ignoreras(ctx, state.entity_id):
            continue
        version = state.attributes.get("latest_version")
        yield Problem(
            id=f"uppdatering.{state.entity_id}",
            regel="uppdatering",
            omrade="system",
            niva=cfg["niva"],
            titel=f"Uppdatering: {ctx.namn(state)}",
            detalj=f"version {version}" if version else "",
            entity_id=state.entity_id,
            lank="/config/updates",
        )


def automation_av(ctx: Kontext, cfg: dict[str, Any]) -> Iterator[Problem]:
    for state in ctx.hass.states.async_all("automation"):
        if state.state != "off":
            continue
        etiketter = ctx.etiketter(state.entity_id)
        if ETIKETT_MEDVETET_AV in etiketter or ETIKETT_IGNORERA in etiketter:
            continue
        yield Problem(
            id=f"automation_av.{state.entity_id}",
            regel="automation_av",
            omrade="automationer",
            niva=cfg["niva"],
            titel=f"{ctx.namn(state)} är avstängd",
            detalj="märk med etiketten medvetet_av om det är avsiktligt",
            entity_id=state.entity_id,
            lank=ctx.lank("automationer"),
        )


def delsystem(ctx: Kontext, poster: list[dict[str, Any]]) -> Iterator[Problem]:
    """Läser befintliga diagnossensorer. Logiken för *varför* ligger kvar i YAML (B-08)."""
    for item in poster:
        monster = item["entity"]
        if any(t in monster for t in "*?["):
            doman = monster.split(".", 1)[0]
            states = [s for s in ctx.hass.states.async_all(doman) if fnmatch.fnmatch(s.entity_id, monster)]
        else:
            s = ctx.hass.states.get(monster)
            states = [s] if s else []
            if not states:
                yield Problem(
                    id=f"delsystem.{monster}",
                    regel="delsystem",
                    omrade=item["omrade"],
                    niva="varning",
                    titel=f"{item.get('namn') or monster}: diagnossensorn saknas",
                    entity_id=monster,
                    lank=item.get("lank") or ctx.lank(item["omrade"]),
                )
                continue
        for state in states:
            yield from _delsystem_ett(ctx, item, state)


def _delsystem_ett(ctx: Kontext, item: dict[str, Any], state: State) -> Iterator[Problem]:
    namn = item.get("namn") or ctx.namn(state)
    lank = item.get("lank") or ctx.lank(item["omrade"])
    if state.state in SAKNAS:
        yield Problem(
            id=f"delsystem.{state.entity_id}",
            regel="delsystem",
            omrade=item["omrade"],
            niva="varning",
            titel=f"{namn}: diagnossensorn rapporterar inte",
            detalj=state.state,
            entity_id=state.entity_id,
            lank=lank,
        )
        return
    attribut = item.get("attribut")
    varde = str(state.attributes.get(attribut, "")) if attribut else state.state
    niva = item["lagen"].get(varde)
    if niva is None:
        for prefix, prefixniva in item["borjar_med"].items():
            if varde.startswith(prefix):
                niva = prefixniva
                break
    if niva is None or niva == "ok":
        return
    detalj_attr = item.get("detalj")
    detalj = str(state.attributes.get(detalj_attr, "")) if detalj_attr else ""
    if detalj in ("", "Inga", "None"):
        detalj = varde if attribut else ""
    yield Problem(
        id=f"delsystem.{state.entity_id}",
        regel="delsystem",
        omrade=item["omrade"],
        niva=niva,
        titel=f"{namn}: {state.state}",
        detalj=detalj.replace("\n", " | "),
        entity_id=state.entity_id,
        lank=lank,
        kritisk=item.get("kritisk", False),
    )


REGLER: dict[str, Callable[[Kontext, Any], Iterator[Problem]]] = {
    "tillganglighet": tillganglighet,
    "farskhet": farskhet,
    "batteri": batteri,
    "lackage": lackage,
    "natverk": natverk,
    "uppdatering": uppdatering,
    "automation_av": automation_av,
    "delsystem": delsystem,
}
