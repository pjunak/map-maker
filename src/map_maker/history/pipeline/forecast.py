"""The rows of a build as a campaign has them (ADR-0173, LW-G0).

A campaign gives rows, and every reader takes those rows: none looks at the campaign
itself, so no two can differ. The build is never changed.

``with_days`` gives each event of a century a day, that of ``event_days`` where the build
has none. A ``Forecast`` holds the centuries read and gives their rows as the campaign's
**lines** make them: an event with a line starts on the day it names, or never when it is
cancelled. A line at or before the present is what has happened; one after it is the game
master's.

**What moves with an event:** its parts, the events it causes from its start to its end, and
on its own day the events that name the thing it begins. They stand as many days from their
dates in the build as it does; of several events that take one along the one that takes it
furthest on counts. An event with a line of its own keeps that date.

**What goes with a cancelled event:** what would have moved with it, the things it and they
begin, every event a thing that never begins takes part in, and so on. An event that only
touches such a thing, as a pestilence does thousands of towns, stays without it. An event
with a line of its own stays: the past does, and what the game master has set.

A thing begins on the day of the event that begins it. A fact goes with its event: at its
end where the build dates it there, else at its start. A fact without an event goes with the
beginning it is dated at, of its subject or its object. Any other fact names no cause: the
build knows only that it holds at the century's end, so it is dated on the century's last
day.

**Seats:** a town is the capital of one kingdom at a time and a kingdom has one capital, so
the change that begins later ends what stood before, on its own day (LW-B10).

``cut`` keeps the rows up to the present. A row may name something that has not begun yet
(a partition names a kingdom that rises years later): the name is taken out of it.
"""

from collections.abc import Iterable, Mapping, Sequence, Set
from dataclasses import dataclass, replace
from enum import Enum

from map_maker.history.domain.dates import Precision, StandardDate, date_of, first_day
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.knowledge import century_of, event_end
from map_maker.history.domain.record import (
    AGAIN,
    ENDS,
    Effect,
    Entity,
    Event,
    Fact,
    FactOp,
    Predicate,
)
from map_maker.history.pipeline.dating import acts_from_start
from map_maker.history.pipeline.event_days import Links, beginnings, event_days, links
from map_maker.history.pipeline.pages import CenturyRows

type Lines = Mapping[Identity, StandardDate | None]
"""What a campaign holds of events in place of the build: the day one starts, None for one
that is cancelled."""

SEATS = frozenset({Predicate.CAPITAL_OF, Predicate.HIGH_SEAT_OF})
_LIVES = ENDS | AGAIN


@dataclass(frozen=True, eq=False)
class Dated:
    """The rows of a century as the build has them, and its events with a day each."""

    rows: CenturyRows
    events: Mapping[Identity, Event]


def with_days(rows: CenturyRows, days_per_year: int, seed: int) -> Dated:
    """A century whose events all have a day; ``seed`` is the stage seed of
    ``event_days.STAGE``."""
    days = event_days(rows, days_per_year, seed)
    return Dated(rows, {event.id: event if event.id not in days else replace(
        event, start=StandardDate(event.start.year, days[event.id], Precision.DAY))
        for event in rows.events})


class Why(Enum):
    """Why an event no longer fits."""

    BEFORE_CAUSE = "before its cause"
    BEFORE_END = "before the end of its cause"
    WITHOUT_CAUSE = "without its cause"
    BEFORE_THING = "before a thing it names"
    WITHOUT_THING = "without a thing it names"
    AFTER_THING = "after a thing it names"
    WITHOUT_CAPITAL = "leaves a kingdom without a capital"


@dataclass(frozen=True)
class Misfit:
    """An event that no longer fits, though in the build it did: ``other`` is the cause, the
    thing it names or the kingdom whose only capital goes to another by it, ``date``
    the day that one comes, is over or has ended; None: it never comes."""

    event: Identity
    why: Why
    other: Identity
    date: StandardDate | None = None


@dataclass(frozen=True, eq=False)
class Edited:
    """The rows a campaign has, uncut, each in the century of its date, and the events that
    no longer fit, by date; beside them ``events``, every event of the build on the day the
    build or its draw gives it, and ``built``, the dates of those the build gives no day."""

    rows: tuple[CenturyRows, ...]
    misfits: tuple[Misfit, ...]
    events: Mapping[Identity, Event]
    built: Mapping[Identity, StandardDate]


