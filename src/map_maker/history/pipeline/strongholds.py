# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false
# pyright: reportUnknownArgumentType=false, reportMissingTypeStubs=false
"""Strongholds: the barriers on the ways into a kingdom and where it stands (LW-B5).

Ported from the research prototype (``defence.barriers``, ``site_at``, ``run_of`` and the
strongholds of ``march_raids`` in ``t2_towns.py``), after the reports on
[sited strongholds](../../../../docs/research/2026-11-12-sited-strongholds.md) and
[divides that are passes](../../../../docs/research/2026-11-12-divides-that-are-passes.md):

- **Barriers.** A link of the graph of rule adds hours to plain marching where it
  crosses a river, a divide or a landing. A link that adds ``PART_H`` or more is part of
  a barrier; a divide is part of one only where it is a pass, a link that adds
  ``PASS_H`` or more.
- **Siting.** On a way of march into its land a kingdom stands behind the strongest
  barrier (``BARRIER_H`` or more) within ``DEPTH_H`` hours of march of its border, or
  behind the first with ``SITE_FIRST``. Where there is none it stands in its first town
  on the way (``raids.py``).
- **Kept and abandoned.** A stronghold that stands within ``FORT_WAY_KM`` of a way,
  within reach of the border, defends it and nothing new is built. One that has stood
  on no such way for ``FORT_ABANDON`` centuries is a ruin.

The strongholds that stand are kept in the order they were built; the first one a way
meets breaks ties in that order.
"""

from collections.abc import Iterator
from dataclasses import dataclass
from typing import Any

import numpy as np
from numpy.typing import NDArray
from scipy.sparse import coo_matrix

from map_maker.history.domain.ids import Identity, cell_of, generated
from map_maker.history.domain.record import (
    Effect,
    Entity,
    EntityKind,
    Event,
    EventKind,
    Lever,
)
from map_maker.history.domain.settings import Settings
from map_maker.history.domain.state import CENTURY_YEARS, STRONGHOLD, Column, Snapshot
from map_maker.history.pipeline import town_records as rows
from map_maker.history.pipeline.capacity import drain_target
from map_maker.history.pipeline.potential import SHORE_STEP_H, RuleGraph
from map_maker.history.pipeline.spans import Barrier

type B = NDArray[np.bool_]
type I8 = NDArray[np.int8]
type I32 = NDArray[np.int32]
type I64 = NDArray[np.int64]
type F32 = NDArray[np.float32]
type F64 = NDArray[np.float64]

STAGE = "history.strongholds"
ALGORITHM = "strongholds@1"

RIVER_M3_S = 50.0  # discharge from which a stream crossed off its own course is a river
STRONGHOLD_IMPORTANCE = 0.3
SUB_KINDS = {
    Barrier.OPEN: "open town", Barrier.RIVER: "river", Barrier.DIVIDE: "divide",
    Barrier.LANDING: "landing",
}

NODE = Column(STRONGHOLD, "node", np.dtype(np.int64))  # the mesh node it stands at
KIND = Column(STRONGHOLD, "kind", np.dtype(np.int8))  # the barrier it stands behind: ``Barrier``
HOURS = Column(STRONGHOLD, "hours", np.dtype(np.float64))  # hours that barrier adds
BUILT = Column(STRONGHOLD, "built", np.dtype(np.int32))  # the century it was built in
USED = Column(STRONGHOLD, "used", np.dtype(np.int32))  # the last century a way it defends led


@dataclass(frozen=True, eq=False)
class Barriers:
    """Per link of the graph of rule: the hours it adds to plain marching, its kind
    (``Barrier``) and its hours of march, which keep what a divide that is no pass adds."""

    extra: F64
    kind: I8
    march_h: F64


