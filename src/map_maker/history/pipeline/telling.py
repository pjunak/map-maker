"""The rows of a campaign as its readers get them (ADR-0173, LW-G0): the pages, the search,
what the party knows, the map and the player version, all up to the present.

What was over before the campaign began reads with the date the build gives it ("about
1290"), not with the day drawn for it. An event keeps that day where the build's date would
put its changes in another order among those of the same thing in its year.

``without_ends`` takes from the rows what they tell of the time ahead: how an event that is
still under way ends and how long it and what it does will last.
"""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import replace

from map_maker.history.domain.dates import Duration, StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.knowledge import (
    LENGTH_NUMBERS,
    century_of,
    date_plus,
    event_end,
)
from map_maker.history.domain.record import AGAIN, ENDS, Effect, Event, Fact
from map_maker.history.domain.text import OUTCOMES
from map_maker.history.pipeline.event_days import beginnings
from map_maker.history.pipeline.forecast import cut
from map_maker.history.pipeline.pages import CenturyRows

type _Key = tuple[object, ...]


def tell(centuries: Iterable[CenturyRows], built: Mapping[Identity, StandardDate], *,
         began: StandardDate, present: StandardDate, days_per_year: int
         ) -> tuple[CenturyRows, ...]:
    """The rows up to the present; ``built`` are the dates of the events to which the build
    gives no day."""
    rows = [century for century in cut(centuries, present)
            if century.year <= century_of(present.year)]
    return tuple(_as_built(century, built, began, days_per_year)
                 if century.year == century_of(began.year) else century for century in rows)


def _as_built(rows: CenturyRows, built: Mapping[Identity, StandardDate], began: StandardDate,
              days_per_year: int) -> CenturyRows:
    """The rows of the century the campaign began in, with the build's dates for what was
    over by then."""
    born = {entity.id: entity.born for entity in rows.entities}
    begins = beginnings(rows)

    def cause(fact: Fact) -> Identity | None:
        """The event a fact goes with: its own, or the beginning it is dated at."""
        return fact.by or next((begins[thing] for thing in (fact.s, fact.o) if thing is not None
                                and thing in begins and born[thing] == fact.at), None)

    causes = [cause(fact) for fact in rows.facts]
    changed: dict[Identity, set[_Key]] = {}
    for fact, event in zip(rows.facts, causes, strict=True):
        if event is not None:
            changed.setdefault(event, set()).update((thing, False) for thing in (fact.s, fact.o)
                                                    if thing is not None)
    told: dict[Identity, StandardDate] = {}
    last: dict[_Key, _Key] = {}  # the latest date told of the changes of a thing
    for event in sorted(rows.events, key=lambda e: (e.start.sort_key(), str(e.id))):
        if event.start >= began:
            break
        keys = {(event.start.year, *key) for key in changed.get(event.id, ())}
        if event.who and event.kind in ENDS | AGAIN:  # of one date, their order is lost
            keys.add((event.start.year, event.who[0].id, True))
        date = built.get(event.id, event.start)
        if event_end(event, days_per_year) > began or (event.lasts and event.id in changed) or any(
                key in last and (date.sort_key() < last[key] or (
                    key[2] and date.sort_key() == last[key])) for key in keys):
            date = event.start
        last.update(dict.fromkeys(keys, date.sort_key()))
        if date != event.start:
            told[event.id] = date
    if not told:
        return rows
    return CenturyRows(
        rows.year,
        tuple(replace(entity, born=told[begins[entity.id]]) if begins.get(entity.id) in told
              else entity for entity in rows.entities),
        tuple(replace(event, start=told[event.id]) if event.id in told else event
              for event in rows.events),
        tuple(replace(fact, at=told[event]) if event is not None and event in told else fact
              for fact, event in zip(rows.facts, causes, strict=True)))


def without_ends(centuries: Sequence[CenturyRows], present: StandardDate, days_per_year: int
                 ) -> tuple[tuple[CenturyRows, ...], frozenset[Identity]]:
    """The rows without what they tell of the time after the present, and the events that
    are under way then."""
    running = frozenset(event.id for rows in centuries for event in rows.events
                        if event_end(event, days_per_year) > present)

    def shown(effect: Effect, event: Event) -> Effect:
        past = [name for name, value in effect.numbers.items()
                if name in LENGTH_NUMBERS and type(value) is int and value >= 1 and date_plus(
                    event.start, Duration(value, LENGTH_NUMBERS[name]), days_per_year) > present]
        return effect if not past else replace(effect, numbers={
            name: value for name, value in effect.numbers.items() if name not in past})

    def told(event: Event) -> Event:
        effects = tuple(shown(effect, event) for effect in event.effects)
        if event.id in running:
            return replace(event, kind=OUTCOMES.get(event.kind, event.kind), lasts=None,
                           effects=effects)
        return event if effects == event.effects else replace(event, effects=effects)

    return tuple(replace(rows, events=tuple(map(told, rows.events))) for rows in centuries), running
