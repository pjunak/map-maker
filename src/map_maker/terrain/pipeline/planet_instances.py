# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Instances: trees and map symbols at world-fixed points of nested cells (ADR-0169).

Level ``k`` splits each face of the equiangular cubed sphere (``planet_grid``) into
2^k x 2^k cells (4.49 m at level 21 on a planet of 6,000 km radius). Every cell holds
one point: its parent's point when that lies inside it, and otherwise a new one,
placed anywhere in the cell by a hash of the cell. So each point lies anywhere in its
cell, the points of level k are among those of level k + 1, and the point of any cell
follows from the cell alone: nothing is stored, and overlapping maps find the same
points.

A point's first level is the coarsest that holds it. Its rank orders the points by
first level and then by a hash, the mark: points of first level ``f`` rank from
4^(f - 1) to 4^f, so wherever the rank is under ``t``, there are ``t`` points per
level-0 cell area. A point shows where its rank is under the density of its place
times the budget of the zoom (the share of instances the map draws) times the area
of a level-0 cell at the point. That area corrects for the size of the cells, which
shrink to 0.77 of a face centre's towards its corners. So a coarser zoom shows a part
of what a finer one shows, at the asked density everywhere.

A stream with a gap drops every candidate (a point of its finest level) that has
one with a smaller order hash within the gap, whether or not that one shows. Order and
mark are separate hashes, so crowding keeps as many low as high ranks, and the
survivors keep the asked density once it is divided by the share of candidates a gap
leaves (``gap_survival``).
"""

from dataclasses import dataclass
from functools import cache
from math import ceil, floor, log, pi, sqrt

import numpy as np
from numpy.typing import NDArray
from scipy.spatial import KDTree

from map_maker.terrain.domain.seeds import stage_seed
from map_maker.terrain.pipeline.planet_grid import FACE_AXES, face_points, hashed_uniform

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]
type U64 = NDArray[np.uint64]
type B = NDArray[np.bool_]

MAX_LEVEL = 24  # 0.56 m cells at a face centre on a planet of 6,000 km radius
STAGE_PREFIX = "instances."
# Hash purposes: the position within the cell of birth, the mark and the order.
_ALONG, _ACROSS, _MARK, _ORDER = 1, 2, 3, 4
OWN_HASHES = 16  # purposes from here on are free for a stream's users (``Points.hashed``)


@dataclass(frozen=True, slots=True)
class Stream:
    """One kind of instance: its own hashes, finest level and spacing.

    Candidates are the points of ``level``. With a ``gap_m``, candidates closer than
    that to one of smaller order are dropped.
    """

    name: str
    level: int
    gap_m: float = 0.0

    def __post_init__(self) -> None:
        if not 0 <= self.level <= MAX_LEVEL:
            raise ValueError(f"Instance levels run from 0 to {MAX_LEVEL}.")
        if not 0 <= self.gap_m < 100:
            raise ValueError("Instance gaps must be from 0 to 100 m.")

    def salt(self, seed: int) -> int:
        """The stream's own hash salt in the world of master ``seed``."""
        return stage_seed(seed, STAGE_PREFIX + self.name)


TREES = Stream("trees", 21, 3.0)


@dataclass(frozen=True, slots=True)
class Points:
    """Points of one stream; ``kept`` is False for candidates its gap drops."""

    ident: U64  # the cell of birth: unique within a stream
    xyz: F64  # unit vectors
    first: I64  # coarsest level that holds the point
    rank: F64  # points ranked before it, per level-0 cell
    area0_m2: F64  # area of a level-0 cell at the point
    kept: B
    salt: int
    survival: F64  # share of candidates near the point that the gap keeps

    def __len__(self) -> int:
        return len(self.ident)

    def shows(self, density_per_m2: F64 | float) -> B:
        """Points shown at ``density_per_m2`` (density of the place times budget of the zoom)."""
        return self.kept & (self.rank < density_per_m2 * self.area0_m2 / self.survival)

    def hashed(self, purpose: int) -> F64:
        """A uniform number in [0, 1) fixed to each point, for sizes and kinds."""
        if purpose < OWN_HASHES:
            raise ValueError(f"Hash purposes below {OWN_HASHES} belong to the generator.")
        return _hash(self.ident, self.salt, purpose)

    def take(self, mask: B) -> Points:
        return Points(
            self.ident[mask], self.xyz[mask], self.first[mask], self.rank[mask],
            self.area0_m2[mask], self.kept[mask], self.salt, self.survival[mask],
        )


