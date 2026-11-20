# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false
# pyright: reportUnknownArgumentType=false
"""Regions given as a value per node of a sphere mesh, as map geometry.

A region is the set of nodes with one value; its ground is the nearest-node (Voronoi)
cells of those nodes. The outline between two regions runs along the Voronoi edges,
from the circumcentre of one triangle to the next, so outlines, rings and the
nearest-node fill of every view (``NodeLookup``) meet exactly at every zoom.

``MeshEdges`` prepares a mesh once (every edge with the triangles on either side);
``region_rings`` then outlines any value per node in a fraction of a second on a
planet of millions of nodes.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray
from scipy.spatial import KDTree  # pyright: ignore[reportMissingTypeStubs]

from map_maker.terrain.adapters.map_overlays import Areas, Lines, Rings

type F64 = NDArray[np.float64]
type I32 = NDArray[np.int32]
type I64 = NDArray[np.int64]
type B = NDArray[np.bool_]

LOOKUP_CHUNK = 1 << 20  # points per nearest-node query, to bound memory


def _lonlat(xyz: F64) -> tuple[F64, F64]:
    return (np.degrees(np.arctan2(xyz[:, 1], xyz[:, 0])),
            np.degrees(np.arcsin(np.clip(xyz[:, 2], -1.0, 1.0))))


def _unit(lon_deg: F64, lat_deg: F64) -> F64:
    lam, phi = np.radians(lon_deg), np.radians(lat_deg)
    return np.stack((np.cos(phi) * np.cos(lam), np.cos(phi) * np.sin(lam), np.sin(phi)), axis=-1)


@dataclass(frozen=True, eq=False)
class MeshEdges:
    """Every edge of a closed sphere mesh once, as ``u -> v`` with the triangle ``left``
    of it (in which ``u -> v`` runs counter-clockwise seen from outside) and the one
    ``right`` of it."""

    xyz: F64
    triangles: I64
    u: I32
    v: I32
    left: I32
    right: I32

    @staticmethod
    def of(xyz: F64, triangles: I64) -> MeshEdges:
        xyz = np.asarray(xyz, dtype=np.float64)
        triangles = np.asarray(triangles, dtype=np.int64).copy()
        a, b, c = (xyz[triangles[:, k]] for k in range(3))
        inward = np.einsum("ij,ij->i", np.cross(b - a, c - a), a) < 0
        triangles[inward] = triangles[inward][:, [0, 2, 1]]
        count = len(xyz)
        tri = np.repeat(np.arange(len(triangles), dtype=np.int64), 3)
        src = triangles.reshape(-1)
        dst = triangles[:, [1, 2, 0]].reshape(-1)
        forward = src < dst
        key = np.minimum(src, dst) * count + np.maximum(src, dst)
        ahead = np.argsort(key[forward], kind="stable")
        behind = np.argsort(key[~forward], kind="stable")
        if len(ahead) != len(behind) or not np.array_equal(key[forward][ahead],
                                                           key[~forward][behind]):
            raise ValueError("Regions need a closed mesh: every edge between two triangles.")
        return MeshEdges(
            xyz, triangles, src[forward][ahead].astype(np.int32),
            dst[forward][ahead].astype(np.int32), tri[forward][ahead].astype(np.int32),
            tri[~forward][behind].astype(np.int32),
        )

    @property
    def nodes(self) -> int:
        return len(self.xyz)

    def centres(self, triangles: NDArray[np.integer]) -> F64:
        """Circumcentres (unit vectors) of triangles: their Voronoi vertices."""
        corners = self.triangles[triangles]
        a, b, c = (self.xyz[corners[:, k]] for k in range(3))
        normal = np.cross(b - a, c - a)
        return normal / np.linalg.norm(normal, axis=1, keepdims=True)


@dataclass(frozen=True, eq=False)
class RegionRings:
    """The outlines of regions: ring ``k`` runs through the circumcentres of triangles
    ``triangle[starts[k]:starts[k + 1]]`` with its region on the left; each of its edges
    leaves vertex ``i`` for vertex ``i + 1`` (the last for the first) and has region
    ``other[i]`` (-1 none) at node ``across[i]`` on its right."""

    xyz: F64  # vertices
    starts: I64
    region: I64  # per ring
    other: I32  # per edge
    across: I32  # per edge


def region_rings(edges: MeshEdges, region: NDArray[np.integer]) -> RegionRings:
    """Every region's outline rings; regions are values from 0 (-1 is none)."""
    region = np.asarray(region, dtype=np.int64)
    if region.shape != (edges.nodes,):
        raise ValueError("Regions need one value per mesh node.")
    ru, rv = region[edges.u], region[edges.v]
    cut = np.flatnonzero(ru != rv)
    u, v = edges.u[cut], edges.v[cut]
    left, right = edges.left[cut].astype(np.int64), edges.right[cut].astype(np.int64)
    ru, rv = ru[cut], rv[cut]
    # Region of u walks right -> left with u on its left; region of v the other way.
    own = np.concatenate((ru, rv))
    other = np.concatenate((rv, ru)).astype(np.int32)
    across = np.concatenate((v, u)).astype(np.int32)
    start = np.concatenate((right, left))
    end = np.concatenate((left, right))
    keep = own >= 0
    own, other, across, start, end = own[keep], other[keep], across[keep], start[keep], end[keep]
    triangles = len(edges.triangles)
    key = own * triangles + start
    order = np.argsort(key, kind="stable")
    own, other, across, start, end, key = (
        own[order], other[order], across[order], start[order], end[order], key[order])
    following = np.searchsorted(key, own * triangles + end)
    if len(key) and (following.max() >= len(key)
                     or not np.array_equal(key[following], own * triangles + end)):
        raise ValueError("Region outlines do not close; the mesh is not a closed sphere.")
    seen = np.zeros(len(key), dtype=bool)
    ring_edges: list[NDArray[np.int64]] = []
    nxt = following.tolist()
    for first in range(len(key)):
        if seen[first]:
            continue
        walk = [first]
        at = nxt[first]
        while at != first:
            walk.append(at)
            at = nxt[at]
        path = np.array(walk, dtype=np.int64)
        seen[path] = True
        ring_edges.append(path)
    sizes = [len(path) for path in ring_edges]
    flat = np.concatenate(ring_edges) if ring_edges else np.zeros(0, np.int64)
    return RegionRings(
        edges.centres(start[flat]),
        np.concatenate(([0], np.cumsum(sizes, dtype=np.int64))).astype(np.int64),
        own[flat[np.cumsum([0, *sizes[:-1]], dtype=np.int64)]] if sizes
        else np.zeros(0, np.int64),
        other[flat], across[flat],
    )


