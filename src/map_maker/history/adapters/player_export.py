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

Every identity is an opaque key. Files are created in a new folder, never overwritten.
Before the manifest is written, the **leak check** reads every file back by its type and
refuses the export, naming the file and the row, when anything holds a true identity, an
identity or a name of a row the players do not get, the secret of its keys, a token of
text, a row finer than its level allows (a date, a place on something hidden or only
rumoured, the end of an event after the date, a renaming's future end), rows in an order
that is not that of what they show, or an end of an entity that no event of its own gives.
A folder without a manifest is not an export.

The check takes each row's level and cap from the same assessment that chose the rows:
it catches a writer that shows more than a row's level, not a level that is wrong. It
looks for a hidden row's name only where nothing players get holds the same words (a
name, the owner's text for players, a calendar, a word of every export), so a guild
called "Harvest" is not looked for. It is a net for a programming error; that a hidden row
changes nothing players get is shown by the twin tests (``tests/test_history_player_twin.py``).
"""

import json
import re
import sqlite3
from collections.abc import Iterable, Mapping
from contextlib import closing
from dataclasses import dataclass, field
from hashlib import sha256
from pathlib import Path
from typing import Any, cast

import numpy as np
from numpy.typing import NDArray

from map_maker.history.adapters.pages import MARKER as PAGES_MARKER
from map_maker.history.domain.dates import Duration, DurationUnit, Precision, StandardDate
from map_maker.history.domain.ids import BASE32, IDENTITY_LEVEL, KEY_LENGTH, Cell, cell_of
from map_maker.history.domain.journal import Source
from map_maker.history.domain.knowledge import (
    ALGORITHM,
    LENGTH_NUMBERS,
    PLACED,
    RUMOUR_CELL_LEVEL,
    Level,
    after,
    cell_centre,
    date_allowed,
    date_plus,
)
from map_maker.history.domain.record import ENDS, EntityKind
from map_maker.terrain.adapters.archives import encode_archive

SCHEMA = "history-player-v1"
MANIFEST = "manifest.json"
CALENDARS = "calendars.json"
CENTURIES = "centuries"
NAMES = "names.jsonl"
PRESENT = "present/state.npz"
KNOWN = "map/known.npz"
ACCOUNTS = "accounts.jsonl"
PAGES = "pages"
INDEX = "index.sqlite"
ROW_FILES = ("entities.jsonl", "events.jsonl", "facts.jsonl")

_ROW_KINDS = "|".join(sorted({*(k.value for k in EntityKind), "event", "calendar"},
                             key=lambda k: -len(k)))
_OPAQUE = re.compile(rf"(?<![a-z0-9_-])((?:{_ROW_KINDS})-[{BASE32}]{{{KEY_LENGTH}}})(?![a-z0-9_-])")
_TOKEN = re.compile(r"[a-z0-9_-]+")
_WORD = re.compile(r"\w+")
PHRASE_WORDS = 6  # the longest run of words a fixed phrase lends a name
_FRONT_DATE = re.compile(r"^(born|ended): \{year: (-?[0-9]+)(?:, day: ([0-9]+))?, "
                         r"precision: ([a-z]+)\}$", re.MULTILINE)
_FRONT_ID = re.compile(r'^id: "([^"]+)"$', re.MULTILINE)
_PRECISION_RANK = {precision: rank for rank, precision in enumerate(Precision)}
_TEXT_TOKEN = re.compile(r"\{(?:date:[a-z_]+|[a-z][a-z0-9_]*-[a-z0-9_-]+(?::plain)?)\}")

type Json = dict[str, object]


class LeakError(ValueError):
    """An export that would show the players something they may not see."""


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


def write_accounts(folder: Path, rows: Iterable[Json]) -> None:
    """Write what the party was told and saw into an export of a campaign, by day."""
    _create(folder / ACCOUNTS, b"".join(map(_line, rows)))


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


# The leak check


def normalized(name: str) -> tuple[str, ...]:
    """A name as lower-case words, as the check compares it."""
    return tuple(_WORD.findall(name.lower()))


def phrases(text: str, longest: int = PHRASE_WORDS) -> set[tuple[str, ...]]:
    """Every run of up to ``longest`` words of a text, as the check compares names."""
    words = normalized(text)
    return {words[a:b] for a in range(len(words))
            for b in range(a + 1, min(len(words), a + longest) + 1)}


@dataclass(frozen=True, eq=False)
class RowRule:
    """What an exported row may show: its level, the highest level its secrecy allows
    this observer, and whether the owner's text of its row is marked for players."""

    level: Level
    allowed: Level
    players_text: bool


@dataclass(frozen=True, eq=False)
class Secrets:
    """What no file of an export may hold, and the rules exported rows obey.

    ``true_ids`` are the identities of every row of the build and the scenario, with
    ``true_keys`` the generated keys among them and ``true_numbers`` their key numbers;
    ``hidden_ids`` the opaque identities of rows not exported; ``hidden_names`` the names
    of those rows as words, each with the true identity of its row for the game master's
    message, less any that players get for another reason (a name an exported row bears,
    a string a row they get carries, a word of every export); ``exported`` the opaque
    identities of exported rows with their rules; ``date`` the observer's date; ``key``
    the secret of the opaque keys; ``hidden_cells`` the level-12 cells where something
    hidden or only rumoured stands and nothing placed that players know; ``subjects`` the
    opaque subject of every exported event that ends or takes back its subject (None:
    one players do not get); ``days_per_year`` the standard year's; ``told`` the opaque
    identities of the things there are accounts of (LW-G3), which may be named but have no
    row unless they are exported too."""

    true_ids: frozenset[str]
    true_keys: frozenset[str]
    true_numbers: frozenset[int]
    hidden_ids: frozenset[str]
    hidden_names: Mapping[tuple[str, ...], str]
    exported: Mapping[str, RowRule]
    date: StandardDate
    key: bytes
    hidden_cells: frozenset[str]
    subjects: Mapping[str, str | None]
    days_per_year: int
    told: frozenset[str] = frozenset()
    longest: int = field(init=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "longest", max((len(n) for n in self.hidden_names),
                                                default=0))


class _Check:
    def __init__(self, secrets: Secrets, folder: Path) -> None:
        self.secrets = secrets
        self.folder = folder
        self.hidden_keys = frozenset(i.partition("-")[2] for i in secrets.hidden_ids)
        self.key_hex = secrets.key.hex()
        self.born: dict[str, tuple[int, int, int]] = {}  # entities by opaque id
        self.events: dict[str, tuple[str, tuple[int, int, int]]] = {}  # kind, shown start
        self.ended: list[tuple[str, str, tuple[int, int, int]]] = []  # where, entity, date
        self.shown_born: list[tuple[str, str, tuple[int, int, int]]] = []

    def fail(self, where: str, problem: str) -> LeakError:
        return LeakError(f"Leak check: {where}: {problem}")

    def text(self, value: str, where: str) -> None:
        s = self.secrets
        lowered = value.lower()
        if self.key_hex in lowered:
            raise self.fail(where, "holds the secret of the export's keys.")
        for token in _TOKEN.findall(lowered):
            key = token.partition("-")[2]
            if token in s.true_ids:
                raise self.fail(where, f"holds the true identity {token}.")
            if token in s.true_keys or key in s.true_keys:
                raise self.fail(where, f"holds the true key of a row ({token}).")
            if token in s.hidden_ids or token in self.hidden_keys or key in self.hidden_keys:
                raise self.fail(where, f"holds the identity of a hidden row ({token}).")
        for found in _OPAQUE.findall(lowered):
            if found not in s.exported and found not in s.told:
                raise self.fail(where, f"names {found}, which is not a row of the export.")
        if _TEXT_TOKEN.search(value):
            raise self.fail(where, f"holds a token of text: {_TEXT_TOKEN.search(value)[0]}.")  # pyright: ignore[reportOptionalSubscript]
        if not s.hidden_names:
            return
        # Names are looked for line by line: the lines of a text are separate values (the
        # parts of an index's body), so a name never runs from one into the next.
        for line in value.splitlines():
            words = _WORD.findall(line.lower())
            for size in range(1, min(s.longest, len(words)) + 1):
                for start in range(len(words) - size + 1):
                    gram = tuple(words[start:start + size])
                    if gram in s.hidden_names:
                        shown = line.strip() if len(line.strip()) <= 120 \
                            else line.strip()[:117] + "..."
                        raise self.fail(where, "holds the name of a hidden row: "
                                               f"{' '.join(gram)!r} (the name of "
                                               f"{s.hidden_names[gram]}), in {shown!r}.")

    def json_value(self, value: object, where: str) -> None:
        if isinstance(value, str):
            self.text(value, where)
        elif isinstance(value, dict):
            for key, item in cast(dict[str, object], value).items():
                self.text(key, where)
                self.json_value(item, f"{where}.{key}")
        elif isinstance(value, list):
            for n, item in enumerate(cast(list[object], value)):
                self.json_value(item, f"{where}[{n}]")

    def array(self, array: NDArray[Any], where: str) -> None:
        if array.dtype.kind in "biuf" and self.secrets.key in array.tobytes():
            raise self.fail(where, "holds the secret of the export's keys.")
        if array.dtype.kind in "US":
            for n, item in enumerate(array.ravel().tolist()):
                self.text(item if isinstance(item, str) else item.decode("utf-8", "replace"),
                          f"{where}[{n}]")
        elif array.dtype.kind in "iu" and array.dtype.itemsize == 8 and array.size:
            values = set(np.unique(array.astype(np.uint64)).tolist())
            leaked = values & self.secrets.true_numbers
            if leaked:
                raise self.fail(where, f"holds the key number of a row ({min(leaked)}).")
        elif array.dtype.kind not in "biuf":
            raise self.fail(where, f"holds values of type {array.dtype}.")

    # Rows and their cut

    def _rule(self, row: Json, where: str) -> RowRule:
        identity = row.get("id")
        rule = self.secrets.exported.get(str(identity))
        if rule is None:
            raise self.fail(where, f"row {identity} is not an exported row.")
        if row.get("level") != rule.level.word:
            raise self.fail(where, f"row {identity} is shown at {row.get('level')}, not at "
                                   f"{rule.level.word}.")
        if rule.level > rule.allowed:
            raise self.fail(where, f"row {identity} is past its secrecy's cap.")
        return rule

    def _date(self, value: object, level: Level, where: str, *, latest: bool = False
              ) -> StandardDate:
        if not isinstance(value, dict):
            raise self.fail(where, "has no date.")
        found = cast(dict[str, Any], value)
        try:
            date = StandardDate(int(found["year"]), found.get("day"),
                                Precision(found["precision"]))
        except (KeyError, TypeError, ValueError):
            raise self.fail(where, f"has a date that is not a date: {found}.") from None
        if not date_allowed(date, level, self.secrets.date.year):
            raise self.fail(where, f"shows a date finer than {level.word} allows: {found}.")
        if latest and after(date, self.secrets.date):
            raise self.fail(where, "is dated after the date of the export.")
        return date

    def _place(self, value: object, level: Level, where: str, *, own: bool = False) -> None:
        """A place no finer than its level, and an exact place (a level-12 cell) not on
        something hidden or only rumoured unless it is the row's own."""
        if value is None:
            return
        if not isinstance(value, dict):
            raise self.fail(where, "has a place that is not an object.")
        place = cast(dict[str, Any], value)
        lon, lat = place.get("lon"), place.get("lat")
        if not own and level is not Level.RUMOUR and isinstance(lon, int | float) \
                and isinstance(lat, int | float) and str(place.get("cell", "")).startswith(
                    f"{IDENTITY_LEVEL}/") \
                and str(cell_of(float(lon), float(lat))) in self.secrets.hidden_cells:
            raise self.fail(where, "shows the exact place of something hidden or only "
                                   "rumoured.")
        if "cell" in place and str(place["cell"]).startswith(f"{RUMOUR_CELL_LEVEL}/"):
            level = Level.RUMOUR  # a known row's place shown as a rumour's
        if level is Level.RUMOUR:
            if set(place) != {"lon", "lat", "cell"}:
                raise self.fail(where, f"a rumour's place shows {sorted(place)}.")
            cell = Cell.parse(str(place["cell"]))
            lon, lat = cell_centre(cell)
            if cell.level != RUMOUR_CELL_LEVEL or abs(lon - place["lon"]) > 1e-9 \
                    or abs(lat - place["lat"]) > 1e-9:
                raise self.fail(where, "a rumour's place is not the centre of its level-8 "
                                       "cell.")

    def entity(self, row: Json, where: str) -> None:
        rule = self._rule(row, where)
        level = rule.level
        allowed = {"id", "kind", "level", "born", "where"}
        if level >= Level.KNOWN:
            allowed |= {"sub_kind", "tags", "text"}
        extra = set(row) - allowed
        if extra:
            raise self.fail(where, f"row {row['id']} at {level.word} shows {sorted(extra)}.")
        if "text" in row and not rule.players_text:
            raise self.fail(where, f"row {row['id']} shows text not marked for players.")
        if "born" in row:
            born = self._date(row["born"], level, f"{where}.born", latest=True)
            self.born[str(row["id"])] = born.sort_key()
        self._place(row.get("where"), level, f"{where}.where", own=row.get("kind") in PLACED)

    def event(self, row: Json, where: str) -> None:
        rule = self._rule(row, where)
        level = rule.level
        allowed = {"id", "kind", "level", "start", "where", "who"}
        if level >= Level.KNOWN:
            allowed |= {"effects", "text"}
        if level is Level.DETAILED:
            allowed |= {"lasts", "under_way", "caused_by", "part_of"}
        extra = set(row) - allowed
        if extra:
            raise self.fail(where, f"row {row['id']} at {level.word} shows {sorted(extra)}.")
        if "text" in row and not rule.players_text:
            raise self.fail(where, f"row {row['id']} shows text not marked for players.")
        start = self._date(row.get("start"), level, f"{where}.start", latest=True)
        self.events[str(row["id"])] = (str(row.get("kind")), start.sort_key())
        self._place(row.get("where"), level, f"{where}.where")
        lasts = row.get("lasts")
        if isinstance(lasts, dict):
            (unit, amount), = cast(dict[str, int], lasts).items()
            end = date_plus(start, Duration(int(amount), DurationUnit(unit)),
                            self.secrets.days_per_year)
            if after(end, self.secrets.date):
                raise self.fail(where, "shows the end of an event after the date of the "
                                       "export.")
        for n, effect in enumerate(cast(list[dict[str, object]], row.get("effects", []))):
            if isinstance(effect.get("target"), dict):
                self._place(effect["target"], level, f"{where}.effects[{n}].target")
            for name, unit in LENGTH_NUMBERS.items():
                length = effect.get(name)
                if isinstance(length, int) and not isinstance(length, bool) and length >= 1 \
                        and after(date_plus(start, Duration(length, unit),
                                            self.secrets.days_per_year), self.secrets.date):
                    raise self.fail(f"{where}.effects[{n}]", f"shows a length ({name}) that "
                                                             "reaches past the date.")
        who = row.get("who", [])
        if level is Level.RUMOUR and isinstance(who, list) and len(cast(list[object], who)) > 1:
            raise self.fail(where, f"a rumour names {len(cast(list[object], who))} "
                                   "participants.")
        if level is Level.KNOWN:
            for effect in cast(list[dict[str, object]], row.get("effects", [])):
                if set(effect) - {"lever", "target"}:
                    raise self.fail(where, "a known row shows the numbers of an effect.")

    def fact(self, row: Json, where: str) -> None:
        level_word = row.get("level")
        try:
            level = Level.of_word(str(level_word))
        except ValueError:
            raise self.fail(where, f"a fact shows the level {level_word!r}.") from None
        if level < Level.KNOWN:
            raise self.fail(where, "a fact below known is exported.")
        extra = set(row) - {"op", "s", "p", "o", "v", "at", "by", "level"}
        if extra or ("by" in row and level is not Level.DETAILED):
            raise self.fail(where, f"a fact shows {sorted(extra) or ['by']}.")
        for key in ("s", "o", "by"):
            if key in row and str(row[key]) not in self.secrets.exported:
                raise self.fail(where, f"a fact's {key} is not an exported row.")
        self._date(row.get("at"), level, f"{where}.at", latest=True)

    def names(self, path: Path, rel: str) -> None:
        """A name row's years lie at or before the date: a renaming's later end is the
        future."""
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            row = cast(dict[str, object], json.loads(line))
            for key in ("from", "until"):
                year = row.get(key)
                if isinstance(year, int) and year > self.secrets.date.year:
                    raise self.fail(f"{rel} line {n}", f"a name's {key!r} is after the date "
                                                       "of the export.")

    def present(self, data: Mapping[str, NDArray[Any]], rel: str) -> None:
        """The kingdoms and towns of the political map in the order of their opaque
        identities, never of their age."""
        for name in ("kingdom.id", "town.id"):
            if name in data:
                listed = [str(item) for item in data[name].tolist()]
                if listed != sorted(listed):
                    raise self.fail(f"{rel}:{name}", "lists its rows in another order than "
                                                     "their identities'.")

    def index_order(self, db: sqlite3.Connection, rel: str) -> None:
        """The index holds its rows in the order of what they show, never of the
        record: entities and events by date and identity, the text by century, entities
        before events, then date and identity, and that of things without a row last, by
        identity; facts by subject, predicate and span."""
        def rank(precision: object) -> int:
            return _PRECISION_RANK.get(Precision(str(precision)), 0) if precision else 0

        def ordered(table: str, keys: list[tuple[Any, ...]]) -> None:
            if keys != sorted(keys):
                raise self.fail(f"{rel}:{table}", "holds its rows in another order than "
                                                  "that of what they show.")

        found: dict[str, tuple[Any, ...]] = {}
        for table, group in (("entity", 0), ("event", 1)):
            date = "born" if table == "entity" else "start"
            keys = [(century, group, year, day or 0, rank(precision), str(identity))
                    for identity, year, day, precision, century in db.execute(
                        f"SELECT id, {date}, {date}_day, {date}_precision, century FROM "
                        f"{table} ORDER BY rowid")]
            ordered(table, [key[2:] for key in keys])
            found.update({key[5]: key for key in keys})
        ordered("text", [(0, *found[identity]) if identity in found else (1, identity)
                         for (identity,) in db.execute("SELECT id FROM text ORDER BY n")])
        ordered("fact", [tuple((value is not None, value) for value in row) for row in
                         db.execute("SELECT s, p, since, since_day, o, v FROM fact "
                                    "ORDER BY rowid")])
        for identity, year, day, precision in db.execute(
                "SELECT id, ended, ended_day, ended_precision FROM entity "
                "WHERE ended IS NOT NULL"):
            self.ended.append((f"{rel}:entity", str(identity), (year, day or 0,
                                                                 rank(precision))))
        for identity, year, day, precision in db.execute(
                "SELECT id, born, born_day, born_precision FROM entity"):
            self.shown_born.append((f"{rel}:entity", str(identity),
                                    (year, day or 0, rank(precision))))

    def page(self, text: str, rel: str) -> None:
        """An entity page's beginning and end, for the check that each comes from the
        rows that show them."""
        found = _FRONT_ID.search(text)
        if found is None or "/_" in rel or rel.endswith("index.md"):
            return
        for key, year, day, precision in _FRONT_DATE.findall(text.split("\n---\n", 1)[0]):
            date = (int(year), int(day or 0), _PRECISION_RANK[Precision(precision)])
            (self.ended if key == "ended" else self.shown_born).append((rel, found[1], date))

    def ends(self) -> None:
        """No entity begins as its rows do not show, nor ends but by an exported event
        that ends that entity itself."""
        for where, identity, date in self.shown_born:
            if identity in self.born and self.born[identity] != date:
                raise self.fail(where, f"{identity} begins otherwise than its row shows.")
        for where, identity, date in self.ended:
            if not any(kind in ENDS and self.secrets.subjects.get(event) == identity
                       and start == date for event, (kind, start) in self.events.items()):
                raise self.fail(where, f"{identity} ends by no event of its own.")

    def rows(self, path: Path, rel: str) -> None:
        check = {"entities.jsonl": self.entity, "events.jsonl": self.event,
                 "facts.jsonl": self.fact}[path.name]
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            row = json.loads(line)
            where = f"{rel} line {n}"
            if not isinstance(row, dict):
                raise self.fail(where, "a row is not an object.")
            self.json_value(row, where)
            check(cast(Json, row), where)

    # Files by type

    def json_file(self, path: Path, rel: str) -> None:
        try:
            if path.suffix == ".jsonl":
                for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                    self.json_value(json.loads(line), f"{rel} line {n}")
            else:
                self.json_value(json.loads(path.read_text(encoding="utf-8")), rel)
        except (UnicodeDecodeError, ValueError) as error:
            if isinstance(error, LeakError):
                raise
            raise self.fail(rel, f"is not JSON ({error}).") from None

    def npz_file(self, path: Path, rel: str) -> None:
        try:
            with np.load(path, allow_pickle=False) as data:
                for name in data.files:
                    self.array(data[name], f"{rel}:{name}")
                if rel == PRESENT:
                    self.present({name: data[name] for name in data.files}, rel)
        except (OSError, ValueError) as error:
            if isinstance(error, LeakError):
                raise
            raise self.fail(rel, f"is not an archive of arrays ({error}).") from None

    def sqlite_file(self, path: Path, rel: str) -> None:
        with closing(sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True)) as db:
            tables = [str(name) for (name,) in db.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'")]
            fts = [name for (name,) in db.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' AND sql LIKE "
                "'CREATE VIRTUAL TABLE%fts5%'")]
            shadows = {f"{name}_{part}" for name in fts
                       for part in ("data", "idx", "content", "docsize", "config")}
            for table in tables:
                if table in fts:
                    continue
                for row_number, row in enumerate(db.execute(f'SELECT * FROM "{table}"')):
                    for value in row:
                        where = f"{rel}:{table} row {row_number + 1}"
                        if isinstance(value, str):
                            self.text(value, where)
                        elif isinstance(value, bytes) and table not in shadows:
                            self.text(value.decode("utf-8", "replace"), where)
            for name in fts:
                self._fts(db, name, rel)
            if rel == INDEX:
                self.index_order(db, rel)

    def _fts(self, db: sqlite3.Connection, name: str, rel: str) -> None:
        """An FTS5 index holds the words of its content table and nothing else: its terms
        are those of an index rebuilt from that table, and each is checked as a word."""
        sql = db.execute("SELECT sql FROM sqlite_master WHERE name = ?", (name,)).fetchone()[0]
        content = re.search(r"content\s*=\s*'([^']+)'", sql)
        if content is None:
            raise self.fail(rel, f"the full-text table {name} keeps its own copy of the text.")
        terms = self._terms(db, "main", name)
        with closing(sqlite3.connect(":memory:")) as fresh:
            columns = [row[1] for row in db.execute(f'PRAGMA table_info("{name}")')]
            fresh.execute(f"CREATE VIRTUAL TABLE t USING fts5({', '.join(columns)}, "
                          "tokenize='unicode61 remove_diacritics 2')")
            rows = db.execute(f'SELECT {", ".join(columns)} FROM "{content[1]}"').fetchall()
            fresh.executemany(f"INSERT INTO t VALUES ({', '.join('?' * len(columns))})", rows)
            rebuilt = self._terms(fresh, "main", "t")
        if terms != rebuilt:
            extra = sorted(terms - rebuilt)[:5]
            raise self.fail(rel, f"the full-text index {name} holds words its text does not "
                                 f"have: {extra}.")
        for term in sorted(terms):
            self.text(term, f"{rel}:{name} term")

    @staticmethod
    def _terms(db: sqlite3.Connection, schema: str, table: str) -> frozenset[str]:
        db.execute(f"CREATE VIRTUAL TABLE IF NOT EXISTS temp.vocab_{table} USING "
                   f"fts5vocab({schema}, {table}, 'row')")
        found = frozenset(str(term) for (term,) in db.execute(
            f"SELECT term FROM temp.vocab_{table}"))
        db.execute(f"DROP TABLE temp.vocab_{table}")
        return found

    def file(self, path: Path) -> None:
        rel = path.relative_to(self.folder).as_posix()
        parts = rel.split("/")
        if parts[0] == CENTURIES and path.name in ROW_FILES:
            self.rows(path, rel)
        elif path.suffix in (".json", ".jsonl"):
            self.json_file(path, rel)
            if rel == NAMES:
                self.names(path, rel)
        elif path.suffix == ".npz":
            self.npz_file(path, rel)
        elif path.suffix == ".sqlite":
            self.sqlite_file(path, rel)
        elif path.name == PAGES_MARKER:  # the line that marks the folder of pages
            self.text(path.read_text(encoding="utf-8"), rel)
        elif path.suffix == ".md":
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                raise self.fail(rel, "is not UTF-8 text.") from None
            self.text(text, rel)
            if parts[0] == PAGES:
                self.page(text, rel)
        else:
            raise self.fail(rel, "is a file of a type the check cannot read.")


