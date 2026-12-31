"""The journal of a campaign, ``journal.toml`` in its folder (``journal-v1.schema.json``; LW-G3).

It is TOML with one table ``[[entry]]`` for each thing told at the table, and the game master
writes it: no tool does. Reading it checks it, and a fault is refused with the number and day of
its entry. What the names in it mean is looked up later (``pipeline/journal.py``): one that fits
nothing is no fault of the file.
"""

import tomllib
from collections.abc import Mapping
from pathlib import Path
from typing import cast

from map_maker.history.domain.dates import StandardDate, parse_date
from map_maker.history.domain.journal import MAP_KM, Entry, MapKind, ShownMap
from map_maker.history.domain.knowledge import Level
from map_maker.history.domain.selectors import Point
from map_maker.history.domain.text import short_date

JOURNAL = "journal.toml"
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
    if not all(isinstance(text, str) and text.strip() for text in listed):
        raise ValueError("'about' is a name or an identity, or a list of them")
    words, card = _text(item, "words"), _text(item, "card")
    if not listed and "level" in item:
        raise ValueError("'level' says how much is told of what 'about' names")
    return Entry(
        number, day, tuple(cast(str, text).strip() for text in listed),
        _level(item, Level.KNOWN if words is None and card is None else Level.RUMOUR), words,
        _text(item, "by"), card, _map(item), _text(item, "note"))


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
    at = None
    if "at" in item:
        given = item["at"]
        if not isinstance(given, list) or len(cast(list[object], given)) != 2:
            raise ValueError("'at' is a longitude and a latitude, such as [58.38, 24.98]")
        at = Point(*(_number(value, "at") for value in cast(list[object], given)))
    return ShownMap(kind, _number(item["km"], "km") if "km" in item else MAP_KM[kind][0], at)


def _number(value: object, key: str) -> float:
    if type(value) not in (int, float):
        raise ValueError(f"{key!r} holds numbers")
    return float(cast(float, value))
