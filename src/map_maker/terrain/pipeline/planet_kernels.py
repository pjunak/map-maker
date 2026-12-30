# pyright: reportArgumentType=false, reportUnknownVariableType=false
# pyright: reportUnknownMemberType=false, reportUnknownArgumentType=false
"""Compiled graph kernels for flow routing and landscape evolution on any mesh.

All kernels take CSR adjacency (``ptr``, ``nbr``) so the same code serves the
irregular sphere mesh and later regional meshes or rasters. Kernels are compiled
by Numba on first use and cached beside the package.
"""

import heapq
from collections.abc import Callable
from typing import TYPE_CHECKING, Any

import numpy as np
from numpy.typing import NDArray

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]
type B = NDArray[np.bool_]

if TYPE_CHECKING:
    prange = range

    def njit[T: Callable[..., Any]](*_args: object, **_kwargs: object) -> Callable[[T], T]:
        return lambda function: function
else:
    from numba import njit, prange


@njit(cache=True)
def priority_flood(h: F64, water: B, ptr: I64, nbr: I64, eps: float) -> tuple[F64, I64]:
    """Fill land depressions from fixed boundary nodes (Barnes et al. 2014).

    ``water`` marks fixed nodes (sea, lakes, regional boundaries); their ``h`` is
    their base level and is never changed.

    Returns the filled surface (land >= every flood path; each step up by at
    least ``eps``) and the flood parent of every land node (-1 for water and
    for land unreachable from any water).
    """
    n = h.size
    filled = h.copy()
    parent = np.full(n, -1, np.int64)
    closed = water.copy()
    heap = [(0.0, np.int64(0))]
    heap.pop()
    for i in range(n):
        if water[i]:
            for k in range(ptr[i], ptr[i + 1]):
                if not water[nbr[k]]:
                    heapq.heappush(heap, (h[i], np.int64(i)))
                    break
    while heap:
        level, c = heapq.heappop(heap)
        for k in range(ptr[c], ptr[c + 1]):
            j = nbr[k]
            if closed[j]:
                continue
            closed[j] = True
            parent[j] = c
            floor = level + eps
            if filled[j] < floor:
                filled[j] = floor
            heapq.heappush(heap, (filled[j], j))
    return filled, parent


@njit(cache=True)
def graded_flood(
    h: F64, water: B, ptr: I64, nbr: I64, length: F64, slope: F64, eps: float
) -> F64:
    """Fill land depressions so that filled ground falls towards where it spills.

    As ``priority_flood``, but a node raised from its flood parent stands at
    least its ``slope`` times the edge ``length`` above it (and at least
    ``eps``), so a filled plain rises away from its outlet at that gradient
    instead of lying level.
    """
    n = h.size
    filled = h.copy()
    closed = water.copy()
    heap = [(0.0, np.int64(0))]
    heap.pop()
    for i in range(n):
        if water[i]:
            for k in range(ptr[i], ptr[i + 1]):
                if not water[nbr[k]]:
                    heapq.heappush(heap, (h[i], np.int64(i)))
                    break
    while heap:
        level, c = heapq.heappop(heap)
        for k in range(ptr[c], ptr[c + 1]):
            j = nbr[k]
            if closed[j]:
                continue
            closed[j] = True
            floor = level + max(eps, slope[j] * length[k])
            if filled[j] < floor:
                filled[j] = floor
            heapq.heappush(heap, (filled[j], j))
    return filled


