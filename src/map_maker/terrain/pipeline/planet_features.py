# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
# pyright: reportArgumentType=false
"""Natural features of a planet build: seas to forests, found on the sphere mesh (LW-I6).

Three tools find every kind:

* **Merge tree** of a field over a domain. Nodes are taken by falling value, ties by
  a hash of the node's position. A node that joins several components keeps the one
  with the highest peak (the elder rule); each other closes there, at its saddle, with
  its area and node count above the saddle. Its persistence is peak minus saddle.
* **Cut.** Flood from the kept peaks in falling order: components with a kept peak
  never merge, and one without joins the first kept one it meets (the eldest where
  several meet). Cuts of nested sets of kept branches nest.
* **Thin parts** of the sea or the land at half-widths R: the thick part is every node
  within R of a node at least R from the region's edge; the rest is split by the merge
  tree of its distance from the thick part and followed up the ladder of R, where a
  part that holds one part of the rung below and little more is that part grown.

Seas, ranges, peaks, passes and the splits of regions and thin parts exist by
persistence and area, which a change of a field by e moves by at most e; islands,
lakes, cover regions and landform classes rest on masks and limits. Anchors are the
most stable point of each kind (``domain.features``); every limit is fixed and
versioned by ``ALGORITHM``.
"""

import heapq
from collections.abc import Callable
from dataclasses import dataclass, field
from math import nan, pi
from typing import TYPE_CHECKING, Any

import numpy as np
from numpy.typing import NDArray
from scipy.spatial import KDTree

from map_maker.terrain.domain import features as lim
from map_maker.terrain.domain.features import (
    FAMILIES,
    FOREST_CLASSES,
    PARENT_FAMILIES,
    Feature,
    PlanetFeatures,
)
from map_maker.terrain.pipeline.feature_extents import (
    CellOwners,
    cap,
    cell_index,
    cells_at,
    coarsen,
    extent_level,
    face_cells,
    memberships,
    ranges_of,
)
from map_maker.terrain.pipeline.planet_cover import (
    COVER_CLASSES,
    LocalClimate,
    cover_classes,
    land_cover,
    smoothstep,
)
from map_maker.terrain.pipeline.planet_mesh import SphereMesh
from map_maker.terrain.pipeline.planet_volcanism import KINDS as VOLCANO_KINDS

if TYPE_CHECKING:

    def njit[T: Callable[..., Any]](*_args: object, **_kwargs: object) -> Callable[[T], T]:
        return lambda function: function
else:
    from numba import njit

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]
type U64 = NDArray[np.uint64]
type B = NDArray[np.bool_]

KM2 = lim.KM2
SEAMOUNT = VOLCANO_KINDS.index("seamount")
_FAR = 1e12  # stands for an infinite distance in a merge tree's field


# Inputs


@dataclass(frozen=True, eq=False)
class FeatureGraph:
    """The planet mesh as a graph: nodes, neighbours, edge lengths and node areas.

    Neighbours come from the triangles, sorted per node; a node's area is a third of
    each of its triangles' areas; an edge's length is its great-circle distance.
    """

    radius_m: float
    xyz: F64  # (n, 3) unit vectors
    ptr: I64  # CSR neighbour offsets
    nbr: I64
    length_m: F64  # per CSR entry
    area_m2: F64

    @property
    def size(self) -> int:
        return len(self.xyz)

    @property
    def spacing_m(self) -> float:
        """Square root of the mean node area."""
        return float(np.sqrt(self.area_m2.sum() / self.size))

    @classmethod
    def of_mesh(cls, mesh: SphereMesh) -> FeatureGraph:
        return cls(mesh.radius_m, mesh.xyz, mesh.ptr, mesh.nbr, mesh.length_m, mesh.area_m2)

    @classmethod
    def of_triangles(cls, xyz: F64, triangles: I64, radius_m: float) -> FeatureGraph:
        """The graph of a closed triangulation, as ``mesh_from_triangles`` assembles it,
        without the arrays the finder does not read."""
        t = triangles.astype(np.int64)
        a, b, c = xyz[t[:, 0]], xyz[t[:, 1]], xyz[t[:, 2]]
        inward = np.einsum("ij,ij->i", np.cross(b - a, c - a), a) <= 0
        t[inward] = t[inward][:, [0, 2, 1]]
        a, b, c = xyz[t[:, 0]], xyz[t[:, 1]], xyz[t[:, 2]]
        triple = np.abs(np.einsum("ij,ij->i", a, np.cross(b, c)))
        denominator = 1 + np.einsum("ij,ij->i", a, b) + np.einsum("ij,ij->i", b, c) + np.einsum(
            "ij,ij->i", c, a
        )
        area = 2 * np.arctan2(triple, denominator) * radius_m**2
        del a, b, c, triple, denominator
        node_area = np.zeros(len(xyz))
        for k in range(3):
            np.add.at(node_area, t[:, k], area / 3)
        # Outward triangles hold every directed edge of a closed surface once.
        src = np.concatenate((t[:, 0], t[:, 1], t[:, 2]))
        dst = np.concatenate((t[:, 1], t[:, 2], t[:, 0]))
        del t
        order = np.lexsort((dst, src))
        src, dst = src[order], dst[order]
        del order
        ptr = np.zeros(len(xyz) + 1, dtype=np.int64)
        np.add.at(ptr, src + 1, 1)
        dot = np.clip(np.einsum("ij,ij->i", xyz[src], xyz[dst]), -1, 1)
        length = radius_m * np.arctan2(
            np.linalg.norm(np.cross(xyz[src], xyz[dst]), axis=1), dot
        )
        return cls(radius_m, xyz, np.cumsum(ptr), dst, length, node_area)


@dataclass(frozen=True)
class FeatureVolcanoes:
    """The build's volcano list (``planet.npz`` ``volcano_*``)."""

    xyz: F64
    height_m: F64
    summit_m: F64
    radius_m: F64
    kind: I64
    emergent: B
    active: B


@dataclass(frozen=True)
class FeatureFields:
    """The fields of a planet build the finder reads, one value per mesh node.

    ``lake`` is the build's lake of each node (-1 for none) and ``lake_closed`` per
    lake whether it is endorheic. Optional fields: without drainage no passes,
    without climate no forests or deserts, without volcanoes no volcanoes.
    """

    land: B
    elevation_m: F64
    water_surface_m: F64
    lake: I64
    lake_closed: B
    coast_distance_m: F64
    receiver: I64 | None = None
    contributing_area_m2: F64 | None = None
    basin_depth_m: F64 | None = None
    flood_basalt: F64 | None = None
    ice_m: F64 | None = None
    climate: LocalClimate | None = None
    lapse_c_per_km: float = 6.5
    volcanoes: FeatureVolcanoes | None = None

    def __post_init__(self) -> None:
        n = len(self.land)
        for name in ("elevation_m", "water_surface_m", "lake", "coast_distance_m", "receiver",
                     "contributing_area_m2", "basin_depth_m", "flood_basalt", "ice_m"):
            value = getattr(self, name)
            if value is not None and np.shape(value) != (n,):
                raise ValueError(f"Field {name} must hold one value per node.")
        if (self.receiver is None) != (self.contributing_area_m2 is None):
            raise ValueError("Drainage needs both the receivers and the drainage areas.")
        if self.lake.size and self.lake.max() >= len(self.lake_closed):
            raise ValueError("A node names a lake that is not listed.")


# Compiled kernels


@njit(cache=True)
def _find(parent: I64, x: int) -> int:
    root = x
    while parent[root] != root:
        root = parent[root]
    while parent[x] != root:
        following = parent[x]
        parent[x] = root
        x = following
    return root


