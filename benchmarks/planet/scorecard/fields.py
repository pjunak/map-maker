# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Fields and measures shared by Earth and planet builds alike.

Earth's cached mesh and a build's mesh go through the same code: steepest slope, local
relief, strike, landmasses and distance past the shelf edge. Every share, median and
percentile is weighted by node area.
"""

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import KDTree

from map_maker.terrain.pipeline.planet_climate import surface_gradient, tangent_frame
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, land_smoother

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]
type B = NDArray[np.bool_]


@dataclass(frozen=True)
class Surface:
    """What the gates read from Earth's caches or from a build, on one mesh.

    ``height_m`` is the surface (bed plus ice) on land and 0 m at sea; ``depth_m`` is
    positive down at sea and 0 on land; ``keep`` is land without ice sheets.
    """

    mesh: SphereMesh
    area_m2: F64
    height_m: F64
    land: B
    keep: B
    coast_distance_m: F64
    depth_m: F64
    sea: B


def weighted_quantile(values: F64, weights: F64, q: float) -> float:
    """The value at which the cumulative weight first reaches ``q`` of the total."""
    if len(values) == 0:
        return float("nan")
    order = np.argsort(values, kind="stable")
    cumulative = np.cumsum(weights[order])
    index = min(int(np.searchsorted(cumulative, q * cumulative[-1])), len(values) - 1)
    return float(values[order][index])


def share(where: B, weights: F64, within: B) -> float:
    """Percentage of the weight of ``within`` that also lies in ``where``."""
    total = float(weights[within].sum())
    return float("nan") if total == 0 else 100 * float(weights[within & where].sum()) / total


def lonlat_deg(xyz: F64) -> tuple[F64, F64]:
    unit = xyz / np.linalg.norm(xyz, axis=1, keepdims=True)
    lon = np.degrees(np.arctan2(unit[:, 1], unit[:, 0]))
    return lon, np.degrees(np.arcsin(np.clip(unit[:, 2], -1, 1)))


def _edges(mesh: SphereMesh) -> I64:
    return np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))


def _neighbour_reduce(mesh: SphereMesh, values: F64, op: np.ufunc) -> F64:
    """``op`` over each node's neighbours; nodes without neighbours keep their value."""
    has = np.diff(mesh.ptr) > 0
    out = values.copy()
    starts = mesh.ptr[:-1][has]
    out[has] = op.reduceat(values[mesh.nbr], starts)
    return out


def steepest_slope(mesh: SphereMesh, height_m: F64, land: B) -> F64:
    """Steepest descent to any neighbour (m/m), sea neighbours at 0 m; never below 0."""
    src = _edges(mesh)
    neighbour = np.where(land[mesh.nbr], height_m[mesh.nbr], 0.0)
    drop = (height_m[src] - neighbour) / mesh.length_m
    slope = np.zeros(mesh.size)
    has = np.diff(mesh.ptr) > 0
    slope[has] = np.maximum(np.maximum.reduceat(drop, mesh.ptr[:-1][has]), 0.0)
    return slope


def local_relief(mesh: SphereMesh, height_m: F64, land: B, radius_m: float) -> F64:
    """Highest minus lowest ground within ``radius_m``, sea at 0 m.

    The window is a dilation over ``round(radius_m / spacing)`` mesh hops.
    """
    ground = np.where(land, height_m, 0.0)
    high, low = ground.copy(), ground.copy()
    for _ in range(round(radius_m / mesh.spacing_m)):
        high = np.maximum(high, _neighbour_reduce(mesh, high, np.maximum))
        low = np.minimum(low, _neighbour_reduce(mesh, low, np.minimum))
    return high - low


def strike(
    mesh: SphereMesh, height_m: F64, land: B, smooth_m: float, tensor_m: float
) -> tuple[F64, F64]:
    """Strike (unit tangent along the dominant ridge direction) and its coherence (0-1).

    The ground (sea at 0 m) is smoothed over land by ``smooth_m``; the gradient's
    structure tensor is smoothed by ``tensor_m``.
    """
    ground = np.where(land, height_m, 0.0)
    east, north = tangent_frame(mesh.xyz)
    smoothed = land_smoother(mesh, land, smooth_m)(ground) if smooth_m else ground
    ge, gn = surface_gradient(mesh, smoothed, east, north)
    gradient = ge[:, None] * east + gn[:, None] * north
    smooth = land_smoother(mesh, land, tensor_m)
    tensor = np.empty((mesh.size, 3, 3))
    for i in range(3):
        for j in range(i, 3):
            tensor[:, i, j] = tensor[:, j, i] = smooth(gradient[:, i] * gradient[:, j])
    eigen, vectors = np.linalg.eigh(tensor)
    normal = vectors[:, :, 2]
    coherence = (eigen[:, 2] - eigen[:, 1]) / np.maximum(eigen[:, 2] + eigen[:, 1], 1e-30)
    along = np.cross(mesh.xyz, normal)
    along /= np.maximum(np.linalg.norm(along, axis=1), 1e-12)[:, None]
    return along, coherence


def continuity(
    mesh: SphereMesh, area_m2: F64, target: B, along: F64, start: B, step_m: float
) -> float:
    """Percentage of steps of ``step_m`` along strike, both ways from each ``start`` node
    (weighted by its area), that land on ``target`` again."""
    index = np.flatnonzero(start)
    if len(index) == 0:
        return float("nan")
    tree = KDTree(mesh.xyz)
    hit = np.zeros(len(index))
    for sign in (1.0, -1.0):
        point = mesh.xyz[index] + sign * (step_m / mesh.radius_m) * along[index]
        point /= np.linalg.norm(point, axis=1, keepdims=True)
        nearest = np.asarray(tree.query(point, workers=4)[1], dtype=np.int64)
        hit += target[nearest]
    weight = area_m2[index]
    return 100 * float(np.sum(weight * hit / 2) / weight.sum())


def components(mesh: SphereMesh, mask: B) -> I64:
    """Connected-component label per node of ``mask`` over mesh edges (-1 elsewhere)."""
    src = _edges(mesh)
    inside = mask[src] & mask[mesh.nbr]
    graph = coo_matrix(
        (np.ones(int(inside.sum())), (src[inside], mesh.nbr[inside])),
        shape=(mesh.size, mesh.size),
    )
    _, labels = connected_components(graph, directed=False)
    return np.where(mask, labels, -1).astype(np.int64)


def distance_past_shelf_edge(mesh: SphereMesh, shallow: B) -> F64:
    """Great-circle distance (m) from every node to the nearest ``shallow`` node.

    Shallow is land or sea shallower than the shelf depth. The nearest node is found by
    straight-line (chord) distance, which picks the same node, and the chord is then
    turned into the great-circle distance.
    """
    if not shallow.any():
        return np.full(mesh.size, np.inf)
    tree = KDTree(mesh.xyz[shallow])
    chord = np.asarray(tree.query(mesh.xyz, workers=4)[0], dtype=np.float64)
    return 2 * mesh.radius_m * np.arcsin(np.clip(chord / 2, 0, 1))
