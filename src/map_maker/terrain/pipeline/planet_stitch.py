# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Relief stitched from pieces of Earth's land over the planet's broad heights (ADR-0193).

A long stream-power history gives every range the same comb of straight spurs, whatever it
starts from. Here the eroded planet keeps only its broad heights (its relief spread over
``BROAD_M``), where the drawn geography and the geology speak; the relief within them comes
from ``ReliefLibrary``, square patches of Earth's land.

* **Base.** The broad height times Earth's mean fall towards the coast at that height and
  distance from the sea, so that coasts are low and the land/sea mask is kept.
* **Choice.** Square blocks stand ``APART_M`` apart on a spiral from pole to pole. Each takes
  the patch, in one of eight positions, whose own base is most alike in shape and height,
  whose roughness is nearest to the planet's there, whose ground has been used least and
  which fits the relief already laid beside it.
* **Joining.** Where blocks overlap, the new one replaces the old along the line where the
  two differ least (a minimum cut, Kwatra et al. 2003), softened over a few cells.
* **Drainage.** Earth's valleys are narrower than the mesh, so an eighth of the stitched land
  lies in hollows that would fill with lakes. Each is drained by a cut through its lowest
  rim, so every river reaches the sea. A great river crosses many patches and cuts deep, and
  a cut is one node wide, a slot. So the ground beside it is lowered too, the farther the
  more water the river gathers, as Earth's valleys widen (ADR-0195). Lakes come later, from
  the same causes as on eroded relief.
"""

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import breadth_first_order, maximum_flow
from scipy.spatial import KDTree

from map_maker.terrain.pipeline.planet_evolution import LAND_FLOOR_M
from map_maker.terrain.pipeline.planet_kernels import (
    accumulate,
    downstream_order,
    priority_breach,
    reach_of_cuts,
    steepest_receivers,
)
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, land_smoother

type F64 = NDArray[np.float64]
type F32 = NDArray[np.float32]
type I64 = NDArray[np.int64]
type B = NDArray[np.bool_]

BLOCK = 48  # cells along a patch's side
CELL_M = 10e3
HALF = (BLOCK - 1) / 2
COARSE = slice(3, BLOCK, 6)  # the cells of a patch whose base is compared (8 x 8)
APART_M = 300e3
BROAD_M = 200e3

ROUGH_WEIGHT = 0.7  # against the misfit of the base, both in square roots of metres
REUSE_WEIGHT = 6.0  # for each earlier use of ground nearby on Earth
JOIN_WEIGHT = 8.0  # for the misfit with the relief already laid (0 alike, 1 unrelated)
SHORTLIST = 300  # patches whose join is looked at
SOFTENING = 1.2  # cells over which a seam is softened
VALLEY_STEP_M = 0.1  # least fall from node to node along a cut outlet
# Distance from a shallow cut at which the ground is lowered half as much, for a river
# draining VALLEY_AREA_M2. It grows with the area to the power VALLEY_GROWTH, as measured
# valley widths do (0.3 to 0.5), and is halved where the cut is VALLEY_DEEP_M deep.
VALLEY_HALF_M = 20_000.0
VALLEY_AREA_M2 = 1e10
VALLEY_GROWTH = 0.4
VALLEY_DEEP_M = 100.0
VALLEY_LEAST_M = 1.0  # lowering that is no longer followed
LAYERS = 4  # blocks remembered at a node; more than three meet almost nowhere

# The packaged library this version was made with (``adapters/relief_library.py``).
LIBRARY_SHA256 = "da96886762ef2ae7f3e632cba5704b9ea5747b34ea42d9e396c4f3070ed02bf2"

# The bins of ``ReliefLibrary.fall`` and ``ReliefLibrary.roughness``.
COAST_KM = np.array([0, 12, 25, 40, 60, 90, 130, 200, 400, np.inf])
HEIGHT_M = np.array([0, 100, 200, 400, 800, 1600, np.inf])
ROUGH_HEIGHT_M = np.array([20, 100, 200, 400, 700, 1100, 1700, 2600, 3800, 6000.0])
_COAST_MIDDLE_KM = (COAST_KM[:-1] + np.minimum(COAST_KM[1:], 800)) / 2
_HEIGHT_MIDDLE_M = np.array([50, 150, 300, 600, 1200, 2600.0])


@dataclass(frozen=True)
class ReliefLibrary:
    """Patches of Earth's land, and how Earth's relief goes with height and the sea."""

    detail_m: F32  # (n, BLOCK, BLOCK) height less base; row 0 is a patch's upper edge
    base_m: F32  # (n, 8, 8) base height on the COARSE cells
    rough_m: F32  # (n,) mean spread of the detail
    place: F64  # (n, 3) unit vectors of the patches' centres on Earth
    turn: F64  # (n,) radians a patch is turned by on Earth, after mirroring
    mirror: F64  # (n,) -1 where a patch is mirrored east to west, else 1
    fall: F64  # mean height over broad height, by COAST_KM and HEIGHT_M
    roughness: F64  # median spread of the detail, by ROUGH_HEIGHT_M


@dataclass(frozen=True)
class StitchRecord:
    """Which patch lies where: what finer levels read the same ground of Earth by."""

    centre: F64  # (m, 3) unit vectors of the laid blocks' centres on the planet
    patch: I64  # (m,) the patch each block took
    position: I64  # (m,) and in which of its eight positions
    block: NDArray[np.int16]  # (n, LAYERS) the blocks that make up each node's detail, -1 for none
    share: F32  # (n, LAYERS) each one's part of it, together 1 where a block lies
    base_m: F64  # (n,) the planet's own broad heights that the detail stands on


@dataclass(frozen=True)
class StitchedRelief:
    height_m: F64  # above 0 on land, 0 at sea
    record: StitchRecord

    @property
    def blocks(self) -> int:
        return len(self.record.patch)

    @property
    def patches(self) -> int:
        """How many different patches the blocks took."""
        return len(np.unique(self.record.patch))


def signed_root(height_m: NDArray[np.floating]) -> NDArray[np.floating]:
    """Square roots with the sign kept: relief differences weigh more on low ground."""
    return np.sign(height_m) * np.sqrt(np.abs(height_m))


def coastal_fall(fall: F64, broad_m: F64, coast_m: F64) -> F64:
    """Earth's mean height over broad height at these broad heights and coast distances."""
    row = np.interp(coast_m / 1e3, _COAST_MIDDLE_KM, np.arange(len(_COAST_MIDDLE_KM)))
    column = np.interp(
        np.log(np.maximum(broad_m, 20)), np.log(_HEIGHT_MIDDLE_M),
        np.arange(len(_HEIGHT_MIDDLE_M)),
    )
    return np.asarray(map_coordinates(fall, [row, column], order=1, mode="nearest"))


