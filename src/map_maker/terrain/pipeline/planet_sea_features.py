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

from itertools import pairwise

import numpy as np
from numpy.typing import NDArray
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import KDTree

from map_maker.terrain.pipeline.planet_kernels import multi_source_nearest
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, fibonacci_nodes
from map_maker.terrain.pipeline.planet_noise import fbm3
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
# so that it does not move the curve's medians. Its amplitudes were fitted by least
# squares over every age band's p10, p50 and p90 against Earth's depth by age on the
# plate-frame prototype.
LONG_WAVE_FREQUENCY = 6.0
LONG_WAVE_OCTAVES = 3
LONG_WAVE_YOUNG_M = 200.0
LONG_WAVE_OLD_M = 800.0
LONG_WAVE_AGE_MYR = 40.0
LONG_WAVE_DEEP_SIDE = 0.5
LONG_WAVE_AGE_BANDS_MYR = (
    0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 120, 140, 160, 180, 200
)
# Ocean plateaus stand for the ground Earth's far sea holds without an age (3.9 % at a
# median of 2.6 km): plateaus on old floor far from land until PLATEAU_SHARE of the sea is
# raised by more than PLATEAU_RAISED_M. Their centres are random points on the sphere,
# kept where the nearest node is eligible, so every mesh places the same plateaus. Each
# has a size R in PLATEAU_RADIUS_M and a top in PLATEAU_TOP_M, and is a chain of
# PLATEAU_MASSIFS massifs, as Earth's are (Shatsky's three, Kerguelen's banks):
# - the first is an ellipse of R sqrt(q) by R / sqrt(q), q in PLATEAU_ELONGATION, on a
#   random heading;
# - each further one is PLATEAU_MASSIF_SIZE of the one before and PLATEAU_MASSIF_HEIGHT as
#   high, PLATEAU_MASSIF_STEP of their summed half-lengths farther along a heading that
#   turns by up to PLATEAU_MASSIF_TURN radians.
# A massif has full weight within PLATEAU_CORE of the way to its edge and none past
# PLATEAU_RIM; massifs join as 1 - prod(1 - weight), so two of them meet in a saddle. Edges
# wander: the way to an edge is stretched by exp of two noise fields (PLATEAU_EDGE_WARP
# times fields of PLATEAU_EDGE_FREQUENCY, features of about 430 and 130 km on a 6,000 km
# planet), within exp(+-PLATEAU_WARP_LIMIT). Earth's plateaus measured on ETOPO 2022
# (Ontong Java, Kerguelen, Shatsky, Manihiki, Hikurangi, Agulhas, the Mid-Pacific
# Mountains, the Beata Rise) have an outline of 0.4-0.8 of its convex hull (median 0.54),
# a flank of 20-190 km between 20 and 80 % of the rise (median 90 km), and 0.6-2.2 km
# between the 10th and 90th percentile of depth on top (median 1.6 km). A plateau lifts
# the floor by its median's height above the top, so the top keeps the floor's relief
# (PLATEAU_RELIEF_KEPT) within PLATEAU_RELIEF_LIMIT_M of its median, about half Earth's
# widest spread, so that a trench or deep beside a plateau does not carry onto its top;
# a third field (PLATEAU_ROUGH_FREQUENCY) roughens it by up to PLATEAU_ROUGH_M.
PLATEAU_SHARE = 0.01
PLATEAU_MIN_AGE_MYR = 50.0
PLATEAU_MIN_COAST_M = 600e3
PLATEAU_RADIUS_M = (250e3, 500e3)
PLATEAU_TOP_M = (1800.0, 3000.0)
PLATEAU_MASSIFS = (1, 4)
PLATEAU_ELONGATION = (1.2, 2.2)
PLATEAU_MASSIF_SIZE = (0.55, 0.85)
PLATEAU_MASSIF_HEIGHT = (0.7, 1.0)
PLATEAU_MASSIF_STEP = (0.6, 1.0)
PLATEAU_MASSIF_TURN = 0.5
PLATEAU_CORE = 0.3
PLATEAU_RIM = 1.15
PLATEAU_EDGE_WARP = (1.2, 0.2)
PLATEAU_EDGE_FREQUENCY = (14.0, 45.0)
PLATEAU_WARP_LIMIT = 0.9
PLATEAU_ROUGH_M = 800.0
PLATEAU_ROUGH_FREQUENCY = 25.0
PLATEAU_RELIEF_KEPT = 1.0
PLATEAU_RELIEF_LIMIT_M = 1000.0
PLATEAU_RAISED_M = 100.0
MAX_PLATEAUS = 200
MAX_CENTRE_DRAWS = 10_000
# The share of sea raised is counted on a fixed set of points (a Fibonacci lattice of
# PLATEAU_SAMPLES on the sphere, each taking its nearest node's floor), so every mesh
# stops after the same plateau.
PLATEAU_SAMPLES = 200_000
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


