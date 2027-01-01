"""The journal of a campaign: what the game master told the party, by day (ADR-0167, LW-G3).

An entry is what was told at the table on a day: words, what they were about, a map. It tells
of its day and changes nothing in the world. The game master writes entries by hand; the tool
never does.

An **account** is what the party learned of one thing on one day, from an entry or by being
there. The tool writes it once, as text with its day, and keeps it word for word: nothing that
comes later changes it.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from types import MappingProxyType

from map_maker.history.domain.dates import StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.knowledge import Level
from map_maker.history.domain.record import EntityKind
from map_maker.history.domain.selectors import Point

RESIDENT = "resident"  # the word for a person of a town's list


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


# What is kept of it


@dataclass(frozen=True)
class EntryKey:
    """What an account answers to in the journal: a day, what an entry of it says it is about,
    and the level. Another word there is another account."""

    day: StandardDate
    about: str
    level: Level


@dataclass(frozen=True)
class StayKey:
    """A stay of the party in a town that is over."""

    place: Identity
    since: StandardDate
    until: StandardDate


@dataclass(frozen=True)
class CardKey:
    """A card that an entry of a day names."""

    day: StandardDate
    card: str


@dataclass(frozen=True)
class Account:
    """What the party learned of a thing on a day. ``id`` is the thing and ``name`` what the
    party called it then; ``text`` is Markdown for the players, whose links lead to pages of
    their version by opaque identities, ``../<kind>/<key>.md``. ``km`` is how far from the party
    the thing was, ``band`` the size band of a town. ``here`` is where the party was when an
    entry's name was looked up."""

    key: EntryKey | StayKey
    id: Identity
    name: str
    text: str
    km: float | None = None
    band: int | None = None
    here: Identity | Point | None = None

    @property
    def day(self) -> StandardDate:
        return self.key.day if isinstance(self.key, EntryKey) else self.key.until

    @property
    def level(self) -> Level:
        return self.key.level if isinstance(self.key, EntryKey) else Level.KNOWN

    @property
    def kind(self) -> str:
        """The kind of the thing. The persons of the scenario have rows; one that the tool lists
        in a town is a resident."""
        return RESIDENT if self.id.kind == EntityKind.PERSON and self.id.generated \
            else self.id.kind


# What the game master reads of it again


@dataclass(frozen=True)
class Telling:
    """An account with what its entry says beside it: who said what, and the game master's note."""

    account: Account
    by: str | None = None
    words: str | None = None
    note: str | None = None


@dataclass(frozen=True)
class Reminder:
    """An entry in short, for ``now.md``: a line of its day and words, the things it was about
    by their names then, and its note."""

    line: str
    about: tuple[tuple[Identity, str], ...]
    note: str | None


# What the players have of it


class Source(StrEnum):
    """Where an account in the players' version comes from."""

    ENTRY = "entry"
    STAY = "stay"
    VERSION = "version"  # an earlier version gave it, and the homes do not tell it any more


@dataclass(frozen=True)
class Learned:
    """An account as the players' version has it. ``id`` is the opaque identity of the thing and
    ``kind`` its kind, an event's own; ``words`` were said by ``by`` when it was told; ``since``
    is the first day of a stay and ``day`` its last, or the present while it goes on."""

    id: Identity
    kind: str
    name: str
    day: StandardDate
    source: Source
    level: Level
    text: str
    by: str | None = None
    words: str | None = None
    since: StandardDate | None = None
    band: int | None = None


@dataclass(frozen=True)
class SeenMap:
    """A map the party has seen, of the land within ``km`` of a position; ``name`` is what lies
    there, where an entry says so."""

    kind: MapKind
    km: float
    at: Point
    name: str | None = None


@dataclass(frozen=True)
class Passage:
    """An entry or a stay in the players' journal: what was said, the things it was about by
    their opaque identities and names, and the maps seen. A stay has its first day ``since`` and
    is ``over`` once the party has left."""

    day: StandardDate
    by: str | None = None
    words: str | None = None
    about: tuple[tuple[Identity, str], ...] = ()
    maps: tuple[SeenMap, ...] = ()
    since: StandardDate | None = None
    over: bool = True


@dataclass(frozen=True)
class PlayersJournal:
    """What the players have of the journal of a campaign at its ``present``, by day: the accounts
    with their entries and stays. ``places`` holds where the things of the accounts stand, by
    opaque identity, and ``known`` the true identities of everything that has begun by then."""

    present: StandardDate
    accounts: tuple[Learned, ...]
    passages: tuple[Passage, ...]
    places: Mapping[Identity, Point]
    known: frozenset[Identity]


@dataclass(frozen=True)
class NotFound:
    """A name of an entry that means nothing on its day, or could mean several things, as it was
    looked up from ``here``."""

    key: EntryKey
    problem: str
    here: Identity | Point | None = None


@dataclass(frozen=True)
class CardWords:
    """The words of a card as they were when an entry named it."""

    key: CardKey
    title: str
    text: str


type Shown = Account | NotFound | CardWords
"""A line of ``shown.jsonl``."""
type Key = EntryKey | StayKey | CardKey
