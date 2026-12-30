"""A card: a local event the game master may be offered for a town (ADR-0174, LW-G6).

A card has tests that must hold in a town, or an event of the record that brings it, its
persons, and a text whose slots take the names of the place. ``check_words`` refuses a slot
that nothing binds, so every text can be filled wherever its card is offered. Which slots
the tests bind is told by whoever knows the tests (``pipeline/places.py``).
"""

import re
from collections.abc import Collection, Iterator, Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from itertools import pairwise
from types import MappingProxyType

from map_maker.history.domain.persons import name_number
from map_maker.history.domain.record import EventKind

SUBJECTS = ("water", "land", "weather", "season", "trade", "law", "faith", "family", "crime",
            "neighbours", "war", "custom", "uncanny")
OFFICES = ("reeve", "priest", "warden", "judge", "captain", "steward")
"""What a part may ask for in place of a trade. Who holds one does not hang on the card."""
SEASONS = ("early summer", "late summer", "early autumn", "late autumn", "early winter",
           "late winter", "early spring", "late spring")
"""The eighths of a year; the first ends at midsummer."""
RAINS, DRY = "rains", "dry"

ALWAYS = frozenset({"town", "faith", "next", "end"})
CROWN = frozenset({"kingdom", "house", "court"})
"""Slots of the town's kingdom: bound where a card is offered in towns of a kingdom only."""
TOWN_PARTS = frozenset({"", "km", "way"})
EVENT_PARTS = frozenset({"", "years", "year", "days", "km", "town", "foe"})
PERSON_PARTS = frozenset({"", "first", "family", "age", "trade", "child", "person", "they",
                          "them", "their", "themself", "They", "Them", "Their", "Themself"})
PARTS: Mapping[str, frozenset[str]] = MappingProxyType({
    **dict.fromkeys(("next", "over", "over_faith", "before", "after"), TOWN_PARTS),
    "ruin": TOWN_PARTS | {"years"}, "court": TOWN_PARTS, "event": EVENT_PARTS,
    "under": EVENT_PARTS,
})
"""What may follow a slot's name after a point; nothing for a slot not listed."""
NAME = re.compile(r"[a-z][a-z0-9_]*")
"""How a person or a pick may be called."""
SLOT = re.compile(rf"\{{({NAME.pattern})(?:\.([A-Za-z]+))?\}}")

STOPS_KM = 20.0  # a round goes on by so much at least, within half of the card's ``apart``
STOPS_LEAST = 3


class Reach(StrEnum):
    """The towns an event brings a card to: those at a distance, those that passed to
    another kingdom by it, or those of the kingdoms it names."""

    KM = "km"
    TOWN = "town"
    KINGDOM = "kingdom"


@dataclass(frozen=True)
class After:
    """An event of the record that brings a card: its kinds, the towns, and from which day
    before (negative) or after its first day until which."""

    kinds: tuple[EventKind, ...]
    days: tuple[int, int]
    of: Reach = Reach.KM
    km: tuple[float, float] = (0.0, 0.0)

    def __post_init__(self) -> None:
        if not self.kinds:
            raise ValueError("'on' needs a kind of event.")
        if self.days[0] >= self.days[1]:
            raise ValueError(f"'on' runs from a day to a later one, not {list(self.days)}.")
        if self.of is Reach.KM and not 0 <= self.km[0] < self.km[1]:
            raise ValueError(f"'on' reaches from a distance to a greater one, not "
                             f"{list(self.km)}.")
        if self.of is Reach.TOWN and self.days[1] <= 0:
            raise ValueError("a town changes hands on the day of the event: 'of = \"town\"' "
                             "needs days after it.")


@dataclass(frozen=True)
class Part:
    """A person of a card: a resident with the first of the trades (or an office, or
    ``any``) that somebody has, of an age, and perhaps a woman or a man, of the family of
    another part, a child's age below it, or of another family than it."""

    trades: tuple[str, ...]
    age: tuple[int, int] = (18, 90)
    woman: bool | None = None
    kin: str | None = None
    younger: bool = False
    not_kin: str | None = None

    @property
    def office(self) -> bool:
        return self.trades[0] in OFFICES


@dataclass(frozen=True)
class End:
    """What the party may bring about and what follows; ``truth`` is the number of the truth
    it belongs to, None for any. ``effects`` have the shape of an authored event's."""

    when: str
    then: str
    truth: int | None = None
    effects: tuple[Mapping[str, object], ...] = ()


