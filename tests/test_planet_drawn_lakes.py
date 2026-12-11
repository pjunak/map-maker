# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
# pyright: reportPrivateUsage=false
"""Drawn lakes on the planet, with rivers into and through them (ADR-0184)."""

import json
from collections.abc import Sequence
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest
from scipy.spatial import KDTree
from shapely.geometry import Point
from test_planet_rivers import (
    COURSES,
    FOUR_SHORES,
    KEPT,
    SETTINGS,
    TILE_KM,
    _held_in_tile,
    _kept,
    _links,
    _lonlat,
    _refused,
    _river,
    _tile_fixed,
    _trace,
    _unit,
)

from benchmarks.planet.sample_geology import sample_recipe
from benchmarks.planet.synthetic_world import WorldSpec, build_world
from map_maker.terrain.adapters.planet_build import course_arrays
from map_maker.terrain.adapters.planet_load import courses_from_archive
from map_maker.terrain.adapters.planet_region import LAKE_SHORE_M, outlet_walls, up_courses
from map_maker.terrain.application.planet_region import region_window
from map_maker.terrain.application.structure_report import structure_report
from map_maker.terrain.application.world import open_world
from map_maker.terrain.application.world_lakes import check_lakes, lake_limits
from map_maker.terrain.domain.geometry import Point2D
from map_maker.terrain.domain.planet import RegionalSettings
from map_maker.terrain.domain.world import WorldFrame
from map_maker.terrain.domain.world_geology import WorldGeologyRecipe, blank_geology
from map_maker.terrain.domain.world_structures import DrawnLake, DrawnRiver
from map_maker.terrain.pipeline.planet import PlanetResult, generate_planet
from map_maker.terrain.pipeline.planet_courses import (
    DrawnCourse,
    carry_through_lakes,
    course_sequences,
    densify,
    followed_share,
    leave_from_shore,
    line_coast_m,
    line_length_m,
    place_courses,
    record_held,
    resolve_courses,
    snap_course,
)
from map_maker.terrain.pipeline.planet_drawn_lakes import (
    LAKE_BED_M,
    MIN_LAKE_NODES,
    OUTSIDE_SHARE,
    LakeShape,
    PlacedLakes,
    lake_report,
    place_lakes,
    resolve_lakes,
    rims,
)
from map_maker.terrain.pipeline.planet_evolution import CoursePaths, calibrated_relief, route
from map_maker.terrain.pipeline.planet_forcing import (
    coast_distance,
    geology_regions,
    land_on_mesh,
    measure_regions,
)
from map_maker.terrain.pipeline.planet_grid import WorldGrid
from map_maker.terrain.pipeline.planet_lakes import balance_lakes
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, build_mesh
from map_maker.terrain.pipeline.planet_metrics import non_descending_receivers
from map_maker.terrain.pipeline.planet_patch import world_patch
from map_maker.terrain.pipeline.planet_poles import planet_world
from map_maker.terrain.pipeline.planet_regional import (
    RegionalParent,
    enrich,
    lake_floors,
    region_courses,
)
from map_maker.terrain.pipeline.world import WorldMap

# On the synthetic world: course 1 of the river tests runs through Fullmere, an always-
# full lake 300 km across a third of the way along its first leg; Feeder ends in
# Rainmere, which its climate fills, 450-900 km inland (the 2026-11-24 lake trials'
# site); Tinymere, 60 km across on course 1's bend, is too small for 20,000 nodes.
RAIN_SITE = (-38.33, 59.88)
RADIUS_KM = 300.0


def _point(fraction: float) -> tuple[float, float]:
    a, b = _unit(*COURSES[0][0]), _unit(*COURSES[0][1])
    return _lonlat((1 - fraction) * a + fraction * b)


def _source(frame: WorldFrame, points: Sequence[tuple[float, float]]) -> tuple[Point2D, ...]:
    out = [frame.lonlat_to_source(points[0])]
    for p in points[1:]:
        x, y = frame.lonlat_to_source(p)
        x += round((out[-1][0] - x) / frame.width) * frame.width
        out.append((x, y))
    return tuple(out)


def _circle(
    frame: WorldFrame, centre: tuple[float, float], radius_km: float
) -> tuple[Point2D, ...]:
    c = _unit(*centre)
    east = np.cross([0.0, 0.0, 1.0], c)
    east /= np.linalg.norm(east)
    north = np.cross(c, east)
    a = radius_km / frame.radius_km
    return _source(frame, [
        _lonlat(np.cos(a) * c + np.sin(a) * (np.cos(t) * east + np.sin(t) * north))
        for t in np.linspace(0, 2 * np.pi, 24, endpoint=False)
    ])


def _lakes(world: WorldMap) -> tuple[DrawnLake, ...]:
    frame = world.project.frame
    return (
        DrawnLake("lake-full", "Fullmere", _circle(frame, _point(0.3), RADIUS_KM), True),
        DrawnLake("lake-rain", "Rainmere", _circle(frame, RAIN_SITE, RADIUS_KM)),
        DrawnLake("lake-tiny", "Tinymere", _circle(frame, COURSES[0][1], 60.0)),
    )


def _recipe(world: WorldMap) -> WorldGeologyRecipe:
    lakes = _lakes(world)
    through = _river(world, "through", COURSES[0])
    site = _unit(*RAIN_SITE)
    east = np.cross([0.0, 0.0, 1.0], site)
    east /= np.linalg.norm(east)
    north = np.cross(site, east)
    # A feeder from 900 km away, in the direction that stays on land farthest from the
    # coast.
    blank = replace(blank_geology(world.project), lakes=lakes)
    best: tuple[float, WorldGeologyRecipe] | None = None
    for side in (-east, east, north, -north):
        feeder = DrawnRiver("river-feeder", "Feeder", _source(world.project.frame, [
            _lonlat(np.cos(0.141) * site + np.sin(0.141) * side), RAIN_SITE,
        ]))
        recipe = replace(blank, rivers=(through, feeder))
        try:
            drawn = resolve_courses(world, recipe)
        except ValueError:
            continue
        coast = float(line_coast_m(world, drawn)[1][0])
        if best is None or coast > best[0]:
            best = (coast, recipe)
    assert best is not None, "no feeder lies on land"
    return best[1]


@pytest.fixture(scope="module")
def world(tmp_path_factory: pytest.TempPathFactory) -> WorldMap:
    folder = tmp_path_factory.mktemp("w")
    return open_world(build_world(WorldSpec(seed=7, columns=512), folder, "w"))


@pytest.fixture(scope="module")
def built(world: WorldMap) -> PlanetResult:
    return generate_planet(world, SETTINGS, _recipe(world))


def _report(result: PlanetResult, kind: str) -> dict[str, dict[str, object]]:
    structures = result.metrics["structures"]
    assert isinstance(structures, dict)
    return {r["name"]: r for r in structures[kind]}  # pyright: ignore[reportUnknownVariableType]


def _placed(world: WorldMap, result: PlanetResult) -> PlacedLakes:
    """The drawn lakes on the result's mesh, as the build placed them."""
    assert result.geology is not None
    shapes = resolve_lakes(planet_world(world, result.settings.seed), result.geology)
    return place_lakes(shapes, result.mesh, result.land, world.project.frame)


def test_an_always_full_lake_covers_its_outline_at_two_sizes(
    world: WorldMap, built: PlanetResult
) -> None:
    larger = generate_planet(world, replace(SETTINGS, nodes=40_000), replace(
        blank_geology(world.project), lakes=_lakes(world)[:1],
    ))
    for result in (built, larger):
        entry = _report(result, "lakes")["Fullmere"]
        assert entry["built"] is True and entry["honoured"] is True
        assert float(entry["filled_share"]) >= 0.9  # pyright: ignore[reportArgumentType]
        assert entry["endorheic"] is False
        placed = _placed(world, result)
        inside = placed.lake == 0
        assert np.mean(result.lakes.lake[inside] >= 0) >= 0.9
        # Its level is its lowest rim's, the bed a fixed depth below that (the rim is
        # reported to 0.1 m).
        assert float(entry["level_m"]) <= float(entry["rim_m"])  # pyright: ignore[reportArgumentType]
        bed = result.lakes.ground_m[inside]
        assert float(entry["rim_m"]) - float(bed.min()) == pytest.approx(  # pyright: ignore[reportArgumentType]
            LAKE_BED_M, abs=0.06
        )
        assert result.metrics["non_descending_receivers"] == 0
        # No uplift inside the outline while it eroded.
        assert np.all(result.forcing.steady_uplift[inside] == 0)
        assert np.all(result.forcing.pulse_uplift[inside] == 0)


