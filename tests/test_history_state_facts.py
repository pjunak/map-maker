"""Facts of state (LW-B10): who holds what, written as changes from the snapshot before
and the snapshot after, each with the event that explains it."""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path

import numpy as np
import pytest
from history_ground import synthetic_ground
from numpy.typing import NDArray
from test_history_dating import violations

from map_maker.history.adapters.build_files import read_build, read_century, read_snapshot
from map_maker.history.application.build import run
from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ground import Ground
from map_maker.history.domain.ids import Identity, generated_of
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
from map_maker.history.domain.scenario import Scenario
from map_maker.history.domain.state import CENTURY_YEARS, Century, Snapshot
from map_maker.history.pipeline import (
    courts,
    dating,
    houses,
    kingdoms,
    lineage,
    state_facts,
    step,
    strongholds,
    towns,
)
from map_maker.history.pipeline import town_records as rows
from map_maker.history.pipeline.risings import ProvinceRising
from map_maker.history.pipeline.state_facts import Sites, State, Taking
from map_maker.history.pipeline.world import World

type I64 = NDArray[np.int64]

SINGLE = (Predicate.BELONGS_TO, Predicate.RULED_BY, Predicate.STATE)
PREDICATES = frozenset({*SINGLE, Predicate.CAPITAL_OF})


# -- replaying facts ---------------------------------------------------------------------------


type Object = Identity | Value


def _single() -> dict[Predicate, dict[Identity, Object]]:
    return {p: {} for p in SINGLE}


@dataclass
class Held:
    """What the facts of state say holds: by single predicate, the object of each subject
    (the kingdom of each town and stronghold, the house of each kingdom, the state of each
    town and stronghold), and the (town, kingdom) of every court."""

    single: dict[Predicate, dict[Identity, Object]] = field(default_factory=_single)
    capitals: set[tuple[Identity, Identity]] = field(
        default_factory=set[tuple[Identity, Identity]])


def replay(held: Held, facts: Iterable[Fact]) -> list[str]:
    """Apply a century's facts of state to ``held`` in the order of their dates (stable:
    the record's order), as the pages read them. Every set must change what holds and
    every end must end what holds: facts are written only when something changes."""
    found: list[str] = []
    for fact in sorted((f for f in facts if f.p in PREDICATES), key=lambda f: f.at.sort_key()):
        if fact.p is Predicate.CAPITAL_OF:
            assert fact.o is not None
            pair = (fact.s, fact.o)
            if (pair in held.capitals) == (fact.op is FactOp.SET):
                found.append(f"{fact.op} {fact.s} capital_of {fact.o} changes nothing")
            if fact.op is FactOp.SET:
                held.capitals.add(pair)
            else:
                held.capitals.discard(pair)
            continue
        single = held.single[fact.p]
        value = fact.o if fact.o is not None else fact.v
        assert value is not None
        now = single.get(fact.s)
        if fact.op is FactOp.SET:
            if now == value:
                found.append(f"set {fact.s} {fact.p} {value} repeats what holds")
            single[fact.s] = value
        elif now != value:
            found.append(f"end {fact.s} {fact.p} {value} ends what does not hold ({now})")
        else:
            del single[fact.s]
    return found


