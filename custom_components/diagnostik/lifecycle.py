"""Livscykel och liggare för diagnostikens problem.

Ren Python utan beroenden till Home Assistant, så att den kan enhetstestas
fristående (tests/diagnostik/test_lifecycle.py).

Lägen (PLAN_PROBLEMREGISTER §4.2):
  nytt       aktivt problem som inte är kvitterat eller tystat
  kvitterat  sett av användaren. Blir nytt igen när påminnelsetiden löpt ut.
  tystat     dolt till en tidpunkt eller tills vidare
  åtgärdat   villkoret är borta. Posten rensas när den inte längre behövs.

Ett problem som försvinner och återkommer inom FLAP_WINDOW räknas som samma
förekomst, och en kvittens gäller då fortfarande.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Iterable

NIVAER = ("info", "varning", "fel")
NIVA_RANG = {"ok": 0, "info": 1, "varning": 2, "fel": 3}

LAGE_NYTT = "nytt"
LAGE_KVITTERAT = "kvitterat"
LAGE_TYSTAT = "tystat"

MINUT = 60.0
TIMME = 60 * MINUT
DYGN = 24 * TIMME

FLAP_WINDOW = 30 * MINUT
PAMINNELSE = {"fel": 24 * TIMME, "varning": 7 * DYGN, "info": None}
FORESLA_HAV_EFTER = 3 * DYGN
TYSTNADER = {"1d": DYGN, "7d": 7 * DYGN, "30d": 30 * DYGN, "tills_vidare": None}


class DiagnostikFel(ValueError):
    """Ogiltig åtgärd, t.ex. tystnad tills vidare av ett kritiskt problem."""


@dataclass
class Problem:
    """Ett aktivt problem som en regel har hittat (§4.1)."""

    id: str
    regel: str
    omrade: str
    niva: str
    titel: str
    detalj: str = ""
    entity_id: str | None = None
    lank: str | None = None
    kritisk: bool = False
    entiteter: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.niva not in NIVAER:
            raise ValueError(f"okänd nivå {self.niva!r}")
        if not self.entiteter and self.entity_id:
            self.entiteter = [self.entity_id]


@dataclass
class Post:
    """Liggarens minne om ett problem. Sparas till disk."""

    id: str
    sedan: float
    aktivt: bool = True
    atgardat: float | None = None
    kvitterat: float | None = None
    tystat: bool = False
    tystat_till: float | None = None
    anledning: str = ""
    tystat_nar: float | None = None
    senast: dict[str, Any] = field(default_factory=dict)

    def ar_tystat(self, nu: float) -> bool:
        return self.tystat and (self.tystat_till is None or self.tystat_till > nu)


class Liggare:
    """Håller lägen för alla problem och tillämpar livscykeln."""

    def __init__(self, poster: Iterable[Post] = (), entitetstystnader: dict | None = None) -> None:
        self.poster: dict[str, Post] = {p.id: p for p in poster}
        self.aktiva: dict[str, Problem] = {}
        # Tystnad per entitet: gäller alla problem (nu och framöver) som bara
        # rör tystade entiteter. Används för Mute Center och för enheter.
        # {entity_id: {"till": float|None, "anledning": str, "nar": float, "ok_sedan": float|None}}
        self.entitetstystnader: dict[str, dict[str, Any]] = dict(entitetstystnader or {})

    def entitet_tystad(self, entity_id: str, nu: float) -> bool:
        t = self.entitetstystnader.get(entity_id)
        return t is not None and (t["till"] is None or t["till"] > nu)

    def _entiteter_tystade(self, entiteter: list[str], nu: float) -> bool:
        return bool(entiteter) and all(self.entitet_tystad(e, nu) for e in entiteter)

    # ------------------------------------------------------------ uppdatering
    def uppdatera(self, aktiva: Iterable[Problem], nu: float) -> None:
        """Ta in reglernas resultat och flytta problemen mellan lägena."""
        self.aktiva = {p.id: p for p in aktiva}

        for pid, problem in self.aktiva.items():
            post = self.poster.get(pid)
            if post is None:
                post = self.poster[pid] = Post(id=pid, sedan=nu)
            elif not post.aktivt:
                if post.atgardat is not None and nu - post.atgardat > FLAP_WINDOW:
                    # Ny förekomst: kvittensen gällde den förra.
                    post.sedan = nu
                    post.kvitterat = None
                post.aktivt = True
                post.atgardat = None
            post.senast = asdict(problem)

        for pid, post in list(self.poster.items()):
            if pid in self.aktiva:
                continue
            if post.aktivt:
                post.aktivt = False
                post.atgardat = nu
            if post.tystat and post.tystat_till is not None and post.tystat_till <= nu:
                post.tystat = False
                post.tystat_till = None
            borta_lange = post.atgardat is not None and nu - post.atgardat > FLAP_WINDOW
            if borta_lange and not post.tystat:
                del self.poster[pid]

        berorda = {e for p in self.aktiva.values() for e in p.entiteter}
        for eid, t in list(self.entitetstystnader.items()):
            if t["till"] is not None and t["till"] <= nu:
                del self.entitetstystnader[eid]
            elif eid in berorda:
                t["ok_sedan"] = None
            elif t.get("ok_sedan") is None:
                t["ok_sedan"] = nu

    def rensa_entiteter(self, finns: set[str]) -> list[str]:
        """Ta bort poster vars entitet inte längre finns i HA."""
        borttagna = []
        for pid, post in list(self.poster.items()):
            eid = post.senast.get("entity_id")
            if eid and eid not in finns and pid not in self.aktiva:
                del self.poster[pid]
                borttagna.append(pid)
        for eid in list(self.entitetstystnader):
            if eid not in finns:
                del self.entitetstystnader[eid]
                borttagna.append(f"entitet.{eid}")
        return borttagna

    # ----------------------------------------------------------------- lägen
    def lage(self, pid: str, nu: float) -> str:
        post = self.poster[pid]
        if post.ar_tystat(nu):
            return LAGE_TYSTAT
        entiteter = self.aktiva[pid].entiteter if pid in self.aktiva else post.senast.get("entiteter", [])
        if self._entiteter_tystade(entiteter, nu):
            return LAGE_TYSTAT
        if post.kvitterat is not None:
            niva = self.aktiva[pid].niva if pid in self.aktiva else post.senast.get("niva", "info")
            paminn = PAMINNELSE[niva]
            if paminn is None or nu - post.kvitterat < paminn:
                return LAGE_KVITTERAT
        return LAGE_NYTT

    # -------------------------------------------------------------- åtgärder
    def kvittera(self, pid: str, nu: float) -> None:
        if pid not in self.aktiva:
            raise DiagnostikFel(f"inget aktivt problem med id {pid}")
        self.poster[pid].kvitterat = nu

    def kvittera_alla(self, nu: float) -> int:
        antal = 0
        for pid in self.aktiva:
            if self.lage(pid, nu) == LAGE_NYTT:
                self.poster[pid].kvitterat = nu
                antal += 1
        return antal

    def tysta(self, pid: str, tid: str, anledning: str, nu: float) -> None:
        if tid not in TYSTNADER:
            raise DiagnostikFel(f"okänd tid {tid!r}, välj {', '.join(TYSTNADER)}")
        post = self.poster.get(pid)
        if post is None:
            raise DiagnostikFel(f"inget känt problem med id {pid}")
        kritisk = (self.aktiva.get(pid) and self.aktiva[pid].kritisk) or post.senast.get("kritisk")
        if kritisk and TYSTNADER[tid] is None:
            raise DiagnostikFel("kritiska problem kan bara tystas med tidsgräns (1d/7d/30d)")
        langd = TYSTNADER[tid]
        post.tystat = True
        post.tystat_till = None if langd is None else nu + langd
        post.anledning = anledning or ""
        post.tystat_nar = nu

    def tysta_entitet(self, entity_id: str, tid: str, anledning: str, nu: float, kritisk: bool = False) -> None:
        if tid not in TYSTNADER:
            raise DiagnostikFel(f"okänd tid {tid!r}, välj {', '.join(TYSTNADER)}")
        if kritisk and TYSTNADER[tid] is None:
            raise DiagnostikFel("kritiska entiteter kan bara tystas med tidsgräns (1d/7d/30d)")
        langd = TYSTNADER[tid]
        berord = any(entity_id in p.entiteter for p in self.aktiva.values())
        self.entitetstystnader[entity_id] = {
            "till": None if langd is None else nu + langd,
            "anledning": anledning or "",
            "nar": nu,
            "ok_sedan": None if berord else nu,
        }

    def hav_entitet(self, entity_id: str) -> None:
        if self.entitetstystnader.pop(entity_id, None) is None:
            raise DiagnostikFel(f"{entity_id} är inte tystad")

    def hav(self, pid: str) -> None:
        post = self.poster.get(pid)
        if post is None or not post.tystat:
            raise DiagnostikFel(f"{pid} är inte tystat")
        post.tystat = False
        post.tystat_till = None
        post.anledning = ""
        post.tystat_nar = None
        if not post.aktivt:
            del self.poster[pid]

    # ---------------------------------------------------------- sammanställ
    def problemlista(self, nu: float) -> list[dict[str, Any]]:
        """Aktiva problem som inte är tystade, värst först."""
        rader = []
        for pid, problem in self.aktiva.items():
            lage = self.lage(pid, nu)
            if lage == LAGE_TYSTAT:
                continue
            rad = asdict(problem)
            rad["lage"] = lage
            rad["sedan"] = self.poster[pid].sedan
            rader.append(rad)
        rader.sort(key=lambda r: (-NIVA_RANG[r["niva"]], r["lage"] != LAGE_NYTT, r["omrade"], r["titel"]))
        return rader

    def tystade(self, nu: float) -> list[dict[str, Any]]:
        rader = []
        for pid, post in self.poster.items():
            if not post.ar_tystat(nu):
                continue
            info = dict(post.senast)
            info.update(
                id=pid,
                aktivt=post.aktivt,
                tystat_till=post.tystat_till,
                anledning=post.anledning,
                foreslas_havas=(not post.aktivt and post.atgardat is not None
                                and nu - post.atgardat >= FORESLA_HAV_EFTER),
            )
            rader.append(info)
        for eid, t in self.entitetstystnader.items():
            if t["till"] is not None and t["till"] <= nu:
                continue
            rader.append(
                {
                    "id": f"entitet.{eid}",
                    "typ": "entitet",
                    "entity_id": eid,
                    "titel": eid,
                    "omrade": "",
                    "aktivt": t.get("ok_sedan") is None,
                    "tystat_till": t["till"],
                    "anledning": t["anledning"],
                    "foreslas_havas": t.get("ok_sedan") is not None and nu - t["ok_sedan"] >= FORESLA_HAV_EFTER,
                }
            )
        rader.sort(key=lambda r: (r.get("omrade", ""), r.get("titel", "")))
        return rader

    def tystade_entiteter(self, nu: float) -> list[str]:
        return sorted(e for e in self.entitetstystnader if self.entitet_tystad(e, nu))

    # ------------------------------------------------------------ lagring
    def till_lagring(self) -> dict[str, Any]:
        return {
            "poster": [asdict(p) for p in self.poster.values()],
            "entitetstystnader": self.entitetstystnader,
        }

    @classmethod
    def fran_lagring(cls, data: dict[str, Any] | None) -> "Liggare":
        poster = []
        for rad in (data or {}).get("poster", []):
            try:
                poster.append(Post(**rad))
            except TypeError:
                continue
        liggare = cls(poster, (data or {}).get("entitetstystnader"))
        # Efter omstart vet vi inte vad som är aktivt förrän reglerna körts.
        # Behandla allt som aktivt tills första utvärderingen, så att
        # kvittenser inte nollställs av omstarten.
        return liggare