@njit(cache=True)
def priority_breach(
    h: F64, water: B, ptr: I64, nbr: I64, eps: float, least: F64 | None = None
) -> F64:
    """Lower land sills so that every land node descends to a fixed node.

    The dual of ``priority_flood``: flooding from fixed nodes in the same order, a
    node no higher than the node it is reached from lies in a depression, and
    instead of raising it, its flood path back over the lowest pass is lowered to
    just below it (each step down by at least ``eps``). Where that path would have
    to cut a fixed node, or any node below its ``least`` height, the depression fills
    up to that node instead; elsewhere the result is nowhere above ``h``.
    """
    n = h.size
    out = h.copy()
    parent = np.full(n, -1, np.int64)
    closed = water.copy()
    heap = [(0.0, np.int64(0))]
    heap.pop()
    for i in range(n):
        if water[i]:
            for k in range(ptr[i], ptr[i + 1]):
                if not water[nbr[k]]:
                    heapq.heappush(heap, (h[i], np.int64(i)))
                    break
    while heap:
        _, c = heapq.heappop(heap)
        for k in range(ptr[c], ptr[c + 1]):
            j = nbr[k]
            if closed[j]:
                continue
            closed[j] = True
            parent[j] = c
            if out[j] <= out[c]:
                # Walk towards the outlet until the path is already low enough.
                bottom = out[j]
                node, steps = c, 1
                while not water[node] and out[node] > bottom - steps * eps:
                    if least is not None and least[node] > bottom - steps * eps:
                        bottom = least[node] + steps * eps
                        out[j] = bottom
                    node, steps = parent[node], steps + 1
                if water[node] and out[node] > bottom - steps * eps:
                    bottom = out[node] + steps * eps
                    out[j] = bottom
                node, steps = c, 1
                while not water[node] and out[node] > bottom - steps * eps:
                    out[node] = bottom - steps * eps
                    node, steps = parent[node], steps + 1
            heapq.heappush(heap, (out[j], j))
    return out


@njit(cache=True, parallel=True)
def steepest_receivers(
    z: F64, water: B, ptr: I64, nbr: I64, length: F64, parent: I64
) -> tuple[I64, F64]:
    """Steepest strictly-descending neighbour on ``z``; fixed nodes keep their own ``z``."""
    n = z.size
    receiver = np.full(n, -1, np.int64)
    distance = np.zeros(n)
    for i in prange(n):
        if water[i]:
            continue
        best = 0.0
        for k in range(ptr[i], ptr[i + 1]):
            j = nbr[k]
            zj = z[j]
            slope = (z[i] - zj) / length[k]
            if slope > best:
                best = slope
                receiver[i] = j
                distance[i] = length[k]
        if receiver[i] < 0 and parent[i] >= 0:
            receiver[i] = parent[i]
            for k in range(ptr[i], ptr[i + 1]):
                if nbr[k] == parent[i]:
                    distance[i] = length[k]
    return receiver, distance


@njit(cache=True)
def accumulate(order: I64, receiver: I64, water: B, source: F64) -> F64:
    """Sum ``source`` downstream; ``order`` lists land nodes upstream-last."""
    total = source.copy()
    for idx in range(order.size - 1, -1, -1):
        i = order[idx]
        r = receiver[i]
        if r >= 0 and not water[r]:
            total[r] += total[i]
    return total


@njit(cache=True)
def accumulate_nonnegative(order: I64, receiver: I64, sink: B, source: F64) -> F64:
    """Like ``accumulate`` but losses (negative sources) cannot pass negative flow on."""
    total = source.copy()
    for idx in range(order.size - 1, -1, -1):
        i = order[idx]
        if total[i] < 0:
            total[i] = 0.0
        r = receiver[i]
        if r >= 0 and not sink[r]:
            total[r] += total[i]
    return total


@njit(cache=True)
def downstream_sum(order: I64, receiver: I64, values: F64, floor: F64) -> F64:
    """Sum ``values`` down each node's drainage path, never below ``floor``.

    ``order`` lists land nodes downstream first. A node outside it (water, or a
    node draining nowhere) keeps its own value, which ends every path through it.
    A node in it stands ``values`` above its receiver's total, or at its ``floor``
    (-inf for none) where that is higher, as erosion holds a deposit.
    """
    total = values.copy()
    for idx in range(order.size):
        i = order[idx]
        r = receiver[i]
        if r >= 0:
            total[i] += total[r]
        if total[i] < floor[i]:
            total[i] = floor[i]
    return total


