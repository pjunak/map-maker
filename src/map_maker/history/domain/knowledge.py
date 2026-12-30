"""What an observer knows of a row: the knowledge formula, its tables and the cut of a row
to a level (ADR-0166; LW-G1).

Knowledge is worked out, never stored. A row's **score** for an observer is

    score = 12·I - log2(1 + h / 10) - log2(1 + a / 25) + bonds + source - 12·S

with I its importance, h the travel hours from the observer's homes, a its age in years,
bonds what the observer shares with it (at most 2), the source's bonus (0 for
``common``) and S its secrecy. The score gives one of four levels; secrecy also caps the
level for every observer who is neither an insider nor a member of an order the row
names. A point of score is one doubling of reach: one more point carries a row twice as
many hours away, or keeps it twice as many years.

The numbers are the scenario's ``knowledge`` key with the defaults below. The tables
give a row its importance and secrecy; a generated row takes the greater of its written
value and the tables, so the rules that write rows may write 0.

A row shown to players is **cut** to its level: dates floored, a rumour's place moved to
the centre of a coarse cell, and every identity replaced by an **opaque key**, an HMAC
of the true identity under a secret, so no key tells a row's year or place.
"""

import hmac
import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from enum import IntEnum
from hashlib import sha256
from math import atan2, degrees, isfinite, log2, pi, sqrt, tan
from types import MappingProxyType
from typing import Any, cast

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain.dates import Duration, DurationUnit, Precision, StandardDate
from map_maker.history.domain.ids import (
    _FACE_AXES,  # pyright: ignore[reportPrivateUsage]
    BASE32,
    EVENT_KIND,
    KEY_LENGTH,
    Cell,
    Identity,
    cell_of,
)
from map_maker.history.domain.record import (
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
    Value,
)
from map_maker.history.domain.text import OUTCOMES

type F64 = NDArray[np.float64]
type Json = object

ALGORITHM = "history-knowledge-v5"
COMMON = "common"  # the one source of LW-G1; LW-G2 adds the others
RUMOUR_CELL_LEVEL = 8  # a rumour's place is the centre of its cell at this level, about 37 km
DECADE_YEARS = 10
CENTURY_YEARS = 100
COARSE_AFTER_YEARS = 100  # a known row older than this shows its century, not its decade
PLACED = frozenset({"town", "village", "stronghold", "site", "feature"})
"""Kinds whose place is their own: shown exactly from known on. Another row's place (an
event's, a kingdom's at its capital) is shown exactly only in the level-12 cell of a
place of these kinds that players know (``pipeline/player.py``)."""


class Level(IntEnum):
    """How much an observer knows of a row, least first."""

    UNKNOWN = 0
    RUMOUR = 1
    KNOWN = 2
    DETAILED = 3

    @property
    def word(self) -> str:
        return self.name.lower()

    @classmethod
    def of_word(cls, word: str) -> Level:
        try:
            return cls[word.upper()]
        except KeyError:
            raise ValueError(f"{word!r} is not a level: unknown, rumour, known or detailed.") \
                from None


# Settings


class KnowledgeError(ValueError):
    """A ``knowledge`` setting that cannot be honoured, named by its path."""

    def __init__(self, path: str, problem: str) -> None:
        super().__init__(f"knowledge.{path}: {problem}" if path else f"knowledge: {problem}")


@dataclass(frozen=True)
class KindValues:
    """What ``knowledge.kinds`` sets for an entity kind (``kind`` or ``kind/sub_kind``):
    importance and secrecy; or for an event kind (``event/kind``): the change added to
    I(W) and secrecy. None leaves the table's value."""

    importance: float | None = None
    secrecy: float | None = None
    change: float | None = None


@dataclass(frozen=True)
class RowValues:
    """Importance and secrecy that ``knowledge.rows`` sets for one row; None keeps it."""

    importance: float | None = None
    secrecy: float | None = None


def _frozen[K, V](values: Mapping[K, V]) -> Mapping[K, V]:
    return MappingProxyType(dict(values))


