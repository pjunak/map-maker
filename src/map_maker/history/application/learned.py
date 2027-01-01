"""What the players have of the journal of a campaign (LW-G3): the accounts of its entries and
stays under opaque identities, for their version.

The game master's part of an entry ends here: no note, and of a card nothing but its title and
scene, goes on to the code that writes the version.
"""

from collections import Counter
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from math import asin, atan2, degrees

from map_maker.history.adapters.last_version import LastVersion
from map_maker.history.application.journal import Days, account, said_words
from map_maker.history.application.reading import Played
from map_maker.history.domain.dates import StandardDate
from map_maker.history.domain.ids import EVENT_KIND, Identity
from map_maker.history.domain.journal import (
    MAP_KM,
    Account,
    Entry,
    EntryKey,
    Learned,
    MapKind,
    Passage,
    PlayersJournal,
    SeenMap,
    Shown,
    Source,
    StayKey,
)
from map_maker.history.domain.knowledge import Level, opaque
from map_maker.history.domain.selectors import Point
from map_maker.history.domain.text import KIND_PLURALS, words
from map_maker.history.pipeline.journal import Meaning
from map_maker.history.pipeline.knowledge import KnowledgePlanet

GREATEST = 10  # as many new things are named when a version is written
SEEN_KM = MAP_KM[MapKind.LOCAL][0]  # the land a party sees where it stays


def players_journal(played: Played, entries: Sequence[Entry], shown: Sequence[Shown]
                    ) -> PlayersJournal:
    """The journal of the campaign ``played`` at its present for its players: ``entries`` up to
    then and ``shown``, what is kept of them (``journal.keep_shown``). The stay that goes on is
    told as of the present."""
    campaign, days = played.campaign, Days(played)
    lines = {line.key: line for line in shown}
    kinds = {event.id: event.kind for rows in played.rows for event in rows.events}
    place = days.day(campaign.present).place
    accounts: list[Learned] = []
    passages: list[Passage] = []
    places: dict[Identity, Point] = {}

    def learned(told: Account, source: Source, by: str | None = None, words: str | None = None
                ) -> tuple[Identity, str]:
        identity = opaque(told.id, days.secret)
        accounts.append(Learned(
            identity, str(kinds[told.id]) if told.id.kind == EVENT_KIND else told.kind,
            told.name, told.day, source, told.level, told.text, by, words,
            told.key.since if isinstance(told.key, StayKey) else None, told.band))
        if (at := place(told.id)) is not None:
            places[identity] = at
        return identity, told.name

    for entry in entries:
        words = said_words(entry, lines)
        told = {line.id: line for about in entry.about
                if isinstance(line := lines[EntryKey(entry.day, about, entry.level)], Account)}
        about = tuple(learned(line, Source.ENTRY, entry.by, words) for line in told.values())
        maps: tuple[SeenMap, ...] = ()
        if (seen := entry.map) is not None and seen.at is not None:
            maps = (SeenMap(seen.kind, seen.km, seen.at),)
        elif seen is not None:
            maps = tuple(SeenMap(seen.kind, seen.km, places[identity], name)
                         for identity, name in about if identity in places)
        if words is not None or about or maps:  # else nothing of it was understood
            passages.append(Passage(entry.day, entry.by, words, about, maps))
    for stay in campaign.stays:
        until = stay.until or campaign.present
        if isinstance(stay.place, Point):
            passages.append(Passage(until, None, None, (), (
                SeenMap(MapKind.LOCAL, SEEN_KM, stay.place),), stay.since, stay.until is not None))
            continue
        key = StayKey(stay.place, stay.since, until)
        line = lines.get(key)
        if not isinstance(line, Account):
            line = account(days, days.accounts(until, [stay.place]), key, Meaning(stay.place),
                           until)
        about = (learned(line, Source.STAY),)
        passages.append(Passage(until, None, None, about, tuple(
            SeenMap(MapKind.LOCAL, SEEN_KM, places[identity], name)
            for identity, name in about if identity in places), stay.since,
            stay.until is not None))
    return PlayersJournal(
        campaign.present, tuple(sorted(accounts, key=lambda a: a.day)),
        tuple(sorted(passages, key=lambda p: p.day)), places,
        played.begun | {line.id for line in shown if isinstance(line, Account)})


def with_last(journal: PlayersJournal, last: LastVersion, levels: Mapping[Identity, Level],
              planet: KnowledgePlanet) -> PlayersJournal:
    """The journal with what the version before gave and the homes do not tell any more, whose
    ``levels`` today are by opaque identity: the page of each thing they knew better, and of what
    it had kept itself all but what they know as well again. Its account of a stay goes on as it
    is when the campaign now says that the party never was there, or left earlier. What it told of
    a day the present was put back from does not count."""
    def less(identity: Identity, level: Level) -> bool:
        return levels.get(identity, Level.UNKNOWN) < level

    kept = [account for account in last.kept
            if account.day <= journal.present and less(account.id, account.level)]
    if last.day <= journal.present:
        kept += [last.page(identity) for identity, level in last.levels.items()
                 if less(identity, level)]
    stays = {(account.id, account.since): account.day for account in journal.accounts
             if account.source is Source.STAY}
    kept += [account for account in last.stays if account.day <= journal.present and (
        (now := stays.get((account.id, account.since))) is None or now < account.day)]
    kept.sort(key=lambda account: (account.day, str(account.id), account.level))
    places = {account.id: _point(planet, last.towns[account.id][0]) for account in kept
              if account.id in last.towns}
    return replace(journal, places={**places, **journal.places}, accounts=tuple(
        sorted((*kept, *journal.accounts), key=lambda account: account.day)))


def _point(planet: KnowledgePlanet, node: int) -> Point:
    x, y, z = planet.xyz[node].tolist()
    return Point(degrees(atan2(y, x)), degrees(asin(min(1.0, max(-1.0, z)))))


@dataclass(frozen=True)
class News:
    """What a version tells that the one before, of the day ``since``, did not: how many things
    of each kind, in words, and the names of those that count most of what the homes heard."""

    since: StandardDate
    kinds: tuple[str, ...]
    greatest: tuple[str, ...]


def news_of(last: LastVersion, weights: Mapping[Identity, float], told: Iterable[Identity],
            name: Callable[[Identity], str]) -> News:
    """What the ``last`` version did not tell of what the homes know, each thing with its weight,
    and of what the party was ``told``."""
    fresh = [identity for identity in dict.fromkeys((*weights, *told))
             if identity not in last.levels and identity not in last.told]
    kinds = Counter(identity.kind for identity in fresh)
    plurals = {**{str(kind): plural.lower() for kind, plural in KIND_PLURALS.items()},
               EVENT_KIND: "events"}
    greatest = sorted((identity for identity in fresh if identity in weights),
                      key=lambda identity: (-weights[identity], str(identity)))
    return News(last.day, tuple(f"{kinds[kind]:,} {words(kind) if kinds[kind] == 1 else plural}"
                                for kind, plural in plurals.items() if kinds[kind]),
                tuple(map(name, greatest[:GREATEST])))