def _signed_area(xyz: F64) -> float:
    """Area enclosed counter-clockwise (steradians, negative clockwise), about the ring's
    centre; good for rings within a hemisphere of their centre."""
    centre = xyz.sum(axis=0)
    norm = np.linalg.norm(centre)
    centre = centre / norm if norm > 1e-12 else xyz[0]
    p, q = xyz, np.roll(xyz, -1, axis=0)
    triple = np.einsum("ij,ij->i", np.broadcast_to(centre, p.shape), np.cross(p, q))
    below = 1 + p @ centre + np.einsum("ij,ij->i", p, q) + q @ centre
    return float(2 * np.arctan2(triple, below).sum())


def _inside(point: F64, ring: F64) -> bool:
    """Whether ``point`` lies inside ``ring`` (gnomonic projection about the ring's centre)."""
    centre = ring.sum(axis=0)
    centre /= np.linalg.norm(centre)
    if point @ centre <= 0 or (ring @ centre <= 0).any():
        return False
    east = np.cross([0.0, 0.0, 1.0], centre)
    east = east / np.linalg.norm(east) if np.linalg.norm(east) > 1e-12 else np.array([1.0, 0, 0])
    north = np.cross(centre, east)
    flat = ring / (ring @ centre)[:, None]
    x, y = flat @ east, flat @ north
    px, py = (point / (point @ centre)) @ east, (point / (point @ centre)) @ north
    x2, y2 = np.roll(x, -1), np.roll(y, -1)
    crosses = (y > py) != (y2 > py)
    at = x + (py - y) * (x2 - x) / np.where(y2 != y, y2 - y, 1.0)
    return bool(np.count_nonzero(crosses & (px < at)) % 2)