@dataclass(frozen=True)
class KnowledgeSettings:
    """The numbers of the knowledge formula, with their defaults."""

    points_per_importance: float = 12.0
    hours_scale: float = 10.0
    age_scale_years: float = 25.0
    rumour: float = 0.5
    known: float = 2.0
    detailed: float = 6.0
    bond_kingdom: float = 1.0
    bond_people: float = 1.0
    bond_faith: float = 1.0
    bond_order: float = 2.0
    bonds_most: float = 2.0
    secrecy_points: float = 12.0
    insider_points: float = 6.0
    rumour_from: float = 0.5
    unknown_from: float = 0.8
    walk_kmh: float = 5.0
    unjoined_kmh: float = 2.0
    nearest_towns: int = 8
    home_km: float = 300.0
    known_km: float = 50.0
    kinds: Mapping[str, KindValues] = field(default_factory=lambda: _frozen({}))
    rows: Mapping[Identity, RowValues] = field(default_factory=lambda: _frozen({}))

    def __post_init__(self) -> None:
        positive = {
            "points_per_importance": self.points_per_importance,
            "hours_scale": self.hours_scale, "age_scale_years": self.age_scale_years,
            "walk_kmh": self.walk_kmh, "unjoined_kmh": self.unjoined_kmh,
            "map.home_km": self.home_km, "map.known_km": self.known_km,
        }
        for name, value in positive.items():
            if not (isfinite(value) and value > 0):
                raise KnowledgeError(name, f"must be a positive number, not {value}.")
        if not (isfinite(self.rumour) and isfinite(self.detailed)
                and self.rumour < self.known < self.detailed):
            raise KnowledgeError("levels", "rumour, known and detailed must rise, not "
                                           f"{self.rumour}, {self.known}, {self.detailed}.")
        for name, value in (("bonds.kingdom", self.bond_kingdom),
                            ("bonds.people", self.bond_people),
                            ("bonds.faith", self.bond_faith), ("bonds.order", self.bond_order),
                            ("bonds.most", self.bonds_most),
                            ("secrecy.points", self.secrecy_points),
                            ("secrecy.insider_points", self.insider_points)):
            if not (isfinite(value) and value >= 0):
                raise KnowledgeError(name, f"must not be negative, not {value}.")
        if not 0 < self.rumour_from <= self.unknown_from <= 1:
            raise KnowledgeError("secrecy", "rumour_from and unknown_from must lie in (0, 1], "
                                            "the first not above the second.")
        if self.nearest_towns < 1:
            raise KnowledgeError("nearest_towns", "must be at least 1.")
        object.__setattr__(self, "kinds", _frozen(self.kinds))
        object.__setattr__(self, "rows", _frozen(self.rows))

    @property
    def thresholds(self) -> tuple[float, float, float]:
        return self.rumour, self.known, self.detailed

    def resolved(self) -> dict[str, object]:
        """The settings as the ``knowledge`` key with every default filled in."""

        def values(found: KindValues | RowValues) -> dict[str, float]:
            return {name: value for name, value in vars(found).items() if value is not None}

        return {
            "points_per_importance": self.points_per_importance,
            "hours_scale": self.hours_scale, "age_scale_years": self.age_scale_years,
            "levels": {"rumour": self.rumour, "known": self.known, "detailed": self.detailed},
            "bonds": {"kingdom": self.bond_kingdom, "people": self.bond_people,
                      "faith": self.bond_faith, "order": self.bond_order,
                      "most": self.bonds_most},
            "secrecy": {"points": self.secrecy_points, "insider_points": self.insider_points,
                        "rumour_from": self.rumour_from, "unknown_from": self.unknown_from},
            "walk_kmh": self.walk_kmh, "unjoined_kmh": self.unjoined_kmh,
            "nearest_towns": self.nearest_towns,
            "map": {"home_km": self.home_km, "known_km": self.known_km},
            "kinds": {key: values(found) for key, found in sorted(self.kinds.items())},
            "rows": [{"id": str(identity), **values(found)}
                     for identity, found in sorted(self.rows.items(), key=lambda i: str(i[0]))],
            "sources": {},
        }


_KIND_KEY = re.compile(r"[a-z][a-z0-9_]*(?:/[a-z][a-z0-9_ ]*)?")


def _object(value: Json, path: str, keys: frozenset[str]) -> Mapping[str, Json]:
    if not isinstance(value, Mapping):
        raise KnowledgeError(path, "expected an object.")
    found = cast(Mapping[str, Json], value)
    unknown = sorted(set(found) - keys)
    if unknown:
        raise KnowledgeError(path, f"unknown keys {unknown}; expected some of {sorted(keys)}.")
    return found


def _number(value: Json, path: str) -> float:
    if isinstance(value, bool) or not isinstance(value, int | float) or not isfinite(value):
        raise KnowledgeError(path, f"expected a number, not {value!r}.")
    return float(value)


def _share(value: Json, path: str) -> float:
    number = _number(value, path)
    if not 0 <= number <= 1:
        raise KnowledgeError(path, f"must lie from 0 to 1, not {number}.")
    return number


def _kind_values(key: str, value: Json, path: str) -> KindValues:
    if _KIND_KEY.fullmatch(key) is None:
        raise KnowledgeError(path, "a key is a kind, 'kind/sub_kind' or 'event/kind'.")
    kind, _, sub = key.partition("/")
    if kind == EVENT_KIND:
        if not sub or sub not in EventKind.__members__.values():
            raise KnowledgeError(path, f"{sub!r} is not an event kind.")
        item = _object(value, path, frozenset({"change", "secrecy"}))
        return KindValues(
            secrecy=None if "secrecy" not in item else _share(item["secrecy"], f"{path}.secrecy"),
            change=None if "change" not in item else _number(item["change"], f"{path}.change"))
    if kind not in EntityKind.__members__.values():
        raise KnowledgeError(path, f"{kind!r} is not an entity kind or 'event'.")
    item = _object(value, path, frozenset({"importance", "secrecy"}))
    return KindValues(
        importance=None if "importance" not in item
        else _share(item["importance"], f"{path}.importance"),
        secrecy=None if "secrecy" not in item else _share(item["secrecy"], f"{path}.secrecy"))


