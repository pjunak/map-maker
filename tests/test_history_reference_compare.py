"""The comparison of a ported stage with a dump of the research prototype."""

import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any, cast

import numpy as np
from numpy.typing import NDArray

from benchmarks.history_reference.century import compare_snapshot
from benchmarks.history_reference.compare import Rule, compare_arrays, compare_self, compare_stage
from benchmarks.history_reference.dumps import Arrays, open_dump
from benchmarks.history_reference.stages import STAGES
from map_maker.history.domain.state import Snapshot
from map_maker.history.pipeline import lineage, relations, towns, unions


def _write(history: Path, year: int, boundaries: Mapping[str, Mapping[str, NDArray[Any]]]) -> None:
    folder = history / f"dump-{year:04d}"
    folder.mkdir(parents=True)
    for order, (name, arrays) in enumerate(boundaries.items()):
        named = cast(dict[str, Any], dict(arrays))
        np.savez_compressed(folder / f"{order:02d}-{name}.npz", **named)
    (folder / "settings.json").write_text(json.dumps({"WATER_KM": 150.0}), encoding="utf-8")


def _century(shift: float = 0.0) -> dict[str, dict[str, NDArray[Any]]]:
    return {
        "people": {"people": np.array([10.0, 20.0, 30.0]) + shift},
        "towns-sites": {"seats": np.array([0, 2], dtype=np.int64)},
        "division": {
            "base": np.array([True, False, True]),
            "water_was": np.array([True, True, True]),
        },
        "carry": {"water_was": np.array([False, True, False])},
    }


def test_a_dump_gives_its_boundaries_in_order_and_its_settings(tmp_path: Path) -> None:
    _write(tmp_path, 300, _century())
    dump = open_dump(tmp_path, 300)
    assert dump.year == 300
    assert dump.boundaries() == ("people", "towns-sites", "division", "carry")
    assert dump.settings() == {"WATER_KM": "150.0"}
    assert dump.boundary("towns-sites")["seats"].tolist() == [0, 2]


def test_the_start_of_a_run_is_found_in_the_first_dumped_century(tmp_path: Path) -> None:
    first = _century()
    first["start"] = {"hours": np.array([1.0, 2.0])}
    _write(tmp_path, 200, first)
    _write(tmp_path, 300, _century())
    assert open_dump(tmp_path, 300).boundary("start")["hours"].tolist() == [1.0, 2.0]


def test_a_boundary_reads_its_arrays_when_asked_and_gives_its_lists(tmp_path: Path) -> None:
    _write(tmp_path, 300, _century())
    folder = tmp_path / "dump-0300"
    (folder / "00-people.json").write_text(json.dumps({"wars": [{"by": 3}]}), encoding="utf-8")
    dump = open_dump(tmp_path, 300)
    people = dump.boundary("people")
    assert sorted(people) == ["people"]
    assert len(people) == 1
    assert people["people"].tolist() == [10.0, 20.0, 30.0]
    assert dump.lists("people") == {"wars": [{"by": 3}]}
    assert people.lists() == {"wars": [{"by": 3}]}
    assert dump.lists("division") == {}


def test_two_runs_of_the_prototype_are_held_against_each_other(tmp_path: Path) -> None:
    _write(tmp_path / "a", 300, _century())
    _write(tmp_path / "b", 300, _century())
    _write(tmp_path / "c", 300, _century(shift=1.0))
    assert compare_self(tmp_path / "a", tmp_path / "b", 300) == []
    found = compare_self(tmp_path / "a", tmp_path / "c", 300)
    assert [difference.name for difference in found] == ["people.people"]


def test_arrays_are_compared_by_their_rule() -> None:
    expected: dict[str, NDArray[Any]] = {
        "flags": np.array([1, 2, 3]),
        "sum": np.array([1.0, 2.0, np.nan]),
        "ids": np.array([3, 1, 2]),
        "other": np.array([0.0]),
    }
    got: dict[str, NDArray[Any]] = {
        "flags": np.array([1, 2, 3]),
        "sum": np.array([1.0, 2.0 * (1.0 + 1e-9), np.nan]),
        "ids": np.array([1, 2, 3]),
        "other": np.array([5.0]),
    }
    rules = {"sum": Rule.CLOSE, "ids": Rule.SAME_SET, "other": Rule.SKIP}
    assert compare_arrays(expected, got, rules) == []
    assert [d.name for d in compare_arrays(expected, got, {"other": Rule.SKIP})] == ["ids", "sum"]
    far = dict(got, sum=np.array([1.0, 2.1, np.nan]))
    assert [d.name for d in compare_arrays(expected, far, rules)] == ["sum"]


