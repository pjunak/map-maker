"""The scenario: the one authored input of a history build (ADR-0159).

Every key may be left out and has a default. Parsing fills the defaults in, so a
scenario value is always complete and written out it is the resolved scenario.
Generated races, faiths and disasters are added by their packages; until then those
keys hold only what the owner wrote. Keys whose package is not built yet are checked
and carried, not used.
"""

import re
from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from enum import StrEnum
from math import isfinite
from types import MappingProxyType

from map_maker.history.domain.calendars import LocalCalendar
from map_maker.history.domain.dates import Duration, StandardDate
from map_maker.history.domain.ids import Cell, Identity, is_generated_key
from map_maker.history.domain.names import (
    NAMES_STAGE,
    SOUNDS_KIND,
    NameRow,
    SoundSet,
    check_patterns,
)
from map_maker.history.domain.overrides import Area, Circle, Override, ScopeKind
from map_maker.history.domain.record import EntityKind, EventKind, Fact, Lever, Value
from map_maker.history.domain.selectors import Point, Role, Selector, roles_read
from map_maker.history.domain.settings import TRAITS, Settings, check_trait
from map_maker.history.domain.sounds import DEFAULT_SOUND_SETS, generated_sound_set
from map_maker.terrain.domain.seeds import stage_seed, validate_master_seed

SCHEMA = "history-scenario-v1"
DEFAULT_SEED = 20261118
CENTURY = 100  # years between snapshots

_NAME = re.compile(r"[a-z][a-z0-9_]*", re.ASCII)

type Json = bool | int | float | str | tuple[Json, ...] | Mapping[str, Json] | None
"""Carried data: JSON with finite numbers, frozen."""


class ScenarioError(ValueError):
    """An entry that cannot be honoured, with the path of the entry at fault."""

    def __init__(self, path: str, problem: str) -> None:
        super().__init__(f"{path}: {problem}")
        self.path = path
        self.problem = problem


def check_name(what: str, name: str) -> str:
    if _NAME.fullmatch(name) is None:
        raise ValueError(f"{what} {name!r} must be lower-case letters, digits and underscores.")
    return name


def _check_kind(identity: Identity, *kinds: EntityKind | str) -> None:
    names = [str(kind) for kind in kinds]
    if identity.kind not in names:
        raise ValueError(f"{identity} must be of kind {' or '.join(map(repr, names))}.")


def _check_share(what: str, value: float) -> None:
    if not (isfinite(value) and 0 <= value <= 1):
        raise ValueError(f"{what} must be 0 to 1, not {value}.")


def _check_amount(what: str, value: float) -> None:
    if not (isfinite(value) and value >= 0):
        raise ValueError(f"{what} must be 0 or more, not {value}.")


def _check_band(what: str, band: tuple[float, float]) -> None:
    low, high = band
    if not (isfinite(low) and isfinite(high) and low <= high):
        raise ValueError(f"{what} must be two numbers, the first no larger, not {band}.")


def _frozen[K, V](items: Mapping[K, V]) -> Mapping[K, V]:
    return MappingProxyType(dict(items))


# Places


@dataclass(frozen=True)
class Where:
    """A place: a position, an entity's place, or both; with an optional extent of a
    circle (``km``) or a list of cells. Cells of a position are worked out by the
    build, never stored here."""

    point: Point | None = None
    at: Identity | None = None
    km: float | None = None
    cells: tuple[Cell, ...] = ()

    def __post_init__(self) -> None:
        if self.point is None and self.at is None and not self.cells:
            raise ValueError("A place needs a position, an entity or cells.")
        if self.km is not None:
            if self.cells:
                raise ValueError("An extent is a circle or a list of cells, not both.")
            if self.point is None and self.at is None:
                raise ValueError("A circle needs a centre: a position or an entity.")
            if not (isfinite(self.km) and self.km > 0):
                raise ValueError(f"A circle's radius must be positive, not {self.km} km.")
        if len(set(self.cells)) != len(self.cells):
            raise ValueError("A place lists each cell once.")

    @property
    def area(self) -> Area | None:
        """The area of this place when it has one without naming an entity."""
        if self.cells and self.at is None and self.point is None:
            return Area(cells=self.cells)
        if self.point is not None and self.km is not None and self.at is None:
            return Area(Circle(self.point, self.km))
        return None


# Span and calendar


