"""Faith (LW-B6): founding, schisms, the creed of courts, belief, seats and wars of faith."""

import hashlib
import json
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from jsonschema import Draft202012Validator
from numpy.typing import NDArray

from map_maker.history.adapters.scenario_files import encode_scenario, scenario_from_bytes
from map_maker.history.domain.chance import Salt
from map_maker.history.domain.ids import authored
from map_maker.history.domain.overrides import Override
from map_maker.history.domain.record import EntityKind, EventKind, FactOp, Predicate
from map_maker.history.domain.scenario import FaithEntry, Scenario, faith_defaults
from map_maker.history.domain.selectors import Point
from map_maker.history.domain.settings import Settings
from map_maker.history.domain.state import Snapshot
from map_maker.history.pipeline import faith
from map_maker.history.pipeline.draws import HashDraws
from map_maker.history.pipeline.potential import RuleGraph
from map_maker.history.pipeline.world import check_overrides, settings_at

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]

SETTINGS = Settings()
STEP_DEG = 0.1  # places lie this far apart along the equator (10.5 km)
LINK_H = 10.0


class Fixed:
    """Draws that are the same number everywhere: 0 takes every chance, 0.999 none."""

    def __init__(self, value: float) -> None:
        self.value = value

    def uniform(self, keys: I64, year: int, salt: Salt) -> F64:
        return np.full(len(keys), self.value)

    def normal(self, keys: I64, year: int, salt: Salt) -> F64:
        return np.zeros(len(keys))

    def gumbel(self, keys: I64, year: int, salt: Salt) -> F64:
        return np.zeros(len(keys))


ALWAYS, NEVER = Fixed(0.0), Fixed(0.999)


def world(size: int, cuts: tuple[int, ...] = (), hours: float = LINK_H) -> faith.FaithGround:
    """Places 0..size-1 in a row along the equator, each linked to the next by ``hours``
    of rule, except across the sea after each place in ``cuts``."""
    links: list[list[int]] = [[] for _ in range(size)]
    for i in range(size - 1):
        if i not in cuts:
            links[i].append(i + 1)
            links[i + 1].append(i)
    ptr = np.zeros(size + 1, dtype=np.int64)
    ptr[1:] = np.cumsum([len(n) for n in links])
    nbr = np.array([j for n in links for j in sorted(n)], dtype=np.int64)
    graph = RuleGraph(ptr, nbr, np.full(len(nbr), hours))
    lon = np.arange(size, dtype=np.float64) * STEP_DEG
    return faith.FaithGround(graph, faith.unit_vectors(lon, np.zeros(size)), 6000.0)


def at(node: int) -> Point:
    return Point(node * STEP_DEG, 0.0)


def entry(key: str, founded: int, place: Point | None, parent: str | None = None,
          schism: bool = False, **own: Any) -> FaithEntry:
    values: dict[str, Any] = {**faith_defaults(SETTINGS), **own}
    return FaithEntry(authored("faith", key), founded, place,
                      None if parent is None else authored("faith", parent),
                      schism=schism or parent is not None, **values)


def realm(own: list[int], hearts: list[int], pred: list[int] | None = None,
          crown: list[int] | None = None) -> faith.Realm:
    count = len(hearts)
    return faith.Realm(np.array(own, dtype=np.int64), np.array(hearts, dtype=np.int64),
                       np.array(pred if pred is not None else [-1] * count, dtype=np.int64),
                       np.array(crown if crown is not None else range(count), dtype=np.int64))


def state_with(ground: faith.FaithGround, book: faith.FaithBook,
               belief: dict[int, int]) -> faith.FaithState:
    start = faith.FaithState.start(ground.size, book)
    values = start.belief.copy()
    for node, g in belief.items():
        values[node] = g
    holy = start.holy.copy()
    for g in set(belief.values()) - {0}:
        holy[g] = min(n for n, h in belief.items() if h == g)
    return replace(start, belief=values, holy=holy)


