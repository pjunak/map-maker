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
    SETTINGS,
    TILE_KM,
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
from map_maker.terrain.pipeline.planet_courses import line_coast_m, resolve_courses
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
from map_maker.terrain.pipeline.planet_evolution import calibrated_relief
from map_maker.terrain.pipeline.planet_forcing import (
    coast_distance,
    geology_regions,
    land_on_mesh,
    measure_regions,
)
from map_maker.terrain.pipeline.planet_lakes import balance_lakes
from map_maker.terrain.pipeline.planet_mesh import build_mesh
from map_maker.terrain.pipeline.planet_metrics import non_descending_receivers
from map_maker.terrain.pipeline.planet_patch import world_patch
from map_maker.terrain.pipeline.planet_poles import planet_world
from map_maker.terrain.pipeline.planet_regional import RegionalParent, enrich, region_courses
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
        mesh, land, coast, regions, np.ones(mesh.size), seed=1, erodibility=4e-6, steps=20,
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
    feeder = built.courses.paths[built.courses.names.index("Feeder")]
    assert placed.lake[feeder[-1]] == 1 and not np.any(skip[feeder[:-1]])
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


def _glassmere(river: tuple[tuple[float, float], ...]) -> PlanetResult:
    from geology_structures import example_recipe

    recipe = replace(
        example_recipe(), rivers=(DrawnRiver("river-ironflow", "Ironflow", river),),
        lakes=(GLASSMERE,),
    )
    return generate_planet(open_world(FOUR_SHORES), SHORES, recipe)


def test_a_lake_on_a_long_river_holds_its_water_in_its_outline() -> None:
    built = _glassmere(IRONFLOW)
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
    assert leaves in path[on[-1] + 1:].tolist()
    # Once the bed is cut, no lake node is on a course.
    held = built.courses.held(built.mesh.size, placed.mask, cut=True)
    assert held is not None and not np.any(held.on_course & placed.mask)


def test_a_lake_flooding_past_its_outline_is_reported_not_honoured() -> None:
    # Ironflow ending in Glassmere: the lake has no outlet below the river's valley,
    # whose lower reach the lake's basin holds (an open defect); the report says so.
    built = _glassmere(IRONFLOW[:3])
    entry = _report(built, "lakes")["Glassmere"]
    outside = float(entry["outside_km2"])  # pyright: ignore[reportArgumentType]
    assert outside > OUTSIDE_SHARE * float(entry["outline_km2"])  # pyright: ignore[reportArgumentType]
    assert entry["honoured"] is False
    assert f"{outside:,.0f} km² of it outside the outline" in str(entry["message"])
    assert "stands outside its outline" in str(entry["not_honoured_because"])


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
    assert len(leaving) and np.all(np.isin(leaving, outlet))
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