@njit(cache=True)
def stream_power_implicit(
    h: F64,
    order: I64,
    receiver: I64,
    distance: F64,
    water: B,
    flux: F64,
    k_eff: F64,
    m: float,
    uplift: F64,
    dt: float,
) -> F64:
    """Braun & Willett (2013) implicit step for n = 1, downstream nodes first.

    ``flux`` is the discharge proxy (area or runoff-weighted area, m^2).
    ``k_eff`` has units making K * flux^m / distance a rate (1/yr).
    """
    out = h.copy()
    for idx in range(order.size):
        i = order[idx]
        r = receiver[i]
        base = h[i] if r < 0 else out[r]
        if r < 0:
            out[i] = h[i] + dt * uplift[i]
            continue
        f = dt * k_eff[i] * flux[i] ** m / distance[i]
        out[i] = (h[i] + dt * uplift[i] + f * base) / (1 + f)
    return out


@njit(cache=True, parallel=True)
def laplacian(
    h: F64, water: B, ptr: I64, nbr: I64, weight: F64, area: F64, sea_level: float
) -> F64:
    """Cotangent Laplacian (1/m); water neighbours are held at ``sea_level``."""
    n = h.size
    out = np.zeros(n)
    for i in prange(n):
        if water[i]:
            continue
        acc = 0.0
        for k in range(ptr[i], ptr[i + 1]):
            j = nbr[k]
            hj = sea_level if water[j] else h[j]
            acc += weight[k] * (hj - h[i])
        out[i] = acc / area[i]
    return out


@njit(cache=True)
def diffuse(
    h: F64,
    water: B,
    ptr: I64,
    nbr: I64,
    weight: F64,
    area: F64,
    diffusivity: F64,
    dt: float,
    max_rate: int,
) -> F64:
    """Explicit hillslope diffusion with automatic stable substeps."""
    # Stability: dt_sub * D * sum(w) / A < 0.5 at every node.
    worst = 0.0
    n = h.size
    for i in range(n):
        if water[i]:
            continue
        s = 0.0
        for k in range(ptr[i], ptr[i + 1]):
            s += weight[k]
        rate = diffusivity[i] * s / area[i]
        if rate > worst:
            worst = rate
    if worst <= 0:
        return h.copy()
    steps = max(1, int(np.ceil(dt * worst / 0.45)))
    steps = min(steps, max_rate)
    sub = dt / steps
    out = h.copy()
    for _ in range(steps):
        lap = laplacian(out, water, ptr, nbr, weight, area, 0.0)
        for i in range(n):
            if not water[i]:
                out[i] += sub * diffusivity[i] * lap[i]
    return out


@njit(cache=True)
def multi_source_distance(
    seeds: I64, seed_distance: F64, ptr: I64, nbr: I64, length: F64
) -> F64:
    """Dijkstra graph distance from many seeds (metres along mesh edges)."""
    n = ptr.size - 1
    dist = np.full(n, np.inf)
    heap = [(0.0, np.int64(0))]
    heap.pop()
    for s in range(seeds.size):
        i = seeds[s]
        if seed_distance[s] < dist[i]:
            dist[i] = seed_distance[s]
            heapq.heappush(heap, (dist[i], i))
    while heap:
        d, c = heapq.heappop(heap)
        if d > dist[c]:
            continue
        for k in range(ptr[c], ptr[c + 1]):
            j = nbr[k]
            nd = d + length[k]
            if nd < dist[j]:
                dist[j] = nd
                heapq.heappush(heap, (nd, j))
    return dist


