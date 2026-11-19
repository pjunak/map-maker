"""Lines, families, trades and noble households, their tables, and the command that
lists a town's residents (LW-D2)."""

import json
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from jsonschema import Draft202012Validator

from map_maker.cli import main
from map_maker.history.adapters.build_files import BuildWriter, read_build
from map_maker.history.adapters.scenario_files import encode_scenario, scenario_from_bytes
from map_maker.history.application.people import IDENTITY, town_history, town_list
from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ids import Identity, cell_of
from map_maker.history.domain.persons import STAGE
from map_maker.history.domain.record import (
    Effect,
    Entity,
    EntityKind,
    Event,
    EventKind,
    Lever,
    Origin,
    Participant,
    Place,
)
from map_maker.history.domain.scenario import (
    PeopleEntry,
    Race,
    Scenario,
    ScenarioError,
)
from map_maker.history.domain.settings import Persons
from map_maker.history.domain.state import Century, Snapshot
from map_maker.history.pipeline import towns
from map_maker.history.pipeline.residents import PeopleOf, TownHistory, residents
from map_maker.history.pipeline.town_records import key_number, town_identity
from map_maker.history.pipeline.trades import (
    DEFAULT_NOTABLES,
    DEFAULT_TRADES,
    households,
    notables_of,
    occupations,
    rates,
    tables,
    trades_of,
    with_tables,
)
from map_maker.terrain.domain.seeds import stage_seed

ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = Draft202012Validator(json.loads(
    (ROOT / "schemas/history/scenario-v1.schema.json").read_text(encoding="utf-8")))
SEED = stage_seed(20261118, STAGE)
PERSONS = Persons()
TRADES, NOTABLES = trades_of({}), notables_of({})
COUNT = len(TRADES.rows)
YEARS = np.arange(100, 1100, 100)
ONE = (PeopleOf(Identity.parse("people-lowlanders")),)


def schema_errors(value: Any) -> list[str]:
    errors = VALIDATOR.iter_errors(value)  # pyright: ignore[reportUnknownMemberType]
    return [str(error.message) for error in errors]


def steady(name: str, size: float, *, port: bool = False, capital: bool = False,
           stronghold: bool = False) -> TownHistory:
    return TownHistory(Identity.parse(f"town-{name}"), YEARS, np.full(10, size), ONE,
                       np.ones((10, 1)), np.full(10, capital), np.full(10, stronghold), port,
                       founded=1)


# The tables


def test_the_default_tables_have_the_rows_of_the_specification() -> None:
    assert TRADES.classes == (1000.0, 5000.0, 25000.0)
    assert len(TRADES.rows) == 51 and [row.id for row in TRADES.common] == [
        "farmer", "labourer", "servant"]
    blacksmith = TRADES.rows[0]
    assert blacksmith.per_thousand == (3.0, 1.5, 0.5, 0.17)
    assert dict(blacksmith.kinds) == {"stronghold": 1.5}
    assert [row.id for row in TRADES.rows if row.only == "port"] == [
        "shipwright", "shipmaster", "sailor", "fisher"]
    assert NOTABLES.village == 0.3 and NOTABLES.per_thousand == (0.0, 0.5, 0.3, 0.25)


