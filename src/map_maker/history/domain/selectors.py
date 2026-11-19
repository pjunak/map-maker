"""Selectors: participants named by place or role instead of identity (ADR-0159).

Nobody knows before a build which kingdom holds a place in a given year, so an
authored entry may name a participant by a selector. Resolving one reads the
kingdom arrays of the snapshot at the entry's date; a selector that finds nothing
stops the build.
"""

import re
from collections.abc import Mapping
from dataclasses import dataclass
from math import asin, cos, isfinite, radians, sin, sqrt

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain.ids import Identity
from map_maker.history.domain.record import EntityKind

KINGDOM = EntityKind.KINGDOM.value
_NAME = re.compile(r"[a-z][a-z0-9_]*", re.ASCII)


@dataclass(frozen=True)
class Point:
    """A position on the planet's sphere, in degrees."""

    lon: float
    lat: float

    def __post_init__(self) -> None:
        if not (isfinite(self.lon) and isfinite(self.lat)
                and -180 <= self.lon <= 180 and -90 <= self.lat <= 90):
            raise ValueError(f"Position ({self.lon}, {self.lat}) is not a longitude and latitude.")

    def unit(self) -> tuple[float, float, float]:
        phi, lam = radians(self.lat), radians(self.lon)
        return cos(phi) * cos(lam), cos(phi) * sin(lam), sin(phi)


def central_angle(a: Point, b: Point) -> float:
    """The angle between two positions at the planet's centre, in radians."""
    phi_a, phi_b = radians(a.lat), radians(b.lat)
    half = sin((phi_b - phi_a) / 2) ** 2
    half += cos(phi_a) * cos(phi_b) * sin(radians(b.lon - a.lon) / 2) ** 2
    return 2 * asin(min(1.0, sqrt(half)))


type Spot = Point | Identity
"""A place a selector starts from: a position, or the place of an entity."""


@dataclass(frozen=True)
class Holds:
    """The kingdom that holds the place at the entry's date."""

    place: Spot


@dataclass(frozen=True)
class CrownOver:
    """The head of the bloc of the kingdom that holds the place: its overlord, or itself."""

    place: Spot


@dataclass(frozen=True)
class StrongestNeighbourOf:
    """The neighbour of a kingdom with the most people."""

    of: Selector | Identity


@dataclass(frozen=True)
class CapitalOf:
    """The capital of a kingdom."""

    of: Selector | Identity


@dataclass(frozen=True)
class HouseOf:
    """The ruling house of a kingdom."""

    of: Selector | Identity


@dataclass(frozen=True)
class Nearest:
    """The entity of a kind nearest to a place, other than the place's own entity."""

    kind: EntityKind
    to: Spot


@dataclass(frozen=True)
class Role:
    """The participant of the same event that has this role."""

    name: str

    def __post_init__(self) -> None:
        if _NAME.fullmatch(self.name) is None:
            raise ValueError(f"Role {self.name!r} must be lower-case letters, digits and "
                             "underscores.")


type Selector = Holds | CrownOver | StrongestNeighbourOf | CapitalOf | HouseOf | Nearest | Role


def roles_read(selector: Selector | Identity) -> frozenset[str]:
    """The roles of the same event a selector reads."""
    match selector:
        case Role(name):
            return frozenset({name})
        case StrongestNeighbourOf(of) | CapitalOf(of) | HouseOf(of):
            return roles_read(of)
        case _:
            return frozenset()


class SelectorError(ValueError):
    """A selector that finds nothing."""