def knowledge_settings(value: Mapping[str, Json]) -> KnowledgeSettings:
    """The settings of a scenario's ``knowledge`` key; every entry may be left out."""
    top = _object(value, "", frozenset({
        "points_per_importance", "hours_scale", "age_scale_years", "levels", "bonds",
        "secrecy", "walk_kmh", "unjoined_kmh", "nearest_towns", "map", "kinds", "rows",
        "sources"}))
    found: dict[str, Any] = {}
    for name in ("points_per_importance", "hours_scale", "age_scale_years", "walk_kmh",
                 "unjoined_kmh"):
        if name in top:
            found[name] = _number(top[name], name)
    if "nearest_towns" in top:
        towns = top["nearest_towns"]
        if isinstance(towns, bool) or not isinstance(towns, int):
            raise KnowledgeError("nearest_towns", f"expected a whole number, not {towns!r}.")
        found["nearest_towns"] = towns
    groups = {
        "levels": {"rumour": "rumour", "known": "known", "detailed": "detailed"},
        "bonds": {"kingdom": "bond_kingdom", "people": "bond_people", "faith": "bond_faith",
                  "order": "bond_order", "most": "bonds_most"},
        "secrecy": {"points": "secrecy_points", "insider_points": "insider_points",
                    "rumour_from": "rumour_from", "unknown_from": "unknown_from"},
        "map": {"home_km": "home_km", "known_km": "known_km"},
    }
    for group, names in groups.items():
        if group in top:
            item = _object(top[group], group, frozenset(names))
            for key, name in names.items():
                if key in item:
                    found[name] = _number(item[key], f"{group}.{key}")
    if "kinds" in top:
        kinds = _object(top["kinds"], "kinds", frozenset(cast(Mapping[str, Json], top["kinds"])
                                                         if isinstance(top["kinds"], Mapping)
                                                         else ()))
        found["kinds"] = {key: _kind_values(key, item, f"kinds.{key}")
                          for key, item in kinds.items()}
    if "rows" in top:
        rows = top["rows"]
        if not isinstance(rows, list | tuple):
            raise KnowledgeError("rows", "expected a list of rows.")
        by_id: dict[Identity, RowValues] = {}
        for n, entry in enumerate(cast(Sequence[Json], rows)):
            path = f"rows[{n}]"
            item = _object(entry, path, frozenset({"id", "importance", "secrecy"}))
            if "id" not in item or not isinstance(item["id"], str):
                raise KnowledgeError(path, "needs the row's identity as 'id'.")
            try:
                identity = Identity.parse(item["id"])
            except ValueError as error:
                raise KnowledgeError(f"{path}.id", str(error)) from None
            if identity in by_id:
                raise KnowledgeError(path, f"{identity} is listed twice.")
            by_id[identity] = RowValues(
                None if "importance" not in item
                else _share(item["importance"], f"{path}.importance"),
                None if "secrecy" not in item else _share(item["secrecy"], f"{path}.secrecy"))
        found["rows"] = by_id
    if "sources" in top:
        sources = top["sources"]
        if not isinstance(sources, Mapping) or sources:
            raise KnowledgeError("sources", "sources other than 'common' come with rumours and "
                                            "sources (LW-G2); leave it empty.")
    try:
        return KnowledgeSettings(**found)
    except KnowledgeError:
        raise
    except (TypeError, ValueError) as error:
        raise KnowledgeError("", str(error)) from None


# The tables


def people_importance(people: float) -> float:
    """I(W): 100 people give 0, a thousand 0.17, a million 0.67; none gives 0."""
    if not people > 0:
        return 0.0
    return min(max((np.log10(people) - 2.0) / 6.0, 0.0), 1.0)


def people_importances(people: F64) -> F64:
    """I(W) of every value; NaN stays NaN."""
    with np.errstate(divide="ignore", invalid="ignore"):
        found = np.clip((np.log10(np.maximum(people, 1e-300)) - 2.0) / 6.0, 0.0, 1.0)
    found[people <= 0] = 0.0
    return found


def clamp_share(value: float) -> float:
    return min(max(value, 0.0), 1.0)


# Entities whose importance is I of a number of people; the pipeline gives the number.
WEIGHTED_KINDS = frozenset({EntityKind.TOWN, EntityKind.VILLAGE, EntityKind.KINGDOM,
                            EntityKind.LEAGUE, EntityKind.HOUSE, EntityKind.FAITH,
                            EntityKind.DEITY, EntityKind.RACE, EntityKind.PEOPLE})
