"""The scenario document: settings, overrides, selectors and its files (LW-A2)."""

import json
import os
import re
from hashlib import sha256
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from jsonschema import Draft202012Validator

from map_maker.cli import main
from map_maker.history.adapters import scenario_files
from map_maker.history.adapters.scenario_files import (
    ScenarioFileError,
    encode_scenario,
    planet_path,
    read_scenario,
    rebased,
    scenario_from_bytes,
    scenario_sha256,
    write_scenario,
)
from map_maker.history.domain.ids import Identity, cell_of
from map_maker.history.domain.overrides import (
    Area,
    Circle,
    Override,
    Resolver,
    Scope,
    ScopeKind,
)
from map_maker.history.domain.record import EntityKind
from map_maker.history.domain.scenario import DEFAULT_RACE, SCHEMA, Scenario
from map_maker.history.domain.selectors import (
    CapitalOf,
    CrownOver,
    Holds,
    HouseOf,
    KingdomArrays,
    Nearest,
    Point,
    Role,
    SelectorError,
    StrongestNeighbourOf,
    select,
)
from map_maker.history.domain.settings import GROUPS, SETTINGS, TRAITS, Settings
from map_maker.terrain.adapters.build_identity import canonical_json
from map_maker.terrain.adapters.planet_build import PLANET_BUILD_SCHEMA, PLANET_BUILD_VERSION

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DOC: dict[str, Any] = json.loads(
    (ROOT / "schemas/history/scenario-v1.schema.json").read_text(encoding="utf-8"))
VALIDATOR = Draft202012Validator(SCHEMA_DOC)
MINIMAL = {"schema": SCHEMA, "planet": "../aethelara/planet-3200k-v32"}

# The worked example of docs/strategy/living-world/scenario.md.
WORKED_EXAMPLE: dict[str, Any] = {
    "schema": "history-scenario-v1", "planet": "../aethelara/planet-3200k-v32",
    "seed": 20261118,
    "entities": [
        {"id": "deity-the-quiet-lady", "kind": "deity"},
        {"id": "town-silverford", "kind": "town", "born": {"year": 700},
         "where": {"lon": 58.38, "lat": 24.98}}],
    "events": [
        {"id": "event-the-quiet-ward", "kind": "custom",
         "start": {"year": 800}, "lasts": {"years": 2200}, "where": {"at": "town-silverford"},
         "cause": {"kind": "divine", "by": "deity-the-quiet-lady"},
         "effects": [
             {"lever": "protect", "target": "town-silverford",
              "harms": ["raid", "sack", "conquest", "unrest", "pestilence", "drought",
                        "cold_spell", "flood"]},
             {"lever": "size_band", "target": "town-silverford", "least": 8000,
              "most": 20000}]},
        {"id": "event-battle-of-three-fords", "kind": "battle",
         "start": {"year": 1512, "day": 141, "precision": "day"}, "lasts": {"days": 2},
         "where": {"lon": 61.2, "lat": 27.4},
         "who": [{"select": {"holds": {"lon": 61.2, "lat": 27.4}}, "role": "defender"},
                 {"select": {"strongest_neighbour_of": {"role": "defender"}},
                  "role": "attacker"}],
         "outcome": {"winner": "defender"},
         "effects": [{"lever": "strength", "target": {"role": "attacker"}, "factor": 0.6,
                      "years": 50}]},
        {"id": "event-the-long-rains", "kind": "flood", "cause": {"kind": "natural"},
         "start": {"year": 1630}, "lasts": {"years": 4}, "severity": 1.5,
         "where": {"lon": 57.0, "lat": 23.0, "km": 400}}],
    "names": [{"id": "town-silverford", "name": "Silverford"}],
}

