# pyright: reportUnknownMemberType=false
"""The fates of the scenario's entries in one century (ADR-0172; LW-R5).

A ``Ledger`` is made for every century of a scenario with entries. The step and the
authored entries tell it what happened to each entry (notes, a part's fate given, the
fit of the century); the overrides tell it, through ``Decisions``, where a rule read a
setting they set and which override gave the value there. ``rows`` gives one row per
entry that acts in the century (whose years touch it, an event a ``strength`` effect's
own years bring into it, a ward a lean spell it turned away brings into it; LW-R6):

- an event's parts (its effects; ``None``, a built-in kind's outcome) are ``honoured``
  unless a note says otherwise;
- an override's parts are its settings: ``honoured`` where it gave the value wherever
  the rules read the setting in its scope, ``overridden`` where it gave it nowhere,
  ``not_reached`` where its scope was not read, else ``in_part``; a setting read once
  for the whole world is decided among world-wide overrides, the later winning. A rule
  that decides once a century sets the centuries whose last year lies in the override's
  years (``Override.active``): the years it set outside its own, and its own it left
  unset, are noted (``whole_century``).
"""

import hashlib
import math
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Protocol

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.fates import (
    By,
    Code,
    EntryRef,
    Fate,
    FateRow,
    FitNote,
    Note,
    Part,
    Rank,
    fold_parts,
    part_fate,
)
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.overrides import Decision, Override, ScopeKind, scope_key
from map_maker.history.domain.scenario import AuthoredEvent, Scenario
from map_maker.history.domain.selectors import Point
from map_maker.history.domain.state import CENTURY_YEARS
from map_maker.history.pipeline.world import overrides_of

type B = NDArray[np.bool_]
type I64 = NDArray[np.int64]
type Where = Identity | Point | None

STAGE = "history.fates"
ALGORITHM = "fates@4"

SCENARIO = "scenario"
OVERRIDE = "override"


class Acting(Protocol):
    """An authored event as the ledger reads it (``authored.Entry``)."""

    @property
    def number(self) -> int: ...

    @property
    def event(self) -> AuthoredEvent: ...

    @property
    def start(self) -> float: ...

    @property
    def end(self) -> float: ...


def override_pointers(scenario: Scenario) -> tuple[str, ...]:
    """The pointer of every override of ``overrides_of(scenario)``, in its order: the
    scenario's own, then those that lead up to its events."""
    out = [f"/overrides/{n}" for n in range(len(scenario.overrides))]
    for k, event in enumerate(scenario.events):
        out += [f"/events/{k}/lead_up/overrides/{m}"
                for m in range(len(event.lead_up.overrides))]
    return tuple(out)


def event_ref(number: int, event: AuthoredEvent) -> EntryRef:
    return EntryRef(SCENARIO, f"/events/{number}", event.id, event.kind.value)


def override_refs(scenario: Scenario) -> tuple[EntryRef, ...]:
    """Every override of ``overrides_of(scenario)`` as an entry: its pointer, and an
    identity made from what it sets, where and when (not its note), so that a continued
    build whose scenario moved it still finds its rows; overrides alike take ``-2``,
    ``-3`` in their order."""
    seen: dict[str, int] = {}
    out: list[EntryRef] = []
    for pointer, override in zip(override_pointers(scenario), overrides_of(scenario),
                                 strict=True):
        described = repr((sorted((name, repr(value)) for name, value in override.values.items()),
                          repr(override.scope), override.start, override.until))
        key = hashlib.sha256(described.encode("utf-8")).hexdigest()[:16]
        seen[key] = seen.get(key, 0) + 1
        if seen[key] > 1:
            key += f"-{seen[key]}"
        out.append(EntryRef(SCENARIO, pointer, Identity(OVERRIDE, key), OVERRIDE))
    return tuple(out)


def by(ref: EntryRef) -> By:
    """An entry of the scenario as the one that won or decided."""
    return By(ref, Rank.SCENARIO)


def century_date(year: int) -> StandardDate:
    return StandardDate(year, None, Precision.CENTURY)


def share(start: float, end: float, year: int) -> float:
    """The part of the century ``year`` (its years ``year - 99`` to ``year``) that the
    years from ``start`` until ``end`` cover; an instant covers none."""
    if end <= start:
        return 0.0
    first, after = year - CENTURY_YEARS + 1, year + 1
    return round(max(0.0, min(end, after) - max(start, first)) / CENTURY_YEARS, 6)


def override_touches(override: Override, year: int) -> bool:
    """Whether the years of ``override`` touch the century ``year``."""
    return ((override.start is None or override.start <= year)
            and (override.until is None or override.until > year - CENTURY_YEARS + 1))


def override_share(override: Override, year: int) -> float:
    start = -math.inf if override.start is None else float(override.start)
    until = math.inf if override.until is None else float(override.until)
    return share(start, until, year)


# -- where the rules read a setting --------------------------------------------------------------


