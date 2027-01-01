"""The journal of a campaign: its entries with what they mean, what the party learned by them and
by being there, and where it was (LW-G3).

An entry is looked up in the world of its own day, so what has begun, changed or been renamed
since does not count. What was found is kept in the campaign (``shown.jsonl``) with the account
of it, and from then on only read: the world of an earlier day is opened again only for what is
missing.
"""

from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from functools import cache, cached_property
from pathlib import Path

from map_maker.history.adapters.account_pages import account_text, kind_text
from map_maker.history.adapters.campaign_files import (
    CARDS,
    read_campaign,
    read_forecast,
    read_kept,
    write_shown,
)
from map_maker.history.adapters.journal_files import JOURNAL, read_journal, read_shown
from map_maker.history.application.cards import RESIDENTS, ResidentNames, townsfolk
from map_maker.history.application.people import Townsfolk, first_century
from map_maker.history.application.reading import Played, open_campaign, play_campaign
from map_maker.history.domain.campaign import Campaign, Stay
from map_maker.history.domain.dates import StandardDate
from map_maker.history.domain.ids import EVENT_KIND, Identity
from map_maker.history.domain.journal import (
    RESIDENT,
    Account,
    CardKey,
    CardWords,
    Entry,
    EntryKey,
    Key,
    NotFound,
    Reminder,
    Shown,
    StayKey,
    Telling,
)
from map_maker.history.domain.knowledge import Level, knowledge_settings, opaque, parse_secret
from map_maker.history.domain.names import NAMES_STAGE
from map_maker.history.domain.persons import Person
from map_maker.history.domain.record import EntityKind
from map_maker.history.domain.scenario import Scenario
from map_maker.history.domain.selectors import Point
from map_maker.history.domain.text import short_date, words
from map_maker.history.pipeline.accounts import Accounts, DayOf, band_of, resident_words
from map_maker.history.pipeline.journal import Day, Finder, Meaning, NotUnderstood
from map_maker.history.pipeline.kept_cards import Kept, find
from map_maker.history.pipeline.knowledge import Record
from map_maker.history.pipeline.player import position_of
from map_maker.terrain.domain.seeds import stage_seed

HERE_KM = 0.5  # nearer than this a thing is where the party is
MOST_SHOWN = 80  # letters of an entry's words that a line shows
LAST_TOLD = 5  # as many entries ``now.md`` recalls


def entries_of(folder: Path, campaign: Campaign, scenario: Scenario
               ) -> tuple[tuple[Entry, ...], tuple[Entry, ...]]:
    """The entries of a campaign's journal up to its present, and those still to come."""
    every = read_journal(folder, campaign.began, scenario.calendar.days_per_year)
    return (tuple(entry for entry in every if entry.day <= campaign.present),
            tuple(entry for entry in every if entry.day > campaign.present))


def reader_of(campaign: Campaign, scenario: Scenario) -> Identity:
    """The people whose names the party uses: its own, else the reference people, as every home
    has it (``Knowledge.homes``)."""
    return campaign.party.people or scenario.races[0].peoples[0].id


# The days of a campaign