type Massif = tuple[float, float, float, float, float, float]


def _massifs(rng: np.random.Generator, size: float) -> list[Massif]:
    """A plateau's massifs: (x, y, half-length, half-width, heading, height) each, in
    metres and radians on the plane tangent at the plateau's centre."""
    elongation = rng.uniform(*PLATEAU_ELONGATION)
    a, b = size * np.sqrt(elongation), size / np.sqrt(elongation)
    massifs: list[Massif] = [(0.0, 0.0, a, b, 0.0, 1.0)]
    x = y = heading = 0.0
    height = 1.0
    way = 1.0 if rng.random() < 0.5 else -1.0
    for _ in range(int(rng.integers(PLATEAU_MASSIFS[0], PLATEAU_MASSIFS[1] + 1)) - 1):
        share = rng.uniform(*PLATEAU_MASSIF_SIZE)
        heading += rng.uniform(-PLATEAU_MASSIF_TURN, PLATEAU_MASSIF_TURN)
        step = rng.uniform(*PLATEAU_MASSIF_STEP) * (1 + share) * a
        x += way * step * np.cos(heading)
        y += way * step * np.sin(heading)
        height *= rng.uniform(*PLATEAU_MASSIF_HEIGHT)
        a, b = share * a, share * b
        massifs.append((x, y, a, b, heading, height))
    return massifs


def _plateau_weight(
    points: F64, centre: F64, east: F64, radius_m: float, massifs: list[Massif], stretch: F64
) -> F64:
    """0..1 weight of a plateau at unit ``points``: its massifs joined as 1 - prod(1 - w).

    ``east`` is a unit tangent at ``centre``; points are laid on the tangent plane by
    their great-circle distance and bearing. ``stretch`` scales the way to every edge.
    """
    cosine = np.clip(points @ centre, -1, 1)
    tangent = points - cosine[:, None] * centre
    scale = np.arccos(cosine) * radius_m / np.maximum(np.linalg.norm(tangent, axis=1), 1e-12)
    x, y = scale * (tangent @ east), scale * (tangent @ np.cross(centre, east))
    gap = np.ones(len(points))
    for cx, cy, a, b, heading, height in massifs:
        dx, dy = x - cx, y - cy
        along = dx * np.cos(heading) + dy * np.sin(heading)
        across = dy * np.cos(heading) - dx * np.sin(heading)
        edge = np.hypot(along / a, across / b) * stretch
        gap *= 1 - height * (1 - _smoothstep(edge, PLATEAU_CORE, PLATEAU_RIM))
    return 1 - gap


def _edge_stretch(points: F64, sea_seed: int) -> F64:
    """How far the way to a plateau's edge is stretched at unit ``points``."""
    warp = np.zeros(len(points))
    for k, (amount, frequency) in enumerate(
        zip(PLATEAU_EDGE_WARP, PLATEAU_EDGE_FREQUENCY, strict=True)
    ):
        warp += amount * fbm3(points, sea_seed + 5 + k, 2, frequency)
    return np.exp(np.clip(warp, -PLATEAU_WARP_LIMIT, PLATEAU_WARP_LIMIT))


def _top_roughness(points: F64, sea_seed: int) -> F64:
    """Depth to add on a plateau's top at unit ``points`` (m, within PLATEAU_ROUGH_M)."""
    return PLATEAU_ROUGH_M * fbm3(points, sea_seed + 7, 2, PLATEAU_ROUGH_FREQUENCY)