def median_roughness(broad_m: F64, rough_m: F64) -> F64:
    """Median roughness in the bins of ROUGH_HEIGHT_M (NaN where a bin holds no node)."""
    which = np.digitize(np.maximum(broad_m, ROUGH_HEIGHT_M[0]), ROUGH_HEIGHT_M) - 1
    return np.array([
        np.median(rough_m[which == i]) if (which == i).any() else np.nan
        for i in range(len(ROUGH_HEIGHT_M) - 1)
    ])


def tangent_axes(centre: F64) -> tuple[F64, F64]:
    east = np.cross([0.0, 0.0, 1.0], centre)
    length = float(np.linalg.norm(east))
    east = east / length if length > 1e-9 else np.array([1.0, 0.0, 0.0])
    return east, np.cross(centre, east)


def block_points(centre: F64, x_m: F64, y_m: F64, radius_m: float) -> F64:
    """Unit vectors ``x_m`` east and ``y_m`` north of a centre (azimuthal equidistant)."""
    east, north = tangent_axes(centre)
    angle = np.hypot(x_m, y_m) / radius_m
    scale = np.sinc(angle / np.pi) / radius_m
    return (
        np.cos(angle)[..., None] * centre
        + (scale * x_m)[..., None] * east + (scale * y_m)[..., None] * north
    )


def block_offsets(centre: F64, points: F64, radius_m: float) -> tuple[F64, F64]:
    """The inverse of ``block_points``."""
    east, north = tangent_axes(centre)
    x, y = points @ east, points @ north
    across = np.hypot(x, y)
    scale = np.divide(
        np.arctan2(across, points @ centre), across, out=np.ones_like(across),
        where=across > 1e-12,
    ) * radius_m
    return scale * x, scale * y


