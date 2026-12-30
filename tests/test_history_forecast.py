"""The rows a campaign gives its readers (LW-G0): the dates it gives them, what a change of
the game master moves or takes out, what no longer fits and the cut at the present, on the
written history of ``history_campaign_world.py``."""

import random
from collections.abc import Callable
from dataclasses import replace
from typing import Any

import pytest
from history_campaign_world import make_campaign_world, on
from history_knowledge_world import RADIUS_KM, World

from map_maker.history.domain.dates import Duration, DurationUnit, Precision, StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.knowledge import date_plus, event_end, holds_at
from map_maker.history.domain.record import Event, EventKind, Fact, FactOp, Origin, Predicate
from map_maker.history.pipeline.edits import Edits
from map_maker.history.pipeline.forecast import Edited, Forecast, Lines, Why, cut, with_days
from map_maker.history.pipeline.pages import Book, CenturyRows, naming

D = 360
SEED = 77


@pytest.fixture(scope="module")
def world() -> World:
    return make_campaign_world()


def _century(world: World, year: int = 200) -> CenturyRows:
    entities, events, facts = world.rows[year]
    return CenturyRows(year, tuple(entities), tuple(events), tuple(facts))


def _forecast(*centuries: CenturyRows) -> Forecast:
    """What a campaign begun in the second century reads."""
    return Forecast([rows for rows in centuries if rows.year == 100],
                    [with_days(rows, D, SEED) for rows in centuries if rows.year > 100], D)


def _edited(world: World, lines: Lines | None = None) -> Edited:
    return _forecast(_century(world)).edited(lines or {})


def _rows(world: World, lines: Lines | None = None) -> CenturyRows:
    """The second century as a campaign has it."""
    return _edited(world, lines).rows[0]


def _events(rows: CenturyRows) -> dict[Identity, Event]:
    return {event.id: event for event in rows.events}


def _with(rows: CenturyRows, event: Identity, **changes: Any) -> CenturyRows:
    """The rows with an event written otherwise."""
    return replace(rows, events=tuple(
        replace(of, **changes) if of.id == event else of for of in rows.events))


def _facts(rows: CenturyRows, s: Identity, p: Predicate) -> list[Fact]:
    return [fact for fact in rows.facts if fact.s == s and fact.p is p]


def test_every_event_has_a_day_and_the_builds_own_days_stay(world: World) -> None:
    built = _century(world)
    found = _edited(world)
    events = _events(found.rows[0])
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
    rows = _rows(world)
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
    served, = _facts(_forecast(more).edited({}).rows[0], ids["g"], Predicate.OVERLORD)
    assert served.at == born[ids["g"]]
    # ... and one that names nothing holds after the century's last day.
    lost, = _facts(rows, ids["n1"], Predicate.BELONGS_TO)
    assert lost.at == on(200, D)


def test_the_end_of_an_event_known_by_its_year_goes_with_it(world: World) -> None:
    """The war is dated to a year and lasts six days: its end is a day of that year, and
    goes to six days after the day the war is given."""
    ids, year = world.ids, StandardDate(132, None, Precision.YEAR)
    rows = _with(_century(world), ids["war"], start=year)
    ends = date_plus(year, Duration(6, DurationUnit.DAYS), D)
    assert ends == on(132, 7)
    rows = replace(rows, facts=tuple(
        replace(f, at=ends) if f.by == ids["war"] else f for f in rows.facts))
    found = _forecast(rows).edited({}).rows[0]
    war = _events(found)[ids["war"]]
    assert war.start.day is not None and war.start.year == 132
    assert _facts(found, ids["n2"], Predicate.BELONGS_TO)[0].at == event_end(war, D) > war.start


def test_a_kept_date_stands_in_place_of_the_drawn_day(world: World) -> None:
    ids = world.ids
    drawn, other = _rows(world), _rows(world, {ids["heir"]: on(132, 300)})
    first, second = _events(drawn), _events(other)
    assert second[ids["heir"]].start == on(132, 300) != first[ids["heir"]].start
    # What the event brought goes with it; no other event moves.
    assert _facts(other, ids["a"], Predicate.RULED_BY)[0].at == on(132, 300)
    assert {i for i in first if first[i] != second[i]} == {ids["heir"]}


