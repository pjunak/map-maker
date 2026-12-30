"""What holds in the world of a campaign at its present (LW-G0), from the rows the campaign
gives (``forecast.cut``)."""

from collections.abc import Callable, Mapping, Sequence
from copy import copy
from dataclasses import replace
from math import acos

from map_maker.history.domain.calendars import LocalCalendar
from map_maker.history.domain.campaign import Campaign
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.knowledge import holds_at
from map_maker.history.domain.record import EntityKind, Fact, Predicate
from map_maker.history.domain.selectors import Point
from map_maker.history.domain.text import NameToken
from map_maker.history.pipeline.names import Names
from map_maker.history.pipeline.pages import CenturyRows


class World:
    """What holds at a campaign's present.

    ``rows`` are the rows up to the present, ``names`` looks names up, ``calendars`` gives
    the local calendar of each people and kingdom that has one and ``size`` the people of
    a town (None: not known). ``here`` is the position of the party.
    """

    def __init__(self, campaign: Campaign, rows: Sequence[CenturyRows], names: Names, *,
                 calendars: Mapping[Identity, LocalCalendar], radius_km: float,
                 size: Callable[[Identity], float | None]) -> None:
        self.campaign = campaign
        self.present = campaign.present
        self.size = size
        self._names = names
        self._tokens = False
        self._calendars = calendars
        self._radius_km = radius_km
        self._facts: dict[Identity, list[Fact]] = {}
        for century in rows:
            for fact in century.facts:
                self._facts.setdefault(fact.s, []).append(fact)
        self._towns = {
            entity.id: Point(entity.where.lon, entity.where.lat)
            for century in rows for entity in century.entities
            if entity.kind is EntityKind.TOWN and entity.where.lon is not None
            and entity.where.lat is not None}
        place = campaign.place
        if isinstance(place, Identity) and place not in self._towns:
            raise self._no_town(place)
        self.here = self._towns[place] if isinstance(place, Identity) else place

    def at(self, place: Identity | Point) -> World:
        """This world as it is seen from another place."""
        if isinstance(place, Identity) and place not in self._towns:
            raise self._no_town(place)
        world = copy(self)
        world.campaign = replace(self.campaign, place=place)
        world.here = self._towns[place] if isinstance(place, Identity) else place
        return world

    def with_tokens(self) -> World:
        """This world with the token of a thing (``text.NameToken``) in place of its name, for a
        file whose names link to their pages."""
        world = copy(self)
        world._tokens = True
        return world

    def name(self, identity: Identity) -> str:
        """What the game master calls a thing at the present."""
        if self._tokens:
            return str(NameToken(identity))
        return self._names.lookup(identity, None, self.present.year)

    def known(self, identity: Identity) -> bool:
        """Whether an identity is a thing of the record or the scenario."""
        return self._names.people_of(identity) is not None

    def held(self, subject: Identity, predicate: Predicate) -> Identity | None:
        """The object of a fact that holds, of a predicate that holds one at a time."""
        found = holds_at([f for f in self._facts.get(subject, ()) if f.p is predicate],
                         self.present)
        return found[0].o if found else None

    def stands(self, town: Identity) -> bool:
        """Whether a town has begun and is not deserted."""
        states = holds_at([f for f in self._facts.get(town, ()) if f.p is Predicate.STATE],
                          self.present)
        return town in self._towns and any(f.v == "standing" for f in states)

    def check(self, town: Identity) -> None:
        """Refuse a town that does not stand."""
        if not self.stands(town):
            raise self._no_town(town)

    def _no_town(self, town: Identity) -> ValueError:
        return ValueError(f"No town {town} stands in {self.present.year}, on day "
                          f"{self.present.day}.")

    def km(self, a: Point, b: Point) -> float:
        """The distance between two positions along the ground."""
        dot = sum(p * q for p, q in zip(a.unit(), b.unit(), strict=True))
        return self._radius_km * acos(max(-1.0, min(1.0, dot)))

    def nearest_town(self, point: Point) -> tuple[Identity, float] | None:
        """The nearest standing town and its distance in km."""
        away = sorted((self.km(point, at), str(town), town) for town, at in self._towns.items())
        return next(((town, km) for km, _, town in away if self.stands(town)), None)

    def calendar(self, town: Identity) -> LocalCalendar | None:
        """The calendar people keep in a town: its kingdom's, else that of the people that
        named it."""
        for user in (self.held(town, Predicate.BELONGS_TO), self._names.people_of(town)):
            if user is not None and user in self._calendars:
                return self._calendars[user]
        return None