def cell_offsets() -> tuple[F64, F64]:
    """East and north offsets (m) of a block's cells from its centre."""
    along = (np.arange(BLOCK) - HALF) * CELL_M
    x, y = np.meshgrid(along, -along)
    return np.asarray(x, np.float64), np.asarray(y, np.float64)


def spiral(count: int, turn: float) -> F64:
    """Unit vectors spread evenly over the sphere, from pole to pole."""
    i = np.arange(count) + 0.5
    z = 1 - 2 * i / count
    angle = i * np.pi * (3 - 5**0.5) + turn
    across = np.sqrt(1 - z * z)
    return np.stack([across * np.cos(angle), across * np.sin(angle), z], axis=1)


def _positions(values: F32) -> F32:
    """Patches in their eight positions: (n, 8, cells)."""
    turned = [np.rot90(values, k, (1, 2)) for k in range(4)]
    both = turned + [t[..., ::-1] for t in turned]
    return np.stack([t.reshape(len(values), -1) for t in both], axis=1)


def placed(patch: F32, position: int) -> F32:
    """One patch in one of the positions of ``_positions``."""
    turned = np.rot90(patch, position % 4)
    return turned[:, ::-1] if position > 3 else turned


def _seam(old: F32, new: F32, laid: B) -> B:
    """Where a new block replaces the old relief: its side of the cheapest cut."""
    edge = np.zeros(laid.shape, dtype=bool)
    edge[[0, -1]] = edge[:, [0, -1]] = True
    keep = edge & laid
    if not keep.any():
        return np.ones(laid.shape, dtype=bool)
    core = ~laid
    if not core.any():
        middle = slice(BLOCK // 2 - 3, BLOCK // 2 + 3)
        core[middle, middle] = True
    size = laid.size
    index = np.arange(size).reshape(laid.shape)
    cost = np.abs(old - new)
    never = 10**8
    inside, outside = size, size + 1
    rows, columns, capacities = [], [], []
    for a, b in (
        (np.s_[:, :-1], np.s_[:, 1:]), (np.s_[:-1], np.s_[1:]),
    ):
        both = laid[a] & laid[b]
        capacity = np.where(both, (cost[a] + cost[b]) * 10 + 20, never).astype(np.int64).ravel()
        rows += [index[a].ravel(), index[b].ravel()]
        columns += [index[b].ravel(), index[a].ravel()]
        capacities += [capacity, capacity]
    rows += [np.full(int(core.sum()), inside), index[keep]]
    columns += [index[core], np.full(int(keep.sum()), outside)]
    capacities += [np.full(int(core.sum()), never), np.full(int(keep.sum()), never)]
    graph = csr_matrix(
        (np.concatenate(capacities).astype(np.int32),
         (np.concatenate(rows), np.concatenate(columns))),
        shape=(size + 2, size + 2),
    )
    left = graph - maximum_flow(graph, inside, outside).flow
    left.data[left.data < 0] = 0
    left.eliminate_zeros()
    side = np.zeros(size + 2, dtype=bool)
    side[breadth_first_order(left, inside, return_predecessors=False)] = True
    return side[:size].reshape(laid.shape)


def _expected_roughness(library: ReliefLibrary, broad_m: F64, rough_m: F64, land: B) -> F64:
    """The planet's roughness, scaled so that its median at each height is Earth's."""
    own = median_roughness(broad_m[land], rough_m[land])
    known = np.isfinite(own) & (own > 1)
    if not known.any():
        return rough_m
    middle = np.log(ROUGH_HEIGHT_M[:-1] * ROUGH_HEIGHT_M[1:]) / 2
    shift = np.log(library.roughness[known] / own[known])
    return rough_m * np.exp(np.interp(np.log(np.maximum(broad_m, 20)), middle[known], shift))


def patch_relief(
    library: ReliefLibrary, patch: int, position: int, x_m: F64, y_m: F64, spacing_m: float
) -> F64:
    """A patch's relief at offsets from its block's centre, for a mesh of ``spacing_m``."""
    cells = placed(library.detail_m[patch], position)
    if spacing_m > 1.5 * CELL_M:
        # Cells finer than the mesh are averaged, or nodes would catch single peaks.
        cells = gaussian_filter(cells, 0.4 * spacing_m / CELL_M)
    return np.asarray(map_coordinates(
        cells.astype(np.float64), [HALF - y_m / CELL_M, HALF + x_m / CELL_M],
        order=3, mode="nearest",
    ))


def hollows(
    library: ReliefLibrary, patch: int, position: int, x_m: F64, y_m: F64, base_m: F64
) -> F64:
    """How deep a patch's hollows stay over ``base_m``, 0 to 1.

    A patch from higher ground would dig below the sea: its hollows shrink with the base.
    """
    under = map_coordinates(
        placed(library.base_m[patch], position).astype(np.float64),
        [
            (HALF - y_m / CELL_M - COARSE.start) / COARSE.step,
            (HALF + x_m / CELL_M - COARSE.start) / COARSE.step,
        ],
        order=1, mode="nearest",
    )
    return np.minimum(1.0, base_m / np.maximum(under, 1.0))


def shallower(relief_m: F64, share: F64) -> F64:
    """Relief with its hollows, not its hills, scaled by ``share``."""
    return np.where(relief_m < 0, relief_m * share, relief_m)


def drained(mesh: SphereMesh, land: B, height_m: F64) -> F64:
    """``height_m`` with an outlet cut from every hollow and each cut opened to a valley."""
    water = ~land
    # Rivers end above the sea, so that the ground beside their mouths stays land.
    height_m = np.where(land, height_m, LAND_FLOOR_M - VALLEY_STEP_M)
    bed = priority_breach(height_m, water, mesh.ptr, mesh.nbr, VALLEY_STEP_M)
    valleys = opened(mesh, land, height_m, bed)
    return np.where(
        land, priority_breach(valleys, water, mesh.ptr, mesh.nbr, VALLEY_STEP_M), 0.0
    )


def opened(mesh: SphereMesh, land: B, height_m: F64, bed_m: F64) -> F64:
    """``bed_m`` with the ground lowered beside every cut that it makes into ``height_m``.

    The more water a river gathers, the farther its cut reaches, and a deep cut reaches less
    far than a shallow one. Ground above the river loses what is left of the cut there, or
    its own height above the river where that is less, blended where the two are alike: it
    never sinks below the river, and the valley's floor and sides have no edges.
    """
    water = ~land
    receiver, _ = steepest_receivers(
        bed_m, water, mesh.ptr, mesh.nbr, mesh.length_m, np.full(mesh.size, -1)
    )
    area = accumulate(
        downstream_order(receiver, water), receiver, water, np.where(land, mesh.area_m2, 0.0)
    )
    depth = np.where(land, height_m - bed_m, 0.0)
    half = VALLEY_HALF_M * (area / VALLEY_AREA_M2) ** VALLEY_GROWTH / (1 + depth / VALLEY_DEEP_M)
    left, river = reach_of_cuts(
        depth, half, land, mesh.ptr, mesh.nbr, mesh.length_m, VALLEY_LEAST_M
    )
    above = np.maximum(bed_m - bed_m[river], 0.0)
    return bed_m - above * left / np.maximum(np.cbrt(above**3 + left**3), 1e-9)


def stitch_relief(
    mesh: SphereMesh,
    land: B,
    coast_m: F64,
    height_m: F64,
    library: ReliefLibrary,
    seed: int,
    on_block: Callable[[int, int], None] | None = None,
) -> StitchedRelief:
    """Earth's relief over the broad heights of ``height_m``; the sea keeps 0."""
    rng = np.random.default_rng(seed)
    radius = mesh.radius_m
    spread = land_smoother(mesh, land, BROAD_M)
    broad = np.where(land, spread(np.where(land, height_m, 0.0)), 0.0)
    rough = np.sqrt(np.maximum(spread(np.where(land, height_m - broad, 0.0) ** 2), 0.0))
    rough = np.sqrt(_expected_roughness(library, broad, rough, land))
    base = np.where(land, broad * coastal_fall(library.fall, broad, coast_m), 0.0)
    base_root = signed_root(base)

    shapes = _positions(np.asarray(signed_root(library.base_m), dtype=np.float32))
    sturdy = np.sqrt(np.maximum(library.rough_m, 0.0))
    near_on_earth = KDTree(library.place).query_ball_point(library.place, 350e3 / 6371e3)
    used = np.zeros(len(sturdy), dtype=np.float32)

    tree = KDTree(mesh.xyz)
    centres = spiral(
        max(12, round(4 * np.pi * (radius / APART_M) ** 2)), rng.uniform(0, 2 * np.pi)
    )
    reach = 2 * np.sin(min(HALF * CELL_M * 2**0.5 / radius, np.pi) / 2)
    x_cells, y_cells = cell_offsets()
    detail = np.zeros(mesh.size)
    done = np.zeros(mesh.size, dtype=bool)
    laid_blocks: list[tuple[F64, int, int]] = []
    block = np.full((mesh.size, LAYERS), -1, dtype=np.int16)
    part = np.zeros((mesh.size, LAYERS), dtype=np.float32)
    for number, centre in enumerate(centres):
        if on_block is not None:
            on_block(number, len(centres))
        nodes = np.asarray(tree.query_ball_point(centre, reach), dtype=np.int64)
        nodes = nodes[land[nodes]]
        x, y = block_offsets(centre, mesh.xyz[nodes], radius)
        inside = (np.abs(x) < HALF * CELL_M) & (np.abs(y) < HALF * CELL_M)
        nodes, x, y = nodes[inside], x[inside], y[inside]
        if len(nodes) == 0 or done[nodes].all():
            continue
        at = np.asarray(
            tree.query(block_points(centre, x_cells, y_cells, radius), workers=-1)[1]
        )
        ground = land[at]
        laid = done[at] & ground
        old = np.where(laid, detail[at], 0.0).astype(np.float32)
        few = at[COARSE, COARSE]
        seen = land[few].ravel()
        if seen.any():
            wanted = base_root[few].ravel()[seen].astype(np.float32)
            score = ((shapes[:, :, seen] - wanted) ** 2).mean(axis=2)
        else:
            score = np.zeros(shapes.shape[:2], dtype=np.float32)
        wanted_rough = float(rough[at[ground]].mean() if ground.any() else rough[nodes].mean())
        score = score + (
            (ROUGH_WEIGHT * (sturdy - wanted_rough)) ** 2 + REUSE_WEIGHT * used
        )[:, None]
        best = np.argsort(score, axis=None, kind="stable")[:SHORTLIST]
        patches, positions = np.unravel_index(best, score.shape)
        offered = np.stack([
            placed(library.detail_m[p], int(k))
            for p, k in zip(patches, positions, strict=True)
        ])
        total = score[patches, positions]
        if laid.any():
            there, mine = old[laid], offered[:, laid]
            misfit = ((mine - there) ** 2).mean(axis=1)
            total = total + JOIN_WEIGHT * misfit / (
                (mine**2).mean(axis=1) + (there**2).mean() + 900
            )
        pick = int(np.argmin(total))
        patch = offered[pick]
        used[near_on_earth[int(patches[pick])]] += 1
        laid_blocks.append((centre, int(patches[pick]), int(positions[pick])))
        # The sea holds no relief to part, so it goes with whichever block reaches it.
        taken = _seam(old, patch, laid) | (ground & ~laid)
        share = np.where(laid, gaussian_filter(taken.astype(np.float64), SOFTENING), 1.0)
        rows, columns = HALF - y / CELL_M, HALF + x / CELL_M
        weight = np.where(
            done[nodes], map_coordinates(share, [rows, columns], order=1, mode="nearest"), 1.0
        )
        laid_here = shallower(
            patch_relief(library, int(patches[pick]), int(positions[pick]), x, y, mesh.spacing_m),
            hollows(library, int(patches[pick]), int(positions[pick]), x, y, base[nodes]),
        )
        detail[nodes] = detail[nodes] * (1 - weight) + laid_here * weight
        done[nodes] = True
        here = part[nodes] * (1 - weight[:, None]).astype(np.float32)
        least = np.argmin(here, axis=1)
        row = np.arange(len(nodes))
        here[row, least] = weight
        numbers = block[nodes]
        numbers[row, least] = len(laid_blocks) - 1
        block[nodes], part[nodes] = numbers, here
    # Nodes between the corners of blocks, if any, keep the base alone.
    height = drained(mesh, land, np.where(land, np.maximum(base + detail, LAND_FLOOR_M), 0.0))
    part /= np.maximum(part.sum(axis=1, keepdims=True), 1e-9)
    block[part <= 0] = -1
    return StitchedRelief(height, StitchRecord(
        np.array([b[0] for b in laid_blocks]).reshape(-1, 3),
        np.array([b[1] for b in laid_blocks], dtype=np.int64),
        np.array([b[2] for b in laid_blocks], dtype=np.int64), block, part, base,
    ))
