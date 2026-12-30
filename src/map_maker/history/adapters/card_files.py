"""Files of cards (``cards-v1.schema.json``; LW-G6).

A file is TOML with one table ``[[card]]`` for each card: cards are prose that a person writes,
and no tool writes them. Those that come with the tool lie beside the package, in
``history/cards``; they are in no fingerprint, so a new card makes no build stale. The owner's
lie in a folder of their own, where a card with the id of one of the tool's replaces it and
``off`` at the top of a file switches cards off. Reading a card checks it, and a fault is
refused with its file, card and reason.
"""

import tomllib
from collections.abc import Collection, Iterable, Mapping, Sequence
from math import isfinite
from pathlib import Path
from types import MappingProxyType
from typing import cast

from map_maker.history.domain.cards import (
    OFFICES,
    SUBJECTS,
    After,
    Card,
    End,
    Part,
    Reach,
    check_words,
)
from map_maker.history.domain.persons import CHILD, NOBLE
from map_maker.history.domain.record import EventKind, Lever
from map_maker.history.pipeline import places
from map_maker.history.pipeline.trades import DEFAULT_TRADES

LIBRARY = Path(__file__).resolve().parents[1] / "cards"
"""The cards that come with the tool."""
EFFECTS: Mapping[str, frozenset[str]] = MappingProxyType({
    Lever.BELIEF: frozenset({"faith", "share", "km"}),
    Lever.HARVEST: frozenset({"factor", "years", "km"}),
    Lever.PEOPLE: frozenset({"share", "km"}),
    Lever.RELATION: frozenset({"relation", "with"}),
    Lever.STRENGTH: frozenset({"factor", "years"}),
})
"""The levers an end of a card may pull, with what each takes."""
_CARD = frozenset({"id", "title", "about", "tests", "on", "season", "lasts", "rest", "apart",
                   "stops", "who", "pick", "scene", "asks", "truth", "delay", "ends"})
_TRADES = frozenset({"any", CHILD, NOBLE, *OFFICES, *(
    cast(str, row["id"]) for table in ("rows", "common")
    for row in cast(Sequence[Mapping[str, object]], DEFAULT_TRADES[table]))})


class CardFileError(ValueError):
    """A file that is not one of cards, or a card in it that is refused."""


def read_cards(folders: Iterable[Path] = (LIBRARY,), trades: Collection[str] = ()
               ) -> tuple[Card, ...]:
    """The cards of every file in some folders, by identity, without those a file switches
    off. A card of a later folder replaces the one of an earlier with its id. ``trades`` are
    those a scenario has beside the tool's."""
    cards: dict[str, Card] = {}
    off: dict[str, Path] = {}  # what is switched off, and in which file
    for folder in folders:
        own: dict[str, Card] = {}
        for path in sorted(folder.glob("*.toml")):
            found, without = _decoded(path.read_bytes(), str(path), trades)
            for card in found:
                if card.id in own:
                    raise CardFileError(f"{path}: {card.id}: another card has this id.")
                own[card.id] = card
            off |= dict.fromkeys(without, path)
        cards |= own
    if unknown := sorted(set(off) - set(cards) - set(SUBJECTS)):
        raise CardFileError(f"{off[unknown[0]]}: off: {unknown[0]!r} is no card and no subject.")
    return tuple(cards[name] for name in sorted(cards)
                 if name not in off and not set(cards[name].about) & set(off))


def decode_cards(data: bytes, source: str, trades: Collection[str] = ()) -> tuple[Card, ...]:
    """The cards of a file, in its order."""
    return _decoded(data, source, trades)[0]


def _decoded(data: bytes, source: str, trades: Collection[str]
             ) -> tuple[tuple[Card, ...], tuple[str, ...]]:
    """The cards of a file and what it switches off."""
    try:
        table: dict[str, object] = tomllib.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, tomllib.TOMLDecodeError) as error:
        raise CardFileError(f"{source}: not TOML ({error}).") from None
    cards = table.get("card", [])
    if not table or not set(table) <= {"card", "off"} or not isinstance(cards, list):
        raise CardFileError(f"{source}: a file holds tables [[card]] and 'off' above them, and "
                            "nothing else.")
    try:
        off = _texts(table["off"], "off") if "off" in table else ()
    except ValueError as error:
        raise CardFileError(f"{source}: {error}") from None
    found: list[Card] = []
    for n, value in enumerate(cast(list[object], cards)):
        name = f"card {n + 1}"
        try:
            item = _table(value, "a card")
            name = str(item.get("id", name))
            found.append(_card(item, _TRADES | set(trades)))
        except ValueError as error:
            raise CardFileError(f"{source}: {name}: {error}") from None
    return tuple(found), off


def _table(value: object, what: str, keys: Iterable[str] | None = None,
           required: Iterable[str] = ()) -> dict[str, object]:
    if not isinstance(value, dict):
        raise ValueError(f"{what} is a table.")
    table = cast(dict[str, object], value)
    if unknown := sorted(set(table) - set(table if keys is None else keys)):
        raise ValueError(f"{what} has no field {unknown[0]!r}.")
    if missing := sorted(set(required) - set(table)):
        raise ValueError(f"{what} needs {missing[0]!r}.")
    return table


def _text(value: object, what: str) -> str:
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError(f"{what} is a text without space around it.")
    if len(value.splitlines()) > 1:
        raise ValueError(f"{what} is one line.")
    return value


def _texts(value: object, what: str) -> tuple[str, ...]:
    if not isinstance(value, list) or not value:
        raise ValueError(f"{what} is a list of texts.")
    return tuple(_text(item, f"{what}[{n}]") for n, item in enumerate(cast(list[object], value)))