def test_a_climate_filled_lake_reports_its_level_and_area(
    world: WorldMap, built: PlanetResult
) -> None:
    entry = _report(built, "lakes")["Rainmere"]
    assert entry["built"] is True and entry["always_full"] is False
    level, rim = float(entry["level_m"]), float(entry["rim_m"])  # pyright: ignore[reportArgumentType]
    assert rim - LAKE_BED_M < level <= rim
    assert float(entry["area_km2"]) > 0  # pyright: ignore[reportArgumentType]
    # Its water lies inside the outline's basin.
    assert entry["outside_km2"] == 0.0
    placed = _placed(world, built)
    ids = built.lakes.lake[placed.lake == 1]
    main = int(np.bincount(ids[ids >= 0]).argmax())
    assert np.all(placed.lake[built.lakes.lake == main] == 1)
    assert built.lakes.level_m[main] == pytest.approx(level, abs=0.05)
    assert f"level {level:,.0f} m" in str(entry["message"])


def test_a_lake_too_small_for_the_build_is_skipped_and_reported(built: PlanetResult) -> None:
    entry = _report(built, "lakes")["Tinymere"]
    assert entry["built"] is False and entry["honoured"] is False
    assert int(entry["nodes_inside"]) < MIN_LAKE_NODES  # pyright: ignore[reportArgumentType]
    needs = int(entry["needs_nodes"])  # pyright: ignore[reportArgumentType]
    assert needs > SETTINGS.nodes
    assert str(entry["message"]).startswith("Tinymere is skipped at this size")
    assert f"it needs {needs:,} nodes" in str(entry["not_honoured_because"])
    # Course 1 runs on through where it lies, as a river does.
    assert _report(built, "rivers")["Through"]["honoured"] is True


def test_the_report_prints_water_outside_the_outline_and_a_lake_without_a_bed() -> None:
    # A 300 km always-full lake on a bare mesh, its ground and water from balance_lakes.
    mesh = build_mesh(20_000, 6.371e6, 2)
    land = mesh.xyz[:, 2] > -0.5
    centre = np.array([1.0, 0.0, 0.0])
    angle = np.arccos(np.clip(mesh.xyz @ centre, -1, 1)) * mesh.radius_m / 1e3  # km
    inside = angle < RADIUS_KM
    nodes = int(inside.sum())
    shape = LakeShape("lake-a", "Amere", True, Point(0, 0), centre[None, :],
                      float(mesh.area_m2[inside].sum() / 1e6))
    placed = PlacedLakes(
        (shape,), mesh.size, np.where(inside, 0, -1).astype(np.int64), (nodes,), (True,),
        np.zeros(mesh.size), None,
    )
    rim = rims(mesh, inside) & land

    def report(ground: np.ndarray) -> dict[str, object]:
        lakes = balance_lakes(mesh, land, ground, None, None, inside)
        return lake_report(placed, mesh, lakes, np.array([ground[rim].min()]), 1.0)[0]

    # A bowl in ground falling away to the sea: the water stays in its outline and the
    # line says nothing of outside water.
    bowl = np.where(land, np.where(inside, 50.0, 400.0 - 0.05 * (angle - RADIUS_KM)), 0.0)
    entry = report(bowl)
    assert entry["honoured"] is True and entry["outside_km2"] == 0.0
    assert "outside" not in str(entry["message"])
    # A valley at the bowl's floor leading out of it: the water stands in it too.
    east = np.arctan2(mesh.xyz[:, 1], mesh.xyz[:, 0])
    valley = land & ~inside & (np.abs(mesh.xyz[:, 2]) < 0.02) & (east > 0) & (angle < 4 * RADIUS_KM)
    entry = report(np.where(valley, 60.0, bowl))
    outside = float(entry["outside_km2"])  # pyright: ignore[reportArgumentType]
    assert outside > OUTSIDE_SHARE * shape.area_km2
    assert f"{outside:,.0f} km² of it outside the outline" in str(entry["message"])
    assert entry["honoured"] is False
    assert "stands outside its outline" in str(entry["not_honoured_because"])
    # At the land floor the lake has no bed: no water, and the warning says why.
    entry = report(np.where(land, 1.0, 0.0))
    assert entry["honoured"] is False and entry["area_km2"] is None
    assert "at the land floor" in str(entry["not_honoured_because"])


def _xyz(lon: float, lat: float) -> np.ndarray:
    lo, la = np.radians(lon), np.radians(lat)
    return np.array([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])


def _bare_lakes(
    mesh: SphereMesh, land: np.ndarray, centres: Sequence[tuple[float, float]],
    radius_m: float = 350e3,
) -> PlacedLakes:
    """Lakes of ``radius_m`` about ``centres`` (lon, lat) on a bare mesh."""
    radius = radius_m / mesh.radius_m
    lake = np.full(mesh.size, -1, dtype=np.int64)
    shapes: list[LakeShape] = []
    for k, (lon, lat) in enumerate(centres):
        c = _xyz(lon, lat)
        inside = land & (mesh.xyz @ c > np.cos(radius))
        lake[inside] = k
        east = np.cross([0.0, 0.0, 1.0], c)
        east /= np.linalg.norm(east)
        t = np.linspace(0, 2 * np.pi, 720, endpoint=False)[:, None]
        north = np.cross(c, east)
        ring = np.cos(radius) * c + np.sin(radius) * (np.cos(t) * east + np.sin(t) * north)
        shapes.append(LakeShape(f"lake-{k}", f"Mere{k}", False, Point(0, 0), ring,
                                float(mesh.area_m2[inside].sum() / 1e6)))
    counts = tuple(int(np.sum(lake == k)) for k in range(len(centres)))
    held = tuple(n >= MIN_LAKE_NODES for n in counts)
    return PlacedLakes(tuple(shapes), mesh.size, lake, counts, held, np.zeros(mesh.size), None)


def _drawn(name: str, points: Sequence[tuple[float, float]], radius_m: float,
           lake: int = -1) -> DrawnCourse:
    line = densify(np.array([_xyz(*p) for p in points]), 2e3 / radius_m)
    return DrawnCourse(f"river-{name.lower()}", name, line, line[-1], -1,
                       line_length_m(line, radius_m), lake)


# A bare planet with sea south of 11.5° S, Amere 350 km about 0°, 20° N, and Feeder from
# 50° N ending just inside its northern shore.
AMERE = (0.0, 20.0)
FEEDER = ((0.0, 50.0), (0.0, 22.9))


def _outlet_nodes(mesh: SphereMesh, course: DrawnCourse) -> np.ndarray:
    assert course.onward is not None
    return np.asarray(KDTree(mesh.xyz).query(course.onward)[1], dtype=np.int64)