@njit(cache=True, parallel=True)
def interpolate_to_lonlat(
    values: F64,
    xyz: F64,
    tri: I64,
    vt_ptr: I64,
    vt_idx: I64,
    nbr_ptr: I64,
    nbr: I64,
    nearest: I64,
    queries: F64,
) -> F64:
    """Barycentric interpolation of node values at query unit vectors.

    ``nearest`` is the closest node for each query; its incident triangles and
    those of its neighbours are searched for the containing spherical triangle.
    """
    m = queries.shape[0]
    out = np.empty(m)
    for q in prange(m):
        px, py, pz = queries[q, 0], queries[q, 1], queries[q, 2]
        found = False
        start = nearest[q]
        for ring in range(2):
            lo = nbr_ptr[start] if ring == 1 else 0
            hi = nbr_ptr[start + 1] if ring == 1 else 1
            for c in range(lo, hi):
                v = start if ring == 0 else nbr[c]
                for t in range(vt_ptr[v], vt_ptr[v + 1]):
                    a, b, cc = tri[vt_idx[t], 0], tri[vt_idx[t], 1], tri[vt_idx[t], 2]
                    # Signed volumes: the ray hits the triangle if all are >= 0.
                    wa = (
                        px * (xyz[b, 1] * xyz[cc, 2] - xyz[b, 2] * xyz[cc, 1])
                        + py * (xyz[b, 2] * xyz[cc, 0] - xyz[b, 0] * xyz[cc, 2])
                        + pz * (xyz[b, 0] * xyz[cc, 1] - xyz[b, 1] * xyz[cc, 0])
                    )
                    wb = (
                        px * (xyz[cc, 1] * xyz[a, 2] - xyz[cc, 2] * xyz[a, 1])
                        + py * (xyz[cc, 2] * xyz[a, 0] - xyz[cc, 0] * xyz[a, 2])
                        + pz * (xyz[cc, 0] * xyz[a, 1] - xyz[cc, 1] * xyz[a, 0])
                    )
                    wc = (
                        px * (xyz[a, 1] * xyz[b, 2] - xyz[a, 2] * xyz[b, 1])
                        + py * (xyz[a, 2] * xyz[b, 0] - xyz[a, 0] * xyz[b, 2])
                        + pz * (xyz[a, 0] * xyz[b, 1] - xyz[a, 1] * xyz[b, 0])
                    )
                    if wa >= -1e-14 and wb >= -1e-14 and wc >= -1e-14:
                        s = wa + wb + wc
                        out[q] = (wa * values[a] + wb * values[b] + wc * values[cc]) / s
                        found = True
                        break
                if found:
                    break
            if found:
                break
        if not found:
            out[q] = values[start]
    return out


@njit(cache=True)
def flow_length(order: I64, receiver: I64, water: B, distance: F64) -> F64:
    """Longest upstream flow path (m) ending at each node (Hack's L)."""
    length = np.zeros(receiver.size)
    for idx in range(order.size - 1, -1, -1):
        i = order[idx]
        r = receiver[i]
        if r >= 0 and not water[r]:
            candidate = length[i] + distance[i]
            if candidate > length[r]:
                length[r] = candidate
    return length


@njit(cache=True, parallel=True)
def neighbour_mix(values: F64, ptr: I64, nbr: I64, weight: F64, substeps: int) -> F64:
    """Explicit diffusion: ``substeps`` relaxations towards the neighbour mean.

    Each substep moves every node by ``weight`` (at most 0.5 for stability) of
    the way to the mean of its neighbours.
    """
    n = values.size
    current = values.copy()
    following = np.empty(n)
    for _ in range(substeps):
        for i in prange(n):
            total = 0.0
            for k in range(ptr[i], ptr[i + 1]):
                total += current[nbr[k]]
            mean = total / (ptr[i + 1] - ptr[i])
            following[i] = (1.0 - weight[i]) * current[i] + weight[i] * mean
        current, following = following, current
    return current


@njit(cache=True)
def downstream_order(receiver: I64, water: B) -> I64:
    """Land nodes ordered so every receiver precedes its donors (O(n) tree walk).

    Land nodes that drain to no water (an unfilled pit) are left out.
    """
    n = receiver.size
    count = np.zeros(n + 1, np.int64)
    for i in range(n):
        r = receiver[i]
        if not water[i] and r >= 0:
            count[r + 1] += 1
    for i in range(n):
        count[i + 1] += count[i]
    donors = np.empty(count[n], np.int64)
    fill = count[:n].copy()
    for i in range(n):
        r = receiver[i]
        if not water[i] and r >= 0:
            donors[fill[r]] = i
            fill[r] += 1
    order = np.empty(n, np.int64)
    size = 0
    for i in range(n):
        r = receiver[i]
        if not water[i] and r >= 0 and water[r]:
            order[size] = i
            size += 1
    head = 0
    while head < size:
        node = order[head]
        head += 1
        for k in range(count[node], count[node + 1]):
            order[size] = donors[k]
            size += 1
    return order[:size]