# Every top-level key in use, for round trips.
FULL: dict[str, Any] = {
    **WORKED_EXAMPLE,
    "span": {"first": 200, "last": 2500, "population": 4.0e8, "age": 300},
    "calendar": {"days_per_year": 360, "local": [{
        "id": "calendar-of-the-rivers", "used_by": ["people-lowlanders"],
        "epoch_year": 412, "new_year_day": 81,
        "months": [{"name": "Thaw", "days": 180}, {"name": "Frost", "days": 180}],
        "week": ["First", "Second"],
        "festivals": [{"name": "Lantern Night", "month": 1, "day": 1}]}]},
    "settings": {"unions": {"REVOLT": 0.5, "RISE_KM": [300, 700]},
                 "raids": {"RAID_SHARE": "people"}, "troubles": {"SCHEDULE": False}},
    "overrides": [
        {"set": {"aggression": 2.0, "REVOLT": 0.6},
         "scope": {"circle": {"lon": 70, "lat": 10, "km": 900}},
         "from": 1200, "until": 1500, "note": "an age of strife"},
        {"set": {"YIELD_FREE": False}, "scope": {"region": "region-the-marches"}},
        {"set": {"zeal": 1.5}, "scope": {"people": "people-lowlanders"}},
        {"set": {"FAITH_ZEAL": 3.0}, "scope": {"faith": "faith-the-lamp"}},
        {"set": {"RISE": 0.0}, "scope": {"kingdom": {"crown_over": "town-silverford"}},
         "from": 900},
        {"set": {"ANNEX": 0}, "scope": "world"}],
    "races": [{
        "id": "race-stonefolk",
        "habitat": {"summer_c": [4, 16], "moisture": [0.3, 1.5],
                    "ground": {"mountain": 0.5, "forest": 1.5, "marsh": 3.0}, "strict": True},
        "traits": {"aggression": 0.6, "loyalty": 1.4, "separatism": 1.8, "unity": 0.5,
                   "economy": 1.2, "seafaring": 0.0, "lifespan": 2.5, "fertility": 0.5,
                   "zeal": 0.8, "openness": 0.4},
        "peoples": [{"id": "people-deep-clans", "homelands": [{"lon": 31, "lat": 44}],
                     "sounds": "sounds-stone"}]},
        {"id": "race-humans", "peoples": [{"id": "people-lowlanders",
                                            "traits": {"economy": 1.1}}]}],
    "faiths": [
        {"id": "faith-the-lamp", "founded": 500, "place": {"lon": 144.254, "lat": -4.879},
         "zeal": 1.27, "mission_h": 123, "convert": 0.28, "clergy": ["Lamplighter"],
         "deities": ["deity-the-quiet-lady"], "holy": [{"lon": 144.0, "lat": -5.0, "km": 50}]},
        {"id": "faith-the-ash-tree", "founded": 1800, "place": {"lon": 81.2, "lat": 9.6},
         "parent": "faith-the-lamp"}],
    "deities": [{"id": "deity-the-stormfather", "domains": ["storms", "the sea"]}],
    "offices": [{"id": "office-master-of-coin", "title": {"default": "Master of Coin",
                                                          "people-deep-clans": "Coin-warden"},
                 "when": {"any": ["capital", {"size_at_least": 20000}]}, "count": 1,
                 "succession": "appointed", "years": [5, 25]}],
    "trades": {"classes": [1000, 5000, 25000],
               "rows": [{"id": "blacksmith", "per_thousand": [3.0, 1.5, 0.5, 0.17]}]},
    "notables": {"village": 0.3, "per_thousand": [0.0, 0.5, 0.3, 0.25]},
    "entities": [
        *WORKED_EXAMPLE["entities"],
        {"id": "region-the-marches", "kind": "region",
         "where": {"lon": 60.0, "lat": 25.0, "km": 300}, "tags": ["border"],
         "attrs": {"sub_kind": "march"}, "importance": 0.4},
        {"id": "region-cells", "kind": "region", "where": {"cells": ["3/2/1/4", "3/2/1/5"]}}],
    "facts": [{"s": "town-silverford", "p": "high_seat_of", "o": "faith-the-lamp",
               "at": {"year": 900}},
              {"op": "end", "s": "town-silverford", "p": "state", "v": "standing",
               "at": {"year": 1200, "precision": "century"}, "secrecy": 0.5}],
    "names": [{"id": "town-silverford", "name": "Silverford"},
              {"id": "town-silverford", "name": "Argentum", "by": "people-deep-clans",
               "from": 1300, "until": 1700}],
    "text": [{"id": "event-the-quiet-ward", "text": "{town-silverford} was spared.",
              "players": True},
             {"id": "town-silverford", "text": "A quiet town."}],
    "fields": [{"id": "field-blight", "painted": [{"lon": 10, "lat": 5, "km": 200,
                                                  "value": 0.7}]}],
    "knowledge": {"points_per_importance": 12, "rows": [{"id": "event-the-quiet-ward",
                                                         "importance": 0.7}]},
    "sounds": [{"id": "sounds-marsh", "onsets": ["b", "m", "w"], "vowels": ["a", "e"],
                "codas": ["sh"], "patterns": ["OV", "OVC"], "length": [1, 2],
                "endings": {"town": ["{name}fen", "{name}"]}}],
}
FULL["events"] = [
    *WORKED_EXAMPLE["events"],
    {"id": "event-a-likely-union", "kind": "union", "start": {"year": 1400},
     "who": [{"role": "first", "id": "kingdom-the-old-crown"},
             {"role": "second", "select": {"capital_of": {"holds": "town-silverford"}}}],
     "strength": "likely", "odds": 3.0, "cause": {"kind": "caused_by",
                                                   "events": ["event-battle-of-three-fords"]},
     "lead_up": {"overrides": [{"set": {"UNION_BREAKS": 0.0}, "from": 1300, "until": 1400}],
                 "events": ["event-battle-of-three-fords"]},
     "fit": {"text": "the crowns were weak", "score": 0.4}, "importance": 0.9},
    {"id": "event-no-sack", "kind": "sack", "start": {"year": 1100}, "strength": "never",
     "who": [{"role": "target", "select": {"nearest": "town", "to": {"lon": 58, "lat": 25}}},
             {"role": "house", "select": {"house_of": {"crown_over": {"lon": 58, "lat": 25}}}}],
     "part_of": "event-battle-of-three-fords",
     "effects": [{"lever": "route", "target": {"cells": ["12/2/609/3353"]}, "closed": True}]},
]


