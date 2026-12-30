"""One century of a history after another (LW-B9a), its rows dated (LW-B9b), on the small
synthetic world."""

from dataclasses import replace
from hashlib import sha256
from pathlib import Path

import numpy as np
import pytest
from history_ground import synthetic_ground
from test_history_dating import Counts, violations

from map_maker.history.adapters.build_files import read_build, read_century, read_snapshot
from map_maker.history.adapters.record_files import encode_rows
from map_maker.history.application.build import continue_from, run
from map_maker.history.domain.dates import Precision
from map_maker.history.domain.ground import Ground
from map_maker.history.domain.overrides import Circle, Override, Scope, ScopeKind
from map_maker.history.domain.record import EventKind, Lever
from map_maker.history.domain.scenario import Scenario
from map_maker.history.domain.selectors import Point
from map_maker.history.domain.settings import Settings
from map_maker.history.domain.state import CENTURY_YEARS, Snapshot
from map_maker.history.pipeline import (
    dating,
    faith,
    people,
    relations,
    state_facts,
    step,
    towns,
)
from map_maker.history.pipeline.world import World, settings_at

SCENARIO = Scenario("synthetic")
RESOLVED = b"the synthetic scenario"
FIRST, LAST = 100, 600


@pytest.fixture(scope="module")
def ground() -> Ground:
    return synthetic_ground()


@pytest.fixture(scope="module")
def world(ground: Ground) -> World:
    return World.of(ground, SCENARIO)


def build(ground: Ground, first: int, last: int, destination: Path) -> Path:
    """A build of the synthetic scenario with a world of its own, as a new run makes."""
    return run(ground, SCENARIO, step.Step(World.of(ground, SCENARIO)), first, last,
               resolved=RESOLVED, seed=SCENARIO.seed, destination=destination)


@pytest.fixture(scope="module")
def whole(ground: Ground, tmp_path_factory: pytest.TempPathFactory) -> Path:
    return build(ground, FIRST, LAST, tmp_path_factory.mktemp("builds") / "whole.history")


def files(path: Path) -> dict[str, str]:
    """The hash of every file of every century of a build."""
    return {str(f.relative_to(path)): sha256(f.read_bytes()).hexdigest()
            for f in sorted((path / "centuries").rglob("*")) if f.is_file()}


def test_kingdoms_towns_and_relations_appear_and_the_rows_stay_in_their_century(
    whole: Path,
) -> None:
    made = read_build(whole)
    assert [c.year for c in made.centuries] == list(range(FIRST, LAST + 1, CENTURY_YEARS))
    first: dict[str, int] = {}
    for record in made.centuries:
        snapshot = read_snapshot(made, record.year)
        century = read_century(made, record.year)
        seen = {
            "kingdoms": snapshot.table("kingdom").rows > 0,
            "towns": snapshot.table("town").rows > 0,
            "clients": snapshot.has(relations.LORD) and bool((snapshot[relations.LORD] >= 0).any()),
            "leagues": snapshot.table("league").rows > 0,
            "roads": snapshot.table("road").rows > 0,
            "wars": any(e.kind is EventKind.CONQUEST for e in century.events),
        }
        for what, there in seen.items():
            if there:
                first.setdefault(what, record.year)
        assert record.algorithms[step.STAGE] == step.ALGORITHM
        assert record.algorithms[towns.ROADS_STAGE] == towns.ROADS_ALGORITHM
        assert record.algorithms[dating.STAGE] == dating.ALGORITHM
        # Every row is dated inside its century, and wars to the day.
        years = [*(e.start.year for e in century.events), *(e.born.year for e in century.entities),
                 *(f.at.year for f in century.facts)]
        assert all(record.year - CENTURY_YEARS < y <= record.year for y in years)
        assert all(e.start.precision is Precision.DAY for e in century.events
                   if e.kind is EventKind.RAID)
    assert first == {"kingdoms": 100, "towns": 100, "clients": 100, "roads": 100,
                     "leagues": 200, "wars": 200}


