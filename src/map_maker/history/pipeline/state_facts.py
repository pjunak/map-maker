"""Facts of state (LW-B10): which kingdom each town and stronghold belongs to, each
kingdom's capital and ruling house, and whether each town and stronghold stands.

These facts follow from the state of a century, which no rule writes as rows, so the
step writes them from the snapshot of the century before and the snapshot of the century
after (``docs/strategy/living-world/work/b-history-engine.md``, LW-B10). They are
written as changes and kept few: a fact is written only when something changed, and a
century writes at most one change of each thing (one per town and kingdom for
``capital_of``), the state at its end. The dating stage may give rows of one century one
date, and the record keeps rows of one date in no causal order, so the order of a
century's facts must never matter.

- ``belongs_to`` (single): a town or stronghold to the kingdom of its place; set when that
  kingdom's identity differs from last century's or the town or stronghold is new or
  resettled; ended when its place falls to nobody or it is abandoned.
- ``capital_of`` (many): a town to the kingdom whose court sits in it; set when a kingdom's
  court town is not the one it had; ended when the court leaves it or the kingdom ends.
- ``ruled_by`` (single): a kingdom to its house; set when the house that rules it at the
  century's end is not the one that ruled it before, by that house's ``house_began`` (a
  new set ends the one before); ended when the kingdom ends. A house that begins and
  falls inside one century is told by its events and writes no fact.
- ``state`` (single, a value): a town ``standing`` or ``deserted``, a stronghold
  ``standing`` or ``ruin``; set at its founding or resettling, and at its abandoning.

Each fact names in ``by`` the event of the century that explains the change, where one
exists, and none otherwise; the dating stage dates it (LW-B9b, rule 5). A town or
stronghold that came under a kingdom begun in the century names that beginning; one that
changed hands otherwise names the war or rising that took its old kingdom or its land
(``Taking``), else its old kingdom's end.

A fact is dated at its event and never before its subject's beginning, but nothing keeps
it after its object's: so a fact whose object began in the century names an event no
earlier than that beginning. And the dating stage puts an event that sets a fact on a
town founded in the century after the founding. So a town or stronghold founded or
resettled in the century under a kingdom begun in it, and the first capital of a new
kingdom in a town founded in the same century, name no event: the kingdom's beginning,
and the houses dated from it, would otherwise wait for the town. Such a fact is dated at
the later of the two beginnings.

**Facts that end with their things** (LW-R1). Every rule writes the facts of the things
of its century, so no rule ends a fact whose subject or object has ended: a kingdom that
ended stayed a client of its overlord and held to its faith. ``OpenFacts`` follows the
facts of state that hold, century by century, and closes every one that names a thing an
event of the century ended (``ENDS``: its first participant), on that event's date and
by it. The build loop applies it to every century it records (``application/build.py``),
so the facts are closed once, whichever rule wrote them. ``OF_STATE`` lists the
predicates that hold of a thing while it lasts; the others (a town's ``state``, a
renaming) tell what stays after its end.
"""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field, replace

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ids import Identity, generated_of, key_number
from map_maker.history.domain.record import (
    EntityKind,
    Event,
    EventKind,
    Fact,
    FactOp,
    Origin,
    Predicate,
    Value,
)
from map_maker.history.domain.state import CENTURY_YEARS, Century, Snapshot
from map_maker.history.pipeline import courts, houses, kingdoms, lineage, strongholds, towns
from map_maker.history.pipeline.risings import ProvinceRising

type I64 = NDArray[np.int64]
type F64 = NDArray[np.float64]

STAGE = "history.state-facts"
ALGORITHM = "state-facts@4"

STANDING = "standing"
DESERTED = "deserted"  # a town no longer stands
RUIN = "ruin"  # a stronghold no longer stands

# Wars whose taker's heir took the land of the kingdom it fought: conquests (taken, land,
# partition), a kingdom that yielded, a war of unification and a client that rose.
TAKING_WARS = frozenset({
    courts.WarKind.TAKEN, courts.WarKind.PARTITIONED, courts.WarKind.LAND,
    courts.WarKind.YIELDED, courts.WarKind.UNION, courts.WarKind.PUT_DOWN,
    courts.WarKind.BROKE_FREE,
})


