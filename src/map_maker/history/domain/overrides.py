"""Overrides: settings and traits set for a scope and a period (ADR-0159).

An override replaces the value of settings (named in capitals) or traits (in lower
case) in its scope from its first year until, not including, its last. Where several
overrides set one name for a place, the narrower scope wins, then the later entry.
Scopes from broad to narrow: the world, a faith, a people, a kingdom, a region, a
circle; of two circles the smaller is narrower. A rate overridden to 0 forbids.
"""

from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from math import isfinite
from types import MappingProxyType
from typing import cast

from map_maker.history.domain.ids import Cell, Identity, cell_of
from map_maker.history.domain.record import EntityKind
from map_maker.history.domain.selectors import Point, Selector, central_angle
from map_maker.history.domain.settings import (
    SETTINGS,
    TRAITS,
    Settings,
    SettingValue,
    check,
    check_trait,
)


class ScopeKind(StrEnum):
    """Kinds of scope, from broad to narrow."""

    WORLD = "world"
    FAITH = "faith"
    PEOPLE = "people"
    KINGDOM = "kingdom"
    REGION = "region"
    CIRCLE = "circle"


_RANK = {kind: rank for rank, kind in enumerate(ScopeKind)}
_TARGET_KIND = {
    ScopeKind.FAITH: EntityKind.FAITH, ScopeKind.PEOPLE: EntityKind.PEOPLE,
    ScopeKind.KINGDOM: EntityKind.KINGDOM, ScopeKind.REGION: EntityKind.REGION,
}


@dataclass(frozen=True)
class Circle:
    centre: Point
    km: float

    def __post_init__(self) -> None:
        if not (isfinite(self.km) and self.km > 0):
            raise ValueError(f"A circle's radius must be positive, not {self.km} km.")


@dataclass(frozen=True)
class Area:
    """The land of a region: a circle or a list of world-fixed cells."""

    circle: Circle | None = None
    cells: tuple[Cell, ...] = ()

    def __post_init__(self) -> None:
        if (self.circle is None) == (not self.cells):
            raise ValueError("A region's area is a circle or a list of cells.")

    def holds(self, place: Point, radius_km: float) -> bool:
        if self.circle is not None:
            return radius_km * central_angle(place, self.circle.centre) <= self.circle.km
        levels = {cell.level for cell in self.cells}
        return any(cell_of(place.lon, place.lat, level) in self.cells for level in levels)


@dataclass(frozen=True)
class Scope:
    """Where an override holds: the world, a circle, a region entity, a people, a faith,
    or a kingdom by identity or by a selector."""

    kind: ScopeKind
    circle: Circle | None = None
    target: Identity | None = None
    selector: Selector | None = None

    def __post_init__(self) -> None:
        wants_target = self.kind in _TARGET_KIND
        if (self.circle is not None) != (self.kind is ScopeKind.CIRCLE):
            raise ValueError("A circle scope, and only it, has a circle.")
        if self.selector is not None and self.kind is not ScopeKind.KINGDOM:
            raise ValueError("Only a kingdom scope may name a selector.")
        if wants_target and (self.target is None) == (self.selector is None):
            if self.kind is ScopeKind.KINGDOM:
                raise ValueError("A kingdom scope names one kingdom or one selector.")
            raise ValueError(f"A {self.kind} scope names one {self.kind}.")
        if not wants_target and self.target is not None:
            raise ValueError(f"A {self.kind} scope names no entity.")
        if self.target is not None and self.target.kind != _TARGET_KIND[self.kind]:
            raise ValueError(f"A {self.kind} scope names a {self.kind}, not {self.target}.")


WORLD = Scope(ScopeKind.WORLD)


@dataclass(frozen=True)
class Override:
    """``values`` for ``scope`` from the year ``start`` until, not including, ``until``;
    either may be left open."""

    values: Mapping[str, SettingValue]
    scope: Scope = WORLD
    start: int | None = None
    until: int | None = None
    note: str = ""

    def __post_init__(self) -> None:
        if not self.values:
            raise ValueError("An override sets at least one setting or trait.")
        checked = {name: check(name, value) if name in SETTINGS else check_trait(name, value)
                   for name, value in self.values.items()}
        object.__setattr__(self, "values", MappingProxyType(dict(sorted(checked.items()))))
        if self.start is not None and self.until is not None and self.start >= self.until:
            raise ValueError(f"An override's period must not be empty: from {self.start} "
                             f"until {self.until}.")

    def active(self, year: int) -> bool:
        return ((self.start is None or self.start <= year)
                and (self.until is None or year < self.until))