def parts(*runs: tuple[int, int]) -> dict[int, int]:
    """Belief by place: each run holds its faith up to (not with) its end."""
    out: dict[int, int] = {}
    start = 0
    for end, g in runs:
        out.update(dict.fromkeys(range(start, end), g))
        start = end
    return out


# Founding


def test_a_faith_is_founded_in_the_century_of_its_year_at_the_nearest_town() -> None:
    ground = world(40)
    book = faith.FaithBook.of([entry("lamp", 450, at(4), found_h=25.0)])
    start = faith.FaithState.start(40, book)
    towns, served = np.array([3, 20], dtype=np.int64), np.array([5e4, 9e4])
    early, none = faith.found(400, SETTINGS, book, ALWAYS, ground, start, towns, served)
    assert none == () and (early.belief == 0).all() and early.holy[1] == -1
    after, founded = faith.found(500, SETTINGS, book, ALWAYS, ground, start, towns, served)
    assert founded == ((1, 3),)
    assert np.flatnonzero(after.belief == 1).tolist() == [1, 2, 3, 4, 5]  # 25 hours around
    assert after.holy[1] == 3
    assert after.high.held() == {3: (1, 500)} and after.seats.held() == {3: (1, 500)}
    again, twice = faith.found(600, SETTINGS, book, ALWAYS, ground, after, towns, served)
    assert twice == () and np.array_equal(again.belief, after.belief)


def test_a_faith_planned_before_the_first_kingdoms_is_founded_with_them() -> None:
    # Centuries 100 and 200 settled no kingdom, so no faith stage ran in them.
    ground = world(40)
    book = faith.FaithBook.of([
        entry("ash", 250, at(20), parent="lamp"),  # a schism listed before its parent
        entry("lamp", 150, at(4), found_h=25.0),
        entry("oak", 380, at(30), parent="lamp"),
    ])
    towns, served = np.array([3, 20, 30], dtype=np.int64), np.array([5e4, 9e4, 2e4])
    start = faith.FaithState.start(40, book)
    first, founded = faith.found(300, SETTINGS, book, ALWAYS, ground, start, towns, served)
    assert founded == ((2, 3),)  # late, in this century; the schism waits for its parent
    assert first.holy.tolist() == [-1, -1, 3, -1] and first.high.held() == {3: (2, 300)}
    after, founded = faith.found(400, SETTINGS, book, ALWAYS, ground, first, towns, served)
    assert founded == ((1, 20), (3, 30)) and after.parent[[1, 3]].tolist() == [2, 2]
    assert book.founded.tolist() == [0, 250, 150, 380]  # the scenario's years stand


def test_an_override_of_a_setting_the_faiths_read_once_is_refused() -> None:
    own = Scenario("planet", overrides=(Override({"FAITH_ZEAL": 3.0}, start=500),))
    with pytest.raises(ValueError, match="a faith's own numbers are set on the faith"):
        check_overrides(own)
    plan = Scenario("planet", overrides=(Override({"FAITH_COUNT": 2}, until=900),))
    with pytest.raises(ValueError, match="once for a build"):
        settings_at(plan, 500)
    each = Scenario("planet", overrides=(Override({"FAITH_ADOPT": 0.9}, start=500),))
    assert [settings_at(each, y).faith.faith_adopt for y in (400, 500)] == [
        SETTINGS.faith.faith_adopt, 0.9]


