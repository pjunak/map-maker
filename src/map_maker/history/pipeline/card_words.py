# pyright: reportUnknownMemberType=false, reportUnknownArgumentType=false
"""The persons and the words of an offer (ADR-0174, LW-G6).

A card's parts are residents of its town (LW-D2) and its slots take the names of the place, so
an offer reads as if it were written there. Every choice is a draw by hash of town, card and
turn: the words of an offer stay the same while it stands, but for how many days ago its event
began, which counts on. An offer with a part that finds
nobody, or a slot that has nothing to name, such as the capital of a kingdom without one, is
given up.
"""

import re
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from math import atan2, degrees

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain import chance
from map_maker.history.domain.cards import SLOT, Part
from map_maker.history.domain.dates import date_of, first_day
from map_maker.history.domain.ids import Identity, key_number
from map_maker.history.domain.persons import CHILD, Person, Sex, name_number
from map_maker.history.domain.record import EntityKind, Event
from map_maker.history.pipeline.offers import Offer, Offers
from map_maker.history.pipeline.places import NONE

type F64 = NDArray[np.float64]

PICK = chance.salt("cards.pick")  # which words of a pick, and which truth
WHO = chance.salt("cards.who")  # which resident has a part
OFFICE = chance.salt("cards.office")  # which resident holds an office

OLD_WAYS = "the old ways"
TERM_YEARS = 8
IN_OFFICE = (30, 67)  # the ages at which a term may begin
A_CHILD_LATER = (18, 45)  # how much younger a child is than the parent
WAYS = ("north", "north-east", "east", "south-east", "south", "south-west", "west", "north-west")
_FOES = ("attacker", "client", "province", "unifier")  # the roles of who came against a town
_NO_OFFICE = (CHILD, "servant")
_SLOT = re.compile(rf"(\b[Aa] )?{SLOT.pattern}")
_PRONOUNS = {"they": ("she", "he"), "them": ("her", "him"), "their": ("her", "his"),
             "themself": ("herself", "himself")}


class NothingToName(LookupError):
    """A slot that has nothing to name in this town."""


@dataclass(frozen=True)
class Words:
    """An offer told: its texts with every slot filled, the ends that belong to the truth
    that was drawn, and who has each part."""

    title: str
    scene: str
    asks: str
    truth: str
    delay: str
    ends: tuple[tuple[str, str], ...]
    who: Mapping[str, Identity]


@dataclass(frozen=True)
class _Cast:
    """A resident in a part, with the office if it was asked for."""

    person: Person
    office: str | None


def way(x: F64, y: F64) -> str:
    """The direction from one place on the unit sphere to another, of eight."""
    east = np.array([-x[1], x[0], 0.0])  # not at a pole, where no town stands
    north = np.cross(x, east)
    angle = degrees(atan2(float((y - x) @ east), float((y - x) @ north)))
    return WAYS[round(angle / 45) % 8]