@pytest.mark.parametrize(("trades", "message"), [
    ({"rows": [{"id": "smith", "per_thousand": [1, 2, 3]}]}, r"trades\.rows\[0\]\.per_thousand"),
    ({"rows": [{"id": "smith", "per_thousand": [1, 2, -3, 4]}]}, "must not be negative"),
    ({"rows": [{"id": "Smith", "per_thousand": [1, 2, 3, 4]}]}, r"trades\.rows\[0\]\.id"),
    ({"rows": [{"id": "noble", "per_thousand": [1, 2, 3, 4]}]}, "name of a line"),
    ({"rows": [{"id": "smith", "per_thousand": [1, 2, 3, 4], "kinds": {"temple": 2}}]},
     "is not a key here"),
    ({"rows": [{"id": "smith", "per_thousand": [1, 2, 3, 4], "only": "harbour"}]},
     "a kind of town"),
    ({"rows": [{"id": "smith", "per_thousand": [1, 2, 3, 4]},
               {"id": "smith", "per_thousand": [1, 2, 3, 4]}]}, "is also at"),
    ({"common": [{"id": "farmer", "share": [1, 1, 1, 0.9]}]}, "a city add up to 0.9"),
    ({"classes": [1000, 500, 25000]}, "must be positive and rise"),
    ({"rows": [{"id": "smith", "per_thousand": [1, 2, 3, 4], "title": {"people": "Smith"}}]},
     "'default' or a people"),
])
def test_tables_that_cannot_be_honoured_stop_with_their_path(
        trades: dict[str, Any], message: str) -> None:
    with pytest.raises(ScenarioError, match=message):
        trades_of(trades)


def test_the_resolved_scenario_holds_the_tables_in_full() -> None:
    authored = scenario_from_bytes(json.dumps({
        "schema": "history-scenario-v1", "planet": "planet",
        "trades": {"rows": [{"id": "smith", "per_thousand": [1, 1, 1, 1],
                             "title": {"default": "Smith"}}]},
        "notables": {"capital": 2.0},
    }).encode())
    resolved = with_tables(authored)
    document = json.loads(encode_scenario(resolved))
    assert schema_errors(document) == []
    assert document["trades"]["rows"] == [{"id": "smith", "per_thousand": [1.0, 1.0, 1.0, 1.0],
                                           "kinds": {}, "only": None,
                                           "title": {"default": "Smith"}}]
    assert document["trades"]["classes"] == DEFAULT_TRADES["classes"]
    assert document["notables"] == {**DEFAULT_NOTABLES, "capital": 2.0}
    again = scenario_from_bytes(encode_scenario(resolved))
    assert encode_scenario(with_tables(again)) == encode_scenario(resolved)
    assert tables(again) == tables(resolved)
    full = json.loads(encode_scenario(with_tables(scenario_from_bytes(
        b'{"schema": "history-scenario-v1", "planet": "planet"}'))))
    assert schema_errors(full) == []
    assert len(full["trades"]["rows"]) == 51
    assert set(full["settings"]["persons"]) >= {"LIFE_A1", "TRADE_KEEP", "DIED_IN_SEA_WAVE"}


def test_kinds_of_town_change_the_holders() -> None:
    size = np.array([12000.0])
    plain = rates(TRADES, size, False, np.array([False]), np.array([False]))[0]
    port = rates(TRADES, size, True, np.array([False]), np.array([False]))[0]
    capital = rates(TRADES, size, False, np.array([True]), np.array([True]))[0]
    index = {row.id: n for n, row in enumerate(TRADES.rows)}
    assert plain[index["sailor"]] == 0 and port[index["sailor"]] == 5.0
    assert port[index["fishmonger"]] == 3 * plain[index["fishmonger"]]
    assert capital[index["armourer"]] == 6 * plain[index["armourer"]]
    held = households(NOTABLES, TRADES, np.array([300.0, 3000.0, 3000.0, 0.0]),
                      np.array([False, False, True, False]), np.array([False, True, True, False]),
                      12345, SEED)
    assert held[0] in (0, 1) and held[1] in (2, 3) and held[2] in (5, 6) and held[3] == 0


# The gate


@pytest.mark.parametrize(("label", "target", "towns"), [
    ("village", 400, 24), ("small", 2500, 24), ("town", 12000, 24), ("city", 60000, 12)])
