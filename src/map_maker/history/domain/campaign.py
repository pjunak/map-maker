"""A campaign: a game played on a history build from a first day on (ADR-0173; LW-G0).

A campaign names its build and keeps three things of its own: the present, which moves by
days, where the party is and what its people know the world by (its homes, and its people,
faith, kingdom and orders where they differ from the homes'). It may name a folder of cards it
shares with others. It changes nothing in the build. Every date of a campaign is known to the day.
"""

from dataclasses import dataclass

from map_maker.history.domain.dates import StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.knowledge import parse_secret
from map_maker.history.domain.record import EntityKind
from map_maker.history.domain.selectors import Point


def _of_kind(what: str, identity: Identity, kind: EntityKind) -> None:
    if identity.kind != kind:
        raise ValueError(f"{what} is a {kind.value}, not {identity}.")


@dataclass(frozen=True)
class Party:
    """What sets the party apart from the people of its homes; None: as they are."""

    people: Identity | None = None
    faith: Identity | None = None
    kingdom: Identity | None = None
    orders: tuple[Identity, ...] = ()

    def __post_init__(self) -> None:
        for identity, kind in ((self.people, EntityKind.PEOPLE), (self.faith, EntityKind.FAITH),
                               (self.kingdom, EntityKind.KINGDOM),
                               *((order, EntityKind.ORDER) for order in self.orders)):
            if identity is not None:
                _of_kind(f"The party's {kind.value}", identity, kind)

    @property
    def named(self) -> tuple[Identity, ...]:
        return tuple(i for i in (self.people, self.faith, self.kingdom, *self.orders)
                     if i is not None)


@dataclass(frozen=True)
class Campaign:
    """A campaign's own state: the build by its path from the campaign's folder and its
    hash, the day it began, the present, the town or position the party is at, its home
    towns, the party, the secret of the players' opaque keys, in hexadecimal, and the folder of
    the owner's cards by its path from the campaign's; None: ``cards`` in it, if there is one."""

    build: str
    build_sha256: str
    began: StandardDate
    present: StandardDate
    place: Identity | Point
    home: tuple[Identity, ...]
    party: Party
    secret: str
    cards: str | None = None

    def __post_init__(self) -> None:
        for date in (self.began, self.present):
            if date.day is None:
                raise ValueError(f"A campaign's date has a day: {date.year}/81.")
        if self.present < self.began:
            raise ValueError("The present of a campaign is no earlier than the day it began.")
        if isinstance(self.place, Identity):
            _of_kind("The party's place", self.place, EntityKind.TOWN)
        if not self.home:
            raise ValueError("A campaign needs a home town.")
        for home in self.home:
            _of_kind("A home", home, EntityKind.TOWN)
        parse_secret(self.secret)
        if self.cards == "":
            raise ValueError("The folder of a campaign's cards needs a path.")