CLIENTS_BONUS = 0.05  # a kingdom's importance while it has clients
STRONGHOLD_ALONE = 0.2  # a stronghold with no town
FIXED_IMPORTANCE: Mapping[str, float] = _frozen({
    "region": 0.5, "order": 0.3, "order/knightly": 0.4, "item": 0.3, "creature": 0.3,
    "field": 0.3, "site": 0.2, "site/shrine": 0.2, "site/crater": 0.3, "site/lair": 0.15,
})
"""Fixed importances by kind or ``kind/sub_kind``. A ruin, battlefield or tomb takes its
town's, battle's or person's (sites of LW-I7, not built: they take the site's 0.2 until
then); a feature, person or family, packages not built, take I of the people at
``where.at``."""

SECRECY: Mapping[str, float] = _frozen({
    "order/cult": 0.8, "site/lair": 0.3, "site/tomb": 0.3, "item": 0.5,
})
"""Secrecy by kind or ``kind/sub_kind``; everything not listed is 0."""
SECRET_CAUSE = 0.5  # an event whose cause is divine or unexplained
SECRET_MEMBERSHIP = 0.8  # a member_of fact naming a cult

BEGINS_ENDS, WEIGHT, PART_OF, REIGN, FIXED = "begins_ends", "weight", "part_of", "reign", "fixed"
_E = EventKind
EVENT_RULES: Mapping[EventKind, tuple[str, float]] = _frozen({
    **{kind: (BEGINS_ENDS, -0.1) for kind in (
        _E.FOUNDED, _E.ABANDONED, _E.RESETTLED, _E.KINGDOM_BEGAN, _E.KINGDOM_ENDED,
        _E.HOUSE_BEGAN, _E.HOUSE_FELL, _E.FAITH_FOUNDED, _E.SCHISM, _E.LEAGUE_FORMED,
        _E.UNION, _E.UNION_BROKE, _E.ABSORBED, _E.DIED_OUT)},
    **{kind: (WEIGHT, 0.05) for kind in (
        _E.CONQUEST, _E.YIELDED, _E.PARTITIONED, _E.SACK, _E.WAR_OF_FAITH, _E.SPARED)},
    **{kind: (WEIGHT, 0.0) for kind in (
        _E.BECAME_CLIENT, _E.LEFT_OVERLORD, _E.PROVINCE_ROSE, _E.CLIENT_ROSE,
        _E.FELL_INTO_CHAOS, _E.RAID, _E.PESTILENCE, _E.DROUGHT, _E.COLD_SPELL, _E.FLOOD)},
    **{kind: (WEIGHT, -0.05) for kind in (
        _E.RAID_TURNED_BACK, _E.UNREST, _E.COURT_MOVED, _E.COURT_CONVERTED)},
    **{kind: (WEIGHT, 0.1) for kind in (_E.ERUPTION, _E.EARTHQUAKE, _E.SEA_WAVE)},
    _E.CAMPAIGN: (PART_OF, -0.1), _E.BATTLE: (PART_OF, -0.15), _E.SIEGE: (PART_OF, -0.15),
    _E.REIGN: (REIGN, -0.1), _E.CUSTOM: (FIXED, 0.5),
})
"""How the importance of an event kind is found, and the change it adds: ``begins_ends``
the entity it begins or ends at its greatest up to the date; ``weight`` I(W) of the
people it touched; ``part_of`` the event it refines (I(W) with none); ``reign`` the
kingdom's; ``fixed`` the value itself."""


def kind_key(kind: str, sub_kind: object) -> str | None:
    """``kind/sub_kind`` when the entity has a sub-kind."""
    return f"{kind}/{sub_kind}" if isinstance(sub_kind, str) and sub_kind else None


def table_secrecy(kind: str, sub_kind: object, settings: KnowledgeSettings) -> float:
    """An entity's secrecy by the tables and ``knowledge.kinds``: kind and sub-kind wins
    over the kind alone."""
    fine = kind_key(kind, sub_kind)
    for key in (fine, kind):
        if key is None:
            continue
        found = settings.kinds.get(key)
        if found is not None and found.secrecy is not None:
            return found.secrecy
        if key in SECRECY:
            return SECRECY[key]
    return 0.0


def fixed_importance(kind: str, sub_kind: object, settings: KnowledgeSettings) -> float | None:
    """An entity's importance set by ``knowledge.kinds`` or the fixed table; None where
    it comes from a number of people."""
    fine = kind_key(kind, sub_kind)
    for key in (fine, kind):
        if key is None:
            continue
        found = settings.kinds.get(key)
        if found is not None and found.importance is not None:
            return found.importance
    for key in (fine, kind):
        if key is not None and key in FIXED_IMPORTANCE:
            return FIXED_IMPORTANCE[key]
    return None


def event_rule(kind: EventKind, settings: KnowledgeSettings) -> tuple[str, float]:
    """How an event kind's importance is found, with ``knowledge.kinds``' change."""
    rule, change = EVENT_RULES[kind]
    found = settings.kinds.get(f"{EVENT_KIND}/{kind.value}")
    if found is not None and found.change is not None:
        change = found.change
    return rule, change