@njit(cache=True)
def _merge_tree(
    order: I64, rank: I64, value: F64, ptr: I64, nbr: I64, area: F64, inside: B
) -> tuple[F64, I64, I64, F64, I64]:
    """Saddle value, saddle node, elder branch, area and nodes at closing of each branch.

    A branch is named by its peak node. A branch that never closes has saddle -inf
    and its whole component's area and nodes.
    """
    n = value.size
    parent = np.arange(n)
    branch = np.full(n, -1, np.int64)  # peak of each union-find root's component
    comp_area = np.zeros(n)
    comp_count = np.zeros(n, np.int64)
    death = np.full(n, -np.inf)
    saddle = np.full(n, -1, np.int64)
    up = np.full(n, -1, np.int64)
    closed_area = np.zeros(n)
    closed_count = np.zeros(n, np.int64)
    roots = np.empty(ptr.size, np.int64)
    for k in range(order.size):
        v = order[k]
        m = 0
        for e in range(ptr[v], ptr[v + 1]):
            u = nbr[e]
            if not inside[u] or rank[u] > rank[v]:
                continue
            r = _find(parent, u)
            seen = False
            for q in range(m):
                if roots[q] == r:
                    seen = True
                    break
            if not seen:
                roots[m] = r
                m += 1
        if m == 0:
            branch[v] = v
            comp_area[v] = area[v]
            comp_count[v] = 1
            continue
        best = roots[0]
        for q in range(1, m):
            if rank[branch[roots[q]]] < rank[branch[best]]:
                best = roots[q]
        for q in range(m):
            r = roots[q]
            if r == best:
                continue
            b = branch[r]
            death[b] = value[v]
            saddle[b] = v
            up[b] = branch[best]
            closed_area[b] = comp_area[r]
            closed_count[b] = comp_count[r]
            parent[r] = best
            comp_area[best] += comp_area[r]
            comp_count[best] += comp_count[r]
        parent[v] = best
        comp_area[best] += area[v]
        comp_count[best] += 1
    for k in range(order.size):
        v = order[k]
        if branch[v] == v and parent[v] == v:
            closed_area[v] = comp_area[v]
            closed_count[v] = comp_count[v]
    return death, saddle, up, closed_area, closed_count


@njit(cache=True)
def _flood(order: I64, rank: I64, ptr: I64, nbr: I64, inside: B, marked: B) -> I64:
    """The kept peak of every node: flooding from marked peaks in falling order."""
    n = rank.size
    parent = np.arange(n)
    label = np.full(n, -1, np.int64)  # per union-find root
    top = np.full(n, -1, np.int64)  # highest node of each root's component
    roots = np.empty(ptr.size, np.int64)
    for k in range(order.size):
        v = order[k]
        m = 0
        for e in range(ptr[v], ptr[v + 1]):
            u = nbr[e]
            if not inside[u] or rank[u] > rank[v]:
                continue
            r = _find(parent, u)
            seen = False
            for q in range(m):
                if roots[q] == r:
                    seen = True
                    break
            if not seen:
                roots[m] = r
                m += 1
        if m == 0:
            label[v] = v if marked[v] else -1
            top[v] = v
            continue
        # The labelled component with the highest top takes v and every unlabelled one.
        best = -1
        for q in range(m):
            r = roots[q]
            if label[r] >= 0 and (best < 0 or rank[top[r]] < rank[top[best]]):
                best = r
        if best < 0:
            best = roots[0]
            for q in range(1, m):
                if rank[top[roots[q]]] < rank[top[best]]:
                    best = roots[q]
        for q in range(m):
            r = roots[q]
            if r != best and label[r] < 0:
                parent[r] = best
        parent[v] = best
    out = np.full(n, -1, np.int64)
    for k in range(order.size):
        v = order[k]
        out[v] = label[_find(parent, v)]
    return out


@njit(cache=True)
def _distance(
    sources: I64, labels: I64, inside: B, ptr: I64, nbr: I64, length: F64, limit: float
) -> tuple[F64, I64]:
    """Distance along edges from ``sources`` through ``inside`` nodes, up to ``limit``,
    and the label of the nearest source (``labels`` of the sources)."""
    n = inside.size
    dist = np.full(n, np.inf)
    label = np.full(n, -1, np.int64)
    heap = [(0.0, np.int64(0))]
    heap.pop()
    for s in sources:
        dist[s] = 0.0
        label[s] = labels[s]
        heap.append((0.0, s))
    heapq.heapify(heap)
    while len(heap) > 0:
        d, v = heapq.heappop(heap)
        if d > dist[v]:
            continue
        for e in range(ptr[v], ptr[v + 1]):
            u = nbr[e]
            if not inside[u]:
                continue
            nd = d + length[e]
            if nd < dist[u] and nd <= limit:
                dist[u] = nd
                label[u] = label[v]
                heapq.heappush(heap, (nd, u))
    return dist, label


@njit(cache=True)
def _components(inside: B, ptr: I64, nbr: I64) -> I64:
    """Connected components of ``inside`` nodes, each named by its smallest node."""
    n = inside.size
    label = np.full(n, -1, np.int64)
    stack = np.empty(n, np.int64)
    for s in range(n):
        if not inside[s] or label[s] >= 0:
            continue
        label[s] = s
        stack[0] = s
        top = 1
        while top > 0:
            top -= 1
            v = stack[top]
            for e in range(ptr[v], ptr[v + 1]):
                u = nbr[e]
                if inside[u] and label[u] < 0:
                    label[u] = s
                    stack[top] = u
                    top += 1
    return label


@njit(cache=True)
def _relief(h: F64, ptr: I64, nbr: I64, rings: int) -> F64:
    """Highest minus lowest height within ``rings`` rings of neighbours."""
    high = h.copy()
    low = h.copy()
    for _ in range(rings):
        new_high = high.copy()
        new_low = low.copy()
        for v in range(h.size):
            for e in range(ptr[v], ptr[v + 1]):
                u = nbr[e]
                new_high[v] = max(new_high[v], high[u])
                new_low[v] = min(new_low[v], low[u])
        high = new_high
        low = new_low
    return high - low


@njit(cache=True)
def _smooth(values: F64, inside: B, ptr: I64, nbr: I64, steps: int) -> F64:
    """Columns of ``values`` moved halfway to their ``inside`` neighbours' mean, ``steps``
    times, on ``inside`` nodes."""
    current = values.copy()
    columns = values.shape[1]
    total = np.zeros(columns)
    for _ in range(steps):
        following = current.copy()
        for v in range(inside.size):
            if not inside[v]:
                continue
            total[:] = 0.0
            count = 0
            for e in range(ptr[v], ptr[v + 1]):
                u = nbr[e]
                if inside[u]:
                    for c in range(columns):
                        total[c] += current[u, c]
                    count += 1
            if count > 0:
                for c in range(columns):
                    following[v, c] = 0.5 * current[v, c] + 0.5 * total[c] / count
        current = following
    return current


@njit(cache=True)
def _valley_heads(order: I64, receiver: I64, river: B) -> I64:
    """The head of the valley of every river node: segments run between confluences."""
    n = receiver.size
    upstream = np.zeros(n, np.int64)
    for v in range(n):
        q = receiver[v]
        if river[v] and q >= 0 and q != v and river[q]:
            upstream[q] += 1
    head = np.full(n, -1, np.int64)
    for k in range(order.size):
        v = order[k]
        if not river[v]:
            continue
        if head[v] < 0:
            head[v] = v
        q = receiver[v]
        if q >= 0 and q != v and river[q] and upstream[q] == 1:
            head[q] = head[v]
    return head


@njit(cache=True)
def _to_river(start: int, receiver: I64, river: B, land: B) -> int:
    """The first river node down the receivers from ``start``, -1 for none."""
    x = start
    for _ in range(receiver.size):
        if river[x]:
            return x
        q = receiver[x]
        if q < 0 or q == x or not land[x]:
            return -1
        x = q
    return -1


@njit(cache=True)
def _edge_depth(stamp: I64, k: int, nodes: I64, ptr: I64, nbr: I64, length: F64,
                dist: F64) -> None:
    """Distance of ``nodes`` (stamped ``k``) from their extent's edge, into ``dist``."""
    heap = [(0.0, np.int64(0))]
    heap.pop()
    for v in nodes:
        dist[v] = np.inf
    for v in nodes:
        for e in range(ptr[v], ptr[v + 1]):
            if stamp[nbr[e]] != k:
                dist[v] = 0.0
                heap.append((0.0, v))
                break
    heapq.heapify(heap)
    while len(heap) > 0:
        d, v = heapq.heappop(heap)
        if d > dist[v]:
            continue
        for e in range(ptr[v], ptr[v + 1]):
            u = nbr[e]
            if stamp[u] != k:
                continue
            nd = d + length[e]
            if nd < dist[u]:
                dist[u] = nd
                heapq.heappush(heap, (nd, u))