@dataclass(frozen=True, eq=False)
class Sites:
    """Towns or strongholds that stand: the node of each and the key number of its
    identity."""

    node: I64
    key: I64

    def __post_init__(self) -> None:
        if len(self.node) != len(self.key):
            raise ValueError("Every town or stronghold has one node and one identity.")
        if len(np.unique(self.key)) != len(self.key):
            raise ValueError("Two towns or strongholds share an identity.")

    @classmethod
    def none(cls) -> Sites:
        return cls(np.zeros(0, np.int64), np.zeros(0, np.int64))


@dataclass(frozen=True, eq=False)
class State:
    """Who holds what at the end of a century: the key number of each kingdom's identity,
    the kingdom of each place (-1 nobody's), each kingdom's court town (a node, -1 none)
    and the key number of its house, and the towns and strongholds that stand."""

    kingdoms: I64
    own: I64
    capital: I64
    house: I64
    towns: Sites
    strongholds: Sites

    def __post_init__(self) -> None:
        count = len(self.kingdoms)
        if len(self.capital) != count or len(self.house) != count:
            raise ValueError("Every kingdom has one court town and one house.")
        if len(self.own) and int(self.own.max()) >= count:
            raise ValueError("A place belongs to a kingdom that is not listed.")

    @classmethod
    def of(cls, snapshot: Snapshot, lon: F64, lat: F64) -> State:
        """The state ``snapshot`` holds; ``lon``, ``lat`` the place of every node (a
        stronghold's identity is a hash of its place and the century it was built in).
        Before the first kingdoms every place is nobody's."""
        size = len(lon)
        if snapshot.has(lineage.IDENTITY):
            ids = snapshot[lineage.IDENTITY].astype(np.int64)
            own = snapshot[kingdoms.KINGDOM_OF].astype(np.int64)
            capital = snapshot[courts.CAPITAL].astype(np.int64)
            house = snapshot[houses.HOUSE].astype(np.int64)
        else:
            ids = capital = house = np.zeros(0, np.int64)
            own = np.full(size, -1, np.int64)
        if len(own) != size:
            raise ValueError(f"The snapshot of {snapshot.year} holds {len(own)} places, not "
                             f"{size}.")
        town_sites = (Sites(snapshot[towns.NODE].astype(np.int64),
                            snapshot[towns.IDENTITY].astype(np.int64))
                      if snapshot.has(towns.NODE) else Sites.none())
        stand = strongholds.Strongholds.of(snapshot)
        keys = [key_number(strongholds.stronghold_identity(float(lon[n]), float(lat[n]), b))
                for n, b in zip(stand.node.tolist(), stand.built.tolist(), strict=True)]
        return cls(ids, own, capital, house, town_sites,
                   Sites(stand.node.astype(np.int64), np.array(keys, dtype=np.int64)))

    def kingdom_at(self, nodes: I64) -> I64:
        """The key number of the kingdom of each node, -1 where nobody rules."""
        own = self.own[nodes]
        return np.where(own >= 0, self.kingdoms[np.maximum(own, 0)], -1)


@dataclass(frozen=True, eq=False)
class Taking:
    """A war or rising of the century that took land: the kingdom it took from (a key
    number; None: any), the kingdom that holds the land now, the land it took (nodes;
    None: all that went from the one to the other) and its event."""

    old: int | None
    new: int
    land: frozenset[int] | None
    by: Identity

    def took(self, node: int, was: int, now: int) -> bool:
        return (self.new == now and (self.old is None or self.old == was)
                and (self.land is None or node in self.land))


def takings(
    armies: Iterable[courts.War], succ: I64, before: I64, after: I64,
    provinces: Sequence[ProvinceRising] = (), province_events: Sequence[Event] = (),
) -> tuple[Taking, ...]:
    """The century's wars and risings that took land, in the order of their rules:
    each army of ``TAKING_WARS`` whose taker goes on (``succ``: the heir of each kingdom of
    last century) and each province that broke away with its ``province_rose``.
    ``before`` and ``after`` are the key numbers of last century's and this century's
    kingdoms."""
    found: list[Taking] = []
    for army in armies:
        heir = int(succ[army.by]) if army.by < len(succ) else -1
        if army.kind in TAKING_WARS and army.cause is not None and heir >= 0:
            found.append(Taking(int(before[army.on]), int(after[heir]), None, army.cause))
    for province, event in zip(provinces, province_events, strict=True):
        if province.won and province.kingdom >= 0:
            found.append(Taking(None, int(after[province.kingdom]),
                                frozenset(province.land.tolist()), event.id))
    return tuple(found)