def test_the_planet_picks_one_route_from_a_lake_to_the_sea() -> None:
    mesh = build_mesh(20_000, 6.371e6, 2)
    land = mesh.xyz[:, 2] > -0.2
    lakes = _bare_lakes(mesh, land, [AMERE])
    inside = lakes.lake == 0
    apart = 3 * mesh.spacing_m
    feeder = _drawn("Feeder", FEEDER, mesh.radius_m, lake=0)
    drawn, outlets = carry_through_lakes((feeder,), mesh, land, lakes, [apart])
    assert len(outlets) == 1 and outlets[0].mouth is not None and outlets[0].joins is None
    assert outlets[0].river == "Feeder" and outlets[0].length_m > 3_000e3
    (carried,) = drawn
    assert carried.onward_to == -1 and carried.line is feeder.line
    route = _outlet_nodes(mesh, carried)
    # Across the lake from where the river enters, out of it once, and on to the sea.
    flags = inside[route]
    assert flags[0] and not flags[-1] and np.sum(np.diff(flags.astype(int)) != 0) == 1
    assert not land[route[-1]] and land[route[:-1]].all()
    # Off the river's line beyond its separation from the outline.
    off = route[~flags & land[route]]
    shore = np.asarray(KDTree(lakes.shapes[0].outline).query(mesh.xyz[off])[0]) * mesh.radius_m
    line = np.asarray(KDTree(feeder.line).query(mesh.xyz[off])[0]) * mesh.radius_m
    assert np.all(line[shore > apart] >= apart * 0.99)
    # The same route every time.
    again = carry_through_lakes((feeder,), mesh, land, lakes, [apart])[0][0]
    assert again.onward is not None and carried.onward is not None
    assert np.array_equal(again.onward, carried.onward)
    # Another mesh snaps the drawn line and the route as one course; maps mark the drawn part.
    finer = build_mesh(40_000, 6.371e6, 2)
    finer_land = finer.xyz[:, 2] > -0.2
    finer_lakes = _bare_lakes(finer, finer_land, [AMERE])
    placed = place_courses(drawn, finer, finer_land, np.full(finer.size, 1e7), finer_lakes)
    path, n = placed.courses.paths[0], placed.courses.drawn_nodes[0]
    assert finer_lakes.lake[path[n]] == 0 and not np.any(finer_lakes.lake[path[:n]] == 0)
    assert not finer_land[path[-1]] and np.any(finer_lakes.lake[path] == 0)
    authored = placed.courses.authored(finer.size)
    assert authored[path[:n]].all() and not authored[path[n:]].any()


def test_an_outlet_leaves_a_lake_clear_of_the_river_it_carries_on() -> None:
    # A lake of the least size the build holds (8 nodes, 220 km about Amere) and Feeder
    # ending in it from the sea's side, the south. Near the shore the river's own line
    # counted as free ground, and the shortest route left the lake beside the river.
    mesh = build_mesh(20_000, 6.371e6, 2)
    land = mesh.xyz[:, 2] > -0.2
    lakes = _bare_lakes(mesh, land, [AMERE], 220e3)
    inside = lakes.lake == 0
    assert int(inside.sum()) == MIN_LAKE_NODES
    feeder = _drawn("Feeder", [(0.0, 5.0), (0.0, 18.3)], mesh.radius_m, lake=0)
    apart = 3 * mesh.spacing_m
    drawn, outlets = carry_through_lakes((feeder,), mesh, land, lakes, [apart])
    assert outlets[0].mouth is not None
    route = _outlet_nodes(mesh, drawn[0])
    off = route[~inside[route]]
    clear = np.asarray(KDTree(feeder.line).query(mesh.xyz[off])[0]) * mesh.radius_m
    assert clear.min() >= apart
    # The river enters by one lake node and the route leaves by another.
    assert np.flatnonzero(inside[route]).size >= 2
    # Where no route keeps clear of the river, the build reports none.
    kept, missing = carry_through_lakes((feeder,), mesh, land, lakes, [1_500e3])
    assert missing[0].mouth is None and kept[0].onward is None


def test_an_outlet_keeps_off_other_lakes_joins_a_river_or_is_reported_missing() -> None:
    mesh = build_mesh(20_000, 6.371e6, 2)
    land = mesh.xyz[:, 2] > -0.2
    apart = [3 * mesh.spacing_m] * 2
    feeder = _drawn("Feeder", FEEDER, mesh.radius_m, lake=0)
    # Bmere straight south: the route goes round it and its rim.
    lakes = _bare_lakes(mesh, land, [AMERE, (0.0, 8.0)])
    (carried,), _ = carry_through_lakes((feeder,), mesh, land, lakes, apart)
    other = lakes.lake == 1
    route = _outlet_nodes(mesh, carried)
    assert not np.any((other | rims(mesh, other))[route])
    # A river reaching the sea across the way: the route ends on it, as a tributary.
    across = _drawn("Across", ((-40.0, 5.0), (40.0, 5.0), (45.0, -20.0)), mesh.radius_m)
    lakes = _bare_lakes(mesh, land, [AMERE])
    drawn, outlets = carry_through_lakes((feeder, across), mesh, land, lakes, apart[:1])
    assert [c.name for c in drawn] == ["Across", "Feeder"]  # trunks first
    assert drawn[1].onward_to == 0 and outlets[0].joins == ("river-across", "Across")
    # No sea to reach: the lake is reported with no outlet and its river stays a dead end.
    everywhere = np.ones(mesh.size, dtype=bool)
    lakes = _bare_lakes(mesh, everywhere, [AMERE])
    (kept,), outlets = carry_through_lakes((feeder,), mesh, everywhere, lakes, apart[:1])
    assert kept.onward is None and outlets[0].mouth is None


def test_a_river_into_a_lake_is_held_only_above_the_lake() -> None:
    # Feeder ends in Amere and carries its outlet; Eastling ends in it from the east.
    # Held down into the lake from ground lower than the lake, Eastling set the lake's
    # lowest rim, and so its level (Eastfeed into Glassmere on four-shores).
    mesh = build_mesh(20_000, 6.371e6, 2)
    land = mesh.xyz[:, 2] > -0.2
    lakes = _bare_lakes(mesh, land, [AMERE])
    inside = lakes.lake == 0
    feeder = _drawn("Feeder", FEEDER, mesh.radius_m, lake=0)
    eastling = _drawn("Eastling", ((14.0, 20.0), (2.5, 20.0)), mesh.radius_m, lake=0)
    drawn, _ = carry_through_lakes(
        (feeder, eastling), mesh, land, lakes, [3 * mesh.spacing_m]
    )
    courses = place_courses(drawn, mesh, land, np.full(mesh.size, 1e7), lakes).courses
    assert all(courses.enforced)
    f, k = courses.names.index("Feeder"), courses.names.index("Eastling")
    path = courses.paths[f]
    outlet = int(path[np.flatnonzero(inside[path])[-1] + 1])
    # While the ground changes it is held above the carried course's first node past
    # the lake, where the lake drains.
    assert courses.held_above[k] == outlet and courses.held_above[f] == -1
    held = courses.held(mesh.size, inside)
    assert held is not None and held.levels is not None
    east = courses.paths[k][:-1]
    lon, lat = (np.degrees(a) for a in _lonlat_arrays(mesh.xyz))
    zone = land & ~inside & (lon > 3.0) & (np.abs(lat - 20.0) < 6.0)
    for ground_m in (300.0, 900.0):
        # Ground at 500 m falling from the north to the lake; east of it a lowland
        # below the lake, or a plateau above it.
        h = np.where(land, 500.0 + 20.0 * np.maximum(lat - 20.0, 0.0), 0.0)
        h[zone] = ground_m
        out = held.hold(mesh, h, ~land)
        level = out[outlet]
        assert 400.0 < level < 500.0
        if ground_m < level:
            # Below the lake it is left as it lies; held as before, it was cut lower.
            assert np.array_equal(out[east], h[east])
            before = replace(held, levels=None).hold(mesh, h, ~land)
            assert np.all(before[east] < h[east])
        else:
            assert np.all(np.diff(out[east]) < 0) and out[east].min() >= level + 0.5
    # On the finished ground the lake is read at its rim, at the lake node it ends at.
    cut = courses.held(mesh.size, inside, cut=True)
    assert cut is not None and cut.levels is not None
    assert set(cut.levels[cut.levels >= 0].tolist()) == {int(courses.paths[k][-1])}
    # Regional graphs hold its stretch into the lake only above the lake's fixed node.
    tile = course_sequences(
        courses, mesh, mesh.ptr, mesh.nbr, mesh.xyz, mesh.spacing_m, inside | ~land
    )
    assert tile is not None and tile.levels is not None
    into = np.flatnonzero(tile.levels >= 0)
    assert len(into) == 1 and tile.levels[into[0]] == tile.exits[into[0]]
    assert inside[tile.exits[into[0]]]



