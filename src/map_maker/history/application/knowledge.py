"""What an observer knows of a history build (ADR-0166; LW-G1).

The record is read from the build's century folders, each file checked against the
manifest; the knowledge settings come from the resolved scenario's ``knowledge`` key;
the planet build the scenario names gives the nodes, land and radius. The weights of the
build are kept beside it in ``knowledge.npz``, written first when missing.

Of a campaign (ADR-0173) the record is its rows up to the present, the observer its party and
the state read that of its very day.
"""

import json
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from secrets import token_bytes
from types import MappingProxyType
from typing import Any

import numpy as np

from map_maker.history.adapters.account_pages import (
    account_row,
    given_words,
    lay_accounts,
    page_name,
    searched,
)
from map_maker.history.adapters.build_files import (
    SCENARIO,
    HistoryBuild,
    read_build,
    read_resolved,
    read_rows,
    read_snapshot,
)
from map_maker.history.adapters.campaign_files import CAMPAIGN
from map_maker.history.adapters.index import write_rows_index
from map_maker.history.adapters.knowledge_files import read_cache, read_planet, write_cache
from map_maker.history.adapters.last_version import LastVersion, keep_last, read_last
from map_maker.history.adapters.pages import PAGES as PAGE_FOLDER
from map_maker.history.adapters.pages import page_path, write_pages
from map_maker.history.adapters.player_export import SCHEMA as PLAYER_SCHEMA
from map_maker.history.adapters.player_export import (
    PlayerFiles,
    RowRule,
    Secrets,
    check_leaks,
    fixed_phrases,
    listed_files,
    normalized,
    phrases,
    start_export,
    true_strings,
    write_accounts,
    write_files,
    write_manifest,
)
from map_maker.history.adapters.scenario_files import planet_path, scenario_from_bytes
from map_maker.history.application.journal import (
    entries_of,
    keep_shown,
    save_shown,
    shown_lines,
    telling_words,
    tellings,
)
from map_maker.history.application.learned import News, news_of, players_journal, with_last
from map_maker.history.application.reading import (
    Played,
    campaign_key,
    check_output,
    is_campaign,
    play,
)
from map_maker.history.domain.calendars import LocalCalendar
from map_maker.history.domain.dates import StandardDate, date_of, first_day, parse_date
from map_maker.history.domain.ids import EVENT_KIND, Identity
from map_maker.history.domain.journal import Learned, PlayersJournal, Source, Telling
from map_maker.history.domain.knowledge import (
    KnowledgeSettings,
    Level,
    knowledge_settings,
    opaque,
    parse_secret,
)
from map_maker.history.domain.names import NAMES_STAGE
from map_maker.history.domain.record import AGAIN, ENDS, Entity, Event, Fact, Predicate
from map_maker.history.domain.scenario import Scenario
from map_maker.history.domain.state import Snapshot
from map_maker.history.domain.text import PAGES_STAGE, parse_text, short_date
from map_maker.history.pipeline.knowledge import (
    Assessment,
    Knowledge,
    KnowledgePlanet,
    Observer,
    Record,
    make_weights,
    snapshot_year,
    weights_at,
)
from map_maker.history.pipeline.names import Names, renamings
from map_maker.history.pipeline.pages import Book, CenturyRows, naming
from map_maker.history.pipeline.player import (
    Moment,
    Positions,
    Selection,
    book_names,
    book_rows,
    player_map,
    player_names,
    player_rows,
    positions,
    select,
    told_map,
    with_land,
)
from map_maker.terrain.adapters.build_identity import canonical_json
from map_maker.terrain.domain.seeds import stage_seed

SECRET_BYTES = 32  # a secret drawn for an export: 64 hexadecimal digits
SECRETS = "player-secrets"  # the folder in a build that keeps the secrets drawn for exports
SECRET_SUFFIX = ".secret"  # <export folder name>.secret in that folder
INPUTS_SUFFIX = ".inputs.json"  # <export folder name>.inputs.json: the hashes of its inputs
ENDINGS = ENDS | AGAIN  # events that end their subject or take it back


@dataclass(frozen=True, eq=False)
class Opened:
    """A build, or a campaign on it, opened for knowledge: the build, its scenario and
    settings, its record and the knowledge of it; what reads a snapshot, for a campaign's
    present its own; and the things names are worked out from, by their dates in the build."""

    build: HistoryBuild
    scenario: Scenario
    settings: KnowledgeSettings
    record: Record
    planet: KnowledgePlanet
    knowledge: Knowledge
    snapshots: Callable[[int], Snapshot]
    named: tuple[Entity, ...]
    cache_written: bool