def expected(snapshot: Snapshot, lon: NDArray[np.float64], lat: NDArray[np.float64]) -> Held:
    """What a snapshot holds, read from its columns."""
    held = Held()
    if not snapshot.has(lineage.IDENTITY):
        return held
    ids = [generated_of(EntityKind.KINGDOM, int(n)) for n in snapshot[lineage.IDENTITY]]
    own = snapshot[kingdoms.KINGDOM_OF]
    town_at: dict[int, Identity] = {}
    for node, key in zip(snapshot[towns.NODE].tolist(), snapshot[towns.IDENTITY].tolist(),
                         strict=True):
        town = town_at[node] = generated_of(EntityKind.TOWN, key)
        held.single[Predicate.STATE][town] = state_facts.STANDING
        if own[node] >= 0:
            held.single[Predicate.BELONGS_TO][town] = ids[own[node]]
    if snapshot.has(towns.DESERTED_NODE):
        for node, founded in zip(snapshot[towns.DESERTED_NODE].tolist(),
                                 snapshot[towns.DESERTED_FOUNDED].tolist(), strict=True):
            town = rows.town_identity(float(lon[node]), float(lat[node]), founded)
            held.single[Predicate.STATE][town] = state_facts.DESERTED
    stand = strongholds.Strongholds.of(snapshot)
    for node, built in zip(stand.node.tolist(), stand.built.tolist(), strict=True):
        hold = strongholds.stronghold_identity(float(lon[node]), float(lat[node]), built)
        held.single[Predicate.STATE][hold] = state_facts.STANDING
        if own[node] >= 0:
            held.single[Predicate.BELONGS_TO][hold] = ids[own[node]]
    for y, (node, house) in enumerate(zip(snapshot[courts.CAPITAL].tolist(),
                                          snapshot[houses.HOUSE].tolist(), strict=True)):
        if node >= 0:
            held.capitals.add((town_at[node], ids[y]))
        held.single[Predicate.RULED_BY][ids[y]] = generated_of(EntityKind.HOUSE, house)
    return held


def repeated(facts: Iterable[Fact]) -> list[str]:
    """Things a century changes twice: the order of one date is not kept, so a century
    holds one fact per subject and predicate (and object, for ``capital_of``)."""
    seen: dict[tuple[Identity, Predicate, Identity | None], int] = {}
    for fact in facts:
        if fact.p in PREDICATES:
            key = (fact.s, fact.p, fact.o if fact.p is Predicate.CAPITAL_OF else None)
            seen[key] = seen.get(key, 0) + 1
    return [f"{s} {p} {o or ''} changes {n} times" for (s, p, o), n in seen.items() if n > 1]


class Lasting:
    """Every fact of state that holds, replayed apart from ``OpenFacts``, and the things
    that ended: an open fact on an ended thing is refused."""

    def __init__(self) -> None:
        self.held: dict[tuple[Identity, Predicate], set[Identity | Value]] = {}
        self.ended: set[Identity] = set()

    def century(self, facts: Iterable[Fact], events: Iterable[Event]) -> list[str]:
        for fact in sorted((f for f in facts if f.p in state_facts.OF_STATE),
                           key=lambda f: f.at.sort_key()):
            value = fact.o if fact.o is not None else fact.v
            assert value is not None
            now = self.held.setdefault((fact.s, fact.p), set())
            if fact.op is FactOp.SET:
                if fact.p.single:
                    now.clear()
                now.add(value)
            else:
                now.discard(value)
        for e in events:
            if e.kind in state_facts.ENDS and e.who:
                self.ended.add(e.who[0].id)
            elif e.kind is EventKind.RESETTLED and e.who:
                self.ended.discard(e.who[0].id)
        return [f"{s} {p} {v} holds, but {thing} ended"
                for (s, p), values in self.held.items() for v in values
                for thing in (s, v) if thing in self.ended]


def before_birth(facts: Iterable[Fact], born: dict[Identity, StandardDate]) -> list[str]:
    """Facts of state dated before their subject or object began (``born``: the
    beginning of every entity of the record so far)."""
    found: list[str] = []
    for fact in facts:
        if fact.p not in PREDICATES:
            continue
        for who in (fact.s, fact.o):
            began = born.get(who) if who is not None else None
            if began is not None and fact.at.sort_key()[:2] < began.sort_key()[:2]:
                found.append(f"{fact.s} {fact.p} {fact.o or fact.v} at {fact.at} before {who} "
                             f"began ({began})")
    return found