def test_only_the_part_of_a_river_into_a_lake_the_ground_held_is_drawn() -> None:
    # Eastling crosses a plateau, then a lowland below Amere's level before the lake: the
    # finished ground holds it over the plateau and leaves it as it lies from the
    # lowland on. Maps, tiles and windows drew it whole as a drawn river.
    mesh = build_mesh(20_000, 6.371e6, 2)
    land = mesh.xyz[:, 2] > -0.2
    lakes = _bare_lakes(mesh, land, [AMERE])
    inside = lakes.lake == 0
    feeder = _drawn("Feeder", FEEDER, mesh.radius_m, lake=0)
    eastling = _drawn("Eastling", ((14.0, 20.0), (2.5, 20.0)), mesh.radius_m, lake=0)
    drawn, _ = carry_through_lakes(
        (feeder, eastling), mesh, land, lakes, [3 * mesh.spacing_m]
    )
    courses = place_courses(drawn, mesh, land, np.full(mesh.size, 1e7), lakes).courses
    f, k = courses.names.index("Feeder"), courses.names.index("Eastling")
    lon, lat = (np.degrees(a) for a in _lonlat_arrays(mesh.xyz))
    h = np.where(land, 500.0 + 20.0 * np.maximum(lat - 20.0, 0.0), 0.0)
    zone = land & ~inside & (lon > 3.0) & (np.abs(lat - 20.0) < 6.0)
    h[zone & (lon > 8.0)] = 900.0
    h[zone & (lon <= 8.0)] = 300.0
    # The finished ground's hold, the lake read at its rim (``generate_planet``).
    held = courses.held(mesh.size, inside, cut=True)
    assert held is not None
    given = np.where(inside, 450.0, h)
    after = held.hold(mesh, given, ~land)
    recorded = record_held(courses, held, given, after)
    path = courses.paths[k]
    low = int(np.flatnonzero(h[path] < 450.0)[0])
    assert 0 < low < len(path) - 1 and not inside[path[low]]
    assert recorded.held_length[k] == low
    assert recorded.held_length[f] == len(courses.paths[f])
    left, kept = path[low:-1], path[:low]
    assert np.array_equal(after[left], given[left])  # left as it lay
    assert np.all(np.diff(after[kept]) < 0) and after[kept].min() >= 450.0
    # Maps draw only the held part, as the build saves and loads it.
    assert recorded.authored(mesh.size)[kept].all()
    assert not recorded.authored(mesh.size)[left].any()
    assert courses.authored(mesh.size)[left].all()
    loaded = courses_from_archive(course_arrays(recorded))
    assert loaded is not None and loaded.held_length == recorded.held_length
    assert "course_held_nodes" not in course_arrays(courses)
    # Regional graphs (tiles, windows) walk only the held part and stop where it does.
    tile = course_sequences(
        recorded, mesh, mesh.ptr, mesh.nbr, mesh.xyz, mesh.spacing_m, inside | ~land
    )
    whole = course_sequences(
        courses, mesh, mesh.ptr, mesh.nbr, mesh.xyz, mesh.spacing_m, inside | ~land
    )
    assert tile is not None and whole is not None
    assert tile.on_course[kept].all() and not tile.on_course[left].any()
    assert whole.on_course[left].all()
    feeder_land = courses.paths[f][:-1][~inside[courses.paths[f][:-1]]]
    assert tile.on_course[feeder_land].all()
    # A tributary listed first that ends at the node where the hold left Eastling does
    # not take the record: Eastling does, and the tributary keeps its whole path.
    around = mesh.nbr[mesh.ptr[path[low]]:mesh.ptr[path[low] + 1]].tolist()
    side = next(n for n in around if land[n] and not inside[n] and n not in set(path.tolist()))
    side_path = np.array([side, path[low]], dtype=np.int64)
    joined = replace(
        courses, ids=("river-side", *courses.ids), names=("Side", *courses.names),
        paths=(side_path, *courses.paths), enforced=(True, *courses.enforced),
        drawn_nodes=(1, *courses.drawn_nodes), held_above=(-1, *courses.held_above),
    )
    stretches = joined.held(mesh.size, inside, cut=True)
    assert stretches is not None
    record = record_held(joined, stretches, given, stretches.hold(mesh, given, ~land))
    assert record.held_length[0] == len(side_path) and record.held_length[1 + k] == low


