"""Snapshots, their archives and the placement of a century's events (LW-A3)."""

import io
import random
import zipfile
from collections import Counter
from typing import Any

import numpy as np
import pytest
from numpy.typing import NDArray

from map_maker.history.adapters.build_files import (
    ZIP_DATE,
    BuildFileError,
    decode_archive,
    encode_archive,
)
from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ids import Identity, cell_of, generated
from map_maker.history.domain.placement import place
from map_maker.history.domain.record import Entity, EntityKind, Origin, Place
from map_maker.history.domain.state import (
    PLACE,
    TOWN,
    Century,
    Column,
    Snapshot,
    Table,
    in_roads,
)

SEED = 4242
PEOPLE = Column(PLACE, "people", np.dtype(np.float32))
CODES = Column("kingdom", "code", np.dtype(np.int8), ndim=2)


def events(count: int) -> list[Identity]:
    return [generated("event", 1300, cell_of(0.01 * n, 0.0), n % 3) for n in range(count)]


# Placement


def test_placed_years_lie_in_their_century_and_repeat() -> None:
    years = [place(event, 1300, SEED).year for event in events(20_000)]
    assert min(years) == 1201 and max(years) == 1300
    assert years == [place(event, 1300, SEED).year for event in events(20_000)]
    counts = Counter(years)
    assert len(counts) == 100
    # 200 a year expected; five standard deviations of a binomial is about 70.
    assert min(counts.values()) > 130 and max(counts.values()) < 270
    assert place(events(1)[0], 1300, SEED).precision is Precision.CENTURY
    assert [place(e, 1300, SEED + 1).year for e in events(50)] != years[:50]


def test_a_placed_year_follows_its_causes() -> None:
    cause = StandardDate(1270, 33, Precision.DAY)
    years = [place(e, 1300, SEED, causes=(cause, StandardDate(1210, None, Precision.CENTURY))).year
             for e in events(5_000)]
    assert min(years) == 1270 and max(years) == 1300
    assert place(events(1)[0], 1300, SEED, causes=(StandardDate(1300, None, Precision.YEAR),)
                 ).year == 1300
    with pytest.raises(ValueError, match="cannot follow a cause of 1301"):
        place(events(1)[0], 1300, SEED, causes=(StandardDate(1301, None, Precision.YEAR),))


def test_a_present_is_a_lower_bound_that_moves_only_earlier_years() -> None:
    plain = [place(e, 1300, SEED).year for e in events(5_000)]
    later = [place(e, 1300, SEED, present=1250).year for e in events(5_000)]
    assert min(later) == 1251 and max(later) == 1300
    assert all(b == a for a, b in zip(plain, later, strict=True) if a > 1250)
    assert any(a != b for a, b in zip(plain, later, strict=True))
    assert [place(e, 1300, SEED, present=1150).year for e in events(100)] == plain[:100]
    with pytest.raises(ValueError, match="no year after the present 1300"):
        place(events(1)[0], 1300, SEED, present=1300)


def test_placement_needs_a_century() -> None:
    with pytest.raises(ValueError, match="multiple of 100"):
        place(events(1)[0], 1250, SEED)
    with pytest.raises(ValueError, match="multiple of 100"):
        place(events(1)[0], 0, SEED)


# Tables and snapshots


def test_a_table_keeps_read_only_copies_of_equal_length_columns() -> None:
    people = np.arange(4, dtype=np.float32)
    table = Table({"people": people, "code": np.zeros((4, 2), np.int8)})
    people[0] = 99
    assert table.rows == 4 and table["people"][0] == 0
    assert not table["people"].flags.writeable
    assert list(table.columns) == ["code", "people"]
    assert Table({}).rows == 0
    with pytest.raises(ValueError, match="same rows"):
        Table({"a": np.zeros(3, np.int32), "b": np.zeros(4, np.int32)})
    for bad in (np.zeros(3, np.float16), np.zeros(3, ">f4"), np.array(["x"]),
                np.zeros(3, np.complex64), np.zeros(3, object)):
        with pytest.raises(ValueError, match="dtype"):
            Table({"a": bad})
    with pytest.raises(ValueError, match="at least one axis"):
        Table({"a": np.array(1, np.int64)})
    with pytest.raises(ValueError, match="not finite"):
        Table({"a": np.array([1.0, np.nan])})
    with pytest.raises(ValueError, match="lower-case"):
        Table({"Bad": np.zeros(1, np.int8)})


