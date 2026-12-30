"""What the pages of a history build say (ADR-0158, ADR-0165; LW-C2).

Pages are drawn from the record at the page's date, the year of the build's last
century, for the game master: names are those the people that named a thing uses then.

- **An entity** has an opening sentence and a sentence for each fact that holds then, or
  the owner's text in their place; its facts as a box of values; and as a timeline the
  events it takes part in whose importance is at least a bound: as a participant, at its
  place, as the target of an effect, or as the subject or object of a fact the event set
  or ended.
- **An event** has its sentence or the owner's text, a title, its participants by role,
  its causes, its effects and the facts it changed in words, the events it led to and
  the events it is made of.

Lists are bounded so that a page costs the rows it shows, never the whole record
(LW-C5), by an importance the Book is given: for the game master that of the knowledge
formula at the page's date (a town by its people, a kingdom by the people of its land, an
event by its table row), for the players a weight of what their export holds. A row of a
box names at most ``MAX_LISTED`` things, the greatest: of the highest importance, then
with the most events, then by identity; all of them go to a list page. A timeline holds
at most ``MAX_TIMELINE`` events, the most important: those that begin or end the thing,
then the others of which it is the first participant, then those it takes part in
otherwise, then those that only changed a fact about it, each by importance and then
identity; the others are counted by century, and every event of the timeline goes to a
list page. A line of a timeline tells at most ``MAX_CHANGES`` of the changes
its event made to the thing, those to or by the greatest things, and counts the rest. An
event's page tells at most ``MAX_EFFECTS`` effects and changes, those on a place first,
then on the greatest things; all of them go to a list page. A page's content depends on
the record alone, never on which other pages are written.

Text holds identities and is resolved here into spans: words, names and references to
things that may have a page. Links are the adapter's. Until a rule records which people
named a thing, every generated thing is named by the scenario's first people, the
reference people.

Every date of a page is the standard date, followed in brackets by the date in the
local calendar of the page's thing where one applies (ADR-0160): its kingdom's, else its
people's, else none. Index pages and front matter show standard dates only.
"""

from collections import Counter
from collections.abc import Callable, Collection, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from math import cos, pi, radians, sin
from types import MappingProxyType
from typing import cast

import numpy as np
from scipy.spatial import KDTree  # pyright: ignore[reportMissingTypeStubs]

from map_maker.history.domain.calendars import LocalCalendar, local_text
from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.knowledge import date_plus
from map_maker.history.domain.record import (
    AGAIN,
    ENDS,
    EVENT_KIND,
    Effect,
    Entity,
    EntityKind,
    Event,
    EventKind,
    Fact,
    FactOp,
    Lever,
    Origin,
    Place,
    Predicate,
)
from map_maker.history.domain.scenario import Scenario
from map_maker.history.domain.selectors import Point
from map_maker.history.domain.text import (
    CHANGE,
    EFFECTS,
    ENTITY_SENTENCES,
    EVENT_SENTENCES,
    EVENT_TITLES,
    KIND_PLURALS,
    OBJECT_LABELS,
    PRESENT,
    PRESENT_ABOUT,
    RUNNING_SENTENCES,
    RUNNING_TITLES,
    STATE_WORDS,
    STRONGHOLD_GUARDS,
    SUBJECT_LABELS,
    UNDER_WAY,
    DateToken,
    Filling,
    TextError,
    Tiers,
    area_text,
    choose,
    date_words,
    duration_words,
    harm_words,
    listed,
    number_words,
    parse_text,
    place_phrase,
    point_text,
    short_date,
    tiers_of,
    whole_century,
    with_article,
    words,
)
from map_maker.history.pipeline.names import Named, Names, renamings

MAX_LISTED = 20  # things one row of a box names; the rest are on a list page
MAX_TIMELINE = 50  # events of a timeline; the rest are counted by century
MAX_EFFECTS = 50  # effects an event's page tells; all of them are on a list page
MAX_CHANGES = 5  # changes to a thing a line of its timeline tells; the rest are counted
MAX_NAMED = 5  # things a sentence names; more are counted
NEAR_KM = 100.0  # a place that names no entity is told by a town this near
_DAYS = 1_000_000  # more than a year has: a year and a day as one number
BEGINS = frozenset({EventKind.FOUNDED, EventKind.KINGDOM_BEGAN, EventKind.HOUSE_BEGAN,
                    EventKind.LEAGUE_FORMED, EventKind.FAITH_FOUNDED})
"""Events that begin their first participant."""

# Sentence numbers of a row, which the choice of a variant hashes with its identity.
_OPENING, _PRESENT, _ABOUT, _EVENT, _EFFECT, _CHANGE, _TITLE = 0, 1000, 1500, 0, 2000, 3000, 4000
_PREDICATES = tuple(Predicate)
_ENTITY_KINDS = frozenset(kind.value for kind in EntityKind)


class PageError(ValueError):
    """A row whose page cannot be written: a token that does not resolve, or a row that
    names a thing the build does not hold."""


# What a page holds


@dataclass(frozen=True)
class Name:
    """A name or a value shown as it is, without a link."""

    text: str


@dataclass(frozen=True)
class Ref:
    """The name of a thing that may have a page."""

    id: Identity
    name: str


type Span = str | Name | Ref
"""Words of a template or the owner's text (Markdown), a name, or a reference."""
type Rich = tuple[Span, ...]


@dataclass(frozen=True)
class BoxRow:
    """A row of a page's box: a label and its values; ``more`` values were left out, all
    of them on the page's list ``listed`` (a predicate's value) when it names one."""

    label: str
    values: tuple[Rich, ...]
    more: int = 0
    listed: str | None = None


@dataclass(frozen=True)
class ThingList:
    """Every thing of a row of a box, by name, for the list page ``key`` of a page."""

    key: str
    label: str
    things: tuple[Ref, ...]


