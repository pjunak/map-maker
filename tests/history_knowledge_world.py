"""A small written history for the tests of knowledge and the player export (LW-G1).

A planet of 40,000 nodes with a large northern land and a southern polar island. Kingdom
A holds the home town, a village beside it, a small town and its capital; kingdom B lies
far to the east with a great city, a small town on its roads and a town no road reaches;
kingdom C holds a city on the island; an empire E ended in 150. Two centuries: towns,
kingdoms and a house begin in the first; in the second B raids A, A sacks a town of B, a
cult is seated at the home, the owner's quiet ward is told of the capital, and an archive
burns and hides the sack from 195. A raids B's small town at its gate in 190; a drought
on A begins in 180 and lasts fifty years; a secret kingdom D, which the scenario hides,
ends in 150 at A's hands. The people count their years from a town they do not know;
A's crown keeps a calendar with a feast named after that town, and the island city is
called Thaw, as the crown's first month is.
"""

from collections.abc import Sequence
from dataclasses import dataclass, field
from hashlib import sha256
from math import asin, atan2, degrees
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

from map_maker.history.adapters.build_files import BuildWriter
from map_maker.history.adapters.scenario_files import encode_scenario
from map_maker.history.domain.calendars import Festival, LocalCalendar, Month
from map_maker.history.domain.dates import Duration, DurationUnit, Precision, StandardDate
from map_maker.history.domain.ids import Identity, authored, cell_of, generated, key_number
from map_maker.history.domain.names import NameRow
from map_maker.history.domain.record import (
    Effect,
    Entity,
    EntityKind,
    Event,
    EventKind,
    Fact,
    FactOp,
    Lever,
    Origin,
    Participant,
    Place,
    Predicate,
    Value,
)
from map_maker.history.domain.scenario import (
    AuthoredEvent,
    Calendar,
    Cause,
    CauseKind,
    Deity,
    Local,
    PeopleEntry,
    Race,
    Scenario,
    TextRow,
    Where,
)
from map_maker.history.domain.selectors import Point
from map_maker.history.domain.state import Century, Snapshot, Table
from map_maker.history.pipeline.knowledge import KnowledgePlanet, landmasses
from map_maker.terrain.adapters.build_identity import canonical_json, file_sha256
from map_maker.terrain.adapters.planet_build import PLANET_BUILD_SCHEMA, PLANET_BUILD_VERSION
from map_maker.terrain.pipeline.planet_mesh import build_mesh

RADIUS_KM = 6000.0
NODES = 40_000
PEOPLE = Identity("people", "lowlanders")

TOWNS = {  # name: (lon, lat, people at 100, people at 200, kingdom)
    "h": (10.0, 30.0, 5_500.0, 6_000.0, "a"),
    "n1": (11.2, 30.4, 400.0, 380.0, "a"),
    "n2": (12.5, 31.5, 2_800.0, 3_000.0, "a"),
    "c1": (14.5, 32.5, 55_000.0, 60_000.0, "a"),
    "f1": (26.0, 35.0, 1_500.0, 1_200.0, "b"),
    "f2": (29.0, 36.5, 280_000.0, 300_000.0, "b"),
    "f3": (60.0, 42.0, 800.0, 820.0, "b"),
    "i1": (0.0, -80.0, 40_000.0, 42_000.0, "c"),
}
ROADS = (("h", "n1", 3.0), ("n1", "n2", 8.0), ("n2", "c1", 15.0), ("c1", "f1", 90.0),
         ("f1", "f2", 12.0))


def _date(year: int, day: int | None = None) -> StandardDate:
    if day is not None:
        return StandardDate(year, day, Precision.DAY)
    return StandardDate(year, None, Precision.YEAR)


def _lonlat(xyz: NDArray[np.float64]) -> tuple[float, float]:
    return degrees(atan2(float(xyz[1]), float(xyz[0]))), degrees(asin(float(xyz[2])))


