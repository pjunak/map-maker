# pyright: reportUnknownMemberType=false
"""History build directories (data model, the build on disk; ``build-v2.schema.json``).

A build is a new directory with ``scenario.resolved.json``, one folder per century
under ``centuries/`` and ``manifest.json``, which is written last, through an atomic
rename, with the hash of every file. A directory without a manifest is not a build.
A century folder holds the snapshot's arrays in ``state.npz`` (the roads in
``roads.npz``), the record's rows of that century in three JSON Lines files and the fates
of the scenario's entries in it in a fourth (LW-R5).

Archives are terrain's archives of tables (``terrain.adapters.archives``): equal tables
give equal bytes. Every reader checks a file's hash against the manifest before it
uses the file. Files are created, never overwritten.
"""

import itertools
import json
import os
import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from types import MappingProxyType
from typing import cast

from map_maker.history.adapters.record_files import (
    encode_fates,
    encode_rows,
    lasting_events,
    read_entities,
    read_events,
    read_facts,
    read_fates,
)
from map_maker.history.domain.fates import FateRow
from map_maker.history.domain.record import Entity, Event, Fact
from map_maker.history.domain.state import (
    CENTURY_YEARS,
    Century,
    Snapshot,
    Table,
    check_century,
    check_name,
    in_roads,
)
from map_maker.terrain.adapters.archives import ZIP_DATE as ZIP_DATE
from map_maker.terrain.adapters.archives import ArchiveError
from map_maker.terrain.adapters.archives import decode_archive as decode_tables
from map_maker.terrain.adapters.archives import encode_archive as encode_tables
from map_maker.terrain.adapters.build_identity import canonical_json
from map_maker.terrain.domain.seeds import SEED_POLICY_ID, validate_master_seed

BUILD_SCHEMA = "map-maker.history-build"
BUILD_VERSION = 2
MANIFEST = "manifest.json"
SCENARIO = "scenario.resolved.json"
CENTURIES = "centuries"
STATE = "state.npz"
ROADS = "roads.npz"
ENTITIES = "entities.jsonl"
EVENTS = "events.jsonl"
FACTS = "facts.jsonl"
FATES = "fates.jsonl"
CENTURY_FILES = (ENTITIES, EVENTS, FACTS, FATES, ROADS, STATE)
MAX_MANIFEST_BYTES = 8 * 1024 * 1024

_SHA256 = re.compile(r"[0-9a-f]{64}", re.ASCII)


class BuildFileError(ValueError):
    """A history build or a file in it that is missing, changed or not in its format."""


@dataclass(frozen=True)
class FileRecord:
    sha256: str
    bytes: int


@dataclass(frozen=True)
class CenturyRecord:
    """A century of a build: its year, the algorithm identifiers of its stages and
    the record of each of its files."""

    year: int
    algorithms: Mapping[str, str]
    files: Mapping[str, FileRecord]

    @property
    def folder(self) -> str:
        return century_folder(self.year)


@dataclass(frozen=True)
class Parent:
    """The build a continued build was taken from, and the last year taken."""

    build_sha256: str
    year: int


@dataclass(frozen=True, eq=False)
class HistoryBuild:
    """A completed build whose manifest has been checked; its files are checked when
    they are read."""

    path: Path
    build_sha256: str
    planet_sha256: str
    scenario: FileRecord
    seed: int
    centuries: tuple[CenturyRecord, ...]
    parent: Parent | None
    runtime: Mapping[str, object]

    def century(self, year: int) -> CenturyRecord:
        for record in self.centuries:
            if record.year == year:
                return record
        raise BuildFileError(f"The build at {self.path} has no century {year}.")


def century_folder(year: int) -> str:
    return f"{CENTURIES}/{check_century(year):04d}"


def _record(data: bytes) -> FileRecord:
    return FileRecord(sha256(data).hexdigest(), len(data))


def _create(path: Path, data: bytes) -> FileRecord:
    with path.open("xb") as stream:
        stream.write(data)
    return _record(data)


def _verified(path: Path, record: FileRecord) -> bytes:
    """The bytes of ``path``, which must be those its record names."""
    try:
        data = path.read_bytes()
    except OSError as error:
        raise BuildFileError(f"Build file {path} cannot be read ({error}).") from None
    if _record(data) != record:
        raise BuildFileError(f"Build file {path} is missing or changed.")
    return data


# Archives


def encode_archive(tables: Mapping[str, Table]) -> bytes:
    """The bytes of a zip of every column, sorted by table and column, at a fixed date."""
    return encode_tables(
        {check_name("Table", name): table.columns for name, table in tables.items()}
    )