def test_a_faith_with_no_place_is_founded_in_land_of_its_own() -> None:
    ground = world(60)
    book = faith.FaithBook.of([entry("lamp", 500, at(5)), entry("wheel", 800, None)])
    held = state_with(ground, book, dict.fromkeys(range(2, 9), 1))
    towns = np.array([5, 12, 50], dtype=np.int64)
    served = np.array([9e4, 8e4, 2e3])  # the near town is far larger
    rules = SETTINGS.with_values({"FAITH_FAR_H": 100.0})
    _, founded = faith.found(800, rules, book, ALWAYS, ground, held, towns, served)
    assert founded == ((2, 50),)  # the only town more than 100 hours from the first faith
    nowhere = SETTINGS.with_values({"FAITH_FAR_H": 1000.0})
    _, founded = faith.found(800, nowhere, book, ALWAYS, ground, held, towns, served)
    assert founded == ((2, 5),)  # none is far: the greatest town, by its people


def test_a_schism_of_its_place_splits_from_the_faith_held_there() -> None:
    ground = world(30)
    book = faith.FaithBook.of([entry("lamp", 500, at(5)), entry("ash", 900, at(10),
                                                                schism=True)])
    held = state_with(ground, book, dict.fromkeys(range(0, 20), 1))
    after, founded = faith.found(900, SETTINGS, book, ALWAYS, ground, held,
                                 np.array([10], dtype=np.int64), np.array([1e4]))
    assert founded == ((2, 10),) and after.parent[2] == 1
    # The first faith was founded far away and nobody near holds it.
    bare = replace(faith.FaithState.start(30, book), holy=np.array([-1, 29, -1]))
    after, founded = faith.found(900, SETTINGS, book, ALWAYS, ground, bare,
                                 np.array([10], dtype=np.int64), np.array([1e4]))
    assert founded == ((2, 10),)
    assert after.parent[2] == 0  # among the old ways it splits from nothing


# The creed of courts


def test_a_court_takes_the_faith_of_most_of_its_people() -> None:
    ground = world(10)
    book = faith.FaithBook.of([entry("lamp", 100, at(0)), entry("wheel", 100, at(9))])
    state = state_with(ground, book, {0: 1, 1: 1, 2: 2, 3: 2, 4: 2, 5: 0})
    people = np.ones(10)
    kingdoms = realm([0, 0, 0, 0, 0, 0, -1, -1, -1, -1], [3])
    got = faith.courts(500, SETTINGS, book, NEVER, ground, state, kingdoms, people, None, ())
    assert got.creed.tolist() == [2]  # three of six hold the second faith
    assert got.share[0].tolist() == pytest.approx([1 / 6, 2 / 6, 3 / 6])


def test_a_court_that_goes_on_keeps_its_faith_until_its_people_turn() -> None:
    ground = world(10)
    book = faith.FaithBook.of([entry("lamp", 100, at(0)), entry("wheel", 100, at(9))])
    kingdoms = realm([0] * 10, [4], pred=[0])
    people = np.ones(10)
    half = state_with(ground, book, parts((5, 2), (9, 1)))
    kept = faith.courts(500, SETTINGS, book, NEVER, ground, half, kingdoms, people,
                        np.array([1], dtype=np.int64), ())
    assert kept.creed.tolist() == [1] and not kept.turned.any()  # most, but under 0.6
    most = state_with(ground, book, parts((7, 2), (10, 1)))
    turned = faith.courts(500, SETTINGS, book, NEVER, ground, most, kingdoms, people,
                          np.array([1], dtype=np.int64), ())
    assert turned.creed.tolist() == [2] and turned.turned.tolist() == [True]


def test_a_client_court_may_take_its_crowns_faith() -> None:
    ground = world(10)
    book = faith.FaithBook.of([entry("lamp", 100, at(0)), entry("wheel", 100, at(9),
                                                                lord_turns=0.5)])
    state = state_with(ground, book, parts((5, 1), (10, 2)))
    kingdoms = realm([0] * 5 + [1] * 5, [2, 7], pred=[0, 1], crown=[1, 1])
    before = np.array([1, 2], dtype=np.int64)
    people = np.ones(10)
    bows = faith.courts(500, SETTINGS, book, Fixed(0.4), ground, state, kingdoms, people,
                        before, ())
    stays = faith.courts(500, SETTINGS, book, Fixed(0.6), ground, state, kingdoms, people,
                         before, ())
    assert bows.creed.tolist() == [2, 2] and bows.bowed.tolist() == [True, False]
    assert stays.creed.tolist() == [1, 2]


