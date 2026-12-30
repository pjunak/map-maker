# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Regional relief of a stitched planet: the same ground of Earth, read finer (ADR-0194).

A stitched planet remembers which patch of Earth lies where (``StitchRecord``). A regional
level reads those places again at its own spacing, so a range keeps its ridges and valleys
from the world map down, and gains the ones the planet's mesh is too coarse for.

* **Height.** What the parent's surface holds beyond its own reading of Earth (the planet's
  broad heights, the drained valleys, the fall to the drawn coast) is sampled smoothly, and
  Earth's relief at the finer spacing is added to it. Where patches meet, their shares carry
  over from the planet.
* **Water** is left to ``stitched_region``: lakes keep the planet's levels and every
  hollow gets an outlet.
"""

import heapq
from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol

import numpy as np
from numba import njit
from numpy.typing import NDArray
from scipy.spatial import KDTree

from map_maker.terrain.pipeline.planet_coast import coastline, level_finest_m
from map_maker.terrain.pipeline.planet_evolution import LAND_FLOOR_M
from map_maker.terrain.pipeline.planet_kernels import priority_breach
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, sample_field
from map_maker.terrain.pipeline.planet_patch import Region, inverse_aeqd
from map_maker.terrain.pipeline.planet_regional import (
    LAKE_CORE_COVER,
    RegionalParent,
    TileGround,
    below_lakes,
    lake_groups,
    region_courses,
    smooth_sampler,
)
from map_maker.terrain.pipeline.planet_stitch import (
    VALLEY_STEP_M,
    ReliefLibrary,
    StitchRecord,
    block_offsets,
    block_points,
    hollows,
    patch_relief,
    shallower,
)

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]
type B = NDArray[np.bool_]

EARTH_RADIUS_M = 6371e3
SNAP = 0.5  # planet spacings within which a planet river's node finds its valley
RIVER_NODES = 8  # planet nodes a river drains before its regional course is laid
RIVER_RISE_M = 10.0  # a river goes this much higher rather than twice as far
VALLEY_ROUNDS = 6  # nodes a cut is widened by to each side
GROUND, LAKE, SEA, RIM = range(4)  # what a region's node is to its rivers


class EarthGround(Protocol):
    """Earth's relief less the base of its patches (``ReliefLibrary``), in metres."""

    def relief(self, points: F64, spacing_m: float) -> F64:
        """At unit vectors on Earth, averaged as a mesh of ``spacing_m`` would hold it."""
        ...


@dataclass(frozen=True)
class EarthRelief:
    """The patches the planet was stitched from, and the same ground at finer spacings."""

    library: ReliefLibrary
    ground: EarthGround


def patch_offsets(position: int, x_m: F64, y_m: F64) -> tuple[F64, F64]:
    """Offsets inside a patch as cut from Earth, of offsets in a block that holds it in
    ``position`` (the inverse of ``planet_stitch.placed``)."""
    u, v = (-x_m if position > 3 else x_m), y_m
    for _ in range(position % 4):
        u, v = v, -u
    return u, v


def earth_points(
    record: StitchRecord, library: ReliefLibrary, block: int, points: F64, radius_m: float
) -> F64:
    """Where on Earth the ground lies that ``block`` puts at ``points`` of the planet."""
    x, y = block_offsets(record.centre[block], points, radius_m)
    u, v = patch_offsets(int(record.position[block]), x, y)
    patch = int(record.patch[block])
    turn, mirror = float(library.turn[patch]), float(library.mirror[patch])
    return block_points(
        library.place[patch], np.cos(turn) * mirror * u - np.sin(turn) * v,
        np.sin(turn) * mirror * u + np.cos(turn) * v, EARTH_RADIUS_M,
    )


