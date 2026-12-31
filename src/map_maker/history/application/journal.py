"""The journal of a campaign: its entries with what they mean, and where the party was (LW-G3).

An entry is looked up in the world of its own day, so what has begun, changed or been renamed
since does not count.
"""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from functools import cache, cached_property
from pathlib import Path

from map_maker.history.adapters.campaign_files import CARDS, read_kept
from map_maker.history.adapters.journal_files import JOURNAL, read_journal
from map_maker.history.application.cards import RESIDENTS, ResidentNames, townsfolk
from map_maker.history.application.people import first_century
from map_maker.history.application.reading import Played, play
from map_maker.history.domain.campaign import Campaign, Stay
from map_maker.history.domain.dates import StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.journal import Entry
from map_maker.history.domain.knowledge import opaque, parse_secret
from map_maker.history.domain.names import NAMES_STAGE
from map_maker.history.domain.record import EntityKind
from map_maker.history.domain.scenario import Scenario
from map_maker.history.domain.selectors import Point
from map_maker.history.domain.text import short_date, words
from map_maker.history.pipeline.journal import RESIDENT, Day, Finder, Meaning, NotUnderstood
from map_maker.history.pipeline.kept_cards import Kept, find
from map_maker.terrain.domain.seeds import stage_seed

HERE_KM = 0.5  # nearer than this a thing is where the party is
MOST_SHOWN = 80  # letters of an entry's words that a line shows


@dataclass(frozen=True)
class Told:
    """One of the things an entry is about: its words in the journal, what they were found to
    mean with the name it had that day, or why they mean nothing."""

    words: str
    meaning: Meaning | None = None
    name: str = ""
    problem: str = ""


@dataclass(frozen=True)
class ReadEntry:
    """An entry the present has reached: what it is about, and the line of its card."""

    entry: Entry
    things: tuple[Told, ...] = ()
    card: Kept | None = None
    problem: str = ""  # why there is no line for its card


@dataclass(frozen=True)
class JournalRead:
    """The journal of a campaign at its present: the entries it has reached, those that wait,
    and where the party was with the name of each place."""

    present: StandardDate
    entries: tuple[ReadEntry, ...]
    waiting: tuple[Entry, ...]
    stays: tuple[tuple[Stay, str], ...]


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


class Days:
    """The days of a campaign, as entries are looked up on them. ``played`` is the campaign at
    its present."""

    def __init__(self, played: Played) -> None:
        self.played = played
        self.reader = reader_of(played.campaign, played.scenario)
        self.on = cache(played.on)
        self.day = cache(self._day)

    @cached_property
    def finder(self) -> Finder:
        return Finder(self.played.names, self._opaque)

    def _opaque(self) -> dict[Identity, Identity]:
        """The things begun by the present by the identities the players see."""
        secret = parse_secret(self.played.campaign.secret)
        return {opaque(identity, secret): identity for identity in self.played.begun}

    def _day(self, date: StandardDate) -> Day:
        played, scenario = self.on(date), self.played.scenario
        world = played.reading.world
        entities = {e.id: e for rows in played.rows for e in rows.entities}

        def place(identity: Identity) -> Point | None:
            for _ in range(len(entities)):
                if (entity := entities.get(identity)) is None:
                    return None
                where = entity.where
                if where.lon is not None and where.lat is not None:
                    return Point(where.lon, where.lat)
                if where.at is None or where.at == identity:
                    return None
                identity = where.at
            return None

        @cache
        def residents() -> Sequence[tuple[str, Identity]]:
            town = world.campaign.place
            if not isinstance(town, Identity) or not town.generated:
                return ()
            folk = townsfolk(played.reading, scenario, first_century(scenario, date.year))
            called = ResidentNames(scenario, stage_seed(played.build.seed, NAMES_STAGE)).of
            return tuple((" ".join(called(person)), person.id)
                         for person in folk.listing(town, date.year, RESIDENTS).persons)

        return Day(played.known, played.names, date.year, self.reader, place, world.here,
                   world.km, residents)

    def told(self, words: str, date: StandardDate) -> Told:
        """What the words of an entry of a day mean."""
        day = self.day(date)
        try:
            meaning = self.finder.mean(words, day)
        except NotUnderstood as error:
            return Told(words, problem=str(error))
        return Told(words, meaning, self.name(meaning.id, date))

    def name(self, identity: Identity, date: StandardDate) -> str:
        """What the party calls a thing on a day; an event, which has no name, its kind."""
        day = self.day(date)
        for called, resident in day.residents() if identity.kind == EntityKind.PERSON else ():
            if resident == identity:
                return called
        try:
            return day.names.lookup(identity, self.reader, date.year)
        except LookupError:
            return ""