def test_holders_of_trades_follow_the_table(label: str, target: float, towns: int) -> None:
    want, got = np.zeros(COUNT), np.zeros(COUNT)
    own = held = 0
    for n in range(towns):
        size = target * (0.8 + 0.4 * n / towns)
        found = residents(steady(f"{label}-{n}", size), 950, persons=PERSONS, seed=SEED)
        jobs = occupations(found, TRADES, NOTABLES, PERSONS, SEED)
        want += rates(TRADES, np.array([found.size]), False, np.array([False]),
                      np.array([False]))[0] / 1000 * found.size
        holders = (jobs.trade >= 0) & (jobs.trade < COUNT)
        got += np.bincount(jobs.trade[holders], minlength=COUNT)
        own += int((jobs.line[holders] == jobs.trade[holders]).sum())
        held += int(holders.sum())
    some = want > 0
    z = (got[some] - want[some]) / np.sqrt(want[some])
    assert np.abs(z).max() <= 3.5 and z.std() < 1.4
    assert own / held == pytest.approx(PERSONS.trade_keep, abs=0.05)
    assert got[~some].sum() == 0


@pytest.mark.parametrize(("label", "low", "high"), [
    ("village", 200, 1000), ("small", 1000, 5000), ("town", 5000, 25000), ("city", 25000, 80000)])
def test_families_recur_and_noble_households_are_counted(label: str, low: float,
                                                         high: float) -> None:
    recurring: list[float] = []
    for n in range(25):
        subject = steady(f"steady-{label}-{n}", low * (high / low) ** ((n + 0.5) / 25))
        now = residents(subject, 950, persons=PERSONS, seed=SEED)
        then = residents(subject, 890, persons=PERSONS, seed=SEED)
        jobs = occupations(now, TRADES, NOTABLES, PERSONS, SEED)
        earlier = occupations(then, TRADES, NOTABLES, PERSONS, SEED)
        families = set(jobs.family.tolist())
        recurring.append(len(families & set(earlier.family.tolist())) / len(families))
        nobles = len(set(jobs.family[jobs.line == jobs.noble].tolist()))
        assert abs(nobles - jobs.households) <= 1
    assert np.mean(recurring) >= 0.75


def test_a_noble_needs_a_household_of_its_people() -> None:
    peoples = (*ONE, PeopleOf(Identity.parse("people-hillfolk")))
    shares = np.tile([0.95, 0.05], (10, 1))
    subject = TownHistory(Identity.parse("town-mixed-court"), YEARS, np.full(10, 3000.0), peoples,
                          shares, np.ones(10, dtype=bool), np.zeros(10, dtype=bool), founded=1)
    found = residents(subject, 950, persons=PERSONS, seed=SEED)
    jobs = occupations(found, TRADES, NOTABLES, PERSONS, SEED)
    nobles = jobs.line == jobs.noble
    assert nobles.any() and (found.people[nobles] == 0).all()
    assert jobs.trade_name(int(jobs.trade[nobles & (found.age >= 16)][0])) == "noble"
    assert {jobs.trade_name(-1), jobs.line_name(jobs.common)} == {"child", "common"}


# The command, on a small synthetic build