def schema_errors(value: Any) -> list[str]:
    errors = VALIDATOR.iter_errors(value)  # pyright: ignore[reportUnknownMemberType]
    return [str(error.message) for error in errors]


def document(**changes: Any) -> bytes:
    return json.dumps({**MINIMAL, **changes}).encode()


def resolved(raw: bytes) -> bytes:
    return encode_scenario(scenario_from_bytes(raw))


# The gate: a scenario with only its planet resolves to a full document, which resolves
# to itself.


def test_a_scenario_with_only_its_planet_resolves_to_a_full_document() -> None:
    full = json.loads(resolved(json.dumps(MINIMAL).encode()))
    assert set(full) == set(SCHEMA_DOC["properties"])
    assert full["planet"] == MINIMAL["planet"] and full["seed"] == 20261118
    assert full["span"] == {"first": 100, "last": 3000, "population": None, "age": None}
    assert set(full["settings"]) == set(GROUPS)
    written = {name: value for group in full["settings"].values() for name, value in group.items()}
    assert set(written) == set(SETTINGS)
    for name, spec in SETTINGS.items():
        expected = list(spec.default) if isinstance(spec.default, tuple) else spec.default
        assert written[name] == expected, name
    assert schema_errors(full) == []


def test_a_scenario_without_races_has_the_default_people() -> None:
    """Every scenario has a people: names and pages need one, and its first people is the
    reference people."""
    minimal = scenario_from_bytes(json.dumps(MINIMAL).encode())
    assert minimal.races == (DEFAULT_RACE,) == Scenario("planet").races
    (people,) = DEFAULT_RACE.peoples
    assert str(DEFAULT_RACE.id) == "race-default" and str(people.id) == "people-default"
    assert str(people.sounds) == "sounds-river" and not people.homelands
    assert DEFAULT_RACE.habitat is None and people.habitat is None
    assert set(minimal.peoples[people.id].values()) == {1.0}
    # The resolved document writes it out, and reads back the same.
    document = json.loads(resolved(json.dumps(MINIMAL).encode()))
    assert [race["id"] for race in document["races"]] == ["race-default"]
    assert scenario_from_bytes(resolved(json.dumps(MINIMAL).encode())) == minimal


def test_a_scenario_with_its_own_peoples_keeps_them() -> None:
    own = [race["id"] for race in FULL["races"]]
    assert [str(race.id) for race in scenario_from_bytes(json.dumps(FULL).encode()).races] == own


@pytest.mark.parametrize("source", [MINIMAL, WORKED_EXAMPLE, FULL],
                         ids=["minimal", "worked-example", "full"])
def test_the_resolved_document_loads_and_resolves_to_itself(source: dict[str, Any]) -> None:
    first = resolved(json.dumps(source).encode())
    assert resolved(first) == first
    assert scenario_from_bytes(first) == scenario_from_bytes(json.dumps(source).encode())
    assert schema_errors(json.loads(first)) == []
    assert schema_errors(source) == []


