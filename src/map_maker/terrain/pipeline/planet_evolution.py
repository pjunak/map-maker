"""Uplift + implicit stream-power evolution of all land on the sphere mesh.

The coast is the erosion base level: water nodes are held at sea level and land
nodes stay at least ``LAND_FLOOR_M`` above it, so authored coastlines cannot move.
Closed depressions are filled every step (sediment-filled basins), so every river
reaches the sea and every receiver strictly descends.
"""

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from map_maker.terrain.pipeline.control import CancellationToken, check_cancelled
from map_maker.terrain.pipeline.planet_forcing import (
    PLATEAU_PULSE_FRACTION,
    Forcing,
    GeologyRegions,
    build_forcing,
    measure_regions,
)
from map_maker.terrain.pipeline.planet_kernels import (
    accumulate,
    downstream_order,
    draining_to,
    erosion_step,
    limit_slopes,
    priority_flood,
    steepest_receivers,
)
from map_maker.terrain.pipeline.planet_mesh import SphereMesh

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]
type B = NDArray[np.bool_]
type StepCallback = Callable[[int, int], None]

LAND_FLOOR_M = 1.0
FILL_EPS_M = 1e-3
# A river is longer than the mesh edges it follows, and coarser meshes resolve fewer
# of its bends: the planet's flow paths lengthen as spacing^-0.11 between 48 and
# 12 km, where they wind as much as Earth's routed on the same mesh. Stream power
# integrates along the river, so each edge erodes at its length at
# RIVER_LENGTH_SPACING_M, where erodibility is set, and heights hold across meshes.
# Coarser meshes than the measured range keep its 48 km scale.
RIVER_LENGTH_EXPONENT = 0.11
RIVER_LENGTH_SPACING_M = 12e3
RIVER_LENGTH_MAX_SPACING_M = 48e3
# Steep channels erode faster than in proportion to slope: in Earth's basins dated by
# cosmogenic 10Be channel steepness grows about as the square root of the erosion
# rate (slope exponent about 2 by reduced major axis), where n = 1 made fast belts
# twice as steep as Earth's and their peaks stand far above the snowline. Erosion is
# K (A + A0)^m S (1 + S / S_c): linear on gentle ground, where the planet's heights
# were fitted, and quadratic on steep ground. Slopes between nodes fall as the
# spacing grows (between 12 and 48 km on Earth's high ground as spacing^-0.62, on
# the planet's as spacing^-0.23), so S_c is STEEP_SLOPE on a 12 km mesh and falls
# as spacing^-0.4 on coarser ones, which holds heights across meshes.
STEEP_SLOPE = 0.0174
STEEP_SLOPE_EXPONENT = 0.4
# Glacial buzzsaw (Egholm et al. 2009): above the snowline glaciers erode far
# faster than rivers, so peaks cluster within ~1-2 km of the ELA instead of
# growing with uplift. Erodibility grows by GLACIAL_BOOST per GLACIAL_SCALE_M
# above the ELA, capped at GLACIAL_CAP times.
GLACIAL_BOOST = 1.5
GLACIAL_SCALE_M = 1000.0
GLACIAL_CAP = 5.0


@dataclass(frozen=True, slots=True)
class FlowState:
    filled: F64
    receiver: I64  # -1 for water nodes
    distance_m: F64  # edge length to the receiver
    order: I64  # land nodes, downstream first
    area_m2: F64  # contributing (optionally runoff-weighted) area


@dataclass(frozen=True, slots=True)
class EvolutionRun:
    elevation: F64
    flow: FlowState
    mean_change_m_per_yr: float
    snapshot: F64 | None = None  # the surface where ``snapshot_step`` began


def steep_slope(mesh: SphereMesh) -> float:
    """The slope beyond which channels on ``mesh`` erode as the square of slope."""
    spacing = min(mesh.spacing_m, RIVER_LENGTH_MAX_SPACING_M)
    return float(STEEP_SLOPE * (spacing / RIVER_LENGTH_SPACING_M) ** -STEEP_SLOPE_EXPONENT)


def river_length_scale(mesh: SphereMesh) -> float:
    """How much longer rivers run than the edges of ``mesh`` they follow, relative to
    a mesh RIVER_LENGTH_SPACING_M apart."""
    spacing = min(mesh.spacing_m, RIVER_LENGTH_MAX_SPACING_M)
    return float((spacing / RIVER_LENGTH_SPACING_M) ** RIVER_LENGTH_EXPONENT)


