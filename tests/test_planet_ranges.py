# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
# pyright: reportPrivateUsage=false
"""Drawn ranges on the planet (ADR-0185)."""

from collections.abc import Sequence
from dataclasses import replace
from itertools import pairwise
from pathlib import Path

import numpy as np
import pytest
from test_planet_rivers import COURSES, _lonlat, _river, _unit

from benchmarks.planet.synthetic_world import WorldSpec, build_world
from map_maker.terrain.application.structure_report import structure_report
from map_maker.terrain.application.world import open_world
from map_maker.terrain.application.world_ranges import check_ranges, range_limits
from map_maker.terrain.domain.geometry import Point2D
from map_maker.terrain.domain.landforms import LandformSettings
from map_maker.terrain.domain.planet import (
    PLANET_FORCING_STAGE_ID,
    PLANET_HIGHLANDS_STAGE_ID,
    PLANET_MESH_STAGE_ID,
    PlanetSettings,
)
from map_maker.terrain.domain.seeds import stage_seed
from map_maker.terrain.domain.world import WorldFrame
from map_maker.terrain.domain.world_geology import (
    GeologyProfile,
    GeologyProvince,
    WorldGeologyRecipe,
    blank_geology,
)
from map_maker.terrain.domain.world_structures import DrawnLake, DrawnRange
from map_maker.terrain.pipeline import planet_ground as planet_module
from map_maker.terrain.pipeline.planet import PlanetResult, generate_planet
from map_maker.terrain.pipeline.planet_forcing import (
    BELT_UPLIFT,
    build_forcing,
    coast_distance,
    geology_regions,
    land_on_mesh,
    measure_regions,
)
from map_maker.terrain.pipeline.planet_highlands import HIGHLAND_LIFT
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, build_mesh
from map_maker.terrain.pipeline.planet_poles import planet_world
from map_maker.terrain.pipeline.planet_ranges import (
    CAP,
    FRONT_BLEND,
    FRONT_RAGGED,
    RESOLVED_SPACINGS,
    RMS_TOLERANCE,
    SUMMIT_TOLERANCE,
    WANDER_SHORT_M,
    PlacedRanges,
    RangeCalibration,
    crest_coordinates,
    initial_scales,
    place_ranges,
    range_seed,
    resolve_ranges,
    wander_amplitude_m,
    wander_line,
    wander_on_land,
)
from map_maker.terrain.pipeline.world import WorldMap

ROOT = Path(__file__).resolve().parents[1]
FOUR_SHORES = ROOT / "examples/world/four-shores.world.json"
# 80,000 nodes (80 km apart) shape a 650 km composite (main half-width 130 km) and a
# 260 km single ridge (half-width 130 km); 20,000 nodes (160 km) carry both.
SETTINGS = PlanetSettings(nodes=80_000, duration_myr=6.0, step_kyr=250.0, climate_passes=0)
COARSE = replace(SETTINGS, nodes=20_000)
# On the synthetic world (the 2026-11-25 design's ranges, with widths for these sizes):
# Spine runs north along lon 4.6 and crosses the southern plate-belt arc near its south
# end; Hillridge stands inside a hills province; Beltside runs beside the western
# continent's north-south plate belt, its foot edge about 100 km from the belt's axis,
# and the river tests' course 3 crosses it.
SPINE = ((4.604, -56.571), (4.604, -51.715), (4.604, -48.477), (4.604, -45.239),
         (4.604, -40.383))
HILLRIDGE = ((14.860, -52.055), (14.015, -48.092), (13.369, -44.071))
BELT_AXIS = ((-132.6, -8.0), (-131.0, -3.0), (-129.0, 0.0), (-128.0, 4.5))
BELTSIDE_OFFSET_KM = 230.0
PROVINCE_TARGET_M = 1400.0  # a hills landform: 1,000 m base and 1,000 m relief


def _source(frame: WorldFrame, points: Sequence[tuple[float, float]]) -> tuple[Point2D, ...]:
    out = [frame.lonlat_to_source(points[0])]
    for p in points[1:]:
        x, y = frame.lonlat_to_source(p)
        x += round((out[-1][0] - x) / frame.width) * frame.width
        out.append((x, y))
    return tuple(out)


