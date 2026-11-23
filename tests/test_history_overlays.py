"""The layers of a history build for a year (LW-I3): a small written build on a synthetic
planet, read as overlays."""

from math import asin, atan2, degrees
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from numpy.typing import NDArray
from PIL import Image

from map_maker.history.adapters.build_files import BuildWriter
from map_maker.history.adapters.overlays import (
    LAYERS,
    HistoryOverlays,
    OverlayPlanet,
)
from map_maker.history.adapters.scenario_files import encode_scenario
from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ids import Identity, cell_of, generated, key_number
from map_maker.history.domain.record import (
    Entity,
    EntityKind,
    Event,
    EventKind,
    Origin,
    Participant,
    Place,
)
from map_maker.history.domain.scenario import FaithEntry, PeopleEntry, Race, Scenario
from map_maker.history.domain.selectors import Point
from map_maker.history.domain.state import KINGDOM, PLACE, ROAD, TOWN, Century, Column, Snapshot
from map_maker.history.pipeline.pages import PageError
from map_maker.terrain.adapters.map_overlays import (
    OVERLAY_BY_ID,
    Areas,
    Labels,
    Lines,
    Points,
    read_geojson,
    write_geojson,
)
from map_maker.terrain.adapters.map_projection import MapProjection
from map_maker.terrain.adapters.overlay_draw import draw_overlays, projection_frame
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, build_mesh

RADIUS_M = 2_000_000.0
SEED = 20261120
I4, I8, F8, B1 = np.dtype(np.int32), np.dtype(np.int64), np.dtype(np.float64), np.dtype(np.bool_)

P_KINGDOM = Column(PLACE, "kingdom", I4)
P_PEOPLE = Column(PLACE, "people", F8)
P_BELIEF = Column(PLACE, "belief", np.dtype(np.int16))
P_DIVIDED = Column(PLACE, "divided", B1)
K_IDENTITY = Column(KINGDOM, "identity", np.dtype(np.uint64))
K_HEART = Column(KINGDOM, "heart", I8)
K_CAPITAL = Column(KINGDOM, "capital", I8)
K_POWER = Column(KINGDOM, "power", F8)
K_LORD = Column(KINGDOM, "lord", I8)
K_CROWN = Column(KINGDOM, "crown", I8)
K_EMPIRE = Column(KINGDOM, "empire", B1)
K_LEAGUE = Column(KINGDOM, "league", I8)
K_CODE = Column(KINGDOM, "code", np.dtype(np.int8), ndim=2)
L_FIRST = Column("league", "first", I8)
L_KEY = Column("league", "key", np.dtype(np.uint64))
T_NODE = Column(TOWN, "node", I8)
T_IDENTITY = Column(TOWN, "identity", np.dtype(np.uint64))
T_SIZE = Column(TOWN, "size", F8)
T_LEVEL = Column(TOWN, "level", np.dtype(np.int8))
T_SEAT = Column(TOWN, "seat", np.dtype(np.int8))
S_NODE = Column("stronghold", "node", I8)
S_KIND = Column("stronghold", "kind", np.dtype(np.int8))
S_BUILT = Column("stronghold", "built", I4)
R_A = Column(ROAD, "a", I8)
R_B = Column(ROAD, "b", I8)
R_CLASS = Column(ROAD, "class", np.dtype(np.int8))
R_KIND = Column(ROAD, "kind", np.dtype(np.int8))
R_FIRST = Column(ROAD, "first", I8)
R_NODE = Column("road_node", "node", I8)


def lonlat(mesh: SphereMesh, node: int) -> tuple[float, float]:
    x, y, z = (float(v) for v in mesh.xyz[node])
    return degrees(atan2(y, x)), degrees(asin(max(-1.0, min(1.0, z))))


def near(mesh: SphereMesh, lon: float, lat: float) -> int:
    lam, phi = np.radians(lon), np.radians(lat)
    point = np.array([np.cos(phi) * np.cos(lam), np.cos(phi) * np.sin(lam), np.sin(phi)])
    return int(np.argmax(mesh.xyz @ point))


def date(year: int) -> StandardDate:
    return StandardDate(year, None, Precision.CENTURY)


def where(mesh: SphereMesh, node: int) -> Place:
    lon, lat = lonlat(mesh, node)
    return Place(lon, lat, cell_of(lon, lat))


