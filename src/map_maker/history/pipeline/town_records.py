"""Identities and rows of towns, houses and courts (LW-B4, data model: identities).

A town's identity is a hash of its kind, the year of the century it was founded in and
the level-12 cell of its place; a deserted town that is resettled keeps it. A house's
is a hash of the century it took the throne in and the cell of its kingdom's heart. An
event's is a hash of its kind, the century, the cell of its place and its first
participant. Rows are written undated: an event carries its century at precision
``century`` and its causes, and the last stage of the step dates them.
"""

from collections.abc import Iterable
from hashlib import sha256

from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ids import (
    BASE32,
    KEY_LENGTH,
    Cell,
    Identity,
    cell_of,
    generated,
)
from map_maker.history.domain.record import (
    EVENT_KIND,
    Effect,
    Entity,
    EntityKind,
    Event,
    EventKind,
    Origin,
    Participant,
    Place,
)

_EVENT_DOMAIN = b"map-maker.history-event@1\x00"

TOWN_IMPORTANCE = 0.3
HOUSE_IMPORTANCE = 0.5
COURT_IMPORTANCE = 0.6


def place_of(lon: float, lat: float) -> Place:
    """A position with its identity cell."""
    return Place(lon, lat, cell_of(lon, lat))


def town_identity(lon: float, lat: float, founded: int) -> Identity:
    """The identity of the town founded in the century ``founded`` at ``lon``, ``lat``."""
    return generated(EntityKind.TOWN, founded, cell_of(lon, lat))


def house_identity(lon: float, lat: float, century: int, counter: int = 0) -> Identity:
    """The identity of a house that took the throne in the century ``century`` in the
    kingdom whose heart is at ``lon``, ``lat``; ``counter`` tells apart the houses one
    kingdom saw begin in one century."""
    return generated(EntityKind.HOUSE, century, cell_of(lon, lat), counter)


def key_number(identity: Identity) -> int:
    """The 60-bit number of a generated identity, as a snapshot keeps it."""
    number = 0
    for c in identity.key:
        number = number * 32 + BASE32.index(c)
    return number


def generated_of(kind: EntityKind, number: int) -> Identity:
    """The generated identity of ``kind`` whose key is the 60-bit ``number``."""
    key = "".join(BASE32[(number >> (5 * k)) & 31] for k in reversed(range(KEY_LENGTH)))
    return Identity(kind, key)


def event_identity(kind: EventKind, century: int, cell: Cell, first: Identity) -> Identity:
    """The identity of an event of the century ending in ``century``."""
    payload = _EVENT_DOMAIN + f"{kind}\x00{century}\x00{cell}\x00{first}".encode("ascii")
    number = int.from_bytes(sha256(payload).digest()[:8], "big") >> (64 - 5 * KEY_LENGTH)
    key = "".join(BASE32[(number >> (5 * k)) & 31] for k in reversed(range(KEY_LENGTH)))
    return Identity(EVENT_KIND, key)


def event(
    kind: EventKind,
    century: int,
    where: Place,
    who: Iterable[tuple[Identity, str]],
    *,
    caused_by: Iterable[Identity] = (),
    effects: Iterable[Effect] = (),
    importance: float,
) -> Event:
    """An undated event of the century ending in ``century`` (data model, dates)."""
    participants = tuple(Participant(identity, role) for identity, role in who)
    causes = tuple(caused_by)
    if where.cell is None:
        raise ValueError("An event of the towns needs a position with its cell.")
    identity = event_identity(kind, century, where.cell, participants[0].id)
    return Event(
        identity, kind, StandardDate(century, None, Precision.CENTURY), None, where,
        participants, causes,
        None, tuple(effects), Origin.GENERATED, importance, 0.0,
    )


def entity(kind: EntityKind, identity: Identity, born: Event, importance: float) -> Entity:
    """A generated entity that begins with ``born``."""
    return Entity(identity, kind, born.start, born.where, Origin.GENERATED, importance, 0.0, {}, ())