def cell_edge_m(level: int, planet_m: float) -> float:
    """Cell edge at a face centre (m)."""
    return planet_m * pi / 2 / 2**level


def level_for(stream: Stream, density_per_m2: float, planet_m: float) -> int:
    """The coarsest level whose points hold every point shown at ``density_per_m2``."""
    if stream.gap_m > 0:
        return stream.level
    # A level-0 cell is largest at a face centre: (pi / 2)^2 planet radii squared.
    most = density_per_m2 * (pi / 2 * planet_m) ** 2
    need = ceil(log(most, 4)) if most > 1 else 0
    return min(max(need, 0), stream.level)


def instances(
    stream: Stream,
    seed: int,
    planet_m: float,
    density_per_m2: float,
    centre: F64 | None = None,
    radius_m: float = 0.0,
) -> Points:
    """Points of ``stream`` that a density up to ``density_per_m2`` can show.

    Within ``radius_m`` of ``centre`` (a unit vector), or on the whole sphere when
    ``centre`` is None. A gap is applied to the candidates there.
    """
    level = level_for(stream, density_per_m2, planet_m)
    salt = stream.salt(seed)
    if centre is None:
        face, i, j = sphere_cells(level)
        found = _points(level, face, i, j, salt, planet_m)
        inside = np.ones(len(found.ident), dtype=bool)
    else:
        centre = centre / np.linalg.norm(centre)
        reach = (radius_m + stream.gap_m) / planet_m
        face, i, j = cap_cells(level, centre, reach)
        found = _points(level, face, i, j, salt, planet_m)
        found = found.take(found.xyz @ centre >= np.cos(reach))
        inside = found.xyz @ centre >= np.cos(radius_m / planet_m)
    if stream.gap_m > 0:
        crowd = crowded(found, stream.gap_m * stream.gap_m / planet_m**2)
        cell_m2 = found.area0_m2 / 4.0**stream.level
        found = Points(
            found.ident, found.xyz, found.first, found.rank, found.area0_m2, ~crowd, salt,
            gap_survival(stream.gap_m**2 / cell_m2),
        )
    return found.take(inside)


def sphere_cells(level: int) -> tuple[I64, I64, I64]:
    """Face, row and column of every cell of ``level``."""
    n = 2**level
    face, i, j = np.mgrid[0:6, 0:n, 0:n]
    return face.ravel().astype(np.int64), i.ravel().astype(np.int64), j.ravel().astype(np.int64)


