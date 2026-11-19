"""The residents of a town in a history build (ADR-0164, LW-D2).

A town's history is read from the build: its row in each century's snapshot (found by
the town table's ``identity``) with its size, whether it is a capital (``seat``) and
whether a stronghold stands at it (``fort``); its entity row, whose ``port`` tag makes
it a port; the years of its ``founded``, ``resettled`` and ``abandoned`` events; and
every event whose effects took its people. A ``town_damage`` on the town removes half
its share at once; a ``people`` effect whose extent holds the town's place removes its
share. The peoples are the scenario's. Nothing is written into the build.
"""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from math import asin, cos, radians, sin, sqrt
from pathlib import Path

import numpy as np

from map_maker.history.adapters.build_files import (
    HistoryBuild,
    read_build,
    read_century,
    read_resolved,
)
from map_maker.history.adapters.scenario_files import planet_path, scenario_from_bytes
from map_maker.history.domain.ids import Identity, cell_of
from map_maker.history.domain.overrides import Area
from map_maker.history.domain.persons import (
    STAGE,
    TRAITS,
    Person,
    Sex,
    family_identity,
    person_identity,
)
from map_maker.history.domain.record import Entity, EntityKind, Event, EventKind, Lever, Place
from map_maker.history.domain.scenario import Scenario
from map_maker.history.domain.selectors import Point
from map_maker.history.domain.state import CENTURY_YEARS, TOWN, Column, Snapshot
from map_maker.history.pipeline import towns
from map_maker.history.pipeline.residents import (
    Blow,
    PeopleOf,
    TownHistory,
    residents,
    traits,
)
from map_maker.history.pipeline.town_records import key_number
from map_maker.history.pipeline.trades import occupations, tables
from map_maker.terrain.adapters.planet_load import verified_build
from map_maker.terrain.domain.seeds import stage_seed

IDENTITY = Column(TOWN, "identity", np.dtype(np.uint64))
"""The town's identity as the key number of its generated key; read here, written by
the rule of towns."""

_STANDING = (EventKind.FOUNDED, EventKind.RESETTLED, EventKind.ABANDONED)


@dataclass(frozen=True)
class TownList:
    """The residents of a town in a year, in the list's order, and its size then."""

    town: Identity
    year: int
    size: float
    persons: tuple[Person, ...]


def peoples(scenario: Scenario) -> tuple[PeopleOf, ...]:
    """The scenario's peoples with their lifespans and the traits persons read."""
    found = tuple(
        PeopleOf(people.id, race.traits_of(people)["lifespan"],
                 {trait: race.traits_of(people)[trait] for trait in TRAITS})
        for race in scenario.races for people in race.peoples
    )
    if not found:
        raise ValueError("The scenario names no people; persons need at least one.")
    return found


def _row(snapshot: Snapshot, town: Identity) -> int | None:
    table = snapshot.table(TOWN)
    if not table.rows:
        return None
    if not snapshot.has(IDENTITY):
        raise ValueError(f"The towns of century {snapshot.year} have no identity column.")
    found = np.flatnonzero(snapshot[IDENTITY] == np.uint64(key_number(town)))
    return int(found[0]) if len(found) else None


def _distance_km(a: Point, b: Point, radius_km: float) -> float:
    phi_a, phi_b = radians(a.lat), radians(b.lat)
    half = sin((phi_b - phi_a) / 2) ** 2
    half += cos(phi_a) * cos(phi_b) * sin(radians(b.lon - a.lon) / 2) ** 2
    return 2 * radius_km * asin(min(1.0, sqrt(half)))


def _holds(target: Identity | Place, town: Identity, at: Point,
           regions: Mapping[Identity, Area], places: Mapping[Identity, Place],
           radius_km: Callable[[], float], why: str) -> bool:
    """Whether the extent of an effect's target holds the town's place."""
    if isinstance(target, Identity):
        if target == town:
            return True
        return target in regions and regions[target].holds(at, radius_km())
    if target.cells:
        return any(cell_of(at.lon, at.lat, cell.level) == cell for cell in target.cells)
    if target.km is not None:
        if target.at == town:
            return True
        centre = target if target.lon is not None else places.get(target.at) if (
            target.at is not None) else None
        if centre is None or centre.lon is None or centre.lat is None:
            raise ValueError(f"{why}: the centre {target.at} of a circle has no position.")
        return _distance_km(at, Point(centre.lon, centre.lat), radius_km()) <= target.km
    if target.at is not None:
        return target.at == town or (target.at in regions and regions[target.at].holds(
            at, radius_km()))
    return False


