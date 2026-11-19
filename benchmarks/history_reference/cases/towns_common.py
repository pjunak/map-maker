# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false
# pyright: reportUnknownArgumentType=false
"""What the cases of LW-B4's stages (towns, houses, courts) build from a prototype dump.

The prototype draws its chances with its own hash (``t2_towns.hash01``, seed
20261111) and a number per rule; ``PrototypeDraws`` gives the product rules the same
numbers under their salts. Kingdom and house identities are made up from the hearts:
they only name the participants of rows, which the comparison does not read.
"""

from collections.abc import Mapping
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

from benchmarks.history_reference.dumps import Boundary
from map_maker.history.domain.chance import Salt
from map_maker.history.domain.ids import Identity, cell_of, generated
from map_maker.history.pipeline import courts, houses, markets, towns
from map_maker.history.pipeline.potential import RuleGraph
from map_maker.terrain.pipeline.planet_mesh import mesh_from_triangles

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]

PLANET = Path(__file__).resolve().parents[3] / "artifacts" / "aethelara" / "planet-3200k-v32"
SEED = 20261111
SEAFARING_KM = 200.0  # the prototype's people sail this far from a coast
# The prototype's number of each rule's draws.
SALTS = {
    towns.CALAMITY.name: 1, towns.CALAMITY_LOSS.name: 2, towns.CALAMITY_YEAR.name: 3,
    towns.FORTUNE.name: 4, towns.SCAR.name: 22, houses.BEGUN.name: 11, houses.LIFE.name: 12,
    houses.SEAT.name: 13,
}


def hash01(nodes: I64, year: int, salt: int) -> F64:
    """The prototype's number in [0, 1) fixed by a place, a year and a salt."""
    x = nodes.astype(np.uint64) * np.uint64(0x9E3779B97F4A7C15) + np.uint64(
        (year * 1000003 + salt * 7919 + SEED) & 0xFFFFFFFF
    )
    x ^= x >> np.uint64(30)
    x *= np.uint64(0xBF58476D1CE4E5B9)
    x ^= x >> np.uint64(27)
    x *= np.uint64(0x94D049BB133111EB)
    x ^= x >> np.uint64(31)
    return (x >> np.uint64(11)).astype(np.float64) / float(1 << 53)


class PrototypeDraws:
    """The prototype's draws (``hash01``, ``normal01`` and its Gumbel lot)."""

    def uniform(self, keys: I64, year: int, salt: Salt) -> F64:
        return hash01(keys, year, SALTS[salt.name])

    def normal(self, keys: I64, year: int, salt: Salt) -> F64:
        s = SALTS[salt.name]
        u = np.maximum(hash01(keys, year, s), 1e-12)
        return np.sqrt(-2 * np.log(u)) * np.cos(2 * np.pi * hash01(keys, year, s + 1))

    def gumbel(self, keys: I64, year: int, salt: Salt) -> F64:
        u = np.clip(hash01(keys, year, SALTS[salt.name]), 1e-12, 1 - 1e-12)
        return -np.log(-np.log(u))


def lonlat(start: Boundary) -> tuple[F64, F64]:
    """Longitude and latitude of every node, in degrees."""
    unit = start["ground.unit"].astype(np.float64)
    lon = np.degrees(np.arctan2(unit[:, 1], unit[:, 0]))
    return lon, np.degrees(np.arcsin(np.clip(unit[:, 2], -1, 1)))


def trade_ground(start: Boundary) -> markets.TradeGround:
    """The trade ground of the reference planet: its mesh as the prototype built it, and
    walk and freight hours, habitable land and site bonus as the prototype had them."""
    with np.load(PLANET / "planet.npz", allow_pickle=False) as data:
        mesh = mesh_from_triangles(
            data["xyz"].astype(np.float64), data["triangles"].astype(np.int64), 1.0
        )
        warm, coast = data["warm_season_c"], data["coast_distance_m"]
    land = start["d.land"]
    lon, lat = lonlat(start)
    return markets.TradeGround(
        mesh.ptr.astype(np.int64), mesh.nbr.astype(np.int64), start["w.walk"], start["w.freight"],
        start["w.ok"], start["w.bonus"], land,
        ~land & (warm > 0) & (coast <= SEAFARING_KM * 500.0), lon, lat,
    )


def node_ground(start: Boundary) -> markets.TradeGround:
    """The trade ground without its links: enough for the rules after town sites."""
    lon, lat = lonlat(start)
    size = len(lon)
    empty = np.zeros(0)
    return markets.TradeGround(
        np.zeros(size + 1, dtype=np.int64), np.zeros(0, dtype=np.int64), empty, empty,
        np.zeros(size, dtype=bool), start["w.bonus"], np.zeros(size, dtype=bool),
        np.zeros(size, dtype=bool), lon, lat,
    )


def _ids(kind: str, year: int, hearts: I64, lon: F64, lat: F64) -> tuple[Identity, ...]:
    return tuple(
        generated(kind, year, cell_of(float(lon[h]), float(lat[h])), i)
        for i, h in enumerate(hearts.tolist())
    )


