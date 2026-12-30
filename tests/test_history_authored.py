"""Authored events and overrides (LW-E1) on the small synthetic world: a union for exactly
its years, a war set by hand, a faith that rises as set, clients held or freed, land kept
divided, a province that breaks away, people and harvest, a kingdom scope found by a
selector; history before an entry unchanged; an entry that cannot be honoured stops the
build."""

import json
from hashlib import sha256
from math import acos, cos, radians, sin
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from history_ground import synthetic_ground
from numpy.typing import NDArray
from test_history_dating import violations
from test_history_state_facts import PREDICATES, Held, before_birth, mismatches, replay

from map_maker.history.adapters.build_files import read_build, read_century, read_snapshot
from map_maker.history.adapters.record_files import encode_rows, read_events
from map_maker.history.adapters.scenario_files import scenario_from_bytes
from map_maker.history.application.build import check_scenario, run
from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.fates import Fate
from map_maker.history.domain.ground import Ground
from map_maker.history.domain.ids import Identity, generated_of
from map_maker.history.domain.overrides import Circle, Override, Scope, ScopeKind
from map_maker.history.domain.record import (
    Authored,
    EntityKind,
    Event,
    EventKind,
    Origin,
    Place,
)
from map_maker.history.domain.scenario import Scenario
from map_maker.history.domain.selectors import Point
from map_maker.history.domain.settings import Settings
from map_maker.history.domain.state import CENTURY_YEARS, Snapshot
from map_maker.history.pipeline import authored, dating, relations, step, unions
from map_maker.history.pipeline.authored import AuthoredError, Entry, Overrides
from map_maker.history.pipeline.draws import HashDraws
from map_maker.history.pipeline.unions import UnionTable
from map_maker.history.pipeline.world import World

RADIUS_KM = 6000.0
FAITH = {"id": "faith-the-dawn", "founded": 150, "place": {"lon": 108.98, "lat": 11.58}}
BASE: dict[str, Any] = {"schema": "history-scenario-v1", "planet": "synthetic",
                        "span": {"first": 100, "last": 600}, "faiths": [FAITH]}

UNION = (79.16, -6.13, 1200.0)
WAR = ((-86.49, 13.52), (-99.01, 19.25))
PREACHED = (-77.0, -5.64, 700.0)
FREED = (-110.0, -12.0, 900.0)
HELD = (110.0, 25.0, 800.0)
DIVIDED = (20.0, -12.0, 1000.0)
FAMINE = (117.17, 9.38, 400.0)