@njit(cache=True)
def _sweep(stamp: I64, k: int, nodes: I64, start: int, ptr: I64, nbr: I64, length: F64,
           depth: F64, spacing: float, rank: I64, cost: F64, prev: I64) -> int:
    """The node farthest from ``start`` by paths that keep to deep ground; ``prev``
    holds the paths. Ties go to the lower ``rank``."""
    for v in nodes:
        cost[v] = np.inf
        prev[v] = -1
    cost[start] = 0.0
    heap = [(0.0, np.int64(start))]
    while len(heap) > 0:
        d, v = heapq.heappop(heap)
        if d > cost[v]:
            continue
        for e in range(ptr[v], ptr[v + 1]):
            u = nbr[e]
            if stamp[u] != k:
                continue
            middle = 0.5 * (depth[u] + depth[v]) / spacing
            nd = d + length[e] / (1.0 + middle) ** 2
            if nd < cost[u]:
                cost[u] = nd
                prev[u] = v
                heapq.heappush(heap, (nd, u))
    far = start
    for v in nodes:
        if cost[v] < np.inf and (
            cost[v] > cost[far] or (cost[v] == cost[far] and rank[v] < rank[far])
        ):
            far = v
    return far


# Tools


def position_hash(xyz: F64) -> U64:
    """A tie-break per point from its position only, never its node number."""
    q = np.round((np.atleast_2d(xyz) + 1.0) * 2.0**30).astype(np.uint64)
    h = (
        q[:, 0] * np.uint64(0x9E3779B97F4A7C15)
        ^ q[:, 1] * np.uint64(0xC2B2AE3D27D4EB4F)
        ^ q[:, 2] * np.uint64(0x165667B19E3779F9)
    )
    h ^= h >> np.uint64(31)
    h *= np.uint64(0xBF58476D1CE4E5B9)
    return h ^ (h >> np.uint64(29))


@dataclass(frozen=True, eq=False)
class MergeTree:
    """The merge tree of ``value`` over ``inside`` nodes (see the module's docstring)."""

    value: F64
    inside: B
    order: I64  # inside nodes by falling value, ties by position hash
    rank: I64
    peaks: I64  # nodes that start a branch, in order
    saddle_value: F64  # per branch (peak node): -inf for one that never closes
    saddle: I64
    up: I64  # the branch it closes into
    closed_area: F64
    closed_count: I64
    ptr: I64
    nbr: I64

    @property
    def persistence(self) -> F64:
        return np.where(np.isfinite(self.saddle_value), self.value - self.saddle_value, np.inf)

    def kept(
        self, persistence: float = 0.0, area_m2: float = 0.0, relative: float = 0.0,
        nodes: int = lim.MIN_NODES,
    ) -> I64:
        """Branches with this persistence, relative persistence (over the peak's value),
        and area and nodes at closing; a branch that never closes needs only its area."""
        b = self.peaks
        closes = np.isfinite(self.saddle_value[b])
        pers = np.where(closes, self.value[b] - self.saddle_value[b], np.inf)
        ok = (pers >= persistence) & (self.closed_area[b] >= area_m2) & (
            self.closed_count[b] >= nodes
        )
        if relative > 0:
            peak = np.maximum(np.abs(self.value[b]), 1e-12)
            ok &= np.where(closes, pers / peak, np.inf) >= relative
        return b[ok]

    def cut(self, keep: I64) -> I64:
        """The kept branch (peak node) of every node, -1 outside."""
        marked = np.zeros(self.value.size, dtype=np.bool_)
        marked[keep] = True
        return _flood(self.order, self.rank, self.ptr, self.nbr, self.inside, marked)

    def ancestors(self, keep: I64) -> I64:
        """For each kept branch, its nearest kept ancestor branch (-1 for none)."""
        marked = np.zeros(self.value.size, dtype=np.bool_)
        marked[keep] = True
        out = np.full(len(keep), -1, dtype=np.int64)
        for k, b in enumerate(keep.tolist()):
            a = int(self.up[b])
            while a >= 0 and not marked[a]:
                a = int(self.up[a])
            out[k] = a
        return out


def merge_tree(
    value: F64, inside: B, ptr: I64, nbr: I64, area_m2: F64, key: U64
) -> MergeTree:
    """The merge tree of ``value`` over ``inside`` nodes; ties break by ``key``."""
    idx = np.flatnonzero(inside)
    order = idx[np.lexsort((key[idx], -value[idx]))].astype(np.int64)
    rank = np.full(value.size, value.size + 1, dtype=np.int64)
    rank[order] = np.arange(order.size)
    death, saddle, up, closed_area, closed_count = _merge_tree(
        order, rank, value.astype(np.float64), ptr, nbr, area_m2, inside
    )
    peaks = order[closed_count[order] > 0]  # every branch closes or holds its component
    return MergeTree(
        value, inside, order, rank, peaks, death, saddle, up, closed_area, closed_count, ptr, nbr
    )


def groups(labels: I64) -> dict[int, I64]:
    """Nodes of each label (>= 0), in label order, each sorted."""
    idx = np.flatnonzero(labels >= 0)
    idx = idx[np.argsort(labels[idx], kind="stable")]
    cuts = np.flatnonzero(np.diff(labels[idx])) + 1
    return {int(labels[part[0]]): part for part in np.split(idx, cuts) if part.size}


def minhash_anchor(nodes: I64, depth: F64 | None, key: U64) -> int:
    """Among ``nodes`` at least half the deepest ``depth``, the one of smallest hash."""
    if depth is not None and nodes.size > 1:
        d = depth[nodes]
        nodes = nodes[d >= 0.5 * d.max()]
    return int(nodes[np.argmin(key[nodes])])


def relief_within(graph: FeatureGraph, height_m: F64) -> F64:
    """Highest minus lowest height within ``RELIEF_M`` rings of neighbours (at least one)."""
    rings = max(1, round(lim.RELIEF_M / graph.spacing_m))
    return _relief(height_m, graph.ptr, graph.nbr, rings)


def landform_classes(
    graph: FeatureGraph, height_m: F64, relief_m: F64, land: B, ice_m: F64
) -> NDArray[np.int8]:
    """Class of every node: ``MOUNTAINS``, ``HILLS``, ``PLATEAU``, ``PLAIN``, ``ICE``; -1 off land.

    Memberships from relief and height are smoothed on land and the largest is the
    class; ice of ``ICE_M`` or more is class ice.
    """
    mountain = np.maximum(
        smoothstep(relief_m, *lim.MOUNTAIN_RELIEF_M), smoothstep(height_m, *lim.MOUNTAIN_HEIGHT_M)
    )
    rough = smoothstep(relief_m, *lim.HILL_RELIEF_M)
    flat = 1 - rough
    high = smoothstep(height_m, *lim.PLATEAU_HEIGHT_M)
    stack = np.stack(
        (mountain, rough * (1 - mountain), high * flat * (1 - mountain),
         (1 - high) * flat * (1 - mountain)),
        axis=1,
    )
    steps = max(1, round((lim.SMOOTH_M / graph.spacing_m) ** 2))
    smooth = _smooth(stack, land, graph.ptr, graph.nbr, steps)
    out = np.argmax(smooth, axis=1).astype(np.int8)
    out[ice_m >= lim.ICE_M] = lim.ICE
    out[~land] = -1
    return out


# The finder's working state


@dataclass(eq=False)
class _Found:
    family: str
    sub_kind: str
    anchor: int
    nodes: I64  # its extent's nodes; a point's anchor
    point: bool = False
    size_km2: float = 0.0
    parent: int = -1
    fixed_parent: bool = False  # set by the finder, not by the holder rule
    anchor_xyz: F64 | None = None
    tip: int = -1
    summit_m: float = nan
    prominence_m: float = nan
    saddle_depth_m: float = nan
    width_m: float = nan
    centre_m: float = nan
    active: bool = False
    dropped: bool = False
    members: frozenset[int] = frozenset()  # an archipelago's land components


@dataclass(eq=False)
class _Finder:
    graph: FeatureGraph
    fields: FeatureFields
    key: U64
    land: B  # land, lakes counted as land
    height: F64  # the water surface on lakes
    src: I64  # the source node of every CSR entry
    found: list[_Found] = field(default_factory=list[_Found])

    @property
    def n(self) -> int:
        return self.graph.size

    def add(self, feature: _Found) -> int:
        self.found.append(feature)
        return len(self.found) - 1

    def area_km2(self, nodes: I64) -> float:
        return float(self.graph.area_m2[nodes].sum() / KM2)

    def tree(self, value: F64, inside: B) -> MergeTree:
        m = self.graph
        return merge_tree(value, inside, m.ptr, m.nbr, m.area_m2, self.key)

    def distance(self, sources: I64, inside: B, limit: float = np.inf) -> F64:
        m = self.graph
        labels = np.zeros(self.n, dtype=np.int64)
        return _distance(sources.astype(np.int64), labels, inside, m.ptr, m.nbr, m.length_m,
                         limit)[0]

    def edge_distance(self, inside: B) -> F64:
        """Distance of ``inside`` nodes from the nearest node outside them (0 outside)."""
        outside = ~inside[self.src] & inside[self.graph.nbr]
        sources = np.unique(self.src[outside])
        d = self.distance(sources, inside)
        return np.where(inside, d, 0.0)

    def components(self, inside: B) -> I64:
        return _components(inside, self.graph.ptr, self.graph.nbr)

    def enough(self, nodes: I64, km2: float) -> bool:
        return nodes.size >= lim.MIN_NODES and self.area_km2(nodes) >= km2