def pulse_start(steps: int) -> int:
    """The step of a history of ``steps`` steps where the plateau pulse begins."""
    return round(steps * (1 - PLATEAU_PULSE_FRACTION))


def route(
    mesh: SphereMesh, h: F64, water: B, runoff: F64 | None = None, inflow_m2: F64 | None = None
) -> FlowState:
    # Implicit stream power leaves almost no pits once drainage is established,
    # so route by steepest descent and fill depressions only when some exist.
    receiver, distance = steepest_receivers(
        h, water, mesh.ptr, mesh.nbr, mesh.length_m, np.full(mesh.size, -1, np.int64)
    )
    filled = h
    pits = np.flatnonzero(~water & (receiver < 0))
    if len(pits):
        # Fill only the catchments that drain into pits, seeded from their
        # well-drained rims: the rest of the land already reaches the sea.
        trapped = draining_to(receiver, water, pits)
        filled, parent = priority_flood(h, ~trapped, mesh.ptr, mesh.nbr, FILL_EPS_M)
        receiver, distance = steepest_receivers(
            filled, water, mesh.ptr, mesh.nbr, mesh.length_m, parent
        )
    order = downstream_order(receiver, water)
    source = mesh.area_m2 if runoff is None else mesh.area_m2 * runoff
    if inflow_m2 is not None:
        source = source + inflow_m2
    area = accumulate(order, receiver, water, np.where(water, 0.0, source))
    return FlowState(filled, receiver, distance, order, area)


def evolve(
    mesh: SphereMesh,
    water: B,
    forcing: Forcing,
    initial: F64,
    *,
    steps: int,
    step_yr: float,
    area_exponent: float,
    process_area_m2: float,
    runoff: F64 | None = None,
    fixed_level: F64 | None = None,
    inflow_m2: F64 | None = None,
    snowline_m: F64 | None = None,
    floor_m: F64 | None = None,
    max_slope: float = np.inf,
    length_scale: float = 1.0,
    steep_slope: float = np.inf,
    first_step: int = 0,
    snapshot_step: int | None = None,
    cancellation: CancellationToken | None = None,
    on_step: StepCallback | None = None,
) -> EvolutionRun:
    """``water`` marks fixed nodes held at ``fixed_level`` (default: sea level).

    ``inflow_m2`` adds drainage area entering from outside the domain (regional
    boundaries), at the nodes where those rivers enter. ``snowline_m`` enables
    glacial erosion above the equilibrium-line altitude. Land never erodes below
    ``floor_m`` (-inf where it may), a plain that sediment keeps at its level.
    No land stands more than ``max_slope`` per metre above a neighbour (inf: no
    limit); steeper ground slides down after each step. Rivers erode each edge as if
    ``length_scale`` times its length (``river_length_scale``), at a rate
    proportional to slope (1 + slope / ``steep_slope``); inf keeps it linear.

    ``initial`` stands at ``first_step`` of a history of ``steps`` steps: a run
    resumed there takes the remaining steps, with the pulse timed as in the whole
    history. ``snapshot_step`` keeps the surface where that step begins
    (``EvolutionRun.snapshot``), to resume from later.
    """
    if not 0 <= first_step < steps:
        raise ValueError("An evolution starts within its history of steps.")
    if snapshot_step is not None and not first_step <= snapshot_step < steps:
        raise ValueError("An evolution keeps a snapshot only of a step it runs.")
    base = np.zeros(mesh.size) if fixed_level is None else fixed_level
    deposit = np.zeros(0) if floor_m is None else np.ascontiguousarray(floor_m)
    h = np.where(water, base, np.maximum(initial, LAND_FLOOR_M))
    pulse_from = pulse_start(steps)
    pulsed = forcing.steady_uplift + forcing.pulse_uplift
    glaciers = np.zeros(0) if snowline_m is None else np.ascontiguousarray(snowline_m)
    change = 0.0
    snapshot = None
    for step in range(first_step, steps):
        check_cancelled(cancellation)
        if step == snapshot_step:
            snapshot = h.copy()
        state = route(mesh, h, water, runoff, inflow_m2)
        before = state.filled
        uplift = forcing.steady_uplift if step < pulse_from else pulsed
        h = erosion_step(
            before, state.order, state.receiver, state.distance_m * length_scale, water,
            state.area_m2,
            process_area_m2, forcing.erodibility, area_exponent, uplift, step_yr,
            glaciers, (GLACIAL_BOOST, GLACIAL_SCALE_M, GLACIAL_CAP), base, LAND_FLOOR_M,
            deposit, steep_slope,
        )
        if np.isfinite(max_slope):
            h = limit_slopes(
                h, water, mesh.ptr, mesh.nbr, mesh.length_m, max_slope, LAND_FLOOR_M, deposit
            )
        if step == steps - 1 and not water.all():
            change = float(np.mean(np.abs(h[~water] - before[~water]))) / step_yr
        if on_step is not None:
            on_step(step + 1, steps)
    state = route(mesh, h, water, runoff, inflow_m2)
    return EvolutionRun(state.filled, state, change, snapshot)


