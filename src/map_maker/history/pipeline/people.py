# pyright: reportMissingTypeStubs=false, reportUnknownVariableType=false
# pyright: reportUnknownArgumentType=false
"""People of every place (LW-B1): spread from homelands, growth, die-back and recovery.

Ports ``settle.arrival`` and ``e5_growth.homelands`` (the settlement front) and
``troubles.people_series`` (people stepped by decades) of the research prototype
([rules](../../../../docs/strategy/living-world/rules.md),
[troubles and falls](../../../../docs/research/2026-11-11-troubles-and-falls.md),
[towns that recover](../../../../docs/research/2026-11-11-towns-that-recover.md)).

* **Front.** Settlers spread from the best place of each large landmass, and from the
  best places far from those, at a walking pace along the travel hours; land that
  feeds nobody is crossed slowly. Homelands are full to ``CORE_SHARE`` in the year 0.
* **Growth.** A place is settled with ``START_SHARE`` of what it carries when the front
  arrives and grows logistically. Without troubles the decade steps equal the closed
  form at every century.
* **Troubles.** A drought or cold spell lowers what the land carries; people above it
  die back or leave within ``DIE_BACK_YEARS``. A pestilence kills a share at once.
* **Recovery.** A place below the most people it has held, and below what it carries,
  regrows at ``RECOVERY`` a year: the fields are there.

The step of a century reads the people and peak of the snapshot before it and steps ten
decades; it draws no chance.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from map_maker.history.domain.ground import Ground
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.settings import People
from map_maker.history.domain.state import CENTURY_YEARS, PLACE, Column, Snapshot, check_century
from map_maker.history.pipeline.capacity import Capacity, Habitat, link_sources
from map_maker.history.pipeline.graphs import least_cost
from map_maker.history.pipeline.levers import PeopleLevers
from map_maker.history.pipeline.troubles import Trouble, lean_now

type B = NDArray[np.bool_]
type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]

STAGE = "history.people"
ALGORITHM = "history-people-v4"

STEP_YEARS = 10
HOMELANDS = 8  # homelands of a world
HOMELAND_LEAST_M2 = 2.0e12  # a landmass under 2 million km² has no homeland of its own
HOMELAND_APART = 0.5  # chord (in radii) between homelands chosen by quality: about 3,000 km
HOMELAND_QUANTILE = 0.9  # such homelands lie on the best tenth of habitable land
HOMELAND_RINGS = 3  # rings of neighbours around a homeland's node settled in the year 0
SPREAD_KM_YR = 1.0  # speed of the settlement front, quoted against walking pace
BARREN = 3.0  # land that feeds under one person a km² is crossed this many times slower
BARREN_K = 1.0
THIN = 0.05  # least share of what the land carries a trouble leaves

PEOPLE = Column(PLACE, "people", np.dtype("<f8"))
"""People of each place at the end of the century."""
PEAK = Column(PLACE, "people_peak", np.dtype("<f8"))
"""The most people each place has held; below it a place regrows at ``RECOVERY``."""
LOW = Column(PLACE, "people_low", np.dtype("<f8"))
"""The fewest people each place held in the century."""


@dataclass(frozen=True, eq=False)
class Settlement:
    """When the front reaches each place and what it carries, fixed for a history."""

    carries: F64  # persons each place supports
    arrived: F64  # year the front reaches each place; negative in the homelands, inf never
    rate: float  # natural increase a year far below capacity


@dataclass(frozen=True, eq=False)
class Century:
    """People of one century: at its end, the fewest it saw, the most ever held, and the
    people each pestilence of the century killed."""

    people: F64
    low: F64
    peak: F64
    killed: Mapping[Identity, float]

    def columns(self) -> dict[Column[np.float64], F64]:
        return {PEOPLE: self.people, LOW: self.low, PEAK: self.peak}


def _neighbour_max(ground: Ground, values: F64) -> F64:
    mesh = ground.mesh
    return np.maximum.reduceat(values[mesh.nbr], mesh.ptr[:-1])


def _land_components(ground: Ground, ok: B) -> I64:
    """The connected landmass of each habitable node; -1 elsewhere."""
    src, nbr = link_sources(ground), ground.mesh.nbr
    keep = ok[src] & ok[nbr]
    size = ground.size
    graph = coo_matrix(
        (np.ones(int(keep.sum()), dtype=np.int8), (src[keep], nbr[keep])), shape=(size, size)
    )
    _, label = connected_components(graph, directed=False)
    label = np.asarray(label, dtype=np.int64)
    label[~ok] = -1
    return label


def homelands(ground: Ground, carrying: Capacity, count: int = HOMELANDS) -> I64:
    """The best node of each large landmass, then the best nodes far from those chosen."""
    k, ok = carrying.k, carrying.habitable
    nodes = np.flatnonzero(ok)
    if not len(nodes):
        return np.zeros(0, dtype=np.int64)
    label = _land_components(ground, ok)
    ids, inverse = np.unique(label[ok], return_inverse=True)
    size = np.bincount(inverse, weights=ground.mesh.area_m2[ok])
    chosen: list[int] = []
    for component in ids[np.argsort(-size)][:count]:
        if size[ids == component][0] < HOMELAND_LEAST_M2:
            continue
        members = nodes[label[nodes] == component]
        chosen.append(int(members[np.argmax(k[members])]))
    good = nodes[k[nodes] > np.quantile(k[nodes], HOMELAND_QUANTILE)]
    xyz = ground.mesh.xyz
    if not chosen and len(good):
        chosen.append(int(good[np.argmax(k[good])]))
    while 0 < len(chosen) < count:
        apart = np.min(
            np.linalg.norm(xyz[good][:, None, :] - xyz[chosen][None, :, :], axis=2), axis=1
        )
        far = good[apart > HOMELAND_APART]
        if not len(far):
            break
        chosen.append(int(far[np.argmax(k[far])]))
    return np.array(chosen, dtype=np.int64)


def settle(
    ground: Ground,
    carrying: Capacity,
    travel: F64,
    seeds: I64,
    habitat: Habitat,
    people: People,
) -> Settlement:
    """The year the settlement front reaches each place, from the homelands ``seeds``."""
    k, ok = carrying.k, carrying.habitable
    core = np.zeros(ground.size, dtype=bool)
    core[seeds] = True
    for _ in range(HOMELAND_RINGS):
        core |= _neighbour_max(ground, core.astype(np.float64)) > 0
    core &= ok & (k > 0)
    cost = travel.copy()
    src, nbr = link_sources(ground), ground.mesh.nbr
    thin = ok & (k < BARREN_K)
    cost[thin[src] | thin[nbr]] *= BARREN
    start = np.flatnonzero(core)
    mesh = ground.mesh
    dist, _, _ = least_cost(mesh.ptr, mesh.nbr, cost, start, np.zeros(len(start)), np.inf)
    rate = habitat.rate
    lead = np.log((1 / people.start_share - 1) / (1 / people.core_share - 1)) / rate
    arrived = dist * people.walk_km_h / SPREAD_KM_YR - lead
    return Settlement(k * (mesh.area_m2 / 1e6), arrived, rate)


def closed_form(settlement: Settlement, people: People, year: float) -> F64:
    """People of every place in ``year`` without troubles."""
    age = year - settlement.arrived
    on = (age > 0) & (settlement.carries > 0) & np.isfinite(settlement.arrived)
    out = np.zeros(len(age))
    k = settlement.carries[on]
    out[on] = k / (1 + (1 / people.start_share - 1) * np.exp(-settlement.rate * age[on]))
    return out


def _start(settlement: Settlement, on: I64, people: People) -> F64:
    """People of the settled places in the year 0: the homelands, part full."""
    k, arrived = settlement.carries[on], settlement.arrived[on]
    n = np.zeros(len(on))
    core = arrived <= 0
    n[core] = k[core] / (1 + (1 / people.start_share - 1) * np.exp(settlement.rate * arrived[core]))
    return n


def step(
    previous: Snapshot,
    settlement: Settlement,
    troubles: Sequence[Trouble],
    year: int,
    people: People,
    levers: PeopleLevers | None = None,
    days_per_year: int = 360,
) -> Century:
    """People at the end of the century ``year``, stepped by decades from ``previous``.

    ``troubles`` may hold any troubles; those that act in the century are applied, lean
    spells in the order they begin, each by the share of its days in a decade that no ward
    turns away. ``levers`` are the ``people`` and ``harvest`` effects
    of authored events (LW-E1): a harvest lowers what the land carries for the share of a
    decade it lasts, after the lean spells; a cut kills its share in the decade that holds
    its day, after the pestilences. A snapshot without people is the year 0.

    The decade from ``first`` to ``end`` is the calendar's years ``first + 1`` to ``end``:
    levers and wards are asked for it by the days of those years.
    """
    check_century(year)
    carries, arrived, rate = settlement.carries, settlement.arrived, settlement.rate
    on = np.flatnonzero((carries > 0) & np.isfinite(arrived))
    k_on, arr = carries[on], arrived[on]
    if previous.has(PEOPLE):
        begin = previous.year
        n = previous[PEOPLE][on].astype(np.float64)
        high = previous[PEAK][on].astype(np.float64)
    else:
        begin = 0
        n = _start(settlement, on, people)
        high = n.copy()
    if begin >= year or (year - begin) % STEP_YEARS:
        raise ValueError(f"People step from {previous.year} to {year}.")
    slot = np.full(len(carries), -1, dtype=np.int64)
    slot[on] = np.arange(len(on))
    acting = [
        _on(trouble, slot)
        for trouble in sorted(troubles, key=lambda trouble: trouble.start)
        if trouble.acts(begin, year)
    ]
    lean = [item for item in acting if item[0].lean]
    pest = [item for item in acting if not item[0].lean]
    killed: dict[Identity, float] = {}
    low = n.copy()
    for first in range(begin, year, STEP_YEARS):
        end = first + STEP_YEARS
        days = (first + 1) * days_per_year, (end + 1) * days_per_year
        k = k_on.copy()
        for trouble, slots, cut in lean:
            g = lean_now(trouble, first + STEP_YEARS / 2) * trouble.left(*days, days_per_year)
            if g > 0:
                k[slots] *= np.clip(1 - g * cut, THIN, 1.0)
        if levers:
            levers.lower(k, slot, *days)
        start = (arr > first) & (arr <= end)
        n[start] = people.start_share * k_on[start]
        dt = np.where(start, end - arr, float(STEP_YEARS))
        live = n > 0
        under = live & (n < k)
        over = live & (n >= k)
        ku, nu, du = k[under], n[under], dt[under]
        grown = ku / (1 + (ku / nu - 1) * np.exp(-rate * du))
        if people.recovery > 0:
            fast = ku / (1 + (ku / nu - 1) * np.exp(-people.recovery * du))
            top = np.minimum(high[under], ku)
            grown = np.where(nu < top, np.minimum(fast, np.maximum(top, grown)), grown)
        n[under] = grown
        fall = (n[over] - k[over]) * (1 - np.exp(-dt[over] / people.die_back_years))
        n[over] -= fall
        high = np.maximum(high, n)
        for trouble, slots, cut in pest:
            if first < trouble.start <= end or (first == 0 and trouble.start <= 0):
                dead = n[slots] * cut
                n[slots] -= dead
                killed[trouble.id] = float(dead.sum())
        if levers:
            levers.kill(n, slot, *days, killed)
        # The fewest people of the century, from its first year on.
        low = n.copy() if end <= year - CENTURY_YEARS else np.minimum(low, n)

    def whole(values: F64) -> F64:
        out = np.zeros(len(carries))
        out[on] = values
        return out

    return Century(whole(n), whole(low), whole(high), killed)


def _on(trouble: Trouble, slot: I64) -> tuple[Trouble, I64, F64]:
    """A trouble's places among the settled ones, with its cut as the step reads it."""
    slots = slot[trouble.nodes]
    keep = slots >= 0
    return trouble, slots[keep], trouble.cut[keep].astype(np.float64)