@dataclass
class _Index:
    """The century's events by kind and first participant."""

    first: dict[tuple[EventKind, Identity], Event] = field(
        default_factory=dict[tuple[EventKind, Identity], Event])

    @classmethod
    def of(cls, events: Iterable[Event]) -> _Index:
        index = cls()
        for event in events:
            if event.who:
                index.first.setdefault((event.kind, event.who[0].id), event)
        return index

    def find(self, *wanted: tuple[EventKind, Identity]) -> Identity | None:
        """The first of the events wanted that the century holds."""
        for kind, who in wanted:
            event = self.first.get((kind, who))
            if event is not None:
                return event.id
        return None


class _Facts:
    """The facts of a century, undated, in the order they are written."""

    def __init__(self, year: int) -> None:
        self.at = StandardDate(year, None, Precision.CENTURY)
        self.rows: list[Fact] = []

    def write(self, op: FactOp, s: Identity, p: Predicate, by: Identity | None, *,
              o: Identity | None = None, v: Value | None = None) -> None:
        self.rows.append(Fact(op, s, p, o, v, self.at, by, Origin.GENERATED, 0.0, 0.0))


def _kingdom(key: int) -> Identity:
    return generated_of(EntityKind.KINGDOM, key)


def facts(
    year: int, before: State, after: State, events: Iterable[Event],
    taken: Sequence[Taking] = (),
) -> tuple[Fact, ...]:
    """The facts of state of the century ending in ``year``: what changed from ``before``
    to ``after``, each with the event of the century's ``events`` that explains it.
    Raises ``ValueError`` when a town or stronghold begins or ends without its event, or a
    court sits where no town stands."""
    index = _Index.of(events)
    out = _Facts(year)
    _sites(out, EntityKind.TOWN, DESERTED, before, after, before.towns, after.towns, index,
           taken)
    _sites(out, EntityKind.STRONGHOLD, RUIN, before, after, before.strongholds,
           after.strongholds, index, taken)
    _capitals(out, before, after, index)
    _houses(out, before, after, index)
    return tuple(out.rows)


def _sites(
    out: _Facts, kind: EntityKind, gone: str, before: State, after: State, was: Sites,
    now: Sites, index: _Index, taken: Sequence[Taking],
) -> None:
    """``state`` and ``belongs_to`` of the towns or the strongholds."""
    order = np.argsort(was.key)
    at = np.minimum(np.searchsorted(was.key[order], now.key), max(len(order) - 1, 0))
    found = (was.key[order[at]] == now.key) if len(order) else np.zeros(len(now.key), bool)
    old = np.where(found, order[at] if len(order) else 0, -1)
    holder = after.kingdom_at(now.node)
    held = np.full(len(now.key), -1, np.int64)
    held[found] = before.kingdom_at(was.node[old[found]])
    for i in np.flatnonzero(~found | (held != holder)).tolist():
        subject = generated_of(kind, int(now.key[i]))
        holds = int(holder[i])
        if not found[i]:  # founded or resettled in the century
            began = index.find((EventKind.FOUNDED, subject), (EventKind.RESETTLED, subject))
            if began is None:
                raise ValueError(f"{subject} stands in {out.at.year}, but nothing in the "
                                 "century founded or resettled it.")
            out.write(FactOp.SET, subject, Predicate.STATE, began, v=STANDING)
            if holds >= 0:
                new = index.find((EventKind.KINGDOM_BEGAN, _kingdom(holds))) is not None
                out.write(FactOp.SET, subject, Predicate.BELONGS_TO, None if new else began,
                          o=_kingdom(holds))
            continue
        node, had = int(now.node[i]), int(held[i])
        by = _changed_hands(node, had, holds, index, taken)
        if holds >= 0:
            out.write(FactOp.SET, subject, Predicate.BELONGS_TO, by, o=_kingdom(holds))
        else:
            out.write(FactOp.END, subject, Predicate.BELONGS_TO, by, o=_kingdom(had))
    left = np.flatnonzero(~np.isin(was.key, now.key))
    held_left = before.kingdom_at(was.node[left])
    for j, had in zip(left.tolist(), held_left.tolist(), strict=True):
        subject = generated_of(kind, int(was.key[j]))
        by = index.find((EventKind.ABANDONED, subject))
        if by is None:
            raise ValueError(f"{subject} stood in {out.at.year - CENTURY_YEARS} and no longer "
                             "does, but nothing in the century abandoned it.")
        out.write(FactOp.SET, subject, Predicate.STATE, by, v=gone)
        if had >= 0:
            out.write(FactOp.END, subject, Predicate.BELONGS_TO, by, o=_kingdom(had))


