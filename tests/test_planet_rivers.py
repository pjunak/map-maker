# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Drawn river courses on the planet and its regional maps (ADR-0183)."""

import json
import re
from collections.abc import Sequence
from dataclasses import replace
from hashlib import sha256
from itertools import pairwise
from pathlib import Path

import numpy as np
import pytest
from scipy.spatial import KDTree

from benchmarks.planet.sample_geology import sample_recipe
from benchmarks.planet.synthetic_world import WorldSpec, build_world
from map_maker.terrain.adapters.planet_build import river_features
from map_maker.terrain.adapters.planet_load import read_planet_parent
from map_maker.terrain.adapters.planet_region import (
    ROUTE_PAD,
    course_carve,
    window_hydrology,
    window_lake_sites,
)
from map_maker.terrain.adapters.world_geology import write_geology
from map_maker.terrain.application.planet import build_planet
from map_maker.terrain.application.planet_region import ensure_level_tiles, region_window
from map_maker.terrain.application.world import open_world
from map_maker.terrain.domain.planet import PlanetSettings, RegionalSettings
from map_maker.terrain.domain.world_geology import WorldGeologyRecipe, blank_geology
from map_maker.terrain.domain.world_structures import DrawnRiver
from map_maker.terrain.pipeline import planet_ground as planet_module
from map_maker.terrain.pipeline.planet import PlanetResult, generate_planet
from map_maker.terrain.pipeline.planet_coast import coastline, level_finest_m
from map_maker.terrain.pipeline.planet_courses import (
    Courses,
    course_sequences,
    densify,
    place_courses,
    resolve_courses,
)
from map_maker.terrain.pipeline.planet_evolution import calibrated_relief
from map_maker.terrain.pipeline.planet_forcing import (
    coast_distance,
    geology_regions,
    land_on_mesh,
    measure_regions,
)
from map_maker.terrain.pipeline.planet_grid import WorldGrid
from map_maker.terrain.pipeline.planet_levels import level_parent, level_parent_radius
from map_maker.terrain.pipeline.planet_mesh import build_mesh
from map_maker.terrain.pipeline.planet_metrics import non_descending_receivers
from map_maker.terrain.pipeline.planet_patch import Region, world_patch
from map_maker.terrain.pipeline.planet_regional import (
    LAKE_CORE_COVER,
    RegionalParent,
    RegionalResult,
    enrich,
    region_courses,
)
from map_maker.terrain.pipeline.planet_tiles import ReliefWarp, TileGrid
from map_maker.terrain.pipeline.world import WorldMap

ROOT = Path(__file__).resolve().parents[1]
FOUR_SHORES = ROOT / "examples/world/four-shores.world.json"
SETTINGS = PlanetSettings(nodes=20_000, duration_myr=6.0, step_kyr=250.0, climate_passes=0)
# Three courses drawn on the synthetic world against its natural drainage: from far
# inland to a coast in the direction opposite to the natural river from the source,
# bent through a waypoint (the 2026-11-24 trials). Course 2 crosses a rising belt.
# Course 1's source moved for relief v69, when the undrawn water from (0.3777, -43.2893)
# came to run along the course: it is the land node nearest the old source (419 km away)
# whose undrawn water never comes within a mesh spacing of the new line (1.7 spacings).
COURSES = (
    ((-4.0078, -41.3637), (10.3781, -34.4431), (22.5510, -28.8426)),
    ((84.9055, -48.8614), (69.7000, -43.8132), (62.2611, -33.7293)),
    ((-123.3487, -3.5108), (-132.4291, 2.6701), (-137.8731, 12.2359)),
)


def _unit(lon: float, lat: float) -> np.ndarray:
    lo, la = np.radians(lon), np.radians(lat)
    return np.array([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])


def _lonlat(v: np.ndarray) -> tuple[float, float]:
    v = v / np.linalg.norm(v)
    return float(np.degrees(np.arctan2(v[1], v[0]))), float(np.degrees(np.arcsin(v[2])))


def _river(world: WorldMap, key: str, lonlat: Sequence[tuple[float, float]],
           to_sea: bool = True) -> DrawnRiver:
    """A river through ``lonlat``; ``to_sea`` runs its last leg on into the sea, by the
    first half degree that reaches it."""
    if to_sea:
        a, b = _unit(*lonlat[-2]), _unit(*lonlat[-1])
        ahead = b - (b @ a) * a
        ahead /= np.linalg.norm(ahead)
        return _accepted(world, [
            (_river(world, key, (*lonlat, _lonlat(b + np.radians(d) * ahead)), False),)
            for d in np.arange(0.5, 6.01, 0.5)
        ])[0]
    points = list(lonlat)
    frame = world.project.frame
    source = [frame.lonlat_to_source(points[0])]
    for lon, lat in points[1:]:
        x, y = frame.lonlat_to_source((lon, lat))
        while x - source[-1][0] > frame.width / 2:
            x -= frame.width
        while source[-1][0] - x > frame.width / 2:
            x += frame.width
        source.append((x, y))
    return DrawnRiver(f"river-{key}", key.title(), tuple(source))


def _recipe(world: WorldMap, rivers: tuple[DrawnRiver, ...]) -> WorldGeologyRecipe:
    return replace(blank_geology(world.project), rivers=rivers)


def _accepted(
    world: WorldMap, candidates: Sequence[tuple[DrawnRiver, ...]]
) -> tuple[DrawnRiver, ...]:
    """The first set of rivers the world accepts."""
    for rivers in candidates:
        try:
            resolve_courses(world, _recipe(world, rivers))
        except ValueError:
            continue
        return rivers
    raise AssertionError("no candidate lies on land")


