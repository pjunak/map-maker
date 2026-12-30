"""Knowledge: the formula, its tables and the levels of a small written history (LW-G1)."""

import numpy as np
import pytest
from history_knowledge_world import PEOPLE, World, make_world

from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ids import Cell, Identity, cell_of
from map_maker.history.domain.knowledge import (
    RUMOUR_CELL_LEVEL,
    KnowledgeError,
    KnowledgeSettings,
    Level,
    Terms,
    caps,
    cell_centre,
    date_allowed,
    knowledge_settings,
    level,
    levels_of,
    opaque,
    people_importance,
    score,
    scores,
    shown_date,
)
from map_maker.history.domain.text import date_words
from map_maker.history.pipeline.knowledge import (
    Assessment,
    Knowledge,
    Observer,
    Record,
    make_weights,
)

DEFAULTS = KnowledgeSettings()


# The formula


@pytest.mark.parametrize(("case", "terms", "expected_score", "expected"), [
    ("a client's rising of 6.08 million people in 1200, seen in 3000",
     Terms(0.797, 783, 1800, 0, 0, 0), -2.9, Level.UNKNOWN),
    ("the kingdom such a rising made, standing, 9.41 million people",
     Terms(0.829, 696, 0, 0, 0, 0), 3.8, Level.KNOWN),
    ("the plunder of a town of 372 people in the same kingdom",
     Terms(0.145, 24, 12, 2, 0, 0), 1.4, Level.RUMOUR),
    ("the same plunder 150 years later", Terms(0.145, 24, 162, 2, 0, 0), -0.9, Level.UNKNOWN),
    ("a cult seated nearby", Terms(0.3, 20, 0, 0, 0, 0.8), -7.6, Level.UNKNOWN),
    ("the same cult to its members", Terms(0.3, 20, 0, 2, 0, 0.8, member=True), 4.0,
     Level.KNOWN),
    ("a secret pact of the home's kingdom", Terms(0.75, 0, 5, 2, 0, 0.5), 4.7, Level.RUMOUR),
])
def test_the_worked_cases(case: str, terms: Terms, expected_score: float,
                          expected: Level) -> None:
    assert score(terms, DEFAULTS) == pytest.approx(expected_score, abs=0.05), case
    assert level(terms, DEFAULTS) is expected, case


def test_a_kingdom_no_road_joins_is_at_most_a_rumour() -> None:
    terms = Terms(0.856, 3439, 0, 0, 0, 0)
    assert score(terms, DEFAULTS) == pytest.approx(1.8, abs=0.05)
    assert level(terms, DEFAULTS, most=Level.RUMOUR) is Level.RUMOUR
    assert level(Terms(0.9, 100, 0, 2, 0, 0), DEFAULTS, most=Level.RUMOUR) is Level.RUMOUR


def test_importance_of_people() -> None:
    assert [round(people_importance(w), 2) for w in (0, 100, 1e3, 1e4, 1e5, 1e6, 1e7, 1e9)] == \
        [0.0, 0.0, 0.17, 0.33, 0.5, 0.67, 0.83, 1.0]


def test_a_level_never_rises_with_distance_or_age_alone() -> None:
    hours = np.concatenate(([0.0], np.geomspace(0.1, 10_000, 120)))
    ages = np.concatenate(([0.0], np.geomspace(0.1, 3_000, 90)))
    steps = np.round(np.arange(0, 1.0001, 0.05), 2)
    importance, secrecy, bonds = np.meshgrid(steps, steps, np.arange(0, 6.0), indexing="ij")
    importance, secrecy, bonds = importance.ravel(), secrecy.ravel(), bonds.ravel()
    zero = np.zeros_like(importance)
    for insider, member in ((False, False), (True, False), (False, True)):
        inside = np.full(importance.shape, insider)
        members = np.full(importance.shape, member)
        cap = caps(secrecy, inside, members, DEFAULTS)
        for fixed, varied in (("age", hours), ("hours", ages)):
            before = None
            for value in varied:
                h = np.full_like(importance, value) if fixed == "age" else zero
                a = zero if fixed == "age" else np.full_like(importance, value)
                found = np.minimum(levels_of(scores(importance, h, a, bonds, zero, secrecy,
                                                    inside, members, DEFAULTS), DEFAULTS), cap)
                if before is not None:
                    assert (found <= before).all(), (fixed, value, insider, member)
                before = found


