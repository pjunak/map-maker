"""What the players have of the journal of a campaign (LW-G3): the accounts of its entries and
stays under opaque identities, for their version.

The game master's part of an entry ends here: no note, and of a card nothing but its title and
scene, goes on to the code that writes the version.
"""

from collections.abc import Sequence

from map_maker.history.application.journal import Days, account
from map_maker.history.application.reading import Played
from map_maker.history.domain.ids import EVENT_KIND, Identity
from map_maker.history.domain.journal import (
    MAP_KM,
    Account,
    CardKey,
    CardWords,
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
from map_maker.history.domain.knowledge import opaque
from map_maker.history.domain.selectors import Point
from map_maker.history.pipeline.journal import Meaning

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
            identity, str(kinds[told.id]) if told.id.kind == EVENT_KIND else told.id.kind,
            told.name, told.day, source, told.level, told.text, by, words,
            told.key.since if isinstance(told.key, StayKey) else None, told.band))
        if (at := place(told.id)) is not None:
            places[identity] = at
        return identity, told.name

    for entry in entries:
        card = None if entry.card is None else lines.get(CardKey(entry.day, entry.card))
        words = entry.words or (
            f"{card.title}\n\n{card.text}" if isinstance(card, CardWords) else None)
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