class Forecast:
    """What a campaign reads of its build: ``before``, the centuries before it began with only
    the events that last years, and ``centuries`` from then on. ``events`` are the events of
    both, each on the day the build or ``event_days`` gives it, and ``built`` the dates of
    those the build gives no day."""

    def __init__(self, before: Iterable[CenturyRows], centuries: Sequence[Dated],
                 days_per_year: int) -> None:
        self._centuries = centuries
        self._days = days_per_year
        self._held: Held = {}  # when the campaign's centuries begin
        self._before = [replace(rows, facts=_in_turn(rows.facts, self._held)) for rows in before]
        self.events = {event.id: event for rows in self._before for event in rows.events}
        for century in centuries:
            self.events |= century.events
        self.built = {event.id: event.start for century in centuries
                      for event in century.rows.events if event.start.day is None}
        self._bare: Set[tuple[Identity, Identity]] | None = None
        begins = {thing: event for century in centuries
                  for thing, event in beginnings(century.rows).items()}
        self._begins = {event: thing for thing, event in begins.items()}
        self._links = links(CenturyRows(0, tuple(
            entity for century in centuries for entity in century.rows.entities),
            tuple(self.events.values()), ()))
        self._moves = moved_with(self.events, self._links, days_per_year)
        self._naming: dict[Identity, list[Identity]] = {}
        self._lives: dict[Identity, list[Identity]] = {}  # what ends a thing or takes it back
        for event in self.events.values():
            for thing in {who.id for who in event.who}:
                if thing in begins and begins[thing] != event.id:
                    self._naming.setdefault(thing, []).append(event.id)
            if event.kind in _LIVES and event.who:
                self._lives.setdefault(event.who[0].id, []).append(event.id)

    # What the lines change

    def changes(self, lines: Lines) -> dict[Identity, int | None]:
        """The events that stand otherwise than in the build: by how many days, None for one
        that never happens."""
        found = {event: self._number(start) - self._number(self.events[event].start)
                 for event, start in lines.items() if start is not None}
        for first in sorted((event for event in found if found[event]), key=lambda e: -found[e]):
            todo = [first]
            while todo:
                for event in self._moves.get(todo.pop(), ()):
                    if event not in lines and event not in found:
                        found[event] = found[first]
                        todo.append(event)
        return {**{event: by for event, by in found.items() if by},
                **dict.fromkeys(self.left_out(lines))}

    def left_out(self, lines: Lines) -> dict[Identity, Identity]:
        """The events that never happen, each with the cancelled one it goes with."""
        found: dict[Identity, Identity] = {}
        for first in sorted((event for event, start in lines.items() if start is None), key=str):
            found[first] = first
            todo = [first]
            while todo:
                event = todo.pop()
                named = self._naming.get(self._begins[event], ()) if event in self._begins else ()
                for other in (*self._moves.get(event, ()), *named):
                    if other not in lines and other not in found:
                        found[other] = first
                        todo.append(other)
        return found

    def start(self, event: Identity, changes: Mapping[Identity, int | None]
              ) -> StandardDate | None:
        """The day an event stands on after ``changes``; None: it never happens."""
        start, by = self.events[event].start, changes.get(event, 0)
        return None if by is None else start if by == 0 else date_of(
            self._number(start) + by, self._days)

    def starts(self, lines: Lines) -> dict[Identity, StandardDate]:
        """The day of each event that happens."""
        changes = self.changes(lines)
        return {event: start for event in self.events
                if (start := self.start(event, changes)) is not None}

    def _number(self, date: StandardDate) -> int:
        return first_day(date, self._days)

    # The rows

    def edited(self, lines: Lines) -> Edited:
        """The rows as the lines make them."""
        out = self.left_out(lines)
        events = {event: of if (of := self.events[event]).start == start else replace(
            of, start=start) for event, start in self.starts(lines).items()}
        gone = {*out, *(self._begins[event] for event in out if event in self._begins)}
        written = frozenset(map(str, gone))
        groups: dict[int, tuple[list[Entity], list[Event], list[Fact]]] = {}

        def of_century(date: StandardDate) -> tuple[list[Entity], list[Event], list[Fact]]:
            return groups.setdefault(century_of(date.year), ([], [], []))

        facts: list[Fact] = []
        for century in self._centuries:
            of_century(StandardDate(century.rows.year, None, Precision.YEAR))
            begins = beginnings(century.rows)
            for entity in century.rows.entities:
                if entity.id not in gone:
                    if entity.id in begins:
                        entity = replace(entity, born=events[begins[entity.id]].start)
                    of_century(entity.born)[0].append(entity)
            for event in century.events:
                if event in events:
                    of_century(events[event].start)[1].append(
                        _without(events[event], gone, written))
            facts += self._on_their_days(century, begins, events, gone)
        held = _in_turn(facts, dict(self._held))
        for fact in held:
            of_century(fact.at)[2].append(fact)
        return Edited(
            (*self._before, *(CenturyRows(
                year, tuple(entities), tuple(rows), tuple(sorted(changes, key=fact_order)))
                for year, (entities, rows, changes) in sorted(groups.items()))),
            self._misfits(events, out, self._without_capital(held)), self.events, self.built)

    def _on_their_days(self, century: Dated, begins: dict[Identity, Identity],
                       events: Mapping[Identity, Event], gone: Set[Identity]) -> Iterable[Fact]:
        """The facts of a century on the days they hold from, without those that an event
        among ``gone`` would bring and those of a thing among them."""
        built = {event.id: event for event in century.rows.events}
        born = {entity.id: entity.born for entity in century.rows.entities}
        last = StandardDate(century.rows.year, self._days, Precision.DAY)
        for fact in century.rows.facts:
            if not gone.isdisjoint((fact.s, fact.o, fact.by)):
                continue
            if (by := fact.by) in built:
                was, event = built[by], events[by]
                ends = fact.at != was.start and fact.at == event_end(was, self._days)
                at = event_end(event, self._days) if ends else event.start
            else:
                at = max((events[begins[thing]].start for thing in (fact.s, fact.o)
                          if thing in begins and born[thing] == fact.at), default=last)
            yield replace(fact, at=at)

    # What no longer fits

    def _without_capital(self, facts: Iterable[Fact]) -> list[Misfit]:
        """The events that take the only capital of a kingdom, and did not in the build."""
        if self._bare is None:
            built = [fact for century in self._centuries for fact in self._on_their_days(
                century, beginnings(century.rows), self.events, frozenset())]
            self._bare = _bare(_in_turn(built, dict(self._held)))
        return [Misfit(event, Why.WITHOUT_CAPITAL, kingdom)
                for event, kingdom in _bare(facts) - self._bare]

    def _misfits(self, events: Mapping[Identity, Event], out: Mapping[Identity, Identity],
                 found: list[Misfit]) -> tuple[Misfit, ...]:
        """The events that stand before what they follow, or after what they name has ended,
        and did not in the build, with those ``found`` already."""
        for event in events.values():
            was = self.events[event.id]
            for cause in self._links.causes[event.id]:
                before = self.events[cause]
                if was.start < before.start:
                    continue  # nor did it in the build
                if cause in out:
                    found.append(Misfit(event.id, Why.WITHOUT_CAUSE, cause))
                    continue
                # What followed the end of its cause must, what came in its course too.
                first = self._over(events[cause]) if was.start >= self._over(before) \
                    else events[cause].start
                if event.start < first:
                    found.append(Misfit(event.id, Why.BEFORE_CAUSE if first == events[cause].start
                                        else Why.BEFORE_END, cause, first))
            for begun in self._links.begun[event.id]:
                if begun in event.caused_by or was.start < self.events[begun].start:
                    continue
                if begun in out:
                    found.append(Misfit(event.id, Why.WITHOUT_THING, self._begins[begun]))
                elif event.start < (first := events[begun].start):
                    found.append(Misfit(event.id, Why.BEFORE_THING, self._begins[begun], first))
            for thing in {who.id for who in event.who if who.id in self._lives}:
                if thing == self._begins.get(event.id):
                    continue  # its end is what comes too early, and is listed
                ended = self._ended(thing, event.start, events)
                if ended is not None and self._ended(thing, was.start, self.events) is None:
                    found.append(Misfit(event.id, Why.AFTER_THING, thing, ended))
        return tuple(sorted(found, key=lambda misfit: (
            events[misfit.event].start.sort_key(), str(misfit.event), str(misfit.other))))

    def _over(self, cause: Event) -> StandardDate:
        """The first day on which what an event causes can come after it."""
        return cause.start if acts_from_start(cause) else event_end(cause, self._days)

    def _ended(self, thing: Identity, by: StandardDate, events: Mapping[Identity, Event]
               ) -> StandardDate | None:
        """The day a thing had ended before a day; None: it had not, or was taken back."""
        past = [events[event] for event in self._lives[thing]
                if event in events and events[event].start < by]
        last = max(past, key=lambda event: (event.start, event.kind in AGAIN), default=None)
        return None if last is None or last.kind in AGAIN else last.start