@dataclass(frozen=True)
class Local:
    """Settings resolved for each of a rule's kingdoms (or provinces) in a century, for
    the settings a scoped override sets then; a rule reads every other setting from its
    century's settings."""

    values: Mapping[str, tuple[SettingValue, ...]]

    def number(self, name: str, index: int, default: float) -> float:
        value = self.values.get(name)
        return default if value is None else float(cast(float, value[index]))

    def flag(self, name: str, index: int, default: bool) -> bool:
        value = self.values.get(name)
        return default if value is None else bool(value[index])

    def band(self, name: str, index: int, default: tuple[float, float]) -> tuple[float, float]:
        value = self.values.get(name)
        if value is None:
            return default
        low, high = cast(tuple[float, float], value[index])
        return float(low), float(high)

    def any_above(self, name: str, least: float) -> bool:
        """Whether some kingdom has the setting ``name`` above ``least``."""
        value = self.values.get(name)
        return value is not None and any(float(cast(float, v)) > least for v in value)


def scope_key(scope: Scope, number: int) -> tuple[int, float, int]:
    """How an override ranks where it holds: the narrower scope first (of two circles the
    smaller), then the later entry."""
    return (_RANK[scope.kind], -scope.circle.km if scope.circle else 0.0, number)


@dataclass(frozen=True)
class Decision:
    """A setting resolved at a place: its value, the override that gave it (None: none
    held there), and every other override that held there and lost, each with whether it
    lost by its scope (else by its place in the list)."""

    value: SettingValue
    winner: int | None = None
    lost: tuple[tuple[int, bool], ...] = ()


@dataclass(frozen=True)
class Resolver:
    """The value of a setting or trait at a place, for a kingdom, people and faith, in a
    year.

    ``traits`` holds each people's traits (its race's with its own in their place); a
    trait not given is 1.0. ``regions`` holds the area of each region entity.
    ``kingdoms`` holds, by the override's position in ``overrides``, the kingdom its
    selector found at the override's date; resolving an active selector scope that has
    none is an error.
    """

    settings: Settings
    overrides: tuple[Override, ...]
    radius_km: float
    traits: Mapping[Identity, Mapping[str, float]] = field(default_factory=lambda: {})
    regions: Mapping[Identity, Area] = field(default_factory=lambda: {})
    kingdoms: Mapping[int, Identity] = field(default_factory=lambda: {})

    def __post_init__(self) -> None:
        if not (isfinite(self.radius_km) and self.radius_km > 0):
            raise ValueError(f"The planet's radius must be positive, not {self.radius_km} km.")
        for number, override in enumerate(self.overrides):
            region = override.scope.target
            if override.scope.kind is ScopeKind.REGION and region not in self.regions:
                raise ValueError(f"Override {number} names {region}, which has no area.")

    def resolve(
        self,
        setting: str,
        place: Point | None,
        kingdom: Identity | None,
        people: Identity | None,
        year: int,
        faith: Identity | None = None,
    ) -> SettingValue:
        """The value of ``setting`` (a setting's or a trait's name) there and then."""
        return self.decide(setting, place, kingdom, people, year, faith).value

    def decide(
        self,
        setting: str,
        place: Point | None,
        kingdom: Identity | None,
        people: Identity | None,
        year: int,
        faith: Identity | None = None,
    ) -> Decision:
        """The value of ``setting`` there and then, with the override that gave it and
        every other that holds there and sets it, each lost to the winner by its scope or
        by its place in the list."""
        if setting in SETTINGS:
            value: SettingValue = self.settings.value(setting)
        elif setting in TRAITS:
            value = 1.0 if people is None else self.traits.get(people, {}).get(setting, 1.0)
        else:
            raise ValueError(f"{setting!r} is neither a setting nor a trait.")
        held: list[tuple[tuple[int, float, int], int]] = []
        for number, override in enumerate(self.overrides):
            if setting not in override.values or not override.active(year):
                continue
            if not self._holds(number, override.scope, place, kingdom, people, faith):
                continue
            held.append((scope_key(override.scope, number), number))
        if not held:
            return Decision(value)
        best_key, winner = max(held)
        lost = tuple((number, key[:2] != best_key[:2]) for key, number in held
                     if number != winner)
        return Decision(self.overrides[winner].values[setting], winner, lost)

    def _holds(
        self,
        number: int,
        scope: Scope,
        place: Point | None,
        kingdom: Identity | None,
        people: Identity | None,
        faith: Identity | None,
    ) -> bool:
        match scope.kind:
            case ScopeKind.WORLD:
                return True
            case ScopeKind.CIRCLE:
                circle = scope.circle
                assert circle is not None
                return place is not None and Area(circle).holds(place, self.radius_km)
            case ScopeKind.REGION:
                assert scope.target is not None
                return place is not None and self.regions[scope.target].holds(
                    place, self.radius_km)
            case ScopeKind.PEOPLE:
                return people is not None and people == scope.target
            case ScopeKind.FAITH:
                return faith is not None and faith == scope.target
            case ScopeKind.KINGDOM:
                if kingdom is None:
                    return False
                if scope.target is not None:
                    return kingdom == scope.target
                if number not in self.kingdoms:
                    raise ValueError(f"Override {number} needs the kingdom its selector found.")
                return kingdom == self.kingdoms[number]