# Islands and archipelagos


def _islands(f: _Finder) -> I64:
    comp = f.components(f.land)
    for part in groups(comp).values():
        if part.size < lim.MIN_NODES:
            continue
        area = f.area_km2(part)
        f.add(_Found(
            "island", "continent" if area >= lim.CONTINENT_KM2 else "island",
            minhash_anchor(part, f.fields.coast_distance_m, f.key), part, size_km2=area,
        ))
    return comp


def _archipelagos(f: _Finder, comp: I64) -> None:
    """Single linkage of land components over sea gaps."""
    m = f.graph
    everywhere = np.ones(f.n, dtype=np.bool_)
    seeds = np.flatnonzero(f.land)
    dist, near = _distance(seeds, comp, everywhere, m.ptr, m.nbr, m.length_m, np.inf)
    a, b = near[f.src], near[m.nbr]
    sel = (a >= 0) & (b >= 0) & (a < b)
    gap = (dist[f.src] + dist[m.nbr] + m.length_m)[sel]
    pair = a[sel] * f.n + b[sel]
    if pair.size == 0:
        return  # a single land mass, or none
    order = np.lexsort((gap, pair))
    pair, gap = pair[order], gap[order]
    first = np.concatenate(([True], pair[1:] != pair[:-1]))
    pair, gap = pair[first], gap[first]
    parts = groups(comp)
    names = list(parts)
    index = {name: k for k, name in enumerate(names)}
    area = np.array([f.area_km2(parts[name]) for name in names])
    count = np.array([parts[name].size for name in names])
    big = area >= lim.CONTINENT_KM2
    parent = list(range(len(names)))
    members: dict[int, list[int]] = {k: [k] for k in range(len(names))}
    inner: dict[int, float] = dict.fromkeys(range(len(names)), 0.0)

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    found: list[tuple[list[int], float]] = []
    for k in np.argsort(gap, kind="stable").tolist():
        ri, rj = find(index[int(pair[k] // f.n)]), find(index[int(pair[k] % f.n)])
        if ri == rj:
            continue
        g = float(gap[k])
        for r in (ri, rj):
            ms = members[r]
            if (
                len(ms) >= lim.ARCHIPELAGO_ISLANDS and not big[ms].any()
                and g >= lim.ARCHIPELAGO_GAP * inner[r] and count[ms].sum() >= lim.MIN_NODES
            ):
                found.append((list(ms), inner[r]))
        parent[rj] = ri
        members[ri] = members[ri] + members.pop(rj)
        inner[ri] = max(inner[ri], inner.pop(rj), g)
    for ms, largest in found:
        land_nodes = np.sort(np.concatenate([parts[names[k]] for k in ms]))
        near_sea = f.distance(land_nodes, everywhere, 0.5 * largest + 1.0) <= 0.5 * largest + 1.0
        nodes = np.flatnonzero(near_sea & ~f.land)
        nodes = np.union1d(nodes, land_nodes)
        size = float(area[ms].sum())
        f.add(_Found(
            "archipelago", "archipelago",
            minhash_anchor(land_nodes, f.fields.coast_distance_m, f.key), nodes, size_km2=size,
            members=frozenset(names[k] for k in ms),
        ))


# Seas and straits


@dataclass(frozen=True)
class _Seas:
    index: dict[int, int]  # sea feature of each kept branch
    own: I64  # the sea feature of every sea node's own region (-1 off the sea)


def _seas(f: _Finder) -> _Seas:
    sea = ~f.land
    coast = f.fields.coast_distance_m
    t = f.tree(coast, sea)
    b = t.peaks
    closes = np.isfinite(t.saddle_value[b])
    pers = np.where(closes, coast[b] - t.saddle_value[b], np.inf)
    four = t.closed_count[b] >= lim.MIN_NODES
    necked = (np.where(closes, pers / np.maximum(coast[b], 1.0), np.inf) >= lim.SEA_RELATIVE) & (
        t.closed_area[b] >= lim.SEA_KM2 * KM2
    )
    ocean = (pers >= lim.OCEAN_PERSISTENCE_M) & (t.closed_area[b] >= lim.OCEAN_KM2 * KM2)
    roots = b[~closes]
    world = -1
    if roots.size:
        # The world ocean: the largest water body (ties by the tree's order).
        world = int(roots[np.argmax(t.closed_area[roots])])
    separate = ~closes & ((b == world) | (t.closed_area[b] >= lim.SEA_KM2 * KM2))
    keep = b[(necked | ocean | separate) & (four | (b == world))]
    lab = t.cut(keep)
    own_nodes = groups(lab)
    up = t.ancestors(keep)
    index: dict[int, int] = {}
    for x in keep.tolist():
        nodes = own_nodes.get(x, np.zeros(0, dtype=np.int64))
        root = not np.isfinite(t.saddle_value[x])
        oceanic = x == world or coast[x] >= lim.OCEAN_CENTRE_M
        index[x] = f.add(_Found(
            "sea", "ocean" if oceanic else "sea", x, nodes, fixed_parent=True,
            centre_m=float(coast[x]),
            width_m=nan if root else 2 * float(t.saddle_value[x]),
            tip=-1 if root else int(t.saddle[x]),  # the neck, until straits are made
        ))
    seas = list(index.values())
    for x, above in zip(keep.tolist(), up.tolist(), strict=True):
        f.found[index[x]].parent = index.get(above, -1)
    own = np.full(f.n, -1, dtype=np.int64)
    for x, k in index.items():
        own[own_nodes.get(x, np.zeros(0, dtype=np.int64))] = k
    # A sea's extent: its own region and those of the seas that close into it.
    children: dict[int, list[int]] = {}
    for k in seas:
        children.setdefault(f.found[k].parent, []).append(k)

    def whole(k: int) -> I64:
        return np.concatenate([f.found[k].nodes] + [whole(c) for c in children.get(k, [])])

    extents = {k: np.sort(whole(k)) for k in seas}
    for k in seas:
        f.found[k].nodes = extents[k]
        f.found[k].size_km2 = f.area_km2(extents[k])
    # A strait at the neck of every sea but an ocean (an ocean's neck is an open boundary).
    for k in seas:
        sea_k = f.found[k]
        neck = sea_k.tip
        sea_k.tip = -1
        if sea_k.sub_kind != "sea" or neck < 0:
            continue
        joined = f.found[sea_k.parent].size_km2 - sea_k.size_km2 if sea_k.parent >= 0 else 0.0
        f.add(_Found(
            "strait", "strait", neck, np.array([neck]), point=True,
            size_km2=min(sea_k.size_km2, joined), parent=k, fixed_parent=True,
            width_m=sea_k.width_m,
        ))
        sea_k.width_m = nan
    return _Seas(index, own)


# Thin parts


@dataclass(eq=False)
class _Part:
    nodes: I64
    area_km2: float
    first_km2: float
    anchor: int
    width_m: float
    touch: int
    joined_km2: float  # the smallest thick part it touches


def rungs(spacing_m: float) -> tuple[float, ...]:
    """Half-widths of the thin-part ladder this mesh resolves."""
    return tuple(r for r in lim.RUNGS_M if r >= lim.RUNG_SPACINGS * spacing_m)


def thin_parts(f: _Finder, inside: B, depth: F64) -> list[_Part]:
    """Thin parts of ``inside`` (``depth``: distance from its edge) up the ladder."""
    m = f.graph
    parts: list[_Part] = []
    prev_lab: I64 | None = None
    prev_keep: dict[int, int] = {}
    for radius in rungs(m.spacing_m):
        centres = np.flatnonzero(inside & (depth >= radius))
        thick = np.zeros(f.n, dtype=np.bool_)
        if centres.size:
            thick = inside & (f.distance(centres, inside, radius) <= radius)
        thin = inside & ~thick
        reach = (
            f.distance(np.flatnonzero(thick), inside) if thick.any() else np.full(f.n, np.inf)
        )
        least = radius * radius  # a part's least area (m2)
        t = f.tree(np.where(np.isfinite(reach), reach, _FAR), thin)
        lab = t.cut(t.kept(lim.THIN_SPLIT * radius, least))
        thick_lab = f.components(thick)
        thick_area = np.bincount(
            np.maximum(thick_lab, 0), weights=np.where(thick_lab >= 0, m.area_m2, 0.0),
            minlength=f.n,
        )
        edge = (lab[f.src] >= 0) & (thick_lab[m.nbr] >= 0)
        touching: dict[int, list[int]] = {}
        if edge.any():
            pairs = np.unique(lab[f.src[edge]] * f.n + thick_lab[m.nbr[edge]])
            for p in pairs.tolist():
                touching.setdefault(p // f.n, []).append(p % f.n)
        keep: dict[int, int] = {}
        for name, part in groups(lab).items():
            area = f.area_km2(part)
            touched = touching.get(name, [])
            joined = min((float(thick_area[c]) / KM2 for c in touched), default=0.0)
            held: set[int] = set()
            if prev_lab is not None:
                below = np.unique(prev_lab[part])
                held = {prev_keep[q] for q in below.tolist() if q in prev_keep}
            if len(held) == 1:
                k = next(iter(held))
                if area < lim.THIN_GROWTH * parts[k].first_km2:
                    grown = parts[k]
                    grown.nodes, grown.area_km2, grown.width_m = part, area, 2 * radius
                    grown.touch, grown.joined_km2 = len(touched), joined
                    keep[name] = k
                    continue
            r = np.where(np.isfinite(reach[part]), reach[part], 0.0)
            if part.size < lim.MIN_NODES or area * KM2 < least:
                continue
            if touched and r.max() < lim.THIN_REACH * radius:
                continue
            tip = int(part[np.lexsort((f.key[part], -r))[0]])
            keep[name] = len(parts)
            parts.append(_Part(part, area, area, tip, 2 * radius, len(touched), joined))
        prev_lab, prev_keep = lab, keep
    return parts


def _bays(f: _Finder, seas: _Seas) -> None:
    sea = ~f.land
    necks = {
        x.anchor: k for k, x in enumerate(f.found) if x.family == "strait" and x.fixed_parent
    }
    own_size = np.bincount(seas.own[seas.own >= 0], minlength=len(f.found))
    for part in thin_parts(f, sea, f.fields.coast_distance_m):
        sub = ("inlet", "bay", "strait")[min(part.touch, 2)]
        if sub == "strait":
            if part.width_m > lim.STRAIT_WIDTH_M:
                continue
            held = [v for v in part.nodes.tolist() if v in necks]
            if held:
                # The same strait as a sea's neck: the neck keeps its identity, takes this extent.
                neck = min(held, key=lambda v: int(f.key[v]))
                strait = f.found[necks[neck]]
                strait.nodes, strait.point = part.nodes, False
                continue
        elif sub == "bay" and part.area_km2 >= lim.GULF_KM2:
            sub = "gulf"
        # A part that shares half its nodes both ways with a sea's own region is that sea.
        own = seas.own[part.nodes]
        shared = np.bincount(own[own >= 0], minlength=len(own_size))
        same = (shared >= lim.SAME_SEA_SHARE * own_size) & (
            shared >= lim.SAME_SEA_SHARE * part.nodes.size
        ) & (shared > 0)
        if same.any():
            continue
        f.add(_Found(
            "strait" if sub == "strait" else "bay", sub, part.anchor, part.nodes,
            size_km2=part.joined_km2 if sub == "strait" else part.area_km2,
            width_m=part.width_m,
        ))


def _peninsulas(f: _Finder) -> None:
    for part in thin_parts(f, f.land, f.fields.coast_distance_m):
        if part.touch == 0:
            continue  # a whole thin island: an island already
        isthmus = part.touch >= 2
        f.add(_Found(
            "isthmus" if isthmus else "peninsula", "isthmus" if isthmus else "peninsula",
            part.anchor, part.nodes, size_km2=part.joined_km2 if isthmus else part.area_km2,
            width_m=part.width_m, tip=-1 if isthmus else part.anchor,
        ))


# Mountains, peaks, volcanoes and passes


@dataclass(frozen=True)
class _Mountains:
    tree: MergeTree
    systems: dict[int, int]  # system feature of each kept system branch
    system_of: I64  # the system branch of every land node (the system cut)
    peaks: list[int]  # kept peak branches (peak nodes)


def _mountains(f: _Finder, mountain: B) -> _Mountains:
    t = f.tree(f.height, f.land)
    pers = t.persistence
    keep_sys = t.kept(lim.SYSTEM_PROMINENCE_M, lim.SYSTEM_KM2 * KM2)
    keep_rng = t.kept(lim.RANGE_PROMINENCE_M, lim.RANGE_KM2 * KM2)
    lab_sys, lab_rng = t.cut(keep_sys), t.cut(keep_rng)
    in_sys = groups(np.where(mountain, lab_sys, -1))
    in_rng = groups(np.where(mountain, lab_rng, -1))

    def prominence(b: int) -> float:
        return float(pers[b]) if np.isfinite(pers[b]) else float(f.height[b])

    systems: dict[int, int] = {}
    for b in keep_sys.tolist():
        nodes = in_sys.get(b, np.zeros(0, dtype=np.int64))
        if not f.enough(nodes, lim.RANGE_KM2):
            continue
        systems[b] = f.add(_Found(
            "range", "system", b, nodes, size_km2=f.area_km2(nodes), fixed_parent=True,
            summit_m=float(f.height[b]), prominence_m=prominence(b),
        ))
    for b in keep_rng.tolist():
        nodes = in_rng.get(b, np.zeros(0, dtype=np.int64))
        if not f.enough(nodes, lim.RANGE_KM2):
            continue
        system = systems.get(int(lab_sys[b]), -1)
        if (
            system >= 0 and f.found[system].anchor == b
            and nodes.size >= lim.RANGE_OWN_SHARE * f.found[system].nodes.size
        ):
            continue  # the system is this one range
        f.add(_Found(
            "range", "range", b, nodes, size_km2=f.area_km2(nodes), parent=system,
            fixed_parent=True, summit_m=float(f.height[b]), prominence_m=prominence(b),
        ))
    peaks = [b for b in t.kept(lim.PEAK_PROMINENCE_M).tolist() if mountain[b]]
    for b in peaks:
        f.add(_Found(
            "peak", "peak", b, np.array([b]), point=True,
            size_km2=float(t.closed_area[b] / KM2), summit_m=float(f.height[b]),
            prominence_m=prominence(b),
        ))
    return _Mountains(t, systems, lab_sys, peaks)


def _volcanoes(f: _Finder, tree: KDTree) -> None:
    v = f.fields.volcanoes
    if v is None or len(v.xyz) == 0:
        return
    xyz = v.xyz / np.linalg.norm(v.xyz, axis=1, keepdims=True)
    nearest = np.asarray(tree.query(xyz)[1], dtype=np.int64)
    found: list[int] = []
    radius_of: dict[int, float] = {}
    for k in range(len(xyz)):
        node = int(nearest[k])
        if v.kind[k] == SEAMOUNT and not v.emergent[k]:
            continue
        if not f.land[node] or not (v.active[k] or v.height_m[k] >= lim.VOLCANO_HEIGHT_M):
            continue
        radius = float(v.radius_m[k])
        found.append(f.add(_Found(
            "peak", "volcano", node, np.array([node]), point=True, anchor_xyz=xyz[k],
            size_km2=pi * radius * radius / KM2, summit_m=float(v.summit_m[k]),
            active=bool(v.active[k]),
        )))
        radius_of[found[-1]] = radius
    # A peak within a volcano's base radius (or one mesh spacing) is the volcano.
    peaks = [k for k, x in enumerate(f.found) if x.family == "peak" and x.sub_kind == "peak"]
    if not peaks or not found:
        return
    centres = np.array([f.found[k].anchor_xyz for k in found])
    reach = np.array([max(radius_of[k], f.graph.spacing_m) for k in found])
    for k in peaks:
        x = f.found[k]
        angle = np.arccos(np.clip(centres @ f.graph.xyz[x.anchor], -1.0, 1.0))
        if np.any(angle * f.graph.radius_m <= reach):
            x.dropped = True


def _passes(f: _Finder, mountains: _Mountains, ground: B) -> None:
    """Saddles of kept peaks between two valleys, the lowest per pair of valleys."""
    receiver, drained = f.fields.receiver, f.fields.contributing_area_m2
    if receiver is None or drained is None:
        return
    m = f.graph
    river = f.land & (drained >= lim.VALLEY_KM2 * KM2)
    if not river.any():
        return
    receiver = receiver.astype(np.int64)
    head = _valley_heads(np.argsort(drained, kind="stable").astype(np.int64), receiver, river)
    t = mountains.tree
    best: dict[tuple[int, int], tuple[float, int, int, float, float]] = {}
    for peak in mountains.peaks:
        if not np.isfinite(t.saddle_value[peak]):
            continue
        s = int(t.saddle[peak])
        if not ground[s]:
            continue
        around = m.nbr[m.ptr[s]:m.ptr[s + 1]]
        steps = m.length_m[m.ptr[s]:m.ptr[s + 1]]
        lower = f.height[around] < f.height[s]
        around, steps = around[lower], steps[lower]
        slope = (f.height[s] - f.height[around]) / steps
        valleys: list[tuple[int, int]] = []
        for u in around[np.lexsort((f.key[around], -slope))].tolist():
            x = _to_river(u, receiver, river, f.land)
            if x >= 0 and all(int(head[x]) != h for h, _ in valleys):
                valleys.append((int(head[x]), x))
            if len(valleys) == 2:
                break
        if len(valleys) < 2:
            continue
        (va, xa), (vb, xb) = sorted(valleys)
        height = float(f.height[s])
        held = best.get((va, vb))
        if held is None or (height, int(f.key[s])) < (held[0], int(f.key[held[1]])):
            smaller = float(min(drained[xa], drained[xb]) / KM2)
            best[(va, vb)] = (height, s, peak, float(t.persistence[peak]), smaller)
    for height, s, _, depth, smaller in sorted(best.values(), key=lambda x: (x[0], x[1])):
        f.add(_Found(
            "pass", "pass", s, np.array([s]), point=True, size_km2=smaller, summit_m=height,
            saddle_depth_m=depth,
        ))


# Regions of classes: ice, landforms, forests, deserts and lakes


def _class_regions(
    f: _Finder, inside: B, km2: float, neck: float
) -> list[tuple[I64, int]]:
    """Regions of a class split at necks, each with its min-hash anchor."""
    if not inside.any():
        return []
    depth = f.edge_distance(inside)
    t = f.tree(depth, inside)
    lab = t.cut(t.kept(area_m2=km2 * KM2, relative=1 - neck))
    out: list[tuple[I64, int]] = []
    for part in groups(lab).values():
        if f.enough(part, km2):
            out.append((part, minhash_anchor(part, depth, f.key)))
    return out


def _ice(f: _Finder, ice_m: F64) -> B:
    iced = np.zeros(f.n, dtype=np.bool_)
    for nodes, anchor in _class_regions(f, f.land & (ice_m >= lim.ICE_M), lim.ICE_KM2,
                                        lim.COVER_NECK):
        area = f.area_km2(nodes)
        sub = "ice sheet" if area >= lim.ICE_SHEET_KM2 else "ice cap"
        f.add(_Found("ice", sub, anchor, nodes, size_km2=area))
        iced[nodes] = True
    return iced


def _landforms(f: _Finder, classes: NDArray[np.int8], iced: B) -> I64:
    """Landform regions and the landform level's tiling of the land (feature per node)."""
    tile = np.full(f.n, -1, dtype=np.int64)
    for k, x in enumerate(f.found):
        if x.family == "range" and x.sub_kind == "system":
            tile[x.nodes] = k
    made: list[int] = []
    for c, sub in ((lim.HILLS, "hills"), (lim.PLATEAU, "plateau"), (lim.PLAIN, "plain")):
        for nodes, anchor in _class_regions(f, (classes == c) & ~iced, lim.LANDFORM_KM2,
                                            lim.LANDFORM_NECK):
            k = f.add(_Found("landform", sub, anchor, nodes))
            tile[nodes] = k
            made.append(k)
    m = f.graph
    open_land = f.land & ~iced
    seeds = np.flatnonzero((tile >= 0) & open_land)
    tile = _distance(seeds, tile, open_land, m.ptr, m.nbr, m.length_m, np.inf)[1]
    names = ("mountains", "hills", "plateau", "plain")
    for mass in groups(f.components(f.land)).values():
        if not f.enough(mass, lim.LANDFORM_KM2):
            continue
        left = mass[(tile[mass] < 0) & open_land[mass]]
        if left.size == 0:
            continue
        inside = np.zeros(f.n, dtype=np.bool_)
        inside[left] = True
        common = int(np.bincount(np.clip(classes[left], 0, 3), minlength=4).argmax())
        k = f.add(_Found(
            "landform", names[common], minhash_anchor(left, f.edge_distance(inside), f.key), left,
        ))
        tile[left] = k
        made.append(k)
    basin, basalt = f.fields.basin_depth_m, f.fields.flood_basalt
    for k in made:
        x = f.found[k]
        x.nodes = np.flatnonzero(tile == k)
        x.size_km2 = f.area_km2(x.nodes)
        if x.sub_kind == "plain" and basin is not None and np.mean(
            basin[x.nodes] >= lim.BASIN_SEDIMENT_M
        ) >= 0.5:
            x.sub_kind = "basin"
        if x.sub_kind == "plateau" and basalt is not None and np.mean(
            basalt[x.nodes] >= lim.TRAP_BASALT
        ) >= 0.5:
            x.sub_kind = "trap plateau"
    for k, x in enumerate(f.found):
        if x.family == "ice":
            tile[x.nodes] = k
    return tile


def node_slope(graph: FeatureGraph, height_m: F64) -> F64:
    """Per node, the largest height difference to a neighbour over their distance."""
    src = np.repeat(np.arange(graph.size), np.diff(graph.ptr))
    slope = np.zeros(graph.size)
    np.maximum.at(slope, src, np.abs(height_m[src] - height_m[graph.nbr]) / graph.length_m)
    return slope


def _cover(f: _Finder, ice_m: F64) -> None:
    climate = f.fields.climate
    if climate is None:
        return
    m = f.graph
    cover = land_cover(m.xyz, m.radius_m, climate, node_slope(m, f.height))
    klass = cover_classes(
        cover, climate, f.land, ice_m > 0, f.fields.elevation_m, f.fields.lapse_c_per_km
    )
    forest_ids = [COVER_CLASSES.index(c) for c in FOREST_CLASSES]
    for nodes, anchor in _class_regions(f, f.land & np.isin(klass, forest_ids), lim.FOREST_KM2,
                                        lim.COVER_NECK):
        counts = np.bincount(klass[nodes], minlength=len(COVER_CLASSES))[forest_ids]
        f.add(_Found("forest", FOREST_CLASSES[int(np.argmax(counts))], anchor, nodes,
                     size_km2=f.area_km2(nodes)))
    dry = f.land & (ice_m < lim.ICE_M) & (cover.dry >= lim.DESERT_DRY)
    for nodes, anchor in _class_regions(f, dry, lim.DESERT_KM2, lim.COVER_NECK):
        hot = np.median(climate.temperature_c[nodes]) >= lim.HOT_DESERT_C
        f.add(_Found("desert", "hot desert" if hot else "cold desert", anchor, nodes,
                     size_km2=f.area_km2(nodes)))


def _lakes(f: _Finder) -> None:
    lake = f.fields.lake
    if lake.size == 0 or lake.max() < 0:
        return
    shore = f.edge_distance(lake >= 0)
    for name, nodes in groups(lake).items():
        if nodes.size < lim.MIN_NODES:
            continue
        salt = bool(f.fields.lake_closed[name])
        f.add(_Found("lake", "salt lake" if salt else "lake",
                     minhash_anchor(nodes, shore, f.key), nodes, size_km2=f.area_km2(nodes)))


# Parents and the cut


def _holders(
    f: _Finder, candidates: list[int], queries: list[tuple[int, int, int]]
) -> dict[int, int]:
    """For queries (feature, node, size), the smallest candidate holding the node and
    larger than the size (node counts), -1 for none."""
    stamp = np.full(f.n, -1, dtype=np.int64)
    by_size = sorted(candidates, key=lambda k: (-f.found[k].nodes.size, k))
    out: dict[int, int] = {}
    c = 0
    for k, node, size in sorted(queries, key=lambda q: (-q[2], q[0])):
        while c < len(by_size) and f.found[by_size[c]].nodes.size > size:
            stamp[f.found[by_size[c]].nodes] = by_size[c]
            c += 1
        out[k] = int(stamp[node])
    return out


def _depth(f: _Finder, k: int) -> int:
    depth, q = 0, f.found[k].parent
    while q >= 0:
        depth, q = depth + 1, f.found[q].parent
        if depth > len(f.found):
            raise RuntimeError("Feature parents form a cycle.")
    return depth


def _parents(f: _Finder) -> list[int]:
    """Parents by the holder rule, extents cut down the hierarchy; the live features."""
    live = [k for k, x in enumerate(f.found) if not x.dropped]
    by_family: dict[str, list[int]] = {}
    for k in live:
        by_family.setdefault(f.found[k].family, []).append(k)
    archipelagos = by_family.get("archipelago", [])
    for k in archipelagos:
        ms = f.found[k].members
        holders = [j for j in archipelagos if j != k and ms < f.found[j].members]
        f.found[k].parent = min(holders, key=lambda j: (len(f.found[j].members), j), default=-1)
        f.found[k].fixed_parent = True
    for family, parent_families in PARENT_FAMILIES.items():
        queries = [
            (k, f.found[k].anchor, f.found[k].nodes.size) for k in by_family.get(family, [])
            if not f.found[k].fixed_parent
        ]
        if not queries:
            continue
        candidates = [k for fam in parent_families for k in by_family.get(fam, [])
                      if not f.found[k].point]
        for k, parent in _holders(f, candidates, queries).items():
            f.found[k].parent = parent
    # Down the hierarchy from the top, each area is cut to its parent's extent.
    stamp = np.zeros(f.n, dtype=np.bool_)
    for k in sorted(live, key=lambda k: (_depth(f, k), k)):
        x = f.found[k]
        if x.parent < 0 or x.point or x.family in ("sea", "strait"):
            continue
        parent_nodes = f.found[x.parent].nodes
        stamp[parent_nodes] = True
        cut = x.nodes[stamp[x.nodes]]
        stamp[parent_nodes] = False
        if cut.size:
            x.nodes = cut
    # A point whose anchor left its parent takes the smallest cut holder of its families.
    for family, parent_families in PARENT_FAMILIES.items():
        moved = [
            k for k in by_family.get(family, [])
            if f.found[k].point and f.found[k].parent >= 0 and family != "strait"
            and not np.isin(f.found[k].anchor, f.found[f.found[k].parent].nodes)
        ]
        if not moved:
            continue
        candidates = [k for fam in parent_families for k in by_family.get(fam, [])
                      if not f.found[k].point]
        queries = [(k, f.found[k].anchor, -1) for k in moved]
        for k, parent in _holders(f, candidates, queries).items():
            f.found[k].parent = parent
    return live


# Label geometry


@dataclass(frozen=True)
class _Label:
    core: int
    depth_m: float
    spine: F64
    spine_m: float


class _Geometry:
    def __init__(self, f: _Finder) -> None:
        self.f = f
        n = f.n
        self.stamp = np.full(n, -1, dtype=np.int64)
        self.depth = np.zeros(n)
        self.cost = np.zeros(n)
        self.prev = np.full(n, -1, dtype=np.int64)
        self.rank = np.argsort(np.argsort(f.key, kind="stable"), kind="stable").astype(np.int64)

    def of(self, k: int, nodes: I64) -> _Label:
        f, m = self.f, self.f.graph
        if nodes.size == 1:
            return _Label(int(nodes[0]), 0.0, m.xyz[nodes].copy(), 0.0)
        self.stamp[nodes] = k
        _edge_depth(self.stamp, k, nodes, m.ptr, m.nbr, m.length_m, self.depth)
        depth = self.depth[nodes]
        core = int(nodes[np.lexsort((f.key[nodes], -depth))[0]])
        if nodes.size < lim.MIN_NODES:
            self.stamp[nodes] = -1
            return _Label(core, float(depth.max()), m.xyz[[core]].copy(), 0.0)
        a = _sweep(self.stamp, k, nodes, core, m.ptr, m.nbr, m.length_m, self.depth,
                   m.spacing_m, self.rank, self.cost, self.prev)
        b = _sweep(self.stamp, k, nodes, a, m.ptr, m.nbr, m.length_m, self.depth,
                   m.spacing_m, self.rank, self.cost, self.prev)
        path = [b]
        while self.prev[path[-1]] >= 0 and len(path) <= nodes.size:
            path.append(int(self.prev[path[-1]]))
        self.stamp[nodes] = -1
        spine, length = _spine(m.xyz[np.array(path)], m.radius_m)
        return _Label(core, float(depth.max()), spine, length)


def _spine(points: F64, radius_m: float) -> tuple[F64, float]:
    """A path smoothed over five nodes and resampled to at most ``SPINE_POINTS``."""
    half = lim.SPINE_SMOOTH_NODES // 2
    if len(points) >= lim.SPINE_SMOOTH_NODES:
        kernel = np.ones(lim.SPINE_SMOOTH_NODES) / lim.SPINE_SMOOTH_NODES
        points = np.stack([
            np.convolve(np.pad(points[:, c], half, mode="edge"), kernel, "valid")
            for c in range(3)
        ], axis=1)
        points /= np.linalg.norm(points, axis=1, keepdims=True)
    step = np.linalg.norm(np.diff(points, axis=0), axis=1) * radius_m
    length = float(step.sum())
    if len(points) > lim.SPINE_POINTS:
        along = np.concatenate(([0.0], np.cumsum(step)))
        at = np.linspace(0.0, along[-1], lim.SPINE_POINTS)
        points = np.stack([np.interp(at, along, points[:, c]) for c in range(3)], axis=1)
        points /= np.linalg.norm(points, axis=1, keepdims=True)
    return points, length


# The finder


def find_features(graph: FeatureGraph, fields: FeatureFields) -> PlanetFeatures:
    """Every natural feature of a planet build but rivers (``planet-features-v1``)."""
    if len(fields.land) != graph.size:
        raise ValueError("The fields must hold one value per mesh node.")
    land = fields.land | (fields.lake >= 0)
    height = np.where(fields.lake >= 0, fields.water_surface_m, fields.elevation_m).astype(
        np.float64
    )
    f = _Finder(
        graph, fields, position_hash(graph.xyz), land, height,
        np.repeat(np.arange(graph.size), np.diff(graph.ptr)),
    )
    ice_m = fields.ice_m if fields.ice_m is not None else np.zeros(graph.size)
    comp = _islands(f)
    _archipelagos(f, comp)
    seas = _seas(f)
    _bays(f, seas)
    _peninsulas(f)
    classes = landform_classes(graph, height, relief_within(graph, height), land, ice_m)
    mountain = classes == lim.MOUNTAINS
    mountains = _mountains(f, mountain)
    _volcanoes(f, KDTree(graph.xyz))
    _passes(f, mountains, mountain | (classes == lim.HILLS))
    iced = _ice(f, ice_m)
    tile = _landforms(f, classes, iced)
    _cover(f, ice_m)
    _lakes(f)
    live = _parents(f)
    return _finish(f, live, tile)


def identity_counters(features: list[tuple[str, tuple[int, int, int], int, int]]) -> list[int]:
    """The counter of each feature (family, anchor cell, depth, anchor hash): features
    of one family anchored in one cell count up by depth (parent first), then hash."""
    counter = [0] * len(features)
    seen: dict[tuple[str, tuple[int, int, int]], int] = {}
    for q in sorted(range(len(features)), key=lambda q: (features[q][2], features[q][3], q)):
        slot = (features[q][0], features[q][1])
        counter[q] = seen.get(slot, 0)
        seen[slot] = counter[q] + 1
    return counter


def _finish(f: _Finder, live: list[int], tile: I64) -> PlanetFeatures:
    """Identities, label geometry, extents and memberships, in identity order."""
    m = f.graph
    anchor_xyz: dict[int, F64] = {}
    for k in live:
        given = f.found[k].anchor_xyz
        anchor_xyz[k] = given if given is not None else m.xyz[f.found[k].anchor]
    xyz = np.array([anchor_xyz[k] for k in live]).reshape(-1, 3)
    face, i, j = face_cells(xyz, lim.IDENTITY_LEVEL)
    cell_of = {k: (int(face[q]), int(i[q]), int(j[q])) for q, k in enumerate(live)}
    hashes = position_hash(xyz)
    hash_of = {k: int(hashes[q]) for q, k in enumerate(live)}
    depth = {k: _depth(f, k) for k in live}
    counters = identity_counters(
        [(f.found[k].family, cell_of[k], depth[k], hash_of[k]) for k in live]
    )
    counter = dict(zip(live, counters, strict=True))
    identity = cell_index(face, i, j, lim.IDENTITY_LEVEL)
    identity_of = {k: int(identity[q]) for q, k in enumerate(live)}
    order = sorted(live, key=lambda k: (
        FAMILIES.index(f.found[k].family), identity_of[k], counter[k]
    ))
    row = {k: q for q, k in enumerate(order)}
    level = extent_level(m.radius_m, m.spacing_m)
    owners = CellOwners.of(m.xyz, level)
    geometry = _Geometry(f)
    out: list[Feature] = []
    for k in order:
        x = f.found[k]
        if x.point:
            label = _Label(x.anchor, 0.0, np.array([anchor_xyz[k]]), 0.0)
            extent = ranges_of(cells_at(anchor_xyz[k], level))
            bounds = np.array([*anchor_xyz[k], 0.0])
        else:
            label = geometry.of(row[k], x.nodes)
            extent = owners.extent(x.nodes)
            if extent.size == 0:
                extent = ranges_of(cells_at(m.xyz[x.anchor], level))
            bounds = cap(m.xyz[x.nodes])
        out.append(Feature(
            family=x.family, sub_kind=x.sub_kind, anchor=x.anchor,
            anchor_xyz=np.asarray(anchor_xyz[k], dtype=np.float64), cell=cell_of[k],
            counter=counter[k], parent=row.get(x.parent, -1), depth=depth[k], point=x.point,
            label=label.core, label_xyz=m.xyz[label.core].copy(), tip=x.tip,
            size_km2=float(x.size_km2), area_km2=0.0 if x.point else f.area_km2(x.nodes),
            summit_m=x.summit_m, prominence_m=x.prominence_m, saddle_depth_m=x.saddle_depth_m,
            width_m=x.width_m, centre_m=x.centre_m, active=x.active, depth_m=label.depth_m,
            spine=label.spine, spine_m=label.spine_m, extent=extent, cap=bounds,
        ))
    nodes = [f.found[k].nodes for k in order]
    members: dict[str, NDArray[np.int32]] = {}
    for family in FAMILIES:
        rows = [q for q, k in enumerate(order) if f.found[k].family == family]
        rows.sort(key=lambda q: (out[q].depth, -nodes[q].size, q))
        members[family] = memberships(nodes, np.array(rows, dtype=np.int64), f.n)
    tiled = np.full(f.n, -1, dtype=np.int32)
    held = tile >= 0
    tiled[held] = np.array([row.get(int(k), -1) for k in tile[held].tolist()], dtype=np.int32)
    members["landform"] = tiled
    return PlanetFeatures(m.radius_m, m.spacing_m, m.size, level, tuple(out), members)


# Matching


@dataclass(frozen=True)
class FeaturePair:
    """A feature of an old set paired with one of a new set: each one's share of the
    other's cells (areas) or their distance (points)."""

    old: int
    new: int
    old_share: float  # of the old feature's cells that the new one holds
    new_share: float
    distance_m: float


@dataclass(frozen=True)
class FeatureMatch:
    pairs: tuple[FeaturePair, ...]
    old_unpaired: tuple[int, ...]
    new_unpaired: tuple[int, ...]


def match_features(old: PlanetFeatures, new: PlanetFeatures) -> FeatureMatch:
    """Pair the features of two builds of one world, family by family.

    Two areas may pair when each holds at least a third of the other's cells at the
    coarser of the two extent levels; an old feature takes the new one it shares most
    cells with, and a new one claimed twice keeps the old one sharing more. Two points
    may pair within two spacings of the coarser mesh, the nearest first.
    """
    if abs(old.radius_m - new.radius_m) > 1e-6 * old.radius_m:
        raise ValueError("Features of planets of different radii cannot be matched.")
    level = min(old.extent_level, new.extent_level)
    reach = 2 * max(old.spacing_m, new.spacing_m)
    pairs: list[FeaturePair] = []
    for family in FAMILIES:
        a = [k for k, x in enumerate(old.features) if x.family == family]
        b = [k for k, x in enumerate(new.features) if x.family == family]
        pairs += _match_areas(old, new, [k for k in a if not old.features[k].point],
                              [k for k in b if not new.features[k].point], level)
        pairs += _match_points(old, new, [k for k in a if old.features[k].point],
                               [k for k in b if new.features[k].point], reach)
    pairs.sort(key=lambda p: p.old)
    paired_old = {p.old for p in pairs}
    paired_new = {p.new for p in pairs}
    return FeatureMatch(
        tuple(pairs),
        tuple(k for k in range(len(old.features)) if k not in paired_old),
        tuple(k for k in range(len(new.features)) if k not in paired_new),
    )


def _cells(features: PlanetFeatures, rows: list[int], level: int) -> tuple[I64, I64]:
    """Cells at ``level`` of each feature, sorted by cell: (cells, rows)."""
    cells: list[I64] = []
    owner: list[I64] = []
    for k in rows:
        extent = coarsen(features.features[k].extent, features.extent_level, level)
        length = extent[:, 1] - extent[:, 0]
        c = np.repeat(extent[:, 0] - (np.cumsum(length) - length), length) + np.arange(
            int(length.sum())
        )
        cells.append(c)
        owner.append(np.full(c.size, k, dtype=np.int64))
    if not cells:
        return np.zeros(0, dtype=np.int64), np.zeros(0, dtype=np.int64)
    c, o = np.concatenate(cells), np.concatenate(owner)
    order = np.argsort(c, kind="stable")
    return c[order], o[order]


def _match_areas(
    old: PlanetFeatures, new: PlanetFeatures, a: list[int], b: list[int], level: int
) -> list[FeaturePair]:
    if not a or not b:
        return []
    ca, oa = _cells(old, a, level)
    cb, ob = _cells(new, b, level)
    size_a = dict(zip(*np.unique(oa, return_counts=True), strict=True))
    size_b = dict(zip(*np.unique(ob, return_counts=True), strict=True))
    lo = np.searchsorted(cb, ca, "left")
    hi = np.searchsorted(cb, ca, "right")
    many = hi - lo
    pick = np.repeat(lo - (np.cumsum(many) - many), many) + np.arange(int(many.sum()))
    left = np.repeat(oa, many)
    right = ob[pick]
    key, shared = np.unique(left * (len(new.features) + 1) + right, return_counts=True)
    candidates: dict[int, list[tuple[int, int]]] = {}  # old -> [(shared, new)], best first
    for k, s in zip(key.tolist(), shared.tolist(), strict=True):
        i, j = divmod(k, len(new.features) + 1)
        if s * 3 >= size_a[i] and s * 3 >= size_b[j]:
            candidates.setdefault(i, []).append((s, j))
    for options in candidates.values():
        options.sort(key=lambda option: (-option[0], option[1]))
    # Each old feature claims the new one it shares most cells with; a new one claimed
    # twice keeps the old one sharing more, and the other claims its next candidate.
    claims: dict[int, tuple[int, int]] = {}  # new -> (shared, old)
    tried = dict.fromkeys(candidates, 0)
    waiting = sorted(candidates)
    while waiting:
        i = waiting.pop()
        if tried[i] >= len(candidates[i]):
            continue
        s, j = candidates[i][tried[i]]
        tried[i] += 1
        held = claims.get(j)
        if held is None or (s, -i) > (held[0], -held[1]):
            claims[j] = (s, i)
            if held is not None:
                waiting.append(held[1])
        else:
            waiting.append(i)
    return [
        FeaturePair(i, j, s / int(size_a[i]), s / int(size_b[j]), nan)
        for j, (s, i) in claims.items()
    ]


def _match_points(
    old: PlanetFeatures, new: PlanetFeatures, a: list[int], b: list[int], reach: float
) -> list[FeaturePair]:
    if not a or not b:
        return []
    pa = np.array([old.features[k].anchor_xyz for k in a])
    pb = np.array([new.features[k].anchor_xyz for k in b])
    tree = KDTree(pb)
    chord = 2 * np.sin(min(reach / old.radius_m, pi) / 2)
    near = tree.query_ball_point(pa, chord)
    candidates: list[tuple[float, int, int]] = []
    for q, hits in enumerate(near):
        for h in hits:
            angle = float(np.arccos(np.clip(pa[q] @ pb[h], -1.0, 1.0)))
            candidates.append((angle * old.radius_m, a[q], b[h]))
    candidates.sort()
    used_a: set[int] = set()
    used_b: set[int] = set()
    out: list[FeaturePair] = []
    for distance, i, j in candidates:
        if distance > reach or i in used_a or j in used_b:
            continue
        used_a.add(i)
        used_b.add(j)
        out.append(FeaturePair(i, j, nan, nan, distance))
    return out
