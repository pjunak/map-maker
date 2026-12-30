"""The record's rows as JSON Lines (ADR-0158, ``schemas/history/record-v1.schema.json``),
and the fates of a century's entries (``schemas/history/fates-v1.schema.json``).

A file holds rows of one type, one canonical JSON object per line, sorted so that the
same rows always give the same bytes: entities by identity, events by start and
identity, facts by date, subject, predicate and operation (an end before a set), fates by
document and pointer. A reader accepts only files in that form. Files are created, never
overwritten.
"""

import json
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import cast

from map_maker.history.domain.dates import Duration, DurationUnit, Precision, StandardDate
from map_maker.history.domain.fates import (
    By,
    Code,
    EntryRef,
    Fate,
    FateRow,
    FitNote,
    Note,
    Rank,
)
from map_maker.history.domain.ids import Cell, Identity
from map_maker.history.domain.record import (
    Authored,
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
    Value,
)
from map_maker.history.domain.selectors import Point

type Json = dict[str, object]


class RecordFileError(ValueError):
    """A record file that is not a valid, canonical file of one row type."""


# Writing


def _date(date: StandardDate) -> Json:
    value: Json = {"year": date.year, "precision": date.precision.value}
    if date.day is not None:
        value["day"] = date.day
    return value


def _place(place: Place) -> Json:
    value: Json = {}
    if place.lon is not None and place.lat is not None and place.cell is not None:
        value.update(lon=float(place.lon), lat=float(place.lat), cell=str(place.cell))
    if place.at is not None:
        value["at"] = str(place.at)
    if place.km is not None:
        value["km"] = float(place.km)
    if place.cells:
        value["cells"] = [str(cell) for cell in place.cells]
    return value


def _effect(effect: Effect) -> Json:
    target = str(effect.target) if isinstance(effect.target, Identity) else _place(effect.target)
    return {"lever": effect.lever.value, "target": target, **effect.numbers}


def _shared(row: Entity | Event | Fact) -> Json:
    return {
        "origin": row.origin.value,
        "importance": float(row.importance),
        "secrecy": float(row.secrecy),
    }


def _entity(entity: Entity) -> Json:
    return {
        "id": str(entity.id), "kind": entity.kind.value, "born": _date(entity.born),
        "where": _place(entity.where), "attrs": dict(entity.attrs), "tags": list(entity.tags),
        **_shared(entity),
    }


def _event(event: Event) -> Json:
    value: Json = {
        "id": str(event.id), "kind": event.kind.value, "start": _date(event.start),
        "where": _place(event.where),
        "who": [{"id": str(p.id), "role": p.role} for p in event.who],
        "caused_by": [str(cause) for cause in event.caused_by],
        "part_of": None if event.part_of is None else str(event.part_of),
        "effects": [_effect(effect) for effect in event.effects],
        **_shared(event),
    }
    if event.lasts is not None:
        value["lasts"] = {event.lasts.unit.value: event.lasts.amount}
    if event.authored is not None:
        value.update(_authored(event.authored))
    return value


def _authored(authored: Authored) -> Json:
    """What an authored event carries beside the fields of every event."""
    value: Json = {"strength": authored.strength}
    if authored.odds is not None:
        value["odds"] = float(authored.odds)
    if authored.cause is not None:
        cause: Json = {"kind": authored.cause}
        if authored.cause_by is not None:
            cause["by"] = str(authored.cause_by)
        value["cause"] = cause
    if authored.outcome:
        value["outcome"] = dict(authored.outcome)
    return value


def _fact(fact: Fact) -> Json:
    value: Json = {
        "op": fact.op.value, "s": str(fact.s), "p": fact.p.value, "at": _date(fact.at),
        "by": None if fact.by is None else str(fact.by), **_shared(fact),
    }
    if fact.o is not None:
        value["o"] = str(fact.o)
    else:
        value["v"] = fact.v
    return value


def _line(value: Json) -> bytes:
    text = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                      allow_nan=False)
    return (text + "\n").encode("utf-8")