def _beside(points: Sequence[tuple[float, float]], km: float, radius_km: float) -> list[
    tuple[float, float]
]:
    """``points`` moved ``km`` to the right of the line they draw."""
    units = [_unit(*p) for p in points]
    out = []
    for k, v in enumerate(units):
        ahead = units[min(k + 1, len(units) - 1)] - units[max(k - 1, 0)]
        side = np.cross(v, ahead)
        side /= np.linalg.norm(side)
        out.append(_lonlat(v - km / radius_km * side))
    return out


def _circle(frame: WorldFrame, centre: np.ndarray, radius_km: float) -> tuple[Point2D, ...]:
    east = np.cross([0.0, 0.0, 1.0], centre)
    east /= np.linalg.norm(east)
    north = np.cross(centre, east)
    a = radius_km / frame.radius_km
    return _source(frame, [
        _lonlat(np.cos(a) * centre + np.sin(a) * (np.cos(t) * east + np.sin(t) * north))
        for t in np.linspace(0, 2 * np.pi, 24, endpoint=False)
    ])


def _ranges(world: WorldMap) -> tuple[DrawnRange, ...]:
    frame = world.project.frame
    return (
        DrawnRange("range-spine", "Spine", _source(frame, SPINE),
                   (2500.0, 4500.0, 1500.0, 4000.0, 2000.0), 650.0, "left"),
        DrawnRange("range-hillridge", "Hillridge", _source(frame, HILLRIDGE),
                   (2500.0, 3500.0, 2800.0), 260.0, "none"),
        DrawnRange("range-beltside", "Beltside",
                   _source(frame, _beside(BELT_AXIS, BELTSIDE_OFFSET_KM, frame.radius_km)),
                   (2000.0, 2800.0, 2600.0, 2200.0), 260.0, "none"),
    )


def _recipe(world: WorldMap, ranges: bool = True) -> WorldGeologyRecipe:
    frame = world.project.frame
    centre = HILLRIDGE[1]
    corners = [(centre[0] + dx, centre[1] + dy) for dx, dy in ((-7, -5), (7, -5), (7, 5), (-7, 5))]
    province = GeologyProvince(
        "province-hills", "Hills", tuple(frame.lonlat_to_source(c) for c in corners), 10,
        GeologyProfile("stable-interior",
                       landform=LandformSettings("hills", 1000.0, 1000.0, 150.0)),
    )
    # A lake on the Spine's east flank, inside its foot.
    middle = _unit(*SPINE[1])
    east = np.cross([0.0, 0.0, 1.0], middle)
    east /= np.linalg.norm(east)
    site = middle + 200.0 / frame.radius_km * east
    tarn = DrawnLake("lake-tarn", "Tarn", _circle(frame, site / np.linalg.norm(site), 150.0), True)
    return replace(
        blank_geology(world.project), provinces=(province,),
        rivers=(_river(world, "crossing", COURSES[2]),),
        lakes=(tarn,) if ranges else (),
        ranges=_ranges(world) if ranges else (),
    )


@pytest.fixture(scope="module")
def world(tmp_path_factory: pytest.TempPathFactory) -> WorldMap:
    folder = tmp_path_factory.mktemp("w")
    return open_world(build_world(WorldSpec(seed=7, columns=512), folder, "w"))


@pytest.fixture(scope="module")
def built(world: WorldMap) -> PlanetResult:
    return generate_planet(world, SETTINGS, _recipe(world))


@pytest.fixture(scope="module")
def coarse(world: WorldMap) -> PlanetResult:
    return generate_planet(world, COARSE, _recipe(world))


def _report(result: PlanetResult, kind: str = "ranges") -> dict[str, dict[str, object]]:
    structures = result.metrics["structures"]
    assert isinstance(structures, dict)
    return {e["name"]: e for e in structures[kind]}  # pyright: ignore[reportUnknownVariableType]


def _vertices(entry: dict[str, object]) -> list[dict[str, object]]:
    return entry["vertices"]  # pyright: ignore[reportReturnType]