def _whole(value: object, what: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{what} is a whole number.")
    return value


def _number(value: object, what: str) -> float:
    if isinstance(value, bool) or not isinstance(value, int | float) or not isfinite(value):
        raise ValueError(f"{what} is a number.")
    return float(value)


def _pair(value: object, what: str) -> tuple[float, float]:
    items = cast(list[object], value) if isinstance(value, list) else []
    if len(items) != 2:
        raise ValueError(f"{what} is two numbers.")
    return _number(items[0], what), _number(items[1], what)


def _days(value: object, what: str) -> tuple[int, int]:
    first, last = _pair(value, what)
    if first != int(first) or last != int(last):
        raise ValueError(f"{what} is two whole numbers.")
    return int(first), int(last)


def _yes(value: object, what: str) -> bool:
    if not isinstance(value, bool):
        raise ValueError(f"{what} is true or false.")
    return value


def _card(item: dict[str, object], trades: frozenset[str]) -> Card:
    _table(item, "a card", _CARD, _CARD - {"tests", "on", "season", "lasts", "rest", "apart",
                                           "stops", "who", "pick"})
    tests = _table(item.get("tests", {}), "tests")
    places.check(tests)
    ends = item["ends"]
    if not isinstance(ends, list):
        raise ValueError("ends is a list of tables.")
    card = Card(
        _text(item["id"], "id"), _text(item["title"], "title"), _texts(item["about"], "about"),
        _text(item["scene"], "scene"), _text(item["asks"], "asks"),
        _texts(item["truth"], "truth"), _text(item["delay"], "delay"),
        tuple(_end(end, f"ends[{n}]") for n, end in enumerate(cast(list[object], ends))),
        MappingProxyType(tests), None if "on" not in item else _after(item["on"]),
        _texts(item["season"], "season") if "season" in item else (),
        _whole(item.get("lasts", Card.lasts), "lasts"),
        _number(item.get("rest", Card.rest), "rest"),
        _number(item.get("apart", Card.apart), "apart"),
        _whole(item.get("stops", Card.stops), "stops"),
        MappingProxyType({name: _part(part, f"who.{name}", trades) for name, part in _table(
            item.get("who", {}), "who").items()}),
        MappingProxyType({name: _texts(words, f"pick.{name}") for name, words in _table(
            item.get("pick", {}), "pick").items()}))
    check_words(card, places.binds(tests), places.in_kingdom(tests))
    return card


def _after(value: object) -> After:
    item = _table(value, "on", ("kinds", "km", "days", "of"), ("kinds", "days"))
    if ("km" in item) == ("of" in item):
        raise ValueError("on has either 'km' or 'of'.")
    if item.get("of") not in (None, Reach.TOWN, Reach.KINGDOM):
        raise ValueError("on.of is 'town' or 'kingdom'.")
    kinds = _texts(item["kinds"], "on.kinds")
    if unknown := sorted(set(kinds) - {kind.value for kind in EventKind}):
        raise ValueError(f"on.kinds: {unknown[0]!r} is no kind of event.")
    return After(tuple(map(EventKind, kinds)), _days(item["days"], "on.days"),
                 Reach(cast(str, item.get("of", Reach.KM))),
                 _pair(item.get("km", [0, 0]), "on.km"))


def _part(value: object, what: str, trades: frozenset[str]) -> Part:
    item = _table(value, what, ("as", "age", "woman", "kin", "younger", "not_kin"), ("as",))
    names = _texts(item["as"], f"{what}.as")
    if unknown := sorted(set(names) - trades):
        raise ValueError(f"{what}.as: {unknown[0]!r} is no trade or office.")
    if len(names) > 1 and set(names) & set(OFFICES):
        raise ValueError(f"{what}.as: an office stands alone.")
    return Part(
        names, _days(item.get("age", list(Part.age)), f"{what}.age"),
        _yes(item["woman"], f"{what}.woman") if "woman" in item else None,
        _text(item["kin"], f"{what}.kin") if "kin" in item else None,
        _yes(item.get("younger", False), f"{what}.younger"),
        _text(item["not_kin"], f"{what}.not_kin") if "not_kin" in item else None)


def _end(value: object, what: str) -> End:
    item = _table(value, what, ("when", "then", "truth", "effects"), ("when", "then"))
    effects = item.get("effects", [])
    if not isinstance(effects, list):
        raise ValueError(f"{what}.effects is a list of tables.")
    return End(_text(item["when"], f"{what}.when"), _text(item["then"], f"{what}.then"),
               _whole(item["truth"], f"{what}.truth") if "truth" in item else None,
               tuple(_effect(effect, f"{what}.effects[{n}]")
                     for n, effect in enumerate(cast(list[object], effects))))


def _effect(value: object, what: str) -> Mapping[str, object]:
    item = _table(value, what, required=("lever",))
    lever = item["lever"]
    if not isinstance(lever, str) or lever not in EFFECTS:
        raise ValueError(f"{what}.lever is one of {', '.join(sorted(EFFECTS))}.")
    if "target" in item:
        raise ValueError(f"{what} names no target: it is the town, or 'km' about it.")
    _table(item, f"{what}, of the lever {lever!r},", {"lever", *EFFECTS[lever]})
    for name, value in item.items():
        if name in ("lever", "faith", "relation", "with"):
            _text(value, f"{what}.{name}")
        else:
            _number(value, f"{what}.{name}")
    return MappingProxyType(item)