@dataclass
class Decisions:
    """Where the century's rules read a setting an override sets: by override and
    setting, how often it held there, how often it gave the value, to whom it lost (with
    whether by scope) and where; the notes of events that forced what a setting governs;
    and for ``DIVISION`` the override that gave each node's value (-1 none)."""

    held: Counter[tuple[int, str]] = field(default_factory=Counter[tuple[int, str]])
    won: Counter[tuple[int, str]] = field(default_factory=Counter[tuple[int, str]])
    lost: dict[tuple[int, str], Counter[tuple[int, bool]]] = field(
        default_factory=dict[tuple[int, str], Counter[tuple[int, bool]]])
    where: dict[tuple[int, str, int], Where] = field(
        default_factory=dict[tuple[int, str, int], Where])
    placed: set[str] = field(default_factory=set[str])
    against: dict[tuple[int, str], list[Note]] = field(
        default_factory=dict[tuple[int, str], list[Note]])
    division: I64 | None = None

    def record(self, setting: str, decision: Decision, where: Where, count: int = 1) -> None:
        """A rule read ``setting`` at one place (``count`` places alike)."""
        if decision.winner is None or count <= 0:
            return
        self.placed.add(setting)
        winner = decision.winner
        self.held[(winner, setting)] += count
        self.won[(winner, setting)] += count
        for loser, narrower in decision.lost:
            self.held[(loser, setting)] += count
            self.lost.setdefault((loser, setting), Counter())[(winner, narrower)] += count
            self.where.setdefault((loser, setting, winner), where)

    def record_nodes(self, setting: str, painted: Sequence[tuple[int, Override, B]],
                     world: int | None, size: int) -> None:
        """``setting`` read at every node: ``painted`` lists the overrides of narrower
        scopes in the order they are applied (the narrowest last, so it wins), each with
        its nodes; ``world`` is the world-wide override that sets it, if any."""
        owner = np.full(size, -1 if world is None else world, dtype=np.int64)
        for number, _, nodes in painted:
            owner[nodes] = number
        self.division = owner
        keys = {number: scope_key(override.scope, number) for number, override, _ in painted}
        holders = [(number, nodes) for number, _, nodes in painted]
        if world is not None:
            holders.insert(0, (world, np.ones(size, dtype=bool)))
            keys[world] = (0, 0.0, world)
        for number, nodes in holders:
            held = int(nodes.sum())
            if not held:
                continue
            self.placed.add(setting)
            self.held[(number, setting)] += held
            winners = owner[nodes]
            self.won[(number, setting)] += int((winners == number).sum())
            for other in np.unique(winners).tolist():
                if other == number or other < 0:
                    continue
                count = int((winners == other).sum())
                narrower = keys[other][:2] != keys[number][:2]
                self.lost.setdefault((number, setting), Counter())[(other, narrower)] += count

    def note_against(self, number: int, setting: str, note: Note) -> None:
        notes = self.against.setdefault((number, setting), [])
        if note not in notes:
            notes.append(note)


# -- the ledger of one century --------------------------------------------------------------------


