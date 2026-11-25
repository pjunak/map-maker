# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Drawn river courses on the planet (ADR-0183)."""

import json
import re
from collections.abc import Sequence
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from benchmarks.planet.sample_geology import sample_recipe
from benchmarks.planet.synthetic_world import WorldSpec, build_world
from map_maker.terrain.adapters.planet_build import river_features
from map_maker.terrain.adapters.planet_load import read_planet_parent
from map_maker.terrain.adapters.world_geology import write_geology
from map_maker.terrain.application.planet import build_planet
from map_maker.terrain.application.planet_region import region_window
from map_maker.terrain.application.world import open_world
from map_maker.terrain.domain.planet import PlanetSettings
from map_maker.terrain.domain.world_geology import WorldGeologyRecipe, blank_geology
from map_maker.terrain.domain.world_structures import DrawnLake, DrawnRiver
from map_maker.terrain.pipeline import planet as planet_module
from map_maker.terrain.pipeline.planet import PlanetResult, generate_planet
from map_maker.terrain.pipeline.planet_courses import (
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
from map_maker.terrain.pipeline.planet_mesh import build_mesh
from map_maker.terrain.pipeline.planet_regional import RegionalParent
from map_maker.terrain.pipeline.world import WorldMap

ROOT = Path(__file__).resolve().parents[1]
FOUR_SHORES = ROOT / "examples/world/four-shores.world.json"
SETTINGS = PlanetSettings(nodes=20_000, duration_myr=6.0, step_kyr=250.0, climate_passes=0)
# Three courses drawn on the synthetic world against its natural drainage: from far
# inland to a coast in the direction opposite to the natural river from the source,
# bent through a waypoint (the 2026-11-24 trials). Course 2 crosses a rising belt.
COURSES = (
    ((0.3777, -43.2893), (10.3781, -34.4431), (22.5510, -28.8426)),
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
    # Without the rule the same lines are not rivers of the planet.
    assert drawn.courses is not None
    path = drawn.courses.paths[0]
    followed = np.mean(plain.flow.receiver[path[:-2]] == path[1:-1])
    assert followed < 0.5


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
        f"it is not enforced at this size ({limit.reason}; it needs 31,000 nodes"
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
        mesh, land, coast, regions, np.ones(mesh.size), seed=1, erodibility=4e-6, steps=20,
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


def test_a_river_into_a_drawn_lake_waits_for_lakes() -> None:
    from geology_structures import example_recipe

    world = open_world(FOUR_SHORES)
    lake = DrawnLake("lake-pool", "Pool", ((60.0, 55.0), (70.0, 55.0), (70.0, 65.0), (60.0, 65.0)))
    river = DrawnRiver("river-in", "In", ((100.0, 60.0), (65.0, 60.0)))
    recipe = replace(example_recipe(), rivers=(river,), lakes=(lake,))
    with pytest.raises(ValueError, match="In: rivers that end in or cross a drawn lake"):
        resolve_courses(world, recipe)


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


def test_regional_maps_of_a_build_with_drawn_rivers_are_refused(
    drawn: PlanetResult, plain: PlanetResult, tmp_path: Path
) -> None:
    message = "Regional maps do not yet follow drawn rivers; this build has 4."
    with pytest.raises(ValueError, match=message):
        region_window(RegionalParent.from_result(drawn), "x", tmp_path, (0.0, -40.0), 200.0)
    # A planet without rivers passes the gate (it fails later only on its own checks).
    assert RegionalParent.from_result(plain).courses is None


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
    with pytest.raises(ValueError, match="this build has 3"):
        region_window(
            loaded.parent, loaded.build_sha256, tmp_path / "cache", (0.0, -40.0), 200.0,
            tiles_parent=loaded.tiles, tiles_sha256=loaded.base_sha256,
        )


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
