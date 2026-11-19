# pyright: reportArgumentType=false, reportUnknownVariableType=false
# pyright: reportUnknownMemberType=false, reportUnknownArgumentType=false
"""Kingdoms settled anew each century from that century's people (LW-B2).

Seats are taken best site first: a site ranks by the wide potential times its site
bonus squared, and it becomes a seat when it stands a reach of rule from every elder
seat and ``NEED_K`` people within that reach live nearer to it than to any elder seat.
In land disposed to division the spacing shrinks where the land is full. Every place
then follows the seat whose rule reaches it first; rule is slow through thin land, and
nobody rules where the near potential is under ``LEAST``. A seat moves to its realm's
best site well inside the borders, and the land is flooded once more.

Nothing is remembered from the century before: kingdoms settled from each century's
people alone hold under small changes of the people (realms-first report).
"""

import heapq
from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain.settings import Kingdoms
from map_maker.history.domain.state import KINGDOM, PLACE, Column
from map_maker.history.pipeline.potential import Potentials, RuleGraph

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]
type B = NDArray[np.bool_]

if TYPE_CHECKING:

    def njit[T: Callable[..., Any]](*_args: object, **_kwargs: object) -> Callable[[T], T]:
        return lambda function: function
else:
    from numba import njit

STAGE = "history.kingdoms"
ALGORITHM = "kingdoms@1"

SLOWEST = 30.0  # thin land slows rule at most this many times
LEAST_POTENTIAL = 1e-9  # a potential is never taken below this in a ratio

# The kingdom each place belongs to this century (-1: nobody's) and each kingdom's heart.
KINGDOM_OF = Column(PLACE, "kingdom", np.dtype(np.int32))
HEART = Column(KINGDOM, "heart", np.dtype(np.int64))


@njit(cache=True)
def least_cost(
    ptr: I64, nbr: I64, cost: F64, sources: I64, start: F64, limit: float
) -> tuple[F64, I64, I64]:
    """Dijkstra from ``sources`` with ``start`` costs: cost, index of the source that
    reaches each place first (-1 none) and the place before it on the way.

    ``cost`` is per directed link; the search stops beyond ``limit``.
    """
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
def _spaced(
    ptr: I64, nbr: I64, cost: F64, people: F64, order: I64, need: float, reach: float,
    gap: F64,
) -> I64:
    """Seats best first: at least ``gap`` hours (of each candidate) from an elder seat,
    with ``need`` people within ``reach`` hours who live nearer to it than to any elder."""
    n = len(ptr) - 1
    near = np.full(n, np.inf)
    stamp = np.full(n, -1, dtype=np.int64)
    best = np.empty(n)
    got = np.empty(n, dtype=np.int64)
    seats = np.empty(len(order), dtype=np.int64)
    count = 0
    for s in order:
        if near[s] < gap[s]:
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
            if dd <= reach and dd < near[u]:
                total += people[u]
            for e in range(ptr[u], ptr[u + 1]):
                v = nbr[e]
                nd = dd + cost[e]
                if nd > reach:
                    continue
                if stamp[v] != s or nd < best[v]:
                    stamp[v] = s
                    best[v] = nd
                    heapq.heappush(heap, (nd, v))
        if total >= need:
            for i in range(taken):
                u = got[i]
                if best[u] < near[u]:
                    near[u] = best[u]
            seats[count] = s
            count += 1
    return seats[:count]


def spacing(potentials: Potentials, divided: B, settings: Kingdoms) -> F64:
    """Hours a seat must stand from an elder seat: a reach, shrinking with
    (SEAT_U0 / wide potential) ** SEAT_DENSE down to SEAT_MIN of it in land disposed
    to division."""
    reach = settings.reach_k
    if settings.seat_dense <= 0:
        return np.full(len(divided), reach)
    ratio = settings.seat_u0 / np.maximum(potentials.wide, LEAST_POTENTIAL)
    factor = np.clip(ratio**settings.seat_dense, settings.seat_min, 1.0)
    return reach * np.where(divided, factor, 1.0)


