# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Regional planet detail: parent consistency, window independence, builds and cache."""

from pathlib import Path
from typing import Any

import numpy as np
import pytest

from benchmarks.planet.synthetic_world import WorldSpec, build_world
from map_maker.terrain.adapters.planet_region import RegionWindow, WindowFlow
from map_maker.terrain.application.world import open_world
from map_maker.terrain.domain.planet import PlanetSettings, RegionalSettings
from map_maker.terrain.pipeline import planet_evolution, planet_forcing, planet_ground
from map_maker.terrain.pipeline.planet import PlanetResult, generate_planet
from map_maker.terrain.pipeline.planet_cover import LandCover
from map_maker.terrain.pipeline.planet_evolution import EvolutionRun
from map_maker.terrain.pipeline.planet_grid import GridCells
from map_maker.terrain.pipeline.planet_highlands import CollisionHighlands
from map_maker.terrain.pipeline.planet_metrics import non_descending_receivers
from map_maker.terrain.pipeline.planet_patch import inverse_aeqd, regional_mesh, world_patch
from map_maker.terrain.pipeline.planet_regional import RegionalParent, enrich, parent_channels
from map_maker.terrain.pipeline.planet_tiles import (
    ReliefWarp,
    TileGrid,
    TileSurface,
    blend,
    generate_tile,
)


def _no_highlands(mesh: Any, *_: Any) -> CollisionHighlands:
    zero = np.zeros(mesh.size)
    return CollisionHighlands(zero, zero, zero)


def _test_parent(
    folder: Path, *, old_belts: bool, highlands: dict[str, Any] | None = None
) -> PlanetResult:
    world = open_world(build_world(WorldSpec(seed=7, columns=512), folder, "w"))
    # The erodibility and process area the scenarios below were measured on, apart
    # from the defaults, rivers eroding in proportion to slope at the length of the
    # mesh edges they follow, shields and swells rising steadily at the rates of
    # that parent, no collision highlands (the scenarios' plains and lakes lie
    # where they would rise) unless ``highlands`` is given to record them in (their
    # weight, and the steady uplift before the ground's settled forcing adds their
    # held lift), and (``old_belts``) its old orogens and terranes.
    settings = PlanetSettings(
        nodes=20_000, duration_myr=6.0, step_kyr=250.0, climate_passes=0, erodibility=5e-6,
        process_area_km2=600.0,
    )
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(planet_evolution, "RIVER_LENGTH_EXPONENT", 0.0)
        patch.setattr(planet_evolution, "STEEP_STEEPNESS", np.inf)
        patch.setattr(planet_forcing, "CRATON_UPLIFT", 1.7e-5)
        patch.setattr(planet_forcing, "SWELL_UPLIFT", 4.3e-5)
        patch.setattr(planet_forcing, "SLOW_PULSE_SHARE", 0.0)
        if highlands is None:
            patch.setattr(planet_forcing, "collision_highlands", _no_highlands)
        else:
            real, settle = planet_forcing.collision_highlands, planet_ground.settled_forcing

            def record(mesh: Any, *rest: Any) -> CollisionHighlands:
                highlands["weight"] = (made := real(mesh, *rest)).weight
                return made

            def settled(forcing: Any, h: Any) -> Any:
                highlands["unsettled"] = forcing.steady_uplift
                return settle(forcing, h)

            patch.setattr(planet_forcing, "collision_highlands", record)
            patch.setattr(planet_ground, "settled_forcing", settled)
        if old_belts:
            patch.setattr(planet_forcing, "OLD_OROGEN_SHARE", 0.45)
            patch.setattr(planet_forcing, "OLD_HALF_WIDTH_M", (40e3, 100e3))
            patch.setattr(planet_forcing, "TERRANE_COUNT", 300)
        return generate_planet(world, settings)


@pytest.fixture(scope="module")
def parent(tmp_path_factory: pytest.TempPathFactory) -> PlanetResult:
    # The basin plain test needs the old belts: without them 3.3 % of its plain lies
    # more than a metre below the parent's.
    return _test_parent(tmp_path_factory.mktemp("w"), old_belts=True)


@pytest.fixture(scope="module")
def highland_parent(
    tmp_path_factory: pytest.TempPathFactory,
) -> tuple[PlanetResult, dict[str, Any]]:
    record: dict[str, Any] = {}
    return _test_parent(tmp_path_factory.mktemp("w"), old_belts=False, highlands=record), record


@pytest.fixture(scope="module")
def belts_parent(tmp_path_factory: pytest.TempPathFactory) -> PlanetResult:
    """Today's belts: overlapping windows rank a confluence's branches differently."""
    return _test_parent(tmp_path_factory.mktemp("w"), old_belts=False)


def _route(z: np.ndarray, outlet: np.ndarray, cell_m: float, inflow: np.ndarray) -> WindowFlow:
    """A window flow over a raster's pixels (eight neighbours each), flat like a window's cells."""
    cells = GridCells.raster(z.shape, cell_m)
    return WindowFlow.route(cells, z.ravel(), outlet.ravel(), inflow.ravel())


