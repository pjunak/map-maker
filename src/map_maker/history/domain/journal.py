"""The journal of a campaign: what the game master told the party, by day (ADR-0167, LW-G3).

An entry is what was told at the table on a day: words, what they were about, a map. It tells
of its day and changes nothing in the world. The game master writes entries by hand; the tool
never does.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from types import MappingProxyType

from map_maker.history.domain.dates import StandardDate
from map_maker.history.domain.knowledge import Level
from map_maker.history.domain.selectors import Point


class MapKind(StrEnum):
    """The maps a party can be shown, the widest last."""

    LOCAL = "local"
    PROVINCE = "province"
    REGION = "region"


MAP_KM: Mapping[MapKind, tuple[float, float]] = MappingProxyType({
    MapKind.LOCAL: (10.0, 60.0), MapKind.PROVINCE: (100.0, 300.0),
    MapKind.REGION: (300.0, 1200.0)})
"""The radius of a map in km where none is given, and the largest it can have."""


@dataclass(frozen=True)
class ShownMap:
    """A map the party was shown, about a position or, without one, what its entry is about."""

    kind: MapKind
    km: float
    at: Point | None = None

    def __post_init__(self) -> None:
        most = MAP_KM[self.kind][1]
        if not 0 < self.km <= most:
            raise ValueError(f"A {self.kind.value} map reaches up to {most:,.0f} km, not "
                             f"{self.km:g}.")


@dataclass(frozen=True)
class Entry:
    """What was told on a day. ``number`` is its place in the file, from 1. ``about`` are the
    names or identities of what it tells of and ``level`` how much the tool tells of them;
    ``words`` were said by ``by``, or are those of the card ``card``; ``note`` is for the game
    master alone."""

    number: int
    day: StandardDate
    about: tuple[str, ...] = ()
    level: Level = Level.KNOWN
    words: str | None = None
    by: str | None = None
    card: str | None = None
    map: ShownMap | None = None
    note: str | None = None

    def __post_init__(self) -> None:
        if self.day.day is None:
            raise ValueError("An entry has a day.")
        if not (self.about or self.words or self.card or self.map):
            raise ValueError("it needs one of 'about', 'words', 'card' and 'map'")
        if len(set(self.about)) != len(self.about):
            raise ValueError("'about' names a thing twice")
        if self.map is not None and self.map.at is None and not self.about:
            raise ValueError("a map lies about the position 'at' or what 'about' names")
        if self.level is Level.UNKNOWN:
            raise ValueError("what was told is at least a rumour")