def mismatches(held: Held, snapshot: Snapshot, lon: NDArray[np.float64],
               lat: NDArray[np.float64]) -> list[str]:
    """Where the replayed facts differ from the snapshot. A ruined stronghold stays in
    the facts and leaves the snapshot."""
    want = expected(snapshot, lon, lat)
    found: list[str] = []
    for predicate in SINGLE:
        got, wanted = held.single[predicate], want.single[predicate]
        if predicate is Predicate.STATE:
            got = {s: v for s, v in got.items() if v != state_facts.RUIN}
        for s in sorted(got.keys() | wanted.keys(), key=str):
            if got.get(s) != wanted.get(s):
                found.append(f"{snapshot.year}: {s} {predicate} {got.get(s)} in the facts, "
                             f"{wanted.get(s)} in the snapshot")
    for town, kingdom in sorted(held.capitals ^ want.capitals, key=str):
        side = "facts" if (town, kingdom) in held.capitals else "snapshot"
        found.append(f"{snapshot.year}: {town} capital_of {kingdom} only in the {side}")
    return found


# -- synthetic cases ---------------------------------------------------------------------------

YEAR = 300
NODES = 10
NOBODY = np.full(NODES, -1, np.int64)
A, B, C = 1, 2, 3  # kingdoms
T, U = 11, 12  # towns: T at node 2, U at node 7
HA, HB, HC, H2, H3 = 21, 22, 23, 24, 25  # houses
S = 31  # a stronghold at node 3


def kingdom(key: int) -> Identity:
    return generated_of(EntityKind.KINGDOM, key)


def town(key: int) -> Identity:
    return generated_of(EntityKind.TOWN, key)


def house(key: int) -> Identity:
    return generated_of(EntityKind.HOUSE, key)


def hold(key: int) -> Identity:
    return generated_of(EntityKind.STRONGHOLD, key)


def arr(*values: int) -> I64:
    return np.array(values, dtype=np.int64)


def state(keys: Sequence[int] = (), own: I64 = NOBODY, capital: Sequence[int] = (),
          ruling: Sequence[int] = (), town_sites: dict[int, int] | None = None,
          holds: dict[int, int] | None = None) -> State:
    """A state; ``town_sites`` and ``holds`` map an identity's key to its node."""
    def sites(by_key: dict[int, int] | None) -> Sites:
        by_key = by_key or {}
        return Sites(arr(*by_key.values()), arr(*by_key.keys()))

    return State(arr(*keys), own, arr(*capital), arr(*ruling), sites(town_sites), sites(holds))


def halves(left: int, right: int) -> I64:
    """Nodes 0 to 4 to the kingdom ``left``, 5 to 9 to ``right`` (indices, -1 nobody)."""
    return arr(*[left] * 5, *[right] * 5)


def event(kind: EventKind, *who: tuple[Identity, str], caused_by: Sequence[Identity] = (),
          year: int = YEAR) -> Event:
    return rows.event(kind, year, rows.place_of(0.0, 0.0), who, caused_by=caused_by)


type Said = tuple[FactOp, Identity, Predicate, Identity | Value, Identity | None]


def said(facts: Iterable[Fact]) -> list[Said]:
    out: list[Said] = []
    for f in facts:
        value = f.o if f.o is not None else f.v
        assert value is not None
        out.append((f.op, f.s, f.p, value, f.by))
    return out


def took(taking: Taking) -> tuple[int | None, int, frozenset[int] | None, Identity]:
    return taking.old, taking.new, taking.land, taking.by


def by_events(facts: Iterable[Fact], events: Iterable[Event]) -> None:
    """Every ``by`` names an event of the century, and every fact is undated."""
    known = {e.id for e in events}
    for fact in facts:
        assert fact.by is None or fact.by in known
        assert fact.at.year == YEAR and fact.at.day is None


SET, END = FactOp.SET, FactOp.END
BELONGS, CAPITAL, RULED, STATE = (Predicate.BELONGS_TO, Predicate.CAPITAL_OF,
                                  Predicate.RULED_BY, Predicate.STATE)


