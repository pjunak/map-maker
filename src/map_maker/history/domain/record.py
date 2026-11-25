"""The rows of the record: entities, events and facts (ADR-0158).

The lists of kinds, predicates and levers grow by addition: the package that
introduces one adds a member here, to the record schema and to the data model.
Adding one changes no existing row.
"""

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from enum import StrEnum
from math import isfinite
from types import MappingProxyType

from map_maker.history.domain.dates import Duration, StandardDate
from map_maker.history.domain.ids import EVENT_KIND, Cell, Identity

type Value = str | int | float | bool

_NAME = re.compile(r"[a-z][a-z0-9_]*", re.ASCII)


class EntityKind(StrEnum):
    RACE = "race"
    PEOPLE = "people"
    KINGDOM = "kingdom"
    LEAGUE = "league"
    HOUSE = "house"
    TOWN = "town"
    STRONGHOLD = "stronghold"
    FAITH = "faith"
    DEITY = "deity"
    SITE = "site"
    VILLAGE = "village"
    FEATURE = "feature"
    REGION = "region"
    PERSON = "person"
    FAMILY = "family"
    ORDER = "order"
    ITEM = "item"
    CREATURE = "creature"
    FIELD = "field"


class EventKind(StrEnum):
    FOUNDED = "founded"
    ABANDONED = "abandoned"
    RESETTLED = "resettled"
    KINGDOM_BEGAN = "kingdom_began"
    KINGDOM_ENDED = "kingdom_ended"
    FELL_INTO_CHAOS = "fell_into_chaos"
    PARTITIONED = "partitioned"
    BECAME_CLIENT = "became_client"
    LEFT_OVERLORD = "left_overlord"
    LEAGUE_FORMED = "league_formed"
    HOUSE_BEGAN = "house_began"
    HOUSE_FELL = "house_fell"
    COURT_MOVED = "court_moved"
    CONQUEST = "conquest"
    YIELDED = "yielded"
    SACK = "sack"
    RAID = "raid"
    RAID_TURNED_BACK = "raid_turned_back"
    UNREST = "unrest"
    FAITH_FOUNDED = "faith_founded"
    SCHISM = "schism"
    COURT_CONVERTED = "court_converted"
    WAR_OF_FAITH = "war_of_faith"
    UNION = "union"
    UNION_BROKE = "union_broke"
    ABSORBED = "absorbed"
    PROVINCE_ROSE = "province_rose"
    CLIENT_ROSE = "client_rose"
    PESTILENCE = "pestilence"
    DROUGHT = "drought"
    COLD_SPELL = "cold_spell"
    FLOOD = "flood"
    ERUPTION = "eruption"
    EARTHQUAKE = "earthquake"
    SEA_WAVE = "sea_wave"
    SPARED = "spared"
    CUSTOM = "custom"
    CAMPAIGN = "campaign"
    BATTLE = "battle"
    SIEGE = "siege"
    REIGN = "reign"
    DIED_OUT = "died_out"


ENDS = frozenset({EventKind.KINGDOM_ENDED, EventKind.HOUSE_FELL, EventKind.ABANDONED,
                  EventKind.DIED_OUT})
"""Events that end their first participant."""
AGAIN = frozenset({EventKind.RESETTLED})
"""Events that take their first participant back after an end."""


class Predicate(StrEnum):
    """What a fact states. A single predicate holds one object at a time, so a new
    ``set`` ends the one before; a many predicate holds several."""

    BELONGS_TO = "belongs_to"
    CAPITAL_OF = "capital_of"
    OVERLORD = "overlord"
    MEMBER_OF = "member_of"
    RULED_BY = "ruled_by"
    CREED = "creed"
    HIGH_SEAT_OF = "high_seat_of"
    HOLDS = "holds"
    STAYS_IN = "stays_in"
    STATE = "state"
    NAMED = "named"

    @property
    def single(self) -> bool:
        return self in _SINGLE


_SINGLE = frozenset({
    Predicate.BELONGS_TO, Predicate.OVERLORD, Predicate.RULED_BY, Predicate.CREED,
    Predicate.STATE,
})


class Lever(StrEnum):
    """The ways an event may change the world (ADR-0162)."""

    PEOPLE = "people"
    HARVEST = "harvest"
    TOWN_DAMAGE = "town_damage"
    SITE = "site"
    ROUTE = "route"
    RULE = "rule"
    RELATION = "relation"
    BELIEF = "belief"
    SHARES = "shares"
    STRENGTH = "strength"
    PROTECT = "protect"
    SIZE_BAND = "size_band"
    KNOWLEDGE = "knowledge"


