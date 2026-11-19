# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false
# pyright: reportUnknownArgumentType=false
"""Markets, freight and the trade hierarchy of towns (LW-B4).

Ported from the research prototype (``settle.py``, ``s2_sizes.py``, ``polity.orders``),
after the [settlement gazetteer](../../../../docs/research/2026-11-10-settlement-gazetteer.md):

- **Market sites.** Best sites first, a town where ``NEED`` people live within
  ``REACH_H`` hours on foot on ground no other market claims. Old towns and deserted
  sites claim first, so a town keeps its site while it holds a market.
- **Markets.** Every place belongs to its nearest town on foot.
- **Freight.** Towns are linked where their freight areas meet, by land and river; a
  coastal town has a roadstead, and roadsteads are linked by sea. A link that a third
  town shortens is dropped.
- **Orders.** Towns compete for the trade of their neighbours (Harris-Wilson): each
  market's demand goes to centres by size to the power ``ALPHA`` times the falling
  exponential of freight hours; centres that hold less than an order's floor give up.
  Trade across a border goes as if further, by the friction of the two kingdoms.

The kernels keep the prototype's order of operations, so the harness can hold them
against it value for value.
"""

import heapq
from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

import numpy as np
from numpy.typing import NDArray

if TYPE_CHECKING:
    prange = range

    def njit[T: Callable[..., Any]](*_args: object, **_kwargs: object) -> Callable[[T], T]:
        return lambda function: function
else:
    from numba import njit, prange

type B = NDArray[np.bool_]
type I8 = NDArray[np.int8]
type I32 = NDArray[np.int32]
type I64 = NDArray[np.int64]
type F32 = NDArray[np.float32]
type F64 = NDArray[np.float64]

NEED = 5000.0  # people a market town needs within REACH_H hours on foot
REACH_H = 10.0  # hours on foot of a town's market
AREA_H = 60.0  # hours on foot within which a place is counted to its nearest town
LAND_LINK_H = 400.0  # freight hours within which towns are linked over land
DETOUR = 0.95  # a link goes when a third town offers a way round no longer than this share
SHARES = (0.05, 0.04, 0.02, 0.008)  # townspeople per person of the trade a town holds, by order
ALPHA = 1.3  # power of a centre's size in the competition for trade
RANGES_H = (5.0, 14.0, 45.0)  # freight hours over which trade falls off, orders 2 to 4
FLOORS = (40e3, 400e3, 4e6)  # people of trade a centre of orders 2 to 4 needs to hold
REACH_RANGES = 4.0  # trade is counted within this many ranges
STEPS = 400  # rounds of the competition before the weakest under a floor give up
RELAX = 0.5  # how far a centre moves towards the trade it holds, each round (power)
TOLERANCE = 1e-5  # relative change at which the competition has settled

LAND, SEA, LANDING = 0, 1, 2  # kinds of freight link: overland or river, sea lane, port


@njit(cache=True)
def least_cost(
    ptr: I64, nbr: I64, cost: F64, sources: I64, start: F64, limit: float
) -> tuple[F64, I64, I64]:
    """Dijkstra from ``sources`` (with ``start`` costs): cost, owner source index and
    previous node of every node. ``cost`` is per directed link; nothing is reached
    from a node beyond ``limit``."""
    n = len(ptr) - 1
    dist = np.full(n, np.inf)
    owner = np.full(n, -1, dtype=np.int64)
    prev = np.full(n, -1, dtype=np.int64)
    cap = 4 * n + 16
    hd = np.empty(cap)
    hn = np.empty(cap, dtype=np.int64)
    size = 0
    for k in range(len(sources)):
        s = sources[k]
        if start[k] < dist[s]:
            dist[s] = start[k]
            owner[s] = k
            hd[size] = start[k]
            hn[size] = s
            i = size
            size += 1
            while i > 0:
                parent = (i - 1) // 2
                if hd[parent] <= hd[i]:
                    break
                hd[parent], hd[i] = hd[i], hd[parent]
                hn[parent], hn[i] = hn[i], hn[parent]
                i = parent
    while size > 0:
        d0 = hd[0]
        u = hn[0]
        size -= 1
        hd[0] = hd[size]
        hn[0] = hn[size]
        i = 0
        while True:
            left = 2 * i + 1
            if left >= size:
                break
            small = left
            if left + 1 < size and hd[left + 1] < hd[left]:
                small = left + 1
            if hd[i] <= hd[small]:
                break
            hd[small], hd[i] = hd[i], hd[small]
            hn[small], hn[i] = hn[i], hn[small]
            i = small
        if d0 > dist[u] or d0 > limit:
            continue
        for e in range(ptr[u], ptr[u + 1]):
            v = nbr[e]
            nd = d0 + cost[e]
            if nd < dist[v]:
                dist[v] = nd
                owner[v] = owner[u]
                prev[v] = u
                if size < cap:
                    hd[size] = nd
                    hn[size] = v
                    i = size
                    size += 1
                    while i > 0:
                        parent = (i - 1) // 2
                        if hd[parent] <= hd[i]:
                            break
                        hd[parent], hd[i] = hd[i], hd[parent]
                        hn[parent], hn[i] = hn[i], hn[parent]
                        i = parent
    return dist, owner, prev


