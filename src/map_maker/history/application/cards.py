"""The local events of a campaign, or of a build on a day (ADR-0174, LW-G6).

Offers are worked out when they are asked for, by ``history cards`` and for the page of the
world now, and are stored nowhere. A build is read as a campaign that begins on the day asked
for, so both go one way.
"""

from collections.abc import Callable, Sequence
from dataclasses import replace
from functools import cache
from math import inf
from pathlib import Path

from map_maker.history.adapters.build_files import (
    read_build,
    read_rows,
    read_snapshot,
)
from map_maker.history.adapters.campaign_files import CAMPAIGN, read_forecast
from map_maker.history.adapters.card_files import LIBRARY, read_cards
from map_maker.history.application.knowledge import parse_date
from map_maker.history.application.people import Townsfolk, first_century
from map_maker.history.application.places import read_places, snapshot_years
from map_maker.history.application.reading import (
    Reading,
    check_day,
    open_campaign,
    read,
    scenario_of,
)
from map_maker.history.domain.campaign import Campaign, Party
from map_maker.history.domain.cards import Card
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.names import NAMES_STAGE
from map_maker.history.domain.persons import Person
from map_maker.history.domain.record import EntityKind
from map_maker.history.domain.scenario import Scenario
from map_maker.history.domain.selectors import Point
from map_maker.history.pipeline.card_words import Teller
from map_maker.history.pipeline.local_events import NEAR_KM, Local, LocalEvents
from map_maker.history.pipeline.names import generate
from map_maker.history.pipeline.offers import STAGE, Offers, ahead
from map_maker.history.pipeline.places import unit
from map_maker.history.pipeline.trades import tables
from map_maker.terrain.domain.seeds import stage_seed

RESIDENTS = 400  # so many of a town's list may have a part


def local(reading: Reading, scenario: Scenario, cards: Sequence[Card], near: float | None = None
          ) -> Local:
    """The offers of a campaign at its present, as they are seen from its place. ``near`` is
    how many km about it will be asked for; without it the offers are the world's."""
    build, days, here = reading.build, reading.days_per_year, reading.world.here
    places = read_places(reading, scenario)
    offers = Offers(
        places, cards, ahead(reading.edited.rows, cards, places.day, days), days,
        round(scenario.settings.refine.midsummer * days), stage_seed(build.seed, STAGE),
        None if near is None else (unit(here.lon, here.lat), near))
    first = min((offer.start // days for offer in (*offers.all, *offers.coming)),
                default=reading.world.present.year)
    folk = _folk(reading, scenario, first_century(scenario, first))
    names = _Names(scenario, stage_seed(build.seed, NAMES_STAGE))
    return Local(reading.world, offers, Teller(
        offers, lambda town, year: folk().listing(town, year, RESIDENTS).persons,
        reading.world.name, names.of))


def local_events(reading: Reading, scenario: Scenario) -> LocalEvents:
    """What goes on about the party, as much as the page of the world now takes."""
    return local(reading, scenario, _cards(scenario, LIBRARY), NEAR_KM).events(
        NEAR_KM, whole=False)


def _cards(scenario: Scenario, folder: Path) -> tuple[Card, ...]:
    """The cards of a folder, which may name the trades of the scenario."""
    trades = tables(scenario)[0]
    return read_cards(folder, [trade.id for trade in (*trades.rows, *trades.common)])


def _folk(reading: Reading, scenario: Scenario, first: int) -> Callable[[], Townsfolk]:
    """The residents of the towns, from the centuries from ``first`` on, read when the first
    of them is asked for. The events are those of the campaign: a town that the game master
    saved from being given up keeps its people."""
    build, last = reading.build, snapshot_years(reading)[-1]
    began = reading.world.campaign.began.year
    own = {rows.year: rows.events for rows in reading.edited.rows if rows.year >= began}
    return cache(lambda: Townsfolk(
        build, scenario, (row for rows in reading.rows for row in rows.entities),
        [(read_snapshot(build, record.year),
          own[record.year] if record.year in own else read_rows(build, record.year)[1])
         for record in build.centuries if first <= record.year <= last]))


class _Names:
    """What residents are called, in the sounds of their people."""

    def __init__(self, scenario: Scenario, seed: int) -> None:
        sets = {sounds.id: sounds for sounds in scenario.sounds}
        self._sounds = {people.id: sets[people.sounds] for race in scenario.races
                        for people in race.peoples if people.sounds is not None}
        self._seed = seed

    def of(self, person: Person) -> tuple[str, str]:
        """The first and the family name of a person."""
        sounds = self._sounds[person.people]
        return (generate(person.id, sounds, EntityKind.PERSON, self._seed),
                generate(person.family, sounds, EntityKind.FAMILY, self._seed))


# The command


def parse_place(text: str) -> tuple[Identity | Point, float]:
    """A place and the km about it, written ``town,km`` or ``lon,lat,km``."""
    parts = text.split(",")
    try:
        if len(parts) == 2:
            return Identity.parse(parts[0]), _km(parts[1])
        lon, lat, km = parts
        return Point(float(lon), float(lat)), _km(km)
    except ValueError as error:
        raise ValueError(f"A place is written town,km or lon,lat,km, not {text!r} ({error}).") \
            from None


def _km(text: str) -> float:
    km = float(text)
    if not 0 <= km < inf:
        raise ValueError(f"{text} is no distance")
    return km


def open_local(source: Path, *, near: str | None = None, date: str | None = None,
               cards: Path | None = None, world: bool = False) -> tuple[Local, float]:
    """The offers about a place, and how many km about it were asked for. ``source`` is a
    campaign, which gives the place and the day unless others are given, or a build, which
    needs both. ``world``: all offers of the world and not only those near."""
    place, km = (None, NEAR_KM) if near is None else parse_place(near)
    if (source / CAMPAIGN).is_file():
        campaign, build, scenario = open_campaign(source)
        lines = read_forecast(source)
        if place is not None:
            campaign = replace(campaign, place=place)
        if date is not None:
            campaign = replace(campaign, present=parse_date(date, scenario.calendar.days_per_year))
            check_day(build, scenario, campaign.present)
    else:
        if place is None or date is None:
            raise ValueError("A build needs a place (--near) and a day (--date); a campaign has "
                             "both.")
        build = read_build(source)
        scenario, lines = scenario_of(build), {}
        day = parse_date(date, scenario.calendar.days_per_year)
        check_day(build, scenario, day)
        home = place if isinstance(place, Identity) else Identity(EntityKind.TOWN, "0" * 12)
        campaign = Campaign(".", build.build_sha256, day, day, place, (home,), Party(), "0" * 64)
    reading = read(campaign, lines, build, scenario)
    if isinstance(campaign.place, Identity):
        reading.world.check(campaign.place)
    found = _cards(scenario, LIBRARY if cards is None else cards)
    if not found:
        raise ValueError(f"{cards} holds no cards.")
    return local(reading, scenario, found, None if world else km), km