def open_knowledge(path: Path, *, planet: KnowledgePlanet | None = None) -> Opened:
    """The build at ``path`` (its folder or manifest) opened for knowledge. The planet is
    read from the planet build the scenario names unless given."""
    build = read_build(path)
    scenario = scenario_from_bytes(read_resolved(build), str(build.path / SCENARIO))
    return opened_from(build, scenario, _centuries(build), planet=planet)


def open_played(played: Played, *, planet: KnowledgePlanet | None = None) -> Opened:
    """A campaign opened for knowledge at its present."""
    return opened_from(played.build, played.scenario, (
        (rows.year, rows.entities, rows.events, rows.facts) for rows in played.rows),
        planet=planet, played=played)


def _centuries(build: HistoryBuild) -> Iterable[tuple[int, tuple[Entity, ...], tuple[Event, ...],
                                                      tuple[Fact, ...]]]:
    return ((record.year, *read_rows(build, record.year)) for record in build.centuries)


def _record(build: HistoryBuild) -> Record:
    return Record.of(_centuries(build))


def opened_from(build: HistoryBuild, scenario: Scenario,
                centuries: Iterable[tuple[int, Sequence[Entity], Sequence[Event],
                                          Sequence[Fact]]], *,
                planet: KnowledgePlanet | None = None, played: Played | None = None) -> Opened:
    """A build opened for knowledge from its rows, read already by century (see
    ``open_knowledge``), or the campaign ``played`` on it from its own: at its present it has
    its own state, and weights from that."""
    settings = knowledge_settings(scenario.knowledge)
    record = Record.of(centuries)
    if planet is None:
        planet = read_planet(planet_path(scenario, build.path / SCENARIO),
                             build.planet_sha256)

    @lru_cache(maxsize=2)
    def snapshots(year: int) -> Snapshot:
        return read_snapshot(build, year)

    weights = read_cache(build)
    written = weights is None
    if weights is None:
        weights = make_weights(record if played is None else _record(build), scenario,
                               snapshots, planet)
        write_cache(build, weights)
    read: Callable[[int], Snapshot] = snapshots
    if played is not None:
        now, state = snapshot_year(played.present.year, record.centuries), played.state(planet.xyz)
        weights = weights_at(weights, state, played.campaign.began.year, played.present.year,
                             scenario)

        def of_campaign(year: int) -> Snapshot:
            return state if year == now else snapshots(year)

        read = of_campaign
    knowledge = Knowledge(record, scenario, weights, read, planet, settings)
    return Opened(build, scenario, settings, record, planet, knowledge, read,
                  tuple(record.entities.values()) if played is None else played.reading.named,
                  written)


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


def party_of(played: Played) -> Observer:
    """The party of a campaign as an observer: what it knows comes from its homes that
    stand, never from where it is."""
    party, left = played.campaign.party, _left(played)
    return Observer(tuple(home for home in played.campaign.home if home not in left),
                    played.present, party.people, party.faith, party.kingdom, party.orders)


def _left(played: Played) -> dict[Identity, StandardDate]:
    """The homes of a campaign that nobody lives in at its present, with the day each was
    left on."""
    left: dict[Identity, StandardDate] = {}
    for event in sorted((e for rows in played.rows for e in rows.events if e.kind in ENDINGS
                         and e.who and e.who[0].id in played.campaign.home),
                        key=lambda e: e.start.sort_key()):
        if event.kind in ENDS:
            left[event.who[0].id] = event.start
        else:
            left.pop(event.who[0].id, None)
    return left


def _open_party(folder: Path, played: Played, planet: KnowledgePlanet | None
                ) -> tuple[Opened, Observer, str | None]:
    """The campaign ``played`` from ``folder`` opened for what its party knows, and a word on
    homes that are left. Nothing new reaches a home nobody lives in: when all are left, the
    party knows the world as it stood on the last day one of them was not."""
    note = None
    left = _left(played)
    if left and not set(played.campaign.home) - left.keys():
        home = max(left, key=lambda town: left[town].sort_key())
        days = played.days_per_year
        day = date_of(first_day(left[home], days) - 1, days)
        name = played.names.lookup(home, None, played.present.year)
        note = (f"Nobody has lived in {name} ({home}) since {short_date(left[home])}, so what "
                f"the party knows ends on {short_date(day)}. To go on, name another town as "
                f"\"home\" in {folder / CAMPAIGN}.")
        if day < played.campaign.began:
            raise ValueError(note)
        played = play(folder, day)
    return open_played(played, planet=planet), party_of(played), note


