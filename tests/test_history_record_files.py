"""The record's rows and their JSON Lines files (LW-A1)."""

import json
import random
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator

from map_maker.history.adapters.record_files import (
    RecordFileError,
    encode_rows,
    read_entities,
    read_events,
    read_facts,
    write_rows,
)
from map_maker.history.domain.dates import Duration, DurationUnit, Precision, StandardDate
from map_maker.history.domain.ids import authored, cell_of, generated
from map_maker.history.domain.record import (
    Effect,
    Entity,
    EntityKind,
    Event,
    EventKind,
    Fact,
    FactOp,
    Lever,
    Origin,
    Participant,
    Place,
    Predicate,
    Row,
)

ROOT = Path(__file__).resolve().parents[1]
SCHEMA: dict[str, Any] = json.loads(
    (ROOT / "schemas/history/record-v1.schema.json").read_text(encoding="utf-8")
)


def century(year: int) -> StandardDate:
    return StandardDate(year, None, Precision.CENTURY)


def position(lon: float, lat: float) -> Place:
    return Place(lon, lat, cell_of(lon, lat))


FORD_CELL = cell_of(58.384, 24.983)
FORD = Place(58.384, 24.983, FORD_CELL)
TOWN = generated("town", 412, FORD_CELL)
KINGDOM = generated("kingdom", 1300, cell_of(57.1, 25.4))
RIVAL = authored("kingdom", "the_eastern_march")
CAUSE = generated("event", 1300, cell_of(57.1, 25.4))
SACK = generated("event", 1340, FORD_CELL)


def entities() -> list[Entity]:
    return [
        Entity(TOWN, EntityKind.TOWN, century(412), FORD, Origin.GENERATED, 0.42, 0.0,
               {"site": "river crossing", "rank": 3, "walled": True}, ("port",)),
        Entity(KINGDOM, EntityKind.KINGDOM, century(1300), Place(at=TOWN), Origin.GENERATED,
               0.8, 0.0, {}, ()),
        Entity(RIVAL, EntityKind.KINGDOM, StandardDate(1210, 45, Precision.DAY),
               Place(cells=(cell_of(70, 10), cell_of(70.05, 10))), Origin.AUTHORED, 1.0, 0.25,
               {"motto": "Ever east"}, ("authored", "march")),
    ]


def events() -> list[Event]:
    return [
        Event(SACK, EventKind.SACK, century(1340), Duration(3, DurationUnit.DAYS),
              Place(at=TOWN), (Participant(KINGDOM, "attacker"), Participant(TOWN, "target")),
              (CAUSE,), None, (Effect(Lever.TOWN_DAMAGE, TOWN, {"share": 0.4}),),
              Origin.GENERATED, 0.6, 0.0),
        Event(CAUSE, EventKind.CONQUEST, century(1300), Duration(12, DurationUnit.YEARS),
              position(57.1, 25.4), (Participant(KINGDOM, "conqueror"),), (), None,
              (Effect(Lever.RULE, Place(at=TOWN, km=120.0), {"to": str(KINGDOM)}),
               Effect(Lever.HARVEST, Place(cells=(cell_of(57.1, 25.4),)),
                      {"factor": 0.7, "years": 5})),
              Origin.GENERATED, 0.9, 0.1),
        Event(authored("event", "the_long_night"), EventKind.CUSTOM,
              StandardDate(1340, 187, Precision.DAY), None, FORD, (), (CAUSE,), SACK, (),
              Origin.AUTHORED, 0.3, 1.0),
    ]


def facts() -> list[Fact]:
    return [
        Fact(FactOp.SET, TOWN, Predicate.BELONGS_TO, KINGDOM, None, century(1300), CAUSE,
             Origin.GENERATED, 0.5, 0.0),
        Fact(FactOp.END, TOWN, Predicate.CAPITAL_OF, RIVAL, None, century(1340), SACK,
             Origin.GENERATED, 0.5, 0.0),
        Fact(FactOp.SET, TOWN, Predicate.CAPITAL_OF, KINGDOM, None, century(1340), SACK,
             Origin.GENERATED, 0.5, 0.0),
        Fact(FactOp.SET, TOWN, Predicate.STATE, None, "ruin", century(1340), SACK,
             Origin.GENERATED, 0.2, 0.0),
        Fact(FactOp.SET, RIVAL, Predicate.STATE, None, "standing", StandardDate(1210, 45,
             Precision.DAY), None, Origin.AUTHORED, 0.2, 0.5),
    ]