@dataclass(frozen=True)
class KingdomArrays:
    """What resolving a selector reads from the snapshot at the entry's date.

    ``node_xyz`` are the unit vectors of the mesh nodes and ``node_kingdom`` the index
    of the kingdom holding each node (-1 for nobody). Per kingdom: its identity, the
    index of the head of its bloc (itself without an overlord), its people, capital,
    ruling house and the indices of its neighbours. ``places`` holds the positions of
    the entities that stand at the date.
    """

    node_xyz: NDArray[np.float64]
    node_kingdom: NDArray[np.int64]
    kingdoms: tuple[Identity, ...]
    crown: NDArray[np.int64]
    people: NDArray[np.float64]
    capital: tuple[Identity | None, ...]
    house: tuple[Identity | None, ...]
    neighbours: tuple[tuple[int, ...], ...]
    places: Mapping[Identity, Point]

    def __post_init__(self) -> None:
        nodes, count = len(self.node_xyz), len(self.kingdoms)
        if self.node_xyz.shape != (nodes, 3) or self.node_kingdom.shape != (nodes,):
            raise ValueError("Kingdom arrays need a position and a kingdom for every node.")
        if any(len(column) != count for column in (
                self.crown, self.people, self.capital, self.house, self.neighbours)):
            raise ValueError("Kingdom arrays need every column for every kingdom.")
        if nodes and not -1 <= int(self.node_kingdom.min()) <= int(self.node_kingdom.max()) < count:
            raise ValueError("A node names a kingdom that does not exist.")
        if any(k.kind != KINGDOM for k in self.kingdoms):
            raise ValueError("Every kingdom of the arrays needs an identity of kind 'kingdom'.")

    def index(self, kingdom: Identity) -> int:
        try:
            return self.kingdoms.index(kingdom)
        except ValueError:
            raise SelectorError(f"{kingdom} is not a kingdom at this date.") from None

    def position(self, spot: Spot) -> Point:
        if isinstance(spot, Point):
            return spot
        try:
            return self.places[spot]
        except KeyError:
            raise SelectorError(f"{spot} has no place at this date.") from None

    def holder(self, spot: Spot) -> int:
        """The index of the kingdom that holds the mesh node nearest to the place."""
        if not len(self.node_xyz):
            raise SelectorError("The snapshot has no mesh nodes.")
        node = int(np.argmax(self.node_xyz @ np.asarray(self.position(spot).unit())))
        kingdom = int(self.node_kingdom[node])
        if kingdom < 0:
            raise SelectorError(f"Nobody holds {_spot_text(spot)}.")
        return kingdom


def _spot_text(spot: Spot) -> str:
    return f"({spot.lon}, {spot.lat})" if isinstance(spot, Point) else str(spot)


def select(
    selector: Selector | Identity, arrays: KingdomArrays, roles: Mapping[str, Identity]
) -> Identity:
    """The identity a selector names; an identity names itself."""
    match selector:
        case Identity():
            return selector
        case Holds(place):
            return arrays.kingdoms[arrays.holder(place)]
        case CrownOver(place):
            return arrays.kingdoms[int(arrays.crown[arrays.holder(place)])]
        case StrongestNeighbourOf(of):
            kingdom = arrays.index(_kingdom(of, arrays, roles))
            neighbours = arrays.neighbours[kingdom]
            if not neighbours:
                raise SelectorError(f"{arrays.kingdoms[kingdom]} has no neighbour.")
            best = min(neighbours, key=lambda k: (-float(arrays.people[k]),
                                                  str(arrays.kingdoms[k])))
            return arrays.kingdoms[best]
        case CapitalOf(of):
            kingdom = arrays.index(_kingdom(of, arrays, roles))
            capital = arrays.capital[kingdom]
            if capital is None:
                raise SelectorError(f"{arrays.kingdoms[kingdom]} has no capital.")
            return capital
        case HouseOf(of):
            kingdom = arrays.index(_kingdom(of, arrays, roles))
            house = arrays.house[kingdom]
            if house is None:
                raise SelectorError(f"{arrays.kingdoms[kingdom]} has no ruling house.")
            return house
        case Nearest(kind, to):
            centre = arrays.position(to)
            found = [(central_angle(centre, point), str(entity), entity)
                     for entity, point in arrays.places.items()
                     if entity.kind == kind.value and entity != to]
            if not found:
                raise SelectorError(f"No {kind.value} stands at this date.")
            return min(found)[2]
        case Role(name):
            try:
                return roles[name]
            except KeyError:
                raise SelectorError(f"No participant has the role {name!r}.") from None


def _kingdom(
    of: Selector | Identity, arrays: KingdomArrays, roles: Mapping[str, Identity]
) -> Identity:
    found = select(of, arrays, roles)
    if found.kind != KINGDOM:
        raise SelectorError(f"{found} is not a kingdom.")
    return found