@dataclass(frozen=True, slots=True)
class RegionRecord:
    name: str
    target_m: float | None
    measured_m: float | None
    scale: float


@dataclass(frozen=True, slots=True)
class CalibratedRelief:
    run: EvolutionRun
    forcing: Forcing
    iterations: tuple[tuple[RegionRecord, ...], ...]
    scale: F64  # final uplift multiplier per geology region


def calibrated_relief(
    mesh: SphereMesh,
    land: B,
    coast_m: F64,
    regions: GeologyRegions | None,
    initial: F64,
    *,
    seed: int,
    erodibility: float,
    steps: int,
    step_yr: float,
    area_exponent: float,
    process_area_m2: float,
    iterations: int,
    runoff: F64 | None = None,
    scale: F64 | None = None,
    snowline_m: F64 | None = None,
    cancellation: CancellationToken | None = None,
    on_step: StepCallback | None = None,
) -> CalibratedRelief:
    """Evolve; rescale each authored region's uplift towards its target; repeat.

    Heights grow as a power of uplift: linearly where uplift accumulates or gentle
    channels keep pace, more slowly on steep ground. Each region's first correction
    takes target/measured; later ones divide by the power its last correction
    showed, so a few multiplicative corrections approach soft targets while erosion
    keeps shaping every valley and divide. Without authored regions one run suffices.
    """
    water = ~land
    count = len(regions.intents) if regions is not None else 0
    scale = np.ones(count) if scale is None else scale.astype(np.float64, copy=True)
    rounds = iterations if regions is not None and any(regions.intents) else 0
    records: list[tuple[RegionRecord, ...]] = []
    total = (rounds + 1) * steps
    for iteration in range(rounds + 1):
        forcing = build_forcing(
            mesh, land, coast_m, regions, scale, seed, erodibility, steps * step_yr
        )
        offset = iteration * steps

        def report(done: int, _: int, offset: int = offset) -> None:
            if on_step is not None:
                on_step(offset + done, total)

        run = evolve(
            mesh, water, forcing, initial, steps=steps, step_yr=step_yr,
            area_exponent=area_exponent, process_area_m2=process_area_m2, runoff=runoff,
            snowline_m=snowline_m, length_scale=river_length_scale(mesh),
            steep_slope=steep_slope(mesh),
            cancellation=cancellation, on_step=report,
        )
        if regions is None:
            return CalibratedRelief(run, forcing, (), scale)
        measured = measure_regions(run.elevation, regions)
        records.append(tuple(
            RegionRecord(name, None if intent is None else intent.target_m, value, float(s))
            for name, intent, value, s in zip(
                regions.names, regions.intents, measured, scale, strict=True
            )
        ))
        if iteration == rounds:
            return CalibratedRelief(run, forcing, tuple(records), scale)
        for k, (intent, value) in enumerate(zip(regions.intents, measured, strict=True)):
            if intent is None or value is None or value <= 0:
                continue
            power = 1.0
            if len(records) > 1:
                before = records[-2][k]
                step = np.log(scale[k] / before.scale)
                if before.measured_m and abs(step) > 0.01:
                    power = float(np.clip(np.log(value / before.measured_m) / step, 0.3, 1.5))
            scale[k] *= float(np.clip((intent.target_m / value) ** (1 / power), 0.33, 3.0))
    raise AssertionError("unreachable")