AUTHORED: dict[str, Any] = BASE | {
    "overrides": [
        {"set": {"DIVISION": "divided"}, "from": 300,
         "scope": {"circle": {"lon": DIVIDED[0], "lat": DIVIDED[1], "km": DIVIDED[2]}}},
        {"set": {"REVOLT": 0.0, "REVOLT_FAITH": 0.0, "REVOLT_FREE": 0.0}, "from": 300,
         "scope": {"circle": {"lon": HELD[0], "lat": HELD[1], "km": HELD[2]}}},
        {"set": {"YIELD": 0.0, "YIELD_FREE": False}, "from": 300,
         "scope": {"kingdom": {"holds": {"lon": FAMINE[0], "lat": FAMINE[1]}}}},
    ],
    "events": [
        {"id": "event-the-unification", "kind": "union", "start": {"year": 260},
         "lasts": {"years": 200}, "where": {"lon": UNION[0], "lat": UNION[1], "km": UNION[2]},
         "outcome": {"outlasts": False}},
        {"id": "event-the-long-war", "kind": "custom", "start": {"year": 310},
         "lasts": {"years": 250},
         "who": [{"role": "defender", "select": {"holds": {"lon": WAR[0][0], "lat": WAR[0][1]}}},
                 {"role": "attacker", "select": {"holds": {"lon": WAR[1][0], "lat": WAR[1][1]}}}],
         "effects": [{"lever": "relation", "target": {"role": "attacker"},
                      "relation": "hostile", "with": "defender"},
                     {"lever": "strength", "target": {"role": "attacker"}, "factor": 1.2}]},
        {"id": "event-the-preaching", "kind": "custom", "start": {"year": 240},
         "cause": {"kind": "divine", "by": "deity-the-dawn-bringer"},
         "where": {"lon": PREACHED[0], "lat": PREACHED[1], "km": PREACHED[2]},
         "effects": [{"lever": "belief", "faith": "faith-the-dawn",
                      "target": {"lon": PREACHED[0], "lat": PREACHED[1], "km": PREACHED[2]}}]},
        {"id": "event-the-court-turns", "kind": "court_converted", "start": {"year": 245},
         "lasts": {"years": 300},
         "who": [{"role": "court", "select": {"holds": {"lon": PREACHED[0], "lat": PREACHED[1]}}},
                 {"role": "faith", "id": "faith-the-dawn"}]},
        {"id": "event-the-great-rising", "kind": "client_rose", "start": {"year": 450},
         "where": {"lon": FREED[0], "lat": FREED[1], "km": FREED[2]},
         "outcome": {"winner": "client"}},
        {"id": "event-the-famine", "kind": "custom", "start": {"year": 520, "day": 100},
         "lasts": {"years": 3}, "cause": {"kind": "natural"},
         "effects": [{"lever": "harvest", "factor": 0.5,
                      "target": {"lon": FAMINE[0], "lat": FAMINE[1], "km": FAMINE[2]}},
                     {"lever": "people", "share": 0.2,
                      "target": {"lon": FAMINE[0], "lat": FAMINE[1], "km": FAMINE[2]}}]},
    ],
    "deities": [{"id": "deity-the-dawn-bringer"}],
}


def scenario(doc: dict[str, Any]) -> Scenario:
    return scenario_from_bytes(json.dumps(doc).encode(), "test.scenario.json")


@pytest.fixture(scope="module")
def ground() -> Ground:
    return synthetic_ground()


def build(ground: Ground, doc: dict[str, Any], destination: Path, last: int = 600,
          checked: list[str] | None = None) -> Path:
    """A build of ``doc``; with ``checked``, every century's dated rows are held to the
    rules of dating and the problems listed there."""
    made = scenario(doc)
    check_scenario(made)
    date = dating.date

    def check(undated: dating.Undated, first: dating.Dated | None = None) -> dating.Dated:
        dated = date(undated, first)
        if checked is not None:
            checked.extend(f"{undated.year}: {v}" for v in violations(undated, dated))
        return dated

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(dating, "date", check)
        return run(ground, made, step.Step(World.of(ground, made)), 100, last, resolved=b"x",
                   seed=made.seed, destination=destination)


@pytest.fixture(scope="module")
def base(ground: Ground, tmp_path_factory: pytest.TempPathFactory) -> Path:
    return build(ground, BASE, tmp_path_factory.mktemp("authored") / "base.history")


@pytest.fixture(scope="module")
def dated() -> list[str]:
    return []


@pytest.fixture(scope="module")
def made(ground: Ground, tmp_path_factory: pytest.TempPathFactory, dated: list[str]) -> Path:
    return build(ground, AUTHORED, tmp_path_factory.mktemp("authored") / "made.history",
                 checked=dated)


# -- helpers ---------------------------------------------------------------------------------


def unit(lon: float, lat: float) -> np.ndarray[Any, np.dtype[np.float64]]:
    phi, lam = radians(lat), radians(lon)
    return np.array([cos(phi) * cos(lam), cos(phi) * sin(lam), sin(phi)])


def km(ground: Ground, node: int, lon: float, lat: float) -> float:
    dot = float(np.clip(ground.mesh.xyz[node] @ unit(lon, lat), -1.0, 1.0))
    return RADIUS_KM * acos(dot)


def holder(ground: Ground, snapshot: Snapshot, lon: float, lat: float) -> int:
    node = int(np.argmax(ground.mesh.xyz @ unit(lon, lat)))
    return int(snapshot.tables["place"].columns["kingdom"][node])


