"""Where and when a card is offered (LW-G6): turns, rest, rounds, seasons and events, on the
many small towns of ``history_cards_world.py``."""

from collections.abc import Callable, Iterable, Sequence
from copy import copy
from dataclasses import dataclass, replace
from itertools import pairwise
from math import ceil, log
from pathlib import Path

import numpy as np
import pytest
from history_cards_world import make_cards_world
from history_knowledge_world import World, write_planet, write_world

from map_maker.history.adapters.card_files import decode_cards
from map_maker.history.application.campaign import new_campaign
from map_maker.history.application.places import read_places
from map_maker.history.application.reading import open_campaign, read
from map_maker.history.domain import chance
from map_maker.history.domain.cards import Card
from map_maker.history.domain.dates import Precision, StandardDate, first_day
from map_maker.history.domain.ids import Identity
from map_maker.history.pipeline.offers import PHASE, PRIORITY, REST, Offer, Offers, ahead
from map_maker.history.pipeline.places import NONE, Places

DAYS, SEED, MIDSUMMER = 360, 77, 169
TEXT = """
title = "T"
scene = "S"
asks = "A"
truth = ["X"]
delay = "On {end}."
ends = [{when = "W", then = "t"}]
"""


def card(name: str, rules: str, about: str = "land") -> Card:
    found, = decode_cards(
        f'[[card]]\nid = "card-{name}"\nabout = ["{about}"]\n{rules}\n{TEXT}'.encode(), "test")
    return found


@dataclass
class Opened:
    world: World
    folder: Path

    def places(self, lines: dict[Identity, StandardDate | None] | None = None,
               date: tuple[int, int] = (132, 110)) -> tuple[Places, Ahead]:
        """The towns of a day and what makes offers there."""
        campaign, build, scenario = open_campaign(self.folder)
        day = StandardDate(*date, Precision.DAY)
        reading = read(replace(campaign, present=day), lines or {}, build, scenario)
        places = read_places(reading, scenario)
        return places, lambda cards: Offers(
            places, cards, ahead(reading.edited.rows, cards, places.day, DAYS), DAYS, MIDSUMMER,
            SEED)


type Ahead = Callable[[Sequence[Card]], Offers]


@pytest.fixture(scope="module")
def there(tmp_path_factory: pytest.TempPathFactory) -> Opened:
    world, folder = make_cards_world(), tmp_path_factory.mktemp("offers")
    build = write_world(world, folder / "vale.history", write_planet(world, folder / "planet"))
    new_campaign(build, folder / "game", "132/10", world.ids["h"])
    return Opened(world, folder / "game")


@pytest.fixture(scope="module")
def places(there: Opened) -> Places:
    return there.places()[0]


def on_day(places: Places, day: int, cards: Iterable[Card],
           near: tuple[np.ndarray, float] | None = None) -> Offers:
    """The offers of another day on which nothing has happened to the towns."""
    then = copy(places)
    then.day = day
    return Offers(then, cards, (), DAYS, MIDSUMMER, SEED, near)


def rows(offers: Iterable[Offer]) -> set[tuple[int, str, int, int]]:
    return {(offer.town, offer.card.id, offer.start, offer.end) for offer in offers}


CARDS = (card("often", "lasts = 25\napart = 12"), card("usual", "tests = {size = [150]}"),
         card("long", "rest = 2\nlasts = 60\napart = 30\ntests = {held = true}"),
         card("winter", 'season = ["early winter", "late winter"]\nlasts = 30\napart = 15'),
         card("rainy", 'season = ["rains"]\napart = 15'))


def test_a_turn_against_the_rule_worked_out_town_by_town(places: Places) -> None:
    for one in CARDS[:3]:
        turns = ceil(one.rest * DAYS / one.lasts)
        phase = int(chance.uniform(one.number, 0, PHASE, SEED) * one.lasts)
        for day in range(places.day, places.day + 400, 37):
            offers = on_day(places, day, [one])
            turn = (day + phase) // one.lasts
            fits = places.on[offers.fits[one.id].ok].tolist()
            draw = {town: chance.gumbel(int(places.key[town]) ^ one.number, turn // turns,
                                        PRIORITY, SEED) + 0.5 * log(places.size[town])
                    for town in fits}
            own = {town: int(chance.uniform(int(places.key[town]) ^ one.number, 0, REST, SEED)
                             * turns) for town in fits}
            has = {town for town in fits if own[town] == turn % turns and not any(
                draw[other] > draw[town] and places.between(town, other) <= one.apart
                for other in fits)}
            start = turn * one.lasts - phase
            assert rows(offers.all) == {(town, one.id, start, start + one.lasts) for town in has}
            assert all(offer.start <= day < offer.end for offer in offers.all)


