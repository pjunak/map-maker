# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false
# pyright: reportUnknownArgumentType=false, reportMissingTypeStubs=false
"""Which cards are offered where on a day (ADR-0174, LW-G6).

An offer follows from the place, the day and the cards; nothing is stored. A card cuts time
into turns of ``lasts`` days, or has one a year in its season, and ``rest`` years of turns make
a cycle. Of the towns that fit, one has the card in a cycle if none within ``apart`` km has a
higher draw, and it has it in a turn of the cycle that is always its own. An event of the
record takes the place of the turn for a card with ``on``, and a card with ``stops`` goes from
town to town of a kingdom.

What a town is is asked at the present, so an event changes the offers on its day; spans of
years are counted back from an offer's first day, so an offer stands to its last day unless
its town no longer fits or, seldom, a town near it with a higher draw begins to.
"""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from itertools import count
from math import ceil
from typing import Any

import numpy as np
from numpy.typing import NDArray
from scipy.spatial import KDTree

from map_maker.history.domain import chance
from map_maker.history.domain.cards import (
    DRY,
    RAINS,
    SEASONS,
    STOPS_KM,
    STOPS_LEAST,
    After,
    Card,
    Reach,
)
from map_maker.history.domain.dates import first_day
from map_maker.history.domain.record import Event
from map_maker.history.pipeline.pages import CenturyRows
from map_maker.history.pipeline.places import AT_KM, NONE, Answer, Places, ask

type B = NDArray[np.bool_]
type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]
type U64 = NDArray[np.uint64]

STAGE = "history.cards"
PHASE = chance.salt("cards.phase")  # when a card's turns begin, or a kingdom's rounds
REST = chance.salt("cards.rest")  # which turn of a cycle is a town's own
START = chance.salt("cards.start")  # the day of its season a card begins in a town
PRIORITY = chance.salt("cards.priority")  # which of the towns near each other has a card


@dataclass(frozen=True, eq=False)
class Offer:
    """A card in a town from the day ``start`` up to ``end``. ``key`` and ``turn`` are what
    its draws hang on; ``found`` is what its tests, its event and its round bind, as indexes
    into ``Places``; ``stop`` is which one of how many towns of a round this is."""

    card: Card
    town: int
    start: int
    end: int
    key: int
    turn: int
    found: Mapping[str, int]
    stop: tuple[int, int] | None = None


def ahead(rows: Iterable[CenturyRows], cards: Iterable[Card], day: int, days_per_year: int
          ) -> list[Event]:
    """The events after ``day`` that one of the cards comes before."""
    until = day - min((card.on.days[0] for card in cards if card.on is not None), default=0)
    return [event for century in rows for event in century.events
            if day < first_day(event.start, days_per_year) <= until]


