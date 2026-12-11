# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Collision highlands: broad high ground behind long convergent belts (ADR-0191).

Earth's broad high ground (Tibet, the Iranian and Anatolian plateaus, the Altiplano)
stands behind long collision belts with continent on both sides, held up by thickened
crust, on the overriding plate. Stream-power erosion keeps no inherited height, so only
uplift capped by height holds such ground: a highland gets ``HIGHLAND_LIFT`` times its
weight while the surface stands under its target height, and less within
``HIGHLAND_CAP_M`` under it (``held_lift``).

A highland stands behind a stretch of active convergent boundary between one pair of
plates with land on both sides (a land share of at least ``BOTH_LAND`` among each plate's
nodes within ``BOTH_RADIUS_M``). Its weight grows with the stretch's length along its own
mesh edges, from nothing at ``LENGTH_RAMP_M[0]`` to full at ``LENGTH_RAMP_M[1]``. It lies
on the overriding plate unless that plate's land behind the stretch is a strip under
``OVERRIDING_REACH`` of the down-going plate's; there it begins behind the foreland
basin. The closing rate before the belts' floor (``Tectonics.convergence``), smoothed
along the stretch, times a maturity drawn per plate pair gives the shortening budget,
which sets the highland's width and target height.
"""

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray
from scipy.sparse import coo_matrix, csr_matrix
from scipy.sparse.csgraph import connected_components, dijkstra, minimum_spanning_tree
from scipy.spatial import KDTree

from map_maker.terrain.pipeline.planet_kernels import multi_source_nearest
from map_maker.terrain.pipeline.planet_mesh import SphereMesh
from map_maker.terrain.pipeline.planet_noise import fbm3
from map_maker.terrain.pipeline.planet_tectonics import Tectonics, gaussian_along

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]
type B = NDArray[np.bool_]

# Fitted on Earth's land (eight realisations at 225k nodes, two at 3.6M): land above
# 1, 1.5 and 2 km and broad high interiors come inside Earth's bands.
HIGHLAND_LIFT = 4e-4  # m/yr at full weight while the surface is well under its target
HIGHLAND_CAP_M = 500.0  # the lift falls to zero over this height under the target
# A stretch: boundary nodes on land where the belts close faster than this on both
# ends of a crossing edge, of one plate pair, with land on both sides.
ACTIVE_CLOSING_M_YR = 0.004
BOTH_RADIUS_M = 300e3
BOTH_LAND = 0.6
# A highland's weight rises smoothly with its stretch's length between these, so that a
# stretch near the limit gives nearly the same highland on every mesh.
LENGTH_RAMP_M = (1_000e3, 1_400e3)
CHAIN_SAMPLE_M = 150e3  # the stretch's longest path is measured between these samples
RATE_ALONG_M = 500e3  # closing rate smoothed along the stretch (Gaussian, at half height)
MATURITY_MYR = (10.0, 50.0)  # time since collision, uniform per plate pair
REACH_LIMIT_M = 2_500e3  # land counted behind a stretch within this distance over land
# No highland on Earth stands on the down-going plate; it takes that side only when the
# overriding plate's land within REACH_LIMIT_M is under this share of the other's.
OVERRIDING_REACH = 0.25
# Width behind the belt's foot from the budget (rate x maturity): Tibet took about
# 2,500 km of shortening and is about 1,000 km wide.
WIDTH_PER_BUDGET = 1 / 2.2
WIDTH_RANGE_M = (250e3, 1_100e3)
WIDTH_VARIATION = 0.25  # along strike, by noise
TAPER_M = 150e3  # at the inner edge, the stretch's ends and where another boundary is nearer
COAST_FADE_M = 80e3
# Target height from the budget: low (2 km) under 400 km, Tibet's 4.6 km above 1,800 km.
HEIGHT_LOW_M = 2_000.0
HEIGHT_RISE_M = 2_600.0
BUDGET_RANGE_M = (400e3, 1_800e3)


@dataclass(frozen=True, slots=True)
class CollisionHighlands:
    weight: F64  # 0..1 footprint
    height_m: F64  # target height; 0 outside
    cover: F64  # 0..1 of land whose nearest boundary is a highland's stretch, both sides


def held_lift(lift: F64, height_m: F64, h: F64, step_yr: float | None = None) -> F64:
    """The highland lift (m/yr) a surface at ``h`` still receives.

    ``lift`` is a share of HIGHLAND_LIFT (the highland's weight, times whatever authored
    inputs leave of it), and the target is the same share of ``height_m`` above sea level,
    so a partial weight lowers the height reached and not only the speed. Over a step of
    ``step_yr`` the lift never carries the surface past that target.
    """
    target = height_m * np.clip(lift / HIGHLAND_LIFT, 0.0, 1.0)
    rate = lift * np.clip((target - h) / HIGHLAND_CAP_M, 0.0, 1.0)
    if step_yr is None:
        return rate
    return np.minimum(rate, np.maximum(target - h, 0.0) / step_yr)


def _smoothstep(x: F64, a: float | F64, b: float | F64) -> F64:
    t = np.clip((x - a) / np.maximum(b - a, 1e-12), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _both_sided(mesh: SphereMesh, land: B, plates: Tectonics, src: I64) -> B:
    """Active convergent boundary nodes on land with a land share of at least BOTH_LAND
    among their own plate's nodes and among the plate across's within BOTH_RADIUS_M."""
    pl, nb = plates.plate, mesh.nbr
    active = plates.belt_convergence > ACTIVE_CLOSING_M_YR
    crossing = (pl[src] != pl[nb]) & land[src] & land[nb] & active[src] & active[nb]
    nodes = np.unique(src[crossing])
    out = np.zeros(mesh.size, dtype=bool)
    if not nodes.size:
        return out
    radius = BOTH_RADIUS_M / mesh.radius_m
    points = mesh.xyz[nodes]
    shares = np.zeros((2, nodes.size))
    plate_of = (pl[nodes], plates.across_plate[nodes])
    for p in np.unique(np.concatenate(plate_of)):
        members = np.flatnonzero(pl == p)
        dry = members[land[members]]
        if not dry.size:
            continue
        everything, wet = KDTree(mesh.xyz[members]), KDTree(mesh.xyz[dry])
        for row, plates_here in enumerate(plate_of):
            ask = plates_here == p
            if not ask.any():
                continue
            total = everything.query_ball_point(
                points[ask], radius, return_length=True, workers=-1
            )
            found = wet.query_ball_point(points[ask], radius, return_length=True, workers=-1)
            shares[row, ask] = np.where(total > 0, found / np.maximum(total, 1), 0.0)
    out[nodes] = (shares >= BOTH_LAND).all(axis=0)
    return out


def _chain(mesh: SphereMesh, idx: I64, a: I64, b: I64, length_m: F64) -> tuple[float, F64]:
    """A stretch's length (m) along its own mesh edges ``a``-``b`` (global indices), and
    each node's position along it (m): the longest path of the edges' minimum spanning
    tree, measured between samples CHAIN_SAMPLE_M apart."""
    n = idx.size
    local = {int(g): k for k, g in enumerate(idx)}
    la = np.fromiter((local[int(g)] for g in a), dtype=np.int64, count=a.size)
    lb = np.fromiter((local[int(g)] for g in b), dtype=np.int64, count=b.size)
    tree = minimum_spanning_tree(coo_matrix((length_m + 1e-3, (la, lb)), shape=(n, n)))
    tree = tree + tree.T
    first = dijkstra(tree, indices=0)
    start = int(np.argmax(np.where(np.isfinite(first), first, -1.0)))
    distance, pred = dijkstra(tree, indices=start, return_predecessors=True)
    end = int(np.argmax(np.where(np.isfinite(distance), distance, -1.0)))
    path = [end]
    while path[-1] != start:
        path.append(int(pred[path[-1]]))
    path_nodes = np.array(path[::-1], dtype=np.int64)
    raw = distance[path_nodes]
    marks = np.unique(
        np.concatenate(
            [np.searchsorted(raw, np.arange(0.0, raw[-1], CHAIN_SAMPLE_M)), [raw.size - 1]]
        )
    )
    sampled = mesh.xyz[idx[path_nodes[marks]]]
    chord = np.linalg.norm(np.diff(sampled, axis=0), axis=1)
    arc = 2 * np.arcsin(np.clip(chord / 2, 0.0, 1.0)) * mesh.radius_m
    smooth = np.concatenate([[0.0], np.cumsum(arc)])
    along = np.interp(raw, raw[marks], smooth)
    nearest = np.asarray(KDTree(mesh.xyz[idx[path_nodes]]).query(mesh.xyz[idx])[1])
    return float(smooth[-1]), along[nearest]


def _groups(keys: I64, values: I64) -> dict[int, I64]:
    """``values`` grouped by ``keys``."""
    order = np.argsort(keys, kind="stable")
    keys, values = keys[order], values[order]
    cuts = np.flatnonzero(np.diff(keys)) + 1
    starts = np.concatenate([[0], cuts]).astype(np.int64)
    return {int(keys[s]): part for s, part in zip(starts, np.split(values, cuts), strict=True)}


def collision_highlands(
    mesh: SphereMesh,
    land: B,
    coast_m: F64,
    plates: Tectonics,
    across_m: F64,
    major_half_m: F64,
    foreland_end_m: F64,
    seed: int,
) -> CollisionHighlands:
    """Highlands behind the belts; ``across_m`` and ``major_half_m`` are the belts' bent
    distance across strike (positive on the foreland side) and main half-width, and
    ``foreland_end_m`` the distance across strike where the foreland basin ends, as the
    procedural forcing draws them. ``seed`` is the highlands' own stage seed."""
    n = mesh.size
    weight = np.zeros(n)
    height = np.zeros(n)
    cover = np.zeros(n)
    pl, far = plates.plate, plates.across_plate
    count = int(pl.max()) + 1
    pair = np.minimum(pl, far) * (count + 1) + np.maximum(pl, far)
    src = np.repeat(np.arange(n), np.diff(mesh.ptr))
    both = _both_sided(mesh, land, plates, src)
    if not both.any():
        return CollisionHighlands(weight, height, cover)
    link = both[src] & both[mesh.nbr] & (pair[src] == pair[mesh.nbr]) & (src < mesh.nbr)
    a, b, edge_m = src[link], mesh.nbr[link], mesh.length_m[link]
    _, label = connected_components(
        coo_matrix((np.ones(a.size), (a, b)), shape=(n, n)), directed=False
    )
    members = _groups(label[both], np.flatnonzero(both))
    edges = _groups(label[a], np.arange(a.size))
    # A chain shorter than the ramp's start in every case: fewer nodes than that over
    # the longest mesh edge.
    fewest = int(LENGTH_RAMP_M[0] // float(mesh.length_m.max()))
    # Each node's nearest boundary node and its distance, along mesh edges as
    # ``Tectonics.boundary_m`` measures.
    boundary = np.unique(src[pl[src] != pl[mesh.nbr]])
    boundary_m, near = multi_source_nearest(
        boundary, boundary, mesh.ptr, mesh.nbr, mesh.length_m
    )
    near = np.maximum(near, 0)
    on_land = land[src] & land[mesh.nbr]
    graph = csr_matrix(
        (np.where(on_land, mesh.length_m, 0.0), mesh.nbr, mesh.ptr), shape=(n, n)
    )
    graph.eliminate_zeros()
    vary = 1 + WIDTH_VARIATION * np.tanh(2.0 * fbm3(mesh.xyz, seed, 2, 4.0))
    fade = _smoothstep(coast_m, 0.0, COAST_FADE_M)
    for stretch, idx in members.items():
        if idx.size <= fewest or stretch not in edges:
            continue
        own = edges[stretch]
        length, along = _chain(mesh, idx, a[own], b[own], edge_m[own])
        grown = float(_smoothstep(np.array(length), *LENGTH_RAMP_M))
        if grown <= 0:
            continue
        p_a, p_b = int(pair[idx[0]] // (count + 1)), int(pair[idx[0]] % (count + 1))
        (rate,) = gaussian_along(
            mesh.xyz[idx], mesh.radius_m, (plates.convergence[idx],), RATE_ALONG_M,
            lambda i, j: np.ones(i.size, dtype=bool),
        )
        rate = np.maximum(rate, 0.0)
        maturity_yr = 1e6 * float(np.random.default_rng([seed, p_a, p_b]).uniform(*MATURITY_MYR))
        position = np.full(n, -1.0)
        position[idx] = along
        rate_at = np.zeros(n)
        rate_at[idx] = rate
        domain = position[near] >= 0
        # Over land from the stretch: distance, and the stretch node it comes from.
        reach_m, _, origin = dijkstra(
            graph, directed=True, indices=idx, min_only=True, limit=REACH_LIMIT_M,
            return_predecessors=True,
        )
        reached = land & np.isfinite(reach_m)
        origin = np.maximum(origin, 0)
        reach = [float(mesh.area_m2[domain & reached & (pl == p)].sum()) for p in (p_a, p_b)]
        # ``plates.across_m`` is positive on the down-going (foreland) plate.
        down = [
            float(np.mean(np.sign(plates.across_m[domain & (pl == p)])))
            if (domain & (pl == p)).any() else 0.0
            for p in (p_a, p_b)
        ]
        over_k = 0 if down[0] < down[1] else 1
        side_k = over_k if reach[over_k] >= OVERRIDING_REACH * reach[1 - over_k] else 1 - over_k
        side = (p_a, p_b)[side_k]
        on = reached & (pl == side)
        if not on.any():
            continue
        foreland = side_k != over_k
        # Distance behind the belt: the bent distance across strike where this stretch's
        # boundary is the nearest one, else the distance over land from the stretch.
        sign = 1.0 if foreland else -1.0
        behind_m = np.where(domain, sign * across_m, reach_m)
        start_m = foreland_end_m if foreland else np.zeros(n)
        behind = behind_m - start_m - major_half_m
        s = position[origin]
        budget_m = rate_at[origin] * maturity_yr
        width = np.clip(budget_m * WIDTH_PER_BUDGET, *WIDTH_RANGE_M) * vary
        target = HEIGHT_LOW_M + HEIGHT_RISE_M * _smoothstep(budget_m, *BUDGET_RANGE_M)
        ends = grown * _smoothstep(s, 0.0, TAPER_M) * _smoothstep(length - s, 0.0, TAPER_M)
        # Past the line where another boundary becomes the nearer one, the highland fades
        # over TAPER_M (the excess grows twice as fast as the distance from that line).
        nearer = 1 - _smoothstep(np.where(on, reach_m, 0.0) - boundary_m, 0.0, 2 * TAPER_M)
        w = np.where(
            on,
            _smoothstep(behind, -major_half_m, 0.0)
            * (1 - _smoothstep(behind, width - TAPER_M, width))
            * ends
            * nearer
            * fade,
            0.0,
        )
        better = w > weight
        weight = np.where(better, w, weight)
        height = np.where(better, target, height)
        along_near = position[near]
        cover = np.maximum(
            cover,
            np.where(
                domain,
                grown
                * _smoothstep(along_near, 0.0, TAPER_M)
                * _smoothstep(length - along_near, 0.0, TAPER_M),
                0.0,
            ),
        )
    return CollisionHighlands(
        np.where(land, weight, 0.0),
        np.where(land & (weight > 0), height, 0.0),
        np.where(land, cover, 0.0),
    )