def test_the_resolved_document_fills_the_defaults_of_entries() -> None:
    full = json.loads(resolved(json.dumps(FULL).encode()))
    ward, battle = full["events"][0], full["events"][1]
    assert ward["start"] == {"year": 800, "precision": "year"}
    assert ward["strength"] == "must" and ward["odds"] is None
    assert battle["start"] == {"year": 1512, "day": 141, "precision": "day"}
    assert full["names"][0] == {"id": "town-silverford", "name": "Silverford", "by": None,
                                "from": None, "until": None}
    assert full["text"][1]["players"] is False
    ash_tree = full["faiths"][1]
    assert ash_tree["zeal"] == 2.0 and ash_tree["young"] == 3 and ash_tree["convert"] == 0.3
    assert full["races"][1]["traits"] == dict.fromkeys(TRAITS, 1.0)
    assert full["settings"]["unions"]["REVOLT"] == 0.5
    assert full["settings"]["unions"]["RISE_KM"] == [300.0, 700.0]
    assert full["overrides"][5] == {"set": {"ANNEX": 0}, "scope": "world", "from": None,
                                    "until": None, "note": ""}
    assert full["facts"][0]["op"] == "set"


def test_scenario_files_are_created_never_overwritten(tmp_path: Path) -> None:
    scenario = scenario_from_bytes(json.dumps(FULL).encode())
    path = tmp_path / "world.scenario.json"
    write_scenario(path, scenario)
    assert read_scenario(path) == scenario
    assert scenario_sha256(scenario) == sha256(path.read_bytes()).hexdigest()
    with pytest.raises(FileExistsError):
        write_scenario(path, scenario)


def test_a_rebased_scenario_names_the_same_planet(tmp_path: Path) -> None:
    source = tmp_path / "worlds" / "a.scenario.json"
    target = tmp_path / "builds" / "a.history" / "scenario.resolved.json"
    scenario = Scenario(planet="../aethelara/planet-3200k-v32")
    moved = rebased(scenario, source, target)
    assert moved.planet == "../../aethelara/planet-3200k-v32"
    assert planet_path(moved, target).resolve() == planet_path(scenario, source).resolve()


# The gate: every kind of error stops with the entry's path.

