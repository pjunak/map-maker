# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""The search index of a history build (data model, search; ADR-0158; LW-C3).

``index.sqlite`` lies in the build folder beside the manifest, as the data model's
build on disk shows it. It is a cache: the manifest does not name it, so writing it
changes no hashed file, and its ``meta`` table records the build hash it was made from.
An index that is missing, of another version or made from another build is written
again. A new index is written to ``index.sqlite.pending`` and moved into place when it
is complete, so a failed run never leaves an index that looks complete.

The index is made from the build's JSON Lines files, one century at a time, each file
checked against the manifest, and from its resolved scenario. Rows go into SQLite in
batches; what is held in memory beside a century is what names and spans need: the
names lookup (what the formula needs of every entity), the towns' positions, the facts
that are open and the entities that ended.

Tables:

- ``entity`` and ``event``: one row per row of the record, with its dates as year, day
  and precision, its position (an event or entity placed ``at`` an entity takes that
  entity's), importance, secrecy and century folder. An entity ends with the last event
  that ends it, as on its page; an event's ``last`` is the last year it lasts into.
- ``link``: what a row names: participants by role, causes (``caused_by``), the event
  it is part of, its place (``at``), the targets of its effects (by lever) and
  identities among an effect's numbers or an entity's attributes; a fact links its
  subject to its object by predicate, and the event that changed it to both
  (``changed``).
- ``fact``: one row per span in which a fact held: from its ``set`` to the ``end`` or the
  next ``set`` of a single predicate that closed it (``until`` empty while it holds).
- ``text``: each row's name and a body of words, with the full-text index ``text_fts``
  (FTS5). The name is the game master's at the build's last year: the names lookup for
  an entity (LW-C1) and an event's title as its page has it (LW-C2). The body holds the
  kind's words, sub-kind, family and tags, the names a row's attributes and
  participants name, the event's place, the thing's other name rows and the owner's
  text with its names; not the generated sentences of its page, which need the whole
  record at once.
"""

import json
import os
import sqlite3
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from hashlib import sha256
from math import asin, cos, degrees, radians, sin, sqrt
from pathlib import Path

import numpy as np
from scipy.spatial import KDTree

from map_maker.history.adapters.build_files import (
    ENTITIES,
    EVENTS,
    FACTS,
    BuildFileError,
    HistoryBuild,
)
from map_maker.history.adapters.record_files import read_entities, read_events, read_facts
from map_maker.history.domain.dates import Duration, DurationUnit, Precision, StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.names import NAMES_STAGE, NameRow
from map_maker.history.domain.record import (
    EVENT_KIND,
    Entity,
    EntityKind,
    Event,
    Fact,
    FactOp,
    Place,
    Predicate,
    Value,
)
from map_maker.history.domain.scenario import Scenario
from map_maker.history.domain.text import (
    EVENT_TITLES,
    PAGES_STAGE,
    DateToken,
    Filling,
    choose,
    parse_text,
    place_phrase,
    words,
)
from map_maker.history.pipeline.names import Names
from map_maker.history.pipeline.pages import AGAIN, ENDS, NEAR_KM, naming
from map_maker.terrain.domain.seeds import stage_seed

INDEX = "index.sqlite"
PENDING = "index.sqlite.pending"
INDEX_VERSION = 1  # raise whenever the tables or what goes into them change
BATCH = 10_000  # rows inserted at once
TITLE_SENTENCE = 4000  # the sentence number of an event's title on its page (LW-C2)

_ENTITY_KINDS = frozenset(kind.value for kind in EntityKind)
_ENDING = ENDS | AGAIN  # events that end their first participant or take it back

_TABLES = """
CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL) WITHOUT ROWID;
CREATE TABLE entity (
    id TEXT PRIMARY KEY, kind TEXT NOT NULL,
    born INTEGER NOT NULL, born_day INTEGER, born_precision TEXT NOT NULL,
    ended INTEGER, ended_day INTEGER, ended_precision TEXT,
    lon REAL, lat REAL, at TEXT,
    importance REAL NOT NULL, secrecy REAL NOT NULL, century INTEGER NOT NULL);