def _holder(world: World, present: StandardDate, town: str) -> Identity | None:
    rows = cut((_century(world, 100), _rows(world)), present)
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
    centuries = (_century(world, 100), _rows(world))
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
    ids = world.ids
    lines: tuple[Lines, ...] = (
        {}, {ids["war"]: on(132, 298)}, {ids["war"]: None, ids["rise"]: on(142, 7)})
    for each in lines:
        one, other = (_forecast(rows).edited(each) for rows in (built, mixed))
        assert other.rows[0].facts == one.rows[0].facts and other.misfits == one.misfits
        assert _events(other.rows[0]) == _events(one.rows[0]) and other.built == one.built


# Changes of the game master


def _starts(world: World, lines: Lines, *names: str) -> list[StandardDate | None]:
    """The days events of the world stand on, None for those that never happen."""
    events = _events(_rows(world, lines))
    return [events[world.ids[name]].start if world.ids[name] in events else None
            for name in names]


def _change(world: World, present: StandardDate, lines: Lines | None = None,
            rows: CenturyRows | None = None) -> Edits:
    return Edits(_forecast(_century(world) if rows is None else rows), lines or {},
                 began=on(132, 81), present=present, last=on(200, D))


def test_an_event_takes_along_what_belongs_to_it(world: World) -> None:
    ids = world.ids
    lines = {ids["war"]: on(132, 118)}
    assert _starts(world, lines, "war", "mill_sack", "court", "home") == [
        on(132, 118), on(132, 121), on(132, 124), on(132, 200)]
    rows = _rows(world, lines)
    assert _facts(rows, ids["n2"], Predicate.BELONGS_TO)[0].at == on(132, 124)
    # A house that falls takes along the one that follows it on its day, with the birth of
    # that house and what it brings. Nothing else moves.
    day, = _starts(world, {}, "fall")
    assert day is not None and day.day is not None and day.day < 340
    later = on(132, day.day + 20)
    moved = _rows(world, {ids["fall"]: later})
    before, after = _events(_rows(world)), _events(moved)
    assert {i for i in before if before[i] != after[i]} == {ids["fall"], ids["heir"]}
    assert after[ids["heir"]].start == later == _facts(moved, ids["a"], Predicate.RULED_BY)[0].at
    assert next(entity.born for entity in moved.entities if entity.id == ids["hc"]) == later


def test_what_several_events_take_along_goes_with_the_one_that_goes_furthest(world: World) -> None:
    war, sack, part = (world.ids[name] for name in ("war", "mill_sack", "unrest120"))
    rows = _with(_century(world), part, start=on(132, 101), part_of=war, caused_by=(sack,))
    for days in ((5, 20), (20, 5), (-3, 9)):
        lines = {war: on(132, 98 + days[0]), sack: on(132, 101 + days[1])}
        assert _forecast(rows).starts(lines)[part] == on(132, 101 + max(days))


def test_an_event_with_a_line_of_its_own_keeps_its_day(world: World) -> None:
    ids = world.ids
    war, court = ids["war"], ids["court"]
    lines = _change(world, on(132, 81)).shifted(war, on(132, 118))
    lines = _change(world, on(132, 81), lines).shifted(court, on(132, 134))
    lines = _change(world, on(132, 81), lines).shifted(war, on(132, 127))
    assert _starts(world, lines, "war", "mill_sack", "court") == [
        on(132, 127), on(132, 130), on(132, 134)]
    assert _starts(world, _change(world, on(132, 81), lines).restored(court), "court") == [
        on(132, 133)]  # with the war, which is over then
    lines = _change(world, on(132, 81), lines).cancelled(war)
    assert _starts(world, lines, "war", "mill_sack", "court") == [None, None, on(132, 134)]
    # The court still moves to the town, which still belongs to the other kingdom.
    facts = _rows(world, lines).facts
    assert [fact.p for fact in facts if fact.s == ids["n2"] and fact.o == ids["b"]] == [
        Predicate.CAPITAL_OF]


def test_a_cancelled_kingdom_takes_the_rows_that_name_it(world: World) -> None:
    ids = world.ids
    rows = _rows(world, {ids["rise"]: None})
    before = _events(_rows(world))
    assert before.keys() - _events(rows).keys() == {
        ids[name] for name in ("rise", "first", "parted", "gorm_raid")}
    assert not {ids["g"], ids["hg"]} & {entity.id for entity in rows.entities}
    assert not any({fact.s, fact.o} & {ids["g"], ids["hg"]} for fact in rows.facts)
    # What it caused stands without its cause.
    assert before[ids["early"]].caused_by == (ids["gorm_raid"],)
    assert _events(rows)[ids["early"]].caused_by == ()