@pytest.mark.parametrize(("make", "read"), [
    (entities, read_entities), (events, read_events), (facts, read_facts),
])
def test_every_row_type_survives_a_file_round_trip(
    tmp_path: Path, make: Any, read: Any
) -> None:
    rows: list[Row] = make()
    path = tmp_path / "rows.jsonl"
    write_rows(path, rows)
    loaded = read(path)
    assert len(loaded) == len(rows)
    assert all(row in loaded for row in rows)
    assert encode_rows(loaded) == path.read_bytes()
    with pytest.raises(FileExistsError):
        write_rows(path, rows)


@pytest.mark.parametrize("make", [entities, events, facts])
def test_shuffled_rows_give_identical_bytes(make: Any) -> None:
    rows: list[Row] = make()
    canonical = encode_rows(rows)
    shuffle = random.Random(3).shuffle
    for _ in range(6):
        shuffle(rows)
        assert encode_rows(rows) == canonical


def test_facts_order_by_date_and_end_before_set() -> None:
    lines = [json.loads(line) for line in encode_rows(facts()).splitlines()]
    years = [line["at"]["year"] for line in lines]
    assert years == sorted(years)
    capital = [line["op"] for line in lines if line["p"] == "capital_of"]
    assert capital == ["end", "set"]


def test_rows_match_the_record_schema() -> None:
    validator = Draft202012Validator(SCHEMA)
    for rows in (entities(), events(), facts()):
        for line in encode_rows(rows).splitlines():
            validator.validate(json.loads(line))  # pyright: ignore[reportUnknownMemberType]
    defs = SCHEMA["$defs"]
    for name, kind in (("entity_kind", EntityKind), ("event_kind", EventKind),
                       ("predicate", Predicate), ("lever", Lever), ("origin", Origin)):
        assert defs[name]["enum"] == [member.value for member in kind]
    both = {**json.loads(encode_rows(facts()[:1])), "v": "x"}  # an object and a value
    assert not validator.is_valid(both)  # pyright: ignore[reportUnknownMemberType]


def test_a_reader_refuses_files_not_written_by_the_writer(tmp_path: Path) -> None:
    good = encode_rows(entities())
    first, *rest = good.splitlines(keepends=True)
    cases = {
        "reordered keys": json.dumps(json.loads(first), indent=None).encode() + b"\n"
                          + b"".join(rest),
        "rows out of order": b"".join([*rest, first]),
        "unknown field": first.replace(b'"kind"', b'"colour":"red","kind"') + b"".join(rest),
        "bad kind": first.replace(b'"kind":"kingdom"', b'"kind":"hamlet"') + b"".join(rest),
        "twice": first + first + b"".join(rest),
        "no line end": good.rstrip(b"\n"),
    }
    for name, data in cases.items():
        assert data != good, name
        path = tmp_path / f"{name}.jsonl"
        path.write_bytes(data)
        with pytest.raises(RecordFileError):
            read_entities(path)
    (tmp_path / "events.jsonl").write_bytes(good)
    with pytest.raises(RecordFileError, match=r"events\.jsonl:1"):
        read_events(tmp_path / "events.jsonl")


def test_rows_check_their_fields() -> None:
    with pytest.raises(ValueError, match="identity of kind"):
        Entity(KINGDOM, EntityKind.TOWN, century(412), FORD, Origin.GENERATED, 0.5, 0, {}, ())
    with pytest.raises(ValueError, match="0 to 1"):
        Entity(TOWN, EntityKind.TOWN, century(412), FORD, Origin.GENERATED, 1.5, 0, {}, ())
    with pytest.raises(ValueError, match="not an event"):
        Event(SACK, EventKind.SACK, century(1340), None, FORD, (), (TOWN,), None, (),
              Origin.GENERATED, 0.5, 0)
    with pytest.raises(ValueError, match="object or a value"):
        Fact(FactOp.SET, TOWN, Predicate.STATE, KINGDOM, "ruin", century(1340), None,
             Origin.GENERATED, 0.5, 0)
    with pytest.raises(ValueError):
        Place(lon=1.0, lat=2.0)
    with pytest.raises(ValueError):
        Place(cells=(cell_of(1, 2),), km=5.0)
    with pytest.raises(ValueError):
        Effect(Lever.PEOPLE, TOWN, {"target": 1})
    with pytest.raises(ValueError, match="twice"):
        encode_rows([*entities(), entities()[0]])
    with pytest.raises(ValueError, match="one type"):
        encode_rows([*entities(), *facts()])
    assert Predicate.BELONGS_TO.single and not Predicate.CAPITAL_OF.single