def test_missing_extra_and_misshapen_arrays_are_differences() -> None:
    expected: dict[str, NDArray[Any]] = {"a": np.zeros(3), "b": np.zeros(2)}
    got: dict[str, NDArray[Any]] = {"a": np.zeros(4), "c": np.zeros(1)}
    found = {difference.name: difference.what for difference in compare_arrays(expected, got)}
    assert set(found) == {"a", "b", "c"}
    assert found["b"] == "missing"


def test_a_ported_stage_is_fed_the_prototypes_arrays_and_compared(tmp_path: Path) -> None:
    _write(tmp_path, 300, _century())
    seen: dict[str, Any] = {}

    def division(
        reads: Mapping[str, Arrays], settings: Mapping[str, str], year: int
    ) -> dict[str, NDArray[Any]]:
        seen.update(reads=sorted(reads), settings=dict(settings), year=year)
        thick = reads["people"]["people"] != 20.0
        return {"base": thick, "water_was": np.ones(3, dtype=bool)}

    assert compare_stage("division", tmp_path, 300, division) == []
    assert seen == {
        "reads": ["division", "people", "towns-sites"],
        "settings": {"WATER_KM": "150.0"},
        "year": 300,
    }

    def wrong(
        reads: Mapping[str, Arrays], settings: Mapping[str, str], year: int
    ) -> dict[str, NDArray[Any]]:
        return {"base": np.ones(3, dtype=bool), "water_was": np.ones(3, dtype=bool)}

    found = compare_stage("division", tmp_path, 300, wrong)
    assert [difference.name for difference in found] == ["base"]


def test_a_stage_is_compared_only_on_the_arrays_it_owns(tmp_path: Path) -> None:
    century = _century()
    century["start"] = {"hours": np.zeros(2)}
    century["people"]["low"] = np.array([5.0, 6.0, 7.0])
    century["people"]["prev.size"] = np.array([1.0, 2.0])
    _write(tmp_path, 300, century)

    def people(
        reads: Mapping[str, Arrays], settings: Mapping[str, str], year: int
    ) -> dict[str, NDArray[Any]]:
        return {"people": np.array([10.0, 20.0, 30.0]), "low": np.array([5.0, 6.0, 7.0])}

    assert STAGES["people"].owns == frozenset({"people", "low"})
    assert compare_stage("people", tmp_path, 300, people) == []


def test_every_stage_reads_boundaries_that_come_before_the_one_it_writes() -> None:
    order = [
        "start",
        "people",
        "towns-sites",
        "division",
        "kingdoms",
        "faith-court",
        "houses",
        "relations",
        "house-seat",
        "wars",
        "raids",
        "plunder",
        "towns-courts",
        "unions",
        "faith-land",
        "carry",
    ]
    for name, stage in STAGES.items():
        assert stage.writes in order, name
        for boundary in stage.reads:
            assert order.index(boundary) < order.index(stage.writes), (name, boundary)


def test_a_snapshot_is_held_to_the_carried_state_column_by_column() -> None:
    carried = Snapshot.of(300, {
        towns.NODE: np.array([4, 9], np.int64), towns.SIZE: np.array([1.0, 2.0]),
        towns.IDENTITY: np.array([1, 2], np.uint64), relations.LEAGUE: np.array([-1], np.int64),
        lineage.IDENTITY: np.array([7], np.uint64),
    })
    mine = Snapshot.of(300, {
        towns.NODE: np.array([4, 9], np.int64), towns.SIZE: np.array([1.0, 2.5]),
        towns.IDENTITY: np.array([5, 6], np.uint64), towns.FLAGS: np.array([1, 0], np.uint8),
        relations.LEAGUE: np.array([0], np.int64), lineage.IDENTITY: np.array([8], np.uint64),
    })
    # Made-up identities and leagues are left out; columns the prototype does not carry too.
    assert [(d.name, d.what) for d in compare_snapshot(mine, carried)] == [
        ("town.size", "1 of 2 values differ")]
    assert compare_snapshot(carried, carried) == []
    # A union's land is a set of kingdoms, in any order.
    land = {unions.LAND_UNION: np.array([0, 0, 1], np.int64),
            unions.LAND_KINGDOM: np.array([4, 2, 3], np.int64)}
    shuffled = {unions.LAND_UNION: np.array([0, 1, 0], np.int64),
                unions.LAND_KINGDOM: np.array([2, 3, 4], np.int64)}
    assert compare_snapshot(Snapshot.of(300, land), Snapshot.of(300, shuffled)) == []