@dataclass(frozen=True)
class Span:
    """The first and last snapshot years, the world's target population in the last
    year (None: people grow at their own rate) and the years settled before the first
    snapshot (None: settlement begins at year 0)."""

    first: int = CENTURY
    last: int = 3000
    population: float | None = None
    age: int | None = None

    def __post_init__(self) -> None:
        for name, year in (("first", self.first), ("last", self.last)):
            if year < CENTURY or year % CENTURY:
                raise ValueError(f"The {name} year must be a positive multiple of {CENTURY}, "
                                 f"not {year}.")
        if self.first > self.last:
            raise ValueError(f"The first year ({self.first}) must not follow the last "
                             f"({self.last}).")
        if self.population is not None and not (isfinite(self.population)
                                                and self.population > 0):
            raise ValueError(f"A target population must be positive, not {self.population}.")
        if self.age is not None and self.age < 0:
            raise ValueError(f"The age must not be negative, not {self.age}.")


@dataclass(frozen=True)
class Local:
    """A local calendar and who reads dates in it: peoples of the scenario and kingdoms,
    generated or set by hand, by identity."""

    id: Identity
    calendar: LocalCalendar
    used_by: tuple[Identity, ...] = ()

    def __post_init__(self) -> None:
        _check_kind(self.id, "calendar")
        for user in self.used_by:
            _check_kind(user, EntityKind.PEOPLE, EntityKind.KINGDOM)


@dataclass(frozen=True)
class Calendar:
    """The standard year and the local calendars; every local year is one standard year,
    and a people or a kingdom uses one calendar at most."""

    days_per_year: int = 360
    local: tuple[Local, ...] = ()

    def __post_init__(self) -> None:
        if self.days_per_year < 1:
            raise ValueError(f"A year must have at least one day, not {self.days_per_year}.")
        users: dict[Identity, Identity] = {}
        for local in self.local:
            if local.calendar.days_per_year != self.days_per_year:
                raise ValueError(f"The months of {local.id} add up to "
                                 f"{local.calendar.days_per_year} days, not "
                                 f"{self.days_per_year}.")
            for user in local.used_by:
                if users.setdefault(user, local.id) != local.id:
                    raise ValueError(f"{user} uses both {users[user]} and {local.id}.")

    @property
    def by_user(self) -> Mapping[Identity, LocalCalendar]:
        """The calendar of every people and kingdom that has one."""
        return _frozen({user: local.calendar for local in self.local
                        for user in local.used_by})


# Races and peoples (used by track H)


@dataclass(frozen=True)
class Habitat:
    """Where a people can live: comfortable summer temperatures (°C) and moisture, how
    hard each kind of ground is to cross, and whether land outside it stays empty.
    A range left out is the default people's."""

    summer_c: tuple[float, float] | None = None
    moisture: tuple[float, float] | None = None
    ground: Mapping[str, float] = field(default_factory=lambda: {})
    strict: bool = False

    def __post_init__(self) -> None:
        if self.summer_c is not None:
            _check_band("summer_c", self.summer_c)
        if self.moisture is not None:
            _check_band("moisture", self.moisture)
            _check_amount("moisture", self.moisture[0])
        for name, cost in self.ground.items():
            check_name("Ground", name)
            _check_amount(f"Ground {name!r}", cost)
        object.__setattr__(self, "ground", _frozen(dict(sorted(self.ground.items()))))


def _checked_traits(traits: Mapping[str, float]) -> Mapping[str, float]:
    return _frozen({name: check_trait(name, value) for name, value in sorted(traits.items())})


@dataclass(frozen=True)
class PeopleEntry:
    """A people of a race: its homelands, sound set and the values in which it differs
    from its race."""

    id: Identity
    homelands: tuple[Point, ...] = ()
    sounds: Identity | None = None
    traits: Mapping[str, float] = field(default_factory=lambda: {})
    habitat: Habitat | None = None

    def __post_init__(self) -> None:
        _check_kind(self.id, EntityKind.PEOPLE)
        if self.sounds is not None:
            _check_kind(self.sounds, SOUNDS_KIND)
        object.__setattr__(self, "traits", _checked_traits(self.traits))