def _tributary(world: WorldMap) -> DrawnRiver:
    """A tributary from 640 km aside to the middle of course 1's first leg."""
    a, b = _unit(*COURSES[0][0]), _unit(*COURSES[0][1])
    mid = (a + b) / np.linalg.norm(a + b)
    side = np.cross(mid, b - a)
    side /= np.linalg.norm(side)
    candidates = [
        (_river(world, "tributary", (_lonlat(np.cos(0.1) * mid + np.sin(0.1) * sign * side),
                                     _lonlat(mid)), to_sea=False),)
        for sign in (1.0, -1.0)
    ]
    rivers = _courses(world)
    return _accepted(world, [(*rivers, *c) for c in candidates])[-1]


def _beside(world: WorldMap, km: float) -> tuple[DrawnRiver, DrawnRiver]:
    """Course 1 and a course ``km`` beside it all along."""
    first = _river(world, "first", COURSES[0])
    points = [_unit(*p) for p in COURSES[0]]
    candidates: list[tuple[DrawnRiver, ...]] = []
    for sign in (1.0, -1.0):
        moved = []
        for k, v in enumerate(points):
            ahead = points[min(k + 1, len(points) - 1)] - points[max(k - 1, 0)]
            side = np.cross(v, ahead)
            side /= np.linalg.norm(side)
            moved.append(_lonlat(v + sign * km / world.project.frame.radius_km * side))
        candidates.append((first, _river(world, "second", moved)))
    found = _accepted(world, candidates)
    return found[0], found[1]


def _courses(world: WorldMap) -> tuple[DrawnRiver, ...]:
    return tuple(_river(world, f"course-{k + 1}", c) for k, c in enumerate(COURSES))


@pytest.fixture(scope="module")
def world(tmp_path_factory: pytest.TempPathFactory) -> WorldMap:
    folder = tmp_path_factory.mktemp("w")
    return open_world(build_world(WorldSpec(seed=7, columns=512), folder, "w"))


@pytest.fixture(scope="module")
def plain(world: WorldMap) -> PlanetResult:
    return generate_planet(world, SETTINGS, blank_geology(world.project))


@pytest.fixture(scope="module")
def drawn(world: WorldMap) -> PlanetResult:
    return generate_planet(world, SETTINGS, _recipe(world, (*_courses(world), _tributary(world))))


def _report(result: PlanetResult) -> dict[str, dict[str, object]]:
    structures = result.metrics["structures"]
    assert isinstance(structures, dict)
    return {r["name"]: r for r in structures["rivers"]}  # pyright: ignore[reportUnknownVariableType]


def _invariants(result: PlanetResult, plain: PlanetResult) -> None:
    assert result.metrics["non_descending_receivers"] == 0
    assert np.array_equal(result.land, plain.land)
    assert np.all(result.elevation_m[result.land] >= 1.0)
    assert np.all(result.elevation_m[~result.land] < 0.0)


# The planet's final routing follows a course within one mesh spacing over its whole
# length in every trial at 20,000-80,000 nodes (1.00). The assertion leaves 5 % for
# the drawn line's last stretch, where the river may reach the sea a node aside of it.
FOLLOWED = 0.95


def test_courses_against_the_drainage_are_followed_by_the_final_routing(
    drawn: PlanetResult, plain: PlanetResult
) -> None:
    _invariants(drawn, plain)
    report = _report(drawn)
    spacing_km = drawn.mesh.spacing_m / 1e3
    for k in range(3):
        entry = report[f"Course-{k + 1}"]
        assert entry["enforced"] is True
        assert entry["honoured"] is True and entry["not_honoured_because"] is None
        assert float(entry["followed_share"]) >= FOLLOWED  # pyright: ignore[reportArgumentType]
        # The mouth within two mesh spacings of where the drawn line reaches the sea.
        assert float(entry["mouth_distance_km"]) <= 2 * spacing_km  # pyright: ignore[reportArgumentType]
    # Without the rule the same lines are not rivers of the planet: the water from each
    # source runs another way at once and never comes back onto its course, and the
    # planet's routing follows less than half of the courses' links. Course 1's lower
    # half is a natural river (0.47 of its links followed before relief v61, 0.53 since,
    # 0.55 from its v69 source), so the share is taken over all three.
    assert drawn.courses is not None
    receiver = plain.flow.receiver
    followed = []
    for path in drawn.courses.paths[:3]:
        from_source = _trace(receiver, int(path[0]))
        assert np.isin(from_source[1:], path).sum() == 0
        followed.append(receiver[path[:-2]] == path[1:-1])
    assert np.mean(np.concatenate(followed)) < 0.5


def test_a_course_across_a_rising_belt_cuts_a_gorge(
    drawn: PlanetResult, plain: PlanetResult
) -> None:
    assert drawn.courses is not None
    path = drawn.courses.paths[drawn.courses.names.index("Course-2")][:-1]
    belt = float(plain.elevation_m[path].max())
    assert belt > 1000.0
    assert float(drawn.elevation_m[path].max()) < belt / 2
    assert float(_report(drawn)["Course-2"]["deepest_cut_m"]) > 200.0  # pyright: ignore[reportArgumentType]


def test_a_tributary_drains_into_its_trunk(drawn: PlanetResult) -> None:
    entry = _report(drawn)["Tributary"]
    assert entry["ends_on"] == "river-course-1"
    assert entry["enforced"] is True and entry["honoured"] is True
    assert float(entry["followed_share"]) >= FOLLOWED  # pyright: ignore[reportArgumentType]
    assert drawn.courses is not None
    k = drawn.courses.names.index("Tributary")
    trunk = drawn.courses.paths[drawn.courses.names.index("Course-1")]
    path = drawn.courses.paths[k]
    assert path[-1] in trunk
    # Its last node drains into the trunk, not beside it.
    node = int(path[-2])
    assert drawn.flow.receiver[node] in trunk or drawn.flow.receiver[node] == path[-1]