class World:
    """A planet with land north of 30°S; four kingdoms by longitude in the north, the
    first two a bloc under the first (an empire), the last two in a league; a faith and
    land disposed to division in the west; towns, a stronghold and roads."""

    def __init__(self) -> None:
        self.mesh = build_mesh(3000, RADIUS_M, seed=11)
        lon, lat = np.degrees(self.mesh.lon), np.degrees(self.mesh.lat)
        self.land = lat > -30
        self.kingdom = np.where(self.land & (lat > 0), ((lon + 180) // 90).astype(np.int32),
                                -1).astype(np.int32)
        self.towns: list[tuple[int, Identity, int]] = []  # node, identity, born
        for k, (tlon, tlat, born) in enumerate([(-135, 40, 20), (-45, 40, 40), (45, 40, 60),
                                                (135, 40, 80), (-120, 20, 180)]):
            node = near(self.mesh, tlon, tlat)
            lo, la = lonlat(self.mesh, node)
            self.towns.append((node, generated("town", born, cell_of(lo, la), k), born))
        self.hearts = [t[0] for t in self.towns[:4]]
        self.kingdoms = [generated("kingdom", 10, where(self.mesh, n).cell or cell_of(0, 0))
                         for n in self.hearts]
        self.league = generated("league", 150, where(self.mesh, self.hearts[2]).cell
                                or cell_of(0, 0))
        self.fort = near(self.mesh, 0, 20)
        self.raid_year = 190

    def snapshot(self, year: int) -> Snapshot:
        lon = np.degrees(self.mesh.lon)
        towns = [t for t in self.towns if t[2] <= year]
        nodes = np.array([t[0] for t in towns], np.int64)
        path = np.array([self.towns[0][0], near(self.mesh, -90, 40), self.towns[1][0],
                         self.towns[1][0], near(self.mesh, -45, -20), self.towns[2][0]],
                        np.int64)
        return Snapshot.of(year, {
            P_KINGDOM: self.kingdom,
            P_PEOPLE: np.where(self.land, 10.0, 0.0),
            P_BELIEF: np.where(self.land & (lon < 0), 1, 0).astype(np.int16),
            P_DIVIDED: self.land & (lon < -90),
            K_IDENTITY: np.array([key_number(k) for k in self.kingdoms], np.uint64),
            K_HEART: np.array(self.hearts, np.int64),
            K_CAPITAL: np.array(self.hearts, np.int64),
            K_POWER: np.array([400.0, 300.0, 200.0, 100.0]),
            K_LORD: np.array([-1, 0, -1, -1], np.int64),
            K_CROWN: np.array([0, 0, 2, 3], np.int64),
            K_EMPIRE: np.array([True, False, False, False]),
            K_LEAGUE: np.array([-1, -1, 2, 2], np.int64),
            K_CODE: np.array([[0, 3, 1, 0], [3, 0, 0, 0], [1, 0, 0, 2], [0, 0, 2, 0]], np.int8),
            L_FIRST: np.array([2], np.int64),
            L_KEY: np.array([key_number(self.league)], np.uint64),
            T_NODE: nodes,
            T_IDENTITY: np.array([key_number(t[1]) for t in towns], np.uint64),
            T_SIZE: np.array([20_000.0, 3_000.0, 900.0, 400.0, 300.0][: len(towns)]),
            T_LEVEL: np.array([3, 2, 1, 1, 1][: len(towns)], np.int8),
            T_SEAT: np.array([2, 1, 1, 1, 0][: len(towns)], np.int8),
            S_NODE: np.array([self.fort], np.int64),
            S_KIND: np.array([2], np.int8),
            S_BUILT: np.array([100], np.int32),
            R_A: np.array([0, 1], np.int64),
            R_B: np.array([1, 2], np.int64),
            R_CLASS: np.array([4, 2], np.int8),
            R_KIND: np.array([0, 1], np.int8),
            R_FIRST: np.array([0, 3], np.int64),
            R_NODE: path,
        })

    def century(self, year: int) -> Century:
        entities: list[Entity] = []
        events: list[Event] = []
        for node, identity, born in self.towns:
            if year - 100 < born <= year:
                entities.append(Entity(identity, EntityKind.TOWN, date(born),
                                       where(self.mesh, node), Origin.GENERATED, 0.3, 0.0, {}, ()))
        if year == 100:
            for k, identity in enumerate(self.kingdoms):
                entities.append(Entity(identity, EntityKind.KINGDOM, date(10),
                                       where(self.mesh, self.hearts[k]), Origin.GENERATED, 0.6,
                                       0.0, {}, ()))
            fort = where(self.mesh, self.fort)
            assert fort.cell is not None
            entities.append(Entity(generated("stronghold", 60, fort.cell), EntityKind.STRONGHOLD,
                                   date(60), fort, Origin.GENERATED, 0.3, 0.0, {}, ()))
        if year == 200:
            entities.append(Entity(self.league, EntityKind.LEAGUE, date(150),
                                   where(self.mesh, self.hearts[2]), Origin.GENERATED, 0.5, 0.0,
                                   {}, ()))
            target = where(self.mesh, self.towns[1][0])
            assert target.cell is not None
            events.append(Event(
                generated("event", 200, target.cell), EventKind.RAID, date(self.raid_year), None,
                target, (Participant(self.kingdoms[2], "attacker"),
                         Participant(self.kingdoms[1], "defender")),
                (), None, (), Origin.GENERATED, 0.4, 0.0))
        return Century(self.snapshot(year), tuple(entities), tuple(events), (), {"test": "t@1"})


def scenario(*, people: bool) -> bytes:
    faith = FaithEntry(Identity("faith", "sun"), 100, Point(-90.0, 30.0), None, 1.0, 100.0,
                       0.2, 3, 0.3, 0.3, 40.0, 400.0, 0.5)
    # Without people: a race with none (a scenario with no race gets the default people).
    races = (Race(Identity("race", "folk"),
                  peoples=(PeopleEntry(Identity("people", "folk"),
                                       sounds=Identity("sounds", "river")),) if people else ()),)
    return encode_scenario(Scenario(planet="planet", seed=SEED, races=races, faiths=(faith,)))


def write(world: World, folder: Path, *, people: bool) -> Path:
    writer = BuildWriter(folder, planet_sha256="b" * 64, seed=SEED,
                         resolved=scenario(people=people), parent=None, runtime={})
    for year in (100, 200):
        writer.write_century(world.century(year))
    return writer.publish(lambda: None)


@pytest.fixture(scope="module")
def world() -> World:
    return World()


@pytest.fixture(scope="module")
def planet(world: World) -> OverlayPlanet:
    return OverlayPlanet.of(world.mesh.xyz, world.mesh.triangles, world.mesh.area_m2,
                            world.land, RADIUS_M / 1000)


@pytest.fixture(scope="module")
def built(world: World, tmp_path_factory: pytest.TempPathFactory) -> Path:
    return write(world, tmp_path_factory.mktemp("history") / "small.history", people=True)


@pytest.fixture(scope="module")
def source(built: Path, planet: OverlayPlanet) -> HistoryOverlays:
    return HistoryOverlays(built, planet)


def test_a_year_is_drawn_from_the_century_it_falls_in(source: HistoryOverlays) -> None:
    assert source.years == (1, 200)
    assert [source.century_of(y) for y in (1, 100, 101, 150, 200, 900)] == [
        100, 100, 200, 200, 200, 200]


def test_every_registered_history_layer_is_fed(source: HistoryOverlays) -> None:
    found = source.overlays(200)
    assert set(found.layers) == set(LAYERS)
    for name, overlay in found.layers.items():
        kind = OVERLAY_BY_ID[name].kind
        expected = {"areas": Areas, "lines": Lines, "points": Points, "labels": Labels}[kind]
        assert isinstance(overlay, expected), name
    assert set(found.missing) == {"marches", "raids"}  # the ways are not stored


def test_kingdoms_are_the_kingdom_of_every_place_and_neighbours_differ(
        source: HistoryOverlays, world: World, planet: OverlayPlanet) -> None:
    kingdoms = source.overlays(200).layers["kingdoms"]
    assert isinstance(kingdoms, Areas)
    assert np.array_equal(kingdoms.region, world.kingdom)
    assert kingdoms.ids == tuple(str(k) for k in world.kingdoms)
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):  # sectors touch around the pole
        assert tuple(kingdoms.fill[a, :3]) != tuple(kingdoms.fill[b, :3])
    # Borders run between kingdoms and against unruled land, never along the coast.
    assert kingdoms.outline.count > 0
    empires = source.overlays(200).layers["empires"]
    assert isinstance(empires, Areas)
    assert empires.ids == (str(world.kingdoms[0]),)
    assert set(np.unique(empires.region).tolist()) == {-1, 0}
    assert (empires.region[world.kingdom == 1] == 0).all()
    leagues = source.overlays(200).layers["leagues"]
    assert isinstance(leagues, Areas)
    assert set(np.flatnonzero(leagues.region == 0).tolist()) == set(
        np.flatnonzero(np.isin(world.kingdom, [2, 3])).tolist())
    assert leagues.outline.dashed.all()