ERRORS: list[tuple[str, bytes, str]] = [
    ("not json", b"{", "not a JSON document"),
    ("repeated key", b'{"schema": "history-scenario-v1", "planet": "p", "planet": "q"}',
     "document: repeats the key 'planet'"),
    ("repeated nested key",
     b'{"schema": "history-scenario-v1", "planet": "p", "knowledge": {"a": {"b": 1, "b": 2}}}',
     "knowledge.a: repeats the key 'b'"),
    ("non-finite number",
     b'{"schema": "history-scenario-v1", "planet": "p", "span": {"population": 1e400}}',
     "span.population: expected a finite number"),
    ("NaN", b'{"schema": "history-scenario-v1", "planet": "p", "seed": NaN}',
     "not a JSON document"),
    ("missing key", json.dumps({"schema": SCHEMA}).encode(), "planet: is missing"),
    ("unknown key", document(colour=1), "colour: is not a known key here"),
    ("other schema", document(schema="history-scenario-v0"), "schema: expected"),
    ("wrong type", document(seed="many"), "seed: expected a whole number"),
    ("seed out of range", document(seed=-1), "seed: Seed must be"),
    ("span off the century", document(span={"first": 150}), "span: The first year"),
    ("unknown group", document(settings={"magic": {}}), "settings.magic: is not a known key"),
    ("unknown setting", document(settings={"wars": {"NOPE": 1}}),
     "settings.wars.NOPE: no setting is named 'NOPE'"),
    ("setting in another group", document(settings={"wars": {"REVOLT": 0.5}}),
     "settings.wars.REVOLT: REVOLT belongs to the group 'unions'"),
    ("setting out of bounds", document(settings={"unions": {"REVOLT": 1.5}}),
     "settings.unions.REVOLT: REVOLT must be at most 1"),
    ("setting of the wrong type", document(settings={"wars": {"MOVE_SACK": 1}}),
     "settings.wars.MOVE_SACK: MOVE_SACK must be true or false"),
    ("falling band", document(settings={"unions": {"RISE_KM": [700, 300]}}),
     "settings.unions.RISE_KM: RISE_KM must not fall"),
    ("settings out of order", document(settings={"faith": {"FAITH_FIRST": 2000}}),
     "settings: FAITH_FIRST (2000) must not exceed FAITH_LAST"),
    ("unknown override name", document(overrides=[{"set": {"NOPE": 1}}]),
     "overrides[0]: No trait is named 'NOPE'"),
    ("empty override period",
     document(overrides=[{"set": {"REVOLT": 0.1}, "from": 1500, "until": 1200}]),
     "overrides[0]: An override's period must not be empty"),
    ("scope of the wrong kind",
     document(overrides=[{"set": {"REVOLT": 0.1}, "scope": {"region": "town-x"}}]),
     "overrides[0].scope.region: A region scope names a region"),
    ("undefined region",
     document(overrides=[{"set": {"REVOLT": 0.1}, "scope": {"region": "region-north"}}]),
     "overrides[0].scope.region: region-north is not a region of this scenario"),
    ("two scopes", document(overrides=[{"set": {"REVOLT": 0.1},
                                        "scope": {"people": "people-a", "faith": "faith-b"}}]),
     "overrides[0].scope: a scope is"),
    ("calendar that does not fill the year",
     document(calendar={"local": [{"id": "calendar-x", "epoch_year": 0, "new_year_day": 1,
                                   "months": [{"name": "Only", "days": 300}]}]}),
     "calendar: The months of calendar-x add up to 300 days, not 360"),
    ("festival outside its month",
     document(calendar={"days_per_year": 30, "local": [{
         "id": "calendar-x", "epoch_year": 0, "new_year_day": 1,
         "months": [{"name": "Only", "days": 30}],
         "festivals": [{"name": "Feast", "month": 1, "day": 31}]}]}),
     "calendar.local[0]: Festival 'Feast' falls on day 31"),
    ("identity defined twice",
     document(deities=[{"id": "deity-a"}],
              entities=[{"id": "deity-a", "kind": "deity"}]),
     "entities[0].id: deity-a is also defined at deities[0].id"),
    ("entity with a generated key",
     document(entities=[{"id": "deity-7k2m9qx4hd3f", "kind": "deity"}]),
     "entities[0]: deity-7k2m9qx4hd3f has the form of a generated identity"),
    ("town without a place",
     document(entities=[{"id": "town-x", "kind": "town", "born": {"year": 5}}]),
     "entities[0]: A town set by hand needs a year"),
    ("bad identity", document(entities=[{"id": "Town X", "kind": "town"}]),
     "entities[0].id: Identity 'Town X' must be"),
    ("bad selector position",
     document(events=[{"id": "event-x", "kind": "battle", "start": {"year": 9},
                       "who": [{"role": "a", "select": {"holds": {"lon": 500, "lat": 0}}}]}]),
     "events[0].who[0].select.holds: Position (500.0, 0.0)"),
    ("two selector keys",
     document(events=[{"id": "event-x", "kind": "battle", "start": {"year": 9},
                       "who": [{"role": "a", "select": {"role": "b", "holds": "town-y"}}]}]),
     "events[0].who[0].select: a selector is one of"),
    ("role nobody has",
     document(events=[{"id": "event-x", "kind": "battle", "start": {"year": 9},
                       "effects": [{"lever": "strength", "target": {"role": "attacker"},
                                    "factor": 0.5}]}]),
     "events[0]: A selector reads the role 'attacker'"),
    ("unknown event kind", document(events=[{"id": "event-x", "kind": "picnic",
                                             "start": {"year": 9}}]),
     "events[0].kind: 'picnic' is not a valid EventKind"),
    ("unknown harm",
     document(events=[{"id": "event-x", "kind": "custom", "start": {"year": 9},
                       "effects": [{"lever": "protect", "target": "town-y",
                                    "harms": ["dragons"]}]}]),
     "events[0].effects[0]: A ward's harms are each one of"),
    ("likely without odds", document(events=[{"id": "event-x", "kind": "union",
                                              "start": {"year": 9}, "strength": "likely"}]),
     "events[0]: An event that is 'likely', and only it, gives 'odds'"),
    ("divine cause by a deity not defined",
     document(events=[{"id": "event-x", "kind": "custom", "start": {"year": 9},
                       "cause": {"kind": "divine", "by": "deity-nobody"}}]),
     "events[0].cause.by: deity-nobody is not a deity of this scenario"),
    ("faith with an unknown parent",
     document(faiths=[{"id": "faith-a", "founded": 5, "place": {"lon": 0, "lat": 0},
                       "parent": "faith-b"}]),
     "faiths[0].parent: faith-b is not a faith of this scenario"),
    ("name by something not a people", document(names=[{"id": "town-x", "name": "X",
                                                        "by": "town-y"}]),
     "names[0]: town-y must be of kind 'people'"),
    ("text given twice", document(text=[{"id": "town-x", "text": "a"},
                                        {"id": "town-x", "text": "b"}]),
     "text[1].id: town-x already has a text at text[0]"),
    ("field without identity", document(fields=[{"painted": []}]), "fields[0].id: is missing"),
    ("fact with both object and value",
     document(facts=[{"s": "town-x", "p": "state", "o": "town-y", "v": "ruin",
                      "at": {"year": 9}}]),
     "facts[0]: a fact has exactly one of 'o' and 'v'"),
]


