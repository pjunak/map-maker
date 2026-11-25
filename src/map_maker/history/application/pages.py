"""Write the pages of a history build, or a part of them (LW-C2, LW-C5).

The record is read from the build's century folders, each file checked against the
manifest; names come from the resolved scenario's sound sets and name rows, and the
owner's text rows replace the generated text of their rows, and the scenario's local
calendars show dates beside the standard ones for the peoples and kingdoms that use
them; a renaming inside history (a ``named`` fact) gives a thing's name from its date
on. Names told apart by distance need the planet's radius, and lists are cut by the
importance of the knowledge formula at the page's date (LW-G1, the values ``history
know`` uses; a thing that ended at its greatest), which needs the planet's nodes: both
come from the planet build unless it is given. The weights of that formula are the
build's cache ``knowledge.npz``, written first when missing, as ``history know`` writes
it.

Each authored event's page says its fate, and ``fates.md`` lists the fate of every entry
of the scenario (LW-R5).

Pages go to ``pages/`` in the build, or to another folder that is new, empty or one of
pages; nothing else in the build changes but that cache. A part is the pages of some
kinds or rows (``only``), narrowed to the rows near a place (``near``); each page reads
as it does in a whole run.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from map_maker.history.adapters.build_files import read_build, read_resolved, read_rows
from map_maker.history.adapters.pages import PAGES, write_pages
from map_maker.history.adapters.scenario_files import scenario_from_bytes
from map_maker.history.application.fates import fates_of
from map_maker.history.application.find import KINDS, parse_near
from map_maker.history.application.knowledge import opened_from
from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.names import NAMES_STAGE
from map_maker.history.domain.text import PAGES_STAGE
from map_maker.history.pipeline.knowledge import KnowledgePlanet
from map_maker.history.pipeline.pages import Book, CenturyRows, naming
from map_maker.terrain.domain.seeds import stage_seed
from map_maker.terrain.pipeline.control import ProgressCallback


@dataclass(frozen=True)
class Written:
    """Where the pages went, how many files were written, left as they were (the same
    text) and removed (pages of rows no longer in the record), and the owner's text rows
    that name no row of the build."""

    folder: Path
    files: int
    unchanged: int
    removed: int
    unused_texts: tuple[Identity, ...]


def _only(book: Book, only: Sequence[str]) -> frozenset[Identity]:
    """The rows of kinds and identities: a word without a hyphen is a kind."""
    found: set[Identity] = set()
    for item in only:
        if "-" not in item:
            if item not in KINDS:
                raise ValueError(f"{item!r} is neither an identity nor a kind; a kind is an "
                                 "entity kind, an event kind or 'event'.")
            found |= book.of_kind(item)
            continue
        identity = Identity.parse(item)
        if identity not in book.pages:
            raise ValueError(f"{identity} is not a row of the build.")
        found.add(identity)
    return frozenset(found)


def _near(book: Book, near: str) -> frozenset[Identity]:
    """The rows near a place written ``lon,lat,km`` or ``ID,km`` (the place of a row)."""
    parts = near.split(",")
    if len(parts) == 2 and "-" in parts[0]:
        identity = Identity.parse(parts[0].strip())
        place = book.position(identity)
        if place is None:
            raise ValueError(f"{identity} is not a row of the build with a place.")
        try:
            km = float(parts[1])
        except ValueError:
            raise ValueError(f"A distance is a number of km, not {parts[1]!r}.") from None
        return book.within(place[0], place[1], km)
    found = parse_near(near)
    return book.within(found.lon, found.lat, found.km)


def write_build_pages(path: Path, *, planet: KnowledgePlanet | None = None,
                      least_importance: float = 0.0, output: Path | None = None,
                      only: Sequence[str] = (), near: str | None = None,
                      progress: ProgressCallback | None = None) -> Written:
    """Write the pages of the build at ``path`` (its folder or manifest) into ``output``
    (default: ``pages/`` in the build). A timeline holds the events whose importance is
    at least ``least_importance``. Without ``only`` and ``near`` every page and the indexes
    are written; ``only`` (kinds and identities) and ``near`` (``lon,lat,km`` or
    ``ID,km``) choose a part, the rows of both when both are given. The planet is read
    from the planet build the scenario names unless given."""
    build = read_build(path)
    own = build.path / PAGES
    if output is not None and output.resolve() == build.path.resolve():
        raise ValueError(f"{output} is the build itself; pages go to its pages/ folder or to "
                         "a folder of their own.")
    folder = own if output is None else output
    scenario = scenario_from_bytes(read_resolved(build), str(build.path / "scenario.resolved.json"))
    centuries = [CenturyRows(record.year, *read_rows(build, record.year))
                 for record in build.centuries]
    if progress is not None:
        progress(0.0, f"read {len(centuries)} centuries")
    opened = opened_from(build, scenario, ((c.year, c.entities, c.events, c.facts)
                                           for c in centuries), planet=planet)
    year = centuries[-1].year
    found = opened.knowledge.importance(StandardDate(year, None, Precision.YEAR))
    importance = found.values()
    if progress is not None:
        progress(0.0, f"importance of {len(importance):,} rows at {year}")
    radius_km = opened.planet.radius_km
    names = naming(scenario, (e for c in centuries for e in c.entities),
                   (f for c in centuries for f in c.facts), stage_seed(build.seed, NAMES_STAGE),
                   radius_km, renamed=True)
    book = Book(centuries, names, named=(row.id for row in scenario.names),
                texts={row.id: row.text for row in scenario.text},
                seed=stage_seed(build.seed, PAGES_STAGE),
                days_per_year=scenario.calendar.days_per_year, radius_km=radius_km,
                importance=importance, least_importance=least_importance,
                calendars=scenario.calendar.by_user, year=year)
    del centuries, opened, found
    among: frozenset[Identity] | None = None
    if only:
        among = _only(book, only)
    if near is not None:
        around = _near(book, near)
        among = around if among is None else among & around
    written = write_pages(folder, book, among, owned=folder.resolve() == own.resolve(),
                          progress=progress, fates=fates_of(build))
    return Written(folder, written.written, written.unchanged, written.removed,
                   book.unused_texts)