def _misfits(world: World, lines: Lines, rows: CenturyRows | None = None
             ) -> list[tuple[str, Why, str, StandardDate | None]]:
    names = {identity: name for name, identity in world.ids.items()}
    return [(names[m.event], m.why, names[m.other], m.date)
            for m in _forecast(rows or _century(world)).edited(lines).misfits]


def test_what_no_longer_fits_is_listed_once(world: World) -> None:
    ids = world.ids
    assert _misfits(world, {}) == []
    assert _misfits(world, {ids["war"]: on(132, 118)}) == []
    # A shift past an effect; an event before its cause, which it followed in the build.
    assert _misfits(world, {ids["war"]: on(132, 195)}) == [
        ("home", Why.BEFORE_END, "war", on(132, 201))]
    assert _misfits(world, {ids["war"]: on(132, 194)}) == []  # over on the day of its effect
    assert _misfits(world, {ids["mill_sack"]: on(132, 97)}) == [
        ("mill_sack", Why.BEFORE_CAUSE, "war", on(132, 98))]
    # A cancelled cause.
    assert _misfits(world, {ids["war"]: None}) == [("home", Why.WITHOUT_CAUSE, "war", None)]
    # A kingdom begun after its raid. What the raid caused came before it in the build too.
    assert _misfits(world, {ids["rise"]: on(140, 51)}) == [
        ("gorm_raid", Why.BEFORE_THING, "g", on(140, 51))]
    assert _misfits(world, {ids["gorm_raid"]: on(141, 1)}) == []
    assert _misfits(world, {ids["rise"]: None, ids["gorm_raid"]: on(141, 1)}) == [
        ("gorm_raid", Why.WITHOUT_THING, "g", None)]
    # A town left before it is founded: the founding is not listed for that as well.
    assert _misfits(world, {ids["left"]: on(135, 1)}) == [
        ("left", Why.BEFORE_THING, "w1", _starts(world, {}, "fd_w1")[0])]
    # Nor is an event listed twice that names the kingdom its cause begins.
    first, = _starts(world, {}, "first")
    rows = _with(_century(world), ids["first"], caused_by=(ids["rise"],))
    assert _misfits(world, {ids["first"]: on(136, 1)}, rows) == [
        ("first", Why.BEFORE_CAUSE, "rise", first)]


def test_what_a_drought_brings_may_come_while_it_lasts(world: World) -> None:
    ids = world.ids
    rows = _with(_century(world), ids["gorm_raid"], start=on(156, 1), caused_by=(ids["dry"],))
    found = _forecast(_century(world, 100), rows)  # it is dry until 155
    assert found.edited({ids["gorm_raid"]: on(150, 1)}).misfits == ()


def test_what_names_a_town_that_is_no_more_is_listed(world: World) -> None:
    """Wick is left in 150 and settled again in 160."""
    ids, left = world.ids, _starts(world, {}, "left")[0]

    def raided(start: StandardDate) -> CenturyRows:
        rows = _century(world)
        raid = _events(rows)[ids["gorm_raid"]]
        rows = _with(rows, raid.id, start=start,
                     who=(*raid.who, replace(raid.who[0], id=ids["w1"])))
        return _with(rows, ids["unrest120"], kind=EventKind.RESETTLED, start=on(160, 1),
                     who=(replace(raid.who[0], id=ids["w1"]),))

    raid = ids["gorm_raid"]
    assert _misfits(world, {ids["left"]: on(149, 8)}, raided(on(149, 9))) == [
        ("gorm_raid", Why.AFTER_THING, "w1", on(149, 8))]
    assert _misfits(world, {raid: on(151, 9)}, raided(on(149, 9))) == [
        ("gorm_raid", Why.AFTER_THING, "w1", left)]
    # Neither once people live there again nor where it was so in the build.
    assert _misfits(world, {raid: on(161, 1)}, raided(on(149, 9))) == []
    assert _misfits(world, {raid: on(152, 9)}, raided(on(151, 9))) == []