def _bare(world: WorldMap, nodes: int) -> tuple[WorldMap, SphereMesh, np.ndarray, PlacedRanges]:
    seed = SETTINGS.seed
    shown = planet_world(world, seed)
    mesh = build_mesh(nodes, shown.project.frame.radius_km * 1000,
                      stage_seed(seed, PLANET_MESH_STAGE_ID))
    land = land_on_mesh(shown, mesh)
    lines = resolve_ranges(shown, _recipe(shown), seed)
    return shown, mesh, land, place_ranges(lines, mesh, land)


def test_a_composite_and_a_single_ridge_are_shaped_and_calibrated(built: PlanetResult) -> None:
    assert built.metrics["non_descending_receivers"] == 0
    report = _report(built)
    for name in ("Spine", "Hillridge"):
        entry = report[name]
        assert entry["shaped"] is True and entry["needs_nodes"] is None
        assert entry["calibration_runs"] == SETTINGS.calibration_iterations + 4
        assert float(entry["rms_pct"]) <= 100 * RMS_TOLERANCE  # pyright: ignore[reportArgumentType]
        for vertex in _vertices(entry):
            if vertex["kind"] != "pass":
                assert abs(float(vertex["miss_pct"])) <= 100 * SUMMIT_TOLERANCE  # pyright: ignore[reportArgumentType]
    assert report["Spine"]["profile"] == "composite"
    assert report["Hillridge"]["profile"] == "single ridge"
    # The pass is reported, not held.
    (pass_,) = [v for v in _vertices(report["Spine"]) if v["kind"] == "pass"]
    assert pass_["vertex"] == 2 and pass_["crest_m"] is not None


def test_a_range_inside_a_province_meets_both_targets(built: PlanetResult) -> None:
    regions = built.regions
    assert regions is not None
    assert built.geology is not None
    lines = resolve_ranges(built.world, built.geology, SETTINGS.seed)
    feet = place_ranges(lines, built.mesh, built.land).feet
    k = regions.names.index("Hills")
    measured = measure_regions(built.elevation_m, regions, feet)[k]
    assert measured is not None
    assert abs(measured / PROVINCE_TARGET_M - 1) <= 0.05
    assert _report(built)["Hillridge"]["honoured"] is True


def test_a_range_beside_a_plate_belt_replaces_the_belt_under_it(
    world: WorldMap, built: PlanetResult
) -> None:
    _, mesh, land, placed = _bare(world, SETTINGS.nodes)
    coast = coast_distance(mesh, land)
    forcing = build_forcing(
        mesh, land, coast, None, np.ones(0), stage_seed(SETTINGS.seed, PLANET_FORCING_STAGE_ID),
        SETTINGS.erodibility, SETTINGS.duration_myr * 1e6,
        highland_seed=stage_seed(SETTINGS.seed, PLANET_HIGHLANDS_STAGE_ID),
    )
    beltside = placed.ranges[2]
    # With no belt of its own, the range leaves at most CAP times the median uplift of
    # the land beside it outside the plate belt.
    flat = placed.apply(forcing, land, mesh.xyz, [np.zeros_like(s) for s in
                                                  initial_scales(placed.lines)])
    idx, d = beltside.nodes, beltside.distance_m
    before = forcing.steady_uplift[idx]
    foot = land[idx] & (d < 130e3)
    assert before[foot].max() > 0.2 * BELT_UPLIFT  # the plate belt reaches under the range
    # Wholly replaced within FRONT_BLEND of the foot inside its edge, which lies at least
    # 1 - FRONT_RAGGED feet out.
    core = land[idx] & (d < (1 - FRONT_RAGGED - FRONT_BLEND) * 130e3)
    quiet = land[idx] & (d > 130e3) & (d < 260e3) & (before < 0.1 * BELT_UPLIFT)
    limit = CAP * float(np.median(before[quiet]))
    assert before[core].mean() > 2 * limit
    assert flat.steady_uplift[idx][core].mean() <= limit
    entry = _report(built)["Beltside"]
    assert entry["shaped"] is True
    # Beside a plate belt the belt's rivers cross the ridge: a stretch they hold down is
    # flagged not reachable, with the river that does it; the others meet the tolerance.
    stretches: list[dict[str, object]] = entry["stretches"]  # pyright: ignore[reportAssignmentType]
    held = [s for s in stretches if s["reachable"] and s["crest_m"] is not None]
    misses = [100 * (float(s["crest_m"]) / float(s["drawn_m"]) - 1) for s in held]  # pyright: ignore[reportArgumentType]
    assert np.sqrt(np.mean(np.square(misses))) <= 100 * RMS_TOLERANCE
    for s in stretches:
        if not s["reachable"]:
            assert s["gap_river_km2"] is None or float(s["gap_river_km2"]) >= 5_000  # pyright: ignore[reportArgumentType]
    # Not honoured for them, the warning says what holds them down and what to do.
    if not entry["honoured"] and any(not s["reachable"] for s in stretches):
        because = str(entry["not_honoured_because"])
        assert "held down where rivers cross the crest" in because or "no longer rise" in because
        (line,) = [r for r in structure_report(built.metrics) if r.name == "Beltside"]
        assert line.warning is not None and because in line.warning