def hearts_in(ground: Ground, snapshot: Snapshot, circle: tuple[float, float, float]
              ) -> list[int]:
    hearts = snapshot.tables["kingdom"].columns["heart"]
    return [k for k, h in enumerate(hearts.tolist())
            if km(ground, h, circle[0], circle[1]) <= circle[2]]


def events(path: Path, year: int) -> list[Event]:
    return list(read_century(read_build(path), year).events)


def files(path: Path, year: int) -> dict[str, str]:
    folder = path / "centuries" / f"{year:04d}"
    return {f.name: sha256(f.read_bytes()).hexdigest() for f in sorted(folder.iterdir())}


AUTHOR = {Identity.parse(e["id"]) for e in AUTHORED["events"]}


def caused_by(event: Event, name: str) -> bool:
    return Identity.parse(name) in event.caused_by


# -- the build with authored entries ----------------------------------------------------------


def test_history_before_the_first_entry_is_unchanged(base: Path, made: Path) -> None:
    for year in (100, 200):
        assert files(made, year) == files(base, year)
    assert files(made, 300) != files(base, 300)


def test_every_century_is_dated_by_the_rules_and_authored_rows_keep_their_dates(
    made: Path, dated: list[str]
) -> None:
    assert dated == []
    rows = {e.id: (y, e) for y in range(100, 700, 100) for e in events(made, y)
            if e.origin is Origin.AUTHORED}
    assert set(rows) == AUTHOR
    for entry in AUTHORED["events"]:
        year, row = rows[Identity.parse(entry["id"])]
        start = entry["start"]
        assert (row.start.year, row.start.day) == (start["year"], start.get("day"))
        assert row.start.precision is (Precision.DAY if "day" in start else Precision.YEAR)
        assert year - CENTURY_YEARS < row.start.year <= year  # written in its century once
        assert row.authored is not None
        fates = {f.entry.id: f for f in read_century(read_build(made), year).fates}
        fit = fates[row.id].fit  # the fit is part of the entry's fate, not of its row
        assert fit is not None and 0.0 <= fit.score <= 1.0 and fit.text


def test_the_facts_of_state_replay_to_every_snapshot(ground: Ground, made: Path) -> None:
    build_ = read_build(made)
    world = World.of(ground, scenario(AUTHORED))
    held = Held()
    born: dict[Identity, StandardDate] = {}
    for record in build_.centuries:
        century = read_century(build_, record.year)
        born |= {e.id: e.born for e in century.entities}
        assert before_birth(century.facts, born) == []
        assert replay(held, [f for f in century.facts if f.p in PREDICATES]) == []
        assert mismatches(held, read_snapshot(build_, record.year), world.lon, world.lat) == []


def test_a_union_holds_its_circle_for_exactly_its_years(
    ground: Ground, base: Path, made: Path
) -> None:
    built, plain = read_build(made), read_build(base)
    for year in (300, 400, 500):
        snapshot = read_snapshot(built, year)
        head = holder(ground, snapshot, UNION[0], UNION[1])
        assert hearts_in(ground, snapshot, UNION) == [head]
        assert len(hearts_in(ground, read_snapshot(plain, year), UNION)) > 3
    unions = read_snapshot(built, 400).tables["union"].columns
    assert 260 in unions["since"].tolist()
    assert 260 not in read_snapshot(built, 500).tables["union"].columns["since"].tolist()
    assert len(hearts_in(ground, read_snapshot(built, 600), UNION)) > 3  # settled anew
    wars = [e for e in events(made, 300) if caused_by(e, "event-the-unification")]
    assert wars and {e.kind for e in wars} == {EventKind.CONQUEST}
    assert all(260 <= e.start.year <= 300 for e in wars)
    ended = [e for e in events(made, 500) if e.kind is EventKind.UNION_BROKE
             and caused_by(e, "event-the-unification")]
    assert len(ended) == 1 and ended[0].start.year == 460
    row = next(e for e in events(made, 300) if e.id == Identity.parse("event-the-unification"))
    assert [p.role for p in row.who] == ["unifier"]
    assert row.authored is not None and row.authored.outcome == {"outlasts": False}