def test_courses_are_followed_on_a_finer_mesh(world: WorldMap) -> None:
    settings = replace(SETTINGS, nodes=40_000)
    result = generate_planet(world, settings, _recipe(world, _courses(world)))
    assert result.metrics["non_descending_receivers"] == 0
    for entry in _report(result).values():
        assert entry["enforced"] is True and entry["honoured"] is True
        assert float(entry["followed_share"]) >= FOLLOWED  # pyright: ignore[reportArgumentType]


def test_drawn_rivers_are_deterministic(world: WorldMap, drawn: PlanetResult) -> None:
    again = generate_planet(world, SETTINGS, _recipe(world, (*_courses(world), _tributary(world))))
    assert np.array_equal(drawn.elevation_m, again.elevation_m)
    assert np.array_equal(drawn.flow.receiver, again.flow.receiver)
    assert drawn.metrics["structures"] == again.metrics["structures"]


def test_the_report_names_what_each_course_did(drawn: PlanetResult) -> None:
    for entry in _report(drawn).values():
        assert set(entry) >= {
            "id", "name", "ends_on", "enforced", "not_enforced_because", "needs_nodes",
            "coarser_meshes", "followed_share", "mouth_area_km2", "mouth_discharge_m3_s",
            "mouth_distance_km", "deepest_cut_m", "message",
        }
        assert float(entry["mouth_area_km2"]) > 0  # pyright: ignore[reportArgumentType]
        assert "enforced at this size" in str(entry["message"])
    # A trunk drawn across the grain gathers the drainage it crosses.
    report = _report(drawn)
    assert float(report["Course-1"]["mouth_area_km2"]) > float(  # pyright: ignore[reportArgumentType]
        report["Tributary"]["mouth_area_km2"]  # pyright: ignore[reportArgumentType]
    )


def test_a_mesh_too_coarse_for_two_close_courses_skips_the_later_and_says_so(
    world: WorldMap,
) -> None:
    # A course 400 km beside course 1: under three spacings of a 20,000-node mesh
    # (160 km), over three of a 40,000-node one (113 km).
    frame = world.project.frame
    first, second = _beside(world, 400.0)
    recipe = _recipe(world, (first, second))
    drawn = resolve_courses(world, recipe)
    coarse = build_mesh(20_000, frame.radius_km * 1000, 1)
    land = land_on_mesh(world, coarse)
    placed = place_courses(drawn, coarse, land, coast_distance(coarse, land))
    assert placed.courses.enforced == (True, False)
    limit = placed.limits[1]
    assert limit is not None and "comes within" in limit.reason
    assert 20_000 < limit.needs_nodes <= 40_000
    fine = build_mesh(40_000, frame.radius_km * 1000, 1)
    land = land_on_mesh(world, fine)
    assert place_courses(drawn, fine, land, coast_distance(fine, land)).courses.enforced == (
        True, True,
    )
    # A build on the coarse mesh carries on without it and reports the size it needs.
    result = generate_planet(world, SETTINGS, recipe)
    entry = _report(result)["Second"]
    assert entry["enforced"] is False and entry["needs_nodes"] == limit.needs_nodes
    assert "is not enforced at this size" in str(entry["message"])
    assert entry["honoured"] is False
    assert str(entry["not_honoured_because"]).startswith(
        f"it is not enforced at this size ({limit.reason}; it needs 30,000 nodes"
    )
    assert result.metrics["non_descending_receivers"] == 0