@pytest.mark.parametrize(("raw", "message"), [(raw, message) for _, raw, message in ERRORS],
                         ids=[name for name, _, _ in ERRORS])
def test_every_kind_of_error_stops_with_the_entrys_path(raw: bytes, message: str) -> None:
    with pytest.raises(ScenarioFileError) as error:
        scenario_from_bytes(raw, "a.scenario.json")
    text = str(error.value)
    assert text.startswith("a.scenario.json: ")
    assert message in text, text


def test_a_scenario_larger_than_the_bound_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(scenario_files, "MAX_SCENARIO_BYTES", 64)
    with pytest.raises(ScenarioFileError, match="must not exceed"):
        scenario_from_bytes(document(planet="p" * 100))


# Settings: the recommended values as defaults, and nothing from the environment.

RECOMMENDED = {
    "PASS_H": 70.0, "PRIZE_CAPITAL": 0.01, "MOVE_IN": 0.5, "MOVE_SACK": True,
    "RAID_MATCH": 1.0, "PART_FORCE": True, "RAID_PEOPLE": 2_100_000.0, "RAID_NEUTRAL": 0.9,
    "RAID_HOST": 3_000_000.0, "RAID_DEEP": True, "UNREST": 0.2, "UNREST_LORD": 0.0,
    "SEAT_U0": 16.0, "SEAT_DENSE": 2.0, "PACT": 1.0, "PACT_ALL": True,
    "PACT_PEOPLE": 1_500_000.0, "FAITH": True, "ANNEX": 2, "ANNEX_KM": 500.0,
    "ANNEX_FREE": False, "RISE": 0.3, "REVOLT": 0.3, "REVOLT_FAITH": 0.2,
    "REVOLT_CAPITAL": 0.0, "YIELD": 2.0, "YIELD_FAITH": True, "YIELD_FREE": True,
    "WATER_KEEP": True, "WATER_PEOPLE": 80_000.0,
}


def test_the_defaults_are_the_recommended_values() -> None:
    settings = Settings()
    for name, value in RECOMMENDED.items():
        assert settings.value(name) == value, name
    assert settings.value("HOUSE_YEARS") == 170.0
    assert settings.value("UNREST_KM") == (400.0, 600.0)
    assert settings.value("RAID_SHARE") == "length"


def test_no_setting_is_read_from_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("REVOLT", "0.9")
    assert Settings().value("REVOLT") == 0.3
    history = ROOT / "src/map_maker/history"
    for path in history.rglob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert re.search(r"\b(environ|getenv)\b", text) is None, path


def test_the_schema_lists_every_setting_with_its_default() -> None:
    groups = SCHEMA_DOC["properties"]["settings"]["properties"]
    assert list(groups) == list(GROUPS)
    for name, spec in SETTINGS.items():
        entry = groups[spec.group]["properties"][name]
        expected = list(spec.default) if isinstance(spec.default, tuple) else spec.default
        assert entry["default"] == expected, name
    assert sum(len(group["properties"]) for group in groups.values()) == len(SETTINGS)


# Overrides: the narrower scope wins, then the later entry.

INSIDE, OUTSIDE = Point(70.0, 10.0), Point(-70.0, -10.0)
PEOPLE, OTHER = Identity.parse("people-lowlanders"), Identity.parse("people-hillfolk")
REGION = Identity.parse("region-the-marches")
KINGDOM = Identity.parse("kingdom-the-old-crown")


def circle(km: float) -> Scope:
    return Scope(ScopeKind.CIRCLE, circle=Circle(INSIDE, km))


def resolver(*overrides: Override, **extra: Any) -> Resolver:
    return Resolver(Settings(), overrides, 6000.0,
                    regions={REGION: Area(Circle(INSIDE, 300.0))}, **extra)


def test_without_overrides_a_setting_is_its_value() -> None:
    assert resolver().resolve("REVOLT", INSIDE, None, None, 1000) == 0.3