CREATE TABLE event (
    id TEXT PRIMARY KEY, kind TEXT NOT NULL,
    start INTEGER NOT NULL, start_day INTEGER, start_precision TEXT NOT NULL,
    "end" INTEGER, end_day INTEGER, end_precision TEXT, last INTEGER NOT NULL,
    lon REAL, lat REAL, at TEXT,
    importance REAL NOT NULL, secrecy REAL NOT NULL, century INTEGER NOT NULL);
CREATE TABLE link (
    from_id TEXT NOT NULL, role TEXT NOT NULL, to_id TEXT NOT NULL,
    PRIMARY KEY (from_id, role, to_id)) WITHOUT ROWID;
CREATE TABLE fact (
    s TEXT NOT NULL, s_kind TEXT NOT NULL, p TEXT NOT NULL, o TEXT, v TEXT,
    since INTEGER NOT NULL, since_day INTEGER, since_precision TEXT NOT NULL,
    until INTEGER, until_day INTEGER, until_precision TEXT,
    set_by TEXT, ended_by TEXT);
CREATE TABLE text (
    n INTEGER PRIMARY KEY, id TEXT NOT NULL UNIQUE, name TEXT NOT NULL, body TEXT NOT NULL);
CREATE VIRTUAL TABLE text_fts USING fts5(
    name, body, content='text', content_rowid='n',
    tokenize='unicode61 remove_diacritics 2');
