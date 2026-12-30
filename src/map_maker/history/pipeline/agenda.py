"""What a campaign's game master is shown of its events (LW-G0): what is under way, what
is to come and what a step of the present has passed.

It reads the events a campaign gives (``forecast.dated``), those ahead included, and says
each by its title, its days and its distance from the party: the nearest of the place it is
told at and of the towns and strongholds whose state it changes, since a war is decided in
one place and takes a town in another. A place with an extent counts from its edge.

An event stands with what moves with it: its parts, what it causes from its start to its
end, and on its own day the first acts of the things it begins.

How an event ends is told once it is over. Until then its title keeps that back, and it
stands beside the title with the day it comes on, for the reader to mark as secret.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from math import inf

from map_maker.history.domain.dates import StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.knowledge import event_end
from map_maker.history.domain.record import (
    Entity,
    EntityKind,
    Event,
    EventKind,
    FactOp,
    Place,
    Predicate,
)
from map_maker.history.domain.selectors import Point
from map_maker.history.pipeline.campaign_world import World
from map_maker.history.pipeline.event_days import links
from map_maker.history.pipeline.pages import (
    CenturyRows,
    NearTowns,
    event_title,
    event_values,
    stronghold_guards,
)

SETTLED = frozenset({EntityKind.TOWN, EntityKind.STRONGHOLD})
# What towns and strongholds come and go by: most of the events of a century, and the least
# to a party.
COMING_AND_GOING = frozenset({EventKind.FOUNDED, EventKind.ABANDONED, EventKind.RESETTLED})
AHEAD_YEARS = 10  # the years ahead in which an event reads with its day (ADR-0173)
NAMED = 3  # as many of the places that pass to a kingdom are named, the rest are counted


@dataclass(frozen=True)
class Happening:
    """An event as the game master is shown it: its days, with the first day after it, the
    date the build gives it when that is no day, its title, its distance from the party in
    km and what its end brings, in sentences without an end: how it ends, where the title
    keeps that back, and what passes to another kingdom by it."""

    event: Event
    end: StandardDate
    built: StandardDate | None
    title: str
    km: float
    brings: tuple[str, ...]


def whole_km(km: float) -> float:
    """A distance as it is shown; what is as near then goes by date."""
    return km if km == inf else round(km)


@dataclass(frozen=True)
class Entry:
    """An event to come with what moves with it, by date, and the nearest distance."""

    first: Happening
    rest: tuple[Happening, ...]
    km: float


class Agenda:
    """The events of a campaign by their days.

    ``rows`` are the centuries with a day for each event, uncut, as far as is asked for,
    ``built`` the dates the build gives the events it gives no day and ``last`` the last day
    of the build.
    """

    def __init__(self, world: World, rows: Sequence[CenturyRows],
                 built: Mapping[Identity, StandardDate], last: StandardDate, *,
                 days_per_year: int, seed: int, radius_km: float) -> None:
        self.world = world
        self.last = last
        self._built = built
        self.days_per_year = days_per_year
        self._seed = seed
        self._towns = NearTowns(radius_km)
        self._guards: dict[Identity, str] = {}
        self._km: dict[Identity, float] = {}  # to each thing with a place
        self._founded: dict[int, list[Entity]] = {}  # the towns by the year they begin in
        for entity in (entity for century in rows for entity in century.entities):
            self._towns.add(entity)
            if entity.kind is EntityKind.TOWN:
                self._founded.setdefault(entity.born.year, []).append(entity)
            if (guards := stronghold_guards(entity)) is not None:
                self._guards[entity.id] = guards
            self._km[entity.id] = self._away(entity.where)
        self._events = {event.id: event for century in rows for event in century.events}
        self._changes: dict[Identity, list[tuple[Identity, Identity | None]]] = {}
        for fact in (fact for century in rows for fact in century.facts):
            if fact.by in self._events and fact.s.kind in SETTLED:
                holder = fact.o if fact.p is Predicate.BELONGS_TO and fact.op is FactOp.SET \
                    else None
                self._changes.setdefault(fact.by, []).append((fact.s, holder))
        self._before: dict[Identity, tuple[Identity, ...]] = {}
        self._moves: dict[Identity, list[Event]] = {}
        for century in rows:
            self._link(century)
        self._depth: dict[Identity, int] = {}
        self._shown: dict[Identity, Happening] = {}

    def _link(self, century: CenturyRows) -> None:
        found = links(century)
        for event in century.events:
            causes, begun = found.causes[event.id], found.begun[event.id]
            self._before[event.id] = (*causes, *begun)
            with_it = {c for c in causes if self._events[c].start <= event.start
                       <= event_end(self._events[c], self.days_per_year)}
            with_it |= {b for b in begun if self._events[b].start == event.start}
            if event.part_of is not None:
                with_it.add(event.part_of)
            for other in sorted(with_it, key=str):
                self._moves.setdefault(other, []).append(event)

    def _away(self, place: Place) -> float:
        """The distance of a place from the party; infinite when it has none."""
        if place.lon is None or place.lat is None:
            return inf if place.at is None else self._km.get(place.at, inf)
        km = self.world.km(self.world.here, Point(place.lon, place.lat))
        return max(0.0, km - (place.km or 0.0))

    def _order(self, event: Event) -> tuple[object, ...]:
        """By date, on one day a cause before what it causes."""
        return (event.start.sort_key(), self._rank(event), str(event.id))

    def _rank(self, event: Event) -> int:
        """How many events of its day lead to an event, one after the other."""
        if event.id not in self._depth:
            self._depth[event.id] = 0  # what events that name each other in a circle read
            self._depth[event.id] = max(
                (1 + self._rank(self._events[b]) for b in self._before[event.id]
                 if self._events[b].start == event.start), default=0)
        return self._depth[event.id]

    def show(self, event: Event) -> Happening:
        if event.id not in self._shown:
            start, end = event.start, event_end(event, self.days_per_year)
            later = [town.id for town in self._founded.get(start.year, ()) if town.born > start]
            near = self._towns.near(event.where, start.year, later)
            values = event_values(event, near, self._guards)
            running = event.lasts is not None and end > self.world.present
            title, whole = (event_title(event, values, self._seed, self.world.name, running=of)
                            for of in (running, False))
            changes = self._changes.get(event.id, [])
            km = min((self._away(event.where), *(self._km[thing] for thing, _ in changes)))
            holders: dict[Identity, list[Identity]] = {}
            for thing, holder in changes:
                if holder is not None:
                    holders.setdefault(holder, []).append(thing)
            self._shown[event.id] = Happening(
                event, end, self._built.get(event.id), title, km,
                (*((whole,) if whole != title else ()),
                 *(self._passes(holders[holder], holder) for holder in sorted(holders, key=str))))
        return self._shown[event.id]

    def _passes(self, things: Sequence[Identity], holder: Identity) -> str:
        """What a kingdom holds from an event on, the nearest named."""
        near = [self.world.name(thing) for thing in sorted(
            things, key=lambda thing: (self._km[thing], str(thing)))]
        names, more = near[:NAMED], len(near) - NAMED
        if more > 0:
            names.append(f"{more:,} more")
        listed = names[0] if len(names) == 1 else f"{', '.join(names[:-1])} and {names[-1]}"
        return f"{listed} {'belongs' if len(near) == 1 else 'belong'} to {self.world.name(holder)}"

    def under_way(self) -> list[Happening]:
        """What has begun and is not over at the present, the nearest first."""
        now = self.world.present
        found = [event for event in self._events.values()
                 if event.start <= now < event_end(event, self.days_per_year)]
        return sorted((self.show(event) for event in found),
                      key=lambda shown: (whole_km(shown.km), self._order(shown.event)))

    def passed(self, since: StandardDate) -> list[Happening]:
        """What has begun or ended after a day, up to the present, the nearest first."""
        now = self.world.present
        found = [event for event in self._events.values() if since < event.start <= now
                 or since < event_end(event, self.days_per_year) <= now]
        return sorted((self.show(event) for event in found), key=lambda shown: (
            whole_km(shown.km), self.passing(shown.event, since).sort_key(),
            self._order(shown.event)))

    def passing(self, event: Event, since: StandardDate) -> StandardDate:
        """The day by which an event is listed among what passed after a day: its first, or
        for one that had begun its end."""
        return event.start if event.start > since else event_end(event, self.days_per_year)

    def days_passed(self, since: StandardDate) -> dict[Identity, StandardDate]:
        """The dates of the events begun after a day, up to the present, to which the build
        gives no day."""
        return {event: start for event in self._built
                if since < (start := self._events[event].start) <= self.world.present}

    def to_come(self, after: StandardDate, until: StandardDate) -> list[Happening]:
        """What begins after a day and up to another, by date."""
        ahead = (event for event in self._events.values() if after < event.start <= until)
        return [self.show(event) for event in sorted(ahead, key=self._order)]

    def entries(self, until: StandardDate) -> list[Entry]:
        """What begins after the present, up to a day, each event with what moves with it,
        the nearest first; the mere coming and going of places after everything else."""
        found: list[Entry] = []
        taken: set[Identity] = set()
        for first in self.to_come(self.world.present, until):
            if first.event.id in taken:
                continue
            rest = [self.show(event) for event in sorted(
                self._moved_with(first.event, taken), key=self._order)]
            found.append(Entry(first, tuple(rest), min(h.km for h in (first, *rest))))
        return sorted(found, key=lambda entry: (
            all(h.event.kind in COMING_AND_GOING for h in (entry.first, *entry.rest)),
            whole_km(entry.km), self._order(entry.first.event)))

    def _moved_with(self, first: Event, taken: set[Identity]) -> list[Event]:
        """What moves with an event, also through others, leaving out what is taken."""
        taken.add(first.id)
        found: list[Event] = []
        todo = [first]
        while todo:
            for event in self._moves.get(todo.pop().id, ()):
                if event.id not in taken:
                    taken.add(event.id)
                    found.append(event)
                    todo.append(event)
        return found