def barriers(
    mesh_ptr: I64, mesh_nbr: I64, walk_h: F64, rule_h: F64, travel_h: F64, graph: RuleGraph,
    land: B, receiver: I64, discharge_m3_s: F64, settings: Settings,
) -> Barriers:
    """What every link of ``graph`` (the plain graph of rule built from the mesh's
    directed links ``mesh_ptr``, ``mesh_nbr`` and their walking, rule and travel hours)
    adds to plain marching, and of which kind.

    Plain marching is walking over land and sailing over water less a landing's hours,
    the mean of both ways. A link between land and water is a landing; one between two
    land nodes that drain to different outlets a divide; one that crosses a stream of
    ``RIVER_M3_S`` off its course a river. A link adding less than ``PART_H`` is open,
    and a divide adding less than ``PASS_H`` is no pass and open too.
    """
    raids = settings.raids
    size = len(mesh_ptr) - 1
    src = np.repeat(np.arange(size, dtype=np.int64), np.diff(mesh_ptr))
    wet = ~np.isfinite(rule_h) & np.isfinite(travel_h)
    port = travel_h >= SHORE_STEP_H
    base = np.array(walk_h, dtype=np.float64, copy=True)
    base[wet] = travel_h[wet] - np.where(port[wet], SHORE_STEP_H, 0.0)
    rule = np.array(rule_h, dtype=np.float64, copy=True)
    rule[wet] = travel_h[wet]
    ok = np.isfinite(rule)
    there = coo_matrix((base[ok], (src[ok], mesh_nbr[ok])), shape=(size, size)).tocsr()
    back = there.T.tocsr()
    both = there.multiply(back > 0) + back.multiply(there > 0)
    both.data *= 0.5
    both.sort_indices()
    if not (np.array_equal(both.indptr, graph.ptr) and np.array_equal(both.indices, graph.nbr)):
        raise ValueError("The graph of rule must have the links of the hours it was built from.")
    extra = np.maximum(graph.hours - both.data, 0.0)
    gsrc, gnbr = graph.sources(), graph.nbr
    water = ~land
    basin = drain_target(receiver, water)
    dry = ~water[gsrc] & ~water[gnbr]
    along = (receiver[gsrc] == gnbr) | (receiver[gnbr] == gsrc)
    river = dry & ~along & (np.maximum(discharge_m3_s[gsrc], discharge_m3_s[gnbr]) >= RIVER_M3_S)
    divide = dry & (basin[gsrc] != basin[gnbr])
    kind = np.zeros(len(extra), dtype=np.int8)
    kind[divide] = Barrier.DIVIDE
    kind[river] = Barrier.RIVER
    kind[water[gsrc] != water[gnbr]] = Barrier.LANDING
    kind[extra < raids.part_h] = Barrier.OPEN
    march_h = np.array(graph.hours, dtype=np.float64, copy=True)
    if raids.pass_h > 0:
        weak = (kind == Barrier.DIVIDE) & (extra < raids.pass_h)
        kept = np.where(weak, 0.0, extra)
        march_h = graph.hours - (extra - kept)
        extra = kept
        kind = np.where(weak, Barrier.OPEN, kind).astype(np.int8)
    return Barriers(extra, kind, march_h)


def _link(ptr: I64, nbr: I64, x: int, y: int) -> int:
    for q in range(int(ptr[x]), int(ptr[x + 1])):
        if nbr[q] == y:
            return q
    return -1


@dataclass(frozen=True)
class Site:
    """Where a kingdom stands on a way: the index in the way of the node behind the
    barrier (-1 if none is strong enough), the hours the barrier adds, its kind and the
    kinds of every barrier strong enough the way crosses (one bit each)."""

    at: int
    hours: float
    kind: int
    seen: int


def site_at(
    path: I64, mine: B, ptr: I64, nbr: I64, barriers: Barriers, settings: Settings,
) -> Site:
    """Where a kingdom stands on a way of march into its land (``path``, mesh nodes;
    ``mine`` marks the nodes of the way on the kingdom's dry land): behind the strongest
    barrier within ``DEPTH_H`` hours of march from its border, or with ``SITE_FIRST`` the
    first one strong enough."""
    raids = settings.raids
    least, depth, part = raids.site_barrier, raids.depth_h, raids.part_h
    first = raids.site_first
    best, at, at_kind = least, -1, 0
    seen = 0
    gone, inside = 0.0, False
    run, top, top_kind = 0.0, 0.0, 0
    last = len(path) - 1
    for i in range(last):
        x, y = int(path[i]), int(path[i + 1])
        add, kd, step = 0.0, 0, 0.0
        q = _link(ptr, nbr, x, y)
        if q >= 0:
            add, kd = float(barriers.extra[q]), int(barriers.kind[q])
            step = float(barriers.march_h[q])
        if add >= part:
            run += add
            if add > top:
                top, top_kind = add, kd
        else:
            if run >= least and mine[i]:
                seen |= 1 << top_kind
                if run >= best and not (first and at >= 0):
                    best, at, at_kind = run, i, top_kind
            run, top, top_kind = 0.0, 0.0, 0
        if mine[i + 1]:
            if inside:
                gone += step - add
            inside = True
        if gone > depth:
            last = i + 1
            break
    if run >= least and mine[last]:
        seen |= 1 << top_kind
        if run >= best and not (first and at >= 0):
            best, at, at_kind = run, last, top_kind
    return Site(at, best, at_kind, seen)


def run_of(path: I64, at: int, ptr: I64, nbr: I64, extra: F64, part_h: float) -> tuple[int, int]:
    """The barrier that ends at index ``at`` of the way: the index where it begins and
    that of its strongest link."""
    i, top, top_i = at, 0.0, at - 1
    while i > 0:
        q = _link(ptr, nbr, int(path[i - 1]), int(path[i]))
        add = float(extra[q]) if q >= 0 else 0.0
        if add < part_h:
            break
        if add > top:
            top, top_i = add, i - 1
        i -= 1
    return i, top_i


@dataclass(frozen=True)
class Standing:
    """A stronghold that stands: the barrier it stands behind and its hours, the century
    it was built and the last century a way it defends led."""

    kind: int
    hours: float
    built: int
    used: int