@dataclass(frozen=True)
class Line:
    """An event in a list: its title, its date for lists and, in a timeline, its text."""

    event: Ref
    date: str
    start: StandardDate
    text: Rich = ()


@dataclass(frozen=True)
class EntityPage:
    id: Identity
    kind: str
    name: str
    born: StandardDate
    ended: StandardDate | None
    century: int  # the century folder of its row
    text: Rich
    box: tuple[BoxRow, ...]
    timeline: tuple[Line, ...]
    more: tuple[tuple[int, int], ...] = ()  # events left out of the timeline: century, count
    lists: tuple[ThingList, ...] = ()
    every_event: tuple[tuple[int, Line], ...] = ()  # the whole timeline by date, when cut


@dataclass(frozen=True)
class EventPage:
    id: Identity
    kind: str
    title: str
    start: StandardDate
    end: StandardDate | None
    century: int
    text: Rich
    box: tuple[BoxRow, ...]
    participants: tuple[tuple[str, Ref], ...]  # role in words, participant
    causes: tuple[Line, ...]
    effects: tuple[Rich, ...]
    led_to: tuple[Line, ...]
    parts: tuple[Line, ...]
    more_effects: int = 0  # effects left out of ``effects``
    every_effect: tuple[Rich, ...] = ()  # all of them, for its list page, when some are


@dataclass(frozen=True)
class CenturyRows:
    """The record's rows of one century folder."""

    year: int
    entities: tuple[Entity, ...]
    events: tuple[Event, ...]
    facts: tuple[Fact, ...]


# Names


def naming(scenario: Scenario, entities: Iterable[Entity], facts: Iterable[Fact], seed: int,
           radius_km: float, *, renamed: bool = False) -> Names:
    """The names of the record's entities and the scenario's peoples, races, faiths,
    deities and entities, with the owner's name rows and, when ``renamed``, the names its
    ``named`` facts give inside history (``renamings``). ``seed`` is the names stage seed.

    The people that named a generated thing is the reference people (the scenario's
    first); a race is named by its first people; a person's family is the family its
    ``member_of`` fact names."""
    peoples = [(race, people) for race in scenario.races for people in race.peoples]
    if not peoples:
        raise PageError("The scenario has no people to name the history's things.")
    reference = peoples[0][1].id
    sets = {sounds.id: sounds for sounds in scenario.sounds}
    sounds = {people.id: sets[people.sounds] for _, people in peoples
              if people.sounds is not None}
    families: dict[Identity, Identity] = {}
    named_facts: list[Fact] = []
    for fact in facts:
        if fact.p is Predicate.MEMBER_OF and fact.op is FactOp.SET \
                and fact.o is not None and fact.o.kind == EntityKind.FAMILY:
            families[fact.s] = fact.o
        elif renamed and fact.p is Predicate.NAMED:
            named_facts.append(fact)
    named: dict[Identity, Named] = {}

    def add(entry: Named) -> None:
        named.setdefault(entry.id, entry)

    for entity in entities:
        where = entity.where
        point = None if where.lon is None or where.lat is None else Point(where.lon, where.lat)
        family = families.get(entity.id) if entity.kind is EntityKind.PERSON else None
        add(Named(entity.id, reference, entity.born.year, point, family=family))
    for race, people in peoples:
        add(Named(people.id, people.id, 0))
        add(Named(race.id, race.peoples[0].id, 0))
    for faith in scenario.faiths:
        add(Named(faith.id, reference, faith.founded, faith.place))
    for deity in scenario.deities:
        add(Named(deity.id, reference, 0))
    for authored in scenario.entities:
        add(Named(authored.id, reference, 0 if authored.born is None else authored.born.year))
    return Names(sounds, named.values(), seed, radius_km, overrides=scenario.names,
                 history=renamings(named_facts))


# Helpers


def end_of(event: Event, days_per_year: int) -> StandardDate | None:
    """The first day after an event, as its page and the search index tell it; None for an
    event without a length."""
    return None if event.lasts is None else date_plus(event.start, event.lasts, days_per_year)


class NearTowns:
    """The towns with a place, to tell a place that names no entity by the nearest town
    begun by its date within ``NEAR_KM`` (by its year, where one of the two has no day): the
    first by year and identity of two as near.
    Only the towns within the distance are looked at, so the cost does not grow with the
    record; towns may be added as a record is read."""

    def __init__(self, radius_km: float) -> None:
        self._angle = NEAR_KM / radius_km
        self._chord = 2 * sin(self._angle / 2) * (1 + 1e-9)  # a little more, then the angle
        self._added: list[tuple[int, str, Identity, tuple[float, float, float], int]] = []
        self._ids: tuple[Identity, ...] = ()
        self._number: dict[Identity, int] = {}
        self._tree: KDTree | None = None
        self._points = np.zeros((0, 3), dtype=np.float64)
        self._born = np.zeros(0, dtype=np.int64)

    def add(self, entity: Entity) -> None:
        if entity.kind is EntityKind.TOWN and entity.where.lon is not None \
                and entity.where.lat is not None:
            self._added.append((entity.born.year, str(entity.id), entity.id,
                                _unit(entity.where),
                                entity.born.year * _DAYS + (entity.born.day or 0)))
            self._tree = None

    def near(self, place: Place, date: StandardDate, other_than: Collection[Identity] = ()
             ) -> Identity | None:
        """The town that tells ``place`` at a date, none of ``other_than``."""
        if place.at is not None or place.lon is None or place.lat is None or not self._added:
            return None
        if self._tree is None:  # the towns in the order of year and identity
            self._added.sort(key=lambda town: town[:2])
            self._ids = tuple(town[2] for town in self._added)
            self._number = {identity: n for n, identity in enumerate(self._ids)}
            self._born = np.array([town[4] for town in self._added], dtype=np.int64)
            self._points = np.array([town[3] for town in self._added],
                                    dtype=np.float64).reshape(-1, 3)
            self._tree = KDTree(self._points)
        here = np.array(_unit(place))
        skip = {self._number.get(town) for town in other_than}
        ball = cast(list[int], self._tree.query_ball_point(  # pyright: ignore[reportUnknownMemberType]
            here, self._chord))
        by = date.year * _DAYS + (_DAYS - 1 if date.day is None else date.day)
        found = sorted(n for n in ball if self._born[n] <= by and n not in skip)
        if not found:
            return None
        dots = self._points[found] @ here
        best = int(np.argmax(dots))  # the first of the best in the order of year and identity
        if np.arccos(min(1.0, float(dots[best]))) > self._angle:
            return None
        return self._ids[found[best]]


