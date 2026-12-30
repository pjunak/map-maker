"""What a campaign's game master is shown of its events (LW-G0): what is under way, what
is to come and what a step of the present has passed.

It reads the rows a campaign gives (``forecast.Edited``), those ahead included, and says
each by its title, its days and its distance from the party: the nearest of the place it is
told at and of the towns and strongholds whose state it changes, since a war is decided in
one place and takes a town in another. A place with an extent counts from its edge.

An event stands with what moves with it: its parts, what it causes from its start to its
end, and on its own day the first acts of the things it begins.

How an event ends is told once it is over. Until then its title keeps that back, and it
stands beside the title with the day it comes on, for the reader to mark as secret.
"""

from collections.abc import Sequence
from copy import copy
from dataclasses import dataclass
from math import inf

from map_maker.history.domain.dates import StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.knowledge import event_end
from map_maker.history.domain.record import (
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
from map_maker.history.pipeline.forecast import Edited, Misfit, moved_with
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
    date the build gives it when that is no day, whether it stands on another day than the
    build or its draw gives it, its title, its distance from the party in km (``place_km``
    that of the place it is told at alone, which tells nothing of its end) and what its end
    brings, in sentences without an end: how it ends, where the title keeps that back,
    and what passes to another kingdom by it."""

    event: Event
    end: StandardDate
    built: StandardDate | None
    shifted: bool
    title: str
    km: float
    place_km: float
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
    """The events of a campaign by their days: the rows it gives, uncut, as far as is asked
    for. ``last`` is the last day of the build."""

    def __init__(self, world: World, edited: Edited, last: StandardDate, *,
                 days_per_year: int, seed: int, radius_km: float) -> None:
        rows = edited.rows
        self.world = world
        self.last = last
        self._edited = edited
        self.days_per_year = days_per_year
        self._seed = seed
        self._towns = NearTowns(radius_km)
        self._guards: dict[Identity, str] = {}
        self._km: dict[Identity, float] = {}  # to each thing with a place
        for entity in (entity for century in rows for entity in century.entities):
            self._towns.add(entity)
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
        found = links(CenturyRows(0, tuple(entity for century in rows
                                           for entity in century.entities),
                                  tuple(self._events.values()), ()))
        self._before = {event: (*found.causes[event], *found.begun[event])
                        for event in self._events}
        self._moves = moved_with(self._events, found, days_per_year)
        self._depth: dict[Identity, int] = {}
        self._shown: dict[Identity, Happening] = {}

    def with_tokens(self) -> Agenda:
        """This agenda with tokens for names (``World.with_tokens``)."""
        agenda = copy(self)
        agenda.world, agenda._shown = self.world.with_tokens(), {}
        return agenda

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

    def find(self, event: Identity) -> Happening | None:
        """An event by its identity; None for one that never happens."""
        return self.show(self._events[event]) if event in self._events else None

    def title(self, event: Identity) -> str:
        """The title of an event of the build, also of one that never happens; that one does
        not tell how it would have ended."""
        return self.show(self._events.get(event) or self._edited.events[event]).title

    def show(self, event: Event) -> Happening:
        if event.id not in self._shown:
            start, end = event.start, event_end(event, self.days_per_year)
            near = self._towns.near(event.where, start)
            values = event_values(event, near, self._guards)
            running = event.lasts is not None and (
                end > self.world.present or event.id not in self._events)
            title, whole = (event_title(event, values, self._seed, self.world.name, running=of)
                            for of in (running, False))
            changes = self._changes.get(event.id, [])
            place_km = self._away(event.where)
            km = min((place_km, *(self._km[thing] for thing, _ in changes)))
            holders: dict[Identity, list[Identity]] = {}
            for thing, holder in changes:
                if holder is not None:
                    holders.setdefault(holder, []).append(thing)
            self._shown[event.id] = Happening(
                event, end, self._edited.built.get(event.id),
                event.start != self._edited.events[event.id].start,
                title, km, place_km,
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
        return {event: start for event in self._edited.built if event in self._events
                and since < (start := self._events[event].start) <= self.world.present}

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
            for other in self._moves.get(todo.pop().id, ()):
                if other not in taken:
                    taken.add(other)
                    found.append(self._events[other])
                    todo.append(self._events[other])
        return found

    def misfits(self) -> list[Misfit]:
        """What still lies ahead and no longer fits, by date."""
        return [misfit for misfit in self._edited.misfits
                if self._events[misfit.event].start > self.world.present]

    def changes(self, other: Agenda) -> list[tuple[Happening | None, Happening | None]]:
        """The events that stand otherwise in another agenda of the campaign, as they are here
        and there, by date; None where one never happens."""
        both = {**self._events, **other._events}
        pairs = [(self.find(event), other.find(event)) for event in both
                 if self._start(event) != other._start(event)]
        return sorted(pairs, key=lambda pair: other._order(pair[1].event) if pair[1] else
                      self._order(pair[0].event) if pair[0] else ())

    def _start(self, event: Identity) -> StandardDate | None:
        return self._events[event].start if event in self._events else None