def block_shares(
    mesh: SphereMesh, record: StitchRecord, points: F64
) -> list[tuple[int, F64]]:
    """The blocks that make up the relief at ``points`` and each one's share there.

    ``mesh`` is the planet's. Sea nodes hold no shares, but the refined coast puts land
    beside them: they count with their nearest land node.
    """
    centre = points.mean(axis=0)
    centre /= np.linalg.norm(centre)
    reach = float(np.arccos(np.clip(points @ centre, -1, 1)).max())
    reach += 4 * mesh.spacing_m / mesh.radius_m
    near = np.flatnonzero(mesh.xyz @ centre >= np.cos(min(reach, np.pi)))
    held = (record.block[near] >= 0).any(axis=1)
    if not held.any():
        return []
    source = near.copy()
    source[~held] = near[held][
        np.asarray(KDTree(mesh.xyz[near[held]]).query(mesh.xyz[near[~held]])[1], dtype=np.int64)
    ]
    blocks, shares = record.block[source], record.share[source]
    out: list[tuple[int, F64]] = []
    values = np.zeros(mesh.size)
    for block in np.unique(blocks[blocks >= 0]).tolist():
        values[near] = np.where(blocks == block, shares, 0.0).sum(axis=1)
        here = sample_field(mesh, points, values)
        if np.any(here > 0):
            out.append((block, here))
    return out


def composed(
    shares: list[tuple[int, F64]], read: Callable[[int, B], F64], size: int
) -> F64:
    """The sum of each block's relief times its share; ``read`` gives it at some points."""
    out = np.zeros(size)
    for block, share in shares:
        where = share > 0
        out[where] += share[where] * read(block, where)
    return out


def stitched_surface(
    parent: RegionalParent, xyz: F64, spacing_m: float, earth: EarthRelief
) -> F64:
    """The planet's surface at ``xyz`` with Earth's relief read at ``spacing_m`` in it.

    ``parent`` is the planet: every level reads it, not the level above, so that levels
    differ only by what their spacing resolves.
    """
    record, mesh = parent.stitch, parent.mesh
    assert record is not None
    library, radius = earth.library, mesh.radius_m
    centre = xyz.mean(axis=0)
    centre /= np.linalg.norm(centre)
    reach = float(np.arccos(np.clip(xyz @ centre, -1, 1)).max()) + 6 * mesh.spacing_m / radius
    near = np.flatnonzero(mesh.xyz @ centre >= np.cos(min(reach, np.pi)))

    def detail(points: F64, base: F64, read: Callable[[int, F64, F64, F64], F64]) -> F64:
        def laid(block: int, at: B) -> F64:
            x, y = block_offsets(record.centre[block], points[at], radius)
            patch, position = int(record.patch[block]), int(record.position[block])
            return shallower(
                read(block, points[at], x, y),
                hollows(library, patch, position, x, y, base[at]),
            )

        return composed(block_shares(mesh, record, points), laid, len(points))

    known = detail(
        mesh.xyz[near], record.base_m[near],
        lambda block, _, x, y: patch_relief(
            library, int(record.patch[block]), int(record.position[block]), x, y, mesh.spacing_m
        ),
    )
    rest = np.zeros(mesh.size)
    rest[near] = (parent.surface_m - parent.young_m())[near] - known
    smooth = smooth_sampler(mesh, xyz)
    fine = detail(
        xyz, np.maximum(smooth(record.base_m), 0.0),
        lambda block, points, _x, _y: earth.ground.relief(
            earth_points(record, library, block, points, radius), spacing_m
        ),
    )
    return smooth(rest) + fine


@njit(cache=True)
def _lead(
    level: F64, kind: I64, xyz: F64, ptr: I64, nbr: I64, length: F64, source: I64, target: I64,
    middle: F64, reach: F64, floor: F64, rise_m: float, step_m: float, bed: F64,
) -> None:
    """Lay each river from ``source`` to ``target`` along low ground, in the order given.

    A path costs its length, and as much again for every ``rise_m`` it runs above the
    lower of its ends, so it keeps to the valley. It may cross lakes and ends at the first
    sea it meets. ``bed`` takes the river's height: from its start, or the last lake it
    left, it only falls, and no ground beside it lies lower, or the river would leave its
    way there. It stays above ``floor``, the lake or sea it runs to.
    """
    cost = np.full(level.size, np.inf)
    back = np.full(level.size, -1, np.int64)
    for k in range(source.size):
        start, end = source[k], target[k]
        if start == end:
            continue
        low = min(level[start], level[end])
        touched = [start]
        cost[start] = 0.0
        heap = [(0.0, start)]
        found = -1
        while heap:
            so_far, c = heapq.heappop(heap)
            if c == end or (kind[c] == SEA and kind[end] == SEA):
                found = c
                break
            if so_far > cost[c] or kind[c] == SEA:
                continue
            for m in range(ptr[c], ptr[c + 1]):
                j = nbr[m]
                if kind[j] == RIM and j != end:
                    continue
                along = (
                    xyz[j, 0] * middle[k, 0] + xyz[j, 1] * middle[k, 1] + xyz[j, 2] * middle[k, 2]
                )
                if along < reach[k]:
                    continue
                above = max(min(level[j], bed[j]) - low, 0.0)
                there = so_far + length[m] * (1.0 + above / rise_m)
                if there < cost[j]:
                    if cost[j] == np.inf:
                        touched.append(j)
                    cost[j] = there
                    back[j] = c
                    heapq.heappush(heap, (there, j))
        if found >= 0:
            path = [found]
            while path[-1] != start:
                path.append(back[path[-1]])
            height = min(bed[start], level[start]) + step_m
            for i in range(len(path) - 1, -1, -1):
                node = path[i]
                if kind[node] == GROUND:
                    height = min(height - step_m, level[node], bed[node])
                    for m in range(ptr[node], ptr[node + 1]):
                        if kind[nbr[m]] == GROUND:
                            height = min(height, level[nbr[m]])
                    height = max(height, floor[k] + i * step_m)
                    bed[node] = min(bed[node], height)
                else:
                    height = level[node]
        for j in touched:
            cost[j] = np.inf
            back[j] = -1


