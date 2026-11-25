"""The snapshot of a century: everything the next step reads (ADR-0161).

A snapshot is the state at the end of a century. It holds tables: named columns of
arrays that share their first axis, so that a table has one row per mesh node, kingdom,
town, stronghold or road link, or per thing of a carried group (unions, faiths,
deserted sites, lasting pins). The data model's groups are named below. The rules of
track B declare their columns as typed ``Column`` keys beside the rules and may add
tables under new names; a table whose name is ``road`` or begins with ``road_`` belongs
to the roads.

Arrays are kept exactly as given, in one of ``DTYPES``, little-endian and read-only. A
step reads its state as a build stores it, so a run that never stops and a build
continued from a century see the same values in the same types.
"""

import re
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Any, cast

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain.fates import FateRow
from map_maker.history.domain.record import Entity, Event, Fact

CENTURY_YEARS = 100
MAX_YEAR = 9_900  # century folders are named with four digits

# The data model's groups. Carried groups have tables of their own, named by the rules.
PLACE = "place"  # one row per mesh node
KINGDOM = "kingdom"
TOWN = "town"
STRONGHOLD = "stronghold"
ROAD = "road"  # one row per link between towns; ``road_*`` tables hold the rest of the roads

DTYPES = frozenset(
    np.dtype(name)
    for name in ("|b1", "|i1", "<i2", "<i4", "<i8", "|u1", "<u2", "<u4", "<u8", "<f4", "<f8")
)

_NAME = re.compile(r"[a-z][a-z0-9_]*", re.ASCII)
_STAGE = re.compile(r"[a-z][a-z0-9]*(?:[._-][a-z0-9]+)*", re.ASCII)


def check_year(year: int, least: int = 0) -> int:
    """A snapshot's year: a multiple of 100 from ``least`` to ``MAX_YEAR``. Year 0 is the
    state before the first century."""
    if isinstance(year, bool) or year % CENTURY_YEARS or not least <= year <= MAX_YEAR:
        raise ValueError(
            f"A snapshot's year must be a multiple of {CENTURY_YEARS} from {least} "
            f"to {MAX_YEAR}, not {year!r}."
        )
    return year


def check_century(year: int) -> int:
    """The year of a century's step: a snapshot's year from 100 on."""
    return check_year(year, CENTURY_YEARS)


def check_name(what: str, name: str) -> str:
    if _NAME.fullmatch(name) is None:
        raise ValueError(f"{what} {name!r} must be lower-case letters, digits and underscores.")
    return name


def in_roads(table: str) -> bool:
    """Whether a table belongs to the roads, which a build stores apart."""
    return table == ROAD or table.startswith(ROAD + "_")


def _frozen(name: str, given: object) -> NDArray[Any]:
    if not isinstance(given, np.ndarray):
        raise TypeError(f"Column {name!r} must be a NumPy array, not {type(given).__name__}.")
    value = cast(NDArray[Any], given)
    if value.dtype not in DTYPES:
        raise ValueError(
            f"Column {name!r} has dtype {value.dtype.str}; a snapshot keeps booleans, "
            "integers and float32 or float64, little-endian."
        )
    if value.ndim < 1:
        raise ValueError(f"Column {name!r} must have at least one axis, one row per item.")
    if value.dtype.kind == "f" and not np.isfinite(value).all():
        raise ValueError(f"Column {name!r} holds a value that is not finite.")
    array = np.array(value, copy=True, order="C")
    array.flags.writeable = False
    return array


@dataclass(frozen=True)
class Column[S: np.generic]:
    """A typed key of one column: its table, its name, its dtype and its axes."""

    table: str
    name: str
    dtype: np.dtype[S]
    ndim: int = 1

    def __post_init__(self) -> None:
        check_name("Table", self.table)
        check_name("Column", self.name)
        if self.dtype not in DTYPES:
            raise ValueError(f"Column {self} cannot keep dtype {self.dtype.str}.")
        if self.ndim < 1:
            raise ValueError(f"Column {self} must have at least one axis.")

    def __str__(self) -> str:
        return f"{self.table}.{self.name}"

    def check(self, array: NDArray[Any]) -> NDArray[S]:
        """``array`` as this column's type; a different dtype or number of axes is refused."""
        if array.dtype != self.dtype or array.ndim != self.ndim:
            raise ValueError(
                f"Column {self} holds {self.ndim}-axis {self.dtype.str} values, "
                f"not {array.ndim}-axis {array.dtype.str}."
            )
        return cast(NDArray[S], array)