def test_a_war_set_by_hand_holds_on_every_last_day_of_its_years(ground: Ground, made: Path
                                                                ) -> None:
    built = read_build(made)
    for year in (400, 500):
        snapshot = read_snapshot(built, year)
        a = holder(ground, snapshot, WAR[1][0], WAR[1][1])
        b = holder(ground, snapshot, WAR[0][0], WAR[0][1])
        crown = snapshot.tables["kingdom"].columns["crown"]
        code = snapshot.tables["kingdom"].columns["code"]
        assert crown[a] != crown[b]
        assert code[crown[a], crown[b]] == relations.Code.HOSTILE
    # Its years end in 560: the snapshot of 600 is the rules', and the war is honoured there.
    fate = next(f for f in read_century(built, 600).fates
                if f.entry.id == Identity.parse("event-the-long-war"))
    assert (fate.fate, fate.notes) == (Fate.HONOURED, ())
    row = next(e for e in events(made, 400) if e.id == Identity.parse("event-the-long-war"))
    assert {p.role for p in row.who} == {"attacker", "defender"}
    assert {str(x.lever) for x in row.effects} == {"relation", "strength"}


def test_a_faith_rises_as_set(ground: Ground, base: Path, made: Path) -> None:
    built = read_build(made)
    near: NDArray[np.bool_] = ground.mesh.xyz @ unit(PREACHED[0], PREACHED[1]) >= cos(
        PREACHED[2] / RADIUS_KM)

    def held(path: Path, year: int) -> float:
        belief: NDArray[np.int16] = read_snapshot(read_build(path), year).tables[
            "place"].columns["belief"]
        return int(np.count_nonzero(belief[near] == 1)) / int(np.count_nonzero(near))

    for year in (300, 400):
        assert held(made, year) > 0.9 > held(base, year)
    for year in (300, 400, 500, 600):
        snapshot = read_snapshot(built, year)
        court = holder(ground, snapshot, PREACHED[0], PREACHED[1])
        assert int(snapshot.tables["kingdom"].columns["creed"][court]) == 1
    rows = events(made, 300)
    turned = next(e for e in rows if e.id == Identity.parse("event-the-court-turns"))
    assert {p.role for p in turned.who} == {"court", "faith"}
    generated = [e for e in rows if e.kind is EventKind.COURT_CONVERTED and
                 e.origin is Origin.GENERATED and any(p.id == turned.who[0].id
                                                      for p in e.who if p.role == "court")]
    assert generated == []  # the authored row is the conversion
    preaching = next(e for e in rows if e.id == Identity.parse("event-the-preaching"))
    assert preaching.authored is not None and preaching.authored.cause == "divine"
    assert preaching.authored.cause_by == Identity.parse("deity-the-dawn-bringer")


def test_clients_rise_and_go_free_as_set(ground: Ground, made: Path) -> None:
    snapshot = read_snapshot(read_build(made), 500)
    rose = [e for e in events(made, 500) if e.kind is EventKind.CLIENT_ROSE
            and caused_by(e, "event-the-great-rising")]
    assert rose
    ids = [generated_of(EntityKind.KINGDOM, int(k))
           for k in snapshot.tables["kingdom"].columns["identity"].tolist()]
    lord = snapshot.tables["kingdom"].columns["lord"]
    for event in rose:
        client = next(p.id for p in event.who if p.role == "client")
        assert lord[ids.index(client)] == -1


def test_clients_held_by_an_override_never_rise(ground: Ground, base: Path, made: Path) -> None:
    def risen(path: Path) -> int:
        count = 0
        for year in (300, 400, 500, 600):
            for event in events(path, year):
                if event.kind is EventKind.CLIENT_ROSE:
                    where = event.where
                    assert where.lon is not None and where.lat is not None
                    angle = acos(float(np.clip(unit(where.lon, where.lat)
                                               @ unit(HELD[0], HELD[1]), -1, 1)))
                    count += RADIUS_KM * angle <= HELD[2]
        return count

    assert risen(base) > 0 and risen(made) == 0