class Origin(StrEnum):
    GENERATED = "generated"
    AUTHORED = "authored"
    DERIVED = "derived"
    STORED = "stored"


class FactOp(StrEnum):
    SET = "set"
    END = "end"


def _check_share(name: str, value: float) -> None:
    if not 0 <= value <= 1:
        raise ValueError(f"{name} must be 0 to 1, not {value}.")


def _check_name(what: str, name: str) -> None:
    if _NAME.fullmatch(name) is None:
        raise ValueError(f"{what} {name!r} must be lower-case letters, digits and underscores.")


def _check_value(what: str, value: Value) -> None:
    if isinstance(value, float) and not isfinite(value):
        raise ValueError(f"{what} must be finite, not {value}.")


def _frozen_values(what: str, values: Mapping[str, Value]) -> Mapping[str, Value]:
    for name, value in values.items():
        _check_name(what, name)
        _check_value(f"{what} {name!r}", value)
    return MappingProxyType(dict(sorted(values.items())))


@dataclass(frozen=True)
class Place:
    """Where something is: a position with its cell, an entity's place, or both; with
    an optional extent of a circle (``km``) or a list of cells."""

    lon: float | None = None
    lat: float | None = None
    cell: Cell | None = None
    at: Identity | None = None
    km: float | None = None
    cells: tuple[Cell, ...] = ()

    def __post_init__(self) -> None:
        positioned = self.lon is not None, self.lat is not None, self.cell is not None
        if any(positioned) and not all(positioned):
            raise ValueError("A position needs lon, lat and cell together.")
        if self.lon is not None and self.lat is not None and not (
            isfinite(self.lon) and -180 <= self.lon <= 180 and -90 <= self.lat <= 90
        ):
            raise ValueError(f"Position ({self.lon}, {self.lat}) is not a longitude and latitude.")
        if self.at is None and self.lon is None and not self.cells:
            raise ValueError("A place needs a position, an entity or cells.")
        if self.km is not None:
            if self.cells:
                raise ValueError("An extent is a circle or a list of cells, not both.")
            if self.lon is None and self.at is None:
                raise ValueError("A circle needs a centre: a position or an entity.")
            if not (isfinite(self.km) and self.km > 0):
                raise ValueError(f"A circle's radius must be positive, not {self.km} km.")
        if len(set(self.cells)) != len(self.cells):
            raise ValueError("A place lists each cell once.")


@dataclass(frozen=True)
class Effect:
    """What an event did through one lever, to an entity or a place, with the lever's
    numbers."""

    lever: Lever
    target: Identity | Place
    numbers: Mapping[str, Value]

    def __post_init__(self) -> None:
        if {"lever", "target"} & set(self.numbers):
            raise ValueError("An effect's numbers cannot be named 'lever' or 'target'.")
        object.__setattr__(self, "numbers", _frozen_values("Effect number", self.numbers))


@dataclass(frozen=True)
class Participant:
    id: Identity
    role: str

    def __post_init__(self) -> None:
        _check_name("Role", self.role)


@dataclass(frozen=True)
class Entity:
    """Something with an identity, written once in the century it begins."""

    id: Identity
    kind: EntityKind
    born: StandardDate
    where: Place
    origin: Origin
    importance: float
    secrecy: float
    attrs: Mapping[str, Value]
    tags: tuple[str, ...]

    def __post_init__(self) -> None:
        if self.id.kind != self.kind:
            raise ValueError(f"Entity {self.id} must have an identity of kind {self.kind!r}.")
        _check_share("Importance", self.importance)
        _check_share("Secrecy", self.secrecy)
        object.__setattr__(self, "attrs", _frozen_values("Attribute", self.attrs))
        for tag in self.tags:
            _check_name("Tag", tag)
        if len(set(self.tags)) != len(self.tags):
            raise ValueError(f"Entity {self.id} lists a tag twice.")


@dataclass(frozen=True)
class Fit:
    """How far the history supported an authored event: words, and a number from 0
    (imposed against the history) to 1 (it would have happened). Written by a build."""

    text: str
    score: float

    def __post_init__(self) -> None:
        if not self.text.strip():
            raise ValueError("A fit note needs words.")
        if not (isfinite(self.score) and 0 <= self.score <= 1):
            raise ValueError(f"A fit's score must be 0 to 1, not {self.score}.")


