"""Open the build of a campaign as the campaign has it (LW-G0): for its own commands
(``read``) and for the readers a build has too, the pages, the search, what the party knows,
the map and the player version (``play``).

The rows are read from the build's century folders, each file checked against the
manifest, up to the century of the last day asked for, or all of them when the campaign has
changed an event: what follows from it may stand in any. From the century the campaign began
in they are dated by ``pipeline/forecast.py``; of the centuries before it only the events
that last years are read, since what the others left behind stands in the facts.
"""

from collections.abc import Mapping
from dataclasses import dataclass, replace
from functools import cached_property
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from map_maker.history.adapters.build_files import (
    SCENARIO,
    HistoryBuild,
    is_build,
    read_build,
    read_lasting_events,
    read_resolved,
    read_rows,
    read_snapshot,
)
from map_maker.history.adapters.campaign_files import (
    CAMPAIGN,
    FORECAST,
    campaign_state,
    read_campaign,
    read_forecast,
)
from map_maker.history.adapters.scenario_files import planet_path, scenario_from_bytes
from map_maker.history.domain.campaign import Campaign
from map_maker.history.domain.dates import DurationUnit, Precision, StandardDate
from map_maker.history.domain.ids import Identity, key_number
from map_maker.history.domain.knowledge import century_of, event_end
from map_maker.history.domain.names import NAMES_STAGE, NameRow
from map_maker.history.domain.record import ENDS, Entity, EntityKind, Event
from map_maker.history.domain.scenario import Scenario
from map_maker.history.domain.state import CENTURY_YEARS, Snapshot
from map_maker.history.domain.text import (
    PAGES_STAGE,
    DateToken,
    NameToken,
    Part,
    parse_text,
    short_date,
)
from map_maker.history.pipeline import event_days, forecast, towns
from map_maker.history.pipeline.agenda import AHEAD_YEARS, Agenda
from map_maker.history.pipeline.campaign_world import World
from map_maker.history.pipeline.forecast import Dated, Edited, Forecast, Lines
from map_maker.history.pipeline.names import Names, renamings
from map_maker.history.pipeline.pages import CenturyRows, naming
from map_maker.history.pipeline.present import at_present
from map_maker.history.pipeline.telling import tell, under_way, without_ends
from map_maker.terrain.adapters.planet_load import verified_build
from map_maker.terrain.domain.seeds import stage_seed


def open_campaign(folder: Path) -> tuple[Campaign, HistoryBuild, Scenario]:
    """The campaign in ``folder`` and the build it is played on. When its present was put back by
    hand, the party is where it was then."""
    campaign = read_campaign(folder)
    campaign = campaign.on(campaign.present)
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


def planet_radius(build: HistoryBuild, scenario: Scenario) -> float:
    """The radius of the planet build a history was built on, in km."""
    planet = planet_path(scenario, build.path / SCENARIO)
    _, manifest = verified_build(planet, ())
    if manifest["build_sha256"] != build.planet_sha256:
        raise ValueError(f"The planet build at {planet} is not the one this history was "
                         "built on.")
    return float(manifest["world_frame"]["radius_km"])


def last_day(build: HistoryBuild, scenario: Scenario) -> StandardDate:
    """The last day of the build."""
    return StandardDate(build.centuries[-1].year, scenario.calendar.days_per_year,
                        Precision.DAY)


def in_years(date: StandardDate, years: int) -> StandardDate:
    return replace(date, year=date.year + years)