def ring_set(rings: RegionRings) -> Rings:
    """``Rings`` for export: outer rings (counter-clockwise) with their holes."""
    count = len(rings.starts) - 1
    parts = [rings.xyz[rings.starts[k]:rings.starts[k + 1]] for k in range(count)]
    area = np.array([_signed_area(part) for part in parts])
    outer = np.arange(count, dtype=np.int64)
    for k in np.flatnonzero(area < 0).tolist():
        candidates = [j for j in np.flatnonzero((rings.region == rings.region[k]) & (area > 0))
                      .tolist() if _inside(parts[k][0], parts[j])]
        same = np.flatnonzero((rings.region == rings.region[k]) & (area > 0)).tolist()
        pool = candidates or same
        if pool:
            outer[k] = min(pool, key=lambda j: area[j]) if candidates else max(
                pool, key=lambda j: area[j])
    lon, lat = _lonlat(rings.xyz)
    return Rings(lon, lat, rings.starts, rings.region.astype(np.int64), outer)


def outline_lines(
    rings: RegionRings, drawn: Callable[[NDArray[np.int64], I32, I32], B],
    colour: NDArray[np.uint8], *, width: float, rank: NDArray[np.float64] | float = 0.5,
    ids: Sequence[str] = (), dashed: bool = False,
) -> Lines:
    """The runs of ring edges for which ``drawn(region, other, across)`` holds, as lines
    in their region's ``colour`` (one RGBA row per region); ``ids`` name regions."""
    count = len(rings.starts) - 1
    parts: list[tuple[NDArray[np.float64], NDArray[np.float64]]] = []
    owners: list[int] = []
    lon, lat = _lonlat(rings.xyz)
    for k in range(count):
        a, b = int(rings.starts[k]), int(rings.starts[k + 1])
        owner = int(rings.region[k])
        flags = drawn(np.full(b - a, owner, dtype=np.int64), rings.other[a:b],
                      rings.across[a:b])
        if not flags.any():
            continue
        # Edge i joins vertex i to i + 1; walk from just after an undrawn edge so runs
        # that pass the ring's first vertex stay whole.
        size = b - a
        shift = 0 if flags.all() else (int(np.flatnonzero(~flags)[0]) + 1) % size
        order = (np.arange(size) + shift) % size
        flags = flags[order]
        if flags.all():
            vertices = np.append(order, order[0])
            parts.append((lon[a:b][vertices], lat[a:b][vertices]))
            owners.append(owner)
            continue
        edge = 0
        while edge < size:
            if not flags[edge]:
                edge += 1
                continue
            stop = edge
            while stop < size and flags[stop]:
                stop += 1
            vertices = order[np.arange(edge, stop + 1) % size]
            parts.append((lon[a:b][vertices], lat[a:b][vertices]))
            owners.append(owner)
            edge = stop
    owner_array = np.array(owners, dtype=np.int64)
    ranks = np.broadcast_to(np.asarray(rank, dtype=np.float64), (max(len(colour), 1),))
    return Lines.of(
        parts, colour=colour[owner_array] if len(parts) else np.zeros((0, 4), np.uint8),
        width=width, rank=ranks[owner_array] if len(parts) else np.zeros(0), dashed=dashed,
        ids=[ids[o] for o in owners] if ids else None,
    )


def region_neighbours(edges: MeshEdges, region: NDArray[np.integer]) -> I64:
    """Pairs (a, b), a < b, of regions whose ground touches, sorted."""
    region = np.asarray(region, dtype=np.int64)
    a, b = region[edges.u], region[edges.v]
    touch = (a != b) & (a >= 0) & (b >= 0)
    pairs = np.stack((np.minimum(a[touch], b[touch]), np.maximum(a[touch], b[touch])), axis=1)
    return np.unique(pairs, axis=0) if len(pairs) else np.zeros((0, 2), np.int64)


def region_centres(xyz: F64, area: F64, region: NDArray[np.integer], count: int
                   ) -> tuple[F64, F64, F64]:
    """Each region's label place, the node of the region nearest its area-weighted
    centre, as longitude and latitude, and its area (in the units of ``area``)."""
    region = np.asarray(region, dtype=np.int64)
    inside = np.flatnonzero(region >= 0)
    owner = region[inside]
    total = np.bincount(owner, weights=area[inside], minlength=count)
    centre = np.stack([np.bincount(owner, weights=xyz[inside, k] * area[inside],
                                   minlength=count) for k in range(3)], axis=1)
    norm = np.linalg.norm(centre, axis=1, keepdims=True)
    centre = centre / np.where(norm > 0, norm, 1.0)
    closeness = np.einsum("ij,ij->i", xyz[inside], centre[owner])
    order = np.lexsort((-closeness, owner))
    first = np.searchsorted(owner[order], np.arange(count))
    found = np.full(count, -1, dtype=np.int64)
    present = first < len(order)
    present[present] &= owner[order][first[present]] == np.arange(count)[present]
    found[present] = inside[order][first[present]]
    lon, lat = _lonlat(xyz[np.maximum(found, 0)])
    return np.where(present, lon, 0.0), np.where(present, lat, 0.0), total