def planet_rivers(parent: RegionalParent) -> B:
    """The planet's nodes on rivers large enough for a regional level to follow."""
    planet = parent.mesh
    node = 4 * np.pi * planet.radius_m**2 / planet.size
    return parent.land & (parent.receiver >= 0) & (parent.area_m2 >= RIVER_NODES * node)


def river_beds(
    parent: RegionalParent, region: Region, level: F64, kind: I64
) -> F64:
    """Beds that carry the planet's rivers through the region's own valleys; inf elsewhere.

    A planet river runs from node to node of the planet's mesh. Its valley at a finer
    spacing passes near those nodes, not through them, so each is moved to the lowest
    ground within ``SNAP`` of the planet's spacing, and the river between two of them takes
    the way that keeps lowest. Rivers of fewer than RIVER_NODES planet nodes are left to the
    region's own ground, but every lake that overflows gets its way out.
    """
    mesh, planet = region.mesh, parent.mesh
    receiver = np.where(parent.land, parent.receiver, -1)
    area, river = parent.area_m2, planet_rivers(parent)
    centre = inverse_aeqd(np.zeros(1), np.zeros(1), *region.centre, planet.radius_m)[0]
    inside = planet.xyz @ centre >= np.cos(region.radius_m / planet.radius_m)
    links = np.flatnonzero((receiver >= 0) & inside)
    links = links[inside[receiver[links]]]
    if parent.lake is None:
        links = links[river[links]]
    else:
        within, after = parent.lake[links], parent.lake[receiver[links]]
        links = links[
            (river[links] | (within >= 0)) & ((within < 0) | (within != after))
        ]
    bed = np.full(mesh.size, np.inf)
    if not len(links):
        return bed
    links = links[np.lexsort((links, area[links]))]  # upstream first: areas grow downstream
    ends = np.unique(np.concatenate((links, receiver[links])))
    tree = KDTree(mesh.xyz)
    around = tree.query_ball_point(planet.xyz[ends], SNAP * planet.spacing_m / planet.radius_m)
    nearest = np.asarray(tree.query(planet.xyz[ends])[1], dtype=np.int64)
    wanted = np.where(parent.land[ends], GROUND, SEA)
    if parent.lake is not None:
        wanted[parent.lake[ends] >= 0] = LAKE
    at = np.zeros(planet.size, dtype=np.int64)
    for end, close, near, own in zip(
        ends.tolist(), nearest.tolist(), around, wanted.tolist(), strict=True
    ):
        choice = np.array(near, dtype=np.int64)
        choice = choice[kind[choice] == own]
        at[end] = choice[np.argmin(level[choice])] if len(choice) else close
    # The lake or sea each river runs to next, for beds to stay above.
    below = np.full(planet.size, -np.inf)
    held = kind[at[ends]] != GROUND
    below[ends[held]] = level[at[ends[held]]]
    below[ends[kind[at[ends]] == RIM]] = -np.inf
    for link in links[::-1].tolist():
        if kind[at[link]] == GROUND:
            below[link] = below[receiver[link]]
    middle = planet.xyz[links] + planet.xyz[receiver[links]]
    middle /= np.linalg.norm(middle, axis=1, keepdims=True)
    half = np.arccos(np.clip(np.einsum("ij,ij->i", middle, planet.xyz[links]), -1, 1))
    _lead(
        level, kind, mesh.xyz, mesh.ptr, mesh.nbr, mesh.length_m, at[links],
        at[receiver[links]], middle,
        np.cos(2 * half + SNAP * planet.spacing_m / planet.radius_m), below[receiver[links]],
        RIVER_RISE_M, VALLEY_STEP_M, bed,
    )
    return bed


