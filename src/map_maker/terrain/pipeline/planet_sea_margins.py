# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Continental margins by type and land-part size, and the coastal trench (ADR-0189, P2).

Each coast point gets a shelf width, a slope length and a rise length:
the passive and active medians blended by the margin type averaged over the coast points
within TYPE_ALONG_M (a ball, so it also takes coast across straits and narrow peninsulas), times
log-normal noise at coast-segment scale, scaled down for small land parts, which rise
from the abyss with an insular shelf and no sediment rise. The values spread offshore
from the nearest coast points, so they vary smoothly where the nearest coast point jumps.
Where the margins of several lands reach a sea node, the shallowest floor stands (an
island on a continent's shelf sits on the shelf): beside the margins of the nearest land
each node gets those of the land parts of at least each LAYER_AREA_M2, measured from
their own coast, and ``planet_sea_floor`` takes the shallowest. The minimum of continuous
floors is continuous, so no seam forms where the nearest coast changes from one land to
another.

The coastal trench lies off leading coasts on the side the land's plate moves to. It is
placed from an envelope of the land that keeps islands and narrow peninsulas and fills
bays, so it runs along strike rather than along every bay, and draws no ring round an
island. Its weight and distance carry on inside the envelope to the coast, so the
margin's inner wall (``planet_sea_floor.trench_relief``) has no edge there.

Distances between nodes are chords of the unit sphere times the radius (great-circle
lengths where they matter for placing the trench). Every noise field uses the forcing
seed. Medians follow Earth's margins measured on 12 km cells (ETOPO 2022, 100 km coast
segments); the noise, the island scaling and the envelope are judgement. Sources are in
``docs/research/sea-and-coast/2026-12-03-sea-floor-in-the-plate-frame.md``.
"""

from collections.abc import Iterator
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import KDTree

from map_maker.terrain.pipeline.planet_kernels import multi_source_distance
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, mesh_search
from map_maker.terrain.pipeline.planet_noise import fbm3
from map_maker.terrain.pipeline.planet_tectonics import Tectonics

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]
type B = NDArray[np.bool_]

# Margin lengths (km) on passive and active coasts: the shelf width and the slope's and
# rise's lengths of ``planet_sea_floor.margin_fall``. Earth's passive / active medians are
# shelf 31 / 12 km, slope to 3 km 75 / 56 km, rise 131 / 38 km on 100 km coast segments,
# and its median depth 0-500 km past the shelf edge by type; these model values are set
# by measuring the recombined planet both ways, so that its passive segments come to
# Earth's quartiles (the rise's median among them) and its passive depth by distance
# past the edge within 250 m of Earth's (ADR-0189, P2).
SHELF_KM = (45.0, 12.0)
SLOPE_KM = (75.0, 45.0)
RISE_KM = (300.0, 40.0)
# Log-normal spread: the shelf's segment and regional draws, the slope's and the rise's.
SHELF_SIGMA = (0.45, 0.95)
SLOPE_SIGMA = 0.7
RISE_SIGMA = 0.9
SHELF_RANGE_KM = (6.0, 300.0)
SLOPE_RANGE_KM = (12.0, 300.0)
RISE_RANGE_KM = (15.0, 1500.0)
# Along-coast scales: segment draws (Earth's slope correlates 0.31 at 200-400 km), the
# shelf's regional draw (Earth's shelf 0.46 at 400-800 km) and the radius of the ball of
# coast points the margin type is averaged over.
SEGMENT_M = 300e3
REGION_M = 2000e3
TYPE_ALONG_M = 150e3
# Offshore, a node takes the Gaussian-weighted mean of its SPREAD_NEAREST nearest coast
# points, weighted by their distance beyond the nearest over SPREAD_M[0] + SPREAD_M[1] x
# the nearest's distance.
SPREAD_M = (40e3, 0.35)
SPREAD_NEAREST = 24
# Small land parts: each length scales from this share of the continental value at
# PART_AREA_M2[0] to all of it at PART_AREA_M2[1] (log-smoothstep of the part's area).
PART_AREA_M2 = (1e10, 1e12)
PART_SHELF, PART_SLOPE, PART_RISE = 0.15, 0.5, 0.1
# Thresholds of land-part area (m²) for the margins of larger lands (shallowest stands).
LAYER_AREA_M2 = (1e10, 1e11, 1e12)
# Seeds on the forcing seed: segment draws + 7071 / 7081 / 7091, the regional shelf + 7072.
SEGMENT_SEEDS = (7071, 7081, 7091)
REGION_SEED = 7072
# The noise's spread is measured on this many points spread evenly over the sphere.
NOISE_SAMPLE = 100_000

# Coastal trench. The envelope is the land plus the nodes where more than ENV_SHARE of
# the ground within ENV_RADIUS_M is land; it lies about ENV_STRAIGHT_M off a straight
# coast, so the envelope distance plus that equals the coast distance there. The axis
# lies TRENCH_PAST_SHELF_M past the shelf edge on that distance; the trench is a
# Gaussian about it, narrower on the landward side, where it deepens the margin's wall.
TRENCH_DEPTH_M = 3500.0
TRENCH_PAST_SHELF_M = 110e3
TRENCH_HALF_WIDTH_M = 45e3
TRENCH_INNER_HALF_WIDTH_M = 25e3
TRENCH_REACH_M = 450e3
ENV_RADIUS_M = 100e3
ENV_SHARE = 0.06
ENV_STRAIGHT_M = 78e3
# Front: smoothstep of the cosine between the land plate's motion and the envelope's
# outward direction, averaged over the trench nodes within FRONT_BALL_M.
TRENCH_FRONT = (0.1, 0.5)
FRONT_BALL_M = 50e3


@dataclass(frozen=True, slots=True)
class LargerMargins:
    """The margins of the land parts of at least ``area_m2`` alone, at the sea nodes
    ``nodes`` where they differ from the previous layer's: shelf width, slope and rise
    lengths and the distance (m) to those parts' coast."""

    area_m2: float
    nodes: I64
    shelf_m: F64
    slope_m: F64
    rise_m: F64
    coast_m: F64