def encode_rows(rows: Iterable[Row]) -> bytes:
    """The canonical bytes of rows of one type, sorted; an identity or a fact twice is
    refused."""
    rows = list(rows)
    if len({type(row) for row in rows}) > 1:
        raise ValueError("A record file holds rows of one type only.")
    keyed: list[tuple[tuple[object, ...], bytes]] = []
    names: set[str] = set()
    for row in rows:
        match row:
            case Entity():
                line, name = _line(_entity(row)), str(row.id)
                key: tuple[object, ...] = (name,)
            case Event():
                line, name = _line(_event(row)), str(row.id)
                key = (row.start.sort_key(), name)
            case Fact():
                line = _line(_fact(row))
                name = line.decode("utf-8").strip()
                key = (row.at.sort_key(), str(row.s), row.p.value, row.op is FactOp.SET, line)
        if name in names:
            raise ValueError(f"A record file lists {name} twice.")
        names.add(name)
        keyed.append((key, line))
    keyed.sort(key=lambda pair: pair[0])
    return b"".join(line for _, line in keyed)


def _entry(ref: EntryRef) -> Json:
    return {"in": ref.document, "at": ref.at, "id": None if ref.id is None else str(ref.id),
            "kind": ref.kind}


def _fate(row: FateRow) -> Json:
    def note(n: Note) -> Json:
        where: object = None
        if isinstance(n.where, Identity):
            where = str(n.where)
        elif n.where is not None:
            where = {"lon": float(n.where.lon), "lat": float(n.where.lat)}
        return {
            "code": n.code.value, "part": n.part, "text": n.text,
            "by": None if n.by is None else {**_entry(n.by.entry), "rank": n.by.rank.value},
            "where": where, "when": None if n.when is None else _date(n.when),
        }

    return {
        "entry": _entry(row.entry), "rank": row.rank.value,
        "from": None if row.origin is None else _entry(row.origin),
        "century": row.century, "share": float(row.share), "fate": row.fate.value,
        "fit": None if row.fit is None else {"text": row.fit.text,
                                             "score": float(row.fit.score)},
        "notes": [note(n) for n in row.notes],
    }


def encode_fates(rows: Iterable[FateRow]) -> bytes:
    """The canonical bytes of a century's fates, sorted by document and pointer; an entry
    twice is refused."""
    keyed: list[tuple[tuple[str, str], bytes]] = []
    seen: set[tuple[str, str]] = set()
    for row in rows:
        key = row.entry.key
        if key in seen:
            raise ValueError(f"A fates file lists {row.entry.at} twice.")
        seen.add(key)
        keyed.append((key, _line(_fate(row))))
    keyed.sort(key=lambda pair: pair[0])
    return b"".join(line for _, line in keyed)


def write_rows(path: Path, rows: Iterable[Row]) -> None:
    """Create ``path`` with the canonical bytes of ``rows``; an existing file is kept."""
    data = encode_rows(rows)
    with path.open("xb") as stream:
        stream.write(data)


# Reading


class _Object:
    """A JSON object being read, with the place it came from for messages."""

    def __init__(self, value: object, where: str) -> None:
        if not isinstance(value, dict):
            raise RecordFileError(f"{where}: expected an object.")
        self.value: dict[str, object] = value
        self.where = where

    def keys(self, required: set[str], optional: frozenset[str] = frozenset()) -> None:
        missing = sorted(required - set(self.value))
        unknown = sorted(set(self.value) - required - optional)
        if missing or unknown:
            raise RecordFileError(f"{self.where}: missing {missing}, unknown {unknown}.")

    def get(self, key: str, default: object = None) -> object:
        return self.value.get(key, default)

    def at(self, key: str) -> str:
        return f"{self.where}.{key}"


def _fail(where: str, problem: str) -> RecordFileError:
    return RecordFileError(f"{where}: {problem}")


def _text(value: object, where: str) -> str:
    if not isinstance(value, str):
        raise _fail(where, "expected a string.")
    return value


