"""The year of an event of the century step (data model, dates).

An event of the century step has precision ``century``, yet a single year: drawn by a
hash of the event's identity inside the hundred years up to its snapshot's year, no
earlier than the years of its causes and, where an authored entry that caused it ends in
the century, no later than its last year (LW-R6). In a build continued with a campaign the
present is a lower bound as well: a drawn year at or before the present is drawn again
inside the years after it, while a year already after the present is kept, so rows
that the present does not reach keep their dates. A later refinement keeps the year.
"""

from collections.abc import Iterable

from map_maker.history.domain import chance
from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.state import CENTURY_YEARS, check_century

PLACEMENT = chance.salt("history.placement")
AFTER_PRESENT = chance.salt("history.placement.after-present")


def _draw(event: Identity, year: int, low: int, salt: chance.Salt, seed: int,
          latest: int | None = None) -> int:
    high = year if latest is None or latest < low else min(year, latest)
    span = high - low + 1
    return low + min(int(chance.uniform(event, year, salt, seed) * span), span - 1)


def place(
    event: Identity,
    year: int,
    seed: int,
    causes: Iterable[StandardDate] = (),
    present: int | None = None,
    latest: int | None = None,
) -> StandardDate:
    """The date of ``event``, made by the step of the century ending in ``year``.

    ``seed`` is the stage seed of the rule that writes the event; ``causes`` are the
    dates of the events in its ``caused_by``; ``present`` is the present of the
    campaign a build is continued with; ``latest`` is the last year it may take, where
    that is no earlier than the lower bounds.
    """
    check_century(year)
    first = year - CENTURY_YEARS + 1
    low = first
    for cause in causes:
        if cause.year > year:
            raise ValueError(
                f"Event {event} of the century of {year} cannot follow a cause of {cause.year}."
            )
        low = max(low, cause.year)
    drawn = _draw(event, year, low, PLACEMENT, seed, latest)
    if present is not None and drawn <= present:
        if present >= year:
            raise ValueError(
                f"Event {event}: the century of {year} has no year after the present {present}."
            )
        drawn = _draw(event, year, max(low, present + 1), AFTER_PRESENT, seed, latest)
    return StandardDate(drawn, None, Precision.CENTURY)
