"""What the game master keeps of local events (ADR-0174, LW-G6): offers pinned, dismissed or
played.

An offer is kept with its words and its days, so an edited card, a new version of the tool or a
moved date never changes what was told at the table. A line without a town is of the card
itself: pinned, it waits for the first town the party reaches that it fits; dismissed, it is
offered nowhere in the campaign.
"""

from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, replace
from enum import StrEnum

from map_maker.history.domain.dates import StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.record import EntityKind
from map_maker.history.pipeline.card_words import Words

PLAYED_YEARS = 10  # for so long a card that was played is offered nowhere


class State(StrEnum):
    PINNED = "pinned"
    DISMISSED = "dismissed"
    PLAYED = "played"


@dataclass(frozen=True)
class Kept:
    """A card as the campaign keeps it since the day ``at``. With a town it is an offer there
    until the day ``ends``, with its subjects and words; ``end`` is the number of the one of its
    ends that came about and ``note`` what the game master wrote."""

    card: str
    state: State
    at: StandardDate
    town: Identity | None = None
    ends: StandardDate | None = None
    about: tuple[str, ...] = ()
    words: Words | None = None
    end: int | None = None
    note: str | None = None

    def __post_init__(self) -> None:
        if self.town is not None and self.town.kind != EntityKind.TOWN:
            raise ValueError(f"A card is kept in a town, not in {self.town}.")
        if len({self.town is None, self.ends is None, not self.about, self.words is None}) > 1:
            raise ValueError("An offer has a town, its last day, its subjects and its words.")
        if self.state is not State.PLAYED:
            if (self.end, self.note) != (None, None):
                raise ValueError("Only a card that was played has an end and a note.")
        elif self.words is None:
            raise ValueError("A card was played in a town.")
        elif self.end is not None and not 1 <= self.end <= len(self.words.ends):
            raise ValueError(f"{self.card} has the ends 1 to {len(self.words.ends)}, not "
                             f"{self.end}.")
        if self.note is not None and not self.note.strip():
            raise ValueError("A note says something.")

    @property
    def waits(self) -> bool:
        return self.state is State.PINNED and self.town is None

    def over(self, day: StandardDate) -> bool:
        """Whether an offer has had its last day."""
        return self.ends is not None and self.ends <= day


def in_order(kept: Iterable[Kept]) -> tuple[Kept, ...]:
    return tuple(sorted(kept, key=lambda line: (line.at.sort_key(), line.card,
                                                str(line.town or ""))))


def find(kept: Iterable[Kept], card: str, town: Identity | None) -> Kept | None:
    """The line of a card in a town, or of the card itself."""
    return next((line for line in kept if (line.card, line.town) == (card, town)), None)


def offered_nowhere(kept: Iterable[Kept], day: StandardDate) -> frozenset[str]:
    """The cards the campaign has done with: dismissed as such, or played not long ago."""
    return frozenset(line.card for line in kept if (
        line.state is State.DISMISSED and line.town is None) or (
        line.state is State.PLAYED and day < replace(line.at, year=line.at.year + PLAYED_YEARS)))


def hides(line: Kept | None, day: StandardDate) -> bool:
    """Whether the line of a card in a town stands in place of its offer there."""
    return line is not None and (line.state is State.PINNED or not line.over(day))


def kept_as(state: State, old: Kept | None, offer: Callable[[], Kept], day: StandardDate,
            end: int | None = None, note: str | None = None) -> Kept:
    """The line of a card that is pinned, dismissed or played on a day. What is kept of it
    already keeps its words; ``offer`` gives those of one that is not. The end or the note of
    one that was played can be put right; what is not given stays."""
    if old is not None and old.state is State.DISMISSED and old.over(day):
        old = None  # that offer is gone, and this is another
    if old is None:
        return replace(offer(), state=state, at=day, end=end, note=note)
    if State.PLAYED is not state is old.state or State.PLAYED is old.state is not state:
        raise ValueError(f"{old.card} is {old.state.value} there already; --drop it first.")
    return replace(old, state=state, at=old.at if old.state is State.PLAYED else day,
                   end=old.end if end is None else end, note=old.note if note is None else note)


def changed(kept: Sequence[Kept], old: Kept | None, new: Kept | None) -> tuple[Kept, ...]:
    """The lines with ``new`` in place of ``old``."""
    return in_order((*(line for line in kept if line is not old),
                     *(() if new is None else (new,))))