class Days:
    """The world of a campaign on its days, for what entries mean and what they tell.
    ``played`` is the campaign at its present and ``told`` what is kept of its journal."""

    def __init__(self, played: Played, told: Iterable[Shown] = ()) -> None:
        self.played = played
        self._told = list(told)
        self.reader = reader_of(played.campaign, played.scenario)
        self.secret = parse_secret(played.campaign.secret)
        self._settings = knowledge_settings(played.scenario.knowledge)
        self._on = cache(played.on)
        self.day = cache(self._day)

    @cached_property
    def finder(self) -> Finder:
        return Finder(self.played.names, lambda: {
            opaque(identity, self.secret): identity for identity in self.played.begun})

    def tell(self, lines: Iterable[Shown]) -> None:
        """Add what has been made of earlier days to what the party was told."""
        self._told += lines

    def here(self, date: StandardDate) -> Identity | Point:
        """Where the party was on a day."""
        return self.played.campaign.on(date).place

    def _day(self, date: StandardDate) -> Day:
        played = self._on(date)
        world = played.reading.world
        record = Record({e.id: e for rows in played.rows for e in rows.entities}, {}, (), ())

        events = {e.id: e.where for rows in played.rows for e in rows.events}

        def place(identity: Identity) -> Point | None:
            if (where := events.get(identity)) is not None:
                if where.lon is not None and where.lat is not None:
                    return Point(where.lon, where.lat)
                if where.at is None:
                    return None
                identity = where.at
            found = position_of(record, identity)
            return None if found is None else Point(*found)

        @cache
        def folk() -> Townsfolk:
            return townsfolk(played.reading, played.scenario,
                             first_century(played.scenario, date.year))

        @cache
        def listed(town: Identity | Point | None) -> Mapping[Identity, tuple[str, Person]]:
            if not isinstance(town, Identity) or not town.generated:
                return {}
            called = ResidentNames(played.scenario,
                                   stage_seed(played.build.seed, NAMES_STAGE)).of
            return {person.id: (" ".join(called(person)), person)
                    for person in folk().listing(town, date.year, RESIDENTS).persons}

        def met() -> Mapping[Identity, tuple[str, Person | None]]:
            first: dict[Identity, tuple[str, Person | None]] = {}  # told of where they live
            for line in sorted((line for line in self._told if isinstance(line, Account)
                                and line.kind == RESIDENT and line.day <= date),
                               key=lambda line: line.day):
                if line.id not in first:
                    first[line.id] = listed(line.here).get(line.id, (line.name, None))
            return first

        return Day(played.known, played.names, date.year, self.reader, place, world.here,
                   world.km, lambda: listed(world.campaign.place), met)

    def accounts(self, date: StandardDate, wanted: Iterable[Identity]) -> Accounts:
        """What can be told of things on a day."""
        played = self._on(date)
        return Accounts(DayOf(
            date, played.rows, played.names, self.reader, played.reading.sizes.or_middle,
            frozenset(played.texts), played.scenario, self._settings, played.radius_km,
            stage_seed(played.build.seed, NAMES_STAGE), played.pages_seed, self.secret), wanted)

    def size(self, date: StandardDate, town: Identity) -> float:
        """The people of a town as they were known on a day."""
        return self._on(date).reading.sizes.or_middle(town)

    def name(self, identity: Identity, date: StandardDate) -> str:
        """What the party calls a thing on a day."""
        return self.day(date).names.lookup(identity, self.reader, date.year)


# What is kept


def shown_lines(folder: Path, played: Callable[[], Played], campaign: Campaign,
                scenario: Scenario, kept: Sequence[Kept] | None = None) -> tuple[Shown, ...]:
    """What is kept of the journal and the stays of a campaign at its present: the lines the
    folder holds (``_held``), and those that are missing, made now. A line that no entry and no
    stay has any more is gone. ``played`` opens the campaign's past, only when a line is missing
    that needs it, and ``kept`` are its cards, read from the folder for a line that needs them
    unless given."""
    entries, _ = entries_of(folder, campaign, scenario)
    held = _held(folder, campaign)
    wanted = _wanted(campaign, entries)
    found: list[Shown] = []
    for key in wanted:
        if isinstance(key, CardKey) and key not in held:
            kept = read_kept(folder) if kept is None else kept
            if card := card_line(key.day, key.card, campaign, kept):
                assert card.words is not None
                found.append(CardWords(key, card.words.title, card.words.scene))
    missing = [key for key in wanted if key not in held and not isinstance(key, CardKey)]
    if missing:
        days = Days(played(), held.values())
        for date in sorted({_day_of(key) for key in missing}):
            made = _made(days, date, [key for key in missing if _day_of(key) == date])
            days.tell(made)
            found += made
    return (*(held[key] for key in wanted if key in held), *found)


def _held(folder: Path, campaign: Campaign) -> dict[Key, Shown]:
    """The lines in a campaign's folder that hold for ``campaign``, the folder's own or as it is to
    be written. None of a day after the folder's own present does: that was put back by hand, or
    the run that wrote the line was ended before the present moved. Nor does that of a name that
    was looked up from another place than where the party was on its day, as the campaign says by
    now: the evening is written down before ``place`` says where it ended."""
    reached = min(campaign.present, read_campaign(folder).present)
    return {line.key: line for line in read_shown(folder) if _day_of(line.key) <= reached
            and (not isinstance(line.key, EntryKey) or isinstance(line, CardWords)
                 or line.here == campaign.on(line.key.day).place)}