def test_coarser_meshes_skip_what_they_cannot_tell_apart_and_the_final_mesh_holds_it(
    world: WorldMap, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A scaled-down stand-in for the 800k coupling mesh before a finer final one.
    monkeypatch.setattr(planet_module, "COUPLING_NODES", 20_000)
    rivers = _beside(world, 400.0)
    settings = replace(SETTINGS, nodes=40_000, climate_passes=1)
    result = generate_planet(world, settings, _recipe(world, rivers))
    second = _report(result)["Second"]
    assert second["coarser_meshes"] == [{"nodes": 20_000, "enforced": False}]
    assert second["enforced"] is True and second["honoured"] is True
    assert float(second["followed_share"]) >= FOLLOWED  # pyright: ignore[reportArgumentType]
    assert result.metrics["non_descending_receivers"] == 0


def test_province_calibration_leaves_out_the_courses(world: WorldMap, tmp_path: Path) -> None:
    path = build_world(WorldSpec(seed=7, columns=512), tmp_path, "w")
    recipe = sample_recipe(path)
    mesh = build_mesh(20_000, world.project.frame.radius_km * 1000, 2)
    land = land_on_mesh(world, mesh)
    coast = coast_distance(mesh, land)
    regions = geology_regions(world, recipe, mesh, land)
    drawn = resolve_courses(world, _recipe(world, _courses(world)))
    placed = place_courses(drawn, mesh, land, coast)
    held = placed.courses.held(mesh.size)
    assert held is not None
    relief = calibrated_relief(
        mesh, land, coast, regions, np.ones(mesh.size), seed=1, highland_seed=2,
        erodibility=4e-6, steps=20,
        step_yr=2.5e5, area_exponent=0.45, process_area_m2=1e10, iterations=1, courses=held,
    )
    measured = tuple(r.measured_m for r in relief.iterations[-1])
    assert measured == measure_regions(relief.run.elevation, regions, held.on_course)
    crossed = [
        k for k in range(len(regions.intents))
        if regions.intents[k] is not None and np.any(held.on_course & (regions.region == k))
    ]
    assert crossed
    with_gorges = measure_regions(relief.run.elevation, regions)
    assert any(with_gorges[k] != measured[k] for k in crossed)


# Refusals, on the four-shores example, before any heavy work and writing nothing.

REFUSALS = {
    "at sea": (((300.0, 100.0), (180.0, 90.0), (200.0, 115.0)), "a river must start on land."),
    "crossing the sea": (
        ((100.0, 60.0), (150.0, 140.0), (240.0, 150.0), (260.0, 160.0)),
        "a river must run on land to its mouth; it crosses the sea near",
    ),
    "no mouth": (
        ((60.0, 60.0), (100.0, 60.0)),
        "a river must end in the sea, in a drawn lake or on another river.",
    ),
    "itself": (
        ((60.0, 60.0), (120.0, 60.0), (120.0, 90.0), (90.0, 50.0), (90.0, 20.0)),
        "a river may not cross itself.",
    ),
}


@pytest.mark.parametrize("case", list(REFUSALS))
def test_courses_the_world_cannot_hold_are_refused_before_any_work(
    case: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from geology_structures import example_recipe

    vertices, message = REFUSALS[case]
    recipe = replace(example_recipe(), rivers=(DrawnRiver("river-bad", "Bad", vertices),))
    _refused(recipe, f"Bad: {message}", tmp_path, monkeypatch)


def test_crossing_courses_are_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from geology_structures import example_recipe

    one = DrawnRiver("river-one", "One", ((60.0, 60.0), (110.0, 70.0), (110.0, 30.0)))
    two = DrawnRiver("river-two", "Two", ((70.0, 85.0), (100.0, 50.0), (100.0, 20.0)))
    recipe = replace(example_recipe(), rivers=(one, two))
    _refused(recipe, "One and Two cross; a river may only end on another.", tmp_path, monkeypatch)


def _refused(
    recipe: WorldGeologyRecipe, message: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "rivers.geology.json"
    write_geology(recipe, path, None)
    destination = tmp_path / "build"

    def no_work(*_args: object, **_kwargs: object) -> None:
        raise AssertionError("the build started")

    monkeypatch.setattr(planet_module, "build_mesh", no_work)
    with pytest.raises(ValueError, match=re.escape(message)):
        build_planet(FOUR_SHORES, destination, path, SETTINGS)
    assert not destination.exists() and sorted(tmp_path.iterdir()) == [path]


# Maps, builds and regional maps.


def test_drawn_courses_are_drawn_whatever_the_threshold(drawn: PlanetResult) -> None:
    features = river_features(drawn, 1e12)["features"]
    assert isinstance(features, list) and features
    assert all(f["properties"]["authored"] for f in features)  # pyright: ignore[reportIndexIssue]


# Regional maps hold the courses as the planet does (ADR-0183, revision 2026-11-25).
# Tiles of 20 km on a 400 km patch and windows of three levels (30, 10 and 3 km) keep the
# tests cheap; the 80,000-node trial at 5 km is in the research report.
TILE_KM = 20.0
LEVELS = (
    RegionalSettings(
        spacing_km=30, process_area_km2=3_000, calibration_iterations=1, tile_km=1500,
        halo_km=200,
    ),
    RegionalSettings(
        spacing_km=10, process_area_km2=300, calibration_iterations=2, tile_km=300,
        halo_km=60,
    ),
    RegionalSettings(
        spacing_km=3, process_area_km2=30, calibration_iterations=1, tile_km=90,
        halo_km=20,
    ),
)
# Every share measured so far was 1.00; the rest allows a stretch near the patch's rim.
KEPT = 0.95


def _tile(parent: RegionalParent, node: int, mesh_radius_m: float) -> tuple[RegionalResult, Region]:
    lon, lat = _lonlat(parent.mesh.xyz[node])
    region = world_patch(lon, lat, 400.0, TILE_KM, mesh_radius_m, 1)
    return enrich(parent, region, process_area_km2=600.0, iterations=3, seed=1), region


def _tile_fixed(parent: RegionalParent, region: Region, result: RegionalResult) -> np.ndarray:
    """Sea, rim and lake nodes of a tile: where routing ends or crosses fixed water."""
    cover, _, _ = parent.lakes_at(region.mesh.xyz, level_finest_m(region.spacing_m))
    return ~result.land | region.boundary | (result.land & (cover > LAKE_CORE_COVER))


def _links(
    result: PlanetResult, path: np.ndarray, centre: np.ndarray, radius_m: float
) -> np.ndarray:
    """The parent's course links 1 km apart, within ``radius_m`` of ``centre``."""
    from map_maker.terrain.pipeline.planet_courses import densify

    mesh = result.mesh
    links = densify(mesh.xyz[path], 1e3 / mesh.radius_m)
    return links[np.arccos(np.clip(links @ centre, -1, 1)) * mesh.radius_m <= radius_m]


def _trace(receiver: np.ndarray, start: int) -> np.ndarray:
    out = [start]
    for _ in range(len(receiver)):
        if receiver[out[-1]] < 0:
            break
        out.append(int(receiver[out[-1]]))
    return np.array(out)


def _kept(river_xyz: np.ndarray, links: np.ndarray, within_m: float, radius_m: float) -> float:
    """Share of the course links within ``within_m`` of the traced river."""
    return float(np.mean(np.asarray(KDTree(river_xyz).query(links)[0]) * radius_m <= within_m))


def _held_in_tile(
    parent: RegionalParent, result: PlanetResult, path: np.ndarray, node: int,
    *, past_lakes: bool = False,
) -> tuple[float, int, RegionalResult]:
    """Share of the course kept in a tile about ``node``, and its non-descending receivers.

    The river is traced from the course's own tile node nearest the first link (as the
    build's courses place it, also for a parent without them). With ``past_lakes``,
    links within two spacings of a lake's water are left out: a river crosses a lake to
    its outlet, not along the drawn line.
    """
    radius_m = result.mesh.radius_m
    tile, region = _tile(parent, node, radius_m)
    fixed = _tile_fixed(parent, region, tile)
    links = _links(result, path, result.mesh.xyz[node], 0.85 * region.radius_m)
    held = region_courses(replace(parent, courses=result.courses), region, fixed)
    assert held is not None and len(links) > 100
    own = np.flatnonzero(held.on_course)
    first = int(own[np.argmin(np.linalg.norm(region.mesh.xyz[own] - links[0], axis=1))])
    if past_lakes:
        water = fixed & tile.land & ~region.boundary
        assert water.any()
        near = np.asarray(KDTree(region.mesh.xyz[water]).query(links)[0]) * radius_m
        links = links[near > 2 * TILE_KM * 1e3]
    flow = tile.run.flow
    river = _trace(flow.receiver, first)
    share = _kept(region.mesh.xyz[river], links, 2 * TILE_KM * 1e3, radius_m)
    return share, non_descending_receivers(flow.filled, flow.receiver, fixed), tile


def _crossing(result: PlanetResult, path: np.ndarray) -> int:
    """Where course 2 crosses its belt: the first node, from the source, within 1 % of
    the course's greatest uplift. The belt's top is two nodes wide at equal uplift
    (0.966 mm/yr with relief v69), so the greatest alone turns on rounding; at the
    second node the undrawn river runs along the course anyway."""
    uplift = result.forcing.steady_uplift[path[:-1]]
    return int(path[:-1][np.flatnonzero(uplift >= 0.99 * uplift.max())[0]])


def test_tiles_hold_a_course_across_a_belt_at_its_head_and_on_a_plain(
    drawn: PlanetResult,
) -> None:
    assert drawn.courses is not None
    names = list(drawn.courses.names)
    belt = drawn.courses.paths[names.index("Course-2")]
    head = drawn.courses.paths[names.index("Course-1")]
    crossing = _crossing(drawn, belt)
    parent = RegionalParent.tiles_from(drawn)
    for path, node in ((belt, crossing), (head, int(head[0])), (head, int(head[len(head) // 2]))):
        share, rising, _ = _held_in_tile(parent, drawn, path, node)
        assert share >= KEPT
        assert rising == 0
    # Without the rule a tile does not keep the course across the belt.
    share, _, _ = _held_in_tile(replace(parent, courses=None), drawn, belt, crossing)
    assert share < 0.5


def _course_heights(
    result: PlanetResult, path: np.ndarray, points: np.ndarray
) -> np.ndarray:
    """The planet's course height at ``points``: linear along the course's links."""
    from map_maker.terrain.pipeline.planet_courses import densify

    mesh = result.mesh
    height, links = [], []
    for a, b in pairwise(path):
        piece = densify(mesh.xyz[[a, b]], 1e3 / mesh.radius_m)[:-1]
        t = np.linspace(0.0, 1.0, len(piece) + 1)[:-1]
        links.append(piece)
        height.append((1 - t) * result.lakes.surface_m[a] + t * result.lakes.surface_m[b])
    index = np.asarray(KDTree(np.vstack(links)).query(points)[1])
    return np.concatenate(height)[index]


@pytest.fixture(scope="module")
def low_reaches(drawn: PlanetResult) -> dict[str, tuple[np.ndarray, int]]:
    """Per course: how far a tile's course on its low reach lies below the planet's
    course (m, per course node of the tile), and the tile's non-descending receivers."""
    assert drawn.courses is not None
    names = list(drawn.courses.names)
    parent = RegionalParent.tiles_from(drawn)
    radius_m = drawn.mesh.radius_m
    out: dict[str, tuple[np.ndarray, int]] = {}
    for name in ("Course-1", "Course-2"):
        k = names.index(name)
        path = drawn.courses.paths[k][: drawn.courses.drawn_nodes[k]]
        node = int(path[(3 * len(path)) // 4])
        region = world_patch(*_lonlat(drawn.mesh.xyz[node]), 400.0, 10.0, radius_m, 1)
        tile = enrich(parent, region, process_area_km2=600.0, iterations=1, seed=1)
        fixed = _tile_fixed(parent, region, tile)
        held = region_courses(parent, region, fixed)
        assert held is not None
        inside = np.arccos(np.clip(region.mesh.xyz @ drawn.mesh.xyz[node], -1, 1)) * (
            radius_m
        ) <= 0.85 * region.radius_m
        nodes = np.flatnonzero(held.on_course & inside & tile.land)
        assert len(nodes) > 50
        below = _course_heights(drawn, path, region.mesh.xyz[nodes]) - tile.elevation_m[nodes]
        flow = tile.run.flow
        out[name] = below, non_descending_receivers(flow.filled, flow.receiver, fixed)
    return out


def test_a_tile_holds_a_course_on_a_low_reach_as_high_as_the_planet(
    low_reaches: dict[str, tuple[np.ndarray, int]],
) -> None:
    # Each held node stood 0.5 m below the one before, whatever the spacing, so a 10 km
    # tile made a course fall at least 0.05 m/km, faster than the planet's lowland
    # reaches: tiles cut low reaches tens of metres below the planet's course, down to
    # the 1 m land floor. A tile's course now falls no faster than the planet's.
    # Course-2's low reach stood a median 37 m and up to 81 m below the planet's course
    # before, 20 and 39 m after; Course-1's 1 and 4 m, -3 and 1 m after. On the parent of
    # relief v61 the medians are 25 and -8 m; Course-2's largest is the next test's.
    for below, rising in low_reaches.values():
        assert float(np.median(below)) < 30.0
        assert rising == 0
    assert float(low_reaches["Course-1"][0].max()) < 60.0


@pytest.mark.xfail(
    strict=True,
    reason="accepted for now: where a big river enters a tile its drawn course is cut "
    "to the lowest start downstream (66 m below the planet's course on relief v61's "
    "parent, 57 m on v60's)",
)
def test_a_tile_course_enters_a_low_reach_within_60_m_of_the_planet(
    low_reaches: dict[str, tuple[np.ndarray, int]],
) -> None:
    # The largest gap sits at the tile's upstream entry, not along the reach: the tile's
    # erosion grades the entering river's stretch to the lowest starting level
    # downstream, where the smooth sample of a basin plain dips toward a low corner of
    # its triangle, and the hold carries that level on. A floor at the planet's course
    # line brings it to 35 m but lets a level-2 window lose the course.
    assert float(low_reaches["Course-2"][0].max()) < 60.0


def test_a_tile_keeps_a_course_whose_banks_drain_elsewhere(drawn: PlanetResult) -> None:
    # In a tile the ground beside a course can drain to another outlet below the rim
    # node the course leaves by. Held below its lowest bank, the course followed that
    # ground down below its own exit, routing filled it and the river left: 10 km tiles
    # on Course-3 kept 0.83 and 0.91 of it. A tile's stretch now stays above its exit
    # and its banks above it.
    assert drawn.courses is not None
    names = list(drawn.courses.names)
    k = names.index("Course-3")
    full = drawn.courses.paths[k]
    path = full[: drawn.courses.drawn_nodes[k]]
    parent = RegionalParent.tiles_from(drawn)
    radius_m = drawn.mesh.radius_m
    for sixth in (1, 3):
        node = int(path[(sixth * len(path)) // 6])
        region = world_patch(*_lonlat(drawn.mesh.xyz[node]), 400.0, 10.0, radius_m, 1)
        tile = enrich(parent, region, process_area_km2=600.0, iterations=1, seed=1)
        fixed = _tile_fixed(parent, region, tile)
        held = region_courses(parent, region, fixed)
        links = _links(drawn, full, drawn.mesh.xyz[node], 0.85 * region.radius_m)
        assert held is not None and len(links) > 30
        own = np.flatnonzero(held.on_course)
        first = int(own[np.argmin(np.linalg.norm(region.mesh.xyz[own] - links[0], axis=1))])
        flow = tile.run.flow
        river = _trace(flow.receiver, first)
        assert _kept(region.mesh.xyz[river], links, 20e3, radius_m) >= KEPT
        assert non_descending_receivers(flow.filled, flow.receiver, fixed) == 0


def test_a_window_carves_a_course_no_faster_than_the_planet_falls(
    drawn: PlanetResult,
) -> None:
    # A window held each routed course cell 0.1 m below the cell before it: on level-3
    # cells (67 m) a fall of 1.5 m/km, which laid a low reach at the land floor. The
    # fall per cell now scales with the cell size over the planet's spacing.
    assert drawn.courses is not None
    k = list(drawn.courses.names).index("Course-1")
    path = drawn.courses.paths[k][: drawn.courses.drawn_nodes[k]]
    centre = drawn.mesh.xyz[int(path[(3 * len(path)) // 4])]
    parent = RegionalParent.from_result(drawn)
    radius_m = drawn.mesh.radius_m
    cells = WorldGrid.for_pixels(200.0 / 3, radius_m, 1).disc(centre, 8e3)
    elevation = parent.sample(cells.xyz, drawn.lakes.surface_m)
    near = np.arccos(np.clip(cells.xyz @ centre, -1, 1)) * radius_m <= 7e3
    carved, held = course_carve(
        parent, cells, np.where(near, elevation, np.nan), near, cells.xyz
    )
    assert held is not None
    on = np.flatnonzero(held.on_course & near)
    assert len(on) > 100
    planet = _course_heights(drawn, path, cells.xyz[on])
    fall = float(carved[on].max() - carved[on].min())
    # Over these 14 km the planet's course falls well under a metre; 0.1 m per cell
    # carved 26 m.
    assert fall < float(planet.max() - planet.min()) + 1.0 + float(np.ptp(elevation[on]))


def test_a_course_is_walked_across_holes_between_a_graphs_nodes() -> None:
    # A course along the equator over a graph whose nodes leave holes wider than its
    # stated spacing, as a level's world-fixed nodes do (a level-1 tile over Glassmere
    # left a point 1.00 spacings from every node). At one spacing the walk broke at
    # such holes, and each piece before one ran off to the nearest fixed node.
    planet = build_mesh(20_000, 6.371e6, 2)
    graph = build_mesh(2_000, 6.371e6, 3)
    line = densify(np.array([_unit(0.0, 0.0), _unit(30.0, 0.0), _unit(60.0, 0.0)]),
                   planet.spacing_m / planet.radius_m)
    path = np.asarray(KDTree(planet.xyz).query(line)[1], dtype=np.int64)
    path = path[np.r_[True, path[1:] != path[:-1]]]
    courses = Courses(("river-c",), ("C",), (path,), (True,), (len(path) - 1,))
    stated = graph.spacing_m / 2
    near = np.asarray(KDTree(graph.xyz).query(densify(line, 1e3 / planet.radius_m))[0])
    assert near.max() * graph.radius_m > stated  # the line crosses holes
    lon = np.degrees(np.arctan2(graph.xyz[:, 1], graph.xyz[:, 0]))
    fixed = lon > 65.0
    held = course_sequences(courses, planet, graph.ptr, graph.nbr, graph.xyz, stated, fixed)
    assert held is not None and len(held.exits) == 1 and fixed[held.exits[0]]
    assert held.heads[0] == -1


def test_a_tile_holds_a_tributary_into_its_trunk_and_a_course_through_a_lake(
    drawn: PlanetResult,
) -> None:
    assert drawn.courses is not None
    names = list(drawn.courses.names)
    trunk = drawn.courses.paths[names.index("Course-1")]
    tributary = drawn.courses.paths[names.index("Tributary")]
    parent = RegionalParent.tiles_from(drawn)
    # A tributary ends on its trunk's stretch, at least the tile's course step (the
    # planet's scaled by the spacings) above the node it joins.
    confluence = int(tributary[-1])
    share, rising, tile = _held_in_tile(parent, drawn, tributary, confluence)
    assert share >= KEPT and rising == 0
    region = tile.region
    held = region_courses(parent, region, _tile_fixed(parent, region, tile))
    assert held is not None
    joins = [
        c for c in range(len(held.exits))
        if held.exits[c] >= 0 and held.on_course[held.exits[c]]
    ]
    assert len(joins) == 1
    c = joins[0]
    last, exit_ = int(held.nodes[held.starts[c + 1] - 1]), int(held.exits[c])
    assert tile.elevation_m[last] >= tile.elevation_m[exit_] + held.step_m - 1e-9
    assert exit_ in _trace(tile.run.flow.receiver, int(held.nodes[held.starts[c]]))
    # A parent lake on the trunk: the course stops at it and starts again below it.
    k = len(trunk) // 2
    lake = drawn.lakes.lake.copy()
    new = int(lake.max()) + 1
    lake[trunk[k:k + 2]] = new
    level = float(drawn.lakes.surface_m[trunk[k:k + 2]].max())
    lakes = replace(
        parent,
        lake=lake,
        lake_level_m=np.r_[drawn.lakes.level_m, level],
        lake_endorheic=np.r_[drawn.lakes.endorheic, False],
    )
    share, rising, tile = _held_in_tile(lakes, drawn, trunk, int(trunk[k]), past_lakes=True)
    assert share >= KEPT and rising == 0
    fixed = _tile_fixed(lakes, tile.region, tile)
    held = region_courses(lakes, tile.region, fixed)
    assert held is not None
    water = fixed & tile.land & ~tile.region.boundary
    assert np.any(water[held.exits[held.exits >= 0]]) and np.any(water[held.heads[held.heads >= 0]])
    # Below the lake the course starts below the lake's level.
    after = [c for c in range(len(held.heads)) if held.heads[c] >= 0 and water[held.heads[c]]]
    for c in after:
        first = int(held.nodes[held.starts[c]])
        assert tile.elevation_m[first] < tile.elevation_m[held.heads[c]]


def _window_flow(
    planet: RegionalParent, centre: tuple[float, float], radius_km: float, level: int,
    cache: Path,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, int, np.ndarray]:
    """A window's routed cells as ``region_window`` makes them: where each cell shows the
    planet's relief, its receivers, its course cells, non-descending receivers and filled."""
    radius_m = planet.mesh.radius_m
    spacing_m = LEVELS[level - 1].spacing_km * 1e3
    reach_m = radius_km * 1e3 * ROUTE_PAD
    relief = ReliefWarp.for_window(LEVELS, level, planet.settings.seed)
    grid = TileGrid.for_planet(radius_m, LEVELS[level - 1])
    grid, tiles = ensure_level_tiles(
        planet, "p" * 64, cache, level, grid.tiles_near(centre, reach_m + relief.reach_m),
        LEVELS, workers=1,
    )
    parent = planet
    if level > 1:
        coarse = TileGrid.for_planet(radius_m, LEVELS[level - 2])
        warp = ReliefWarp.for_parent(LEVELS, level, planet.settings.seed)
        _, coarse_tiles = ensure_level_tiles(
            planet, "p" * 64, cache, level - 1,
            coarse.tiles_near(
                centre, level_parent_radius(planet, reach_m, LEVELS[level - 2].spacing_km)
                + warp.reach_m,
            ),
            LEVELS, workers=1,
        )
        parent = level_parent(
            planet, coarse, coarse_tiles, centre, reach_m, LEVELS[level - 2].spacing_km, warp
        )
    hydrology = window_hydrology(
        parent, grid, tiles, relief, coastline(planet.world), centre, radius_km * 1e3, reach_m,
        spacing_m / 3, 2_000.0, spacing_m, window_lake_sites(parent, centre, reach_m, spacing_m),
    )
    flow, waters = hydrology.waters.flow, hydrology.waters
    at = parent.on_planet(relief(hydrology.cells.xyz, radius_m))
    fixed = flow.outlet | waters.lakes
    rising = non_descending_receivers(flow.filled, flow.receiver, fixed)
    return at, flow.receiver, waters.courses, rising, flow.filled


def test_windows_at_every_level_follow_a_course(drawn: PlanetResult, tmp_path: Path) -> None:
    assert drawn.courses is not None
    path = drawn.courses.paths[list(drawn.courses.names).index("Course-2")]
    node = _crossing(drawn, path)
    centre = _lonlat(drawn.mesh.xyz[node])
    planet = RegionalParent.from_result(drawn)
    radius_m = drawn.mesh.radius_m
    for level, radius_km in ((1, 300.0), (2, 100.0), (3, 40.0)):
        at, receiver, on_course, rising, _ = _window_flow(
            planet, centre, radius_km, level, tmp_path
        )
        links = _links(drawn, path, drawn.mesh.xyz[node], 0.85 * radius_km * 1e3)
        cells = np.flatnonzero(on_course)
        assert len(cells) and len(links) > 30
        first = int(cells[np.argmin(np.linalg.norm(at[cells] - links[0], axis=1))])
        river = _trace(receiver, first)
        # Within two of the level's spacings, as its tiles hold it.
        assert _kept(at[river], links, 2 * LEVELS[level - 1].spacing_km * 1e3, radius_m) >= KEPT
        assert rising == 0


def _digest(*arrays: np.ndarray) -> str:
    h = sha256()
    for a in arrays:
        h.update(np.ascontiguousarray(a).tobytes())
    return h.hexdigest()[:16]


# Pinned on the tree before regional maps held drawn rivers (5881edf): a build without
# rivers makes exactly the tiles and windows it made before.
PLAIN_CENTRE = (69.7, -43.8132)
# Re-pinned where held plains drain where the planet's do (ADR-0124, 2026-12-03): the
# old digests come back without the plain's ceiling. Re-pinned for relief v61: the
# parent changed (the centre is still lowland, 567-634 m within 160 km and no uplift).
# Re-pinned for relief v69: the swell's share and a collision highland 160-600 km
# away changed the parent (the centre is still lowland, 584-660 m within 160 km, the
# nearest highland 360 km away). Re-pinned for relief v71 (ADR-0196): the foot of a
# volcano 537 km away moved one of the parent's nodes, 381 km away, by 2 mm.
PLAIN_TILE = "ad112b8c2575dd52"
PLAIN_WINDOWS = {1: "66e459bb352c0733", 2: "c5cf154fc6cf2f96"}


def test_tiles_and_windows_without_rivers_are_unchanged(
    plain: PlanetResult, tmp_path: Path
) -> None:
    region = world_patch(*PLAIN_CENTRE, 400.0, TILE_KM, plain.mesh.radius_m, 1)
    tile = enrich(
        RegionalParent.tiles_from(plain), region, process_area_km2=600.0, iterations=3, seed=1
    )
    assert _digest(tile.elevation_m, tile.run.flow.receiver) == PLAIN_TILE
    for level, expected in PLAIN_WINDOWS.items():
        window = region_window(
            RegionalParent.from_result(plain), "p" * 64, tmp_path, PLAIN_CENTRE, 150.0,
            level=level, levels=LEVELS, pixels=64, workers=1,
        ).window
        assert _digest(window.elevation_m, window.rivers, window.lakes) == expected


def test_a_build_with_rivers_saves_and_loads_its_courses(tmp_path: Path) -> None:
    folder = tmp_path / "w"
    world_path = build_world(WorldSpec(seed=7, columns=512), folder, "w")
    world = open_world(world_path)
    recipe = _recipe(world, _courses(world))
    geology = folder / "rivers.geology.json"
    write_geology(recipe, geology, None)
    target = tmp_path / "build"
    manifest_path = build_planet(world_path, target, geology, SETTINGS, width=512)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    rivers = manifest["metrics"]["structures"]["rivers"]
    assert [r["name"] for r in rivers] == ["Course-1", "Course-2", "Course-3"]
    loaded = read_planet_parent(target)
    for parent in (loaded.parent, loaded.tiles):
        assert parent.courses is not None
        assert parent.courses.ids == ("river-course-1", "river-course-2", "river-course-3")
        assert all(parent.courses.enforced)
    result = generate_planet(world, SETTINGS, recipe)
    assert result.courses is not None and loaded.parent.courses is not None
    for a, b in zip(result.courses.paths, loaded.parent.courses.paths, strict=True):
        assert np.array_equal(a, b)
    features = json.loads((target / "rivers.geojson").read_text(encoding="utf-8"))["features"]
    assert any(f["properties"]["authored"] for f in features)
    # Regional maps of the build are made, and a tile traces the same course stretches
    # from the saved build as from the planet in memory. (The saved build keeps some
    # fields as 32-bit floats, so its tiles are not bit-identical to the memory's.)
    middle = result.mesh.xyz[result.courses.paths[0][len(result.courses.paths[0]) // 2]]
    region = world_patch(*_lonlat(middle), 400.0, TILE_KM, result.mesh.radius_m, 1)
    fixed = region.boundary.copy()
    found = [
        region_courses(p, region, fixed)
        for p in (loaded.tiles, RegionalParent.tiles_from(result))
    ]
    assert found[0] is not None and found[1] is not None
    for a, b in zip(
        (found[0].nodes, found[0].starts, found[0].exits, found[0].heads),
        (found[1].nodes, found[1].starts, found[1].exits, found[1].heads), strict=True,
    ):
        assert np.array_equal(a, b)
    window = region_window(
        loaded.parent, loaded.build_sha256, tmp_path / "cache", _lonlat(middle), 200.0,
        tiles_parent=loaded.tiles, tiles_sha256=loaded.base_sha256, levels=LEVELS[:1],
        pixels=64, workers=1,
    ).window
    assert window.rivers.max() > 0.5


# A tributary drawn across low ground 250-500 km from the coast and up into course 2's
# belt crossing: its own valley lies far lower than the trunk where it joins.
DIPPING = ((58.0599, -57.1752), (59.4633, -52.7511), (71.7460, -44.6715))


def test_a_tributary_falling_below_its_confluence_is_reported_not_honoured(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    from map_maker.cli import main

    folder = tmp_path / "w"
    world_path = build_world(WorldSpec(seed=7, columns=512), folder, "w")
    world = open_world(world_path)
    trunk = _courses(world)[1]
    dipping = _river(world, "dipping", DIPPING, to_sea=False)
    recipe = _recipe(world, (trunk, dipping))
    geology = folder / "dipping.geology.json"
    write_geology(recipe, geology, None)
    target = tmp_path / "build"
    assert main([
        "world", "planet", str(world_path), "--output", str(target), "--geology", str(geology),
        "--nodes", "20000", "--duration-myr", "6", "--climate-passes", "0", "--width", "512",
    ]) == 0
    # The build completes and reports, rather than refusing.
    printed = capsys.readouterr().out
    manifest = json.loads((target / "manifest.json").read_text(encoding="utf-8"))
    report = {r["name"]: r for r in manifest["metrics"]["structures"]["rivers"]}
    entry = report["Dipping"]
    assert entry["enforced"] is True and entry["honoured"] is False
    reason = entry["not_honoured_because"]
    assert reason.startswith("its water does not reach Course-2: it ends inland near ")
    assert reason.endswith(
        "because its valley falls lower than Course-2 where it joins; redraw it to fall "
        "towards the confluence"
    )
    assert report["Course-2"]["honoured"] is True
    lines = printed.splitlines()
    warning = f"WARNING: drawn river Dipping is not honoured: {reason}."
    assert lines[-1] == warning
    assert not any(line.startswith("WARNING:") for line in lines[:-1])