"""

_INDEXES = """
CREATE INDEX entity_kind ON entity (kind);
CREATE INDEX entity_born ON entity (born);
CREATE INDEX entity_lat ON entity (lat);
CREATE INDEX event_kind ON event (kind);
CREATE INDEX event_start ON event (start);
CREATE INDEX event_lat ON event (lat);
CREATE INDEX link_to ON link (to_id);
CREATE INDEX fact_s ON fact (s);
CREATE INDEX fact_o ON fact (o);
CREATE INDEX fact_since ON fact (since);
"""

_INSERT = {
    "entity": "INSERT INTO entity VALUES (?, ?, ?, ?, ?, NULL, NULL, NULL, ?, ?, ?, ?, ?, ?)",
    "event": "INSERT INTO event VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
    "link": "INSERT OR IGNORE INTO link VALUES (?, ?, ?)",
    "fact": "INSERT INTO fact VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
    "text": "INSERT INTO text VALUES (?, ?, ?, ?)",
}

type _Row = tuple[object, ...]


class SearchIndexError(ValueError):
    """An index that cannot be written or read: a row that names a thing without a name,
    or a file SQLite cannot use."""


# Dates


def _columns(date: StandardDate | None) -> tuple[int | None, int | None, str | None]:
    if date is None:
        return None, None, None
    return date.year, date.day, date.precision.value


def date_of(year: object, day: object, precision: object) -> StandardDate | None:
    """A date stored as its three columns; None when it has none."""
    if year is None:
        return None
    if not isinstance(year, int) or not isinstance(precision, str) or not (
            day is None or isinstance(day, int)):
        raise SearchIndexError("The index holds a date that is not a year, day and precision.")
    return StandardDate(year, day, Precision(precision))


def event_end(start: StandardDate, lasts: Duration | None, days_per_year: int
              ) -> StandardDate | None:
    """The first day after an event: its start plus how long it lasts, as on its page."""
    if lasts is None:
        return None
    if lasts.unit is DurationUnit.YEARS:
        return StandardDate(start.year + lasts.amount, start.day, start.precision)
    if start.day is None:
        return StandardDate(start.year + lasts.amount // days_per_year, None, start.precision)
    total = start.day - 1 + lasts.amount
    return StandardDate(start.year + total // days_per_year, total % days_per_year + 1,
                        Precision.DAY)


def last_year(start: StandardDate, end: StandardDate | None) -> int:
    """The last year an event lasts into; its end is the first day after it."""
    if end is None:
        return start.year
    if end.day is None or end.day == 1:
        return max(start.year, end.year - 1)
    return end.year


# Reading the record


def _checked_rows[R](build: HistoryBuild, year: int, name: str,
                     read: Callable[[Path], tuple[R, ...]]) -> tuple[R, ...]:
    """The rows of one file of a century, after checking it against the manifest."""
    record = build.century(year)
    path = build.path / record.folder / name
    expected = record.files[name]
    try:
        data = path.read_bytes()
    except OSError as error:
        raise BuildFileError(f"Build file {path} cannot be read ({error}).") from None
    if len(data) != expected.bytes or sha256(data).hexdigest() != expected.sha256:
        raise BuildFileError(f"Build file {path} is missing or changed.")
    return read(path)


def _all_entities(build: HistoryBuild) -> Iterator[Entity]:
    for record in build.centuries:
        yield from _checked_rows(build, record.year, ENTITIES, read_entities)


def _all_facts(build: HistoryBuild) -> Iterator[Fact]:
    for record in build.centuries:
        yield from _checked_rows(build, record.year, FACTS, read_facts)


# Writing


def _unit(lon: float, lat: float) -> tuple[float, float, float]:
    phi, lam = radians(lat), radians(lon)
    return cos(phi) * cos(lam), cos(phi) * sin(lam), sin(phi)


def _identity_value(value: object) -> Identity | None:
    """A string that names a thing: ``kind-key`` of a known kind."""
    if not isinstance(value, str):
        return None
    try:
        identity = Identity.parse(value)
    except ValueError:
        return None
    return identity if identity.kind in _ENTITY_KINDS or identity.kind == EVENT_KIND else None


class _Towns:
    """The towns read so far, to tell a place that names no entity by the nearest town
    begun by its year within ``NEAR_KM``, as its page does."""

    def __init__(self, radius_km: float) -> None:
        self.angle = NEAR_KM / radius_km
        self._chord = 2 * sin(self.angle / 2) * (1 + 1e-9)
        self._ids: list[Identity] = []
        self._order: list[tuple[int, str]] = []
        self._xyz: list[tuple[float, float, float]] = []
        self._tree: KDTree | None = None
        self._years = np.zeros(0, dtype=np.int64)
        self._points = np.zeros((0, 3), dtype=np.float64)

    def add(self, entity: Entity) -> None:
        if entity.kind is EntityKind.TOWN and entity.where.lon is not None \
                and entity.where.lat is not None:
            self._ids.append(entity.id)
            self._order.append((entity.born.year, str(entity.id)))
            self._xyz.append(_unit(entity.where.lon, entity.where.lat))
            self._tree = None

    def near(self, place: Place, year: int) -> Identity | None:
        if place.at is not None or place.lon is None or place.lat is None or not self._ids:
            return None
        if self._tree is None:
            self._points = np.array(self._xyz, dtype=np.float64)
            self._years = np.array([order[0] for order in self._order], dtype=np.int64)
            self._tree = KDTree(self._points)
        here = np.array(_unit(place.lon, place.lat))
        found = [int(n) for n in self._tree.query_ball_point(here, self._chord)
                 if self._years[int(n)] <= year]
        if not found:
            return None
        dots = {n: float(self._points[n] @ here) for n in found}
        best = min(found, key=lambda n: (-dots[n], self._order[n]))
        if np.arccos(min(1.0, dots[best])) > self.angle:
            return None
        return self._ids[best]


class _Loader:
    """Puts the rows of a record into an index, century by century."""

    def __init__(self, db: sqlite3.Connection, names: Names, *, name_rows: Iterable[NameRow],
                 texts: Mapping[Identity, str], days_per_year: int, year: int, seed: int,
                 radius_km: float) -> None:
        self._db = db
        self._names = names
        self._year = year
        self._seed = seed
        self._days = days_per_year
        self._name_rows: dict[Identity, list[NameRow]] = {}
        for row in name_rows:
            self._name_rows.setdefault(row.id, []).append(row)
        self._texts = dict(texts)
        self._towns = _Towns(radius_km)
        self._open: dict[tuple[Identity, Predicate], dict[str, Fact]] = {}
        self._ended: dict[Identity, tuple[tuple[int, int, int], str, StandardDate | None]] = {}
        self._pending: dict[str, list[_Row]] = {table: [] for table in _INSERT}
        self._texts_written = 0

    # Batches

    def _add(self, table: str, row: _Row) -> None:
        rows = self._pending[table]
        rows.append(row)
        if len(rows) >= BATCH:
            self._flush(table)

    def _flush(self, table: str) -> None:
        rows = self._pending[table]
        if rows:
            self._db.executemany(_INSERT[table], rows)
            rows.clear()

    def _link(self, source: Identity, role: str, target: Identity) -> None:
        self._add("link", (str(source), role, str(target)))

    def _text(self, identity: Identity, name: str, body: Iterable[str]) -> None:
        self._texts_written += 1
        parts = list(dict.fromkeys(part for part in body if part))
        self._add("text", (self._texts_written, str(identity), name, "\n".join(parts)))

    # Names and words

    def name(self, identity: Identity, row: Identity) -> str:
        """The game master's name of a thing; an event without a name row is called by the
        title the index gave it."""
        if identity.kind == EVENT_KIND and identity not in self._name_rows:
            self._flush("text")
            found = self._db.execute("SELECT name FROM text WHERE id = ?",
                                     (str(identity),)).fetchone()
            if found is None:
                raise SearchIndexError(f"{row} names {identity}, which is not an earlier event "
                                       "of the record.")
            return str(found[0])
        try:
            return self._names.lookup(identity, None, self._year)
        except LookupError as error:
            raise SearchIndexError(f"{row}: {identity} has no name; it is in neither the record "
                                   f"nor the scenario ({error})") from None

    def _plain(self, text: str, row: Identity) -> str:
        """A text with its names in words; dates are left out."""
        out: list[str] = []
        for part in parse_text(text):
            if isinstance(part, str):
                out.append(part)
            elif not isinstance(part, DateToken):
                out.append(self.name(part.id, row))
        return "".join(out)

    def _other_names(self, identity: Identity) -> list[str]:
        return [row.pattern.fill(lambda other: self.name(other, identity))
                for row in self._name_rows.get(identity, ())]

    def _owner_text(self, identity: Identity) -> list[str]:
        text = self._texts.get(identity)
        return [] if text is None else [self._plain(text, identity)]

    def _title(self, event: Event) -> tuple[str, str | None]:
        """An event's title as its page has it, and its place in words."""
        values: dict[str, Filling] = {}
        roles: dict[str, list[Identity]] = {}
        for participant in event.who:
            members = roles.setdefault(participant.role, [])
            if participant.id not in members:
                members.append(participant.id)
        values.update({role: tuple(ids) for role, ids in roles.items()})
        everyone = tuple(dict.fromkeys(p.id for p in event.who))
        if everyone:
            values.setdefault("all", everyone)
        place = place_phrase(event.where, self._towns.near(event.where, event.start.year))
        if place is not None:
            values.setdefault("place", place)
        text = choose(EVENT_TITLES[event.kind], values, event.id, TITLE_SENTENCE,
                      self._seed).fill(values)
        title = self._plain(text[:1].upper() + text[1:], event.id)
        return title, None if place is None else self._plain(place, event.id)

    # Rows

    def _entity(self, entity: Entity, century: int) -> None:
        where = entity.where
        self._add("entity", (str(entity.id), entity.kind.value, *_columns(entity.born),
                             where.lon, where.lat, None if where.at is None else str(where.at),
                             entity.importance, entity.secrecy, century))
        if where.at is not None:
            self._link(entity.id, "at", where.at)
        body = [words(entity.kind)]
        body += [words(value) for key in ("sub_kind", "family")
                 if isinstance(value := entity.attrs.get(key), str)]
        body += [words(tag) for tag in entity.tags]
        for attribute, value in sorted(entity.attrs.items()):
            target = _identity_value(value)
            if target is not None:
                self._link(entity.id, attribute, target)
                body.append(self.name(target, entity.id))
            elif isinstance(value, str) and attribute not in ("sub_kind", "family"):
                body.append(words(value))
        body += self._other_names(entity.id)
        body += self._owner_text(entity.id)
        self._text(entity.id, self.name(entity.id, entity.id), body)

    def _event(self, event: Event, century: int) -> None:
        where = event.where
        end = event_end(event.start, event.lasts, self._days)
        self._add("event", (str(event.id), event.kind.value, *_columns(event.start),
                            *_columns(end), last_year(event.start, end), where.lon, where.lat,
                            None if where.at is None else str(where.at), event.importance,
                            event.secrecy, century))
        for participant in event.who:
            self._link(event.id, participant.role, participant.id)
        for cause in event.caused_by:
            self._link(event.id, "caused_by", cause)
        if event.part_of is not None:
            self._link(event.id, "part_of", event.part_of)
        if where.at is not None:
            self._link(event.id, "at", where.at)
        for effect in event.effects:
            target = effect.target if isinstance(effect.target, Identity) else effect.target.at
            if target is not None:
                self._link(event.id, effect.lever.value, target)
            for number, value in sorted(effect.numbers.items()):
                if (named := _identity_value(value)) is not None:
                    self._link(event.id, f"{effect.lever.value}.{number}", named)
        if event.who and event.kind in _ENDING:
            first = event.who[0].id
            key = (event.start.sort_key(), str(event.id))
            if first not in self._ended or self._ended[first][:2] < key:
                self._ended[first] = (*key, event.start if event.kind in ENDS else None)
        title, place = self._title(event)
        if event.id in self._name_rows:
            title = self.name(event.id, event.id)
        body = [words(event.kind), place or ""]
        body += [self.name(identity, event.id)
                 for identity in dict.fromkeys(p.id for p in event.who)]
        body += self._other_names(event.id)
        body += self._owner_text(event.id)
        self._text(event.id, title, body)

    def _fact_row(self, fact: Fact, until: Fact | None) -> _Row:
        return (str(fact.s), fact.s.kind, fact.p.value, None if fact.o is None else str(fact.o),
                None if fact.o is not None else json.dumps(fact.v, sort_keys=True),
                *_columns(fact.at), *_columns(None if until is None else until.at),
                None if fact.by is None else str(fact.by),
                None if until is None or until.by is None else str(until.by))

    def _fact(self, fact: Fact) -> None:
        if fact.o is not None:
            self._link(fact.s, fact.p.value, fact.o)
        if fact.by is not None:
            self._link(fact.by, "changed", fact.s)
            if fact.o is not None:
                self._link(fact.by, "changed", fact.o)
        key = str(fact.o) if fact.o is not None else json.dumps(fact.v, sort_keys=True)
        held = self._open.setdefault((fact.s, fact.p), {})
        if fact.op is FactOp.SET:
            closed = list(held.values()) if fact.p.single else (
                [held[key]] if key in held else [])
            for before in closed:
                self._add("fact", self._fact_row(before, fact))
            if fact.p.single:
                held.clear()
            held[key] = fact
        elif key in held:
            self._add("fact", self._fact_row(held.pop(key), fact))

    def century(self, year: int, entities: Sequence[Entity], events: Sequence[Event],
                facts: Sequence[Fact]) -> None:
        for entity in entities:
            self._towns.add(entity)
        for entity in entities:
            self._entity(entity, year)
        for event in events:
            self._event(event, year)
        for fact in sorted(facts, key=lambda f: f.at.sort_key()):
            self._fact(fact)
        for table in _INSERT:
            self._flush(table)

    def finish(self) -> None:
        for held in self._open.values():
            for fact in held.values():
                self._add("fact", self._fact_row(fact, None))
        self._flush("fact")
        # Facts in the order of what they say, not of when the record closed them, so the
        # order of rows tells nothing of the record (a player's index holds coarse dates).
        self._db.executescript(
            "CREATE TEMP TABLE fact_order AS SELECT * FROM fact "
            "ORDER BY s, p, since, since_day, o, v, until, until_day, set_by, ended_by;"
            "DELETE FROM fact; INSERT INTO fact SELECT * FROM fact_order ORDER BY rowid;"
            "DROP TABLE fact_order;")
        self._db.executemany(
            "UPDATE entity SET ended = ?, ended_day = ?, ended_precision = ? WHERE id = ?",
            ((*_columns(date), str(identity)) for identity, (_, _, date) in self._ended.items()
             if date is not None))
        for table in ("entity", "event"):
            self._db.execute(
                f"UPDATE {table} SET (lon, lat) = (SELECT e.lon, e.lat FROM entity e "
                f"WHERE e.id = {table}.at) WHERE lon IS NULL AND at IS NOT NULL")
        self._db.execute("INSERT INTO text_fts (text_fts) VALUES ('rebuild')")
        self._db.execute("INSERT INTO text_fts (text_fts) VALUES ('optimize')")