def ocean_plateaus(
    mesh: SphereMesh,
    water: B,
    depth: F64,
    age_myr: F64,
    coast_m: F64,
    kept: F64,
    sea_seed: int,
) -> tuple[F64, B]:
    """The floor with ocean plateaus, and the nodes they raise by more than 100 m.

    A plateau's weight ``w`` joins its massifs' (1 in a massif's core, 0 past its warped
    rim); it lifts the floor towards ``top + rough + k (depth - M)``, ``M`` the floor's
    median where ``w`` passes one half and ``k`` PLATEAU_RELIEF_KEPT, never deepening
    it, scaled by ``kept``. Plateaus are added until PLATEAU_SHARE of the sea is raised by
    more than PLATEAU_RAISED_M, counted on a fixed lattice of points so that every mesh
    places the same plateaus; at most MAX_PLATEAUS.
    """
    out = depth.copy()
    raised = np.zeros(mesh.size, dtype=bool)
    eligible = water & (age_myr > PLATEAU_MIN_AGE_MYR) & (coast_m > PLATEAU_MIN_COAST_M)
    if not eligible.any():
        return out, raised
    unit = mesh.xyz / np.linalg.norm(mesh.xyz, axis=1)[:, None]
    tree = KDTree(unit)
    stretch = _edge_stretch(unit, sea_seed)
    rough = _top_roughness(unit, sea_seed)
    lattice = fibonacci_nodes(PLATEAU_SAMPLES, 0, jitter=0.0)
    lattice_tree = KDTree(lattice)
    lattice_node = np.asarray(tree.query(lattice)[1], dtype=np.int64)
    lattice_sea = water[lattice_node]
    lattice_stretch = _edge_stretch(lattice, sea_seed)
    lattice_rough = _top_roughness(lattice, sea_seed)
    lattice_raised = np.zeros(PLATEAU_SAMPLES, dtype=bool)
    sea_count = int(lattice_sea.sum())
    # The farthest a massif's weight reaches, in its half-lengths.
    rim = PLATEAU_RIM * np.exp(PLATEAU_WARP_LIMIT)
    draws = 0
    for _ in range(MAX_PLATEAUS):
        if lattice_raised.sum() >= PLATEAU_SHARE * sea_count:
            break
        # Each candidate draws its centre and shape from its own stream, so a candidate
        # that one mesh keeps and another refuses changes no other plateau.
        found: tuple[F64, np.random.Generator] | None = None
        for _ in range(MAX_CENTRE_DRAWS):
            stream = np.random.default_rng([sea_seed, 2, draws])
            draws += 1
            point = stream.standard_normal(3)
            point /= np.linalg.norm(point)
            if eligible[int(tree.query(point)[1])]:
                found = point, stream
                break
        if found is None:
            break
        centre, rng = found
        size = rng.uniform(*PLATEAU_RADIUS_M)
        top = rng.uniform(*PLATEAU_TOP_M)
        east = rng.standard_normal(3)
        east -= (east @ centre) * centre
        east /= np.linalg.norm(east)
        massifs = _massifs(rng, size)
        reach = max(float(np.hypot(m[0], m[1])) + rim * m[2] for m in massifs) / mesh.radius_m
        chord = 2 * np.sin(min(reach, np.pi) / 2)
        idx = np.asarray(tree.query_ball_point(centre, chord), dtype=np.int64)
        idx = idx[water[idx]]
        if not len(idx):
            continue
        w = _plateau_weight(unit[idx], centre, east, mesh.radius_m, massifs, stretch[idx])
        body = w > 0.5
        median = float(np.median(out[idx][body] if body.any() else out[idx]))

        # The share counted on the lattice, before the floor under it changes.
        near = np.asarray(lattice_tree.query_ball_point(centre, chord), dtype=np.int64)
        near = near[lattice_sea[near]]
        if len(near):
            wl = _plateau_weight(
                lattice[near], centre, east, mesh.radius_m, massifs, lattice_stretch[near]
            )
            at = lattice_node[near]
            gain = _plateau_lift(out[at], kept[at] * wl, top + lattice_rough[near], median)
            lattice_raised[near[gain > PLATEAU_RAISED_M]] = True
        lifted = out[idx] - _plateau_lift(out[idx], kept[idx] * w, top + rough[idx], median)
        raised[idx[lifted < out[idx] - PLATEAU_RAISED_M]] = True
        out[idx] = lifted
    return out, raised


def _plateau_lift(depth: F64, weight: F64, top: float | F64, median: float) -> F64:
    """How far a plateau lifts the floor: towards ``top`` plus the floor's relief about
    ``median`` (PLATEAU_RELIEF_KEPT of it, within PLATEAU_RELIEF_LIMIT_M), never deeper."""
    relief = np.clip(depth - median, -PLATEAU_RELIEF_LIMIT_M, PLATEAU_RELIEF_LIMIT_M)
    goal = top + PLATEAU_RELIEF_KEPT * relief
    return np.maximum(depth - goal, 0.0) * weight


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


def back_arc_basins(
    mesh: SphereMesh, water: B, coast_m: F64, plates: Tectonics, sea_seed: int
) -> tuple[F64, I64]:
    """0..1 weight of back-arc basins behind closing boundaries, on the overriding side,
    and which basin each node belongs to (-1 for none).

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
    w = np.where(water, w, 0.0)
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