def decode_archive(data: bytes, source: str) -> dict[str, Table]:
    """The tables of an archive written by ``encode_archive``."""
    try:
        columns = decode_tables(data, source)
    except ArchiveError as error:
        raise BuildFileError(str(error)) from None
    try:
        return {name: Table(table) for name, table in columns.items()}
    except (TypeError, ValueError) as error:
        raise BuildFileError(f"{source}: {error}") from None


def _load_snapshot(folder: Path, year: int, files: Mapping[str, FileRecord]) -> Snapshot:
    tables: dict[str, Table] = {}
    for name, roads in ((STATE, False), (ROADS, True)):
        path = folder / name
        for table_name, table in decode_archive(_verified(path, files[name]), str(path)).items():
            if in_roads(table_name) != roads:
                raise BuildFileError(f"{path}: table {table_name!r} belongs in the other archive.")
            tables[table_name] = table
    return Snapshot(year, tables)


# Writing


class BuildWriter:
    """Writes one new build directory; nothing is a build until ``publish``."""

    def __init__(
        self,
        destination: Path,
        *,
        planet_sha256: str,
        seed: int,
        resolved: bytes,
        parent: Parent | None,
        runtime: Mapping[str, object],
    ) -> None:
        if _SHA256.fullmatch(planet_sha256) is None:
            raise ValueError("A history build names its planet build by a SHA-256 hash.")
        validate_master_seed(seed)
        self.path = destination.absolute()
        if self.path.exists() or self.path.is_symlink():
            raise FileExistsError(f"History destination already exists: {self.path}")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.mkdir()
        (self.path / CENTURIES).mkdir()
        self.planet_sha256 = planet_sha256
        self.seed = seed
        self.parent = parent
        self.runtime = dict(runtime)
        self.scenario = _create(self.path / SCENARIO, resolved)
        self.centuries: list[CenturyRecord] = []

    def _folder(self, year: int) -> Path:
        if self.centuries and year != self.centuries[-1].year + CENTURY_YEARS:
            raise ValueError(
                f"Century {year} does not follow century {self.centuries[-1].year}."
            )
        folder = self.path / century_folder(year)
        folder.mkdir()
        return folder

    def write_century(self, century: Century) -> None:
        """Write a century's snapshot and rows."""
        snapshot = century.snapshot
        folder = self._folder(snapshot.year)
        state = {name: t for name, t in snapshot.tables.items() if not in_roads(name)}
        roads = {name: t for name, t in snapshot.tables.items() if in_roads(name)}
        contents: dict[str, bytes] = {
            STATE: encode_archive(state),
            ROADS: encode_archive(roads),
            ENTITIES: encode_rows(century.entities),
            EVENTS: encode_rows(century.events),
            FACTS: encode_rows(century.facts),
            FATES: encode_fates(century.fates),
        }
        files = {name: _create(folder / name, data) for name, data in sorted(contents.items())}
        self.centuries.append(CenturyRecord(snapshot.year, century.algorithms, files))

    def copy_century(self, build: HistoryBuild, year: int) -> None:
        """Copy a century of another build, checking every file against its manifest."""
        record = build.century(year)
        folder = self._folder(year)
        source = build.path / record.folder
        for name in CENTURY_FILES:
            data = _verified(source / name, record.files[name])
            if _create(folder / name, data) != record.files[name]:
                raise BuildFileError(f"Copy of {source / name} does not match it.")
        self.centuries.append(record)

    def snapshot(self, year: int) -> Snapshot:
        """The snapshot of a century written here, as it is stored."""
        for record in self.centuries:
            if record.year == year:
                return _load_snapshot(self.path / record.folder, year, record.files)
        raise ValueError(f"No century {year} has been written to {self.path}.")

    def publish(self, check: Callable[[], None]) -> Path:
        """Write the manifest last; ``check`` runs right before it becomes complete."""
        if not self.centuries:
            raise ValueError("A history build needs at least one century.")
        manifest: dict[str, object] = {
            "schema": BUILD_SCHEMA,
            "version": BUILD_VERSION,
            "planet_sha256": self.planet_sha256,
            "scenario_sha256": self.scenario.sha256,
            "seed": self.seed,
            "seed_policy": SEED_POLICY_ID,
            "files": {SCENARIO: _file_json(self.scenario)},
            "centuries": [
                {
                    "year": record.year,
                    "algorithms": dict(record.algorithms),
                    "files": {name: _file_json(f) for name, f in sorted(record.files.items())},
                }
                for record in self.centuries
            ],
            "parent": None if self.parent is None else {
                "build_sha256": self.parent.build_sha256, "year": self.parent.year,
            },
            "runtime": self.runtime,
        }
        manifest["build_sha256"] = sha256(canonical_json(manifest)).hexdigest()
        check()
        pending = self.path / "manifest.pending"
        with pending.open("xb") as stream:
            stream.write(canonical_json(manifest))
            stream.flush()
            os.fsync(stream.fileno())
        check()
        pending.replace(self.path / MANIFEST)
        return self.path