def event_secrecy(kind: EventKind, secret_cause: bool, settings: KnowledgeSettings) -> float:
    found = settings.kinds.get(f"{EVENT_KIND}/{kind.value}")
    if found is not None and found.secrecy is not None:
        return found.secrecy
    return SECRET_CAUSE if secret_cause else 0.0


def settled(written: float, table: float, origin: Origin) -> float:
    """A row's importance or secrecy: a generated or derived row writes 0 and takes the
    table's, which changes with the date; an authored or stored row keeps its own above
    0, the owner's, and takes the table's when it was written as 0 (not set).
    ``knowledge.rows`` wins over both where the caller applies it."""
    table = clamp_share(table)
    if origin in (Origin.GENERATED, Origin.DERIVED):
        return table
    return written if written > 0 else table


# The score


@dataclass(frozen=True)
class Terms:
    """What a row's score is made of for one observer at one home."""

    importance: float
    hours: float
    age: float
    bonds: float
    source: float
    secrecy: float
    insider: bool = False
    member: bool = False


def secrecy_penalty(secrecy: F64, insider: NDArray[np.bool_], member: NDArray[np.bool_],
                    settings: KnowledgeSettings) -> F64:
    points = np.where(insider, settings.insider_points, settings.secrecy_points)
    return np.where(member, 0.0, points * secrecy)


def scores(importance: F64, hours: F64, age: F64, bonds: F64, source: F64, secrecy: F64,
           insider: NDArray[np.bool_], member: NDArray[np.bool_],
           settings: KnowledgeSettings) -> F64:
    """The score of every row (see the module); bonds are capped at ``bonds.most``."""
    return (settings.points_per_importance * importance
            - np.log2(1.0 + np.maximum(hours, 0.0) / settings.hours_scale)
            - np.log2(1.0 + np.maximum(age, 0.0) / settings.age_scale_years)
            + np.minimum(bonds, settings.bonds_most) + source
            - secrecy_penalty(secrecy, insider, member, settings))


def score(terms: Terms, settings: KnowledgeSettings) -> float:
    """The score of one row from its terms."""
    return (settings.points_per_importance * terms.importance
            - log2(1.0 + max(terms.hours, 0.0) / settings.hours_scale)
            - log2(1.0 + max(terms.age, 0.0) / settings.age_scale_years)
            + min(terms.bonds, settings.bonds_most) + terms.source
            - (0.0 if terms.member else (settings.insider_points if terms.insider
                                         else settings.secrecy_points) * terms.secrecy))


def levels_of(score_values: F64, settings: KnowledgeSettings) -> NDArray[np.int8]:
    """The level of every score, before secrecy's caps."""
    rumour, known, detailed = settings.thresholds
    found = np.zeros(score_values.shape, dtype=np.int8)
    found[score_values >= rumour] = Level.RUMOUR
    found[score_values >= known] = Level.KNOWN
    found[score_values >= detailed] = Level.DETAILED
    return found


def caps(secrecy: F64, insider: NDArray[np.bool_], member: NDArray[np.bool_],
         settings: KnowledgeSettings) -> NDArray[np.int8]:
    """The highest level secrecy allows: S = 1 hides a row from every observer; for one
    who is neither an insider nor a member, S from ``rumour_from`` caps it at rumour and
    from ``unknown_from`` hides it."""
    found = np.full(secrecy.shape, Level.DETAILED, dtype=np.int8)
    other = ~(insider | member)
    found[other & (secrecy >= settings.rumour_from)] = Level.RUMOUR
    found[other & (secrecy >= settings.unknown_from)] = Level.UNKNOWN
    found[secrecy >= 1.0] = Level.UNKNOWN
    return found


def level(terms: Terms, settings: KnowledgeSettings, *, most: Level = Level.DETAILED) -> Level:
    """The level of one row from its terms, with secrecy's caps and an upper bound
    ``most`` (a row no road joins to a home is at most a rumour)."""
    found = levels_of(np.array([score(terms, settings)]), settings)
    cap = caps(np.array([terms.secrecy]), np.array([terms.insider]), np.array([terms.member]),
               settings)
    return Level(min(int(found[0]), int(cap[0]), int(most)))


# Opaque keys


def opaque(identity: Identity, secret: bytes) -> Identity:
    """``kind-<key>``: twelve Crockford base32 characters of an HMAC-SHA256 of the true
    identity under ``secret``."""
    if not secret:
        raise ValueError("Opaque keys need a secret.")
    digest = hmac.new(secret, str(identity).encode("utf-8"), sha256).digest()
    number = int.from_bytes(digest[:8], "big") >> (64 - 5 * KEY_LENGTH)
    key = "".join(BASE32[(number >> (5 * k)) & 31] for k in reversed(range(KEY_LENGTH)))
    return Identity(identity.kind, key)