def _capitals(rows: CenturyRows, town: Identity, at: StandardDate) -> list[Identity | None]:
    return [fact.o for fact in holds_at(_facts(rows, town, Predicate.CAPITAL_OF), at)]


def _seat(world: World, op: FactOp, town: str, of: Identity, at: StandardDate, by: str,
          p: Predicate = Predicate.CAPITAL_OF) -> Fact:
    return Fact(op, world.ids[town], p, of, None, at, world.ids[by], Origin.GENERATED, 0.0, 0.0)


def test_a_town_is_the_capital_of_the_kingdom_that_came_later(world: World) -> None:
    ids = world.ids
    for lines in ({}, {ids["home"]: on(133, 5)}, {ids["home"]: None}):
        rows = _rows(world, lines)
        assert [_capitals(rows, ids["n2"], on(132, day)) for day in (103, 104, 199, 201)] == [
            [ids["a"]], [ids["b"]], [ids["b"]], [ids["b"]]]
    rows = _rows(world)
    ends = [fact for fact in _facts(rows, ids["n2"], Predicate.CAPITAL_OF)
            if fact.op is FactOp.END]
    # By the change that displaced it, on whose day it comes first; the court's own move back
    # says nothing of the town any more, but gives its kingdom a capital again.
    assert [(end.o, end.at, end.by) for end in ends] == [(ids["a"], on(132, 104), ids["court"])]
    days = [fact.op for fact in _facts(rows, ids["n2"], Predicate.CAPITAL_OF)
            if fact.at == on(132, 104)]
    assert days == [FactOp.END, FactOp.SET]
    assert [_capitals(rows, ids["c1"], on(132, day)) for day in (199, 200)] == [[], [ids["a"]]]
    # Without the war the town stays with its kingdom until the court moves away.
    rows = _rows(world, {ids["war"]: None})
    assert [_capitals(rows, ids["n2"], on(132, day)) for day in (199, 200)] == [[ids["a"]], []]


def test_a_kingdom_has_the_capital_it_moved_to_last(world: World) -> None:
    """The court of B moves to Mill in 132 and on in 140."""
    ids, b = world.ids, world.ids["b"]
    rows = _century(world)
    rows = _with(rows, ids["early"], kind=EventKind.COURT_MOVED, caused_by=())
    rows = replace(rows, facts=(
        *rows.facts, _seat(world, FactOp.END, "n2", b, on(140, 30), "early"),
        _seat(world, FactOp.SET, "f1", b, on(140, 30), "early")))
    found, court = _forecast(_century(world, 100), rows), ids["court"]

    def seats(lines: Lines, *at: StandardDate) -> list[list[str]]:
        facts = [fact for century in found.edited(lines).rows for fact in century.facts
                 if fact.p is Predicate.CAPITAL_OF and fact.o == b]
        return [[name for name in ("f1", "f2", "n2") for fact in holds_at(facts, day)
                 if fact.s == ids[name]] for day in at]

    days = on(132, 103), on(132, 104), on(140, 29), on(140, 30), on(141, 1)
    assert seats({}, *days) == [["f2"], ["n2"], ["n2"], ["f1"], ["f1"]]
    # Without the first move the second leaves the capital before it; moved past the second
    # it is the last.
    assert seats({court: None}, *days) == [["f2"], ["f2"], ["f2"], ["f1"], ["f1"]]
    assert seats({court: on(141, 1)}, *days) == [["f2"], ["f2"], ["f2"], ["f1"], ["n2"]]


def test_a_town_is_the_high_seat_of_one_faith_and_a_faith_has_many(world: World) -> None:
    ids, seat = world.ids, Predicate.HIGH_SEAT_OF
    other = Identity.parse("faith-0000000000zz")
    rows = replace(_century(world), facts=(
        _seat(world, FactOp.SET, "h", ids["way"], on(132, 98), "war", seat),
        _seat(world, FactOp.SET, "n1", ids["way"], on(132, 101), "mill_sack", seat),
        _seat(world, FactOp.SET, "h", other, on(140, 50), "gorm_raid", seat),
        _seat(world, FactOp.END, "h", ids["way"], on(150), "left", seat)))
    facts = _forecast(rows).edited({}).rows[0].facts
    for year, faith in ((133, ids["way"]), (141, other), (151, other)):
        assert {(fact.s, fact.o) for fact in holds_at(facts, on(year, 1))} == {
            (ids["h"], faith), (ids["n1"], ids["way"])}