def test_a_narrower_scope_wins_whatever_the_order() -> None:
    rules = resolver(Override({"REVOLT": 0.5}, circle(500.0)), Override({"REVOLT": 0.9}))
    assert rules.resolve("REVOLT", INSIDE, None, None, 1000) == 0.5
    assert rules.resolve("REVOLT", OUTSIDE, None, None, 1000) == 0.9
    rules = resolver(Override({"REVOLT": 0.4}, circle(200.0)),
                     Override({"REVOLT": 0.6}, circle(900.0)))
    assert rules.resolve("REVOLT", INSIDE, None, None, 1000) == 0.4
    rules = resolver(Override({"REVOLT": 0.1}, Scope(ScopeKind.REGION, target=REGION)),
                     Override({"REVOLT": 0.2}, Scope(ScopeKind.KINGDOM, target=KINGDOM)),
                     Override({"REVOLT": 0.3}, Scope(ScopeKind.PEOPLE, target=PEOPLE)))
    assert rules.resolve("REVOLT", INSIDE, KINGDOM, PEOPLE, 1000) == 0.1
    assert rules.resolve("REVOLT", OUTSIDE, KINGDOM, PEOPLE, 1000) == 0.2
    assert rules.resolve("REVOLT", OUTSIDE, None, PEOPLE, 1000) == 0.3


def test_of_two_equal_scopes_the_later_entry_wins() -> None:
    rules = resolver(Override({"REVOLT": 0.5}, circle(500.0)),
                     Override({"REVOLT": 0.7}, circle(500.0)))
    assert rules.resolve("REVOLT", INSIDE, None, None, 1000) == 0.7
    rules = resolver(Override({"REVOLT": 0.7}), Override({"REVOLT": 0.5}))
    assert rules.resolve("REVOLT", None, None, None, 1000) == 0.5


def test_an_override_holds_from_its_first_year_until_its_last() -> None:
    rules = resolver(Override({"RISE": 0.0}, start=1200, until=1500))
    assert [rules.resolve("RISE", None, None, None, y) for y in (1199, 1200, 1499, 1500)] == [
        0.3, 0.0, 0.0, 0.3]


def test_traits_start_from_the_people_and_overrides_replace_them() -> None:
    rules = resolver(Override({"aggression": 2.0}, circle(500.0)),
                     traits={PEOPLE: {"aggression": 0.6}})
    assert rules.resolve("aggression", OUTSIDE, None, PEOPLE, 1000) == 0.6
    assert rules.resolve("aggression", OUTSIDE, None, OTHER, 1000) == 1.0
    assert rules.resolve("aggression", INSIDE, None, PEOPLE, 1000) == 2.0


def test_a_kingdom_scope_by_selector_needs_the_kingdom_it_found() -> None:
    scope = Scope(ScopeKind.KINGDOM, selector=Holds(INSIDE))
    with pytest.raises(ValueError, match="needs the kingdom its selector found"):
        resolver(Override({"RISE": 0.0}, scope)).resolve("RISE", None, KINGDOM, None, 1000)
    rules = resolver(Override({"RISE": 0.0}, scope), kingdoms={0: KINGDOM})
    assert rules.resolve("RISE", None, KINGDOM, None, 1000) == 0.0
    assert rules.resolve("RISE", None, Identity.parse("kingdom-other"), None, 1000) == 0.3


def test_a_region_of_cells_holds_the_places_in_its_cells() -> None:
    area = Area(cells=(cell_of(70.0, 10.0, 5),))
    assert area.holds(INSIDE, 6000.0) and not area.holds(OUTSIDE, 6000.0)


def test_the_resolver_reads_a_scenarios_traits_and_regions() -> None:
    scenario = scenario_from_bytes(json.dumps(FULL).encode())
    rules = Resolver(scenario.settings, scenario.overrides, 6000.0, scenario.peoples,
                     scenario.regions, {4: KINGDOM})
    deep = Identity.parse("people-deep-clans")
    assert rules.resolve("aggression", OUTSIDE, None, deep, 1000) == 0.6
    assert rules.resolve("economy", OUTSIDE, None, PEOPLE, 1000) == 1.1
    assert rules.resolve("REVOLT", Point(70.0, 10.0), None, None, 1300) == 0.6
    assert rules.resolve("YIELD_FREE", Point(60.0, 25.0), None, None, 100) is False
    assert rules.resolve("RISE", None, KINGDOM, None, 1000) == 0.0
    assert rules.resolve("ANNEX", None, None, None, 100) == 0


# Selectors, against a small snapshot.