def test_a_snapshot_gives_typed_columns() -> None:
    snapshot = Snapshot.of(200, {PEOPLE: np.ones(5, np.float32),
                                 CODES: np.zeros((2, 2), np.int8)})
    people = snapshot[PEOPLE]
    assert people.dtype == np.float32 and snapshot.has(PEOPLE)
    assert snapshot.table(TOWN).rows == 0 and not snapshot.has(Column(TOWN, "size",
                                                                       np.dtype(np.float64)))
    with pytest.raises(ValueError, match="1-axis <f4 values, not 1-axis <f8"):
        Snapshot.of(200, {PEOPLE: np.ones(5)})
    with pytest.raises(ValueError, match="2-axis"):
        snapshot[Column("kingdom", "code", np.dtype(np.int8))]
    with pytest.raises(KeyError, match=r"no column town\.size"):
        snapshot[Column(TOWN, "size", np.dtype(np.float64))]
    later = snapshot.with_columns(300, {PEOPLE: np.full(5, 2, np.float32)})
    assert later.year == 300 and later[PEOPLE][0] == 2 and later[CODES].shape == (2, 2)
    assert set(Snapshot(100, {"empty": Table({})}).tables) == set()
    assert Snapshot.empty(0).year == 0
    with pytest.raises(ValueError, match="multiple of 100"):
        Snapshot.empty(250)


def test_roads_are_the_road_tables() -> None:
    assert in_roads("road") and in_roads("road_path")
    assert not in_roads("roads") and not in_roads("town")


def test_a_century_holds_rows_of_its_hundred_years() -> None:
    snapshot = Snapshot.empty(1300)
    cell = cell_of(1.0, 2.0)
    town = Entity(generated("town", 1200, cell), EntityKind.TOWN,
                  StandardDate(1200, None, Precision.CENTURY), Place(1.0, 2.0, cell),
                  Origin.GENERATED, 0.0, 0.0, {}, ())
    with pytest.raises(ValueError, match="years 1201 to 1300"):
        Century(snapshot, (town,), (), (), {})
    with pytest.raises(ValueError, match="stage identifier"):
        Century(snapshot, (), (), (), {"Bad Stage": "x@1"})
    with pytest.raises(ValueError, match="algorithm identifier"):
        Century(snapshot, (), (), (), {"stage": " "})
    with pytest.raises(ValueError, match="from 100"):
        Century(Snapshot.empty(0), (), (), (), {})


# Archives


def tables() -> dict[str, Table]:
    rng = np.random.default_rng(7)
    return {
        "place": Table({"people": rng.random(1000).astype(np.float32),
                        "kingdom": rng.integers(-1, 9, 1000).astype(np.int16),
                        "ever": rng.random(1000) > 0.5}),
        "kingdom": Table({"heart": np.arange(9, dtype=np.int64),
                          "code": rng.integers(0, 4, (9, 9)).astype(np.int8)}),
        "union": Table({"land": np.zeros((0, 1000), bool)}),
        "town": Table({"size": rng.random(40), "flags": rng.integers(0, 255, 40).astype(np.uint8)}),
    }


def test_archives_round_trip_exactly() -> None:
    data = encode_archive(tables())
    back = decode_archive(data, "test")
    assert set(back) == set(tables())
    for name, table in tables().items():
        assert back[name].rows == table.rows
        for column, array in table.columns.items():
            assert back[name][column].dtype == array.dtype
            np.testing.assert_array_equal(back[name][column], array)
    with np.load(io.BytesIO(data), allow_pickle=False) as plain:
        assert sorted(plain.files) == sorted(
            f"{name}.{column}" for name, table in tables().items() for column in table.columns
        )
    assert decode_archive(encode_archive({}), "empty") == {}


def test_equal_tables_give_equal_bytes() -> None:
    first = encode_archive(tables())
    shuffled = list(tables().items())
    random.Random(3).shuffle(shuffled)
    reordered = {
        name: Table(dict(reversed(list(table.columns.items())))) for name, table in shuffled
    }
    assert encode_archive(reordered) == first
    with zipfile.ZipFile(io.BytesIO(first)) as archive:
        infos = archive.infolist()
    assert [info.filename for info in infos] == sorted(info.filename for info in infos)
    assert {info.date_time for info in infos} == {ZIP_DATE}
    changed = tables()
    people = changed["place"]["people"].copy()
    people[17] += 1
    changed["place"] = Table({**changed["place"].columns, "people": people})
    assert encode_archive(changed) != first


def test_an_archive_that_is_not_a_snapshot_is_refused() -> None:
    with pytest.raises(BuildFileError, match="not an archive"):
        decode_archive(b"not a zip", "junk")
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("people.npy", b"")
    with pytest.raises(BuildFileError, match="not a column of a table"):
        decode_archive(buffer.getvalue(), "loose")
    buffer = io.BytesIO()
    unsorted: dict[str, NDArray[Any]] = {"place.b": np.zeros(2, np.int8),
                                          "place.a": np.zeros(3, np.int8)}
    np.savez(buffer, allow_pickle=False, **unsorted)
    with pytest.raises(BuildFileError, match="sorted order"):
        decode_archive(buffer.getvalue(), "unsorted")
    buffer = io.BytesIO()
    ragged: dict[str, NDArray[Any]] = {"place.a": np.zeros(2, np.int8),
                                        "place.b": np.zeros(3, np.int8)}
    np.savez(buffer, allow_pickle=False, **ragged)
    with pytest.raises(BuildFileError, match="same rows"):
        decode_archive(buffer.getvalue(), "ragged")