@dataclass(frozen=True)
class Known:
    """A row's level for an observer and the terms of its score, and what the party of a campaign
    was told of it besides."""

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
    note: str | None = None
    told: tuple[Telling, ...] = ()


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


def know(path: Path, homes: Sequence[str], date: str | None, row: str, *,
         planet: KnowledgePlanet | None = None) -> Known:
    """The level of one row of the build at ``path`` for the people of ``homes`` at
    ``date``, with each term of its score. A campaign has its own homes, party and date;
    ``note`` says when it has no home left."""
    told: Mapping[Identity, tuple[Telling, ...]] = {}
    if is_campaign(path):
        if homes or date is not None:
            raise ValueError("A campaign has its own homes and date; leave --home and --date "
                             "out.")
        played = play(path)
        campaign, scenario = played.campaign, played.scenario
        told = tellings(entries_of(path, campaign, scenario)[0],
                        keep_shown(path, lambda: played, campaign, scenario))
        opened, observer, note = _open_party(path, played, planet)
    else:
        if not homes or date is None:
            raise ValueError("Say whose knowledge it is: --home and --date.")
        opened = open_knowledge(path, planet=planet)
        observer, note = observer_of(opened, list(homes), date), None
    identity = Identity.parse(row)
    try:
        return replace(known_row(opened.knowledge.assess(observer), identity), note=note,
                       told=told.get(identity, ()))
    except KeyError as error:
        of = [f"They were {telling_words(telling)}." for telling in told.get(identity, ())]
        raise ValueError(" ".join(filter(None, (error.args[0], note, *of)))) from None


# The player export


@dataclass(frozen=True)
class Exported:
    """A player export: its folder, how many rows, facts and names it holds, how many
    files it has and how many of them are pages, what its leak check looked for, the file
    in the build that keeps the secret of its keys when none was given, with whether that
    secret was drawn before for an export of the same name, the file in the build that
    keeps the hashes of the export's inputs, how many accounts of how many things the journal of
    a campaign gives, how many things are ``kept`` of the version before, what is new since, and
    a word on a campaign without a home left."""

    folder: Path
    rows: int
    facts: int
    names: int
    files: int
    pages: int
    secrets: Secrets = field(repr=False)
    secret_file: Path | None = None
    secret_reused: bool = False
    inputs_file: Path | None = None
    accounts: tuple[int, int] = (0, 0)
    kept: int = 0
    news: News | None = None
    note: str | None = None


def _scenario_identities(scenario: Scenario) -> list[Identity]:
    """Every identity of a row of the scenario."""
    found: list[Identity] = []
    for race in scenario.races:
        found.append(race.id)
        found += [people.id for people in race.peoples]
    found += [faith.id for faith in scenario.faiths]
    found += [deity.id for deity in scenario.deities]
    found += [entity.id for entity in scenario.entities]
    found += [event.id for event in scenario.events]
    found += [local.id for local in scenario.calendar.local]
    found += [office.id for office in scenario.offices]
    found += [row.id for row in scenario.fields]
    found += [sounds.id for sounds in scenario.sounds]
    return found


def _calendars(resolved: bytes, scenario: Scenario, selection: Selection, secret: bytes
               ) -> tuple[dict[str, object], dict[Identity, Identity],
                          dict[Identity, LocalCalendar]]:
    """The standard year and every local calendar an exported people or kingdom uses,
    whole, under opaque identities, with its users that are exported; and those calendars
    by the opaque identity of each user, for the pages. A calendar is a row players get,
    so its names are shown as written, also one that is the name of something hidden."""
    calendar = json.loads(resolved.decode("utf-8"))["calendar"]
    by_id = {local.id: local.calendar for local in scenario.calendar.local}
    shown: dict[Identity, Identity] = {}
    users_of: dict[Identity, LocalCalendar] = {}
    local: list[dict[str, object]] = []
    for entry in calendar.get("local", []):
        users = sorted((selection.opaque[Identity.parse(str(user))]
                        for user in entry.get("used_by", [])
                        if Identity.parse(str(user)) in selection.opaque), key=str)
        if not users:
            continue
        identity = Identity.parse(entry["id"])
        shown[identity] = opaque(identity, secret)
        local.append({**entry, "id": str(shown[identity]),
                      "used_by": sorted(str(user) for user in users)})
        users_of.update(dict.fromkeys(users, by_id[identity]))
    return ({"days_per_year": calendar["days_per_year"],
             "local": sorted(local, key=lambda c: str(c["id"]))}, shown, users_of)