@dataclass
class World:
    """The planet, the rows by century, the snapshots and the scenario."""

    planet: KnowledgePlanet
    triangles: NDArray[np.int64]
    ids: dict[str, Identity] = field(default_factory=lambda: {})
    nodes: dict[str, int] = field(default_factory=lambda: {})
    rows: dict[int, tuple[list[Entity], list[Event], list[Fact]]] = field(
        default_factory=lambda: {100: ([], [], []), 200: ([], [], [])})
    snapshots: dict[int, Snapshot] = field(default_factory=lambda: {})
    scenario: Scenario | None = None

    def place(self, name: str) -> Place:
        lon, lat = _lonlat(self.planet.xyz[self.nodes[name]])
        return Place(lon, lat, cell_of(lon, lat))

    def thing(self, name: str, kind: EntityKind, year: int, at: str, *,
              attrs: dict[str, Value] | None = None,
              identity: Identity | None = None) -> Identity:
        place = self.place(at)
        assert place.cell is not None
        identity = identity or generated(kind, year, place.cell, len(self.ids))
        self.ids[name] = identity
        self.rows[(year + 99) // 100 * 100][0].append(Entity(
            identity, kind, _date(year), place, Origin.GENERATED, 0.3, 0.0, attrs or {}, ()))
        return identity

    def event(self, name: str, kind: EventKind, start: StandardDate, at: str,
              who: tuple[tuple[str, str], ...], *, effects: tuple[Effect, ...] = (),
              lasts: Duration | None = None, origin: Origin = Origin.GENERATED,
              identity: Identity | None = None) -> Identity:
        place = self.place(at)
        assert place.cell is not None
        identity = identity or generated("event", start.year, place.cell, len(self.ids))
        self.ids[name] = identity
        self.rows[(start.year + 99) // 100 * 100][1].append(Event(
            identity, kind, start, lasts, place,
            tuple(Participant(self.ids[n], role) for n, role in who), (), None, effects,
            origin, 0.2 if origin is Origin.GENERATED else 0.0, 0.0))
        return identity

    def fact(self, s: str, p: Predicate, o: str | None, year: int, by: str | None = None,
             v: Value | None = None, op: FactOp = FactOp.SET) -> None:
        self.rows[(year + 99) // 100 * 100][2].append(Fact(
            op, self.ids[s], p, None if o is None else self.ids[o], v, _date(year),
            None if by is None else self.ids[by], Origin.GENERATED, 0.0, 0.0))