class Teller:
    """Tells offers. ``residents`` gives the people of a town in a year, ``name`` what a
    thing is called, and ``person_name`` the first and the family name of a person."""

    def __init__(self, offers: Offers, residents: Callable[[Identity, int], Sequence[Person]],
                 name: Callable[[Identity], str],
                 person_name: Callable[[Person], tuple[str, str]]) -> None:
        self._offers, self._places = offers, offers.places
        self._residents, self._name, self._person_name = residents, name, person_name
        self._people: dict[tuple[int, int], Sequence[Person]] = {}

    def tell(self, offer: Offer) -> Words | None:
        """The words of an offer; None when it is given up."""
        card = offer.card
        cast = self._cast(offer)
        if cast is None:
            return None
        picks = {name: words[self._draw(offer, name, len(words))]
                 for name, words in card.pick.items()}
        truth = self._draw(offer, "truth", len(card.truth))
        met: set[str] = set()  # a person has the full name, and the office, once

        def fill(text: str, *, opens: bool = True) -> str:
            for _ in range(2):  # a pick may hold a slot
                text = _SLOT.sub(lambda slot: self._slot(offer, cast, picks, met, slot), text)
            text = re.sub(r"\b1 (day|year)s\b", r"1 \1", text)
            return re.sub(r"(^|[.!?] )([a-z])" if opens else r"([.!?] )([a-z])",
                          lambda found: found[1] + found[2].upper(), text)

        try:
            return Words(
                fill(card.title), fill(card.scene), fill(card.asks), fill(card.truth[truth]),
                fill(card.delay),
                tuple((fill(end.when), fill(end.then, opens=False)) for end in card.ends
                      if end.truth in (None, truth + 1)),
                {name: of.person.id for name, of in cast.items()})
        except NothingToName:
            return None

    # Persons

    def _draw(self, offer: Offer, name: str, count: int) -> int:
        """One of ``count`` for a named choice of an offer."""
        return int(chance.uniform(offer.key ^ name_number(name), offer.turn, PICK,
                                  self._offers.seed) * count)

    def _cast(self, offer: Offer) -> dict[str, _Cast] | None:
        """Who has the parts of a card: offices first, whose holders do not hang on the
        card, then the rest, kin after those whose kin they are."""
        year = offer.start // self._offers.days_per_year
        if (offer.town, year) not in self._people:
            self._people[offer.town, year] = self._residents(
                self._places.towns[offer.town], year)
        people, parts = self._people[offer.town, year], offer.card.who
        cast: dict[str, _Cast] = {}
        for name, part in sorted(parts.items(), key=lambda one: (
                not one[1].office, one[1].kin is not None)):
            taken = {of.person.id for of in cast.values()}
            free = [person for person in people if person.id not in taken]
            if part.office:
                found = self._holder(offer.town, part.trades[0], year, free)
            else:
                strange = {cast[other].person.family for other in cast
                           if part.not_kin == other or parts[other].not_kin == name}
                found = self._resident(offer, name, part, year, cast, [
                    person for person in free if person.family not in strange])
            if found is None:
                return None
            cast[name] = _Cast(found, part.trades[0] if part.office else None)
        return cast

    def _holder(self, town: int, office: str, year: int, people: Sequence[Person]
                ) -> Person | None:
        """Who holds an office of a town: one resident for a term of eight years. Until
        LW-D3 gives offices holders, this is where they come from."""
        key, seed = int(self._places.key[town]) ^ name_number(office), self._offers.seed
        shift = int(chance.uniform(key, 0, OFFICE, seed) * TERM_YEARS)
        term = (year + shift) // TERM_YEARS
        began = term * TERM_YEARS - shift
        return _first((person for person in people
                       if IN_OFFICE[0] <= began - person.born <= IN_OFFICE[1]
                       and person.trade not in _NO_OFFICE), key, term, OFFICE, seed)

    def _resident(self, offer: Offer, name: str, part: Part, year: int,
                  cast: Mapping[str, _Cast], people: Sequence[Person]) -> Person | None:
        """A resident for a part: of the first trade of its list that somebody fit has."""
        fit = [person for person in people
               if part.age[0] <= year - person.born <= part.age[1]
               and part.woman in (None, person.sex is Sex.WOMAN)]
        if part.kin is not None:
            kin = cast[part.kin].person
            fit = [person for person in fit if person.family == kin.family and (
                not part.younger
                or A_CHILD_LATER[0] <= person.born - kin.born <= A_CHILD_LATER[1])]
        for trade in part.trades:
            found = _first((person for person in fit if trade in ("any", person.trade)),
                           offer.key ^ name_number(name), offer.turn, WHO, self._offers.seed)
            if found is not None:
                return found
        return None

    # Slots

    def _slot(self, offer: Offer, cast: Mapping[str, _Cast], picks: Mapping[str, str],
              met: set[str], slot: re.Match[str]) -> str:
        article, name, part = slot[1] or "", slot[2], slot[3] or ""
        if name in cast:
            text = self._person(cast[name], part, name not in met,
                                offer.start // self._offers.days_per_year)
            if not part:
                met.add(name)
        elif name in picks:
            text = picks[name]
        else:
            text = self._thing(offer, name, part)
        return (f"{article[0]}n " if article and text[0] in "AEIOUaeiou" else article) + text

    def _person(self, of: _Cast, part: str, new: bool, year: int) -> str:
        person, woman = of.person, of.person.sex is Sex.WOMAN
        if part.lower() in _PRONOUNS:
            word = _PRONOUNS[part.lower()][0 if woman else 1]
            return word.capitalize() if part[0].isupper() else word
        first, family = self._person_name(person)
        match part:
            case "":
                office = f"the {of.office} " if of.office else ""
                return f"{office}{first} {family}" if new else first
            case "first":
                return first
            case "family":
                return family
            case "age":
                return str(year - person.born)
            case "trade":
                return person.trade.replace("_", " ")
            case "child":
                return "daughter" if woman else "son"
            case _:
                return "woman" if woman else "man"

    def _thing(self, offer: Offer, name: str, part: str) -> str:
        places, found = self._places, offer.found
        held = int(places.held[offer.town])
        match name:
            case "end":
                end, now = (date_of(day, self._offers.days_per_year)
                            for day in (offer.end, places.day))
                return f"day {end.day}" + ("" if end.year == now.year else f" of {end.year}")
            case "town":
                return self._name(places.towns[offer.town])
            case "faith":
                return self._faith(int(places.belief[offer.town]))
            case "kingdom":
                return self._of(places.kingdoms, held)
            case "house":
                return self._of(places.houses, NONE if held == NONE else int(
                    places.house.now[held]))
            case "event" | "under":
                if found[name] == NONE:  # in a town the card was forced upon
                    raise NothingToName
                return self._event(offer, self._offers.events[found[name]], part)
            case "neighbour" | "overlord" | "former" | "old_kingdom":
                return self._of(places.kingdoms, found[name])
            case "old_house":
                return self._of(places.houses, found[name])
            case "other_faith" | "court_faith" | "old_faith":
                return self._faith(found[name])
            case _:
                return self._town(offer, self._which(offer, name, held), part)

    def _of(self, things: Sequence[Identity], n: int) -> str:
        if n == NONE:
            raise NothingToName
        return self._name(things[n])

    def _faith(self, n: int) -> str:
        return OLD_WAYS if n == NONE else self._name(self._places.faiths[n])

    def _which(self, offer: Offer, name: str, held: int) -> int:
        """The town a slot names. A round comes from the court and goes back to it."""
        places = self._places
        if name == "next":
            return places.next_to(offer.town)
        if name == "court" or (name in ("before", "after") and name not in offer.found):
            return NONE if held == NONE else int(places.capital[held])
        return offer.found[name]

    def _town(self, offer: Offer, town: int, part: str) -> str:
        places = self._places
        if town == NONE:
            raise NothingToName
        match part:
            case "km":
                return str(max(1, round(places.between(offer.town, town))))
            case "way":
                return way(places.xyz[offer.town], places.xyz[town])
            case "years":
                years = (places.day - int(places.deserted[town])) // places.days_per_year
                return str(max(1, years))
            case _:
                return self._name(places.towns[town])

    def _event(self, offer: Offer, event: Event, part: str) -> str:
        places, days = self._places, self._offers.days_per_year
        began = first_day(event.start, days)
        match part:
            case "years":
                return str(max(1, (offer.start - began) // days))
            case "year":
                return str(event.start.year)
            case "days":
                return str(max(1, places.day - began))
            case "km":
                spot = places.spot(event)
                if spot is None:
                    raise NothingToName
                return str(max(1, round(float(places.km(
                    np.linalg.norm(places.xyz[offer.town] - spot))))))
            case "town":
                town = next((who.id for who in event.who if who.id.kind == EntityKind.TOWN),
                            event.where.at)
                if town is None:
                    raise NothingToName
                return self._name(town)
            case "foe":
                foe = next((who.id for who in event.who if who.role in _FOES), None)
                if foe is None:
                    raise NothingToName
                return self._name(foe)
            case _:
                return event.kind.value.replace("_", " ")


def _first(people: Iterable[Person], key: int, turn: int, salt: chance.Salt, seed: int
           ) -> Person | None:
    """The one of some residents with the highest draw."""
    return max(people, default=None, key=lambda person: chance.uniform(
        key_number(person.id) ^ key, turn, salt, seed))