def _runs(text: str) -> set[tuple[str, ...]]:
    """Every run of words of a text, of any length."""
    return phrases(text, len(normalized(text)))


def _carried(scenario: Scenario, selection: Selection) -> list[str]:
    """The strings of the scenario that players get as written: the words of the owner's
    text for players of each exported row, its tokens left out, and the names of the
    months, week days, festivals and era of each local calendar an exported people or
    kingdom uses (calendars are not renamed). Taken from the inputs, never from what the
    export wrote, so that a token written out as a hidden row's name is caught."""
    found: list[str] = []
    for row in scenario.text:
        if row.players and row.id in selection.opaque:
            found += [part for part in parse_text(row.text) if isinstance(part, str)]
    for entry in scenario.calendar.local:
        if any(user in selection.opaque for user in entry.used_by):
            local = entry.calendar
            found += [month.name for month in local.months]
            found += [*local.week, *(feast.name for feast in local.festivals)]
            if local.era is not None:
                found.append(local.era)
    return found


def _hidden_names(opened: Opened, selection: Selection, names: Names, shown_names: Names,
                  year: int, given: Sequence[str] = ()) -> dict[tuple[str, ...], Identity]:
    """The names of the rows players do not get (by the game master's ``names``), as
    words, with the row of each; but none the export may hold for another reason. Those
    are a run of words of a name an exported row bears (by the game master's naming at the
    date, or by the players' ``shown_names`` at the date or at the start of a renaming),
    of a string of the scenario players get as written (``_carried``), of a line ``given`` to
    them by the campaign's journal (``account_pages.given_words``), or of the words every
    export may hold (the templates, the kinds, and the roles, sub-kinds and tags of
    exported rows). Such a name is not looked for: the leak check is a net for a
    programming error, and a hidden row that shares a name with something players get
    cannot be told from it. The exemptions come from the inputs of the export, not from
    the names and text it wrote, so an error in writing those is caught."""
    scenario, record = opened.scenario, opened.record
    every = [*record.entities, *record.events, *_scenario_identities(scenario)]
    readers: list[Identity | None] = [p.id for race in scenario.races for p in race.peoples]
    readers.append(None)
    owner_named = {row.id for row in scenario.names}
    starts: dict[Identity, set[int]] = {}
    for row in (*scenario.names, *renamings(selection.named)):
        starts.setdefault(row.id, set())
        if row.start is not None and row.start <= year:
            starts[row.id].add(row.start)

    def all_names(identity: Identity, naming: Names = names, named: Iterable[Identity]
                  = owner_named, years: Iterable[int] = (year,)) -> set[tuple[str, ...]]:
        found: set[tuple[str, ...]] = set()
        if identity.kind == EVENT_KIND and identity not in named:
            return found  # an event without a name row has a title, not a name
        for reader in readers:
            for when in years:
                try:
                    found.add(normalized(naming.lookup(identity, reader, when)))
                except (LookupError, ValueError):
                    continue
        return found

    found: dict[tuple[str, ...], Identity] = {}
    for identity in dict.fromkeys(every):
        if identity not in selection.opaque:
            for name in sorted(all_names(identity)):
                found.setdefault(name, identity)
    held: set[tuple[str, ...]] = set(fixed_phrases())
    for identity in selection.opaque:
        shown = all_names(identity, shown_names, starts, {year, *starts.get(identity, ())})
        for name in all_names(identity) | shown:
            held.update(_runs(" ".join(name)))
    for text in _carried(scenario, selection):
        held.update(_runs(text))
    longest = max(map(len, found), default=0)
    for line in given:
        held.update(phrases(line, longest))
    for identity in selection.opaque:
        entity = record.entities.get(identity)
        event = record.events.get(identity)
        words: list[str] = []
        if entity is not None:
            words += [str(value) for value in (*entity.attrs.values(), *entity.tags)
                      if not isinstance(value, str) or "-" not in value]
        if event is not None:
            words += [p.role for p in event.who]
            for effect in event.effects:
                words += list(effect.numbers)
                words += [v for v in effect.numbers.values() if isinstance(v, str) and "-" not in v]
        for word in words:
            held.update(phrases(word.replace("_", " ")))
    return {name: identity for name, identity in sorted(found.items())
            if name and name not in held}


