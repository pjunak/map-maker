"""The day of an event a build dates only to its year (LW-G0): the two rules on hand-made
rows of a year of 360 days, and the order they must keep on rows made at random."""

from collections.abc import Sequence

import numpy as np

from map_maker.history.domain.dates import Duration, DurationUnit, Precision, StandardDate
from map_maker.history.domain.ids import Identity, cell_of, generated
from map_maker.history.domain.record import (
    Entity,
    EntityKind,
    Event,
    EventKind,
    Origin,
    Participant,
    Place,
)
from map_maker.history.pipeline.event_days import event_days
from map_maker.history.pipeline.pages import CenturyRows

D = 360
SEED = 20261230
WHERE = Place(10.0, 30.0, cell_of(10.0, 30.0))
ABOUT = Precision.CENTURY


def _id(kind: str, number: int) -> Identity:
    return generated(kind, 0, cell_of(10.0, 30.0), number)


def _date(year: int, day: int | None = None) -> StandardDate:
    return StandardDate(year, day, ABOUT if day is None else Precision.DAY)


def _event(number: int, year: int, day: int | None = None, *,
           kind: EventKind = EventKind.UNREST, lasts: Duration | None = None,
           causes: Sequence[Event] = (), who: Sequence[Identity] = (),
           origin: Origin = Origin.GENERATED) -> Event:
    return Event(_id("event", number), kind, _date(year, day), lasts, WHERE,
                 tuple(Participant(identity, "thing") for identity in who),
                 tuple(cause.id for cause in causes), None, (), origin, 0.0, 0.0)


def _began(number: int, year: int, day: int | None = None, *,
           kind: EntityKind = EntityKind.KINGDOM, by: EventKind = EventKind.KINGDOM_BEGAN,
           causes: Sequence[Event] = (), names: Sequence[Identity] = ()
           ) -> tuple[Entity, Event]:
    """A thing and the event that begins it, which may name others."""
    thing = _id(kind.value, number)
    return (Entity(thing, kind, _date(year, day), WHERE, Origin.GENERATED, 0.0, 0.0, {}, ()),
            _event(number, year, day, kind=by, causes=causes, who=(thing, *names)))


def _days(*events: Event, things: Sequence[Entity] = ()) -> dict[Identity, int]:
    return dict(event_days(CenturyRows(400, tuple(things), events, ()), D, SEED))


def _lasting(days: int = 0, years: int = 0) -> Duration:
    return Duration(days, DurationUnit.DAYS) if days else Duration(years, DurationUnit.YEARS)


def test_an_event_takes_the_day_on_which_its_last_cause_of_the_year_ends() -> None:
    war = _event(1, 332, 98, lasts=_lasting(days=33))
    raid = _event(2, 332, 10, lasts=_lasting(days=5))
    end = _event(3, 332, causes=(raid, war))
    after = _event(4, 332, causes=(end,))
    found = _days(war, raid, end, after)
    assert found == {end.id: 131, after.id: 131}  # the dated events are not given again


def test_a_lean_spell_and_an_authored_cause_count_from_their_start() -> None:
    drought = _event(1, 332, 50, kind=EventKind.DROUGHT, lasts=_lasting(days=100))
    decree = _event(2, 340, 200, kind=EventKind.CUSTOM, lasts=_lasting(years=3),
                    origin=Origin.AUTHORED)
    hunger, unrest = _event(3, 332, causes=(drought,)), _event(4, 340, causes=(decree,))
    assert _days(drought, decree, hunger, unrest) == {hunger.id: 50, unrest.id: 200}


def test_a_cause_of_another_year_counts_only_in_the_year_it_ends_in() -> None:
    long = _event(1, 330, 77, lasts=_lasting(years=2))
    over = _event(2, 332, 350, lasts=_lasting(days=20))  # ends on day 10 of 333
    then, next_year = _event(3, 332, causes=(long,)), _event(4, 333, causes=(over,))
    assert _days(long, over, then, next_year) == {then.id: 77, next_year.id: 10}
    # The cause is over before the year begins, so nothing decides the day but the draw.
    later = _event(5, 334, causes=(over,))
    assert _days(long, over, later) == _days(later)