def _integer(value: object, where: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise _fail(where, "expected an integer.")
    return value


def _number(value: object, where: str) -> float:
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise _fail(where, "expected a number.")
    return float(value)


def _scalar(value: object, where: str) -> Value:
    if not isinstance(value, str | int | float | bool):
        raise _fail(where, "expected a string, number or boolean.")
    return value


def _list(value: object, where: str) -> list[object]:
    if not isinstance(value, list):
        raise _fail(where, "expected a list.")
    return cast(list[object], value)


def _checked[T](where: str, make: Callable[[], T]) -> T:
    try:
        return make()
    except ValueError as error:
        if isinstance(error, RecordFileError):
            raise
        raise _fail(where, str(error)) from None


def _enum[E: (EntityKind, EventKind, Predicate, Lever, Origin, FactOp, Precision)](
    kind: type[E], value: object, where: str
) -> E:
    return _checked(where, lambda: kind(_text(value, where)))


def _identity(value: object, where: str) -> Identity:
    return _checked(where, lambda: Identity.parse(_text(value, where)))


def _read_date(value: object, where: str) -> StandardDate:
    item = _Object(value, where)
    item.keys({"year", "precision"}, frozenset({"day"}))
    day = item.get("day")
    return _checked(where, lambda: StandardDate(
        _integer(item.get("year"), item.at("year")),
        None if day is None else _integer(day, item.at("day")),
        _enum(Precision, item.get("precision"), item.at("precision")),
    ))


def _cell(value: object, where: str) -> Cell:
    return _checked(where, lambda: Cell.parse(_text(value, where)))


def _read_place(value: object, where: str) -> Place:
    item = _Object(value, where)
    item.keys(set(), frozenset({"lon", "lat", "cell", "at", "km", "cells"}))
    lon, lat, cell, at, km = (item.get(k) for k in ("lon", "lat", "cell", "at", "km"))
    cells = _list(item.get("cells", []), item.at("cells"))
    return _checked(where, lambda: Place(
        None if lon is None else _number(lon, item.at("lon")),
        None if lat is None else _number(lat, item.at("lat")),
        None if cell is None else _cell(cell, item.at("cell")),
        None if at is None else _identity(at, item.at("at")),
        None if km is None else _number(km, item.at("km")),
        tuple(_cell(c, f"{item.at('cells')}[{n}]") for n, c in enumerate(cells)),
    ))


def _read_effect(value: object, where: str) -> Effect:
    item = _Object(value, where)
    if "lever" not in item.value or "target" not in item.value:
        raise _fail(where, "an effect needs a lever and a target.")
    target = item.get("target")
    numbers = {
        name: _scalar(number, item.at(name))
        for name, number in item.value.items() if name not in ("lever", "target")
    }
    return _checked(where, lambda: Effect(
        _enum(Lever, item.get("lever"), item.at("lever")),
        _identity(target, item.at("target")) if isinstance(target, str)
        else _read_place(target, item.at("target")),
        numbers,
    ))


def _shared_fields(item: _Object) -> tuple[Origin, float, float]:
    return (
        _enum(Origin, item.get("origin"), item.at("origin")),
        _number(item.get("importance"), item.at("importance")),
        _number(item.get("secrecy"), item.at("secrecy")),
    )


_SHARED = {"origin", "importance", "secrecy"}


def _read_entity(value: object, where: str) -> Entity:
    item = _Object(value, where)
    item.keys({"id", "kind", "born", "where", "attrs", "tags", *_SHARED})
    attrs = _Object(item.get("attrs"), item.at("attrs"))
    return _checked(where, lambda: Entity(
        _identity(item.get("id"), item.at("id")),
        _enum(EntityKind, item.get("kind"), item.at("kind")),
        _read_date(item.get("born"), item.at("born")),
        _read_place(item.get("where"), item.at("where")),
        *_shared_fields(item),
        attrs={k: _scalar(v, attrs.at(k)) for k, v in attrs.value.items()},
        tags=tuple(_text(t, f"{item.at('tags')}[{n}]")
                   for n, t in enumerate(_list(item.get("tags"), item.at("tags")))),
    ))


def _read_lasts(value: object, where: str) -> Duration:
    item = _Object(value, where)
    if len(item.value) != 1:
        raise _fail(where, "a duration is one of {'years': n} or {'days': n}.")
    [(unit, amount)] = item.value.items()
    return _checked(where, lambda: Duration(_integer(amount, item.at(unit)), DurationUnit(unit)))


_AUTHORED = frozenset({"strength", "odds", "cause", "outcome"})


def _read_authored(item: _Object) -> Authored | None:
    """What an authored event carries, None when the row carries none of it."""
    if not _AUTHORED & set(item.value):
        return None
    if "strength" not in item.value:
        raise _fail(item.where, "an authored event gives its strength.")
    odds, cause = item.get("odds"), item.get("cause")
    kind: str | None = None
    by: Identity | None = None
    if cause is not None:
        said = _Object(cause, item.at("cause"))
        said.keys({"kind"}, frozenset({"by"}))
        kind = _text(said.get("kind"), said.at("kind"))
        if said.get("by") is not None:
            by = _identity(said.get("by"), said.at("by"))
    outcome = _Object(item.get("outcome", {}), item.at("outcome"))
    return _checked(item.where, lambda: Authored(
        _text(item.get("strength"), item.at("strength")),
        None if odds is None else _number(odds, item.at("odds")),
        kind, by, {k: _scalar(v, outcome.at(k)) for k, v in outcome.value.items()},
    ))


def _read_event(value: object, where: str) -> Event:
    item = _Object(value, where)
    item.keys({"id", "kind", "start", "where", "who", "caused_by", "part_of", "effects",
               *_SHARED}, frozenset({"lasts", *_AUTHORED}))
    lasts, part_of = item.get("lasts"), item.get("part_of")

    def participant(n: int, entry: object) -> Participant:
        person = _Object(entry, f"{item.at('who')}[{n}]")
        person.keys({"id", "role"})
        return _checked(person.where, lambda: Participant(
            _identity(person.get("id"), person.at("id")),
            _text(person.get("role"), person.at("role")),
        ))

    return _checked(where, lambda: Event(
        _identity(item.get("id"), item.at("id")),
        _enum(EventKind, item.get("kind"), item.at("kind")),
        _read_date(item.get("start"), item.at("start")),
        None if lasts is None else _read_lasts(lasts, item.at("lasts")),
        _read_place(item.get("where"), item.at("where")),
        tuple(participant(n, e) for n, e in enumerate(_list(item.get("who"), item.at("who")))),
        tuple(_identity(c, f"{item.at('caused_by')}[{n}]")
              for n, c in enumerate(_list(item.get("caused_by"), item.at("caused_by")))),
        None if part_of is None else _identity(part_of, item.at("part_of")),
        tuple(_read_effect(e, f"{item.at('effects')}[{n}]")
              for n, e in enumerate(_list(item.get("effects"), item.at("effects")))),
        *_shared_fields(item),
        _read_authored(item),
    ))


def _read_fact(value: object, where: str) -> Fact:
    item = _Object(value, where)
    item.keys({"op", "s", "p", "at", "by", *_SHARED}, frozenset({"o", "v"}))
    if ("o" in item.value) == ("v" in item.value):
        raise _fail(where, "a fact has exactly one of 'o' and 'v'.")
    o, v, by = item.get("o"), item.get("v"), item.get("by")
    return _checked(where, lambda: Fact(
        _enum(FactOp, item.get("op"), item.at("op")),
        _identity(item.get("s"), item.at("s")),
        _enum(Predicate, item.get("p"), item.at("p")),
        None if "o" not in item.value else _identity(o, item.at("o")),
        None if "v" not in item.value else _scalar(v, item.at("v")),
        _read_date(item.get("at"), item.at("at")),
        None if by is None else _identity(by, item.at("by")),
        *_shared_fields(item),
    ))


def _no_constant(name: str) -> object:
    raise ValueError(f"{name} is not a number")


def _unique_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
    value = dict(pairs)
    if len(value) != len(pairs):
        raise ValueError("an object repeats a key")
    return value


def _decode[R: (Entity, Event, Fact)](
    data: bytes, source: str, parse: Callable[[object, str], R]
) -> tuple[R, ...]:
    if data and not data.endswith(b"\n"):
        raise RecordFileError(f"{source}: the last line has no line end.")
    rows: list[R] = []
    for number, line in enumerate(data.splitlines(), start=1):
        where = f"{source}:{number}"
        try:
            value = json.loads(line.decode("utf-8"), object_pairs_hook=_unique_keys,
                               parse_constant=_no_constant)
        except (UnicodeDecodeError, ValueError) as error:
            raise RecordFileError(f"{where}: not a JSON object ({error}).") from None
        rows.append(parse(value, where))
    try:
        canonical = encode_rows(rows)
    except ValueError as error:
        raise RecordFileError(f"{source}: {error}") from None
    if canonical != data:
        raise RecordFileError(f"{source}: rows are not in canonical form and order.")
    return tuple(rows)


def _read[R: (Entity, Event, Fact)](path: Path, parse: Callable[[object, str], R]) -> tuple[R, ...]:
    return _decode(path.read_bytes(), str(path), parse)


def read_entities(path: Path) -> tuple[Entity, ...]:
    return _read(path, _read_entity)


def read_events(path: Path) -> tuple[Event, ...]:
    return _read(path, _read_event)


def lasting_events(data: bytes, source: str) -> tuple[Event, ...]:
    """The events that last years, such as droughts, among the bytes of an events file. Only
    their lines are parsed: on a large build the rest takes seconds a century."""
    lines = (line for line in data.splitlines(keepends=True) if b'"lasts":{"years":' in line)
    return _decode(b"".join(lines), source, _read_event)


def read_facts(path: Path) -> tuple[Fact, ...]:
    return _read(path, _read_fact)


# Fates


def _choice[E: (Rank, Code, Fate)](kind: type[E], value: object, where: str) -> E:
    return _checked(where, lambda: kind(_text(value, where)))


def _read_entry(value: object, where: str, *, rank: bool = False) -> tuple[EntryRef, Rank | None]:
    item = _Object(value, where)
    item.keys({"in", "at", "id", "kind", *(("rank",) if rank else ())})
    ident = item.get("id")
    ref = _checked(where, lambda: EntryRef(
        _text(item.get("in"), item.at("in")), _text(item.get("at"), item.at("at")),
        None if ident is None else _identity(ident, item.at("id")),
        _text(item.get("kind"), item.at("kind")),
    ))
    return ref, (_choice(Rank, item.get("rank"), item.at("rank")) if rank else None)


def _read_note(value: object, where: str) -> Note:
    item = _Object(value, where)
    item.keys({"code", "part", "text", "by", "where", "when"})
    part = item.get("part")
    if part is not None and (isinstance(part, bool) or not isinstance(part, int | str)):
        raise _fail(item.at("part"), "expected an effect's index, a setting or null.")
    by: By | None = None
    if item.get("by") is not None:
        ref, rank = _read_entry(item.get("by"), item.at("by"), rank=True)
        assert rank is not None
        by = By(ref, rank)
    place = item.get("where")
    found: Identity | Point | None = None
    if isinstance(place, str):
        found = _identity(place, item.at("where"))
    elif place is not None:
        spot = _Object(place, item.at("where"))
        spot.keys({"lon", "lat"})
        found = _checked(spot.where, lambda: Point(_number(spot.get("lon"), spot.at("lon")),
                                                    _number(spot.get("lat"), spot.at("lat"))))
    when = item.get("when")
    return _checked(where, lambda: Note(
        _choice(Code, item.get("code"), item.at("code")), part,
        _text(item.get("text"), item.at("text")), by, found,
        None if when is None else _read_date(when, item.at("when")),
    ))


def _read_fate(value: object, where: str) -> FateRow:
    item = _Object(value, where)
    item.keys({"entry", "rank", "from", "century", "share", "fate", "fit", "notes"})
    entry, _ = _read_entry(item.get("entry"), item.at("entry"))
    origin = None if item.get("from") is None else _read_entry(item.get("from"),
                                                                 item.at("from"))[0]
    fit: FitNote | None = None
    if item.get("fit") is not None:
        noted = _Object(item.get("fit"), item.at("fit"))
        noted.keys({"text", "score"})
        fit = _checked(noted.where, lambda: FitNote(
            _text(noted.get("text"), noted.at("text")),
            _number(noted.get("score"), noted.at("score"))))
    notes = tuple(_read_note(n, f"{item.at('notes')}[{k}]")
                  for k, n in enumerate(_list(item.get("notes"), item.at("notes"))))
    return _checked(where, lambda: FateRow(
        entry, _choice(Rank, item.get("rank"), item.at("rank")), origin,
        _integer(item.get("century"), item.at("century")),
        _number(item.get("share"), item.at("share")),
        _choice(Fate, item.get("fate"), item.at("fate")), fit, notes,
    ))


def read_fates(path: Path) -> tuple[FateRow, ...]:
    """A century's fates, which must be in canonical form and order."""
    data = path.read_bytes()
    source = str(path)
    if data and not data.endswith(b"\n"):
        raise RecordFileError(f"{source}: the last line has no line end.")
    rows: list[FateRow] = []
    for number, line in enumerate(data.splitlines(), start=1):
        where = f"{source}:{number}"
        try:
            value = json.loads(line.decode("utf-8"), object_pairs_hook=_unique_keys,
                               parse_constant=_no_constant)
        except (UnicodeDecodeError, ValueError) as error:
            raise RecordFileError(f"{where}: not a JSON object ({error}).") from None
        rows.append(_read_fate(value, where))
    try:
        canonical = encode_fates(rows)
    except ValueError as error:
        raise RecordFileError(f"{source}: {error}") from None
    if canonical != data:
        raise RecordFileError(f"{source}: fates are not in canonical form and order.")
    return tuple(rows)