@dataclass(frozen=True, eq=False)
class Reading:
    """What a campaign reads of its build: the world at its present, the events of the build
    and the rows as the campaign's lines make them. ``past`` are all events of the centuries
    before the one it began in, when they were asked for, and ``named`` the things ``names``
    is worked out from, by their dates in the build."""

    world: World
    forecast: Forecast
    edited: Edited
    last: StandardDate
    days_per_year: int
    seed: int
    radius_km: float
    build: HistoryBuild
    rows: tuple[CenturyRows, ...]  # up to the present
    names: Names
    named: tuple[Entity, ...]
    past: Mapping[int, tuple[Event, ...]]
    sizes: Sizes

    @cached_property
    def recent(self) -> tuple[Event, ...]:
        """The events of the hundred years before the present, and older ones that still go
        on. Those of the century before the campaign began in, of which ``read`` takes only
        the lasting ones, are read here and have the days a campaign begun in it would give
        them."""
        campaign, days = self.world.campaign, self.days_per_year
        present = campaign.present
        events = {event.id: event for rows in self.rows for event in rows.events}
        for record in self.build.centuries:
            if record.year < campaign.began.year <= record.year + CENTURY_YEARS:
                before = forecast.with_days(
                    CenturyRows(record.year, *read_rows(self.build, record.year)), days,
                    stage_seed(self.build.seed, event_days.STAGE))
                old = CenturyRows(record.year, (), tuple(before.events.values()), ())
                named = forecast.cut((old,
                                      *(replace(rows, facts=()) for rows in self.edited.rows
                                        if rows.year >= present.year)), present)
                events |= {event.id: event for event in named[0].events}
        since = in_years(present, -CENTURY_YEARS)
        return tuple(event for event in events.values()
                     if event.start >= since or event_end(event, days) > present)

    @cached_property
    def agenda(self) -> Agenda:
        """The campaign's events."""
        return Agenda(self.world, self.edited, self.last, days_per_year=self.days_per_year,
                      seed=self.seed, radius_km=self.radius_km)

    def on(self, day: StandardDate) -> Reading:
        """This reading as it was on an earlier day of the campaign: nothing begun, named or
        done since is in it."""
        campaign = self.world.campaign.on(day)
        now = forecast.cut(self.edited.rows, day)
        names = self.names.with_history(renamings(f for rows in now for f in rows.facts))
        sizes = Sizes(self.build, campaign)
        return replace(self, rows=now, names=names, sizes=sizes, world=World(
            campaign, now, names, calendars=self.world.calendars, radius_km=self.radius_km,
            size=sizes))

    def with_lines(self, lines: Lines) -> Reading:
        """This reading by other lines that leave what is past as it is."""
        return replace(self, edited=self.forecast.edited(lines))


def read(campaign: Campaign, lines: Lines, build: HistoryBuild, scenario: Scenario,
         until: StandardDate | None = None, *, past: bool = False) -> Reading:
    """The campaign's world at its present and its events up to a day, ten years after the
    present unless given. ``lines`` are what the campaign holds of events. Names are told
    apart by distance, which needs the radius of the planet build the scenario names. ``past``:
    read also what was over before the campaign's first century."""
    days = scenario.calendar.days_per_year
    seed = stage_seed(build.seed, event_days.STAGE)
    until = until or in_years(campaign.present, AHEAD_YEARS)
    before: list[CenturyRows] = []
    every: dict[int, tuple[Event, ...]] = {}
    centuries: list[Dated] = []
    changed = dict(lines)  # the lines not known to give no more than an event's own day
    for record in build.centuries:
        if record.year >= until.year + CENTURY_YEARS and not changed:
            break
        entities, events, facts = read_rows(build, record.year,
                                            events=past or record.year >= campaign.began.year)
        if record.year < campaign.began.year:
            if past:
                every[record.year] = events
                events = tuple(event for event in events if event.lasts is not None
                               and event.lasts.unit is DurationUnit.YEARS)
            else:
                events = read_lasting_events(build, record.year)
            before.append(CenturyRows(record.year, entities, events, facts))
        else:
            century = forecast.with_days(CenturyRows(record.year, entities, events, facts), days,
                                         seed)
            centuries.append(century)
            changed = {event: start for event, start in changed.items()
                       if event not in century.events or century.events[event].start != start}
    ahead = Forecast(before, centuries, days)
    for event, start in lines.items():
        if event not in ahead.events or (start is not None and (start.day or 0) > days):
            raise ValueError(f"{FORECAST}: {event} is no event of the build on a day it has.")
    edited = ahead.edited(lines)
    now = forecast.cut(edited.rows, campaign.present)
    radius_km = planet_radius(build, scenario)
    # Every thing of these centuries is named, by its date in the build: one that begins later
    # takes no name from one before it, and a change of the forecast takes none from any. A
    # renaming holds once it has happened.
    named = tuple(e for rows in (*before, *(c.rows for c in centuries)) for e in rows.entities)
    names = naming(scenario, named, (f for c in now for f in c.facts),
                   stage_seed(build.seed, NAMES_STAGE), radius_km, renamed=True)
    world = World(campaign, now, names, calendars=scenario.calendar.by_user,
                  radius_km=radius_km, size=(sizes := Sizes(build, campaign)))
    return Reading(world, ahead, edited, last_day(build, scenario), days,
                   stage_seed(build.seed, PAGES_STAGE), radius_km, build, now, names, named,
                   every, sizes)