@njit(cache=True)
def _markets(
    ptr: I64, nbr: I64, cost: F64, people: F64, order: I64, need: float, reach: float,
    owner: I64,
) -> I64:
    """Sites in ``order``: a town where ``need`` people live within ``reach`` on ground no
    market claims. ``owner`` holds the claims (-1 free) and is updated."""
    n = len(ptr) - 1
    stamp = np.full(n, -1, dtype=np.int64)
    best = np.empty(n)
    got = np.empty(n, dtype=np.int64)
    seats = np.empty(len(order), dtype=np.int64)
    count = 0
    base = owner.max() + 1
    for s in order:
        if owner[s] >= 0:
            continue
        heap = [(0.0, s)]
        stamp[s] = s
        best[s] = 0.0
        total = 0.0
        taken = 0
        while len(heap) > 0:
            dd, u = heapq.heappop(heap)
            if dd > best[u]:
                continue
            got[taken] = u
            taken += 1
            total += people[u]
            if total >= need:
                break
            for e in range(ptr[u], ptr[u + 1]):
                v = nbr[e]
                if owner[v] >= 0:
                    continue
                nd = dd + cost[e]
                if nd > reach:
                    continue
                if stamp[v] != s or nd < best[v]:
                    stamp[v] = s
                    best[v] = nd
                    heapq.heappush(heap, (nd, v))
        if total >= need:
            for i in range(taken):
                owner[got[i]] = base + count
            seats[count] = s
            count += 1
    return seats[:count]


@njit(cache=True)
def _meeting_edges(
    ptr: I64, nbr: I64, cost: F64, dist: F64, owner: I64, count: int
) -> tuple[I64, I64, I64, I64, F64]:
    """For each pair of neighbouring owners a < b, the cheapest link u -> v where their
    areas meet, and the cost of the way a .. u -> v .. b."""
    best = dict()
    n = len(ptr) - 1
    for u in range(n):
        a = owner[u]
        if a < 0:
            continue
        for e in range(ptr[u], ptr[u + 1]):
            v = nbr[e]
            b = owner[v]
            if b <= a:
                continue
            total = dist[u] + cost[e] + dist[v]
            if not np.isfinite(total):
                continue
            key = a * count + b
            if key not in best or total < best[key][0]:
                best[key] = (total, u, v)
    m = len(best)
    oa = np.empty(m, dtype=np.int64)
    ob = np.empty(m, dtype=np.int64)
    eu = np.empty(m, dtype=np.int64)
    ev = np.empty(m, dtype=np.int64)
    tot = np.empty(m)
    i = 0
    for key in best:
        t, u, v = best[key]
        oa[i] = key // count
        ob[i] = key % count
        eu[i] = u
        ev[i] = v
        tot[i] = t
        i += 1  # noqa: SIM113 (numba iterates its typed dict without enumerate)
    return oa, ob, eu, ev, tot