def test_a_town_founded_taken_in_a_conquest_then_abandoned() -> None:
    founded = event(EventKind.FOUNDED, (town(T), "town"))
    born_u = event(EventKind.FOUNDED, (town(U), "town"))
    began_a = event(EventKind.KINGDOM_BEGAN, (kingdom(A), "kingdom"))
    began_b = event(EventKind.KINGDOM_BEGAN, (kingdom(B), "kingdom"))
    house_a = event(EventKind.HOUSE_BEGAN, (house(HA), "house"), (kingdom(A), "kingdom"))
    house_b = event(EventKind.HOUSE_BEGAN, (house(HB), "house"), (kingdom(B), "kingdom"))
    first = state((A, B), halves(0, 1), (2, 7), (HA, HB), {T: 2, U: 7})
    events = (founded, born_u, began_a, began_b, house_a, house_b)
    made = state_facts.facts(YEAR, state(), first, events)
    by_events(made, events)
    assert said(made) == [
        # A town founded under a kingdom begun in the same century, and a new kingdom's
        # court in a town of the century, name no event: the fact is dated at the later
        # of the two beginnings, and the kingdom's beginning need not wait for the town.
        (SET, town(T), STATE, "standing", founded.id),
        (SET, town(T), BELONGS, kingdom(A), None),
        (SET, town(U), STATE, "standing", born_u.id),
        (SET, town(U), BELONGS, kingdom(B), None),
        (SET, town(T), CAPITAL, kingdom(A), None),
        (SET, town(U), CAPITAL, kingdom(B), None),
        (SET, kingdom(A), RULED, house(HA), house_a.id),
        (SET, kingdom(B), RULED, house(HB), house_b.id),
    ]
    # B takes A: T comes under B by the conquest; A's court and house end with A.
    conquest = event(EventKind.CONQUEST, (kingdom(B), "attacker"), (kingdom(A), "defender"))
    ended = event(EventKind.KINGDOM_ENDED, (kingdom(A), "kingdom"), (kingdom(B), "taker"),
                  caused_by=(conquest.id,))
    fell = event(EventKind.HOUSE_FELL, (house(HA), "house"), (kingdom(A), "kingdom"))
    taken = state((B,), halves(0, 0), (7,), (HB,), {T: 2, U: 7})
    war = courts.War(1, 0, courts.WarKind.TAKEN, conquest.id)
    taking = state_facts.takings((war,), arr(-1, 0), first.kingdoms, taken.kingdoms)
    assert [took(t) for t in taking] == [(A, B, None, conquest.id)]
    events = (conquest, ended, fell)
    made = state_facts.facts(YEAR, first, taken, events, taking)
    by_events(made, events)
    assert said(made) == [
        (SET, town(T), BELONGS, kingdom(B), conquest.id),
        (END, town(T), CAPITAL, kingdom(A), ended.id),
        (END, kingdom(A), RULED, house(HA), ended.id),
    ]
    # T is abandoned.
    left = event(EventKind.ABANDONED, (town(T), "town"))
    gone = state((B,), halves(0, 0), (7,), (HB,), {U: 7})
    made = state_facts.facts(YEAR, taken, gone, (left,))
    by_events(made, (left,))
    assert said(made) == [
        (SET, town(T), STATE, "deserted", left.id),
        (END, town(T), BELONGS, kingdom(B), left.id),
    ]


def test_takings_are_the_wars_and_risings_that_took_land() -> None:
    conquest, rose, faith = (event(k, (kingdom(B), "attacker"))
                             for k in (EventKind.CONQUEST, EventKind.PROVINCE_ROSE,
                                       EventKind.WAR_OF_FAITH))
    armies = (courts.War(0, 1, courts.WarKind.LAND, conquest.id),
              courts.War(0, 1, courts.WarKind.FAITH, faith.id),  # subjects, takes no land
              courts.War(1, 0, courts.WarKind.TAKEN, conquest.id))  # its taker ended
    province = ProvinceRising(seat=6, settled=1, crown=0, kingdom=1, won=True, people=1.0,
                              land=arr(5, 6))
    put_down = ProvinceRising(seat=8, settled=2, crown=0, kingdom=-1, won=False, people=1.0,
                              land=arr(8))
    found = state_facts.takings(armies, arr(0, -1), arr(A, B), arr(A, C), (province, put_down),
                                (rose, rose))
    assert [took(t) for t in found] == [(B, A, None, conquest.id),
                                        (None, C, frozenset({5, 6}), rose.id)]