@dataclass(frozen=True)
class Card:
    """A card. ``lasts`` is in days, ``rest`` in years, ``apart`` in km."""

    id: str
    title: str
    about: tuple[str, ...]
    scene: str
    asks: str
    truth: tuple[str, ...]
    delay: str
    ends: tuple[End, ...]
    tests: Mapping[str, object] = field(default_factory=lambda: MappingProxyType({}))
    on: After | None = None
    season: tuple[str, ...] = ()
    lasts: int = 90
    rest: float = 1.0
    apart: float = 20.0
    stops: int = 0
    who: Mapping[str, Part] = field(default_factory=lambda: MappingProxyType({}))
    pick: Mapping[str, tuple[str, ...]] = field(default_factory=lambda: MappingProxyType({}))

    def __post_init__(self) -> None:
        if re.fullmatch(r"card(-[a-z0-9]+)+", self.id) is None:
            raise ValueError("an id is 'card-' and lower-case words joined by '-'.")
        if not 1 <= len(self.about) <= 3 or len(set(self.about)) != len(self.about) \
                or not set(self.about) <= set(SUBJECTS):
            raise ValueError(f"'about' is one to three of {', '.join(SUBJECTS)}.")
        if self.lasts < 1 or self.rest <= 0 or self.apart <= 0:
            raise ValueError("'lasts', 'rest' and 'apart' are above 0.")
        if (self.on is not None) + bool(self.season) + bool(self.stops) > 1:
            raise ValueError("a card has one of 'on', 'season' and 'stops'.")
        if self.stops and self.stops < STOPS_LEAST:
            raise ValueError("a round has three stops or more.")
        if self.stops and self.apart < 2 * STOPS_KM:
            raise ValueError(f"a round needs 'apart' of {2 * STOPS_KM:g} km or more.")
        first = [SEASONS.index(name) if name in SEASONS else -1 for name in self.season]
        if self.season not in ((RAINS,), (DRY,)) and (-1 in first or any(
                b != (a + 1) % len(SEASONS) for a, b in pairwise(first))):
            raise ValueError(f"'season' is {RAINS!r}, {DRY!r} or neighbouring ones of "
                             f"{', '.join(SEASONS)}.")
        for table, names in (("who", self.who), ("pick", self.pick)):
            if odd := [name for name in names if NAME.fullmatch(name) is None]:
                raise ValueError(f"{table}.{odd[0]}: a name is small letters, figures and '_'.")
        for name, part in self.who.items():
            if not part.trades or not 0 <= part.age[0] <= part.age[1]:
                raise ValueError(f"who.{name} needs a trade and an age from a year to a later one.")
            for other in (part.kin, part.not_kin):
                if other is not None and (other == name or other not in self.who):
                    raise ValueError(f"who.{name} names {other!r}, which is no other part.")
            if part.younger and part.kin is None:
                raise ValueError(f"who.{name}: only kin of another part is younger than it.")
            if part.kin is not None and self.who[part.kin].kin is not None:
                raise ValueError(f"who.{name} is kin of a part that is kin itself.")
        for name, words in self.pick.items():
            if not words:
                raise ValueError(f"pick.{name} needs words.")
        if not (self.title and self.scene and self.asks and self.truth and self.ends):
            raise ValueError("a card needs a title, a scene, what is asked, a truth and an end.")
        for n, end in enumerate(self.ends):
            if end.truth is not None and not 1 <= end.truth <= len(self.truth):
                raise ValueError(f"ends[{n}] belongs to truth {end.truth}, which is not there.")
        if "{end}" not in self.delay:
            raise ValueError("'delay' names no {end}: what happens needs its day.")

    @property
    def number(self) -> int:
        """The number a card enters its draws with."""
        return name_number(self.id)

    def texts(self) -> Iterator[tuple[str, str]]:
        """Every text and where it stands."""
        yield from (("title", self.title), ("scene", self.scene), ("asks", self.asks))
        yield from ((f"truth[{n}]", text) for n, text in enumerate(self.truth))
        yield "delay", self.delay
        for n, end in enumerate(self.ends):
            yield from ((f"ends[{n}].when", end.when), (f"ends[{n}].then", end.then))
            for m, effect in enumerate(end.effects):
                yield from ((f"ends[{n}].effects[{m}].{name}", value)
                            for name, value in effect.items() if isinstance(value, str))
        for name, words in self.pick.items():
            yield from ((f"pick.{name}[{n}]", text) for n, text in enumerate(words))


def slots(card: Card, bound: Collection[str], in_kingdom: bool) -> frozenset[str]:
    """The names a card's texts may use: what is always there, what its tests bind
    (``bound``), its persons and picks, and what brings it. ``in_kingdom``: its tests hold
    in towns of a kingdom only."""
    out = {*ALWAYS, *bound, *card.who, *card.pick}
    if card.on is not None:
        out |= {"event"} | ({"former"} if card.on.of is Reach.TOWN else set())
    if card.stops:
        out |= {"before", "after"}
    if in_kingdom or card.stops or (card.on is not None and card.on.of is not Reach.KM):
        out |= CROWN
    return frozenset(out)


def check_words(card: Card, bound: Collection[str], in_kingdom: bool) -> None:
    """Refuse a text with a slot that nothing binds, or a part of one that there is not."""
    known = slots(card, bound, in_kingdom)
    taken = {*card.who, *card.pick} & {*ALWAYS, *CROWN, *PARTS, *bound}
    if taken or set(card.who) & set(card.pick):
        raise ValueError(f"{sorted(taken or set(card.who) & set(card.pick))} names two things.")
    for where, text in card.texts():
        if where.startswith("pick.") and any(name in card.pick for name, _ in SLOT.findall(text)):
            raise ValueError(f"{where} names another pick.")
        for name, part in SLOT.findall(text):
            if name not in known:
                raise ValueError(f"{where}: nothing binds {{{name}}}.")
            if part not in (PERSON_PARTS if name in card.who else PARTS.get(name, {""})):
                raise ValueError(f"{where}: {{{name}}} has no part {part!r}.")
        if "{" in SLOT.sub("", text) or "}" in SLOT.sub("", text):
            raise ValueError(f"{where}: a brace that belongs to no {{name}} or {{name.part}}.")
