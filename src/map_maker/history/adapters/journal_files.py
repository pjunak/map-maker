"""The journal of a campaign, ``journal.toml`` in its folder (``journal-v1.schema.json``; LW-G3),
and what the tool keeps of it, ``shown.jsonl`` (``campaign-v1.schema.json``).

It is TOML with one table ``[[entry]]`` for each thing told at the table, and the game master
writes it: no tool does. Reading it checks it, and a fault is refused with the number and day of
its entry. What the names in it mean is looked up later (``pipeline/journal.py``): one that fits
nothing is no fault of the file.

``shown.jsonl`` holds a line for each account, for each name that means nothing on its day and for
the words of each card an entry names. The tool alone writes it, sorted by day, together with
the campaign's other files (``campaign_files.write_campaign``).
"""

import json
import tomllib
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import cast

from map_maker.history.domain.dates import StandardDate, parse_date
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.journal import (
    MAP_KM,
    Account,
    CardKey,
    CardWords,
    Entry,
    EntryKey,
    Key,
    MapKind,
    NotFound,
    Shown,
    ShownMap,
    StayKey,
)
from map_maker.history.domain.knowledge import Level
from map_maker.history.domain.selectors import Point
from map_maker.history.domain.text import short_date

JOURNAL = "journal.toml"
SHOWN = "shown.jsonl"
_ENTRY = ("day", "about", "level", "words", "by", "card", "map", "km", "at", "note")


class JournalFileError(ValueError):
    """A file that is no journal, or an entry in it that is refused."""


def read_journal(folder: Path, began: StandardDate, days_per_year: int) -> tuple[Entry, ...]:
    """The entries of the campaign in ``folder``, by day and then in the order of the file;
    none without a file."""
    path = folder / JOURNAL
    return decode_journal(path.read_bytes(), str(path), began, days_per_year) \
        if path.exists() else ()


def decode_journal(data: bytes, source: str, began: StandardDate, days_per_year: int
                   ) -> tuple[Entry, ...]:
    """The entries of a journal, by day and then in its order."""
    try:
        table: dict[str, object] = tomllib.loads(data.decode("utf-8-sig"))
    except (UnicodeDecodeError, tomllib.TOMLDecodeError) as error:
        raise JournalFileError(f"{source}: not TOML ({error}).") from None
    entries = table.get("entry", [])
    if set(table) - {"entry"} or not isinstance(entries, list):
        raise JournalFileError(f"{source}: a journal holds tables [[entry]] and nothing else.")
    found: list[Entry] = []
    for number, value in enumerate(cast(list[object], entries), start=1):
        name = f"entry {number}"
        try:
            if not isinstance(value, dict):
                raise ValueError("it is no table")
            item = cast(dict[str, object], value)
            if "day" in item:
                name += f" ({item['day']})"
            found.append(_entry(number, item, began, days_per_year))
        except ValueError as error:
            raise JournalFileError(f"{source}: {name}: {str(error).removesuffix('.')}."
                                   ) from None
    return tuple(sorted(found, key=lambda entry: (entry.day, entry.number)))


def _entry(number: int, item: Mapping[str, object], began: StandardDate, days_per_year: int
           ) -> Entry:
    if unknown := sorted(set(item) - set(_ENTRY)):
        raise ValueError(f"{unknown[0]!r} is none of its keys, which are {', '.join(_ENTRY)}")
    if "day" not in item:
        raise ValueError(f"it needs the day it was told, such as day = \"{began.year}/"
                         f"{began.day}\"")
    day = parse_date(_text(item, "day") or "", days_per_year)
    if day.day is None:
        raise ValueError(f"'day' has a day, such as {day.year}/81")
    if day < began:
        raise ValueError(f"the campaign began on {short_date(began)}; what the party knew "
                         "before is told on that day")
    about = item.get("about", [])
    listed = cast(list[object], about) if isinstance(about, list) else [about]
    if not all(isinstance(text, str) and text.strip() for text in listed) or (
            "about" in item and not listed):
        raise ValueError("'about' is a name or an identity, or a list of them")
    words, card, by = (_text(item, key) for key in ("words", "card", "by"))
    if not listed and "level" in item:
        raise ValueError("'level' says how much is told of what 'about' names")
    return Entry(
        number, day, tuple(" ".join(cast(str, text).split()) for text in listed),
        _level(item, Level.KNOWN if words is None and card is None else Level.RUMOUR), words,
        None if by is None else " ".join(by.split()), card, _map(item), _text(item, "note"))


def _text(item: Mapping[str, object], key: str) -> str | None:
    if key not in item:
        return None
    value = item[key]
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key!r} is a text")
    return value.strip()


def _level(item: Mapping[str, object], usual: Level) -> Level:
    if "level" not in item:
        return usual
    words = {level.word: level for level in Level if level is not Level.UNKNOWN}
    if (word := item["level"]) not in words:
        raise ValueError(f"'level' is one of {', '.join(words)}")
    return words[cast(str, word)]