def make_world() -> World:
    mesh = build_mesh(NODES, RADIUS_KM * 1000, seed=11)
    z = mesh.xyz[:, 2]
    land = (z > -0.2) | (z < -0.95)
    planet = KnowledgePlanet(RADIUS_KM, mesh.xyz, land, landmasses(mesh.triangles, land))
    world = World(planet, mesh.triangles)
    used: set[int] = set()
    for name, (lon, lat, *_rest) in TOWNS.items():
        phi, lam = np.radians(lat), np.radians(lon)
        target = np.array([np.cos(phi) * np.cos(lam), np.cos(phi) * np.sin(lam), np.sin(phi)])
        order = np.argsort(-(mesh.xyz @ target))
        node = next(int(n) for n in order if land[n] and int(n) not in used)
        used.add(node)
        world.nodes[name] = node

    # The first century: towns, kingdoms, the empire, a house.
    for kingdom, at, year in (("a", "c1", 20), ("b", "f2", 25), ("c", "i1", 30),
                              ("e", "f3", 5)):
        world.thing(kingdom, EntityKind.KINGDOM, year, at, attrs={"began": "founded"})
        world.event(f"kb_{kingdom}", EventKind.KINGDOM_BEGAN, _date(year), at,
                    ((kingdom, "kingdom"),))
    world.thing("ha", EntityKind.HOUSE, 21, "c1")
    world.event("hb_a", EventKind.HOUSE_BEGAN, _date(21), "c1", (("ha", "house"), ("a", "kingdom")))
    world.fact("a", Predicate.RULED_BY, "ha", 21, "hb_a")
    for n, (name, (*_ll, _p100, _p200, kingdom)) in enumerate(TOWNS.items()):
        year = 30 + n
        world.thing(name, EntityKind.TOWN, year, name)
        world.event(f"fd_{name}", EventKind.FOUNDED, _date(year), name, ((name, "town"),),
                    effects=(Effect(Lever.SITE, world.ids[name], {"found": True}),))
        world.fact(name, Predicate.STATE, None, year, f"fd_{name}", v="standing")
        world.fact(name, Predicate.BELONGS_TO, kingdom, year, f"fd_{name}")
    world.fact("c1", Predicate.CAPITAL_OF, "a", 40, "hb_a")
    world.fact("f2", Predicate.CAPITAL_OF, "b", 40)

    # The second century.
    world.event("raid", EventKind.RAID, _date(120, 40), "n1",
                (("b", "attacker"), ("a", "defender")), lasts=Duration(20, DurationUnit.DAYS))
    world.event("end_e", EventKind.KINGDOM_ENDED, _date(150), "f3", (("e", "kingdom"),))
    world.thing("cult", EntityKind.ORDER, 160, "h", attrs={"sub_kind": "cult"})
    ward = authored("event", "the-quiet-ward")
    world.event("ward", EventKind.CUSTOM, _date(170), "c1", (("c1", "town"),),
                origin=Origin.AUTHORED, identity=ward)
    world.event("sack", EventKind.SACK, _date(188, 100), "f1", (("f1", "town"), ("a", "attacker")),
                effects=(Effect(Lever.TOWN_DAMAGE, world.ids["f1"], {"share": 0.3}),),
                lasts=Duration(3, DurationUnit.DAYS))
    burned = authored("event", "the-burned-archive")
    world.event("burned", EventKind.CUSTOM, _date(195), "c1", (("c1", "town"),),
                effects=(Effect(Lever.KNOWLEDGE, world.ids["sack"], {"secrecy": 0.9}),),
                origin=Origin.AUTHORED, identity=burned)
    world.event("gate", EventKind.RAID, _date(190, 30), "f1",
                (("a", "attacker"), ("b", "defender")), lasts=Duration(5, DurationUnit.DAYS))
    world.event("drought", EventKind.DROUGHT, _date(180), "n1", (("a", "kingdom"),),
                lasts=Duration(50, DurationUnit.YEARS),
                effects=(Effect(Lever.HARVEST, world.ids["a"], {"factor": 0.8, "years": 50}),))
    world.thing("d", EntityKind.KINGDOM, 110, "c1", attrs={"began": "founded"})
    world.event("end_d", EventKind.KINGDOM_ENDED, _date(150), "n2",
                (("d", "kingdom"), ("a", "taker")))

    # Snapshots: people per land node by its nearest town's kingdom, within 900 km.
    kingdoms = ["a", "b", "c", "e"]
    town_names = list(TOWNS)
    town_xyz = planet.xyz[[world.nodes[t] for t in town_names]]
    nearest = np.argmax(planet.xyz @ town_xyz.T, axis=1)
    near = np.max(planet.xyz @ town_xyz.T, axis=1) > np.cos(900 / RADIUS_KM)
    for year in (100, 200):
        owner = np.array([kingdoms.index(TOWNS[town_names[t]][4]) for t in nearest],
                         dtype=np.int32)
        if year == 100:  # the empire holds the far east of B's land until it ends
            east = planet.xyz @ town_xyz[town_names.index("f3")] > np.cos(1500 / RADIUS_KM)
            owner = np.where(east, kingdoms.index("e"), owner).astype(np.int32)
        held = land & (near | (owner == kingdoms.index("e")))
        place_kingdom = np.where(held, owner, -1).astype(np.int32)
        people = np.where(held, 3_000.0, 0.0)
        alive = kingdoms if year == 100 else ["a", "b", "c"]
        index = {k: n for n, k in enumerate(alive)}
        held_by: list[int] = place_kingdom.tolist()
        place_kingdom = np.array([index.get(kingdoms[k], -1) if k >= 0 else -1
                                  for k in held_by], dtype=np.int32)
        size_column = 2 if year == 100 else 3
        tables: dict[str, dict[str, NDArray[Any]]] = {
            "place": {"people": people, "kingdom": place_kingdom,
                      "belief": np.zeros(len(land), dtype=np.int16)},
            "kingdom": {
                "identity": np.array([key_number(world.ids[k]) for k in alive], np.uint64),
                "lord": np.full(len(alive), -1, np.int64),
                "creed": np.zeros(len(alive), np.int16),
                "house": np.array([key_number(world.ids["ha"]) if k == "a" else 0
                                   for k in alive], np.uint64),
                "league": np.full(len(alive), -1, np.int64),
                "capital": np.array([world.nodes["c1"] if k == "a" else -1 for k in alive],
                                    np.int64)},
            "town": {
                "identity": np.array([key_number(world.ids[t]) for t in town_names], np.uint64),
                "node": np.array([world.nodes[t] for t in town_names], np.int64),
                "size": np.array([TOWNS[t][size_column] for t in town_names], np.float64),
                "kingdom": np.array([index[TOWNS[t][4]] for t in town_names], np.int32)},
            "road": {
                "a": np.array([town_names.index(a) for a, _, _ in ROADS], np.int64),
                "b": np.array([town_names.index(b) for _, b, _ in ROADS], np.int64),
                "hours": np.array([h for _, _, h in ROADS], np.float64)},
        }
        world.snapshots[year] = Snapshot(year, {name: Table(columns)
                                                for name, columns in tables.items()})

    ids = world.ids
    world.scenario = Scenario(
        planet="../planet",
        races=(Race(Identity("race", "humans"),
                    peoples=(PeopleEntry(PEOPLE, sounds=Identity("sounds", "river")),)),),
        deities=(Deity(Identity("deity", "the-lady")),),
        events=(AuthoredEvent(ward, EventKind.CUSTOM, _date(170),
                              where=Where(Point(*_lonlat(planet.xyz[world.nodes["c1"]]))),
                              cause=Cause(CauseKind.DIVINE, by=Identity("deity", "the-lady"))),),
        names=(NameRow(ids["c1"], "Silverford"), NameRow(ids["f3"], "Ashgrove"),
               NameRow(ids["i1"], "Thaw"), NameRow(ids["a"], "Asterland", start=150, until=300),
               NameRow(ids["n2"], "Old Mill", start=40, until=150)),
        calendar=Calendar(360, (
            Local(Identity("calendar", "of-the-lowlands"), LocalCalendar(
                12, 1, (Month("Spring", 180), Month("Autumn", 180)), era="Ashgrove"),
                (PEOPLE,)),
            Local(Identity("calendar", "of-the-crown"), LocalCalendar(
                20, 1, (Month("Thaw", 180), Month("Harvest", 180)), ("First", "Second"),
                (Festival("Feast of Ashgrove", 2, 1),), "AR"), (ids["a"],)))),
        knowledge={"rows": ({"id": str(ids["d"]), "importance": 0.7, "secrecy": 0.9},)},
        text=(TextRow(ids["c1"], f"{{{ids['c1']}}} keeps the river tolls; the toll road runs "
                                 f"to {{{ids['f3']}}}.", players=True),
              TextRow(ids["h"], "The game master's note on the home.")),
    )
    return world


