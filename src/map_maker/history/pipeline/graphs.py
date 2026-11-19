"""Graphs of the mesh shared by the rules of history: least-cost search and drainage.

``least_cost`` is a Dijkstra search over directed link costs in CSR (``ptr``, ``nbr``)
from several sources; ``drain_target`` follows the receivers of rivers down to the
first node of a set.
"""

from collections.abc import Callable
from typing import TYPE_CHECKING, Any

import numpy as np
from numpy.typing import NDArray

if TYPE_CHECKING:

    def njit[T: Callable[..., Any]](*_args: object, **_kwargs: object) -> Callable[[T], T]:
        return lambda function: function
else:
    from numba import njit

type B = NDArray[np.bool_]
type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]

_CYCLE_ROUNDS = 64  # rounds of pointer doubling that follow any chain of receivers


@njit(cache=True)
def least_cost(
    ptr: I64, nbr: I64, cost: F64, sources: I64, start: F64, limit: float
) -> tuple[F64, I64, I64]:
    """Dijkstra from ``sources`` (with ``start`` costs) over directed link costs: the cost
    of each node, the index of its source and the node before it on the way.

    The search stops beyond ``limit``; nodes reached from inside it may hold a cost above
    it. Ties go to the first source and the first link, so a search repeats exactly.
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


def drain_target(receiver: I64, stop: B) -> I64:
    """The first ``stop`` node downstream of each node (itself if it is one)."""
    here = np.arange(len(receiver), dtype=np.int64)
    downstream = np.where(receiver < 0, here, receiver)
    target = np.where(stop | (downstream == here), here, downstream)
    for _ in range(_CYCLE_ROUNDS):
        following = target[target]
        if np.array_equal(following, target):
            return target
        target = following
    raise ValueError("The receivers of the ground form a cycle.")