def test_a_repeat_gives_the_same_bytes(ground: Ground, whole: Path, tmp_path: Path) -> None:
    again = build(ground, FIRST, LAST, tmp_path / "again.history")
    assert files(again) == files(whole)


def test_a_run_stopped_and_continued_equals_one_that_ran_through(
    ground: Ground, whole: Path, tmp_path: Path
) -> None:
    short = build(ground, FIRST, 300, tmp_path / "short.history")
    continued = continue_from(short, 300, ground, SCENARIO, step.Step(World.of(ground, SCENARIO)),
                              LAST, resolved=RESOLVED, seed=SCENARIO.seed,
                              destination=tmp_path / "continued.history")
    assert files(continued) == files(whole)


def test_an_early_century_steps_after_later_ones_in_one_world(ground: Ground, whole: Path
                                                              ) -> None:
    made = read_build(whole)
    world = World.of(ground, SCENARIO)
    for year in (500, 600):  # the world now keeps the schedules of 300 to 600
        step.century(read_snapshot(made, year - CENTURY_YEARS), world, SCENARIO, year)
    early = step.century(read_snapshot(made, 100), world, SCENARIO, 200).century()
    # The build closes the facts of state that name what the century ended (LW-R1).
    early = state_facts.OpenFacts.of([read_century(made, 100).facts]).closed(early)
    stored = read_century(made, 200)
    assert encode_rows(early.events) == encode_rows(stored.events)
    assert encode_rows(early.facts) == encode_rows(stored.facts)
    assert early.snapshot.tables.keys() == read_snapshot(made, 200).tables.keys()


