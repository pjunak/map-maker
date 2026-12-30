# pyright: reportUnknownMemberType=false, reportUnknownArgumentType=false
"""The local events about a place, chosen and in order, for a page or a command (ADR-0174,
LW-G6)."""

import re
from collections.abc import Iterable
from dataclasses import dataclass
from math import inf

import numpy as np

from map_maker.history.domain.cards import Card
from map_maker.history.domain.dates import date_of
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.text import short_date
from map_maker.history.pipeline.campaign_world import World
from map_maker.history.pipeline.card_words import Teller, Words, way
from map_maker.history.pipeline.now import place_words, town_words
from map_maker.history.pipeline.offers import Offer, Offers
from map_maker.history.pipeline.places import unit

NEAR_KM = 30.0  # how far about the party the page looks
HERE_MOST, ALSO_MOST, NEAR_MOST = 4, 8, 6  # what a page takes
CARD_MOST = 20  # the nearest towns shown for one card


@dataclass(frozen=True)
class Shown:
    """An offer as a page tells it: where it is seen from the place asked about, its last
    day, and which stop of a round it is."""

    card: Card
    town: str
    town_id: Identity
    km: float
    way: str
    start: str
    end: str
    stop: tuple[int, int] | None
    words: Words

    @property
    def first_sentence(self) -> str:
        return re.split(r"(?<=[.?!]) ", self.words.scene)[0]


@dataclass(frozen=True)
class LocalEvents:
    """What goes on about a place: in its town, what else would fit there, within ``km``
    round it, and the stops of rounds still to come. ``more`` offers in the town and ``far``
    ones round it are left out."""

    title: str
    about: str
    km: float
    here: tuple[Shown, ...]
    more: int
    also: tuple[tuple[str, str], ...]  # title and identity of the card
    near: tuple[Shown, ...]
    far: int
    coming: tuple[Shown, ...]


@dataclass(frozen=True)
class CardShown:
    """One card: the share and the number of the standing towns it fits, how many have it
    now, and the nearest of them."""

    card: Card
    fits: int
    towns: int
    offers: int
    nearest: tuple[Shown, ...]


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
        places, days = self.places, self.offers.days_per_year
        town, there = places.towns[offer.town], places.xyz[offer.town]
        now = self.world.present
        start, end = (f"day {date.day}" + ("" if date.year == now.year else f" of {date.year}")
                      for date in (date_of(day, days) for day in (offer.start, offer.end)))
        km = float(places.km(np.linalg.norm(there - self._spot)))
        return Shown(offer.card, self.world.name(town), town, km,
                     way(self._spot, there) if km else "", start, end, offer.stop, words)

    def _tell(self, offers: Iterable[Offer], most: float) -> tuple[list[Shown], int]:
        """The first ``most`` of some offers that can be told, and how many more there are."""
        out: list[Shown] = []
        offers = list(offers)
        while offers and len(out) < most:
            shown = self.shown(offers.pop(0))
            if shown is not None:
                out.append(shown)
        return out, len(offers)

    def events(self, km: float, *, whole: bool) -> LocalEvents:
        """What goes on about the campaign's place; all of it, or as much as a page takes."""
        offers, places, world = self.offers, self.places, self.world
        about = {int(places.on[row]) for row in places.within(self._spot, km)} - {self._town}

        def far(offer: Offer) -> float:
            return float(np.linalg.norm(places.xyz[offer.town] - self._spot))

        here, more = self._tell(offers.ranked(
            offer for offer in offers.all if offer.town == self._town),
            inf if whole else HERE_MOST)
        also = [] if self._town is None else self._tell(
            offers.also(self._town), inf if whole else ALSO_MOST)[0]
        # Of a card that stands in several towns the nearest is shown, and none that is here.
        nearest: dict[str, Offer] = {}
        for offer in sorted((offer for offer in offers.all if offer.town in about),
                            key=lambda offer: (far(offer), offer.card.id)):
            nearest.setdefault(offer.card.id, offer)
        for offer in offers.all:
            if offer.town == self._town:
                nearest.pop(offer.card.id, None)
        near, others = self._tell(offers.ranked(nearest.values()), inf if whole else NEAR_MOST)
        coming, _ = self._tell(sorted(
            (offer for offer in offers.coming if offer.town in {*about, self._town}),
            key=lambda offer: (offer.start, far(offer), offer.card.id)), inf)
        about_town = "" if self._town is None else town_words(world, places.towns[self._town])
        return LocalEvents(
            f"{place_words(world)}: {short_date(world.present)}", about_town, km, tuple(here),
            more, tuple((shown.words.title, shown.card.id) for shown in also),
            tuple(sorted(near, key=lambda shown: shown.km)), others, tuple(coming))

    def card(self, card: str) -> CardShown:
        """How a card fits the world: how many towns, and the nearest that have it now."""
        found = next((known for known in self.offers.cards if known.id == card), None)
        if found is None:
            raise ValueError(f"There is no card {card}.")
        offers = [offer for offer in self.offers.all if offer.card is found]
        offers.sort(key=lambda offer: float(np.linalg.norm(
            self.places.xyz[offer.town] - self._spot)))
        towns = len(self.places.on)
        return CardShown(found, round(self.offers.share[card] * towns), towns, len(offers),
                         tuple(self._tell(offers, CARD_MOST)[0]))