def parse_secret(text: str) -> bytes:
    """A secret written in hexadecimal: at least 16 bytes."""
    try:
        secret = bytes.fromhex(text)
    except ValueError:
        raise ValueError("A secret is written in hexadecimal digits.") from None
    if len(secret) < 16:
        raise ValueError("A secret needs at least 32 hexadecimal digits.")
    return secret


# Places and dates of a cut row


def cell_centre(cell: Cell) -> tuple[float, float]:
    """The longitude and latitude (degrees) of a cell's centre."""
    centre, along_a, along_b = _FACE_AXES[cell.face]
    width = pi / 2 / 2**cell.level
    ta = tan(-pi / 4 + (cell.i + 0.5) * width)
    tb = tan(-pi / 4 + (cell.j + 0.5) * width)
    xyz = [c + ta * a + tb * b for c, a, b in zip(centre, along_a, along_b, strict=True)]
    norm = sqrt(sum(v * v for v in xyz))
    x, y, z = (v / norm for v in xyz)
    return degrees(atan2(y, x)), degrees(atan2(z, sqrt(x * x + y * y)))


def rumour_place(lon: float, lat: float) -> dict[str, object]:
    """A rumour's place: the centre of its level-8 cell, with that cell."""
    cell = cell_of(lon, lat, RUMOUR_CELL_LEVEL)
    centre_lon, centre_lat = cell_centre(cell)
    return {"lon": centre_lon, "lat": centre_lat, "cell": str(cell)}