@njit(cache=True)
def multi_source_nearest(
    seeds: I64, labels: I64, ptr: I64, nbr: I64, length: F64
) -> tuple[F64, I64]:
    """Dijkstra distance (m) to the nearest seed and that seed's label."""
    n = ptr.size - 1
    dist = np.full(n, np.inf)
    owner = np.full(n, -1, np.int64)
    heap = [(0.0, np.int64(0))]
    heap.pop()
    for s in range(seeds.size):
        i = seeds[s]
        if dist[i] > 0.0:
            dist[i] = 0.0
            owner[i] = labels[s]
            heapq.heappush(heap, (0.0, i))
    while heap:
        d, c = heapq.heappop(heap)
        if d > dist[c]:
            continue
        for k in range(ptr[c], ptr[c + 1]):
            j = nbr[k]
            nd = d + length[k]
            if nd < dist[j]:
                dist[j] = nd
                owner[j] = owner[c]
                heapq.heappush(heap, (nd, j))
    return dist, owner


@njit(cache=True)
def reach_of_cuts(
    depth: F64, half: F64, land: B, ptr: I64, nbr: I64, length: F64, least: float
) -> tuple[F64, I64]:
    """What is left of the cuts around every land node, and the node it comes from.

    A cut of ``depth`` at a node fades with the way from it over land, by half every
    ``half`` metres of that node. Where several cuts reach a node the most that is left
    counts; below ``least`` a cut ends.
    """
    left = depth.copy()
    source = np.arange(depth.size)
    heap = [(0.0, np.int64(0))]
    heap.pop()
    for i in range(depth.size):
        if land[i] and depth[i] > least:
            heapq.heappush(heap, (-depth[i], np.int64(i)))
    while heap:
        negative, c = heapq.heappop(heap)
        if -negative < left[c]:
            continue
        for k in range(ptr[c], ptr[c + 1]):
            j = nbr[k]
            there = -negative * 0.5 ** (length[k] / half[source[c]])
            if land[j] and there > max(left[j], least):
                left[j] = there
                source[j] = source[c]
                heapq.heappush(heap, (-there, j))
    return left, source


@njit(cache=True)
def draining_to(receiver: I64, water: B, sinks: I64) -> B:
    """Land nodes whose steepest-descent path ends at one of ``sinks`` (pits)."""
    n = receiver.size
    count = np.zeros(n + 1, np.int64)
    for i in range(n):
        r = receiver[i]
        if not water[i] and r >= 0:
            count[r + 1] += 1
    for i in range(n):
        count[i + 1] += count[i]
    donors = np.empty(count[n], np.int64)
    fill = count[:n].copy()
    for i in range(n):
        r = receiver[i]
        if not water[i] and r >= 0:
            donors[fill[r]] = i
            fill[r] += 1
    inside = np.zeros(n, np.bool_)
    stack = np.empty(n, np.int64)
    size = 0
    for s in range(sinks.size):
        inside[sinks[s]] = True
        stack[size] = sinks[s]
        size += 1
    while size:
        size -= 1
        node = stack[size]
        for k in range(count[node], count[node + 1]):
            donor = donors[k]
            if not inside[donor]:
                inside[donor] = True
                stack[size] = donor
                size += 1
    return inside