def realm(people: Boundary, kingdoms: Boundary, year: int, lon: F64, lat: F64) -> courts.Realm:
    hearts = kingdoms["k.seats"].astype(np.int64)
    hearts_before = people["prev_step.hearts"].astype(np.int64)
    return courts.Realm(
        kingdoms["k.own"].astype(np.int64), hearts, kingdoms["k.dist"],
        kingdoms["ln.pred"].astype(np.int64), kingdoms["ln.parent"].astype(np.int64),
        kingdoms["ln.succ"].astype(np.int64), _ids("kingdom", year, hearts, lon, lat),
        _ids("kingdom", year - 100, hearts_before, lon, lat),
    )


def blocs(relations: Boundary) -> courts.Blocs:
    return courts.Blocs(
        relations["rel.crown"].astype(np.int64), relations["rel.empire"], relations["rel.code"],
        relations["rel.power"], relations["rel.friction"],
    )


def rule_graph(start: Boundary) -> RuleGraph:
    return RuleGraph(
        start["hours.indptr"].astype(np.int64), start["hours.indices"].astype(np.int64),
        start["hours.data"].astype(np.float64),
    )


def town_table(people: Boundary) -> towns.TownTable:
    """Last century's towns, as the prototype carried them into the century."""
    count = len(people["prev.seats"])
    got = np.zeros((count, towns.ORDERS))
    for order in range(towns.ORDERS):
        if f"prev.got.{order + 1}" in people:
            got[:, order] = people[f"prev.got.{order + 1}"]
    return towns.TownTable(
        people["prev.seats"].astype(np.int64), people["founded"].astype(np.int32),
        people["prev.actual"], people["prev.peak"], people["prev.trade"], people["prev.court"],
        people["prev.served"], people["prev.standing"], people["prev.fortune"],
        people["prev.scar"], people["prev.scar_due"], got,
    )


def deserted(people: Boundary) -> towns.DesertedSites:
    return towns.DesertedSites(
        people["ruins"].astype(np.int64), people["ruin_founded"].astype(np.int32),
        people["ruin_peak"],
    )


def sites(towns_sites: Boundary) -> towns.Sites:
    """This century's town sites as the prototype placed them."""
    b = towns_sites
    freight = markets.Freight(
        b["b.ptr"], b["b.nbr"], b["b.hours"], b["b.a"], b["b.b"], b["b.u"], b["b.v"],
        b["b.link_hours"], b["b.kind"], b["b.roadsteads"], int(b["b.size"]), b["b.entry_link"],
        b["b.land_prev"], b["b.sea_prev"], b["b.port"],
    )
    return towns.Sites(
        b["seats"].astype(np.int64), b["founded"].astype(np.int32), b["was_ruin"],
        b["carried_peak"], b["held"], b["back"], b["new"].astype(np.int64),
        towns.DesertedSites(b["ruins"], b["ruin_founded"].astype(np.int32), b["ruin_peak"]),
        markets.Markets(b["b.owner"], b["b.served"], b["b.served_all"]), freight, (), (),
    )


def house_table(people: Boundary) -> houses.HouseTable | None:
    """Last century's houses: the record of each kingdom's house in the houses list."""
    listed: list[dict[str, Any]] = people.lists().get("houses") or []
    if "prev_house" not in people or not listed:
        return None
    hid = people["prev_house"].astype(np.int64)
    record = [listed[h] for h in hid.tolist()]
    return houses.HouseTable(
        hid.astype(np.uint64), np.array([r["heart"] for r in record], dtype=np.int64),
        np.array([r["since"] for r in record], dtype=np.int32),
        np.array([r["falls"] for r in record], dtype=np.int32),
        np.array([r["number"] for r in record], dtype=np.int32),
    )


def flat(name: str, values: tuple[NDArray[Any], ...]) -> dict[str, NDArray[Any]]:
    """``values`` under the prototype's dotted names ``name.0``, ``name.1``..."""
    return {f"{name}.{i}": value for i, value in enumerate(values)}


def settings_check(given: Mapping[str, str]) -> None:
    """The prototype's settings the product takes as defaults, checked."""
    expected = {
        "COURT_SHARE": 0.5, "SEAT_IN": 300.0, "SEAT_OUT": 150.0, "SEAT_PULL": 1.2,
        "STANDING_KEEP": 0.4, "COURT_DAMAGE": 0.3, "SEAT_HOLD": 3.0, "OLD_SEAT": 0.3,
        "HOUSE_YEARS": 170.0, "HOUSE_SPREAD": 0.65, "HOME_STAY": 0.5, "HOUSE_FRESH": 0.01,
        "CALAMITY": 0.1, "FORTUNE_KEEP": 0.6, "FORTUNE_TURN": 0.33, "MOVE_IN": 0.5,
        "MOVE_SACK": 1.0, "MOVE_CAPITAL": 0.0, "WAR_BLOW": 0.0, "WAR_DAMAGE": 0.0,
        "WAR_SCAR_KEEP": 0.95, "WAR_SCAR_NOW": 0.5, "WAR_SCAR_LATER": 0.6,
        "WAR_SCAR_LO": 0.1, "WAR_SCAR_HI": 0.55, "CAPITAL_STAYS": 1.0,
    }
    wrong = [name for name, value in expected.items() if float(given[name]) != value]
    if wrong:
        raise ValueError(f"The dump ran with other settings than the defaults: {wrong}")