def test_a_province_that_broke_away_takes_its_land_and_no_more() -> None:
    rose = event(EventKind.PROVINCE_ROSE, (kingdom(A), "crown"), (kingdom(C), "kingdom"))
    began = event(EventKind.KINGDOM_BEGAN, (kingdom(C), "kingdom"), caused_by=(rose.id,))
    house_c = event(EventKind.HOUSE_BEGAN, (house(HC), "house"), (kingdom(C), "kingdom"))
    before = state((A,), halves(0, 0), (2,), (HA,), {T: 2, U: 7})
    after = state((A, C), halves(0, 1), (2, 7), (HA, HC), {T: 2, U: 7})
    taking = (Taking(None, C, frozenset({6, 7}), rose.id),)
    events = (rose, began, house_c)
    made = state_facts.facts(YEAR, before, after, events, taking)
    by_events(made, events)
    # A kingdom begun in the century: its beginning, never earlier than it, explains it.
    assert said(made) == [
        (SET, town(U), BELONGS, kingdom(C), began.id),
        (SET, town(U), CAPITAL, kingdom(C), began.id),
        (SET, kingdom(C), RULED, house(HC), house_c.id),
    ]
    # Into a kingdom that goes on, the rising explains the towns of its land only.
    made = state_facts.facts(YEAR, before, after, (rose,), taking)
    assert said(made)[0] == (SET, town(U), BELONGS, kingdom(C), rose.id)
    far = (Taking(None, C, frozenset({8}), rose.id),)
    made = state_facts.facts(YEAR, before, after, (rose,), far)
    assert said(made)[0] == (SET, town(U), BELONGS, kingdom(C), None)


def test_a_court_that_moves() -> None:
    moved = event(EventKind.COURT_MOVED, (kingdom(A), "kingdom"), (town(U), "to"),
                  (town(T), "from"))
    before = state((A,), halves(0, 0), (2,), (HA,), {T: 2, U: 7})
    after = state((A,), halves(0, 0), (7,), (HA,), {T: 2, U: 7})
    made = state_facts.facts(YEAR, before, after, (moved,))
    by_events(made, (moved,))
    assert said(made) == [
        (END, town(T), CAPITAL, kingdom(A), moved.id),
        (SET, town(U), CAPITAL, kingdom(A), moved.id),
    ]
    # A court that leaves an abandoned town names its abandoning; one that goes nowhere
    # names nothing else.
    left = event(EventKind.ABANDONED, (town(T), "town"))
    after = state((A,), halves(0, 0), (-1,), (HA,), {U: 7})
    made = state_facts.facts(YEAR, before, after, (left,))
    assert (END, town(T), CAPITAL, kingdom(A), left.id) in said(made)
    after = state((A,), halves(0, 0), (-1,), (HA,), {T: 2, U: 7})
    assert said(state_facts.facts(YEAR, before, after, ())) == [
        (END, town(T), CAPITAL, kingdom(A), None)]