def beside(mesh: SphereMesh, values: F64) -> F64:
    """The highest value among each node's neighbours."""
    return np.maximum.reduceat(values[mesh.nbr], mesh.ptr[:-1])


def widened(mesh: SphereMesh, land: B, height_m: F64, cut_m: F64, half_m: float) -> F64:
    """``height_m`` lowered to ``cut_m``, and beside a cut by half as much every ``half_m``."""
    depth = np.where(land, height_m - cut_m, 0.0)
    fade = 0.5 ** (mesh.length_m / half_m)
    for _ in range(VALLEY_ROUNDS):
        beside = np.maximum.reduceat(depth[mesh.nbr] * fade, mesh.ptr[:-1])
        depth = np.where(land, np.maximum(depth, beside), 0.0)
    return np.where(land, np.maximum(height_m - depth, np.minimum(height_m, 1.0)), height_m)


def stitched_region(
    parent: RegionalParent, region: Region, earth: EarthRelief
) -> TileGround:
    """A region of a stitched planet at its own spacing, drained as the planet is.

    Lakes, drawn rivers and the refined coast are the planet's, as on eroded relief
    (``enrich``).
    """
    mesh, detail_m = region.mesh, level_finest_m(region.spacing_m)
    land = coastline(parent.world).contains(mesh.xyz, detail_m, parent.settings.seed)
    surface = np.maximum(stitched_surface(parent, mesh.xyz, region.spacing_m, earth), LAND_FLOOR_M)
    cover, lake_level, _ = parent.lakes_at(mesh.xyz, detail_m)
    lake = land & (cover > LAKE_CORE_COVER)
    lake_level = lake_level - parent.sample(mesh.xyz, parent.young_m())
    # A shore stands above its lake; the way out is cut through it below.
    shore = np.where(land & (cover > 0), lake_level, -np.inf)
    shore = np.maximum(shore, beside(mesh, np.where(lake, lake_level, -np.inf)))
    least = shore + VALLEY_STEP_M
    surface = np.maximum(surface, least)
    kind = np.full(mesh.size, GROUND)
    kind[region.boundary], kind[lake], kind[~land] = RIM, LAKE, SEA
    fixed = kind != GROUND
    level = np.where(~land, 0.0, np.where(lake, lake_level, surface))
    courses = region_courses(parent, region, fixed)
    if courses is not None:
        courses = below_lakes(courses, lake_groups(mesh, lake, lake_level), level)
        level = courses.hold(mesh, level, fixed)
    bed = river_beds(parent, region, level, kind)
    laid = np.isfinite(bed)
    least = np.where(laid, -np.inf, least)
    # Water leaves the region anywhere at its rim: the rim's height holds none back.
    sinks = np.where(kind == RIM, -np.inf, np.minimum(level, bed))
    cut = priority_breach(sinks, fixed, mesh.ptr, mesh.nbr, VALLEY_STEP_M, least)
    # Where a hollow lies below the lake it drains to, it was filled, not cut.
    ground = widened(mesh, ~fixed, level, np.where(fixed, level, np.minimum(cut, level)),
                     region.spacing_m)
    # A river keeps its bed, and the sides of its valley stand above it.
    river = beside(mesh, np.where(laid, cut, -np.inf)) + VALLEY_STEP_M
    ground = np.where(laid, cut, np.maximum(ground, np.maximum(river, least)))
    if courses is not None:
        ground = courses.hold(mesh, ground, fixed)
    sinks = np.where(kind == RIM, -np.inf, ground)
    ground = priority_breach(sinks, fixed, mesh.ptr, mesh.nbr, VALLEY_STEP_M, least)
    ground = np.where(fixed, level, ground)
    return TileGround(region, land, np.where(land, np.maximum(ground, LAND_FLOOR_M), 0.0))
