"""What the party is told of a thing on a day (LW-G3).

An account is a text with its day. It is made of the rows up to that day, by the cuts and the
pages the players' version is made of, as if the party had known the thing at the level asked
for; so it holds nothing of a later day. The formula of what the homes know has no part in it.

**What it names.** Whatever the facts and events of the thing name is named, but secrets: what
has a secrecy the players' version would keep back. A secret fact, or one that names something
secret, is left out; in an event something secret stands as its kind, "an order". An event kept
at rumour is told by its kind and day alone, and one that is hidden not at all. The thing itself
is told whatever its secrecy: the game master has named it.

**What it is made from.** Beside the rows that touch the thing the page writer gets the towns
near a place without one, by which it tells the place, and the size bands of towns, by which it
orders and cuts its lists.
"""

from collections.abc import Callable, Collection, Iterable, Mapping
from dataclasses import dataclass, replace
from functools import cached_property
from types import MappingProxyType

import numpy as np

from map_maker.history.domain.dates import StandardDate
from map_maker.history.domain.ids import EVENT_KIND, Cell, Identity
from map_maker.history.domain.knowledge import (
    PLACED,
    KnowledgeSettings,
    Level,
    event_end,
    event_rule,
    holds_at,
    opaque,
)
from map_maker.history.domain.names import NameRow
from map_maker.history.domain.record import (
    AGAIN,
    ENDS,
    EntityKind,
    Event,
    Fact,
    Place,
    Predicate,
)
from map_maker.history.domain.scenario import Scenario
from map_maker.history.domain.selectors import Point
from map_maker.history.domain.text import NameToken, parse_text, with_article, words
from map_maker.history.pipeline.knowledge import Record, Secrecies
from map_maker.history.pipeline.names import Names, renamings
from map_maker.history.pipeline.pages import (
    NEAR_KM,
    Book,
    CenturyRows,
    EntityPage,
    EventPage,
    Line,
)
from map_maker.history.pipeline.player import (
    LEFT_OUT,
    TOWN_BANDS,
    Moment,
    Selection,
    book_names,
    book_rows,
    player_names,
    player_rows,
    positions,
)
from map_maker.history.pipeline.telling import without_ends

_HOLDERS = frozenset({Predicate.BELONGS_TO, Predicate.HOLDS, Predicate.STAYS_IN,
                      Predicate.RULED_BY})
"""The facts by which an event is told in the calendar of a kingdom (``Book.calendar_of``)."""
_CELL_KM = 40.0  # a place shown as a rumour's cell lies no further from where it is


@dataclass(frozen=True, eq=False)
class DayOf:
    """The world of a campaign on a day: its rows up to it (``telling.tell``), the names then
    with all its renamings, the party's people as ``reader``, the people of a town by the
    snapshots of before, and the things whose text by the owner can be told."""

    date: StandardDate
    rows: tuple[CenturyRows, ...]
    names: Names
    reader: Identity
    size: Callable[[Identity], float]
    texts: Collection[Identity]
    scenario: Scenario
    settings: KnowledgeSettings
    radius_km: float
    names_seed: int
    pages_seed: int
    secret: bytes


@dataclass(frozen=True, eq=False)
class Sketch:
    """What there is to tell of a thing: its name that day, its page as a book holds it, in
    opaque identities (None: a book has no page of it), the owner's text without one, the
    things with a page, and the events of a stay there."""

    name: str
    kind: str
    level: Level
    page: EntityPage | EventPage | None
    own: str = ""
    pages: frozenset[Identity] = frozenset()
    there: tuple[Line, ...] = ()


def band_of(size: float) -> int:
    """The size band of a town, as the players' map has it."""
    return int(np.searchsorted(TOWN_BANDS, size, side="right"))