def _build(tmp_path: Path) -> tuple[Path, Identity]:
    lon, lat = 12.5, 41.9
    town = town_identity(lon, lat, 100)
    scenario = with_tables(Scenario(
        "planet", races=(Race(Identity.parse("race-folk"), peoples=(PeopleEntry(
            Identity.parse("people-lowlanders")),)),)))
    writer = BuildWriter(tmp_path / "toy.history", planet_sha256="0" * 64, seed=20261118,
                         resolved=encode_scenario(scenario), parent=None, runtime={})
    place = Place(lon, lat, cell_of(lon, lat))
    founded = Event(Identity.parse("event-founded-toy"), EventKind.FOUNDED,
                    StandardDate(37, None, Precision.YEAR), None, place,
                    (Participant(town, "town"),), (), None, (), Origin.GENERATED, 0.3, 0.0)
    sack = Event(Identity.parse("event-sack-of-toy"), EventKind.SACK,
                 StandardDate(250, None, Precision.YEAR), None, Place(at=town),
                 (Participant(town, "target"),), (), None,
                 (Effect(Lever.TOWN_DAMAGE, town, {"share": 0.3}),), Origin.GENERATED, 0.5, 0.0)
    plague = Event(Identity.parse("event-plague-of-toy"), EventKind.PESTILENCE,
                   StandardDate(350, None, Precision.YEAR), None, place, (), (), None,
                   (Effect(Lever.PEOPLE, Place(cells=(cell_of(lon, lat, 6),)), {"share": 0.25}),
                    Effect(Lever.PEOPLE, Place(cells=(cell_of(-lon, -lat, 6),)),
                           {"share": 0.9})), Origin.GENERATED, 0.5, 0.0)
    entity = Entity(town, EntityKind.TOWN, founded.start, place, Origin.GENERATED, 0.3, 0.0, {},
                    ("port",))
    rows: dict[int, tuple[tuple[Entity, ...], tuple[Event, ...]]] = {
        100: ((entity,), (founded,)), 300: ((), (sack,)), 400: ((), (plague,))}
    for year, size in zip(range(100, 600, 100), (2000.0, 2600.0, 3000.0, 2500.0, 3200.0),
                          strict=True):
        snapshot = Snapshot.of(year, {
            IDENTITY: np.array([key_number(town), 7], dtype=np.uint64),
            towns.SIZE: np.array([size, 900.0]),
            towns.SEAT: np.array([1, 0], dtype=np.int8),
            towns.FORT: np.array([year >= 400, False]),
        })
        entities, events = rows.get(year, ((), ()))
        writer.write_century(Century(snapshot, entities, events, (), {"history.toy": "toy@1"}))
    return writer.publish(lambda: None), town


def test_the_town_history_is_read_from_the_build(tmp_path: Path) -> None:
    path, town = _build(tmp_path)
    build = read_build(path)
    history = town_history(build, scenario_from_bytes((path / "scenario.resolved.json")
                                                     .read_bytes()), town)
    assert history.size.tolist() == [2000.0, 2600.0, 3000.0, 2500.0, 3200.0]
    assert history.port and history.founded == 37
    assert history.capital.all() and history.stronghold.tolist() == [False] * 3 + [True] * 2
    assert [(b.kind, b.year) for b in history.blows] == [("sack", 250), ("pestilence", 350)]
    assert [b.q for b in history.blows] == pytest.approx([0.15, 0.25])


def test_history_people_lists_a_towns_residents(tmp_path: Path,
                                                capsys: pytest.CaptureFixture[str]) -> None:
    path, town = _build(tmp_path)
    assert main(["history", "people", str(path), str(town), "420"]) == 0
    lines = capsys.readouterr().out.splitlines()
    whole = town_list(path, town, 420)
    assert len(lines) == len(whole.persons) + 1
    first = whole.persons[0]
    assert lines[0].split("\t") == [str(first.id), "people-lowlanders", first.sex,
                                    str(420 - first.born), str(first.family), first.trade]
    assert lines[-1].startswith(f"{len(whole.persons)} residents of {town} in 420")
    assert any(person.trade == "sailor" for person in whole.persons)
    assert main(["history", "people", str(path), str(town), "420", "--count", "100"]) == 0
    part = capsys.readouterr().out.splitlines()
    assert part[:-1] == lines[:len(part) - 1] and 80 < len(part) - 1 < 120
    assert main(["history", "people", str(path), str(town), "420", "--count", "99999"]) == 0
    assert capsys.readouterr().out.splitlines() == lines
    for year in ("0", "501"):
        assert main(["history", "people", str(path), str(town), year]) == 1
        assert "outside the build's years, 1 to 500" in capsys.readouterr().err
    assert main(["history", "people", str(path), "town-nowhere", "420"]) == 1
    assert "not a generated town" in capsys.readouterr().err