def test_a_house_that_falls_and_the_next() -> None:
    fell = event(EventKind.HOUSE_FELL, (house(HA), "house"), (kingdom(A), "kingdom"))
    second = event(EventKind.HOUSE_BEGAN, (house(H2), "house"), (kingdom(A), "kingdom"),
                   caused_by=(fell.id,))
    fell_2 = event(EventKind.HOUSE_FELL, (house(H2), "house"), (kingdom(A), "kingdom"))
    third = event(EventKind.HOUSE_BEGAN, (house(H3), "house"), (kingdom(A), "kingdom"),
                  caused_by=(fell_2.id,))
    before = state((A,), halves(0, 0), (2,), (HA,), {T: 2})
    after = state((A,), halves(0, 0), (2,), (H3,), {T: 2})
    events = (fell, second, fell_2, third)
    made = state_facts.facts(YEAR, before, after, events)
    by_events(made, events)
    # The house that rules at the century's end; the one between is told by its events.
    assert said(made) == [(SET, kingdom(A), RULED, house(H3), third.id)]


def test_one_change_per_thing_a_century_so_their_order_never_matters() -> None:
    """A new kingdom whose first house falls and is followed in the same century: the
    dating stage may give every row one date, and the record keeps rows of one date in
    no causal order. So a century writes one change per thing: the house that holds at
    its end."""
    began = event(EventKind.KINGDOM_BEGAN, (kingdom(A), "kingdom"))
    first = event(EventKind.HOUSE_BEGAN, (house(HA), "house"), (kingdom(A), "kingdom"))
    fell = event(EventKind.HOUSE_FELL, (house(HA), "house"), (kingdom(A), "kingdom"),
                 caused_by=(first.id,))
    second = event(EventKind.HOUSE_BEGAN, (house(H2), "house"), (kingdom(A), "kingdom"),
                   caused_by=(fell.id,))
    after = state((A,), halves(0, 0), (-1,), (H2,))
    made = state_facts.facts(YEAR, state(), after, (began, first, fell, second))
    assert said(made) == [(SET, kingdom(A), RULED, house(H2), second.id)]
    for order in (made, made[::-1]):
        held = Held()
        assert replay(held, order) == []
        assert held.single[RULED] == {kingdom(A): house(H2)}


def test_the_facts_of_an_ended_kingdom_end_with_it() -> None:
    """A kingdom with a client, a faith, a capital and a league ends: each of its facts
    ends on the date of its end and by it; another kingdom's faith, a town's high seat
    and a town's state stay. A town that is abandoned ends its high seat."""
    league, faith = generated_of(EntityKind.LEAGUE, 41), generated_of(EntityKind.FAITH, 42)
    at = StandardDate(250, None, Precision.CENTURY)

    def setting(s: Identity, p: Predicate, o: Identity | None, v: Value | None = None) -> Fact:
        return Fact(SET, s, p, o, v, at, None, Origin.GENERATED, 0.0, 0.0)

    held = [setting(kingdom(B), Predicate.OVERLORD, kingdom(A)),
            setting(kingdom(A), Predicate.CREED, faith),
            setting(kingdom(B), Predicate.CREED, faith),
            setting(town(T), CAPITAL, kingdom(A)),
            setting(kingdom(A), Predicate.MEMBER_OF, league),
            setting(town(U), Predicate.HIGH_SEAT_OF, faith),
            setting(town(U), STATE, None, "standing")]
    ended = replace(event(EventKind.KINGDOM_ENDED, (kingdom(A), "kingdom")),
                    start=StandardDate(280, None, Precision.CENTURY))
    facts = state_facts.OpenFacts()
    century = Century(Snapshot.empty(YEAR), (), (ended,), tuple(held), {})
    closed = facts.closed(century)
    assert closed.facts[:len(held)] == tuple(held)
    ends = closed.facts[len(held):]
    assert {(f.s, f.p, f.o) for f in ends} == {
        (kingdom(B), Predicate.OVERLORD, kingdom(A)), (kingdom(A), Predicate.CREED, faith),
        (town(T), CAPITAL, kingdom(A)), (kingdom(A), Predicate.MEMBER_OF, league)}
    assert all(f.op is END and f.at == ended.start and f.by == ended.id for f in ends)
    assert {(f.s, f.p) for f in facts.naming(faith)} == {
        (kingdom(B), Predicate.CREED), (town(U), Predicate.HIGH_SEAT_OF)}
    left = event(EventKind.ABANDONED, (town(U), "town"))
    assert [(f.s, f.p) for f in facts.close((left,))] == [(town(U), Predicate.HIGH_SEAT_OF)]
    assert facts.close((ended,)) == ()  # nothing is closed twice