def _map(item: Mapping[str, object]) -> ShownMap | None:
    if "map" not in item:
        if wrong := next((key for key in ("km", "at") if key in item), None):
            raise ValueError(f"{wrong!r} goes with 'map'")
        return None
    if item["map"] not in tuple(MapKind):
        raise ValueError(f"'map' is one of {', '.join(MapKind)}")
    kind = MapKind(cast(str, item["map"]))
    return ShownMap(kind, _number(item["km"], "km") if "km" in item else MAP_KM[kind][0],
                    _point(item["at"], "at") if "at" in item else None)


def _point(value: object, key: str) -> Point:
    if not isinstance(value, list) or len(cast(list[object], value)) != 2:
        raise ValueError(f"{key!r} is a longitude and a latitude, such as [58.38, 24.98]")
    return Point(*(_number(part, key) for part in cast(list[object], value)))


def _number(value: object, key: str) -> float:
    if type(value) not in (int, float):
        raise ValueError(f"{key!r} holds numbers")
    return float(cast(float, value))


# shown.jsonl


def _day_json(date: StandardDate) -> str:
    return f"{date.year}/{date.day}"


def _key_json(key: Key) -> dict[str, object]:
    match key:
        case EntryKey():
            return {"day": _day_json(key.day), "about": key.about, "level": key.level.word}
        case StayKey():
            return {"place": str(key.place), "since": _day_json(key.since),
                    "until": _day_json(key.until)}
        case CardKey():
            return {"day": _day_json(key.day), "card": key.card}


def _here_json(here: Identity | Point | None) -> dict[str, object]:
    if here is None:
        return {}
    return {"here": [here.lon, here.lat] if isinstance(here, Point) else str(here)}


def _json(value: Mapping[str, object]) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _order(line: Shown) -> tuple[tuple[int, int, int], str]:
    day = line.key.until if isinstance(line.key, StayKey) else line.key.day
    return day.sort_key(), _json(_key_json(line.key))


def encode_shown(lines: Iterable[Shown]) -> bytes:
    """``shown.jsonl``: a line for each account, sorted by day."""
    out: list[str] = []
    for line in sorted(lines, key=_order):
        value: dict[str, object] = {"account": _key_json(line.key)}
        match line:
            case Account():
                value |= {"id": str(line.id), "name": line.name, "text": line.text}
                value |= {name: number for name, number in (("km", line.km), ("band", line.band))
                          if number is not None}
                value |= _here_json(line.here)
            case NotFound():
                value |= {"problem": line.problem, **_here_json(line.here)}
            case CardWords():
                value |= {"title": line.title, "text": line.text}
        out.append(_json(value) + "\n")
    return "".join(out).encode("utf-8")


def read_shown(folder: Path) -> tuple[Shown, ...]:
    """What the campaign in ``folder`` keeps of what the party was told and saw."""
    path = folder / SHOWN
    if not path.exists():
        return ()
    found: list[Shown] = []
    for number, line in enumerate(path.read_bytes().splitlines(), start=1):
        try:
            found.append(_shown(json.loads(line)))
        except (ValueError, KeyError) as error:
            raise JournalFileError(f"{path}: line {number}: {error}") from None
    return tuple(found)


def _shown(value: object) -> Shown:
    item, of = _known(value, ("account", "id", "name", "text", "km", "band", "problem", "title",
                              "here")), \
        ("day", "about", "level", "place", "since", "until", "card")
    key = _known(item["account"], of)

    def text(source: Mapping[str, object], name: str) -> str:
        if not isinstance(found := source[name], str):
            raise ValueError(f"{name} is a text")
        return found

    def day(name: str) -> StandardDate:
        if (date := parse_date(text(key, name))).day is None:
            raise ValueError(f"{name} needs a day")
        return date

    if "card" in key:
        return CardWords(CardKey(day("day"), text(key, "card")), text(item, "title"),
                         text(item, "text"))
    about = StayKey(Identity.parse(text(key, "place")), day("since"), day("until")) \
        if "place" in key \
        else EntryKey(day("day"), text(key, "about"), Level.of_word(text(key, "level")))
    here = None
    if "here" in item:
        at = item["here"]
        here = Identity.parse(at) if isinstance(at, str) else _point(at, "here")
    if "problem" in item and isinstance(about, EntryKey):
        return NotFound(about, text(item, "problem"), here)
    band = item.get("band")
    if not (band is None or type(band) is int):
        raise ValueError("band is a whole number")
    return Account(about, Identity.parse(text(item, "id")), text(item, "name"),
                   text(item, "text"), _number(item["km"], "km") if "km" in item else None,
                   band, here)


def _known(value: object, keys: tuple[str, ...]) -> Mapping[str, object]:
    if not isinstance(value, dict) or set(cast(dict[str, object], value)) - set(keys):
        raise ValueError(f"it is an object with some of the keys {', '.join(keys)}")
    return cast(dict[str, object], value)
