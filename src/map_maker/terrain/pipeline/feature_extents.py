# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Extents of natural features as world-fixed cells (LW-I6).

Cells are those of the equiangular cubed sphere of ``planet_grid``: ``2**level``
cells along each face edge, faces in the order of ``FACE_AXES`` and the angles ``a``,
``b`` as ``face_angles`` gives them. A cell's index is ``face * 4**level`` plus its
Morton number, in which bit ``2k + 1`` is bit ``k`` of ``i`` (along ``a``) and bit
``2k`` is bit ``k`` of ``j`` (along ``b``). So the cells of a quadtree block are one
run of indices, an extent is stored as sorted half-open ranges of indices, and a
cell's index at a coarser level is its index shifted right by two bits per level.

A feature's extent is the cells of one level whose centres' nearest node belongs to
it; a point feature has its anchor's cell. The level is the coarsest whose cells at a
face's centre are at most ``EXTENT_CELL_SPACINGS`` of the mesh spacing.
"""

from dataclasses import dataclass
from math import pi

import numpy as np
from numpy.typing import NDArray
from scipy.spatial import KDTree

from map_maker.terrain.domain.features import EXTENT_CELL_SPACINGS
from map_maker.terrain.pipeline.planet_grid import face_angles, face_points

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]

MAX_LEVEL = 26  # indices stay within 63 bits


def _check_level(level: int) -> int:
    if not 0 <= level <= MAX_LEVEL:
        raise ValueError(f"Cell level must be 0 to {MAX_LEVEL}, not {level}.")
    return level


def morton(i: I64, j: I64, level: int) -> I64:
    """Morton numbers of cells ``(i, j)`` of a face at ``level``."""
    out = np.zeros(np.shape(i), dtype=np.int64)
    for bit in range(_check_level(level)):
        out |= ((i >> bit) & 1) << (2 * bit + 1)
        out |= ((j >> bit) & 1) << (2 * bit)
    return out


def unmorton(number: I64, level: int) -> tuple[I64, I64]:
    """The cells ``(i, j)`` of Morton numbers at ``level``."""
    i = np.zeros(np.shape(number), dtype=np.int64)
    j = np.zeros(np.shape(number), dtype=np.int64)
    for bit in range(_check_level(level)):
        i |= ((number >> (2 * bit + 1)) & 1) << bit
        j |= ((number >> (2 * bit)) & 1) << bit
    return i, j


def cell_index(face: I64, i: I64, j: I64, level: int) -> I64:
    """Indices of cells ``level/face/i/j``."""
    return np.asarray(face, dtype=np.int64) * 4**level + morton(
        np.asarray(i, dtype=np.int64), np.asarray(j, dtype=np.int64), level
    )


def cell_parts(index: I64, level: int) -> tuple[I64, I64, I64]:
    """Face, ``i`` and ``j`` of cell indices at ``level``."""
    index = np.asarray(index, dtype=np.int64)
    face = index // 4**level
    i, j = unmorton(index % 4**level, level)
    return face, i, j


def face_cells(xyz: F64, level: int) -> tuple[I64, I64, I64]:
    """Face, ``i`` and ``j`` of the cells at ``level`` holding unit vectors ``xyz``."""
    face, a, b = face_angles(np.atleast_2d(xyz))
    edge = 2 ** _check_level(level)
    width = pi / 2 / edge
    i = np.clip(np.floor((a + pi / 4) / width).astype(np.int64), 0, edge - 1)
    j = np.clip(np.floor((b + pi / 4) / width).astype(np.int64), 0, edge - 1)
    return face, i, j


def cells_at(xyz: F64, level: int) -> I64:
    """Indices of the cells at ``level`` holding unit vectors ``xyz``."""
    return cell_index(*face_cells(xyz, level), level)


def cell_centres(level: int, face: int) -> tuple[I64, F64]:
    """Indices and centres (unit vectors) of every cell of one face at ``level``."""
    edge = 2 ** _check_level(level)
    i, j = (part.ravel() for part in np.meshgrid(np.arange(edge), np.arange(edge), indexing="ij"))
    width = pi / 2 / edge
    centres = face_points(
        np.full(i.size, face), -pi / 4 + (i + 0.5) * width, -pi / 4 + (j + 0.5) * width
    )
    return cell_index(np.full(i.size, face), i, j, level), centres


def extent_level(radius_m: float, spacing_m: float) -> int:
    """The coarsest level whose cells at a face's centre span at most
    ``EXTENT_CELL_SPACINGS`` of the mesh spacing."""
    level = 0
    while pi / 2 * radius_m / 2**level > EXTENT_CELL_SPACINGS * spacing_m:
        level += 1
        if level > MAX_LEVEL:
            raise ValueError("The mesh is too fine for feature extents.")
    return level


@dataclass(frozen=True)
class CellOwners:
    """Per mesh node, the cells at ``level`` whose centres lie nearest to it (CSR)."""

    level: int
    ptr: I64
    cells: I64  # sorted within each node

    @classmethod
    def of(cls, xyz: F64, level: int) -> CellOwners:
        tree = KDTree(xyz)
        owner = np.empty(6 * 4**level, dtype=np.int64)
        index = np.empty(6 * 4**level, dtype=np.int64)
        per_face = 4**level
        for face in range(6):
            cells, centres = cell_centres(level, face)
            index[face * per_face:(face + 1) * per_face] = cells
            owner[face * per_face:(face + 1) * per_face] = tree.query(centres)[1]
        order = np.lexsort((index, owner))
        ptr = np.zeros(len(xyz) + 1, dtype=np.int64)
        np.add.at(ptr, owner + 1, 1)
        return cls(level, np.cumsum(ptr), index[order])

    def extent(self, nodes: I64) -> I64:
        """Ranges of the cells owned by ``nodes``."""
        nodes = np.asarray(nodes, dtype=np.int64)
        count = self.ptr[nodes + 1] - self.ptr[nodes]
        total = int(count.sum())
        if total == 0:
            return np.zeros((0, 2), dtype=np.int64)
        start = np.repeat(self.ptr[nodes] - (np.cumsum(count) - count), count)
        cells = np.sort(self.cells[start + np.arange(total)])
        return ranges_of(cells)


def ranges_of(cells: I64) -> I64:
    """Sorted half-open ranges ``(start, end)`` covering sorted unique cells."""
    if cells.size == 0:
        return np.zeros((0, 2), dtype=np.int64)
    breaks = np.flatnonzero(np.diff(cells) != 1)
    starts = np.concatenate(([cells[0]], cells[breaks + 1]))
    ends = np.concatenate((cells[breaks] + 1, [cells[-1] + 1]))
    return np.stack((starts, ends), axis=1).astype(np.int64)


def cells_of(ranges: I64) -> I64:
    """The cells of sorted half-open ranges."""
    if len(ranges) == 0:
        return np.zeros(0, dtype=np.int64)
    length = ranges[:, 1] - ranges[:, 0]
    return np.repeat(ranges[:, 0] - (np.cumsum(length) - length), length) + np.arange(
        int(length.sum())
    )


def coarsen(ranges: I64, level: int, coarser: int) -> I64:
    """Ranges at ``level`` as ranges of the cells that hold them at ``coarser``."""
    if coarser > level:
        raise ValueError("A coarser level must not be finer.")
    if len(ranges) == 0 or coarser == level:
        return ranges
    shift = 2 * (level - coarser)
    starts = ranges[:, 0] >> shift
    ends = ((ranges[:, 1] - 1) >> shift) + 1
    # Ranges stay sorted; merge those that now touch or overlap.
    reach = np.maximum.accumulate(ends)
    new = np.concatenate(([True], starts[1:] > reach[:-1]))
    group = np.cumsum(new) - 1
    merged_end = np.zeros(int(group[-1]) + 1, dtype=np.int64)
    np.maximum.at(merged_end, group, ends)
    return np.stack((starts[new], merged_end), axis=1)


def cap(xyz: F64) -> F64:
    """The normalised mean of unit vectors and the largest angle from it (radians).

    Points with no mean direction (spread round the sphere) give a cap of pi.
    """
    mean = xyz.mean(axis=0)
    norm = float(np.linalg.norm(mean))
    if norm < 1e-9:
        return np.array([*xyz[0], pi])
    centre = mean / norm
    angle = float(np.arccos(np.clip(xyz @ centre, -1.0, 1.0)).max())
    return np.array([*centre, angle])


def memberships(nodes: list[I64], order: I64, count: int) -> NDArray[np.int32]:
    """Per node, the last feature in ``order`` whose ``nodes`` hold it (-1 for none)."""
    out = np.full(count, -1, dtype=np.int32)
    for k in order:
        out[nodes[int(k)]] = k
    return out