@njit(cache=True)
def _prune(oa: I64, ob: I64, tot: F64, count: int, detour: float) -> B:
    """Drop a link when a third town offers a way round no longer than ``detour`` of it
    on either leg."""
    deg = np.zeros(count + 1, dtype=np.int64)
    for i in range(len(oa)):
        deg[oa[i] + 1] += 1
        deg[ob[i] + 1] += 1
    ptr = np.cumsum(deg)
    fill = ptr[:-1].copy()
    other = np.empty(2 * len(oa), dtype=np.int64)
    cost = np.empty(2 * len(oa))
    for i in range(len(oa)):
        other[fill[oa[i]]] = ob[i]
        cost[fill[oa[i]]] = tot[i]
        fill[oa[i]] += 1
        other[fill[ob[i]]] = oa[i]
        cost[fill[ob[i]]] = tot[i]
        fill[ob[i]] += 1
    leg = np.full(count, np.inf)
    keep = np.ones(len(oa), dtype=np.bool_)
    for i in range(len(oa)):
        a, b = oa[i], ob[i]
        for e in range(ptr[a], ptr[a + 1]):
            leg[other[e]] = cost[e]
        for e in range(ptr[b], ptr[b + 1]):
            third = other[e]
            if third != a and max(leg[third], cost[e]) < detour * tot[i]:
                keep[i] = False
                break
        for e in range(ptr[a], ptr[a + 1]):
            leg[other[e]] = np.inf
    return keep


@njit(cache=True)
def _within(
    ptr: I64, nbr: I64, hours: F64, sources: I64, slot: I64, cutoff: float
) -> tuple[I64, I32, F32]:
    """For each source, every target (``slot`` >= 0) within ``cutoff`` hours, as CSR rows
    of target slots and hours."""
    n = len(ptr) - 1
    stamp = np.full(n, -1, dtype=np.int64)
    best = np.empty(n)
    rowptr = np.zeros(len(sources) + 1, dtype=np.int64)
    cap = max(16 * len(sources), 1024)
    col = np.empty(cap, dtype=np.int32)
    val = np.empty(cap, dtype=np.float32)
    size = 0
    for k in range(len(sources)):
        s = sources[k]
        heap = [(0.0, s)]
        stamp[s] = k
        best[s] = 0.0
        while len(heap) > 0:
            dd, u = heapq.heappop(heap)
            if dd > best[u]:
                continue
            if slot[u] >= 0:
                if size == cap:
                    cap *= 2
                    col2 = np.empty(cap, dtype=np.int32)
                    val2 = np.empty(cap, dtype=np.float32)
                    col2[:size] = col[:size]
                    val2[:size] = val[:size]
                    col, val = col2, val2
                col[size] = slot[u]
                val[size] = dd
                size += 1
            for e in range(ptr[u], ptr[u + 1]):
                v = nbr[e]
                nd = dd + hours[e]
                if nd > cutoff:
                    continue
                if stamp[v] != k or nd < best[v]:
                    stamp[v] = k
                    best[v] = nd
                    heapq.heappush(heap, (nd, v))
        rowptr[k + 1] = size
    return rowptr, col[:size], val[:size]


@njit(cache=True, parallel=True)
def _flows(rowptr: I64, col: I32, e: F64, demand: F64, wa: F64) -> F64:
    """The demand each centre receives when every origin shares its demand by weight."""
    n = len(demand)
    z = np.zeros(n)
    for i in prange(n):
        s = 0.0
        for t in range(rowptr[i], rowptr[i + 1]):
            s += wa[col[t]] * e[t]
        z[i] = s
    got = np.zeros(n)
    for j in prange(n):
        if wa[j] <= 0.0:
            continue
        s = 0.0
        for t in range(rowptr[j], rowptr[j + 1]):
            i = col[t]
            if z[i] > 0.0:
                s += demand[i] / z[i] * e[t]
        got[j] = wa[j] * s
    return got


@njit(cache=True)
def _lead(rowptr: I64, col: I32, e: F64, wa: F64) -> I64:
    n = len(rowptr) - 1
    lead = np.full(n, -1, dtype=np.int64)
    for i in range(n):
        top = 0.0
        for t in range(rowptr[i], rowptr[i + 1]):
            v = wa[col[t]] * e[t]
            if v > top:
                top = v
                lead[i] = col[t]
    return lead


