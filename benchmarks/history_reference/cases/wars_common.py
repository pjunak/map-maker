# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false
# pyright: reportUnknownArgumentType=false
"""What the cases of LW-B5's stages (wars, raids, plunder) build from a prototype dump.

The draws repeat the prototype's numbers under the product's salts (``SALTS``; the
prototype's number 33 serves two rules). Identities of kingdoms, towns, strongholds and
of the events of rules not yet ported (wars of faith and of unification, risings, the
ends of kingdoms) are made up from places: they only name participants and causes of
rows, which the comparison does not read.

Wars of faith and of unification and the risings of clients and provinces are other
packages' (LW-B6, LW-B7). Their wars stand in from the dump: the courts subjected by arms
(``house-seat``), the kingdoms taken in a war of unification (``ln.events`` whose ``how``
is ``union``), the clients that rose (the ``relations`` boundary's ``revolts``) and the
provinces that rose (``unions.risings`` of ``kingdoms``). They reach the wars' ``flags``
(capitals sacked), ``chance`` and the lists of wars and marches.
"""

from collections.abc import Mapping
from typing import Any

import numpy as np
from numpy.typing import NDArray

from benchmarks.history_reference.cases import towns_common as common
from benchmarks.history_reference.dumps import Boundary
from map_maker.history.domain.chance import Salt
from map_maker.history.domain.ids import Identity, cell_of
from map_maker.history.domain.record import EventKind
from map_maker.history.domain.settings import Kind, Settings, SettingValue, setting
from map_maker.history.pipeline import marches, plunder, raids, towns
from map_maker.history.pipeline import town_records as rows
from map_maker.history.pipeline.courts import WarKind
from map_maker.history.pipeline.lineage import Change, ChangeKind
from map_maker.history.pipeline.spans import Spot
from map_maker.history.pipeline.strongholds import Strongholds, stronghold_identity

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]

SALTS = {
    **common.SALTS, marches.SACK.name: 35, raids.COUNT.name: 33, raids.TAKES.name: 34,
    raids.GOES.name: 33, raids.HOLDS.name: 31, raids.PRIZE.name: 32, plunder.DRAW.name: 21,
    plunder.UNREST.name: 36,
}

# The prototype's settings the three stages read, under the product's names.
NAMES = (
    "WAR_MARCH", "WAR_LAND", "WAR_SIZE", "WAR_CAPITAL", "WAR_SCAR_LO", "WAR_SCAR_HI",
    "YIELD", "YIELD_FREE", "YIELD_FAITH", "HOLY_LAND", "PART_FORCE", "UNREST", "UNREST_LORD",
    "UNREST_KM", "REVOLT_LAND", "REVOLT_CAPITAL", "FAITH", "HOLD_SITE", "HOLD_OPEN",
    "SIDE_KM", "SITE_TOWN_KM", "SITE_BARRIER", "FORT_ABANDON", "FORT_NONE", "RAID_NEUTRAL",
    "RAID_MATCH", "RAID_PEOPLE", "RAID_RIVAL", "RAID_HOST", "RAID_WAY_KM", "RAID_MOST",
    "RAID_SHARE", "RAID_DEEP", "PRIZE_CAPITAL", "FORT_ALL", "FORT_WAY_KM", "PASS_H",
    "SITE_FIRST", "MARCH_REACH", "CAPITAL_HOLD", "PRIZE_SIZE", "PRIZE_LUCK", "WAR_PRIZES",
    "WAR_SIDE",
)


class Draws:
    """The prototype's draws (``hash01``, ``normal01`` and its Gumbel lot)."""

    def uniform(self, keys: I64, year: int, salt: Salt) -> F64:
        return common.hash01(keys, year, SALTS[salt.name])

    def normal(self, keys: I64, year: int, salt: Salt) -> F64:
        s = SALTS[salt.name]
        u = np.maximum(common.hash01(keys, year, s), 1e-12)
        return np.sqrt(-2 * np.log(u)) * np.cos(2 * np.pi * common.hash01(keys, year, s + 1))

    def gumbel(self, keys: I64, year: int, salt: Salt) -> F64:
        u = np.clip(common.hash01(keys, year, SALTS[salt.name]), 1e-12, 1 - 1e-12)
        return -np.log(-np.log(u))


def _value(name: str, text: str) -> SettingValue:
    match setting(name).kind:
        case Kind.FLAG:
            return bool(int(float(text)))
        case Kind.COUNT:
            return int(float(text))
        case Kind.BAND:
            low, high = (float(v) for v in text.split(","))
            return (low, high)
        case Kind.CHOICE:
            return text
        case _:
            return float(text)


def settings_of(given: Mapping[str, str], people: Boundary) -> Settings:
    """The product's settings with the prototype's values for the three stages; the
    faith document's defaults win over the environment, as in the prototype."""
    values = {name: _value(name, given[name]) for name in NAMES if name in given}
    doc: dict[str, Any] = people.lists().get("faith.doc") or {}
    defaults: dict[str, Any] = doc.get("defaults", {})
    if "holy_sack" in defaults:
        values["FAITH_HOLY_SACK"] = float(defaults["holy_sack"])
    return Settings().with_values(values)


def _event_id(kind: EventKind, year: int, node: int, lon: F64, lat: F64, first: Identity
              ) -> Identity:
    return rows.event_identity(kind, year, cell_of(float(lon[node]), float(lat[node])), first)