# A single ridge drawn at one height along the Spine's northern leg, where the
# southern-hemisphere plate belt crosses it.
ACROSS_BELT = ((4.604, -46.0), (4.604, -43.2), (4.604, -40.383))


def test_a_range_across_a_plate_belt_stands_at_its_drawn_height(world: WorldMap) -> None:
    frame = world.project.frame
    drawn = DrawnRange("range-across", "Across", _source(frame, ACROSS_BELT),
                       (1500.0, 1500.0, 1500.0), 260.0, "none")
    recipe = replace(blank_geology(world.project), ranges=(drawn,))
    shown = planet_world(world, SETTINGS.seed)
    mesh = build_mesh(SETTINGS.nodes, frame.radius_km * 1000,
                      stage_seed(SETTINGS.seed, PLANET_MESH_STAGE_ID))
    land = land_on_mesh(shown, mesh)
    placed = place_ranges(resolve_ranges(shown, recipe, SETTINGS.seed), mesh, land)
    forcing = build_forcing(
        mesh, land, coast_distance(mesh, land), None, np.ones(0),
        stage_seed(SETTINGS.seed, PLANET_FORCING_STAGE_ID), SETTINGS.erodibility,
        SETTINGS.duration_myr * 1e6,
        highland_seed=stage_seed(SETTINGS.seed, PLANET_HIGHLANDS_STAGE_ID),
    )
    applied = placed.apply(forcing, land, mesh.xyz, initial_scales(placed.lines))
    (line,), (across,) = placed.lines, placed.ranges
    idx, d = across.nodes, across.distance_m
    foot = max(line.foot_m, across.half_m)
    # The belt reaches under the range and on beyond it.
    belt = forcing.steady_uplift[idx] > 0.1 * BELT_UPLIFT
    assert (land[idx] & belt & (d < 0.5 * foot)).any()
    beyond = land[idx] & (d > foot)
    assert (beyond & belt).any()
    # Beyond the range's width the belt is unchanged, uplift and rock alike; under its
    # crest, rock and uplift are the range's, the belt's soft rock gone with its uplift.
    for field in ("steady_uplift", "erodibility"):
        assert np.array_equal(getattr(applied, field)[idx][beyond],
                              getattr(forcing, field)[idx][beyond])
    core = land[idx] & (d < (1 - FRONT_RAGGED - FRONT_BLEND) * foot)
    assert forcing.shield_rock is not None
    assert np.allclose(applied.erodibility[idx][core],
                       (forcing.erodibility * forcing.shield_rock)[idx][core])
    # Built, it stands at its drawn height along the whole crest, belt crossing included.
    entry = _report(generate_planet(world, SETTINGS, recipe))["Across"]
    assert entry["shaped"] is True
    stretches: list[dict[str, object]] = entry["stretches"]  # pyright: ignore[reportAssignmentType]
    assert sum(s["crest_m"] is not None for s in stretches) >= 4
    assert float(entry["rms_pct"]) <= 100 * RMS_TOLERANCE  # pyright: ignore[reportArgumentType]