def test_secrecy_caps_and_hides() -> None:
    strong = Terms(1.0, 0, 0, 2, 0, 0.0)
    assert level(strong, DEFAULTS) is Level.DETAILED
    assert level(Terms(1.0, 0, 0, 2, 0, 0.5), DEFAULTS) is Level.RUMOUR
    assert level(Terms(1.0, 0, 0, 2, 0, 0.8), DEFAULTS) is Level.UNKNOWN
    assert level(Terms(1.0, 0, 0, 2, 0, 0.8, member=True), DEFAULTS) is Level.DETAILED
    assert level(Terms(1.0, 0, 0, 2, 0, 0.6, insider=True), DEFAULTS) is Level.DETAILED
    assert level(Terms(1.0, 0, 0, 2, 0, 1.0, member=True), DEFAULTS) is Level.UNKNOWN


def test_settings_from_the_scenario() -> None:
    assert knowledge_settings({}) == DEFAULTS
    found = knowledge_settings({
        "hours_scale": 20, "levels": {"known": 3}, "bonds": {"most": 3},
        "kinds": {"site": {"importance": 0.2}, "site/lair": {"importance": 0.15,
                                                             "secrecy": 0.3},
                  "event/raid": {"change": 0}},
        "rows": [{"id": "event-the-quiet-ward", "importance": 0.7, "secrecy": 0.9}],
        "sources": {}})
    assert (found.hours_scale, found.known, found.bonds_most) == (20, 3, 3)
    assert found.rows[Identity("event", "the-quiet-ward")].secrecy == 0.9
    assert found.resolved()["levels"] == {"rumour": 0.5, "known": 3.0, "detailed": 6.0}
    refused: list[tuple[dict[str, object], str]] = [
        ({"levels": {"known": 9}}, "levels"), ({"secrecy": {"points": -1}}, "secrecy.points"),
        ({"kinds": {"event/feast": {}}}, "kinds.event/feast"), ({"rows": [{"id": "x"}]},
                                                                "rows[0].id"),
        ({"sources": {"tavern": {}}}, "sources"), ({"hours": 1}, "unknown")]
    for bad, path in refused:
        with pytest.raises(KnowledgeError, match=path.replace("[", r"\[").replace("]", r"\]")):
            knowledge_settings(bad)


# The cut


def test_opaque_keys_hide_the_identity_and_depend_on_the_secret() -> None:
    town = Identity("town", "7k2m9qx4hd3f")
    first, again = opaque(town, b"s" * 32), opaque(town, b"s" * 32)
    other = opaque(town, b"t" * 32)
    assert first == again and first != other and first.kind == "town"
    assert first.generated and first.key != town.key