def changes(kingdoms: Boundary) -> list[Change]:
    """The lineage's changes as the prototype listed them (``ln.events``)."""
    out: list[Change] = []
    for e in kingdoms.lists().get("ln.events") or []:
        kind = e["kind"]
        if kind == "taken":
            out.append(Change(ChangeKind.TAKEN, old=int(e["who"]), by=int(e["by"]),
                              union=bool(e.get("union", False))))
        elif kind == "partitioned":
            among = tuple((int(j), float(s)) for j, s in e["among"])
            out.append(Change(ChangeKind.PARTITIONED, old=int(e["who"]), among=among))
        elif kind == "land":
            out.append(Change(ChangeKind.LAND, old=int(e["of"]), by=int(e["to"])))
        elif kind == "fell into chaos":
            out.append(Change(ChangeKind.FELL_INTO_CHAOS, old=int(e["who"])))
        elif kind == "merged":
            out.append(Change(ChangeKind.MERGED, old=int(e["who"]), new=int(e["into"])))
    return out


def before(people: Boundary) -> marches.Before:
    return marches.Before(
        people["prev_step.own"].astype(np.int64), people["prev_step.hearts"].astype(np.int64),
        people["prev_step.power"], people["prev_step.crown"].astype(np.int64),
        people["prev_step.lord"].astype(np.int64), people["prev_step.code"].astype(np.int8),
        people["cap_node"].astype(np.int64), people["creed_prev"].astype(np.int64),
    )


def town_ids(reads: Mapping[str, Boundary]) -> tuple[Identity, ...]:
    sites = reads["towns-sites"]
    ground = common.node_ground(reads["start"])
    return towns.town_ids(ground, sites["seats"].astype(np.int64),
                          sites["founded"].astype(np.int32))


def size_before(people: Boundary, nodes: I64) -> F64:
    """Each town's people last century (0 for a town new this century)."""
    slot = np.full(int(max(nodes.max(initial=0), people["prev.seats"].max(initial=0))) + 1, -1)
    slot[people["prev.seats"].astype(np.int64)] = np.arange(len(people["prev.seats"]))
    j = slot[nodes]
    return np.where(j >= 0, people["prev.actual"][np.maximum(j, 0)], 0.0)


def strongholds(people: Boundary) -> Strongholds:
    """The strongholds as the century received them."""
    return Strongholds(
        people["castles.node"].astype(np.int64), people["castles.kind"].astype(np.int8),
        people["castles.hours"].astype(np.float64), people["castles.built"].astype(np.int32),
        people["castles.used"].astype(np.int32),
    )


def spots(standing: Strongholds, lon: F64, lat: F64) -> tuple[Spot, ...]:
    return tuple(
        Spot(stronghold_identity(float(lon[n]), float(lat[n]), int(b)), int(n))
        for n, b in zip(standing.node.tolist(), standing.built.tolist(), strict=True)
    )


def others(reads: Mapping[str, Boundary], year: int, lon: F64, lat: F64,
           ids_before: tuple[Identity, ...], ids: tuple[Identity, ...]) -> marches.Others:
    """The wars of LW-B6 and LW-B7 and the ends of kingdoms (LW-B2) as the dump has them."""
    people, kingdoms = reads["people"], reads["kingdoms"]
    hearts_before = people["prev_step.hearts"].astype(np.int64)
    hearts = kingdoms["k.seats"].astype(np.int64)
    unified: dict[int, Identity] = {}
    ended: dict[int, Identity] = {}
    for e in kingdoms.lists().get("ln.events") or []:
        if e["kind"] == "taken" and e.get("how") == "union":
            who = int(e["who"])
            unified[who] = _event_id(EventKind.UNION, year, int(hearts_before[who]), lon, lat,
                                     ids_before[who])
        elif e["kind"] in ("fell into chaos", "partitioned"):
            who = int(e["who"])
            kind = EventKind.FELL_INTO_CHAOS if e["kind"] == "fell into chaos" else (
                EventKind.PARTITIONED)
            ended[who] = _event_id(kind, year, int(hearts_before[who]), lon, lat, ids_before[who])
    subjected = tuple(
        marches.Subjected(int(x), int(y), WarKind(int(kind)), _event_id(
            EventKind.WAR_OF_FAITH if kind == 3 else EventKind.UNION, year, int(hearts[y]),
            lon, lat, ids[x]))
        for x, y, kind in reads["house-seat"]["subjected"].tolist()
    )
    rose: list[dict[str, Any]] = list(reads["relations"].lists().get("revolts") or [])
    clients = tuple(
        marches.ClientRising(int(v["top_was"]), int(v["x"]), bool(v["won"]), _event_id(
            EventKind.CLIENT_ROSE, year, int(hearts_before[int(v["x"])]), lon, lat,
            ids_before[int(v["x"])]))
        for v in rose
    )
    risings: list[dict[str, Any]] = list(kingdoms.lists().get("unions.risings") or [])
    provinces = tuple(
        marches.ProvinceRising(int(r["m"]), int(r["seat"]), kingdoms[f"unions.risings_land.{i}"],
                               bool(r["won"]), _event_id(EventKind.PROVINCE_ROSE, year,
                                                         int(r["seat"]), lon, lat, ids[0]))
        for i, r in enumerate(risings)
    )
    return marches.Others(unified, subjected, clients, provinces, ended)


def ordered(found: list[str], what: str) -> None:
    """Refuse a list that differs from the prototype's, naming the first differences."""
    if found:
        shown = "; ".join(found[:5])
        raise AssertionError(f"{what} differ from the prototype's ({len(found)}): {shown}")


def same_list(mine: list[Any], theirs: list[Any], what: str) -> None:
    found = [f"{i}: {a!r} != {b!r}" for i, (a, b) in enumerate(zip(mine, theirs, strict=False))
             if a != b]
    if len(mine) != len(theirs):
        found.insert(0, f"{len(mine)} against {len(theirs)}")
    ordered(found, what)