def moved_with(events: Mapping[Identity, Event], found: Links, days_per_year: int
               ) -> dict[Identity, list[Identity]]:
    """What moves with each event directly: its parts, what it causes from its start to its
    end and, on its own day, what names the thing it begins."""
    moves: dict[Identity, list[Identity]] = {}
    for event in events.values():
        first = {cause for cause in found.causes[event.id] if events[cause].start <= event.start
                 <= event_end(events[cause], days_per_year)}
        first |= {begun for begun in found.begun[event.id] if events[begun].start == event.start}
        if event.part_of is not None:
            first.add(event.part_of)
        for other in first:
            moves.setdefault(other, []).append(event.id)
    return moves


type Held = dict[tuple[Predicate, Identity | None], Fact]
"""The seats that stand at a time, by the town and for a capital by its kingdom too."""


def _in_turn(facts: Iterable[Fact], held: Held) -> tuple[Fact, ...]:
    """Facts with the seats among them giving way to one another: what begins later ends what
    stood in its town or was its kingdom's capital, on its own day and by its event, and the
    end of what has ended already says nothing. A town is the high seat of one faith, a faith
    may have many. ``held`` is what stands before the facts and becomes what stands after."""
    found: list[Fact] = []
    seats: list[Fact] = []
    for fact in facts:
        (seats if fact.p in SEATS else found).append(fact)
    for fact in sorted(seats, key=fact_order):
        stood = dict.fromkeys(held[key] for key in _keys(fact) if key in held)
        same = [was for was in stood if (was.s, was.o) == (fact.s, fact.o)]
        if fact.op is FactOp.END and not same:
            continue
        for was in stood if fact.op is FactOp.SET else same:
            for key in _keys(was):
                del held[key]
            if was not in same:
                found.append(replace(was, op=FactOp.END, at=fact.at, by=fact.by))
        if fact.op is FactOp.SET:
            held |= dict.fromkeys(_keys(fact), fact)
        found.append(fact)
    return tuple(found)