def test_land_set_divided_holds_more_kingdoms(ground: Ground, base: Path, made: Path) -> None:
    built, plain = read_build(made), read_build(base)
    for year in (300, 400, 500, 600):
        mine = len(hearts_in(ground, read_snapshot(built, year), DIVIDED))
        theirs = len(hearts_in(ground, read_snapshot(plain, year), DIVIDED))
        assert mine > theirs


def test_a_famine_kills_and_lowers_the_harvest(ground: Ground, base: Path, made: Path) -> None:
    row = next(e for e in events(made, 600) if e.id == Identity.parse("event-the-famine"))
    killed = next(float(x.numbers["killed"]) for x in row.effects if str(x.lever) == "people")
    near = ground.mesh.xyz @ unit(FAMINE[0], FAMINE[1]) >= cos(FAMINE[2] / RADIUS_KM)
    low = {path: read_snapshot(read_build(path), 600).tables["place"].columns["people_low"]
           for path in (base, made)}
    assert killed > 0 and float(low[made][near].sum()) < float(low[base][near].sum())
    # It is a cut of the decade of 520, which ends in 520: a fifth of the people then.
    assert float(low[made][near].sum()) <= 4 * killed * (1 + 1e-9)


def test_a_kingdom_scope_is_found_once_and_carried(ground: Ground, made: Path) -> None:
    built = read_build(made)
    found = {year: read_snapshot(built, year).tables.get("authored_scope")
             for year in (200, 300, 400, 600)}
    assert found[200] is None
    first = found[300]
    assert first is not None and first.columns["override"].tolist() == [2]
    snapshot = read_snapshot(built, 300)
    kingdom = holder(ground, snapshot, FAMINE[0], FAMINE[1])
    key = int(snapshot.tables["kingdom"].columns["identity"][kingdom])
    for year in (300, 400, 600):
        table = found[year]
        assert table is not None and table.columns["kingdom"].tolist() == [key]


# -- a province and a union that outlasts its years ------------------------------------------


def test_a_province_breaks_away_from_a_union_set_by_hand(ground: Ground, tmp_path: Path
                                                        ) -> None:
    province = (81.09, -13.11)
    doc = BASE | {"events": [
        {"id": "event-the-unification", "kind": "union", "start": {"year": 260},
         "lasts": {"years": 100}, "where": {"lon": UNION[0], "lat": UNION[1], "km": UNION[2]}},
        {"id": "event-the-breaking", "kind": "province_rose", "start": {"year": 380},
         "who": [{"role": "province",
                  "select": {"holds": {"lon": province[0], "lat": province[1]}}}],
         "outcome": {"winner": "province"}},
    ]}
    checked: list[str] = []
    path = build(ground, doc, tmp_path / "province.history", last=400, checked=checked)
    assert checked == []
    snapshot = read_snapshot(read_build(path), 400)
    rose = [e for e in events(path, 400) if e.kind is EventKind.PROVINCE_ROSE
            and caused_by(e, "event-the-breaking")]
    assert len(rose) == 1
    assert any(p.role == "kingdom" for p in rose[0].who)  # it broke away
    union = holder(ground, snapshot, UNION[0], UNION[1])
    assert holder(ground, snapshot, province[0], province[1]) != union
    assert 260 in snapshot.tables["union"].columns["since"].tolist()  # it outlasts its years


# -- entries that cannot be honoured ----------------------------------------------------------