@dataclass(frozen=True)
class Race:
    """A race: its traits (1.0 is the fitted behaviour), habitat and peoples."""

    id: Identity
    traits: Mapping[str, float] = field(default_factory=lambda: {})
    habitat: Habitat | None = None
    peoples: tuple[PeopleEntry, ...] = ()

    def __post_init__(self) -> None:
        _check_kind(self.id, EntityKind.RACE)
        given = _checked_traits(self.traits)
        object.__setattr__(self, "traits", _frozen({name: given.get(name, 1.0)
                                                     for name in TRAITS}))

    def traits_of(self, people: PeopleEntry) -> Mapping[str, float]:
        return _frozen({**self.traits, **people.traits})


# Faiths, deities and tables for persons


@dataclass(frozen=True)
class FaithEntry:
    """A faith with the numbers of the prototype's faith document (LW-B6). With no
    ``place`` the history founds it in a great town. A ``schism`` splits from ``parent``,
    or with no parent from the faith held at its place when it is founded."""

    id: Identity
    founded: int
    place: Point | None
    parent: Identity | None
    zeal: float
    mission_h: float
    convert: float
    young: int
    rival_mission: float
    lord_turns: float
    found_h: float
    schism_h: float
    schism_share: float
    holy: tuple[Where, ...] = ()
    clergy: tuple[str, ...] = ()
    deities: tuple[Identity, ...] = ()
    schism: bool = False

    def __post_init__(self) -> None:
        _check_kind(self.id, EntityKind.FAITH)
        if self.parent is not None:
            _check_kind(self.parent, EntityKind.FAITH)
            if self.parent == self.id:
                raise ValueError(f"{self.id} cannot be its own parent.")
            if not self.schism:
                raise ValueError(f"{self.id} has a parent, so it is a schism.")
        for name in ("zeal", "mission_h", "found_h", "schism_h"):
            _check_amount(name, getattr(self, name))
        for name in ("convert", "rival_mission", "lord_turns", "schism_share"):
            _check_share(name, getattr(self, name))
        if self.young < 0:
            raise ValueError(f"young must not be negative, not {self.young}.")
        if any(not title.strip() for title in self.clergy):
            raise ValueError("Every rank of the clergy needs a title.")
        for deity in self.deities:
            _check_kind(deity, EntityKind.DEITY)


FAITH_OWN = ("zeal", "mission_h", "convert", "young", "rival_mission", "lord_turns", "found_h",
             "schism_h", "schism_share")
"""The numbers a faith may set for itself; left out, each is the setting ``FAITH_<NAME>``."""


def faith_defaults(settings: Settings) -> dict[str, float | int]:
    """A faith's own numbers when it leaves them out."""
    return {name: getattr(settings.faith, f"faith_{name}") for name in FAITH_OWN}


@dataclass(frozen=True)
class Deity:
    id: Identity
    domains: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        _check_kind(self.id, EntityKind.DEITY)
        if any(not domain.strip() for domain in self.domains):
            raise ValueError("Every domain of a deity needs a name.")


class Need(StrEnum):
    """A condition of an office that a town or its kingdom meets or not."""

    CAPITAL = "capital"
    PORT = "port"
    STRONGHOLD = "stronghold"
    SELF_RULE = "self_rule"
    FAITH_HAS_CLERGY = "faith_has_clergy"
    KINGDOM_HAS_COURTS = "kingdom_has_courts"


@dataclass(frozen=True)
class SizeAtLeast:
    people: int

    def __post_init__(self) -> None:
        if self.people < 0:
            raise ValueError(f"A size must not be negative, not {self.people}.")


@dataclass(frozen=True)
class AnyOf:
    conditions: tuple[Condition, ...]


@dataclass(frozen=True)
class AllOf:
    conditions: tuple[Condition, ...]


type Condition = Need | SizeAtLeast | AnyOf | AllOf


@dataclass(frozen=True)
class Office:
    """An office held in towns that meet ``when`` (used by track D)."""

    id: Identity
    title: Mapping[str, str]
    when: Condition
    count: int = 1
    succession: str = "appointed"
    years: tuple[int, int] | None = None

    def __post_init__(self) -> None:
        _check_kind(self.id, "office")
        if "default" not in self.title:
            raise ValueError("An office needs a default title.")
        for key, title in self.title.items():
            if key != "default":
                _check_kind(Identity.parse(key), EntityKind.PEOPLE)
            if not title.strip():
                raise ValueError(f"The title for {key} is empty.")
        object.__setattr__(self, "title", _frozen(dict(sorted(self.title.items()))))
        if self.count < 1:
            raise ValueError(f"An office has at least one holder, not {self.count}.")
        check_name("Succession", self.succession)
        if self.years is not None and not 0 <= self.years[0] <= self.years[1]:
            raise ValueError(f"An office's years must not fall: {self.years}.")