@dataclass(frozen=True, slots=True)
class Margins:
    """Per node (m, meaningful at sea): shelf width, slope and rise lengths, and
    the margin type (0 passive, 1 active) averaged over nearby coast and spread offshore,
    of the nearest land; ``larger`` holds the margins of larger lands, layer on layer by
    LAYER_AREA_M2 (``layers``)."""

    shelf_m: F64
    slope_m: F64
    rise_m: F64
    kind: F64
    larger: tuple[LargerMargins, ...] = ()

    def layers(self, coast_m: F64) -> Iterator[tuple[F64, F64, F64, F64]]:
        """Shelf width, slope and rise lengths and coast distance per node: first of the
        nearest land, then of each larger layer in turn (full arrays, made one at a time)."""
        shelf, slope, rise, coast = self.shelf_m, self.slope_m, self.rise_m, coast_m
        yield shelf, slope, rise, coast
        for layer in self.larger:
            shelf, slope, rise, coast = shelf.copy(), slope.copy(), rise.copy(), coast.copy()
            shelf[layer.nodes] = layer.shelf_m
            slope[layer.nodes] = layer.slope_m
            rise[layer.nodes] = layer.rise_m
            coast[layer.nodes] = layer.coast_m
            yield shelf, slope, rise, coast


def _smoothstep(x: F64, a: float, b: float) -> F64:
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _chord(distance_m: float, radius_m: float) -> float:
    return 2 * np.sin(distance_m / radius_m / 2)


def _arc(chord: F64, radius_m: float) -> F64:
    return 2 * radius_m * np.arcsin(np.clip(chord / 2, 0, 1))


def land_part_area(mesh: SphereMesh, land: B) -> F64:
    """Area (m²) of the land part, connected over mesh edges, each land node belongs to;
    0 at sea."""
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    keep = land[src] & land[mesh.nbr]
    graph = coo_matrix(
        (np.ones(int(keep.sum())), (src[keep], mesh.nbr[keep])), shape=(mesh.size, mesh.size)
    )
    _, part = connected_components(graph, directed=False)
    area = np.bincount(part[land], mesh.area_m2[land], int(part.max()) + 1)
    return np.where(land, area[part], 0.0)