def test_dates_and_places_as_a_level_shows_them() -> None:
    day = StandardDate(1343, 187, Precision.DAY)
    assert shown_date(day, Level.RUMOUR, 1400) == StandardDate(1301, None, Precision.CENTURY)
    assert shown_date(day, Level.KNOWN, 1400) == StandardDate(1340, None, Precision.DECADE)
    assert shown_date(day, Level.KNOWN, 1500) == StandardDate(1301, None, Precision.CENTURY)
    assert shown_date(day, Level.DETAILED, 1400) == day
    placed = StandardDate(1343, None, Precision.CENTURY)
    assert shown_date(placed, Level.KNOWN, 1400) == StandardDate(1340, None, Precision.CENTURY)
    assert not date_allowed(day, Level.KNOWN, 1400)
    assert not date_allowed(StandardDate(1343, None, Precision.YEAR), Level.KNOWN, 1400)
    assert date_allowed(StandardDate(1340, None, Precision.DECADE), Level.KNOWN, 1400)
    assert not date_allowed(StandardDate(1340, None, Precision.DECADE), Level.RUMOUR, 1400)
    # What a level shows passes the leak check, whatever the years; a finer date does not.
    for observer in range(1401, 1441):
        for year in range(1250, observer):
            for precision in (Precision.YEAR, Precision.DECADE, Precision.CENTURY):
                for shown in (Level.RUMOUR, Level.KNOWN):
                    found = shown_date(StandardDate(year, None, precision), shown, observer)
                    assert date_allowed(found, shown, observer), (year, observer)
    assert not date_allowed(StandardDate(1340, None, Precision.DECADE), Level.KNOWN, 1450)
    assert not date_allowed(StandardDate(1300, None, Precision.CENTURY), Level.RUMOUR, 1400)
    # A rumour of 1312 belongs to the 14th century, as one of 1400 does.
    assert [date_words(shown_date(StandardDate(year, None, Precision.YEAR), Level.RUMOUR, 1450))
            for year in (1300, 1312, 1400)] == [
        "in the 13th century", "in the 14th century", "in the 14th century"]
    cell = cell_of(58.384, 24.983, RUMOUR_CELL_LEVEL)
    lon, lat = cell_centre(cell)
    assert cell_of(lon, lat, RUMOUR_CELL_LEVEL) == cell
    assert cell_centre(Cell(0, 0, 0, 0)) == pytest.approx((0.0, 0.0), abs=1e-12)


# Levels of a written history


@pytest.fixture(scope="module")
def world() -> World:
    return make_world()


@pytest.fixture(scope="module")
def knowledge(world: World) -> Knowledge:
    assert world.scenario is not None
    record = Record.of([(year, *world.rows[year]) for year in (100, 200)])
    weights = make_weights(record, world.scenario, world.snapshots.__getitem__, world.planet)
    return Knowledge(record, world.scenario, weights, world.snapshots.__getitem__,
                     world.planet, DEFAULTS)


def _assess(world: World, knowledge: Knowledge, home: str, year: int,
            orders: tuple[str, ...] = ()) -> Assessment:
    return knowledge.assess(Observer((world.ids[home],), StandardDate(year, None,
                                                                      Precision.YEAR),
                                     orders=tuple(world.ids[o] for o in orders)))


def _level(world: World, found: Assessment, name: str) -> Level:
    return found.level_of(world.ids[name])


def test_levels_from_the_home_and_why(world: World, knowledge: Knowledge) -> None:
    found = _assess(world, knowledge, "h", 200)
    row = {name: found.of(identity) for name, identity in world.ids.items()
           if identity in found.index}

    def terms(name: str) -> tuple[float, float, float, float]:
        k = row[name]
        return (round(float(found.importance[k]), 3), round(float(found.hours[k]), 1),
                round(float(found.age[k]), 1), float(found.bonds[k]))

    # The home is common knowledge in detail; its kingdom and house by the formula.
    assert _level(world, found, "h") is Level.DETAILED and found.forced[row["h"]]
    assert _level(world, found, "a") is Level.DETAILED
    # The village next door, 3 hours by road: 380 people, own kingdom and people.
    assert _level(world, found, "n1") is Level.KNOWN
    assert terms("n1") == (0.097, 3.0, 0.0, 2.0)
    # The capital, 26 hours away, and the great foreign city at 128 hours.
    assert _level(world, found, "c1") is Level.KNOWN
    assert _level(world, found, "f2") is Level.KNOWN and terms("f2")[3] == 1.0
    # A small foreign town on the far roads is unknown; one no road reaches walks 637 h.
    assert _level(world, found, "f1") is Level.UNKNOWN
    assert _level(world, found, "f3") is Level.UNKNOWN and terms("f3")[1] == 637.1
    # The island no road or sea lane joins is at most a rumour: its city is unknown.
    assert found.unjoined[row["i1"]] and _level(world, found, "i1") is Level.UNKNOWN
    # The empire that ended in 150 is remembered as a rumour, 50 years on.
    assert _level(world, found, "e") is Level.RUMOUR and terms("e")[2] == 50.0
    # A raid on the home's kingdom by a great kingdom is told in detail.
    assert _level(world, found, "raid") is Level.DETAILED
    # Secrets: the cult at the home is unknown, the divine ward too (capped, then low).
    assert _level(world, found, "cult") is Level.UNKNOWN
    assert found.secrecy[row["cult"]] == 0.8 and found.secrecy[row["ward"]] == 0.5
    assert _level(world, found, "ward") is Level.UNKNOWN
    # The scenario's people and race are known in detail; a deity no faith holds is not.
    assert found.level_of(PEOPLE) is Level.DETAILED
    assert found.level_of(Identity("deity", "the-lady")) is Level.UNKNOWN