def write_index(build: HistoryBuild, scenario: Scenario, radius_km: float) -> Path:
    """Write the index of ``build`` into its folder, in the place of any there before; its
    path. ``scenario`` is the build's resolved scenario and ``radius_km`` its planet's
    radius."""
    if not radius_km > 0:
        raise ValueError(f"A planet's radius must be positive, not {radius_km}.")
    year = build.centuries[-1].year
    names = naming(scenario, _all_entities(build), _all_facts(build),
                   stage_seed(build.seed, NAMES_STAGE), radius_km)
    centuries = ((record.year,
                  _checked_rows(build, record.year, ENTITIES, read_entities),
                  _checked_rows(build, record.year, EVENTS, read_events),
                  _checked_rows(build, record.year, FACTS, read_facts))
                 for record in build.centuries)
    return write_rows_index(
        build.path, centuries, names, name_rows=scenario.names,
        texts={row.id: row.text for row in scenario.text},
        days_per_year=scenario.calendar.days_per_year, year=year,
        seed=stage_seed(build.seed, PAGES_STAGE), radius_km=radius_km,
        meta={"build_sha256": build.build_sha256}, where=str(build.path))


def write_rows_index(folder: Path, centuries: Iterable[tuple[int, Sequence[Entity],
                                                              Sequence[Event], Sequence[Fact]]],
                     names: Names, *, name_rows: Iterable[NameRow], texts: Mapping[Identity, str],
                     days_per_year: int, year: int, seed: int, radius_km: float,
                     meta: Mapping[str, str], where: str) -> Path:
    """Write ``index.sqlite`` into ``folder`` from rows given century by century, in the
    place of any there before; its path. Names come from ``names`` and ``name_rows`` at
    ``year``, titles from the pages stage ``seed``; ``meta`` adds rows to the meta table."""
    if not radius_km > 0:
        raise ValueError(f"A planet's radius must be positive, not {radius_km}.")
    target, pending = folder / INDEX, folder / PENDING
    pending.unlink(missing_ok=True)
    db = sqlite3.connect(pending)
    try:
        db.executescript("PRAGMA journal_mode = OFF; PRAGMA synchronous = OFF;" + _TABLES)
        loader = _Loader(db, names, name_rows=name_rows, texts=texts,
                         days_per_year=days_per_year, year=year, seed=seed, radius_km=radius_km)
        for century, entities, events, facts in centuries:
            loader.century(century, entities, events, facts)
        loader.finish()
        db.commit()
        db.executescript(_INDEXES)
        db.executemany("INSERT INTO meta VALUES (?, ?)", sorted({
            **meta, "version": str(INDEX_VERSION), "radius_km": repr(float(radius_km)),
            "year": str(year),
        }.items()))
        db.commit()
    except sqlite3.Error as error:
        db.close()
        pending.unlink(missing_ok=True)
        raise SearchIndexError(f"The index of {where} cannot be written ({error}).") from None
    except BaseException:
        db.close()
        pending.unlink(missing_ok=True)
        raise
    db.close()
    os.replace(pending, target)
    return target


