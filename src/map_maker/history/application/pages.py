"""Write the pages of a history build (LW-C2).

The record is read from the build's century folders, each file checked against the
manifest; names come from the resolved scenario's sound sets and name rows, and the
owner's text rows replace the generated text of their rows, and the scenario's local
calendars show dates beside the standard ones for the peoples and kingdoms that use
them. Names told apart by distance need the planet's radius, which is read from the
planet build unless given.
Pages go to ``pages/`` in the build; nothing else in the build changes.
"""

from dataclasses import dataclass
from pathlib import Path

from map_maker.history.adapters.build_files import read_build, read_century, read_resolved
from map_maker.history.adapters.pages import PAGES, write_pages
from map_maker.history.adapters.scenario_files import planet_path, scenario_from_bytes
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.names import NAMES_STAGE
from map_maker.history.domain.text import PAGES_STAGE
from map_maker.history.pipeline.pages import Book, CenturyRows, naming
from map_maker.terrain.adapters.planet_load import verified_build
from map_maker.terrain.domain.seeds import stage_seed


@dataclass(frozen=True)
class Written:
    """Where the pages went, how many files were written and the owner's text rows that
    name no row of the build."""

    folder: Path
    files: int
    unused_texts: tuple[Identity, ...]


def write_build_pages(path: Path, *, radius_km: float | None = None,
                      least_importance: float = 0.0) -> Written:
    """Write the pages of the build at ``path`` (its folder or manifest). A timeline holds
    the events whose importance is at least ``least_importance``."""
    build = read_build(path)
    scenario_file = build.path / "scenario.resolved.json"
    scenario = scenario_from_bytes(read_resolved(build), str(scenario_file))
    centuries: list[CenturyRows] = []
    for record in build.centuries:
        century = read_century(build, record.year)
        centuries.append(CenturyRows(record.year, century.entities, century.events,
                                     century.facts))
    if radius_km is None:
        planet = planet_path(scenario, scenario_file)
        _, manifest = verified_build(planet, ())
        if manifest["build_sha256"] != build.planet_sha256:
            raise ValueError(f"The planet build at {planet} is not the one this history was "
                             "built on.")
        radius_km = float(manifest["world_frame"]["radius_km"])
    names = naming(scenario, (e for c in centuries for e in c.entities),
                   (f for c in centuries for f in c.facts), stage_seed(build.seed, NAMES_STAGE),
                   radius_km)
    book = Book(centuries, names, named=(row.id for row in scenario.names),
                texts={row.id: row.text for row in scenario.text},
                seed=stage_seed(build.seed, PAGES_STAGE),
                days_per_year=scenario.calendar.days_per_year, radius_km=radius_km,
                least_importance=least_importance, calendars=scenario.calendar.by_user)
    files = write_pages(build.path, book)
    return Written(build.path / PAGES, files, book.unused_texts)