def seats(
    graph: RuleGraph, people: F64, candidates: I64, score: F64, gap: F64, settings: Kingdoms
) -> I64:
    """Seats among ``candidates``, by falling ``score`` (ties in the candidates' order)."""
    order = candidates[np.argsort(-score[candidates], kind="stable")].astype(np.int64)
    need = settings.seat_need if settings.seat_need > 0 else settings.need_k
    return _spaced(
        graph.ptr, graph.nbr, graph.hours, people, order, need, settings.reach_k,
        np.asarray(gap, dtype=np.float64),
    )


def flood(
    graph: RuleGraph, near: F64, hearts: I64, settings: Kingdoms
) -> tuple[I64, F64]:
    """The seat whose rule reaches each place first (-1 nobody's) and the weighted hours
    from it. Rule through land whose near potential is under ``THIN`` is slowed by
    (THIN / potential) ** POWER, at most ``SLOWEST`` times; it ends ``FAR`` reaches out,
    and nobody rules where the near potential is under ``LEAST``."""
    cost = graph.hours.copy()
    if settings.power > 0:
        low = np.minimum(near[graph.sources()], near[graph.nbr])
        slow = (settings.thin / np.maximum(low, LEAST_POTENTIAL)) ** settings.power
        cost *= np.clip(slow, 1.0, SLOWEST)
    dist, owner, _ = least_cost(
        graph.ptr, graph.nbr, cost, hearts.astype(np.int64), np.zeros(len(hearts)),
        settings.far * settings.reach_k,
    )
    return np.where(near > settings.least, owner, -1), dist


def centred(
    graph: RuleGraph, own: I64, hearts: I64, score: F64, candidates: I64, settings: Kingdoms
) -> I64:
    """Each seat moved to its realm's best candidate well inside the borders: the score
    counts in full from ``DEPTH`` of a reach inside and falls towards the border."""
    reach = settings.reach_k
    src = graph.sources()
    edge = (own[src] >= 0) & (own[graph.nbr] >= 0) & (own[src] != own[graph.nbr])
    rim = np.unique(src[edge])
    depth, _, _ = least_cost(graph.ptr, graph.nbr, graph.hours, rim, np.zeros(len(rim)), reach)
    depth = np.where(np.isfinite(depth), depth, reach)
    inside = candidates[own[candidates] >= 0]
    if len(inside) == 0:
        return hearts.copy()
    rank =score[inside] * np.minimum(1.0, depth[inside] / (settings.depth * reach))
    order = np.lexsort((-rank, own[inside]))
    realm = own[inside][order]
    first = np.concatenate(([True], realm[1:] != realm[:-1]))
    moved = hearts.copy()
    moved[realm[first]] = inside[order][first]
    return moved


@dataclass(frozen=True, eq=False)
class Settled:
    """The kingdoms of a century: the kingdom of each place (-1 nobody's), each
    kingdom's heart, and the weighted hours of rule from its heart to each place."""

    own: I64
    hearts: I64
    dist: F64


def settle(
    graph: RuleGraph,
    people: F64,
    candidates: I64,
    bonus: F64,
    potentials: Potentials,
    divided: B,
    settings: Kingdoms,
) -> Settled:
    """Seats, land and hearts of a century's kingdoms.

    ``graph`` holds the hours of rule kingdoms reach over (frontiers of faith counted
    in); ``candidates`` the century's market sites placed from its people alone, in
    the order they were placed; ``bonus`` the site bonus of each place; ``divided``
    the land disposed to division.
    """
    score = potentials.wide * bonus**settings.site
    gap = spacing(potentials, divided, settings)
    hearts = seats(graph, people, candidates, score, gap, settings)
    own, dist = flood(graph, potentials.near, hearts, settings)
    hearts = centred(graph, own, hearts, score, candidates, settings)
    own, dist = flood(graph, potentials.near, hearts, settings)
    return Settled(own=own, hearts=hearts, dist=dist)