def test_a_kingdom_that_ends_with_its_capital_and_house() -> None:
    fall = event(EventKind.FELL_INTO_CHAOS, (kingdom(A), "kingdom"))
    ended = event(EventKind.KINGDOM_ENDED, (kingdom(A), "kingdom"), caused_by=(fall.id,))
    fell = event(EventKind.HOUSE_FELL, (house(HA), "house"), (kingdom(A), "kingdom"),
                 caused_by=(ended.id,))
    before = state((A, B), halves(0, 1), (2, 7), (HA, HB), {T: 2, U: 7})
    after = state((B,), halves(-1, 0), (7,), (HB,), {T: 2, U: 7})
    events = (fall, ended, fell)
    made = state_facts.facts(YEAR, before, after, events)
    by_events(made, events)
    assert said(made) == [
        (END, town(T), BELONGS, kingdom(A), ended.id),
        (END, town(T), CAPITAL, kingdom(A), ended.id),
        (END, kingdom(A), RULED, house(HA), ended.id),
    ]
    # Without its end in the century the house's fall explains it.
    made = state_facts.facts(YEAR, before, after, (fell,))
    assert said(made)[-1] == (END, kingdom(A), RULED, house(HA), fell.id)


def test_a_stronghold_built_then_abandoned() -> None:
    built = event(EventKind.FOUNDED, (hold(S), "stronghold"), (kingdom(A), "kingdom"))
    before = state((A,), halves(0, 0), (2,), (HA,), {T: 2})
    after = state((A,), halves(0, 0), (2,), (HA,), {T: 2}, {S: 3})
    made = state_facts.facts(YEAR, before, after, (built,))
    assert said(made) == [
        (SET, hold(S), STATE, "standing", built.id),
        (SET, hold(S), BELONGS, kingdom(A), built.id),
    ]
    left = event(EventKind.ABANDONED, (hold(S), "stronghold"))
    made = state_facts.facts(YEAR, after, before, (left,))
    by_events(made, (left,))
    assert said(made) == [
        (SET, hold(S), STATE, "ruin", left.id),
        (END, hold(S), BELONGS, kingdom(A), left.id),
    ]


def test_land_that_changes_hands_quietly_names_no_event() -> None:
    before = state((A, B), halves(0, 1), (-1, -1), (HA, HB), {T: 2, U: 7})
    after = state((A, B), arr(0, 0, 1, 1, 1, 1, 1, 1, 1, 1), (-1, -1), (HA, HB),
                  {T: 2, U: 7})
    assert said(state_facts.facts(YEAR, before, after, ())) == [
        (SET, town(T), BELONGS, kingdom(B), None)]
    # Nothing changed: nothing is written.
    assert state_facts.facts(YEAR, after, after, ()) == ()


def test_a_beginning_or_end_without_its_event_is_refused() -> None:
    before = state((A,), halves(0, 0), (-1,), (HA,), {T: 2})
    after = state((A,), halves(0, 0), (-1,), (HA,), {T: 2, U: 7})
    with pytest.raises(ValueError, match="founded or resettled"):
        state_facts.facts(YEAR, before, after, ())
    with pytest.raises(ValueError, match="abandoned"):
        state_facts.facts(YEAR, after, before, ())
    nowhere = state((A,), halves(0, 0), (5,), (HA,), {T: 2})
    with pytest.raises(ValueError, match="no town stands"):
        state_facts.facts(YEAR, before, nowhere, ())


# -- a build of the synthetic world --------------------------------------------------------------

SCENARIO = Scenario("synthetic")
FIRST, LAST = 100, 600