# Reading


@dataclass(frozen=True)
class Near:
    """A circle on the planet: its centre in degrees and its radius in km."""

    lon: float
    lat: float
    km: float

    def __post_init__(self) -> None:
        if not (-180 <= self.lon <= 360 and -90 <= self.lat <= 90 and self.km > 0):
            raise ValueError("A place is a longitude from -180 to 360, a latitude from -90 to "
                             f"90 and a positive distance, not {self.lon}, {self.lat}, "
                             f"{self.km}.")


@dataclass(frozen=True)
class Question:
    """What to find; every part given narrows it. ``words`` are words a row's name or body
    must hold (each as the start of a word), ``kind`` an entity kind, an event kind or
    ``event``; ``since`` and ``until`` bound the years a row lasts into; ``linked`` names
    an identity a row is linked to either way. ``at`` asks for the facts that held at any
    time in a year instead of rows, with the other parts applied to their subject."""

    words: tuple[str, ...] = ()
    kind: str | None = None
    since: int | None = None
    until: int | None = None
    near: Near | None = None
    linked: Identity | None = None
    at: int | None = None


@dataclass(frozen=True)
class RowHit:
    """An entity or event found: its name, its date (born or start) and when an entity
    ended."""

    id: Identity
    kind: str
    name: str
    date: StandardDate
    ended: StandardDate | None