def arrays() -> KingdomArrays:
    points = [Point(0.0, 0.0), Point(10.0, 0.0), Point(20.0, 0.0), Point(30.0, 0.0)]
    a, b, c = (Identity.parse(f"kingdom-{name}") for name in ("aa", "bb", "cc"))
    return KingdomArrays(
        node_xyz=np.array([p.unit() for p in points]),
        node_kingdom=np.array([0, 1, 2, -1], dtype=np.int64),
        kingdoms=(a, b, c),
        crown=np.array([1, 1, 2], dtype=np.int64),
        people=np.array([5.0, 9.0, 9.0]),
        capital=(Identity.parse("town-alpha"), None, Identity.parse("town-gamma")),
        house=(None, Identity.parse("house-bee"), None),
        neighbours=((1, 2), (0,), ()),
        places={Identity.parse("town-alpha"): Point(0.5, 0.0),
                Identity.parse("town-gamma"): Point(19.0, 0.0),
                Identity.parse("stronghold-tor"): Point(9.0, 0.0)},
    )


def test_selectors_name_kingdoms_capitals_houses_and_neighbours() -> None:
    snapshot = arrays()
    roles = {"defender": Identity.parse("kingdom-aa")}
    assert str(select(Holds(Point(1.0, 0.0)), snapshot, roles)) == "kingdom-aa"
    assert str(select(Holds(Identity.parse("town-gamma")), snapshot, roles)) == "kingdom-cc"
    assert str(select(CrownOver(Point(0.0, 0.0)), snapshot, roles)) == "kingdom-bb"
    assert str(select(StrongestNeighbourOf(Role("defender")), snapshot, roles)) == "kingdom-bb"
    assert str(select(CapitalOf(Holds(Point(0.0, 0.0))), snapshot, roles)) == "town-alpha"
    assert str(select(HouseOf(Identity.parse("kingdom-bb")), snapshot, roles)) == "house-bee"
    town = select(Nearest(EntityKind.TOWN, Identity.parse("town-alpha")), snapshot, roles)
    assert str(town) == "town-gamma"
    assert str(select(Nearest(EntityKind.STRONGHOLD, Point(0.0, 0.0)), snapshot, {})) == (
        "stronghold-tor")


@pytest.mark.parametrize(("selector", "message"), [
    (Holds(Point(30.0, 0.0)), "Nobody holds"),
    (CapitalOf(Identity.parse("kingdom-bb")), "has no capital"),
    (HouseOf(Identity.parse("kingdom-aa")), "has no ruling house"),
    (StrongestNeighbourOf(Identity.parse("kingdom-cc")), "has no neighbour"),
    (StrongestNeighbourOf(Identity.parse("town-alpha")), "is not a kingdom"),
    (Nearest(EntityKind.VILLAGE, Point(0.0, 0.0)), "No village stands"),
    (Role("attacker"), "No participant has the role"),
    (Holds(Identity.parse("town-lost")), "has no place"),
])
def test_a_selector_that_finds_nothing_stops(selector: Any, message: str) -> None:
    with pytest.raises(SelectorError, match=message):
        select(selector, arrays(), {})


# The command.


def planet_build(folder: Path) -> Path:
    folder.mkdir(parents=True)
    manifest: dict[str, object] = {"schema": PLANET_BUILD_SCHEMA,
                                   "version": PLANET_BUILD_VERSION, "outputs": {}}
    manifest["build_sha256"] = sha256(canonical_json(manifest)).hexdigest()
    (folder / "manifest.json").write_bytes(canonical_json(manifest))
    return folder


def test_history_new_writes_a_scenario_that_names_only_the_planet(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    build = planet_build(tmp_path / "aethelara" / "planet-200k")
    assert main(["history", "new", str(build)]) == 0
    path = tmp_path / "aethelara" / "planet-200k.scenario.json"
    assert str(path) in capsys.readouterr().out
    assert json.loads(path.read_bytes()) == {"schema": SCHEMA, "planet": "planet-200k"}
    assert planet_path(read_scenario(path), path).resolve() == build.resolve()
    assert main(["history", "new", str(build)]) == 1
    assert "Scenario not written" in capsys.readouterr().err
    other = tmp_path / "scenarios" / "mine.scenario.json"
    other.parent.mkdir()
    assert main(["history", "new", str(build / "manifest.json"), "--output", str(other)]) == 0
    assert json.loads(other.read_bytes())["planet"] == "../aethelara/planet-200k"


def test_history_new_refuses_a_folder_that_is_no_planet_build(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "empty").mkdir()
    assert main(["history", "new", str(tmp_path / "empty")]) == 1
    assert "Scenario not written" in capsys.readouterr().err
    assert not any(tmp_path.glob("*.scenario.json"))
    assert os.listdir(tmp_path) == ["empty"]