def _lonlat_arrays(xyz: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    return np.arctan2(xyz[:, 1], xyz[:, 0]), np.arcsin(np.clip(xyz[:, 2], -1.0, 1.0))


def test_a_course_leaves_a_lake_from_the_last_shore_node_it_runs_along() -> None:
    # Through Amere from the north to its eastern shore, then 90 degrees round the shore
    # nine tenths of a spacing outside it before turning south to the sea.
    mesh = build_mesh(20_000, 6.371e6, 2)
    land = mesh.xyz[:, 2] > -0.2
    lakes = _bare_lakes(mesh, land, [AMERE])
    inside = lakes.lake == 0
    centre = _xyz(*AMERE)
    east = np.cross([0.0, 0.0, 1.0], centre)
    east /= np.linalg.norm(east)
    north = np.cross(centre, east)
    a = (350e3 + 0.9 * mesh.spacing_m) / mesh.radius_m
    shore = [
        _lonlat(np.cos(a) * centre + np.sin(a) * (np.cos(t) * east + np.sin(t) * north))
        for t in np.linspace(0.0, -np.pi / 2, 10)
    ]
    through = _drawn("Through", [(0.0, 30.0), AMERE, *shore, (0.0, -20.0)], mesh.radius_m)
    tree = KDTree(mesh.xyz)
    snapped = snap_course(mesh, tree, land, through.line, None)
    path = place_courses((through,), mesh, land, np.full(mesh.size, 1e7), lakes).courses.paths[0]
    beside = rims(mesh, inside)
    for p in (snapped, path):
        assert not land[p[-1]] and np.sum(np.diff(inside[p].astype(int)) != 0) == 2
    # Snapped alone, the path ran on along the shore; it now leaves through the lake from
    # the last node beside the lake, the only one it passes.
    past = np.flatnonzero(inside[snapped])[-1] + 1
    assert beside[snapped[past:past + 2]].all()
    out = np.flatnonzero(inside[path])[-1] + 1
    assert np.sum(beside[path[out:]]) == 1 and path[out] in snapped[past + 1:].tolist()
    assert np.array_equal(path[out:], snapped[np.flatnonzero(snapped == path[out])[0]:])
    assert all(path[k + 1] in mesh.nbr[mesh.ptr[path[k]]:mesh.ptr[path[k] + 1]]
               for k in range(len(path) - 1))


def _hops(mesh: SphereMesh, start: int, goal: np.ndarray, allowed: np.ndarray) -> list[int]:
    """The nodes after ``start`` on a shortest hop path over ``allowed`` to a ``goal``."""
    previous = {start: -1}
    queue = [start]
    while queue:
        node = queue.pop(0)
        if goal[node] and node != start:
            out: list[int] = []
            while node != start:
                out.append(node)
                node = previous[node]
            return out[::-1]
        for n in mesh.nbr[mesh.ptr[node]:mesh.ptr[node + 1]].tolist():
            if allowed[n] and n not in previous:
                previous[n] = node
                queue.append(n)
    raise AssertionError("no path")


def _returning_path(mesh: SphereMesh, land: np.ndarray, inside: np.ndarray) -> np.ndarray:
    """From Amere's middle out at its eastern shore, along the shore outside it 90 degrees
    south, back in, along the shore inside it north past where it left, out again and
    round to the sea."""
    centre = _xyz(*AMERE)
    east = np.cross([0.0, 0.0, 1.0], centre)
    east /= np.linalg.norm(east)
    north = np.cross(centre, east)
    angle = np.degrees(np.arctan2(mesh.xyz @ north, mesh.xyz @ east))
    beside = rims(mesh, inside)
    used = np.zeros(mesh.size, dtype=bool)

    def go(start: int, goal: np.ndarray, allowed: np.ndarray) -> list[int]:
        step = _hops(mesh, start, goal, allowed & ~used)
        used[step] = True
        return step

    path = [int(np.argmax(mesh.xyz @ centre))]
    used[path] = True
    rim = _near_rim(mesh, inside)
    path += go(path[-1], inside & (np.abs(angle) < 15) & rim, inside)
    path += go(path[-1], beside & (np.abs(angle) < 15), beside)
    path += go(path[-1], beside & (np.abs(angle + 90) < 15), beside & (angle < 20) & (angle > -110))
    path += go(path[-1], inside & rim, inside)
    path += go(path[-1], inside & rim & (np.abs(angle - 35) < 10), inside & rim)
    path += go(path[-1], beside & (angle > 25), beside)
    path += go(path[-1], ~land, ~inside & ~beside | ~land)
    return np.array(path, dtype=np.int64)


def _near_rim(mesh: SphereMesh, inside: np.ndarray) -> np.ndarray:
    """Lake nodes beside the lake's rim."""
    return inside & rims(mesh, rims(mesh, inside))


def test_a_course_that_returns_into_its_lake_visits_no_node_twice() -> None:
    # The walk through the lake keeps off the nodes the path holds after it: the path
    # comes back into Amere along the shore it would otherwise walk under. Kept off the
    # path before it only, the walk used one of them and the path held it twice.
    mesh = build_mesh(80_000, 6.371e6, 2)
    land = mesh.xyz[:, 2] > -0.2
    lakes = _bare_lakes(mesh, land, [AMERE])
    inside = lakes.lake == 0
    path = _returning_path(mesh, land, inside)
    assert len(set(path.tolist())) == len(path)
    assert np.sum(np.diff(inside[path].astype(int)) != 0) == 3
    left = leave_from_shore(mesh, path, lakes.lake)
    assert len(set(left.tolist())) == len(left)
    assert all(left[k + 1] in mesh.nbr[mesh.ptr[left[k]]:mesh.ptr[left[k] + 1]]
               for k in range(len(left) - 1))
    assert left[0] == path[0] and left[-1] == path[-1]
    assert np.sum(np.diff(inside[left].astype(int)) != 0) == 3


def test_lake_nodes_are_left_out_of_province_calibration(
    world: WorldMap, tmp_path: Path
) -> None:
    path = build_world(WorldSpec(seed=7, columns=512), tmp_path, "w")
    recipe = sample_recipe(path)
    mesh = build_mesh(20_000, world.project.frame.radius_km * 1000, 2)
    land = land_on_mesh(world, mesh)
    coast = coast_distance(mesh, land)
    regions = geology_regions(world, recipe, mesh, land)
    # A lake in the middle of the largest authored region.
    counts = [
        int(np.sum(regions.region == k)) if regions.intents[k] is not None else 0
        for k in range(len(regions.intents))
    ]
    k = int(np.argmax(counts))
    node = int(np.flatnonzero(regions.region == k)[np.argmax(coast[regions.region == k])])
    lake = DrawnLake("lake-in", "Inmere", _circle(world.project.frame, _lonlat(mesh.xyz[node]),
                                                  RADIUS_KM))
    shapes = resolve_lakes(world, replace(recipe, lakes=(lake,)))
    placed = place_lakes(shapes, mesh, land, world.project.frame)
    assert placed.held == (True,) and placed.uplift_keep is not None
    relief = calibrated_relief(
        mesh, land, coast, regions, np.ones(mesh.size), seed=1, highland_seed=2,
        erodibility=4e-6, steps=20,
        step_yr=2.5e5, area_exponent=0.45, process_area_m2=1e10, iterations=1,
        uplift_keep=placed.uplift_keep, unmeasured=placed.mask,
    )
    measured = tuple(r.measured_m for r in relief.iterations[-1])
    assert measured == measure_regions(relief.run.elevation, regions, placed.mask)
    assert measure_regions(relief.run.elevation, regions)[k] != measured[k]
    assert np.all(relief.forcing.steady_uplift[placed.mask] == 0)


def test_rivers_into_and_through_lakes_hold_their_courses(
    world: WorldMap, built: PlanetResult
) -> None:
    assert built.metrics["non_descending_receivers"] == 0
    rivers = _report(built, "rivers")
    for name in ("Through", "Feeder"):
        assert rivers[name]["enforced"] is True and rivers[name]["honoured"] is True
        assert float(rivers[name]["followed_share"]) >= 0.95  # pyright: ignore[reportArgumentType]
    assert rivers["Feeder"]["ends_in_lake"] == "lake-rain"
    assert "where it reaches Rainmere" in str(rivers["Feeder"]["message"])
    assert built.courses is not None
    placed = _placed(world, built)
    skip = placed.mask
    held = built.courses.held(built.mesh.size, skip, cut=True)
    assert held is not None
    # No lake node on a course once the beds are cut.
    assert not np.any(held.on_course & skip) and not np.any(skip[held.nodes])
    k = built.courses.names.index("Feeder")
    feeder = built.courses.paths[k][: built.courses.drawn_nodes[k] + 1]
    assert placed.lake[feeder[-1]] == 1 and not np.any(skip[feeder[:-1]])
    # It runs on through Rainmere by the outlet the planet picked; Fullmere drains by Through.
    lakes = _report(built, "lakes")
    assert lakes["Fullmere"]["outlet"] is None
    outlet = lakes["Rainmere"]["outlet"]
    assert isinstance(outlet, dict) and outlet["found"] is True and outlet["river"] == "Feeder"
    # Through Fullmere: the course stops at the lake and starts again below it.
    path = built.courses.paths[built.courses.names.index("Through")]
    on = np.flatnonzero(placed.lake[path] == 0)
    assert len(on) and np.all(np.diff(on) == 1)
    below = path[on[-1] + 1:-1]
    entry = _report(built, "lakes")["Fullmere"]
    level, rim = float(entry["level_m"]), float(entry["rim_m"])  # pyright: ignore[reportArgumentType]
    assert np.all(built.elevation_m[below] < rim)
    # The lake keeps its level and drains onto the course below it.
    walk = _trace(built.flow.receiver, int(path[on[len(on) // 2]]))
    leaves = int(walk[np.flatnonzero(built.lakes.lake[walk] < 0)[0]])
    assert leaves in below.tolist()
    lake_id = int(built.lakes.lake[path[on[0]]])
    assert float(built.lakes.level_m[lake_id]) == pytest.approx(level, abs=0.05)
    # The river into the lake stands above its level.
    assert float(built.elevation_m[path[on[0] - 1]]) >= level


# On four-shores with its example geology: Ironflow, a 13,000 km river across the belt,
# through Glassmere, an always-full lake of 114,000 km² on its middle bend. With the
# lake's nodes left out of the course the lake was a dam on it: the river above filled
# and drained backwards, and the lake's water covered 1,050,000 km² outside its outline.
IRONFLOW = ((125.0, 100.0), (165.0, 88.0), (200.0, 90.0), (232.0, 100.0), (246.0, 112.0))
GLASSMERE = DrawnLake("lake-glassmere", "Glassmere", tuple(
    (200.0 + 2.0 * np.cos(t), 90.5 + 1.5 * np.sin(t))
    for t in np.linspace(0, 2 * np.pi, 12, endpoint=False).tolist()
), True)
SHORES = replace(SETTINGS, nodes=50_000)
# A second river drawn into Glassmere from below it leaves the lake's level within this
# of the level without it (m).
LEVEL_KEPT_M = 5.0


def _glassmere(rivers: tuple[DrawnRiver, ...]) -> PlanetResult:
    from geology_structures import example_recipe

    recipe = replace(example_recipe(), rivers=rivers, lakes=(GLASSMERE,))
    return generate_planet(open_world(FOUR_SHORES), SHORES, recipe)


def test_a_lake_on_a_long_river_holds_its_water_in_its_outline() -> None:
    built = _glassmere((DrawnRiver("river-ironflow", "Ironflow", IRONFLOW),))
    entry = _report(built, "lakes")["Glassmere"]
    assert entry["built"] is True and entry["honoured"] is True
    assert entry["outside_km2"] == 0.0 and float(entry["filled_share"]) >= 0.9  # pyright: ignore[reportArgumentType]
    assert "outside" not in str(entry["message"])
    river = _report(built, "rivers")["Ironflow"]
    assert river["honoured"] is True
    assert float(river["followed_share"]) >= 0.95  # pyright: ignore[reportArgumentType]
    assert built.metrics["non_descending_receivers"] == 0
    assert built.courses is not None and built.geology is not None
    shapes = resolve_lakes(planet_world(open_world(FOUR_SHORES), SHORES.seed), built.geology)
    placed = place_lakes(shapes, built.mesh, built.land, built.world.project.frame)
    path = built.courses.paths[0]
    on = np.flatnonzero(placed.lake[path] == 0)
    assert len(on) and np.all(np.diff(on) == 1)
    # No node of the river above the lake lies below the lake's level, and the water
    # leaves onto the course below it.
    level = float(built.lakes.level_m[built.lakes.lake[path[on[0]]]])
    assert np.all(built.elevation_m[path[: on[0]]] > level)
    walk = _trace(built.flow.receiver, int(path[on[len(on) // 2]]))
    leaves = int(walk[np.flatnonzero(built.lakes.lake[walk] < 0)[0]])
    assert leaves == path[on[-1] + 1]
    # Once the bed is cut, no lake node is on a course.
    held = built.courses.held(built.mesh.size, placed.mask, cut=True)
    assert held is not None and not np.any(held.on_course & placed.mask)
    # The river through it is its outlet: the planet picks none.
    assert entry["outlet"] is None and "picked" not in str(entry["message"])
    # A tile over the lake holds the river up to it and drains it into the river.
    _tile_holds_the_lake(built, path, on)


def _ends_in_glassmere(built: PlanetResult, names: Sequence[str]) -> np.ndarray:
    """Glassmere honoured with a river picked from it to the sea, and each of ``names``
    ending in it honoured and above its level; returns the outlet's nodes past the lake."""
    entry = _report(built, "lakes")["Glassmere"]
    assert entry["built"] is True and entry["honoured"] is True
    assert entry["outside_km2"] == 0.0 and float(entry["filled_share"]) >= 0.9  # pyright: ignore[reportArgumentType]
    outlet = entry["outlet"]
    assert isinstance(outlet, dict) and outlet["found"] is True and outlet["held"] is True
    assert outlet["reaches"] == "sea" and outlet["river"] == "Ironflow"
    assert "; the planet picked its outlet: a " in str(entry["message"])
    assert " km course to the sea near " in str(entry["message"])
    assert built.metrics["non_descending_receivers"] == 0
    assert built.courses is not None and built.geology is not None
    rivers = _report(built, "rivers")
    assert sorted(rivers) == sorted(names)  # the outlet is no drawn river
    shapes = resolve_lakes(planet_world(open_world(FOUR_SHORES), SHORES.seed), built.geology)
    inside = place_lakes(shapes, built.mesh, built.land, built.world.project.frame).lake == 0
    level = float(entry["level_m"])  # pyright: ignore[reportArgumentType]
    for name in names:
        assert rivers[name]["honoured"] is True and rivers[name]["ends_in_lake"] == GLASSMERE.id
        assert float(rivers[name]["followed_share"]) >= 0.95  # pyright: ignore[reportArgumentType]
        k = built.courses.names.index(name)
        drawn = built.courses.paths[k][: built.courses.drawn_nodes[k]]
        assert not np.any(inside[drawn])
        # No node of the river above the lake lies below the lake's level.
        assert np.all(built.elevation_m[drawn] > level - 0.05)
    # Ironflow is held on across the lake and to the sea; maps mark only its drawn part.
    k = built.courses.names.index("Ironflow")
    path, drawn = built.courses.paths[k], built.courses.drawn_nodes[k]
    assert inside[path[drawn]] and not built.land[path[-1]]
    past = path[drawn:-1][~inside[path[drawn:-1]]]
    assert len(past) > 3
    on_lake = np.flatnonzero(np.isin(path[drawn:-1], past, invert=True))
    assert np.all(np.diff(on_lake) == 1)  # it leaves the lake once
    authored = built.courses.authored(built.mesh.size)
    assert not authored[past].any() and built.courses.held_nodes(built.mesh.size)[past].all()
    # The lake's water leaves by the outlet and follows it to the sea.
    walk = _trace(built.flow.receiver, int(np.flatnonzero(inside)[0]))
    assert int(walk[np.flatnonzero(~inside[walk] & (built.lakes.lake[walk] < 0))[0]]) == past[0]
    assert followed_share(built.mesh, walk, built.mesh.xyz[past]) >= 0.95
    return past


@pytest.fixture(scope="module")
def ending() -> PlanetResult:
    """Ironflow ending in Glassmere."""
    return _glassmere((DrawnRiver("river-ironflow", "Ironflow", IRONFLOW[:3]),))


def test_a_river_ending_in_a_lake_drains_on_by_a_course_the_planet_picks(
    ending: PlanetResult,
) -> None:
    # Ironflow ending in Glassmere. Held as a dead end the river's trench and the lake
    # were one closed depression that spilled near its source: the river drained
    # backwards and 1,050,000 km² of the lake's water stood outside its outline.
    built = ending
    past = _ends_in_glassmere(built, ["Ironflow"])
    # A regional tile over the outlet holds it as a drawn course.
    share, rising, _ = _held_in_tile(
        RegionalParent.tiles_from(built), built, past, int(past[len(past) // 2])
    )
    assert share >= KEPT and rising == 0
    # A tile over the lake holds the river up to it and drains it into the outlet.
    assert built.courses is not None and built.geology is not None
    path = built.courses.paths[0]
    shapes = resolve_lakes(planet_world(open_world(FOUR_SHORES), SHORES.seed), built.geology)
    inside = place_lakes(shapes, built.mesh, built.land, built.world.project.frame).lake == 0
    _tile_holds_the_lake(built, path, np.flatnonzero(inside[path]))


def test_two_rivers_ending_in_a_lake_drain_by_one_outlet(ending: PlanetResult) -> None:
    # Northfeed comes in from the high ground to the north-west, 300-600 km from
    # Ironflow near the lake: the first river ending in the lake carries the outlet, the
    # second drains into the lake. Held down to the lake's lowest rim it pulled the lake
    # from 696 m to 216 m; held above the lake, it leaves the lake at its level.
    northfeed = DrawnRiver("river-northfeed", "Northfeed", ((185.0, 75.0), (199.5, 89.7)))
    built = _glassmere((DrawnRiver("river-ironflow", "Ironflow", IRONFLOW[:3]), northfeed))
    _ends_in_glassmere(built, ["Ironflow", "Northfeed"])
    level = float(_report(built, "lakes")["Glassmere"]["level_m"])  # pyright: ignore[reportArgumentType]
    alone = float(_report(ending, "lakes")["Glassmere"]["level_m"])  # pyright: ignore[reportArgumentType]
    assert abs(level - alone) <= LEVEL_KEPT_M
    assert built.courses is not None
    k = built.courses.names.index("Northfeed")
    assert built.courses.drawn_nodes[k] == len(built.courses.paths[k]) - 1


def test_a_river_drawn_into_a_lake_from_below_it_leaves_the_lake_as_it_was(
    ending: PlanetResult,
) -> None:
    # Eastfeed rises at about 640 m in Ironflow's coastal lowland, below the lake, and
    # crosses high ground to it. Held down into the lake it cut a trench through that
    # ground and took the lake's lowest rim, and so its level, down to its own: the lake
    # stood at 287 m instead of 696 m. Now the lake keeps its level and Eastfeed is the
    # input not honoured.
    eastfeed = DrawnRiver("river-eastfeed", "Eastfeed", ((232.0, 100.0), (201.0, 90.5)))
    built = _glassmere((DrawnRiver("river-ironflow", "Ironflow", IRONFLOW[:3]), eastfeed))
    alone = _report(ending, "lakes")["Glassmere"]
    entry = _report(built, "lakes")["Glassmere"]
    assert entry["honoured"] is True and entry["outside_km2"] == 0.0
    level, before = float(entry["level_m"]), float(alone["level_m"])  # pyright: ignore[reportArgumentType]
    assert abs(level - before) <= LEVEL_KEPT_M
    assert entry["outlet"] == alone["outlet"]
    rivers = _report(built, "rivers")
    assert rivers["Ironflow"]["honoured"] is True
    river = rivers["Eastfeed"]
    assert river["honoured"] is False and river["below_lake_from_km"] == 0.0
    assert float(river["source_m"]) < level <= float(river["lake_level_m"]) + 0.05  # pyright: ignore[reportArgumentType]
    because = str(river["not_honoured_because"])
    assert "below Glassmere's level" in because and "start it on ground higher" in because
    assert built.metrics["non_descending_receivers"] == 0
    # It was not held: no trench cut through the high ground on its line.
    assert built.courses is not None
    k = built.courses.names.index("Eastfeed")
    path = built.courses.paths[k][:-1]
    assert float(built.elevation_m[path].max()) > level + 1_000.0
    # Nor is it drawn or listed as held: maps and regional graphs show Ironflow alone.
    assert built.courses.held_length[k] == 0 and river["held_km"] == 0.0
    assert float(rivers["Ironflow"]["held_km"]) > 0.0  # pyright: ignore[reportArgumentType]
    own = path[~np.isin(path, built.courses.paths[built.courses.names.index("Ironflow")])]
    assert not built.courses.authored(built.mesh.size)[own].any()
    fixed = ~built.land | (built.lakes.lake >= 0)
    graph = course_sequences(
        built.courses, built.mesh, built.mesh.ptr, built.mesh.nbr, built.mesh.xyz,
        built.mesh.spacing_m, fixed,
    )
    assert graph is not None and not graph.on_course[own].any()


# Refusals, on the four-shores example, before any heavy work and writing nothing.
MIRRORMERE = DrawnLake(
    "lake-mirrormere", "Mirrormere", ((175.0, 90.0), (178.0, 90.0), (178.0, 93.0), (175.0, 93.0)),
)
POOL = DrawnLake("lake-pool", "Pool", ((60.0, 55.0), (70.0, 55.0), (70.0, 65.0), (60.0, 65.0)))
LAKE_REFUSALS = {
    "at sea": (
        (DrawnLake("lake-bad", "Bad", ((295.0, 95.0), (305.0, 95.0), (305.0, 105.0),
                                       (295.0, 105.0))),), (),
        "Bad: a lake must lie on land and be a simple outline.",
    ),
    "crossing itself": (
        (DrawnLake("lake-bad", "Bad", ((175.0, 90.0), (178.0, 93.0), (178.0, 90.0),
                                       (175.0, 93.0))),), (),
        "Bad: a lake must lie on land and be a simple outline.",
    ),
    "overlapping": (
        (MIRRORMERE, DrawnLake("lake-copy", "Copy", tuple(
            (x + 1.0, y) for x, y in MIRRORMERE.vertices
        ))), (),
        # The recipe file keeps lakes in ID order, and the later one is named second.
        "Copy and Mirrormere overlap; lakes may not overlap.",
    ),
    "entered twice": (
        (POOL,),
        (DrawnRiver("river-in", "In", ((80.0, 60.0), (65.0, 60.0), (65.0, 45.0), (67.0, 45.0),
                                       (67.0, 62.0))),),
        "In: a river may enter and leave Pool at most once.",
    ),
}


@pytest.mark.parametrize("case", list(LAKE_REFUSALS))
def test_lakes_the_world_cannot_hold_are_refused_before_any_work(
    case: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from geology_structures import example_recipe

    lakes, rivers, message = LAKE_REFUSALS[case]
    recipe = replace(example_recipe(), lakes=lakes, rivers=rivers)
    _refused(recipe, message, tmp_path, monkeypatch)


def test_the_editor_checks_lakes_and_estimates_the_size_that_holds_them() -> None:
    from geology_structures import example_recipe

    world = open_world(FOUR_SHORES)
    outlines = check_lakes(world, replace(example_recipe(), lakes=(MIRRORMERE, POOL)))
    assert [s.name for s in outlines.shapes] == ["Mirrormere", "Pool"]
    limits = lake_limits(outlines, 6_000)
    small = limits.lakes["lake-mirrormere"]
    assert small is not None and small.area_km2 < limits.least_km2
    assert small.needs == f"needs {small.needs_nodes:,} nodes" and small.needs_nodes > 6_000
    assert limits.lakes["lake-pool"] is None
    assert lake_limits(outlines, small.needs_nodes).lakes["lake-mirrormere"] is None
    with pytest.raises(ValueError, match="Mirrormere and Copy overlap"):
        check_lakes(world, replace(example_recipe(), lakes=LAKE_REFUSALS["overlapping"][0]))
    assert check_lakes(world, example_recipe()).shapes == ()


# Regional maps show a drawn lake as water at its level (ADR-0184): tiles of 20 km on
# an 800 km patch, wide enough for the lake and the course on both sides, and a
# level-1 window of the river tests' levels.
LEVEL_1 = RegionalSettings(
    spacing_km=30, process_area_km2=3_000, calibration_iterations=1, tile_km=1500, halo_km=200,
)


def _tile_holds_the_lake(built: PlanetResult, path: np.ndarray, on: np.ndarray) -> float:
    """A tile over the lake the course ``path`` crosses at ``on``: its water at the planet's
    level, drained at the course's outlet, and the course kept above and below the lake.
    Returns the lake's planet level."""
    node = int(path[on[len(on) // 2]])
    level = float(built.lakes.level_m[built.lakes.lake[node]])
    parent = RegionalParent.tiles_from(built)
    radius_m = built.mesh.radius_m
    region = world_patch(*_lonlat(built.mesh.xyz[node]), 800.0, TILE_KM, radius_m, 1)
    tile = enrich(parent, region, process_area_km2=600.0, iterations=3, seed=1)
    fixed = _tile_fixed(parent, region, tile)
    water = fixed & tile.land & ~region.boundary
    # Fixed water at the planet's level, less what young landforms add there.
    assert water[int(np.argmax(region.mesh.xyz @ built.mesh.xyz[node]))]
    assert np.all(tile.elevation_m[water] <= level + 1e-6)
    held = region_courses(parent, region, fixed)
    assert held is not None
    heads = [c for c in range(len(held.heads)) if held.heads[c] >= 0 and water[held.heads[c]]]
    exits = [c for c in range(len(held.exits)) if held.exits[c] >= 0 and water[held.exits[c]]]
    assert len(heads) == 1 and len(exits) == 1
    outlet = held.nodes[held.starts[heads[0]]:held.starts[heads[0] + 1]]
    # The lake drains at the course's outlet, below the lowest of its uneven water.
    flow = tile.run.flow
    reach = np.cos(1.3 * RADIUS_KM * 1e3 / radius_m)
    lake = water & (region.mesh.xyz @ built.mesh.xyz[node] > reach)
    assert flow.filled[outlet[0]] < flow.filled[lake].min()
    members = np.flatnonzero(lake)
    leaving = flow.receiver[members[flow.receiver[members] >= 0]]
    leaving = leaving[~water[leaving]]
    assert np.array_equal(np.unique(leaving), outlet[:1])
    # No ground beside the lake off the courses lies below it (``lake_floors``).
    owner = np.repeat(np.arange(region.mesh.size), np.diff(region.mesh.ptr))
    shore = np.zeros(region.mesh.size, dtype=bool)
    shore[region.mesh.nbr[lake[owner]]] = True
    shore &= tile.land & ~water & ~held.on_course & ~region.boundary
    assert np.all(flow.filled[shore] >= flow.filled[lake].min())
    # Held on both sides: the river traced from the course's head in the tile follows
    # its links off the lake, above and below it.
    links = _links(built, path, built.mesh.xyz[node], 0.85 * region.radius_m)
    own = np.flatnonzero(held.on_course)
    start = int(own[np.argmin(np.linalg.norm(region.mesh.xyz[own] - links[0], axis=1))])
    near = np.asarray(KDTree(region.mesh.xyz[water]).query(links)[0]) * radius_m
    off = near > 2 * TILE_KM * 1e3
    lake_links = np.flatnonzero(~off)
    river = region.mesh.xyz[_trace(flow.receiver, start)]
    for part in (links[: lake_links[0]], links[lake_links[-1] + 1:]):
        assert len(part) > 50
        assert _kept(river, part, 2 * TILE_KM * 1e3, radius_m) >= 0.95
    assert non_descending_receivers(flow.filled, flow.receiver, fixed) == 0
    return level


def test_a_tile_and_a_window_show_the_lake_at_its_level_and_hold_the_course(
    world: WorldMap, built: PlanetResult, tmp_path: Path
) -> None:
    assert built.courses is not None
    path = built.courses.paths[built.courses.names.index("Through")]
    on = np.flatnonzero(_placed(world, built).lake[path] == 0)
    node = int(path[on[len(on) // 2]])
    level = _tile_holds_the_lake(built, path, on)
    assert level == pytest.approx(float(_report(built, "lakes")["Fullmere"]["level_m"]), abs=0.05)  # pyright: ignore[reportArgumentType]
    window = region_window(
        RegionalParent.from_result(built), "p" * 64, tmp_path, _lonlat(built.mesh.xyz[node]),
        150.0, level=1, levels=(LEVEL_1,), pixels=64, workers=1,
    ).window
    centre = window.pixels // 2
    assert window.lakes[centre, centre]
    assert float(np.median(window.elevation_m[window.lakes])) == pytest.approx(level, abs=0.5)


def test_the_command_line_prints_the_lake_report(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    from geology_structures import example_recipe

    from map_maker.cli import main
    from map_maker.terrain.adapters.world_geology import write_geology

    geology = tmp_path / "lakes.geology.json"
    write_geology(replace(example_recipe(), lakes=(POOL, MIRRORMERE)), geology, None)
    target = tmp_path / "build"
    assert main([
        "world", "planet", str(FOUR_SHORES), "--output", str(target), "--geology", str(geology),
        "--nodes", "6000", "--duration-myr", "4", "--climate-passes", "0", "--width", "256",
    ]) == 0
    printed = capsys.readouterr().out.splitlines()
    manifest = json.loads((target / "manifest.json").read_text(encoding="utf-8"))
    lines = structure_report(manifest["metrics"])
    assert sorted(line.name for line in lines) == ["Mirrormere", "Pool"]
    entries = {e["name"]: e for e in manifest["metrics"]["structures"]["lakes"]}
    assert entries["Pool"]["built"] is True and entries["Mirrormere"]["built"] is False
    assert all(line.message in printed for line in lines)
    warnings = [line.warning for line in lines if line.warning]
    assert printed[-len(warnings):] == warnings
    assert any(w.startswith("WARNING: drawn lake Mirrormere is not honoured: it is skipped")
               for w in warnings)


def test_a_window_lake_reaches_no_way_up_a_drawn_river_and_drains_only_into_one() -> None:
    # Window cells of 5 km about a lake 50 km across, a river coming in from the west
    # and one leaving to the east, on flat ground 1 m above the lake: lake water would
    # reach up the first and run out anywhere.
    radius_m = 6.371e6
    grid = WorldGrid.for_pixels(5e3, radius_m, 1)
    centre = _xyz(0.0, 0.0)
    cells = grid.disc(centre, 200e3)
    km = np.arccos(np.clip(cells.xyz @ centre, -1, 1)) * radius_m / 1e3
    east = np.degrees(np.arctan2(cells.xyz[:, 1], cells.xyz[:, 0]))
    lat = np.degrees(np.arcsin(cells.xyz[:, 2]))
    lake = km <= 50.0
    row = np.abs(lat) <= 0.6 * grid.cell_m / radius_m * 180 / np.pi
    into = row & (east < 0) & ~lake & (km < 180)
    out = row & (east > 0) & ~lake & (km < 180)
    reach = 2 * 5e3
    up = up_courses(cells, into | out, lake, reach)
    lakeward = into & (km < 50 + reach / 1e3 - 2 * grid.cell_m / 1e3)
    assert not up[lake].any() and not up[lakeward].any() and up[into & (km > 70)].all()
    # The river leaving the lake: walls on every shore cell but near its first cell.
    nodes = np.flatnonzero(out)
    nodes = nodes[np.argsort(km[nodes])]
    first = int(nodes[0])
    around = cells.nbr[cells.ptr[first]:cells.ptr[first + 1]]
    head = int(around[lake[around]][0])
    held = CoursePaths(
        nodes, np.array([0, len(nodes)]), np.array([-1]), np.array([head]), out,
    )
    level = np.full(cells.size, 10.0)
    z = np.where(lake, 10.0, 11.0)
    walled = outlet_walls(cells, z, lake, lake, held, level, reach)
    owner = np.repeat(np.arange(cells.size), np.diff(cells.ptr))
    shore = np.zeros(cells.size, dtype=bool)
    shore[cells.nbr[lake[owner]]] = True
    shore &= ~lake
    near_first = np.linalg.norm(cells.xyz - cells.xyz[first], axis=1) * radius_m <= reach
    assert np.all(walled[shore & ~near_first & ~out] > 10.0 + LAKE_SHORE_M)
    assert np.array_equal(walled[~shore | near_first | out], z[~shore | near_first | out])


def test_a_tile_floors_the_ground_about_a_lake_a_course_meets_at_its_level() -> None:
    # Amere's ground on a bare mesh: the parent lake's cover falls from 1 inside to 0 at
    # its rim. A course leaving the lake floors the land the cover reaches, off the
    # course, at the lake's lowest node; with no course meeting a lake there is none.
    mesh = build_mesh(20_000, 6.371e6, 2)
    land = mesh.xyz[:, 2] > -0.2
    inside = _bare_lakes(mesh, land, [AMERE]).lake == 0
    distance = np.arccos(np.clip(mesh.xyz @ _xyz(*AMERE), -1, 1)) * mesh.radius_m
    cover = np.clip(1 - (distance - 350e3) / mesh.spacing_m, 0, 1)
    level = np.where(inside, 100.0 + np.arange(mesh.size) % 3, 0.0)
    head = int(np.flatnonzero(inside)[0])
    out = np.flatnonzero(~inside & land & (cover > 0) & rims(mesh, inside))[:3]
    on = np.zeros(mesh.size, dtype=bool)
    on[out] = True
    courses = CoursePaths(out, np.array([0, len(out)]), np.array([-1]), np.array([head]), on)
    floor = lake_floors(mesh, land, inside, cover, level, courses)
    assert floor is not None
    band = land & ~inside & (cover > 0) & ~on
    assert np.all(floor[band] == 100.0) and np.all(np.isneginf(floor[~band]))
    away = CoursePaths(out, np.array([0, len(out)]), np.array([-1]), np.array([-1]), on)
    assert lake_floors(mesh, land, inside, cover, level, away) is None


def test_a_named_exit_drains_only_the_part_of_a_lake_it_lies_beside() -> None:
    # One crossed group in two parts, as a lake cut by a tile's rim: the exit named
    # beside one part drains that part; the other keeps its own way to the sea.
    mesh = build_mesh(20_000, 6.371e6, 2)
    land = mesh.xyz[:, 2] > -0.2
    h = np.where(land, 1000.0 * (mesh.xyz[:, 2] + 0.2), 0.0)
    group = np.full(mesh.size, -1, dtype=np.int64)
    parts = [land & (mesh.xyz @ _xyz(lon, 30.0) > np.cos(400e3 / mesh.radius_m))
             for lon in (0.0, 40.0)]
    for part in parts:
        group[part] = 0
        h[part] = h[part].max()
    a, b = parts
    shore = np.flatnonzero(rims(mesh, a) & land)
    at = int(shore[np.argmin(h[shore])])
    water = ~land | a | b
    flow = route(mesh, h, water, crossed=group, exits=np.array([at]))
    for start in np.flatnonzero(a | b).tolist():
        walk = _trace(flow.receiver, start)
        assert not land[walk[-1]]  # every member reaches the sea
        assert (at in walk.tolist()) == bool(a[start])


@pytest.mark.parametrize("fraction", [0.5, 0.7])
def test_a_tile_drains_the_lake_at_the_course_outlet_along_the_course(
    world: WorldMap, fraction: float
) -> None:
    # Fullmere halfway and seven-tenths along course 1's first leg, where the course runs
    # along the shore below the lake (630c85f's tile kept 0.53 below the lake halfway).
    lake = replace(_lakes(world)[0], vertices=_circle(world.project.frame, _point(fraction),
                                                      RADIUS_KM))
    recipe = replace(blank_geology(world.project), rivers=(_river(world, "through", COURSES[0]),),
                     lakes=(lake,))
    built = generate_planet(world, SETTINGS, recipe)
    assert built.courses is not None
    path = built.courses.paths[0]
    on = np.flatnonzero(_placed(world, built).lake[path] == 0)
    assert _report(built, "lakes")["Fullmere"]["honoured"] is True
    _tile_holds_the_lake(built, path, on)
