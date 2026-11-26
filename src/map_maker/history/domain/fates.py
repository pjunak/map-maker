"""The fate of every authored entry (ADR-0172; data model, the build on disk; LW-R5).

Every century a build writes one row per entry of the scenario that acts in it: how far
the entry was honoured there, why, and its fit note. An entry is named by the document
it stands in and a JSON pointer into that document (``/events/3``, ``/overrides/0``,
``/events/2/lead_up/overrides/1``), so that ranks not built yet (a campaign's entries, a
situation's) are rows of the same file.

A century's fate folds the fates of the entry's parts (its effects, a built-in kind's
outcome, an override's settings); the entry's fate in a build folds its centuries.
"""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from enum import StrEnum
from math import isfinite

from map_maker.history.domain.dates import StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.selectors import Point

CENTURY_YEARS = 100  # as in domain/state.py, which holds fate rows in a century


class Rank(StrEnum):
    """The order of precedence, highest first (ADR-0172)."""

    CAMPAIGN = "campaign"
    SCENARIO = "scenario"
    SITUATION = "situation"
    TONE = "tone"
    GOAL = "goal"
    CARD = "card"


class Fate(StrEnum):
    """What became of an entry in a century, or in a build."""

    HONOURED = "honoured"
    IN_PART = "in_part"
    OVERRIDDEN = "overridden"
    NOT_REACHED = "not_reached"


class Code(StrEnum):
    """Why a fate is what it is."""

    WHOLE_CENTURY = "whole_century"  # a rule that decides once a century acted on all of it
    NOT_HELD = "not_held"  # what it set does not stand at the century's end
    MISSED = "missed"  # a kingdom of a union's circle left out
    NARROWER_SCOPE = "narrower_scope"  # an override of a narrower scope won where both hold
    LATER_ENTRY = "later_entry"  # a later override of the same scope won
    AGAINST_SETTING = "against_setting"  # an event forced what the setting governs
    OUTCOME_SET = "outcome_set"  # another entry set a drawn outcome
    HARM_WITHOUT_RULE = "harm_without_rule"  # a listed harm no rule makes yet
    FOUND_NOTHING = "found_nothing"  # nothing to act on
    GAVE_WAY = "gave_way"  # a later entry of the century, whose years do not meet, decided it
    OUTLIVED = "outlived"  # a state inside one century shown at its end, after its years
    CAUSED_LATE = "caused_late"  # a row it caused starts after its years: what it follows is later
    UNDER_WAY = "under_way"  # a lean spell under way at a ward's start, not turned away
    TO_SETTLE = "to_settle"  # reserved for a campaign (ADR-0172, item 8)


IN_PART_CODES = frozenset({
    Code.WHOLE_CENTURY, Code.NOT_HELD, Code.MISSED, Code.NARROWER_SCOPE, Code.LATER_ENTRY,
    Code.AGAINST_SETTING, Code.GAVE_WAY, Code.OUTLIVED, Code.CAUSED_LATE, Code.UNDER_WAY,
})
"""Codes that make a part of an entry ``in_part``."""
NOT_REACHED_CODES = frozenset({Code.FOUND_NOTHING})
"""Codes of a part that found nothing to act on."""

DOCUMENTS = ("scenario", "campaign")
"""The documents an entry stands in: the build's resolved scenario; a campaign's files."""


@dataclass(frozen=True)
class EntryRef:
    """An entry: its document, a JSON pointer into it, its identity if it has one and its
    kind (an event's kind, or ``override``)."""

    document: str
    at: str
    id: Identity | None
    kind: str

    def __post_init__(self) -> None:
        if self.document not in DOCUMENTS:
            raise ValueError(f"An entry stands in one of {list(DOCUMENTS)}, not "
                             f"{self.document!r}.")
        if not self.at.startswith("/"):
            raise ValueError(f"An entry is named by a JSON pointer, not {self.at!r}.")
        if not self.kind:
            raise ValueError("An entry has a kind.")

    @property
    def key(self) -> tuple[str, str]:
        return (self.document, self.at)

    @property
    def name(self) -> str:
        """How messages and summaries name it: its pointer and its identity."""
        return self.at if self.id is None else f"{self.at} {self.id}"


@dataclass(frozen=True)
class By:
    """The entry that won over another, or decided its outcome, with its rank."""

    entry: EntryRef
    rank: Rank


@dataclass(frozen=True)
class FitNote:
    """How far the history supported an authored event in a century: words, and a number
    from 0 (imposed against the history) to 1 (it would have happened)."""

    text: str
    score: float

    def __post_init__(self) -> None:
        if not self.text.strip():
            raise ValueError("A fit note needs words.")
        if not (isfinite(self.score) and 0 <= self.score <= 1):
            raise ValueError(f"A fit's score must be 0 to 1, not {self.score}.")


type Part = int | str | None
"""What part of an entry a note concerns: an effect's index, an override's setting, or
the entry as a whole (a built-in kind's outcome)."""