# Authored events


class Strength(StrEnum):
    MUST = "must"
    LIKELY = "likely"
    NEVER = "never"


class CauseKind(StrEnum):
    DIVINE = "divine"
    NATURAL = "natural"
    UNEXPLAINED = "unexplained"
    CAUSED_BY = "caused_by"


@dataclass(frozen=True)
class Cause:
    kind: CauseKind
    by: Identity | None = None
    events: tuple[Identity, ...] = ()

    def __post_init__(self) -> None:
        if (self.by is not None) != (self.kind is CauseKind.DIVINE):
            raise ValueError("A divine cause, and only it, names who caused it.")
        if bool(self.events) != (self.kind is CauseKind.CAUSED_BY):
            raise ValueError("A cause 'caused_by', and only it, lists events.")
        if self.by is not None:
            _check_kind(self.by, EntityKind.DEITY)
        for event in self.events:
            _check_kind(event, "event")


@dataclass(frozen=True)
class Actor:
    """A participant with a role, named by identity or by a selector."""

    role: str
    id: Identity | None = None
    select: Selector | None = None

    def __post_init__(self) -> None:
        check_name("Role", self.role)
        if (self.id is None) == (self.select is None):
            raise ValueError("A participant names one identity or one selector.")


HARMS = ("raid", "sack", "conquest", "unrest", "pestilence", "drought", "cold_spell", "flood",
         "eruption", "earthquake", "sea_wave")
"""Harms a ward can turn away (the ``protect`` lever)."""

type Number = Value | tuple[str, ...]


@dataclass(frozen=True)
class AuthoredEffect:
    """What an authored event does through one lever, with the lever's numbers."""

    lever: Lever
    target: Identity | Where | Selector
    numbers: Mapping[str, Number]

    def __post_init__(self) -> None:
        for name, number in self.numbers.items():
            check_name("Effect number", name)
            if name in ("lever", "target"):
                raise ValueError("An effect's numbers cannot be named 'lever' or 'target'.")
            if isinstance(number, float) and not isfinite(number):
                raise ValueError(f"Effect number {name!r} must be finite.")
        if self.lever is Lever.PROTECT:
            harms = self.numbers.get("harms")
            if not isinstance(harms, tuple) or not harms:
                raise ValueError("A ward lists the harms it turns away in 'harms'.")
            unknown = sorted(set(harms) - set(HARMS))
            if unknown or len(set(harms)) != len(harms):
                raise ValueError(f"A ward's harms are each one of {list(HARMS)}, once.")
        if self.lever is Lever.SIZE_BAND:
            least, most = (_size(self.numbers.get(name)) for name in ("least", "most"))
            if least is None or most is None or least > most:
                raise ValueError("A size band has numbers 'least' and 'most', 0 or more, "
                                 "the first no larger.")
        object.__setattr__(self, "numbers", _frozen(dict(sorted(self.numbers.items()))))


def _size(number: Number | None) -> float | None:
    if isinstance(number, bool) or not isinstance(number, int | float) or not number >= 0:
        return None
    return float(number)


@dataclass(frozen=True)
class LeadUp:
    """Overrides and events written to prepare an authored event."""

    overrides: tuple[Override, ...] = ()
    events: tuple[Identity, ...] = ()

    def __post_init__(self) -> None:
        for event in self.events:
            _check_kind(event, "event")


@dataclass(frozen=True)
class Fit:
    """How far the history supported an authored event: words and 0 (imposed against
    it) to 1 (it would have happened). Written by a build."""

    text: str
    score: float

    def __post_init__(self) -> None:
        _check_share("A fit's score", self.score)