STRENGTHS = ("must", "likely", "never")
CAUSES = ("divine", "natural", "unexplained", "caused_by")


@dataclass(frozen=True)
class Authored:
    """What an authored event carries beside the fields of every event: how strongly it
    must happen (``must``, ``likely`` with ``odds``, ``never``), the kind of its cause
    and who caused a divine one, its forced outcome and, after a build, its fit."""

    strength: str = "must"
    odds: float | None = None
    cause: str | None = None
    cause_by: Identity | None = None
    outcome: Mapping[str, Value] = MappingProxyType({})
    fit: Fit | None = None

    def __post_init__(self) -> None:
        if self.strength not in STRENGTHS:
            raise ValueError(f"An event's strength is one of {list(STRENGTHS)}, not "
                             f"{self.strength!r}.")
        if (self.odds is not None) != (self.strength == "likely"):
            raise ValueError("An event that is 'likely', and only it, gives odds.")
        if self.odds is not None and not (isfinite(self.odds) and self.odds > 0):
            raise ValueError(f"Odds must be positive, not {self.odds}.")
        if self.cause is not None and self.cause not in CAUSES:
            raise ValueError(f"An event's cause is one of {list(CAUSES)}, not {self.cause!r}.")
        if self.cause_by is not None and self.cause != "divine":
            raise ValueError("Only a divine cause names who caused it.")
        object.__setattr__(self, "outcome", _frozen_values("Outcome", self.outcome))


@dataclass(frozen=True)
class Event:
    """Something that happens: a start, a duration unless it is an instant, a place,
    participants with roles, causes, the event it refines and its effects. An authored
    event also carries ``authored``."""

    id: Identity
    kind: EventKind
    start: StandardDate
    lasts: Duration | None
    where: Place
    who: tuple[Participant, ...]
    caused_by: tuple[Identity, ...]
    part_of: Identity | None
    effects: tuple[Effect, ...]
    origin: Origin
    importance: float
    secrecy: float
    authored: Authored | None = None

    def __post_init__(self) -> None:
        if self.authored is not None and self.origin is not Origin.AUTHORED:
            raise ValueError(f"Event {self.id}: only an authored event carries what was "
                             "authored.")
        if self.id.kind != EVENT_KIND:
            raise ValueError(f"Event {self.id} must have an identity of kind {EVENT_KIND!r}.")
        for cause in (*self.caused_by, *(() if self.part_of is None else (self.part_of,))):
            if cause.kind != EVENT_KIND:
                raise ValueError(f"Event {self.id} names {cause}, which is not an event.")
        if self.id in self.caused_by or self.id == self.part_of:
            raise ValueError(f"Event {self.id} cannot cause or refine itself.")
        _check_share("Importance", self.importance)
        _check_share("Secrecy", self.secrecy)


@dataclass(frozen=True)
class Fact:
    """A change of a statement: ``op`` sets or ends ``s p o`` (an identity) or
    ``s p v`` (a value) at a date, caused by the event ``by``."""

    op: FactOp
    s: Identity
    p: Predicate
    o: Identity | None
    v: Value | None
    at: StandardDate
    by: Identity | None
    origin: Origin
    importance: float
    secrecy: float

    def __post_init__(self) -> None:
        if (self.o is None) == (self.v is None):
            raise ValueError(f"A fact on {self.s} {self.p} has an object or a value, not both.")
        if self.v is not None:
            _check_value("A fact's value", self.v)
        if self.by is not None and self.by.kind != EVENT_KIND:
            raise ValueError(f"A fact is caused by an event, not {self.by}.")
        _check_share("Importance", self.importance)
        _check_share("Secrecy", self.secrecy)


type Row = Entity | Event | Fact


def refuse_own_importance(rows: Iterable[Row], source: str) -> None:
    """Refuse a generated row with an importance of its own: a generated row writes 0
    and the knowledge tables give its importance at a date (data model, the record).
    ``source`` names what wrote the rows."""
    for row in rows:
        if row.origin is Origin.GENERATED and row.importance != 0.0:
            what = row.s if isinstance(row, Fact) else row.id
            raise ValueError(f"{source} wrote the generated row {what} with importance "
                             f"{row.importance}; a generated row writes 0.")
