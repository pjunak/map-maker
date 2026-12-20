"""Identities and rows of towns, houses and courts (LW-B4, data model: identities).

A town's identity is a hash of its kind, the year of the century it was founded in and
the level-12 cell of its place; a deserted town that is resettled keeps it. A house's
is a hash of the century it took the throne in and the cell of its kingdom's heart. An
event's is a hash of its kind, the century, the cell of its place and its first
participant. Rows are written undated: an event carries its century at precision
``century`` and its causes, and the last stage of the step dates them.
"""

from collections.abc import Iterable

from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ids import Identity, cell_of, event_identity, generated
from map_maker.history.domain.record import (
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


def event(
    kind: EventKind,
    century: int,
    where: Place,
    who: Iterable[tuple[Identity, str]],
    *,
    caused_by: Iterable[Identity] = (),
    effects: Iterable[Effect] = (),
    identity: Identity | None = None,
) -> Event:
    """An undated event of the century ending in ``century`` (data model, dates),
    with importance 0: the knowledge tables give it at a date (LW-R2). Its identity is
    that of its kind, century, place and first participant unless ``identity`` gives
    another."""
    participants = tuple(Participant(identity, role) for identity, role in who)
    causes = tuple(caused_by)
    if where.cell is None:
        raise ValueError("An event of the towns needs a position with its cell.")
    if identity is None:
        identity = event_identity(kind, century, where.cell, participants[0].id)
    return Event(
        identity, kind, StandardDate(century, None, Precision.CENTURY), None, where,
        participants, causes,
        None, tuple(effects), Origin.GENERATED, 0.0, 0.0,
    )


def entity(kind: EntityKind, identity: Identity, born: Event) -> Entity:
    """A generated entity that begins with ``born``, with importance 0."""
    return Entity(identity, kind, born.start, born.where, Origin.GENERATED, 0.0, 0.0, {}, ())