@dataclass(frozen=True)
class AuthoredEvent:
    """An event row set by hand, with how strongly it must happen and why."""

    id: Identity
    kind: EventKind
    start: StandardDate
    lasts: Duration | None = None
    where: Where | None = None
    who: tuple[Actor, ...] = ()
    cause: Cause | None = None
    part_of: Identity | None = None
    effects: tuple[AuthoredEffect, ...] = ()
    strength: Strength = Strength.MUST
    odds: float | None = None
    outcome: Mapping[str, Value] = field(default_factory=lambda: {})
    severity: float | None = None
    lead_up: LeadUp = field(default_factory=LeadUp)
    fit: Fit | None = None
    importance: float = 0.0
    secrecy: float = 0.0

    def __post_init__(self) -> None:
        _check_kind(self.id, "event")
        if self.part_of is not None:
            _check_kind(self.part_of, "event")
            if self.part_of == self.id:
                raise ValueError(f"{self.id} cannot refine itself.")
        if (self.odds is not None) != (self.strength is Strength.LIKELY):
            raise ValueError("An event that is 'likely', and only it, gives 'odds'.")
        if self.odds is not None and not (isfinite(self.odds) and self.odds > 0):
            raise ValueError(f"Odds must be positive, not {self.odds}.")
        if self.severity is not None:
            _check_amount("severity", self.severity)
        _check_share("importance", self.importance)
        _check_share("secrecy", self.secrecy)
        for name, value in self.outcome.items():
            check_name("Outcome", name)
            if isinstance(value, float) and not isfinite(value):
                raise ValueError(f"Outcome {name!r} must be finite.")
        object.__setattr__(self, "outcome", _frozen(dict(sorted(self.outcome.items()))))
        roles = [actor.role for actor in self.who]
        if len(set(roles)) != len(roles):
            raise ValueError("Each role of an event's participants is given once.")
        selectors: list[Selector] = [a.select for a in self.who if a.select is not None]
        for effect in self.effects:
            if not isinstance(effect.target, Identity | Where):
                selectors.append(effect.target)
        for selector in selectors:
            missing = sorted(roles_read(selector) - set(roles))
            if missing:
                raise ValueError(f"A selector reads the role {missing[0]!r}, which no "
                                 "participant has.")
        if any(isinstance(a.select, Role) and a.select.name == a.role for a in self.who):
            raise ValueError("A participant cannot be selected by its own role.")


# Entities, names, text and carried rows


_PLACED = frozenset({EntityKind.TOWN, EntityKind.STRONGHOLD, EntityKind.VILLAGE, EntityKind.SITE})


@dataclass(frozen=True)
class AuthoredEntity:
    """An entity set by hand. A town, stronghold, village or site has a year and a
    place; a region has an area: a circle about a position, or cells."""

    id: Identity
    kind: EntityKind
    born: StandardDate | None = None
    where: Where | None = None
    attrs: Mapping[str, Value] = field(default_factory=lambda: {})
    tags: tuple[str, ...] = ()
    importance: float = 0.0
    secrecy: float = 0.0

    def __post_init__(self) -> None:
        if self.id.kind != self.kind:
            raise ValueError(f"Entity {self.id} must have an identity of kind {self.kind!r}.")
        if is_generated_key(self.id.key):
            raise ValueError(f"{self.id} has the form of a generated identity; an entity set "
                             "by hand needs a key with a letter i, l, o or u, or another length.")
        if self.kind in _PLACED and (self.born is None or self.where is None):
            raise ValueError(f"A {self.kind} set by hand needs a year ('born') and a place.")
        if self.kind is EntityKind.REGION and (self.where is None or self.where.area is None):
            raise ValueError("A region needs an area: a position with 'km', or cells.")
        _check_share("importance", self.importance)
        _check_share("secrecy", self.secrecy)
        for name, value in self.attrs.items():
            check_name("Attribute", name)
            if isinstance(value, float) and not isfinite(value):
                raise ValueError(f"Attribute {name!r} must be finite.")
        object.__setattr__(self, "attrs", _frozen(dict(sorted(self.attrs.items()))))
        for tag in self.tags:
            check_name("Tag", tag)
        if len(set(self.tags)) != len(self.tags):
            raise ValueError(f"Entity {self.id} lists a tag twice.")


@dataclass(frozen=True)
class TextRow:
    """A note that replaces the generated text of a row; for the game master unless
    ``players``."""

    id: Identity
    text: str
    players: bool = False

    def __post_init__(self) -> None:
        if not self.text.strip():
            raise ValueError("A text must not be empty.")


@dataclass(frozen=True)
class FieldRow:
    """A custom field, carried for LW-J4: its identity and the rest of its entry."""

    id: Identity
    data: Mapping[str, Json]

    def __post_init__(self) -> None:
        _check_kind(self.id, EntityKind.FIELD)
        if "id" in self.data:
            raise ValueError("A field's data does not repeat its identity.")