def test_a_day_later_only_what_has_run_out_is_gone(places: Places) -> None:
    today = rows(on_day(places, places.day, CARDS).all)
    ran_out = 0
    for day in range(places.day + 1, places.day + 120):
        tomorrow = rows(on_day(places, day, CARDS).all)
        gone = today - tomorrow
        assert all(end == day for _, _, _, end in gone)
        assert all(start == day for _, _, start, _ in tomorrow - today)
        ran_out, today = ran_out + len(gone), tomorrow
    assert ran_out > 20


def test_rest_and_apart_over_ten_years(places: Places) -> None:
    seen: set[tuple[int, str, int, int]] = set()
    for day in range(places.day, places.day + 10 * DAYS, 25):
        seen |= rows(on_day(places, day, CARDS).all)
    lasts = {one.id: one for one in CARDS}
    by_town: dict[tuple[int, str], list[int]] = {}
    by_turn: dict[tuple[str, int], list[int]] = {}
    for town, name, start, _ in sorted(seen):
        by_town.setdefault((town, name), []).append(start)
        by_turn.setdefault((name, start), []).append(town)
    again = 0
    for (_, name), starts in by_town.items():
        one = lasts[name]
        assert all(b - a >= one.rest * DAYS for a, b in pairwise(starts))
        again += len(starts) - 1
    assert again > 50
    for (name, _), towns in by_turn.items():
        if not lasts[name].season:  # a season's turn is a year; below
            assert all(places.between(a, b) > lasts[name].apart
                       for a in towns for b in towns if a < b)
    assert {name for name, _ in by_turn} == set(lasts)


def test_a_season_begins_inside_its_part_of_the_year(places: Places) -> None:
    south = copy(places)
    south.lat = -places.lat
    for half, where in ((0, places), (180, south)):
        starts: dict[str, set[int]] = {}
        for day in range(places.day, places.day + DAYS, 10):
            for offer in on_day(where, day, CARDS[3:]).all:
                if places.lat[offer.town] < 0:
                    continue
                starts.setdefault(offer.card.id, set()).add((offer.start - half) % DAYS)
        # The winter's eighths, 45 days each, lie on both sides of midwinter, day 349.
        assert starts["card-winter"] <= {day % DAYS for day in range(304, 304 + 90 - 30 + 1)}
        assert len(starts["card-winter"]) > 5
        # The warm half is the wetter one here: 120 days round midsummer.
        assert starts["card-rainy"] <= set(range(109, 109 + 120 - 90 + 1))


def test_a_round_goes_from_town_to_town_of_one_kingdom(places: Places) -> None:
    tour = card("tour", "stops = 4\nlasts = 20\nrest = 1\napart = 150\ntests = {size = [100]}")
    visits: dict[tuple[int, int], dict[int, Offer]] = {}
    for day in range(places.day, places.day + 2 * DAYS, 5):
        offers = on_day(places, day, [tour])
        now = {(int(places.held[offer.town]), offer.turn): offer for offer in offers.all}
        assert len(now) == len(offers.all)  # one town at a time in a kingdom
        for of, offer in now.items():
            assert offer.stop is not None and offer.start <= day < offer.end
            assert not places.is_capital[offer.town]  # it comes from there and goes back
            visits.setdefault(of, {})[offer.stop[0]] = offer
        for offer in offers.coming:
            assert offer.start > day and offer.stop is not None and offer.stop[0] > 1
    whole = [stops for stops in visits.values() if set(stops) == {1, 2, 3, 4}]
    assert len(whole) >= 2
    for stops in whole:
        way = [stops[n] for n in (1, 2, 3, 4)]
        assert len({offer.town for offer in way}) == 4
        assert len({int(places.held[offer.town]) for offer in way}) == 1
        assert "before" not in way[0].found and "after" not in way[3].found
        for a, b in pairwise(way):
            assert b.start == a.end and places.between(a.town, b.town) >= 20
            assert a.found["after"] == b.town and b.found["before"] == a.town
            assert places.between(way[0].town, b.town) <= 75


def test_a_town_that_falls_loses_what_no_longer_fits_on_that_day(there: Opened) -> None:
    ever = card("ever", f"rest = {60 / DAYS}\nlasts = 60\napart = 1\ntests = {{client = true}}")
    (before, on_eve), (after, on_day_) = there.places(date=(132, 49)), there.places(
        date=(132, 50))
    fell = {after.towns[n] for n in after.on.tolist() if after.passed[n] == after.day}
    assert len(fell) >= 3
    eve = {before.towns[offer.town] for offer in on_eve([ever]).all}
    # A is a client of B, whose towns have no overlord.
    assert fell <= eve and {after.towns[offer.town] for offer in on_day_([ever]).all} == eve - fell