def write_planet(world: World, folder: Path) -> str:
    """The world's nodes and land as a planet build in the new folder ``folder``, with the
    fields a reader asks of the land at a town; its build hash."""
    folder.mkdir()
    x, y, z = world.planet.xyz.T
    fields = {
        "elevation_m": 400 + 300 * np.sin(40 * x), "coast_distance_m": 3e6 * (z + 0.2),
        "discharge_m3_s": 10 ** (1 + 2 * np.sin(35 * y)), "warm_season_c": 30 - 20 * z,
        "cold_season_c": 15 - 40 * z, "precipitation_mm": 700 + 400 * np.sin(30 * x),
        "precipitation_warm_half_mm": 500 + 300 * np.sin(30 * x),
        "precipitation_cold_half_mm": 200 + 100 * np.sin(30 * x),
        "potential_evapotranspiration_mm": 1000 - 300 * z}
    with (folder / "planet.npz").open("xb") as stream:
        np.savez_compressed(stream, allow_pickle=False, xyz=world.planet.xyz.astype("<f8"),
                            triangles=world.triangles.astype("<i4"), land=world.planet.land,
                            lake=np.where(np.sin(90 * y) > 0.9, 1, -1).astype("<i4"),
                            volcano_xyz=world.planet.xyz[[world.nodes["n1"], world.nodes["f3"]]],
                            volcano_active=np.array([True, False]),
                            **{name: field.astype("<f4") for name, field in fields.items()})
    manifest: dict[str, object] = {
        "schema": PLANET_BUILD_SCHEMA, "version": PLANET_BUILD_VERSION,
        "world_frame": {"radius_km": RADIUS_KM},
        "outputs": {"planet.npz": {"sha256": file_sha256(folder / "planet.npz")}},
    }
    manifest["build_sha256"] = sha256(canonical_json(manifest)).hexdigest()
    (folder / "manifest.json").write_bytes(canonical_json(manifest))
    return str(manifest["build_sha256"])


def write_world(world: World, folder: Path, planet_sha256: str = "0" * 64,
                years: Sequence[int] = (100, 200)) -> Path:
    """The world's centuries ``years`` as a history build in the new folder ``folder``;
    its scenario names the planet build ``../planet`` beside it."""
    assert world.scenario is not None
    writer = BuildWriter(folder, planet_sha256=planet_sha256, seed=world.scenario.seed,
                         resolved=encode_scenario(world.scenario), parent=None,
                         runtime={"test": "knowledge"})
    for year in years:
        entities, events, facts = world.rows[year]
        writer.write_century(Century(world.snapshots[year], tuple(entities), tuple(events),
                                     tuple(facts), {"history.test": "knowledge@1"}))
    return writer.publish(lambda: None)