def test_things_that_begin_together_share_a_day() -> None:
    kingdom, rise = _began(1, 332)
    house, accession = _began(2, 332, kind=EntityKind.HOUSE, by=EventKind.HOUSE_BEGAN,
                              names=(kingdom.id,))
    fall = _event(3, 350, kind=EventKind.HOUSE_FELL, who=(house.id,))
    heir, follows = _began(4, 350, kind=EntityKind.HOUSE, by=EventKind.HOUSE_BEGAN,
                           causes=(fall,))
    found = _days(rise, accession, fall, follows, things=(kingdom, house, heir))
    assert found[rise.id] == found[accession.id]
    assert found[fall.id] == found[follows.id]


def test_a_rising_comes_no_later_than_the_kingdom_it_begins() -> None:
    kingdom_id = _id("kingdom", 1000)
    for number in range(40):
        rising = _event(number, 332, kind=EventKind.PROVINCE_ROSE, who=(kingdom_id,))
        kingdom, began = _began(1000, 332, 5, causes=(rising,))
        assert kingdom.id == kingdom_id
        assert _days(rising, began, things=(kingdom,))[rising.id] <= 5
        kingdom, began = _began(1000, 332, causes=(rising,))
        found = _days(rising, began, things=(kingdom,))
        assert found[began.id] == found[rising.id]


def test_a_draw_fills_the_days_before_the_first_dated_event_that_must_follow() -> None:
    free = [_event(n, 332) for n in range(2000)]
    days = _days(*free)
    assert set(days) == {event.id for event in free}
    assert min(days.values()) == 1 and max(days.values()) == D
    share = np.histogram(list(days.values()), bins=12, range=(1, D + 1))[0] / len(free)
    assert np.all(np.abs(share - 1 / 12) < 0.03)
    bound: list[int] = []
    for number in range(300):  # through an undated event between, of two the first
        cause = _event(number, 332)
        between = _event(5000, 332, causes=(cause,))
        dated = [_event(6000, 332, 10, causes=(between,)), _event(6001, 332, 40, causes=(cause,)),
                 _event(6002, 331, 3, causes=(cause,))]
        bound.append(_days(cause, between, *dated)[cause.id])
    assert set(bound) == set(range(1, 11))


def _at_random(rng: np.random.Generator) -> tuple[list[Event], list[Entity]]:
    """500 events of 30 years, each caused by up to two events before it and naming up to
    three kingdoms begun before it; of six in ten the day is then left out."""
    whens = sorted((int(y), int(d)) for y, d in zip(
        rng.integers(301, 331, 500), rng.integers(1, D + 1, 500), strict=True))
    events: list[Event] = []
    things: list[Entity] = []
    for number, (year, day) in enumerate(whens):
        known = day if rng.random() < 0.4 else None
        near = [e for e in rng.integers(max(0, number - 30), number, 2)] if number else []
        causes = tuple({events[int(n)].id: events[int(n)] for n in near}.values())
        named = tuple(thing.id for thing in things[-3:])
        if number % 7 == 0:
            thing, event = _began(number, year, known, causes=causes, names=named)
            things.append(thing)
        else:
            event = _event(number, year, known, causes=causes, who=named)
        events.append(event)
    return events, things


def test_no_event_comes_before_its_causes_or_the_things_it_names() -> None:
    rng = np.random.default_rng(SEED)
    for _ in range(20):
        events, things = _at_random(rng)
        found = _days(*events, things=things)
        assert set(found) == {e.id for e in events if e.start.day is None}
        assert all(1 <= day <= D for day in found.values())
        at = {e.id: (e.start.year, e.start.day or found[e.id]) for e in events}
        begins = {e.who[0].id: e.id for e in events if e.kind is EventKind.KINGDOM_BEGAN}
        for event in events:
            before = {*event.caused_by, *(begins[w.id] for w in event.who)}
            assert all(at[e] <= at[event.id] for e in before), event
        mixed = [events[int(n)] for n in rng.permutation(len(events))]
        assert _days(*mixed, things=things[::-1]) == found  # the order of rows is nothing