def test_what_moves_past_the_century_is_filed_where_it_stands(world: World) -> None:
    ids = world.ids
    second, third = _edited(world, {ids["fd_w1"]: on(201, 5)}).rows
    assert (second.year, third.year) == (200, 300)
    assert ids["fd_w1"] not in _events(second) and [e.id for e in third.events] == [ids["fd_w1"]]
    assert [entity.id for entity in third.entities] == [ids["w1"]]
    assert {(fact.p, fact.at) for fact in third.facts} == {
        (Predicate.STATE, on(201, 5)), (Predicate.BELONGS_TO, on(201, 5))}
    # The century before is over, and still nothing in it names what has not begun.
    present = cut((second, third), on(201, 4))
    assert all(ids["w1"] not in {who.id for who in event.who}
               for rows in present for event in rows.events)
    assert not present[1].entities and not present[1].facts


# What has begun stays


def _with_part(world: World, start: StandardDate) -> CenturyRows:
    """The second century with a part of the war that comes on a day of its own."""
    return _with(_century(world), world.ids["unrest120"], part_of=world.ids["war"], start=start)


def test_a_part_in_the_past_stays_there(world: World) -> None:
    ids, war, part = world.ids, world.ids["war"], world.ids["unrest120"]
    rows = _with_part(world, on(132, 90))
    lines = _change(world, on(132, 89), rows=rows).shifted(war, on(132, 118))
    assert _forecast(rows).starts(lines)[part] == on(132, 110)  # still to come: it goes along
    changes: tuple[Callable[[Edits], Lines], ...] = (
        lambda edits: edits.shifted(war, on(132, 118)), lambda edits: edits.cancelled(war))
    for change in changes:
        lines = change(_change(world, on(132, 95), rows=rows))
        assert lines.keys() == {war, part} and lines[part] == on(132, 90)
        starts = _forecast(rows).starts(lines)
        assert starts[part] == on(132, 90) and starts.get(ids["mill_sack"]) != on(132, 101)
        assert _change(world, on(132, 95), lines, rows).restored(war) == {}
    # Without the war, and before it, the part names none: the pages' book would refuse it.
    edited = _forecast(rows).edited(lines).rows
    before = cut(_forecast(rows).edited({}).rows, on(132, 95))
    assert [_events(found[0])[part].part_of for found in (edited, before)] == [None, None]
    # Nor does anything come to lie in it.
    with pytest.raises(ValueError, match=f"{part} goes with it and would begin on 132, day 95"):
        _change(world, on(132, 95), rows=_with_part(world, on(132, 97))).shifted(
            war, on(132, 96))


def test_what_named_a_cancelled_thing_before_the_change_stays(world: World) -> None:
    ids = world.ids
    parted, rise = ids["parted"], ids["rise"]
    lines = _change(world, on(136, 1)).cancelled(rise)
    assert lines == {rise: None, parted: on(135, 200)}
    rows = _rows(world, lines)
    assert [who.id for who in _events(rows)[parted].who] == [ids["b"]]
    assert _change(world, on(136, 1), lines).restored(rise) == {}
    # Also when the build gives the day before the campaign began only as a year.
    drawn = _forecast(_with(_century(world), parted, start=on(135)))
    begun = {"began": on(136, 1), "present": on(136, 1), "last": on(200, D)}
    lines = Edits(drawn, {}, **begun).cancelled(rise)
    assert lines.keys() == {rise, parted} and Edits(drawn, lines, **begun).restored(rise) == {}
    # Cancelled before the partition: it never came, and does not come back afterwards.
    lines = _change(world, on(134, 1)).cancelled(rise)
    assert lines == {rise: None}
    assert _change(world, on(134, 1), lines).restored(rise) == {}
    lines = _change(world, on(136, 1), lines).restored(rise)
    assert lines == {parted: None}
    assert _starts(world, lines, "parted")[0] is None and _starts(world, lines, "rise")[0]