def compete(
    rowptr: I64, col: I32, hours: F32, demand: F64, start: F64, range_h: float, floor: float,
    pull: F64,
) -> tuple[F64, int]:
    """Harris-Wilson competition: each origin's demand goes to centres by
    size ** ALPHA * pull * exp(-hours / range_h). Centres that hold less than ``floor``
    give up, the weakest half at a time, and the rest settle again. Returns the demand
    each centre ends with (0 for those that gave up) and the rounds used."""
    e = np.exp(-hours.astype(np.float64) / range_h)
    w = start.astype(np.float64).copy()
    used = 0
    while True:
        for _ in range(STEPS):
            wa = np.where(w > 0, w, 0.0) ** ALPHA
            wa = wa * pull
            got = _flows(rowptr, col, e, demand, wa)
            ratio = np.maximum(got, 1e-300) / np.maximum(w, 1e-300)
            new = np.where(w > 0, w * ratio**RELAX, 0.0)
            new[new < 1e-6 * floor] = 0.0
            change = float(np.abs(new - w).sum() / max(w.sum(), 1e-9))
            w = new
            used += 1
            if change < TOLERANCE:
                break
        small = (w > 0) & (w < floor)
        if not small.any():
            return w, used
        cut = np.median(w[small])
        w[small & (w <= cut)] = 0.0


def lead_of(rowptr: I64, col: I32, hours: F32, w: F64, range_h: float, pull: F64) -> I64:
    """The centre each origin sends most of its demand to (-1 none in range)."""
    e = np.exp(-hours.astype(np.float64) / range_h)
    wa = np.where(w > 0, w, 0.0) ** ALPHA
    return _lead(rowptr, col, e, wa * pull)


@dataclass(frozen=True, eq=False)
class TradeGround:
    """What markets read of the ground and of travel, per mesh node and directed link.

    ``walk_h`` and ``freight_h`` are hours per directed link of the mesh's CSR
    (``ptr``, ``nbr``); ``freight_h`` makes boats on rivers and ships at sea cheap.
    ``habitable`` is land people can live on, ``site_bonus`` a site's draw for a town,
    ``sailable`` the water ships cross, and ``lon`` and ``lat`` are in degrees.
    """

    ptr: I64
    nbr: I64
    walk_h: F64
    freight_h: F64
    habitable: B
    site_bonus: F64
    land: B
    sailable: B
    lon: F64
    lat: F64

    def __post_init__(self) -> None:
        nodes, links = len(self.ptr) - 1, len(self.nbr)
        for name, value, size in (
            ("walk_h", self.walk_h, links), ("freight_h", self.freight_h, links),
            ("habitable", self.habitable, nodes), ("site_bonus", self.site_bonus, nodes),
            ("land", self.land, nodes), ("sailable", self.sailable, nodes),
            ("lon", self.lon, nodes), ("lat", self.lat, nodes),
        ):
            if value.shape != (size,):
                raise ValueError(f"Trade ground {name} has shape {value.shape}, not ({size},).")

    @property
    def size(self) -> int:
        return len(self.ptr) - 1

    @property
    def src(self) -> I64:
        """The node each directed link starts at."""
        return np.repeat(np.arange(self.size, dtype=np.int64), np.diff(self.ptr))


def neighbour_sum(ptr: I64, nbr: I64, values: F64) -> F64:
    """The sum of ``values`` over each node's neighbours."""
    return np.add.reduceat(values[nbr], ptr[:-1])


def market_sites(ground: TradeGround, people: F64, old: I64) -> tuple[I64, I64]:
    """The sites of last century's towns and deserted sites (``old``, in that order) that
    still hold a market, and new sites, best first."""
    score = (people + neighbour_sum(ground.ptr, ground.nbr, people) / 6.0) * ground.site_bonus
    candidates = np.flatnonzero(ground.habitable & (people > 0))
    order = candidates[np.argsort(-score[candidates], kind="stable")]
    owner = np.full(ground.size, -1, dtype=np.int64)
    kept = np.zeros(0, dtype=np.int64)
    if len(old):
        kept = _markets(ground.ptr, ground.nbr, ground.walk_h, people, old, NEED, REACH_H, owner)
    new = _markets(ground.ptr, ground.nbr, ground.walk_h, people, order, NEED, REACH_H, owner)
    return kept, new


