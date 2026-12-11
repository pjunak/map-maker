# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Uplift + implicit stream-power evolution of all land on the sphere mesh.

The coast is the erosion base level: water nodes are held at sea level and land
nodes stay at least ``LAND_FLOOR_M`` above it, so authored coastlines cannot move.
Closed depressions are filled every step (sediment-filled basins), so every river
reaches the sea and every receiver strictly descends.
"""

from collections.abc import Callable
from dataclasses import dataclass, replace
from time import perf_counter

import numpy as np
from numpy.typing import NDArray
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import breadth_first_order, connected_components

from map_maker.terrain.pipeline.control import CancellationToken, check_cancelled
from map_maker.terrain.pipeline.planet_forcing import (
    PLATEAU_PULSE_FRACTION,
    Forcing,
    GeologyRegions,
    build_forcing,
    measure_regions,
    procedural_forcing,
)
from map_maker.terrain.pipeline.planet_highlands import held_lift
from map_maker.terrain.pipeline.planet_kernels import (
    accumulate,
    bank_courses,
    downstream_order,
    draining_to,
    erosion_step,
    hold_courses,
    limit_slopes,
    priority_flood,
    steepest_receivers,
)
from map_maker.terrain.pipeline.planet_mesh import SphereMesh
from map_maker.terrain.pipeline.planet_ranges import RangeCalibration, resume_step

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]
type B = NDArray[np.bool_]
type StepCallback = Callable[[int, int], None]

LAND_FLOOR_M = 1.0
FILL_EPS_M = 1e-3
# A coarse node stands for more river than its edges show: rivers wind more than a
# coarse mesh resolves (the planet's flow paths lengthen as spacing^-0.11 between 48
# and 12 km), and a finer mesh resolves steeper headwaters near the divides, which
# a coarse node's height must include. Each edge erodes at its length at
# RIVER_LENGTH_SPACING_M, where erodibility is set, times (spacing / 12 km)^0.23,
# which holds Aethelara's heights between 48 and 12 km meshes within 4 % at the
# median. Coarser meshes than the measured range keep its 48 km scale.
RIVER_LENGTH_EXPONENT = 0.23
RIVER_LENGTH_SPACING_M = 12e3
RIVER_LENGTH_MAX_SPACING_M = 48e3
# Steep channels erode faster than in proportion to slope: in Earth's basins dated by
# cosmogenic 10Be channel steepness grows about as the square root of the erosion
# rate (slope exponent about 2 by reduced major axis), and above about k_sn 170 it
# barely grows at all. Erosion is K (A + A0)^m S (1 + (A + A0)^m S / k_c): linear
# where channel steepness is low and quadratic where it is high. The threshold is on
# steepness, not slope, so channels keep their concavity m on fast ground as on
# slow, as Earth's do; a threshold slope held steep headwaters and gentle trunks
# alike, and mountains on a 12 km mesh had half Earth's contrast between them.
STEEP_STEEPNESS = 190.0
# Glacial buzzsaw (Egholm et al. 2009): above the snowline glaciers erode far
# faster than rivers, so peaks cluster within ~1-2 km of the ELA instead of
# growing with uplift. Erodibility grows by GLACIAL_BOOST per GLACIAL_SCALE_M
# above the ELA, capped at GLACIAL_CAP times.
GLACIAL_BOOST = 1.5
GLACIAL_SCALE_M = 1000.0
GLACIAL_CAP = 5.0
# A drawn course stands at least this far below its lowest neighbour off every
# course and below the course node above it (ADR-0183); 0.5 m in every trial.
COURSE_STEP_M = 0.5


@dataclass(frozen=True, slots=True)
class FlowState:
    filled: F64
    receiver: I64  # -1 for water nodes
    distance_m: F64  # edge length to the receiver
    order: I64  # land nodes, downstream first
    area_m2: F64  # contributing (optionally runoff-weighted) area


@dataclass(frozen=True, slots=True)
class CoursePaths:
    """Drawn courses held during erosion, as node sequences of one mesh (ADR-0183).

    Course ``c`` is ``nodes[starts[c]:starts[c + 1]]``: its land nodes from the
    source, trunks before their tributaries, draining into ``exits[c]`` (a fixed
    node or a node of its trunk; -1: no level to stay above). A course entering
    past a fixed node starts below ``heads[c]`` (-1: from its source). On the planet
    every course starts at its source; regional tiles cut a course into the
    stretches between their rim and lakes. ``on_course`` marks every node of every
    course. ``skip`` marks drawn-lake nodes off the courses on the planet (ADR-0184):
    held like fixed nodes, neither lowered nor used as neighbours; None for none.
    ``step_m`` is how far each node stands below the node before it and below its
    lowest neighbour: COURSE_STEP_M on the planet's meshes; regional meshes scale it
    by their spacing over the planet's, so a course falls no faster than the planet's.
    ``levels`` gives, per course into a drawn lake, the node it is held above: where
    the lake drains, or a lake node at its level (-1: none; ``hold_courses``); None
    for none. ``bounded`` (regional tiles; None elsewhere) marks the stretches kept
    above their exit, and with it the banks of every stretch stand above it
    (``bank_courses``): in a tile the ground beside a course can drain to another
    outlet below the one the course leaves by. A stretch leaving a lake is not
    bounded: it must stand below the lake to drain it.
    """

    nodes: I64
    starts: I64
    exits: I64
    heads: I64
    on_course: B
    skip: B | None = None
    step_m: float = COURSE_STEP_M
    levels: I64 | None = None
    bounded: B | None = None

    def hold(self, mesh: SphereMesh, h: F64, fixed: B) -> F64:
        """``h`` with every course the lowest descending line of its valley."""
        out = self.hold_on(mesh.ptr, mesh.nbr, h, fixed, self.step_m)
        if self.bounded is not None:
            out = bank_courses(
                out, fixed if self.skip is None else fixed | self.skip, mesh.ptr, mesh.nbr,
                self.nodes, self.starts, self.exits, self.bounded, self.on_course, self.step_m,
            )
        return out

    def hold_on(self, ptr: I64, nbr: I64, h: F64, fixed: B, step_m: float) -> F64:
        """``hold`` on any node graph (``ptr``, ``nbr``), each node ``step_m`` lower."""
        return hold_courses(
            h, fixed if self.skip is None else fixed | self.skip, ptr, nbr, self.nodes,
            self.starts, self.exits, self.heads, self.on_course, step_m, LAND_FLOOR_M,
            np.full(self.starts.size - 1, -1, dtype=np.int64) if self.levels is None
            else self.levels,
        )


@dataclass(frozen=True, slots=True)
class EvolutionRun:
    elevation: F64
    flow: FlowState
    mean_change_m_per_yr: float
    snapshot: F64 | None = None  # the surface where ``snapshot_step`` began


def river_length_scale(mesh: SphereMesh) -> float:
    """How much more river each edge of ``mesh`` stands for than its length,
    relative to a mesh RIVER_LENGTH_SPACING_M apart."""
    spacing = min(mesh.spacing_m, RIVER_LENGTH_MAX_SPACING_M)
    return float((spacing / RIVER_LENGTH_SPACING_M) ** RIVER_LENGTH_EXPONENT)


def pulse_start(steps: int) -> int:
    """The step of a history of ``steps`` steps where the plateau pulse begins."""
    return round(steps * (1 - PLATEAU_PULSE_FRACTION))


def route(
    mesh: SphereMesh,
    h: F64,
    water: B,
    runoff: F64 | None = None,
    inflow_m2: F64 | None = None,
    crossed: I64 | None = None,
    exits: I64 | None = None,
) -> FlowState:
    """Drainage of ``h``, ending at ``water`` (fixed) nodes.

    Water crosses the fixed nodes that ``crossed`` puts in a group (0 and up,
    -1 for none), such as open lakes, on to where they drain, gathering their
    area too; they keep their height. Each group drains by one outlet
    (``single_outlets``): ``exits`` names it for a group a drawn river leaves
    (``course_exits``).
    """
    outlet = water if crossed is None else water & (crossed < 0)
    # Implicit stream power leaves almost no pits once drainage is established,
    # so route by steepest descent and fill depressions only when some exist.
    receiver, distance = steepest_receivers(
        h, outlet, mesh.ptr, mesh.nbr, mesh.length_m, np.full(mesh.size, -1, np.int64)
    )
    filled = h
    pits = np.flatnonzero(~outlet & (receiver < 0))
    if len(pits):
        # Fill only the catchments that drain into pits, seeded from their
        # well-drained rims: the rest of the land already reaches the sea.
        trapped = draining_to(receiver, outlet, pits)
        filled, parent = priority_flood(h, ~trapped, mesh.ptr, mesh.nbr, FILL_EPS_M)
        receiver, distance = steepest_receivers(
            filled, outlet, mesh.ptr, mesh.nbr, mesh.length_m, parent
        )
    if crossed is not None and np.any(crossed >= 0):
        receiver, distance = single_outlets(mesh, filled, receiver, distance, crossed, exits)
    # Fixed nodes keep their height, also where drainage crosses them.
    filled = np.where(water, h, filled)
    order = downstream_order(receiver, outlet)
    source = mesh.area_m2 if runoff is None else mesh.area_m2 * runoff
    if inflow_m2 is not None:
        source = source + inflow_m2
    area = accumulate(order, receiver, outlet, np.where(outlet, 0.0, source))
    return FlowState(filled, receiver, distance, order, area)


def course_exits(
    courses: CoursePaths | None, group: I64 | None, outlets: I64 | None = None
) -> I64 | None:
    """Per ``group`` (``route``), the first node of the first course stretch that leaves
    it, else its node in ``outlets`` (per group, -1 for none); None where no group has
    either.

    A regional tile holds a lake as fixed water at its level while the ground beside
    it erodes, so its lowest exit lay up to 25 km from where the drawn river leaves it
    (Glassmere's tiles), lower than the river's first node. The lake drains there.
    """
    if group is None:
        return None
    exits = None if outlets is None else outlets.copy()
    if courses is None or not len(courses.heads):
        return exits
    heads, ends = courses.heads, courses.exits
    leaving = np.flatnonzero(heads >= 0)
    leaving = leaving[group[heads[leaving]] >= 0]
    # Not a stretch across an island in the group, back into it.
    back = ends[leaving] >= 0
    back[back] = group[ends[leaving][back]] == group[heads[leaving][back]]
    leaving = leaving[~back]
    if not len(leaving):
        return exits
    if exits is None:
        exits = np.full(int(group.max()) + 1, -1, dtype=np.int64)
    for c in leaving[::-1].tolist():  # the first stretch wins
        exits[group[heads[c]]] = courses.nodes[courses.starts[c]]
    return exits


def single_outlets(
    mesh: SphereMesh, filled: F64, receiver: I64, distance: F64, group: I64,
    exits: I64 | None = None,
) -> tuple[I64, F64]:
    """Receivers with each ``group`` (-1: none) of nodes draining by one outlet.

    Held flat, a lake drains to every lower neighbour, each node to the nearest,
    and its river splits; a lake has one outlet. Each group drains by one node
    its nodes drain to outside it, the lowest on ``filled`` (ties to the lower
    index), along shortest paths inside the group. Every route on ``filled``
    descends and the whole group stands above that outlet, so no path returns.
    ``exits`` (per group, -1 for none) names a group's outlet instead: a node
    beside it, which its lowest member beside it drains to once it stands lower.
    The members joined to that one inside the group drain by it; a part of the
    group not joined to it (a lake cut in two by a tile's rim) drains as it did.
    """
    member = group >= 0
    n = mesh.size
    owner = np.repeat(np.arange(n), np.diff(mesh.ptr))
    inside = member[owner] & (group[owner] == group[mesh.nbr])
    named: dict[int, int] = {}  # group -> its member that drains by the named exit
    if exits is not None:
        receiver = receiver.copy()
        joined: I64 | None = None  # each node's part of its group, joined by its own edges
        for g in np.flatnonzero(exits >= 0).tolist():
            at = int(exits[g])
            around = mesh.nbr[mesh.ptr[at]:mesh.ptr[at + 1]]
            beside = around[group[around] == g]
            if not len(beside):
                continue
            lowest = int(beside[np.lexsort((beside, filled[beside]))][0])
            if filled[at] >= filled[lowest]:
                continue  # not yet below the group (before a course is first held)
            # The members joined to that one drain inside the group, towards it.
            if joined is None:
                own = coo_matrix(
                    (np.ones(int(inside.sum())), (owner[inside], mesh.nbr[inside])), (n, n)
                )
                joined = np.asarray(connected_components(own, directed=False)[1], np.int64)
            part = np.flatnonzero(joined == joined[lowest])
            others = part[receiver[part] >= 0]
            receiver[others[group[receiver[others]] != g]] = -1
            receiver[lowest] = at
            named[g] = lowest
    leaving = np.flatnonzero(member & (receiver >= 0))
    leaving = leaving[group[receiver[leaving]] != group[leaving]]
    if not len(leaving):
        return receiver, distance
    exit_ = receiver[leaving]
    # Each group's lowest exit first, then the lower index; a named exit instead.
    leaving = leaving[np.lexsort((exit_, filled[exit_], group[leaving]))]
    starts = leaving[np.r_[True, group[leaving][1:] != group[leaving][:-1]]]
    if named:
        starts = np.array(
            [named.get(int(group[s]), int(s)) for s in starts.tolist()], dtype=np.int64
        )
    # One breadth-first search over each group's own edges, from a node joined to
    # every group's start.
    graph = coo_matrix(
        (
            np.ones(int(inside.sum()) + len(starts)),
            (np.r_[owner[inside], np.full(len(starts), n)], np.r_[mesh.nbr[inside], starts]),
        ),
        (n + 1, n + 1),
    ).tocsr()
    nodes, previous = breadth_first_order(graph, n, directed=False)
    inner = nodes[1:][previous[nodes[1:]] != n]
    receiver, distance = receiver.copy(), distance.copy()
    receiver[inner] = previous[inner]
    moved = member & (receiver >= 0)
    chord = np.linalg.norm(mesh.xyz[moved] - mesh.xyz[receiver[moved]], axis=1)
    distance[moved] = 2 * mesh.radius_m * np.arcsin(np.minimum(chord / 2, 1.0))
    return receiver, distance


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
    steep_steepness: float = np.inf,
    first_step: int = 0,
    snapshot_step: int | None = None,
    crossed: I64 | None = None,
    courses: CoursePaths | None = None,
    outlets: I64 | None = None,
    ceiling_m: F64 | None = None,
    cancellation: CancellationToken | None = None,
    on_step: StepCallback | None = None,
) -> EvolutionRun:
    """``water`` marks fixed nodes held at ``fixed_level`` (default: sea level).
    Drainage crosses those that ``crossed`` groups (``route``), and a group a stretch
    of ``courses`` leaves drains into that stretch, any other into its node in
    ``outlets`` (``course_exits``).

    ``inflow_m2`` adds drainage area entering from outside the domain (regional
    boundaries), at the nodes where those rivers enter. ``snowline_m`` enables
    glacial erosion above the equilibrium-line altitude. Land never erodes below
    ``floor_m`` (-inf where it may), a plain that sediment keeps at its level.
    No land stands more than ``max_slope`` per metre above a neighbour (inf: no
    limit); steeper ground slides down after each step. Rivers erode each edge as if
    ``length_scale`` times its length (``river_length_scale``), at a rate
    proportional to slope (1 + steepness / ``steep_steepness``), where steepness is
    slope times (drainage area + process area)^``area_exponent``; inf keeps it linear.

    ``initial`` stands at ``first_step`` of a history of ``steps`` steps: a run
    resumed there takes the remaining steps, with the pulse timed as in the whole
    history. ``snapshot_step`` keeps the surface where that step begins
    (``EvolutionRun.snapshot``), to resume from later.

    ``courses`` are held as the lowest descending lines of their valleys after
    every step (``CoursePaths.hold``); drainage then follows them by steepest
    descent, with no forced flow direction. Land stands no higher than ``ceiling_m``
    (inf where it may), where a lake's outflow is held below it, after every step.
    """
    if not 0 <= first_step < steps:
        raise ValueError("An evolution starts within its history of steps.")
    if snapshot_step is not None and not first_step <= snapshot_step < steps:
        raise ValueError("An evolution keeps a snapshot only of a step it runs.")
    base = np.zeros(mesh.size) if fixed_level is None else fixed_level
    exits = course_exits(courses, crossed, outlets)
    deposit = np.zeros(0) if floor_m is None else np.ascontiguousarray(floor_m)
    h = np.where(water, base, np.maximum(initial, LAND_FLOOR_M))
    pulse_from = pulse_start(steps)
    pulsed = forcing.steady_uplift + forcing.pulse_uplift
    highland = None
    highland_lift = highland_height = np.zeros(0)
    if forcing.highland_lift is not None and forcing.highland_height_m is not None:
        highland_lift, highland_height = forcing.highland_lift, forcing.highland_height_m
        highland = np.flatnonzero((highland_lift > 0) & ~water)
    glaciers = np.zeros(0) if snowline_m is None else np.ascontiguousarray(snowline_m)
    change = 0.0
    snapshot = None
    for step in range(first_step, steps):
        check_cancelled(cancellation)
        if step == snapshot_step:
            snapshot = h.copy()
        state = route(mesh, h, water, runoff, inflow_m2, crossed, exits)
        before = state.filled
        uplift = forcing.steady_uplift if step < pulse_from else pulsed
        if highland is not None:
            # Capped by the height this step starts from, which is also the height the
            # kernel adds uplift to, so adding it there would change nothing.
            uplift = uplift.copy()
            uplift[highland] += held_lift(
                highland_lift[highland], highland_height[highland], before[highland], step_yr
            )
        h = erosion_step(
            before, state.order, state.receiver, state.distance_m * length_scale, water,
            state.area_m2,
            process_area_m2, forcing.erodibility, area_exponent, uplift, step_yr,
            glaciers, (GLACIAL_BOOST, GLACIAL_SCALE_M, GLACIAL_CAP), base, LAND_FLOOR_M,
            deposit, steep_steepness,
        )
        if np.isfinite(max_slope):
            h = limit_slopes(
                h, water, mesh.ptr, mesh.nbr, mesh.length_m, max_slope, LAND_FLOOR_M, deposit
            )
        if courses is not None:
            h = courses.hold(mesh, h, water)
        if ceiling_m is not None:
            h = np.minimum(h, ceiling_m)
        if step == steps - 1 and not water.all():
            change = float(np.mean(np.abs(h[~water] - before[~water]))) / step_yr
        if on_step is not None:
            on_step(step + 1, steps)
    state = route(mesh, h, water, runoff, inflow_m2, crossed, exits)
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
    ranges: RangeCalibration | None = None  # the drawn ranges' calibration on this mesh


def calibrated_relief(
    mesh: SphereMesh,
    land: B,
    coast_m: F64,
    regions: GeologyRegions | None,
    initial: F64,
    *,
    seed: int,
    highland_seed: int,
    erodibility: float,
    steps: int,
    step_yr: float,
    area_exponent: float,
    process_area_m2: float,
    iterations: int,
    runoff: F64 | None = None,
    scale: F64 | None = None,
    snowline_m: F64 | None = None,
    courses: CoursePaths | None = None,
    uplift_keep: F64 | None = None,
    unmeasured: B | None = None,
    ranges: RangeCalibration | None = None,
    range_unmeasured: B | None = None,
    range_runs: int = 0,
    cancellation: CancellationToken | None = None,
    on_step: StepCallback | None = None,
) -> CalibratedRelief:
    """Evolve; rescale each authored region's uplift towards its target; repeat.

    Heights grow as a power of uplift: linearly where uplift accumulates or gentle
    channels keep pace, more slowly on steep ground. Each region's first correction
    takes target/measured; later ones divide by the power its last correction
    showed, so a few multiplicative corrections approach soft targets while erosion
    keeps shaping every valley and divide. Without authored regions one run suffices.
    Drawn ``courses`` are held in every run and left out of the regions' measures,
    so a gorge does not pull a region's height. ``uplift_keep`` (0..1) scales the
    uplift (drawn lakes, ADR-0184) and ``unmeasured`` nodes are left out of the
    measures too (their outlines); None changes nothing.

    Drawn ``ranges`` (ADR-0185) replace the uplift under them before ``uplift_keep``.
    Where this mesh shapes one, the same runs calibrate its crest stretches with the
    regions, leaving the ranges' feet out of the regions' measures and
    ``range_unmeasured`` nodes (river corridors, lakes) out of the crests'. Then
    ``range_runs`` extra runs, each resumed from the last full run's surface late in the
    history, rescale only the stretches; the regions keep their scales.
    """
    water = ~land
    exclude = None if courses is None else courses.on_course
    if unmeasured is not None:
        exclude = unmeasured if exclude is None else exclude | unmeasured
    shaping = ranges is not None and ranges.placed.calibrating
    if ranges is not None:
        exclude = ranges.placed.feet if exclude is None else exclude | ranges.placed.feet
    count = len(regions.intents) if regions is not None else 0
    scale = np.ones(count) if scale is None else scale.astype(np.float64, copy=True)
    provinces = regions is not None and any(regions.intents)
    rounds = iterations if provinces or shaping else 0
    extra = range_runs if shaping else 0
    resume = resume_step(steps) if extra else None
    records: list[tuple[RegionRecord, ...]] = []
    total = (rounds + 1) * steps + extra * (steps - (resume or 0))

    # The procedural forcing (plates, belts, highlands) does not change between runs.
    procedural = procedural_forcing(mesh, land, coast_m, seed, highland_seed)

    def forcing_now() -> Forcing:
        forcing = build_forcing(
            mesh, land, coast_m, regions, scale, seed, erodibility, steps * step_yr,
            highland_seed=highland_seed, procedural=procedural,
        )
        if ranges is not None:
            forcing = ranges.placed.apply(forcing, land, mesh.xyz, ranges.scale)
        if uplift_keep is not None:
            forcing = replace(
                forcing, steady_uplift=forcing.steady_uplift * uplift_keep,
                pulse_uplift=forcing.pulse_uplift * uplift_keep,
                highland_lift=(
                    None if forcing.highland_lift is None
                    else forcing.highland_lift * uplift_keep
                ),
            )
        return forcing

    def crests(run: EvolutionRun) -> tuple[F64, ...]:
        assert ranges is not None
        return ranges.placed.crests(run.elevation, land, mesh.area_m2, range_unmeasured)

    for iteration in range(rounds + 1):
        started = perf_counter()
        forcing = forcing_now()
        offset = iteration * steps

        def report(done: int, _: int, offset: int = offset) -> None:
            if on_step is not None:
                on_step(offset + done, total)

        run = evolve(
            mesh, water, forcing, initial, steps=steps, step_yr=step_yr,
            area_exponent=area_exponent, process_area_m2=process_area_m2, runoff=runoff,
            snowline_m=snowline_m, length_scale=river_length_scale(mesh),
            steep_steepness=STEEP_STEEPNESS,
            snapshot_step=resume if iteration == rounds else None, courses=courses,
            cancellation=cancellation, on_step=report,
        )
        if ranges is None:
            if regions is None:
                return CalibratedRelief(run, forcing, (), scale)
        elif iteration and not provinces:
            ranges.seconds += perf_counter() - started  # a run only the ranges asked for
        if regions is not None:
            measured = measure_regions(run.elevation, regions, exclude)
            records.append(tuple(
                RegionRecord(name, None if intent is None else intent.target_m, value, float(s))
                for name, intent, value, s in zip(
                    regions.names, regions.intents, measured, scale, strict=True
                )
            ))
            if iteration == rounds:
                if ranges is None:
                    return CalibratedRelief(run, forcing, tuple(records), scale)
                break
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
        elif iteration == rounds:
            break
        if shaping:
            assert ranges is not None
            ranges.update(crests(run))
    else:
        raise AssertionError("unreachable")
    assert ranges is not None
    snapshot = run.snapshot
    for index in range(extra):
        assert snapshot is not None and resume is not None
        ranges.update(crests(run))
        started = perf_counter()
        forcing = forcing_now()
        offset = (rounds + 1) * steps + index * (steps - resume) - resume

        def resumed(done: int, _: int, offset: int = offset) -> None:
            if on_step is not None:
                on_step(offset + done, total)

        run = evolve(
            mesh, water, forcing, snapshot, steps=steps, step_yr=step_yr,
            area_exponent=area_exponent, process_area_m2=process_area_m2, runoff=runoff,
            snowline_m=snowline_m, length_scale=river_length_scale(mesh),
            steep_steepness=STEEP_STEEPNESS, first_step=resume, courses=courses,
            cancellation=cancellation, on_step=resumed,
        )
        ranges.seconds += perf_counter() - started
    return CalibratedRelief(run, forcing, tuple(records), scale, ranges)