def part_scale(area_m2: F64) -> tuple[F64, F64, F64]:
    """Shares of the continental shelf, slope and rise lengths for land parts of this area."""
    low, high = np.log10(PART_AREA_M2)
    t = _smoothstep(np.log10(np.maximum(area_m2, 1.0)), float(low), float(high))
    return (
        PART_SHELF + (1 - PART_SHELF) * t,
        PART_SLOPE + (1 - PART_SLOPE) * t,
        PART_RISE + (1 - PART_RISE) * t,
    )


def _sphere_sample(count: int) -> F64:
    """``count`` points spread evenly over the unit sphere (a Fibonacci lattice)."""
    i = np.arange(count) + 0.5
    z = 1 - 2 * i / count
    lon = np.pi * (1 + 5**0.5) * i
    r = np.sqrt(1 - z * z)
    return np.c_[r * np.cos(lon), r * np.sin(lon), z]


def sphere_noise(mesh: SphereMesh, points: I64, scale_m: float, seed: int) -> F64:
    """Smooth noise with features of ``scale_m`` at the nodes ``points``, in units of its
    spread over the whole sphere (a short coast alone would give a spread of almost 0),
    measured on a fixed sample of NOISE_SAMPLE points, so it does not depend on the mesh."""
    frequency = mesh.radius_m / scale_m
    spread = float(np.std(fbm3(_sphere_sample(NOISE_SAMPLE), seed, 2, frequency, 0.35)))
    return fbm3(mesh.xyz[points], seed, 2, frequency, 0.35) / max(spread, 1e-9)


def _by_type(kind: F64, medians_km: tuple[float, float], z: F64, sigma: float,
             range_km: tuple[float, float]) -> F64:
    """Log of a length (m): the passive and active medians blended in log by ``kind``,
    times exp(sigma z), clipped to the range."""
    passive, active = np.log(medians_km[0]), np.log(medians_km[1])
    km = np.clip(np.exp(passive + kind * (active - passive) + sigma * z), *range_km)
    return np.log(km * 1e3)


def coast_points(mesh: SphereMesh, water: B, coast_m: F64) -> I64:
    """Sea nodes within 1.3 mesh spacings of the coast."""
    return np.flatnonzero(water & (coast_m < 1.3 * mesh.spacing_m))


def _along_coast_mean(points: F64, values: F64, radius_m: float) -> F64:
    """Mean of ``values`` over the points within TYPE_ALONG_M (straight line) of each
    point, whichever coast they lie on."""
    pairs = KDTree(points).query_pairs(_chord(TYPE_ALONG_M, radius_m), output_type="ndarray")
    n = len(points)
    total = values + np.bincount(pairs[:, 0], values[pairs[:, 1]], n) + np.bincount(
        pairs[:, 1], values[pairs[:, 0]], n
    )
    count = 1 + np.bincount(pairs[:, 0], minlength=n) + np.bincount(pairs[:, 1], minlength=n)
    return total / count


def spread_from_coast(
    mesh: SphereMesh, nodes: I64, points: F64, values: F64, start_m: F64, part_m2: F64,
    chunk: int = 200_000,
) -> tuple[F64, F64, F64]:
    """Per node of ``nodes``: the Gaussian-weighted mean of the coast points' ``values``
    (points, m) about the nearest coast point, continuous where the nearest one jumps;
    the least distance through a point to the coast (the straight distance plus the
    point's own coast distance ``start_m``); and the smallest land part (``part_m2`` of
    the points) among the points used."""
    tree = KDTree(points)
    k = min(SPREAD_NEAREST, len(points))
    out = np.empty((len(nodes), values.shape[1]))
    through = np.empty(len(nodes))
    smallest = np.empty(len(nodes))
    for a in range(0, len(nodes), chunk):
        d, j = tree.query(mesh.xyz[nodes[a : a + chunk]], k=k, workers=-1)
        d = np.asarray(d, dtype=np.float64).reshape(-1, k) * mesh.radius_m
        j = np.asarray(j, dtype=np.int64).reshape(-1, k)
        reach = SPREAD_M[0] + SPREAD_M[1] * d[:, :1]
        w = np.exp(-(((d - d[:, :1]) / reach) ** 2))
        out[a : a + chunk] = np.einsum("nk,nkm->nm", w, values[j]) / w.sum(axis=1)[:, None]
        through[a : a + chunk] = (d + start_m[j]).min(axis=1)
        smallest[a : a + chunk] = part_m2[j].min(axis=1)
    return out, through, smallest