# The scenario

# The race and people of a scenario that names no race: the fitted behaviour (every
# trait 1), no habitat and no homelands set, named with the first default sound set.
# Its people is the reference people of a scenario left at its defaults.
DEFAULT_RACE = Race(Identity(EntityKind.RACE, "default"), peoples=(
    PeopleEntry(Identity(EntityKind.PEOPLE, "default"), sounds=DEFAULT_SOUND_SETS[0].id),))


def _empty() -> Mapping[str, Json]:
    return MappingProxyType({})


@dataclass(frozen=True)
class Scenario:
    """Everything authored for one history, with every default filled in."""

    planet: str
    seed: int = DEFAULT_SEED
    span: Span = field(default_factory=Span)
    calendar: Calendar = field(default_factory=Calendar)
    settings: Settings = field(default_factory=Settings)
    overrides: tuple[Override, ...] = ()
    races: tuple[Race, ...] = ()  # none: the default race and people (``DEFAULT_RACE``)
    faiths: tuple[FaithEntry, ...] = ()
    deities: tuple[Deity, ...] = ()
    offices: tuple[Office, ...] = ()
    trades: Mapping[str, Json] = field(default_factory=_empty)
    notables: Mapping[str, Json] = field(default_factory=_empty)
    events: tuple[AuthoredEvent, ...] = ()
    entities: tuple[AuthoredEntity, ...] = ()
    facts: tuple[Fact, ...] = ()
    names: tuple[NameRow, ...] = ()
    text: tuple[TextRow, ...] = ()
    fields: tuple[FieldRow, ...] = ()
    knowledge: Mapping[str, Json] = field(default_factory=_empty)
    sounds: tuple[SoundSet, ...] = ()

    def __post_init__(self) -> None:
        if not self.planet.strip():
            raise ScenarioError("planet", "the path of the planet build must not be empty.")
        try:
            validate_master_seed(self.seed)
        except ValueError as error:
            raise ScenarioError("seed", str(error)) from None
        sounds, races = _resolved_sounds(self.sounds, self.races or (DEFAULT_RACE,), self.seed)
        object.__setattr__(self, "sounds", sounds)
        object.__setattr__(self, "races", races)
        _check_references(self)

    @property
    def peoples(self) -> Mapping[Identity, Mapping[str, float]]:
        """The traits of every people, its race's with its own in their place."""
        return _frozen({people.id: race.traits_of(people)
                        for race in self.races for people in race.peoples})

    @property
    def regions(self) -> Mapping[Identity, Area]:
        """The area of every region set by hand."""
        return _frozen({e.id: e.where.area for e in self.entities
                        if e.kind is EntityKind.REGION and e.where and e.where.area})


def _resolved_sounds(listed: tuple[SoundSet, ...], races: tuple[Race, ...],
                     seed: int) -> tuple[tuple[SoundSet, ...], tuple[Race, ...]]:
    """The default sound sets with each listed set added or in the place of the default
    of its identity; and a set drawn for every people that names none."""
    first: dict[Identity, int] = {}
    for n, sounds in enumerate(listed):
        if sounds.id in first:
            raise ScenarioError(f"sounds[{n}].id",
                                f"{sounds.id} is also defined at sounds[{first[sounds.id]}].id.")
        first[sounds.id] = n
    own = {sounds.id: sounds for sounds in listed}
    sets = [own.pop(default.id, default) for default in DEFAULT_SOUND_SETS]
    sets += [sounds for sounds in listed if sounds.id in own]
    names_seed = stage_seed(seed, NAMES_STAGE)
    resolved: list[Race] = []
    for n, race in enumerate(races):
        peoples: list[PeopleEntry] = []
        for m, people in enumerate(race.peoples):
            if people.sounds is None:
                drawn = Identity(SOUNDS_KIND, f"{EntityKind.PEOPLE}-{people.id.key}")
                if any(sounds.id == drawn for sounds in sets):
                    raise ScenarioError(f"races[{n}].peoples[{m}].sounds",
                                        f"names no sound set, and {drawn}, the set drawn for "
                                        "it, is taken: name a set.")
                sets.append(generated_sound_set(drawn, people.id, names_seed))
                people = replace(people, sounds=drawn)
            peoples.append(people)
        resolved.append(replace(race, peoples=tuple(peoples)))
    known = {sounds.id for sounds in sets}
    for n, race in enumerate(resolved):
        for m, people in enumerate(race.peoples):
            if people.sounds not in known:
                raise ScenarioError(f"races[{n}].peoples[{m}].sounds",
                                    f"{people.sounds} is not a sound set of this scenario.")
    return tuple(sets), tuple(resolved)


