"""What an observer knows of a history build (ADR-0166; LW-G1).

The record is read from the build's century folders, each file checked against the
manifest; the knowledge settings come from the resolved scenario's ``knowledge`` key;
the planet build the scenario names gives the nodes, land and radius. The weights of the
build are kept beside it in ``knowledge.npz``, written first when missing.
"""

import json
import re
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

import numpy as np

from map_maker.history.adapters.build_files import (
    SCENARIO,
    HistoryBuild,
    read_build,
    read_century,
    read_resolved,
    read_snapshot,
)
from map_maker.history.adapters.index import write_rows_index
from map_maker.history.adapters.knowledge_files import read_cache, read_planet, write_cache
from map_maker.history.adapters.pages import write_pages
from map_maker.history.adapters.player_export import SCHEMA as PLAYER_SCHEMA
from map_maker.history.adapters.player_export import (
    PlayerFiles,
    listed_files,
    start_export,
    write_files,
    write_manifest,
)
from map_maker.history.adapters.scenario_files import planet_path, scenario_from_bytes
from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.knowledge import (
    KnowledgeSettings,
    Level,
    knowledge_settings,
    opaque,
    parse_secret,
)
from map_maker.history.domain.names import NAMES_STAGE
from map_maker.history.domain.record import Entity, Event, Fact
from map_maker.history.domain.scenario import Scenario
from map_maker.history.domain.state import Snapshot
from map_maker.history.domain.text import PAGES_STAGE
from map_maker.history.pipeline.knowledge import (
    Assessment,
    Knowledge,
    KnowledgePlanet,
    Observer,
    Record,
    make_weights,
)
from map_maker.history.pipeline.names import Names
from map_maker.history.pipeline.pages import Book, CenturyRows, naming
from map_maker.history.pipeline.player import (
    Selection,
    book_names,
    book_rows,
    player_map,
    player_names,
    player_rows,
    select,
)
from map_maker.terrain.adapters.build import canonical_json
from map_maker.terrain.domain.seeds import stage_seed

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


# The player export


@dataclass(frozen=True)
class Exported:
    """A player export: its folder, how many rows, facts and names it holds, how many
    files it has and how many of them are pages."""

    folder: Path
    rows: int
    facts: int
    names: int
    files: int
    pages: int


def _calendars(resolved: bytes, selection: Selection, secret: bytes
               ) -> tuple[dict[str, object], dict[Identity, Identity]]:
    """The standard year and every local calendar an exported people or kingdom uses,
    under opaque identities, with its users that are exported."""
    calendar = json.loads(resolved.decode("utf-8"))["calendar"]
    shown: dict[Identity, Identity] = {}
    local: list[dict[str, object]] = []
    for entry in calendar.get("local", []):
        users = sorted(str(selection.opaque[Identity.parse(user)])
                       for user in entry.get("used_by", [])
                       if Identity.parse(user) in selection.opaque)
        if not users:
            continue
        identity = Identity.parse(entry["id"])
        shown[identity] = opaque(identity, secret)
        local.append({**entry, "id": str(shown[identity]), "used_by": users})
    return ({"days_per_year": calendar["days_per_year"],
             "local": sorted(local, key=lambda c: str(c["id"]))}, shown)


def export_player(path: Path, homes: list[str], date: str, output: Path, *,
                  secret: str | None = None, people: str | None = None,
                  faith: str | None = None, kingdom: str | None = None,
                  orders: list[str] | None = None,
                  planet: KnowledgePlanet | None = None) -> Exported:
    """Write the player version of the build at ``path`` for the people of ``homes`` at
    ``date`` into the new folder ``output``: every row they know cut to its level, under
    opaque keys made with ``secret`` (hexadecimal; for a preview, the build's hash). The
    manifest is written last."""
    opened = open_knowledge(path, planet=planet)
    observer = observer_of(opened, homes, date, people=people, faith=faith, kingdom=kingdom,
                           orders=orders)
    secret_bytes = parse_secret(secret) if secret is not None \
        else bytes.fromhex(opened.build.build_sha256)
    build, scenario, record = opened.build, opened.scenario, opened.record
    radius = opened.planet.radius_km
    year = observer.date.year
    assessment = opened.knowledge.assess(observer)
    selection = select(assessment, secret_bytes)
    names = naming(scenario, record.entities.values(), record.facts,
                   stage_seed(build.seed, NAMES_STAGE), radius)
    reader = assessment.homes[0].people
    shown = player_names(selection, names, scenario, reader, year)
    rows = player_rows(selection, assessment, record, scenario, shown)
    calendars, _ = _calendars(read_resolved(build), selection, secret_bytes)
    found_map = player_map(selection, assessment, record,
                           read_snapshot(build, assessment.snapshot), opened.planet,
                           opened.settings)
    start_export(output)
    write_files(output, PlayerFiles(
        rows.entities, rows.events, rows.facts, shown.rows, calendars,
        {"place": {"kingdom": found_map.node_kingdom},
         "kingdom": {"id": np.array([str(i) for i in found_map.kingdoms], dtype=np.str_)},
         "town": {"id": np.array([str(i) for i in found_map.towns], dtype=np.str_),
                  "node": found_map.town_node, "band": found_map.town_band}},
        {"planet": {"known": found_map.planet},
         "area": {"lon": found_map.areas[:, 0], "lat": found_map.areas[:, 1],
                  "km": found_map.areas[:, 2], "map": found_map.areas[:, 3].astype(np.int8)}},
    ))

    centuries = book_rows(rows)
    name_rows = book_names(shown)
    lookup = Names({}, (), stage_seed(build.seed, NAMES_STAGE), radius, overrides=name_rows)
    texts = {selection.opaque[i]: text for i, text in rows.texts.items()}
    calendars_of = {selection.opaque[user]: calendar
                    for user, calendar in scenario.calendar.by_user.items()
                    if user in selection.opaque}
    seed = stage_seed(build.seed, PAGES_STAGE)
    days = scenario.calendar.days_per_year
    pages = 0
    if centuries:
        book = Book([CenturyRows(y, tuple(e), tuple(v), tuple(f)) for y, e, v, f in centuries],
                    lookup, named=(row.id for row in name_rows), texts=texts, seed=seed,
                    days_per_year=days, radius_km=radius, calendars=calendars_of, year=year)
        pages = write_pages(output, book)
    write_rows_index(output, centuries, lookup, name_rows=name_rows, texts=texts,
                     days_per_year=days, year=year, seed=seed, radius_km=radius,
                     meta={"export": PLAYER_SCHEMA}, where=str(output))

    def shown_id(identity: Identity | None) -> str | None:
        found = None if identity is None else selection.opaque.get(identity)
        return None if found is None else str(found)

    when: dict[str, object] = {"year": observer.date.year,
                               "precision": observer.date.precision.value}
    if observer.date.day is not None:
        when["day"] = observer.date.day
    manifest: dict[str, object] = {
        "build_sha256": build.build_sha256,
        "observer": {"homes": [shown_id(home) for home in observer.homes], "date": when,
                     "people": shown_id(observer.people), "faith": shown_id(observer.faith),
                     "kingdom": shown_id(observer.kingdom),
                     "orders": [o for o in map(shown_id, observer.orders) if o is not None]},
        "knowledge_sha256": sha256(canonical_json(opened.settings.resolved())).hexdigest(),
        "campaign_sha256": None,
    }
    write_manifest(output, manifest)
    return Exported(output, len(selection.levels), len(selection.facts), len(shown.rows),
                    len(listed_files(output)) + 1, pages)