def test_towns_show_from_the_year_they_were_founded(source: HistoryOverlays, world: World
                                                    ) -> None:
    def towns(year: int) -> set[str]:
        points = source.overlays(year).layers["towns"]
        assert isinstance(points, Points)
        return set(points.ids)

    late = str(world.towns[4][1])
    assert late not in towns(170) and late in towns(180)
    assert {str(t[1]) for t in world.towns[:4]} <= towns(170)
    capitals = source.overlays(200).layers["capitals"]
    assert isinstance(capitals, Points)
    assert set(capitals.ids) == {str(t[1]) for t in world.towns[:4]}
    assert capitals.keep.all()
    assert capitals.radius[capitals.ids.index(str(world.towns[0][1]))] > capitals.radius.min()


def test_names_are_looked_up_by_identity_for_the_year(source: HistoryOverlays) -> None:
    found = source.overlays(200)
    names = found.layers["names"]
    towns = found.layers["towns"]
    assert isinstance(names, Labels) and isinstance(towns, Points)
    assert all(towns.names)
    by_id = {(i, layer): text for i, layer, text in zip(names.ids, names.of_layer, names.text,
                                                        strict=True)}
    for identity, name in zip(towns.ids, towns.names, strict=True):
        assert by_id[(identity, "towns")] == name
    kingdoms = found.layers["kingdoms"]
    assert isinstance(kingdoms, Areas)
    for identity, name in zip(kingdoms.ids, kingdoms.names, strict=True):
        assert by_id[(identity, "kingdoms")] == name.upper()
    assert found.layers["faiths"].names == (by_id[("faith-sun", "faiths")],)  # type: ignore[union-attr]


