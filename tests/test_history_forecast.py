"""The rows a campaign gives its readers (LW-G0): the dates it gives a century's rows and
the cut at the present, on the written history of ``history_campaign_world.py``."""

import random

import pytest
from history_campaign_world import make_campaign_world, on
from history_knowledge_world import RADIUS_KM, World

from map_maker.history.domain.dates import StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.knowledge import holds_at
from map_maker.history.domain.record import Event, Fact, FactOp, Predicate
from map_maker.history.pipeline.forecast import cut, dated
from map_maker.history.pipeline.pages import Book, CenturyRows, naming

D = 360
SEED = 77


@pytest.fixture(scope="module")
def world() -> World:
    return make_campaign_world()


def _century(world: World, year: int = 200) -> CenturyRows:
    entities, events, facts = world.rows[year]
    return CenturyRows(year, tuple(entities), tuple(events), tuple(facts))


def _events(rows: CenturyRows) -> dict[Identity, Event]:
    return {event.id: event for event in rows.events}


def _facts(rows: CenturyRows, s: Identity, p: Predicate) -> list[Fact]:
    return [fact for fact in rows.facts if fact.s == s and fact.p is p]


def test_every_event_has_a_day_and_the_builds_own_days_stay(world: World) -> None:
    built = _century(world)
    found = dated(built, D, SEED, {})
    events = _events(found.rows)
    assert len(events) == len(built.events)
    for event in built.events:
        now = events[event.id].start
        assert now.day is not None and now.year == event.start.year
        if event.start.day is None:
            assert found.built[event.id] == event.start
        else:
            assert now == event.start and event.id not in found.built


def test_a_fact_goes_with_its_event_or_the_beginning_it_is_dated_at(world: World) -> None:
    ids = world.ids
    rows = dated(_century(world), D, SEED, {}).rows
    events = _events(rows)
    taken, = _facts(rows, ids["n2"], Predicate.BELONGS_TO)
    assert taken.at == on(132, 104)  # the end of the war that took the town
    assert events[ids["war"]].start == on(132, 98)
    ruled, = _facts(rows, ids["a"], Predicate.RULED_BY)
    assert ruled.at == events[ids["heir"]].start == events[ids["fall"]].start
    born = {entity.id: entity.born for entity in rows.entities}
    assert born[ids["hc"]] == ruled.at and born[ids["g"]] == events[ids["rise"]].start
    # A fact without an event goes with the birth it is dated at ...
    joined = Fact(FactOp.SET, ids["g"], Predicate.OVERLORD, ids["b"], None, on(137), None,
                  taken.origin, 0.0, 0.0)
    more = _century(world)
    more = CenturyRows(200, more.entities, more.events, (*more.facts, joined))
    served, = _facts(dated(more, D, SEED, {}).rows, ids["g"], Predicate.OVERLORD)
    assert served.at == born[ids["g"]]
    # ... and one that names nothing holds after the century's last day.
    lost, = _facts(rows, ids["n1"], Predicate.BELONGS_TO)
    assert lost.at == on(200, D)


def test_a_kept_date_stands_in_place_of_the_drawn_day(world: World) -> None:
    ids = world.ids
    drawn, other = (dated(_century(world), D, SEED, kept) for kept in (
        {}, {ids["heir"]: on(132, 300)}))
    first, second = _events(drawn.rows), _events(other.rows)
    assert second[ids["heir"]].start == on(132, 300) != first[ids["heir"]].start
    # What the event brought goes with it; no other event moves.
    assert _facts(other.rows, ids["a"], Predicate.RULED_BY)[0].at == on(132, 300)
    assert {i for i in first if first[i] != second[i]} == {ids["heir"]}
    assert other.built == drawn.built


def _holder(world: World, present: StandardDate, town: str) -> Identity | None:
    rows = cut((_century(world, 100), dated(_century(world), D, SEED, {}).rows), present)
    held = holds_at([f for c in rows for f in _facts(c, world.ids[town], Predicate.BELONGS_TO)],
                    present)
    return held[0].o if held else None


def test_a_change_without_an_event_is_seen_on_the_last_day_of_its_century(world: World) -> None:
    ids = world.ids
    assert _holder(world, on(200, D - 1), "n1") == ids["a"]
    assert _holder(world, on(200, D), "n1") == ids["b"]
    # The town the war takes passes on the day the war ends.
    assert _holder(world, on(132, 103), "n2") == ids["a"]
    assert _holder(world, on(132, 104), "n2") == ids["b"]


def test_the_cut_takes_out_what_has_not_begun(world: World) -> None:
    ids = world.ids
    centuries = (_century(world, 100), dated(_century(world), D, SEED, {}).rows)
    early = cut(centuries, on(135, 200))[1]
    assert all(row.start <= on(135, 200) for row in early.events)
    assert all(row.at <= on(135, 200) for row in early.facts)
    assert ids["g"] not in {entity.id for entity in early.entities}
    assert [p.id for p in _events(early)[ids["parted"]].who] == [ids["b"]]
    late = cut(centuries, on(138, 1))[1]
    assert [p.id for p in _events(late)[ids["parted"]].who] == [ids["b"], ids["g"]]
    # The pages' book takes the rows: it refuses a row that names an event it lacks.
    assert world.scenario is not None
    for rows in (cut(centuries, on(132, day)) for day in (81, 99, 104)):
        names = naming(world.scenario, (e for c in rows for e in c.entities),
                       (f for c in rows for f in c.facts), SEED, RADIUS_KM)
        book = Book(rows, names, named=(), texts={}, seed=SEED, days_per_year=D,
                    radius_km=RADIUS_KM, year=132)
        assert len([book.event_page(event.id) for c in rows for event in c.events]) > 100


def test_the_order_of_the_rows_is_nothing(world: World) -> None:
    def shuffled[R](rows: tuple[R, ...]) -> tuple[R, ...]:
        return tuple(random.Random(5).sample(rows, len(rows)))

    built = _century(world)
    mixed = CenturyRows(200, shuffled(built.entities), shuffled(built.events),
                        shuffled(built.facts))
    one, other = dated(built, D, SEED, {}), dated(mixed, D, SEED, {})
    assert other.rows.facts == one.rows.facts
    assert _events(other.rows) == _events(one.rows) and other.built == one.built