@njit(cache=True)
def erosion_step(
    h: F64,
    order: I64,
    receiver: I64,
    distance: F64,
    water: B,
    area: F64,
    process_area: float,
    erodibility: F64,
    m: float,
    uplift: F64,
    dt: float,
    snowline: F64,
    glacial: tuple[float, float, float],
    base: F64,
    floor: float,
    deposit: F64,
    steep_steepness: float,
) -> F64:
    """One fused implicit stream-power step (Braun and Willett 2013).

    Erosion is K (A + A0)^m S (1 + (A + A0)^m S / ``steep_steepness``): linear in
    slope where channel steepness is low and quadratic where it is much higher
    than ``steep_steepness`` (inf: linear everywhere); each node's drop to its
    receiver solves a quadratic. Drainage area includes the process area;
    erodibility rises above the ``snowline``
    (empty to disable) as 1 + boost * (z - ELA) / scale, capped. Fixed (water)
    nodes take ``base``; land stays at least ``floor``. Land never erodes below
    ``deposit`` (empty to disable), a plain that sediment keeps at its level; it
    holds inside the sweep, so each node grades to its receiver's held height.
    """
    boost, scale, cap = glacial
    glaciers = snowline.size > 0
    held = deposit.size > 0
    out = h.copy()
    for idx in range(order.size):
        i = order[idx]
        if water[i]:
            # A fixed node that drainage crosses (``route``) holds its base.
            out[i] = base[i]
            continue
        r = receiver[i]
        if r < 0:
            out[i] = h[i] + dt * uplift[i]
            continue
        k = erodibility[i]
        if glaciers:
            above = (h[i] - snowline[i]) / scale
            if above > 0.0:
                k *= min(1.0 + boost * above, cap)
        area_term = (area[i] + process_area) ** m
        f = dt * k * area_term / distance[i]
        c = h[i] + dt * uplift[i] - out[r]
        if c > 0.0 and steep_steepness < np.inf:
            # The drop s solves a s^2 + (1 + f) s - c = 0 with a = f (A + A0)^m / (L k_c).
            a = f * area_term / (distance[i] * steep_steepness)
            out[i] = out[r] + 2.0 * c / ((1.0 + f) + np.sqrt((1.0 + f) ** 2 + 4.0 * a * c))
        else:
            out[i] = (h[i] + dt * uplift[i] + f * out[r]) / (1 + f)
        if held and out[i] < deposit[i]:
            out[i] = deposit[i]
    for i in range(h.size):
        if water[i]:
            out[i] = base[i]
        elif out[i] < floor:
            out[i] = floor
    return out


@njit(cache=True)
def limit_slopes(
    h: F64,
    water: B,
    ptr: I64,
    nbr: I64,
    length: F64,
    max_slope: float,
    floor: float,
    deposit: F64,
) -> F64:
    """The highest surface at or below ``h`` no steeper than ``max_slope`` per metre.

    Each land node falls to at most ``max_slope`` times its graph distance above
    any other node: a multi-source Dijkstra from the nodes standing below a
    too-steep neighbour. Fixed (water) nodes keep their height; land stays at
    least ``floor`` and ``deposit`` (empty to disable), so a plain's edge may
    keep a steeper step.
    """
    out = h.copy()
    held = deposit.size > 0
    heap = [(0.0, np.int64(0))]
    heap.pop()
    for i in range(h.size):
        for k in range(ptr[i], ptr[i + 1]):
            j = nbr[k]
            if not water[j] and h[j] > h[i] + max_slope * length[k]:
                heapq.heappush(heap, (h[i], np.int64(i)))
                break
    while heap:
        level, c = heapq.heappop(heap)
        if level > out[c]:
            continue
        for k in range(ptr[c], ptr[c + 1]):
            j = nbr[k]
            if water[j]:
                continue
            lowered = max(level + max_slope * length[k], floor)
            if held and lowered < deposit[j]:
                lowered = deposit[j]
            if lowered < out[j]:
                out[j] = lowered
                heapq.heappush(heap, (lowered, j))
    return out