@dataclass(frozen=True, eq=False)
class Table:
    """Named columns that share their first axis: one row per item of a group.

    A table without columns has no rows.
    """

    columns: Mapping[str, NDArray[Any]]

    def __post_init__(self) -> None:
        columns = {
            check_name("Column", name): _frozen(name, value)
            for name, value in sorted(self.columns.items())
        }
        if len({len(value) for value in columns.values()}) > 1:
            lengths = ", ".join(f"{name} {len(value)}" for name, value in columns.items())
            raise ValueError(f"Columns of one table must have the same rows: {lengths}.")
        object.__setattr__(self, "columns", MappingProxyType(columns))

    @property
    def rows(self) -> int:
        return len(next(iter(self.columns.values()))) if self.columns else 0

    def __getitem__(self, name: str) -> NDArray[Any]:
        try:
            return self.columns[name]
        except KeyError:
            raise KeyError(f"The table has no column {name!r}.") from None


@dataclass(frozen=True, eq=False)
class Snapshot:
    """The state at the end of the century ``year``: tables by name.

    Tables without columns are left out, so equal states have equal tables.
    """

    year: int
    tables: Mapping[str, Table]

    def __post_init__(self) -> None:
        check_year(self.year)
        tables = {
            check_name("Table", name): table
            for name, table in sorted(self.tables.items()) if table.columns
        }
        object.__setattr__(self, "tables", MappingProxyType(tables))

    @classmethod
    def empty(cls, year: int) -> Snapshot:
        return cls(year, {})

    @classmethod
    def of(cls, year: int, values: Mapping[Column[Any], NDArray[Any]]) -> Snapshot:
        """A snapshot of typed columns; each array must have its column's type."""
        return cls.empty(year).with_columns(year, values)

    def with_columns(self, year: int, values: Mapping[Column[Any], NDArray[Any]]) -> Snapshot:
        """This state at ``year`` with ``values`` added or replaced; every other column is
        carried as it is."""
        tables = {name: dict(table.columns) for name, table in self.tables.items()}
        for column, array in values.items():
            tables.setdefault(column.table, {})[column.name] = column.check(array)
        return Snapshot(year, {name: Table(columns) for name, columns in tables.items()})

    def table(self, name: str) -> Table:
        """The table ``name``; a group with nothing in it yet is an empty table."""
        return self.tables.get(check_name("Table", name), Table({}))

    def has(self, column: Column[Any]) -> bool:
        return column.name in self.table(column.table).columns

    def __getitem__[S: np.generic](self, column: Column[S]) -> NDArray[S]:
        table = self.tables.get(column.table)
        if table is None or column.name not in table.columns:
            raise KeyError(f"The snapshot of {self.year} has no column {column}.")
        return column.check(table.columns[column.name])


@dataclass(frozen=True, eq=False)
class Century:
    """What the step of one century makes: the snapshot at its end, the record's rows it
    caused, the algorithm identifiers of the stages that made them, and the fates of the
    scenario's entries in it (LW-R5).

    Every row is dated inside the hundred years up to the snapshot's year.
    """

    snapshot: Snapshot
    entities: tuple[Entity, ...]
    events: tuple[Event, ...]
    facts: tuple[Fact, ...]
    algorithms: Mapping[str, str]
    fates: tuple[FateRow, ...] = ()

    def __post_init__(self) -> None:
        year = check_century(self.snapshot.year)
        first = year - CENTURY_YEARS + 1
        dates = (
            *((str(row.id), row.born) for row in self.entities),
            *((str(row.id), row.start) for row in self.events),
            *((f"fact on {row.s} {row.p}", row.at) for row in self.facts),
        )
        for what, date in dates:
            if not first <= date.year <= year:
                raise ValueError(
                    f"The century of {year} holds years {first} to {year}; {what} is dated "
                    f"{date.year}."
                )
        for stage, algorithm in self.algorithms.items():
            if _STAGE.fullmatch(stage) is None:
                raise ValueError(f"Stage {stage!r} must be a lower-case stage identifier.")
            if not algorithm or not algorithm.isprintable() or algorithm != algorithm.strip():
                raise ValueError(f"Stage {stage!r} needs an algorithm identifier.")
        algorithms = dict(sorted(self.algorithms.items()))
        object.__setattr__(self, "algorithms", MappingProxyType(algorithms))