def test_a_drawn_range_takes_a_collision_highland_s_lift_under_it(world: WorldMap) -> None:
    frame = world.project.frame
    drawn = DrawnRange("range-across", "Across", _source(frame, ACROSS_BELT),
                       (1500.0, 1500.0, 1500.0), 260.0, "none")
    recipe = replace(blank_geology(world.project), ranges=(drawn,))
    shown = planet_world(world, SETTINGS.seed)
    mesh = build_mesh(COARSE.nodes, frame.radius_km * 1000,
                      stage_seed(SETTINGS.seed, PLANET_MESH_STAGE_ID))
    land = land_on_mesh(shown, mesh)
    placed = place_ranges(resolve_ranges(shown, recipe, SETTINGS.seed), mesh, land)
    forcing = build_forcing(
        mesh, land, coast_distance(mesh, land), None, np.ones(0),
        stage_seed(SETTINGS.seed, PLANET_FORCING_STAGE_ID), SETTINGS.erodibility,
        SETTINGS.duration_myr * 1e6,
        highland_seed=stage_seed(SETTINGS.seed, PLANET_HIGHLANDS_STAGE_ID),
    )
    # A highland over all land, to see where the drawn range takes it away.
    lifted = np.where(land, HIGHLAND_LIFT, 0.0)
    everywhere = replace(forcing, highland_lift=lifted,
                         highland_height_m=np.where(land, 3000.0, 0.0))
    applied = placed.apply(everywhere, land, mesh.xyz, initial_scales(placed.lines))
    assert applied.highland_lift is not None
    (line,), (across,) = placed.lines, placed.ranges
    idx, d = across.nodes, across.distance_m
    foot = max(line.foot_m, across.half_m)
    core = land[idx] & (d < (1 - FRONT_RAGGED - FRONT_BLEND) * foot)
    beyond = land[idx] & (d > foot)
    assert core.any() and beyond.any()
    assert np.all(applied.highland_lift[idx][core] == 0)
    assert np.all(applied.highland_lift[idx][beyond] == HIGHLAND_LIFT)
    outside = np.ones(mesh.size, dtype=bool)
    outside[idx] = False
    assert np.array_equal(applied.highland_lift[outside], lifted[outside])


def test_a_river_across_a_range_cuts_a_gorge_and_both_are_reported(built: PlanetResult) -> None:
    river = _report(built, "rivers")["Crossing"]
    assert river["enforced"] is True and river["honoured"] is True
    assert float(river["deepest_cut_m"]) > 300.0  # pyright: ignore[reportArgumentType]
    entry = _report(built)["Beltside"]
    stretches: list[dict[str, object]] = entry["stretches"]  # pyright: ignore[reportAssignmentType]
    crossed = [s for s in stretches if s["crossed"]]
    assert crossed and all(s["crest_m"] is None for s in crossed)
    assert "crossed by a drawn river or lake" in str(entry["message"])