@dataclass
class Ledger:
    """The fates of one century: what the step tells about each entry, and the
    overrides' decisions."""

    scenario: Scenario
    year: int
    acting: tuple[Acting, ...]
    decisions: Decisions = field(default_factory=Decisions)
    notes: dict[str, dict[Part, list[Note]]] = field(
        default_factory=dict[str, dict[Part, list[Note]]])
    given: dict[str, dict[Part, Fate]] = field(default_factory=dict[str, dict[Part, Fate]])
    fits: dict[str, FitNote] = field(default_factory=dict[str, FitNote])

    @classmethod
    def of(cls, scenario: Scenario, year: int, acting: Iterable[Acting]) -> Ledger | None:
        """The ledger of the century ``year``; None for a scenario without entries."""
        if not scenario.events and not overrides_of(scenario):
            return None
        return cls(scenario, year, tuple(acting))

    def ref(self, entry: Acting) -> EntryRef:
        return event_ref(entry.number, entry.event)

    def note(self, entry: Acting, part: Part, note: Note) -> None:
        """A note on a part of an event."""
        notes = self.notes.setdefault(self.ref(entry).at, {}).setdefault(part, [])
        if note not in notes:
            notes.append(note)

    def give(self, entry: Acting, part: Part, fate: Fate) -> None:
        """A part of an event whose fate does not follow from its notes."""
        self.given.setdefault(self.ref(entry).at, {})[part] = fate

    def fit(self, entry: Acting, fit: FitNote) -> None:
        self.fits[self.ref(entry).at] = fit

    def rows(self) -> tuple[FateRow, ...]:
        """One row per entry that acts in the century (``acting``) and per override whose
        years touch it."""
        rows = [self._event_row(entry) for entry in self.acting]
        rows += self._override_rows()
        return tuple(sorted(rows, key=lambda row: (row.entry.document, row.entry.at)))

    def _event_row(self, entry: Acting) -> FateRow:
        ref = self.ref(entry)
        notes = self.notes.get(ref.at, {})
        given = self.given.get(ref.at, {})
        parts = set(notes) | set(given)
        fate = fold_parts(part_fate(notes.get(part, ()), given.get(part)) for part in parts)
        return FateRow(ref, Rank.SCENARIO, None, self.year, share(entry.start, entry.end,
                                                                   self.year),
                       fate, self.fits.get(ref.at), _sorted(n for ns in notes.values()
                                                             for n in ns))

    def _override_rows(self) -> list[FateRow]:
        overrides = overrides_of(self.scenario)
        refs = override_refs(self.scenario)
        world_winner = _world_winners(overrides, self.year)
        out: list[FateRow] = []
        for number, override in enumerate(overrides):
            if not override_touches(override, self.year):
                continue
            parts: dict[Part, tuple[Fate | None, list[Note]]] = {}
            if override.active(self.year):
                for setting in sorted(override.values):
                    parts[setting] = self._setting(number, override, setting, refs,
                                                   world_winner)
            whole = self._whole_century(override, refs[number])
            if whole is not None:
                parts[None] = (None, [whole])
            fate = fold_parts(part_fate(notes, given) for given, notes in parts.values())
            out.append(FateRow(refs[number], Rank.SCENARIO, None, self.year,
                               override_share(override, self.year), fate, None,
                               _sorted(n for _, notes in parts.values() for n in notes)))
        return out

    def _setting(self, number: int, override: Override, setting: str,
                 refs: Sequence[EntryRef], world_winner: Mapping[str, int]
                 ) -> tuple[Fate | None, list[Note]]:
        """The fate of one setting of an active override, with its notes."""
        d = self.decisions
        notes = list(d.against.get((number, setting), ()))
        when = century_date(self.year)
        if setting in d.placed:
            held = d.held[(number, setting)]
            if not held and notes:  # read only where an event forced what it governs
                return None, notes
            if not held:
                return Fate.NOT_REACHED, [Note(
                    Code.FOUND_NOTHING, setting,
                    f"No place or kingdom of its scope read {setting} in the century to "
                    f"{self.year}.", when=when)]
            won = d.won[(number, setting)]
            lost = d.lost.get((number, setting), Counter[tuple[int, bool]]())
            for (winner, narrower), count in sorted(lost.items()):
                notes.append(Note(
                    Code.NARROWER_SCOPE if narrower else Code.LATER_ENTRY, setting,
                    f"{refs[winner].at} gave {setting} where both hold ({count} of the "
                    f"{held} places or kingdoms where it held), "
                    + ("by its narrower scope." if narrower else "as the later entry."),
                    by(refs[winner]), d.where.get((number, setting, winner)), when))
            if not won:
                return Fate.OVERRIDDEN, notes
            return None, notes
        if override.scope.kind is ScopeKind.WORLD:
            winner = world_winner[setting]
            if winner != number:
                notes.append(Note(
                    Code.LATER_ENTRY, setting,
                    f"{refs[winner].at} sets {setting} for the whole world later in the "
                    "list, and gave it.", by(refs[winner]), None, when))
                return Fate.OVERRIDDEN, notes
            return None, notes
        if notes:  # read only where an event forced what it governs
            return None, notes
        return Fate.NOT_REACHED, [Note(
            Code.FOUND_NOTHING, setting,
            f"No rule read {setting} in its scope in the century to {self.year}.",
            when=when)]

    def _whole_century(self, override: Override, ref: EntryRef) -> Note | None:
        """The years a rule set by the override outside its own, or left unset of its
        own, in this century."""
        first = self.year - CENTURY_YEARS + 1
        when = century_date(self.year)
        if override.active(self.year):
            if override.start is not None and override.start > first:
                return Note(Code.WHOLE_CENTURY, None,
                            f"Settings hold for whole centuries: it set the years {first} to "
                            f"{override.start - 1} as well, before its own from "
                            f"{override.start}.", when=when)
            return None
        start = first if override.start is None else max(first, override.start)
        assert override.until is not None
        return Note(Code.WHOLE_CENTURY, None,
                    f"Settings hold for whole centuries: its years {start} to "
                    f"{override.until - 1} were left unset, since it does not hold in "
                    f"{self.year}, the century's last year.", when=when)


def _world_winners(overrides: Sequence[Override], year: int) -> dict[str, int]:
    """By setting, the world-wide override active in ``year`` that gives it: the later."""
    out: dict[str, int] = {}
    for number, override in enumerate(overrides):
        if override.scope.kind is ScopeKind.WORLD and override.active(year):
            for setting in override.values:
                out[setting] = number
    return out


def _sorted(notes: Iterable[Note]) -> tuple[Note, ...]:
    return tuple(sorted(notes, key=lambda n: (str(n.part), n.code.value, n.text)))