def _changed_hands(node: int, was: int, now: int, index: _Index,
                   taken: Sequence[Taking]) -> Identity | None:
    """The event that explains why the place ``node`` went from the kingdom ``was`` to
    ``now`` (key numbers, -1 nobody): the beginning of its new kingdom in the century,
    else the war or rising that took it, else the end of its old kingdom."""
    if now >= 0:
        began = index.find((EventKind.KINGDOM_BEGAN, _kingdom(now)))
        if began is not None:
            return began
    for taking in taken:
        if taking.took(node, was, now):
            return taking.by
    return index.find((EventKind.KINGDOM_ENDED, _kingdom(was))) if was >= 0 else None


def _courts(state: State, year: int) -> dict[tuple[int, int], None]:
    """Each kingdom's court town as (town, kingdom) key numbers, in kingdom order."""
    town_at = dict(zip(state.towns.node.tolist(), state.towns.key.tolist(), strict=True))
    pairs: dict[tuple[int, int], None] = {}
    for kingdom, node in zip(state.kingdoms.tolist(), state.capital.tolist(), strict=True):
        if node < 0:
            continue
        town = town_at.get(node)
        if town is None:
            raise ValueError(f"The court of {_kingdom(kingdom)} sits at node {node} in {year}, "
                             "where no town stands.")
        pairs[(town, kingdom)] = None
    return pairs


def _capitals(out: _Facts, before: State, after: State, index: _Index) -> None:
    """``capital_of``: the courts that left a town, then those that came to one."""
    year = out.at.year
    was, now = _courts(before, year - CENTURY_YEARS), _courts(after, year)
    for town_key, kingdom_key in was:
        if (town_key, kingdom_key) in now:
            continue
        town, kingdom = generated_of(EntityKind.TOWN, town_key), _kingdom(kingdom_key)
        by = index.find((EventKind.ABANDONED, town), (EventKind.COURT_MOVED, kingdom),
                        (EventKind.KINGDOM_ENDED, kingdom))
        out.write(FactOp.END, town, Predicate.CAPITAL_OF, by, o=kingdom)
    for town_key, kingdom_key in now:
        if (town_key, kingdom_key) in was:
            continue
        town, kingdom = generated_of(EntityKind.TOWN, town_key), _kingdom(kingdom_key)
        by = index.find((EventKind.COURT_MOVED, kingdom))
        if by is None and index.find((EventKind.FOUNDED, town)) is None:
            by = index.find((EventKind.KINGDOM_BEGAN, kingdom))
        out.write(FactOp.SET, town, Predicate.CAPITAL_OF, by, o=kingdom)


def _houses(out: _Facts, before: State, after: State, index: _Index) -> None:
    """``ruled_by``: the house of every kingdom whose house is not the one it had, then the
    rule of every kingdom that ended."""
    had = dict(zip(before.kingdoms.tolist(), before.house.tolist(), strict=True))
    for kingdom_key, house_key in zip(after.kingdoms.tolist(), after.house.tolist(),
                                      strict=True):
        if had.get(kingdom_key) == house_key:
            continue
        house = generated_of(EntityKind.HOUSE, house_key)
        out.write(FactOp.SET, _kingdom(kingdom_key), Predicate.RULED_BY,
                  index.find((EventKind.HOUSE_BEGAN, house)), o=house)
    going = set(after.kingdoms.tolist())
    for kingdom_key, house_key in zip(before.kingdoms.tolist(), before.house.tolist(),
                                      strict=True):
        if kingdom_key in going:
            continue
        kingdom, house = _kingdom(kingdom_key), generated_of(EntityKind.HOUSE, house_key)
        by = index.find((EventKind.KINGDOM_ENDED, kingdom), (EventKind.HOUSE_FELL, house))
        out.write(FactOp.END, kingdom, Predicate.RULED_BY, by, o=house)