@pytest.mark.parametrize(("entry", "match"), [
    ({"id": "event-the-drowned-union", "kind": "union", "start": {"year": 150},
      "where": {"lon": 0.0, "lat": -80.0, "km": 500}}, "nobody holds the union's place"),
    ({"id": "event-the-lost-war", "kind": "custom", "start": {"year": 150},
      "who": [{"role": "a", "select": {"holds": {"lon": 0.0, "lat": -80.0}}}],
      "effects": [{"lever": "strength", "target": {"role": "a"}, "factor": 2.0, "years": 5}]},
     "Nobody holds"),
    ({"id": "event-the-unknown-client", "kind": "client_rose", "start": {"year": 150},
      "who": [{"role": "client", "id": "kingdom-0000000000ab"}]}, "is no kingdom"),
])
def test_an_entry_that_cannot_be_honoured_stops_the_build(
    ground: Ground, tmp_path: Path, entry: dict[str, Any], match: str
) -> None:
    with pytest.raises(AuthoredError, match=rf"{entry['id']} \(events\[0\]\).*200.*{match}"):
        build(ground, BASE | {"events": [entry]}, tmp_path / "refused.history", last=300)
    assert not (tmp_path / "refused.history" / "manifest.json").exists()


@pytest.mark.parametrize(("doc", "match"), [
    ({"events": [{"id": "event-the-battle", "kind": "battle", "start": {"year": 300}}]},
     "LW-F1"),
    ({"events": [{"id": "event-the-ward", "kind": "custom", "start": {"year": 300},
                  "effects": [{"lever": "protect", "target": "town-silverford",
                               "harms": ["raid"]}]}]}, "LW-E4"),
    ({"events": [{"id": "event-the-quake", "kind": "earthquake", "start": {"year": 300}}]},
     "LW-E3"),
    ({"events": [{"id": "event-the-war", "kind": "conquest", "start": {"year": 300}}]},
     "relation lever"),
    ({"events": [{"id": "event-the-union", "kind": "union", "start": {"year": 300},
                  "where": {"lon": 1.0, "lat": 2.0}}]}, "'km'"),
    ({"events": [{"id": "event-the-rising", "kind": "client_rose", "start": {"year": 300}}]},
     "names its 'client'"),
    ({"events": [{"id": "event-the-likely", "kind": "custom", "start": {"year": 300},
                  "strength": "likely", "odds": 2.0,
                  "effects": [{"lever": "strength", "target": "kingdom-0000000000ab",
                               "factor": 2.0, "years": 10}]}]}, "only a rising"),
    ({"events": [{"id": "event-the-late", "kind": "custom", "start": {"year": 700},
                  "effects": [{"lever": "strength", "target": "kingdom-0000000000ab",
                               "factor": 2.0, "years": 10}]}]}, "outside the history"),
    ({"entities": [{"id": "town-silverford", "kind": "town", "born": {"year": 150},
                    "where": {"lon": 1.0, "lat": 2.0}}]}, "not placed"),
    ({"facts": [{"s": "town-0000000000ab", "p": "high_seat_of", "o": "faith-the-dawn",
                 "at": {"year": 200}}]}, "not applied"),
    ({"overrides": [{"set": {"WAR_RAID": 0.5}, "scope": {"circle": {
        "lon": 1, "lat": 2, "km": 100}}}]}, "for the whole world only"),
    ({"overrides": [{"set": {"DIVISION": "united"}, "scope": {"kingdom": {
        "holds": {"lon": 1, "lat": 2}}}}]}, "before the century's kingdoms"),
])
def test_what_no_rule_honours_is_refused_before_the_build(doc: dict[str, Any], match: str
                                                          ) -> None:
    with pytest.raises(ValueError, match=match):
        check_scenario(scenario(BASE | doc))


# -- pieces ------------------------------------------------------------------------------------


def test_an_entry_acts_in_the_centuries_its_years_touch() -> None:
    made = scenario(AUTHORED)
    entries = {e.event.id.key: e for e in authored.entries(made)}
    union = entries["the-unification"]
    assert [y for y in range(100, 700, 100) if union.active(y)] == [300, 400, 500]
    assert [y for y in range(100, 700, 100) if union.begins(y)] == [300]
    famine = entries["the-famine"]
    assert [y for y in range(100, 700, 100) if famine.active(y)] == [600]
    preaching = entries["the-preaching"]  # an instant
    assert (preaching.start, preaching.end) == (240 * 360, 241 * 360)
    assert [y for y in range(100, 700, 100) if preaching.active(y)] == [300]
    assert isinstance(union, Entry) and union.end == 460 * 360