@dataclass(frozen=True)
class FactHit:
    """A fact that held: its subject, predicate, object or value, the names of subject and
    object, and the span in which it held (``until`` None while it still holds)."""

    s: Identity
    s_name: str | None
    p: Predicate
    o: Identity | None
    o_name: str | None
    v: Value | None
    since: StandardDate
    until: StandardDate | None


def _distance_km(radius_km: float) -> Callable[[object, object, object, object], float | None]:
    def distance(lon1: object, lat1: object, lon2: object, lat2: object) -> float | None:
        numbers = [float(value) for value in (lon1, lat1, lon2, lat2)
                   if isinstance(value, int | float)]
        if len(numbers) != 4:
            return None
        a1, b1, a2, b2 = (radians(number) for number in numbers)
        h = sin((b2 - b1) / 2) ** 2 + cos(b1) * cos(b2) * sin((a2 - a1) / 2) ** 2
        return 2 * radius_km * asin(min(1.0, sqrt(h)))
    return distance


def _match(terms: Sequence[str]) -> str:
    """An FTS5 query that needs every term, each as the start of a word; the terms are
    quoted, so nothing in them is read as query syntax."""
    return " ".join('"' + term.replace('"', '""') + '"*' for term in terms)


class _Where:
    """The conditions of one query and their parameters."""

    def __init__(self) -> None:
        self.parts: list[str] = []
        self.values: dict[str, object] = {}

    def add(self, sql: str, **values: object) -> None:
        self.parts.append(sql)
        self.values.update(values)

    @property
    def sql(self) -> str:
        return " AND ".join(self.parts) if self.parts else "1"