def continental_margins(
    mesh: SphereMesh, water: B, coast_m: F64, active: F64, seed: int,
    part_m2: F64 | None = None,
) -> Margins:
    """Shelf width, slope and rise lengths and the margin type at every sea node.

    ``active`` is the margin weight of the coastal ranges (0..1) and ``seed`` the forcing
    seed; ``part_m2`` is ``land_part_area`` when the caller has it. Without a coast every
    sea node gets the passive medians.
    """
    n = mesh.size
    land = ~water
    cp = coast_points(mesh, water, coast_m)
    if not len(cp) or not land.any():
        return Margins(
            np.full(n, SHELF_KM[0] * 1e3), np.full(n, SLOPE_KM[0] * 1e3),
            np.full(n, RISE_KM[0] * 1e3), np.zeros(n),
        )
    radius = mesh.radius_m
    pc = mesh.xyz[cp]
    segment = [sphere_noise(mesh, cp, SEGMENT_M, seed + s) for s in SEGMENT_SEEDS]
    region = sphere_noise(mesh, cp, REGION_M, seed + REGION_SEED)
    kind = _along_coast_mean(pc, np.clip(active[cp], 0, 1), radius)
    # The land part each coast point faces: its nearest land node's.
    li = np.flatnonzero(land)
    nearest = li[np.asarray(KDTree(mesh.xyz[li]).query(pc, workers=-1)[1], dtype=np.int64)]
    if part_m2 is None:
        part_m2 = land_part_area(mesh, land)
    shelf_part, slope_part, rise_part = part_scale(part_m2[nearest])
    values = np.c_[
        _by_type(kind, SHELF_KM, SHELF_SIGMA[0] * segment[0] + SHELF_SIGMA[1] * region, 1.0,
                 SHELF_RANGE_KM) + np.log(shelf_part),
        _by_type(kind, SLOPE_KM, segment[1], SLOPE_SIGMA, SLOPE_RANGE_KM) + np.log(slope_part),
        _by_type(kind, RISE_KM, segment[2], RISE_SIGMA, RISE_RANGE_KM) + np.log(rise_part),
        kind,
    ]
    sea = np.flatnonzero(water)
    part = part_m2[nearest]
    start = coast_m[cp]
    spread, through, smallest = spread_from_coast(mesh, sea, pc, values, start, part)
    # Land keeps the passive medians; nothing reads them there.
    passive = np.log(np.array([SHELF_KM[0], SLOPE_KM[0], RISE_KM[0]]) * 1e3)
    out = np.tile(np.r_[passive, 0.0], (n, 1))
    out[sea] = spread
    # The margins of larger lands, where a smaller part is among the points used. Their
    # coast distance is the mesh's plus how much farther their coast is than the nearest,
    # so it is the mesh's where the two layers use the same points.
    larger: list[LargerMargins] = []
    nearest_through = through
    for area in LAYER_AREA_M2:
        keep = part >= area
        redo = np.flatnonzero(smallest < area)
        if not keep.any() or not len(redo):
            continue
        v, t, s = spread_from_coast(mesh, sea[redo], pc[keep], values[keep], start[keep],
                                    part[keep])
        smallest[redo] = s
        coast = coast_m[sea[redo]] + np.maximum(t - nearest_through[redo], 0.0)
        larger.append(LargerMargins(
            area, sea[redo], np.exp(v[:, 0]), np.exp(v[:, 1]), np.exp(v[:, 2]), coast
        ))
    return Margins(
        np.exp(out[:, 0]), np.exp(out[:, 1]), np.exp(out[:, 2]), out[:, 3], tuple(larger)
    )