class Accounts:
    """What can be told of ``wanted`` things on a day. The rows are gone through once."""

    def __init__(self, day: DayOf, wanted: Iterable[Identity]) -> None:
        self._day = day
        told, running = without_ends(day.rows, day.date, day.scenario.calendar.days_per_year)
        self._running = running
        self._entities = {e.id: e for rows in told for e in rows.entities}
        self._events = {e.id: e for rows in told for e in rows.events}
        self._secrecies = Secrecies(Record(
            self._entities, {e.id: e for rows in day.rows for e in rows.events}, (), ()),
            day.scenario, day.settings, day.date)
        self._secrecy: dict[Identity, float] = {}
        asked = frozenset(wanted)
        # An event is told in the calendar of its first participant, else of its place.
        tellers = {thing for identity in asked if (event := self._events.get(identity)) is not None
                   for thing in (*(p.id for p in event.who[:1]), event.where.at,
                                 *self._towns_near([event.where]))}
        self._facts: dict[Identity, list[Fact]] = {identity: [] for identity in asked}
        self._touching: dict[Identity, dict[Identity, Event]] = {i: {} for i in asked}
        self._holders: list[Fact] = []
        named: list[Fact] = []
        for rows in told:
            for fact in rows.facts:
                for end in (fact.s, fact.o, fact.by):
                    if end is not None and end in asked:
                        self._facts[end].append(fact)
                        if fact.by is not None and fact.by != end:
                            self._touching[end][fact.by] = self._events[fact.by]
                if fact.p in _HOLDERS and (fact.s in tellers or fact.o in tellers):
                    self._holders.append(fact)
                if fact.p is Predicate.NAMED:
                    named.append(fact)
            for event in rows.events:
                for near in (*(p.id for p in event.who), event.where.at, event.part_of,
                             *event.caused_by, *(e.target if isinstance(e.target, Identity)
                                                 else e.target.at for e in event.effects)):
                    if near is not None and near in asked:
                        self._touching[near][event.id] = event
        self._names = day.names.with_history(renamings(
            fact for fact in named if not self._secret_fact(fact, fact.s)))

    # What may be named

    def _is(self, identity: Identity) -> float:
        """The secrecy of a thing or event."""
        if identity not in self._secrecy:
            event = self._events.get(identity)
            self._secrecy[identity] = self._secrecies.entity(identity) if event is None \
                else self._secrecies.event(event)
        return self._secrecy[identity]

    def _nameable(self, identity: Identity) -> bool:
        """Whether an account may name a thing: it has begun, or the scenario alone holds it,
        and it is no secret."""
        return (identity in self._entities or identity.kind in (
            EntityKind.PEOPLE, EntityKind.RACE, EntityKind.DEITY)) \
            and self._is(identity) < self._day.settings.rumour_from

    def _secret_fact(self, fact: Fact, about: Identity) -> bool:
        """Whether an account of a thing leaves a fact out."""
        return self._secrecies.fact(fact) >= self._day.settings.rumour_from or any(
            end is not None and end != about and not self._nameable(end)
            for end in (fact.s, fact.o))

    # What tells a place

    @cached_property
    def _towns(self) -> tuple[tuple[Identity, ...], np.ndarray[tuple[int, int],
                                                              np.dtype[np.float64]]]:
        towns = [e for e in self._entities.values() if e.kind is EntityKind.TOWN
                 and e.where.lon is not None and e.where.lat is not None]
        return tuple(town.id for town in towns), np.array(
            [_point(town.where).unit() for town in towns], dtype=np.float64).reshape(-1, 3)

    def _towns_near(self, places: Iterable[Place]) -> set[Identity]:
        """The towns by which places without a thing may be told, wherever in its cell a place
        is shown."""
        at = [_point(place).unit() for place in places
              if place.at is None and place.lon is not None]
        ids, points = self._towns
        if not at or not ids:
            return set()
        least = np.cos((NEAR_KM + _CELL_KM) / self._day.radius_km)
        near = (points @ np.array(at).T >= least).any(axis=1)
        return {ids[n] for n in np.flatnonzero(near).tolist()}

    @cached_property
    def _in_cell(self) -> Mapping[Cell, list[Identity]]:
        found: dict[Cell, list[Identity]] = {}
        for entity in self._entities.values():
            if entity.kind in PLACED and entity.where.cell is not None:
                found.setdefault(entity.where.cell, []).append(entity.id)
        return found

    # Accounts

    def of(self, identity: Identity, level: Level) -> Sketch:
        """A thing or an event of the day at a level."""
        if level is Level.RUMOUR and identity.kind != EVENT_KIND:
            return self._sketch(identity, level, (), ())
        if identity.kind == EVENT_KIND:
            event = self._events[identity]
            if level is not Level.DETAILED:
                return self._sketch(identity, level, (), ())
            causes = (self._events[i] for i in event.caused_by if i in self._events)
            return self._sketch(identity, level, (*causes, *self._touching[identity].values()), (
                (fact, level) for fact in self._facts[identity] if fact.by == identity))
        mine = self._open_facts(identity)
        if level is Level.DETAILED:
            return self._sketch(identity, level, self._touching[identity].values(),
                                ((fact, level) for fact in mine))
        return self._sketch(identity, level, self._ends(identity),
                            ((fact, level) for fact in holds_at(mine, self._day.date)))

    def stay(self, town: Identity, since: StandardDate) -> Sketch:
        """A town as the party saw it that was there from a day to this one: the town as it
        stands, and the events that began, ended or went on there in that time."""
        there = {event.id: event for event in self._touching[town].values() if (
            event.where.at == town or any(p.id == town for p in event.who)) and (
            event.id in self._running or event_end(
                event, self._day.scenario.calendar.days_per_year) >= since)}
        mine = self._open_facts(town)
        seen = [fact for fact in mine if fact.by in there]
        held = [fact for fact in holds_at(mine, self._day.date) if fact.by not in there]
        found = self._sketch(town, Level.KNOWN, (*self._ends(town), *there.values()), (
            *((fact, Level.KNOWN) for fact in held), *((fact, Level.DETAILED) for fact in seen)))
        assert isinstance(found.page, EntityPage)
        ids = {opaque(identity, self._day.secret) for identity in there}
        return replace(found, there=tuple(
            line for line in found.page.timeline if line.event.id in ids))

    def _open_facts(self, identity: Identity) -> list[Fact]:
        return [fact for fact in self._facts[identity] if not self._secret_fact(fact, identity)]

    def _ends(self, identity: Identity) -> list[Event]:
        """The events that ended a thing or took it back, by which its page dates its end."""
        return [event for event in self._touching[identity].values()
                if event.kind in ENDS | AGAIN and event.who and event.who[0].id == identity]

    def _sketch(self, me: Identity, level: Level, events: Iterable[Event],
                facts: Iterable[tuple[Fact, Level]]) -> Sketch:
        day, settings = self._day, self._day.settings
        levels = {me: level}
        veiled: set[Identity] = set()
        queue = [event for event in events if event.id != me]
        if (own := self._events.get(me)) is not None and level is Level.DETAILED \
                and own.part_of in self._events:
            queue.append(self._events[own.part_of])
        for event in queue:  # it grows by the wars that events are parts of
            secrecy = self._is(event.id)
            if event.id in levels or secrecy >= settings.unknown_from:
                continue
            levels[event.id] = Level.DETAILED
            if secrecy >= settings.rumour_from:
                veiled.add(event.id)
            elif event.part_of in self._events:
                queue.append(self._events[event.part_of])
        shown = [self._events[i] for i in levels if i in self._events and i not in veiled]
        rows = [(fact if fact.by in levels and fact.by not in veiled
                 else replace(fact, by=None), of) for fact, of in facts]
        if own is not None:
            rows += [(fact, Level.KNOWN) for fact in holds_at(
                [f for f in self._holders if not self._secret_fact(f, me)], day.date)
                if fact.by != me or level is not Level.DETAILED]

        # The things they name, those that tell their places, and those at the same places.
        named = {end for fact, _ in rows for end in (fact.s, fact.o) if end is not None}
        places = [event.where for event in shown]
        for event in shown:
            named.update(p.id for p in event.who)
        if own is not None:
            for effect in own.effects:
                named.update(_named_in(effect.numbers.values()))
                if isinstance(effect.target, Identity):
                    named.add(effect.target)
                else:
                    places.append(effect.target)
        elif me in self._entities:
            places.append(self._entities[me].where)
        for row in day.scenario.text:
            if row.id == me and row.players:
                named.update(part.id for part in parse_text(row.text)
                             if isinstance(part, NameToken))
        named.update(place.at for place in places if place.at is not None)
        named |= self._towns_near(places)
        for place in places:
            if place.at is None and place.cell is not None:
                named.update(self._in_cell.get(place.cell, ()))
        levels.update((thing, Level.KNOWN) for thing in sorted(named, key=str)
                      if thing not in levels and thing.kind != EVENT_KIND
                      and self._nameable(thing))
        return self._write(me, levels, veiled, [
            (fact, of) for fact, of in rows
            if fact.p not in LEFT_OUT and fact.s in levels and (
                fact.o is None or fact.o in levels)])

    def _write(self, me: Identity, levels: Mapping[Identity, Level], veiled: Collection[Identity],
               facts: Iterable[tuple[Fact, Level]]) -> Sketch:
        """The page of ``me`` in a book of the rows at ``levels`` and nothing else."""
        day, scenario = self._day, self._day.scenario
        scenario = replace(scenario, text=tuple(
            row for row in scenario.text if row.id in day.texts and row.id == me))
        ids = MappingProxyType({identity: opaque(identity, day.secret) for identity in levels})
        selection = Selection(MappingProxyType(dict(levels)), tuple(facts), ids, frozenset())
        record = Record({i: self._entities[i] for i in levels if i in self._entities},
                        {i: self._events[i] for i in levels if i in self._events}, (), ())
        shown = player_names(selection, self._names, scenario, day.reader, day.date.year)
        rows = player_rows(selection, Moment(day.date, self._events, self._running), record,
                           scenario, shown, positions(selection, record))
        # An event told by its kind and day alone has these for its title and its text.
        hidden = {ids[event]: with_article(words(self._events[event].kind)) for event in veiled}
        name_rows = (*(row for row in book_names(shown, rows) if row.id not in hidden),
                     *(NameRow(event, kind[0].upper() + kind[1:])
                       for event, kind in hidden.items()))
        texts = {ids[i]: text for i, text in rows.texts.items()} | dict.fromkeys(hidden, "")
        centuries = [CenturyRows(year, tuple(e), tuple(v), tuple(f))
                     for year, e, v, f in book_rows(rows)]
        name, own = shown.shown.get(ids[me], ""), texts.get(ids[me], "")
        page: EntityPage | EventPage | None = None
        pages: frozenset[Identity] = frozenset()
        if centuries:
            calendars = scenario.calendar.by_user
            book = Book(centuries, Names({}, (), day.names_seed, day.radius_km,
                                         overrides=name_rows),
                        named=(row.id for row in name_rows), texts=texts, seed=day.pages_seed,
                        days_per_year=scenario.calendar.days_per_year, radius_km=day.radius_km,
                        importance={ids[i]: self._weight(i) for i in levels},
                        calendars={ids[i]: calendars[i] for i in levels if i in calendars},
                        year=day.date.year,
                        running=[ids[i] for i in levels if i in self._running])
            pages = book.pages
            if ids[me] in pages:
                page = book.event_page(ids[me]) if me.kind == EVENT_KIND \
                    else book.entity_page(ids[me])
                name = page.title if isinstance(page, EventPage) else page.name
        kind = self._events[me].kind if me in self._events else me.kind
        return Sketch(name, words(kind), levels[me], page, own, pages)

    def _weight(self, identity: Identity) -> float:
        """How much a thing or an event matters among others on a page."""
        event = self._events.get(identity)
        if event is not None:
            return 1.0 + event_rule(event.kind, self._day.settings)[1]
        return band_of(self._day.size(identity)) / 10 if identity.kind == EntityKind.TOWN else 0.0


def _point(place: Place) -> Point:
    assert place.lon is not None and place.lat is not None
    return Point(place.lon, place.lat)


def _named_in(values: Iterable[object]) -> Iterable[Identity]:
    """The things that numbers of an effect name."""
    for value in values:
        if isinstance(value, str):
            try:
                identity = Identity.parse(value)
            except ValueError:
                continue
            if identity.kind in tuple(EntityKind):
                yield identity


def resident_words(name: str, year: int, born: int, trade: str, family: str, town: str) -> str:
    """What there is to tell of a resident: age, trade, town and family."""
    age = year - born
    old = "less than a year" if age < 1 else "1 year" if age == 1 else f"{age} years"
    return (f"{name} is {with_article(words(trade))} in {town}, {old} old, of the family "
            f"{family}.")
