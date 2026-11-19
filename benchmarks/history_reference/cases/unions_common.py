# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false
# pyright: reportUnknownArgumentType=false
"""What the cases of LW-B7's rules (in the kingdoms, relations and unions stages) build
from a prototype dump.

The prototype draws a union's chances with ``faith.hash01`` and the seed 20261115, a
client's rising with ``t2_towns.hash01`` and the seed 20261111; ``PrototypeDraws`` gives
the product rules the same numbers under their salts. The unions the prototype carries
hold their land as a mask per union; the product keeps the kingdoms whose land it is,
so ``union_table`` reads them back and checks that the masks are exactly that land.
"""

from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np
from numpy.typing import NDArray

from benchmarks.history_reference.dumps import Boundary
from map_maker.history.domain.chance import Salt
from map_maker.history.domain.ids import Identity, cell_of, generated
from map_maker.history.domain.settings import Settings, SettingValue
from map_maker.history.pipeline import risings, unions
from map_maker.history.pipeline.risings import ProvinceRising, TownSpots

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]

UNION_SEED = 20261115
TOWN_SEED = 20261111
# The prototype's number and seed of each rule's draws.
SALTS: dict[str, tuple[int, int]] = {
    unions.BREAKS.name: (41, UNION_SEED), unions.ABSORB.name: (43, UNION_SEED),
    risings.PROVINCE_RISES.name: (45, UNION_SEED),
    risings.PROVINCE_WINS.name: (46, UNION_SEED),
    risings.CLIENT_RISES.name: (51, TOWN_SEED),
}

_FLAGS = ("ANNEX_FREE", "RISE_FOE", "REVOLT_FOE", "LOYAL", "PACT_PEACE", "PACT_ALL")
_SHARES = ("UNION_BREAKS", "ANNEX_P", "RISE", "RISE_WINS", "REVOLT", "REVOLT_FAITH",
           "REVOLT_FREE", "PACT", "PACT_PEOPLE", "STRIFE", "FREE_NEED", "FAITH_HOLY")
_AMOUNTS = ("ANNEX_KM",)
_COUNTS = ("ANNEX",)
_BANDS = ("RISE_KM", "REVOLT_KM")


def hash01(nodes: I64, year: int, salt: int, seed: int) -> F64:
    """The prototype's number in [0, 1) fixed by a place, a year, a salt and a seed."""
    x = nodes.astype(np.uint64) * np.uint64(0x9E3779B97F4A7C15) + np.uint64(
        (year * 1000003 + salt * 7919 + seed) & 0xFFFFFFFF
    )
    x ^= x >> np.uint64(30)
    x *= np.uint64(0xBF58476D1CE4E5B9)
    x ^= x >> np.uint64(27)
    x *= np.uint64(0x94D049BB133111EB)
    x ^= x >> np.uint64(31)
    return (x >> np.uint64(11)).astype(np.float64) / float(1 << 53)


class PrototypeDraws:
    """The prototype's uniform draws of unions and risings; they draw nothing else."""

    def uniform(self, keys: I64, year: int, salt: Salt) -> F64:
        number, seed = SALTS[salt.name]
        return hash01(keys, year, number, seed)

    def normal(self, keys: I64, year: int, salt: Salt) -> F64:
        raise NotImplementedError("Unions and risings draw no normal numbers.")

    def gumbel(self, keys: I64, year: int, salt: Salt) -> F64:
        raise NotImplementedError("Unions and risings draw no Gumbel numbers.")


def settings_of(given: Mapping[str, str], faith_defaults: Mapping[str, Any] | None = None
                ) -> Settings:
    """The product's settings with the prototype's values of unions, risings and the
    relations they rely on."""
    values: dict[str, SettingValue] = {}
    for name in _FLAGS:
        values[name] = bool(int(float(given[name])))
    for name in (*_SHARES, *_AMOUNTS):
        values[name] = float(given[name])
    for name in _COUNTS:
        values[name] = int(given[name])
    for name in _BANDS:
        low, high = (float(v) for v in given[name].split(","))
        values[name] = (low, high)
    if faith_defaults and "holy" in faith_defaults:  # the scenario's defaults win
        values["FAITH_HOLY"] = float(faith_defaults["holy"])
    return Settings().with_values(values)


def ground(start: Boundary) -> tuple[NDArray[np.float32], float]:
    """The unit vectors (float32, as the prototype measures distances) and the radius."""
    return start["ground.unit"], float(start["ground.radius_km"])


