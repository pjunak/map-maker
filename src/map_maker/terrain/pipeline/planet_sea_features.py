# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Sea-only features of the planet's floor: ocean plateaus, basins (ADR-0186) and the
long wave about the depth for age (ADR-0189).

Earth's floor scatters about its depth for age, more to the shallow side; it holds
plateaus and continental fragments without an age, and seas behind narrow openings and
behind island arcs lie shallower than the open ocean. These features add that to the
composed floor. Their noise and placement use the sea-floor stage seed
(``planet.sea-floor``); ages and plate fields stay on the forcing seed. Each scales with
``kept`` (or a weight that includes it), the share of structure an authored sea area
keeps (1 outside authored areas), so it scales inside drawn sea areas as the plate floor
does (ADR-0182). All depths are positive down (m).
"""

from dataclasses import dataclass
from itertools import pairwise

import numpy as np
from numpy.typing import NDArray
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import KDTree

from map_maker.terrain.pipeline.planet_kernels import multi_source_nearest
from map_maker.terrain.pipeline.planet_mesh import SphereMesh
from map_maker.terrain.pipeline.planet_noise import fbm3
from map_maker.terrain.pipeline.planet_sea_fabric import TRANSFORM_OFFSET_M, RidgeFrame
from map_maker.terrain.pipeline.planet_tectonics import Tectonics

type F64 = NDArray[np.float64]
type B = NDArray[np.bool_]
type I64 = NDArray[np.int64]

# The far sea, where the long wave is centred: sea this far past the shelf edge.
FAR_SEA_M = 200e3
# A weak long wave about the age curve (ADR-0189): features of about 6,300, 3,100 and
# 1,600 km on a 6,000 km planet (frequency 6, three octaves), LONG_WAVE_YOUNG_M on young
# floor rising to LONG_WAVE_OLD_M on old with an e-folding age of LONG_WAVE_AGE_MYR; the
# deeper side is scaled by LONG_WAVE_DEEP_SIDE, as Earth's residuals about its median are
# skewed shallow. The field is centred to a zero median in each age band of the far sea,
# so that it does not move the curve's medians. Its amplitudes are fitted so that the
# composed floor's p90 by age from 0 to 140 Myr and its p10 below 30 Myr follow Earth's
# depth by age, averaged over 21 sea seeds on a kept 3.2M-node planet ground; the deeper
# side stays scaled under two thirds, so the field stays skewed shallow.
LONG_WAVE_FREQUENCY = 6.0
LONG_WAVE_OCTAVES = 3
LONG_WAVE_YOUNG_M = 276.0
LONG_WAVE_OLD_M = 587.0
LONG_WAVE_AGE_MYR = 138.0
LONG_WAVE_DEEP_SIDE = 0.6
LONG_WAVE_AGE_BANDS_MYR = (
    0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 120, 140, 160, 180, 200
)
# Ridge-born ocean plateaus (Ontong Java-Manihiki-Hikurangi, Kerguelen-Broken Ridge,
# Shatsky, Agulhas, the Mid-Pacific Mountains, the Caribbean): provinces born at a
# spreading ridge on floor PLATEAU_AGE_MYR old and over PLATEAU_COAST_M from land, at
# Earth's density over such floor, PLATEAU_PER_M2 (its six provinces over the 123.2 M km2
# of sea 35-140 Myr old and over 500 km from land, Seton ages on ETOPO 2022's 3.6M mesh).
# Each is laid out in the frame of its ridge pair's pole, along the isochron and along the
# flow line, on one side of the axis; PLATEAU_CONJUGATE of them have a conjugate half,
# PLATEAU_CONJUGATE_SIZE of the first, mirrored across the axis. A half is
# PLATEAU_MASSIFS massifs with log-normal areas (sigma PLATEAU_MASSIF_SIGMA) that sum to
# PLATEAU_OVERLAP times the province's, of equal-area radius PLATEAU_RADIUS_M
# (log-uniform): the largest at the centre, each later one beside a random earlier one at
# PLATEAU_STEP of their summed radii, its offset stretched by PLATEAU_ASPECT (isochron
# over flow, log-uniform) and kept PLATEAU_AXIS_GAP_M plus 1.2 of its radius short of the
# axis. Each massif is an ellipse of its own aspect PLATEAU_MASSIF_ASPECT on a random
# turn, with the profile w = exp(-ln 2 rho^p), p in PLATEAU_POWER: smooth flanks and no
# rim. rho is scaled by 1 + PLATEAU_LOBES times a field of features about 150 km, so
# outlines lobe. A massif lifts the floor by w (depth - top): its top is the province's
# PLATEAU_TOP_M, PLATEAU_LOW_M (1 - h) deeper for a later massif of height share h in
# PLATEAU_LOW, deepening by PLATEAU_TAPER_M towards the axis side, with a top relief of
# PLATEAU_RELIEF_M rms at about 80 km. A half takes the largest lift of its massifs and the
# floor the largest of all halves. Earth's plateaus measured on ETOPO 2022 have an
# equal-area radius of 200-909 km (median 428), a top (p25 of the core) of median 2.9 km, a
# flank between 20 and 80 % of the rise of 21-185 km (median 91), an outline of 0.39-0.80
# of its convex hull (median 0.54) and 0.6-2.2 km between the 10th and 90th percentile of
# depth on top (median 1.6); the radius, power, overlap, top and top relief were fitted to
# these.
PLATEAU_PER_M2 = 6 / 123.2e12
PLATEAU_AGE_MYR = (35.0, 140.0)
PLATEAU_COAST_M = 500e3
PLATEAU_RADIUS_M = (220e3, 700e3)
PLATEAU_TOP_M = (1500.0, 3600.0)
PLATEAU_MASSIFS = (3, 8)
PLATEAU_MASSIF_SIGMA = 0.7
PLATEAU_OVERLAP = 1.0
PLATEAU_STEP = (0.5, 0.95)
PLATEAU_ASPECT = (0.6, 2.0)
PLATEAU_MASSIF_ASPECT = (0.6, 1.7)
PLATEAU_AXIS_GAP_M = 50e3
PLATEAU_POWER = (6.0, 8.0)
PLATEAU_LOW = (0.55, 1.0)
PLATEAU_LOW_M = 1800.0
PLATEAU_TAPER_M = (200.0, 600.0)
PLATEAU_LOBES = 0.15
PLATEAU_RELIEF_M = 600.0
PLATEAU_CONJUGATE = 0.7
PLATEAU_CONJUGATE_SIZE = (0.35, 1.0)
PLATEAU_CONJUGATE_DEEPER_M = 600.0
# Every province draws from its own stream, keyed by the sea-floor stage seed, this stream
# and the draw's index: a centre one mesh refuses and another keeps changes no other
# province. A province ends where its lift is negligible, PLATEAU_REACH radii out.
PLATEAU_STREAM = 0x91A7
PLATEAU_MAX_DRAWS = 5000
PLATEAU_REACH = 2.3
PLATEAU_PROBE_M = 500e3
# A half lifts only its own side of its pair, and fades out towards the other side: at
# its axis, and at seams where the pair's two plates meet away from their ridge (a drawn
# world's ridges are oblique, and the nearest ridge, which gives the side, changes
# there). The fade runs from 0 at the nearest node of the other side to 1 at
# PLATEAU_FADE_M, about a plateau's flank (Earth's median 91 km), so the edge falls no
# steeper than a flank does; never over less than PLATEAU_FADE_NODES node spacings, so a
# coarse mesh gets no wall either.
PLATEAU_FADE_M = 100e3
PLATEAU_FADE_NODES = 2.5
# A conjugate is mirrored where its province's flow line crosses the axis: a walk along
# the small circle about the pole from the centre towards the axis, in steps of
# PLATEAU_WALK_STEP_M (or one node spacing if that is more), until the nearest node is of
# the same pair on the other side. Oblique ridges put the crossing several times the
# distance to the axis away. The sign of ``across_m`` changes at the axis, but also at
# seams where the pair's two plates meet away from their ridge; the walk takes the change
# as the axis only where the samples either side of it lie within twice the transform
# offset (a segment's axis shifts by up to the offset either way) and one step of it. At
# a seam, when the walk leaves the pair first, or past PLATEAU_WALK_MAX_M, the province has
# no conjugate. The cap bounds the samples a walk takes; on a drawn world of Earth's size
# the flow lines met their first sign change 238 to 3,363 km from the centre.
PLATEAU_WALK_STEP_M = 25e3
PLATEAU_WALK_MAX_M = 6000e3
# Basins lift the floor towards a target, keeping BASIN_RELIEF_KEPT of its relief about
# each basin's own median and never deepening it.
BASIN_RELIEF_KEPT = 0.3
# Seas behind openings narrower than ENCLOSED_OPENING_M are lifted towards Earth's
# median depth of such seas, 2,401 m (ETOPO 2022, openings narrower than 400 km). The
# weight rises over ENCLOSED_RAMP_M from their openings.
ENCLOSED_TARGET_M = 2401.0
ENCLOSED_OPENING_M = 400e3
ENCLOSED_RAMP_M = 200e3
# Back-arc basins on the overriding side of closing ocean-ocean boundaries, from
# BACK_ARC_BEHIND_M[0]-[1] to [2]-[3] behind the boundary (island arcs stand about
# 160 km behind it), where the plates close and away from land. Young back-arc floor
# (Lau Basin, Mariana Trough, Sea of Japan) lies at about 2.5-4 km. Along strike they
# break into separate basins where a segment field (the kind that breaks ocean
# trenches) is low, and their width varies by BACK_ARC_WIDTH_SPREAD with a second field.
BACK_ARC_TARGET_M = 3500.0
BACK_ARC_BEHIND_M = (250e3, 350e3, 550e3, 800e3)
BACK_ARC_CLOSING_M_YR = (0.01, 0.05)
BACK_ARC_COAST_M = (150e3, 300e3)
BACK_ARC_SEGMENTS = (-0.2, 0.3)
BACK_ARC_SEGMENT_FREQUENCY = 20.0
BACK_ARC_WIDTH_SPREAD = 0.5
BACK_ARC_WIDTH_FREQUENCY = 30.0


def _smoothstep(x: F64, a: float | F64, b: float | F64) -> F64:
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def weighted_quantile(values: F64, weights: F64, q: float) -> float:
    """The value below which a share ``q`` of the weight lies (NaN when empty)."""
    if not len(values):
        return float("nan")
    order = np.argsort(values, kind="stable")
    cumulative = np.cumsum(weights[order])
    at = min(int(np.searchsorted(cumulative, q * cumulative[-1])), len(values) - 1)
    return float(values[order][at])


def long_wave_field(mesh: SphereMesh, water: B, sea_seed: int) -> F64:
    """The long-wave field ``n`` with unit standard deviation at sea."""
    n = fbm3(mesh.xyz, sea_seed + 2201, LONG_WAVE_OCTAVES, LONG_WAVE_FREQUENCY)
    scale = float(np.std(n[water])) if water.any() else 0.0
    return n / scale if scale > 0 else n


def long_wave(
    mesh: SphereMesh, water: B, age_myr: F64, past_m: F64, weight: F64, n: F64
) -> F64:
    """Depth to add (m, positive deeper): ``weight sigma(age) A``.

    ``A`` is ``n`` less its area-weighted median over the far sea in each age band
    (interpolated in age between band middles; bands without far sea are skipped),
    with its deeper side halved.
    """
    far = water & (past_m >= FAR_SEA_M)
    edges = np.asarray(LONG_WAVE_AGE_BANDS_MYR, dtype=np.float64)
    middles, medians = [], []
    for low, high in pairwise(edges):
        band = far & (age_myr >= low) & (age_myr < high)
        if band.any():
            middles.append(0.5 * (low + high))
            medians.append(weighted_quantile(n[band], mesh.area_m2[band], 0.5))
    centred = n - np.interp(age_myr, middles, medians) if middles else n
    anomaly = np.where(centred < 0, centred, LONG_WAVE_DEEP_SIDE * centred)
    sigma = LONG_WAVE_YOUNG_M + (LONG_WAVE_OLD_M - LONG_WAVE_YOUNG_M) * (
        1 - np.exp(-age_myr / LONG_WAVE_AGE_MYR)
    )
    return np.where(water, weight * sigma * anomaly, 0.0)


@dataclass(frozen=True, slots=True)
class PlateauHalf:
    """One half of a ridge-born plateau province.

    ``centre`` is a unit vector; ``side`` the sign of ``RidgeFrame.across_m`` on the side
    of its ridge axis it stands on, ``pair`` its ridge pair; ``conjugate`` whether it is
    the half mirrored across the axis; ``nodes`` the nodes it lifts.
    """

    centre: F64
    side: float
    pair: float
    province: int
    conjugate: bool
    nodes: I64


# (isochron offset, flow offset towards the axis, radius at half height, own aspect,
# turn, height share, profile power), in metres and radians.
type Massif = tuple[float, float, float, float, float, float, float]


def plateau_massifs(
    rng: np.random.Generator, radius_m: float, count: int, aspect: float, flow_max: float
) -> list[Massif]:
    """A half's massifs, the largest first at its centre; none nearer the axis than
    ``flow_max`` less 1.2 of its radius."""
    share = np.sort(np.exp(rng.normal(0.0, PLATEAU_MASSIF_SIGMA, count)))[::-1]
    sizes = radius_m * np.sqrt(PLATEAU_OVERLAP * share / share.sum())
    massifs: list[Massif] = []
    for size in map(float, sizes):
        own = float(np.exp(rng.uniform(*np.log(PLATEAU_MASSIF_ASPECT))))
        turn, power = rng.uniform(0.0, np.pi), rng.uniform(*PLATEAU_POWER)
        if not massifs:
            flow = min(0.0, flow_max - 1.2 * size)
            massifs.append((0.0, flow, size, own, turn, 1.0, power))
            continue
        parent = massifs[int(rng.integers(len(massifs)))]
        heading = rng.uniform(0.0, 2 * np.pi)
        step = rng.uniform(*PLATEAU_STEP) * (parent[2] + size)
        iso = parent[0] + step * np.cos(heading) * np.sqrt(aspect)
        flow = min(parent[1] + step * np.sin(heading) / np.sqrt(aspect), flow_max - 1.2 * size)
        massifs.append((iso, flow, size, own, turn, rng.uniform(*PLATEAU_LOW), power))
    return massifs


def rotate_about(v: F64, axis: F64, angle: float) -> F64:
    """``v`` turned by ``angle`` about the unit ``axis`` (right-handed)."""
    c, s = np.cos(angle), np.sin(angle)
    return v * c + np.cross(axis, v) * s + axis * float(axis @ v) * (1 - c)


def plateau_half_lift(
    unit: F64,
    tree: KDTree,
    radius_m: float,
    water: B,
    depth: F64,
    frame: RidgeFrame,
    half: tuple[F64, F64, float, float, float],
    massifs: list[Massif],
    top: float,
    tapers: F64,
    sea_seed: int,
    fade_m: float,
    relief_m: float = PLATEAU_RELIEF_M,
) -> tuple[I64, F64, F64]:
    """The nodes a half lifts, by how much (m, up) and its weight there (0..1, the largest
    massif profile). ``half`` is its centre, its pair's pole, the sign that turns the
    pole's rotation towards the axis, its side and pair; ``tapers`` each massif's
    deepening towards the axis; ``relief_m`` the rms of its top's relief.

    A massif's coordinates are along the isochron (the colatitude about the pole) and
    along the flow (the rotation about it). The half takes no node of its own pair on the
    other side (the sign of ``across_m``), and fades to nothing over ``fade_m`` towards the
    nearest such node within its reach.
    """
    centre, pole, towards, side, pair = half
    reach = max(
        np.hypot(m[0], m[1]) + PLATEAU_REACH * m[2] * max(np.sqrt(m[3]), 1 / np.sqrt(m[3]))
        for m in massifs
    ) / radius_m
    idx = np.asarray(
        tree.query_ball_point(centre, 2 * np.sin(min(reach, np.pi) / 2)), dtype=np.int64
    )
    idx = idx[water[idx]]
    beyond = (frame.pair[idx] == pair) & (frame.across_m[idx] * side < 0)
    other, idx = idx[beyond], idx[~beyond]
    points = unit[idx]
    colatitude = float(np.arccos(np.clip(centre @ pole, -1, 1)))
    e1 = centre - (centre @ pole) * pole
    e1 /= max(float(np.linalg.norm(e1)), 1e-12)
    e2 = np.cross(pole, e1)
    iso = (np.arccos(np.clip(points @ pole, -1, 1)) - colatitude) * radius_m
    flow = towards * np.arctan2(points @ e2, points @ e1) * radius_m * max(
        np.sin(colatitude), 0.2
    )
    lobes = 1 + PLATEAU_LOBES * fbm3(points, sea_seed + 5, 2, radius_m / 150e3, 0.4)
    # fbm3's rms is about 0.35.
    relief = np.zeros(len(idx))
    if relief_m:
        relief = relief_m / 0.35 * fbm3(points, sea_seed + 7, 3, radius_m / 80e3, 0.5)
    lift = np.zeros(len(idx))
    weight = np.zeros(len(idx))
    for (along, across, size, aspect, turn, height, power), most in zip(
        massifs, tapers, strict=True
    ):
        x, y = iso - along, flow - across
        u = np.cos(turn) * x + np.sin(turn) * y
        v = np.cos(turn) * y - np.sin(turn) * x
        rho = np.hypot(u / (size * np.sqrt(aspect)), v * np.sqrt(aspect) / size) * lobes
        w = np.exp(-np.log(2) * rho**power)
        taper = most * 0.5 * (1 + np.clip(y / size, -1, 1))
        goal = top + (1 - height) * PLATEAU_LOW_M + taper + relief
        lift = np.maximum(lift, w * np.maximum(depth[idx] - goal, 0.0))
        weight = np.maximum(weight, w)
    if len(other) and len(idx):
        # Chord distance; at these lengths it is the arc within 0.1 %.
        apart = KDTree(unit[other]).query(points)[0] * radius_m
        fade = _smoothstep(apart, 0.0, fade_m)
        lift, weight = lift * fade, weight * fade
    return idx, lift, weight


def towards_axis(
    tree: KDTree, frame: RidgeFrame, centre: F64, pole: F64, scale: float
) -> float:
    """Which way the rotation about ``pole`` runs from ``centre`` towards the axis (+1 or
    -1): the nearer of two steps of PLATEAU_PROBE_M either way (far longer than a
    segment's offset). ``scale`` turns metres along the flow into angle about the pole."""
    ahead, behind = (
        int(tree.query(rotate_about(centre, pole, s * PLATEAU_PROBE_M / scale))[1])
        for s in (1.0, -1.0)
    )
    return 1.0 if abs(frame.across_m[ahead]) < abs(frame.across_m[behind]) else -1.0


def _axis_crossing(
    tree: KDTree, frame: RidgeFrame, half: tuple[F64, F64, float, float, float],
    scale: float, step_m: float,
) -> float | None:
    """The signed angle about the pole from a half's centre to where its flow line crosses
    its own pair's axis (``half`` as for ``plateau_half_lift``), midway between the last
    sample on its side and the first on the other; None when the walk meets another pair or a
    seam (a sign change away from the axis) first, or finds no crossing within
    PLATEAU_WALK_MAX_M. ``scale`` turns metres along the flow into angle about the pole."""
    centre, pole, towards, side, pair = half
    # The first sample is the centre itself, so the one before a crossing always exists.
    angles = towards * step_m / scale * np.arange(int(PLATEAU_WALK_MAX_M / step_m) + 1)
    c, s = np.cos(angles)[:, None], np.sin(angles)[:, None]
    points = centre * c + np.cross(pole, centre) * s + pole * float(pole @ centre) * (1 - c)
    near = np.asarray(tree.query(points)[1], dtype=np.int64)
    elsewhere = frame.pair[near] != pair
    stop = np.flatnonzero(elsewhere | (frame.across_m[near] * side < 0))
    if not len(stop) or elsewhere[stop[0]] or stop[0] == 0:
        return None
    either = np.abs(frame.across_m[near[stop[0] - 1 : stop[0] + 1]])
    if either.max() > 2 * TRANSFORM_OFFSET_M + step_m:
        return None
    return float((stop[0] - 0.5) * towards * step_m / scale)


def ocean_plateaus(
    mesh: SphereMesh,
    water: B,
    depth: F64,
    frame: RidgeFrame | None,
    coast_m: F64,
    kept: F64,
    sea_seed: int,
) -> tuple[F64, tuple[PlateauHalf, ...]]:
    """The floor with ridge-born plateaus (none without a ridge frame), and their halves.

    Their number is PLATEAU_PER_M2 times the area of the eligible sea (floor
    PLATEAU_AGE_MYR old over PLATEAU_COAST_M from land), its fraction rounded up by a
    draw. Each province is the first of its draws (a random point on the sphere) whose
    nearest node is eligible; that node gives its pole, pair and side. The floor is lifted
    by the largest lift of all halves, scaled by ``kept``; it is never deepened.
    """
    nothing: tuple[PlateauHalf, ...] = ()
    if frame is None:
        return depth.copy(), nothing
    age = frame.age_myr
    eligible = (
        water & (coast_m > PLATEAU_COAST_M)
        & (age >= PLATEAU_AGE_MYR[0]) & (age < PLATEAU_AGE_MYR[1])
    )
    expected = PLATEAU_PER_M2 * float(mesh.area_m2[eligible].sum())
    count = int(expected) + int(
        np.random.default_rng([sea_seed, PLATEAU_STREAM]).random() < expected % 1
    )
    if not count:
        return depth.copy(), nothing
    unit = mesh.xyz / np.linalg.norm(mesh.xyz, axis=1)[:, None]
    tree = KDTree(unit)
    radius = mesh.radius_m
    spacing = float(np.sqrt(mesh.area_m2.mean()))
    fade = max(PLATEAU_FADE_M, PLATEAU_FADE_NODES * spacing)
    walk = max(PLATEAU_WALK_STEP_M, spacing)
    lift = np.zeros(mesh.size)
    halves: list[PlateauHalf] = []
    province = 0
    for draw in range(PLATEAU_MAX_DRAWS):
        if province == count:
            break
        rng = np.random.default_rng([sea_seed, PLATEAU_STREAM, draw])
        centre = rng.standard_normal(3)
        centre /= np.linalg.norm(centre)
        i = int(tree.query(centre)[1])
        if not eligible[i]:
            continue
        pole, pair = frame.pole[i], float(frame.pair[i])
        side = 1.0 if frame.across_m[i] >= 0 else -1.0
        size = float(np.exp(rng.uniform(*np.log(PLATEAU_RADIUS_M))))
        top = rng.uniform(*PLATEAU_TOP_M)
        count_massifs = int(rng.integers(PLATEAU_MASSIFS[0], PLATEAU_MASSIFS[1] + 1))
        conjugate = rng.random() < PLATEAU_CONJUGATE
        shrink = np.sqrt(rng.uniform(*PLATEAU_CONJUGATE_SIZE))
        aspect = float(np.exp(rng.uniform(*np.log(PLATEAU_ASPECT))))
        gap = abs(float(frame.across_m[i]))
        massifs = plateau_massifs(
            rng, size, count_massifs, aspect, max(gap - PLATEAU_AXIS_GAP_M, 0.0)
        )
        # Every value of the province is drawn before the mesh is read again, so a
        # conjugate one mesh keeps and another refuses changes nothing else.
        deeper = top + rng.uniform(0.0, PLATEAU_CONJUGATE_DEEPER_M)
        tapers = rng.uniform(*PLATEAU_TAPER_M, (2, count_massifs))
        scale = radius * max(np.sqrt(max(1 - float(centre @ pole) ** 2, 0.0)), 0.2)
        towards = towards_axis(tree, frame, centre, pole, scale)
        first = (centre, pole, towards, side, pair)
        plan = [(first, massifs, top, tapers[0], False)]
        # The conjugate is the centre turned past the axis crossing by as much again.
        crossing = _axis_crossing(tree, frame, first, scale, walk) if conjugate else None
        if crossing is not None:
            mirror = rotate_about(centre, pole, 2 * crossing)
            j = int(tree.query(mirror)[1])
            if (
                water[j] and coast_m[j] > PLATEAU_COAST_M and frame.pair[j] == pair
                and frame.across_m[j] * side < 0
            ):
                small = [(m[0], m[1] * shrink, m[2] * shrink, *m[3:]) for m in massifs]
                plan.append(((mirror, pole, -towards, -side, pair), small, deeper, tapers[1], True))
        for half, parts, height, taper, mirrored in plan:
            idx, up, _ = plateau_half_lift(
                unit, tree, radius, water, depth, frame, half, parts, height, taper, sea_seed,
                fade,
            )
            lift[idx] = np.maximum(lift[idx], up)
            halves.append(PlateauHalf(half[0], half[3], pair, province, mirrored, idx[up > 0]))
        province += 1
    return depth - kept * lift, tuple(halves)


def mesh_components(mesh: SphereMesh, mask: B) -> I64:
    """Connected parts of ``mask`` on the mesh graph: a label per node, -1 outside it."""
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    keep = mask[src] & mask[mesh.nbr]
    graph = coo_matrix(
        (np.ones(int(keep.sum())), (src[keep], mesh.nbr[keep])), shape=(mesh.size, mesh.size)
    )
    _, label = connected_components(graph, directed=False)
    return np.where(mask, label, -1).astype(np.int64)


def enclosed_seas(mesh: SphereMesh, water: B, coast_m: F64) -> tuple[F64, I64]:
    """0..1 weight of seas behind openings narrower than ENCLOSED_OPENING_M, and which
    sea each node belongs to (-1 for none).

    Interiors are sea farther than half the opening from land; those in connected
    parts (on the mesh graph) other than the largest are enclosed. Every sea node
    whose nearest interior node is enclosed joins its sea, and the weight rises from
    0 at the sea's water edge (its openings) to 1 over ENCLOSED_RAMP_M of great-circle
    distance.
    """
    nothing = np.zeros(mesh.size), np.full(mesh.size, -1, dtype=np.int64)
    core = water & (coast_m > ENCLOSED_OPENING_M / 2)
    if not core.any():
        return nothing
    component = mesh_components(mesh, core)
    sizes = np.bincount(component[core], mesh.area_m2[core], int(component.max()) + 1)
    main = int(np.argmax(sizes))
    unit = mesh.xyz / np.linalg.norm(mesh.xyz, axis=1)[:, None]
    interior = np.flatnonzero(core)
    _, nearest = KDTree(unit[interior]).query(unit)
    sea = component[interior[nearest]]
    inner = water & (sea != main)
    outside = np.flatnonzero(water & ~inner)
    if not inner.any() or not len(outside):
        return nothing
    chord, _ = KDTree(unit[outside]).query(unit)
    distance = 2 * mesh.radius_m * np.arcsin(np.clip(chord / 2, 0, 1))
    weight = np.where(inner, _smoothstep(distance, 0.0, ENCLOSED_RAMP_M), 0.0)
    return weight, np.where(inner, sea, -1).astype(np.int64)


def ocean_trench_gate(
    mesh: SphereMesh, plates: Tectonics, coast_m: F64, seed: int
) -> tuple[F64, F64]:
    """Where an ocean-ocean trench stands (Marianas, Tonga), and how deep it runs.

    The presence (0..1) is closing boundaries away from land, broken into segments at
    fracture zones and subducting ridges (none where the nearest boundary changes); the
    strength (0.55..1) makes the trench deeper and shallower along strike. The trench
    takes their product; its island arc stands where the trench does, so it takes the
    presence alone, and its height does not follow the trench's depth. Its noise fields
    use the forcing ``seed``."""
    closing = _smoothstep(plates.convergence, 0.01, 0.05) * _smoothstep(coast_m, 150e3, 400e3)
    segments = plates.side * _smoothstep(fbm3(mesh.xyz, seed + 1402, 3, 10.0), -0.35, 0.05)
    strength = 0.55 + 0.45 * _smoothstep(fbm3(mesh.xyz, seed + 1403, 3, 6.0), -0.4, 0.4)
    return closing * segments, strength


def back_arc_weight(
    mesh: SphereMesh, water: B, coast_m: F64, plates: Tectonics, sea_seed: int
) -> tuple[F64, F64]:
    """0..1 weight of back-arc basins behind closing boundaries, on the overriding side,
    and the distance behind the boundary (m) of their far edge, where the weight starts
    to fall.

    Basins end along strike where the segment field is low (and where the nearest
    boundary changes); their far edge lies nearer or farther with the width field.
    """
    behind = -plates.across_m
    a, b, c, d = BACK_ARC_BEHIND_M
    width = np.clip(
        1 + BACK_ARC_WIDTH_SPREAD * fbm3(mesh.xyz, sea_seed + 4, 3, BACK_ARC_WIDTH_FREQUENCY),
        0.4,
        1.6,
    )
    far = b + (c - b) * width
    segments = plates.side * _smoothstep(
        fbm3(mesh.xyz, sea_seed + 3, 3, BACK_ARC_SEGMENT_FREQUENCY), *BACK_ARC_SEGMENTS
    )
    w = (
        _smoothstep(plates.convergence, *BACK_ARC_CLOSING_M_YR)
        * _smoothstep(behind, a, b)
        * (1 - _smoothstep(behind, far, far + (d - c)))
        * _smoothstep(coast_m, *BACK_ARC_COAST_M)
        * segments
    )
    return np.where(water, w, 0.0), far


def back_arc_basins(
    mesh: SphereMesh, water: B, coast_m: F64, plates: Tectonics, sea_seed: int
) -> tuple[F64, I64]:
    """The back-arc basins' weight (``back_arc_weight``) and which basin each node belongs
    to (-1 for none)."""
    w, _ = back_arc_weight(mesh, water, coast_m, plates, sea_seed)
    # Basins are the parts where the weight passes one half; their fading edges join
    # the nearest of them through the weighted floor.
    core = mesh_components(mesh, w > 0.5)
    seeds = np.flatnonzero(core >= 0)
    if not len(seeds):
        return w, mesh_components(mesh, w > 0)
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    length = np.where((w[src] > 0) & (w[mesh.nbr] > 0), mesh.length_m, np.inf)
    _, label = multi_source_nearest(seeds, core[seeds], mesh.ptr, mesh.nbr, length)
    return w, np.where(w > 0, label, -1).astype(np.int64)


def lift_basins(depth: F64, weight: F64, basin: I64, target_m: float, area_m2: F64) -> F64:
    """``depth - w max(depth - (T + k (depth - M)), 0)``, ``M`` each basin's median where
    its ``w`` is 1 (or where it has any weight, when nowhere full).

    Lifts the floor towards ``target_m`` keeping BASIN_RELIEF_KEPT ``k`` of its relief
    about the basin's own median; it never deepens it.
    """
    median = np.zeros(len(depth))
    for label in np.unique(basin[(basin >= 0) & (weight > 0)]):
        nodes = (basin == label) & (weight > 0)
        full = nodes & (weight > 0.99)
        pick = full if full.any() else nodes
        median[nodes] = weighted_quantile(depth[pick], area_m2[pick], 0.5)
    goal = target_m + BASIN_RELIEF_KEPT * (depth - median)
    return depth - weight * np.maximum(depth - goal, 0.0)