def shown_date(date: StandardDate, shown: Level, observer_year: int) -> StandardDate:
    """A date as a level shows it: a rumour its century, by the first year of it; known its
    decade, or its century when older than a hundred years; detailed as written. None but the
    last shows a day."""
    if shown is Level.DETAILED:
        return date
    if shown is Level.KNOWN and observer_year - date.year <= COARSE_AFTER_YEARS:
        if date.precision in (Precision.CENTURY, Precision.DECADE):
            return StandardDate(date.year // DECADE_YEARS * DECADE_YEARS, None, date.precision)
        return StandardDate(date.year // DECADE_YEARS * DECADE_YEARS, None, Precision.DECADE)
    return StandardDate(century_of(date.year) - CENTURY_YEARS + 1, None, Precision.CENTURY)


def date_allowed(date: StandardDate, shown: Level, observer_year: int) -> bool:
    """Whether a date shown at a level is no finer than the level allows."""
    if shown is Level.DETAILED:
        return True
    if date.day is not None or date.precision in (Precision.YEAR, Precision.DAY):
        return False
    if date.precision is Precision.CENTURY and date.year % CENTURY_YEARS == 1:
        return True
    # A decade may be shown while its last year is no older than a hundred years.
    last = date.year + DECADE_YEARS - 1
    return shown is Level.KNOWN and observer_year - last <= COARSE_AFTER_YEARS \
        and date.year % DECADE_YEARS == 0


def century_of(year: int) -> int:
    """The century folder that holds a year: years 1 to 100 are in 100; year 0 too."""
    return max(CENTURY_YEARS, -(-year // CENTURY_YEARS) * CENTURY_YEARS)


# The cut of a row


@dataclass(frozen=True)
class CutContext:
    """What the cut of a row needs: the opaque identity of every exported row (None for
    one not exported), the position of an entity, the observer's year and the owner's
    text shown to players by row, tokens already resolved; whether a row's place must be
    shown as a rumour's coarse cell (it is not a place players know, see
    ``pipeline/player.py``), whether an event ends after the date, and
    whether a length from a start reaches past the date."""

    exported: Callable[[Identity], Identity | None]
    position: Callable[[Identity], tuple[float, float] | None]
    observer_year: int
    texts: Mapping[Identity, str] = field(default_factory=lambda: _frozen({}))
    importance: Callable[[Identity], float] = field(default=lambda _: 0.0)
    coarse: Callable[[Identity, Place], bool] = field(default=lambda _row, _place: False)
    ends_after: Callable[[Event], bool] = field(default=lambda _: False)
    lasts_past: Callable[[StandardDate, Duration], bool] = field(
        default=lambda _start, _length: False)


def _date_json(date: StandardDate) -> dict[str, object]:
    value: dict[str, object] = {"year": date.year, "precision": date.precision.value}
    if date.day is not None:
        value["day"] = date.day
    return value


def _place_json(place: Place, shown: Level, context: CutContext, row: Identity
                ) -> dict[str, object] | None:
    """A place as ``shown``: a rumour's coarse cell, also for a known or detailed row
    whose place is not one players know (``context.coarse``); else true, with
    ``at`` only when that entity is exported."""
    lon, lat = place.lon, place.lat
    if (lon is None or lat is None) and place.at is not None:
        found = context.position(place.at)
        if found is not None:
            lon, lat = found
    if shown is Level.RUMOUR or context.coarse(row, place):
        return None if lon is None or lat is None else rumour_place(lon, lat)
    value: dict[str, object] = {}
    if lon is not None and lat is not None:
        value.update(lon=float(lon), lat=float(lat), cell=str(cell_of(lon, lat)))
    if place.at is not None and (at := context.exported(place.at)) is not None:
        value["at"] = str(at)
    if place.km is not None:
        value["km"] = float(place.km)
    if place.cells:
        value["cells"] = [str(cell) for cell in place.cells]
    return value or None


def _number_json(value: Value, context: CutContext) -> Value | None:
    """An effect's number in full; one that names a row is its opaque identity, or left
    out when that row is not exported."""
    if not isinstance(value, str):
        return value
    try:
        identity = Identity.parse(value)
    except ValueError:
        return value
    if identity.kind not in _ROW_KINDS:
        return value
    found = context.exported(identity)
    return None if found is None else str(found)


_ROW_KINDS = frozenset({*(kind.value for kind in EntityKind), EVENT_KIND})


def cut_entity(entity: Entity, shown: Level, context: CutContext) -> dict[str, object]:
    """An entity cut to ``shown``: identity, kind and level; its place and birth as the
    level shows them; sub-kind and tags from known; the owner's text marked for players."""
    if shown is Level.UNKNOWN:
        raise ValueError(f"{entity.id} is unknown and is not cut.")
    me = context.exported(entity.id)
    if me is None:
        raise ValueError(f"{entity.id} is not exported.")
    value: dict[str, object] = {"id": str(me), "kind": entity.kind.value, "level": shown.word,
                                "born": _date_json(shown_date(entity.born, shown,
                                                              context.observer_year))}
    where = _place_json(entity.where, shown, context, entity.id)
    if where is not None:
        value["where"] = where
    if shown >= Level.KNOWN:
        sub_kind = entity.attrs.get("sub_kind")
        if isinstance(sub_kind, str):
            value["sub_kind"] = sub_kind
        if entity.tags:
            value["tags"] = list(entity.tags)
        if entity.id in context.texts:
            value["text"] = context.texts[entity.id]
    return value


def cut_scenario_row(identity: Identity, shown: Level, context: CutContext) -> dict[str, object]:
    """A row of the scenario with no row in the record (a people, a race, a deity): its
    identity, kind and level, and the owner's text marked for players from known."""
    me = context.exported(identity)
    if shown is Level.UNKNOWN or me is None:
        raise ValueError(f"{identity} is not exported.")
    value: dict[str, object] = {"id": str(me), "kind": identity.kind, "level": shown.word}
    if shown >= Level.KNOWN and identity in context.texts:
        value["text"] = context.texts[identity]
    return value


LENGTH_NUMBERS: Mapping[str, DurationUnit] = _frozen({
    "years": DurationUnit.YEARS, "days": DurationUnit.DAYS})
"""An effect's numbers that are lengths from the event's start: shown only when they end
by the date, so an effect tells no more of the future than its event does."""


def _effect_json(effect: Effect, shown: Level, context: CutContext, row: Identity,
                 start: StandardDate) -> dict[str, object]:
    value: dict[str, object] = {"lever": effect.lever.value}
    if isinstance(effect.target, Identity):
        target = context.exported(effect.target)
        if target is not None:
            value["target"] = str(target)
    elif shown is Level.DETAILED:
        place = _place_json(effect.target, shown, context, row)
        if place is not None:
            value["target"] = place
    if shown is Level.DETAILED:
        for name, number in effect.numbers.items():
            unit = LENGTH_NUMBERS.get(name)
            if unit is not None and isinstance(number, int) and not isinstance(number, bool) \
                    and number >= 1 and context.lasts_past(start, Duration(number, unit)):
                continue  # a length past the date is the future
            found = _number_json(number, context)
            if found is not None:
                value[name] = found
    return value


def cut_event(event: Event, shown: Level, context: CutContext) -> dict[str, object]:
    """An event cut to ``shown`` (see the table of LW-G1): a rumour names its most
    important exported participant; known names every participant, a role without an
    identity for one not exported, and its levers with exported targets; detailed adds
    its length (or that it is still under way at the date), causes, the event it
    refines and its effects in full. The kind of one under way does not tell how it ends."""
    if shown is Level.UNKNOWN:
        raise ValueError(f"{event.id} is unknown and is not cut.")
    me = context.exported(event.id)
    if me is None:
        raise ValueError(f"{event.id} is not exported.")
    running = context.ends_after(event)
    kind = OUTCOMES.get(event.kind, event.kind) if running else event.kind
    value: dict[str, object] = {"id": str(me), "kind": kind.value, "level": shown.word,
                                "start": _date_json(shown_date(event.start, shown,
                                                               context.observer_year))}
    where = _place_json(event.where, shown, context, event.id)
    if where is not None:
        value["where"] = where
    who: list[dict[str, object]] = []
    if shown is Level.RUMOUR:
        first = rumoured_participant(event, context)
        if first is not None:
            who.append({"id": str(context.exported(first.id)), "role": first.role})
    else:
        for participant in event.who:
            found = context.exported(participant.id)
            who.append({"role": participant.role} if found is None
                       else {"id": str(found), "role": participant.role})
    value["who"] = who
    if shown >= Level.KNOWN:
        value["effects"] = [_effect_json(effect, shown, context, event.id, event.start)
                            for effect in event.effects]
        if event.id in context.texts:
            value["text"] = context.texts[event.id]
    if shown is Level.DETAILED:
        if running:  # its end is not shown
            value["under_way"] = True
        elif event.lasts is not None:
            value["lasts"] = {event.lasts.unit.value: event.lasts.amount}
        value["caused_by"] = [str(found) for cause in event.caused_by
                              if (found := context.exported(cause)) is not None]
        part_of = None if event.part_of is None else context.exported(event.part_of)
        value["part_of"] = None if part_of is None else str(part_of)
    return value


def rumoured_participant(event: Event, context: CutContext) -> Participant | None:
    """The participant a rumour of an event names: its most important exported one, the
    first of equals."""
    exported = [(context.importance(p.id), n, p) for n, p in enumerate(event.who)
                if context.exported(p.id) is not None]
    if not exported:
        return None
    return max(exported, key=lambda item: (item[0], -item[1]))[2]


def cut_fact(fact: Fact, shown: Level, context: CutContext) -> dict[str, object]:
    """A fact cut to ``shown``: its date as the level shows it and the event that set it
    at detailed, when that event is exported."""
    subject = context.exported(fact.s)
    target = None if fact.o is None else context.exported(fact.o)
    if shown is Level.UNKNOWN or subject is None or (fact.o is not None and target is None):
        raise ValueError(f"A fact on {fact.s} {fact.p} is not exported.")
    value: dict[str, object] = {"op": fact.op.value, "s": str(subject), "p": fact.p.value,
                                "at": _date_json(shown_date(fact.at, shown,
                                                            context.observer_year)),
                                "level": shown.word}
    if target is not None:
        value["o"] = str(target)
    else:
        value["v"] = fact.v
    if shown is Level.DETAILED and fact.by is not None \
            and (by := context.exported(fact.by)) is not None:
        value["by"] = str(by)
    return value


# Ages


def event_end(event: Event, days_per_year: int) -> StandardDate:
    """The first day after an event; an instant ends where it starts."""
    start, lasts = event.start, event.lasts
    if lasts is None:
        return start
    return date_plus(start, lasts, days_per_year)


def date_plus(start: StandardDate, lasts: Duration, days_per_year: int) -> StandardDate:
    """A date and a duration after it: the first day after an event of that length. Days
    count from the first day of a year without one, as the days an entry holds do."""
    if lasts.unit.value == "years":
        return StandardDate(start.year + lasts.amount, start.day, start.precision)
    total = (start.day or 1) - 1 + lasts.amount
    return StandardDate(start.year + total // days_per_year, total % days_per_year + 1,
                        Precision.DAY)


def years_between(earlier: StandardDate, later: StandardDate, days_per_year: int) -> float:
    """Years from one date to a later one, counting days where both have them; never
    negative."""
    years = later.year - earlier.year
    if earlier.day is not None and later.day is not None:
        years += (later.day - earlier.day) / days_per_year
    return max(float(years), 0.0)


def after(date: StandardDate, observer: StandardDate) -> bool:
    """Whether a row dated ``date`` lies after the observer's date: a later year, or the
    same year on a later day when both have days."""
    if date.year != observer.year:
        return date.year > observer.year
    return date.day is not None and observer.day is not None and date.day > observer.day


def named_by(row: Entity | Event | Fact) -> frozenset[Identity]:
    """The identities a row names: itself, its participants, subject and object, the
    targets of its effects and its ``at``."""
    match row:
        case Entity():
            found = {row.id}
            if row.where.at is not None:
                found.add(row.where.at)
        case Event():
            found = {row.id, *(p.id for p in row.who)}
            for effect in row.effects:
                if isinstance(effect.target, Identity):
                    found.add(effect.target)
                elif effect.target.at is not None:
                    found.add(effect.target.at)
            if row.where.at is not None:
                found.add(row.where.at)
        case Fact():
            found = {row.s} if row.o is None else {row.s, row.o}
    return frozenset(found)


def holds_at(facts: Sequence[Fact], date: StandardDate) -> list[Fact]:
    """The ``set`` facts that hold at a date, of facts dated up to it in file order."""
    held: dict[tuple[Identity, Predicate], dict[object, Fact]] = {}
    for fact in sorted((f for f in facts if not after(f.at, date)),
                       key=lambda f: f.at.sort_key()):
        key = fact.o if fact.o is not None else fact.v
        now = held.setdefault((fact.s, fact.p), {})
        if fact.op is FactOp.SET:
            if fact.p.single:
                now.clear()
            now[key] = fact
        else:
            now.pop(key, None)
    return [fact for now in held.values() for fact in now.values()]


LEVERS_OF_KNOWLEDGE = Lever.KNOWLEDGE
