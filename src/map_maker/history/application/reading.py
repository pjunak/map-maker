"""Open the build of a campaign as the campaign has it (LW-G0).

The rows are read from the build's century folders, each file checked against the
manifest, up to the century of the last day asked for. From the century the campaign began in they
are dated by ``pipeline/forecast.py``; of the centuries before it only the events that
last years are read, since what the others left behind stands in the facts.
"""

from collections.abc import Callable, Mapping
from dataclasses import replace
from pathlib import Path

import numpy as np

from map_maker.history.adapters.build_files import (
    SCENARIO,
    HistoryBuild,
    read_build,
    read_lasting_events,
    read_resolved,
    read_rows,
    read_snapshot,
)
from map_maker.history.adapters.campaign_files import CAMPAIGN, read_campaign
from map_maker.history.adapters.scenario_files import scenario_from_bytes
from map_maker.history.application.find import planet_radius
from map_maker.history.domain.campaign import Campaign
from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ids import Identity, key_number
from map_maker.history.domain.names import NAMES_STAGE
from map_maker.history.domain.scenario import Scenario
from map_maker.history.domain.state import CENTURY_YEARS
from map_maker.history.domain.text import PAGES_STAGE, short_date
from map_maker.history.pipeline import event_days, forecast, towns
from map_maker.history.pipeline.agenda import AHEAD_YEARS, Agenda
from map_maker.history.pipeline.campaign_world import World
from map_maker.history.pipeline.pages import CenturyRows, naming
from map_maker.terrain.domain.seeds import stage_seed


def open_campaign(folder: Path) -> tuple[Campaign, HistoryBuild, Scenario]:
    """The campaign in ``folder`` and the build it is played on."""
    campaign = read_campaign(folder)
    build = read_build(folder / campaign.build)
    if build.build_sha256 != campaign.build_sha256:
        raise ValueError(f"{folder} was begun on another build than the one now at "
                         f"{build.path}; begin a new campaign.")
    scenario = scenario_of(build)
    try:
        for date in (campaign.began, campaign.present):
            check_day(build, scenario, date)
    except ValueError as error:
        raise ValueError(f"{folder / CAMPAIGN}: {error}") from None
    return campaign, build, scenario


def check_day(build: HistoryBuild, scenario: Scenario, date: StandardDate) -> None:
    """Refuse a day no campaign on the build can be on: one in its first century, before
    which there is no snapshot, one after its last year or one the year does not have."""
    first, last = build.centuries[0].year + 1, build.centuries[-1].year
    days = scenario.calendar.days_per_year
    if not first <= date.year <= last or not 1 <= (date.day or 0) <= days:
        raise ValueError(f"A campaign on this build plays in the years {first} to {last}, "
                         f"after its first century, on days 1 to {days}, not on "
                         f"{short_date(date)}.")


def scenario_of(build: HistoryBuild) -> Scenario:
    return scenario_from_bytes(read_resolved(build), str(build.path / SCENARIO))


def last_day(build: HistoryBuild, scenario: Scenario) -> StandardDate:
    """The last day of the build."""
    return StandardDate(build.centuries[-1].year, scenario.calendar.days_per_year,
                        Precision.DAY)


def in_years(date: StandardDate, years: int) -> StandardDate:
    return replace(date, year=date.year + years)


def read_agenda(campaign: Campaign, kept: Mapping[Identity, StandardDate],
                build: HistoryBuild, scenario: Scenario,
                until: StandardDate | None = None) -> Agenda:
    """The campaign's world at its present and its events up to a day, ten years after the
    present unless given. ``kept`` are the dates the campaign holds. Names are told apart by
    distance, which needs the radius of the planet build the scenario names."""
    days = scenario.calendar.days_per_year
    seed = stage_seed(build.seed, event_days.STAGE)
    until = until or in_years(campaign.present, AHEAD_YEARS)
    rows: list[CenturyRows] = []
    built: dict[Identity, StandardDate] = {}
    for record in build.centuries:
        if record.year >= until.year + CENTURY_YEARS:
            break
        entities, events, facts = read_rows(build, record.year,
                                            events=record.year >= campaign.began.year)
        if record.year < campaign.began.year:
            events = read_lasting_events(build, record.year)
            rows.append(CenturyRows(record.year, entities, events, facts))
        else:
            century = forecast.dated(CenturyRows(record.year, entities, events, facts), days,
                                     seed, kept)
            rows.append(century.rows)
            built |= century.built
    now = forecast.cut(rows, campaign.present)
    radius_km = planet_radius(build, scenario)
    # Every thing of these centuries is named: one that begins later takes no name from one
    # before it. A renaming holds once it has happened.
    names = naming(scenario, (e for c in rows for e in c.entities),
                   (f for c in now for f in c.facts), stage_seed(build.seed, NAMES_STAGE),
                   radius_km, renamed=True)
    world = World(campaign, now, names, calendars=scenario.calendar.by_user,
                  radius_km=radius_km, size=_sizes(build, campaign.began.year))
    return Agenda(world, rows, built, last_day(build, scenario), days_per_year=days,
                  seed=stage_seed(build.seed, PAGES_STAGE), radius_km=radius_km)


def _sizes(build: HistoryBuild, began: int) -> Callable[[Identity], float | None]:
    """The people of a town by the last snapshot before the campaign began, or for a town
    founded since by the first that holds it; None for one no snapshot holds."""
    before = (began - 1) // CENTURY_YEARS * CENTURY_YEARS

    def size(town: Identity) -> float | None:
        if not town.generated:
            return None  # a snapshot knows towns by the numbers of generated identities
        for year in (record.year for record in build.centuries if record.year >= before):
            snapshot = read_snapshot(build, year)
            row = np.flatnonzero(snapshot[towns.IDENTITY] == np.uint64(key_number(town)))
            if len(row):
                return float(snapshot[towns.SIZE][row[0]])
        return None

    return size