def area_overlay(
    edges: MeshEdges, region: NDArray[np.integer], fill: NDArray[np.uint8], *,
    outline: Callable[[NDArray[np.int64], I32, I32], B] | None,
    outline_colour: NDArray[np.uint8] | None = None, outline_width: float = 1.0,
    dashed: bool = False, ids: Sequence[str] | None = None,
    names: Sequence[str] | None = None,
) -> Areas:
    """``Areas`` of a value per node: filled with ``fill`` (one RGBA row per region) and
    outlined where ``outline(region, other, across)`` holds (none if None). Its rings
    for export are worked out when first asked for."""
    count = len(fill)
    region = np.asarray(region, dtype=np.int32).copy()
    region.setflags(write=False)
    id_list = list(ids) if ids is not None else [""] * count
    found: list[RegionRings] = []

    def rings() -> RegionRings:
        if not found:
            found.append(region_rings(edges, region))
        return found[0]

    lines = outline_lines(
        rings(), outline, outline_colour if outline_colour is not None else fill,
        width=outline_width, ids=id_list, dashed=dashed,
    ) if outline is not None else Lines.of([], colour=np.zeros((0, 4), np.uint8))
    return Areas(region, np.asarray(fill, dtype=np.uint8), lines, tuple(id_list),
                 tuple(names) if names is not None else ("",) * count,
                 lambda: ring_set(rings()))


def distinct_colours(count: int, pairs: NDArray[np.integer], order: Sequence[int],
                     preferred: Sequence[int], palette: int) -> NDArray[np.int64]:
    """A colour (0 to ``palette`` - 1) for each region so that touching regions (``pairs``)
    differ where the palette allows: regions in ``order`` each take the first colour from
    their ``preferred`` one on that no coloured neighbour has (their preferred one if all
    are taken), so a region keeps its colour while its neighbours stay alike."""
    neighbours: list[set[int]] = [set() for _ in range(count)]
    for a, b in np.asarray(pairs, dtype=np.int64).reshape(-1, 2).tolist():
        neighbours[a].add(b)
        neighbours[b].add(a)
    colour = np.full(count, -1, dtype=np.int64)
    for k in order:
        used = {int(colour[n]) for n in neighbours[k]}
        start = int(preferred[k]) % palette
        colour[k] = next(((start + step) % palette for step in range(palette)
                          if (start + step) % palette not in used), start)
    return colour


class NodeLookup:
    """The nearest mesh node of any point: the Voronoi cell it lies in.

    World-frame lookups are cached by their raster shape and central meridian.
    """

    def __init__(self, xyz: F64, tree: KDTree | None = None) -> None:
        self.size = len(xyz)
        self._tree = tree if tree is not None else KDTree(np.asarray(xyz, dtype=np.float64))
        self._world: dict[tuple[int, int, float], I32] = {}

    def nearest(self, points: F64) -> I32:
        """Nearest node of each unit vector, (m, 3) -> (m,)."""
        out = np.empty(len(points), dtype=np.int32)
        for begin in range(0, len(points), LOOKUP_CHUNK):
            chunk = np.asarray(points[begin:begin + LOOKUP_CHUNK], dtype=np.float64)
            out[begin:begin + len(chunk)] = self._tree.query(chunk, workers=-1)[1]
        return out

    def world(self, rows: int, columns: int, central_meridian_deg: float) -> I32:
        """Nearest node of each pixel centre of a world-frame raster (rows, columns)."""
        key = (rows, columns, float(central_meridian_deg))
        found = self._world.get(key)
        if found is None:
            lon = central_meridian_deg - 180 + (np.arange(columns) + 0.5) / columns * 360
            lat = 90 - (np.arange(rows) + 0.5) / rows * 180
            found = np.empty((rows, columns), dtype=np.int32)
            step = max(1, LOOKUP_CHUNK // columns)
            for row in range(0, rows, step):
                glon, glat = np.meshgrid(lon, lat[row:row + step])
                found[row:row + step] = self.nearest(
                    _unit(glon.ravel(), glat.ravel())).reshape(glon.shape)
            self._world[key] = found
        return found
