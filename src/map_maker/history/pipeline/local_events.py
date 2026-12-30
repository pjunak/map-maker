# pyright: reportUnknownMemberType=false, reportUnknownArgumentType=false
"""The local events about a place, chosen and in order, for a page or a command (ADR-0174,
LW-G6): what the cards offer there and what the game master has kept of it."""

import re
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from math import inf

import numpy as np

from map_maker.history.domain.cards import SLOT, Card
from map_maker.history.domain.dates import StandardDate, date_of
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.text import short_date
from map_maker.history.pipeline.campaign_world import World
from map_maker.history.pipeline.card_words import Teller, Words, way
from map_maker.history.pipeline.kept_cards import (
    Kept,
    State,
    changed,
    find,
    hides,
    offered_nowhere,
)
from map_maker.history.pipeline.now import place_words, town_words
from map_maker.history.pipeline.offers import Offer, Offers
from map_maker.history.pipeline.places import unit

NEAR_KM = 30.0  # how far about the party the page looks
HERE_MOST, ALSO_MOST, NEAR_MOST = 4, 8, 6  # what a page takes
CARD_MOST = 20  # the nearest towns shown for one card


@dataclass(frozen=True)
class Shown:
    """An offer as a page tells it: where it is seen from the place asked about, its last
    day, which stop of a round it is, and whether the game master has pinned it and its last
    day has passed since."""

    card: str
    about: tuple[str, ...]
    town: str
    town_id: Identity
    km: float
    way: str
    start: str
    end: str
    stop: tuple[int, int] | None
    words: Words
    pinned: bool = False
    over: bool = False

    @property
    def first_sentence(self) -> str:
        return re.split(r"(?<=[.?!]) ", self.words.scene)[0]


@dataclass(frozen=True)
class Waiting:
    """A card that waits for a place: its title without the names it takes there, None when no
    file holds the card any more, and the nearest town it fits, with its distance and
    direction."""

    card: str
    title: str | None
    nearest: tuple[str, float, str] | None


@dataclass(frozen=True)
class LocalEvents:
    """What goes on about a place: in its town, what else would fit there, within ``km``
    round it, and the stops of rounds still to come. ``more`` offers in the town and ``far``
    ones round it are left out. What is pinned comes first in the town, stands in
    ``elsewhere`` for other towns, and is never left out; ``waiting`` are cards that were
    pinned without a place."""

    title: str
    about: str
    km: float
    here: tuple[Shown, ...]
    more: int
    also: tuple[tuple[str, str], ...]  # title and identity of the card
    near: tuple[Shown, ...]
    far: int
    coming: tuple[Shown, ...]
    elsewhere: tuple[Shown, ...] = ()
    waiting: tuple[Waiting, ...] = ()


@dataclass(frozen=True)
class CardShown:
    """One card: the share and the number of the standing towns it fits, how many have it
    now, and the nearest of them."""

    card: str
    fits: int
    towns: int
    offers: int
    nearest: tuple[Shown, ...]


def day_words(date: StandardDate, now: StandardDate) -> str:
    """A day, with its year when that is another than the present's."""
    return f"day {date.day}" + ("" if date.year == now.year else f" of {date.year}")


