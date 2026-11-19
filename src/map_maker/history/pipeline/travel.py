"""Travel on the planet mesh (LW-B1): hours on foot, by sea and of freight, and least-cost search.

Ports ``civ.travel_hours``, ``d3_seafaring.with_sea`` and ``settle.freight_hours`` of the
research prototype ([rules](../../../../docs/strategy/living-world/rules.md)). Hours are
per directed mesh link, in the order of the mesh's neighbour lists.

* **Walking.** Tobler's hiking speed on level-1 slopes, slowed by forest, marsh, desert
  and steep ground; crossing a stream costs hours that grow with its discharge. Water
  and ice cannot be walked.
* **Travel.** A seafaring people also sails waters within half its crossing range of a
  coast, and pays an hour charge to land or embark.
* **Freight.** Carts on land, boats on large rivers and ships at sea, as cart-hour
  equivalents: water is cheap.
"""

from collections.abc import Callable
from dataclasses import replace
from typing import TYPE_CHECKING, Any

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain.ground import Ground
from map_maker.history.domain.settings import People
from map_maker.history.pipeline.capacity import Habitat, LandFields, link_sources
from map_maker.terrain.pipeline.planet_cover import smoothstep

if TYPE_CHECKING:

    def njit[T: Callable[..., Any]](*_args: object, **_kwargs: object) -> Callable[[T], T]:
        return lambda function: function
else:
    from numba import njit

type B = NDArray[np.bool_]
type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]

STAGE = "history.travel"
ALGORITHM = "history-travel-v1"

WALK_KM_H = 6.0  # Tobler's speed on the flat, before the small downhill offset
TOBLER_DECAY = 3.5
TOBLER_OFFSET = 0.05
# Mesh grades are far gentler than the ground walked; level-1 slopes set the effort
# (ADR-0105), times this.
GRADE_SCALE = 3.0
STEEP_COST = 2.0  # extra friction of ground steeper than the second band below
STEEP_SLOPE = (0.15, 0.6)
SAIL_KM_H = 10.0  # km per travel hour at sea: about 80 km a day against 40 on foot
PORT_H = 4.0  # hours to land or embark


def level1_scale(fields: LandFields) -> float:
    """How much steeper level-1 slopes are than the mesh's (ADR-0105)."""
    return float(((fields.spacing_m + 300.0) / 5300.0) ** 0.5)


def walk_hours(ground: Ground, fields: LandFields, habitat: Habitat, people: People) -> F64:
    """Hours to walk each directed link; infinite across water, lakes and ice."""
    mesh = ground.mesh
    src, nbr = link_sources(ground), mesh.nbr
    z = fields.height_m
    grade = (z[nbr] - z[src]) / mesh.length_m
    scale = level1_scale(fields) * GRADE_SCALE
    speed = WALK_KM_H * np.exp(-TOBLER_DECAY * np.abs(scale * grade + TOBLER_OFFSET))
    wet = np.clip(fields.peat + fields.flood, 0, 1)
    steep = smoothstep(fields.slope, *STEEP_SLOPE)
    friction = (
        1.0
        + (habitat.forest_cost - 1) * 0.5 * (fields.tree[src] + fields.tree[nbr])
        + (habitat.marsh_cost - 1) * 0.5 * wet[src]
        + (habitat.marsh_cost - 1) * 0.5 * wet[nbr]
        + (habitat.desert_cost - 1) * (1 - 0.5 * (fields.vegetated[src] + fields.vegetated[nbr]))
        + STEEP_COST * 0.5 * (steep[src] + steep[nbr])
    )
    hours = habitat.pace * mesh.length_m / 1000 / speed * friction
    q = fields.discharge_m3_s
    cross = ~along_rivers(ground) & (q[nbr] > people.stream_m3_s)
    hours = hours + cross * habitat.river_cost_h * np.sqrt(np.maximum(q[nbr], 0) / 1000.0)
    ok = fields.land & (ground.climate.ice_m <= 1.0)
    hours[~(ok[src] & ok[nbr])] = np.inf
    hours[fields.lake[src] | fields.lake[nbr]] = np.inf
    return hours


def along_rivers(ground: Ground) -> B:
    """Links that follow the flow: from a node to its receiver or back."""
    src, nbr = link_sources(ground), ground.mesh.nbr
    receiver = ground.water.receiver.astype(np.int64)
    return (receiver[src] == nbr) | (receiver[nbr] == src)


def sailable(ground: Ground, fields: LandFields, range_km: float) -> B:
    """Open water a people crossing ``range_km`` sails: within half of it from a coast,
    and not frozen in the warm season."""
    return (
        ~fields.land
        & (ground.climate.warm_season_c > 0)
        & (ground.coast_distance_m <= range_km * 500.0)
    )


def _sea_links(ground: Ground, fields: LandFields, range_km: float) -> tuple[B, B]:
    """Links between two sailable nodes, and links between sailable water and dry land."""
    src, nbr = link_sources(ground), ground.mesh.nbr
    sea = sailable(ground, fields, range_km)
    shore_land = fields.land & (ground.climate.ice_m <= 1.0) & ~fields.lake
    both = sea[src] & sea[nbr]
    shore = (sea[src] & shore_land[nbr]) | (shore_land[src] & sea[nbr])
    return both, shore


def travel_hours(ground: Ground, fields: LandFields, habitat: Habitat, people: People) -> F64:
    """Hours to travel each directed link: walking, and sailing for a seafaring people."""
    hours = walk_hours(ground, fields, habitat, people)
    if habitat.seafaring_km <= 0:
        return hours
    length = ground.mesh.length_m
    both, shore = _sea_links(ground, fields, habitat.seafaring_km)
    hours[both] = habitat.pace * length[both] / 1000 / SAIL_KM_H
    hours[shore] = PORT_H + habitat.pace * length[shore] / 1000 / SAIL_KM_H
    return hours


def freight_hours(
    ground: Ground, fields: LandFields, walk: F64, habitat: Habitat, people: People
) -> F64:
    """Cart-hour equivalents per directed link: boats on large rivers and ships at sea
    carry for a share of the cart's hours (``walk``)."""
    cost = walk.copy()
    q = fields.discharge_m3_s
    src, nbr = link_sources(ground), ground.mesh.nbr
    boat = (
        along_rivers(ground)
        & (np.minimum(q[src], q[nbr]) >= people.river_boat_m3_s)
        & np.isfinite(cost)
    )
    cost[boat] *= people.freight_river
    if habitat.seafaring_km > 0:
        length = ground.mesh.length_m
        both, shore = _sea_links(ground, fields, habitat.seafaring_km)
        cost[both] = length[both] / 1000 * people.freight_sea_h_per_km
        cost[shore] = people.freight_port_h + length[shore] / 1000 * people.freight_sea_h_per_km
    return cost


def contagion_hours(
    ground: Ground, fields: LandFields, walk: F64, habitat: Habitat, people: People,
    sea_h_per_km: float,
) -> F64:
    """Freight hours with ships slower, ``sea_h_per_km``: the ways a pestilence travels."""
    slow = replace(people, freight_sea_h_per_km=sea_h_per_km)
    return freight_hours(ground, fields, walk, habitat, slow)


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