def test_an_event_brings_a_card_to_the_towns_that_passed_by_it(there: Opened) -> None:
    oath = card("oath", 'on = {kinds = ["conquest"], of = "town", days = [2, 60]}\napart = 1')
    fell = first_day(StandardDate(132, 50, Precision.DAY), DAYS)
    for day, there_now in ((51, False), (52, True), (109, True), (110, False)):
        places, offers = there.places(date=(132, day))
        found = [offer for offer in offers([oath]).all if offer.end == fell + 60]
        towns = {n for n in places.on.tolist() if places.passed[n] == fell}
        assert len(towns) >= 3
        assert {offer.town for offer in found} == (towns if there_now else set())
        for offer in found:
            assert offer.start == fell + 2
            assert places.kingdoms[offer.found["former"]] == there.world.ids["a"]
            assert places.events[offer.found["event"]].kind.value == "conquest"


def test_a_card_before_an_event_follows_the_forecast(there: Opened) -> None:
    oats = card("oats", 'on = {kinds = ["conquest"], km = [0, 60], days = [-40, 0]}\n'
                        "tests = {size = [10]}\napart = 25")
    coming = [there.world.ids[name] for name in there.world.ids if name.startswith("won_")]
    places, offers = there.places(date=(132, 20))

    def brought(found: Offers) -> list[Offer]:
        """The offers of the conquests near Hollow; there is another war."""
        assert all(offer.found["event"] >= len(places.events) for offer in found.all)
        return [offer for offer in found.all if found.events[offer.found["event"]].id in coming]

    first = brought(offers([oats]))
    fell = first_day(StandardDate(132, 50, Precision.DAY), DAYS)
    assert first and all(offer.end == fell for offer in first)
    # Shifted, they come later; cancelled, not at all.
    later: dict[Identity, StandardDate | None] = dict.fromkeys(
        coming, StandardDate(132, 100, Precision.DAY))
    assert not brought(there.places(later, (132, 20))[1]([oats]))
    moved = brought(there.places(later, (132, 70))[1]([oats]))
    assert moved and all(offer.end == fell + 50 for offer in moved)
    assert {offer.town for offer in moved} == {offer.town for offer in first}
    assert not brought(there.places(dict.fromkeys(coming), (132, 20))[1]([oats]))


def test_the_later_of_two_events_brings_the_card(there: Opened) -> None:
    smoke = card("smoke", 'on = {kinds = ["conquest", "abandoned", "founded"], km = [0, 500], '
                          "days = [0, 3000]}\napart = 1")
    _, offers = there.places(date=(132, 60))
    found = offers([smoke])
    towns = [offer.town for offer in found.all]
    assert len(towns) == len(set(towns)) > 50
    assert {found.events[offer.found["event"]].start.year for offer in found.all} == {132}


def test_what_lies_near_is_the_same_without_the_rest_of_the_world(places: Places) -> None:
    tour = card("tour", "stops = 3\nlasts = 40\napart = 100")
    town = int(places.on[len(places.on) // 2])
    for day in range(places.day, places.day + DAYS, 60):
        world = on_day(places, day, [*CARDS, tour])
        near = on_day(places, day, [*CARDS, tour], (places.xyz[town], 30))
        for a, b in ((world.all, near.all), (world.coming, near.coming)):
            assert ({row for row in rows(a) if places.between(town, row[0]) <= 30}
                    == {row for row in rows(b) if places.between(town, row[0]) <= 30})
        assert near.share == world.share


def test_the_order_of_a_page_and_of_the_cards(places: Places) -> None:
    cards = [card("b", "tests = {size = [10]}", "war"), card("a", "tests = {size = [10]}", "war"),
             card("c", "tests = {size = [900]}", "war"), card("d", "", "faith"),
             card("e", "stops = 3\napart = 400", "war"),
             card("f", 'on = {kinds = ["sack"], km = [0, 9], days = [0, 9]}', "law")]
    offers = on_day(places, places.day, cards)
    made = [Offer(one, 0, 0, 1, 0, 0, {}) for one in cards]
    assert [offer.card.id[-1] for offer in offers.ranked(made)] == ["f", "e", "d", "c", "a", "b"]
    assert rows(offers.all) == rows(on_day(places, places.day, cards[::-1]).all)
    assert [offer.town for offer in offers.all] == [
        offer.town for offer in on_day(places, places.day, cards[::-1]).all]


def test_what_else_fits_a_town(places: Places) -> None:
    offers = on_day(places, places.day, CARDS)
    for town in places.on[::20].tolist():
        also = offers.also(town)
        here = {offer.card.id for offer in offers.all if offer.town == town}
        fitting = {name for name, fits in (
            ("card-often", True), ("card-usual", places.size[town] >= 150),
            ("card-long", places.held[town] != NONE)) if fits}
        assert {offer.card.id for offer in also} == fitting - here
        assert all(offer.start == places.day for offer in also)