def _file_json(record: FileRecord) -> dict[str, object]:
    return {"sha256": record.sha256, "bytes": record.bytes}


# Reading


class _Object:
    """A manifest object being read, with its place for messages."""

    def __init__(self, value: object, where: str, keys: set[str]) -> None:
        if not isinstance(value, dict):
            raise BuildFileError(f"{where}: expected an object.")
        self.value: dict[str, object] = value
        self.where = where
        if set(self.value) != keys:
            missing, unknown = sorted(keys - set(self.value)), sorted(set(self.value) - keys)
            raise BuildFileError(f"{where}: missing {missing}, unknown {unknown}.")

    def text(self, key: str, pattern: re.Pattern[str] | None = None) -> str:
        value = self.value[key]
        if not isinstance(value, str) or (pattern is not None and not pattern.fullmatch(value)):
            raise BuildFileError(f"{self.where}.{key}: not a valid string.")
        return value

    def integer(self, key: str) -> int:
        value = self.value[key]
        if isinstance(value, bool) or not isinstance(value, int):
            raise BuildFileError(f"{self.where}.{key}: expected an integer.")
        return value

    def object(self, key: str) -> dict[str, object]:
        value = self.value[key]
        if not isinstance(value, dict):
            raise BuildFileError(f"{self.where}.{key}: expected an object.")
        return cast(dict[str, object], value)


def _read_file(value: object, where: str) -> FileRecord:
    item = _Object(value, where, {"sha256", "bytes"})
    size = item.integer("bytes")
    if size < 0:
        raise BuildFileError(f"{where}.bytes: must not be negative.")
    return FileRecord(item.text("sha256", _SHA256), size)


def _read_century(value: object, where: str) -> CenturyRecord:
    item = _Object(value, where, {"year", "algorithms", "files"})
    try:
        year = check_century(item.integer("year"))
    except ValueError as error:
        raise BuildFileError(f"{where}.year: {error}") from None
    algorithms = {
        stage: algorithm for stage, algorithm in item.object("algorithms").items()
        if isinstance(algorithm, str)
    }
    if len(algorithms) != len(item.object("algorithms")):
        raise BuildFileError(f"{where}.algorithms: identifiers must be strings.")
    files = _Object(item.value["files"], f"{where}.files", set(CENTURY_FILES))
    return CenturyRecord(
        year,
        MappingProxyType(dict(sorted(algorithms.items()))),
        MappingProxyType({
            name: _read_file(files.value[name], f"{files.where}.{name}") for name in CENTURY_FILES
        }),
    )


_MANIFEST_KEYS = {
    "schema", "version", "planet_sha256", "scenario_sha256", "seed", "seed_policy", "files",
    "centuries", "parent", "runtime", "build_sha256",
}


def is_build(folder: Path) -> bool:
    """Whether a folder is a build of any kind, by its manifest's hash of the build. A player
    version has a manifest too, but none."""
    try:
        value = json.loads((folder / MANIFEST).read_bytes())
    except (OSError, ValueError):
        return False
    return isinstance(value, dict) and "build_sha256" in value