def card_line(entry: Entry, campaign: Campaign, kept: Sequence[Kept],
              name: Callable[[Identity], str]) -> tuple[Kept | None, str]:
    """The line of the card of an entry: the one kept in a town the party was in that day; or
    why there is none."""
    if entry.card is None:
        return None, ""
    towns = [stay.place for stay in reversed(campaign.stays) if isinstance(stay.place, Identity)
             and stay.since <= entry.day <= (stay.until or campaign.present)]
    for town in towns:
        if (line := find(kept, entry.card, town)) is not None and line.words is not None:
            return line, ""
    where = " or ".join(name(town) for town in towns)
    return None, (f"{CARDS} keeps no such card in {where}" if towns else
                  "the party was in no town that day")


def read_entries(folder: Path) -> JournalRead:
    """The journal of the campaign in ``folder`` at its present."""
    played = play(folder)
    campaign, days = played.campaign, Days(played)
    reached, waiting = entries_of(folder, campaign, played.scenario)
    kept = read_kept(folder)

    def read(entry: Entry) -> ReadEntry:
        line, problem = card_line(entry, campaign, kept, lambda town: days.name(town, entry.day))
        return ReadEntry(entry, tuple(days.told(words, entry.day) for words in entry.about),
                         line, problem)

    def place(stay: Stay) -> str:
        if isinstance(stay.place, Identity):
            return days.name(stay.place, stay.until or campaign.present)
        return f"{stay.place.lon:g}, {stay.place.lat:g}"

    return JournalRead(campaign.present, tuple(map(read, reached)), waiting,
                       tuple((stay, place(stay)) for stay in campaign.stays))


# The journal in lines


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


def told_words(told: Told, entry: Entry) -> str:
    """What one of the things of an entry was taken for."""
    assert told.meaning is not None
    identity, km = told.meaning.id, told.meaning.km
    kind = words(RESIDENT if identity.kind == EntityKind.PERSON else identity.kind)
    far = "" if km is None else ", here" if km < HERE_KM else f", {km:,.0f} km away"
    called = f"{kind} {told.name}" if told.name else kind
    return f"{told.words}: {called}{far}; {entry.level.word} ({identity})"


def journal_lines(read: JournalRead) -> list[str]:
    """The journal as the game master reads it."""
    lines = [f"# Journal up to {short_date(read.present)}", ""]
    wrong: list[str] = []
    for item in read.entries:
        entry = item.entry
        lines.append(f"- {entry_words(entry)}")
        lines += [f"  - {told_words(told, entry)}" for told in item.things
                  if told.meaning is not None]
        if item.card is not None and item.card.words is not None:
            lines.append(f"  - the card {entry.card}: {item.card.words.title}")
        if entry.map is not None:
            about = f"{entry.map.at.lon:g}, {entry.map.at.lat:g}" if entry.map.at is not None \
                else ", ".join(told.name for told in item.things if told.meaning is not None)
            lines.append(f"  - {entry.map.kind.value} map of {entry.map.km:g} km about {about}")
        if entry.note is not None:
            lines.append(f"  - note: {entry.note}")
        head = f"entry {entry.number}, {short_date(entry.day)}"
        wrong += [f"- {head}, \"{told.words}\": {told.problem}" for told in item.things
                  if told.meaning is None]
        if item.problem:
            wrong.append(f"- {head}, the card {entry.card}: {item.problem}")
    if not read.entries:
        lines.append(f"No entry of {JOURNAL} has been reached yet.")
    lines += ["", "**Where the party was**", "",
              *(f"- {stay_words(stay, name)}" for stay, name in read.stays)]
    if read.waiting:
        lines += ["", "**Still to come**", "", *(f"- {entry_words(e)}" for e in read.waiting)]
    if wrong:
        lines += ["", "**Not understood**", "", *wrong]
    return lines