def check_leaks(folder: Path, secrets: Secrets, *, manifest: Json | None = None) -> int:
    """Read every file of an export by its type and refuse anything the players may not
    see (see the module); also ``manifest`` before it is written. The number of files."""
    check = _Check(secrets, folder)
    files = sorted((p for p in folder.rglob("*") if p.is_file()),
                   key=lambda p: p.relative_to(folder).as_posix())
    for path in files:
        check.file(path)
    check.ends()
    if manifest is not None:
        check.json_value(manifest, MANIFEST)
    return len(files)


_FIELDS = frozenset({
    "id", "kind", "level", "born", "where", "lon", "lat", "cell", "at", "km", "cells",
    "sub_kind", "tags", "text", "start", "lasts", "who", "role", "caused_by", "part_of",
    "effects", "lever", "target", "op", "s", "p", "o", "v", "by", "name", "from", "until",
    "under_way",
    "year", "day", "precision", "days", "years", "schema", "observer", "homes", "date",
    "people", "faith", "kingdom", "orders", "files", "sha256", "bytes", "algorithm",
    "days_per_year", "local",
    "used_by", "epoch_year", "new_year_day", "era", "months", "week", "festivals", "month",
    "place", "town", "node", "band", "kingdoms", "towns", "planet", "known", "area", "map",
    "source", "words", "since", "told", *Source,
})