@dataclass(frozen=True, eq=False)
class Strongholds:
    """The strongholds that stand, in the order they were built."""

    node: I64
    kind: I8
    hours: F64
    built: I32
    used: I32

    def __post_init__(self) -> None:
        count = len(self.node)
        if any(len(v) != count for v in (self.kind, self.hours, self.built, self.used)):
            raise ValueError("A stronghold has a node, a kind, hours and two years.")
        if len(np.unique(self.node)) != count:
            raise ValueError("Two strongholds stand at one node.")

    @classmethod
    def none(cls) -> Strongholds:
        return cls(np.zeros(0, np.int64), np.zeros(0, np.int8), np.zeros(0),
                   np.zeros(0, np.int32), np.zeros(0, np.int32))

    @classmethod
    def of(cls, snapshot: Snapshot) -> Strongholds:
        if not snapshot.has(NODE):
            return cls.none()
        return cls(snapshot[NODE], snapshot[KIND], snapshot[HOURS], snapshot[BUILT],
                   snapshot[USED])

    @classmethod
    def from_items(cls, items: dict[int, Standing]) -> Strongholds:
        return cls(
            np.fromiter(items, dtype=np.int64, count=len(items)),
            np.array([s.kind for s in items.values()], dtype=np.int8),
            np.array([s.hours for s in items.values()], dtype=np.float64),
            np.array([s.built for s in items.values()], dtype=np.int32),
            np.array([s.used for s in items.values()], dtype=np.int32),
        )

    def items(self) -> dict[int, Standing]:
        """The strongholds by node, in their order."""
        return {
            int(n): Standing(int(k), float(h), int(b), int(u))
            for n, k, h, b, u in zip(self.node.tolist(), self.kind.tolist(), self.hours.tolist(),
                                     self.built.tolist(), self.used.tolist(), strict=True)
        }

    def __iter__(self) -> Iterator[int]:
        return iter(self.node.tolist())

    def __len__(self) -> int:
        return len(self.node)

    def columns(self) -> dict[Column[Any], NDArray[Any]]:
        return {NODE: self.node, KIND: self.kind, HOURS: self.hours, BUILT: self.built,
                USED: self.used}


def stronghold_identity(lon: float, lat: float, built: int) -> Identity:
    """The identity of the stronghold built in the century ``built`` at ``lon``, ``lat``."""
    return generated(EntityKind.STRONGHOLD, built, cell_of(lon, lat))


def abandoned(year: int, settings: Settings, standing: dict[int, Standing]) -> list[int]:
    """The strongholds that stood on no way for ``FORT_ABANDON`` centuries (at least
    one): they are ruins."""
    after = CENTURY_YEARS * max(settings.raids.fort_abandon, 1)
    return [node for node, s in standing.items() if year - s.used >= after]


@dataclass(frozen=True)
class Kept:
    """The strongholds after a century and the rows of those built and left."""

    strongholds: Strongholds
    entities: tuple[Entity, ...]
    events: tuple[Event, ...]


def keep(
    year: int, settings: Settings, before: Strongholds, standing: dict[int, Standing],
    lon: F64, lat: F64, builder: dict[int, Identity],
) -> Kept:
    """The strongholds that stand after the century: ``standing`` as the raids left it,
    less those abandoned. A ``founded`` event and an entity for every stronghold built
    in the century (by the kingdom ``builder`` names); an ``abandoned`` event for every
    one that is left."""
    left = abandoned(year, settings, standing)
    old = set(before)
    events: list[Event] = []
    entities: list[Entity] = []
    for node, s in standing.items():
        if node in old or s.built != year:
            continue
        place = rows.place_of(float(lon[node]), float(lat[node]))
        identity = stronghold_identity(float(lon[node]), float(lat[node]), year)
        who = [(identity, "stronghold")]
        if node in builder:
            who.append((builder[node], "kingdom"))
        born = rows.event(
            EventKind.FOUNDED, year, place, who,
            effects=(Effect(Lever.SITE, identity, {"found": True}),),
            importance=STRONGHOLD_IMPORTANCE,
        )
        events.append(born)
        entities.append(Entity(
            identity, EntityKind.STRONGHOLD, born.start, born.where, born.origin,
            STRONGHOLD_IMPORTANCE, 0.0, {"sub_kind": SUB_KINDS[Barrier(s.kind)]}, (),
        ))
    for node in left:
        s = standing.pop(node)
        identity = stronghold_identity(float(lon[node]), float(lat[node]), s.built)
        events.append(rows.event(
            EventKind.ABANDONED, year, rows.place_of(float(lon[node]), float(lat[node])),
            [(identity, "stronghold")],
            effects=(Effect(Lever.SITE, identity, {"abandon": True}),),
            importance=STRONGHOLD_IMPORTANCE,
        ))
    return Kept(Strongholds.from_items(standing), tuple(entities), tuple(events))