def _bare(facts: Iterable[Fact]) -> set[tuple[Identity, Identity]]:
    """The events that end a kingdom's capital on a day that gives it no other, each with the
    kingdom, from facts whose seats give way to one another (``_in_turn``)."""
    days: dict[Identity, dict[StandardDate, list[Fact]]] = {}
    for fact in facts:
        if fact.p is Predicate.CAPITAL_OF and fact.o is not None:
            days.setdefault(fact.o, {}).setdefault(fact.at, []).append(fact)
    return {(fact.by, kingdom) for kingdom, of_day in days.items() for found in of_day.values()
            if all(fact.op is FactOp.END for fact in found) for fact in found
            if fact.by is not None}


def _keys(seat: Fact) -> list[tuple[Predicate, Identity | None]]:
    return [(seat.p, thing) for thing in (
        (seat.s, seat.o) if seat.p is Predicate.CAPITAL_OF else (seat.s,))]


def fact_order(fact: Fact) -> tuple[object, ...]:
    """Facts by date, on one day an end before a set, so that what holds never depends on
    the order of the rows."""
    return (fact.at.sort_key(), fact.op is FactOp.SET, str(fact.s), fact.p.value, str(fact.o),
            str(fact.v))


def cut(centuries: Iterable[CenturyRows], present: StandardDate) -> tuple[CenturyRows, ...]:
    """The rows up to the present, without the names of what has not begun by then."""
    centuries = tuple(centuries)
    late = [rows for rows in centuries if rows.year >= present.year]
    ahead = {entity.id for rows in late for entity in rows.entities if entity.born > present}
    ahead |= {event.id for rows in late for event in rows.events if event.start > present}
    written = frozenset(map(str, ahead))
    return tuple(CenturyRows(
        rows.year, tuple(entity for entity in rows.entities if entity.id not in ahead),
        tuple(_without(event, ahead, written) for event in rows.events if event.id not in ahead),
        tuple(fact for fact in rows.facts if (rows.year < present.year or fact.at <= present)
              and ahead.isdisjoint((fact.s, fact.o)))) for rows in centuries)


def _without(event: Event, names: Set[Identity], written: Set[str]) -> Event:
    """An event without the participants, causes, targets and numbers among ``names``, which are
    ``written`` as numbers have them, nor the whole it is a part of."""
    def target(effect: Effect) -> Identity | None:
        return effect.target if isinstance(effect.target, Identity) else effect.target.at

    who = tuple(p for p in event.who if p.id not in names)
    causes = tuple(c for c in event.caused_by if c not in names)
    effects = tuple(e for e in event.effects if target(e) not in names)
    if any(isinstance(v, str) for e in effects for v in e.numbers.values()):
        effects = tuple(e if written.isdisjoint(map(str, e.numbers.values())) else replace(
            e, numbers={name: v for name, v in e.numbers.items() if str(v) not in written})
            for e in effects)
    part_of = None if event.part_of in names else event.part_of
    if (who, causes, effects, part_of) == (
            event.who, event.caused_by, event.effects, event.part_of):
        return event
    return replace(event, who=who, caused_by=causes, effects=effects, part_of=part_of)