def fixed_phrases() -> frozenset[tuple[str, ...]]:
    """The runs of words every export may hold whatever its record: those of the pages'
    templates, labels and headings (the string constants of the modules that write them,
    without their docstrings), of the kinds, predicates, levers, precisions and levels,
    and the export's field names. A hidden row whose name is such a run ("House Fell"
    beside the event kind ``house_fell``) cannot be told apart from it, so the leak check
    does not look for it."""
    import ast
    import inspect

    from map_maker.history.adapters import account_pages
    from map_maker.history.adapters import pages as page_files
    from map_maker.history.domain import record, text
    from map_maker.history.pipeline import pages

    found: set[tuple[str, ...]] = {(field,) for field in _FIELDS}
    for module in (text, pages, page_files, account_pages):
        tree = ast.parse(inspect.getsource(module))
        docstrings: set[int] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Module | ast.ClassDef | ast.FunctionDef) and node.body:
                first = node.body[0]
                if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
                    docstrings.add(id(first.value))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str) \
                    and id(node) not in docstrings:
                found.update(phrases(node.value))
    for enum in (record.EntityKind, record.EventKind, record.Predicate, record.Lever,
                 record.Origin, Precision, Level):
        for member in enum:
            found.update(phrases(str(member.name if enum is Level else member.value)
                                 .replace("_", " ")))
    return frozenset(found)


def true_strings(identities: Iterable[Any]) -> tuple[frozenset[str], frozenset[str],
                                                   frozenset[int]]:
    """The identities as text, their generated keys and the keys' numbers."""
    from map_maker.history.domain.ids import key_number

    ids: set[str] = set()
    keys: set[str] = set()
    numbers: set[int] = set()
    for identity in identities:
        ids.add(str(identity))
        if identity.generated:
            keys.add(identity.key)
            numbers.add(key_number(identity))
    return frozenset(ids), frozenset(keys), frozenset(numbers)