def test_a_schism_splits_a_share_of_the_courts_of_its_parent_near_it() -> None:
    ground = world(60)
    book = faith.FaithBook.of([entry("lamp", 100, at(0)),
                               entry("ash", 900, at(10), parent="lamp", schism_h=150.0,
                                     schism_share=0.5)])
    state = state_with(ground, book, dict.fromkeys(range(60), 1))
    kingdoms = realm([k // 10 for k in range(60)], [5, 15, 25, 35, 45, 55],
                     pred=[0, 1, 2, 3, 4, 5])
    before = np.ones(6, dtype=np.int64)
    after, founded = faith.found(900, SETTINGS, book, NEVER, ground, state,
                                 np.array([10], dtype=np.int64), np.array([1e4]))
    people = np.ones(60)
    taken = faith.courts(900, SETTINGS, book, Fixed(0.3), ground, after, kingdoms, people,
                         before, founded)
    # The court at the place takes it; of the others only those within 150 hours.
    assert taken.creed.tolist() == [2, 2, 2, 1, 1, 1]
    assert taken.split == 2 and taken.by_founding.tolist() == [2, 2, 2, 0, 0, 0]
    kept = faith.courts(900, SETTINGS, book, Fixed(0.7), ground, after, kingdoms, people,
                        before, founded)
    assert kept.creed.tolist() == [1, 2, 1, 1, 1, 1] and kept.split == 0


# Belief over the land


def test_belief_spreads_along_travel_and_stops_at_the_sea() -> None:
    ground = world(40, cuts=(19,))
    book = faith.FaithBook.of([entry("lamp", 100, at(10), mission_h=55.0)])
    state = state_with(ground, book, {10: 1})
    own = np.full(40, -1, dtype=np.int64)
    belief, moved = faith.spread(500, SETTINGS, book, NEVER, ground, state, own,
                                 np.zeros(0, dtype=np.int64))
    assert np.flatnonzero(belief == 1).tolist() == list(range(5, 16))  # 50 h each way
    assert moved["reached"] == 10
    farther = replace(state, belief=belief)
    belief, _ = faith.spread(600, SETTINGS, book, NEVER, ground, farther, own,
                             np.zeros(0, dtype=np.int64))
    assert np.flatnonzero(belief == 1).tolist() == list(range(0, 20))  # not over the sea


def test_people_take_their_courts_faith_and_kin_faiths_turn_fast() -> None:
    ground = world(6, cuts=(0, 1, 2, 3, 4))  # no word travels
    book = faith.FaithBook.of([entry("lamp", 100, at(0), convert=0.2),
                               entry("ash", 900, at(5), parent="lamp", convert=0.2),
                               entry("wheel", 100, at(3), convert=0.2)])
    state = state_with(ground, book, {1: 1, 2: 1, 3: 3, 4: 0})
    state = replace(state, parent=np.array([0, 0, 1, 0], dtype=np.int64))
    own = np.array([0, 0, 0, 0, 0, -1], dtype=np.int64)
    creed = np.array([2], dtype=np.int64)
    # Draw 0.5: below the adoption share (0.6), above the conversion share (0.2).
    belief, moved = faith.spread(500, SETTINGS, book, Fixed(0.5), ground, state, own, creed)
    assert belief.tolist() == [2, 2, 2, 3, 2, 0]
    assert moved == {"took_court": 2, "converted": 2, "reached": 0, "won": 0, "changed": 4}


def test_a_young_faith_wins_people_of_another_faith() -> None:
    ground = world(20)
    book = faith.FaithBook.of([entry("lamp", 100, at(0)),
                               entry("wheel", 500, at(19), mission_h=100.0, young=2,
                                     rival_mission=0.3)])
    state = state_with(ground, book, parts((15, 1), (20, 2)))
    own = np.full(20, -1, dtype=np.int64)
    none = np.zeros(0, dtype=np.int64)
    young, moved = faith.spread(600, SETTINGS, book, NEVER, ground, state, own, none)
    assert np.flatnonzero(young == 2).tolist() == list(range(12, 20)) and moved["won"] == 3
    old, moved = faith.spread(700, SETTINGS, book, NEVER, ground, state, own, none)
    assert np.array_equal(old, state.belief) and moved["won"] == 0


# Seats


def test_high_seats_stand_apart_and_stay_while_their_town_stands() -> None:
    ground = world(60)
    book = faith.FaithBook.of([entry("lamp", 100, at(0)), entry("wheel", 100, at(59))])
    state = state_with(ground, book, dict.fromkeys(range(60), 1))
    towns = np.array([0, 10, 20, 40], dtype=np.int64)
    size = np.array([6e3, 9e3, 7e3, 3e3])
    rules = SETTINGS.with_values({"FAITH_HIGH_KM": 150.0, "FAITH_SEAT_KM": 50.0})
    seats, high, made = faith.high_seats(500, rules, book, ground, state, towns, size)
    # 10 is the greatest; 20 and 0 lie 105 km from it, too near for a high seat but not
    # for a seat; 40 is too small.
    assert high.held() == {10: (1, 500)} and made == (10,)
    assert seats.held() == {10: (1, 500), 0: (1, 500), 20: (1, 500)}
    turned = replace(state, belief=np.full(60, 2, dtype=np.int16), seats=seats, high=high)
    seats, high, made = faith.high_seats(600, rules, book, ground, turned, towns, size)
    assert high.held()[10] == (1, 500) and seats.held()[0] == (1, 500)  # they stay
    gone = faith.high_seats(700, rules, book, ground, turned, towns[1:], size[1:])
    assert 0 not in gone[0].held() and 10 in gone[1].held()


# Rule across a frontier and wars of faith


def test_rule_costs_more_hours_across_a_frontier_of_faith() -> None:
    ground = world(4)
    belief = np.array([1, 1, 2, 0], dtype=np.int16)
    ruled = faith.rule_hours(ground.graph, belief, 40.0)
    extra = ruled.hours - ground.graph.hours
    src, nbr = ground.graph.sources(), ground.graph.nbr
    crossing = {(int(a), int(b)) for a, b, e in zip(src, nbr, extra, strict=True) if e}
    assert crossing == {(1, 2), (2, 1)} and set(extra.tolist()) == {0.0, 40.0}
    assert faith.rule_hours(ground.graph, belief, 0.0) is ground.graph


def test_a_new_client_of_another_faith_is_a_war_of_faith() -> None:
    lord = np.array([-1, 0, 0, 0, -1], dtype=np.int64)
    pred = np.array([0, 1, 2, -1, 4], dtype=np.int64)
    lord_before = np.array([-1, -1, 0, -1, -1], dtype=np.int64)
    creed = np.array([1, 2, 2, 2, 1], dtype=np.int64)
    wars = faith.holy_wars(SETTINGS, lord, pred, lord_before, creed)
    # 2 was already its client, 3 is a new kingdom: only 1 was subjected by arms.
    assert wars == (faith.HolyWar(0, 1, 0, 1),)
    assert faith.holy_wars(SETTINGS.with_values({"FAITH_HOLY": 0.0}), lord, pred,
                           lord_before, creed) == ()
    same = faith.holy_wars(SETTINGS, lord, pred, lord_before, np.ones(5, dtype=np.int64))
    assert same == ()


# Planned faiths and the scenario


def test_planned_faiths_spread_their_years_and_resolve_into_the_scenario() -> None:
    scenario = Scenario("planet")
    seed = 7
    resolved = faith.resolve(scenario, seed)
    years = [f.founded for f in resolved.faiths]
    # Each in a year of the century its place in the plan falls in, drawn by hash.
    centuries = [-(-year // 100) * 100 for year in years]
    assert centuries == [500, 800, 1100, 1300, 1600, 1900, 1800, 2100, 2400, 2700]
    assert len({year % 100 for year in years}) > 3
    assert [f.schism for f in resolved.faiths] == [False] * 6 + [True] * 4
    assert all(f.place is None and f.parent is None for f in resolved.faiths)
    assert all(0.0 <= f.convert <= 1.0 and f.zeal >= 1.0 for f in resolved.faiths)
    assert len({f.id for f in resolved.faiths}) == 10
    assert faith.resolve(scenario, seed) == resolved
    again = scenario_from_bytes(encode_scenario(resolved))
    assert again.faiths == resolved.faiths
    document = json.loads(encode_scenario(resolved))
    written = document["faiths"]
    assert written[6]["parent"] == "auto" and written[0]["place"] is None
    schema = json.loads((Path(__file__).resolve().parents[1] / "schemas" / "history"
                         / "scenario-v1.schema.json").read_text(encoding="utf-8"))
    errors = Draft202012Validator(schema).iter_errors(document)  # pyright: ignore[reportUnknownMemberType]
    assert [str(error.message) for error in errors] == []
    listed = replace(scenario, faiths=(entry("lamp", 500, at(1)),))
    assert faith.resolve(listed, seed) is listed
    off = replace(scenario, settings=SETTINGS.with_values({"FAITH": False}))
    assert faith.resolve(off, seed).faiths == ()


def test_a_faith_with_a_parent_is_a_schism() -> None:
    with pytest.raises(ValueError, match="so it is a schism"):
        FaithEntry(authored("faith", "ash"), 900, None, authored("faith", "lamp"),
                   **faith_defaults(SETTINGS))  # pyright: ignore[reportArgumentType]


# Rows


def test_rows_of_a_founding_and_of_courts_that_convert() -> None:
    ground = world(40)
    book = faith.FaithBook.of([entry("lamp", 100, at(0)),
                               entry("ash", 900, at(20), parent="lamp", schism_h=500.0,
                                     schism_share=1.0)])
    state = state_with(ground, book, dict.fromkeys(range(40), 1))
    old = state.high.held()
    state = replace(state, high=faith.Seats.of({**old, 20: (1, 100)}))
    towns = np.array([20, 30], dtype=np.int64)
    town_ids = (authored("town", "big"), authored("town", "small"))
    kingdoms = realm([k // 20 for k in range(40)], [20, 30], pred=[0, -1])
    got = faith.faith_court(900, SETTINGS, book, ALWAYS, ground, state, towns,
                            np.array([1e4, 1e3]), kingdoms, np.ones(40),
                            np.array([1], dtype=np.int64))
    ids = (authored("kingdom", "old"), authored("kingdom", "new"))
    record = faith.court_record(900, book, ground, state, got, kingdoms,
                                np.array([1], dtype=np.int64), ids, towns, town_ids)
    (made,) = record.entities
    assert made.id == book.ids[1] and made.kind is EntityKind.FAITH
    assert made.attrs == {"sub_kind": "schism"}
    schism = next(e for e in record.events if e.kind is EventKind.SCHISM)
    assert [p.role for p in schism.who] == ["faith", "parent"]
    converted = next(e for e in record.events if e.kind is EventKind.COURT_CONVERTED)
    assert converted.caused_by == (schism.id,) and record.converted[0] is converted
    seats = [(f.op, f.o) for f in record.facts if f.p is Predicate.HIGH_SEAT_OF]
    assert seats == [(FactOp.END, book.ids[0]), (FactOp.SET, book.ids[1])]
    creeds = {f.s: (f.o, f.by) for f in record.facts if f.p is Predicate.CREED}
    assert creeds == {ids[0]: (book.ids[1], converted.id), ids[1]: (book.ids[1], None)}
    wars = faith.war_record(900, ground, (faith.HolyWar(0, 1, 0, -1),),
                            kingdoms.hearts, ids, record.converted)
    (war,) = wars.events
    assert war.kind is EventKind.WAR_OF_FAITH and war.caused_by == (converted.id,)


def test_land_rows_name_each_new_high_seat() -> None:
    ground = world(40)  # the towns lie 377 km apart: both are high seats
    book = faith.FaithBook.of([entry("lamp", 100, at(0))])
    state = state_with(ground, book, dict.fromkeys(range(40), 1))
    towns = np.array([2, 38], dtype=np.int64)
    got = faith.faith_land(500, SETTINGS, book, NEVER, ground, state,
                           np.full(40, -1, dtype=np.int64), np.zeros(0, dtype=np.int64), towns,
                           np.array([9e3, 8e3]))
    record = faith.land_record(500, book, got, towns,
                               (authored("town", "a"), authored("town", "b")))
    assert [(f.s.key, f.o) for f in record.facts] == [("a", book.ids[0]), ("b", book.ids[0])]


# Repeats and the snapshot


def run_centuries(seed: int) -> tuple[list[str], faith.FaithState]:
    ground = world(80, cuts=(59,))
    book = faith.FaithBook.of([
        entry("lamp", 200, at(10)), entry("wheel", 400, None),
        entry("ash", 600, None, schism=True, schism_share=0.5),
    ])
    draws = HashDraws(seed)
    state = faith.FaithState.start(80, book)
    towns = np.array([10, 30, 50, 70], dtype=np.int64)
    size = np.array([2e4, 1.5e4, 9e3, 6e3])
    own = np.array([k // 20 for k in range(80)], dtype=np.int64)
    kingdoms = realm(own.tolist(), [10, 30, 50, 70], pred=[0, 1, 2, 3], crown=[0, 0, 2, 3])
    creed: I64 | None = None
    hashes: list[str] = []
    for year in range(100, 900, 100):
        court = faith.faith_court(year, SETTINGS, book, draws, ground, state, towns, size,
                                  kingdoms, np.ones(80), creed)
        land = faith.faith_land(year, SETTINGS, book, draws, ground, court.state, own,
                                court.creed, towns, size)
        state, creed = land.state, court.creed
        digest = hashlib.sha256(state.belief.tobytes() + court.creed.tobytes()
                                + state.high.node.tobytes() + state.seats.node.tobytes())
        hashes.append(digest.hexdigest())
    return hashes, state


def test_a_repeat_run_gives_identical_hashes() -> None:
    first, state = run_centuries(11)
    second, _ = run_centuries(11)
    assert first == second
    assert (state.holy[1:] >= 0).all()  # every faith was founded
    other, _ = run_centuries(12)
    assert other != first


def test_the_state_round_trips_through_a_snapshot() -> None:
    _, state = run_centuries(11)
    book = faith.FaithBook.of([entry("lamp", 200, at(10)), entry("wheel", 400, None),
                               entry("ash", 600, None, schism=True)])
    snapshot = Snapshot.of(800, {**state.columns(),
                                 faith.CREED: np.array([1, 2], dtype=np.int16)})
    back = faith.FaithState.of(snapshot, 80, book)
    assert np.array_equal(back.belief, state.belief) and back.belief.dtype == np.int16
    assert np.array_equal(back.holy, state.holy) and np.array_equal(back.parent, state.parent)
    assert back.seats.held() == state.seats.held() and back.high.held() == state.high.held()
    assert faith.creeds_of(snapshot) is not None
    empty = faith.FaithState.of(Snapshot.empty(0), 80, book)
    assert (empty.belief == 0).all() and (empty.holy == -1).all()
    assert faith.creeds_of(Snapshot.empty(0)) is None