def test_a_scenario_without_peoples_is_named_as_its_pages_are(
        world: World, planet: OverlayPlanet, tmp_path: Path) -> None:
    # A race listed without peoples has none to name things: the map refuses as pages do.
    path = write(world, tmp_path / "nameless.history", people=False)
    with pytest.raises(PageError, match="no people"):
        HistoryOverlays(path, planet).overlays(200)


def test_a_build_feeds_every_history_layer_and_says_which_year(
        source: HistoryOverlays) -> None:
    assert source.layer_ids == LAYERS
    assert source.caption(150) == (f"History {source.name}, year 150 (the state at the end "
                                   "of century 200).")


def test_roads_relations_strongholds_and_events(source: HistoryOverlays, world: World) -> None:
    found = source.overlays(200)
    roads = found.layers["roads"]
    assert isinstance(roads, Lines)
    assert roads.count == 2 and roads.dashed.tolist() == [False, True]
    assert roads.min_scale[0] < roads.min_scale[1]  # the great road shows first
    relations = found.layers["relations"]
    assert isinstance(relations, Lines)
    # Rival crowns 0 and 2, allied crowns 2 and 3, client 1 of 0.
    assert relations.count == 3
    strongholds = found.layers["strongholds"]
    assert isinstance(strongholds, Points) and strongholds.count == 1
    assert strongholds.ids[0].startswith("stronghold-")
    raids = found.layers["raids"]
    assert isinstance(raids, Points)
    assert raids.count == 1
    early = source.overlays(world.raid_year - 1).layers["raids"]
    assert isinstance(early, Points) and early.count == 0


def test_a_planet_it_was_not_built_on_is_refused(built: Path, world: World) -> None:
    other = build_mesh(3000, RADIUS_M, seed=12)
    with pytest.raises(ValueError, match="another planet"):
        HistoryOverlays(built, OverlayPlanet.of(other.xyz, other.triangles, other.area_m2,
                                                world.land, RADIUS_M / 1000))
    smaller = build_mesh(2000, RADIUS_M, seed=11)
    with pytest.raises(ValueError, match="mesh nodes"):
        HistoryOverlays(built, OverlayPlanet.of(smaller.xyz, smaller.triangles,
                                                smaller.area_m2, np.ones(2000, bool),
                                                RADIUS_M / 1000))


def test_the_layers_export_and_draw_alike_every_time(
        source: HistoryOverlays, tmp_path: Path) -> None:
    found = source.overlays(200)
    layers = list(found.layers.items())
    read = read_geojson(write_geojson(tmp_path / "year.geojson", layers))
    # A layer with nothing to show writes no feature.
    assert set(read) == {name for name, overlay in layers
                         if (overlay.rings.count if isinstance(overlay, Areas) else overlay.count)}
    frame = projection_frame(MapProjection("globe", 0.0, 50.0), (400, 400), RADIUS_M / 1000)
    base = Image.new("RGB", (400, 400), (200, 200, 200))
    first, drawn = draw_overlays(base, frame, layers)
    again, _ = draw_overlays(base, frame, layers)
    pixels: NDArray[Any] = np.asarray(first)
    assert np.array_equal(pixels, np.asarray(again))
    assert drawn.labels and drawn.point_count["capitals"] == 4