def event_values(event: Event, near: Identity | None, guards: Mapping[Identity, str]
                 ) -> dict[str, Filling]:
    """The values an event's templates read: its participants by role; what the first
    stronghold among them guards (``guards`` by stronghold); what a ward turned away;
    everyone; its place and area, told by the town ``near`` when they name no entity; its
    dates and length; the war it is part of."""
    values: dict[str, Filling] = {}
    roles: dict[str, list[Identity]] = {}
    for participant in event.who:
        members = roles.setdefault(participant.role, [])
        if participant.id not in members:
            members.append(participant.id)
    values.update({role: tuple(ids) for role, ids in roles.items()})
    for stronghold in roles.get("stronghold", ())[:1]:
        if stronghold in guards:
            values["guards"] = guards[stronghold]
    if event.kind is EventKind.SPARED and (harms := ", ".join(
            h for e in event.effects if e.lever is Lever.PROTECT
            and isinstance(h := e.numbers.get("harms"), str))):
        values["harms"] = harm_words(harms)  # what a ward turned away
    everyone = tuple(dict.fromkeys(p.id for p in event.who))
    generic: dict[str, Filling] = {"date:start": str(DateToken("start"))}
    if everyone:
        generic["all"] = everyone
    if (place := place_phrase(event.where, near)) is not None:
        generic["place"] = place
    if (area := area_text(event.where, near)) is not None:
        generic["area"] = area
    if event.lasts is not None:
        generic["date:end"] = str(DateToken("end"))
        generic["lasts"] = duration_words(event.lasts)
    if event.part_of is not None:
        generic["war"] = (event.part_of,)
    for key, value in generic.items():
        values.setdefault(key, value)
    return values


def stronghold_guards(entity: Entity) -> str | None:
    """What a stronghold guards in words, from its sub-kind; None for anything else."""
    kind = entity.attrs.get("sub_kind") if entity.kind is EntityKind.STRONGHOLD else None
    return STRONGHOLD_GUARDS[kind] if isinstance(kind, str) and kind in STRONGHOLD_GUARDS \
        else None


def event_title(event: Event, values: Mapping[str, Filling], seed: int,
                name: Callable[[Identity], str], *, running: bool = False) -> str:
    """An event's title, as its page and the search index show it: the variant its
    identity draws from its kind's titles, with ``name`` giving the names. That of an event
    still ``running`` does not tell how it ends."""
    titles = RUNNING_TITLES if running and event.kind in RUNNING_TITLES else EVENT_TITLES
    text = choose(titles[event.kind], values, event.id, _TITLE, seed).fill(values)
    out: list[str] = []
    for part in parse_text(text[:1].upper() + text[1:]):
        if isinstance(part, str):
            out.append(part)
        elif isinstance(part, DateToken):
            raise PageError(f"{event.id}: a title names a date ({part}).")
        else:
            out.append(name(part.id))
    return "".join(out)


def when(date: StandardDate, calendar: LocalCalendar | None) -> str:
    """A date in words, with the local date in brackets where a calendar applies:
    ``on day 187 of 1340 (Second, 3 Thaw 929 AR)``. A whole century has none."""
    shown = date_words(date)
    if calendar is None or whole_century(date):
        return shown
    return f"{shown} ({local_text(date, calendar)})"


def short_when(date: StandardDate, calendar: LocalCalendar | None) -> str:
    """A date for lists, with the local date in brackets where a calendar applies:
    ``1340, day 187 (3 Thaw 929 AR)``."""
    shown = short_date(date)
    if calendar is None or whole_century(date):
        return shown
    return f"{shown} ({local_text(date, calendar, with_week_day=False)})"


def _identity_value(value: object) -> Identity | None:
    """A lever's number that names a thing: a string ``kind-key`` of a known kind."""
    if not isinstance(value, str):
        return None
    try:
        identity = Identity.parse(value)
    except ValueError:
        return None
    return identity if identity.kind in _ENTITY_KINDS or identity.kind == EVENT_KIND else None


def _target(effect: Effect) -> Identity | None:
    if isinstance(effect.target, Identity):
        return effect.target
    return effect.target.at


def _state_words(fact: Fact) -> str:
    if not isinstance(fact.v, str) or fact.v not in STATE_WORDS:
        raise PageError(f"A state fact on {fact.s} has the value {fact.v!r}, not one of "
                        f"{sorted(STATE_WORDS)}.")
    return STATE_WORDS[fact.v]


def _value_text(fact: Fact) -> str:
    """A fact's value as text: a state in words, a name as its pattern."""
    if fact.p is Predicate.STATE:
        return _state_words(fact)
    if fact.v is None:
        raise PageError(f"A fact on {fact.s} {fact.p} has no value.")
    if isinstance(fact.v, str):
        parse_text(fact.v)
        return fact.v
    return number_words(fact.p.value, fact.v)