def lacks(folder: Path, campaign: Campaign, scenario: Scenario) -> bool:
    """Whether an account is missing in the folder of a campaign as it is to be written, for
    which its whole past must be read."""
    held = _held(folder, campaign)
    entries, _ = entries_of(folder, campaign, scenario)
    return any(key not in held for key in _wanted(campaign, entries)
               if not isinstance(key, CardKey))


def _wanted(campaign: Campaign, entries: Iterable[Entry]) -> tuple[Key, ...]:
    """What is kept of the entries of a journal and the stays that are over, each once."""
    found: list[Key] = []
    for entry in entries:
        found += [EntryKey(entry.day, about, entry.level) for about in entry.about]
        if entry.card is not None:
            found.append(CardKey(entry.day, entry.card))
    found += [StayKey(stay.place, stay.since, stay.until) for stay in campaign.stays
              if isinstance(stay.place, Identity) and stay.until is not None]
    return tuple(dict.fromkeys(found))


def _day_of(key: Key) -> StandardDate:
    return key.until if isinstance(key, StayKey) else key.day


def card_line(date: StandardDate, card: str, campaign: Campaign, kept: Sequence[Kept]
              ) -> Kept | None:
    """The line of a card that is kept in a town the party was in on a day, the last first."""
    for town in towns_on(date, campaign):
        if (line := find(kept, card, town)) is not None and line.words is not None:
            return line
    return None


def towns_on(date: StandardDate, campaign: Campaign) -> list[Identity]:
    """The towns the party was in on a day, the last first."""
    return [stay.place for stay in reversed(campaign.stays) if isinstance(stay.place, Identity)
            and stay.since <= date <= (stay.until or campaign.present)]


def _made(days: Days, date: StandardDate, keys: Sequence[EntryKey | StayKey]) -> list[Shown]:
    """The lines of a day."""
    day = days.day(date)
    found: list[Shown] = []
    meant: list[tuple[EntryKey | StayKey, Meaning]] = []
    for key in keys:
        if isinstance(key, StayKey):
            meant.append((key, Meaning(key.place)))
            continue
        try:
            meant.append((key, days.finder.mean(key.about, day)))
        except NotUnderstood as error:
            found.append(NotFound(key, str(error), days.here(date)))
    accounts = days.accounts(date, [meaning.id for _, meaning in meant])
    for key, meaning in meant:
        found.append(account(days, accounts, key, meaning, date))
    return found


def account(days: Days, accounts: Accounts, key: EntryKey | StayKey, meaning: Meaning,
            date: StandardDate) -> Account:
    """What the party learned of a thing it was told of, or by being in a town, on a day."""
    thing, km = meaning.id, None if meaning.km is None else round(meaning.km, 1)
    level = key.level if isinstance(key, EntryKey) else Level.KNOWN
    here = days.here(date) if isinstance(key, EntryKey) else None
    if thing.kind == EntityKind.PERSON and (known := days.day(date).resident(thing)) is not None:
        name, person = known
        text = kind_text(RESIDENT) if person is None or level is Level.RUMOUR else resident_words(
            name, date.year, person.born, person.trade, name.rsplit(" ", 1)[-1],
            f"[{days.name(person.town, date)}](../town/{opaque(person.town, days.secret).key}.md)"
            ) + "\n"
        return Account(key, thing, name, text, km, here=here)
    sketch = accounts.of(thing, level) if isinstance(key, EntryKey) \
        else accounts.stay(thing, key.since)
    band = band_of(days.size(date, thing)) \
        if thing.kind == EntityKind.TOWN and level >= Level.KNOWN else None
    return Account(key, thing, sketch.name, account_text(sketch), km, band, here)


# The journal as the game master reads it


@dataclass(frozen=True)
class ReadEntry:
    """An entry the present has reached: what it was taken to be about, and its card."""

    entry: Entry
    things: tuple[Account | NotFound, ...] = ()
    card: CardWords | None = None
    problem: str = ""  # why there are no words for its card


