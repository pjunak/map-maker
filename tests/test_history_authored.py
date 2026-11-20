"""Authored events and overrides (LW-E1): entries and their years, overrides read per place
and per kingdom, what no rule honours, an authored row through a file."""

import json
from math import cos, radians, sin
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from map_maker.history.adapters.record_files import encode_rows, read_events
from map_maker.history.adapters.scenario_files import scenario_from_bytes
from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.overrides import Circle, Override, Scope, ScopeKind
from map_maker.history.domain.record import Authored, Event, EventKind, Fit, Origin, Place
from map_maker.history.domain.scenario import Scenario
from map_maker.history.domain.selectors import Point
from map_maker.history.pipeline import authored
from map_maker.history.pipeline.authored import AuthoredError, Entry, Overrides

RADIUS_KM = 6000.0
FAITH = {"id": "faith-the-dawn", "founded": 150, "place": {"lon": 108.98, "lat": 11.58}}
BASE: dict[str, Any] = {"schema": "history-scenario-v1", "planet": "synthetic",
                        "span": {"first": 100, "last": 600}, "faiths": [FAITH]}
EVENTS: list[dict[str, Any]] = [
    {"id": "event-the-unification", "kind": "union", "start": {"year": 260},
     "lasts": {"years": 200}, "where": {"lon": 79.16, "lat": -6.13, "km": 1200.0},
     "outcome": {"outlasts": False}},
    {"id": "event-the-preaching", "kind": "custom", "start": {"year": 240},
     "where": {"lon": -77.0, "lat": -5.64, "km": 700.0},
     "effects": [{"lever": "belief", "faith": "faith-the-dawn",
                  "target": {"lon": -77.0, "lat": -5.64, "km": 700.0}}]},
    {"id": "event-the-famine", "kind": "custom", "start": {"year": 520, "day": 100},
     "lasts": {"years": 3},
     "effects": [{"lever": "harvest", "factor": 0.5,
                  "target": {"lon": 117.17, "lat": 9.38, "km": 400.0}}]},
]


def scenario(doc: dict[str, Any]) -> Scenario:
    return scenario_from_bytes(json.dumps(doc).encode(), "test.scenario.json")


def unit(lon: float, lat: float) -> np.ndarray[Any, np.dtype[np.float64]]:
    phi, lam = radians(lat), radians(lon)
    return np.array([cos(phi) * cos(lam), cos(phi) * sin(lam), sin(phi)])


def test_an_entry_acts_in_the_centuries_its_years_touch() -> None:
    made = scenario(BASE | {"events": EVENTS})
    authored.check(made)
    entries = {e.event.id.key: e for e in authored.entries(made)}
    union = entries["the-unification"]
    assert [y for y in range(100, 700, 100) if union.active(y)] == [300, 400, 500]
    assert [y for y in range(100, 700, 100) if union.begins(y)] == [300]
    famine = entries["the-famine"]
    assert [y for y in range(100, 700, 100) if famine.active(y)] == [600]
    preaching = entries["the-preaching"]  # an instant
    assert preaching.start == preaching.end == 240.0
    assert [y for y in range(100, 700, 100) if preaching.active(y)] == [300]
    assert isinstance(union, Entry) and union.end == 460.0


@pytest.mark.parametrize(("doc", "match"), [
    ({"events": [{"id": "event-the-battle", "kind": "battle", "start": {"year": 300}}]},
     "LW-F1"),
    ({"events": [{"id": "event-the-ward", "kind": "custom", "start": {"year": 300},
                  "effects": [{"lever": "protect", "target": "town-0000000000ab",
                               "harms": ["raid"]}]}]}, "LW-E2"),
    ({"events": [{"id": "event-the-quake", "kind": "earthquake", "start": {"year": 300}}]},
     "LW-E3"),
    ({"events": [{"id": "event-the-war", "kind": "conquest", "start": {"year": 300}}]},
     "relation lever"),
    ({"events": [{"id": "event-the-union", "kind": "union", "start": {"year": 300},
                  "where": {"lon": 1.0, "lat": 2.0}}]}, "'km'"),
    ({"events": [{"id": "event-the-rising", "kind": "client_rose", "start": {"year": 300}}]},
     "names its 'client'"),
    ({"entities": [{"id": "town-silverford", "kind": "town", "born": {"year": 150},
                    "where": {"lon": 1.0, "lat": 2.0}}]}, "not placed"),
    ({"facts": [{"s": "town-0000000000ab", "p": "high_seat_of", "o": "faith-the-dawn",
                 "at": {"year": 200}}]}, "not applied"),
])
def test_what_no_rule_honours_is_refused(doc: dict[str, Any], match: str) -> None:
    with pytest.raises(AuthoredError, match=match):
        authored.check(scenario(BASE | doc))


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
                         {"winner": "client"}, Fit("The rules had it.", 0.25)))
    path = tmp_path / "events.jsonl"
    path.write_bytes(encode_rows([row]))
    assert read_events(path) == (row,)
    with pytest.raises(ValueError, match="only an authored event"):
        Event(row.id, row.kind, row.start, None, row.where, (), (), None, (),
              Origin.GENERATED, 0.0, 0.0, row.authored)