# -- facts that end with their things (LW-R1) ------------------------------------------------

OF_STATE = frozenset({
    Predicate.BELONGS_TO, Predicate.CAPITAL_OF, Predicate.OVERLORD, Predicate.MEMBER_OF,
    Predicate.RULED_BY, Predicate.CREED, Predicate.HIGH_SEAT_OF, Predicate.HOLDS,
    Predicate.STAYS_IN,
})
"""Predicates whose facts hold of a thing while it lasts and end with their subject or
object. A town's ``state`` (deserted, in ruins) and a renaming stay after its end."""

ENDS = frozenset({EventKind.KINGDOM_ENDED, EventKind.HOUSE_FELL, EventKind.ABANDONED,
                  EventKind.DIED_OUT})
"""Events that end their first participant."""

type _Object = Identity | Value
type _Key = tuple[Identity, Predicate, _Object]


class OpenFacts:
    """The facts of state that hold after the centuries applied so far, by the things
    they name, as the record's readers replay them: in the order of their dates, a new
    ``set`` of a single predicate ending the one before."""

    def __init__(self) -> None:
        self._held: dict[tuple[Identity, Predicate], dict[_Object, Fact]] = {}
        self._naming: dict[Identity, set[_Key]] = {}

    @classmethod
    def of(cls, centuries: Iterable[Iterable[Fact]]) -> OpenFacts:
        """The facts that hold after these centuries' facts, in order."""
        found = cls()
        for facts in centuries:
            found.apply(facts)
        return found

    def apply(self, facts: Iterable[Fact]) -> None:
        """Take one century's facts."""
        for fact in sorted((f for f in facts if f.p in OF_STATE), key=lambda f: f.at.sort_key()):
            value: _Object | None = fact.o if fact.o is not None else fact.v
            assert value is not None
            held = self._held.get((fact.s, fact.p), {})
            if fact.op is FactOp.SET:
                if fact.p.single:
                    for old in list(held):
                        self._drop(fact.s, fact.p, old)
                self._held.setdefault((fact.s, fact.p), {})[value] = fact
                for thing in (fact.s, value):
                    if isinstance(thing, Identity):
                        self._naming.setdefault(thing, set()).add((fact.s, fact.p, value))
            elif value in held:
                self._drop(fact.s, fact.p, value)

    def _drop(self, s: Identity, p: Predicate, value: _Object) -> None:
        del self._held[(s, p)][value]
        for thing in (s, value):
            if isinstance(thing, Identity):
                self._naming[thing].discard((s, p, value))

    def naming(self, thing: Identity) -> tuple[Fact, ...]:
        """The open facts that name ``thing`` as subject or object."""
        return tuple(self._held[(s, p)][v] for s, p, v in sorted(
            self._naming.get(thing, ()), key=str))

    def close(self, events: Iterable[Event]) -> tuple[Fact, ...]:
        """End every open fact that names a thing one of ``events`` ended, on the date of
        that event and by it; return those ends."""
        ends: list[Fact] = []
        for event in sorted((e for e in events if e.kind in ENDS and e.who),
                            key=lambda e: (e.start.sort_key(), str(e.id))):
            for fact in self.naming(event.who[0].id):
                ends.append(Fact(FactOp.END, fact.s, fact.p, fact.o, fact.v, event.start,
                                 event.id, Origin.GENERATED, 0.0, 0.0))
                value = fact.o if fact.o is not None else fact.v
                assert value is not None
                self._drop(fact.s, fact.p, value)
        return tuple(ends)

    def closed(self, century: Century) -> Century:
        """``century`` with the ends of the facts its events closed; the facts it holds
        are taken."""
        self.apply(century.facts)
        ends = self.close(century.events)
        return replace(century, facts=(*century.facts, *ends)) if ends else century
