"""A day of the year for every event a build dates only to its year (LW-G0).

The step dates most events to a year. A campaign moves by days, so ``event_days`` gives
each event without a day one, from the rows of its century alone: never from a campaign's
present, an edit or the clock. So the day is the same whenever it is asked for, and one
long jump of a campaign passes what several short ones pass. No row of a build changes.

An event of a year takes its day by the first rule that applies:

1. **What belongs together stays together.** Where a cause of the event ends in that year,
   or a thing it names as a participant begins in it, the event takes the latest of those
   days: a house and the kingdom it is the first of, a fallen house and its successor.
   What an event counts from is ``dating.acts_from_start``'s: a drought's start, a war's
   end. A thing whose beginning follows from the event is left out: a rising names the
   kingdom it begins.
2. **Else a hash draws it,** from the first day to the last day it can have: the earliest
   day in the year of a dated event that it causes or that names a thing it begins, also
   through other events without a day; else the year's last day.

One century is enough: an event in one century has no cause that ends in a later one, and
a war ends in the century it begins in.
"""

from collections.abc import Mapping
from dataclasses import dataclass, replace

from map_maker.history.domain.chance import salt, uniform
from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.knowledge import event_end
from map_maker.history.domain.record import Event
from map_maker.history.pipeline.dating import BEGINS, acts_from_start
from map_maker.history.pipeline.pages import CenturyRows

STAGE = "history.event-days"
ALGORITHM = "event-days@1"
DAY = salt("history.event-days.day")  # the day of an event nothing in its year decides


def beginnings(rows: CenturyRows) -> dict[Identity, Identity]:
    """The event that begins each entity of the century, by its first participant; an
    entity no event begins is left out."""
    kinds = {entity.id: BEGINS.get(entity.kind, frozenset()) for entity in rows.entities}
    return {event.who[0].id: event.id for event in rows.events
            if event.who and event.kind in kinds.get(event.who[0].id, ())}


@dataclass(frozen=True, eq=False)
class Links:
    """What each event of a century follows: ``causes``, the events of the century that
    cause it, and ``begun``, those that begin a thing it names as a participant. A
    beginning that follows from the event itself is left out: a rising names the kingdom
    it begins."""

    causes: Mapping[Identity, tuple[Identity, ...]]
    begun: Mapping[Identity, tuple[Identity, ...]]


def links(rows: CenturyRows) -> Links:
    begins = beginnings(rows)
    own = {event.id for event in rows.events}
    causes = {event.id: tuple(c for c in event.caused_by if c in own) for event in rows.events}
    above: dict[Identity, set[Identity]] = {}

    def follows(event: Identity, other: Identity) -> bool:
        """Whether an event follows from another by causes, directly or through others."""
        if event not in above:
            seen: set[Identity] = set()
            todo = [event]
            while todo:
                new = set(causes[todo.pop()]) - seen
                seen |= new
                todo += new
            above[event] = seen
        return other in above[event]

    begun: dict[Identity, tuple[Identity, ...]] = {}
    for event in rows.events:
        named = dict.fromkeys(begins[who.id] for who in event.who if who.id in begins)
        begun[event.id] = tuple(e for e in named if e != event.id and not follows(e, event.id))
    return Links(causes, begun)


def event_days(rows: CenturyRows, days_per_year: int, seed: int) -> Mapping[Identity, int]:
    """The day in its year of every event of the century without one; ``seed`` is the
    stage seed of ``STAGE``."""
    century = _Century(rows, days_per_year, seed)
    undated = (event for event in rows.events if event.start.day is None)
    for event in sorted(undated, key=lambda event: str(event.id)):
        century.day(event)
    return century.found


class _Century:
    """The days of a century's events, worked out as they are asked for."""

    def __init__(self, rows: CenturyRows, days: int, seed: int) -> None:
        self._days = days
        self._seed = seed
        self._events = {event.id: event for event in rows.events}
        self._links = links(rows)
        self._followers: dict[Identity, list[Event]] = {}
        for event in rows.events:
            for before in (*self._links.causes[event.id], *self._links.begun[event.id]):
                self._followers.setdefault(before, []).append(event)
        self._asked: set[Identity] = set()
        self.found: dict[Identity, int] = {}

    def day(self, event: Event) -> int | None:
        """The day of an event, worked out once; None while it is being worked out, which
        only events that name each other's things in a circle ask."""
        if event.start.day is not None:
            return event.start.day
        if event.id not in self.found:
            if event.id in self._asked:
                return None
            self._asked.add(event.id)
            draw = uniform(event.id, event.start.year, DAY, self._seed)
            self.found[event.id] = (max(self._held(event), default=None)
                                    or 1 + int(draw * self._last(event)))
        return self.found[event.id]

    def _held(self, event: Event) -> list[int]:
        """The days of the event's year at which a cause is over or a thing it names has
        begun (rule 1)."""
        held = [self._start(self._events[b]) for b in self._links.begun[event.id]]
        for cause in (self._events[c] for c in self._links.causes[event.id]):
            over = self._start(cause)
            if over is not None and not acts_from_start(cause):
                over = event_end(replace(cause, start=over), self._days)
            held.append(over)
        return [date.day for date in held if date is not None and date.day is not None
                and date.year == event.start.year]

    def _start(self, event: Event) -> StandardDate | None:
        day = self.day(event)
        return None if day is None else StandardDate(event.start.year, day, Precision.DAY)

    def _last(self, event: Event) -> int:
        """The last day rule 2 may draw."""
        last, seen, todo = self._days, {event.id}, [event.id]
        while todo:
            for follower in self._followers.get(todo.pop(), ()):
                if follower.start.year != event.start.year or follower.id in seen:
                    continue
                seen.add(follower.id)
                if follower.start.day is None:
                    todo.append(follower.id)
                else:
                    last = min(last, follower.start.day)
        return last