@njit(cache=True)
def hold_courses(
    h: F64,
    fixed: B,
    ptr: I64,
    nbr: I64,
    nodes: I64,
    starts: I64,
    exits: I64,
    heads: I64,
    on_course: B,
    step: float,
    floor: float,
    levels: I64,
) -> F64:
    """``h`` with each course the lowest descending line of its valley (ADR-0183).

    Course ``c`` is ``nodes[starts[c]:starts[c + 1]]``, land nodes from its source
    on, draining into ``exits[c]`` (a fixed node or a node of an earlier course).
    Courses are walked in order, each from its source: every node goes to at most
    ``step`` below its lowest neighbour that is on no course (``on_course``) and
    not fixed, and below the course node before it, never below ``floor``. The
    last node stays at least ``step`` above its exit, so a tributary drains into
    its trunk and no course node falls below the level it drains to. Only lowers,
    except where those floors hold a node up.

    A course that enters past a fixed node (a regional tile's rim, or a lake it
    leaves) starts below that node, ``heads[c]`` (-1: from its source). An exit
    of -1 holds the last node above nothing but ``floor`` (a window's routing rim).

    A course into a drawn lake is held above node ``levels[c]`` (-1: none), where the
    lake drains or a lake node at its level, and never falls below it: each node
    stays as many ``step`` above it as nodes remain, so it can still descend there.
    Where a bank lies lower, the node is held at that least height; from the first
    node whose ground, or the course node before it, leaves less (the river would
    have to climb to the lake) it is left as it lies, so it never draws the lake down
    (ADR-0184).
    """
    out = h.copy()
    for c in range(starts.size - 1):
        above = np.inf
        if heads[c] >= 0:
            above = out[heads[c]]
        level = -np.inf
        if levels[c] >= 0:
            level = out[levels[c]]
        last = starts[c + 1] - 1
        for k in range(starts[c], starts[c + 1]):
            i = nodes[k]
            low = above
            for j in range(ptr[i], ptr[i + 1]):
                n = nbr[j]
                if not on_course[n] and not fixed[n] and out[n] < low:
                    low = out[n]
            value = min(out[i], low - step)
            if levels[c] >= 0:
                least = level + step * (last - k + 1)
                if min(out[i], above - step) < least:
                    break
                value = max(value, least)
            bottom = floor
            if k == last and exits[c] >= 0:
                bottom = max(floor, out[exits[c]] + step)
            out[i] = max(value, bottom)
            above = out[i]
    return out


@njit(cache=True)
def bank_courses(
    h: F64,
    fixed: B,
    ptr: I64,
    nbr: I64,
    nodes: I64,
    starts: I64,
    exits: I64,
    bounded: B,
    on_course: B,
    step: float,
) -> F64:
    """``h`` with each held course kept above its exit and its banks above the course.

    For a regional tile's stretches (ADR-0183), after ``hold_courses``: each node of
    a ``bounded`` stretch with an exit stands at least as many ``step`` above the exit
    as nodes remain to it, so the stretch never falls below where it leaves; then
    every neighbour of a stretch node that is on no course and not fixed stands at
    least ``step`` above that node, so the ground beside a course does not drain past
    it to a lower outlet. Only raises.
    """
    out = h.copy()
    for c in range(starts.size - 1):
        last = starts[c + 1] - 1
        if bounded[c] and exits[c] >= 0:
            level = out[exits[c]]
            for k in range(starts[c], last + 1):
                least = level + step * (last - k + 1)
                if out[nodes[k]] < least:
                    out[nodes[k]] = least
        for k in range(starts[c], last + 1):
            i = nodes[k]
            bank = out[i] + step
            for j in range(ptr[i], ptr[i + 1]):
                n = nbr[j]
                if not on_course[n] and not fixed[n] and out[n] < bank:
                    out[n] = bank
    return out


@njit(cache=True)
def spread_lakes(
    source: I64,
    seeds: I64,
    z: F64,
    brims: F64,
    land: B,
    level: F64,
    outline: B,
    shore: float,
    hollows: bool,
    ptr: I64,
    nbr: I64,
) -> None:
    """Spreads each lake's water from its ``seeds``, wet cells in the order they claim ground.

    ``source`` holds the core cell each cell's water comes from, -1 where dry, and is
    filled in place. Water stands at the core's ``level`` over connected ground up to
    ``shore`` above it, whatever lake lies nearest: inside the lake's own ``outline``
    (cells there carry its level) and, with ``hollows``, where water can stand (``brims``)
    at least to within ``shore`` of the level.
    """
    stack = np.empty(z.size, np.int64)
    for seed in seeds:
        c = source[seed]
        top, size = level[c], 1
        stack[0] = seed
        while size:
            size -= 1
            i = stack[size]
            for m in range(ptr[i], ptr[i + 1]):
                j = nbr[m]
                if source[j] >= 0 or not land[j] or z[j] > top + shore:
                    continue
                if (outline[j] and level[j] == top) or (hollows and brims[j] >= top - shore):
                    source[j] = c
                    stack[size] = j
                    size += 1