@dataclass(frozen=True)
class JournalRead:
    """The journal of a campaign at its present: the entries it has reached, those that wait,
    and where the party was with the name of each place."""

    present: StandardDate
    entries: tuple[ReadEntry, ...]
    waiting: tuple[Entry, ...]
    stays: tuple[tuple[Stay, str], ...]


def keep_shown(folder: Path, played: Callable[[], Played], campaign: Campaign, scenario: Scenario
               ) -> tuple[Shown, ...]:
    """What is kept of the journal and the stays, with what was missing made and written into
    the campaign in ``folder``."""
    shown = shown_lines(folder, played, campaign, scenario)
    save_shown(folder, shown)
    return shown


def save_shown(folder: Path, shown: Sequence[Shown]) -> None:
    """Write what is kept into the campaign in ``folder``, unless it holds that."""
    if set(shown) != set(read_shown(folder)):
        write_shown(folder, shown)


def read_entries(folder: Path) -> JournalRead:
    """The journal of the campaign in ``folder`` at its present. What was missing of its
    accounts is made and kept."""
    campaign, build, scenario = open_campaign(folder)
    played = cache(lambda: play_campaign(campaign, read_forecast(folder), build, scenario))
    shown = keep_shown(folder, played, campaign, scenario)
    entries, waiting = entries_of(folder, campaign, scenario)
    lines = {line.key: line for line in shown}

    def name(town: Identity) -> str:
        return next((line.name for line in shown if isinstance(line, Account) and line.id == town),
                    "") or Days(played()).name(town, campaign.present)

    def read(entry: Entry) -> ReadEntry:
        things = tuple(line for about in entry.about if isinstance(line := lines[EntryKey(
            entry.day, about, entry.level)], Account | NotFound))
        if entry.card is None:
            return ReadEntry(entry, things)
        card = lines.get(CardKey(entry.day, entry.card))
        towns = " or ".join(name(town) for town in towns_on(entry.day, campaign))
        return ReadEntry(entry, things, card if isinstance(card, CardWords) else None, (
            "" if card is not None else f"{CARDS} keeps no such card in {towns}" if towns
            else "the party was in no town that day"))

    def place(stay: Stay) -> str:
        if isinstance(stay.place, Identity):
            line = None if stay.until is None else lines.get(
                StayKey(stay.place, stay.since, stay.until))
            return line.name if isinstance(line, Account) else name(stay.place)
        return f"{stay.place.lon:g}, {stay.place.lat:g}"

    return JournalRead(campaign.present, tuple(map(read, entries)), waiting,
                       tuple((stay, place(stay)) for stay in campaign.stays))


def said_words(entry: Entry, lines: Mapping[Key, Shown]) -> str | None:
    """What the party heard by an entry, word for word: its own words, or those of its card."""
    card = None if entry.card is None else lines.get(CardKey(entry.day, entry.card))
    return entry.words or (
        f"{card.title}\n\n{card.text}" if isinstance(card, CardWords) else None)


def tellings(entries: Iterable[Entry], shown: Iterable[Shown]
             ) -> Mapping[Identity, tuple[Telling, ...]]:
    """What the party was told and saw of each thing, by day, with what the entries say beside
    it."""
    every = {line.key: line for line in shown}
    lines = {key: line for key, line in every.items() if isinstance(line, Account)}
    found: dict[Identity, list[Telling]] = {}
    for entry in entries:
        said = said_words(entry, every)
        keys = (EntryKey(entry.day, about, entry.level) for about in entry.about)
        for line in {line.id: line for key in keys if (line := lines.get(key))}.values():
            found.setdefault(line.id, []).append(Telling(line, entry.by, said, entry.note))
    for key, line in lines.items():
        if isinstance(key, StayKey):
            found.setdefault(line.id, []).append(Telling(line))
    return {identity: tuple(sorted(told, key=lambda t: t.account.day))
            for identity, told in found.items()}