def _check_references(scenario: Scenario) -> None:
    defined: dict[Identity, str] = {}

    def define(identity: Identity, path: str) -> None:
        if identity in defined:
            raise ScenarioError(path, f"{identity} is also defined at {defined[identity]}.")
        defined[identity] = path

    for n, local in enumerate(scenario.calendar.local):
        define(local.id, f"calendar.local[{n}].id")
    for n, race in enumerate(scenario.races):
        define(race.id, f"races[{n}].id")
        for m, people in enumerate(race.peoples):
            define(people.id, f"races[{n}].peoples[{m}].id")
    for n, faith in enumerate(scenario.faiths):
        define(faith.id, f"faiths[{n}].id")
    for n, deity in enumerate(scenario.deities):
        define(deity.id, f"deities[{n}].id")
    for n, office in enumerate(scenario.offices):
        define(office.id, f"offices[{n}].id")
    for n, event in enumerate(scenario.events):
        define(event.id, f"events[{n}].id")
    for n, entity in enumerate(scenario.entities):
        define(entity.id, f"entities[{n}].id")
    for n, row in enumerate(scenario.fields):
        define(row.id, f"fields[{n}].id")

    def need(identity: Identity | None, path: str, kind: EntityKind) -> None:
        if identity is not None and (identity not in defined or identity.kind != kind):
            raise ScenarioError(path, f"{identity} is not a {kind} of this scenario.")

    def scope_references(override: Override, path: str) -> None:
        scope = override.scope
        if scope.kind is ScopeKind.REGION:
            need(scope.target, f"{path}.scope.region", EntityKind.REGION)
        elif scope.kind is ScopeKind.PEOPLE:
            need(scope.target, f"{path}.scope.people", EntityKind.PEOPLE)
        elif scope.kind is ScopeKind.FAITH:
            need(scope.target, f"{path}.scope.faith", EntityKind.FAITH)

    for n, override in enumerate(scenario.overrides):
        scope_references(override, f"overrides[{n}]")
    for n, local in enumerate(scenario.calendar.local):
        for m, user in enumerate(local.used_by):
            if user.kind == EntityKind.PEOPLE:  # a kingdom may be one a build makes
                need(user, f"calendar.local[{n}].used_by[{m}]", EntityKind.PEOPLE)
    for n, faith in enumerate(scenario.faiths):
        need(faith.parent, f"faiths[{n}].parent", EntityKind.FAITH)
        for m, deity in enumerate(faith.deities):
            need(deity, f"faiths[{n}].deities[{m}]", EntityKind.DEITY)
    for n, office in enumerate(scenario.offices):
        for key in office.title:
            if key != "default":
                need(Identity.parse(key), f"offices[{n}].title.{key}", EntityKind.PEOPLE)
    for n, event in enumerate(scenario.events):
        if event.cause is not None:
            need(event.cause.by, f"events[{n}].cause.by", EntityKind.DEITY)
        for m, override in enumerate(event.lead_up.overrides):
            scope_references(override, f"events[{n}].lead_up.overrides[{m}]")
    for n, row in enumerate(scenario.names):
        need(row.by, f"names[{n}].by", EntityKind.PEOPLE)
    seen_names: dict[tuple[Identity, Identity | None, int | None], int] = {}
    for n, row in enumerate(scenario.names):
        key = (row.id, row.by, row.start)
        if key in seen_names:
            raise ScenarioError(f"names[{n}]", f"repeats the name of names[{seen_names[key]}].")
        seen_names[key] = n
    try:
        check_patterns(scenario.names)
    except ValueError as error:
        raise ScenarioError("names", str(error)) from None
    seen_text: dict[Identity, int] = {}
    for n, row in enumerate(scenario.text):
        if row.id in seen_text:
            raise ScenarioError(f"text[{n}].id", f"{row.id} already has a text at "
                                                 f"text[{seen_text[row.id]}].")
        seen_text[row.id] = n