_WORDS = ("{column} IN (SELECT t.id FROM text_fts JOIN text t ON t.n = text_fts.rowid "
          "WHERE text_fts MATCH :match)")
_LINKED = ("{column} IN (SELECT to_id FROM link WHERE from_id = :linked "
           "UNION SELECT from_id FROM link WHERE to_id = :linked) AND {column} <> :linked")
_NEAR = ("{table}.lat BETWEEN :lat_low AND :lat_high "
         "AND distance_km({table}.lon, {table}.lat, :lon, :lat) <= :km")


class SearchIndex:
    """An index opened for reading; use it in a ``with`` block."""

    def __init__(self, path: Path) -> None:
        if not path.is_file():
            raise SearchIndexError(f"{path} is not a search index.")
        try:
            self._db = sqlite3.connect(f"{path.absolute().as_uri()}?mode=ro", uri=True)
            meta = dict(self._db.execute("SELECT key, value FROM meta").fetchall())
            self.version = int(meta["version"])
            self.build_sha256 = str(meta["build_sha256"])
            self.radius_km = float(meta["radius_km"])
            self.year = int(meta["year"])
        except (sqlite3.Error, KeyError, ValueError) as error:
            self.close()
            raise SearchIndexError(f"{path} is not a search index ({error}).") from None
        self._db.create_function("distance_km", 4, _distance_km(self.radius_km),
                                 deterministic=True)

    def close(self) -> None:
        if hasattr(self, "_db"):
            self._db.close()

    def __enter__(self) -> SearchIndex:
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def _common(self, where: _Where, question: Question, column: str, table: str, *,
                linked: bool = True) -> None:
        """Conditions on words, links and place, for the identity in ``column`` and the
        position in ``table``."""
        if question.words:
            where.add(_WORDS.format(column=column), match=_match(question.words))
        if linked and question.linked is not None:
            where.add(_LINKED.format(column=column), linked=str(question.linked))
        if question.near is not None:
            near = question.near
            band = degrees(near.km / self.radius_km)
            where.add(_NEAR.format(table=table), lat_low=near.lat - band,
                      lat_high=near.lat + band, lon=near.lon, lat=near.lat, km=near.km)

    def _run(self, sql: str, values: dict[str, object]) -> list[tuple[object, ...]]:
        try:
            return self._db.execute(sql, values).fetchall()
        except sqlite3.Error as error:
            raise SearchIndexError(f"The search failed ({error}).") from None

    def rows(self, question: Question) -> tuple[RowHit, ...]:
        """The entities and events that answer ``question``, by date, then identity."""
        if question.at is not None:
            raise ValueError("A question for a date asks for facts.")
        kind = question.kind
        found: list[tuple[object, ...]] = []
        if kind is None or kind in _ENTITY_KINDS:
            where = _Where()
            if kind is not None:
                where.add("e.kind = :kind", kind=kind)
            if question.until is not None:
                where.add("e.born <= :until", until=question.until)
            if question.since is not None:
                where.add("(e.ended IS NULL OR e.ended >= :since)", since=question.since)
            self._common(where, question, "e.id", "e")
            found += self._run(
                "SELECT e.id, e.kind, t.name, e.born, e.born_day, e.born_precision, e.ended, "
                "e.ended_day, e.ended_precision FROM entity e LEFT JOIN text t ON t.id = e.id "
                f"WHERE {where.sql}", where.values)
        if kind is None or kind not in _ENTITY_KINDS:
            where = _Where()
            if kind is not None and kind != EVENT_KIND:
                where.add("v.kind = :kind", kind=kind)
            if question.until is not None:
                where.add("v.start <= :until", until=question.until)
            if question.since is not None:
                where.add("v.last >= :since", since=question.since)
            self._common(where, question, "v.id", "v")
            found += self._run(
                "SELECT v.id, v.kind, t.name, v.start, v.start_day, v.start_precision, NULL, "
                f"NULL, NULL FROM event v LEFT JOIN text t ON t.id = v.id WHERE {where.sql}",
                where.values)
        hits: list[RowHit] = []
        for identity, row_kind, name, *dates in found:
            date = date_of(*dates[:3])
            if date is None:
                raise SearchIndexError(f"{identity} has no date in the index.")
            hits.append(RowHit(Identity.parse(str(identity)), str(row_kind), str(name or ""),
                               date, date_of(*dates[3:])))
        hits.sort(key=lambda hit: (hit.date.sort_key(), str(hit.id)))
        return tuple(hits)

    def facts(self, question: Question) -> tuple[FactHit, ...]:
        """The facts that held at any time in the year ``question.at`` whose subject the
        other parts of the question name, by the start of their span, subject, predicate
        and object."""
        if question.at is None:
            raise ValueError("A question for facts names a year.")
        where = _Where()
        where.add("f.since <= :at AND (f.until IS NULL OR f.until >= :at)", at=question.at)
        if question.kind is not None:
            where.add("f.s_kind = :kind", kind=question.kind)
        if question.linked is not None:
            where.add("(f.s = :linked OR f.o = :linked)", linked=str(question.linked))
        self._common(where, question, "f.s", "se", linked=False)
        rows = self._run(
            "SELECT f.s, ts.name, f.p, f.o, tob.name, f.v, f.since, f.since_day, "
            "f.since_precision, f.until, f.until_day, f.until_precision FROM fact f "
            "LEFT JOIN text ts ON ts.id = f.s LEFT JOIN text tob ON tob.id = f.o "
            f"LEFT JOIN entity se ON se.id = f.s WHERE {where.sql}", where.values)
        hits: list[FactHit] = []
        for s, s_name, p, o, o_name, v, *dates in rows:
            since = date_of(*dates[:3])
            if since is None:
                raise SearchIndexError(f"A fact on {s} has no date in the index.")
            hits.append(FactHit(
                Identity.parse(str(s)), None if s_name is None else str(s_name), Predicate(p),
                None if o is None else Identity.parse(str(o)),
                None if o_name is None else str(o_name),
                None if v is None else json.loads(str(v)), since, date_of(*dates[3:])))
        hits.sort(key=lambda hit: (hit.since.sort_key(), str(hit.s), hit.p.value,
                                   str(hit.o) if hit.o is not None else json.dumps(hit.v)))
        return tuple(hits)


def index_fits(path: Path, build_sha256: str, radius_km: float | None = None) -> bool:
    """Whether the index at ``path`` is of this version and was made from the build with
    this hash (and, when given, on a planet of this radius)."""
    try:
        with SearchIndex(path) as index:
            return (index.version == INDEX_VERSION and index.build_sha256 == build_sha256
                    and (radius_km is None or index.radius_km == float(radius_km)))
    except SearchIndexError:
        return False