def _role(role: str) -> str:
    return words(role).capitalize()


def _unit(place: Place) -> tuple[float, float, float]:
    if place.lon is None or place.lat is None:
        raise ValueError("A place without a position has no direction.")
    return _unit_of(place.lon, place.lat)


def _unit_of(lon: float, lat: float) -> tuple[float, float, float]:
    phi, lam = radians(lat), radians(lon)
    return cos(phi) * cos(lam), cos(phi) * sin(lam), sin(phi)


def _counted(identities: Sequence[Identity]) -> str:
    """How many things of each kind: ``3 towns and 1 stronghold``."""
    counts = Counter(identity.kind for identity in identities)
    parts: list[str] = []
    for kind, count in sorted(counts.items()):
        plural = KIND_PLURALS[EntityKind(kind)].lower() if kind in _ENTITY_KINDS else f"{kind}s"
        parts.append(f"{count:,} {words(kind) if count == 1 else plural}")
    return listed(tuple(parts))


class _Holding:
    """The facts that hold at the end of the record, by subject and by object."""

    def __init__(self, facts: Iterable[Fact]) -> None:
        held: dict[tuple[Identity, Predicate], dict[object, Fact]] = {}
        for fact in sorted(facts, key=lambda f: f.at.sort_key()):  # stable: file order
            key = fact.o if fact.o is not None else fact.v
            now = held.setdefault((fact.s, fact.p), {})
            if fact.op is FactOp.SET:
                if fact.p.single:
                    now.clear()
                now[key] = fact
            else:
                now.pop(key, None)
        self.of: dict[Identity, dict[Predicate, list[Fact]]] = {}
        self.about: dict[Identity, dict[Predicate, list[Fact]]] = {}
        for (subject, predicate), now in held.items():
            for fact in now.values():
                self.of.setdefault(subject, {}).setdefault(predicate, []).append(fact)
                if fact.o is not None:
                    self.about.setdefault(fact.o, {}).setdefault(predicate, []).append(fact)


# The book


