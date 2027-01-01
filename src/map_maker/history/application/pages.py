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

Pages go to ``pages/`` in the build, or to a folder outside any build and campaign that is
new, empty or one of pages; nothing else in the build changes but that cache. A part is the
pages of some kinds or rows (``only``), narrowed to the rows near a place (``near``); each
page reads as it does in a whole run, with links to the pages there are.

The pages of a campaign go to ``pages/`` in its folder and stop at its present, which each
names: what is ahead, how an event under way ends and the fates of the scenario's entries are
not in them. A part of them written on another day or for another forecast replaces them all.
``now.md``, whose names link to the pages there are, is then written again. The page of a thing
the players were told of says so at its end, as the journal stood when the page was written.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from map_maker.history.adapters.account_pages import told_section
from map_maker.history.adapters.build_files import read_build, read_rows
from map_maker.history.adapters.campaign_files import write_now
from map_maker.history.adapters.pages import PAGES, write_pages
from map_maker.history.application.cards import local_events
from map_maker.history.application.fates import fates_of
from map_maker.history.application.find import KINDS, parse_near
from map_maker.history.application.journal import (
    entries_of,
    keep_shown,
    reminders,
    tellings,
)
from map_maker.history.application.knowledge import open_played, opened_from
from map_maker.history.application.reading import (
    campaign_key,
    check_output,
    is_campaign,
    play,
    scenario_of,
)
from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.names import NAMES_STAGE
from map_maker.history.domain.text import PAGES_STAGE
from map_maker.history.pipeline.knowledge import KnowledgePlanet
from map_maker.history.pipeline.now import now_page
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
    """Write the pages of the build at ``path`` (its folder or manifest) or of a campaign (its
    folder) into ``output`` (default: ``pages/`` in it). A timeline holds the events whose
    importance is at least ``least_importance``. Without ``only`` and ``near`` every page
    and the indexes are written; ``only`` (kinds and identities) and ``near`` (``lon,lat,km`` or
    ``ID,km``) choose a part, the rows of both when both are given. The planet is read
    from the planet build the scenario names unless given."""
    played = play(path) if is_campaign(path) else None
    build = read_build(path) if played is None else played.build
    own = (build.path if played is None else path) / PAGES
    folder = own if output is None else output
    check_output(folder, own)
    scenario = scenario_of(build)
    centuries = [CenturyRows(record.year, *read_rows(build, record.year))
                 for record in build.centuries] if played is None else played.rows
    if progress is not None:
        progress(0.0, f"read {len(centuries)} centuries")
    opened = opened_from(build, scenario, ((c.year, c.entities, c.events, c.facts)
                                           for c in centuries), planet=planet) \
        if played is None else open_played(played, planet=planet)
    date = StandardDate(centuries[-1].year, None, Precision.YEAR) if played is None \
        else played.present
    year = date.year
    found = opened.knowledge.importance(date)
    importance = found.values()
    if progress is not None:
        progress(0.0, f"importance of {len(importance):,} rows at {year}")
    radius_km = opened.planet.radius_km
    names = naming(scenario, (e for c in centuries for e in c.entities),
                   (f for c in centuries for f in c.facts), stage_seed(build.seed, NAMES_STAGE),
                   radius_km, renamed=True) if played is None else played.names
    texts = {row.id: row.text for row in scenario.text} if played is None else played.texts
    named = scenario.names if played is None else played.name_rows
    running: frozenset[Identity] = frozenset()
    if played is not None:
        centuries, running = played.told()
    book = Book(centuries, names, named=(row.id for row in named),
                texts=texts,
                seed=stage_seed(build.seed, PAGES_STAGE),
                days_per_year=scenario.calendar.days_per_year, radius_km=radius_km,
                importance=importance, least_importance=least_importance,
                calendars=scenario.calendar.by_user, year=year, running=running)
    # What becomes of the scenario's entries tells what is ahead of a campaign.
    fates = fates_of(build) if played is None else ()
    own_pages = folder.resolve() == own.resolve()
    now, more = None, dict[Identity, str]()
    if played is not None:
        campaign, whole = played.campaign, played
        entries, _ = entries_of(path, campaign, scenario)
        shown = keep_shown(path, lambda: whole, campaign, scenario)
        more = {identity: told_section(told)
                for identity, told in tellings(entries, shown).items()}
        if own_pages:
            now = (now_page(played.reading.agenda.with_tokens()),
                   local_events(path, played.reading, scenario), reminders(entries, shown),
                   played.reading.world.name)
    state = build.build_sha256 if played is None else campaign_key(path)
    del centuries, opened, found, played
    among: frozenset[Identity] | None = None
    if only:
        among = _only(book, only)
    if near is not None:
        around = _near(book, near)
        among = around if among is None else among & around
    written = write_pages(folder, book, among, owned=own_pages,
                          progress=progress, fates=fates, date=date, state=state, more=more)
    if now is not None:
        write_now(path, *now, state)
    return Written(folder, written.written, written.unchanged, written.removed,
                   book.unused_texts)