def _secrets(opened: Opened, assessment: Assessment, selection: Selection,
             hidden_names: Mapping[tuple[str, ...], Identity],
             calendars: Mapping[Identity, Identity],
             places: Positions, secret: bytes, journal: PlayersJournal | None) -> Secrets:
    """What no file of the export may hold (true identities, the identities and names of
    rows not exported, the secret of its keys, exact places on hidden things) and the
    rules of the exported rows."""
    scenario, record = opened.scenario, opened.record
    begun = () if journal is None else journal.known  # also after the last home was left
    every = [*record.entities, *record.events, *_scenario_identities(scenario), *begun]
    true_ids, true_keys, true_numbers = true_strings(every)
    exported = set(selection.opaque) | set(calendars)
    told = frozenset(str(a.id) for a in (() if journal is None else journal.accounts))
    hidden = frozenset(str(opaque(i, secret)) for i in every if i not in exported) - told
    for_players = {row.id for row in scenario.text if row.players}
    rules: dict[str, RowRule] = {}
    for identity, level in selection.levels.items():
        k = assessment.of(identity)
        cap = int(assessment.capped[k])
        allowed = max(cap, int(level)) if bool(assessment.forced[k]) else cap
        rules[str(selection.opaque[identity])] = RowRule(level, Level(allowed),
                                                         identity in for_players)
    for shown in calendars.values():
        rules[str(shown)] = RowRule(Level.DETAILED, Level.DETAILED, False)
    subjects: dict[str, str | None] = {}
    for identity in selection.levels:
        event = record.events.get(identity)
        if event is not None and event.who and event.kind in ENDINGS:
            found = selection.opaque.get(event.who[0].id)
            subjects[str(selection.opaque[identity])] = None if found is None else str(found)
    return Secrets(true_ids, true_keys, true_numbers, hidden,
                   MappingProxyType({name: str(i) for name, i in hidden_names.items()}), rules,
                   assessment.observer.date, secret, places.hidden_cells,
                   MappingProxyType(subjects), scenario.calendar.days_per_year, told)


def export_player(path: Path, homes: list[str], date: str, output: Path, *,
                  secret: str | None = None, people: str | None = None,
                  faith: str | None = None, kingdom: str | None = None,
                  orders: list[str] | None = None,
                  planet: KnowledgePlanet | None = None) -> Exported:
    """Write the player version of the build at ``path`` for the people of ``homes`` at
    ``date`` into the new folder ``output``: every row they know cut to its level, under
    opaque keys made with ``secret`` (hexadecimal). Without one the secret is kept with
    the game master's build, which players never get: ``player-secrets/<output
    name>.secret`` in the build folder (outside its manifest, like its caches), drawn at
    random for the first export of that name and used again by the next, so the same
    players keep the same keys. The hashes of the build and of its knowledge settings are
    kept there too (``<output name>.inputs.json``), not in the export: they would differ
    between two builds that differ only in what the players do not get. The leak check
    runs before the manifest is written; a refused export has no manifest."""
    if is_campaign(path):
        raise ValueError(f"{path} is a campaign, which has its own homes and date: use "
                         "map-maker history campaign export.")
    check_output(output)
    opened = open_knowledge(path, planet=planet)
    observer = observer_of(opened, homes, date, people=people, faith=faith, kingdom=kingdom,
                           orders=orders)
    kept = opened.build.path / SECRETS
    secret_file = None if secret is not None else kept / (output.name + SECRET_SUFFIX)
    reused = secret_file is not None and secret_file.is_file()
    if secret_file is not None and reused:
        secret = secret_file.read_text(encoding="ascii").strip()
    secret_bytes = parse_secret(secret) if secret is not None else token_bytes(SECRET_BYTES)
    found = _export(opened, observer, output, secret_bytes)
    kept.mkdir(exist_ok=True)
    if secret_file is not None and not reused:
        with secret_file.open("x", encoding="ascii", newline="\n") as stream:
            stream.write(secret_bytes.hex() + "\n")
    inputs_file = kept / (output.name + INPUTS_SUFFIX)
    if not inputs_file.is_file():  # the same for every export of this build
        inputs_file.write_bytes(canonical_json(_inputs(opened)))
    return replace(found, secret_file=secret_file, secret_reused=reused, inputs_file=inputs_file)


