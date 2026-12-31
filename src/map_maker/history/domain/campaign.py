"""A campaign: a game played on a history build from a first day on (ADR-0173; LW-G0).

A campaign names its build and keeps three things of its own: the present, which moves by
days, where the party is and has been and what its people know the world by (its homes, and its
people, faith, kingdom and orders where they differ from the homes'). It may name a folder of
cards it shares with others. It changes nothing in the build. Every date of a campaign is known to
the day.
"""

from dataclasses import dataclass, replace

from map_maker.history.domain.dates import StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.knowledge import parse_secret
from map_maker.history.domain.record import EntityKind
from map_maker.history.domain.selectors import Point
from map_maker.history.domain.text import short_date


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
class Stay:
    """A town or position the party was at from a day to a day; ``until`` None: it still is."""

    place: Identity | Point
    since: StandardDate
    until: StandardDate | None = None

    def __post_init__(self) -> None:
        if isinstance(self.place, Identity):
            _of_kind("The party's place", self.place, EntityKind.TOWN)
        if self.since.day is None or (self.until is not None and self.until.day is None):
            raise ValueError("The party comes to a place and leaves it on a day.")
        if self.until is not None and self.until < self.since:
            raise ValueError(f"The party left a place on {short_date(self.until)}, before it "
                             f"came there on {short_date(self.since)}.")


@dataclass(frozen=True)
class Campaign:
    """A campaign's own state: the build by its path from the campaign's folder and its
    hash, the day it began, the present, the town or position the party is at, its home
    towns, the party, the secret of the players' opaque keys, in hexadecimal, and the folder of
    the owner's cards by its path from the campaign's; None: ``cards`` in it, if there is one.
    ``since`` is the day the party came to its place, None: the day the campaign began, and
    ``been`` are the places it was at before."""

    build: str
    build_sha256: str
    began: StandardDate
    present: StandardDate
    place: Identity | Point
    home: tuple[Identity, ...]
    party: Party
    secret: str
    cards: str | None = None
    since: StandardDate | None = None
    been: tuple[Stay, ...] = ()

    def __post_init__(self) -> None:
        for date in (self.began, self.present):
            if date.day is None:
                raise ValueError(f"A campaign's date has a day: {date.year}/81.")
        if self.present < self.began:
            raise ValueError("The present of a campaign is no earlier than the day it began.")
        first, *others = self._stays()
        if first.since != self.began:
            raise ValueError("The party was at its first place since the day the campaign began, "
                             f"{short_date(self.began)}, not since {short_date(first.since)}.")
        before = first.until
        for stay in others:
            if before is None or stay.since < before:
                raise ValueError(f"The party came to a place on {short_date(stay.since)}, before "
                                 "it left the last one.")
            before = stay.until
        if not self.home:
            raise ValueError("A campaign needs a home town.")
        for home in self.home:
            _of_kind("A home", home, EntityKind.TOWN)
        parse_secret(self.secret)
        if self.cards == "":
            raise ValueError("The folder of a campaign's cards needs a path.")

    def _stays(self) -> tuple[Stay, ...]:
        return *self.been, Stay(self.place, self.since or self.began)

    @property
    def stays(self) -> tuple[Stay, ...]:
        """Where the party has been up to the present, in order. When the present was put back
        by hand, what lies after it does not count, and a stay it lies in goes on."""
        return tuple(replace(stay, until=None) if stay.until is not None
                     and stay.until > self.present else stay
                     for stay in self._stays() if stay.since <= self.present)

    def on(self, day: StandardDate) -> Campaign:
        """This campaign as it was on a day since it began: the party is at the last place it had
        come to by then."""
        early = replace(self, present=day)
        *been, now = early.stays
        return early._with(been, replace(now, until=None))

    def moved(self, place: Identity | Point, left: StandardDate | None = None) -> Campaign:
        """This campaign with the party at another place from the present on. It left the last
        one on the day ``left``, or at the present unless given. What was said of its place on the
        same day is put right: a place it was at for no day does not count."""
        *been, now = self.stays
        if now.until is not None:  # it was on its way at a present that was put back
            been.append(now)
        elif now.since == self.present:
            if been and been[-1].place == place and left is None:
                now = replace(been.pop(), until=None)
                return self._with(been, now)
        elif now.place == place:
            if left is not None:
                raise ValueError(f"The party has been there since {short_date(now.since)}, so it "
                                 "left no place for it.")
            return self._with(been, now)
        else:
            been.append(now)
        if been:
            last = been.pop()
            until = left or last.until or self.present
            if not last.since <= until <= self.present:
                raise ValueError(f"The party was at its last place from {short_date(last.since)} "
                                 f"on, so it did not leave it on {short_date(until)}; the present "
                                 f"is {short_date(self.present)}.")
            been.append(replace(last, until=until))
        elif left is not None:
            raise ValueError("The party has not left a place yet.")
        return self._with(been, Stay(place, self.present))

    def _with(self, been: list[Stay], now: Stay) -> Campaign:
        return replace(self, place=now.place, been=tuple(been),
                       since=now.since if been or now.since != self.began else None)