def test_uplift_beyond_the_foot_is_the_generated_uplift(
    world: WorldMap, built: PlanetResult
) -> None:
    shown, mesh, land, placed = _bare(world, SETTINGS.nodes)
    coast = coast_distance(mesh, land)
    regions = geology_regions(shown, _recipe(shown), mesh, land)
    forcing = build_forcing(
        mesh, land, coast, regions, np.ones(len(regions.intents)),
        stage_seed(SETTINGS.seed, PLANET_FORCING_STAGE_ID), SETTINGS.erodibility,
        SETTINGS.duration_myr * 1e6,
        highland_seed=stage_seed(SETTINGS.seed, PLANET_HIGHLANDS_STAGE_ID),
    )
    applied = placed.apply(forcing, land, mesh.xyz, initial_scales(placed.lines))
    touched = np.zeros(mesh.size, dtype=bool)  # uplift: within the foot
    blended = np.zeros(mesh.size, dtype=bool)  # basins: back beyond the mirrored edge
    for line, r in zip(placed.lines, placed.ranges, strict=True):
        foot = max(line.foot_m, r.half_m * (2.5 if line.composite else 1.0))
        touched[r.nodes[r.distance_m <= foot]] = True
        blended[r.nodes[r.distance_m <= (1 + FRONT_RAGGED + FRONT_BLEND) * foot]] = True
        # Under the whole foot basins are gone.
        inner = r.nodes[r.distance_m <= foot]
        assert forcing.basin_depth_m is not None and applied.basin_depth_m is not None
        assert np.all(applied.basin_depth_m[inner] == 0)
    assert touched.any() and not touched.all()
    assert np.array_equal(applied.steady_uplift[~touched], forcing.steady_uplift[~touched])
    assert np.array_equal(applied.pulse_uplift[~touched], forcing.pulse_uplift[~touched])
    assert forcing.basin_depth_m is not None and applied.basin_depth_m is not None
    assert np.array_equal(applied.basin_depth_m[~blended], forcing.basin_depth_m[~blended])
    # The rock changes only where the uplift is replaced, inside the foot.
    assert np.array_equal(applied.erodibility[~touched], forcing.erodibility[~touched])
    # And the build's own forcing differs from the generated one only near its ranges.
    built_regions = built.regions
    assert built_regions is not None
    generated = build_forcing(
        built.mesh, built.land, built.coast_m, built_regions,
        np.array([r.scale for r in built.calibration[-1]]),
        stage_seed(SETTINGS.seed, PLANET_FORCING_STAGE_ID), SETTINGS.erodibility,
        SETTINGS.duration_myr * 1e6,
        highland_seed=stage_seed(SETTINGS.seed, PLANET_HIGHLANDS_STAGE_ID),
    )
    far = ~blended  # the drawn lake lies in the Spine's foot, its fade within reach
    # The build's uplift also holds the collision highlands' lift its surface received.
    assert generated.highland_lift is not None and built.forcing.highland_lift is None
    lifted = generated.highland_lift > 0
    assert np.array_equal(built.forcing.steady_uplift[far & ~lifted],
                          generated.steady_uplift[far & ~lifted])
    extra = (built.forcing.steady_uplift - generated.steady_uplift)[far & lifted]
    assert np.all((extra >= 0) & (extra <= generated.highland_lift[far & lifted] + 1e-12))


def test_a_range_too_narrow_for_the_mesh_is_carried_and_reported(
    world: WorldMap, coarse: PlanetResult
) -> None:
    for entry in _report(coarse).values():
        assert entry["shaped"] is False and entry["honoured"] is False
        assert entry["calibration_runs"] == 0
        needs = int(entry["needs_nodes"])  # pyright: ignore[reportArgumentType]
        assert COARSE.nodes < needs <= 80_000
        assert str(entry["message"]).startswith(f"{entry['name']} is carried, not shaped")
        assert f"it needs {needs:,} nodes" in str(entry["not_honoured_because"])
    # One test decides shaping and widening: below 1.5 spacings the main half-width is
    # widened to 1.5 spacings and the range is not calibrated there.
    for nodes in (COARSE.nodes, SETTINGS.nodes):
        _, mesh, _, placed = _bare(world, nodes)
        least = RESOLVED_SPACINGS * mesh.spacing_m
        for line, r in zip(placed.lines, placed.ranges, strict=True):
            assert r.shaped == (line.main_half_m >= least)
            assert r.half_m == max(line.main_half_m, least)
        assert placed.calibrating == (nodes == SETTINGS.nodes)


def test_drawn_ranges_are_deterministic(world: WorldMap, coarse: PlanetResult) -> None:
    again = generate_planet(world, COARSE, _recipe(world))
    assert np.array_equal(again.elevation_m, coarse.elevation_m)
    assert np.array_equal(again.forcing.steady_uplift, coarse.forcing.steady_uplift)
    assert again.metrics["structures"] == coarse.metrics["structures"]
    # A range's noise comes from its own stage seed, from its ID.
    assert range_seed(1, "range-Ash_Peaks") == range_seed(1, "range-Ash_Peaks")
    assert range_seed(1, "range-Ash_Peaks") != range_seed(1, "range-ash_peaks")