def cap_cells(level: int, centre: F64, angle: float) -> tuple[I64, I64, I64]:
    """Face, row and column of the cells of ``level`` that may hold points within
    ``angle`` radians of ``centre`` (a unit vector)."""
    if not 0 <= angle < pi / 3:
        raise ValueError("Instance caps need a radius under a sixth of the circumference.")
    e1 = np.cross([0.0, 0.0, 1.0], centre)
    e1 = e1 / np.linalg.norm(e1) if np.linalg.norm(e1) > 1e-9 else np.array([1.0, 0.0, 0.0])
    e2 = np.cross(centre, e1)
    theta = np.linspace(0, 2 * pi, 720, endpoint=False)
    rim = np.cos(angle) * centre + np.sin(angle) * (
        np.cos(theta)[:, None] * e1 + np.sin(theta)[:, None] * e2
    )
    rim = np.vstack((rim, centre))
    n = 2**level
    width = pi / 2 / n
    # The rim is sampled every half degree; between samples it bulges past their
    # chord by under 1e-5 of the cap's radius, within the margin of one cell for any
    # cap of fewer than 1e10 cells.
    faces, rows, columns = [], [], []
    for face, (normal, u, v) in enumerate(FACE_AXES):
        depth = rim @ normal
        if float(depth.max()) <= 0:
            continue
        ahead = rim[depth > 1e-9]
        a = np.arctan(np.clip(ahead @ u / (ahead @ normal), -1, 1))
        b = np.arctan(np.clip(ahead @ v / (ahead @ normal), -1, 1))
        # A cap that holds the face's whole edge reaches it everywhere along it.
        i0 = max(floor((float(a.min()) + pi / 4) / width) - 1, 0)
        i1 = min(ceil((float(a.max()) + pi / 4) / width) + 1, n)
        j0 = max(floor((float(b.min()) + pi / 4) / width) - 1, 0)
        j1 = min(ceil((float(b.max()) + pi / 4) / width) + 1, n)
        if i0 >= i1 or j0 >= j1:
            continue
        ii, jj = np.mgrid[i0:i1, j0:j1]
        faces.append(np.full(ii.size, face, dtype=np.int64))
        rows.append(ii.ravel().astype(np.int64))
        columns.append(jj.ravel().astype(np.int64))
    if not faces:
        empty = np.zeros(0, dtype=np.int64)
        return empty, empty, empty
    return np.concatenate(faces), np.concatenate(rows), np.concatenate(columns)


def _key(level: int | I64, face: I64, i: I64, j: I64) -> U64:
    """A cell's identity: level, face and its row and column (each under 2^28)."""
    lv = np.asarray(level, dtype=np.uint64)
    return (
        (lv << np.uint64(59))
        | (face.astype(np.uint64) << np.uint64(56))
        | (i.astype(np.uint64) << np.uint64(28))
        | j.astype(np.uint64)
    )


def _hash(key: U64, salt: int, purpose: int) -> F64:
    return hashed_uniform(key, (salt << 8) | purpose)


def _points(level: int, face: I64, i: I64, j: I64, salt: int, planet_m: float) -> Points:
    """The point of each cell (face, i, j) of ``level``.

    Each point is carried down from its cell of birth as a position within that cell
    (``along``, ``across`` in [0, 1)); whether it lies in a finer cell is decided on
    exact powers of two, so every map draws the same tree of points.
    """
    count = len(face)
    first, born_i, born_j, along, across = _carried(level, face, i, j, salt)
    ident = _key(first, face, born_i, born_j)
    width = pi / 2 / 2.0**first
    a = -pi / 4 + (born_i + along) * width
    b = -pi / 4 + (born_j + across) * width
    x, y = np.tan(a), np.tan(b)
    area0 = (pi / 2 * planet_m) ** 2 * (1 + x * x) * (1 + y * y) / (1 + x * x + y * y) ** 1.5
    mark = _hash(ident, salt, _MARK)
    rank = np.where(first == 0, mark, 4.0 ** (first - 1) * (1 + 3 * mark))
    return Points(
        ident, face_points(face, a, b), first, rank, area0, np.ones(count, dtype=bool), salt,
        np.ones(count),
    )


_SHARED_LEVELS = 5  # cells this many levels up are worked out once for all their children