def test_orders_waive_secrecy_for_their_members(world: World, knowledge: Knowledge) -> None:
    found = _assess(world, knowledge, "h", 200, orders=("cult",))
    assert _level(world, found, "cult") is Level.KNOWN


def test_a_burned_archive_hides_a_row_from_its_date(world: World,
                                                    knowledge: Knowledge) -> None:
    before = _assess(world, knowledge, "f2", 194)
    after = _assess(world, knowledge, "f2", 200)
    assert _level(world, before, "sack") is Level.KNOWN  # 12 hours away, 6 years ago
    assert after.secrecy[after.of(world.ids["sack"])] == pytest.approx(0.9)
    assert _level(world, after, "sack") is Level.UNKNOWN
    assert world.ids["burned"] not in before.index  # dated after the observer's date


def test_rows_after_the_date_are_unknown(world: World, knowledge: Knowledge) -> None:
    found = _assess(world, knowledge, "h", 100)
    for name in ("raid", "cult", "sack", "end_e"):
        assert world.ids[name] not in found.index
    assert _level(world, found, "e") >= Level.RUMOUR  # standing in 100


def test_two_homes_know_the_better_of_their_levels(world: World, knowledge: Knowledge) -> None:
    home = _assess(world, knowledge, "h", 200)
    east = _assess(world, knowledge, "f2", 200)
    both = knowledge.assess(Observer((world.ids["h"], world.ids["f2"]),
                                     StandardDate(200, None, Precision.YEAR)))
    for name in ("n1", "f1", "c1", "e", "raid", "sack"):
        assert _level(world, both, name) == max(_level(world, home, name),
                                                _level(world, east, name))
    assert _level(world, east, "f1") is Level.KNOWN  # 12 hours from the city


def test_facts_follow_their_subjects(world: World, knowledge: Knowledge) -> None:
    found = _assess(world, knowledge, "h", 200)
    first = found.entities + found.events
    by_fact = {(str(f.s), f.p.value, str(f.o) if f.o else str(f.v)): Level(int(found.level[
        first + k])) for k, f in enumerate(found.facts)}
    ids = world.ids
    assert by_fact[(str(ids["h"]), "belongs_to", str(ids["a"]))] is Level.DETAILED  # the home's
    assert by_fact[(str(ids["n1"]), "belongs_to", str(ids["a"]))] is Level.KNOWN
    assert by_fact[(str(ids["f3"]), "belongs_to", str(ids["b"]))] is Level.UNKNOWN


def test_a_home_must_stand(world: World, knowledge: Knowledge) -> None:
    with pytest.raises(ValueError, match="does not stand"):
        _assess(world, knowledge, "h", 20)
    with pytest.raises(ValueError, match="is a town"):
        Observer((world.ids["a"],), StandardDate(200, None, Precision.YEAR))
