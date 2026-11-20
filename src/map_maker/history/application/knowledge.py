"""What an observer knows of a history build (ADR-0166; LW-G1).

The record is read from the build's century folders, each file checked against the
manifest; the knowledge settings come from the resolved scenario's ``knowledge`` key;
the planet build the scenario names gives the nodes, land and radius. The weights of the
build are kept beside it in ``knowledge.npz``, written first when missing.
"""

import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from map_maker.history.adapters.build_files import (
    SCENARIO,
    HistoryBuild,
    read_build,
    read_century,
    read_resolved,
    read_snapshot,
)
from map_maker.history.adapters.knowledge_files import read_cache, read_planet, write_cache
from map_maker.history.adapters.scenario_files import planet_path, scenario_from_bytes
from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.knowledge import KnowledgeSettings, Level, knowledge_settings
from map_maker.history.domain.record import Entity, Event, Fact
from map_maker.history.domain.scenario import Scenario
from map_maker.history.domain.state import Snapshot
from map_maker.history.pipeline.knowledge import (
    Assessment,
    Knowledge,
    KnowledgePlanet,
    Observer,
    Record,
    make_weights,
)

_DATE = re.compile(r"(-?[0-9]+)(?:/([0-9]+))?")


def parse_date(text: str, days_per_year: int | None = None) -> StandardDate:
    """A date written ``YEAR`` or ``YEAR/DAY`` in the standard calendar."""
    match = _DATE.fullmatch(text.strip())
    if match is None:
        raise ValueError(f"A date is written YEAR or YEAR/DAY, not {text!r}.")
    year = int(match[1])
    if match[2] is None:
        return StandardDate(year, None, Precision.YEAR)
    day = int(match[2])
    if day < 1 or (days_per_year is not None and day > days_per_year):
        raise ValueError(f"Day {day} is not a day of the year.")
    return StandardDate(year, day, Precision.DAY)


@dataclass(frozen=True, eq=False)
class Opened:
    """A build opened for knowledge: the build, its scenario and settings, its record and
    the knowledge of it."""

    build: HistoryBuild
    scenario: Scenario
    settings: KnowledgeSettings
    record: Record
    planet: KnowledgePlanet
    knowledge: Knowledge
    cache_written: bool


def open_knowledge(path: Path, *, planet: KnowledgePlanet | None = None) -> Opened:
    """The build at ``path`` (its folder or manifest) opened for knowledge. The planet is
    read from the planet build the scenario names unless given."""
    build = read_build(path)
    scenario_file = build.path / SCENARIO
    scenario = scenario_from_bytes(read_resolved(build), str(scenario_file))
    settings = knowledge_settings(scenario.knowledge)
    centuries: list[tuple[int, tuple[Entity, ...], tuple[Event, ...], tuple[Fact, ...]]] = []
    for record in build.centuries:
        century = read_century(build, record.year)
        centuries.append((record.year, century.entities, century.events, century.facts))
    record = Record.of(centuries)
    if planet is None:
        planet = read_planet(planet_path(scenario, scenario_file), build.planet_sha256)

    @lru_cache(maxsize=2)
    def snapshots(year: int) -> Snapshot:
        return read_snapshot(build, year)

    weights = read_cache(build)
    written = weights is None
    if weights is None:
        weights = make_weights(record, scenario, snapshots, planet)
        write_cache(build, weights)
    knowledge = Knowledge(record, scenario, weights, snapshots, planet, settings)
    return Opened(build, scenario, settings, record, planet, knowledge, written)


def observer_of(opened: Opened, homes: list[str], date: str, *, people: str | None = None,
                faith: str | None = None, kingdom: str | None = None,
                orders: list[str] | None = None) -> Observer:
    """An observer from the words of a command: identities and a date."""
    def identity(text: str | None) -> Identity | None:
        return None if text is None else Identity.parse(text)

    when = parse_date(date, opened.scenario.calendar.days_per_year)
    first, last = opened.build.centuries[0].year - 99, opened.build.centuries[-1].year
    if not first <= when.year <= last:
        raise ValueError(f"The build holds the years {first} to {last}, not {when.year}.")
    return Observer(tuple(Identity.parse(home) for home in homes), when, identity(people),
                    identity(faith), identity(kingdom),
                    tuple(Identity.parse(order) for order in orders or ()))


@dataclass(frozen=True)
class Known:
    """A row's level for an observer and the terms of its score."""

    id: Identity
    level: Level
    score: float
    importance: float
    hours: float
    age: float
    bonds: float
    secrecy: float
    greatest: bool
    unjoined: bool
    cap: Level
    forced: bool
    home: Identity | None


def known_row(assessment: Assessment, identity: Identity) -> Known:
    """What an assessment says of one entity or event."""
    k = assessment.of(identity)
    return Known(identity, Level(int(assessment.level[k])), float(assessment.score[k]),
                 float(assessment.importance[k]), float(assessment.hours[k]),
                 float(assessment.age[k]), float(assessment.bonds[k]),
                 float(assessment.secrecy[k]), bool(assessment.greatest[k]),
                 bool(assessment.unjoined[k]), Level(int(assessment.capped[k])),
                 bool(assessment.forced[k]),
                 assessment.homes[int(assessment.home_of[k])].town)


def know(path: Path, homes: list[str], date: str, row: str, *,
         planet: KnowledgePlanet | None = None) -> Known:
    """The level of one row of the build at ``path`` for the people of ``homes`` at
    ``date``, with each term of its score."""
    opened = open_knowledge(path, planet=planet)
    observer = observer_of(opened, homes, date)
    return known_row(opened.knowledge.assess(observer), Identity.parse(row))
