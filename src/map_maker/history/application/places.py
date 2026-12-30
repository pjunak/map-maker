"""The towns of a history build at a campaign's present, to ask tests of (LW-K1)."""

from map_maker.history.adapters.build_files import SCENARIO, read_snapshot
from map_maker.history.adapters.ground import read_land
from map_maker.history.adapters.scenario_files import planet_path
from map_maker.history.application.reading import Reading
from map_maker.history.domain.dates import first_day
from map_maker.history.domain.scenario import Scenario
from map_maker.history.domain.state import CENTURY_YEARS, Snapshot
from map_maker.history.pipeline.places import Places


def snapshot_years(reading: Reading) -> tuple[int, ...]:
    """The snapshots a campaign knows its towns by: the last before it began, as the page
    of the world now does, and those after it up to the end of the present's century, for
    towns founded since."""
    campaign = reading.world.campaign
    first = (campaign.began.year - 1) // CENTURY_YEARS * CENTURY_YEARS
    return tuple(record.year for record in reading.build.centuries
                 if first <= record.year < campaign.present.year + CENTURY_YEARS)


def read_places(reading: Reading, scenario: Scenario) -> Places:
    """The towns of the campaign's world at its present, with their land."""
    build, years = reading.build, snapshot_years(reading)
    earlier: Snapshot | None = None
    if any(record.year == years[0] - CENTURY_YEARS for record in build.centuries):
        earlier = read_snapshot(build, years[0] - CENTURY_YEARS)
    planet = planet_path(scenario, build.path / SCENARIO)
    return Places(
        reading.rows, reading.recent, [read_snapshot(build, year) for year in years], earlier,
        [faith.id for faith in scenario.faiths], lambda nodes: read_land(planet, nodes),
        day=first_day(reading.world.present, reading.days_per_year),
        days_per_year=reading.days_per_year, radius_km=reading.radius_km)