def _carried(
    level: int, face: I64, i: I64, j: I64, salt: int
) -> tuple[I64, I64, I64, F64, F64]:
    """First level, cell of birth and position in it of each cell's point."""
    if level > _SHARED_LEVELS:
        start = level - _SHARED_LEVELS
        up_i, up_j = i >> _SHARED_LEVELS, j >> _SHARED_LEVELS
        _, index, inverse = np.unique(
            _key(start, face, up_i, up_j), return_index=True, return_inverse=True
        )
        up_first, up_born_i, up_born_j, up_along, up_across = _carried(
            start, face[index], up_i[index], up_j[index], salt
        )
        first, born_i, born_j = up_first[inverse], up_born_i[inverse], up_born_j[inverse]
        along, across = up_along[inverse], up_across[inverse]
    else:
        start = 0
        first = np.zeros(len(face), dtype=np.int64)
        born_i = np.zeros(len(face), dtype=np.int64)
        born_j = np.zeros(len(face), dtype=np.int64)
        key = _key(0, face, born_i, born_j)
        along, across = _hash(key, salt, _ALONG), _hash(key, salt, _ACROSS)
    for m in range(start + 1, level + 1):
        cell_i, cell_j = i >> (level - m), j >> (level - m)
        scale = 2.0 ** (m - first)
        held = (
            ((born_i << (m - first)) + np.floor(along * scale).astype(np.int64) == cell_i)
            & ((born_j << (m - first)) + np.floor(across * scale).astype(np.int64) == cell_j)
        )
        new = ~held
        if not new.any():
            continue
        key = _key(m, face[new], cell_i[new], cell_j[new])
        along[new], across[new] = _hash(key, salt, _ALONG), _hash(key, salt, _ACROSS)
        first[new], born_i[new], born_j[new] = m, cell_i[new], cell_j[new]
    return first, born_i, born_j, along, across


def crowded(points: Points, gap2: float) -> B:
    """Points with one of smaller order within ``sqrt(gap2)`` (unit-sphere chords).

    Whether a point is crowded depends only on the points within the gap of it,
    whatever becomes of them, so every map that holds that neighbourhood agrees.
    """
    if len(points) < 2:
        return np.zeros(len(points), dtype=bool)
    order = _hash(points.ident, points.salt, _ORDER)
    pairs = KDTree(points.xyz).query_pairs(sqrt(gap2), output_type="ndarray")
    out = np.zeros(len(points), dtype=bool)
    if len(pairs):
        p, q = pairs[:, 0], pairs[:, 1]
        out[np.where(order[p] < order[q], q, p)] = True
    return out


_SURVIVAL_CELLS = 250  # a square of candidates this many cells a side measures the curve
_SURVIVAL_RATIOS = np.linspace(0.0, 3.0, 61)


def gap_survival(ratio: F64) -> F64:
    """Share of candidates a gap keeps, by gap squared over cell area.

    Measured once on a plane of square cells with one point anywhere in each, as
    the sphere's cells hold them; cells there are near-square, so the share depends
    on this ratio alone. Beyond the measured ratios the share is extrapolated flat.
    """
    return np.interp(ratio, _SURVIVAL_RATIOS, _survival_curve())


@cache
def _survival_curve() -> F64:
    n = _SURVIVAL_CELLS
    i, j = np.mgrid[0:n, 0:n]
    key = _key(MAX_LEVEL, np.zeros(n * n, dtype=np.int64), i.ravel(), j.ravel())
    x = i.ravel() + _hash(key, 0, _ALONG)
    y = j.ravel() + _hash(key, 0, _ACROSS)
    order = _hash(key, 0, _ORDER)
    reach = float(sqrt(_SURVIVAL_RATIOS[-1]))
    pairs = KDTree(np.column_stack((x, y))).query_pairs(reach, output_type="ndarray")
    gaps = np.hypot(x[pairs[:, 0]] - x[pairs[:, 1]], y[pairs[:, 0]] - y[pairs[:, 1]])
    loser = np.where(order[pairs[:, 0]] < order[pairs[:, 1]], pairs[:, 1], pairs[:, 0])
    inner = (x > reach) & (x < n - reach) & (y > reach) & (y < n - reach)
    shares = np.ones(len(_SURVIVAL_RATIOS))
    for k, ratio in enumerate(_SURVIVAL_RATIOS[1:], start=1):
        out = np.zeros(n * n, dtype=bool)
        out[loser[gaps < sqrt(ratio)]] = True
        shares[k] = float(1 - out[inner].mean())
    return shares