def test_land_is_divided_or_united_by_the_narrowest_override() -> None:
    xyz = np.array([unit(0.0, 0.0), unit(5.0, 0.0), unit(40.0, 0.0)])
    rivers = np.array([True, False, True])
    wide = Scope(ScopeKind.CIRCLE, circle=Circle(Point(0.0, 0.0), 2000.0))
    near = Scope(ScopeKind.CIRCLE, circle=Circle(Point(0.0, 0.0), 100.0))
    made = Scenario("synthetic", overrides=(
        Override({"DIVISION": "divided"}, wide), Override({"DIVISION": "united"}, near)))
    divided = Overrides(made, 300, RADIUS_KM).divided(rivers, xyz, None, ())
    assert divided.tolist() == [False, True, True]
    plain = Overrides(Scenario("synthetic"), 300, RADIUS_KM).divided(rivers, xyz, None, ())
    assert plain is rivers


def test_settings_are_resolved_per_kingdom_only_where_a_scoped_override_sets_them() -> None:
    near = Scope(ScopeKind.CIRCLE, circle=Circle(Point(0.0, 0.0), 500.0))
    made = Scenario("synthetic", overrides=(Override({"REVOLT": 0.0}, near, start=300),))
    places = [Point(0.0, 0.0), Point(60.0, 0.0)]
    assert Overrides(made, 200, RADIUS_KM).local(("REVOLT",), places, [None] * 2,
                                                 [None] * 2) is None
    local = Overrides(made, 300, RADIUS_KM).local(("REVOLT", "RISE"), places, [None] * 2,
                                                  [None] * 2)
    assert local is not None and set(local.values) == {"REVOLT"}
    assert [local.number("REVOLT", k, 9.0) for k in (0, 1)] == [0.0, 0.3]
    assert local.number("RISE", 0, 9.0) == 9.0


def test_an_authored_row_keeps_what_was_authored_through_a_file(tmp_path: Path) -> None:
    row = Event(Identity.parse("event-the-long-war"), EventKind.CUSTOM,
                StandardDate(310, None, Precision.YEAR), None, Place(at=Identity.parse(
                    "kingdom-0000000000ab")), (), (), None, (), Origin.AUTHORED, 0.5, 0.0,
                Authored("must", None, "divine", Identity.parse("deity-the-dawn"),
                         {"winner": "client"}))
    path = tmp_path / "events.jsonl"
    path.write_bytes(encode_rows([row]))
    assert read_events(path) == (row,)
    with pytest.raises(ValueError, match="only an authored event"):
        Event(row.id, row.kind, row.start, None, row.where, (), (), None, (),
              Origin.GENERATED, 0.0, 0.0, row.authored)


def test_a_union_set_by_hand_whose_place_was_nobodys_goes_on_from_its_head() -> None:
    radius = 6000.0
    lon = np.radians(np.arange(6) * 100.0 / (radius * np.pi / 180.0))
    unit = np.stack((np.cos(lon), np.sin(lon), np.zeros(6)), axis=1)
    own = np.array([0, 0, 1, 1, 2, 2], dtype=np.int64)
    hearts = np.array([0, 2, 4], dtype=np.int64)
    previous = np.array([0, -1, 1, 1, 2, 2], dtype=np.int64)  # the place, node 1, was nobody's
    pin = unions.Pin(1, 750, np.array([True] * 4 + [False] * 2), 900, True,
                     Identity.parse("event-the-unification"))
    merger = unions.merge(800, Settings(), HashDraws(1), UnionTable.none(), own, hearts,
                          np.ones(6) * 1e6, previous_own=previous, courts_before=None,
                          unit=unit, radius_km=radius, pins=(pin,))
    assert merger.own.tolist() == [0, 0, 0, 0, 1, 1]
    assert merger.merged is not None and merger.merged.by_arms.tolist() == [True]
    assert merger.merged.founders.tolist() == [0]
    assert merger.pinned_by == (Identity.parse("event-the-unification"),)
    assert merger.unions.since.tolist() == [750]