def export_campaign(folder: Path, output: Path, *, preview: bool = False,
                    planet: KnowledgePlanet | None = None) -> Exported:
    """Write the player version of the campaign in ``folder`` at its present into the new
    folder ``output``, for its homes and party and under its secret, with what the party was
    told and saw by its journal and what the version before gave them. The hashes of what it was
    made from go to ``player-secrets/`` in the campaign: in the export they would tell the players
    that something ahead of them has been changed. The version is kept as the last one the
    players were given; a ``preview`` is not, and writes nothing into the campaign."""
    check_output(output)
    played = play(folder)
    campaign, scenario = played.campaign, played.scenario
    entries, _ = entries_of(folder, campaign, scenario)
    shown = shown_lines(folder, lambda: played, campaign, scenario)
    last = read_last(folder)
    opened, observer, note = _open_party(folder, played, planet)
    found = _export(opened, observer, output, parse_secret(campaign.secret),
                    players_journal(played, entries, shown), last)
    if preview:
        return replace(found, note=note)
    save_shown(folder, shown)
    keep_last(folder, output)
    kept = folder / SECRETS
    kept.mkdir(exist_ok=True)
    inputs_file = kept / (output.name + INPUTS_SUFFIX)
    inputs_file.write_bytes(canonical_json(
        {**_inputs(opened), "campaign_sha256": campaign_key(folder)}))
    return replace(found, inputs_file=inputs_file, note=note)


def _inputs(opened: Opened) -> dict[str, object]:
    return {"build_sha256": opened.build.build_sha256,
            "knowledge_sha256": sha256(canonical_json(opened.settings.resolved())).hexdigest()}