def test_a_change_leaves_no_line_that_changes_nothing(world: World) -> None:
    ids, now = world.ids, on(132, 81)
    war, sack, court = ids["war"], ids["mill_sack"], ids["court"]
    fall, heir = ids["fall"], ids["heir"]
    day, = _starts(world, {}, "fall")
    assert day is not None and day.day is not None
    later, latest = on(133, day.day), on(134, 1)
    # Moved there and back.
    lines = _change(world, now).shifted(sack, on(132, 105))
    assert lines == {sack: on(132, 105)}
    assert _change(world, now, lines).shifted(sack, on(132, 101)) == {}
    assert _change(world, now).shifted(war, on(132, 98)) == {}
    # Cancelled before what it goes with.
    lines = _change(world, now, _change(world, now).cancelled(court)).cancelled(war)
    assert lines == {war: None} == _change(world, now, lines).cancelled(war)
    # The lines `advance` wrote for both houses, and the present before them again.
    drawn: Lines = {fall: day, heir: day}
    assert _change(world, now, drawn).shifted(fall, later) == {fall: later}
    assert _change(world, now, drawn).cancelled(fall) == {fall: None}
    with pytest.raises(ValueError, match="has not been shifted or cancelled"):
        _change(world, now, drawn).restored(fall)
    # The house that followed a fall the game master had moved goes along, also back.
    shifted: Lines = {fall: later, heir: later}
    assert _change(world, now, shifted).shifted(fall, latest) == {fall: latest}
    assert _change(world, now, shifted).restored(fall) == {}
    # One set on another day keeps it, also where that is the day of the build.
    own: Lines = {fall: later, heir: day}
    assert _change(world, now, own).shifted(fall, latest) == {fall: latest, heir: day}
    # What `advance` has written of the time played stays.
    assert _change(world, later, drawn).cancelled(ids["rise"]) == {**drawn, ids["rise"]: None}


def test_a_cancelled_event_whose_day_has_passed_takes_a_new_day(world: World) -> None:
    ids = world.ids
    war, sack = ids["war"], ids["mill_sack"]
    edits = _change(world, on(133, 1), {war: None})
    with pytest.raises(ValueError, match=f"^{war} would begin on 132, day 98, which has passed; "
                                         "give it a new day with --shift.$"):
        edits.restored(war)
    assert edits.start(war) == on(132, 98)
    lines = edits.shifted(war, on(133, 40))
    assert lines == {war: on(133, 40)}
    assert _starts(world, lines, "war", "mill_sack", "court") == [
        on(133, 40), on(133, 43), on(133, 46)]
    # It has a day again, but still not the one that has passed.
    with pytest.raises(ValueError, match="which has passed"):
        _change(world, on(133, 1), lines).restored(war)
    with pytest.raises(ValueError, match="would begin on 132, day 300; what is to come begins"):
        edits.shifted(war, on(132, 300))
    with pytest.raises(ValueError, match="goes with it and would begin on 201, day 2; what is"):
        edits.shifted(war, on(200, 356))
    with pytest.raises(ValueError, match=f"{sack} is out because {war} is cancelled"):
        edits.shifted(sack, on(133, 9))


def test_a_kingdom_left_without_a_capital_is_listed(world: World) -> None:
    """A's court leaves c1 for f1 and B's moves in there later; A's move cancelled, B's
    leaves A without a capital. What leaves a kingdom without one in the build is not told."""
    ids, century = world.ids, _century(world)
    rows = replace(century, facts=(
        *(fact for fact in century.facts if fact.p is not Predicate.CAPITAL_OF),
        _seat(world, FactOp.SET, "c1", ids["a"], on(120), "away"),
        _seat(world, FactOp.END, "c1", ids["a"], on(132, 104), "court"),
        _seat(world, FactOp.SET, "f1", ids["a"], on(132, 104), "court"),
        _seat(world, FactOp.SET, "c1", ids["b"], on(132, 200), "home")))
    left = [("home", Why.WITHOUT_CAPITAL, "a", None)]
    assert _misfits(world, {}, rows) == []
    assert [m for m in _misfits(world, {ids["court"]: None}, rows)
            if m[1] is Why.WITHOUT_CAPITAL] == left
    assert _misfits(world, {ids["court"]: on(132, 199)}, rows) == []
    # Later than the other's move it leaves the kingdom without one for a day only.
    assert left[0] in _misfits(world, {ids["court"]: on(132, 201)}, rows)
    without = replace(rows, facts=tuple(f for f in rows.facts if f.by != ids["court"]))
    assert _misfits(world, {ids["court"]: None}, without) == []