class Sizes:
    """The people of a town by the last snapshot before a campaign began, or for a town
    founded since by the first up to its present that holds it; None for one none holds."""

    def __init__(self, build: HistoryBuild, campaign: Campaign) -> None:
        before = century_of(campaign.began.year) - CENTURY_YEARS
        self._build = build
        self._years = [record.year for record in build.centuries
                       if before <= record.year < campaign.present.year]

    @cached_property
    def _by_number(self) -> tuple[dict[int, float], float]:
        found: dict[int, float] = {}
        middle = 0.0
        for n, year in enumerate(self._years):
            snapshot = read_snapshot(self._build, year)
            sizes = snapshot[towns.SIZE]
            for town, size in zip(snapshot[towns.IDENTITY].tolist(), sizes.tolist(), strict=True):
                found.setdefault(int(town), float(size))
            if n == 0 and len(sizes):
                middle = float(np.sort(sizes)[len(sizes) // 2])
        return found, middle

    def __call__(self, town: Identity) -> float | None:
        # A snapshot knows towns by the numbers of generated identities.
        return self._by_number[0].get(key_number(town)) if town.generated else None

    def or_middle(self, town: Identity) -> float:
        """That of a town no snapshot holds yet is taken as the middling one of the first, as on
        the map (``present.at_present``)."""
        size = self(town)
        return self._by_number[1] if size is None else size


# What every reader takes of a campaign


@dataclass(frozen=True, eq=False)
class Played:
    """A campaign as its readers take it: the rows of its build up to its present
    (``telling.tell``), the names of its things and the owner's text of them."""

    campaign: Campaign
    build: HistoryBuild
    scenario: Scenario
    reading: Reading
    rows: tuple[CenturyRows, ...]
    texts: Mapping[Identity, str]
    begun: frozenset[Identity]  # the things and events of the rows

    def known(self, identity: Identity) -> bool:
        """Whether an identity is a thing or an event that has begun, or a people, a race or a
        deity of the scenario."""
        return identity in self.begun or identity in self._always

    @cached_property
    def _always(self) -> frozenset[Identity]:
        return frozenset((*(race.id for race in self.scenario.races),
                          *(p.id for race in self.scenario.races for p in race.peoples),
                          *(deity.id for deity in self.scenario.deities)))

    @property
    def present(self) -> StandardDate:
        return self.campaign.present

    @property
    def names(self) -> Names:
        return self.reading.names

    @property
    def name_rows(self) -> tuple[NameRow, ...]:
        """The names the owner has set, without those that things bear only later."""
        return tuple(row for row in self.scenario.names
                     if row.start is None or row.start <= self.present.year)

    @property
    def days_per_year(self) -> int:
        return self.reading.days_per_year

    @property
    def pages_seed(self) -> int:
        return self.reading.seed

    @property
    def radius_km(self) -> float:
        return self.reading.radius_km

    def state(self, xyz: NDArray[np.float64]) -> Snapshot:
        """The snapshot at the present, on the mesh nodes ``xyz`` of the planet."""
        return at_present(self.rows, self.campaign.began, self.present,
                          lambda year: read_snapshot(self.build, year),
                          [faith.id for faith in self.scenario.faiths], xyz)

    def on(self, day: StandardDate) -> Played:
        """The campaign as its readers took it on an earlier day."""
        if self.campaign.on(day) == self.campaign:
            return self
        return played_by(self.reading.on(day), self.scenario)

    def told(self) -> tuple[tuple[CenturyRows, ...], frozenset[Identity]]:
        """The rows as pages and search tell them, and the events under way."""
        return without_ends(self.rows, self.present, self.days_per_year)


def is_campaign(path: Path) -> bool:
    """Whether a path is the folder of a campaign rather than a build."""
    if path.name == CAMPAIGN and path.is_file():
        raise ValueError(f"{path} is a file of a campaign: give its folder, {path.parent}.")
    return (path / CAMPAIGN).is_file()


def campaign_key(folder: Path) -> str:
    """What the caches of the campaign in ``folder`` are made from (``campaign_state``)."""
    campaign, _, _ = open_campaign(folder)
    return campaign_state(campaign, read_forecast(folder))


def check_output(output: Path, own: Path | None = None) -> None:
    """Refuse a folder to write into that is or lies in a build or a campaign, whose files are
    its own. ``own`` is the place there that such files have."""
    target = output.resolve()
    if own is not None and target == own.resolve():
        return
    for folder in (target, *target.parents):
        what = "campaign" if is_campaign(folder) else "build" if is_build(folder) else None
        if what is not None:
            raise ValueError(f"{output} belongs to the {what} {folder}, so nothing was written: "
                             "give a folder outside it.")


def play(folder: Path, day: StandardDate | None = None) -> Played:
    """The campaign in ``folder`` for its readers: no row it tells lies ahead of its present, or
    of an earlier ``day``. Its reading holds the years ahead that the page of the world now
    looks at."""
    campaign, build, scenario = open_campaign(folder)
    if day is not None:
        campaign = replace(campaign, present=day)
    return play_campaign(campaign, read_forecast(folder), build, scenario)


def play_campaign(campaign: Campaign, lines: Lines, build: HistoryBuild, scenario: Scenario
                  ) -> Played:
    """A campaign for its readers as it would be with these lines of its forecast."""
    return played_by(read(campaign, lines, build, scenario, past=True), scenario)


def played_by(reading: Reading, scenario: Scenario) -> Played:
    """What the readers of a campaign take of a reading that holds its whole past."""
    campaign, build = reading.world.campaign, reading.build
    rows = tell((replace(rows, events=reading.past.get(rows.year, rows.events))
                 for rows in reading.edited.rows), reading.edited.built, began=campaign.began,
                present=campaign.present, days_per_year=reading.days_per_year)
    begun = frozenset(
        thing.id for century in rows for thing in (*century.entities, *century.events))

    def known(identity: Identity) -> bool:
        return identity in begun or identity.kind in (
            EntityKind.RACE, EntityKind.PEOPLE, EntityKind.DEITY)

    ending = {event.id for century in rows for event in century.events
              if under_way(event, campaign.present, reading.days_per_year)}
    over = {event.who[0].id for century in rows for event in century.events
            if event.kind in ENDS and event.who}

    def come(row: Identity, part: Part) -> bool:
        """Whether what a part of a text names has begun, or the end it tells has come."""
        if isinstance(part, NameToken):
            return known(part.id)
        return not isinstance(part, DateToken) or (
            row not in ending if part.name == "end" else part.name != "ended" or row in over)

    # The owner's text of a thing waits for everything it names.
    texts = {row.id: row.text for row in scenario.text if known(row.id) and all(
        come(row.id, part) for part in parse_text(row.text))}
    return Played(campaign, build, scenario, reading, rows, texts, begun)