def test_the_report_lines_follow_the_rivers_and_lakes(built: PlanetResult) -> None:
    lines = structure_report(built.metrics)
    assert [line.kind for line in lines] == ["rivers", "lakes", "ranges", "ranges", "ranges"]
    spine = next(line for line in lines if line.name == "Spine")
    assert spine.message.startswith("Spine: shaped at this size as a composite range 650 km")
    assert "pass 3:" in spine.message and "calibration added" in spine.message
    for entry in _report(built).values():
        assert set(entry) >= {
            "id", "name", "profile", "width_km", "foreland", "shaped", "needs_nodes",
            "coarser_meshes", "calibration_runs", "added_seconds", "stretches", "vertices",
            "rms_pct", "honoured", "not_honoured_because", "message",
        }
        assert (entry["honoured"] is True) == (entry["not_honoured_because"] is None)


def test_a_lake_inside_a_range_foot_is_built(built: PlanetResult) -> None:
    lake = _report(built, "lakes")["Tarn"]
    assert lake["built"] is True and lake["honoured"] is True


def test_the_stop_rule_holds_a_stretch_that_no_longer_grows(world: WorldMap) -> None:
    _, _, _, placed = _bare(world, SETTINGS.nodes)
    calibration = RangeCalibration(placed, initial_scales(placed.lines))
    low = [line.targets * 0.5 for line in placed.lines]
    calibration.update(low)
    raised = [s.copy() for s in calibration.scale]
    assert all(np.all(s > s0) for s, s0 in zip(raised, initial_scales(placed.lines), strict=True))
    calibration.update([v * 1.001 for v in low])  # a tenth of a percent higher: stuck
    assert all(u.all() for u in calibration.unreachable)
    assert all(np.array_equal(s, r) for s, r in zip(calibration.scale, raised, strict=True))
    calibration.update([line.targets * 2.0 for line in placed.lines])  # lowering stays allowed
    assert all(np.all(s < r) for s, r in zip(calibration.scale, raised, strict=True))


