# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Enclosed sea basins, drawn shallow one by one at Earth's frequency (ADR-0189, P3).

Which enclosed basin is a shallow sea over continental crust (the North Sea, Hudson Bay)
and which a deep one (the Sea of Japan) is history the planet does not have. Unless an
authored sea area says it, each basin is drawn: shallow with Earth's frequency by
latitude, the draw seeded by the sea-floor stage and the basin's place. A basin drawn
shallow takes Earth's shallow basins' depth by distance from the coast throughout and
falls to the floor outside across its open side; a basin not drawn keeps its floor
beyond the reach of a drawn neighbour's open side.
All depths are positive down (m).
"""

from math import ceil, pi

import numpy as np
from numpy.typing import NDArray
from scipy.spatial import KDTree

from map_maker.terrain.pipeline.planet_kernels import multi_source_nearest
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, fibonacci_nodes, nearest_nodes
from map_maker.terrain.pipeline.planet_sea_features import mesh_components

type F64 = NDArray[np.float64]
type B = NDArray[np.bool_]
type I64 = NDArray[np.int64]

# A sea node is enclosed where at least ENCLOSED_SHARE of ENCLOSURE_RAYS great-circle
# rays meet land within ENCLOSURE_REACH_M. Rays are sampled every ENCLOSURE_STEP_M on a
# land raster of half that cell, from a lattice ENCLOSURE_LATTICE_M apart; each sea node
# takes its nearest sea lattice point's share.
ENCLOSURE_RAYS = 16
ENCLOSURE_REACH_M = 1000e3
ENCLOSURE_STEP_M = 20e3
ENCLOSURE_LATTICE_M = 50e3
ENCLOSED_SHARE = 0.7
# Basin cores are enclosed sea at least BASIN_CORE_M from the coast; each connected core
# is one basin with the enclosed sea nearest to it through enclosed sea. Basins smaller
# than MIN_BASIN_M2 are not drawn.
BASIN_CORE_M = 60e3
MIN_BASIN_M2 = 5e10
# Earth's enclosed basins (ETOPO 2022, the same cut on Earth's 3.6M mesh): 9 of 32 are
# mostly shallow below 40° of latitude and 25 of 36 from 40° up; latitude is the only
# basin measure that moves the share (ADR-0189, revision 2026-12-04).
SHALLOW_CHANCE = (0.28, 0.69)
SHALLOW_FROM_LAT_DEG = 40.0
# Earth's shallow basins: median depth (m) by distance from the coast (km, bin centres),
# held beyond the last.
SHALLOW_PROFILE_KM = (12.5, 37.5, 75.0, 125.0, 175.0, 250.0)
SHALLOW_PROFILE_M = (21.0, 45.0, 58.0, 67.0, 74.0, 99.0)
# Across a shallow basin's open side the floor falls linearly to the floor outside,
# 90 % of the way at Earth's median of 436 km.
OPEN_SIDE_M = 436e3 / 0.9
# A basin's draw is keyed by the sea-floor stage seed, this stream and the cell of a
# cubic grid DRAW_CELL_M wide that holds its area-weighted centre: the same world at
# another node count keeps its basins' draws unless a centre crosses a cell.
DRAW_STREAM = 0x5EAB
DRAW_CELL_M = 300e3
_RAY_CHUNK = 2000


def _land_raster(mesh: SphereMesh, land: B) -> tuple[B, int, int]:
    """Land on a longitude-latitude raster of cells half the ray step wide."""
    cell = ENCLOSURE_STEP_M / 2 / mesh.radius_m
    rows, columns = ceil(pi / cell), ceil(2 * pi / cell)
    lon = -pi + (np.arange(columns) + 0.5) * (2 * pi / columns)
    raster = np.empty((rows, columns), dtype=bool)
    step = max(1, 2_000_000 // columns)
    for start in range(0, rows, step):
        lat = -pi / 2 + (np.arange(start, min(start + step, rows)) + 0.5) * (pi / rows)
        la, lo = np.meshgrid(lat, lon, indexing="ij")
        xyz = np.stack(
            (np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)), axis=-1
        ).reshape(-1, 3)
        raster[start:start + len(lat)] = land[nearest_nodes(mesh, xyz)].reshape(len(lat), -1)
    return raster, rows, columns


def enclosure(mesh: SphereMesh, land: B) -> F64:
    """Share of rays from each sea node that meet land within ENCLOSURE_REACH_M (0 on land)."""
    count = max(1, int(4 * pi * mesh.radius_m**2 / ENCLOSURE_LATTICE_M**2))
    lattice = fibonacci_nodes(count, 0, jitter=0.0)
    points = lattice[~land[nearest_nodes(mesh, lattice)]]
    share = np.zeros(mesh.size)
    if not len(points) or not land.any():
        return share
    raster, rows, columns = _land_raster(mesh, land)
    angle = np.arange(1, int(ENCLOSURE_REACH_M / ENCLOSURE_STEP_M) + 1) * (
        ENCLOSURE_STEP_M / mesh.radius_m
    )
    cos_a, sin_a = np.cos(angle)[None, :, None], np.sin(angle)[None, :, None]
    hits = np.zeros(len(points))
    for start in range(0, len(points), _RAY_CHUNK):
        p = points[start:start + _RAY_CHUNK]
        east = np.cross(np.array([0.0, 0.0, 1.0]), p)
        east /= np.maximum(np.linalg.norm(east, axis=1), 1e-12)[:, None]
        north = np.cross(p, east)
        for azimuth in np.arange(ENCLOSURE_RAYS) * (2 * pi / ENCLOSURE_RAYS):
            heading = np.cos(azimuth) * north + np.sin(azimuth) * east
            q = p[:, None, :] * cos_a + heading[:, None, :] * sin_a
            row = ((np.arcsin(np.clip(q[..., 2], -1, 1)) + pi / 2) * (rows / pi)).astype(np.int64)
            column = ((np.arctan2(q[..., 1], q[..., 0]) + pi) * (columns / (2 * pi))).astype(
                np.int64
            )
            hit = raster[np.clip(row, 0, rows - 1), np.clip(column, 0, columns - 1)]
            hits[start:start + len(p)] += hit.any(axis=1)
    sea = np.flatnonzero(~land)
    _, nearest = KDTree(points).query(mesh.xyz[sea])
    share[sea] = hits[nearest] / ENCLOSURE_RAYS
    return share


def enclosed_basins(mesh: SphereMesh, water: B, coast_m: F64) -> I64:
    """Which enclosed basin each node belongs to (-1 for none); labels are arbitrary."""
    enclosed = water & (enclosure(mesh, ~water) >= ENCLOSED_SHARE)
    core = enclosed & (coast_m >= BASIN_CORE_M)
    none = np.full(mesh.size, -1, dtype=np.int64)
    if not core.any():
        return none
    label = mesh_components(mesh, core)
    seeds = np.flatnonzero(core)
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    length = np.where(enclosed[src] & enclosed[mesh.nbr], mesh.length_m, np.inf)
    _, owner = multi_source_nearest(seeds, label[seeds], mesh.ptr, mesh.nbr, length)
    owner = np.where(enclosed, owner, -1)
    inside = owner >= 0
    area = np.bincount(owner[inside], mesh.area_m2[inside], int(label.max()) + 1)
    keep = inside & (area[np.maximum(owner, 0)] >= MIN_BASIN_M2)
    return np.where(keep, owner, none)


def basin_draws(mesh: SphereMesh, basin: I64, sea_seed: int) -> tuple[I64, B]:
    """The basins' labels and whether each is drawn shallow.

    The chance is SHALLOW_CHANCE by the absolute latitude of the basin's area-weighted
    centre; the draw is keyed by ``sea_seed``, DRAW_STREAM and the centre's cell, so it
    does not depend on the basins' order or labels.
    """
    inside = basin >= 0
    labels, index = np.unique(basin[inside], return_inverse=True)
    weight = mesh.area_m2[inside]
    centre = np.stack(
        [np.bincount(index, weight * mesh.xyz[inside, k], len(labels)) for k in range(3)], axis=1
    )
    centre /= np.maximum(np.linalg.norm(centre, axis=1), 1e-300)[:, None]
    chance = np.where(
        np.degrees(np.abs(np.arcsin(np.clip(centre[:, 2], -1, 1)))) >= SHALLOW_FROM_LAT_DEG,
        SHALLOW_CHANCE[1], SHALLOW_CHANCE[0],
    )
    cells = np.floor(centre * (mesh.radius_m / DRAW_CELL_M)).astype(np.int64)
    cells += int(mesh.radius_m / DRAW_CELL_M) + 1
    drawn = np.array([
        np.random.default_rng([sea_seed, DRAW_STREAM, *map(int, cell)]).random() < p
        for cell, p in zip(cells, chance, strict=True)
    ], dtype=bool)
    return labels.astype(np.int64), drawn


def shallow_basins(
    mesh: SphereMesh,
    water: B,
    coast_m: F64,
    depth: F64,
    sea_seed: int,
    authored: F64 | None = None,
) -> F64:
    """``depth`` with the enclosed basins drawn shallow.

    Inside a drawn basin the floor is Earth's shallow-basin depth by coast distance where
    that is shallower; outside, within OPEN_SIDE_M of its open side through water, it
    rises towards the depth of the basin's open edge (its median there) by the distance.
    ``authored`` (0..1 on water nodes) is the weight of authored sea areas with a setting:
    there the drawn floor gives way to the floor ``depth`` already has. Nodes no drawn basin
    reaches, and land, keep ``depth`` exactly.
    """
    basin = enclosed_basins(mesh, water, coast_m)
    if not (basin >= 0).any():
        return depth
    labels, drawn = basin_draws(mesh, basin, sea_seed)
    if not drawn.any():
        return depth
    in_drawn = np.isin(basin, labels[drawn])
    profile = np.interp(coast_m / 1e3, SHALLOW_PROFILE_KM, SHALLOW_PROFILE_M)
    new = np.where(in_drawn, np.minimum(depth, profile), depth)
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    wet = water[src] & water[mesh.nbr]
    opening = np.unique(src[wet & in_drawn[src] & (basin[mesh.nbr] != basin[src])])
    if len(opening):
        edge = np.zeros(int(basin.max()) + 1)
        for label in np.unique(basin[opening]):
            edge[label] = float(np.median(new[opening[basin[opening] == label]]))
        distance, owner = multi_source_nearest(
            opening, basin[opening], mesh.ptr, mesh.nbr, np.where(wet, mesh.length_m, np.inf)
        )
        side = np.flatnonzero(water & ~in_drawn & (distance < OPEN_SIDE_M))
        rim = edge[owner[side]]
        fall = rim + (depth[side] - rim) * (distance[side] / OPEN_SIDE_M)
        new[side] = np.minimum(depth[side], fall)
    if authored is not None:
        changed = new != depth
        new[changed] = depth[changed] + (1 - authored[changed]) * (new - depth)[changed]
    return new