def union_table(carried: Boundary, previous_own: I64, year: int) -> unions.UnionTable:
    """The unions a boundary holds (``unions.live`` with each union's land mask), with
    each union's land as the kingdoms of ``previous_own`` it covers. ``year`` is the
    century whose step wrote that land: every kingdom but a union's own was absorbed then,
    as the prototype ran no century without kingdoms."""
    live: list[dict[str, Any]] = carried.lists().get("unions.live") or []
    place, since, kingdom, land_union, land_kingdom = [], [], [], [], []
    land_absorbed: list[int] = []
    for i, union in enumerate(live):
        if union.get("pin") is not None:
            raise ValueError("Unions set by hand are LW-E1's.")
        mask = np.asarray(carried[f"unions.live_land.{i}"], dtype=bool)
        members = np.unique(previous_own[mask])
        if (members < 0).any() or not np.array_equal(mask, np.isin(previous_own, members)):
            raise AssertionError(f"Union {i}'s land is not the land of whole kingdoms.")
        place.append(int(union["place"]))
        since.append(int(union["since"]))
        kingdom.append(int(union["m"]))
        land_union += [i] * len(members)
        land_kingdom += members.tolist()
        land_absorbed += [0 if int(m) == int(union["m"]) else year for m in members]
    return unions.UnionTable(
        np.array(place, dtype=np.int64), np.array(since, dtype=np.int32),
        np.array(kingdom, dtype=np.int64), np.array(land_union, dtype=np.int64),
        np.array(land_kingdom, dtype=np.int64), np.array(land_absorbed, dtype=np.int32),
    )


def land_masks(table: unions.UnionTable, own: I64) -> list[NDArray[np.bool_]]:
    """Each union's land as the prototype's mask."""
    return [np.isin(own, table.holds(i)) & (own >= 0) for i in range(table.count)]


def check_unions(where: str, table: unions.UnionTable, own: I64, carried: Boundary) -> list[str]:
    """How the unions of ``table`` differ from the prototype's list and land masks."""
    live: list[dict[str, Any]] = carried.lists().get("unions.live") or []
    found: list[str] = []
    if len(live) != table.count:
        return [f"{where}: {table.count} unions, the prototype {len(live)}"]
    masks = land_masks(table, own)
    for i, union in enumerate(live):
        mine = (int(table.place[i]), int(table.since[i]), int(table.kingdom[i]))
        theirs = (int(union["place"]), int(union["since"]), int(union["m"]))
        if mine != theirs:
            found.append(f"{where}: union {i} is {mine}, the prototype's {theirs}")
        if f"unions.live_land.{i}" in carried and not np.array_equal(
                masks[i], carried[f"unions.live_land.{i}"]):
            found.append(f"{where}: union {i}'s land differs")
    return found


def check_provinces(rose: Sequence[ProvinceRising], carried: Boundary) -> list[str]:
    """How the provinces that rose differ from the prototype's ``unions.risings``."""
    listed: list[dict[str, Any]] = carried.lists().get("unions.risings") or []
    mine = [(r.seat, r.settled, r.won, r.crown, r.kingdom) for r in rose]
    theirs = [(int(r["seat"]), int(r["raw"]), bool(r["won"]), int(r["m"]), int(r["y"]))
              for r in listed]
    found = [] if mine == theirs else [f"provinces that rose: {mine} against {theirs}"]
    for i, rising in enumerate(rose):
        key = f"unions.risings_land.{i}"
        if key in carried and not np.array_equal(
                np.isin(np.arange(len(carried[key])), rising.land), carried[key]):
            found.append(f"the land of rising {i} differs")
    return found


def provinces_listed(carried: Boundary) -> tuple[ProvinceRising, ...]:
    """The provinces that rose as the prototype listed them, with their land."""
    listed: list[dict[str, Any]] = carried.lists().get("unions.risings") or []
    return tuple(
        ProvinceRising(
            seat=int(r["seat"]), settled=int(r["raw"]), crown=int(r["m"]), kingdom=int(r["y"]),
            won=bool(r["won"]), people=float(r["people"]),
            land=np.flatnonzero(carried[f"unions.risings_land.{i}"]).astype(np.int64),
        ) for i, r in enumerate(listed)
    )


def kingdom_ids(hearts: I64, year: int, lon: F64, lat: F64) -> tuple[Identity, ...]:
    """Made-up kingdom identities: they only name participants of rows."""
    return tuple(generated("kingdom", year, cell_of(float(lon[h]), float(lat[h])), i)
                 for i, h in enumerate(hearts.tolist()))


def town_spots(sites: Boundary, lon: F64, lat: F64) -> TownSpots:
    """The century's towns with made-up identities and the town serving each place."""
    nodes = sites["seats"].astype(np.int64)
    founded = sites["founded"].astype(np.int64)
    ids = tuple(generated("town", int(y), cell_of(float(lon[n]), float(lat[n])), i)
                for i, (n, y) in enumerate(zip(nodes.tolist(), founded.tolist(), strict=True)))
    return TownSpots(nodes, ids, sites["b.owner"].astype(np.int64))


def lonlat(unit: NDArray[np.float32]) -> tuple[F64, F64]:
    u = unit.astype(np.float64)
    return (np.degrees(np.arctan2(u[:, 1], u[:, 0])),
            np.degrees(np.arcsin(np.clip(u[:, 2], -1.0, 1.0))))