def telling_words(telling: Telling) -> str:
    """What the party was told of a thing in a line: when, by whom and at which level."""
    account, key = telling.account, telling.account.key
    if isinstance(key, StayKey):
        return (f"they were there from {short_date(key.since)} to {short_date(key.until)}: "
                f"{account.level.word}")
    by = "told" if telling.by is None else f"told by {telling.by}"
    return f"{by} on {short_date(account.day)}: {account.level.word}"


def reminders(entries: Sequence[Entry], shown: Iterable[Shown]) -> tuple[Reminder, ...]:
    """The last entries the present has reached, the latest first."""
    lines = {line.key: line for line in shown if isinstance(line, Account)}
    return tuple(Reminder(entry_words(entry), tuple(dict.fromkeys(
        (line.id, line.name) for about in entry.about
        if (line := lines.get(EntryKey(entry.day, about, entry.level))))), entry.note)
        for entry in reversed(entries[-LAST_TOLD:]))


def stay_words(stay: Stay, name: str) -> str:
    """A stay in a line."""
    return (f"{name}, since {short_date(stay.since)}" if stay.until is None else
            f"{name}, from {short_date(stay.since)} to {short_date(stay.until)}")


def entry_words(entry: Entry) -> str:
    """An entry in a line: its day, who said it and the words it begins with."""
    parts = [f"entry {entry.number}, {short_date(entry.day)}"]
    if entry.by is not None:
        parts.append(entry.by)
    if entry.words is not None:
        first = entry.words.splitlines()[0]
        parts.append(f"\"{first if len(first) <= MOST_SHOWN else first[:MOST_SHOWN - 3] + '...'}\"")
    elif entry.about:
        parts.append(", ".join(entry.about))
    elif entry.card is not None:
        parts.append(f"the card {entry.card}")
    elif entry.map is not None:
        parts.append(f"a {entry.map.kind.value} map")
    return ": ".join((parts[0], ", ".join(parts[1:])))


def _told_words(told: Account) -> str:
    """What one of the things of an entry was taken for."""
    assert isinstance(told.key, EntryKey)
    kind = words(told.kind)
    called = f"{kind} {told.name}" if told.name and told.id.kind != EVENT_KIND \
        else told.name or kind
    far = "" if told.km is None else ", here" if told.km < HERE_KM else f", {told.km:,.0f} km away"
    return f"{told.key.about}: {called}{far}; {told.level.word} ({told.id})"


def journal_lines(read: JournalRead) -> list[str]:
    """The journal as the game master reads it."""
    lines = [f"# Journal up to {short_date(read.present)}", ""]
    wrong: list[str] = []
    for item in read.entries:
        entry = item.entry
        lines.append(f"- {entry_words(entry)}")
        told = [thing for thing in item.things if isinstance(thing, Account)]
        lines += [f"  - {_told_words(thing)}" for thing in told]
        if item.card is not None:
            lines.append(f"  - the card {entry.card}: {item.card.title}")
        if entry.map is not None:
            about = f"{entry.map.at.lon:g}, {entry.map.at.lat:g}" if entry.map.at is not None \
                else ", ".join(thing.name for thing in told)
            lines.append(f"  - {entry.map.kind.value} map of {entry.map.km:g} km about {about}")
        if entry.note is not None:
            lines.append(f"  - note: {entry.note}")
        head = f"entry {entry.number}, {short_date(entry.day)}"
        wrong += [f"- {head}, \"{thing.key.about}\": {thing.problem}" for thing in item.things
                  if isinstance(thing, NotFound)]
        if item.problem:
            wrong.append(f"- {head}, the card {entry.card}: {item.problem}")
        if entry.map is not None and entry.map.at is None:
            wrong += [f"- {head}, the map about {thing.name}: it has no place, so no map is given"
                      for thing in told if thing.km is None]
    if not read.entries:
        lines.append(f"No entry of {JOURNAL} has been reached yet.")
    lines += ["", "**Where the party was**", "",
              *(f"- {stay_words(stay, name)}" for stay, name in read.stays)]
    if read.waiting:
        lines += ["", "**Still to come**", "", *(f"- {entry_words(e)}" for e in read.waiting)]
    if wrong:
        lines += ["", "**Not understood**", "", *wrong]
    return lines