@pytest.mark.parametrize(("vertices", "message"), [
    (((300.0, 100.0), (310.0, 100.0)), "Bad: a range must lie on land; it crosses the sea near"),
    (((100.0, 60.0), (150.0, 140.0)), "Bad: a range must lie on land; it crosses the sea near"),
])
def test_a_range_the_world_refuses_names_itself_before_any_work(
    vertices: tuple[Point2D, ...], message: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    world = open_world(FOUR_SHORES)
    bad = DrawnRange("range-bad", "Bad", vertices, (None, None), 200.0, "none")
    recipe = replace(blank_geology(world.project), ranges=(bad,))
    with pytest.raises(ValueError, match=message):
        check_ranges(world, recipe, 1)

    def no_mesh(*_args: object, **_kwargs: object) -> None:
        raise AssertionError("the build started")

    monkeypatch.setattr(planet_module, "build_mesh", no_mesh)
    with pytest.raises(ValueError, match=message):
        generate_planet(world, SETTINGS, recipe)


def test_the_editor_names_the_size_that_shapes_a_range(world: WorldMap) -> None:
    lines = check_ranges(world, _recipe(world), 1)
    assert [line.id for line in lines.lines] == ["range-spine", "range-hillridge", "range-beltside"]
    at_20k = range_limits(lines, 20_000)
    spacing_km = (4 * np.pi * (lines.radius_m / 1e3) ** 2 / 20_000) ** 0.5
    assert at_20k.single_km == pytest.approx(3 * spacing_km)
    assert at_20k.composite_km == pytest.approx(7.5 * spacing_km)
    assert all(limit is not None for limit in at_20k.ranges.values())
    spine = at_20k.ranges["range-spine"]
    assert spine is not None and spine.needs_nodes == lines.lines[0].needs_nodes(lines.radius_m)
    assert all(limit is None for limit in range_limits(lines, 80_000).ranges.values())
    assert check_ranges(world, blank_geology(world.project), 1).lines == ()


def _offsets(points: np.ndarray, a: np.ndarray, b: np.ndarray, radius_m: float) -> np.ndarray:
    normal = np.cross(a, b)
    normal /= np.linalg.norm(normal)
    return np.abs(np.arcsin(np.clip(points @ normal, -1, 1))) * radius_m


def test_the_crest_wanders_between_the_drawn_points_and_holds_them() -> None:
    radius_m = 6.371e6
    # Legs of 1,000 km, 150 km (below WANDER_SHORT_M: straight) and 600 km.
    vertices = np.array([_unit(0.0, 0.0), _unit(9.0, 0.0), _unit(10.35, 0.0), _unit(10.35, 5.4)])
    width_m = 300e3
    points, at = wander_line(vertices, width_m, 7, radius_m)
    assert np.array_equal(points[list(at)], vertices)  # the drawn points exactly
    legs = [np.arccos(np.clip(a @ b, -1, 1)) * radius_m for a, b in pairwise(vertices)]
    assert legs[1] < WANDER_SHORT_M[0]
    moved = []
    for k, leg in enumerate(legs):
        offset = _offsets(points[at[k]:at[k + 1] + 1], vertices[k], vertices[k + 1], radius_m)
        assert offset.max() <= wander_amplitude_m(leg, width_m) + 1.0
        moved.append(offset.max())
    assert moved[0] > 20e3 and moved[2] > 10e3 and moved[1] < 1.0
    # The same line for the same seed, another for another; no mesh is involved.
    again, _ = wander_line(vertices, width_m, 7, radius_m)
    assert np.array_equal(again, points)
    assert not np.array_equal(wander_line(vertices, width_m, 8, radius_m)[0], points)
    # At most the range's width.
    narrow, _ = wander_line(vertices, 20e3, 7, radius_m)
    assert _offsets(narrow[at[0]:at[1] + 1], vertices[0], vertices[1], radius_m).max() <= 20e3 + 1


def test_every_mesh_sees_the_same_wandered_crest(world: WorldMap) -> None:
    shown = planet_world(world, SETTINGS.seed)
    lines = resolve_ranges(shown, _recipe(shown), SETTINGS.seed)
    again = resolve_ranges(shown, _recipe(shown), SETTINGS.seed)
    for line, other in zip(lines, again, strict=True):
        assert np.array_equal(line.crest, other.crest)
        # The crest's own points lie on it, whatever mesh is asked.
        d, _, along = crest_coordinates(line.crest, line.crest, line.crest_along, 6.371e6)
        assert d.max() < 1.0 and np.allclose(along, line.crest_along, atol=1.0)
    for nodes in (COARSE.nodes, SETTINGS.nodes):
        _, mesh, _, placed = _bare(world, nodes)
        for line, r in zip(placed.lines, placed.ranges, strict=True):
            nearest = r.nodes[np.argmin(r.distance_m)]
            assert np.min(np.linalg.norm(line.crest - mesh.xyz[nearest], axis=1)) * 6.371e6 < (
                mesh.spacing_m
            )


def test_a_leg_that_samples_water_even_straight_ends_straight() -> None:
    radius_m = 6.371e6
    vertices = np.array([_unit(0.0, 0.0), _unit(9.0, 0.0), _unit(9.0, 5.0)])
    calls: list[int] = []

    def wet_first_leg(points: np.ndarray) -> np.ndarray:
        """Water on every point of the first leg's middle, as a narrow lake on the line
        that the 2 km check of the drawn line missed; the second leg is dry."""
        calls.append(1)
        lon = np.degrees(np.arctan2(points[:, 1], points[:, 0]))
        lat = np.degrees(np.arcsin(points[:, 2]))
        return ~((np.abs(lat) < 1.0) & (lon > 3.0) & (lon < 6.0))

    points, at = wander_on_land(vertices, 300e3, 7, radius_m, wet_first_leg)
    assert len(calls) < 20  # it ends
    assert _offsets(points[at[0]:at[1] + 1], vertices[0], vertices[1], radius_m).max() < 1.0
    assert _offsets(points[at[1]:at[2] + 1], vertices[1], vertices[2], radius_m).max() > 10e3