class Local:
    """The offers as they are seen from the place of a campaign."""

    def __init__(self, world: World, offers: Offers, teller: Teller) -> None:
        self.world, self.offers, self.places = world, offers, offers.places
        self.teller = teller
        self._spot = unit(world.here.lon, world.here.lat)
        place = world.campaign.place
        self._town: int | None = None  # none in the wilds, or where nobody lives any more
        if isinstance(place, Identity) and world.stands(place):
            self._town = self.places.town_index.get(place)

    def shown(self, offer: Offer) -> Shown | None:
        """An offer as a page tells it; None when it is given up."""
        words = self.teller.tell(offer)
        if words is None:
            return None
        start, end = (day_words(date_of(day, self.offers.days_per_year), self.world.present)
                      for day in (offer.start, offer.end))
        town, km, towards = self._where(offer.town)
        return Shown(offer.card.id, offer.card.about, town, self.places.towns[offer.town], km,
                     towards, start, end, offer.stop, words)

    def _where(self, town: int) -> tuple[str, float, str]:
        """The name of a town, its distance and the direction it lies in."""
        there = self.places.xyz[town]
        km = float(self.places.km(np.linalg.norm(there - self._spot)))
        return (self.world.name(self.places.towns[town]), km,
                way(self._spot, there) if km else "")

    def _tell(self, offers: Iterable[Offer], most: float) -> tuple[list[Shown], int]:
        """The first ``most`` of some offers that can be told, and how many more there are."""
        out: list[Shown] = []
        offers = list(offers)
        while offers and len(out) < most:
            shown = self.shown(offers.pop(0))
            if shown is not None:
                out.append(shown)
        return out, len(offers)

    # What the game master keeps

    def _card(self, card: str) -> Card:
        found = next((known for known in self.offers.cards if known.id == card), None)
        if found is None:
            raise ValueError(f"There is no card {card}, or it is switched off.")
        return found

    def _offer(self, card: Card, town: int, *, force: bool = False) -> Offer | None:
        """What a card offers in a town, or would from today where it fits."""
        for offer in self.offers.all:
            if offer.card is card and offer.town == town:
                return offer
        return self.offers.from_today(card, town, force=force)

    def _pinned(self, offer: Offer) -> Kept | None:
        """An offer as the campaign keeps it, pinned today; None when it is given up."""
        words = self.teller.tell(offer)
        return None if words is None else Kept(
            offer.card.id, State.PINNED, self.world.present, self.places.towns[offer.town],
            date_of(offer.end, self.offers.days_per_year), offer.card.about, words)

    def pin(self, card: str, *, force: bool = False) -> Kept:
        """A card pinned in the town here: its offer, or from today where it fits and is not on
        offer. ``force``: also where it does not fit."""
        found = self._card(card)
        if self._town is None:
            place = self.world.campaign.place
            if isinstance(place, Identity):
                self.world.check(place)
            raise ValueError("Cards are offered in the towns of the build, and none is here.")
        name = self.world.name(self.places.towns[self._town])
        offer = self._offer(found, self._town, force=force)
        if offer is None:
            raise ValueError(
                f"No event brings {card} to {name} now." if found.on is not None else
                f"{card} does not fit {name} now; --pin takes it all the same with --force.")
        kept = self._pinned(offer)
        if kept is None:
            raise ValueError(f"{card} finds nobody for a part of it in {name}, or nothing for one "
                             "of its names.")
        return kept

    def settled(self, kept: Sequence[Kept]) -> tuple[Kept, ...]:
        """What is kept once every card that waited for a place and fits the town here is pinned
        in it. A town where something is kept of the card already is passed over."""
        out = tuple(kept)
        known = {card.id: card for card in self.offers.cards}
        for line in kept:
            if self._town is None or not line.waits or line.card not in known or find(
                    kept, line.card, self.places.towns[self._town]) is not None:
                continue
            offer = self._offer(known[line.card], self._town)
            if offer is not None and (new := self._pinned(offer)) is not None:
                out = changed(out, line, new)
        return out

    def _kept(self, line: Kept) -> Shown:
        """An offer that is kept, in its own words."""
        assert line.town is not None and line.ends is not None and line.words is not None
        if line.town not in self.places.town_index:
            raise ValueError(f"There is no town {line.town}, where the campaign keeps "
                             f"{line.card}.")
        now = self.world.present
        town, km, towards = self._where(self.places.town_index[line.town])
        return Shown(line.card, line.about, town, line.town, km, towards,
                     day_words(line.at, now), day_words(line.ends, now), None, line.words,
                     pinned=True, over=line.over(now))

    def _waiting(self, line: Kept) -> Waiting:
        card = next((card for card in self.offers.cards if card.id == line.card), None)
        if card is None:
            return Waiting(line.card, None, None)
        nearest = None
        if card.on is None and not card.season and not card.stops:  # these have their own time
            fit = self.places.on[self.offers.fits[card.id].ok]
            if len(fit):
                nearest = self._where(int(fit[np.linalg.norm(
                    self.places.xyz[fit] - self._spot, axis=1).argmin()]))
        return Waiting(line.card, SLOT.sub("…", card.title), nearest)

    # The page

    def events(self, km: float, *, whole: bool, kept: Sequence[Kept] = ()) -> LocalEvents:
        """What goes on about the campaign's place; all of it, or as much as a page takes.
        ``kept`` is what the campaign keeps: a pinned offer stands with its own words in place
        of the one worked out, and what was dismissed or played is not offered."""
        offers, places, world = self.offers, self.places, self.world
        about = {int(places.on[row]) for row in places.within(self._spot, km)} - {self._town}
        pinned = [self._kept(line) for line in kept
                  if line.state is State.PINNED and not line.waits]
        there = [shown for shown in pinned if shown.town_id == world.campaign.place]
        nowhere = offered_nowhere(kept, world.present)
        alive, ahead = ([offer for offer in listed if offer.card.id not in nowhere and not hides(
            find(kept, offer.card.id, places.towns[offer.town]), world.present)]
            for listed in (offers.all, offers.coming))

        def far(offer: Offer) -> float:
            return float(np.linalg.norm(places.xyz[offer.town] - self._spot))

        here, more = self._tell(offers.ranked(
            offer for offer in alive if offer.town == self._town),
            inf if whole else max(0, HERE_MOST - len(there)))
        also = [] if self._town is None else self._tell(
            (offer for offer in offers.also(self._town) if offer.card.id not in nowhere
             and not hides(find(kept, offer.card.id, places.towns[offer.town]), world.present)),
            inf if whole else ALSO_MOST)[0]
        # Of a card that stands in several towns the nearest is shown, and none that is here.
        nearest: dict[str, Offer] = {}
        for offer in sorted((offer for offer in alive if offer.town in about),
                            key=lambda offer: (far(offer), offer.card.id)):
            nearest.setdefault(offer.card.id, offer)
        for card in (*(offer.card.id for offer in alive if offer.town == self._town),
                     *(shown.card for shown in pinned)):
            nearest.pop(card, None)
        near, others = self._tell(offers.ranked(nearest.values()), inf if whole else NEAR_MOST)
        coming, _ = self._tell(sorted(
            (offer for offer in ahead if offer.town in {*about, self._town}),
            key=lambda offer: (offer.start, far(offer), offer.card.id)), inf)
        about_town = "" if self._town is None else town_words(world, places.towns[self._town])
        return LocalEvents(
            f"{place_words(world)}: {short_date(world.present)}", about_town, km,
            (*there, *here), more, tuple((shown.words.title, shown.card) for shown in also),
            tuple(sorted(near, key=lambda shown: shown.km)), others, tuple(coming),
            tuple(sorted((shown for shown in pinned if shown not in there),
                         key=lambda shown: shown.km)),
            tuple(self._waiting(line) for line in kept if line.waits))

    def card(self, card: str) -> CardShown:
        """How a card fits the world: how many towns, and the nearest that have it now."""
        found = self._card(card)
        offers = [offer for offer in self.offers.all if offer.card is found]
        offers.sort(key=lambda offer: float(np.linalg.norm(
            self.places.xyz[offer.town] - self._spot)))
        towns = len(self.places.on)
        return CardShown(card, round(self.offers.share[card] * towns), towns, len(offers),
                         tuple(self._tell(offers, CARD_MOST)[0]))