@dataclass(frozen=True, eq=False)
class Markets:
    """Each node's nearest town on foot (-1 none within ``AREA_H``), and the people of
    every town's market (within ``REACH_H``) and of its whole area."""

    owner: I32
    served: F64
    served_all: F64


def markets(ground: TradeGround, towns: I64, people: F64) -> Markets:
    dist, owner, _ = least_cost(
        ground.ptr, ground.nbr, ground.walk_h, towns, np.zeros(len(towns)), AREA_H
    )
    near = (owner >= 0) & (dist <= REACH_H)
    served = np.bincount(owner[near], weights=people[near], minlength=len(towns))
    reached = owner >= 0
    served_all = np.bincount(owner[reached], weights=people[reached], minlength=len(towns))
    return Markets(owner.astype(np.int32), served, served_all)


@dataclass(frozen=True, eq=False)
class Freight:
    """The freight graph: towns (0 to T-1) and then roadsteads, as CSR (``ptr``, ``nbr``,
    ``hours``), with every link once (``a``, ``b``, ``link_hours``, ``kind``) and the
    mesh link where its two areas meet (``u``, ``v``). ``entry_link`` is the link of
    each CSR entry; ``land_prev`` and ``sea_prev`` trace the ways over the mesh."""

    ptr: I64
    nbr: I64
    hours: F64
    a: I64
    b: I64
    u: I64
    v: I64
    link_hours: F64
    kind: I8
    roadsteads: I64
    size: int
    entry_link: I64
    land_prev: I32
    sea_prev: I32
    port: B  # per town: it has a landing


@dataclass(frozen=True)
class _Network:
    ptr: I64
    nbr: I64
    hours: F64
    a: I64
    b: I64
    u: I64
    v: I64
    link_hours: F64
    prev: I64


def _network(ground: TradeGround, cost: F64, sources: I64, limit: float) -> _Network:
    """Links between neighbouring sources over ``cost``: the cheapest way where their
    areas meet, without links a third source shortens."""
    dist, owner, prev = least_cost(
        ground.ptr, ground.nbr, cost, sources, np.zeros(len(sources)), limit
    )
    oa, ob, eu, ev, tot = _meeting_edges(ground.ptr, ground.nbr, cost, dist, owner, len(sources))
    keep = _prune(oa, ob, tot, len(sources), DETOUR)
    oa, ob, eu, ev, tot = oa[keep], ob[keep], eu[keep], ev[keep], tot[keep]
    a = np.concatenate((oa, ob))
    b = np.concatenate((ob, oa))
    t = np.concatenate((tot, tot))
    order = np.lexsort((b, a))
    ptr = np.zeros(len(sources) + 1, dtype=np.int64)
    np.add.at(ptr, a + 1, 1)
    return _Network(np.cumsum(ptr), b[order], t[order], oa, ob, eu, ev, tot, prev)


def freight(ground: TradeGround, towns: I64) -> Freight:
    """Towns linked by land and river, and roadsteads off the ports linked by sea.

    A voyage pays the port once at each end and sails past the roadsteads between, so a
    long haul by sea is not charged for every harbour on the way.
    """
    src, nbr = ground.src, ground.nbr
    water = ~ground.land
    land_cost = ground.freight_h.copy()
    land_cost[water[src] | water[nbr]] = np.inf
    land = _network(ground, land_cost, towns, LAND_LINK_H)
    count = len(towns)
    sail = ground.sailable
    town_of = np.full(ground.size, -1, dtype=np.int64)
    town_of[towns] = np.arange(count)
    e = np.flatnonzero((town_of[src] >= 0) & sail[nbr] & np.isfinite(ground.freight_h))
    e = e[np.lexsort((ground.freight_h[e], src[e]))]
    if len(e):  # each coastal town uses its cheapest landing
        e = e[np.concatenate(([True], src[e][1:] != src[e][:-1]))]
    roadsteads, slot = np.unique(nbr[e], return_inverse=True)
    sea_cost = ground.freight_h.copy()
    sea_cost[~(sail[src] & sail[nbr])] = np.inf
    lanes = _network(ground, sea_cost, roadsteads, np.inf)
    a = np.concatenate((land.a, count + lanes.a, town_of[src[e]]))
    b = np.concatenate((land.b, count + lanes.b, count + slot))
    hours = np.concatenate((land.link_hours, lanes.link_hours, ground.freight_h[e]))
    kind = np.concatenate((
        np.full(len(land.a), LAND, dtype=np.int8), np.full(len(lanes.a), SEA, dtype=np.int8),
        np.full(len(e), LANDING, dtype=np.int8),
    ))
    u = np.concatenate((land.u, lanes.u, src[e]))
    v = np.concatenate((land.v, lanes.v, nbr[e]))
    size = count + len(roadsteads)
    aa, bb, tt = np.concatenate((a, b)), np.concatenate((b, a)), np.concatenate((hours, hours))
    order = np.lexsort((bb, aa))
    ptr = np.zeros(size + 1, dtype=np.int64)
    np.add.at(ptr, aa + 1, 1)
    port = np.zeros(count, dtype=bool)
    port[a[kind == LANDING]] = True
    return Freight(
        np.cumsum(ptr), bb[order], tt[order], a, b, u, v, hours, kind, roadsteads, size,
        order % len(a) if len(a) else order, land.prev.astype(np.int32),
        lanes.prev.astype(np.int32), port,
    )