class Book:
    """The pages of a record: one per entity and per event.

    ``names`` looks names up, ``named`` lists the identities with name rows (an event
    without one is called by its title), ``texts`` holds the owner's text by row,
    ``seed`` is the pages stage seed, ``radius_km`` the planet's radius,
    ``importance`` the weight of each row by which lists are cut (a row it does not name
    weighs 0), ``least_importance`` the least weight of an event in a timeline,
    ``calendars`` the local calendar of each people and kingdom that has one, ``year``
    the page's date (default: the year of the last century) and ``running`` the events that
    are not over at it, which are told without their end.
    """

    def __init__(self, centuries: Sequence[CenturyRows], names: Names, *,
                 named: Iterable[Identity], texts: Mapping[Identity, str], seed: int,
                 days_per_year: int, radius_km: float,
                 importance: Mapping[Identity, float] | None = None,
                 least_importance: float = 0.0,
                 calendars: Mapping[Identity, LocalCalendar] | None = None,
                 year: int | None = None, running: Collection[Identity] = ()) -> None:
        if not centuries:
            raise PageError("A record without centuries has no pages.")
        if days_per_year < 1 or not radius_km > 0 or not 0 <= least_importance <= 1:
            raise ValueError("A year has days, a planet a radius, and an importance lies "
                             "from 0 to 1.")
        self.year = centuries[-1].year if year is None else year
        self._names = names
        self._running = frozenset(running)
        self._named = frozenset(named)
        self._seed = seed
        self._days = days_per_year
        self._least = least_importance
        self._importance: Mapping[Identity, float] = importance or {}
        self._calendars = MappingProxyType(dict(calendars or {}))
        for user, calendar in self._calendars.items():
            if calendar.days_per_year != days_per_year:
                raise ValueError(f"The calendar of {user} has {calendar.days_per_year} days, "
                                 f"not {days_per_year}.")
        self._entities: dict[Identity, tuple[Entity, int]] = {}
        self._events: dict[Identity, tuple[Event, int]] = {}
        facts: list[Fact] = []
        for century in centuries:
            for entity in century.entities:
                if entity.id in self._entities:
                    raise PageError(f"{entity.id} has two rows in the record.")
                self._entities[entity.id] = (entity, century.year)
            for event in century.events:
                if event.id in self._events:
                    raise PageError(f"{event.id} has two rows in the record.")
                self._events[event.id] = (event, century.year)
            facts += century.facts
        self.pages = frozenset((*self._entities, *self._events))
        self._towns = NearTowns(radius_km)
        self._guards: dict[Identity, str] = {}
        for entity, _ in self._entities.values():
            self._towns.add(entity)
            if (guards := stronghold_guards(entity)) is not None:
                self._guards[entity.id] = guards
        self._radius_km = radius_km
        for identity, text in texts.items():
            try:
                parse_text(text)
            except TextError as error:
                raise PageError(f"The owner's text of {identity}: {error}") from None
        self._texts = MappingProxyType(dict(texts))
        self.unused_texts = tuple(sorted((i for i in texts if i not in self.pages), key=str))
        self._holding = _Holding(facts)
        self._changed: dict[Identity, list[Fact]] = {}
        touches: dict[Identity, set[Identity]] = {}
        for fact in facts:
            if fact.by is None:
                continue
            if fact.by not in self._events:
                raise PageError(f"A fact on {fact.s} {fact.p} names {fact.by}, which is not "
                                "an event of the record.")
            self._changed.setdefault(fact.by, []).append(fact)
            touches.setdefault(fact.s, set()).add(fact.by)
            if fact.o is not None:
                touches.setdefault(fact.o, set()).add(fact.by)
        self._led_to: dict[Identity, list[Identity]] = {}
        self._parts: dict[Identity, list[Identity]] = {}
        for event, _ in self._events.values():
            for cause in event.caused_by:
                self._known_event(cause, event.id)
                self._led_to.setdefault(cause, []).append(event.id)
            if event.part_of is not None:
                self._known_event(event.part_of, event.id)
                self._parts.setdefault(event.part_of, []).append(event.id)
            near = {p.id for p in event.who}
            near |= {target for effect in event.effects
                     if (target := _target(effect)) is not None}
            if event.where.at is not None:
                near.add(event.where.at)
            for identity in near:
                touches.setdefault(identity, set()).add(event.id)
        self._touches = touches
        self._name_cache: dict[Identity, str] = {}
        self._text_cache: dict[tuple[Identity, LocalCalendar | None], Rich] = {}

    def _known_event(self, identity: Identity, by: Identity) -> None:
        if identity not in self._events:
            raise PageError(f"{by} names {identity}, which is not an event of the record.")

    def _near(self, place: Place, date: StandardDate, other_than: Identity | None = None
              ) -> Identity | None:
        """The town that tells a place that names no entity (``NearTowns``)."""
        return self._towns.near(place, date, () if other_than is None else (other_than,))

    def position(self, identity: Identity) -> tuple[float, float] | None:
        """Where a row stands, in degrees: its own position, else that of the entity it is
        placed at; None for a row without a place."""
        found = self._entities.get(identity) or self._events.get(identity)
        if found is None:
            return None
        where = found[0].where
        if where.lon is not None and where.lat is not None:
            return where.lon, where.lat
        at = self._entities.get(where.at) if where.at is not None else None
        if at is None or at[0].where.lon is None or at[0].where.lat is None:
            return None
        return at[0].where.lon, at[0].where.lat

    def within(self, lon: float, lat: float, km: float) -> frozenset[Identity]:
        """The rows that stand within ``km`` of a place (see ``position``)."""
        if not km > 0:
            raise ValueError(f"A distance is positive, not {km}.")
        placed = [(identity, point) for identity in self.pages
                  if (point := self.position(identity)) is not None]
        if not placed:
            return frozenset()
        xyz = np.array([_unit_of(*point) for _, point in placed], dtype=np.float64)
        near = xyz @ np.array(_unit_of(lon, lat)) >= cos(min(km / self._radius_km, pi))
        return frozenset(identity for (identity, _), inside in zip(placed, near, strict=True)
                         if inside)

    def of_kind(self, kind: str) -> frozenset[Identity]:
        """The rows of an entity kind, of an event kind, or every event (``event``)."""
        if kind == EVENT_KIND:
            return frozenset(self._events)
        if kind in _ENTITY_KINDS:
            return frozenset(i for i in self._entities if i.kind == kind)
        return frozenset(i for i, (event, _) in self._events.items() if event.kind == kind)

    # Calendars

    def _kingdoms(self, identity: Identity) -> list[Identity]:
        """The kingdoms of a thing at the page's date: itself; the kingdom it belongs to;
        the kingdoms it rules or whose throne it holds; the kingdom of the town it stays
        in. Each group in the order of identities."""
        if identity.kind == EntityKind.KINGDOM:
            return [identity]
        held = self._holding.of.get(identity, {})

        def kingdoms(facts: Iterable[Fact], subject: bool = False) -> list[Identity]:
            found = (fact.s if subject else fact.o for fact in facts)
            return sorted({i for i in found if i is not None and i.kind == EntityKind.KINGDOM},
                          key=str)

        found = kingdoms(held.get(Predicate.BELONGS_TO, ()))
        found += kingdoms(self._holding.about.get(identity, {}).get(Predicate.RULED_BY, ()),
                          subject=True)
        found += kingdoms(held.get(Predicate.HOLDS, ()))
        for fact in held.get(Predicate.STAYS_IN, ()):
            if fact.o is not None:
                found += kingdoms(self._holding.of.get(fact.o, {}).get(Predicate.BELONGS_TO, ()))
        return list(dict.fromkeys(found))

    def calendar_of(self, identity: Identity) -> LocalCalendar | None:
        """The calendar of a page about a thing: its kingdom's, else that of its people
        (a people itself, or the people that named it), else none. An event is told in
        the calendar of its first participant, else of the thing at its place, else of
        the town it is told by."""
        if identity.kind == EVENT_KIND:
            if identity not in self._events:
                return None
            event = self._events[identity][0]
            thing = event.who[0].id if event.who else event.where.at
            if thing is None:
                thing = self._near(event.where, event.start)
            if thing is None or thing.kind == EVENT_KIND:
                return None
            identity = thing
        for kingdom in self._kingdoms(identity):
            if kingdom in self._calendars:
                return self._calendars[kingdom]
        people = (identity if identity.kind == EntityKind.PEOPLE
                  else self._names.people_of(identity))
        return None if people is None else self._calendars.get(people)

    # Names and text

    def name(self, identity: Identity, row: Identity | None = None) -> str:
        """The name of a thing at the page's date; an event without a name row is called
        by its title."""
        if identity in self._name_cache:
            return self._name_cache[identity]
        if identity.kind == EVENT_KIND and identity not in self._named:
            if identity not in self._events:
                raise PageError(f"{row or identity}: {identity} is not an event of the record.")
            found = self._title(self._events[identity][0])
        else:
            try:
                found = self._names.lookup(identity, None, self.year)
            except LookupError as error:
                raise PageError(f"{row or identity}: {identity} has no name; it is in neither "
                                f"the record nor the scenario ({error})") from None
        self._name_cache[identity] = found
        return found

    def _rich(self, text: str, dates: Mapping[str, StandardDate], row: Identity,
              calendar: LocalCalendar | None = None) -> Rich:
        """A text's tokens resolved into spans; dates also in ``calendar``."""
        spans: list[Span] = []
        for part in parse_text(text):
            if isinstance(part, str):
                spans.append(part)
            elif isinstance(part, DateToken):
                if part.name not in dates:
                    raise PageError(f"{row}: {part} names no date of this row.")
                spans.append(when(dates[part.name], calendar))
            elif part.plain:
                spans.append(Name(self.name(part.id, row)))
            else:
                spans.append(Ref(part.id, self.name(part.id, row)))
        return tuple(spans)

    def _plain(self, text: str, row: Identity) -> str:
        return "".join(span if isinstance(span, str) else span.text if isinstance(span, Name)
                       else span.name for span in self._rich(text, {}, row))

    def _sentence(self, tiers: Tiers, values: Mapping[str, Filling], row: Identity,
                  number: int) -> str:
        text = choose(tiers, values, row, number, self._seed).fill(values)
        return text[:1].upper() + text[1:]  # a sentence may begin with a value's words

    def _ref(self, identity: Identity, row: Identity) -> Ref:
        return Ref(identity, self.name(identity, row))

    # Events

    def _event_values(self, event: Event) -> dict[str, Filling]:
        return event_values(event, self._near(event.where, event.start), self._guards)

    def _event_dates(self, event: Event) -> dict[str, StandardDate]:
        dates = {"start": event.start}
        if (end := end_of(event, self._days)) is not None:
            dates["end"] = end
        return dates

    def _title(self, event: Event) -> str:
        return event_title(event, self._event_values(event), self._seed,
                           lambda identity: self.name(identity, event.id),
                           running=event.id in self._running)

    def event_text(self, identity: Identity, calendar: LocalCalendar | None = None) -> Rich:
        """An event's sentence, or the owner's text in its place, with its dates also in
        ``calendar``."""
        key = (identity, calendar)
        if key not in self._text_cache:
            event = self._events[identity][0]
            text = self._texts.get(identity)
            if text is None:
                tiers = RUNNING_SENTENCES.get(event.kind) if identity in self._running else None
                text = self._sentence(tiers or EVENT_SENTENCES[event.kind],
                                      self._event_values(event), identity, _EVENT)
            self._text_cache[key] = self._rich(text, self._event_dates(event), identity,
                                               calendar)
        return self._text_cache[key]

    def _line(self, identity: Identity, row: Identity, calendar: LocalCalendar | None,
              text: bool = False) -> Line:
        """An event in a list on the page of ``row``; in a timeline with its text and
        what it changed about the page's thing."""
        event = self._events[identity][0]
        spans: list[Span] = []
        if text:
            spans += self.event_text(identity, calendar)
            mine = [(n, fact) for n, fact in enumerate(self._changed.get(identity, ()))
                    if row in (fact.s, fact.o)]
            left = max(0, len(mine) - MAX_CHANGES)
            if left:
                def other(fact: Fact) -> Identity:
                    return fact.o if fact.s == row and fact.o is not None else fact.s

                mine = sorted(sorted(mine, key=lambda item: (self._greatest(other(item[1])),
                                                             item[0]))[:MAX_CHANGES])
            for number, fact in mine:
                spans += [" ", *self._change(event, fact, number, calendar)]
            if left:
                spans.append(f" ({left:,} more changes)")
        return Line(self._ref(identity, row), short_when(event.start, calendar), event.start,
                    tuple(spans))

    def _lines(self, identities: Iterable[Identity], row: Identity,
               calendar: LocalCalendar | None) -> tuple[Line, ...]:
        found = sorted(set(identities), key=lambda i: (self._events[i][0].start.sort_key(), str(i)))
        return tuple(self._line(identity, row, calendar) for identity in found)

    def _effect(self, event: Event, effect: Effect, number: int,
                calendar: LocalCalendar | None) -> Rich:
        values: dict[str, Filling] = {}
        if isinstance(effect.target, Identity):
            values["target"] = (effect.target,)
        else:
            near = self._near(effect.target, event.start)
            text = area_text(effect.target, near) or point_text(effect.target, near)
            if text is not None:
                values["target"] = text
        for name, value in effect.numbers.items():
            identity = _identity_value(value)
            values[name] = (identity,) if identity is not None else number_words(name, value)
        harms = effect.numbers.get("harms")
        if effect.lever is Lever.PROTECT and isinstance(harms, str):
            values["harms"] = harm_words(harms, plural=True)
        variant = ""
        if effect.lever is Lever.SITE:
            variant = next((flag for flag in ("found", "abandon", "destroy")
                            if effect.numbers.get(flag) is True), "")
        elif effect.lever is Lever.RELATION:
            relation = effect.numbers.get("relation")
            variant = relation if isinstance(relation, str) else ""
        kind = f"/{effect.target.kind}" if isinstance(effect.target, Identity) else ""
        tiers = tiers_of(EFFECTS, f"{effect.lever}/{variant}{kind}", f"{effect.lever}/{variant}",
                         effect.lever.value)
        text = self._sentence(tiers, values, event.id, _EFFECT + number)
        return self._rich(text, self._event_dates(event), event.id, calendar)

    def _change(self, event: Event, fact: Fact, number: int,
                calendar: LocalCalendar | None) -> Rich:
        values: dict[str, Filling] = {"s": (fact.s,), "date:at": str(DateToken("at"))}
        keys = [f"{fact.p}/{fact.op}"]
        if fact.o is not None:
            values["o"] = (fact.o,)
        else:
            values["v"] = _value_text(fact)
            value = f"{fact.p}/{fact.op}/{fact.v}"
            keys[:0] = [f"{value}/{fact.s.kind}", value]  # the finest key first
        text = self._sentence(tiers_of(CHANGE, *keys), values, event.id, _CHANGE + number)
        return self._rich(text, {"at": fact.at}, event.id, calendar)

    def _place_rows(self, place: Place, row: Identity, date: StandardDate) -> list[BoxRow]:
        rows: list[BoxRow] = []
        near = self._near(place, date, row)
        if (point := point_text(place, near)) is not None:
            rows.append(BoxRow("Where", (self._rich(point, {}, row),)))
        if (area := area_text(place, near)) is not None:
            rows.append(BoxRow("Area", (self._rich(area, {}, row),)))
        return rows

    def event_page(self, identity: Identity) -> EventPage:
        event, century = self._events[identity]
        calendar = self.calendar_of(identity)
        dates = self._event_dates(event)
        war = event.kind in RUNNING_SENTENCES and identity in self._running
        box = [BoxRow("Kind", (("war" if war else words(event.kind),),)),
               BoxRow("When", ((when(event.start, calendar),),))]
        if event.lasts is not None:
            box.append(BoxRow("Lasted", ((duration_words(event.lasts),),)))
            box.append(BoxRow("Until", ((when(dates["end"], calendar),),)))
        elif identity in self._running:
            box.append(BoxRow("Until", ((UNDER_WAY,),)))
        box += self._place_rows(event.where, identity, event.start)
        if event.part_of is not None:
            box.append(BoxRow("Part of", ((self._ref(event.part_of, identity),),)))
        if event.origin is not Origin.GENERATED:
            box.append(BoxRow("Origin", ((event.origin.value,),)))
        changed = self._changed.get(identity, ())
        effects = [self._effect(event, effect, n, calendar)
                   for n, effect in enumerate(event.effects)]
        effects += [self._change(event, fact, n, calendar) for n, fact in enumerate(changed)]
        shown, every = tuple(effects), ()
        if len(effects) > MAX_EFFECTS:
            # What an effect is about: a place first, then the greatest things.
            about = [_target(effect) for effect in event.effects] + [f.s for f in changed]

            def weight(n: int) -> tuple[int, float, int, str, int]:
                thing = about[n]
                return (0, 0.0, 0, "", n) if thing is None else (1, *self._greatest(thing), n)

            chosen = sorted(range(len(effects)), key=weight)[:MAX_EFFECTS]
            shown, every = tuple(effects[n] for n in sorted(chosen)), shown
        return EventPage(
            identity, event.kind.value, self.name(identity), event.start, dates.get("end"),
            century, self.event_text(identity, calendar), tuple(box),
            tuple((_role(p.role), self._ref(p.id, identity)) for p in event.who),
            self._lines(event.caused_by, identity, calendar), shown,
            self._lines(self._led_to.get(identity, ()), identity, calendar),
            self._lines(self._parts.get(identity, ()), identity, calendar),
            len(every) - len(shown) if every else 0, every,
        )

    def event_pages(self, among: frozenset[Identity] | None = None) -> Iterator[EventPage]:
        """The pages of every event, or of those ``among`` a set of rows, by identity."""
        for identity in sorted(self._events if among is None else among & self._events.keys(),
                               key=str):
            yield self.event_page(identity)

    # Entities

    def ended(self, identity: Identity) -> StandardDate | None:
        """When an entity ended: the last event that ended it, unless one took it back."""
        found: StandardDate | None = None
        events = sorted((self._events[i][0] for i in self._touches.get(identity, ())),
                        key=lambda e: (e.start.sort_key(), str(e.id)))
        for event in events:
            if event.who and event.who[0].id == identity:
                if event.kind in ENDS:
                    found = event.start
                elif event.kind in AGAIN:
                    found = None
        return found

    def _sorted(self, identities: Iterable[Identity], row: Identity) -> list[Identity]:
        return sorted(set(identities), key=lambda i: (self.name(i, row).casefold(), str(i)))

    def _entity_text(self, entity: Entity, ended: StandardDate | None,
                     calendar: LocalCalendar | None) -> Rich:
        identity = entity.id
        if identity in self._texts:
            dates = {"born": entity.born} | ({} if ended is None else {"ended": ended})
            return self._rich(self._texts[identity], dates, identity, calendar)
        values: dict[str, Filling] = {"self": (identity,), "date:born": str(DateToken("born"))}
        dates = {"born": entity.born}
        if ended is not None:
            values["date:ended"] = str(DateToken("ended"))
            dates["ended"] = ended
        for name, slot in (("sub_kind", "a_sub_kind"), ("family", "a_family")):
            value = entity.attrs.get(name)
            if isinstance(value, str) and value:
                values[slot] = with_article(words(value))
        opening = self._sentence(ENTITY_SENTENCES[entity.kind], values, identity, _OPENING)
        spans = list(self._rich(opening, dates, identity, calendar))
        held = self._holding.of.get(identity, {})
        for number, predicate in enumerate(_PREDICATES):
            facts = held.get(predicate)
            if not facts:
                continue
            values = {"s": (identity,)}
            keys = [predicate.value]
            if facts[0].o is not None:
                values["o"] = tuple(self._sorted((f.o for f in facts if f.o is not None),
                                                 identity))
            else:
                values["v"] = " and ".join(_value_text(f) for f in facts)
                if predicate is Predicate.STATE:
                    keys.insert(0, f"{predicate}/{facts[0].v}")
            fact_dates: dict[str, StandardDate] = {}
            if len(facts) == 1:
                values["date:at"] = str(DateToken("at"))
                fact_dates["at"] = facts[0].at
            text = self._sentence(tiers_of(PRESENT, *keys), values, identity,
                                  _PRESENT + number)
            spans += [" ", *self._rich(text, fact_dates, identity, calendar)]
        about = self._holding.about.get(identity, {})
        for number, predicate in enumerate(_PREDICATES):
            subjects = self._sorted((f.s for f in about.get(predicate, ())), identity)
            if not subjects:
                continue
            values = {"count": _counted(subjects)}
            if len(subjects) <= MAX_NAMED:
                values["s"] = tuple(subjects)
            text = self._sentence(PRESENT_ABOUT[predicate], values, identity, _ABOUT + number)
            spans += [" ", *self._rich(text, {}, identity)]
        return tuple(spans)

    def _fact_value(self, fact: Fact, row: Identity, calendar: LocalCalendar | None) -> Rich:
        since = f" (since {short_when(fact.at, calendar)})"
        if fact.o is not None:
            return (self._ref(fact.o, row), since)
        return (*self._rich(_value_text(fact), {}, row), since)

    def _greatest(self, identity: Identity) -> tuple[float, int, str]:
        """The order of the things of a box's row, the greatest first: importance, then
        the number of events that touch it, then identity."""
        return (-self._importance.get(identity, 0.0), -len(self._touches.get(identity, ())),
                str(identity))

    def _rank(self, event_id: Identity, thing: Identity) -> tuple[int, float, str]:
        """The order of a timeline's events, the most important first: those that begin,
        end or take back the thing, then the others of which it is the first participant,
        then those it takes part in otherwise (as a participant, at its place or as a
        target), then those that only changed a fact about it; each by importance, then
        identity."""
        event = self._events[event_id][0]
        if event.who and event.who[0].id == thing:
            part = 0 if event.kind in BEGINS | ENDS | AGAIN else 1
        elif event.where.at == thing or any(p.id == thing for p in event.who) \
                or any(_target(effect) == thing for effect in event.effects):
            part = 2
        else:
            part = 3
        return part, -self._importance.get(event_id, 0.0), str(event_id)

    def _box(self, entity: Entity, ended: StandardDate | None,
             calendar: LocalCalendar | None) -> tuple[tuple[BoxRow, ...], tuple[ThingList, ...]]:
        identity = entity.id
        kind = words(entity.kind)
        for name in ("family", "sub_kind"):
            value = entity.attrs.get(name)
            if isinstance(value, str) and value:
                kind += f", {words(value)}"
        rows = [BoxRow("Kind", ((kind,),)), BoxRow("Since", ((when(entity.born, calendar),),))]
        if ended is not None:
            rows.append(BoxRow("Until", ((when(ended, calendar),),)))
        rows += self._place_rows(entity.where, identity,
                                 StandardDate(self.year, None, Precision.YEAR))
        held = self._holding.of.get(identity, {})
        for predicate in _PREDICATES:
            facts = sorted(held.get(predicate, ()), key=lambda f: (f.at.sort_key(), str(f.o)))
            if facts:
                rows.append(BoxRow(SUBJECT_LABELS[predicate],
                                   tuple(self._fact_value(f, identity, calendar)
                                         for f in facts)))
        about = self._holding.about.get(identity, {})
        lists: list[ThingList] = []
        for predicate in _PREDICATES:
            subjects = {f.s for f in about.get(predicate, ())}
            if not subjects:
                continue
            label = OBJECT_LABELS[predicate]
            if len(subjects) <= MAX_LISTED:
                shown = tuple((self._ref(s, identity),) for s in self._sorted(subjects, identity))
                rows.append(BoxRow(label, shown))
                continue
            greatest = sorted(subjects, key=self._greatest)[:MAX_LISTED]
            shown = tuple((self._ref(s, identity),) for s in self._sorted(greatest, identity))
            rows.append(BoxRow(label, shown, len(subjects) - MAX_LISTED, predicate.value))
            lists.append(ThingList(predicate.value, label, tuple(
                self._ref(s, identity) for s in self._sorted(subjects, identity))))
        if entity.tags:
            rows.append(BoxRow("Tags", tuple((words(tag),) for tag in entity.tags)))
        for name, value in entity.attrs.items():
            if name in ("family", "sub_kind"):
                continue
            target = _identity_value(value)
            if target is not None:
                shown_value: Rich = (self._ref(target, identity),)
            else:
                shown_value = (Name(words(str(value)) if isinstance(value, str)
                                    else number_words(name, value)),)
            rows.append(BoxRow(words(name).capitalize(), (shown_value,)))
        return tuple(rows), tuple(lists)

    def entity_page(self, identity: Identity) -> EntityPage:
        entity, century = self._entities[identity]
        ended = self.ended(identity)
        calendar = self.calendar_of(identity)
        events = [i for i in self._touches.get(identity, ())
                  if self._importance.get(i, 0.0) >= self._least]
        more: tuple[tuple[int, int], ...] = ()
        every: tuple[tuple[int, Line], ...] = ()
        if len(events) > MAX_TIMELINE:
            every = tuple((self._events[line.event.id][1], line)
                          for line in self._lines(events, identity, calendar))
            events.sort(key=lambda i: self._rank(i, identity))
            left = Counter(self._events[i][1] for i in events[MAX_TIMELINE:])
            more = tuple(sorted(left.items()))
            events = events[:MAX_TIMELINE]
        timeline = sorted(events, key=lambda i: (self._events[i][0].start.sort_key(), str(i)))
        box, lists = self._box(entity, ended, calendar)
        return EntityPage(
            identity, entity.kind.value, self.name(identity), entity.born, ended, century,
            self._entity_text(entity, ended, calendar), box,
            tuple(self._line(i, identity, calendar, text=True) for i in timeline), more, lists,
            every,
        )

    def entity_pages(self, among: frozenset[Identity] | None = None) -> Iterator[EntityPage]:
        """The pages of every entity, or of those ``among`` a set of rows, by identity."""
        for identity in sorted(self._entities if among is None
                               else among & self._entities.keys(), key=str):
            yield self.entity_page(identity)