@pytest.fixture(scope="module")
def ground() -> Ground:
    return synthetic_ground()


@dataclass(frozen=True)
class Built:
    path: Path
    violations: tuple[str, ...]  # of the dating stage, every century


@pytest.fixture(scope="module")
def built(ground: Ground, tmp_path_factory: pytest.TempPathFactory) -> Built:
    """A build of the synthetic world, its dated rows held to the dating stage's rules."""
    found: list[str] = []
    date = dating.date

    def checked(undated: dating.Undated, first: dating.Dated | None = None) -> dating.Dated:
        dated = date(undated, first)
        found.extend(f"{undated.year}: {v}" for v in violations(undated, dated))
        return dated

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(dating, "date", checked)
        path = run(ground, SCENARIO, step.Step(World.of(ground, SCENARIO)), FIRST, LAST,
                   resolved=b"the synthetic scenario", seed=SCENARIO.seed,
                   destination=tmp_path_factory.mktemp("builds") / "whole.history")
    return Built(path, tuple(found))


@pytest.fixture(scope="module")
def whole(built: Built) -> Path:
    return built.path


def test_every_century_of_a_build_is_dated_by_the_rules(built: Built) -> None:
    assert built.violations == ()


def test_replaying_the_facts_gives_the_state_of_every_century(
    ground: Ground, whole: Path
) -> None:
    made = read_build(whole)
    lon, lat = World.of(ground, SCENARIO).lon, World.of(ground, SCENARIO).lat
    held = Held()
    lasting = Lasting()
    seen: dict[str, int] = {}
    born: dict[Identity, StandardDate] = {}
    for record in made.centuries:
        century = read_century(made, record.year)
        born |= {e.id: e.born for e in century.entities}
        assert lasting.century(century.facts, century.events) == []
        assert before_birth(century.facts, born) == []
        assert repeated(century.facts) == []
        assert record.algorithms[state_facts.STAGE] == state_facts.ALGORITHM
        events = {e.id: e for e in century.events}
        mine = [f for f in century.facts if f.p in PREDICATES]
        for fact in mine:
            assert fact.by is None or fact.by in events  # an event of the century
            assert record.year - CENTURY_YEARS < fact.at.year <= record.year
            kind = "none" if fact.by is None else events[fact.by].kind.value
            key = f"{fact.p}/{fact.op}/{kind}"
            seen[key] = seen.get(key, 0) + 1
        assert replay(held, mine) == []
        assert mismatches(held, read_snapshot(made, record.year), lon, lat) == []
    # The changes this world sees, each with its event.
    assert {"belongs_to/set/founded", "belongs_to/set/conquest", "belongs_to/set/yielded",
            "belongs_to/set/kingdom_ended", "belongs_to/set/kingdom_began",
            "belongs_to/end/abandoned", "capital_of/set/kingdom_began",
            "capital_of/set/court_moved", "capital_of/end/court_moved",
            "capital_of/end/kingdom_ended", "ruled_by/set/house_began",
            "ruled_by/end/kingdom_ended", "state/set/founded", "state/set/abandoned",
            } <= set(seen)


def test_facts_change_no_snapshot(ground: Ground, whole: Path,
                                  monkeypatch: pytest.MonkeyPatch) -> None:
    """Without the facts of state every snapshot of the build is the same."""
    made = read_build(whole)
    world = World.of(ground, SCENARIO)
    def nothing(*_args: object, **_kwargs: object) -> tuple[Fact, ...]:
        return ()

    monkeypatch.setattr(state_facts, "facts", nothing)
    previous = read_snapshot(made, 300)
    work = step.century(previous, world, SCENARIO, 400)
    assert work.snapshot is not None
    written = read_snapshot(made, 400)
    assert work.snapshot.tables.keys() == written.tables.keys()
    for name, table in written.tables.items():
        for column, values in table.columns.items():
            np.testing.assert_array_equal(work.snapshot.table(name)[column], values)