def _grid_flow(
    z: np.ndarray, outlet: np.ndarray, cell_m: float, inflow: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Receivers, drainage area and the filled surface (shaped like ``z``) of a raster."""
    flow = _route(z, outlet, cell_m, inflow)
    return flow.receiver, flow.area_m2, flow.filled.reshape(z.shape)


def _drains_to(receiver: np.ndarray, target: int) -> np.ndarray:
    """Nodes whose water passes ``target`` (``receiver`` -1 at outlets)."""
    step = np.where(receiver >= 0, receiver, np.arange(receiver.size))
    hit = np.arange(receiver.size) == target
    for _ in range(int(np.ceil(np.log2(receiver.size))) + 1):
        hit = hit | hit[step]
        step = step[step]
    return hit


def _land_centre(parent: PlanetResult) -> tuple[float, float]:
    deepest = int(np.argmax(np.where(parent.land, parent.coast_m, -1)))
    x, y, z = parent.mesh.xyz[deepest]
    return float(np.degrees(np.arctan2(y, x))), float(np.degrees(np.arcsin(z)))


def test_a_tile_inside_a_collision_highland_keeps_it(
    highland_parent: tuple[PlanetResult, dict[str, Any]],
) -> None:
    parent, record = highland_parent
    weight, unsettled = record["weight"], record["unsettled"]
    core = parent.land & (weight > 0.9)
    assert core.sum() > 20
    # The planet's held lift joins the steady uplift regional tiles are forced with.
    held = parent.forcing.steady_uplift - unsettled
    assert parent.forcing.highland_lift is None
    assert np.all(held >= 0) and held[core].mean() > 0
    # A level-1 tile centred in the core, as far from the coast as the core reaches.
    node = int(np.argmax(np.where(core, parent.coast_m, -1)))
    x, y, z = parent.mesh.xyz[node]
    lon, lat = float(np.degrees(np.arctan2(y, x))), float(np.degrees(np.arcsin(z)))
    region = world_patch(lon, lat, 300, 20, parent.mesh.radius_m, 1)
    source = RegionalParent.from_result(parent)
    inner = region.mesh.xyz[~region.boundary]
    assert source.sample(inner, weight).mean() > 0.5
    tile_held = source.sample(inner, source.steady_uplift) - source.sample(inner, unsettled)
    assert tile_held.mean() > 0.5 * held[core].mean()
    # The tile keeps the highland: its mean height agrees with the parent's as the
    # agreement test below asks of any tile (0.7 m on 1,797 m; the core's held lift
    # 0.38 mm a year, the tile's 0.25 over 63 % highland). Its rms against the parent
    # (15 m) is bounded looser than the lowland test's 10 m: a highland tile has more
    # relief to disagree on.
    result = enrich(source, region, process_area_km2=2_000, iterations=4, seed=1)
    last = result.history[-1]
    assert last["mean_m"] > 1_000.0
    assert abs(last["mean_bias_m"]) < 0.1 * last["mean_m"]
    assert last["rms_vs_parent_m"] < 25.0


def test_inverse_aeqd_preserves_distance_from_the_centre() -> None:
    radius = 6.371e6
    x = np.array([0.0, 300e3, -200e3, 0.0])
    y = np.array([0.0, 0.0, 400e3, -800e3])
    xyz = inverse_aeqd(x, y, 30.0, -40.0, radius)
    centre = xyz[0]
    distance = radius * np.arccos(np.clip(xyz @ centre, -1, 1))
    assert distance == pytest.approx(np.hypot(x, y), abs=1e-3)


def test_regional_relief_matches_its_parent_at_parent_scale(parent: PlanetResult) -> None:
    lon, lat = _land_centre(parent)
    region = world_patch(lon, lat, 600, 20, parent.mesh.radius_m, 1)
    assert region.boundary.sum() > 50 and np.all(np.hypot(*region.plane_m.T) <= 600e3 + 1)
    # Multi-scale parent forcing starts the coarse (20k-node) fixture further from
    # its parent; it converges 73 -> 35 -> 17 -> 10 -> 9 m (rerunning the whole
    # history every time, 73 -> 35 -> 17 -> 10 -> 7 m).
    source = RegionalParent.from_result(parent)
    result = enrich(source, region, process_area_km2=2_000, iterations=4, seed=1)
    first, last = result.history[0], result.history[-1]
    assert last["rms_vs_parent_m"] < first["rms_vs_parent_m"]
    assert abs(last["mean_bias_m"]) < 0.1 * max(last["mean_m"], 1.0)
    assert last["rms_vs_parent_m"] < 0.15 * first["rms_vs_parent_m"]
    assert last["rms_vs_parent_m"] < 10.0
    fixed = ~result.land | region.boundary
    assert non_descending_receivers(result.elevation_m, result.run.flow.receiver, fixed) == 0
    # Boundary land stays at the parent's surface, with the channels of the
    # parent rivers crossing it cut in.
    edge = region.boundary & result.land
    channels = parent_channels(source, region, 2_000e6)
    assert channels.depth_m[edge].max() > 0
    assert np.allclose(result.elevation_m[edge], channels.cut(result.target_m)[edge])
    # Below the parent spacing the relief has more detail than its parent.
    from map_maker.terrain.pipeline.planet_mesh import smooth_over_land

    land, inside = result.land, result.land & ~region.boundary

    def detail(values: np.ndarray) -> float:
        values = np.where(land, values, 0.0)
        smooth = smooth_over_land(region.mesh, values, land, source.mesh.spacing_m)
        return float(np.std((values - smooth)[inside]))

    assert detail(result.elevation_m) > 1.3 * detail(result.target_m)


def test_regional_relief_keeps_the_parent_height_on_its_peaks(parent: PlanetResult) -> None:
    from dataclasses import replace

    from map_maker.terrain.pipeline.planet_mesh import smooth_over_land
    from map_maker.terrain.pipeline.planet_patch import forward_aeqd

    lon, lat = _land_centre(parent)
    source = RegionalParent.from_result(parent)
    spacing = source.mesh.spacing_m
    # Peaks four parent spacings apart: smoothing over the parent spacing lowers
    # their tops by about 300 m.
    x, y = forward_aeqd(parent.mesh.xyz, lon, lat, parent.mesh.radius_m).T
    bumps = np.cos(np.pi * x / (2 * spacing)) * np.cos(np.pi * y / (2 * spacing))
    peaked = replace(source, surface_m=np.where(source.land, 1500 + 1000 * bumps, 0.0))
    region = world_patch(lon, lat, 600, 20, parent.mesh.radius_m, 1)
    result = enrich(peaked, region, process_area_km2=2_000, iterations=3, seed=1)
    land, target, relief = result.land, result.target_m, result.elevation_m

    def smooth(values: np.ndarray) -> np.ndarray:
        return smooth_over_land(region.mesh, np.where(land, values, 0.0), land, spacing)

    inside = land & ~region.boundary
    high = inside & (smooth(target) >= np.quantile(smooth(target)[inside], 0.9))
    lowered = float(np.mean((target - smooth(target))[high]))
    assert lowered > 200.0
    # Seen at the parent spacing, the relief keeps the parent's height on its peaks
    # (13 m above; a per-node secant ended 35 m below). Calibrated against the
    # unsmoothed parent, it stood 119 m above it there, and 323 m above the
    # parent's own peaks. Below the parent spacing the relief is free: its own
    # peaks and valleys there leave it 131 m above the parent's peaks, 0.37-0.45
    # of the lowering over five node seeds (0.37-0.40 on a jittered lattice).
    assert abs(np.mean((smooth(relief) - smooth(target))[high])) < 0.1 * lowered
    assert abs(np.mean((relief - target)[high])) < 0.5 * lowered


def test_calibration_closes_what_its_last_run_misses_and_keeps_finer_relief(
    parent: PlanetResult, monkeypatch: pytest.MonkeyPatch
) -> None:
    import map_maker.terrain.pipeline.planet_regional as regional
    from map_maker.terrain.pipeline.planet_mesh import smooth_over_land

    lon, lat = _land_centre(parent)
    source = RegionalParent.from_result(parent)
    region = world_patch(lon, lat, 600, 20, parent.mesh.radius_m, 1)
    # After one update the run still misses its parent by 35 m RMS; closing it
    # leaves 6 m (ADR-0124).
    closed = enrich(source, region, process_area_km2=2_000, iterations=1, seed=1)
    monkeypatch.setattr(regional, "CLOSURE_PASSES", 0)
    unclosed = enrich(source, region, process_area_km2=2_000, iterations=1, seed=1)
    missed = unclosed.history[-1]["rms_vs_parent_m"]
    assert missed > 20.0
    assert closed.history[-1]["rms_vs_parent_m"] < 0.3 * missed
    # The closure moves ground over the width a correction is fitted on, so the
    # tile keeps its own relief below it (0.93 of it).
    land, inside = closed.land, closed.land & ~region.boundary
    width = max(source.mesh.spacing_m / 2, regional.CALIBRATION_VALLEYS * np.sqrt(2_000e6))

    def finer(values: np.ndarray) -> float:
        values = np.where(land, values, 0.0)
        return float(np.std((values - smooth_over_land(region.mesh, values, land, width))[inside]))

    assert finer(closed.elevation_m) > 0.85 * finer(unclosed.elevation_m)
    fixed = ~land | region.boundary
    assert non_descending_receivers(closed.elevation_m, closed.run.flow.receiver, fixed) == 0


def test_hillslopes_stand_no_steeper_than_their_threshold() -> None:
    from map_maker.terrain.pipeline.planet_evolution import evolve
    from map_maker.terrain.pipeline.planet_forcing import Forcing
    from map_maker.terrain.pipeline.planet_regional import THRESHOLD_SLOPE

    # A fast-rising, hard-rock tile: stream power alone builds valley sides far
    # steeper than any that stand on Earth.
    region = world_patch(20.0, 10.0, 30, 0.5, 6.0e6, 3)
    mesh = region.mesh
    water = region.boundary
    forcing = Forcing(
        np.full(mesh.size, 1e-2), np.zeros(mesh.size), np.full(mesh.size, 1e-6), water
    )

    def steepest(max_slope: float) -> float:
        run = evolve(
            mesh, water, forcing, np.ones(mesh.size), steps=40, step_yr=1e4,
            area_exponent=0.5, process_area_m2=1e6, max_slope=max_slope,
        )
        flow = run.flow
        drains = ~water & (flow.receiver >= 0)
        rise = run.elevation[drains] - run.elevation[flow.receiver[drains]]
        return float(np.max(rise / flow.distance_m[drains]))

    assert steepest(np.inf) > 2 * THRESHOLD_SLOPE
    assert steepest(THRESHOLD_SLOPE) <= THRESHOLD_SLOPE * (1 + 1e-9)


def test_a_resumed_evolution_continues_the_history_it_was_kept_from() -> None:
    from map_maker.terrain.pipeline.planet_evolution import evolve, pulse_start
    from map_maker.terrain.pipeline.planet_forcing import Forcing
    from map_maker.terrain.pipeline.planet_regional import THRESHOLD_SLOPE

    region = world_patch(20.0, 10.0, 20, 0.5, 6.0e6, 3)
    mesh = region.mesh
    water = region.boundary
    rng = np.random.default_rng(5)
    forcing = Forcing(
        rng.uniform(1e-3, 3e-3, mesh.size), np.full(mesh.size, 2e-3),
        np.full(mesh.size, 1e-5), water,
    )
    initial = 1.0 + rng.uniform(0.0, 5.0, mesh.size)

    def evolve_from(
        start: np.ndarray, steps: int = 20, first_step: int = 0, snapshot_step: int | None = None
    ) -> EvolutionRun:
        return evolve(
            mesh, water, forcing, start, steps=steps, step_yr=1e4, area_exponent=0.5,
            process_area_m2=1e6, max_slope=THRESHOLD_SLOPE, first_step=first_step,
            snapshot_step=snapshot_step,
        )

    resume = pulse_start(20)
    whole = evolve_from(initial, snapshot_step=resume)
    assert whole.snapshot is not None
    assert np.array_equal(evolve_from(whole.snapshot, first_step=resume).elevation, whole.elevation)
    # A short history of its own would time the pulse for only its last fifth.
    alone = evolve_from(whole.snapshot, steps=20 - resume)
    assert not np.allclose(alone.elevation, whole.elevation)
    with pytest.raises(ValueError, match="snapshot"):
        evolve_from(initial, first_step=resume, snapshot_step=resume - 1)


def test_slope_limit_is_the_highest_surface_no_steeper_than_it() -> None:
    from map_maker.terrain.pipeline.planet_kernels import limit_slopes, multi_source_distance

    mesh = world_patch(20.0, 10.0, 30, 0.5, 6.0e6, 3).mesh
    h = np.random.default_rng(4).uniform(0.0, 3000.0, mesh.size)
    edges = (mesh.ptr, mesh.nbr, mesh.length_m)
    free = limit_slopes(h, np.zeros(mesh.size, dtype=bool), *edges, 0.7, -np.inf, np.zeros(0))
    # Each node stands 0.7 m per metre of graph distance above the node that holds it
    # lowest, itself included.
    every = np.arange(mesh.size)
    assert np.allclose(free, 0.7 * multi_source_distance(every, h / 0.7, *edges))

    fixed = h < 300.0
    deposit = np.where(h > 2700.0, 2000.0, -np.inf)
    held = limit_slopes(h, fixed, *edges, 0.7, -np.inf, deposit)
    assert np.array_equal(held[fixed], h[fixed])
    assert np.all(held <= h) and np.all(held[h > 2700.0] >= 2000.0)
    assert np.all(held >= free - 1e-9)


def test_downstream_sums_follow_each_drainage_path_and_hold_at_floors() -> None:
    from map_maker.terrain.pipeline.planet_kernels import downstream_order, downstream_sum

    # 0 is water; 1 drains to it, 2 and 3 to 1, 4 to 3 and 5 to 4.
    receiver = np.array([-1, 0, 1, 1, 3, 4], dtype=np.int64)
    water = np.array([True, False, False, False, False, False])
    order = downstream_order(receiver, water)
    values = np.array([5.0, 1, 2, 3, 4, 6])
    none = np.full(6, -np.inf)
    assert downstream_sum(order, receiver, values, none).tolist() == [5, 6, 8, 9, 13, 19]
    # A deposit holds node 3 at 20 m; the nodes above it stand on that.
    floor = np.where(np.arange(6) == 3, 20.0, -np.inf)
    assert downstream_sum(order, receiver, values, floor).tolist() == [5, 6, 8, 20, 24, 30]


def test_land_smoother_smooths_as_smooth_over_land(parent: PlanetResult) -> None:
    from map_maker.terrain.pipeline.planet_mesh import land_smoother, smooth_over_land

    lon, lat = _land_centre(parent)
    mesh = regional_mesh(lon, lat, 300, 20, parent.mesh.radius_m, 2).mesh
    land = mesh.xyz[:, 2] < np.quantile(mesh.xyz[:, 2], 0.8)
    values = np.random.default_rng(4).random(mesh.size) * 1000
    for length in (0.0, 40e3, 90e3):
        assert np.allclose(
            land_smoother(mesh, land, length)(values),
            smooth_over_land(mesh, values, land, length),
            rtol=0, atol=1e-9,
        )


_PLAIN_STEPS, _PLAIN_STEP_YR, _PLAIN_PROCESS_M2 = 300, 1e5, 600e6


def _eroded_plain(uplift: float, pulse: float, basin: np.ndarray | None = None):
    """A rimmed plain eroded for 30 Myr under even uplift, to steady state.

    ``basin`` nodes get no uplift, 3 % of the erodibility and a deposit at 300 m,
    as tiles hold sediment-basin plains.
    """
    from map_maker.terrain.pipeline.planet_evolution import evolve
    from map_maker.terrain.pipeline.planet_forcing import Forcing
    from map_maker.terrain.pipeline.planet_mesh import land_smoother

    region = regional_mesh(10.0, 20.0, 300, 10, 6.371e6, 3)
    mesh = region.mesh
    held = np.zeros(mesh.size, dtype=bool) if basin is None else basin
    steady = np.where(held, 0.0, uplift)
    pulsed = np.where(held, 0.0, pulse)
    erodibility = 4e-6 * np.exp(0.5 * np.random.default_rng(5).standard_normal(mesh.size))
    erodibility = np.where(held, 0.03 * erodibility, erodibility)
    floor = np.where(held, 300.0, -np.inf)
    initial = 1.0 + 5 * np.random.default_rng(6).random(mesh.size)
    run = evolve(
        mesh, region.boundary, Forcing(steady, pulsed, erodibility, region.boundary), initial,
        steps=_PLAIN_STEPS, step_yr=_PLAIN_STEP_YR, area_exponent=0.45,
        process_area_m2=_PLAIN_PROCESS_M2, floor_m=None if basin is None else floor,
    )
    smooth = land_smoother(mesh, np.ones(mesh.size, dtype=bool), 40e3)
    return region, steady, pulsed, erodibility, floor, run, smooth


def _plain_steps(
    run: EvolutionRun,
    steady: np.ndarray,
    pulse: np.ndarray,
    erodibility: np.ndarray,
    interior: np.ndarray,
) -> np.ndarray:
    from map_maker.terrain.pipeline.planet_regional import uplift_steps

    return uplift_steps(
        run.flow, steady, pulse, erodibility=erodibility, interior=interior,
        area_exponent=0.45, process_area_m2=_PLAIN_PROCESS_M2,
        steps=_PLAIN_STEPS, step_yr=_PLAIN_STEP_YR,
    )


def test_eroded_relief_is_the_sum_of_uplift_steps_down_each_drainage_path() -> None:
    from map_maker.terrain.pipeline.planet_kernels import downstream_sum

    # Implicit stream power settles each node U dx / (K (A + A0)^m) above its
    # receiver, so the relief is the sum of those steps down to the rim; the
    # final pulse adds its uplift on top. The calibration builds on this.
    region, steady, pulse, erodibility, floor, run, _ = _eroded_plain(2e-4, 1e-4)
    interior = ~region.boundary
    steps = _plain_steps(run, steady, pulse, erodibility, interior)
    flow = run.flow
    built = downstream_sum(flow.order, flow.receiver, np.where(interior, steps, 0.0), floor)
    assert run.elevation.max() > 500.0
    assert np.allclose(built[interior], run.elevation[interior], rtol=0.02, atol=2.0)
    # A basin plain held at its deposit ends the paths that cross it, and the
    # ground draining across it stands on it.
    basin = (region.plane_m[:, 0] > 200e3) & interior
    region, steady, pulse, erodibility, floor, run, _ = _eroded_plain(2e-4, 1e-4, basin)
    steps = _plain_steps(run, steady, pulse, erodibility, interior)
    flow = run.flow
    built = downstream_sum(flow.order, flow.receiver, np.where(interior, steps, 0.0), floor)
    assert np.allclose(run.elevation[basin], 300.0, atol=1.0)
    none = np.full(basin.size, -np.inf)
    across = downstream_sum(flow.order, flow.receiver, basin.astype(float), none)
    above = interior & ~basin & (across > 0)
    assert above.sum() > 100
    assert np.allclose(built[above], run.elevation[above], rtol=0.03)


def test_uplift_fit_raises_relief_short_of_its_parent_by_the_shortfall() -> None:
    from map_maker.terrain.pipeline.planet_regional import UpliftCalibration

    region, steady, pulse, erodibility, _, run, smooth = _eroded_plain(2e-4, 0.0)
    interior = ~region.boundary
    relief = smooth(run.elevation)
    none = np.full(region.mesh.size, -np.inf)
    zero = np.zeros(region.mesh.size)
    calibration = UpliftCalibration(interior, zero, none, 1.1 * relief, smooth, smooth)
    steps = _plain_steps(run, steady, pulse, erodibility, interior)
    # Relief 10 % short of its parent everywhere asks for 10 % more uplift (as a
    # log change), less where the ground stands barely above where it drains;
    # an even change lifts nothing along the drainage beyond that.
    high = interior & (relief > 0.5 * relief.max())
    for trust in (None, np.where(interior, 1.0, 0.0)):
        factor = calibration.factor(calibration.wanted - relief, run.flow, steps, trust)
        assert np.allclose(factor[high], np.exp(0.1), atol=0.01)
        assert np.all(factor[interior] < np.exp(0.1) + 0.01)
    # Where the last change came out as predicted, the drainage model is trusted.
    change = 0.1 * relief
    assert np.all(calibration.trust(change, change)[interior] == 1.0)
    assert np.all(calibration.trust(change, 3 * change)[interior] == 0.0)
    assert np.all(calibration.trust(change, change)[region.boundary] == 0.0)


def test_calibration_starts_from_the_steady_state_its_drainage_settles_to(
    parent: PlanetResult,
) -> None:
    from dataclasses import replace

    lon, lat = _land_centre(parent)
    source = RegionalParent.from_result(parent)
    region = world_patch(lon, lat, 600, 20, parent.mesh.radius_m, 1)
    # Level parents carry the planet's uplift, which builds finer levels two to
    # three times too high. Before the first erosion run, the correction takes
    # back most of what the starting surface's drainage would settle to: here
    # the first run stands 85 m higher with doubled uplift, where it stood
    # 274 m higher, 30 % of the mean height, without that start.
    doubled = replace(
        source, steady_uplift=2 * source.steady_uplift, pulse_uplift=2 * source.pulse_uplift
    )
    normal = enrich(source, region, process_area_km2=2_000, iterations=0, seed=1)
    strong = enrich(doubled, region, process_area_km2=2_000, iterations=0, seed=1)
    inside = normal.land & ~region.boundary
    assert np.median(strong.correction[inside] / normal.correction[inside]) < 0.8
    first, raised = normal.history[0], strong.history[0]
    assert raised["mean_bias_m"] - first["mean_bias_m"] < 0.15 * first["mean_m"]


def test_tiles_are_window_independent_and_blend_to_a_partition_of_unity(
    parent: PlanetResult,
) -> None:
    radius = parent.mesh.radius_m
    settings = RegionalSettings(
        spacing_km=30, process_area_km2=3_000, calibration_iterations=1, tile_km=1500,
        halo_km=200,
    )
    grid = TileGrid.for_planet(radius, settings)
    source = RegionalParent.from_result(parent)
    lon, lat = _land_centre(parent)
    points = inverse_aeqd(np.linspace(-500e3, 500e3, 30), np.zeros(30), lon, lat, radius)
    ids, weights = grid.weights(points)
    assert np.allclose(weights.sum(axis=1), 1.0)
    assert set(grid.tiles_for(points)) <= set(grid.tiles_near((lon, lat), 500e3))
    tile = int(ids[0, np.argmax(weights[0])])
    a = generate_tile(source, grid, tile, settings)
    b = generate_tile(source, grid, tile, settings)
    assert np.array_equal(a.elevation_m, b.elevation_m)
    tiles = {
        t: TileSurface.from_result(generate_tile(source, grid, t, settings))
        for t in grid.tiles_for(points)
    }
    values = blend(grid, tiles, points)
    assert np.all(np.isfinite(values))
    # Any subset of points reproduces exactly the same blended values.
    assert np.array_equal(blend(grid, tiles, points[5:12]), values[5:12])
    with pytest.raises(ValueError, match="not available"):
        blend(grid, {}, points)
    # Overlapping tiles erode the same world-fixed nodes from the same ground and
    # rock, so where two weigh a quarter or more they differ only by their own
    # uplift corrections. The line crosses a range 2 km high: on the lower two
    # thirds of the ground tiles differ by 7-12 m (median) and 17-26 m (90 %),
    # on the highest third by 74 m and 143 m.
    g = np.linspace(-500e3, 500e3, 41)
    x, y = np.meshgrid(g, g)
    plane = inverse_aeqd(x.ravel(), y.ravel(), lon, lat, radius)
    ids, weights = grid.weights(plane)
    assert set(ids[weights >= 0.25].tolist()) <= set(tiles)
    heights = np.full(ids.shape, np.nan)
    for t, surface in tiles.items():
        rows, columns = np.nonzero((ids == t) & (weights >= 0.25))
        heights[rows, columns] = surface.sample(plane[rows])
    shared = np.sum(np.isfinite(heights), axis=1) >= 2
    spread = (np.nanmax(heights, axis=1) - np.nanmin(heights, axis=1))[shared]
    assert len(spread) > 100
    assert np.median(spread) < 40.0 and np.quantile(spread, 0.9) < 150.0
    level = np.nanmean(heights, axis=1)[shared]
    assert np.quantile(spread[level <= np.median(level)], 0.9) < 60.0


def test_region_build_reuses_cached_tiles_and_publishes_a_manifest(
    parent: PlanetResult, tmp_path: Path
) -> None:
    import json

    from map_maker.terrain.application.planet import export_planet, generate_planet_run
    from map_maker.terrain.application.planet_region import build_region

    run = generate_planet_run(
        parent.world.project, None, parent.settings
    )
    planet = export_planet(run, tmp_path / "planet", width=256).parent
    settings = RegionalSettings(
        spacing_km=30, process_area_km2=3_000, calibration_iterations=1, tile_km=1500,
        halo_km=200,
    )
    lon, lat = _land_centre(parent)
    cache = tmp_path / "tiles"
    first = build_region(
        planet, tmp_path / "a", (lon, lat), 400, settings, cache=cache, pixels=128, workers=1
    )
    stored = sorted(cache.rglob("tile-*.npz"))
    stamps = [p.stat().st_mtime_ns for p in stored]
    second = build_region(
        planet, tmp_path / "b", (lon, lat), 400, settings, cache=cache, pixels=128, workers=1
    )
    assert [p.stat().st_mtime_ns for p in sorted(cache.rglob("tile-*.npz"))] == stamps
    # A party that knows only 200 km about the centre at the region's level sees that disc.
    import rasterio
    from PIL import Image

    from map_maker.terrain.adapters.known_mask import UNKNOWN_GREY, KnownMask

    mask = KnownMask(np.zeros((6, 64, 64), dtype=np.uint8), np.array([[lon, lat, 200.0, 1.0]]))
    masked = build_region(planet, tmp_path / "masked", (lon, lat), 400, settings, cache=cache,
                          pixels=128, workers=1, mask=mask)
    with Image.open(first.parent / "relief.png") as image:
        plain_relief = np.asarray(image.convert("RGB"))
    with Image.open(masked.parent / "relief.png") as image:
        masked_relief = np.asarray(image.convert("RGB"))
    grey = (masked_relief == UNKNOWN_GREY).all(axis=2)
    assert grey[0, 64] and grey[64, 0] and not grey[60:68, 60:68].any()
    assert np.array_equal(masked_relief[60:68, 60:68], plain_relief[60:68, 60:68])
    with rasterio.open(masked.parent / "elevation.tif") as dataset:
        elevation = dataset.read(1)
    assert np.isnan(elevation[grey]).all() and np.isfinite(elevation[60:68, 60:68]).all()
    a = json.loads(first.read_text(encoding="utf-8"))
    b = json.loads(second.read_text(encoding="utf-8"))
    assert a["region_sha256"] == b["region_sha256"]
    assert a["tiles"] and set(a["outputs"]) >= {"elevation.tif", "relief.png"}
    from jsonschema import Draft202012Validator

    schema = json.loads(
        (Path(__file__).parents[1] / "schemas/world/planet-region-v1.schema.json").read_text(
            encoding="utf-8"
        )
    )
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(a)
    with pytest.raises(FileExistsError):
        build_region(planet, tmp_path / "a", (lon, lat), 400, settings, cache=cache)


def test_young_landforms_are_lifted_off_the_eroded_surface_and_saved(
    parent: PlanetResult, tmp_path: Path
) -> None:
    from map_maker.terrain.adapters.planet_load import read_planet_parent
    from map_maker.terrain.application.planet import export_planet, generate_planet_run
    from map_maker.terrain.domain.wonders import WONDER_KINDS, WonderSettings

    run = generate_planet_run(
        parent.world.project, None, parent.settings,
        wonder_settings=WonderSettings(WONDER_KINDS),
    )
    result = run.result
    regional = RegionalParent.from_result(result)
    young = regional.young_m()
    # Regional erosion starts from the surface without volcanoes and wonders, which
    # windows draw back sharply (erosion would fill a crater or a chasm).
    assert np.allclose(young, np.where(
        result.land, result.volcanic_m + result.wonder_m + result.crater_floor_m, 0.0
    ))
    # Tiles come from the planet without wonders (ADR-0097).
    base = run.generated_base().planet
    tiles = RegionalParent.tiles_from(base)
    assert tiles.ice is None and not np.any(tiles.young_m() - np.where(
        base.land, base.volcanic_m, 0.0
    ))
    wonders = result.wonders
    assert len(wonders.craters) >= 1 and len(wonders.chasms) >= 1
    assert np.any(result.wonder_m < 0)
    loaded = read_planet_parent(export_planet(run, tmp_path / "planet", width=128).parent)
    reloaded = loaded.parent.wonders
    assert reloaded is not None
    assert np.allclose(reloaded.craters.xyz, wonders.craters.xyz)
    assert len(reloaded.chasms) == len(wonders.chasms)
    for a, b, c, d in zip(
        reloaded.chasms.paths, wonders.chasms.paths,
        reloaded.chasms.depth_m, wonders.chasms.depth_m, strict=True,
    ):
        assert np.allclose(a, b) and np.allclose(c, d)
    assert len(wonders.cliffs) == 1 and len(wonders.tepuis) >= 1
    for a, b in zip(reloaded.cliffs.paths, wonders.cliffs.paths, strict=True):
        assert np.allclose(a, b)
    assert np.allclose(reloaded.cliffs.height_m, wonders.cliffs.height_m)
    assert np.allclose(reloaded.tepuis.xyz, wonders.tepuis.xyz)
    assert np.allclose(reloaded.tepuis.aspect, wonders.tepuis.aspect)
    assert len(wonders.eruptions) == 1
    assert len(reloaded.eruptions.flows) == len(wonders.eruptions.flows)
    assert np.allclose(reloaded.eruptions.vent_xyz, wonders.eruptions.vent_xyz)
    assert np.allclose(reloaded.eruptions.flow_fresh, wonders.eruptions.flow_fresh)
    assert len(reloaded.oases) == len(wonders.oases)
    assert np.allclose(reloaded.oases.xyz, wonders.oases.xyz)
    assert len(wonders.forks) == 1
    assert np.allclose(reloaded.forks.branch_xyz, wonders.forks.branch_xyz)
    assert np.allclose(reloaded.forks.area_m2, wonders.forks.area_m2)
    assert np.allclose(loaded.parent.young_m(), young, atol=0.1)
    # The build keeps the base fields that tiles are enriched from.
    assert loaded.base_sha256 == run.base_sha256
    assert loaded.tiles.wonders is None and loaded.tiles.crater_floor_m is None
    assert np.allclose(loaded.tiles.surface_m, tiles.surface_m, atol=0.1)
    assert np.array_equal(loaded.tiles.receiver, tiles.receiver)
    assert np.allclose(loaded.tiles.young_m(), tiles.young_m(), atol=0.1)


def test_world_path_fixture_is_reusable(tmp_path: Path) -> None:
    assert build_world(WorldSpec(seed=3, columns=256), tmp_path, "x").exists()


def test_display_valley_carving_only_lowers_land_and_keeps_outlets() -> None:
    from map_maker.terrain.pipeline.planet_detail import carve_valleys

    rows = columns = 64
    rng = np.random.default_rng(3)
    _, x = np.mgrid[0:rows, 0:columns]
    z = 20.0 * x + 150.0 * rng.random((rows, columns))
    outlet = np.zeros((rows, columns), dtype=bool)
    outlet[:, 0] = True
    z[outlet] = 0.0
    dx = np.full(rows, 500.0)
    carved = carve_valleys(z, outlet, 500.0, dx, 0.4, 0.5, 3)
    again = carve_valleys(z, outlet, 500.0, dx, 0.4, 0.5, 3)
    assert np.array_equal(carved, again)
    assert np.all(np.isfinite(carved))
    assert np.array_equal(carved[outlet], z[outlet])
    # Depressions are filled before carving, so a cell may rise to its spill level
    # but never above the highest original cell; incision lowers most of the land.
    assert carved.max() <= z.max() + 1e-6
    assert np.mean(carved[~outlet] < z[~outlet]) > 0.5


def test_graph_carving_equals_pixel_carving_on_a_raster() -> None:
    from map_maker.terrain.pipeline.planet_detail import carve_valleys, graph_carve

    # Windows carve display valleys on the routing cells (``display_valleys``),
    # whose steepest descent has no preferred directions; on a raster's own
    # pixels the graph kernel is the pixel kernel exactly.
    rows = columns = 40
    rng = np.random.default_rng(3)
    _, x = np.mgrid[0:rows, 0:columns]
    z = 20.0 * x + 150.0 * rng.random((rows, columns))
    outlet = np.zeros((rows, columns), dtype=bool)
    outlet[:, 0] = True
    z[outlet] = 0.0
    cells = GridCells.raster(z.shape, 500.0)
    on_cells = graph_carve(
        cells.ptr, cells.nbr, cells.step_m, cells.rank, cells.area_m2, z.ravel(),
        outlet.ravel(), 0.4, 0.5, 3,
    )
    on_pixels = carve_valleys(z, outlet, 500.0, np.full(rows, 500.0), 0.4, 0.5, 3)
    np.testing.assert_allclose(on_cells.reshape(z.shape), on_pixels, rtol=0, atol=1e-9)
    assert np.mean(on_pixels[~outlet] < z[~outlet]) > 0.5


def test_grid_carving_matches_the_mesh_kernels_and_wraps_longitude() -> None:
    from map_maker.terrain.pipeline.planet_detail import carve_valleys
    from map_maker.terrain.pipeline.planet_kernels import (
        accumulate,
        priority_flood,
        steepest_receivers,
        stream_power_implicit,
    )

    rows = columns = 24
    cell = 500.0
    rng = np.random.default_rng(1)
    # Ground without depressions, where the grid and mesh routings agree (the
    # grid routes filled hollows along their thalweg; see the test below).
    z = rng.random((rows, columns)) * 20 + np.arange(columns)[None, :] * 30
    outlet = np.zeros((rows, columns), dtype=bool)
    outlet[:, 0] = True
    z[outlet] = 0.0
    # Reference: the same steps on an explicit 8-neighbour CSR graph.
    index = np.arange(rows * columns).reshape(rows, columns)
    edges: list[tuple[int, int, float]] = []
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr or dc:
                r0, r1 = max(0, -dr), rows - max(0, dr)
                c0, c1 = max(0, -dc), columns - max(0, dc)
                here = index[r0:r1, c0:c1].ravel()
                there = index[r0 + dr : r1 + dr, c0 + dc : c1 + dc].ravel()
                edges += [
                    (int(a), int(b), cell * float(np.hypot(dr, dc)))
                    for a, b in zip(here, there, strict=True)
                ]
    edges.sort(key=lambda edge: edge[0])
    ptr = np.searchsorted([e[0] for e in edges], np.arange(rows * columns + 1)).astype(np.int64)
    nbr = np.array([e[1] for e in edges], dtype=np.int64)
    length = np.array([e[2] for e in edges])
    fixed = outlet.ravel()
    land = np.flatnonzero(~fixed)
    h = z.ravel().copy()
    for _ in range(3):
        filled, parent = priority_flood(h, fixed, ptr, nbr, 1e-3)
        receiver, distance = steepest_receivers(filled, fixed, ptr, nbr, length, parent)
        order = land[np.argsort(filled[land], kind="stable")]
        area = accumulate(order, receiver, fixed, np.full(h.size, cell * cell))
        h = stream_power_implicit(
            filled, order, receiver, distance, fixed, area, np.full(h.size, 0.4), 0.5,
            np.zeros(h.size), 1.0,
        )
    carved = carve_valleys(z, outlet, cell, np.full(rows, cell), 0.4, 0.5, 3)
    np.testing.assert_allclose(carved, h.reshape(rows, columns), atol=1e-9)
    # With wrapping, shifting the map in longitude shifts the result unchanged.
    shifted = carve_valleys(
        np.roll(z, 7, axis=1), np.roll(outlet, 7, axis=1), cell, np.full(rows, cell), 0.4, 0.5,
        3, wrap=True,
    )
    wrapped = carve_valleys(z, outlet, cell, np.full(rows, cell), 0.4, 0.5, 3, wrap=True)
    np.testing.assert_allclose(shifted, np.roll(wrapped, 7, axis=1), atol=1e-9)


def test_regional_parent_reports_lake_cover_and_level(parent: PlanetResult) -> None:
    regional = RegionalParent.from_result(parent)
    lakes = parent.lakes
    on_lake = lakes.lake >= 0
    assert on_lake.any()
    # Without outline detail the cover is the parent's triangle-linear one.
    cover, level, closed = regional.lakes_at(parent.mesh.xyz, np.inf)
    assert np.all(cover[on_lake] > 0.99)
    assert np.allclose(level[on_lake], lakes.level_m[lakes.lake[on_lake]])
    assert np.array_equal(closed[on_lake], lakes.endorheic[lakes.lake[on_lake]])
    assert np.all(cover[~on_lake & parent.land] < 1.0 + 1e-9)
    # Outline detail moves shores by a fraction of the spacing, and finer detail
    # only adds smaller moves, so each level refines the outline of the one above.
    node = parent.mesh.xyz[np.flatnonzero(on_lake)[0]]
    lon, lat = np.degrees(np.arctan2(node[1], node[0])), np.degrees(np.arcsin(node[2]))
    x, y = np.meshgrid(*(np.linspace(-1.5, 1.5, 61) * parent.mesh.spacing_m,) * 2)
    points = inverse_aeqd(x.ravel(), y.ravel(), float(lon), float(lat), parent.mesh.radius_m)
    exact = regional.lakes_at(points, np.inf)[0] > 0.5
    coarse = regional.lakes_at(points, 0.5 * parent.mesh.spacing_m)[0] > 0.5
    fine = regional.lakes_at(points, 0.05 * parent.mesh.spacing_m)[0] > 0.5
    assert 0 < np.mean(coarse != exact) < 0.25
    assert np.mean(fine != coarse) < np.mean(coarse != exact)


def test_world_maps_draw_lakes_with_the_refined_outlines(parent: PlanetResult) -> None:
    from map_maker.terrain.adapters.planet_render import (
        LAKE_REACH_SPACINGS,
        FrameRaster,
        lake_raster,
    )
    from map_maker.terrain.pipeline.planet_lakes import refined_lake_cover

    raster = FrameRaster.build(parent.mesh, parent.world.project.frame, 1024)
    land = np.ones(raster.shape, dtype=bool)
    ids = lake_raster(parent, raster, land)
    straight = raster.interpolate(parent.mesh, (parent.lakes.lake >= 0).astype(np.float64)) > 0.5
    on_lake = ids >= 0
    # The outlines leave the straight triangle contours only near shores...
    changed = on_lake != straight
    assert 0 < changed.sum() < 0.5 * straight.sum()
    nodes = parent.mesh.xyz[parent.lakes.lake >= 0]
    distance = np.min(
        np.linalg.norm(raster.queries[changed.ravel()][:, None] - nodes[None], axis=2), axis=1
    )
    assert np.all(distance < LAKE_REACH_SPACINGS * parent.mesh.spacing_m / parent.mesh.radius_m)
    # ...and are the regional outline at the map's own detail, so zooming refines it.
    detail_m = 2 * 2 * np.pi * parent.mesh.radius_m / raster.shape[1]
    cover, _ = refined_lake_cover(
        parent.mesh, parent.lakes.lake, parent.settings.seed, raster.queries, detail_m
    )
    near = on_lake | changed
    assert np.array_equal(on_lake[near], (cover.reshape(raster.shape) > 0.5)[near])
    assert np.array_equal(lake_raster(parent, raster, land), ids)


def test_regional_rivers_are_as_wide_as_their_channels() -> None:
    from map_maker.terrain.adapters.planet_region import (
        CHANNEL_WIDTH_PER_ROOT_Q,
        MEAN_RUNOFF_M_YR,
        window_rivers,
    )

    n = 200
    rows, columns = np.mgrid[0:n, 0:n].astype(np.float64)
    area = 1e12  # a million square kilometres entering at the top of the valley

    def width(pixel_m: float, bigger: bool = False) -> float:
        # Steep valleys (no meanders) running down the map at columns 60 and 150.
        z = 5000.0 - rows * 10.0 + np.minimum(np.abs(columns - 60), np.abs(columns - 150))
        inflow = np.zeros((n, n))
        inflow[0, 60] = area
        if bigger:
            inflow[0, 150] = 30 * area
        flow = _route(z, rows == n - 1, pixel_m, inflow)
        cover = window_rivers(flow, np.zeros(n * n, dtype=bool), 2_000.0, (n, n))
        return float(cover[n // 2, 20:85].sum())

    channel_m = CHANNEL_WIDTH_PER_ROOT_Q * np.sqrt(area * MEAN_RUNOFF_M_YR / 3.156e7)
    fine = width(20.0)
    assert abs(fine - channel_m / 20.0) < 2.0  # about 23 pixels: the channel itself
    assert 0.3 < width(2_000.0) < 1.5  # a visible line where the channel is sub-pixel
    # A larger river elsewhere in the window does not narrow this one.
    assert width(20.0, bigger=True) == pytest.approx(fine, abs=0.5)


def _winding_valley() -> tuple[WindowFlow, float, float, list[int]]:
    """A big river routed down a gently sloping, winding valley with a noisy floor.

    Returns the window flow, the channel width and the valley length (pixels),
    and the river's pixel path. The noise gives the pixel path the zigzags and
    filled hollows of real regional relief.
    """
    from map_maker.terrain.adapters.planet_region import (
        CHANNEL_WIDTH_PER_ROOT_Q,
        MEAN_RUNOFF_M_YR,
    )

    n, pixel_m, area = 400, 40.0, 2.6e11
    rows, columns = np.mgrid[0:n, 0:n].astype(np.float64)
    axis = 200.0 + 60.0 * np.sin(2 * np.pi * rows / 300.0)
    z = (
        500.0 - 2e-4 * pixel_m * rows + 0.01 * pixel_m * np.abs(columns - axis)
        + np.random.default_rng(5).random((n, n)) * 0.5
    )
    inflow = np.zeros((n, n))
    start = round(axis[0, 0])
    inflow[0, start] = area
    flow = _route(z, rows == n - 1, pixel_m, inflow)
    width = CHANNEL_WIDTH_PER_ROOT_Q * np.sqrt(area * MEAN_RUNOFF_M_YR / 3.156e7) / pixel_m
    valley = float(np.hypot(1.0, np.diff(axis[:, 0])).sum())
    node, chain = start, [start]
    while flow.receiver[node] >= 0:
        node = int(flow.receiver[node])
        chain.append(node)
    return flow, width, valley, chain


def test_meanders_follow_the_valley_without_crossing_themselves() -> None:
    from scipy.spatial import KDTree
    from scipy.special import jv

    from map_maker.terrain.adapters.planet_natural import MEANDER_SWING_MAX, meander

    _, width, valley, chain = _winding_valley()
    n = 400
    steps = np.stack((np.array(chain) % n + 0.5, np.array(chain) // n + 0.5), axis=1)
    wavelength = 11 * width
    marks = np.random.default_rng(3).random(len(steps))
    wound = meander(steps, np.full(len(steps), wavelength), marks)
    assert np.allclose(wound[0], steps[0]) and np.allclose(wound[-1], steps[-1])
    along = np.concatenate(([0.0], np.cumsum(np.hypot(*np.diff(wound, axis=0).T))))
    # No two stretches of channel more than three widths apart along the river
    # come within a width of each other: the channel never crosses or touches itself.
    pairs = KDTree(wound).query_pairs(width, output_type="ndarray")
    assert not np.any(np.abs(along[pairs[:, 0]] - along[pairs[:, 1]]) > 3 * width)
    # It meanders (longer than its valley) but stays in its meander belt: the
    # tightest bend reaches J1 / (pi J0) of a wavelength from the valley line.
    assert 1.15 < along[-1] / valley < 2.5
    gap, _ = KDTree(steps).query(wound)
    belt = jv(1, MEANDER_SWING_MAX) / (np.pi * jv(0, MEANDER_SWING_MAX))
    assert gap.max() < (belt + 0.05) * wavelength


def test_windows_draw_rivers_with_the_runoff_their_basins_gather() -> None:
    from map_maker.terrain.adapters.planet_region import WindowRunoff, river_network

    n, pixel_m = 40, 500.0
    rows, columns = np.mgrid[0:n, 0:n]
    z = 1.0 * columns + 0.01 * np.abs(rows - n / 2)
    outlet = np.zeros((n, n), dtype=bool)
    outlet[:, 0] = True
    inflow = np.zeros((n, n))
    inflow[n // 2, n - 1] = 4e10  # a river from beyond the window, plain area
    cells = GridCells.raster((n, n), pixel_m)
    xy = np.stack(((columns + 0.5).ravel(), (rows + 0.5).ravel()), axis=1).astype(np.float64)

    def network(weight: float, inflow_runoff: float) -> tuple[WindowFlow, np.ndarray]:
        runoff = WindowRunoff(np.full(n * n, weight), (inflow * inflow_runoff).ravel(), 0.25)
        flow = WindowFlow.route(cells, z.ravel(), outlet.ravel(), inflow.ravel(), (), runoff)
        water = np.zeros(n * n, dtype=bool)
        return flow, river_network(flow, water, 1_000.0, xy, pixel_m).discharge

    # Weighted by a runoff of 1, the drainage is the plain drainage.
    flow, _ = network(1.0, 1.0)
    assert np.allclose(flow.runoff_area_m2(), flow.area_m2)
    # A dry window on a river from a wet basin: its own cells run off a fifth of
    # the mean, the inherited river three times.
    flow, discharge = network(0.2, 3.0)
    mouth = (n // 2) * n + 1
    expected = 3.0 * 4e10 + 0.2 * (flow.area_m2[mouth] - 4e10)
    assert flow.runoff_area_m2()[mouth] == pytest.approx(expected, rel=1e-9)
    # The planet's mean runoff (here 250 mm a year) turns it into water.
    assert discharge[mouth] == pytest.approx(expected * 0.25 / 3.156e7, rel=1e-9)
    # Rivers are drawn by the water they gather: each row's own channel drains up
    # to 10 km², over the 5 km² threshold by area but a fifth of it by runoff. At
    # 50 mm a year such channels run dry part of the year, so the dry window draws
    # them as intermittent rivers, and the river from the wet basin in full.
    def drawn(flow: WindowFlow) -> tuple[list[list[int]], np.ndarray]:
        found = river_network(flow, np.zeros(n * n, dtype=bool), 5.0, xy, pixel_m)
        return [line.chain.tolist() for line in found.lines], found.intermittent

    dry, dry_flags = drawn(flow)
    by_area, area_flags = drawn(WindowFlow.route(cells, z.ravel(), outlet.ravel(), inflow.ravel()))
    wet, wet_flags = drawn(network(3.0, 3.0)[0])
    assert sorted(dry) == sorted(by_area) and len(dry) > 10
    channel = (n // 2 + 5) * n + 1  # the mouth of a row's own channel
    assert dry_flags[channel] and not dry_flags[mouth]
    # Without a climate (MEAN_RUNOFF_M_YR), and at three times the mean runoff, every
    # river runs all year.
    assert not area_flags.any() and not wet_flags.any()
    assert sum(map(len, wet)) > sum(map(len, by_area))


def test_intermittent_rivers_are_drawn_dashed_where_they_run_dry() -> None:
    from map_maker.terrain.adapters.planet_natural import (
        RiverLine,
        draw_intermittent,
        draw_river_lines,
    )

    # One line of four nodes across a 100-pixel image, its reaches 30 pixels long,
    # ending in water. Each reach is drawn as the node it flows out of runs: the
    # line runs dry from its second node, whatever the water it ends in.
    x = np.linspace(5.0, 95.0, 91)  # paths step about a pixel
    line = RiverLine(np.stack((x, np.full_like(x, 50.0)), axis=1), np.arange(4))
    widths = np.full(4, 2.0)
    for end_dry in (False, True):
        dry = np.array([False, True, True, end_dry])
        solid = draw_river_lines([line], [], widths, (100, 100), dry=dry)[50]
        dashed = draw_intermittent([line], widths, dry, (100, 100), (6.0, 4.0))[50]
        # The flowing reach is drawn whole; the dry ones in dashes of 6 pixels, 4 apart.
        assert solid[8:30].min() > 0.5 and solid[42:].max() < 0.05
        assert dashed[:30].max() < 0.05
        inked = dashed[40:95] > 0.5
        assert 0.45 < inked.mean() < 0.75
        assert np.count_nonzero(np.diff(inked.astype(int)) == 1) >= 4


def test_wide_regional_rivers_draw_one_channel_as_wide_as_itself() -> None:
    from scipy.ndimage import label

    from map_maker.terrain.adapters.map_parchment import distance_transform_edt
    from map_maker.terrain.adapters.planet_region import window_rivers

    flow, width, valley, _ = _winding_valley()
    n = 400
    cover = window_rivers(flow, np.zeros(n * n, dtype=bool), 2_000.0, (n, n))
    drawn = cover > 0.5
    # One channel, nowhere much wider than itself: tangled bends merged into
    # blobs many widths across.
    parts = np.zeros((n, n), dtype=np.int32)
    label(drawn, structure=np.ones((3, 3)), output=parts)
    assert parts.max() == 1
    assert 2 * float(distance_transform_edt(np.pad(drawn, 1)).max()) < 1.6 * width
    # Its area is a channel longer than the valley, not a self-overlapping one.
    assert 1.15 < float(cover.sum()) / (width * valley) < 2.5


def test_dunes_run_with_the_wind_and_belong_to_the_place() -> None:
    from map_maker.terrain.adapters.planet_region import DUNE_LENGTH_M, dune_crests, window_points

    planet_m = 6.0e6

    def field(pixels: int, pixel_m: float = 500.0) -> np.ndarray:
        points, _ = window_points(20.0, 15.0, pixel_m * pixels / 2, pixels, planet_m)
        wind = np.zeros((pixels, pixels, 2))
        wind[..., 0] = 7.0  # an east wind everywhere
        return dune_crests(points, planet_m, wind, pixel_m, np.ones((pixels, pixels), dtype=bool))

    small = field(200)
    assert small.max() > 0.5
    # Crests run along the wind: they change far more across it than along it.
    assert np.abs(np.diff(small, axis=0)).mean() > 3 * np.abs(np.diff(small, axis=1)).mean()
    # A larger window about the same centre has these pixels 30 further in. Away
    # from the small window's edges, where its streaks are cut short, the dunes
    # are the same: they belong to the place, not to the window's origin.
    big = field(260)
    reach = int(np.ceil(0.5 * DUNE_LENGTH_M / 500.0))
    inner = slice(reach + 1, 200 - reach - 1)
    np.testing.assert_allclose(
        small[:, inner], big[30:230, 30 + reach + 1 : 230 - reach - 1], atol=1e-9
    )
    # Maps too coarse to resolve the dune spacing draw none.
    assert not field(64, 2_000.0).any()


def test_meanders_keep_river_ends_and_wind_the_middle() -> None:
    from map_maker.terrain.adapters.planet_natural import meander

    path = np.stack((np.linspace(0, 400, 50), np.full(50, 100.0)), axis=1)
    marks = np.random.default_rng(3).random(50)
    wound = meander(path, np.full(50, 40.0), marks, anchors=np.array([25]))
    assert np.allclose(wound[0], path[0]) and np.allclose(wound[-1], path[-1], atol=1.5)
    middle = int(0.5 * len(wound))
    assert abs(wound[middle, 1] - 100.0) < 6.0  # pinned at the junction
    length = np.hypot(*np.diff(wound, axis=0).T).sum()
    assert 1.15 < length / 400 < 3.0  # sinuosity of a meandering river


def test_graph_flow_drains_every_cell_and_counts_inflow() -> None:
    rows = columns = 30
    _, x = np.mgrid[0:rows, 0:columns]
    z = 10.0 * x + np.random.default_rng(4).random((rows, columns))
    outlet = np.zeros((rows, columns), dtype=bool)
    outlet[:, 0] = True
    inflow = np.zeros((rows, columns))
    inflow[15, -1] = 1e9
    receiver, area, filled = _grid_flow(z, outlet, 100.0, inflow)
    assert np.all(filled >= z - 1e-9)
    land = ~outlet.ravel()
    assert np.all(receiver[land] >= 0)
    # Everything (cells plus inflow) reaches the outlets.
    into_outlet = land & outlet.ravel()[np.maximum(receiver, 0)]
    assert area[into_outlet].sum() == pytest.approx(land.sum() * 100.0**2 + 1e9, rel=1e-9)


def _straight_channel_share(receiver: np.ndarray, area: np.ndarray, min_area: float) -> float:
    """Share of channel cells whose next eight steps keep one grid direction."""
    channel = np.flatnonzero((area >= min_area) & (receiver >= 0))
    step = receiver[channel] - channel
    here, straight = channel, np.ones(len(channel), dtype=bool)
    for _ in range(8):
        nxt = receiver[here]
        straight &= (nxt >= 0) & (nxt - here == step)
        here = np.where(nxt >= 0, nxt, here)
    return float(straight.mean())


def test_grid_routing_follows_the_ground_through_filled_hollows() -> None:
    """Flow across a filled depression follows its thalweg, not straight grid lines.

    Steepest descent on the 1 mm fill gradient ran straight across every filled
    hollow from its spill point, and display carving cut those lines into plains
    as straight 0, 45 and 90 degree grooves.
    """
    from scipy.ndimage import gaussian_filter

    n, cell = 96, 500.0
    rng = np.random.default_rng(5)
    y, x = np.mgrid[0:n, 0:n] - (n - 1) / 2
    texture = gaussian_filter(rng.normal(size=(n, n)), 3.0)
    # A closed basin of rough ground: everything below its lowest rim point fills.
    z = 500.0 + 6.0 * np.hypot(x, y) + 25.0 * texture / texture.std()
    outlet = np.zeros((n, n), dtype=bool)
    outlet[[0, -1], :] = True
    outlet[:, [0, -1]] = True
    receiver, area, filled = _grid_flow(z, outlet, cell, np.zeros((n, n)))
    land = ~outlet.ravel()
    assert np.mean((filled - z)[~outlet] > 0.01) > 0.5
    assert np.all(receiver[land] >= 0)
    into_outlet = land & outlet.ravel()[np.maximum(receiver, 0)]
    assert area[into_outlet].sum() == pytest.approx(land.sum() * cell**2, rel=1e-9)
    # Rough ground bends channels within a few cells; fill rings drew long
    # straight ones (about 60 % of channel cells here).
    assert _straight_channel_share(receiver, area, 50 * cell**2) < 0.2


def test_ridged_display_detail_is_continuous() -> None:
    """Ridged detail has sharp crests but no steps.

    Damping by the ridged gradient, which flips sign at every zero crossing,
    stepped all finer octaves there: sharp scarps along the value-noise lattice,
    seen as straight north-south and east-west lines on plains.
    """
    from map_maker.terrain.pipeline.planet_detail import eroded_fbm

    def largest_step(samples: int, ridged: float) -> float:
        # An arc of about 300 km on a 6,000 km planet, crossing many zero lines
        # of the coarse octaves (30 km wavelength).
        t = np.linspace(0.0, 0.05, samples)
        points = np.stack((np.cos(t), np.sin(t), np.full_like(t, 0.3)), axis=1)
        points /= np.linalg.norm(points, axis=1)[:, None]
        values = eroded_fbm(points, np.full(samples, ridged), 17, 5, 200.0, 0.5, 0.1)
        return float(np.abs(np.diff(values)).max())

    for ridged in (0.15, 0.5, 1.0):
        # A continuous field changes ten times less over ten times shorter steps.
        assert largest_step(200_001, ridged) < 0.3 * largest_step(20_001, ridged)


def test_ridged_display_detail_draws_no_lattice_lines_where_the_lattice_meets_the_map() -> None:
    """Near the equator and the poles the noise lattice's planes cross a north-up map
    as north-south and east-west lines. Ridged value noise, every octave on that
    lattice, drew straight creases and square blocks there: on a local map of a range
    2 degrees from the equator, the slope had 5-10 times as much power on the image
    axes as beside them.
    """
    from map_maker.terrain.adapters.planet_region import window_points
    from map_maker.terrain.pipeline.planet_detail import eroded_fbm

    pixels = 128
    taper = np.outer(np.hanning(pixels), np.hanning(pixels))
    c = pixels // 2
    band = slice(c + 4, c + c // 2)
    offsets = (-5, -4, -3, 3, 4, 5)  # rows and columns just beside the axes
    for lon, lat in ((0.0, 0.0), (37.0, 0.5), (90.0, 89.0)):
        points, _ = window_points(lon, lat, 30e3, pixels, 6.0e6)
        detail = eroded_fbm(points, np.ones(len(points)), 17, 3, 6.0e6 / 10e3, 0.89, 0.1)
        for slope in np.gradient(detail.reshape(pixels, pixels)):
            power = np.abs(np.fft.fftshift(np.fft.fft2((slope - slope.mean()) * taper))) ** 2
            on_axes = power[c, band].mean() + power[band, c].mean()
            beside = np.mean(
                [power[c + d, band].mean() + power[band, c + d].mean() for d in offsets]
            )
            # Value noise: 2.3-6.4 here.
            assert on_axes < 1.5 * beside, (lon, lat, on_axes / beside)


def test_sand_seas_need_dry_flat_low_ground() -> None:
    from map_maker.terrain.adapters.planet_natural import erg_cover
    from map_maker.terrain.pipeline.planet_cover import LocalClimate

    rng = np.random.default_rng(5)
    points = rng.normal(size=(400, 3))
    points /= np.linalg.norm(points, axis=1)[:, None]
    shape = (20, 20)
    flat, steep = np.zeros(shape), np.full(shape, 0.2)
    low = np.full(shape, -0.8)

    def climate(precipitation: float) -> LocalClimate:
        full = np.full(shape, 1.0)
        return LocalClimate(25 * full, 32 * full, precipitation * full, 1800 * full)

    dry = erg_cover(points, 6.0e6, climate(30.0), flat, low)
    assert dry.max() > 0.5
    assert np.all(erg_cover(points, 6.0e6, climate(30.0), steep, low) < 1e-9)
    assert np.all(erg_cover(points, 6.0e6, climate(900.0), flat, low) < 1e-9)


TINY_LEVELS = (
    RegionalSettings(
        spacing_km=30, process_area_km2=3_000, calibration_iterations=1, tile_km=1500,
        halo_km=200,
    ),
    RegionalSettings(
        spacing_km=10, process_area_km2=300, calibration_iterations=2, tile_km=300,
        halo_km=60,
    ),
)


def test_detail_levels_have_their_own_seeds() -> None:
    from map_maker.terrain.domain.planet import REGION_LEVELS, tile_stage_prefix
    from map_maker.terrain.domain.seeds import stage_seed
    from map_maker.terrain.pipeline.planet_tiles import level_seed

    assert tile_stage_prefix(1) == "planet.tile."
    assert len({tile_stage_prefix(level) for level in (1, 2, 3)}) == 3
    assert len({level_seed(7, level) for level in (1, 2, 3)}) == 3
    assert level_seed(7) == stage_seed(7, "planet.tile.relief")
    spacings = [settings.spacing_km for settings in REGION_LEVELS]
    assert spacings == sorted(spacings, reverse=True)


def test_tile_processes_match_one_process_and_leave_no_job_file(
    parent: PlanetResult, tmp_path: Path
) -> None:
    from map_maker.terrain.application.planet_region import ensure_level_tiles

    planet = RegionalParent.from_result(parent)
    grid = TileGrid.for_planet(parent.mesh.radius_m, TINY_LEVELS[0])
    needed = grid.tiles_near(_land_centre(parent), 200e3)[:2]
    assert len(needed) == 2
    # Workers read the job (with its whole parent planet) from a file, not a pipe.
    _, pooled = ensure_level_tiles(
        planet, "p" * 64, tmp_path / "pool", 1, needed, TINY_LEVELS, workers=2
    )
    _, single = ensure_level_tiles(
        planet, "p" * 64, tmp_path / "one", 1, needed, TINY_LEVELS, workers=1
    )
    for tile in needed:
        assert np.array_equal(pooled[tile].elevation_m, single[tile].elevation_m)
    assert not list((tmp_path / "pool").rglob(".job-*"))


def test_a_window_left_to_choose_takes_the_tile_processes_that_fit(
    parent: PlanetResult, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from map_maker.terrain.application import planet_region

    class Reached(RuntimeError):
        """Raised in place of making tiles."""

    asked: list[tuple[int, int]] = []
    used: list[int] = []
    said: list[str] = []

    def fitting(nodes: int, tiles: int, most: int) -> int:
        assert tiles >= 2
        asked.append((nodes, most))
        return 1

    def make_tiles(*_arguments: object, workers: int, **_others: object) -> object:
        used.append(workers)
        raise Reached

    monkeypatch.setattr(planet_region, "default_workers", lambda: 4)
    monkeypatch.setattr(planet_region, "fitting_workers", fitting)
    monkeypatch.setattr(planet_region, "ensure_level_tiles", make_tiles)
    planet = RegionalParent.from_result(parent)

    def window(workers: int | None) -> None:
        planet_region.region_window(
            planet, "p" * 64, tmp_path, _land_centre(parent), 300.0, levels=TINY_LEVELS,
            pixels=96, workers=workers, progress=lambda _share, message: said.append(message),
            low_memory_ok=True,
        )

    with pytest.raises(Reached):
        window(None)
    assert asked == [(parent.mesh.size, 4)] and used == [1]
    assert said == ["Memory is short: using 1 of 4 tile processes"]
    # A number the caller states stands.
    with pytest.raises(Reached):
        window(3)
    assert len(asked) == 1 and used == [1, 3] and len(said) == 1


def test_tile_processes_share_the_kernel_threads(monkeypatch: pytest.MonkeyPatch) -> None:
    from map_maker.terrain.pipeline import planet_tiles

    monkeypatch.setattr(planet_tiles, "get_num_threads", lambda: 8)
    shares = [planet_tiles.kernel_threads_each(n) for n in (1, 2, 3, 8, 9, 20)]
    assert shares == [8, 4, 2, 1, 1, 1]
    asked: list[int] = []
    monkeypatch.setattr(planet_tiles, "set_num_threads", asked.append)
    for threads in (0, 3, 50):
        planet_tiles.use_kernel_threads(threads)
    assert asked == [1, 3, 8]


def test_level_parent_carries_the_coarser_relief_and_drains(
    parent: PlanetResult, tmp_path: Path
) -> None:
    from dataclasses import replace

    from map_maker.terrain.application.planet_region import ensure_level_tiles
    from map_maker.terrain.pipeline.planet_levels import level_parent, level_parent_radius

    planet = RegionalParent.from_result(parent)
    centre = _land_centre(parent)
    grid = TileGrid.for_planet(parent.mesh.radius_m, TINY_LEVELS[0])
    relief = ReliefWarp.for_parent(TINY_LEVELS, 2, parent.settings.seed)
    needed = grid.tiles_near(
        centre, level_parent_radius(planet, 300e3, 30.0) + relief.reach_m
    )
    grid, tiles = ensure_level_tiles(
        planet, "p" * 64, tmp_path, 1, needed, TINY_LEVELS, workers=1
    )

    def uplift(xyz: np.ndarray) -> np.ndarray:
        return 1e-3 * (1 + np.sin(4.0 * xyz[:, 0]) * np.cos(3.0 * xyz[:, 1]))

    # A smooth uplift field, to see how planet forcing reaches the patch.
    forced = replace(planet, steady_uplift=uplift(parent.mesh.xyz))
    patch = level_parent(forced, grid, tiles, centre, 300e3, 30.0, relief)
    land = patch.land
    assert land.any()
    coarse = blend(grid, tiles, relief(patch.mesh.xyz, parent.mesh.radius_m))
    # Tiles leave out young landforms; the patch carries them on top, as the planet
    # does, so its relief without them is the coarser level's.
    young = np.where(land, planet.sample(patch.mesh.xyz, planet.young_m()), 0.0)
    assert np.allclose(patch.young_m(), young)
    assert np.allclose(patch.surface_m - young, np.where(land, np.maximum(coarse, 1.0), 0.0))
    # Every land node drains except the rim ring, which is the patch's outlet.
    descending = patch.receiver[land] >= 0
    assert descending.mean() > 0.75
    assert np.all(patch.area_m2[land & (patch.receiver >= 0)] > 0)
    # Forcing comes onto the patch smoothly, as level 1 takes it: triangle-linear
    # sampling carried the planet's triangles down every level as straight creases.
    # The patch holds the coarser relief where the warps carry its nodes, and it
    # takes the forcing there too.
    points = patch.mesh.xyz[land]
    moved = patch.on_planet(points)
    assert np.median(np.linalg.norm(moved - points, axis=1)) * parent.mesh.radius_m > 1e3
    smooth = np.abs(patch.steady_uplift[land] - uplift(moved)).mean()
    linear = np.abs(forced.sample(moved, forced.steady_uplift) - uplift(moved)).mean()
    assert smooth < 0.5 * linear
    # Basins and lakes stay on the planet mesh, so every level refines the same
    # margins and outlines, found where the patch's relief holds them: found at
    # its own nodes, they lay off the coarser relief's basins and lake basins.
    on_patch = patch.basin_at(points, 20e3)
    on_planet = planet.basin_at(moved, 20e3)
    assert on_patch is not None and on_planet is not None
    assert np.array_equal(on_patch, on_planet)
    for found, expected in zip(
        patch.lakes_at(points, 20e3), planet.lakes_at(moved, 20e3), strict=True
    ):
        assert np.array_equal(found, expected)


def test_level_parents_are_as_warm_as_the_planet_at_every_height(
    parent: PlanetResult, tmp_path: Path
) -> None:
    from dataclasses import replace

    from map_maker.terrain.application.planet_region import ensure_level_tiles
    from map_maker.terrain.pipeline.planet_levels import level_parent, level_parent_radius

    planet = RegionalParent.from_result(parent)
    # A climate that cools at the lapse rate with height, held at the planet
    # surface as a simulated climate is.
    lapse = planet.settings.climate.lapse_c_per_km
    ground = planet.surface_m - planet.young_m()
    planet = replace(
        planet,
        temperature_c=15.0 - lapse * ground / 1000,
        warm_season_c=25.0 - lapse * ground / 1000,
    )
    centre = _land_centre(parent)
    grid = TileGrid.for_planet(parent.mesh.radius_m, TINY_LEVELS[0])
    relief = ReliefWarp.for_parent(TINY_LEVELS, 2, parent.settings.seed)
    needed = grid.tiles_near(
        centre, level_parent_radius(planet, 300e3, 30.0) + relief.reach_m
    )
    grid, tiles = ensure_level_tiles(
        planet, "p" * 64, tmp_path, 1, needed, TINY_LEVELS, workers=1
    )
    # The coarser tiles the patch stands on depart from the planet surface: by
    # their own relief, and here 400 m higher on top of it...
    tiles = {
        t: replace(s, elevation_m=np.where(s.elevation_m > 0, s.elevation_m + 400.0, 0.0))
        for t, s in tiles.items()
    }
    patch = level_parent(planet, grid, tiles, centre, 300e3, 30.0, relief)
    points = patch.mesh.xyz[patch.land]
    coarse = (patch.surface_m - patch.young_m())[patch.land]
    assert np.mean(coarse - planet.sample(points, ground)) > 300.0
    # ...yet at any height a finer level is as warm as the planet there.
    heights = np.linspace(0.0, 3000.0, len(points))
    for source in (planet, patch):
        found = source.temperatures_at(points, heights)
        assert found is not None
        assert np.allclose(found[0], 15.0 - lapse * heights / 1000, atol=0.01)
        assert np.allclose(found[1], 25.0 - lapse * heights / 1000, atol=0.01)


def _river_step(parent: PlanetResult) -> int:
    """The planet node with the largest drainage whose step runs between inland land."""
    receiver = parent.flow.receiver
    inland = parent.land & (parent.coast_m > 300e3) & (parent.lakes.lake < 0)
    steps = inland & (receiver >= 0) & inland[np.maximum(receiver, 0)]
    return int(np.argmax(np.where(steps, parent.flow.area_m2, 0.0)))


def _lonlat(xyz: np.ndarray) -> tuple[float, float]:
    unit = xyz / np.linalg.norm(xyz)
    return float(np.degrees(np.arctan2(unit[1], unit[0]))), float(np.degrees(np.arcsin(unit[2])))


def test_level_parents_bring_planet_rivers_in_across_the_area_they_serve(
    parent: PlanetResult, tmp_path: Path
) -> None:
    from map_maker.terrain.application.planet_region import ensure_level_tiles
    from map_maker.terrain.pipeline.planet_levels import level_parent, level_parent_radius

    planet = RegionalParent.from_result(parent)
    # A small area served, centred where a big planet river step ends: one planet
    # step is longer than a quarter of the radius, so a patch reaching only that
    # far started the river at its receiver, inside the area served.
    node = _river_step(parent)
    centre = _lonlat(parent.mesh.xyz[parent.flow.receiver[node]])
    radius_m = 75e3
    grid = TileGrid.for_planet(parent.mesh.radius_m, TINY_LEVELS[0])
    relief = ReliefWarp.for_parent(TINY_LEVELS, 2, parent.settings.seed)
    needed = grid.tiles_near(
        centre, level_parent_radius(planet, radius_m, 30.0) + relief.reach_m
    )
    grid, tiles = ensure_level_tiles(
        planet, "p" * 64, tmp_path, 1, needed, TINY_LEVELS, workers=1
    )
    patch = level_parent(planet, grid, tiles, centre, radius_m, 30.0, relief)
    mesh, receiver, area = patch.mesh, patch.receiver, patch.area_m2
    middle = parent.mesh.xyz[parent.flow.receiver[node]]
    served = mesh.radius_m * np.arccos(np.clip(mesh.xyz @ middle, -1, 1)) <= radius_m
    # Water in the area served fell there or crossed its rim, counted as each
    # node's own area or weighted by its runoff.
    entering = ~served & (receiver >= 0) & served[np.maximum(receiver, 0)]
    fell = float(np.sum(mesh.area_m2[served & patch.land]))
    assert area[served].max() <= 1.001 * (area[entering].sum() + fell)
    runoff = 1.0 if patch.runoff_weight is None else patch.runoff_weight
    weighted = patch.runoff_area_m2()
    fell = float(np.sum((mesh.area_m2 * runoff)[served & patch.land]))
    assert weighted[served].max() <= 1.001 * (weighted[entering].sum() + fell)


def test_the_planet_and_level_parents_weight_drainage_by_runoff_alike(
    parent: PlanetResult, tmp_path: Path
) -> None:
    from dataclasses import replace

    from map_maker.terrain.application.planet_region import ensure_level_tiles
    from map_maker.terrain.pipeline.planet_levels import level_parent, level_parent_radius
    from map_maker.terrain.pipeline.planet_regional import MIN_RUNOFF_WEIGHT

    xyz = parent.mesh.xyz
    # Runoff varying twentyfold. Tiles erode by drainage that weights their own
    # nodes by it; the planet's rivers had come into them unweighted.
    # The present climate, which maps draw rivers by, runs off the other way round.
    planet = replace(
        RegionalParent.from_result(parent),
        runoff_weight=np.exp(1.5 * np.sin(9.0 * xyz[:, 0] + 7.0 * xyz[:, 2])),
        present_weight=np.exp(-1.5 * np.sin(9.0 * xyz[:, 0] + 7.0 * xyz[:, 2])),
    )
    assert planet.runoff_weight is not None and planet.present_weight is not None

    def adds(source: RegionalParent, area: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """What each draining node adds to the drainage passed down to it, and the nodes."""
        drains = np.flatnonzero(source.land & (source.receiver >= 0))
        drains = drains[source.land[source.receiver[drains]]]
        own = area.copy()
        np.subtract.at(own, source.receiver[drains], area[drains])
        return own, drains

    # The planet's weighted drainage: each land node adds its area times its weight.
    for area, scale in (
        (planet.runoff_area_m2(), planet.runoff_weight),
        (planet.present_area_m2(), planet.present_weight),
    ):
        own, drains = adds(planet, area)
        assert np.median(own[drains] / (scale * planet.mesh.area_m2)[drains]) == pytest.approx(1.0)
    centre = _land_centre(parent)
    grid = TileGrid.for_planet(parent.mesh.radius_m, TINY_LEVELS[0])
    relief = ReliefWarp.for_parent(TINY_LEVELS, 2, parent.settings.seed)
    needed = grid.tiles_near(centre, level_parent_radius(planet, 300e3, 30.0) + relief.reach_m)
    grid, tiles = ensure_level_tiles(planet, "p" * 64, tmp_path, 1, needed, TINY_LEVELS, workers=1)
    patch = level_parent(planet, grid, tiles, centre, 300e3, 30.0, relief)
    assert patch.runoff_weight is not None and patch.present_weight is not None
    # A level parent counts all three alike: each node adds its own area, or that
    # times its runoff in either climate, and the planet's rivers entering add
    # theirs on top.
    for area, scale in (
        (patch.area_m2, np.ones(patch.mesh.size)),
        (patch.runoff_area_m2(), np.maximum(patch.runoff_weight, MIN_RUNOFF_WEIGHT)),
        (patch.present_area_m2(), patch.present_weight),
    ):
        own, drains = adds(patch, area)
        inner = drains[area[patch.receiver[drains]] > 0]
        ratio = own[inner] / (patch.mesh.area_m2 * scale)[inner]
        assert np.median(ratio) == pytest.approx(1.0)
        assert ratio.min() > 1 - 1e-9
    # Weighted drainage is not plain drainage scaled: wet and dry basins differ.
    big = patch.land & (patch.area_m2 > 30 * patch.mesh.area_m2)
    assert np.ptp(np.log(patch.runoff_area_m2()[big] / patch.area_m2[big])) > 1.0
    # Maps take rivers in with the present climate's water, whatever the tiles
    # eroded by: where one climate is wet the other is dry. A river brings what it
    # gathered beyond its last node outside the window, whose own ground lies about
    # the window's rim.
    from map_maker.terrain.adapters.planet_region import river_crossings

    _, _, entering = river_crossings(planet, centre, 300e3)
    carried = planet.present_area_m2() - planet.present_weight * planet.mesh.area_m2
    gap = np.abs(entering[:, None] - carried[None, :]).min(axis=1)
    assert len(entering) and np.all(gap <= 1e-9 * entering)
    wet = np.log(patch.runoff_area_m2()[big] / patch.area_m2[big])
    present = np.log(patch.present_area_m2()[big] / patch.area_m2[big])
    assert np.corrcoef(wet, present)[0, 1] < -0.5


def test_finer_tiles_cut_a_planet_river_in_one_channel_where_the_coarser_relief_has_it(
    parent: PlanetResult, tmp_path: Path
) -> None:
    from map_maker.terrain.application.planet_region import ensure_level_tiles
    from map_maker.terrain.pipeline.planet_levels import level_parent, level_parent_radius
    from map_maker.terrain.pipeline.planet_patch import forward_aeqd
    from map_maker.terrain.pipeline.planet_regional import channel_depth_m

    planet = RegionalParent.from_result(parent)
    radius_m, spacing_km = parent.mesh.radius_m, TINY_LEVELS[1].spacing_km
    node = _river_step(parent)
    middle = _lonlat(parent.mesh.xyz[parent.flow.receiver[node]])
    # Two overlapping finer tiles either side of where a big planet river step ends.
    served_m = 150e3
    centres = [
        _lonlat(inverse_aeqd(np.array([dx]), np.zeros(1), *middle, radius_m)[0])
        for dx in (-50e3, 50e3)
    ]
    grid = TileGrid.for_planet(radius_m, TINY_LEVELS[0])
    relief = ReliefWarp.for_parent(TINY_LEVELS, 2, parent.settings.seed)
    reach = level_parent_radius(planet, served_m, TINY_LEVELS[0].spacing_km) + relief.reach_m
    needed = tuple(sorted({t for c in centres for t in grid.tiles_near(c, reach)}))
    grid, tiles = ensure_level_tiles(
        planet, "p" * 64, tmp_path, 1, needed, TINY_LEVELS, workers=1
    )
    big = parent.flow.area_m2[node]
    deep = channel_depth_m(np.array([big]))[0]
    # The planet's links at least as big as that step, in a plane about it.
    links = np.flatnonzero(
        parent.land & (parent.flow.receiver >= 0) & (parent.flow.area_m2 >= big)
    )
    start = forward_aeqd(parent.mesh.xyz[links], *middle, radius_m)
    step = forward_aeqd(parent.mesh.xyz[parent.flow.receiver[links]], *middle, radius_m) - start

    def off_links(xyz: np.ndarray) -> np.ndarray:
        xy = forward_aeqd(xyz, *middle, radius_m)
        along = np.einsum("pkj,kj->pk", xy[:, None] - start, step)
        along /= np.einsum("kj,kj->k", step, step)
        foot = start + np.clip(along, 0, 1)[..., None] * step
        return np.linalg.norm(xy[:, None] - foot, axis=2).min(axis=1)

    channels = []
    for centre in centres:
        patch = level_parent(
            planet, grid, tiles, centre, served_m, TINY_LEVELS[0].spacing_km, relief
        )
        region = world_patch(*centre, served_m / 1e3, spacing_km, radius_m, parent.settings.seed)
        depth = parent_channels(patch, region, TINY_LEVELS[1].process_area_km2 * 1e6).depth_m
        # Inside the tile's blend support, away from its ring.
        support = np.hypot(*region.plane_m.T) < 0.8 * served_m
        xyz = region.mesh.xyz[(depth >= deep) & support]
        assert patch.planet_points is not None and len(xyz) > 10
        # The channel runs along the planet's link where the warps carry the
        # tile's nodes, so in the coarser level's channel. Stepping towards the
        # receiver instead drifted 20-30 km off this 200 km link.
        on_planet = off_links(patch.planet_points(xyz))
        assert on_planet.max() < 1.5 * spacing_km * 1e3
        assert np.median(on_planet) < 0.5 * spacing_km * 1e3
        channels.append(forward_aeqd(xyz, *middle, radius_m))
    # Where both tiles reach, they cut the river in one channel, on the same
    # world-fixed nodes, not side by side.
    from scipy.spatial import KDTree

    supports = [np.array([dx, 0.0]) for dx in (-50e3, 50e3)]

    def in_both(xy: np.ndarray) -> np.ndarray:
        return xy[np.all([np.hypot(*(xy - s).T) < 0.8 * served_m for s in supports], axis=0)]

    shared = [in_both(c) for c in channels]
    assert min(len(c) for c in shared) > 5
    apart = np.r_[KDTree(shared[1]).query(shared[0])[0], KDTree(shared[0]).query(shared[1])[0]]
    assert apart.max() < 1.5 * spacing_km * 1e3


def test_level_two_windows_repeat_exactly_and_agree_with_level_one(
    parent: PlanetResult, tmp_path: Path
) -> None:
    from map_maker.terrain.application.planet_region import region_window

    planet = RegionalParent.from_result(parent)
    centre = _land_centre(parent)

    def window(level: int) -> np.ndarray:
        run = region_window(
            planet, "p" * 64, tmp_path, centre, 200.0, level=level, levels=TINY_LEVELS,
            pixels=96, workers=1,
        )
        assert run.level == level
        return run.window.elevation_m

    fine, again = window(2), window(2)
    assert np.array_equal(fine, again, equal_nan=True)
    coarse = window(1)
    inside = np.isfinite(fine) & np.isfinite(coarse) & (coarse > 0)
    assert inside.mean() > 0.3
    # The finer level adds detail but keeps the coarser level's broad relief.
    from scipy.ndimage import gaussian_filter

    def smooth(values: np.ndarray) -> np.ndarray:
        # At the coarse level's own scale (its 30 km spacing is about 7 pixels).
        return gaussian_filter(np.where(inside, values, 0.0), 8) / np.maximum(
            gaussian_filter(inside * 1.0, 8), 1e-6
        )

    error = (smooth(fine) - smooth(coarse))[inside]
    assert np.sqrt(np.mean(error**2)) < 0.35 * np.std(coarse[inside]) + 50.0


def test_display_detail_is_world_anchored_and_coarse_bands_match_their_level() -> None:
    from map_maker.terrain.adapters.planet_region import band_detail
    from map_maker.terrain.pipeline.planet_mesh import fibonacci_nodes

    points = fibonacci_nodes(20_000, seed=3, jitter=0.5)
    for ridged in (0.0, 1.0):
        shape = np.full(len(points), ridged)
        full = band_detail(points, shape, 99, 6.0e6, 1_000.0, 3)
        # Zero-mean and of unit rms over the whole sphere, not re-centred per window.
        assert abs(float(full.mean())) < 0.03
        assert float(full.std()) == pytest.approx(1.0, abs=0.05)
        # A finer level draws a coarser level's band as that level's largest octaves.
        largest = band_detail(points, shape, 99, 6.0e6, 1_000.0, 2)
        assert np.corrcoef(full, largest)[0, 1] > 0.9


def test_display_detail_adds_earths_relief_the_tiles_lack_at_every_level() -> None:
    from map_maker.terrain.adapters.planet_region import (
        REGION_DETAIL_SCALE,
        display_rough,
        earth_relief,
        erosion_relief,
    )

    planet_m, pixels = 6.0e6, 180
    land = np.ones((pixels, pixels), dtype=bool)
    inner = (slice(30, 150), slice(30, 150))
    fast, slow = np.full((pixels, pixels), 2e-3), np.full((pixels, pixels), 2e-5)

    def added(z: np.ndarray, uplift: np.ndarray, points: np.ndarray, spacing_m: float) -> float:
        """The detail's rms on the window's middle, per mesh spacing."""
        found = display_rough(z, land, uplift, points, spacing_m / 3, spacing_m, 5, planet_m)
        return float(np.std((found.rough - z)[inner])) / spacing_m

    for spacing_m in (5_000.0, 1_000.0, 200.0):
        # Each level drawn at pixels a third of its spacing, 60 spacings across.
        offset = (np.arange(pixels) + 0.5 - pixels / 2) * spacing_m / 3
        east, north = np.meshgrid(offset, -offset)
        points = inverse_aeqd(
            np.asarray(east.ravel(), dtype=np.float64), np.asarray(north.ravel(), dtype=np.float64),
            20.0, 10.0, planet_m,
        )
        # A flank the mesh resolves gains detail of Earth's relief about the spacing
        # at its resolved slope and uplift, of which valleys carve the rest...
        flank = 3_000.0 + 0.3 * east
        for uplift in (fast, slow):
            earth = float(earth_relief(np.array(0.3)) * erosion_relief(uplift[0, 0], spacing_m))
            expected = REGION_DETAIL_SCALE * earth
            assert added(flank, uplift, points, spacing_m) == pytest.approx(expected, rel=0.15)
        # ...and a flank that already carries it gains none.
        expected = float(earth_relief(np.array(0.3)) * erosion_relief(fast[0, 0], spacing_m))
        bumps = np.sin(2 * np.pi * east / spacing_m) * np.sin(2 * np.pi * north / spacing_m)
        rippled = flank + 2 * expected * spacing_m * bumps
        assert added(rippled, fast, points, spacing_m) < 0.1 * expected


def test_faster_eroding_ground_has_more_relief_about_coarser_meshes() -> None:
    from map_maker.terrain.adapters.planet_region import erosion_relief

    rates = np.geomspace(1e-7, 1e-2, 60)  # m/yr
    for spacing_m in (200.0, 1_000.0, 5_000.0):
        share = erosion_relief(rates, spacing_m)
        # More relief about the mesh the faster the ground erodes, until it stands
        # at threshold slopes; ground slower than any basin dated is held at the
        # slowest.
        assert np.all(np.diff(share) >= 0)
        assert share[-1] == share[-2]
        assert share[0] == share[1] > 0.6
    # Threshold relief reaches coarser spacings only on faster ground: a rate that
    # saturates the local mesh still roughens the region's.
    moderate = np.array([2e-4])
    assert erosion_relief(moderate, 200.0)[0] == erosion_relief(np.array([1e-2]), 200.0)[0]
    assert erosion_relief(moderate, 5_000.0)[0] < erosion_relief(np.array([1e-2]), 5_000.0)[0]
    # Slow ground has less relief about a coarse mesh than fast ground by far more.
    span = {s: erosion_relief(np.array([1e-2]), s)[0] / erosion_relief(np.array([1e-5]), s)[0]
            for s in (200.0, 5_000.0)}
    assert span[5_000.0] > 1.5 * span[200.0]


def test_slope_factor_steepens_as_earths_slopes_do_between_levels() -> None:
    from map_maker.terrain.adapters.planet_region import slope_factor

    slow, fast = np.array(1e-5), np.array(3e-3)  # uplift, m/yr
    # Slopes at pixels a third of each level's spacing on five Copernicus ranges grew
    # x1.7-2.4 from a 5 km to a 1 km mesh, in dated basins x2.1-2.2 at any rate...
    for uplift in (slow, fast):
        assert slope_factor(5_000.0, uplift) == 1.0
        assert 1.7 < slope_factor(5_000.0, uplift) / slope_factor(1_000.0, uplift) < 2.4
    # ...and from 1 km to 200 m x1.6 where the ground erodes slowly, but only x1.33
    # where it erodes fast enough to stand near threshold slopes.
    assert 1.5 < slope_factor(1_000.0, slow) / slope_factor(200.0, slow) < 1.7
    assert 1.25 < slope_factor(1_000.0, fast) / slope_factor(200.0, fast) < 1.45


def test_nested_windows_colour_and_shade_the_same_slopes(
    parent: PlanetResult, tmp_path: Path
) -> None:
    from map_maker.terrain.adapters.planet_region import window_shading
    from map_maker.terrain.application.planet_region import region_window

    planet = RegionalParent.from_result(parent)
    centre = _land_centre(parent)

    def slopes(level: int, radius_km: float) -> tuple[float, float]:
        """Median measured slope and median slope that colour and hillshade see.

        Measured on the relief each level resolves; display detail has its own test.
        """
        window = region_window(
            planet, "p" * 64, tmp_path, centre, radius_km, level=level, levels=TINY_LEVELS,
            pixels=96, workers=1,
        ).window
        relief = np.nan_to_num(window.elevation_m)
        offset = (np.arange(window.pixels) + 0.5 - window.pixels / 2) * window.pixel_m
        # The ground both windows show: the inner 90 km of the 100 km window.
        shared = window.land & (np.hypot(*np.meshgrid(offset, offset)) <= 90e3)
        north, east = np.gradient(relief, window.pixel_m)
        measured = np.hypot(east, north)
        seen, _ = window_shading(window, relief)
        return float(np.median(measured[shared])), float(np.median(seen[shared]))

    coarse, fine = slopes(1, 300.0), slopes(2, 100.0)
    # The finer level resolves steeper slopes on the same ground...
    assert fine[0] > 1.3 * coarse[0]
    # ...but its rock, vegetation and hillshade see them as the coarser level does.
    assert 0.75 < fine[1] / coarse[1] < 1.33


def test_every_level_shades_the_flanks_level_one_resolves_in_full(
    parent: PlanetResult, tmp_path: Path
) -> None:
    from dataclasses import replace

    from map_maker.terrain.adapters.planet_natural import shading
    from map_maker.terrain.adapters.planet_region import (
        REGION_EXAGGERATION,
        slope_factor,
        window_shading,
    )
    from map_maker.terrain.application.planet_region import region_window

    window = region_window(
        RegionalParent.from_result(parent), "p" * 64, tmp_path, _land_centre(parent), 300.0,
        level=1, levels=TINY_LEVELS, pixels=96, workers=1,
    ).window
    pixels, pixel_m = 240, 100.0
    offset = (np.arange(pixels) + 0.5 - pixels / 2) * pixel_m
    east, north = np.meshgrid(offset, -offset)
    inside = np.hypot(east, north) <= 11e3
    core = np.hypot(east, north) <= 3e3
    # A mountain flank rising eastward, which every level resolves alike, with
    # 400 m ripples that only finer meshes resolve.
    flank = 0.3 * east
    ripples = 40.0 * np.sin(2 * np.pi * east / 400.0)

    uplift = np.full((pixels, pixels), 1e-3)

    def seen(z: np.ndarray, spacing_m: float) -> tuple[np.ndarray, np.ndarray]:
        shown = replace(
            window, pixels=pixels, radius_m=pixels * pixel_m / 2, detail_spacing_m=spacing_m,
            elevation_m=np.where(inside, z, np.nan), uplift_m_yr=uplift,
        )
        slope, light = window_shading(shown, np.where(inside, z, -200.0))
        return slope[core], light[core]

    def lit(east_slope: np.ndarray) -> np.ndarray:
        return shading(east_slope, np.zeros_like(east_slope), REGION_EXAGGERATION)[1]

    level_one = lit(np.full(1, 0.3))
    ripple_slope = np.gradient(ripples, pixel_m, axis=1)[core]
    for spacing_m in (1_000.0, 200.0):
        factor = slope_factor(spacing_m, uplift)[core]
        slope, light = seen(flank, spacing_m)
        # The hillshade lights the flank as level 1 does...
        assert np.allclose(light, level_one, rtol=0.02)
        # ...and of the ripples only their slopes are scaled to level 1.
        _, rippled = seen(flank + ripples, spacing_m)
        assert np.allclose(rippled, lit(0.3 + factor * ripple_slope), atol=0.03)
        # Colours see the whole slope scaled: their thresholds were set on level 1,
        # whose slopes the finer levels' scaled ones match in distribution.
        assert np.allclose(slope, factor * 0.3, rtol=0.02)


def test_finer_pixels_draw_the_same_display_valleys(parent: PlanetResult, tmp_path: Path) -> None:
    from map_maker.terrain.application.planet_region import region_window

    planet = RegionalParent.from_result(parent)

    def drawn(pixels: int) -> tuple[np.ndarray, np.ndarray]:
        """Display valley depth and the land within 270 km of the centre."""
        # The test's level 1 has a 30 km mesh, so its valley cells are 10 km: both
        # windows' pixels (6.25 and 3.125 km) are finer.
        window = region_window(
            planet, "p" * 64, tmp_path, _land_centre(parent), 300.0, level=1,
            levels=TINY_LEVELS, pixels=pixels, workers=1,
        ).window
        offset = (np.arange(pixels) + 0.5 - pixels / 2) * window.pixel_m
        return window.valleys_m, window.land & (np.hypot(*np.meshgrid(offset, offset)) <= 270e3)

    def halved(values: np.ndarray) -> np.ndarray:
        return values.reshape(96, 2, 96, 2).mean(axis=(1, 3))

    (coarse, land), (fine, fine_land) = drawn(96), drawn(192)
    shared = land & (halved(fine_land.astype(np.float64)) == 1)
    a, b = coarse[shared], halved(fine)[shared]
    # Carved on the level's cells, valleys keep their depth and course at finer
    # pixels. Carved on cells of the pixel size, twice as many pixels carved them
    # 31 % shallower, and the two depth patterns correlated by 0.79 (here 0.96).
    assert b.mean() == pytest.approx(a.mean(), rel=0.1)
    assert np.corrcoef(a, b)[0, 1] > 0.9


def test_coarser_pixels_draw_the_same_display_valleys(
    parent: PlanetResult, tmp_path: Path
) -> None:
    from map_maker.terrain.application.planet_region import region_window

    planet = RegionalParent.from_result(parent)

    def drawn(pixels: int) -> tuple[np.ndarray, np.ndarray]:
        """Display valley depth and the land within 540 km of the centre."""
        # The level's 10 km valley cells against pixels of 18.75 km (coarser, each
        # holding several cells) and 4.7 km.
        window = region_window(
            planet, "p" * 64, tmp_path, _land_centre(parent), 600.0, level=1,
            levels=TINY_LEVELS, pixels=pixels, workers=1,
        ).window
        offset = (np.arange(pixels) + 0.5 - pixels / 2) * window.pixel_m
        return window.valleys_m, window.land & (np.hypot(*np.meshgrid(offset, offset)) <= 540e3)

    def quartered(values: np.ndarray) -> np.ndarray:
        return values.reshape(64, 4, 64, 4).mean(axis=(1, 3))

    (coarse, land), (fine, fine_land) = drawn(64), drawn(256)
    shared = land & (quartered(fine_land.astype(np.float64)) == 1)
    a, b = coarse[shared], quartered(fine)[shared]
    # A coarse pixel holds the mean of the level's valleys within it, as the finer
    # pixels average to (here 9 % shallower: the rough relief they cut is sampled at
    # the pixels). Carved on cells of the coarse pixels, they were 18 % deeper.
    assert a.mean() == pytest.approx(b.mean(), rel=0.12)


def test_terrain_position_does_not_depend_on_the_window_reach() -> None:
    from dataclasses import replace
    from typing import cast

    from map_maker.terrain.adapters.planet_region import (
        window_points,
        window_position,
        window_surroundings,
    )
    from map_maker.terrain.pipeline.planet_patch import forward_aeqd

    planet_m, centre = 6.0e6, (10.0, 20.0)

    def ground(xyz: np.ndarray) -> np.ndarray:
        """Land rising 2 % east and 1 % north, with a 1 km hill 30 km east, 10 km north."""
        x, y = forward_aeqd(xyz, *centre, planet_m).T
        hill = np.exp(-(((x - 30e3) / 10e3) ** 2 + ((y - 10e3) / 10e3) ** 2))
        return 2000.0 + 0.02 * x + 0.01 * y + 1000.0 * hill

    class Planet:
        """The planet's surface is ``ground`` too: the stub samples nothing else."""

        surface_m = np.zeros(1)
        ice = None
        planet_mesh = None
        mesh = type("Mesh", (), {"radius_m": planet_m})()

        def sample(self, xyz: np.ndarray, values: np.ndarray) -> np.ndarray:
            return ground(xyz)

    def window(radius_m: float, pixels: int) -> RegionWindow:
        points, inside = window_points(*centre, radius_m, pixels, planet_m)
        zeros = np.zeros((pixels, pixels))
        height = np.where(inside, ground(points).reshape(inside.shape), np.nan)
        return RegionWindow(
            centre, radius_m, pixels, height, inside, inside.astype(np.float64), None, zeros,
            points, (), planet_m, 6.5, zeros,
            zeros > 0, zeros > 0, zeros, None, zeros > 0, zeros,
            window_surroundings(cast(RegionalParent, Planet()), centre, radius_m, points, inside),
            zeros,
        )

    def position(view: RegionWindow) -> np.ndarray:
        return window_position(view, np.nan_to_num(view.elevation_m))

    # The same ground at the same 500 m pixels: a 20 km window, and the middle of a
    # 100 km one whose means stay on its own ground.
    wide, narrow = window(100e3, 400), window(20e3, 80)
    middle = position(wide)[160:240, 160:240][narrow.land]
    assert np.abs(position(narrow)[narrow.land] - middle).max() < 0.01
    # Over the narrow disc alone, the means made its uphill (east) half a ridge, by
    # 0.53 on average, and its downhill half a valley.
    alone = position(replace(narrow, surroundings_m=np.zeros_like(narrow.surroundings_m)))
    assert np.abs(alone[narrow.land] - middle).max() > 0.3


def test_colour_lapse_corrects_display_relief_about_its_own_mean() -> None:
    from map_maker.terrain.adapters.planet_region import display_lift

    # A mountain front on a 5 km mesh at 500 m pixels, by the sea. Valley carving
    # lowers its display relief 700 m below the tiles; ridges and gullies 2 km
    # apart stand 200 m above and below that.
    pixels, pixel_m = 160, 500.0
    rows, columns = np.mgrid[0:pixels, 0:pixels] * pixel_m
    land = columns < 60e3
    tile = np.where(land, 500.0 + 0.05 * columns, -200.0)
    texture = 200.0 * np.sin(2 * np.pi * rows / 2e3)
    display = np.where(land, tile - 700.0 + texture, tile)
    lift = display_lift(display, tile, land, 5e3 / pixel_m)
    # Carving's lowering is no height, even beside the sea; the ridges are. (Rows
    # near the array's ends see the ridges mirrored; windows are wider than that.)
    inner = land & (rows > 20e3) & (rows < 60e3)
    assert np.allclose(lift[inner], texture[inner], atol=1.0)
    assert np.all(lift[~land] == 0.0)


def test_nested_maps_tint_the_same_ground_at_the_same_height(
    parent: PlanetResult, tmp_path: Path
) -> None:
    from map_maker.terrain.adapters.planet_region import display_height, display_relief
    from map_maker.terrain.application.planet_region import region_window

    planet = RegionalParent.from_result(parent)

    def above_tiles(level: int, radius_km: float) -> tuple[float, float]:
        """Mean tint height above the tiles over the shared land, as drawn and with
        display relief lowered 300 m."""
        window = region_window(
            planet, "p" * 64, tmp_path, _land_centre(parent), radius_km, level=level,
            levels=TINY_LEVELS, pixels=96, workers=1,
        ).window
        offset = (np.arange(window.pixels) + 0.5 - window.pixels / 2) * window.pixel_m
        shared = window.land & (np.hypot(*np.meshgrid(offset, offset)) <= 90e3)
        tiles = window.elevation_m[shared]
        z = display_relief(window)
        return float(np.mean(display_height(window, z)[shared] - tiles)), float(
            np.mean(display_height(window, z - 300.0)[shared] - tiles)
        )

    # Display relief stands at its own height about the tiles, which valley carving
    # lowers by each level's own depth, but every level tints and contours the
    # tiles' height.
    for drawn, lowered in (above_tiles(1, 300.0), above_tiles(2, 100.0)):
        assert abs(drawn) < 5.0 and abs(lowered) < 5.0


def _rainy_east(parent: PlanetResult) -> RegionalParent:
    """The test planet with a climate: as warm as the planet at every height, and rain
    rising from 300 to 1,800 mm a year eastward across its land centre."""
    from dataclasses import replace

    from map_maker.terrain.pipeline.planet_patch import forward_aeqd

    planet = RegionalParent.from_result(parent)
    cooling = planet.settings.climate.lapse_c_per_km * (planet.surface_m - planet.young_m()) / 1000
    east = forward_aeqd(planet.mesh.xyz, *_land_centre(parent), planet.mesh.radius_m)[:, 0]
    rain = 300.0 + 1500.0 * (0.5 + 0.5 * np.tanh(east / 150e3))
    return replace(
        planet, temperature_c=15.0 - cooling, warm_season_c=25.0 - cooling,
        precipitation_mm=rain, precip_warm_mm=rain,
    )


def _window_cover(window: RegionWindow) -> LandCover:
    from map_maker.terrain.adapters.planet_region import (
        display_relief,
        window_land_cover,
        window_shading,
    )

    z = display_relief(window)
    slope, _ = window_shading(window, z)
    found = window_land_cover(window, z, slope)
    assert found is not None
    return found[1]


def test_overlapping_windows_draw_the_same_land_cover(
    parent: PlanetResult, tmp_path: Path
) -> None:
    from map_maker.terrain.application.planet_region import region_window
    from map_maker.terrain.application.region_views import render_region_theme

    planet = _rainy_east(parent)
    radius_m = parent.mesh.radius_m
    lon, lat = _land_centre(parent)
    pixels, shift = 128, 26
    pixel_m = 600e3 / pixels
    # B lies 26 of A's pixels north, on A's central meridian, so B's map plane is A's
    # moved by whole pixels (to a few metres) and their pixels cover the same ground.
    north = inverse_aeqd(np.zeros(1), np.array([shift * pixel_m]), lon, lat, radius_m)[0]
    shifted = (
        float(np.degrees(np.arctan2(north[1], north[0]))), float(np.degrees(np.arcsin(north[2])))
    )

    def window(centre: tuple[float, float]) -> RegionWindow:
        return region_window(
            planet, "p" * 64, tmp_path, centre, 300.0, levels=TINY_LEVELS, pixels=pixels,
            workers=1,
        ).window

    def moved(values: np.ndarray) -> np.ndarray:
        """A's ``values`` at B's pixels."""
        return np.roll(values, shift, axis=0)

    a, b = window((lon, lat)), window(shifted)
    assert b.river_belts is not None and b.river_belts.max() > 0.5
    assert render_region_theme(b, "cover").size == (pixels, pixels)
    offset = (np.arange(pixels) + 0.5 - pixels / 2) * pixel_m
    dx, dy = np.meshgrid(offset, -offset)
    # Pixels well inside both discs, on land in both.
    shared = (np.hypot(dx, dy) < 0.8 * 300e3) & (np.hypot(dx, dy + shift * pixel_m) < 0.8 * 300e3)
    shared &= b.land & moved(a.land)
    points_a, points_b = (w.points.reshape(pixels, pixels, 3) for w in (a, b))
    apart = np.arccos(np.clip(np.sum(points_b * moved(points_a), axis=2), -1, 1)) * radius_m
    assert shared.sum() > 2000 and apart[shared].max() < 0.05 * pixel_m
    first, second = _window_cover(a), _window_cover(b)
    # Cover is a function of the position and of the relief, climate and rivers the
    # level draws there, which overlapping windows draw alike: the same ground has
    # the same cover (measured: 0.0004-0.0005 apart on average, at most 0.015 at the
    # 99th percentile; the rest is terrain position, whose means only approximate the
    # ground beyond each window, ADR-0120).
    for name in ("tree", "grass", "bare"):
        found = np.abs(moved(getattr(first, name)) - getattr(second, name))[shared]
        assert found.mean() < 0.005 and np.percentile(found, 99) < 0.03
    forest = second.tree > 0.5
    assert 0.2 < forest[shared].mean() < 0.8
    assert np.mean((moved(first.tree) > 0.5)[shared] == forest[shared]) > 0.995


def test_nested_windows_draw_the_same_land_cover(parent: PlanetResult, tmp_path: Path) -> None:
    from map_maker.terrain.application.planet_region import region_window

    fields = ("tree", "grass", "bare", "wetland")

    planet = _rainy_east(parent)
    centre = _land_centre(parent)

    def cover(level: int, radius_km: float) -> dict[str, float]:
        window = region_window(
            planet, "p" * 64, tmp_path, centre, radius_km, level=level, levels=TINY_LEVELS,
            pixels=96, workers=1,
        ).window
        offset = (np.arange(window.pixels) + 0.5 - window.pixels / 2) * window.pixel_m
        shared = window.land & (np.hypot(*np.meshgrid(offset, offset)) <= 90e3)
        found = _window_cover(window)
        return {name: float(np.mean(getattr(found, name)[shared])) for name in fields}

    # Each level draws cover on its own relief (ADR-0168), but nested maps keep their
    # tone (ADR-0120): on the shared ground, cover agrees within 0.002 here.
    coarse, fine = cover(1, 300.0), cover(2, 100.0)
    assert 0.2 < coarse["tree"] < 0.9
    for name in fields:
        assert abs(fine[name] - coarse[name]) < 0.02


def test_overlapping_windows_draw_the_same_rivers(
    belts_parent: PlanetResult, tmp_path: Path
) -> None:
    parent = belts_parent
    from scipy.ndimage import binary_dilation
    from scipy.spatial import KDTree

    from map_maker.terrain.adapters.planet_region import ROUTE_PAD, window_hydrology
    from map_maker.terrain.application.planet_region import ensure_level_tiles, region_window
    from map_maker.terrain.pipeline.planet_coast import coastline
    from map_maker.terrain.pipeline.planet_patch import forward_aeqd

    planet = RegionalParent.from_result(parent)
    radius_m = parent.mesh.radius_m
    lon, lat = _land_centre(parent)
    shifted = (lon + np.degrees(120e3 / (radius_m * np.cos(np.radians(lat)))), lat)
    pixel_m = 600e3 / 160

    def window(centre: tuple[float, float]) -> RegionWindow:
        return region_window(
            planet, "p" * 64, tmp_path, centre, 300.0, levels=TINY_LEVELS, pixels=160,
            workers=1, river_km2=500.0,
        ).window

    # The two windows route on the same cells of the sphere and trace the same lines.
    relief = ReliefWarp.for_window(TINY_LEVELS, 1, planet.settings.seed)
    reach_m = 300e3 * ROUTE_PAD

    def lines(centre: tuple[float, float]) -> tuple[np.ndarray, np.ndarray, int]:
        grid = TileGrid.for_planet(radius_m, TINY_LEVELS[0])
        grid, tiles = ensure_level_tiles(
            planet, "p" * 64, tmp_path, 1, grid.tiles_near(centre, reach_m + relief.reach_m),
            TINY_LEVELS, workers=1,
        )
        hydrology = window_hydrology(
            planet, grid, tiles, relief, coastline(planet.world), centre, 300e3, reach_m,
            pixel_m, 500.0, 30e3,
        )
        drawn = np.vstack([line.path for line in hydrology.network.lines])
        points = inverse_aeqd(
            drawn[:, 0] * pixel_m - 300e3, 300e3 - drawn[:, 1] * pixel_m, *centre, radius_m
        )
        return points, hydrology.cells.rank, hydrology.cells.size

    lines_a, ranks_a, _ = lines((lon, lat))
    lines_b, ranks_b, _ = lines(shifted)
    assert len(np.intersect1d(ranks_a, ranks_b)) > 0.3 * len(ranks_b)
    middle = np.array([_unit(lon, lat), _unit(*shifted)])
    both = np.all(np.arccos(np.clip(lines_b @ middle.T, -1, 1)) * radius_m < 0.98 * 300e3, axis=1)
    assert both.sum() > 1000
    # Each window bends its rivers in its own map plane, which differs from the
    # other's by a few parts in 10,000 over these distances: a few metres. Here the
    # windows rank the branches of a confluence 183 km from A's centre differently;
    # drawn in stretches between confluences, the lines agree there too (306 m
    # apart when the main stem was smoothed through it).
    assert KDTree(lines_a).query(lines_b[both])[0].max() * radius_m < 0.002 * pixel_m

    # So do the drawn maps, but for anti-aliasing on their own pixels: each of B's
    # river pixels lies within 1.5 pixels of A's ink. With rivers routed on each
    # window's own pixels, 1-2 % of them lay further off.
    a, b = window((lon, lat)), window(shifted)
    x, y = forward_aeqd(b.points, *a.centre, a.planet_m).T
    xb, yb = forward_aeqd(b.points, *b.centre, b.planet_m).T
    ra, rb = np.hypot(x, y) / a.radius_m, np.hypot(xb, yb) / b.radius_m
    check = (b.rivers > 0.5).ravel() & (ra < 0.98) & (rb < 0.98)
    assert check.sum() > 100
    ink = np.argwhere(binary_dilation(a.rivers > 0.05))
    centres = np.stack(((ink[:, 1] + 0.5) * a.pixel_m - a.radius_m,
                        a.radius_m - (ink[:, 0] + 0.5) * a.pixel_m), axis=1)
    gap = KDTree(centres).query(np.stack((x, y), axis=1)[check])[0]
    assert np.all(gap <= 1.5 * a.pixel_m)


def test_overlapping_windows_draw_the_same_small_lakes(
    parent: PlanetResult, tmp_path: Path
) -> None:
    from dataclasses import replace

    from map_maker.terrain.adapters.planet_region import window_hydrology, window_lake_sites
    from map_maker.terrain.application.planet_region import ensure_level_tiles
    from map_maker.terrain.pipeline.planet_coast import coastline

    # Small lakes everywhere on land: 50 of 0.1-1 km2 per 1,000 km2.
    planet = replace(
        RegionalParent.from_result(parent),
        small_lake_density=np.where(parent.land, 0.05, 0.0),
    )
    radius_m = parent.mesh.radius_m
    lon, lat = _land_centre(parent)
    shifted = (lon + np.degrees(15e3 / (radius_m * np.cos(np.radians(lat)))), lat)
    relief = ReliefWarp.for_window(TINY_LEVELS, 1, planet.settings.seed)
    reach_m, pixel_m, spacing_m = 30e3, 250.0, 1000.0

    def lakes(centre: tuple[float, float]) -> tuple[np.ndarray, np.ndarray, int]:
        grid = TileGrid.for_planet(radius_m, TINY_LEVELS[0])
        grid, tiles = ensure_level_tiles(
            planet, "p" * 64, tmp_path, 1, grid.tiles_near(centre, reach_m + relief.reach_m),
            TINY_LEVELS, workers=1,
        )
        sites = window_lake_sites(planet, centre, reach_m, spacing_m)
        hydrology = window_hydrology(
            planet, grid, tiles, relief, coastline(planet.world), centre, reach_m, reach_m,
            pixel_m, 500.0, spacing_m, sites,
        )
        assert len(sites.xyz) > 50
        middle = _unit(*centre)
        inner = hydrology.cells.xyz @ middle > np.cos(0.8 * reach_m / radius_m)
        return hydrology.cells.rank[inner], hydrology.drawn.lake[inner], len(sites.xyz)

    ranks_a, lake_a, _ = lakes((lon, lat))
    ranks_b, lake_b, _ = lakes(shifted)
    shared, ia, ib = np.intersect1d(ranks_a, ranks_b, return_indices=True)
    assert len(shared) > 1000
    # The lakes are dug at sites fixed to the world, so both windows hold them.
    assert lake_a[ia].sum() > 50
    assert np.mean(lake_a[ia] == lake_b[ib]) > 0.98


def test_dug_lake_basins_fill_to_their_spill_and_outlast_sediment() -> None:
    from map_maker.terrain.adapters.planet_region import (
        LAKE_EDGE_M,
        POND_DEPTH_M,
        lake_flow,
        window_ponds,
    )

    n, pixel_m = 120, 100.0
    rows, columns = np.mgrid[0:n, 0:n] + 0.5
    # A plain falling 1 m/km to the west edge, a river entering at the east edge,
    # and a basin 6 m deep on its course: shallower than a crater's pond.
    plain = 100.0 + 0.1 * columns
    basin = 6.0 * np.clip(1 - ((rows - 60) ** 2 + (columns - 60) ** 2) / 12.0**2, 0, None)
    z = plain - basin
    outlet = np.zeros((n, n), dtype=bool)
    outlet[:, 0] = True
    inflow = np.zeros((n, n))
    inflow[60, -1] = 1.6e10
    flow = _route(z, outlet, pixel_m, inflow)
    none = np.zeros(n * n, dtype=bool)
    flow, depth = lake_flow(flow, none, outlet.ravel(), np.zeros(n * n), plain.ravel())
    assert 0 < depth.max() < POND_DEPTH_M
    # Without knowing the basin was dug, it is a filled plain the river crosses.
    held, _, _ = window_ponds(flow, depth, ~outlet.ravel(), None)
    assert not held.any()
    # Dug for a lake, it holds water up to LAKE_EDGE_M below its spill, though the
    # river's 16,000 km2 would bring more sediment than it holds in 10 kyr.
    held, spills, edge = window_ponds(flow, depth, ~outlet.ravel(), None, (basin > 0).ravel())
    wet = held.reshape(n, n)
    assert wet[60, 60] and spills[held].all()
    assert np.all(edge[held] == LAKE_EDGE_M)
    assert wet.sum() > 0.6 * (basin > LAKE_EDGE_M).sum()


def test_main_stems_follow_the_larger_major_donor_and_ties_the_higher_rank() -> None:
    from map_maker.terrain.adapters.planet_natural import main_donors

    # 0 and 1 join at 2, 3 and 4 at 5; 6 is too small to draw; 2 and 5 drain to 7.
    receiver = np.array([2, 2, 7, 5, 5, 7, 7, -1])
    discharge = np.array([3.0, 5.0, 9.0, 4.0, 4.0, 8.0, 50.0, 70.0])
    major = np.array([True, True, True, True, True, True, False, False])
    rank = np.array([10, 11, 12, 21, 20, 22, 30, 31])
    main = main_donors(receiver, discharge, major, rank)
    # The larger discharge continues; 6 carries more than 2 but is not drawn.
    assert main[2] == 1 and main[7] == 2
    # Equal rivers continue by the world-fixed rank, not by their index.
    assert main[5] == 3
    assert main_donors(receiver, discharge, major)[5] == 4
    assert np.all(main[[0, 1, 3, 4, 6]] == -1)


def test_river_stretches_do_not_depend_on_which_branch_continues() -> None:
    from scipy.spatial import KDTree

    from map_maker.terrain.adapters.planet_natural import river_lines

    # Two winding branches of 12 nodes join at node 24; 16 nodes run on below it.
    t = np.arange(12, dtype=np.float64)
    left = np.stack((40 + 4 * t, 10 + 3 * t + 4 * np.sin(t)), axis=1)
    right = np.stack((140 - 4 * t, 10 + 3 * t + 4 * np.cos(t)), axis=1)
    s = np.arange(1, 17, dtype=np.float64)
    below = np.stack((90 + 6 * np.sin(s / 2), 46 + 4 * s), axis=1)
    xy = np.vstack((left, right, [[90.0, 46.0]], below))
    receiver = np.r_[np.arange(1, 12), 24, np.arange(13, 24), 24, np.arange(25, 41), -1]
    major, stop = np.ones(41, dtype=bool), np.zeros(41, dtype=bool)
    meander = np.full(41, 12.0)

    def drawn(left_q: float, right_q: float, stretches: bool) -> np.ndarray:
        discharge = np.r_[np.full(12, left_q), np.full(12, right_q), np.full(17, 10.0)]
        lines, _ = river_lines(
            xy[:, 0], xy[:, 1], receiver, discharge, major, stop,
            meander_px=meander, meander_scale_px=meander, stretches=stretches,
        )
        return np.vstack([line.path for line in lines])

    # Two maps that rank the branches differently draw the same lines in stretches,
    # where one smoothed through the confluence along whichever branch continued.
    for stretches, apart in ((True, False), (False, True)):
        a, b = drawn(6.0, 4.0, stretches), drawn(4.0, 6.0, stretches)
        gap = max(KDTree(a).query(b)[0].max(), KDTree(b).query(a)[0].max())
        assert (gap > 0.1) == apart


def _unit(lon: float, lat: float) -> np.ndarray:
    lo, la = np.radians(lon), np.radians(lat)
    return np.array([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])


def test_routing_cells_belong_to_the_sphere_not_the_window() -> None:
    from map_maker.terrain.pipeline.planet_grid import CELLS_PER_OCTAVE, WorldGrid, cell_size

    planet_m = 6.0e6
    # Cell sizes step by 2^(1/4): a window's pixels are within 9 % of its cells.
    for pixel_m in (13.3, 66.7, 512.0, 700.0, 2667.0):
        assert abs(np.log2(cell_size(pixel_m) / pixel_m)) <= 0.5 / CELLS_PER_OCTAVE + 1e-12
    grid = WorldGrid.for_pixels(5000.0, planet_m, seed=3)
    assert WorldGrid.for_pixels(5300.0, planet_m, seed=3) == grid
    # Two discs about different centres, one across a cube corner, hold the same
    # nodes where they overlap, joined to the same neighbours away from their rims.
    corner = np.ones(3) / np.sqrt(3)
    other = _unit(np.degrees(np.arctan2(corner[1], corner[0])) + 4.0, 33.0)
    a, b = grid.disc(corner, 900e3), grid.disc(other, 700e3)
    shared, ia, ib = np.intersect1d(a.rank, b.rank, return_indices=True)
    assert len(shared) > 0.3 * b.size
    np.testing.assert_array_equal(a.xyz[ia], b.xyz[ib])
    np.testing.assert_array_equal(a.area_m2[ia], b.area_m2[ib])
    away = (np.arccos(np.clip(a.xyz[ia] @ corner, -1, 1)) * planet_m < 900e3 - 4 * grid.cell_m) & (
        np.arccos(np.clip(b.xyz[ib] @ other, -1, 1)) * planet_m < 700e3 - 4 * grid.cell_m
    )
    assert away.sum() > 1000

    def neighbours(cells: GridCells, k: int) -> list[int]:
        return sorted(cells.rank[cells.nbr[cells.ptr[k] : cells.ptr[k + 1]]].tolist())

    pairs = zip(ia[away], ib[away], strict=True)
    assert all(neighbours(a, i) == neighbours(b, j) for i, j in pairs)
    # Every node lies in its own cell, cells tile the sphere, and nodes stay apart.
    np.testing.assert_array_equal(grid.locate(a.xyz), a.rank)
    whole = WorldGrid(64, planet_m, 3)
    i, j = np.mgrid[0:64, 0:64]
    assert 6 * whole.cell_area_m2(i.ravel(), j.ravel()).sum() == pytest.approx(
        4 * np.pi * planet_m**2, rel=1e-12
    )
    owner = np.repeat(np.arange(a.size), np.diff(a.ptr))
    nearest = np.full(a.size, np.inf)
    np.minimum.at(nearest, owner, a.step_m)
    assert nearest.min() > 0.15 * grid.cell_m
    assert np.median(np.diff(a.ptr)) == 6


def test_windows_draw_lakes_from_the_cells_with_their_own_shores() -> None:
    from map_maker.terrain.adapters.planet_region import LAKE_SHORE_M, WaterCells, window_points
    from map_maker.terrain.pipeline.planet_grid import WorldGrid
    from map_maker.terrain.pipeline.planet_patch import forward_aeqd

    planet_m, centre = 6.0e6, (30.0, -10.0)
    cells = WorldGrid.for_pixels(500.0, planet_m, seed=2).disc(_unit(*centre), 40e3)

    def bowl(xyz: np.ndarray) -> np.ndarray:
        x, y = forward_aeqd(xyz, *centre, planet_m).T
        return 100.0 + 0.004 * np.hypot(x - 3e3, y) + 1.0 * np.sin(x / 700.0)

    top = 140.0 + LAKE_SHORE_M
    z = bowl(cells.xyz)
    lake = z <= top
    water = WaterCells(
        cells, lake, lake & (z < 120.0), np.zeros(cells.size, dtype=bool),
        np.where(lake, top, -np.inf),
    )
    points, inside = window_points(*centre, 30e3, 120, planet_m)
    ground = bowl(points).reshape(120, 120)
    lakes, salt, playa = water.at(points, ground, inside)
    # The lake stands where the cells hold it, up to its level on each pixel's
    # own ground: away from the shore's own cells, the shore is the pixels'
    # level contour.
    clear = inside & (np.abs(ground - top) > 3.0)
    np.testing.assert_array_equal(lakes[clear], (ground <= top)[clear])
    assert not np.any(lakes & (ground > top))
    assert lakes.sum() > 1000 and not playa.any()
    assert salt.any() and not np.any(salt & ~lakes)


def test_routing_cells_have_no_preferred_directions() -> None:
    from map_maker.terrain.pipeline.planet_detail import graph_flow
    from map_maker.terrain.pipeline.planet_grid import WorldGrid
    from map_maker.terrain.pipeline.planet_patch import forward_aeqd

    # Steepest descent on a pixel grid steps in eight directions, so a river on a
    # plane tilted 30 degrees off a grid axis runs 15 degrees off its slope. On the
    # sphere's jittered, triangulated cells it follows the slope in any direction.
    planet_m = 6.0e6
    cells = WorldGrid.for_pixels(1000.0, planet_m, seed=5).disc(_unit(10.0, 20.0), 200e3)
    x, y = forward_aeqd(cells.xyz, 10.0, 20.0, planet_m).T
    rim = np.hypot(x, y) > 195e3
    rng = np.random.default_rng(1)
    starts = rng.choice(np.flatnonzero(~rim & (np.hypot(x, y) < 60e3)), 200)
    for azimuth in np.radians([0.0, 10.0, 22.5, 30.0, 45.0, 60.0, 80.0]):
        z = -0.01 * (x * np.cos(azimuth) + y * np.sin(azimuth)) + 0.3 * rng.normal(size=cells.size)
        receiver, _, _ = graph_flow(
            cells.ptr, cells.nbr, cells.step_m, cells.rank, cells.area_m2, z, rim,
            np.zeros(cells.size),
        )
        errors = []
        for start in starts:
            node = start
            for _ in range(120):
                if receiver[node] < 0:
                    break
                node = receiver[node]
            heading = np.arctan2(y[node] - y[start], x[node] - x[start])
            errors.append(abs(np.angle(np.exp(1j * (heading - azimuth)))))
        assert np.degrees(np.median(errors)) < 3.0


def test_overlapping_tiles_hold_the_same_world_fixed_nodes() -> None:
    from map_maker.terrain.pipeline.planet_evolution import route
    from map_maker.terrain.pipeline.planet_patch import Region

    # Tiles of a level take the world's fixed nodes of its spacing, so where two
    # tiles overlap they erode the same nodes, joined alike away from their rings.
    planet_m = 6.0e6
    a = world_patch(56.9, 30.7, 630, 5, planet_m, 7)
    b = world_patch(60.0, 31.5, 630, 5, planet_m, 7)
    assert a.cell is not None and b.cell is not None
    inner_a, inner_b = np.flatnonzero(a.cell >= 0), np.flatnonzero(b.cell >= 0)
    shared, ia, ib = np.intersect1d(a.cell[inner_a], b.cell[inner_b], return_indices=True)
    ia, ib = inner_a[ia], inner_b[ib]
    assert len(shared) > 0.6 * len(inner_b)
    np.testing.assert_array_equal(a.mesh.xyz[ia], b.mesh.xyz[ib])
    assert a.boundary.sum() == np.ceil(2 * np.pi * 630 / 5) and not a.boundary[ia].any()

    def triangles(region: Region, keep: np.ndarray) -> set[tuple[int, ...]]:
        assert region.cell is not None
        cells = region.cell[region.mesh.triangles]
        inside = np.isin(cells, keep).all(axis=1)
        return {tuple(sorted(t)) for t in cells[inside].tolist()}

    away = (np.hypot(*a.plane_m[ia].T) < 600e3) & (np.hypot(*b.plane_m[ib].T) < 600e3)
    found = triangles(a, a.cell[ia[away]])
    assert len(found) > 50_000 and found == triangles(b, a.cell[ia[away]])
    # As many nodes as a lattice of that spacing, wherever the patch lies on the cube.
    lattice = regional_mesh(56.9, 30.7, 630, 5, planet_m, 7).mesh.size
    for lon, lat in ((0.0, 0.0), (45.0, 35.26), (56.9, 30.7)):
        assert 0.8 < world_patch(lon, lat, 630, 5, planet_m, 7).mesh.size / lattice < 1.25
    # Nodes lie anywhere in their cells: steepest descent on a tilted plane keeps
    # within 2.5 degrees of the slope on average (5 within 0.4 of a cell).
    patch = world_patch(56.9, 30.7, 300, 5, planet_m, 7)
    p = patch.plane_m
    inner = np.hypot(*p.T) < 250e3
    rng = np.random.default_rng(1)
    for azimuth in np.radians(np.arange(0.0, 90.0, 10.0)):
        z = -1e-3 * (p @ [np.cos(azimuth), np.sin(azimuth)]) + 0.1 * rng.random(len(p))
        receiver = route(patch.mesh, z, patch.boundary).receiver
        step = p[receiver[inner]] - p[inner]
        heading = np.angle(np.mean(np.exp(1j * np.arctan2(step[:, 1], step[:, 0]))))
        assert abs(np.degrees(np.angle(np.exp(1j * (heading - azimuth))))) < 2.5


def test_meanders_belong_to_the_river_not_to_where_it_is_drawn_from() -> None:
    from scipy.spatial import KDTree

    from map_maker.terrain.adapters.planet_natural import meander

    # A gently wandering river 2,000 pixels long with a 40-pixel meander wavelength.
    t = np.arange(2001.0)
    path = np.stack((t, 300.0 + 40.0 * np.sin(t / 150.0)), axis=1)
    wavelength = np.full(len(t), 40.0)
    marks = np.random.default_rng(11).random(len(t))
    whole = meander(path, wavelength, marks)
    # The same river drawn from its 600th node on, as a window whose routing
    # starts there would draw it, winds through the same bends a few
    # wavelengths past where it starts (the curves are only sampled at
    # different points).
    part = meander(path[600:], wavelength[600:], marks[600:])
    along = np.concatenate(([0.0], np.cumsum(np.hypot(*np.diff(part, axis=0).T))))
    beyond = (along > 8 * 40.0) & (along < along[-1] - 2 * 40.0)
    assert KDTree(whole).query(part[beyond])[0].max() < 0.25
    # And they are real meanders.
    length = np.hypot(*np.diff(whole, axis=0).T).sum()
    assert length / np.hypot(*np.diff(path, axis=0).T).sum() > 1.15


def test_meanders_stay_put_when_a_map_routes_a_river_a_little_more_water() -> None:
    from scipy.spatial import KDTree

    from map_maker.terrain.adapters.planet_natural import meander

    t = np.arange(3001.0)
    for seed in range(4):
        path = np.stack((t, 300.0 + 40.0 * np.sin(t / 150.0 + seed)), axis=1)
        marks = np.random.default_rng(seed).random(len(t))
        drawn = meander(path, np.full(len(t), 10.0), marks)
        # Overlapping maps cut a river's catchment in different places and route
        # it a few per cent more or less water: here 10 %, a 5 % longer wavelength.
        # Landmarks two wavelengths apart left 84-93 % of the river within a pixel.
        more = meander(path, np.full(len(t), 10.5), marks)
        assert np.mean(KDTree(drawn).query(more)[0] < 1.0) > 0.95


def test_meander_bends_vary_in_length_as_earths_do() -> None:
    from map_maker.terrain.adapters.planet_natural import meander_bends

    t = np.arange(3001.0)
    spread, per_wave = [], []
    for seed in range(4):
        path = np.stack((t, 300.0 + 40.0 * np.sin(t / 150.0 + seed)), axis=1)
        marks = np.random.default_rng(seed).random(len(t))
        _, bends = meander_bends(path, np.full(len(t), 10.0), marks)
        assert bends is not None
        along = np.concatenate(([0.0], np.cumsum(np.hypot(*np.diff(bends.valley, axis=0).T))))
        psi = bends.psi
        apex = np.arange(np.ceil(psi[0] / np.pi), np.floor(psi[-1] / np.pi) + 1) * np.pi
        half = np.diff(np.interp(apex, psi, along)) / 5.0
        spread.append(half.std() / half.mean())
        per_wave.append((psi[-1] - psi[0]) / (2 * np.pi) / (along[-1] / 10.0))
    # Half-bends on eight of Earth's meandering rivers vary in length by 0.34-0.61
    # of their mean (ESA WorldCover); bends between landmarks two wavelengths
    # apart, by 0.07. They still average one per wavelength.
    assert min(spread) > 0.2 and max(spread) < 0.45
    assert 0.97 < np.mean(per_wave) < 1.03


def test_inherited_rivers_cross_small_windows(parent: PlanetResult, tmp_path: Path) -> None:
    from map_maker.terrain.application.planet_region import region_window
    from map_maker.terrain.pipeline.planet_patch import forward_aeqd

    # A window centred on a big planet river step, far smaller than the step.
    node = _river_step(parent)
    xyz = parent.mesh.xyz
    centre = _lonlat(xyz[node] + xyz[parent.flow.receiver[node]])
    radius_km = 60.0
    inherited_km2 = parent.flow.area_m2[node] / 1e6
    # The river can only come from the parent: the routed window holds far less.
    assert inherited_km2 > 10 * np.pi * (1.25 * radius_km) ** 2
    window = region_window(
        RegionalParent.from_result(parent), "p" * 64, tmp_path, centre, radius_km,
        levels=TINY_LEVELS, pixels=128, workers=1, river_km2=0.7 * inherited_km2,
    ).window
    # Most of the parent's river crosses the map. Windows drained their rim
    # straight out, inherited rivers included, so none was drawn.
    drawn = window.rivers.ravel() > 0.05
    assert drawn.sum() > 50
    x, y = forward_aeqd(window.points[drawn], *window.centre, window.planet_m).T
    assert np.ptp(x) ** 2 + np.ptp(y) ** 2 > (1.2 * window.radius_m) ** 2


def _shore(lakes: np.ndarray, dry: np.ndarray) -> np.ndarray:
    """Lake pixels next to dry land (not the edge of the map)."""
    from scipy.ndimage import binary_dilation

    return lakes & np.asarray(binary_dilation(dry), dtype=bool)


def _longest_straight_run(shore: np.ndarray, band: float = 1.5, gap: float = 2.0) -> float:
    """Length (pixels) of the longest run of ``shore`` pixels along one straight line.

    Pixels are binned into bands ``band`` pixels wide across each direction; a
    run continues along a band while consecutive pixels are at most ``gap`` apart.
    """
    rows, columns = np.nonzero(shore)
    best = 0.0
    for angle in np.radians(np.arange(0.0, 180.0, 1.0)):
        across = columns * np.cos(angle) + rows * np.sin(angle)
        along = rows * np.cos(angle) - columns * np.sin(angle)
        for offset in (0.0, band / 2):
            bands = np.floor((across + offset) / band).astype(np.int64)
            order = np.lexsort((along, bands))
            b, a = bands[order], along[order]
            breaks = np.flatnonzero((np.diff(b) != 0) | (np.diff(a) > gap)) + 1
            starts, ends = np.r_[0, breaks], np.r_[breaks, len(a)] - 1
            best = max(best, float(np.max(a[ends] - a[starts])))
    return best


def _lakes(
    z: np.ndarray,
    land: np.ndarray,
    filled: np.ndarray,
    core: np.ndarray,
    level: float,
    outline: np.ndarray | None = None,
) -> np.ndarray:
    """``lake_water`` on a raster of 500 m pixels, shaped like ``z``; the parent's lake
    outline is ``core`` unless given."""
    from map_maker.terrain.adapters.planet_region import lake_water

    cells = GridCells.raster(z.shape, 500.0)
    outline = core if outline is None else outline
    return lake_water(
        cells, z.ravel(), land.ravel(), filled.ravel(), core.ravel(), outline.ravel(),
        np.full(z.size, level),
    ).reshape(z.shape) >= 0


def test_lake_shores_follow_the_fine_relief_not_the_parent_mesh() -> None:
    from scipy.ndimage import binary_dilation, gaussian_filter

    from map_maker.terrain.adapters.planet_region import LAKE_SHORE_M

    n, edge, level = 200, 50.0, 500.0
    rows, columns = np.mgrid[0:n, 0:n] + 0.5 - n / 2
    # One parent lake node on a regular triangular parent mesh of ``edge`` pixels:
    # its triangle-linear cover is a hexagonal pyramid with straight contours.
    v = rows / (edge * np.sqrt(3) / 2)
    u = columns / edge - v / 2
    cover = np.clip(1 - np.maximum.reduce([np.abs(u), np.abs(v), np.abs(u + v)]), 0, 1)
    # A basin whose level contour, roughened by sub-parent relief, lies just
    # beyond the parent lake's 0.15 cover contour (0.74-0.85 edges out).
    rough = gaussian_filter(np.random.default_rng(3).normal(size=(n, n)), 4.0)
    z = level + 4.0 * (np.hypot(rows, columns) - 0.92 * edge) + 25.0 * rough / rough.std()
    outlet = np.zeros((n, n), dtype=bool)
    outlet[[0, -1], :] = outlet[:, [0, -1]] = True
    _, _, filled = _grid_flow(z, outlet, 500.0, np.zeros((n, n)))
    lakes = _lakes(z, ~outlet, filled, cover > 0.5, level, cover > 0)
    # Gating the lake by the parent's cover cut it along straight triangle edges
    # (0.85 edges long); the relief's own contour bends within a few pixels.
    gated = (cover > 0.15) & (z <= level + LAKE_SHORE_M)
    assert _longest_straight_run(_shore(gated, ~gated)) > 0.75 * edge
    assert _longest_straight_run(_shore(lakes, ~lakes)) < 0.55 * edge
    # The shore is the relief's own level contour: water stops where ground rises.
    assert lakes.sum() > gated.sum()
    assert np.all(z[lakes] <= level + LAKE_SHORE_M)
    beyond = np.asarray(binary_dilation(lakes), dtype=bool) & ~lakes
    assert np.all(z[beyond] > level + LAKE_SHORE_M)


def test_open_lake_water_stops_at_its_outlet() -> None:
    n, level = 120, 300.0
    rows, columns = np.mgrid[0:n, 0:n] + 0.5 - n / 2
    r = np.hypot(rows, columns)
    # A lake flat at its level in rising ground, a hollow beside it below the
    # level, and an outlet valley falling from the lake to the map's edge.
    z = level + 3.0 * np.maximum(r - 25.0, 0.0)
    hollow = np.hypot(rows + 26.0, columns) < 6.0
    z[hollow] = level - 15.0
    valley = (np.abs(rows) < 2) & (columns > 25)
    z[valley] = level - 2.0 * (columns[valley] - 25)
    outlet = np.zeros((n, n), dtype=bool)
    outlet[:, -1] = True
    _, _, filled = _grid_flow(z, outlet, 500.0, np.zeros((n, n)))
    lakes = _lakes(z, ~outlet, filled, r < 10.0, level)
    assert np.all(lakes[r < 25.0])
    assert np.all(lakes[hollow])  # low ground beside the lake fills to its level
    assert not np.any(lakes[valley & (columns > 28)])  # water does not run downstream


@pytest.mark.parametrize("worn", [False, True])
def test_low_ground_by_a_salt_lake_holds_no_water_of_a_higher_lake(worn: bool) -> None:
    from map_maker.terrain.adapters.planet_region import (
        LAKE_SHORE_M,
        lake_brims,
        lake_flow,
        lake_water,
    )

    n, high, low = 120, 58.0, 1.0
    rows, columns = np.mgrid[0:n, 0:n] + 0.5 - n / 2
    # An open lake at 58 m in the west, a divide at 66 m, and east of it a wide basin
    # near sea level round a salt lake at 1 m. Its western half lies nearer to the high lake.
    z = np.where(columns < -20, 61.0, np.where(columns < -15, 66.0, 1.0 + 0.1 * np.abs(rows)))
    west, salt = np.hypot(rows, columns + 40) < 10, np.hypot(rows, columns - 40) < 8
    z[west], z[salt] = high, low
    z[(np.abs(rows) < 2) & (columns < -49)] = high - 1.0  # the open lake's way out
    outlet = np.zeros((n, n), dtype=bool)
    outlet[[0, -1], :] = outlet[:, [0, -1]] = True
    z[outlet & (columns > -20)] = 70.0
    if worn:  # a gap through the divide, below the high lake's level
        z[(np.abs(rows) < 2) & (columns > -31) & (columns < -15)] = 50.0
    level = np.where(columns < 0, high, low).ravel()
    closed = (columns >= 0).ravel()
    cells = GridCells.raster(z.shape, 500.0)
    flow = _route(z, outlet, 500.0, np.zeros((n, n)))
    core = (west | salt).ravel()
    brims = lake_brims(flow, core, level)
    source = lake_water(cells, z.ravel(), ~outlet.ravel(), brims, core, core, level)
    lakes = source >= 0
    assert np.all(lakes[core])
    held = np.where(lakes, level[source], level)
    # Taking the nearer lake's level put water 57 m deep between divide and salt lake.
    basin = (columns > -15).ravel()
    assert np.all(held[lakes & basin] == low)
    assert np.all(z.ravel()[lakes] <= held[lakes] + LAKE_SHORE_M)
    if worn:
        return
    routed, _ = lake_flow(flow, lakes, lakes & closed[source], held)
    # The high lake's water leaves by its own outlet, not over the divide.
    divide = ((columns > -20) & (columns < -15)).ravel()
    assert np.all(routed.z[divide] >= 66.0)


def test_a_lower_lake_leaves_a_higher_lake_its_bed() -> None:
    from map_maker.terrain.adapters.planet_region import lake_brims, lake_water

    n = 80
    rows, columns = np.mgrid[0:n, 0:n] + 0.5 - n / 2
    # Two lakes at 100 and 110 m, joined by ground at 98 m; only their middles are sure.
    east, west = np.hypot(rows, columns - 18) < 15, np.hypot(rows, columns + 18) < 15
    z = np.where(east | west | ((np.abs(rows) < 2) & (np.abs(columns) < 6)), 98.0, 130.0)
    outlet = np.zeros((n, n), dtype=bool)
    outlet[[0, -1], :] = outlet[:, [0, -1]] = True
    level = np.where(columns < 0, 100.0, 110.0).ravel()
    core = ((np.hypot(rows, columns - 18) < 3) | (np.hypot(rows, columns + 18) < 3)).ravel()
    flow = _route(z, outlet, 500.0, np.zeros((n, n)))
    source = lake_water(
        flow.cells, flow.z, ~outlet.ravel(), lake_brims(flow, core, level), core,
        (east | west).ravel(), level,
    )
    assert np.all(source[(east | west).ravel()] >= 0)
    assert np.all(level[source[east.ravel()]] == 110.0)
    assert np.all(level[source[west.ravel()]] == 100.0)


def test_an_open_lake_above_a_salt_lake_runs_into_it_not_over_the_rim() -> None:
    from map_maker.terrain.adapters.planet_region import lake_brims, lake_flow, lake_water

    n, high, low = 120, 58.0, 1.0
    rows, columns = np.mgrid[0:n, 0:n] + 0.5 - n / 2
    # A closed basin with a pass at 66 m in the east; on a shelf in it an open lake whose
    # valley falls to a salt lake. Beyond the pass a great river runs south to the sea.
    z = np.full((n, n), 90.0)
    basin = (np.abs(rows) < 40) & (columns > -55) & (columns < 20)
    z[basin] = 5.0 + 0.05 * np.abs(rows[basin])
    z[basin & (columns < -20)] = 63.0
    west, salt = np.hypot(rows, columns + 38) < 10, np.hypot(rows, columns) < 8
    z[west], z[salt] = high, low
    valley = (np.abs(rows) < 2) & (columns > -29) & (columns <= -20)
    z[valley] = (high - 5.0 * (columns + 29))[valley]
    rim = (np.abs(rows) < 2) & (columns >= 20) & (columns < 30)
    z[rim] = 66.0
    river = (columns >= 30) & (columns < 33)
    z[river] = (65.0 - 0.03 * (rows + n / 2))[river]
    sea = rows > n / 2 - 1
    level = np.where(columns < -18, high, low).ravel()
    closed, core = (columns >= -18).ravel(), (west | salt).ravel()
    flow = _route(z, sea, 500.0, np.zeros((n, n)))
    source = lake_water(
        flow.cells, flow.z, ~sea.ravel(), lake_brims(flow, core, level), core, core, level
    )
    lakes = source >= 0
    held = np.where(lakes, level[source], level)
    assert np.all(held[lakes & (basin & (columns > -20)).ravel()] == low)
    routed, _ = lake_flow(flow, lakes, lakes & closed[source], held)
    assert np.all(routed.z[rim.ravel()] == 66.0)
    node = int(np.flatnonzero(river.ravel())[0])
    while routed.receiver[node] >= 0:
        node = int(routed.receiver[node])
    assert sea.ravel()[node]


def test_a_parent_lake_stands_alike_in_windows_whose_reach_cuts_its_bed() -> None:
    n, level = 160, 1000.0
    rows, columns = np.mgrid[0:n, 0:n] + 0.5 - n / 2
    r = np.hypot(rows, columns)
    # A parent lake whose bed the tiles hold 40 m below its level; its shore, where
    # the ground rises through the level, lies within the parent's outline.
    z = level - 40.0 + 3.0 * np.maximum(r - 30.0, 0.0)
    core, outline = r < 20.0, r < 45.0
    cells = GridCells.raster(z.shape, 500.0)

    def window(east: float, reach: float) -> tuple[np.ndarray, np.ndarray]:
        # As ``window_flow`` routes: beyond the reach the ground is a wall at the
        # highest neighbouring height inside, and water leaves there.
        inside = np.hypot(rows, columns - east) < reach
        ground = np.where(inside, z, -np.inf).ravel()
        wall = cells.neighbour_max(ground)
        routed = np.where(inside.ravel(), ground, np.where(np.isfinite(wall), wall, 0.0))
        filled = _route(routed.reshape(z.shape), ~inside, 500.0, np.zeros(z.shape)).filled
        return _lakes(z, inside, filled.reshape(z.shape), core, level, outline), inside

    # One window holds the whole basin; the other's reach crosses the lake's bed.
    whole, whole_in = window(0.0, 70.0)
    cut, cut_in = window(40.0, 30.0)
    shared = whole_in & cut_in
    assert np.all(whole[r < 40.0])
    assert np.array_equal(whole[shared], cut[shared])
    assert np.all(cut[shared & (r < 40.0)])


def test_open_lakes_drain_their_window_basin_without_a_pond_ring() -> None:
    from scipy.ndimage import binary_dilation, label

    from map_maker.terrain.adapters.planet_region import (
        POND_DEPTH_M,
        lake_flow,
        window_rivers,
    )

    n, level, pixel_m = 120, 300.0, 500.0
    rows, columns = np.mgrid[0:n, 0:n] + 0.5 - n / 2
    r = np.hypot(rows, columns)
    # An open lake flat at its level in a bowl whose rim rises 60 m above it.
    # A valley rises from the shore to a pass 40 m above the lake, then falls
    # to the map's edge: the window basin spills well above the lake's level.
    z = level + 3.0 * np.clip(r - 25.0, 0.0, 20.0) - 3.0 * np.maximum(r - 45.0, 0.0)
    valley = (np.abs(rows) < 2) & (columns > 25)
    rise = level + 2.0 + 1.9 * (columns - 25.0)
    floor = np.where(columns < 45.0, rise, level + 40.0 - 2.0 * (columns - 45.0))
    z[valley] = np.minimum(z, floor)[valley]
    outlet = np.zeros((n, n), dtype=bool)
    outlet[[0, -1], :] = outlet[:, [0, -1]] = True
    # A river enters the bowl over its north rim, far from the pass.
    inflow = np.zeros((n, n))
    inflow[16, n // 2] = 2e9
    flow = _route(z, outlet, pixel_m, inflow)
    filled = flow.filled.reshape(n, n)
    lakes = _lakes(z, ~outlet, filled, r < 10.0, level)
    assert np.all(lakes[r < 25.0]) and not np.any(lakes[(r > 27.0) & ~valley])
    shore = (r > 27.0) & (r < 33.0) & ~valley
    assert np.all(filled[shore] - z[shore] > POND_DEPTH_M)  # far below the basin's spill
    routed, depth = lake_flow(
        flow, lakes.ravel(), np.zeros(n * n, dtype=bool), np.full(n * n, level)
    )
    depth = depth.reshape(n, n)
    # The lake drains its basin: the ground between its shore and the spill
    # holds no pond (a pale playa ring in dry climates).
    ponds = ~outlet & ~lakes & (depth > POND_DEPTH_M)
    assert not ponds.any()
    # The river from the north runs down into the lake, not around it to the pass.
    node = 16 * n + n // 2
    while node >= 0 and not lakes.flat[node]:
        node = int(routed.receiver[node])
    assert node >= 0
    # Rivers route through the open lake: everything leaves down the valley,
    # in one river from the shore along the valley floor, not across the bowl.
    exit_area = routed.area_m2.reshape(n, n)[n // 2 - 2 : n // 2 + 2, -2].max()
    assert exit_area > 2e9 + 0.9 * np.pi * 45.0**2 * pixel_m**2
    coverage = window_rivers(routed, (lakes | ponds).ravel(), 500.0, (n, n))
    drawn = (coverage > 0.3) & (r > 27.0) & (r < 44.0)
    north = (np.abs(columns) < 5) & (rows < 0)
    assert drawn[valley].any() and not np.any(drawn & ~north & (np.abs(rows) > 5))
    parts = np.zeros((n, n), dtype=np.int32)
    label(coverage > 0.3, structure=np.ones((3, 3)), output=parts)
    leaving = np.setdiff1d(parts[n // 2 - 2 : n // 2 + 2, -3], [0])
    near_shore = np.asarray(binary_dilation(lakes, iterations=2), dtype=bool)
    assert np.any(np.isin(parts, leaving) & near_shore)


def test_a_river_fills_the_hollow_it_enters_instead_of_leaving_past_its_entry() -> None:
    from scipy.ndimage import maximum_filter

    from map_maker.terrain.adapters.planet_region import ENTRY_WALL_M, entry_walls

    n, pixel_m = 120, 100.0
    cells = GridCells.raster((n, n), pixel_m)
    rows, columns = np.mgrid[0:n, 0:n] + 0.5
    inside = np.hypot(rows - n / 2, columns - n / 2) <= n / 2 - 1
    # A valley falling west across the window. Blending left its reach by the
    # east rim 4 m low behind a sill, so that reach drains back out past where
    # the river enters, 2 m below the sill.
    ground = 110.0 + 0.05 * columns + 0.1 * np.abs(rows - 60.5)
    valley = np.abs(rows - 60.5) < 2
    ground[valley] = 100.0 + 0.05 * columns[valley] - 4.0 * (columns[valley] > 73)
    ground[valley & (columns > 70) & (columns < 73)] = 104.0
    ground = np.where(inside, ground, -np.inf)
    wall = maximum_filter(ground, size=3)
    z = np.where(inside, ground, np.where(np.isfinite(wall), wall, 0.0))

    def exit_column(relief: np.ndarray) -> int:
        inflow = np.zeros((n, n))
        inflow[60, 118] = 1.6e11
        flow = _route(relief, ~inside, pixel_m, inflow)
        node = 60 * n + 118
        while flow.receiver[node] >= 0:
            node = int(flow.receiver[node])
        return node % n

    assert exit_column(z) > n / 2
    # The parent's river crosses the rim at (60.5, 119.5) and leaves at
    # (60.5, 0.5). Within a parent spacing of its entry no water leaves, so it
    # fills the reach and spills over the sill.
    entry, leaving = cells.xyz[[60 * n + 119]], cells.xyz[[60 * n]]
    walls = entry_walls(cells, entry, leaving, inside.ravel(), 3 * pixel_m).reshape(n, n)
    assert walls.any() and not np.any(walls & inside)
    assert exit_column(np.where(walls, ground.max() + ENTRY_WALL_M, z)) < 10
    # In a window smaller than the parent spacing the rim stays open nearer the
    # exit, where the parent's river leaves.
    wide = entry_walls(cells, entry, leaving, inside.ravel(), 1000 * pixel_m).reshape(n, n)
    assert wide[:, n // 2 + 1 :].any() and not wide[:, : n // 2 - 1].any()


def test_an_inherited_river_does_not_leave_down_its_valley_beside_its_entry() -> None:
    from scipy.ndimage import maximum_filter

    from map_maker.terrain.adapters.planet_region import (
        ENTRY_WALL_M,
        entry_walls,
        sealed_entries,
    )

    n, pixel_m = 120, 100.0
    cells = GridCells.raster((n, n), pixel_m)
    rows, columns = np.mgrid[0:n, 0:n] + 0.5
    inside = np.hypot(rows - n / 2, columns - n / 2) <= n / 2 - 1
    # The valley of the previous test: its reach by the east rim lies 4 m low
    # behind a sill and drains back out across the rim.
    ground = 110.0 + 0.05 * columns + 0.1 * np.abs(rows - 60.5)
    valley = np.abs(rows - 60.5) < 2
    ground[valley] = 100.0 + 0.05 * columns[valley] - 4.0 * (columns[valley] > 73)
    ground[valley & (columns > 70) & (columns < 73)] = 104.0
    ground = np.where(inside, ground, -np.inf)
    wall = maximum_filter(ground, size=3)
    z = np.where(inside, ground, np.where(np.isfinite(wall), wall, 0.0))
    high = float(ground.max()) + ENTRY_WALL_M
    source = np.array([60 * n + 118])

    def exit_column(flow: WindowFlow) -> int:
        node = int(source[0])
        while flow.receiver[node] >= 0:
            node = int(flow.receiver[node])
        return node % n

    # The parent's river crosses the rim ten cells south of where the window's
    # valley reaches it, further than the entry walls reach (a parent spacing
    # of three cells), and leaves at the west rim.
    entry, leaving = cells.xyz[[70 * n + 119]], cells.xyz[[60 * n]]
    walls = entry_walls(cells, entry, leaving, inside.ravel(), 3 * pixel_m).reshape(n, n)
    inflow = np.zeros((n, n))
    inflow.ravel()[source] = 1.6e11
    flow = _route(np.where(walls, high, z), ~inside, pixel_m, inflow)
    assert exit_column(flow) > n / 2
    # Its water left across the rim nearer its entry than its exit, so the rim
    # is closed there and the river fills its reach and crosses the window.
    sealed = sealed_entries(flow, source, inside.ravel(), entry, leaving, 3 * pixel_m, high)
    assert exit_column(sealed) < 10
    assert np.all(sealed.z[inside.ravel()] == flow.z[inside.ravel()])
    # Where the parent's river leaves beside the valley, the water may too.
    near_exit = cells.xyz[[60 * n + 119]]
    kept = sealed_entries(flow, source, inside.ravel(), entry, near_exit, 3 * pixel_m, high)
    assert exit_column(kept) > n / 2


def test_an_inherited_river_whose_valley_runs_along_the_rim_still_crosses() -> None:
    from map_maker.terrain.adapters.planet_region import ENTRY_WALL_M, sealed_entries

    # A strip window: its east and west columns lie beyond the rim. The river
    # enters at the south-east and its valley runs north along the east rim for
    # 80 cells, which lies lower all along it, before turning west to the exit.
    n, pixel_m = 100, 100.0
    cells = GridCells.raster((n, n), pixel_m)
    rows, columns = np.mgrid[0:n, 0:n]
    inside = (columns > 0) & (columns < n - 1)
    z = np.full((n, n), 200.0)
    along = (columns == n - 2) & (rows >= 10) & (rows <= 90)
    z[along] = 100.0 + 0.5 * (rows[along] - 10)
    across = (rows == 10) & inside
    z[across] = 100.0 - 0.05 * (n - 2 - columns[across])
    rim = (columns == n - 1) & (rows >= 10) & (rows <= 90)
    z[rim] = z[:, n - 2][rows[rim]] - 1.0
    z[(columns == n - 1) & ~rim] = 300.0
    z[:, 0] = 300.0
    z[10, 0] = 0.0
    source = np.array([90 * n + n - 2])
    inflow = np.zeros((n, n))
    inflow.ravel()[source] = 1e11
    flow = _route(z, ~inside, pixel_m, inflow)

    def end_column(flow: WindowFlow) -> int:
        node = int(source[0])
        while flow.receiver[node] >= 0:
            node = int(flow.receiver[node])
        return node % n

    assert end_column(flow) == n - 1
    # Closing a spacing of rim at a time, the water leaked out a little further
    # along it after every pass; the stretch closed doubles, so it crosses.
    entry, leaving = cells.xyz[[90 * n + n - 1]], cells.xyz[[10 * n]]
    high = 300.0 + ENTRY_WALL_M
    sealed = sealed_entries(flow, source, inside.ravel(), entry, leaving, 2 * pixel_m, high)
    assert end_column(sealed) == 0


def test_big_rivers_cross_hollows_that_closed_basins_keep() -> None:
    from map_maker.terrain.adapters.planet_region import (
        POND_DEPTH_M,
        lake_flow,
        window_ponds,
        window_rivers,
    )
    from map_maker.terrain.pipeline.planet_cover import LocalClimate

    n, pixel_m = 160, 100.0
    rows, columns = np.mgrid[0:n, 0:n] + 0.5
    # A plain falling 1 m/km to the west edge. A hollow 40 m deep lies on the
    # course of a river that enters at the east edge; a caldera sits in a cone
    # to the north, its rim the divide of its own small catchment.
    z = 100.0 + 0.1 * columns
    z -= 40.0 * np.exp(-((rows - 110) ** 2 + (columns - 80) ** 2) / (2 * 8.0**2))
    r = np.hypot(rows - 35, columns - 80)
    z += np.where(r < 25, 120.0 - 4.8 * r, 0.0) - np.where(r < 8, 60.0 * (1 - (r / 8) ** 2), 0.0)
    hollow = np.hypot(rows - 110, columns - 80) < 4
    caldera = r < 3
    outlet = np.zeros((n, n), dtype=bool)
    outlet[:, 0] = True
    shape = (n, n)

    def ponds(inflow_m2: float, precipitation_mm: float, pet_mm: float):
        inflow = np.zeros(shape)
        inflow[110, -1] = inflow_m2
        flow = _route(z, outlet, pixel_m, inflow)
        flow, depth = lake_flow(flow, np.zeros(n * n, dtype=bool), outlet.ravel(), np.zeros(n * n))
        depth = depth.reshape(shape)
        assert depth[hollow].min() > POND_DEPTH_M and depth[caldera].min() > POND_DEPTH_M
        climate = LocalClimate(
            np.full(n * n, 15.0), np.full(n * n, 22.0), np.full(n * n, precipitation_mm),
            np.full(n * n, pet_mm),
        )
        held, spills, _ = window_ponds(flow, depth.ravel(), ~outlet.ravel(), climate)
        return flow, held.reshape(shape), spills.reshape(shape)

    # A 160,000 km2 river brings far more water than the hollow evaporates and
    # fills it with sediment within the Holocene: it flows on across a plain.
    flow, held, spills = ponds(1.6e11, 200.0, 1500.0)
    assert not held[hollow].any()
    coverage = window_rivers(flow, held.ravel(), 2000.0, shape)
    assert np.all(coverage[105:116, 70:91].max(axis=0) > 0.5)
    # The caldera drains only its crater, which evaporates more than it gathers
    # in a dry climate: a closed basin, a playa in the window.
    assert held[caldera].all() and not spills[caldera].any()
    # In a wet climate it overflows but gathers too little sediment to fill: an
    # open lake.
    _, held, spills = ponds(1.6e11, 1500.0, 800.0)
    assert held[caldera].all() and spills[caldera].all()
    # Without the river, the 56 km2 of plain draining to the hollow brings too
    # little sediment to fill it within the Holocene: it holds water.
    _, held, _ = ponds(0.0, 200.0, 1500.0)
    assert held[hollow].all()


def test_blended_tiles_close_no_ponds_where_they_drain_through_different_gorges() -> None:
    from map_maker.terrain.adapters.planet_region import (
        POND_DEPTH_M,
        lake_flow,
        window_ponds,
    )
    from map_maker.terrain.pipeline.planet_cover import LocalClimate

    n, pixel_m = 160, 500.0
    shape = (n, n)
    rows, columns = np.mgrid[0:n, 0:n] + 0.5
    outlet = np.zeros(shape, dtype=bool)
    outlet[:, -1] = True
    none = np.zeros(shape)

    def tile(gorge_row: float, plain_m: float) -> np.ndarray:
        # A plain falling 0.04 m/km to a 160 m range, which a gorge crosses to
        # the sea at the east edge.
        z = plain_m + 0.02 * (110 - columns) + 0.02 * np.abs(rows - gorge_row)
        z = np.where((columns > 110) & (columns < 130), 160.0, z)
        z = np.where(columns >= 130, 190.0 - columns, z)
        gorge = (np.abs(rows - gorge_row) < 2) & (columns > 108)
        return np.where(gorge, plain_m + 107.0 - columns, z)

    # Two overlapping tiles drain the plain through gorges 10 km apart, as on
    # Aethelara, where tiles drained a basin plain through gorges 3-5 km apart
    # and a coastal plain through channels 13 km apart. Each drains fully, but
    # their blend half fills each gorge with the other tile's range.
    first, second = tile(70.5, 100.0), tile(90.5, 105.0)
    for alone in (first, second):
        assert np.max(_grid_flow(alone, outlet, pixel_m, none)[2] - alone) < 0.1
    weight = 0.75 - 0.5 * rows / n
    tiles = weight * first + (1 - weight) * second
    filled = _grid_flow(tiles, outlet, pixel_m, none)[2]
    assert np.sum(filled - tiles > POND_DEPTH_M) * pixel_m**2 > 4e9
    # A caldera drawn on the tiles, in a cone standing on that plain.
    r = np.hypot(rows - 80, columns - 45)
    z = tiles + np.where(r < 18, 90.0 - 5.0 * r, 0.0) - np.where(r < 6, 50 * (1 - (r / 6) ** 2), 0)
    climate = LocalClimate(
        np.full(n * n, 15.0), np.full(n * n, 22.0), np.full(n * n, 600.0), np.full(n * n, 900.0)
    )
    dry = np.zeros(n * n, dtype=bool)
    flow = _route(z, outlet, pixel_m, none)

    def held_ponds(tiles_z: np.ndarray | None) -> tuple[np.ndarray, np.ndarray]:
        _, depth = lake_flow(
            flow, dry, dry, np.zeros(n * n), None if tiles_z is None else tiles_z.ravel()
        )
        held, _, _ = window_ponds(flow, depth, ~outlet.ravel(), climate)
        return held.reshape(shape), depth.reshape(shape)

    # Measured on the relief as a whole, the blend's hollow holds a lake over
    # the plain, which its small catchment cannot fill with sediment.
    held, depth = held_ponds(None)
    assert held[r > 18].sum() * pixel_m**2 > 4e9
    # Hollows of the tiles' blend are filled plains: only the caldera drawn on
    # top of the tiles holds a pond, as deep as it is.
    held, depth = held_ponds(tiles)
    assert np.max(depth[r > 18]) < 0.1 and not held[r > 18].any()
    assert held[r < 3].all() and 19.0 < depth[r < 1].max() < 21.0


def test_tiles_hold_a_lake_under_young_relief_at_its_level(parent: PlanetResult) -> None:
    from dataclasses import replace

    from map_maker.terrain.pipeline.planet_coast import level_finest_m
    from map_maker.terrain.pipeline.planet_regional import LAKE_CORE_COVER

    lakes = parent.lakes
    ids, counts = np.unique(lakes.lake[lakes.lake >= 0], return_counts=True)
    nodes = np.flatnonzero(lakes.lake == ids[np.argmax(counts)])
    centre = parent.mesh.xyz[nodes].mean(axis=0)
    lon = float(np.degrees(np.arctan2(centre[1], centre[0])))
    lat = float(np.degrees(np.arcsin(centre[2] / np.linalg.norm(centre))))
    # A young hollow 400 m deep under the whole land, as a crater is under its
    # lake: windows draw it back on top of the tiles.
    planet = RegionalParent.from_result(parent)
    hollow = replace(planet, wonder_m=np.where(parent.land, -400.0, 0.0))
    region = world_patch(lon, lat, 400, 40, parent.mesh.radius_m, 1)
    result = enrich(hollow, region, process_area_km2=3_000, iterations=0, seed=1)
    cover, level, _ = hollow.lakes_at(region.mesh.xyz, level_finest_m(region.spacing_m))
    held = result.land & (cover > LAKE_CORE_COVER)
    assert held.sum() > 10
    young = hollow.sample(region.mesh.xyz, hollow.young_m())
    # With the hollow added back, the lake stands at its level, not 400 m below it.
    assert np.allclose(result.elevation_m[held] + young[held], level[held])
    assert np.median(young[held]) < -390.0


def test_windows_draw_ice_sheets_over_the_relief_without_rivers_or_lakes(
    parent: PlanetResult, tmp_path: Path
) -> None:
    from dataclasses import replace

    from map_maker.terrain.adapters.planet_region import (
        display_climate,
        display_relief,
        window_ice_cover,
    )
    from map_maker.terrain.application.planet_region import region_window
    from map_maker.terrain.pipeline.planet_cover import LocalClimate
    from map_maker.terrain.pipeline.planet_ice import IceSheets

    lon, lat = _land_centre(parent)
    centre = inverse_aeqd(np.zeros(1), np.zeros(1), lon, lat, 1.0)[0]
    distance = parent.mesh.radius_m * np.arccos(np.clip(parent.mesh.xyz @ centre, -1, 1))
    # A dome 2.5 km thick over the land within 600 km: snow piles up on top and
    # melts towards its margin.
    share = np.clip(1 - distance / 600e3, 0, 1)
    sheet = parent.land & (share > 0)
    ice = IceSheets(
        np.where(sheet, 2500.0 * np.sqrt(share), 0.0), np.where(parent.land, 0.6 * share - 0.4, 0.0)
    )
    planet = replace(RegionalParent.from_result(parent), ice=ice)
    window = region_window(
        planet, "i" * 64, tmp_path, (lon, lat), 300.0, levels=TINY_LEVELS, pixels=160,
        workers=1, river_km2=500.0,
    ).window
    assert window.ice_surface_m is not None and window.ice_balance_m is not None
    relief = display_relief(window)
    cover = window_ice_cover(window, relief) > 0.5
    middle = (slice(60, 100), slice(60, 100))
    assert cover[middle].all()
    # The ice buries the relief and holds no rivers or open water.
    iced = np.nan_to_num(window.ice_surface_m, nan=-1e9) > np.nan_to_num(window.elevation_m)
    assert iced[middle].all()
    assert not window.rivers[iced].any() and not window.lakes[iced].any()
    assert not window.playa[iced].any()
    # The shown relief stands on the ice surface wherever ice covers it.
    assert np.allclose(relief[cover & window.land], np.fmax(relief, window.ice_surface_m)[
        cover & window.land
    ])
    # That surface is real height, not display detail: colour sees the climate
    # cooled by the ice's whole thickness.
    zero = np.zeros(relief.shape)
    shown = display_climate(window, LocalClimate(zero, zero, zero, zero), relief)
    thickness = (window.ice_surface_m - window.elevation_m)[middle]
    assert thickness.min() > 500.0
    assert np.allclose(
        -shown.temperature_c[middle], window.lapse_c_per_km * thickness / 1000, atol=0.3
    )


def test_relief_warp_winds_straight_tile_valleys_and_keeps_their_drainage() -> None:
    """A valley between collinear tile nodes routes as a straight line unless warped.

    Tiles interpolate linearly, so a valley along their mesh edges is a straight
    crease, and pixel routing drew it as one straight run. Sampled where the
    relief warp moves each pixel, the valley winds; the warp is an
    area-preserving flow, so heights, the area at each height and the absence
    of closed hollows are kept, and the river stays near its valley.
    """
    from scipy.spatial import Delaunay

    from map_maker.terrain.domain.planet import REGION_LEVELS
    from map_maker.terrain.pipeline.planet_mesh import mesh_from_triangles

    radius_m, lon, lat, spacing = 6.0e6, 20.0, 10.0, 5e3
    # A regular tile lattice with a row of nodes on the valley axis (y = 0).
    j, i = np.mgrid[-14:15, -16:17]
    x = ((i + 0.5 * (j % 2)) * spacing).ravel().astype(np.float64)
    y = (j * spacing * np.sqrt(3) / 2).ravel().astype(np.float64)
    triangles = Delaunay(np.c_[x, y]).simplices.astype(np.int64)
    mesh = mesh_from_triangles(inverse_aeqd(x, y, lon, lat, radius_m), triangles, radius_m)
    # Planar valley sides falling 3 % to the axis, which falls 0.2 % to the west.
    tile = TileSurface(mesh, 500.0 + 0.03 * np.abs(y) + 0.002 * x)
    pixels, pixel_m = 200, 400.0
    centres = (np.arange(pixels) + 0.5 - pixels / 2) * pixel_m
    gx, gy = np.meshgrid(centres, -centres)
    points = inverse_aeqd(
        gx.ravel().astype(np.float64), gy.ravel().astype(np.float64), lon, lat, radius_m
    )
    outlet = np.zeros((pixels, pixels), dtype=bool)
    outlet[:, 0] = True
    warp = ReliefWarp.for_window(REGION_LEVELS, 1, 7)

    def route(at: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        z = tile.sample(at).reshape(pixels, pixels)
        receiver, area, filled = _grid_flow(z, outlet, pixel_m, np.zeros_like(z))
        return z, receiver, area, filled

    straight, moved = route(points), route(warp(points, radius_m))
    river_m2 = 4000 * pixel_m**2  # the main river, not its side streams
    assert _straight_channel_share(straight[1], straight[2], river_m2) > 0.9
    assert _straight_channel_share(moved[1], moved[2], river_m2) < 0.3
    z, _, area, filled = moved
    # No new hollows. Pixels sample a winding V-crease off its floor, as at any
    # crease the grid does not follow, which leaves a few hollows no deeper than
    # the side slope across a pixel; a fold in the warp would dig deeper ones.
    depth = (filled - z)[~outlet]
    assert np.mean(depth > 0.01) < 0.01
    assert depth.max() < 0.03 * pixel_m * np.sqrt(2)
    # Heights and the area at each height are kept away from the edges.
    inner = (np.abs(gx) < 25e3) & (np.abs(gy) < 25e3)
    quantiles = np.linspace(0.05, 0.95, 19)
    shift = np.quantile(z[inner], quantiles) - np.quantile(straight[0][inner], quantiles)
    assert np.abs(shift).max() < 0.03 * np.ptp(straight[0][inner])
    # The river stays in its valley.
    river = (area >= river_m2).reshape(pixels, pixels) & ~outlet
    assert river[:, pixels // 2].sum() >= 1
    assert np.abs(gy[river]).max() < warp.reach_m
    assert np.median(np.abs(gy[river])) < 0.5 * spacing


def test_relief_warp_leaves_octaves_a_level_resolves_alone() -> None:
    """Octaves several spacings long are valleys the level's own mesh carries."""
    from map_maker.terrain.domain.planet import REGION_LEVELS
    from map_maker.terrain.pipeline.planet_tiles import RELIEF_WARP_STEEPNESS

    for level in (1, 2, 3):
        for warp in (
            ReliefWarp.for_window(REGION_LEVELS, level, 7),
            *([ReliefWarp.for_parent(REGION_LEVELS, level, 7)] if level > 1 else []),
        ):
            for wavelength, amplitude in warp.octaves()[1]:
                own = wavelength / warp.spacing_m
                if own <= 3.0:
                    assert amplitude == pytest.approx(RELIEF_WARP_STEEPNESS * wavelength)
                elif own >= 6.0:
                    assert amplitude == 0.0
        # Region maps bend all their octaves: their mesh resolves none of them.
        if level == 1:
            assert all(
                a == pytest.approx(RELIEF_WARP_STEEPNESS * w)
                for w, a in ReliefWarp.for_window(REGION_LEVELS, 1, 7).octaves()[1]
            )


def test_relief_warp_octaves_nest_across_levels() -> None:
    """Every level takes the octaves its tiles cannot carry, once, from one sequence."""
    from map_maker.terrain.domain.planet import REGION_LEVELS

    def octaves(warp: ReliefWarp) -> list[int]:
        first, found = warp.octaves()
        return list(range(first, first + len(found)))

    one = octaves(ReliefWarp.for_window(REGION_LEVELS, 1, 7))
    assert one[0] == 0 and len(one) >= 2
    carried: list[int] = []  # octaves that reach a level through its tiles
    for level in (2, 3):
        carried += octaves(ReliefWarp.for_parent(REGION_LEVELS, level, 7))
        shown = carried + octaves(ReliefWarp.for_window(REGION_LEVELS, level, 7))
        # Each octave once and none left out, and every level bends rivers
        # where level 1 does.
        assert shown == list(range(len(shown)))
        assert set(one) <= set(shown)
    # A level's points lie in the planet's relief through its parent's warp and
    # every coarser one; level 1 is enriched from the planet in place.
    radius_m = 6.0e6
    t = np.linspace(-40e3, 40e3, 41)
    points = inverse_aeqd(t, 0.5 * t, 20.0, 10.0, radius_m)
    two = ReliefWarp.for_parent(REGION_LEVELS, 2, 7)
    three = ReliefWarp.for_parent(REGION_LEVELS, 3, 7)
    assert np.array_equal(two.planet_points(points, radius_m), two(points, radius_m))
    assert np.allclose(
        three.planet_points(points, radius_m), two(three(points, radius_m), radius_m)
    )


def test_smooth_parent_sampling_has_no_creases_at_parent_triangle_edges(
    parent: PlanetResult,
) -> None:
    from map_maker.terrain.pipeline.planet_patch import inverse_aeqd

    planet = RegionalParent.from_result(parent)
    mesh = parent.mesh
    lon, lat = _land_centre(parent)
    # A smooth field: equal to it at nodes, closer to it between them, and a
    # transect across many triangles curves smoothly instead of kinking at edges.
    field = 1000.0 * np.sin(4.0 * mesh.xyz[:, 0]) * np.cos(3.0 * mesh.xyz[:, 1])
    node = int(np.argmax(mesh.xyz @ inverse_aeqd(np.zeros(1), np.zeros(1), lon, lat, 1.0)[0]))
    near = mesh.xyz @ mesh.xyz[node] > np.cos(5 * mesh.spacing_m / mesh.radius_m)
    assert np.allclose(planet.smooth_sampler(mesh.xyz[near])(field), field[near], atol=1e-6)
    t = np.linspace(-6, 6, 2401) * mesh.spacing_m
    line = inverse_aeqd(t, 0.3 * t, lon, lat, mesh.radius_m)
    exact = 1000.0 * np.sin(4.0 * line[:, 0]) * np.cos(3.0 * line[:, 1])
    linear, smooth = planet.sample(line, field), planet.smooth_sampler(line)(field)
    assert np.abs(smooth - exact).mean() < 0.5 * np.abs(linear - exact).mean()
    # As smooth at any magnitude: uplift is metres a year.
    tiny = planet.smooth_sampler(line)(1e-7 * field)
    assert np.allclose(1e7 * tiny, smooth, rtol=0, atol=1e-6)

    def kinks(profile: np.ndarray) -> float:
        bend = np.abs(np.diff(profile, 2))
        return float(bend.max() / bend.mean())

    assert kinks(smooth) < 0.25 * kinks(linear)


def test_smooth_parent_sampling_stays_within_each_parent_triangle(
    parent: PlanetResult,
) -> None:
    from map_maker.terrain.pipeline.planet_patch import forward_aeqd

    planet = RegionalParent.from_result(parent)
    mesh = parent.mesh
    lon, lat = _land_centre(parent)
    # A plain at 160 m meets a range rising 1,000 m within one parent spacing,
    # as a sediment basin meets its mountains. Cubics fitted across the front
    # dipped 85 m below the plain here; a tile ring held at such a dip, at sea
    # level, drained a big river to it.
    east = forward_aeqd(mesh.xyz, lon, lat, mesh.radius_m)[:, 0] / mesh.spacing_m
    field = 160.0 + 1000.0 * np.clip(east, 0.0, 1.0)
    t = np.linspace(-4, 4, 1601) * mesh.spacing_m
    for slope in (0.0, 0.4, 1.3):
        line = inverse_aeqd(t, slope * t, lon, lat, mesh.radius_m)
        smooth = planet.smooth_sampler(line)(field)
        assert smooth.min() >= 160.0 - 1e-9 and smooth.max() <= 1160.0 + 1e-9


def test_basin_fronts_are_dissected_alike_at_every_level(parent: PlanetResult) -> None:
    from dataclasses import replace

    from scipy.ndimage import gaussian_filter1d

    from map_maker.terrain.pipeline.planet_coast import level_finest_m
    from map_maker.terrain.pipeline.planet_patch import forward_aeqd
    from map_maker.terrain.pipeline.planet_regional import BASIN_FULL_M

    mesh = parent.mesh
    spacing = mesh.spacing_m
    lon, lat = _land_centre(parent)
    # A basin deepening eastward. Unrefined, plain meets mountains along the
    # straight line x = 0 at every level.
    east = forward_aeqd(mesh.xyz, lon, lat, mesh.radius_m)[:, 0]
    planet = replace(
        RegionalParent.from_result(parent), basin_depth_m=BASIN_FULL_M * (0.5 + east / spacing)
    )

    def front(y: np.ndarray, step: float, detail_m: float) -> np.ndarray:
        """Where the plain begins along rows ``y``: the margin with its area east of it."""
        x = np.arange(-1.5 * spacing, 1.5 * spacing, step) + step / 2
        gx, gy = np.meshgrid(x, y)
        points = inverse_aeqd(gx.ravel(), gy.ravel(), lon, lat, mesh.radius_m)
        depth = planet.basin_at(points, detail_m)
        assert depth is not None
        plain = depth.reshape(gx.shape) > 0.5 * BASIN_FULL_M
        return x[0] - step / 2 + step * np.sum(~plain, axis=1)

    # Three nested levels, each five times finer, as the regional levels are.
    spacings = spacing / np.array([4.0, 20.0, 100.0])
    parents = np.array([spacing, *spacings[:-1]])
    roughness = []
    for n, (level_m, parent_m) in enumerate(zip(spacings, parents, strict=True)):
        step = level_m / 2
        y = np.arange(-24 * parent_m, 24 * parent_m, step)
        assert np.ptp(front(y, step, np.inf)) == 0
        margin = front(y, step, level_finest_m(level_m))
        # Bends below the parent spacing, which the coarser level cannot carry,
        # measured across the front where it runs at an angle to the rows.
        trend = gaussian_filter1d(margin, parent_m / 4 / step, mode="nearest")
        bends = (margin - trend) / np.hypot(1.0, np.gradient(trend, step))
        inner = slice(len(y) // 8, -(len(y) // 8))
        roughness.append(float(np.std(bends[inner])) / parent_m)
        if n:
            # A finer level refines the coarser level's front instead of moving it.
            coarser = front(y, step, level_finest_m(spacings[n - 1]))
            assert np.mean(np.abs(margin - coarser)) < 0.25 * parent_m
    # Every level dissects its front alike: roughness at its parent's scale is
    # self-similar, about 3-5 % of the parent spacing.
    assert min(roughness) > 0.02
    assert max(roughness) < 1.6 * min(roughness)


def test_tiles_hold_a_basin_plain_that_a_big_inherited_river_crosses(
    parent: PlanetResult,
) -> None:
    from map_maker.terrain.pipeline.planet_coast import level_finest_m
    from map_maker.terrain.pipeline.planet_regional import (
        BASIN_FULL_M,
        LAKE_CORE_COVER,
        parent_inflows,
    )

    planet = RegionalParent.from_result(parent)
    mesh = parent.mesh
    depth = parent.forcing.basin_depth_m
    assert depth is not None
    # The planet fills its sediment basins to their spill level after erosion.
    # A tile centred on the biggest river crossing such a plain inland:
    cover = planet.lakes_at(mesh.xyz, mesh.spacing_m)[0]
    plain = parent.land & (depth >= BASIN_FULL_M) & (cover == 0) & (planet.surface_m > 100)
    node = int(np.flatnonzero(plain)[np.argmax(planet.area_m2[plain])])
    x, y, z = mesh.xyz[node]
    lon, lat = float(np.degrees(np.arctan2(y, x))), float(np.degrees(np.arcsin(z)))
    region = world_patch(lon, lat, 400, 20, mesh.radius_m, 1)
    result = enrich(planet, region, process_area_km2=2_000, iterations=1, seed=1)
    detail = level_finest_m(region.spacing_m)
    lake = planet.lakes_at(region.mesh.xyz, detail)[0] > LAKE_CORE_COVER
    basin = planet.basin_at(region.mesh.xyz, detail)
    assert basin is not None
    held = result.land & ~region.boundary & ~lake & (basin >= BASIN_FULL_M)
    rise = result.elevation_m - result.target_m
    channels = parent_channels(planet, region, 2_000e6)
    # Away from the parent's rivers the plain stays at the parent's level;
    # eroded, half of it had lain more than a metre below.
    plain = held & (channels.depth_m == 0)
    assert plain.sum() > 300
    assert np.mean(rise[plain] < -1.0) < 0.02 and abs(rise[plain].mean()) < 1.0
    # The river enters with 2,280,000 km2 and crosses the plain in its channel,
    # about 14 m deep, breaching only the sills that sampling leaves between
    # parent nodes: 26 m where the plain ends above its outlet, over a parent
    # spacing of 160 km. Eroding a plain, a river had cut a valley 72 m below
    # the parent's.
    crossing = held & (result.run.flow.area_m2 > 0.5 * parent_inflows(planet, region).max())
    cut = result.elevation_m - channels.cut(result.target_m)
    assert crossing.sum() >= 5 and cut[crossing].min() > -35.0
    # Lakes stand level where rivers cross them; all other land descends.
    fixed = ~result.land | region.boundary | lake
    assert non_descending_receivers(result.elevation_m, result.run.flow.receiver, fixed) == 0


@pytest.mark.parametrize(
    ("lon", "lat"),
    [
        # Ground on the basin's margin rose with uplift across the plain's way out, 90-150
        # km off, and the plain ponded behind it during the run: 16 m above the planet's.
        (-24.46, -47.90),
        # Ponded 4 m during the run, then filled 5 m more after the closure.
        (-136.03, -15.28),
    ],
)
def test_tiles_keep_a_held_basin_plain_at_the_planets(
    parent: PlanetResult, lon: float, lat: float
) -> None:
    from map_maker.terrain.pipeline.planet_coast import level_finest_m
    from map_maker.terrain.pipeline.planet_regional import BASIN_FULL_M, LAKE_CORE_COVER

    planet = RegionalParent.from_result(parent)
    region = world_patch(lon, lat, 400, 20, parent.mesh.radius_m, 1)
    result = enrich(planet, region, process_area_km2=2_000, iterations=1, seed=1)
    detail = level_finest_m(region.spacing_m)
    cover, level, _ = planet.lakes_at(region.mesh.xyz, detail)
    basin = planet.basin_at(region.mesh.xyz, detail)
    assert basin is not None
    channels = parent_channels(planet, region, 2_000e6)
    # Lake margins are left out: ground below a lake's level fills to it.
    margin = (cover > LAKE_CORE_COVER) | ((cover > 0) & (result.target_m < level))
    plain = (
        result.land & ~region.boundary & ~margin & (basin >= BASIN_FULL_M)
        & (channels.depth_m == 0)
    )
    assert plain.sum() > 50
    # No held plain stands more than 5 m above the planet's, nor sinks below it.
    rise = result.elevation_m - result.target_m
    assert rise[plain].max() < 5.0
    assert np.mean(rise[plain] < -1.0) < 0.02


def test_drainage_crosses_a_held_lake_by_its_lowest_outlet() -> None:
    from map_maker.terrain.pipeline.planet_evolution import route
    from map_maker.terrain.pipeline.planet_patch import forward_aeqd

    region = world_patch(20.0, 10.0, 30, 0.5, 6.0e6, 3)
    mesh = region.mesh
    x, y = forward_aeqd(mesh.xyz, 20.0, 10.0, mesh.radius_m).T
    out = np.maximum(np.hypot(x, y) - 4e3, 0.0)
    # A lake 8 km across held at 100 m in a bowl, with a valley below its level
    # leaving to the east and a lower one to the west.
    h = 100.0 + 0.01 * out
    valley = (np.abs(y) < 600) & (out > 0)
    h = np.where(valley & (x > 0), 99.8 - 0.001 * out, h)
    h = np.where(valley & (x < 0), 99.5 - 0.002 * out, h)
    lake = out == 0
    water = lake | region.boundary
    crossed = np.where(lake, 0, -1)
    flow = route(mesh, h, water, crossed=crossed)
    # The lake keeps its level and passes all it gathers on by the west valley.
    assert np.all(flow.filled[lake] == 100.0)
    leaving = np.flatnonzero(lake & (flow.receiver >= 0) & ~lake[np.maximum(flow.receiver, 0)])
    exits = flow.receiver[leaving]
    assert len(np.unique(exits)) == 1 and x[exits[0]] < 0 and valley[exits[0]]
    gathered = flow.area_m2[exits[0]]
    assert gathered > mesh.area_m2[lake].sum()
    east = valley & (x > 4.5e3)
    assert flow.area_m2[east].max() < 0.5 * gathered
    # Held as an outlet, the lake keeps it.
    assert route(mesh, h, water).area_m2[exits[0]] < 0.1 * gathered


def test_tiles_pass_a_big_river_on_through_an_open_lake(parent: PlanetResult) -> None:
    from map_maker.terrain.pipeline.planet_coast import level_finest_m
    from map_maker.terrain.pipeline.planet_regional import LAKE_CORE_COVER, parent_inflows

    planet = RegionalParent.from_result(parent)
    # A basin plain that the parent's 1.5 million km² river crosses: it enters
    # the tile in an open lake by the rim, leaves the lake and runs on across.
    region = world_patch(-113.60, -14.33, 400, 20, parent.mesh.radius_m, 1)
    result = enrich(planet, region, process_area_km2=2_000, iterations=1, seed=1)
    cover, _, closed = planet.lakes_at(region.mesh.xyz, level_finest_m(region.spacing_m))
    lake = result.land & (cover > LAKE_CORE_COVER)
    entering = parent_inflows(planet, region)[lake & ~closed].sum()
    assert entering > 1e12
    # The lake passes it on. Held as an outlet, the lake kept it, and the river
    # below began again with the tile's own 0.2 million km².
    assert result.run.flow.area_m2[result.land & ~lake].max() > entering


@pytest.mark.parametrize(
    ("lon", "lat"),
    [
        # A lake whose planet river leaves it for another lake 200 km on; the tile's
        # own relief lies lower beside the lake 340 km from that outlet.
        (-15.02, -53.86),
        # A lake whose outlet's starting ground, sampled up a hillside, stood above it.
        (94.83, -45.39),
    ],
)
def test_tiles_drain_an_open_lake_by_the_planet_outlet_down_its_river(
    parent: PlanetResult, monkeypatch: pytest.MonkeyPatch, lon: float, lat: float
) -> None:
    from map_maker.terrain.pipeline import planet_regional
    from map_maker.terrain.pipeline.planet_coast import level_finest_m
    from map_maker.terrain.pipeline.planet_regional import LAKE_CORE_COVER

    planet = RegionalParent.from_result(parent)
    mesh = parent.mesh
    outlet, receiver = planet.lake_outlets()
    here = np.array([
        np.cos(np.radians(lat)) * np.cos(np.radians(lon)),
        np.cos(np.radians(lat)) * np.sin(np.radians(lon)),
        np.sin(np.radians(lat)),
    ])
    lake_id = int(np.argmax(np.where(outlet >= 0, mesh.xyz[outlet.clip(0)] @ here, -2.0)))
    node = int(receiver[lake_id])
    while node >= 0 and parent.land[node] and parent.lakes.lake[node] < 0:
        node = int(parent.flow.receiver[node])
    next_id = int(parent.lakes.lake[node]) if node >= 0 else -1
    # Every route of the tile, from its start through the run and after the closure,
    # finds each named exit below the lake nodes beside it.
    real = planet_evolution.route
    above: list[float] = []

    def route(
        mesh: Any, h: np.ndarray, water: np.ndarray, runoff: Any = None,
        inflow_m2: Any = None, crossed: Any = None, exits: Any = None,
    ) -> Any:
        assert exits is not None and crossed is not None
        for g in np.flatnonzero(exits >= 0).tolist():
            around = mesh.nbr[mesh.ptr[exits[g]] : mesh.ptr[exits[g] + 1]]
            above.append(float(h[exits[g]] - h[around[crossed[around] == g]].min()))
        return real(mesh, h, water, runoff, inflow_m2, crossed, exits)

    monkeypatch.setattr(planet_evolution, "route", route)
    monkeypatch.setattr(planet_regional, "route", route)
    region = world_patch(lon, lat, 400, 20, mesh.radius_m, 1)
    result = enrich(planet, region, process_area_km2=2_000, iterations=1, seed=1)
    assert above and max(above) < 0.0
    detail = level_finest_m(region.spacing_m)
    cover, _, closed = planet.lakes_at(region.mesh.xyz, detail)
    ids = planet.lake_ids_at(region.mesh.xyz, detail)[1]
    lake = result.land & (cover > LAKE_CORE_COVER) & ~closed
    flow = result.run.flow
    held = lake & (ids == lake_id)
    members = np.flatnonzero(held)
    leaving = members[(flow.receiver[members] >= 0) & ~held[flow.receiver[members].clip(0)]]
    exits = np.unique(flow.receiver[leaving])
    assert len(exits) == 1
    # The lake leaves within a tile spacing of the planet's outflow link...
    link = mesh.xyz[outlet[lake_id]] + np.linspace(0, 1, 41)[:, None] * (
        mesh.xyz[receiver[lake_id]] - mesh.xyz[outlet[lake_id]]
    )
    link /= np.linalg.norm(link, axis=1, keepdims=True)
    miss = np.min(np.linalg.norm(link - region.mesh.xyz[exits[0]], axis=1)) * mesh.radius_m
    assert miss < region.spacing_m
    # ...with the planet's water it can receive, and its river ends where the planet's
    # does. That water is the parent rivers of the outlet's catchment entering the tile
    # and the tile's own water on ground whose planet node drains to the outlet; the
    # catchment cut off by the tile's edge reaches no tile, so it is left out. This
    # reference uses the regional code's own inflows, so a looser bound against the
    # planet's whole catchment at the outlet stands beside it, independent of that code.
    _, _, planet_area, _ = planet.river_links()
    assert flow.area_m2[exits[0]] > 0.85 * planet_area[outlet[lake_id]]
    from scipy.spatial import KDTree

    from map_maker.terrain.pipeline.planet_regional import on_parent, parent_inflows

    drains = _drains_to(planet.receiver, int(outlet[lake_id]))
    runoff_area = planet.runoff_area_m2()
    every = parent_inflows(planet, region)
    entering = parent_inflows(planet, region, area_m2=np.where(drains, runoff_area, 0.0))
    own = flow.area_m2 - every
    has = flow.receiver >= 0
    np.subtract.at(own, flow.receiver[has], flow.area_m2[has])
    at, _ = on_parent(region, None, mesh.radius_m)
    under = drains[np.asarray(KDTree(mesh.xyz).query(at)[1])] & result.land
    assert flow.area_m2[exits[0]] > 0.9 * (entering.sum() + own[under].sum())
    node = int(exits[0])
    while not lake[node] and flow.receiver[node] >= 0:
        node = int(flow.receiver[node])
    assert (lake[node] and ids[node] == next_id) if next_id >= 0 else not lake[node]


def test_parent_rivers_keep_connected_channels_that_leave_where_they_leave(
    parent: PlanetResult,
) -> None:
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components

    from map_maker.terrain.pipeline.planet_regional import channel_depth_m, parent_inflows

    planet = RegionalParent.from_result(parent)
    lon, lat = _land_centre(parent)
    region = world_patch(lon, lat, 600, 20, parent.mesh.radius_m, 1)
    mesh = region.mesh
    inflow = parent_inflows(planet, region)
    entry = int(np.argmax(inflow))
    channels = parent_channels(planet, region, 2_000e6)
    # The biggest river entering is cut its bankfull depth along a connected
    # path from where it enters to the boundary where it leaves.
    deep = channels.depth_m >= 0.99 * channel_depth_m(inflow[entry : entry + 1])[0]
    rows = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    both = deep[rows] & deep[mesh.nbr]
    graph = coo_matrix((np.ones(both.sum()), (rows[both], mesh.nbr[both])), (mesh.size, mesh.size))
    _, label = connected_components(graph, directed=False)
    river = deep & (label == label[entry])
    assert deep[entry] and np.any(river & region.boundary)
    # The boundary is cut only where rivers leave, never beside where one enters.
    near_entry = np.isin(np.arange(mesh.size), mesh.nbr[mesh.ptr[entry] : mesh.ptr[entry + 1]])
    assert not np.any(channels.depth_m[region.boundary & near_entry] > 0)


def test_channel_beds_fall_along_the_planet_river_through_a_gap_between_hills(
    parent: PlanetResult,
) -> None:
    from dataclasses import replace

    from map_maker.terrain.pipeline.planet_patch import forward_aeqd
    from map_maker.terrain.pipeline.planet_regional import channel_depth_m

    planet = RegionalParent.from_result(parent)
    mesh = parent.mesh
    receiver_of = parent.flow.receiver
    inland = parent.land & (parent.coast_m > 300e3) & (parent.lakes.lake < 0)
    steps = inland & (receiver_of >= 0) & inland[np.maximum(receiver_of, 0)]
    # The largest inland river steps first; the test takes the first whose link runs
    # through a gap between hills: with the third corners of the two triangles on its
    # edge a kilometre higher, the smooth surface sampled along the link's channel
    # rises more than 20 m above both its ends.
    for node in np.argsort(-np.where(steps, parent.flow.area_m2, 0.0))[:30]:
        node = int(node)
        receiver = int(receiver_of[node])
        triangles = mesh.triangles[np.isin(mesh.triangles, [node, receiver]).sum(axis=1) == 2]
        hills = np.setdiff1d(triangles.ravel(), [node, receiver])
        assert len(hills) == 2
        raised = np.where(np.isin(np.arange(mesh.size), hills), 1000.0, 0.0)
        hilly = replace(planet, surface_m=planet.surface_m + raised)
        middle = _lonlat(mesh.xyz[node] + mesh.xyz[receiver])
        region = world_patch(*middle, 150, 10, mesh.radius_m, 1)
        channels = parent_channels(hilly, region, 2_000e6)
        target = hilly.smooth_sampler(region.mesh.xyz)(hilly.surface_m - hilly.young_m())
        # The channel along the link, away from its ends.
        xy = forward_aeqd(region.mesh.xyz, *middle, mesh.radius_m)
        ends = forward_aeqd(mesh.xyz[[node, receiver]], *middle, mesh.radius_m)
        link = ends[1] - ends[0]
        along = (xy - ends[0]) @ link / np.sum(link**2)
        # Distance from the link, so another river in the window is left out.
        beside = np.abs((xy - ends[0]) @ np.array([-link[1], link[0]])) / np.linalg.norm(link)
        deep = channel_depth_m(parent.flow.area_m2[node : node + 1])[0]
        near = beside < 0.25 * np.linalg.norm(link)
        on = (channels.depth_m >= deep) & (along > 0.2) & (along < 0.8) & near
        plain = hilly.surface_m - hilly.young_m()
        top, low = plain[node], plain[receiver]
        if on.sum() > 3 and target[on].max() > max(top, low) + 20.0:
            break
    else:
        pytest.fail("no large inland river step runs through a gap between hills")
    # Sampled between the planet's nodes, the ground beside the link rises towards the
    # hills, and the smooth surface along it rises above both its ends; a tile held
    # there filled the plain upstream like a lake. The bed falls from one end to the
    # other instead, its depth below the planet's river.
    cut = channels.cut(target)[on]
    expected = top + along[on] * (low - top) - channels.depth_m[on]
    assert np.allclose(cut, np.minimum(target[on] - channels.depth_m[on], expected), atol=0.5)
    assert cut.max() <= max(top, low) - deep + 1e-6


def test_flood_basalt_benches_lie_flat_and_wander_off_the_contours(
    parent: PlanetResult, tmp_path: Path
) -> None:
    from dataclasses import replace

    from map_maker.terrain.adapters.planet_region import TRAP_STEP_M, trap_benches
    from map_maker.terrain.application.planet_region import region_window
    from map_maker.terrain.pipeline.planet_cover import LocalClimate

    window = region_window(
        RegionalParent.from_result(parent), "b" * 64, tmp_path, _land_centre(parent), 200.0,
        levels=TINY_LEVELS, pixels=96, workers=1, river_km2=500.0,
    ).window
    shape = window.elevation_m.shape
    # A plane rising 5 m a row, so each row is one contour.
    relief = 1000.0 + 5.0 * np.arange(shape[0], dtype=np.float64)[:, None] * np.ones(shape)
    flat = replace(window, basalt=np.ones(shape), uplift_m_yr=np.full(shape, 1e-4), climate=None)
    cut = trap_benches(flat, relief) - relief
    assert np.abs(cut).max() > 0.2 * TRAP_STEP_M
    # Flows thicken and thin, so benches wander up and down along a contour.
    assert np.median(np.std(cut, axis=1)) > 0.05 * TRAP_STEP_M
    # Flows folded in a fast-rising belt hold no benches.
    folded = replace(flat, uplift_m_yr=np.full(shape, 2e-3))
    assert np.array_equal(trap_benches(folded, relief), relief)

    def climate(summer_c: float) -> LocalClimate:
        return LocalClimate(
            np.full(shape, summer_c - 10.0), np.full(shape, summer_c),
            np.full(shape, 1000.0), np.full(shape, 800.0),
        )

    # Perennial snow and glaciers bury them; warm ground keeps them.
    assert np.array_equal(trap_benches(replace(flat, climate=climate(-10.0)), relief), relief)
    warm = trap_benches(replace(flat, climate=climate(20.0)), relief) - relief
    assert np.allclose(warm, cut)


def test_region_window_refuses_before_making_tiles_when_memory_is_short(
    parent: PlanetResult, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from map_maker.terrain.application import build_memory
    from map_maker.terrain.application.build_memory import NotEnoughMemory
    from map_maker.terrain.application.planet_region import region_window

    monkeypatch.setattr(build_memory, "available_memory_bytes", lambda: 2**20)
    planet = RegionalParent.from_result(parent)
    cache = tmp_path / "tiles"
    centre = _land_centre(parent)
    with pytest.raises(NotEnoughMemory, match="regional build needs about"):
        region_window(
            planet, "p" * 64, cache, centre, 200.0, levels=TINY_LEVELS, pixels=96, workers=1
        )
    assert not cache.exists()
    run = region_window(
        planet, "p" * 64, cache, centre, 200.0, levels=TINY_LEVELS, pixels=96, workers=1,
        low_memory_ok=True,
    )
    assert run.window.pixels == 96 and cache.exists()


def test_cli_region_refuses_without_the_option_and_writes_nothing(
    parent: PlanetResult, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    from map_maker.cli import main
    from map_maker.terrain.application import build_memory, planet_region
    from map_maker.terrain.application.planet import export_planet, generate_planet_run

    run = generate_planet_run(parent.world.project, None, parent.settings)
    planet = export_planet(run, tmp_path / "planet", width=256).parent
    monkeypatch.setattr(build_memory, "available_memory_bytes", lambda: 2**20)
    lon, lat = _land_centre(parent)
    command = [
        "world", "region", str(planet), "--lon", str(lon), "--lat", str(lat), "--radius-km", "400",
        "--workers", "1", "--pixels", "128", "--cache", str(tmp_path / "tiles"),
        "--output", str(tmp_path / "region"),
    ]
    assert main(command) == 1
    error = capsys.readouterr().err
    assert "only 0.0 GiB is available" in error and "--allow-low-memory" in error
    assert not (tmp_path / "region").exists() and not (tmp_path / "tiles").exists()

    started: list[bool] = []

    def tiles(*_args: object, **_kwargs: object) -> None:
        started.append(True)
        raise RuntimeError("stopped here")

    monkeypatch.setattr(planet_region, "ensure_level_tiles", tiles)
    assert main([*command, "--allow-low-memory"]) == 1
    assert started == [True] and "stopped here" in capsys.readouterr().err
