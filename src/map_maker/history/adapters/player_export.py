# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false
# pyright: reportUnknownArgumentType=false
"""The player version of a history build as files (ADR-0166; LW-G1;
``schemas/history/player-v1.schema.json``).

```text
<name>.player/
  manifest.json        written last
  calendars.json       the standard year and the local calendars of exported peoples and kingdoms
  centuries/<year>/    entities.jsonl  events.jsonl  facts.jsonl: rows cut to their level
  names.jsonl          the names of exported rows the observer knows
  present/state.npz    the political map at the date, cut to the known land
  map/known.npz        the known land
  pages/               player pages
  index.sqlite         search index; a cache, not in the manifest
```

Every identity is an opaque key. Files are created in a new folder, never overwritten,
and the manifest is written last: a folder without a manifest is not an export.
"""

import json
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from typing import Any, cast

from numpy.typing import NDArray

from map_maker.history.domain.knowledge import ALGORITHM
from map_maker.terrain.adapters.archives import encode_archive

SCHEMA = "history-player-v1"
MANIFEST = "manifest.json"
CALENDARS = "calendars.json"
CENTURIES = "centuries"
NAMES = "names.jsonl"
PRESENT = "present/state.npz"
KNOWN = "map/known.npz"
PAGES = "pages"
INDEX = "index.sqlite"
ROW_FILES = ("entities.jsonl", "events.jsonl", "facts.jsonl")

type Json = dict[str, object]


# Writing


def _line(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                       allow_nan=False) + "\n").encode("utf-8")


def _canonical(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False)
            + "\n").encode("utf-8")


def _date_key(row: Json, key: str) -> tuple[int, int, str]:
    date = cast(dict[str, Any], row[key])
    return int(date["year"]), int(date.get("day") or 0), str(date["precision"])


def _sorted_rows(name: str, rows: Iterable[Json]) -> list[Json]:
    if name == "entities.jsonl":
        return sorted(rows, key=lambda r: str(r["id"]))
    if name == "events.jsonl":
        return sorted(rows, key=lambda r: (_date_key(r, "start"), str(r["id"])))
    return sorted(rows, key=lambda r: (_date_key(r, "at"), str(r["s"]), str(r["p"]),
                                       r["op"] == "set", _line(r)))


def _create(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(data)


@dataclass(frozen=True, eq=False)
class PlayerFiles:
    """The files of an export but its pages and index, as values: rows by century, name
    rows, the calendars, and the tables of the two archives."""

    entities: Mapping[int, tuple[Json, ...]]
    events: Mapping[int, tuple[Json, ...]]
    facts: Mapping[int, tuple[Json, ...]]
    names: tuple[Json, ...]
    calendars: Json
    present: Mapping[str, Mapping[str, NDArray[Any]]]
    known: Mapping[str, Mapping[str, NDArray[Any]]]


def start_export(folder: Path) -> None:
    """Make the new folder of an export; an existing one is refused."""
    if folder.exists():
        raise FileExistsError(f"{folder} exists; a player export goes to a new folder.")
    folder.mkdir(parents=True)


def write_files(folder: Path, files: PlayerFiles) -> None:
    """Write the rows, names, calendars and archives of an export into its folder."""
    years = sorted({*files.entities, *files.events, *files.facts})
    for year in years:
        for name, rows in zip(ROW_FILES, (files.entities.get(year, ()),
                                          files.events.get(year, ()),
                                          files.facts.get(year, ())), strict=True):
            data = b"".join(_line(row) for row in _sorted_rows(name, rows))
            _create(folder / CENTURIES / f"{year:04d}" / name, data)
    _create(folder / NAMES, b"".join(_line(row) for row in files.names))
    _create(folder / CALENDARS, _canonical(files.calendars))
    _create(folder / PRESENT, encode_archive({t: dict(c) for t, c in files.present.items()}))
    _create(folder / KNOWN, encode_archive({t: dict(c) for t, c in files.known.items()}))


def listed_files(folder: Path) -> list[Path]:
    """Every file of an export, in order, but the manifest and the index."""
    return sorted((path for path in folder.rglob("*") if path.is_file()
                   and path.relative_to(folder).as_posix() not in (MANIFEST, INDEX)),
                  key=lambda p: p.relative_to(folder).as_posix())


def write_manifest(folder: Path, value: Json) -> Path:
    """Write the manifest last, with the hash of every file but the index; no times and
    no absolute paths."""
    files = {path.relative_to(folder).as_posix(): {
        "sha256": sha256(data := path.read_bytes()).hexdigest(), "bytes": len(data)}
        for path in listed_files(folder)}
    manifest = {**value, "schema": SCHEMA, "algorithm": ALGORITHM, "files": files}
    path = folder / MANIFEST
    _create(path, _canonical(manifest))
    return path


def read_manifest(folder: Path) -> Json:
    try:
        value = json.loads((folder / MANIFEST).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise ValueError(f"{folder} is not a player export ({error}).") from None
    if not isinstance(value, dict) or value.get("schema") != SCHEMA:
        raise ValueError(f"{folder} is not a player export of schema {SCHEMA}.")
    return cast(Json, value)
