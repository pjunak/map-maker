"""A read-only view of a generated history, century by century, holding what the figures read.

The figures to keep (``figures.py``) are worked out from this view alone, so a history
from the research prototype (``prototype_history.py``) and a product history build can
be held to the same figures. A reader fills one ``Century`` per century, in order of
year, with the state at the end of that century and what happened during it.

Towns are known by their place: a town on the same place in two centuries is the same
town. Kingdoms are indexed afresh in every century; an index means nothing outside its
own century.
"""

from dataclasses import dataclass
from itertools import pairwise

import numpy as np
from numpy.typing import NDArray

Ints = NDArray[np.int64]
Floats = NDArray[np.float64]
Flags = NDArray[np.bool_]


@dataclass(frozen=True)
class Century:
    """One century of a history: the state at its last year and what happened in it."""

    year: int
    """The last year of the century: 3000 for the years 2901 to 3000."""

    town_place: Ints
    """Per town: its place, an index into ``HistoryView.place_xyz_km``."""
    town_people: Floats
    """Per town: people living in it at the end of the century."""
    town_capital: Flags
    """Per town: it holds the court of a kingdom at the end of the century."""
    town_plundered: Flags
    """Per town: plundered during the century by any cause (an army, a raid, unrest), or
    sacked as a capital."""
    town_kingdom: Ints
    """Per town: index of the kingdom over it at the end of the century; -1 none."""

    kingdom_people: Floats
    """Per kingdom: people living in its land at the end of the century."""
    kingdom_crown: Ints
    """Per kingdom: index of the kingdom at the head of its bloc: its overlord, or itself
    when it has none. The crown over a town is that kingdom with all its clients."""
    kingdom_creed: Ints
    """Per kingdom: the faith of its court, 1 and up; 0 the old ways."""
    kingdom_league: Ints
    """Per kingdom: the league of small kingdoms it belongs to; -1 none. League numbers,
    like kingdom indices, hold within the century only."""

    people: float
    """People in the whole world at the end of the century."""
    raids: int
    """Raids made during the century."""
    unions_standing: int
    """Unions of kingdoms standing at the end of the century."""
    unions_broken: int
    """Unions that broke up during the century."""
    provinces_risen: int
    """Provinces of a union that rose during the century."""
    provinces_freed: int
    """Of those, provinces that broke away."""

    def __post_init__(self) -> None:
        towns = len(self.town_place)
        for name in ("town_people", "town_capital", "town_plundered", "town_kingdom"):
            if len(getattr(self, name)) != towns:
                raise ValueError(f"{self.year}: {name} has not one entry per town")
        kingdoms = len(self.kingdom_people)
        for name in ("kingdom_crown", "kingdom_creed", "kingdom_league"):
            if len(getattr(self, name)) != kingdoms:
                raise ValueError(f"{self.year}: {name} has not one entry per kingdom")
        if len(np.unique(self.town_place)) != towns:
            raise ValueError(f"{self.year}: two towns on one place")
        if towns and (self.town_kingdom.min() < -1 or self.town_kingdom.max() >= kingdoms):
            raise ValueError(f"{self.year}: a town under a kingdom that does not exist")
        if kingdoms and (self.kingdom_crown.min() < 0 or self.kingdom_crown.max() >= kingdoms):
            raise ValueError(f"{self.year}: a crown that is no kingdom")


@dataclass(frozen=True)
class HistoryView:
    """A whole history: where its towns stand and every century in order."""

    radius_km: float
    """Radius of the planet."""
    place_xyz_km: Floats
    """Per place a town stands on in any century: its position, shape (places, 3), in km
    from the planet's centre."""
    centuries: tuple[Century, ...]
    """Every century of the history, in order of year."""

    def __post_init__(self) -> None:
        if not self.centuries:
            raise ValueError("a history without centuries")
        years = [century.year for century in self.centuries]
        if any(b <= a for a, b in pairwise(years)):
            raise ValueError("centuries out of order")
        places = len(self.place_xyz_km)
        for century in self.centuries:
            if len(century.town_place) and (
                century.town_place.min() < 0 or century.town_place.max() >= places
            ):
                raise ValueError(f"{century.year}: a town on a place that does not exist")