@dataclass(frozen=True)
class Note:
    """Why a fate is what it is: a code, the part it concerns, words, the entry that won or
    decided, where and when."""

    code: Code
    part: Part
    text: str
    by: By | None = None
    where: Identity | Point | None = None
    when: StandardDate | None = None

    def __post_init__(self) -> None:
        if not self.text.strip():
            raise ValueError("A note needs words.")
        if isinstance(self.part, bool) or (isinstance(self.part, int) and self.part < 0):
            raise ValueError(f"A note's part is an effect's index or a setting, not "
                             f"{self.part!r}.")


@dataclass(frozen=True)
class FateRow:
    """An entry's fate in one century."""

    entry: EntryRef
    rank: Rank
    origin: EntryRef | None  # the situation or tone that expanded into it ("from")
    century: int
    share: float
    fate: Fate
    fit: FitNote | None
    notes: tuple[Note, ...] = ()

    def __post_init__(self) -> None:
        if isinstance(self.century, bool) or self.century < CENTURY_YEARS or (
                self.century % CENTURY_YEARS):
            raise ValueError(f"A fate is of a century's year, not {self.century}.")
        if not (isfinite(self.share) and 0 <= self.share <= 1):
            raise ValueError(f"A share of a century is 0 to 1, not {self.share}.")


def part_fate(notes: Iterable[Note], given: Fate | None = None) -> Fate:
    """A part's fate: the one given (an override that won nowhere, or was read nowhere),
    else ``in_part`` with a note that makes it so, ``not_reached`` with one that found
    nothing, else ``honoured``."""
    codes = {note.code for note in notes}
    if given is not None:
        return given
    if codes & IN_PART_CODES:
        return Fate.IN_PART
    if codes & NOT_REACHED_CODES:
        return Fate.NOT_REACHED
    return Fate.HONOURED


def fold_parts(fates: Iterable[Fate]) -> Fate:
    """A century's fate from its parts': all honoured, all overridden or all not reached
    give that fate, anything else ``in_part``; no part is ``honoured``."""
    found = set(fates)
    if not found:
        return Fate.HONOURED
    if len(found) == 1:
        return next(iter(found))
    return Fate.IN_PART


def fold_centuries(rows: Sequence[FateRow]) -> tuple[Fate, float | None]:
    """An entry's fate in a build and its fit's score: ``overridden`` or ``not_reached``
    if so in every century, ``honoured`` if every century is honoured or not reached,
    else ``in_part``; the fit is the mean of the centuries' fits weighted by ``share``
    (plain when every share is 0, as an instant's)."""
    if not rows:
        raise ValueError("An entry's fate in a build needs a century.")
    fates = {row.fate for row in rows}
    if fates == {Fate.OVERRIDDEN}:
        fate = Fate.OVERRIDDEN
    elif fates == {Fate.NOT_REACHED}:
        fate = Fate.NOT_REACHED
    elif fates <= {Fate.HONOURED, Fate.NOT_REACHED}:
        fate = Fate.HONOURED
    else:
        fate = Fate.IN_PART
    fitted = [(row.share, row.fit.score) for row in rows if row.fit is not None]
    if not fitted:
        return fate, None
    weight = sum(share for share, _ in fitted)
    if weight <= 0:
        return fate, round(sum(score for _, score in fitted) / len(fitted), 4)
    return fate, round(sum(share * score for share, score in fitted) / weight, 4)


@dataclass(frozen=True)
class EntryFate:
    """An entry of a build's scenario: its rows century by century, its fate and its fit's
    score in the build. ``reason`` says why an entry has no rows (``outside``: its years lie
    outside the built centuries; ``taken``: they lie in centuries a continued build took
    from its parent, which were built without it) or that rows of the parent's centuries
    name an entry the scenario no longer holds (``gone``)."""

    entry: EntryRef
    rows: tuple[FateRow, ...]
    fate: Fate | None
    fit: float | None
    reason: str | None = None


FATE_WORDS = {Fate.HONOURED: "honoured", Fate.IN_PART: "in part",
              Fate.OVERRIDDEN: "overridden", Fate.NOT_REACHED: "not reached"}


def first_note(rows: Sequence[FateRow]) -> str:
    """How many of an entry's centuries were honoured, and the first note that says why
    another was not, with how many more there are."""
    honoured = sum(1 for row in rows if row.fate is Fate.HONOURED)
    said = f"honoured in {honoured} of {len(rows)} centuries"
    notes = [(row.century, note) for row in rows if row.fate is not Fate.HONOURED
             for note in row.notes
             if note.code in IN_PART_CODES | NOT_REACHED_CODES or row.fate is Fate.OVERRIDDEN]
    if not notes:
        return said
    century, note = notes[0]
    more = f" (+{len(notes) - 1} more)" if len(notes) > 1 else ""
    return f"{said}; {century}: {note.text} ({note.code.value}){more}"