def read_build(path: Path) -> HistoryBuild:
    """The build at ``path`` (its folder or manifest) after checking its manifest's own
    hash and form. Files are checked by the readers that use them."""
    manifest_path = path if path.name == MANIFEST else path / MANIFEST
    folder = manifest_path.parent
    try:
        with manifest_path.open("rb") as stream:
            raw = stream.read(MAX_MANIFEST_BYTES + 1)
    except OSError:
        raise BuildFileError(f"{folder} is not a history build: it has no manifest.") from None
    if len(raw) > MAX_MANIFEST_BYTES:
        raise BuildFileError(f"{manifest_path}: the manifest is too large.")
    try:
        value = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as error:
        raise BuildFileError(f"{manifest_path}: not JSON ({error}).") from None
    where = str(manifest_path)
    item = _Object(value, where, _MANIFEST_KEYS)
    if item.value["schema"] != BUILD_SCHEMA or item.value["version"] != BUILD_VERSION:
        raise BuildFileError(f"{where}: not a history build of version {BUILD_VERSION}.")
    claimed = item.text("build_sha256", _SHA256)
    unsigned = {key: v for key, v in item.value.items() if key != "build_sha256"}
    if sha256(canonical_json(unsigned)).hexdigest() != claimed:
        raise BuildFileError(f"{where}: the manifest does not match its build hash.")
    if item.value["seed_policy"] != SEED_POLICY_ID:
        raise BuildFileError(f"{where}: seeds were derived by another policy.")
    files = _Object(item.value["files"], f"{where}.files", {SCENARIO})
    scenario = _read_file(files.value[SCENARIO], f"{files.where}.{SCENARIO}")
    if item.text("scenario_sha256", _SHA256) != scenario.sha256:
        raise BuildFileError(f"{where}: the scenario's hash is not that of its file.")
    entries = item.value["centuries"]
    if not isinstance(entries, list) or not entries:
        raise BuildFileError(f"{where}.centuries: expected a list of centuries.")
    centuries = tuple(
        _read_century(entry, f"{where}.centuries[{n}]")
        for n, entry in enumerate(cast(list[object], entries))
    )
    for before, after in itertools.pairwise(centuries):
        if after.year != before.year + CENTURY_YEARS:
            raise BuildFileError(f"{where}: century {after.year} does not follow {before.year}.")
    parent_value = item.value["parent"]
    parent = None
    if parent_value is not None:
        found = _Object(parent_value, f"{where}.parent", {"build_sha256", "year"})
        parent = Parent(found.text("build_sha256", _SHA256), found.integer("year"))
        if parent.year not in {record.year for record in centuries}:
            raise BuildFileError(f"{where}.parent: year {parent.year} is not a century here.")
    seed = item.integer("seed")
    try:
        validate_master_seed(seed)
    except ValueError as error:
        raise BuildFileError(f"{where}.seed: {error}") from None
    return HistoryBuild(
        folder,
        claimed,
        item.text("planet_sha256", _SHA256),
        scenario,
        seed,
        centuries,
        parent,
        MappingProxyType(item.object("runtime")),
    )


def read_resolved(build: HistoryBuild) -> bytes:
    """The bytes of the build's resolved scenario."""
    return _verified(build.path / SCENARIO, build.scenario)


def read_snapshot(build: HistoryBuild, year: int) -> Snapshot:
    """The snapshot at the end of century ``year``, from its checked archives."""
    record = build.century(year)
    return _load_snapshot(build.path / record.folder, year, record.files)


def read_rows(build: HistoryBuild, year: int, *, events: bool = True
              ) -> tuple[tuple[Entity, ...], tuple[Event, ...], tuple[Fact, ...]]:
    """The record's rows of century ``year``, each file checked against the manifest,
    without its snapshot: entities, events and facts; without ``events`` the events file
    is neither read nor checked and no events are given."""
    record = build.century(year)
    folder = build.path / record.folder
    for name in (ENTITIES, EVENTS, FACTS) if events else (ENTITIES, FACTS):
        _verified(folder / name, record.files[name])
    return (read_entities(folder / ENTITIES), read_events(folder / EVENTS) if events else (),
            read_facts(folder / FACTS))


_ROW_READERS: Mapping[str, Callable[[Path], tuple[Entity, ...] | tuple[Event, ...]
                                    | tuple[Fact, ...]]] = {
    ENTITIES: read_entities, EVENTS: read_events, FACTS: read_facts,
}


def read_row_file(build: HistoryBuild, year: int, name: str
                  ) -> tuple[Entity, ...] | tuple[Event, ...] | tuple[Fact, ...]:
    """The rows of one row file (``name``) of century ``year``, checked against the
    manifest."""
    record = build.century(year)
    path = build.path / record.folder / name
    _verified(path, record.files[name])
    return _ROW_READERS[name](path)


def read_century_fates(build: HistoryBuild, year: int) -> tuple[FateRow, ...]:
    """The fates of the scenario's entries in century ``year``, checked against the
    manifest."""
    record = build.century(year)
    path = build.path / record.folder / FATES
    _verified(path, record.files[FATES])
    return read_fates(path)


def read_lasting_events(build: HistoryBuild, year: int) -> tuple[Event, ...]:
    """The events of century ``year`` that last years, checked against the manifest."""
    record = build.century(year)
    path = build.path / record.folder / EVENTS
    return lasting_events(_verified(path, record.files[EVENTS]), str(path))


def read_century(build: HistoryBuild, year: int) -> Century:
    """Century ``year`` of the build: its snapshot, its rows, its algorithms and its
    fates."""
    record = build.century(year)
    snapshot = _load_snapshot(build.path / record.folder, year, record.files)
    return Century(snapshot, *read_rows(build, year), record.algorithms,
                   read_century_fates(build, year))


def verify_build(build: HistoryBuild) -> None:
    """Check the hash of every file the build's manifest names."""
    read_resolved(build)
    for record in build.centuries:
        for name in CENTURY_FILES:
            _verified(build.path / record.folder / name, record.files[name])