class Offers:
    """What the cards offer on the day of ``places``.

    ``ahead`` are events that are still to come, for the cards that come before one; an
    index of ``events`` below ``len(places.events)`` is one of the past. ``near``, a point and
    km about it, leaves out what lies farther away, and changes nothing nearer. ``all`` is on offer
    now, ``coming`` are the stops still ahead of the rounds under way.
    """

    def __init__(self, places: Places, cards: Iterable[Card], ahead: Sequence[Event],
                 days_per_year: int, midsummer: int, seed: int,
                 near: tuple[F64, float] | None = None) -> None:
        self.places, self.days_per_year, self.seed = places, days_per_year, seed
        self.midsummer = midsummer  # in the north, counted from the first day of a year
        self.near = near
        self.events = (*places.events, *sorted(ahead, key=lambda e: (e.start, str(e.id))))
        self.cards = tuple(sorted(cards, key=lambda card: card.id))
        self.fits: dict[str, Answer] = {}  # by card, without those an event brings
        self.share: dict[str, float] = {}  # of all standing towns those a card fits
        self.all: list[Offer] = []
        self.coming: list[Offer] = []
        self._weight = 0.5 * np.log(np.maximum(places.size[places.on], 1))
        self._passed: dict[object, list[int]] = {}  # the towns that passed by an event
        for row, town in enumerate(places.on.tolist()):
            if town in places.passed_by:
                self._passed.setdefault(places.passed_by[town], []).append(row)
        for card in self.cards:
            if card.on is not None:
                self._after(card, card.on)
            elif card.stops:
                self._rounds(card)
            else:
                self._turns(card)

    def ranked(self, offers: Iterable[Offer]) -> list[Offer]:
        """The order to show offers in: those of an event, then rounds, then the rarest card;
        a subject comes again only after every other has come."""
        first: list[Offer] = []
        again: list[Offer] = []
        seen: set[str] = set()
        for offer in sorted(offers, key=lambda offer: (
                offer.card.on is None, not offer.card.stops,
                self.share.get(offer.card.id, 0.0), offer.card.id)):
            (again if offer.card.about[0] in seen else first).append(offer)
            seen.add(offer.card.about[0])
        return first + again

    def also(self, town: int) -> list[Offer]:
        """The cards that fit a town and are not on offer there, the rarest first."""
        here = {offer.card.id for offer in self.all if offer.town == town}
        fit = [offer for card in self.cards if card.id not in here
               and (offer := self.from_today(card, town)) is not None]
        return sorted(fit, key=lambda offer: (self.share[offer.card.id], offer.card.id))

    def from_today(self, card: Card, town: int, *, force: bool = False) -> Offer | None:
        """A card as a standing town would have it from today, if it fits. One of an event, a
        season or a round has its own time. ``force`` asks for neither, but a card of an event
        has nothing to tell without one."""
        row, day = int(np.searchsorted(self.places.on, town)), self.places.day
        if card.id not in self.fits or not (force or (
                self.fits[card.id].ok[row] and not card.season and not card.stops)):
            return None
        return Offer(card, town, day, day + card.lasts, self._key(town, card), 0,
                     _of_row(self.fits[card.id].found, row))

    # The three ways a card comes to a town

    def _turns(self, card: Card) -> None:
        places, keys = self.places, self._keys(card)
        if card.season:
            first, length = self._season(card)
            turn = (places.day - first) // self.days_per_year
            start = turn * self.days_per_year + first
            if length > card.lasts:
                start += (chance.uniform_many(keys, 0, START, self.seed)
                          * (length - card.lasts + 1)).astype(np.int64)
            turns = ceil(card.rest)
        else:
            phase = int(chance.uniform(card.number, 0, PHASE, self.seed) * card.lasts)
            turn = np.full(len(places.on), (places.day + phase) // card.lasts)
            start = turn * card.lasts - phase
            turns = ceil(card.rest * self.days_per_year / card.lasts)
        fits = self._ask(card, start)
        own = (chance.uniform_many(keys, 0, REST, self.seed) * turns).astype(np.int64)
        live = (turn % turns == own) & (start <= places.day) & (places.day < start + card.lasts)
        for row in self._winners(card, fits.ok, keys, turn // turns, turn // turns, live):
            self.all.append(self._offer(card, row, int(start[row]), int(turn[row]),
                                        _of_row(fits.found, row)))

    def _after(self, card: Card, on: After) -> None:
        """An event brings the card to the towns it reaches; where two do, the later one.
        ``apart`` holds among the towns of one event."""
        places, had, fitting = self.places, set[int](), np.zeros(len(self.places.on), dtype=bool)
        kinds = set(on.kinds)
        for n in range(len(self.events) - 1, -1, -1):
            event = self.events[n]
            if event.kind not in kinds:
                continue
            start, end = (first_day(event.start, self.days_per_year) + day for day in on.days)
            if not start <= places.day < end:
                continue
            reached = self._reached(event, on)
            if not reached.any():
                continue
            answer = ask(places, card.tests, np.full(len(places.on), start))
            ok, number = answer.ok & reached, chance.key_number(event.id)
            fitting |= ok
            keys, one = self._keys(card) ^ np.uint64(number), np.zeros(len(ok), dtype=np.int64)
            for row in self._winners(card, ok, keys, one, one, np.ones(len(ok), dtype=bool)):
                if row in had:
                    continue
                had.add(row)
                found = {**_of_row(answer.found, row), "event": n,
                         "former": int(places.former[places.on[row]])}
                self.all.append(Offer(card, int(places.on[row]), start, end, int(keys[row]), 0,
                                      found))
        self.share[card.id] = float(fitting.mean())

    def _reached(self, event: Event, on: After) -> B:
        places = self.places
        reached = np.zeros(len(places.on), dtype=bool)
        if on.of is Reach.TOWN:
            reached[self._passed.get(event.id, [])] = True
        elif on.of is Reach.KINGDOM:
            named = [places.kingdom_index[who.id] for who in event.who
                     if who.id in places.kingdom_index]
            reached = np.isin(places.held[places.on], named)
        elif (spot := places.spot(event)) is not None:
            rows = places.within(spot, max(on.km[1], AT_KM))
            km = places.km(np.linalg.norm(places.here[rows] - spot, axis=1))
            reached[rows[km >= on.km[0]]] = True
        return reached

    def _rounds(self, card: Card) -> None:
        """Once in ``rest`` years a round begins in each kingdom, in the town that has the
        card, and goes to the nearest town that fits and was not visited, ``STOPS_KM`` or
        more away, no farther from the first than half of ``apart``. It comes from the court
        and goes back there, so a capital is no stop."""
        places, seed = self.places, self.seed
        long, held = ceil(card.rest * self.days_per_year), places.held[places.on]
        kingdoms = np.array([chance.key_number(kingdom) for kingdom in places.kingdoms],
                            dtype=np.uint64) ^ np.uint64(card.number)
        phase = places.of_kingdom(
            (chance.uniform_many(kingdoms, 0, PHASE, seed) * long).astype(np.int64), 0)
        turn = (places.day + phase) // long
        start = turn * long - phase
        fits = self._ask(card, start)
        ok = fits.ok & (held != NONE) & ~places.is_capital[places.on]
        under_way = places.day - start < card.stops * card.lasts
        for first in self._winners(card, ok, self._keys(card), turn, held, under_way):
            way = self._way(first, card, ok & (held == held[first]))
            now = (places.day - int(start[first])) // card.lasts
            for n, row in enumerate(way):
                if n < now or len(way) < STOPS_LEAST:
                    continue
                found = _of_row(fits.found, row)
                if n > 0:
                    found["before"] = int(places.on[way[n - 1]])
                if n + 1 < len(way):
                    found["after"] = int(places.on[way[n + 1]])
                (self.all if n == now else self.coming).append(self._offer(
                    card, row, int(start[first]) + n * card.lasts, int(turn[first]), found,
                    (n + 1, len(way))))

    def _way(self, first: int, card: Card, ok: B) -> list[int]:
        """The towns of a round from its first, as rows."""
        places, way = self.places, [first]
        left = places.within(places.here[first], card.apart / 2)
        left = left[ok[left] & (left != first)]
        while len(way) < card.stops:
            chord = np.linalg.norm(places.here[left] - places.here[way[-1]], axis=1)
            chord[chord < places.chord(STOPS_KM)] = np.inf
            if not np.isfinite(chord).any():
                break
            way.append(int(left[chord.argmin()]))
            left = left[left != way[-1]]
        return way

    # What they share

    def _key(self, town: int, card: Card) -> int:
        return int(self.places.key[town]) ^ card.number

    def _keys(self, card: Card) -> U64:
        return self.places.key[self.places.on] ^ np.uint64(card.number)

    def _offer(self, card: Card, row: int, start: int, turn: int, found: dict[str, int],
               stop: tuple[int, int] | None = None) -> Offer:
        town = int(self.places.on[row])
        return Offer(card, town, start, start + card.lasts, self._key(town, card), turn, found,
                     stop)

    def _ask(self, card: Card, since: I64) -> Answer:
        answer = self.fits[card.id] = ask(self.places, card.tests, since)
        self.share[card.id] = float(answer.ok.mean())
        return answer

    def _season(self, card: Card) -> tuple[I64, int]:
        """The first day of a card's part of the year for each town, and its length."""
        places, days = self.places, self.days_per_year
        middle = np.where(places.lat[places.on] >= 0, self.midsummer, self.midsummer + days // 2)
        if card.season[0] not in (RAINS, DRY):
            first = SEASONS.index(card.season[0]) - 1  # early summer ends at midsummer
            return middle + first * days // 8, len(card.season) * days // 8
        dry_summer = ~places.land.rains_in_summer
        middle = middle + np.where(dry_summer == (card.season[0] == RAINS), days // 2, 0)
        return middle - days // 6, days // 3

    def _winners(self, card: Card, ok: B, keys: U64, cycle: I64, group: I64, live: B
                 ) -> list[int]:
        """The rows of the towns that have the card: of those that fit, the ones with no
        higher draw of their group within ``apart``, if it is their time."""
        if self.near is not None:  # a round's first town lies farther off than its stops
            point, km = self.near
            about = np.zeros(len(ok), dtype=bool)
            about[self.places.within(point, km + 1.5 * card.apart)] = True
            ok = ok & about
        rows, draw = np.flatnonzero(ok), self._weight.copy()
        for n in np.unique(cycle[rows]).tolist():
            of = rows[cycle[rows] == n]
            draw[of] += chance.gumbel_many(keys[of], n, PRIORITY, self.seed)
        out: list[int] = []
        for n in np.unique(group[rows[live[rows]]]).tolist():
            of = rows[group[rows] == n]
            of = of[np.argsort(-draw[of], kind="stable")]
            out += self._apart(of, live[of], card.apart).tolist()
        return sorted(out)

    def _apart(self, rows: I64, live: B, km: float) -> I64:
        """Of towns in the order of their draws those that are ``live`` with none before them
        within ``km``. Each block is held against all before it by the nearest of them, so
        that only what is left needs its pairs within the block; every block is twice as
        long."""
        here, reach = self.places.here[rows], self.places.chord(km)
        out = [rows[:1][live[:1]]]
        for n in count():
            first, last = 2 ** n, min(2 ** (n + 1), len(rows))
            if first >= len(rows):
                return np.concatenate(out)
            left = np.flatnonzero(live[first:last])
            if len(left):
                before: Any = KDTree(here[:first])
                left = left[before.query(here[first + left])[0] > reach]
            if len(left):
                block: Any = KDTree(here[first:last])
                beside = block.query_ball_point(here[first + left], reach)
                keep = [min(near) >= at for near, at in zip(beside, left, strict=True)]
                out.append(rows[first + left[keep]])
        raise AssertionError  # count() does not end


def _of_row(found: Mapping[str, I64], row: int) -> dict[str, int]:
    return {name: int(things[row]) for name, things in found.items()}