@dataclass(frozen=True, eq=False)
class Orders:
    """The trade held at each order, per town: ``got[0]`` its market, then orders 2 to 4
    (0 where it is no centre of that order); ``parent[i]`` the centre of order ``i + 2``
    each town mostly trades with (-1 none). Fewer orders where too few centres are left."""

    got: tuple[F64, ...]
    parent: tuple[I64, ...]
    steps: tuple[int, ...]

    @property
    def level(self) -> I64:
        """The highest order of each town, 1 for a market town."""
        level = np.ones(len(self.got[0]), dtype=np.int64)
        for order, held in enumerate(self.got[1:], start=2):
            level[held > 0] = order
        return level

    def size(self) -> F64:
        """Townspeople the trade calls for: ``SHARES`` of the trade of every order held."""
        size = np.zeros(len(self.got[0]))
        for share, held in zip(SHARES, self.got, strict=False):
            size += share * held
        return size


def orders(
    graph: Freight, served_all: F64, pull: F64, realm: I64, friction: F32,
    start: tuple[F64, ...] | None,
) -> Orders:
    """Centres of orders 2, 3 and 4, each order competing among the centres below it.

    ``pull`` is each town's draw (its site, raised by a court's standing); ``realm`` the
    row of ``friction`` for each town's kingdom (the last row for land nobody rules);
    trade between two kingdoms goes as if ``-range * log(friction)`` hours further.
    ``start`` is where each order's competition starts: what a town held before.
    """
    n = len(served_all)
    candidates = np.arange(n)
    demand = served_all.astype(np.float64)
    got: list[F64] = [demand]
    parent: list[I64] = []
    steps: list[int] = []
    for level, (range_h, floor) in enumerate(zip(RANGES_H, FLOORS, strict=True), start=2):
        slot = np.full(graph.size, -1, dtype=np.int64)
        slot[candidates] = np.arange(len(candidates))
        rowptr, col, hrs = _within(
            graph.ptr, graph.nbr, graph.hours, candidates, slot, REACH_RANGES * range_h
        )
        rows = np.repeat(np.arange(len(candidates)), np.diff(rowptr))
        f = friction[realm[candidates][rows], realm[candidates][col]]
        hrs = hrs - np.float32(range_h) * np.log(f)
        mine = pull[candidates]
        first = demand[candidates] if start is None else np.maximum(
            start[level - 2][candidates], demand[candidates]
        )
        w, used = compete(rowptr, col, hrs, demand[candidates], first, range_h, floor, mine)
        lead = lead_of(rowptr, col, hrs, w, range_h, mine)
        up = np.full(n, -1, dtype=np.int64)
        up[candidates] = np.where(lead >= 0, candidates[np.maximum(lead, 0)], -1)
        up[candidates[w > 0]] = candidates[w > 0]  # a centre answers to itself
        parent.append(up)
        held = np.zeros(n)
        held[candidates] = w
        got.append(held)
        steps.append(used)
        candidates = candidates[w > 0]
        demand = held
        if len(candidates) < 2:
            break
    return Orders(tuple(got), tuple(parent), tuple(steps))