def test_the_causes_between_stages_name_rows_of_the_century(
    world: World, whole: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    made = read_build(whole)
    previous = read_snapshot(made, 500)
    seen: list[tuple[dating.Undated, dating.Dated]] = []
    date = dating.date

    def spy(undated: dating.Undated, first: dating.Dated | None = None) -> dating.Dated:
        seen.append((undated, date(undated, first)))
        return seen[-1][1]

    monkeypatch.setattr(dating, "date", spy)
    work = step.century(previous, world, SCENARIO, 600)
    (early, first), (undated, dated) = seen
    counts = Counts()
    assert violations(early, first) == [] and violations(undated, dated, counts) == []
    assert counts.wars == len(work.plans) > 0 and counts.sacks > 0 and counts.shortened == 0
    assert dict(work.dated) == dated.rows
    # The first dating's rows keep their dates; a town's lasting loss moves to the earliest
    # of its sacks by arms.
    after = {e.id: e for rows in dated.rows.values() for e in rows.events}
    was = {e.id: e for rows in first.rows.values() for e in rows.events}
    assert {i: replace(after[i], effects=()) for i in was} == {
        i: replace(e, effects=()) for i, e in was.items()}
    assert {after[i].kind for i in set(after) - set(was)} <= {
        EventKind.SACK, EventKind.COURT_MOVED, EventKind.ABSORBED, EventKind.UNION_BROKE,
        EventKind.UNION}
    for stage, rows in first.rows.items():
        assert dated.rows[stage].entities == rows.entities
        assert dated.rows[stage].facts == rows.facts
    assert work.century().snapshot.tables.keys() == read_snapshot(made, 600).tables.keys()
    events = {e.id: e for e in work.events()}
    parents = {d.parent for d in work.plundered.drafts}
    assert work.results and work.same_date and work.fixed
    for result, wars in work.results.items():
        assert result in events and set(wars) <= set(events[result].caused_by)
        assert all(war in events for war in wars)
    assert parents <= set(events)
    for row, partner in work.same_date.items():
        assert {events[row].kind, events[partner].kind} in (
            {EventKind.HOUSE_FELL, EventKind.KINGDOM_ENDED},
            {EventKind.HOUSE_BEGAN, EventKind.KINGDOM_BEGAN})
    assert all(501 <= year <= 600 for year in work.fixed.values())
    for event in events.values():
        if event.kind is EventKind.HOUSE_FELL and event.id in work.same_date:
            assert work.same_date[event.id] in event.caused_by


def test_a_century_without_kingdoms_keeps_the_state_it_received(
    world: World, whole: Path
) -> None:
    previous = read_snapshot(read_build(whole), 500)
    nobody = np.zeros(world.size)
    work = step.century(previous, world, SCENARIO, 600,
                        given=step.Given(people=nobody, low=nobody))
    assert work.empty and work.snapshot is not None
    after = work.snapshot
    assert after.year == 600 and (after[people.PEOPLE] == 0).all()
    for name, table in previous.tables.items():
        for column, values in table.columns.items():
            if name == "place" and column.startswith("people"):
                continue
            kept = after.table(name)[column]
            if (name, column) in {(c.table, c.name) for c in step.HAPPENED}:
                assert not kept.any()
            else:
                np.testing.assert_array_equal(kept, values)
    assert previous[towns.FLAGS].any()  # the cleared flags held something
    rows = work.century()
    assert {e.kind for e in rows.events} <= {
        EventKind.DROUGHT, EventKind.COLD_SPELL, EventKind.PESTILENCE}
    for event in rows.events:
        if event.kind is EventKind.PESTILENCE:
            assert [e.lever for e in event.effects] == [Lever.PEOPLE]
    assert set(rows.algorithms) == set(step.EMPTY_STAGES)


def test_after_a_century_without_kingdoms_every_cause_names_an_event_that_exists(
    world: World, whole: Path
) -> None:
    """A kingdom a union takes was brought in by the ``absorbed`` event of the last century
    with kingdoms, which a century without kingdoms does not move."""
    made = read_build(whole)
    known = {e.id for year in (100, 200) for e in read_century(made, year).events}
    assert any(e.kind is EventKind.ABSORBED for e in read_century(made, 200).events)
    nobody = np.zeros(world.size)
    empty = step.century(read_snapshot(made, 200), world, SCENARIO, 300,
                         given=step.Given(people=nobody, low=nobody))
    assert empty.empty and empty.snapshot is not None
    known |= {e.id for e in empty.events()}
    grown = read_snapshot(made, 300)[people.PEOPLE].astype(np.float64)
    again = step.century(empty.snapshot, world, SCENARIO, 400, given=step.Given(people=grown))
    events = again.events()
    mine = {e.id for e in events}
    earlier = {c for e in events for c in e.caused_by if c not in mine}
    assert earlier and earlier <= known
    taken = [e for e in events if e.kind is EventKind.KINGDOM_ENDED and set(e.caused_by) & earlier]
    assert taken


def test_a_world_refuses_what_the_step_cannot_apply(ground: Ground) -> None:
    near = Scope(ScopeKind.CIRCLE, circle=Circle(Point(10.0, 10.0), 300.0))
    with pytest.raises(ValueError, match="for the whole world only"):
        World.of(ground, Scenario("synthetic", overrides=(Override({"WAR_RAID": 0.5}, near),)))
    World.of(ground, Scenario("synthetic", overrides=(Override({"RISE": 0.5}, near),)))
    with pytest.raises(ValueError, match="once for a build"):
        World.of(ground, Scenario("synthetic", overrides=(Override({"PASS_H": 10.0}),)))
    timed = Scenario("synthetic", overrides=(
        Override({"RISE": 0.9}, start=300, until=500), Override({"RISE": 0.1}, start=400)))
    assert [settings_at(timed, y).unions.rise for y in (200, 300, 400, 500)] == [
        Settings().unions.rise, 0.9, 0.1, 0.1]


def test_without_faiths_no_belief_or_creed_is_written(ground: Ground) -> None:
    plain = Scenario("synthetic", settings=Settings().with_values({"FAITH": False}))
    work = step.century(Snapshot.empty(0), World.of(ground, plain), plain, 100)
    assert work.snapshot is not None and work.court is None
    assert not work.snapshot.has(faith.BELIEF) and not work.snapshot.has(faith.CREED)
    assert work.snapshot.table("kingdom").rows > 0
    # The faith stages did not run, so the century records no algorithm of theirs.
    algorithms = work.century().algorithms
    assert not set(algorithms) & step.FAITH_STAGES and dating.STAGE in algorithms
