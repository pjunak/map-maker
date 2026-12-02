# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Irregular spherical process mesh: jittered Fibonacci nodes + spherical Delaunay.

A whole-planet grid without poles, seams or eight preferred flow directions.
The convex hull of points on a sphere is their spherical Delaunay triangulation.
"""

import weakref
from collections.abc import Callable
from dataclasses import dataclass
from math import pi, sqrt

import numpy as np
from numpy.typing import NDArray
from scipy.sparse import csr_array, diags_array
from scipy.spatial import ConvexHull, KDTree

from map_maker.terrain.pipeline.planet_kernels import interpolate_to_lonlat

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]
type B = NDArray[np.bool_]

GOLDEN_ANGLE = pi * (3 - sqrt(5))
_EDGES_AT_ONCE = 1 << 20


@dataclass(frozen=True, slots=True)
class SphereMesh:
    radius_m: float
    xyz: F64  # (n, 3) unit vectors
    triangles: I64  # (t, 3), counter-clockwise seen from outside
    ptr: I64  # CSR neighbour offsets, (n + 1,)
    nbr: I64  # CSR neighbour indices
    length_m: F64  # great-circle edge length for each CSR entry
    weight: F64  # cotangent Laplacian weight for each CSR entry (dimensionless)
    area_m2: F64  # barycentric dual area per node

    @property
    def size(self) -> int:
        return len(self.xyz)

    @property
    def spacing_m(self) -> float:
        """Typical node spacing: square root of the mean node area."""
        return sqrt(float(self.area_m2.sum()) / self.size)

    @property
    def lon(self) -> F64:
        return np.arctan2(self.xyz[:, 1], self.xyz[:, 0])

    @property
    def lat(self) -> F64:
        return np.arcsin(np.clip(self.xyz[:, 2], -1, 1))


def fibonacci_nodes(count: int, seed: int, jitter: float = 0.35) -> F64:
    """Near-uniform nodes; tangent jitter (in node spacings) breaks the spiral lattice."""
    i = np.arange(count, dtype=np.float64)
    z = 1 - (2 * i + 1) / count
    r = np.sqrt(np.maximum(0.0, 1 - z * z))
    phi = i * GOLDEN_ANGLE
    p = np.stack((r * np.cos(phi), r * np.sin(phi), z), axis=1)
    if jitter > 0:
        rng = np.random.default_rng(seed)
        step = jitter * sqrt(4 * pi / count)
        offset = rng.normal(size=p.shape) * step / sqrt(2)
        offset -= np.sum(offset * p, axis=1, keepdims=True) * p
        p = p + offset
        p /= np.linalg.norm(p, axis=1, keepdims=True)
    return p


def _spherical_triangle_area(a: F64, b: F64, c: F64) -> F64:
    triple = np.abs(np.einsum("ij,ij->i", a, np.cross(b, c)))
    denominator = 1 + np.einsum("ij,ij->i", a, b) + np.einsum("ij,ij->i", b, c) + np.einsum(
        "ij,ij->i", c, a
    )
    return 2 * np.arctan2(triple, denominator)


def _cot(u: F64, v: F64) -> F64:
    return np.einsum("ij,ij->i", u, v) / np.linalg.norm(np.cross(u, v), axis=1)


def build_mesh(count: int, radius_m: float, seed: int, jitter: float = 0.35) -> SphereMesh:
    """Deterministic mesh: ``seed`` is the ``planet.mesh`` stage seed."""
    xyz = fibonacci_nodes(count, seed, jitter)
    return mesh_from_triangles(xyz, ConvexHull(xyz).simplices.astype(np.int64), radius_m)


def mesh_from_triangles(xyz: F64, triangles: I64, radius_m: float) -> SphereMesh:
    """Assemble neighbours, lengths, areas and Laplacian weights for any spherical
    triangulation of unit vectors (whole sphere or a region with a boundary).

    A table of the half-edges is 0.3 GiB at 3.2 million nodes. Each is dropped as soon
    as it has been used, and none is copied to be put in order: held together they took
    over 5 GiB, twice what a planet holds once it is loaded.
    """
    count = len(xyz)
    triangles = triangles.copy()
    a, b, c = xyz[triangles[:, 0]], xyz[triangles[:, 1]], xyz[triangles[:, 2]]
    outward = np.einsum("ij,ij->i", np.cross(b - a, c - a), a) > 0
    del a, b, c
    triangles[~outward] = triangles[~outward][:, [0, 2, 1]]
    del outward
    a, b, c = xyz[triangles[:, 0]], xyz[triangles[:, 1]], xyz[triangles[:, 2]]

    area = _spherical_triangle_area(a, b, c) * radius_m**2
    node_area = np.zeros(count)
    for k in range(3):
        np.add.at(node_area, triangles[:, k], area / 3)
    del area

    # Directed half-edges with the cotangent of the opposite (chordal) angle: every
    # triangle's edge a-b, then b-c, then c-a.
    cot = np.concatenate([_cot(a - c, b - c), _cot(b - a, c - a), _cot(c - b, a - b)]) / 2
    del a, b, c
    src = np.concatenate([triangles[:, 0], triangles[:, 1], triangles[:, 2]])
    dst = np.concatenate([triangles[:, 1], triangles[:, 2], triangles[:, 0]])
    # Symmetrize: each undirected edge appears once per adjacent triangle, as a key from
    # either end. A key holds both ends, so the ends need no ordered tables of their own.
    key = np.concatenate([src * count + dst, dst * count + src])
    del src, dst
    order = np.argsort(key, kind="stable")
    key = key[order]
    first = np.empty(len(key), dtype=bool)
    first[:1] = True
    np.not_equal(key[1:], key[:-1], out=first[1:])
    start = np.flatnonzero(first)
    del first
    # A half-edge's two keys carry its one weight.
    order %= max(len(cot), 1)
    weight = np.add.reduceat(cot[order], start)
    del order, cot
    key = key[start]
    del start
    s, d = key // count, key % count
    del key
    ptr = np.zeros(count + 1, dtype=np.int64)
    np.add.at(ptr, s + 1, 1)
    ptr = np.cumsum(ptr)
    length = _edge_lengths(xyz, s, d, radius_m)
    return SphereMesh(radius_m, xyz, triangles, ptr, d, length, weight, node_area)


def _edge_lengths(xyz: F64, s: I64, d: I64, radius_m: float) -> F64:
    """Great-circle length of every edge from node ``s`` to node ``d``, a part at a time."""
    length = np.empty(len(s))
    for at in range(0, len(s), _EDGES_AT_ONCE):
        p, q = xyz[s[at : at + _EDGES_AT_ONCE]], xyz[d[at : at + _EDGES_AT_ONCE]]
        dot = np.clip(np.einsum("ij,ij->i", p, q), -1, 1)
        length[at : at + _EDGES_AT_ONCE] = radius_m * np.arctan2(
            np.linalg.norm(np.cross(p, q), axis=1), dot
        )
    return length


def vertex_triangles(mesh: SphereMesh) -> tuple[I64, I64]:
    """CSR mapping from node to incident triangles."""
    flat = mesh.triangles.ravel()
    owner = np.repeat(np.arange(len(mesh.triangles)), 3)
    order = np.argsort(flat, kind="stable")
    ptr = np.zeros(mesh.size + 1, dtype=np.int64)
    np.add.at(ptr, flat + 1, 1)
    return np.cumsum(ptr), owner[order]


_searches: dict[int, tuple[weakref.ref[F64], I64, KDTree, I64, I64]] = {}


def mesh_search(mesh: SphereMesh) -> tuple[KDTree, I64, I64]:
    """The KD-tree of ``mesh``'s nodes and its node-to-triangle map, built once per mesh.

    Sampling fields of a 3.2M-node planet rebuilt both for every field, about
    1.2 s a field and three quarters of the time a regional window took. They
    are kept while the mesh's node array lives.
    """
    key = id(mesh.xyz)
    found = _searches.get(key)
    if found is not None and found[0]() is mesh.xyz and found[1] is mesh.triangles:
        return found[2], found[3], found[4]
    # The tree indexes a copy: it would otherwise keep the node array alive.
    tree = KDTree(mesh.xyz.copy())
    vt_ptr, vt_idx = vertex_triangles(mesh)
    alive = weakref.ref(mesh.xyz, lambda _: _searches.pop(key, None))
    _searches[key] = (alive, mesh.triangles, tree, vt_ptr, vt_idx)
    return tree, vt_ptr, vt_idx


def nearest_nodes(mesh: SphereMesh, xyz: F64) -> I64:
    """The mesh node nearest each unit vector."""
    tree = mesh_search(mesh)[0]
    return np.asarray(tree.query(xyz, workers=-1)[1], dtype=np.int64)  # pyright: ignore[reportUnknownMemberType, reportUnknownArgumentType]


def sample_field(mesh: SphereMesh, xyz: F64, values: F64) -> F64:
    """Triangle-linear interpolation of a node field at unit vectors ``xyz``."""
    _, vt_ptr, vt_idx = mesh_search(mesh)
    nearest = nearest_nodes(mesh, xyz)
    return interpolate_to_lonlat(
        np.ascontiguousarray(values, dtype=np.float64), mesh.xyz, mesh.triangles, vt_ptr, vt_idx,
        mesh.ptr, mesh.nbr, nearest, np.ascontiguousarray(xyz),
    )


def smooth_over_land(mesh: SphereMesh, values: F64, land: B, length_m: float) -> F64:
    """Graph diffusion over land, spreading roughly ``length_m``."""
    steps = min(400, max(0, round((length_m / mesh.spacing_m) ** 2)))
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    valid = land[src] & land[mesh.nbr]
    degree = np.bincount(src[valid], minlength=mesh.size).astype(np.float64)
    out = values.copy()
    for _ in range(steps):
        total = np.bincount(src[valid], weights=out[mesh.nbr[valid]], minlength=mesh.size)
        mean = np.divide(total, degree, out=out.copy(), where=degree > 0)
        out = np.where(land, 0.5 * out + 0.5 * mean, out)
    return out


def land_smoother(mesh: SphereMesh, land: B, length_m: float) -> Callable[[F64], F64]:
    """``smooth_over_land`` assembled once, for fields smoothed alike many times.

    Each diffusion step is one sparse product, several times faster than
    gathering neighbours; results agree with ``smooth_over_land`` to rounding.
    """
    steps = min(400, max(0, round((length_m / mesh.spacing_m) ** 2)))
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    valid = land[src] & land[mesh.nbr]
    degree = np.bincount(src[valid], minlength=mesh.size).astype(np.float64)
    rows, cols = src[valid], mesh.nbr[valid]
    mixing = land & (degree > 0)
    step = csr_array(
        csr_array((0.5 / degree[rows], (rows, cols)), shape=(mesh.size, mesh.size))
        + diags_array(np.where(mixing, 0.5, 1.0))
    )

    def smooth(values: F64) -> F64:
        out = np.asarray(values, dtype=np.float64)
        for _ in range(steps):
            out = step @ out
        return out

    return smooth