def _blow(event: Event, town: Identity, at: Point, regions: Mapping[Identity, Area],
          places: Mapping[Identity, Place], radius_km: Callable[[], float]) -> Blow | None:
    kept = 1.0
    for effect in event.effects:
        share = effect.numbers.get("share")
        if not isinstance(share, int | float) or isinstance(share, bool):
            continue
        if effect.lever is Lever.TOWN_DAMAGE and (
                effect.target == town or (isinstance(effect.target, Place)
                                          and effect.target.at == town)):
            kept *= 1 - min(max(float(share), 0.0), 1.0) / 2
        elif effect.lever is Lever.PEOPLE and _holds(effect.target, town, at, regions, places,
                                                     radius_km, str(event.id)):
            kept *= 1 - min(max(float(share), 0.0), 1.0)
    if kept == 1.0:
        return None
    return Blow(event.id, event.kind.value, event.start.year, 1 - kept)


def _radius(build: HistoryBuild, scenario: Scenario) -> Callable[[], float]:
    """The planet's radius in km, read from its build only when a circle needs it."""
    found: list[float] = []

    def radius_km() -> float:
        if not found:
            planet = planet_path(scenario, build.path / "scenario.resolved.json")
            _, manifest = verified_build(planet, ())
            if manifest["build_sha256"] != build.planet_sha256:
                raise ValueError(f"The planet build at {planet} is not the one this history "
                                 "was built on.")
            found.append(float(manifest["world_frame"]["radius_km"]))
        return found[0]

    return radius_km


def town_history(build: HistoryBuild, scenario: Scenario, town: Identity) -> TownHistory:
    """What the residents of ``town`` are worked out from, read from the build."""
    if town.kind != EntityKind.TOWN or not town.generated:
        raise ValueError(f"{town} is not a generated town.")
    centuries = [read_century(build, record.year) for record in build.centuries]
    years = np.array([century.snapshot.year for century in centuries], dtype=np.int64)
    size = np.zeros(len(years))
    capital = np.zeros(len(years), dtype=bool)
    stronghold = np.zeros(len(years), dtype=bool)
    for n, century in enumerate(centuries):
        row = _row(century.snapshot, town)
        if row is not None:
            size[n] = float(century.snapshot[towns.SIZE][row])
            capital[n] = bool(century.snapshot[towns.SEAT][row] > 0)
            stronghold[n] = bool(century.snapshot[towns.FORT][row])
    entities: dict[Identity, Entity] = {row.id: row for century in centuries
                                        for row in century.entities}
    if town not in entities:
        raise ValueError(f"The build has no town {town}.")
    where = entities[town].where
    if where.lon is None or where.lat is None:
        raise ValueError(f"{town} has no position in the record.")
    at = Point(where.lon, where.lat)
    places = {identity: row.where for identity, row in entities.items()}
    regions, radius_km = scenario.regions, _radius(build, scenario)
    marks: dict[EventKind, list[int]] = {kind: [] for kind in _STANDING}
    blows: list[Blow] = []
    for century in centuries:
        for event in century.events:
            if event.kind in marks and any(p.id == town for p in event.who):
                marks[event.kind].append(event.start.year)
            blow = _blow(event, town, at, regions, places, radius_km)
            if blow is not None:
                blows.append(blow)
    found = peoples(scenario)
    if len(found) > 1:
        raise ValueError("The build holds no shares of peoples by town; persons of several "
                         "peoples wait for them.")
    founded = sorted(marks[EventKind.FOUNDED])
    return TownHistory(
        town, years, size, found, np.where(size > 0, 1.0, 0.0)[:, None], capital, stronghold,
        "port" in entities[town].tags, founded[0] if founded else None,
        tuple(sorted(marks[EventKind.RESETTLED])), tuple(sorted(marks[EventKind.ABANDONED])),
        tuple(blows),
    )


def town_list(path: Path, town: Identity, year: int, count: int | None = None) -> TownList:
    """The residents of ``town`` in ``year`` with their families and trades; with
    ``count``, the first of them, as many as hold that many people (at most the town's
    size). A year outside the build's years is refused."""
    build = read_build(path)
    first = build.centuries[0].year - CENTURY_YEARS + 1
    last = build.centuries[-1].year
    if not first <= year <= last:
        raise ValueError(f"Year {year} lies outside the build's years, {first} to {last}.")
    scenario = scenario_from_bytes(read_resolved(build), str(build.path))
    history = town_history(build, scenario, town)
    persons, seed = scenario.settings.persons, stage_seed(build.seed, STAGE)
    listing = residents(history, year, count, persons=persons, seed=seed)
    trades, notables = tables(scenario)
    jobs = occupations(listing, trades, notables, persons, seed)
    values = traits(listing, persons, seed)
    rows = tuple(
        Person(
            person_identity(int(listing.number[n])), town, int(listing.born[n]),
            int(listing.rank[n]), history.peoples[int(listing.people[n])].id,
            Sex.WOMAN if listing.woman[n] else Sex.MAN, family_identity(int(jobs.family[n])),
            jobs.line_name(int(jobs.line[n])), jobs.trade_name(int(jobs.trade[n])),
            float(listing.age_at_death[n]), dict(zip(TRAITS, values[n].tolist(), strict=True)),
        )
        for n in range(listing.count)
    )
    return TownList(town, year, listing.size, rows)