def _export(opened: Opened, observer: Observer, output: Path, secret_bytes: bytes,
            journal: PlayersJournal | None = None, last: LastVersion | None = None) -> Exported:
    """The export itself: its files, the leak check and the manifest. What a campaign's journal
    and the ``last`` version give is laid beside what the homes know, which is worked out without
    them."""
    build, scenario, record = opened.build, opened.scenario, opened.record
    radius = opened.planet.radius_km
    year = observer.date.year
    assessment = opened.knowledge.assess(observer)
    selection = select(assessment, secret_bytes)
    levels = {selection.opaque[i]: level for i, level in selection.levels.items()}
    if journal is not None and last is not None:
        journal = with_last(journal, last, levels, opened.planet)
    # Names as players get them: every formula and owner's name, and the renamings inside
    # history that players get; the game master's, with every renaming, for the leak check.
    names_seed = stage_seed(build.seed, NAMES_STAGE)
    unnamed = [fact for fact in record.facts if fact.p is not Predicate.NAMED]
    names = naming(scenario, opened.named, (*unnamed, *selection.named), names_seed, radius,
                   renamed=True)
    every_name = naming(scenario, opened.named, record.facts, names_seed, radius, renamed=True)
    reader = assessment.homes[0].people
    if reader is None or selection.exported(reader) is None:
        raise ValueError(f"The party does not know its own people {reader} in {year}, so "
                         "the export could not say whose names it gives; give --people one "
                         "it knows.")
    shown = player_names(selection, names, scenario, reader, year)
    places = positions(selection, record)
    rows = player_rows(selection, Moment.of(assessment), record, scenario, shown, places)
    calendars, calendar_ids, calendars_of = _calendars(read_resolved(build), scenario,
                                                       selection, secret_bytes)
    hidden_names = _hidden_names(opened, selection, every_name, names, year,
                                 () if journal is None else given_words(journal))
    found_map = player_map(selection, assessment, record,
                           opened.snapshots(assessment.snapshot), opened.planet,
                           opened.settings)
    seen: dict[str, np.ndarray[Any, Any]] = {}
    if journal is not None:
        if last is not None and last.day <= journal.present:
            found_map = with_land(found_map, last.known, last.areas)
        found_map = told_map(found_map, journal, opened.planet, opened.settings)
        seen["told"] = (np.arange(len(found_map.areas))
                        >= len(found_map.areas) - found_map.told_areas).astype(np.int8)
    start_export(output)
    write_files(output, PlayerFiles(
        rows.entities, rows.events, rows.facts, shown.rows, calendars,
        {"place": {"kingdom": found_map.node_kingdom},
         "kingdom": {"id": np.array([str(i) for i in found_map.kingdoms], dtype=np.str_)},
         "town": {"id": np.array([str(i) for i in found_map.towns], dtype=np.str_),
                  "node": found_map.town_node, "band": found_map.town_band}},
        {"planet": {"known": found_map.planet, **({} if journal is None else {
            "told": found_map.told})},
         "area": {"lon": found_map.areas[:, 0], "lat": found_map.areas[:, 1],
                  "km": found_map.areas[:, 2], "map": found_map.areas[:, 3].astype(np.int8),
                  **seen}},
    ))

    centuries = book_rows(rows)
    name_rows = book_names(shown, rows)
    lookup = Names({}, (), stage_seed(build.seed, NAMES_STAGE), radius, overrides=name_rows)
    texts = {selection.opaque[i]: text for i, text in rows.texts.items()}
    seed = stage_seed(build.seed, PAGES_STAGE)
    days = scenario.calendar.days_per_year
    pages = 0
    running = [selection.opaque[i] for i in selection.levels if i in assessment.running]
    if centuries:
        # The pages cut their lists by what the export itself holds, never by the record:
        # a row's level, and a town's size band on the export's map below it.
        band = dict(zip(found_map.towns, found_map.town_band.tolist(), strict=True))
        held = {selection.opaque[i]: int(level) + band.get(selection.opaque[i], 0) / 10
                for i, level in selection.levels.items()}
        book = Book([CenturyRows(y, tuple(e), tuple(v), tuple(f)) for y, e, v, f in centuries],
                    lookup, named=(row.id for row in name_rows), texts=texts, seed=seed,
                    days_per_year=days, radius_km=radius, importance=held,
                    calendars=calendars_of, year=year, running=running)
        pages = write_pages(output / PAGE_FOLDER, book, date=observer.date).written
    told: tuple[Learned, ...] = ()
    if journal is not None:
        told = lay_accounts(output / PAGE_FOLDER, journal)
        write_accounts(output, map(account_row, told))
    write_rows_index(output, centuries, lookup, name_rows=name_rows, texts=texts,
                     days_per_year=days, year=year, seed=seed, radius_km=radius,
                     meta={"export": PLAYER_SCHEMA}, where=str(output), running=running,
                     told=searched(told))

    def shown_id(identity: Identity | None) -> str | None:
        found = None if identity is None else selection.opaque.get(identity)
        return None if found is None else str(found)

    when: dict[str, object] = {"year": observer.date.year,
                               "precision": observer.date.precision.value}
    if observer.date.day is not None:
        when["day"] = observer.date.day
    # The reader's people is named whether or not it was asked for: the map shows names
    # by it, and guessing it from the name rows can pick another people's.
    manifest: dict[str, object] = {
        "observer": {"homes": [shown_id(home) for home in observer.homes], "date": when,
                     "people": shown_id(reader), "faith": shown_id(observer.faith),
                     "kingdom": shown_id(observer.kingdom),
                     "orders": [o for o in map(shown_id, observer.orders) if o is not None]},
    }
    secrets = _secrets(opened, assessment, selection, hidden_names, calendar_ids, places,
                       secret_bytes, journal)
    check_leaks(output, secrets, manifest=manifest)
    write_manifest(output, manifest)
    ours = [account.id for account in told if account.source is not Source.VERSION]
    news = None
    if last is not None:
        weights = {selection.opaque[i]: float(assessment.importance[assessment.of(i)])
                   for i in selection.levels}
        news = news_of(last, weights, ours, lambda i: page_name(
            (output / PAGE_FOLDER / page_path(i)).read_text(encoding="utf-8"))[1])
    return Exported(output, len(selection.levels), len(selection.facts), len(shown.rows),
                    len(listed_files(output)) + 1, pages, secrets,
                    accounts=(len(ours), len(set(ours))),
                    kept=len({a.id for a in told if a.source is Source.VERSION}), news=news)
