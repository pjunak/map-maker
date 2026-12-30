"""The rows of a build as a campaign has them (ADR-0173, LW-G0).

A campaign gives rows, and every reader takes those rows: none looks at the campaign
itself, so no two can differ. The build is never changed.

``dated`` gives the rows of a century a day each, from the century the campaign began in:
an event the day of ``event_days`` where the build has none, or the date the campaign has
kept since it passed; a thing the day of the event that begins it; a fact the day of its
event's end where the build dates it there, else of its start. A fact without an event goes
with the beginning it is dated at, of its subject or its object. Any other fact names no
cause: the build knows only that it holds at the century's end, so it is dated on the
century's last day.

``cut`` keeps the rows up to the present. A row may name something that has not begun yet
(a partition names a kingdom that rises years later): the name is taken out of it.
"""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, replace

from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.knowledge import event_end
from map_maker.history.domain.record import Effect, Event, Fact, FactOp
from map_maker.history.pipeline.event_days import beginnings, event_days
from map_maker.history.pipeline.pages import CenturyRows


@dataclass(frozen=True, eq=False)
class Dated:
    """The rows of a century with a day each, and the date the build gives each event it
    gives no day."""

    rows: CenturyRows
    built: Mapping[Identity, StandardDate]


def dated(rows: CenturyRows, days_per_year: int, seed: int,
          kept: Mapping[Identity, StandardDate]) -> Dated:
    """The rows of a century as a campaign dates them; ``seed`` is the stage seed of
    ``event_days.STAGE`` and ``kept`` the dates the campaign holds, in place of the days
    drawn now."""
    days = event_days(rows, days_per_year, seed)
    before = {event.id: event for event in rows.events}
    events = {event.id: event if event.id not in days else replace(
        event, start=kept.get(event.id) or StandardDate(
            event.start.year, days[event.id], Precision.DAY)) for event in rows.events}
    begins = beginnings(rows)
    born = {entity.id: entity.born for entity in rows.entities}
    entities = {entity.id: entity if entity.id not in begins else replace(
        entity, born=events[begins[entity.id]].start) for entity in rows.entities}
    last = StandardDate(rows.year, days_per_year, Precision.DAY)

    def at(fact: Fact) -> StandardDate:
        if fact.by in events:
            event = before[fact.by]
            ends = fact.at != event.start and fact.at == event_end(event, days_per_year)
            return event_end(events[fact.by], days_per_year) if ends else events[fact.by].start
        return max((entities[thing].born for thing in (fact.s, fact.o)
                    if thing in begins and born[thing] == fact.at), default=last)

    facts = sorted((replace(fact, at=at(fact)) for fact in rows.facts), key=_fact_order)
    return Dated(CenturyRows(rows.year, tuple(entities.values()), tuple(events.values()),
                             tuple(facts)),
                 {identity: before[identity].start for identity in days})


def _fact_order(fact: Fact) -> tuple[object, ...]:
    """Facts by date, on one day an end before a set, so that what holds never depends on
    the order of the rows."""
    return (fact.at.sort_key(), fact.op is FactOp.SET, str(fact.s), fact.p.value, str(fact.o),
            str(fact.v))


def cut(centuries: Iterable[CenturyRows], present: StandardDate) -> tuple[CenturyRows, ...]:
    """The rows up to the present, without the names of what has not begun by then."""
    kept: list[CenturyRows] = []
    for rows in centuries:
        if rows.year < present.year:  # wholly before: nothing of it is still to come
            kept.append(rows)
            continue
        ahead = {entity.id for entity in rows.entities if entity.born > present}
        ahead |= {event.id for event in rows.events if event.start > present}
        kept.append(CenturyRows(
            rows.year, tuple(entity for entity in rows.entities if entity.id not in ahead),
            tuple(_without(event, ahead) for event in rows.events if event.id not in ahead),
            tuple(fact for fact in rows.facts if fact.at <= present)))
    return tuple(kept)


def _without(event: Event, ahead: set[Identity]) -> Event:
    """An event without the participants, causes and targets that lie ahead."""
    def target(effect: Effect) -> Identity | None:
        return effect.target if isinstance(effect.target, Identity) else effect.target.at

    who = tuple(p for p in event.who if p.id not in ahead)
    causes = tuple(c for c in event.caused_by if c not in ahead)
    effects = tuple(e for e in event.effects if target(e) not in ahead)
    if (who, causes, effects) == (event.who, event.caused_by, event.effects):
        return event
    return replace(event, who=who, caused_by=causes, effects=effects)
