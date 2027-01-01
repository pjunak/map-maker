"""The local events of a campaign, or of a build on a day (ADR-0174, LW-G6).

Offers are worked out when they are asked for, by ``history cards`` and for the page of the
world now. Only what the game master pins, dismisses or plays is stored, by the campaign. A
build is read as a campaign that begins on the day asked for, so both go one way.
"""

from collections.abc import Sequence
from dataclasses import dataclass, replace
from functools import cache, partial
from math import inf
from pathlib import Path

from map_maker.history.adapters.build_files import (
    read_build,
    read_rows,
    read_snapshot,
)
from map_maker.history.adapters.campaign_files import (
    CAMPAIGN,
    read_campaign,
    read_forecast,
    read_kept,
)
from map_maker.history.adapters.card_files import LIBRARY, read_cards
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
from map_maker.history.domain.dates import parse_date
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.knowledge import century_of
from map_maker.history.domain.names import NAMES_STAGE
from map_maker.history.domain.persons import Person
from map_maker.history.domain.record import EntityKind
from map_maker.history.domain.scenario import Scenario
from map_maker.history.domain.selectors import Point
from map_maker.history.pipeline.card_words import Teller
from map_maker.history.pipeline.kept_cards import Kept
from map_maker.history.pipeline.local_events import NEAR_KM, Local, LocalEvents
from map_maker.history.pipeline.names import generate
from map_maker.history.pipeline.offers import STAGE, Offers, ahead
from map_maker.history.pipeline.places import unit
from map_maker.history.pipeline.trades import tables
from map_maker.terrain.domain.seeds import stage_seed

OWN = "cards"  # the folder of the owner's cards in a campaign
RESIDENTS = 400  # so many of a town's list may have a part


class Locals:
    """The local events of a campaign at its present, seen from any of its places: its towns,
    their residents and their names are read once."""

    def __init__(self, reading: Reading, scenario: Scenario, cards: Sequence[Card]) -> None:
        self.reading, self.scenario, self.cards = reading, scenario, cards
        self._places = read_places(reading, scenario)
        self._names = ResidentNames(scenario, stage_seed(reading.build.seed, NAMES_STAGE))
        self._folk = cache(partial(townsfolk, reading, scenario))

    def about(self, place: Identity | None = None, *, near: float | None = None,
              only: str | None = None) -> Local:
        """The offers as they are seen from a town, or from the campaign's place. ``near`` is
        how many km about it will be asked for; without it the offers are the world's. ``only``:
        of one card."""
        reading, places, days = self.reading, self._places, self.reading.days_per_year
        world = reading.world if place is None else reading.world.at(place)
        cards = [card for card in self.cards if only in (None, card.id)]
        offers = Offers(
            places, cards, ahead(reading.edited.rows, cards, places.day, days), days,
            round(self.scenario.settings.refine.midsummer * days),
            stage_seed(reading.build.seed, STAGE),
            None if near is None else (unit(world.here.lon, world.here.lat), near))
        first = first_century(self.scenario, min(
            (offer.start // days for offer in (*offers.all, *offers.coming)),
            default=world.present.year))
        return Local(world, offers, Teller(
            offers, lambda town, year: self._folk(first).listing(town, year, RESIDENTS).persons,
            world.name, self._names.of))


def townsfolk(reading: Reading, scenario: Scenario, first: int) -> Townsfolk:
    """The residents of the towns, from the centuries from ``first`` on. The events are those
    of the campaign: a town that the game master saved from being given up keeps its people.
    What is moved or cancelled changes nobody who lives before its year."""
    build, last = reading.build, snapshot_years(reading)[-1]
    began = reading.world.campaign.began.year
    own = {rows.year: rows.events for rows in reading.edited.rows if rows.year >= began}
    starts = {event.id: event.start.year for events in own.values() for event in events}
    return Townsfolk(
        build, scenario, (row for rows in reading.rows for row in rows.entities),
        [(read_snapshot(build, record.year),
          own[record.year] if record.year in own else read_rows(build, record.year)[1])
         for record in build.centuries if first <= record.year <= last],
        (event for event in reading.edited.events.values()
         if century_of(event.start.year) >= began and starts.get(event.id) != event.start.year))


def cards_of(scenario: Scenario, own: Path | None) -> tuple[Card, ...]:
    """The cards that come with the tool and the owner's in the folder ``own``. They may name
    the trades of the scenario."""
    if own is not None and not own.is_dir():
        raise ValueError(f"{own} is no folder of cards.")
    trades = tables(scenario)[0]
    return read_cards((LIBRARY,) if own is None else (LIBRARY, own),
                      [trade.id for trade in (*trades.rows, *trades.common)])


def own_cards(folder: Path, campaign: Campaign) -> Path | None:
    """The folder of the owner's cards for the campaign in ``folder``: the one it names, or
    ``cards`` in it if there is one."""
    if campaign.cards is not None:
        return folder / campaign.cards
    return folder / OWN if (folder / OWN).is_dir() else None


def local_events(folder: Path, reading: Reading, scenario: Scenario) -> LocalEvents:
    """What goes on about the party of the campaign in ``folder``, as much as the page of the
    world now takes."""
    cards = cards_of(scenario, own_cards(folder, reading.world.campaign))
    return Locals(reading, scenario, cards).about(near=NEAR_KM).events(
        NEAR_KM, whole=False, kept=read_kept(folder))


class ResidentNames:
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


@dataclass(frozen=True)
class Opened:
    """The offers about a place, how many km about it were asked for, and what the campaign
    keeps, if they are a campaign's."""

    local: Local
    km: float
    kept: tuple[Kept, ...] = ()

    def events(self) -> LocalEvents:
        """All that goes on there."""
        return self.local.events(self.km, whole=True, kept=self.kept)


def open_kept(folder: Path) -> Opened:
    """The offers about the party of the campaign in ``folder`` and what it keeps."""
    read_campaign(folder)  # a build has no party
    return open_local(folder)


def open_local(source: Path, *, near: str | None = None, date: str | None = None,
               cards: Path | None = None, world: bool = False) -> Opened:
    """The offers about a place. ``source`` is a campaign, which gives the place, the day and
    the owner's cards unless others are given, or a build, which needs the first two.
    ``cards`` is a folder of the owner's cards. ``world``: all offers of the world and not only
    those near."""
    place, km = (None, NEAR_KM) if near is None else parse_place(near)
    kept: tuple[Kept, ...] = ()
    if (source / CAMPAIGN).is_file():
        campaign, build, scenario = open_campaign(source)
        lines, kept = read_forecast(source), read_kept(source)
        cards = own_cards(source, campaign) if cards is None else cards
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
    found = cards_of(scenario, cards)
    reading = read(campaign, lines, build, scenario)
    if isinstance(campaign.place, Identity):
        reading.world.check(campaign.place)
    return Opened(Locals(reading, scenario, found).about(near=None if world else km), km, kept)