@dataclass(frozen=True, slots=True)
class Trench:
    """The coastal trench per node: its weight (0..1, the margin type x the front) and
    the distance past its axis (m, negative landward; infinite where none can stand)."""

    weight: F64
    offset_m: F64

    def depth_m(self) -> F64:
        """Depth (m) of the trench below what lies about it: TRENCH_DEPTH_M x the weight,
        a Gaussian of the offset, TRENCH_INNER_HALF_WIDTH_M wide landward of the axis and
        TRENCH_HALF_WIDTH_M seaward."""
        half = np.where(self.offset_m < 0, TRENCH_INNER_HALF_WIDTH_M, TRENCH_HALF_WIDTH_M)
        return TRENCH_DEPTH_M * self.weight * np.exp(-((self.offset_m / half) ** 2))


def trench_front(
    mesh: SphereMesh, water: B, coast_m: F64, plates: Tectonics, part_m2: F64 | None = None
) -> tuple[F64, F64]:
    """Front factor (0..1) and trench distance (m) per node.

    Off the land's envelope the trench distance is the distance to the envelope plus an
    offset: ENV_STRAIGHT_M, so that it equals the coast distance off a straight coast,
    shrinking with the size of land parts smaller than PART_AREA_M2[1] to none at
    PART_AREA_M2[0]. The offset is the least, over the envelope's nodes, of the path
    along mesh edges plus that node's offset, less the plain path: equal to the nearest
    land's offset where one land governs, and continuous where the nearest land changes.
    Inside the envelope the distance is the offset less the distance to the envelope's
    edge, so it runs on to the coast without a step. The front is 1 where the land plate
    moves towards the node across the envelope and 0 behind the land or along it, as the
    mean over the trench nodes within FRONT_BALL_M, so it has no step where the nearest
    land or its plate changes.
    """
    n = mesh.size
    land = ~water
    front = np.zeros(n)
    if not land.any() or not water.any():
        return front, np.full(n, np.inf)
    radius, xyz = mesh.radius_m, mesh.xyz
    # Land is in the envelope; sea farther than ENV_RADIUS_M from land has none within it
    # (the mesh's coast distance runs up to a few percent over the straight one).
    near = np.flatnonzero(water & (coast_m < 1.2 * ENV_RADIUS_M))
    li = np.flatnonzero(land)
    land_tree = KDTree(xyz[li])
    r = _chord(ENV_RADIUS_M, radius)
    on_land = np.asarray(land_tree.query_ball_point(xyz[near], r, return_length=True, workers=-1))
    around = np.asarray(
        mesh_search(mesh)[0].query_ball_point(xyz[near], r, return_length=True, workers=-1)
    )
    envelope = np.zeros(n, dtype=bool)
    envelope[near] = on_land > ENV_SHARE * around
    envelope |= land
    ei = np.flatnonzero(envelope)
    # The envelope lies within ENV_RADIUS_M of land, so beyond that past TRENCH_REACH_M
    # no node is within reach; they keep an infinite distance. Every sea node of the
    # envelope lies within reach. The land part a node faces is its nearest land node's.
    reach = np.flatnonzero(water & (coast_m < 1.2 * (TRENCH_REACH_M + ENV_RADIUS_M)))
    owner = np.arange(n)
    owner[reach] = li[np.asarray(land_tree.query(xyz[reach], workers=-1)[1], dtype=np.int64)]
    if part_m2 is None:
        part_m2 = land_part_area(mesh, land)
    low, high = np.log10(PART_AREA_M2)
    size = _smoothstep(np.log10(np.maximum(part_m2[owner[ei]], 1.0)), float(low), float(high))
    plain = multi_source_distance(ei, np.zeros(len(ei)), mesh.ptr, mesh.nbr, mesh.length_m)
    offset = multi_source_distance(ei, ENV_STRAIGHT_M * size, mesh.ptr, mesh.nbr, mesh.length_m)
    chord, k = KDTree(xyz[ei]).query(xyz[reach], workers=-1)
    distance = np.full(n, np.inf)
    distance[reach] = _arc(np.asarray(chord, dtype=np.float64), radius) + (offset - plain)[reach]
    nearest = np.zeros(n, dtype=np.int64)
    nearest[reach] = ei[np.asarray(k, dtype=np.int64)]
    m = np.flatnonzero(water & ~envelope & (distance < TRENCH_REACH_M))
    if not len(m):
        return front, distance
    c = owner[m]
    motion = np.cross(plates.rotation[plates.plate[c]], xyz[c])
    motion /= np.maximum(np.linalg.norm(motion, axis=1), 1e-30)[:, None]
    out = xyz[m] - xyz[nearest[m]]
    out -= (out * xyz[m]).sum(axis=1)[:, None] * xyz[m]
    out /= np.maximum(np.linalg.norm(out, axis=1), 1e-30)[:, None]
    single = _smoothstep((out * motion).sum(axis=1), *TRENCH_FRONT)
    # The nearest envelope node and land jump along a ragged edge, a strait's medial line
    # or a plate boundary: each trench node and each sea node of the envelope takes the
    # mean of the trench nodes within FRONT_BALL_M, weighted (1 - (d / ball)²)², which
    # falls to 0 at the ball's edge; a node with none in its ball, the nearest's.
    outside = KDTree(xyz[m])
    inside = np.flatnonzero(water & envelope)
    targets = np.r_[m, inside]
    ball = _chord(FRONT_BALL_M, radius)
    k = min(len(m), int(2 * np.pi * (FRONT_BALL_M / mesh.spacing_m) ** 2) + 8)
    for a in range(0, len(targets), 200_000):
        d, j = outside.query(
            xyz[targets[a : a + 200_000]], k=k, distance_upper_bound=ball, workers=-1
        )
        d = np.asarray(d, dtype=np.float64).reshape(-1, k)
        j = np.minimum(np.asarray(j, dtype=np.int64).reshape(-1, k), len(m) - 1)
        w = np.where(np.isfinite(d), (1 - np.minimum(d / ball, 1) ** 2) ** 2, 0.0)
        total = w.sum(axis=1)
        front[targets[a : a + 200_000]] = np.where(
            total > 0, (w * single[j]).sum(axis=1) / np.maximum(total, 1e-300), np.nan
        )
    lone = targets[np.isnan(front[targets])]
    if len(lone):
        front[lone] = single[np.asarray(outside.query(xyz[lone], workers=-1)[1], dtype=np.int64)]
    # Inside the envelope the distance carries on to the coast.
    if len(inside):
        edge = np.asarray(outside.query(xyz[inside], workers=-1)[0], dtype=np.float64)
        distance[inside] = np.maximum(offset[inside] - _arc(edge, radius), 0.0)
    return front, distance


def coastal_trench(
    mesh: SphereMesh, water: B, coast_m: F64, plates: Tectonics, kind: F64, shelf_m: F64,
    part_m2: F64 | None = None,
) -> Trench:
    """The trench off leading coasts: weight TRENCH_DEPTH_M's share, the margin type x
    the front; axis TRENCH_PAST_SHELF_M past the shelf edge on the trench distance.
    Off a shelf so wide that the trench's seaward flank would reach past TRENCH_REACH_M
    the weight fades out, from shelves 100 km wide, so nothing is cut at the reach."""
    front, distance = trench_front(mesh, water, coast_m, plates, part_m2)
    widest = TRENCH_REACH_M - TRENCH_PAST_SHELF_M - 3 * TRENCH_HALF_WIDTH_M
    fade = 1 - _smoothstep(shelf_m, 100e3, widest)
    weight = np.where(water, np.clip(kind, 0, 1) * front * fade, 0.0)
    return Trench(weight, distance - shelf_m - TRENCH_PAST_SHELF_M)
