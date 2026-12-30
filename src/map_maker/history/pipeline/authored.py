# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false
# pyright: reportUnknownArgumentType=false
"""Authored events and overrides in the century step (ADR-0159, ADR-0162; LW-E1).

An authored event is imposed forward: it acts in the centuries of its years and changes
nothing before the century of its start. Each century the step asks this module, at the
places where the rules leave room, what the scenario sets:

- **Overrides** with a scope narrower than the world reach the rules that read their
  settings per place (``DIVISION``: land kept united or divided) or per kingdom (the
  chances of risings, absorbing, yielding), resolved with ``Resolver.resolve`` at each
  place or kingdom's heart (``Overrides``). A kingdom scope named by a selector is
  resolved in the first century it holds and carried in the snapshot.
- **Selectors** of an event are resolved against the century's kingdoms as they are
  settled and merged, before faith, houses and relations (``Kingdoms``): the house,
  capital and creed a selector or a scope reads are those the kingdom had at the
  century's start. An event that lasts several centuries is resolved anew in each.
- **Built-in kinds** run their rule with participants and outcome forced: ``union``
  (every kingdom with its heart in the circle merged by arms for the event's years,
  ``unions.Pin``; ``outcome.merge`` false makes them clients instead, and
  ``outcome.outlasts`` false ends the union with its years), ``client_rose`` and
  ``province_rose`` (the kingdom named, or every client or province with its heart in
  the event's area, rises; ``outcome.winner`` sets who wins, else the rule decides;
  ``likely`` and ``never`` scale the rule's chance instead) and ``court_converted`` (the
  court takes the faith, and keeps it through the event's years).
- **Custom events** act only through their effects (``levers``); a ward (the ``protect``
  and ``size_band`` levers) is read by the rules that harm a town (``wards.py``).
- **The fit note** says how far the history supported the event: what the rules would
  have done and what was imposed, with a score from 0 (imposed against the history) to 1
  (it would have happened). It is worked out in every century the event acts in and
  written into that century's fates (``fates.Ledger``), not on the event's row.
- **Fates and claims** (ADR-0172, LW-R5). What an entry sets of one thing (a kingdom's
  overlord or rising, how two kingdoms stand, the realm of a settled kingdom, a court's
  creed, a place's faith, a town's size) is a claim; two entries that claim one thing
  with different values contradict, and the build stops naming both (``Claims``): before
  it starts where the scenario names the thing (``check``, ``check_areas``), else in the
  century that shows it. A rising whose outcome is drawn takes the value another entry
  sets. What each entry did is checked on the century's outcome and noted in its fate.
- **A state inside one century** (LW-R8): the snapshot is the state of the century's last
  day, so a relation or a court held for days that end before it sets nothing there. It is
  written with its interval: the entry's row, and for an overlord or a creed the facts of
  its days (``Century.facts_inside``). A size band inside one century found nothing.

An entry that cannot be honoured stops the build with ``AuthoredError``, naming the entry
and why: a kingdom that does not exist then, a selector that finds nothing, a client that
had no overlord to rise against, a union whose place nobody holds.
"""

import math
from collections.abc import Container, Iterable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from math import asin, atan2, degrees
from types import MappingProxyType
from typing import Any, ClassVar, cast

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain.dates import (
    Precision,
    StandardDate,
    date_of,
    first_day,
)
from map_maker.history.domain.fates import Code, FitNote, Note
from map_maker.history.domain.ids import Identity, cell_of, generated_of, key_number
from map_maker.history.domain.knowledge import date_plus
from map_maker.history.domain.overrides import (
    Area,
    Circle,
    Decision,
    Local,
    Override,
    Resolver,
    ScopeKind,
)
from map_maker.history.domain.record import (
    Authored,
    Effect,
    EntityKind,
    Event,
    EventKind,
    Fact,
    FactOp,
    Lever,
    Origin,
    Participant,
    Place,
    Predicate,
    Value,
)
from map_maker.history.domain.scenario import (
    AuthoredEffect,
    AuthoredEvent,
    Scenario,
    Strength,
    Where,
)
from map_maker.history.domain.selectors import (
    Holds,
    KingdomArrays,
    Point,
    Role,
    Selector,
    SelectorError,
    select,
)
from map_maker.history.domain.settings import Disposition, Settings, SettingValue
from map_maker.history.domain.state import CENTURY_YEARS, Column, Snapshot
from map_maker.history.pipeline import fates, levers, relations, risings
from map_maker.history.pipeline import town_records as rows
from map_maker.history.pipeline.levers import LeverError, Relation
from map_maker.history.pipeline.unions import Pin
from map_maker.history.pipeline.world import (
    KINGDOM_SETTINGS,
    PLACE_SETTINGS,
    overrides_of,
)
from map_maker.terrain.domain.seeds import stage_seed

type B = NDArray[np.bool_]
type I64 = NDArray[np.int64]
type F64 = NDArray[np.float64]

STAGE = "history.authored"
ALGORITHM = "authored@8"


# A kingdom scope found by a selector, resolved in the first century it holds: the
# override's number among the scenario's overrides and the kingdom's key.
SCOPE_TABLE = "authored_scope"
SCOPE_OVERRIDE = Column(SCOPE_TABLE, "override", np.dtype(np.int32))
SCOPE_KINGDOM = Column(SCOPE_TABLE, "kingdom", np.dtype(np.uint64))

HONOURED: frozenset[EventKind] = frozenset({
    EventKind.CUSTOM, EventKind.UNION, EventKind.CLIENT_ROSE, EventKind.PROVINCE_ROSE,
    EventKind.COURT_CONVERTED,
})
"""Kinds of event a build takes set by hand."""

_DISASTERS = frozenset({
    EventKind.PESTILENCE, EventKind.DROUGHT, EventKind.COLD_SPELL, EventKind.FLOOD,
    EventKind.ERUPTION, EventKind.EARTHQUAKE, EventKind.SEA_WAVE,
})
_REFINED = frozenset({EventKind.CAMPAIGN, EventKind.BATTLE, EventKind.SIEGE, EventKind.REIGN})

OUTCOMES: Mapping[EventKind, tuple[str, ...]] = {
    EventKind.UNION: ("merge", "outlasts"),
    EventKind.CLIENT_ROSE: ("winner",),
    EventKind.PROVINCE_ROSE: ("winner",),
}
"""What the outcome of a built-in kind may set."""
WINNERS: Mapping[EventKind, tuple[str, str]] = {
    EventKind.CLIENT_ROSE: ("client", "overlord"),
    EventKind.PROVINCE_ROSE: ("province", "crown"),
}
"""For a rising: the winner when it breaks free, and when it is put down."""

_CLIENT_SETTINGS = ("REVOLT", "REVOLT_KM", "REVOLT_FAITH", "REVOLT_FREE")
_HARMS_WITHOUT_RULE = frozenset({"flood", "eruption", "earthquake", "sea_wave"})
_UNWEIGHED = frozenset({Lever.PEOPLE, Lever.HARVEST, Lever.STRENGTH})
_ANNEX_SETTINGS = ("ANNEX", "ANNEX_P", "ANNEX_KM", "ANNEX_FREE")
_PROVINCE_SETTINGS = ("RISE", "RISE_WINS", "RISE_KM")


class AuthoredError(ValueError):
    """An authored entry that cannot be honoured: the build stops."""


class StepError(ValueError):
    """A value of a century written a second time (LW-R11): the build stops."""


def write_once(owner: object, who: str, name: str, value: object,
               gathering: Container[str] = ()) -> None:
    """Set ``name`` of ``owner`` (``who`` names it) once in a century: a second write raises
    ``StepError``. A member has no default, so a read before the write raises
    ``AttributeError``. What is stored cannot change: a top-level array is made read-only;
    a dict is stored as a read-only copy, a list as a tuple and a set as a frozenset,
    except the members in ``gathering``, which several blocks add keys to."""
    if name in owner.__dict__:
        raise StepError(f"{who}.{name} is written twice: each value of a century is set "
                        "once, by one block of the step.")
    if isinstance(value, np.ndarray):
        value.setflags(write=False)
    elif name not in gathering:
        if isinstance(value, dict):
            value = MappingProxyType(dict(cast(dict[Any, Any], value)))
        elif isinstance(value, list):
            value = tuple(cast(list[Any], value))
        elif isinstance(value, set):
            value = frozenset(cast(set[Any], value))
    object.__setattr__(owner, name, value)


def refusal(kind: EventKind) -> str | None:
    """Why an event of ``kind`` set by hand is not honoured; None when it is."""
    if kind in HONOURED:
        return None
    if kind in _DISASTERS:
        return ("disasters set by hand are LW-E3's; a custom event with the people or "
                "harvest lever acts now")
    if kind in _REFINED:
        return "campaigns, battles, sieges and reigns are refinement (LW-F1)"
    if kind is EventKind.SPARED:
        return "a spared event is written by a ward (LW-E2)"
    if kind in (EventKind.FAITH_FOUNDED, EventKind.SCHISM):
        return "set a faith's founding in the scenario's faiths (founded, place, parent)"
    if kind is EventKind.DIED_OUT:
        return "a people that dies out comes with several peoples (LW-H2)"
    return ("no rule takes it set by hand; set a custom event with levers instead (a war "
            "is the relation lever 'hostile' between two kingdoms)")


def applies(scenario: Scenario) -> bool:
    """Whether a scenario authors anything the step applies beside world-wide
    overrides."""
    return bool(scenario.events) or any(
        o.scope.kind is not ScopeKind.WORLD for o in overrides_of(scenario))


# -- entries -------------------------------------------------------------------------------


@dataclass(frozen=True)
class Entry:
    """An authored event with its place in the scenario: the days it holds, from ``start``
    until ``end``, the first day it no longer holds (``levers.event_days``: an instant holds
    the day or the year it is dated to)."""

    number: int
    event: AuthoredEvent
    start: int
    end: int
    days: int = 360  # days of a standard year

    @classmethod
    def of(cls, number: int, event: AuthoredEvent, days_per_year: int) -> Entry:
        return cls(number, event, *levers.event_days(event, days_per_year), days_per_year)

    @property
    def name(self) -> str:
        return f"{self.event.id} (events[{self.number}])"

    def fail(self, year: int, problem: str) -> AuthoredError:
        return AuthoredError(f"{self.name} cannot be honoured in the century of {year}: "
                             f"{problem}")

    def begins(self, year: int) -> bool:
        """Whether it starts in the century ``year``: the years ``year - 99`` to
        ``year``."""
        return year - CENTURY_YEARS < self.event.start.year <= year

    def active(self, year: int) -> bool:
        """Whether its days touch the century ``year``."""
        return self._touches((self.start, self.end), year)

    def _touches(self, held: tuple[int, int], year: int) -> bool:
        """Whether days from the first of ``held`` until the second touch the century
        ``year``."""
        return held[0] < (year + 1) * self.days and held[1] > (
            year - CENTURY_YEARS + 1) * self.days

    @property
    def lasting(self) -> bool:
        """Whether it has a duration (else it is an instant)."""
        return self.event.lasts is not None

    def holds_last_day(self, year: int) -> bool:
        """Whether it holds the last day of the century ``year``: the day its snapshot is
        of."""
        return self.start < (year + 1) * self.days <= self.end

    def forces(self, year: int) -> bool:
        """Whether it sets the snapshot of the century ``year`` where it sets a state (a
        relation, a court's faith for some years, a town's size band): one with a duration
        holds the century's last day; an instant acts in the century of its start
        (LW-R6)."""
        return self.holds_last_day(year) if self.lasting else self.begins(year)

    def ends_in(self, year: int) -> bool:
        """Whether it has a duration and its years end inside the century ``year``: the
        century whose rows that change what it held are dated after its end."""
        return self.lasting and not self.forces(year) and self.active(year)

    def inside(self, year: int) -> bool:
        """Whether its duration lies inside the century ``year`` and ends before its last
        day: it sets no snapshot, and a state it sets is written with its interval
        (``Century.facts_inside``; LW-R8)."""
        return self.ends_in(year) and self.begins(year)

    def over(self) -> StandardDate:
        """The date from which it no longer holds: a year where it is dated by years, else
        a day (``date_plus``, as every reader of its row counts); an instant's by its
        day."""
        start, lasts = self.event.start, self.event.lasts
        return date_of(self.end, self.days) if lasts is None else date_plus(
            start, lasts, self.days)

    def latest(self) -> int:
        """The last year it holds a day of: the last a row it causes may start in."""
        return (self.end - 1) // self.days

    def strength_days(self, effect: AuthoredEffect) -> tuple[int, int]:
        """The days a ``strength`` effect holds: its own ``years`` from the entry's start,
        else the entry's."""
        return levers.effect_days(effect, (self.start, self.end), self.days)

    def share(self, year: int) -> float:
        """The part of the century ``year`` it covers; an instant covers none."""
        return fates.share(self.start, self.end, year, self.days) if self.lasting else 0.0

    def reaches(self, year: int) -> bool:
        """Whether it acts in the century ``year``: its days touch it, or the days of one
        of its ``strength`` effects do."""
        return self.active(year) or any(
            self._touches(self.strength_days(e), year) for e in self.event.effects
            if e.lever is Lever.STRENGTH)

    @property
    def kingdoms(self) -> bool:
        """Whether it acts on kingdoms (else only through ``people`` and ``harvest``)."""
        return self.event.kind is not EventKind.CUSTOM or any(
            e.lever not in (Lever.PEOPLE, Lever.HARVEST) for e in self.event.effects)


def entries(scenario: Scenario) -> tuple[Entry, ...]:
    days = scenario.calendar.days_per_year
    return tuple(Entry.of(n, e, days) for n, e in enumerate(scenario.events))


# -- the static check ----------------------------------------------------------------------------


def check(scenario: Scenario) -> None:
    """Refuse every authored entry no rule can honour, naming it and why. What can be
    known only during the build (a kingdom that does not exist then, a selector that
    finds nothing) stops the build when it is met."""
    for number, entity in enumerate(scenario.entities):
        if entity.kind not in (EntityKind.REGION, EntityKind.DEITY):
            raise AuthoredError(
                f"{entity.id} (entities[{number}]): a {entity.kind} set by hand is not placed "
                "by any rule yet; regions (for scopes) and deities (for causes) are taken. A "
                f"generated {entity.kind} is named by the identity a build gave it.")
    for number, fact in enumerate(scenario.facts):
        raise AuthoredError(f"facts[{number}] ({fact.s} {fact.p}): facts set by hand are not "
                            "applied yet; no rule reads them.")
    span = scenario.span
    days = scenario.calendar.days_per_year
    known = {e.id: Entry.of(n, e, days) for n, e in enumerate(scenario.events)}
    faiths = {f.id for f in scenario.faiths}
    for entry in known.values():
        event = entry.event
        why = refusal(event.kind)
        if why is not None:
            raise AuthoredError(f"{entry.name}: an event of kind {event.kind} is not honoured: "
                                f"{why}.")
        if not span.first - CENTURY_YEARS < event.start.year <= span.last:
            raise AuthoredError(f"{entry.name} starts in {event.start.year}, outside the "
                                f"history's years {span.first - CENTURY_YEARS + 1} to "
                                f"{span.last}.")
        if event.strength is not Strength.MUST:
            if event.kind not in WINNERS:
                raise AuthoredError(f"{entry.name}: only a rising may be '{event.strength}' "
                                    "(a factor on its chance); an override of a rule's rate "
                                    "does that for the rest.")
            if event.outcome:
                raise AuthoredError(f"{entry.name}: an event that is '{event.strength}' sets "
                                    "no outcome.")
        for cause in (*(() if event.cause is None else event.cause.events),
                      *event.lead_up.events):
            before = known.get(cause)
            if before is not None and before.event.start > event.start:
                raise AuthoredError(f"{entry.name} starts before its cause {cause}.")
        _check_outcome(entry)
        _check_roles(entry, faiths)
        _check_place(entry, scenario)
        for m, effect in enumerate(event.effects):
            try:
                levers.check(effect, scenario.regions, lasting=entry.lasting)
            except (LeverError, ValueError) as error:
                raise AuthoredError(f"{entry.name}, effects[{m}]: {error}") from None
            if effect.lever is Lever.BELIEF and Identity.parse(
                    str(effect.numbers["faith"])) not in faiths:
                raise AuthoredError(f"{entry.name}, effects[{m}]: {effect.numbers['faith']} is "
                                    "not a faith of the scenario.")
        if event.kind is EventKind.CUSTOM and not event.effects:
            raise AuthoredError(f"{entry.name}: a custom event does only what its effects "
                                "list, and lists none.")
    _check_claims(scenario, tuple(known.values()))


# -- claims ------------------------------------------------------------------------------------


def _agree(a: object, b: object) -> bool:
    """Whether two values claimed of one thing agree: equal; a realm or an overlord
    "held" by its own with any that names who holds it; two size bands that meet."""
    if a == b:
        return True
    if isinstance(a, tuple) and isinstance(b, tuple):
        x, y = cast(tuple[object, ...], a), cast(tuple[object, ...], b)
        if x[0] == y[0] == "held":
            return x[1] is None or y[1] is None
        if x[0] == y[0] == "band":
            return max(cast(float, x[1]), cast(float, y[1])) <= min(cast(float, x[2]),
                                                                     cast(float, y[2]))
        return False
    if "held" in (a, b):
        return (b if a == "held" else a) != "none"
    return False


def _said(value: object) -> str:
    """A claimed value in words."""
    if isinstance(value, tuple):
        x = cast(tuple[object, ...], value)
        if x[0] == "free":
            return "free"
        if x[0] == "held":
            return "held by its crown" if x[1] is None else "held by a union's unifier"
        if x[0] == "band":
            return f"{cast(float, x[1]):,.0f} to {cast(float, x[2]):,.0f} people"
    if value == "held":
        return "kept by its overlord"
    if value == "none":
        return "no overlord"
    return str(value)


def _rising(entry: Entry) -> str:
    """What a rising entry sets of its kingdom's rising."""
    event = entry.event
    if event.strength is Strength.NEVER:
        return "never rises"
    if event.strength is Strength.LIKELY:
        return f"likely to rise, odds {float(event.odds or 1.0):g}"
    winner = event.outcome.get("winner")
    return "must rise, the outcome drawn" if winner is None else f"must rise, the {winner} wins"


def _about(point: Point) -> str:
    return f"({point.lon:.2f}, {point.lat:.2f})"


@dataclass
class Claims:
    """What entries set of one thing in one century: by thing, every claim with its entry.
    Each claim is held against every other: two entries whose years meet and that set one
    thing to values that do not agree stop the build, whatever their order. A claim gives
    way to a later entry's whose years do not meet its own (one ends before the other
    begins in the century); the claims that hold give the value the century applies.
    ``inside`` holds the claims of entries that set no snapshot (``Entry.inside``): they
    are held against the others and give the century no value."""

    known: dict[tuple[object, ...], list[tuple[object, Entry]]] = field(
        default_factory=dict[tuple[object, ...], list[tuple[object, Entry]]])
    inside: dict[tuple[object, ...], list[tuple[object, Entry]]] = field(
        default_factory=dict[tuple[object, ...], list[tuple[object, Entry]]])

    def add(self, thing: tuple[object, ...], value: object, entry: Entry, words: str,
            when: str, *, inside: bool = False) -> None:
        claims = (self.inside if inside else self.known).setdefault(thing, [])
        for was, other in (*self.known.get(thing, ()), *self.inside.get(thing, ())):
            if _agree(was, value):
                continue
            if other.number == entry.number:
                raise AuthoredError(f"{entry.name} sets {words} to {_said(was)} and to "
                                    f"{_said(value)} {when}.")
            if _meet(other, entry):
                raise AuthoredError(f"{other.name} and {entry.name} contradict {when}: they "
                                    f"set {words} to {_said(was)} and to {_said(value)}.")
        if (value, entry) not in claims:
            claims.append((value, entry))

    def over(self, thing: tuple[object, ...], entry: Entry) -> Entry | None:
        """The entry ``entry`` gives way to on ``thing``: the latest that claims it, starts
        after it and whose years do not meet its own; None when its claim holds."""
        later = [other for _, other in self.known.get(thing, ())
                 if other.number != entry.number and other.start > entry.start
                 and not _meet(other, entry)]
        return max(later, key=lambda e: (e.start, e.number), default=None)

    def holding(self, thing: tuple[object, ...]) -> list[tuple[object, Entry]]:
        """The claims on ``thing`` that hold: those that give way to no later entry."""
        return [(v, e) for v, e in self.known.get(thing, ()) if self.over(thing, e) is None]

    def value(self, thing: tuple[object, ...], without: Entry | None = None
              ) -> tuple[object, Entry] | None:
        """The value the century applies to ``thing``, from the claims that hold (other
        than ``without``'s), with the latest of their entries; None when none holds."""
        found = [(v, e) for v, e in self.holding(thing)
                 if without is None or e.number != without.number]
        if not found:
            return None
        return (_combine([v for v, _ in found]),
                max((e for _, e in found), key=lambda e: (e.start, e.number)))

    def own(self, thing: tuple[object, ...], entry: Entry) -> object | None:
        """What ``entry`` claims of ``thing``."""
        return next((v for v, e in self.known.get(thing, ()) if e.number == entry.number), None)


def _combine(values: Sequence[object]) -> object:
    """The value of claims that agree: two bands' common part; an overlord or a realm
    named rather than "held"; else the first."""
    if all(isinstance(v, tuple) and cast(tuple[object, ...], v)[0] == "band" for v in values):
        bands = [cast(tuple[str, float, float], v) for v in values]
        return ("band", max(b[1] for b in bands), min(b[2] for b in bands))
    named = [v for v in values if v not in ("held", "none") and not (
        isinstance(v, tuple) and cast(tuple[object, ...], v) == ("held", None))]
    return named[0] if named else values[0]


def _meet(a: Entry, b: Entry) -> bool:
    """Whether two entries hold a day in common."""
    return a.start < b.end and b.start < a.end


def _static(target: object, roles: Mapping[str, Identity]) -> Identity | None:
    """A kingdom or town an entry names without a build: by identity, or by a role named
    by identity."""
    if isinstance(target, Identity):
        return target
    if isinstance(target, Role):
        return roles.get(target.name)
    return None


def _document_claims(entry: Entry) -> list[tuple[tuple[object, ...], object, str]]:
    """What an entry claims of things the scenario names (by identity, or for a province
    by the position it holds), whatever the build."""
    event = entry.event
    roles = {a.role: a.id for a in event.who if a.id is not None}
    out: list[tuple[tuple[object, ...], object, str]] = []
    if event.kind is EventKind.CLIENT_ROSE and "client" in roles:
        client = roles["client"]
        out.append((("rising", "client", client), _rising(entry), f"the rising of {client}"))
        winner = event.outcome.get("winner")
        if event.strength is Strength.MUST and winner is not None:
            out.append((("overlord", client), "none" if winner == "client" else "held",
                        f"the overlord of {client}"))
    if event.kind is EventKind.PROVINCE_ROSE:
        named = next((a for a in event.who if a.role == "province"), None)
        if named is not None and isinstance(named.select, Holds) and \
                isinstance(named.select.place, Point):
            spot = named.select.place
            about = f"the province holding {_about(spot)}"
            out.append((("rising", "province", spot), _rising(entry), f"the rising of {about}"))
            winner = event.outcome.get("winner")
            if event.strength is Strength.MUST and winner is not None:
                out.append((("realm", spot), ("free",) if winner == "province" else
                            ("held", None), f"the realm of {about}"))
    if event.kind is EventKind.COURT_CONVERTED and "court" in roles and "faith" in roles:
        court = roles["court"]
        out.append((("creed", court), str(roles["faith"]), f"the creed of {court}'s court"))
    for effect in event.effects:
        target = _static(effect.target, roles)
        if target is None:
            continue
        if effect.lever is Lever.RELATION:
            relation = str(effect.numbers["relation"])
            partner = effect.numbers.get("with")
            other = None
            if isinstance(partner, str):
                other = roles.get(partner) or (Identity.parse(partner) if "-" in partner
                                               else None)
            if relation in _OF_OVERLORD and (relation == "free" or other is not None):
                out.append((("overlord", target), "none" if other is None else str(other),
                            f"the overlord of {target}"))
            if other is not None:
                a, b = sorted((target, other), key=str)
                out.append((("stance", a, b), "one bloc" if relation == "client" else relation,
                            f"how {a} and {b} stand"))
        elif effect.lever is Lever.BELIEF:
            out.append((("faith", target, entry.start), str(effect.numbers["faith"]),
                        f"the faith of {target}"))
        elif effect.lever is Lever.SIZE_BAND:
            out.append((("size", target), ("band", float(cast(float, effect.numbers["least"])),
                                           float(cast(float, effect.numbers["most"]))),
                        f"the size of {target}"))
    return out


def _century_of(year: int) -> int:
    """The year of the century that holds ``year``."""
    return -(-year // CENTURY_YEARS) * CENTURY_YEARS


def _centuries(scenario: Scenario) -> range:
    span = scenario.span
    return range(span.first, span.last + 1, CENTURY_YEARS)


def _check_claims(scenario: Scenario, known: Sequence[Entry]) -> None:
    """Refuse two entries that set one thing the scenario names to values that do not
    agree in a century both act in."""
    claimed = [(entry, *claim) for entry in known for claim in _document_claims(entry)]
    if len(claimed) < 2:
        return
    for year in _centuries(scenario):
        claims = Claims()
        for entry, thing, value, words in claimed:
            if entry.active(year):
                claims.add(thing, value, entry, words, f"in the century of {year}")


def check_areas(scenario: Scenario, xyz: F64, radius_km: float) -> None:
    """Refuse, before the build, two ``belief`` effects that give the places of areas that
    meet different faiths in the century both begin in."""
    days = scenario.calendar.days_per_year
    found: list[tuple[int, B, str, Entry]] = []
    for number, event in enumerate(scenario.events):
        entry = Entry.of(number, event, days)
        for effect in event.effects:
            if effect.lever is not Lever.BELIEF or not isinstance(effect.target, Where):
                continue
            area = levers.area_of(effect.target, scenario.regions)
            if area is None:
                continue
            nodes = levers.area_nodes(area, xyz, radius_km)
            faith = str(effect.numbers["faith"])
            century = _century_of(event.start.year)
            for _, other_nodes, other_faith, other in found:
                if other.start == entry.start and other_faith != faith and \
                        other.number != number and bool((nodes & other_nodes).any()):
                    raise AuthoredError(
                        f"{other.name} and {entry.name} contradict in the century of "
                        f"{century}: on one date they give places their areas share the "
                        f"faiths {other_faith} and {faith}.")
            found.append((century, nodes, faith, entry))


def _check_outcome(entry: Entry) -> None:
    event = entry.event
    allowed = OUTCOMES.get(event.kind, ())
    extra = sorted(set(event.outcome) - set(allowed))
    if extra:
        raise AuthoredError(f"{entry.name}: an event of kind {event.kind} sets no outcome "
                            f"{extra}" + (f"; it may set {list(allowed)}." if allowed else "."))
    if event.kind is EventKind.UNION:
        for name in allowed:
            if name in event.outcome and not isinstance(event.outcome[name], bool):
                raise AuthoredError(f"{entry.name}: outcome {name!r} is true or false.")
    if event.kind in WINNERS and "winner" in event.outcome and \
            event.outcome["winner"] not in WINNERS[event.kind]:
        raise AuthoredError(f"{entry.name}: the winner is one of "
                            f"{list(WINNERS[event.kind])}, not {event.outcome['winner']!r}.")


def _check_roles(entry: Entry, faiths: set[Identity]) -> None:
    event = entry.event
    given = {actor.role: actor for actor in event.who}
    if event.kind is EventKind.COURT_CONVERTED:
        for role in ("court", "faith"):
            if role not in given:
                raise AuthoredError(f"{entry.name}: a court_converted names its '{role}'.")
        faith = given["faith"]
        if faith.id is None or faith.id not in faiths:
            raise AuthoredError(f"{entry.name}: the 'faith' is a faith of the scenario, named "
                                "by its identity.")
    if event.kind is EventKind.UNION and "unifier" in given:
        raise AuthoredError(f"{entry.name}: a union's unifier is the kingdom that holds its "
                            "place; name the place in 'where'.")
    if event.kind is EventKind.PROVINCE_ROSE and "province" in given:
        named = given["province"]
        if not (isinstance(named.select, Holds) and isinstance(named.select.place, Point)):
            raise AuthoredError(f"{entry.name}: a province has no identity of its own; name "
                                "it by the position it holds ({'holds': {lon, lat}}).")
    for actor in event.who:
        if actor.id is not None and actor.id.kind == EntityKind.KINGDOM and \
                not actor.id.generated:
            raise AuthoredError(f"{entry.name}: {actor.id} is no kingdom a build makes; name "
                                "a kingdom by a selector or by a build's identity.")


def _check_place(entry: Entry, scenario: Scenario) -> None:
    event = entry.event
    where = event.where
    if where is not None and where.at is not None and where.point is None and \
            where.at not in scenario.regions and not where.at.generated:
        raise AuthoredError(f"{entry.name}: its place names {where.at}, which no build makes; "
                            "name a position, a region or a generated entity.")
    if event.kind is EventKind.UNION and (
            where is None or where.km is None or (where.point is None and where.at is None)):
        raise AuthoredError(f"{entry.name}: a union names its place and the circle it takes: "
                            "a position (or a town) with 'km'.")
    if event.kind in WINNERS:
        role = WINNERS[event.kind][0]
        named = any(actor.role == role for actor in event.who)
        area = None if where is None else levers.area_of(where, scenario.regions)
        if not named and area is None:
            raise AuthoredError(f"{entry.name}: a rising names its '{role}', or an area (a "
                                "position with 'km', cells or a region) whose kingdoms rise.")


# -- overrides ---------------------------------------------------------------------------------


@dataclass(frozen=True, eq=False)
class Overrides:
    """The scenario's overrides as the rules of one century read them per place or per
    kingdom. ``kingdoms`` holds, by override number, the kingdom a selector scope found."""

    scenario: Scenario
    year: int
    radius_km: float
    kingdoms: Mapping[int, Identity] = field(default_factory=dict[int, Identity])
    decisions: fates.Decisions | None = None

    def scoped(self, names: Iterable[str]) -> list[tuple[int, Override]]:
        """The overrides active this century with a scope narrower than the world that
        set one of ``names``."""
        wanted = set(names)
        return [(n, o) for n, o in enumerate(overrides_of(self.scenario))
                if o.active(self.year) and o.scope.kind is not ScopeKind.WORLD
                and wanted & set(o.values)]

    def local(self, names: Iterable[str], places: Sequence[Point],
              kingdoms: Sequence[Identity | None], faiths: Sequence[Identity | None]
              ) -> Local | None:
        """The settings ``names`` for each kingdom (its heart's place, its identity and
        creed) where a scoped override sets them this century; None when none does."""
        wanted = [n for n in names if n in KINGDOM_SETTINGS]
        found = self.scoped(wanted)
        if not found:
            return None
        resolver = self._resolver()
        people = _people(self.scenario)
        values: dict[str, tuple[SettingValue, ...]] = {}
        for name in sorted({n for _, o in found for n in o.values if n in wanted}):
            decided: list[SettingValue] = []
            for k in range(len(places)):
                d = resolver.decide(name, places[k], kingdoms[k], people, self.year, faiths[k])
                if self.decisions is not None:
                    where = places[k] if kingdoms[k] is None else kingdoms[k]
                    self.decisions.record(name, d, where)
                decided.append(d.value)
            values[name] = tuple(decided)
        return Local(values)

    def _resolver(self) -> Resolver:
        return Resolver(self.scenario.settings, overrides_of(self.scenario), self.radius_km,
                        self.scenario.peoples, self.scenario.regions, self.kingdoms)

    def decide_at(self, names: Iterable[str], place: Point, kingdom: Identity | None,
                  faith: Identity | None) -> dict[str, Decision]:
        """The settings ``names`` at one kingdom's heart, with the override that gives each
        (without counting them as read)."""
        resolver = self._resolver()
        people = _people(self.scenario)
        return {name: resolver.decide(name, place, kingdom, people, self.year, faith)
                for name in names}

    def divided(self, rivers: B, xyz: F64, belief: NDArray[Any] | None,
                faith_ids: Sequence[Identity]) -> B:
        """The land disposed to division: as its river towns make it (``rivers``) where no
        override sets ``DIVISION`` for it, else divided or united as set; the narrower
        scope wins, then the later entry."""
        world = Disposition(str(self._world().division.division))
        found = self.scoped(PLACE_SETTINGS)
        world_number = self._world_override("DIVISION")
        if world is Disposition.RIVERS and not found:
            if self.decisions is not None and world_number is not None:
                self.decisions.record_nodes("DIVISION", (), world_number, len(rivers))
            return rivers
        order = list(Disposition)
        value = np.full(len(rivers), order.index(world), dtype=np.int8)
        ranked = sorted(found, key=lambda pair: (
            list(ScopeKind).index(pair[1].scope.kind),
            -(pair[1].scope.circle.km if pair[1].scope.circle else 0.0), pair[0]))
        painted: list[tuple[int, Override, B]] = []
        for number, override in ranked:  # the narrowest last, so that it wins
            scope = override.scope
            match scope.kind:
                case ScopeKind.CIRCLE:
                    assert scope.circle is not None
                    mask = levers.area_nodes(Area(scope.circle), xyz, self.radius_km)
                case ScopeKind.REGION:
                    assert scope.target is not None
                    mask = levers.area_nodes(self.scenario.regions[scope.target], xyz,
                                             self.radius_km)
                case ScopeKind.PEOPLE:
                    mask = np.full(len(rivers), scope.target == _people(self.scenario))
                case ScopeKind.FAITH:
                    if belief is None or scope.target not in faith_ids:
                        continue
                    mask = np.asarray(belief) == faith_ids.index(scope.target) + 1
                case _:
                    continue
            value[mask] = order.index(Disposition(str(override.values["DIVISION"])))
            painted.append((number, override, mask))
        if self.decisions is not None:
            self.decisions.record_nodes("DIVISION", painted, world_number, len(rivers))
        out = rivers.copy()
        out[value == order.index(Disposition.DIVIDED)] = True
        out[value == order.index(Disposition.UNITED)] = False
        return out

    def _world_override(self, name: str) -> int | None:
        """The world-wide override active this century that gives ``name``: the later."""
        found: int | None = None
        for number, override in enumerate(overrides_of(self.scenario)):
            if override.scope.kind is ScopeKind.WORLD and override.active(self.year) and (
                    name in override.values):
                found = number
        return found

    def _world(self) -> Settings:
        values: dict[str, Any] = {}
        for override in overrides_of(self.scenario):
            if override.scope.kind is ScopeKind.WORLD and override.active(self.year):
                values.update(override.values)
        return self.scenario.settings.with_values(values) if values else self.scenario.settings


def _people(scenario: Scenario) -> Identity | None:
    """The one people of a history (until LW-H2)."""
    return next(iter(scenario.peoples), None)


def carried_scopes(snapshot: Snapshot) -> dict[int, Identity]:
    """The kingdom scopes found by selectors in earlier centuries."""
    if not snapshot.has(SCOPE_OVERRIDE):
        return {}
    return {int(n): generated_of(EntityKind.KINGDOM, int(k)) for n, k in zip(
        snapshot[SCOPE_OVERRIDE].tolist(), snapshot[SCOPE_KINGDOM].tolist(), strict=True)}


def scope_columns(found: Mapping[int, Identity]) -> dict[Column[Any], NDArray[Any]]:
    """The snapshot columns of the kingdom scopes found so far."""
    numbers = sorted(found)
    return {
        SCOPE_OVERRIDE: np.array(numbers, dtype=np.int32),
        SCOPE_KINGDOM: np.array([key_number(found[n]) for n in numbers], dtype=np.uint64),
    }


# -- the century's kingdoms as entries see them --------------------------------------------------


def _point(lon: float, lat: float) -> Point:
    return Point(max(-180.0, min(180.0, lon)), max(-90.0, min(90.0, lat)))


def node_point(lon: F64, lat: F64, node: int) -> Point:
    """The position of a mesh node."""
    return _point(float(lon[node]), float(lat[node]))


def _node_at(xyz: F64, point: Point) -> int:
    return int(np.argmax(xyz @ np.asarray(point.unit())))


@dataclass(frozen=True, eq=False)
class Kingdoms:
    """The century's kingdoms as authored entries see them: what selectors read, each
    kingdom's index by identity, heart and creed at the century's start, and the node of
    every town of the century."""

    arrays: KingdomArrays
    index: Mapping[Identity, int]
    hearts: I64
    creed: tuple[Identity | None, ...]
    towns: Mapping[Identity, int]

    @classmethod
    def of(cls, *, xyz: F64, lon: F64, lat: F64, own: I64, ids: Sequence[Identity],
           hearts: I64, crown: I64, power: F64, borders_a: I64, borders_b: I64,
           capital: Sequence[Identity | None], house: Sequence[Identity | None],
           creed: Sequence[Identity | None], town_nodes: I64,
           town_ids: Sequence[Identity]) -> Kingdoms:
        near: list[set[int]] = [set() for _ in ids]
        for a, b in zip(borders_a.tolist(), borders_b.tolist(), strict=True):
            if a != b:
                near[a].add(b)
                near[b].add(a)
        towns = {town: int(node) for node, town in zip(town_nodes.tolist(), town_ids,
                                                         strict=True)}
        places = {town: node_point(lon, lat, node) for town, node in towns.items()}
        places.update({k: node_point(lon, lat, int(hearts[y])) for y, k in enumerate(ids)})
        arrays = KingdomArrays(
            xyz, own.astype(np.int64), tuple(ids), crown.astype(np.int64),
            power.astype(np.float64), tuple(capital), tuple(house),
            tuple(tuple(sorted(n)) for n in near), places,
        )
        return cls(arrays, {k: y for y, k in enumerate(ids)}, hearts.astype(np.int64),
                   tuple(creed), towns)


@dataclass(frozen=True)
class Resolved:
    """An entry resolved against the century's kingdoms: its participants by role, and
    each effect with its target (an identity or a place) and, for a relation, the other
    kingdom."""

    entry: Entry
    roles: Mapping[str, Identity]
    effects: tuple[tuple[AuthoredEffect, Identity | Where, Identity | None], ...]


def _found(entry: Entry, year: int, identity: Identity, kingdoms: Kingdoms) -> Identity:
    if identity.kind == EntityKind.KINGDOM and identity not in kingdoms.index:
        raise entry.fail(year, f"{identity} is no kingdom of that century.")
    if identity.kind == EntityKind.TOWN and identity not in kingdoms.towns:
        raise entry.fail(year, f"{identity} is no town of that century.")
    return identity


def resolve(entry: Entry, year: int, kingdoms: Kingdoms) -> Resolved:
    """An entry's participants and targets in the century ``year``."""
    roles: dict[str, Identity] = {}
    effects: list[tuple[AuthoredEffect, Identity | Where, Identity | None]] = []
    try:
        for actor in entry.event.who:
            chosen = cast(Selector | Identity, actor.id if actor.id is not None
                          else actor.select)
            roles[actor.role] = _found(entry, year, select(chosen, kingdoms.arrays, roles),
                                       kingdoms)
        for effect in entry.event.effects:
            target: Identity | Where
            if isinstance(effect.target, Where):
                target = effect.target
            else:
                target = _found(entry, year, select(effect.target, kingdoms.arrays, roles),
                                kingdoms)
            other: Identity | None = None
            partner = effect.numbers.get("with")
            if isinstance(partner, str):
                if partner in roles:
                    other = roles[partner]
                elif "-" in partner:
                    other = _found(entry, year, Identity.parse(partner), kingdoms)
                else:
                    raise entry.fail(year, f"'with' names {partner!r}, which is no role of "
                                           "the event.")
            if other is not None and other == target:
                raise entry.fail(year, f"its {effect.lever} lever names {target} on both sides: "
                                       "the selectors find one kingdom.")
            effects.append((effect, target, other))
    except SelectorError as error:
        raise entry.fail(year, str(error)) from None
    return Resolved(entry, roles, tuple(effects))


# -- one century ---------------------------------------------------------------------------------


@dataclass(frozen=True, eq=False)
class Rising:
    """A rising set by hand this century: the kingdom (a settled kingdom for a province,
    one of the century's for a client), its outcome (True wins, None the rule decides)
    and its entry."""

    kingdom: int
    outcome: bool | None
    entry: Entry


def _outcome(entry: Entry) -> bool | None:
    winner = entry.event.outcome.get("winner")
    return None if winner is None else winner == WINNERS[entry.event.kind][0]


def _odds(entry: Entry) -> float:
    if entry.event.strength is Strength.NEVER:
        return 0.0
    return float(entry.event.odds or 1.0)


def _circle(where: Where, xyz: F64, node: int) -> Area:
    """The circle of a union about its place (a position, or a town's node)."""
    assert where.km is not None
    point = where.point
    if point is None:
        x, y, z = (float(v) for v in xyz[node])
        point = _point(degrees(atan2(y, x)), degrees(asin(max(-1.0, min(1.0, z)))))
    return Area(Circle(point, where.km))


@dataclass(eq=False)
class Century:
    """The authored entries of one century and what they resolved to: the risings set by
    hand, the fit notes of entries that begin in it, the towns of the century.

    Each member is written once (``write_once``) and has no default, except the gathering
    members (``GATHERING``: ``claims``, ``fits``, ``resolved`` and the like), which are
    made empty and gather from several blocks. ``overrides_before`` and
    ``carried_scopes`` hold the kingdom scopes carried from the century before; ``resolve``
    writes ``overrides`` and ``found_scopes`` with those found in this century, and
    ``kingdoms``. In a century without kingdoms the step writes ``kingdoms`` None where it
    chooses that path. ``towns``, ``overrides``, ``found_scopes``, ``union_clients`` and
    ``kingdoms`` do not exist until written."""

    scenario: Scenario
    year: int
    active: tuple[Entry, ...]
    overrides_before: Overrides
    carried_scopes: Mapping[int, Identity]
    ledger: fates.Ledger | None
    reaching: tuple[Entry, ...]  # entries a strength's own years alone bring in
    overrides: Overrides = field(init=False)
    found_scopes: Mapping[int, Identity] = field(init=False)
    towns: Mapping[Identity, int] = field(init=False)
    union_clients: tuple[tuple[int, list[int], Entry], ...] = field(init=False)
    kingdoms: Kingdoms | None = field(init=False)
    resolved: dict[Identity, Resolved] = field(default_factory=dict[Identity, Resolved])
    clients: list[Rising] = field(default_factory=list[Rising])
    provinces: list[Rising] = field(default_factory=list[Rising])
    fits: dict[Identity, FitNote] = field(default_factory=dict[Identity, FitNote])
    claims: Claims = field(default_factory=lambda: Claims())
    beliefs: list[tuple[B, int, Entry]] = field(default_factory=list[tuple[B, int, Entry]])
    acted: dict[Identity, int] = field(default_factory=dict[Identity, int])
    province_risers: list[tuple[Entry, list[int]]] = field(
        default_factory=list[tuple[Entry, list[int]]])
    union_realms: list[tuple[Entry, list[int], list[str]]] = field(
        default_factory=list[tuple[Entry, list[int], list[str]]])
    realms_given: set[tuple[Identity, int]] = field(
        default_factory=set[tuple[Identity, int]])  # a union's province a later rising took
    applied: set[tuple[Identity, int | None]] = field(
        default_factory=set[tuple[Identity, int | None]])  # relations and courts applied

    GATHERING: ClassVar[frozenset[str]] = frozenset((
        "resolved", "clients", "provinces", "fits", "claims", "beliefs", "acted",
        "province_risers", "union_realms", "realms_given", "applied"))

    def __setattr__(self, name: str, value: object) -> None:
        write_once(self, "plan", name, value, self.GATHERING)

    @classmethod
    def of(cls, scenario: Scenario, year: int, radius_km: float, previous: Snapshot,
           found: Sequence[Entry], ledger: fates.Ledger | None = None) -> Century:
        """The century ``year`` of the scenario's entries ``found`` (``entries``, read once
        a century by the step)."""
        carried = MappingProxyType(carried_scopes(previous))  # shared by the overrides
        active = tuple(e for e in found if e.active(year))
        reaching = tuple(e for e in found if e.reaches(year) and not e.active(year))
        decisions = None if ledger is None else ledger.decisions
        return cls(scenario, year, active,
                   Overrides(scenario, year, radius_km, carried, decisions), carried,
                   ledger=ledger, reaching=reaching)

    @property
    def acting(self) -> tuple[Entry, ...]:
        """The entries that act in the century: those whose years touch it, and those
        only a ``strength`` effect's own years bring into it."""
        return (*self.active, *self.reaching)

    @property
    def when(self) -> str:
        return f"in the century of {self.year}"

    def note(self, entry: Entry, part: fates.Part, code: Code, text: str, *,
             by: Entry | None = None, where: Identity | Point | None = None,
             when: StandardDate | None = None) -> None:
        """A note on the fate of an entry in this century."""
        if self.ledger is None:
            return
        self.ledger.note(entry, part, Note(
            code, part, text, None if by is None else fates.by(self.ledger.ref(by)), where,
            when or fates.century_date(self.year)))

    def gives_way(self, thing: tuple[object, ...], entry: Entry, part: fates.Part,
                  words: str) -> bool:
        """Whether ``entry`` gives way on ``thing`` to a later entry whose years do not meet
        its own; when the value applied is not its own, its fate says so."""
        later = self.claims.over(thing, entry)
        if later is None:
            return False
        applied = self.claims.value(thing)
        mine = self.claims.own(thing, entry)
        if applied is not None and applied[0] != mine:
            self.note(entry, part, Code.GAVE_WAY,
                      f"A rule decides {words} once a century: {later.name}, which follows it "
                      f"in the century, set it to {_said(applied[0])} {self.when}.",
                      by=later)
        return True

    def _acted(self, entry: Entry, count: int) -> None:
        self.acted[entry.event.id] = self.acted.get(entry.event.id, 0) + count

    def _set_by(self, entry: Entry, thing: tuple[object, ...], free: object, what: str
                ) -> bool | None:
        """The outcome of a rising drawn by the rule that another entry's claim sets: it
        wins where the claim is ``free``; None when no other entry claims ``thing``."""
        known = self.claims.value(thing, without=entry)
        if known is None:
            return None
        value, other = known
        outcome = value == free
        winner, loser = WINNERS[entry.event.kind]
        self.note(entry, None, Code.OUTCOME_SET,
                  f"Its outcome was set by {other.name}, which sets {what}: the "
                  f"{winner if outcome else loser} wins.", by=other)
        return outcome

    def against(self, overrides: Overrides, names: Iterable[str], place: Point,
                kingdom: Identity | None, faith: Identity | None, entry: Entry, what: str
                ) -> None:
        """An entry forced what the settings ``names`` govern at a kingdom's heart: the
        override that gives each there (of ``overrides``) says so."""
        if self.ledger is None:
            return
        ref = fates.by(self.ledger.ref(entry))
        for name, decision in overrides.decide_at(names, place, kingdom, faith).items():
            if decision.winner is None:
                continue
            self.ledger.decisions.note_against(decision.winner, name, Note(
                Code.AGAINST_SETTING, name,
                f"{entry.name} forced {what} {self.when}, which {name} governs.", ref,
                place if kingdom is None else kingdom, fates.century_date(self.year)))

    @property
    def radius_km(self) -> float:
        return self.overrides_before.radius_km

    def of_kind(self, kind: EventKind) -> list[Entry]:
        return [e for e in self.active if e.event.kind is kind]

    def begun(self) -> list[Entry]:
        return [e for e in self.active if e.begins(self.year)]

    def check_empty(self) -> None:
        """A century that settles no kingdom honours only people and harvest."""
        for entry in self.acting:
            if entry.kingdoms:
                raise entry.fail(self.year, "the century settles no kingdom.")

    def _area(self, where: Where | Identity) -> Area:
        area = levers.area_of(where, self.scenario.regions)
        assert area is not None
        return area

    def place_node(self, entry: Entry, xyz: F64) -> int:
        """The node of an entry's place: its position, or the town it names."""
        where = entry.event.where
        assert where is not None
        if where.point is not None:
            return _node_at(xyz, where.point)
        node = self.towns.get(where.at) if where.at is not None else None
        if node is None:
            raise entry.fail(self.year, f"its place {where.at} is no town of that century.")
        return node

    # -- unions -----------------------------------------------------------------------------

    def circle(self, entry: Entry, xyz: F64) -> B:
        """The nodes of a union's circle about its place."""
        assert entry.event.where is not None
        return levers.area_nodes(_circle(entry.event.where, xyz, self.place_node(entry, xyz)),
                                 xyz, self.radius_km)

    def pins(self, xyz: F64, own: I64) -> tuple[Pin, ...]:
        """The unions set by hand that merge kingdoms this century."""
        out: list[Pin] = []
        for entry in self.of_kind(EventKind.UNION):
            event = entry.event
            if not bool(event.outcome.get("merge", True)):
                continue
            node = self.place_node(entry, xyz)
            if own[node] < 0:
                raise entry.fail(self.year, "nobody holds the union's place.")
            assert event.where is not None
            circle = levers.area_nodes(_circle(event.where, xyz, node), xyz, self.radius_km)
            out.append(Pin(node, event.start.year, circle, -(-entry.end // entry.days),
                           not bool(event.outcome.get("outlasts", True)), event.id))
        return tuple(out)

    def client_unions(self, xyz: F64) -> list[tuple[int, list[int], Entry]]:
        """The unions of clients set by hand: the unifier and every other kingdom with its
        heart in the circle, by the century's kingdom."""
        k = self.kingdoms
        out: list[tuple[int, list[int], Entry]] = []
        if k is None:
            return out
        for entry in self.of_kind(EventKind.UNION):
            if bool(entry.event.outcome.get("merge", True)):
                continue
            node = self.place_node(entry, xyz)
            head = int(k.arrays.node_kingdom[node])
            if head < 0:
                raise entry.fail(self.year, "nobody holds the union's place.")
            assert entry.event.where is not None
            inside = levers.area_nodes(_circle(entry.event.where, xyz, node), xyz,
                                       self.radius_km)[k.hearts]
            out.append((head, [y for y in np.flatnonzero(inside).tolist() if y != head], entry))
        return out

    def fit_union(self, entry: Entry, people: Sequence[float], kept: Sequence[bool],
                  taken: int) -> None:
        """A union that merges, in a century it acts in: of the settled kingdoms with their
        heart in its circle (each with its ``people``), those the rules' own merge, run
        without the union, put in the unifier's realm (``kept``)."""
        total = float(sum(people)) or 1.0
        held = float(sum(p for p, k in zip(people, kept, strict=True) if k))
        text = (f"Without it the rules would have put {sum(kept)} of the {len(kept)} "
                f"kingdoms of the circle in the unifier's realm ({held / total:.0%} of their "
                "people); ")
        text += (f"the union merged them by arms, taking {taken} kingdoms of the century "
                 "before." if taken else "the union held them together.")
        self._fit(entry, held / total, text)

    def fit_union_clients(self, entry: Entry, people: Sequence[float],
                          natural: Sequence[bool]) -> None:
        """A union of clients in a century it acts in: of the kingdoms with their heart in
        its circle (the unifier's own among them), those the relations without forcing made
        the unifier's or its clients (``natural``)."""
        total = float(sum(people)) or 1.0
        held = float(sum(p for p, k in zip(people, natural, strict=True) if k))
        self._fit(entry, held / total,
                  f"Without it the rules would have made {sum(natural)} of the {len(natural)} "
                  f"kingdoms of the circle the unifier's or its clients ({held / total:.0%} of "
                  "their people); the union made them all its clients.")

    def missed(self, entry: Entry, found: Iterable[tuple[int, Point]]) -> None:
        """Kingdoms of a union's circle (settled kingdom, place) that end the century
        outside its realm, but those it gave way on to a later rising."""
        for y, place in found:
            if (entry.event.id, y) in self.realms_given:
                continue
            self.note(entry, None, Code.MISSED,
                      f"The kingdom about {_about(place)} of its circle ends the century "
                      "outside the unifier's realm.", where=place)

    # -- risings ----------------------------------------------------------------------------

    def _risers(self, entry: Entry, xyz: F64, own: I64, hearts: I64, role: str, *,
                settled: bool) -> list[int]:
        """The kingdoms an entry makes rise: the one its role names, or every kingdom with
        its heart in its area. For provinces (``settled``) a named province is the settled
        kingdom that holds the position its selector gives."""
        event = entry.event
        named = next((a for a in event.who if a.role == role), None)
        if named is None:
            assert event.where is not None
            inside = levers.area_nodes(self._area(event.where), xyz, self.radius_km)
            return np.flatnonzero(inside[hearts]).tolist()
        if settled:
            assert isinstance(named.select, Holds) and isinstance(named.select.place, Point)
            spot = named.select.place
            kingdom = int(own[_node_at(xyz, spot)])
            if kingdom < 0:
                raise entry.fail(self.year, f"nobody holds ({spot.lon}, {spot.lat}).")
            return [kingdom]
        assert self.kingdoms is not None
        return [self.kingdoms.index[self.resolved[event.id].roles[role]]]

    def province_steer(self, own: I64, hearts: I64, xyz: F64, lon: F64, lat: F64,
                       belief: NDArray[Any] | None, faith_ids: Sequence[Identity]
                       ) -> risings.Steer | None:
        """What entries set for the provinces' risings, by settled kingdom."""
        places = [node_point(lon, lat, int(h)) for h in hearts.tolist()]
        faiths: list[Identity | None] = [
            None if belief is None or int(belief[h]) <= 0 else faith_ids[int(belief[h]) - 1]
            for h in hearts.tolist()]
        local = self.overrides_before.local(_PROVINCE_SETTINGS, places, [None] * len(places),
                                           faiths)
        self._union_realms(xyz, own, hearts, places, faiths)
        found: list[tuple[Entry, list[int]]] = []
        for entry in self.of_kind(EventKind.PROVINCE_ROSE):
            risers = self._risers(entry, xyz, own, hearts, "province", settled=True)
            self.province_risers.append((entry, risers))
            outcome = _outcome(entry)
            for y in risers:
                about = f"the province about {_about(places[y])}"
                self.claims.add(("rising", "province", y), _rising(entry), entry,
                                f"the rising of {about}", self.when)
                if entry.event.strength is Strength.MUST and outcome is not None:
                    self.claims.add(("realm", y), ("free",) if outcome else ("held", None),
                                    entry, f"the realm of {about}", self.when)
            found.append((entry, risers))
        for entry, inside, words in self.union_realms:  # a union gives way to a later rising
            for y, said in zip(inside, words, strict=True):
                if self.gives_way(("realm", y), entry, None, said):
                    self.realms_given.add((entry.event.id, y))
        forced: dict[int, bool | None] = {}
        odds: dict[int, float] = {}
        for entry, risers in found:
            for y in risers:
                about = f"the rising of the province about {_about(places[y])}"
                if self.gives_way(("rising", "province", y), entry, None, about):
                    continue
                if entry.event.strength is not Strength.MUST:
                    odds[y] = _odds(entry)
                    continue
                about = f"the province about {_about(places[y])}"
                outcome = _outcome(entry)
                if outcome is None:
                    outcome = self._set_by(entry, ("realm", y), ("free",),
                                           f"the realm of {about}")
                forced[y] = outcome
                self.provinces.append(Rising(y, outcome, entry))
                self.against(self.overrides_before, _PROVINCE_SETTINGS, places[y], None,
                             faiths[y], entry, f"the rising of {about}")
        if local is None and not forced and not odds:
            return None
        return risings.Steer(local, odds, forced)

    def _union_realms(self, xyz: F64, own: I64, hearts: I64, places: Sequence[Point],
                      faiths: Sequence[Identity | None]) -> None:
        """Each union that merges claims the realm of every settled kingdom with its heart
        in its circle, and takes from the rules the land's division in its circle and the
        risings of its provinces."""
        for entry in self.of_kind(EventKind.UNION):
            if not bool(entry.event.outcome.get("merge", True)):
                continue
            node = self.place_node(entry, xyz)
            unifier = int(own[node])
            if unifier < 0:
                continue  # ``pins`` has stopped the build: nobody holds the place
            assert entry.event.where is not None
            circle = levers.area_nodes(_circle(entry.event.where, xyz, node), xyz,
                                       self.radius_km)
            inside = np.flatnonzero(circle[hearts]).tolist()
            self.union_realms.append((entry, inside,
                                      [f"the realm of the province about {_about(places[y])}"
                                       for y in inside]))
            for y in inside:
                about = f"the province about {_about(places[y])}"
                self.claims.add(("realm", y), ("held", unifier), entry, f"the realm of {about}",
                                self.when)
                if y != unifier:
                    self.against(self.overrides_before, ("RISE", "RISE_KM"), places[y], None,
                                 faiths[y], entry, f"the union of {about} with its unifier")
            if self.ledger is None or self.ledger.decisions.division is None:
                continue
            ref = fates.by(self.ledger.ref(entry))
            for number in np.unique(self.ledger.decisions.division[circle]).tolist():
                if number >= 0:
                    self.ledger.decisions.note_against(int(number), "DIVISION", Note(
                        Code.AGAINST_SETTING, "DIVISION",
                        f"{entry.name} merged the kingdoms of its circle {self.when}, which "
                        "DIVISION governs.", ref, None, fates.century_date(self.year)))

    def check_provinces(self, risen: Iterable[risings.ProvinceRising], into: I64,
                        kept: I64) -> None:
        """A province named by an entry must lie in a union that century; an entry acts on
        the provinces of its area that could rise: those that rose (``risen``; one that won
        stands alone once merged) and the members of a union left, other than its head
        (``into``: the merged kingdom of each settled one; ``kept``: the heads)."""
        rose = {p.settled for p in risen}
        members = np.bincount(into, minlength=len(into)) if len(into) else into
        heads = set(kept.tolist())
        for entry, risers in self.province_risers:
            self._acted(entry, sum(1 for y in risers if y in rose or (
                int(members[int(into[y])]) > 1 and y not in heads)))
        for rising in self.provinces:
            named = any(a.role == "province" for a in rising.entry.event.who)
            if named and rising.kingdom not in rose:
                raise rising.entry.fail(self.year, "the kingdom there is no province of a "
                                                   "union (a kingdom merged into another).")

    def client_steer(self, pred: I64, succ: I64, crown_before: I64, xyz: F64, lon: F64,
                     lat: F64) -> risings.Steer | None:
        """What entries set for the clients' risings, by the century's kingdom."""
        local = self.kingdom_local(_CLIENT_SETTINGS, lon, lat)
        k = self.kingdoms
        forced: dict[int, bool | None] = {}
        odds: dict[int, float] = {}
        if k is not None:
            found: list[tuple[Entry, list[int]]] = []
            for entry in self.of_kind(EventKind.CLIENT_ROSE):
                named = any(a.role == "client" for a in entry.event.who)
                own = k.arrays.node_kingdom
                risers: list[int] = []
                for y in self._risers(entry, xyz, own, k.hearts, "client", settled=False):
                    if risings.rises_against(y, pred, succ, crown_before) < 0:
                        if named:
                            raise entry.fail(self.year, f"{k.arrays.kingdoms[y]} was no client "
                                                        "of a crown that goes on.")
                        continue
                    risers.append(y)
                self._acted(entry, len(risers))
                outcome = _outcome(entry)
                for y in risers:
                    ident = k.arrays.kingdoms[y]
                    self.claims.add(("rising", "client", ident), _rising(entry), entry,
                                    f"the rising of {ident}", self.when)
                    if entry.event.strength is Strength.MUST and outcome is not None:
                        self.claims.add(("overlord", ident), "none" if outcome else "held",
                                        entry, f"the overlord of {ident}", self.when)
                found.append((entry, risers))
            for entry, risers in found:
                for y in risers:
                    ident = k.arrays.kingdoms[y]
                    if self.gives_way(("rising", "client", ident), entry, None,
                                      f"the rising of {ident}"):
                        continue
                    if entry.event.strength is not Strength.MUST:
                        odds[y] = _odds(entry)
                        continue
                    outcome = _outcome(entry)
                    if outcome is None:
                        outcome = self._set_by(entry, ("overlord", ident), "none",
                                               f"the overlord of {ident}")
                    forced[y] = outcome
                    self.clients.append(Rising(y, outcome, entry))
                    self.against(self.overrides, _CLIENT_SETTINGS,
                                 node_point(lon, lat, int(k.hearts[y])), ident, k.creed[y],
                                 entry, f"the rising of {ident}")
        if local is None and not forced and not odds:
            return None
        return risings.Steer(local, odds, forced)

    def claim_relations(self, xyz: F64, lon: F64, lat: F64) -> None:
        """The claims of the century's relation effects (a kingdom's overlord, how two
        kingdoms stand) and of its unions of clients, and the settings they take from the
        rules; and the break of a union, which ``UNION_BREAKS`` governs."""
        k = self.kingdoms
        if k is None:
            return
        for entry in self.active:
            resolved = self.resolved.get(entry.event.id)
            inside = entry.inside(self.year)
            if resolved is None or not (inside or entry.forces(self.year)):
                continue  # a relation sets the snapshot of the centuries it holds (LW-R6)
            for effect, target, other in resolved.effects:
                if effect.lever is not Lever.RELATION or not isinstance(target, Identity):
                    continue
                relation = str(effect.numbers["relation"])
                for thing, words in _relation_things(relation, target, other):
                    if thing[0] == "overlord":
                        self.claims.add(thing, "none" if other is None else str(other), entry,
                                        words, self.when, inside=inside)
                if relation in _OF_OVERLORD and not inside:
                    y = k.index[target]
                    self.against(self.overrides, (*_CLIENT_SETTINGS, *_ANNEX_SETTINGS),
                                 node_point(lon, lat, int(k.hearts[y])), target, k.creed[y],
                                 entry, f"the overlord of {target}")
                for thing, words in _relation_things(relation, target, other):
                    if thing[0] == "stance":
                        self.claims.add(thing, "one bloc" if relation == "client" else relation,
                                        entry, words, self.when, inside=inside)
        self.union_clients = tuple(self.client_unions(xyz))
        for head, members, entry in self.union_clients:
            lord = k.arrays.kingdoms[head]
            for y in members:
                ident = k.arrays.kingdoms[y]
                self.claims.add(("overlord", ident), str(lord), entry,
                                f"the overlord of {ident}", self.when)
                a, b = sorted((ident, lord), key=str)
                self.claims.add(("stance", a, b), "one bloc", entry, f"how {a} and {b} stand",
                                self.when)
                self.against(self.overrides, _ANNEX_SETTINGS,
                             node_point(lon, lat, int(k.hearts[y])), ident, k.creed[y], entry,
                             f"the overlord of {ident}")
        for entry in self.of_kind(EventKind.UNION):
            if not bool(entry.event.outcome.get("merge", True)):
                continue
            y = int(k.arrays.node_kingdom[self.place_node(entry, xyz)])
            if y >= 0:
                ident = k.arrays.kingdoms[y]
                self.against(self.overrides, ("UNION_BREAKS",),
                             node_point(lon, lat, int(k.hearts[y])), ident, k.creed[y], entry,
                             f"the union of {ident}")

    def free_kingdoms(self, pred: I64, succ: I64, crown_before: I64, xyz: F64) -> list[int]:
        """Kingdoms in the area of a client rising set to win that had no overlord to rise
        against: they are given none while it lasts."""
        k = self.kingdoms
        out: list[int] = []
        if k is None:
            return out
        for entry in self.of_kind(EventKind.CLIENT_ROSE):
            if _outcome(entry) is not True or any(a.role == "client" for a in entry.event.who):
                continue
            for y in self._risers(entry, xyz, k.arrays.node_kingdom, k.hearts, "client",
                                  settled=False):
                if risings.rises_against(y, pred, succ, crown_before) < 0:
                    out.append(y)
                    self._acted(entry, 1)
                    ident = k.arrays.kingdoms[y]
                    self.claims.add(("overlord", ident), "none", entry,
                                    f"the overlord of {ident}", self.when)
        return out

    def rising_years(self) -> dict[int, tuple[int, int]]:
        """By client the century's entries make rise, the first and the last year its rising
        may take: those the entries hold."""
        out: dict[int, tuple[int, int]] = {}
        for r in self.clients:
            first, last = out.get(r.kingdom, (0, self.year))
            out[r.kingdom] = (max(first, r.entry.event.start.year), min(last, r.entry.latest()))
        return out

    def outcome_pins(self, risen: Sequence[risings.ClientRising], lord_before: I64,
                     succ: I64, free: Sequence[int], events: Mapping[int, Event]
                     ) -> tuple[relations.Forced, ...]:
        """The forced relations that decide the outcome of a client rising set by hand:
        free of any overlord when it wins; the client of its old overlord (else of its
        crown) when it is put down; and no overlord for ``free``."""
        out: list[relations.Forced] = []
        set_by = {r.kingdom: r for r in self.clients}
        for r in risen:
            rising = set_by.get(r.client)
            if rising is None or rising.outcome is None:
                continue
            by = events.get(r.client)
            if rising.outcome:
                out.append(relations.Forced(r.client, r.client, relations.Forcing.CROWN, by=by))
                continue
            was = int(lord_before[r.client_before]) if len(lord_before) else -1
            lord = int(succ[was]) if was >= 0 else -1
            over = lord if lord >= 0 and lord != r.client else r.crown
            named = self._overlord(r.client)
            out.append(relations.Forced(over if named is None else named, r.client,
                                        relations.Forcing.CLIENT, by=by))
        out += (relations.Forced(y, y, relations.Forcing.CROWN) for y in free)
        return tuple(out)

    def _overlord(self, client: int) -> int | None:
        """The overlord the claims that hold name for the century's kingdom ``client`` (a
        relation's ``client``, a union of clients), None where none names one: a rising
        put down stays that one's client."""
        k = self.kingdoms
        if k is None:
            return None
        found = self.claims.value(("overlord", k.arrays.kingdoms[client]))
        if found is None or not isinstance(found[0], str) or found[0] in ("held", "none"):
            return None
        return k.index.get(Identity.parse(found[0]))

    def union_client_pins(self, rows_of: Mapping[Identity, Event]
                          ) -> list[relations.Forced]:
        """The forced relations of the unions of clients: the unifier free, and each kingdom
        of the circle its client unless that kingdom's overlord is set by a later entry
        whose years do not meet the union's."""
        k = self.kingdoms
        out: list[relations.Forced] = []
        if k is None:
            return out
        for head, members, entry in self.union_clients:
            row = rows_of.get(entry.event.id)
            out.append(relations.Forced(head, head, relations.Forcing.CROWN, by=row))
            for y in members:
                ident = k.arrays.kingdoms[y]
                if not self.gives_way(("overlord", ident), entry, None,
                                      f"the overlord of {ident}"):
                    out.append(relations.Forced(head, y, relations.Forcing.CLIENT, by=row))
        return out

    def fit_risings(self, chances: Mapping[int, float], natural: Mapping[int, bool],
                    wins: float) -> None:
        """The fit of the risings set by hand that begin this century, one note per entry:
        a client's rule's chance of rising (``chances``) and whether strength alone would
        have freed it (``natural``); a province's chance of winning (``wins``). The score
        is the mean of each rising's chance, 0 where the outcome went against the rule."""
        for kind, found in ((EventKind.CLIENT_ROSE, self.clients),
                            (EventKind.PROVINCE_ROSE, self.provinces)):
            winner, loser = WINNERS[kind]
            by: dict[Identity, list[Rising]] = {}
            for rising in found:
                by.setdefault(rising.entry.event.id, []).append(rising)
            for risen in by.values():
                entry = risen[0].entry
                scores: list[float] = []
                against = 0
                for r in risen:
                    if kind is EventKind.CLIENT_ROSE:
                        chance = min(chances.get(r.kingdom, 0.0), 1.0)
                        same = r.outcome is None or natural.get(r.kingdom, r.outcome) == r.outcome
                    else:
                        chance = 1.0 if r.outcome is None else (wins if r.outcome else 1 - wins)
                        same = True
                    against += not same
                    scores.append(chance if same else 0.0)
                outcome = risen[0].outcome
                said = ("the outcome was the rule's" if outcome is None
                        else f"set: the {winner if outcome else loser} wins")
                if kind is EventKind.CLIENT_ROSE:
                    mean = float(np.mean([min(chances.get(r.kingdom, 0.0), 1.0)
                                          for r in risen]))
                    text = (f"{len(risen)} {winner}s rose; the rules gave their risings a "
                            f"chance of {mean:.2f} on average, and strength alone would have "
                            f"decided {len(risen) - against} of them as set; {said}.")
                else:
                    text = (f"{len(risen)} {winner}s rose; a province's rising wins with "
                            f"{wins:.2f}; {said}.")
                self._fit(entry, float(np.mean(scores)), text)

    # -- the century's kingdoms -------------------------------------------------------------

    def resolve(self, kingdoms: Kingdoms) -> None:
        """Resolve every active entry, and every kingdom scope that holds for the first
        time, against the century's kingdoms: writes ``kingdoms``, ``found_scopes`` (the
        carried and the newly found) and ``overrides`` with them."""
        self.kingdoms = kingdoms
        for entry in self.acting:
            if entry.kingdoms:
                self.resolved[entry.event.id] = resolve(entry, self.year, kingdoms)
        found_scopes = dict(self.carried_scopes)
        for number, override in enumerate(overrides_of(self.scenario)):
            scope = override.scope
            if scope.kind is not ScopeKind.KINGDOM or scope.selector is None or \
                    number in found_scopes or not override.active(self.year):
                continue
            try:
                found = select(scope.selector, kingdoms.arrays, {})
            except SelectorError as error:
                raise AuthoredError(f"Override {number} cannot be honoured in the century of "
                                    f"{self.year}: {error}") from None
            if found.kind != EntityKind.KINGDOM:
                raise AuthoredError(f"Override {number}: its selector finds {found}, not a "
                                    "kingdom.")
            found_scopes[number] = found
        self.found_scopes = found_scopes
        self.overrides = replace(self.overrides_before, kingdoms=self.found_scopes)

    def kingdom_local(self, names: Iterable[str], lon: F64, lat: F64) -> Local | None:
        """Settings resolved for each of the century's kingdoms."""
        k = self.kingdoms
        if k is None:
            return None
        places = [node_point(lon, lat, int(h)) for h in k.hearts.tolist()]
        return self.overrides.local(names, places, list(k.arrays.kingdoms), list(k.creed))

    # -- faith ------------------------------------------------------------------------------

    def belief(self, belief: NDArray[Any], own: I64, xyz: F64, faith_ids: Sequence[Identity]
               ) -> NDArray[Any]:
        """Belief after the ``belief`` effects of the entries that begin this century."""
        seed = stage_seed(self.scenario.seed, STAGE)
        out = belief
        for entry in sorted(self.begun(), key=lambda e: (e.start, e.number)):
            resolved = self.resolved.get(entry.event.id)
            if resolved is None:
                continue
            for effect, target, _ in resolved.effects:
                if effect.lever is not Lever.BELIEF:
                    continue
                faith = faith_ids.index(Identity.parse(str(effect.numbers["faith"]))) + 1
                if isinstance(target, Where):
                    places = levers.area_nodes(self._area(target), xyz, self.radius_km)
                else:
                    assert self.kingdoms is not None
                    places = own == self.kingdoms.index[target]
                for nodes, other_faith, other in self.beliefs:
                    if other_faith == faith or other.number == entry.number or \
                            not bool((nodes & places).any()):
                        continue
                    if other.start == entry.start:
                        raise AuthoredError(
                            f"{other.name} and {entry.name} contradict {self.when}: they give "
                            f"places they share the faiths {faith_ids[other_faith - 1]} and "
                            f"{faith_ids[faith - 1]}.")
                    shared = int((nodes & places).sum())
                    self.note(other, None, Code.GAVE_WAY,
                              f"A later belief of the century, {entry.name}, gave {shared} of "
                              f"its places the faith {faith_ids[faith - 1]}.", by=entry)
                self.beliefs.append((places, faith, entry))
                before = np.asarray(out)[places]
                share = float(cast(float, effect.numbers.get("share", 1.0)))
                out = levers.believe(out, places, faith, share, self.year, seed)
                held = float(np.mean(before == faith)) if len(before) else 1.0
                self._fit(entry, held, f"{held:.0%} of its places held the faith before; the "
                                       "rest took it as set.")
        return out

    def creeds(self, creed: I64, share: F64, faith_ids: Sequence[Identity], turns: float
               ) -> tuple[I64, dict[int, Entry]]:
        """The creed of every court once ``court_converted`` entries forced theirs, and
        the courts they set; and the fit of those that hold a court inside the century."""
        out = creed.copy()
        by: dict[int, Entry] = {}
        k = self.kingdoms
        converting = [e for e in self.of_kind(EventKind.COURT_CONVERTED)
                      if e.forces(self.year) or e.inside(self.year)]
        for entry in converting:
            roles = self.resolved[entry.event.id].roles
            self.claims.add(("creed", roles["court"]), str(roles["faith"]), entry,
                            f"the creed of {roles['court']}'s court", self.when,
                            inside=entry.inside(self.year))
        for entry in converting:
            assert k is not None
            roles = self.resolved[entry.event.id].roles
            inside = entry.inside(self.year)
            if not inside and self.gives_way(("creed", roles["court"]), entry, None,
                                             f"the creed of {roles['court']}'s court"):
                continue
            court = k.index[roles["court"]]
            faith = faith_ids.index(roles["faith"]) + 1
            if int(creed[court]) == faith:
                self._fit(entry, 1.0, "The court held the faith already.")
            else:
                held = float(share[court, faith])
                score = min(1.0, held / turns) if turns > 0 else 1.0
                self._fit(entry, score, f"{held:.0%} of the court's people held the faith; a "
                                        f"court takes the faith {turns:.0%} of its people "
                                        "hold. It was imposed.")
            if inside:
                continue  # a court sets the snapshots it holds (LW-R6)
            self.applied.add((entry.event.id, None))
            out[court] = faith
            by[court] = entry
        return out, by

    # -- relations --------------------------------------------------------------------------

    def relation_pins(self, rows_of: Mapping[Identity, Event]) -> tuple[relations.Forced, ...]:
        """The forced relations of the ``relation`` effects of the century's entries."""
        k = self.kingdoms
        out: list[relations.Forced] = []
        if k is None:
            return ()
        for entry in self.active:
            resolved = self.resolved.get(entry.event.id)
            if resolved is None or not entry.forces(self.year):
                continue
            found: list[Relation] = []
            for m, (effect, target, other) in enumerate(resolved.effects):
                if effect.lever is not Lever.RELATION or not isinstance(target, Identity):
                    continue
                relation = str(effect.numbers["relation"])
                things = _relation_things(relation, target, other)
                if any([self.gives_way(thing, entry, m, words) for thing, words in things]):
                    continue
                found.append(Relation(k.index[target], -1 if other is None else k.index[other],
                                      relation))
                self.applied.add((entry.event.id, m))
            out += levers.forced(found, rows_of.get(entry.event.id))
        return tuple(out)

    def strengths(self, on: int | None = None) -> F64 | None:
        """What each of the century's kingdoms counts for, by the ``strength`` effects: in
        every century a strength's own years touch, ``1 + (factor - 1) * share``, the share
        of the century its years cover (LW-R6), as ``harvest`` counts a decade. With ``on``,
        what it counts for on that day: the whole factor of each strength that holds it."""
        k = self.kingdoms
        if k is None:
            return None
        factors: list[tuple[int, float]] = []
        for entry in self.acting:
            resolved = self.resolved.get(entry.event.id)
            if resolved is None:
                continue
            for effect, target, _ in resolved.effects:
                if effect.lever is not Lever.STRENGTH or not isinstance(target, Identity):
                    continue
                first, after = entry.strength_days(effect)
                share = (fates.share(first, after, self.year, entry.days) if on is None
                         else float(first <= on < after))
                if share <= 0:
                    continue  # its years do not reach the century
                factor = float(cast(float, effect.numbers["factor"]))
                factors.append((k.index[target], 1.0 + (factor - 1.0) * share))
        return levers.strengths(len(k.hearts), factors)

    def fit_relations(self, natural: relations.Standing) -> None:
        """For each relation effect of an entry this century: whether the rules had it."""
        k = self.kingdoms
        if k is None:
            return
        for entry in self.active:
            resolved = self.resolved.get(entry.event.id)
            if resolved is None or not (entry.forces(self.year) or entry.inside(self.year)):
                continue
            for effect, target, other in resolved.effects:
                if effect.lever is not Lever.RELATION or not isinstance(target, Identity):
                    continue
                relation = str(effect.numbers["relation"])
                had = _relation_of(natural, k.index[target],
                                   -1 if other is None else k.index[other])
                words = _RELATION_WORDS[had].format(a=target, b=other)
                if had == relation:
                    self._fit(entry, 1.0, f"The rules had {words} already.")
                else:
                    self._fit(entry, 0.0, f"The rules had {words}; "
                                          + _RELATION_WORDS[relation].format(a=target, b=other)
                                          + " was imposed.")

    # -- fit notes and rows -----------------------------------------------------------------

    def _fit(self, entry: Entry, score: float, text: str) -> None:
        """Add to the fit of an entry this century: the mean of the scores."""
        score = min(max(score, 0.0), 1.0)
        known = self.fits.get(entry.event.id)
        if known is not None:
            weight = known.text.count("|") + 1
            score = (known.score * weight + score) / (weight + 1)
            text = f"{known.text} | {text}"
        self.fits[entry.event.id] = FitNote(text, round(score, 4))

    def fit_ward(self, entry: Entry, harms: Sequence[str], moved: Sequence[tuple[float, float]]
                 ) -> None:
        """A ward in a century it acts in: the harms the rules brought on its town and it
        turned away, and the sizes its band changed (before, after). The score falls with
        each: 1 / (1 + harms + sizes moved)."""
        kinds = ", ".join(f"{harms.count(h)} {h.replace('_', ' ')}" for h in dict.fromkeys(harms))
        counted = f"{len(harms)} harm" + ("" if len(harms) == 1 else "s")
        said = (f"The rules brought {counted} on its town this century ({kinds}); the ward "
                f"turned {'it' if len(harms) == 1 else 'them'} away."
                if harms else "The rules brought no listed harm on its town this century.")
        if moved:
            said += " Its band held the town's size: " + "; ".join(
                f"{was:,.0f} people became {now:,.0f}" for was, now in moved) + "."
        elif any(e.lever is Lever.SIZE_BAND and isinstance(e.target, Identity)
                 and self.holds_band(entry, e.target) for e in entry.event.effects):
            said += " The town's size lay in its band."
        self._fit(entry, 1.0 / (1 + len(harms) + len(moved)), said)

    def holds_band(self, entry: Entry, town: Identity) -> bool:
        """Whether a band of ``entry`` set the size of ``town`` in the century's snapshot:
        it forced the snapshot and gave way to no later band (``bands``)."""
        return any(e.number == entry.number for _, e in self.claims.holding(("size", town)))

    def fit_levers(self, entry: Entry) -> None:
        """An entry that acts only through levers no rule weighs (people, harvest,
        strength): nothing stood against it. Any other without a fit this century did not
        act and has none."""
        if entry.event.kind is EventKind.CUSTOM and entry.event.effects and all(
                e.lever in _UNWEIGHED for e in entry.event.effects) and \
                entry.event.id not in self.fits:
            self._fit(entry, 1.0, "It acts through levers no rule weighs; nothing in the "
                                  "history stood against it.")

    # -- what the century made of the entries -------------------------------------------------

    def bands(self, town_ids: Sequence[Identity]) -> tuple[F64, F64] | None:
        """The least and most people of every town of ``town_ids`` (0 and infinity where no
        band holds) from the century's size bands: of two whose years meet the common part
        (bands that do not meet were refused), of two whose years do not meet the later;
        None when no entry sets a band. A band inside the century finds no size to hold."""
        banded: dict[Identity, list[tuple[Entry, int]]] = {}
        for entry in self.active:
            inside = entry.inside(self.year)
            if not (inside or entry.forces(self.year)):
                continue  # a band holds the snapshots of the centuries it holds (LW-R6)
            for m, effect in enumerate(entry.event.effects):
                if effect.lever is Lever.SIZE_BAND and isinstance(effect.target, Identity):
                    town = effect.target
                    self.claims.add(("size", town), _band(effect), entry,
                                    f"the size of {town}", self.when, inside=inside)
                    if inside:
                        self.note(entry, m, Code.FOUND_NOTHING,
                                  f"A town's size is known at a century's end only, and its "
                                  f"years, which run to {entry.latest()}, hold none.",
                                  where=town)
                        continue
                    banded.setdefault(town, []).append((entry, m))
        if not banded:
            return None
        least = np.zeros(len(town_ids))
        most = np.full(len(town_ids), np.inf)
        index = {town: t for t, town in enumerate(town_ids)}
        for town, found in banded.items():
            for entry, m in found:
                self.gives_way(("size", town), entry, m, f"the size of {town}")
            applied = self.claims.value(("size", town))
            if applied is not None and town in index:
                band = cast(tuple[str, float, float], applied[0])
                least[index[town]], most[index[town]] = band[1], band[2]
        return least, most

    def settle_bands(self, town_ids: Sequence[Identity], sizes: F64) -> None:
        """Each band that holds against the town's size at the century's end."""
        index = {town: t for t, town in enumerate(town_ids)}
        for entry in self.active:
            if not entry.forces(self.year):
                continue
            for m, effect in enumerate(entry.event.effects):
                if effect.lever is not Lever.SIZE_BAND or not isinstance(effect.target, Identity):
                    continue
                town = effect.target
                if town not in index or self.claims.over(("size", town), entry) is not None:
                    continue
                _, least, most = _band(effect)
                size = float(sizes[index[town]])
                if not least * (1 - 1e-9) <= size <= most * (1 + 1e-9):
                    self.note(entry, m, Code.NOT_HELD,
                              f"{town} ends the century with {size:,.0f} people, outside its "
                              f"band of {least:,.0f} to {most:,.0f}.", where=town)

    def settle_relations(self, standing: relations.Standing) -> None:
        """Each relation effect and union of clients against the century's final relations:
        what does not stand is noted."""
        k = self.kingdoms
        if k is None:
            return
        for entry in self.active:
            resolved = self.resolved.get(entry.event.id)
            if resolved is None:
                continue
            for m, (effect, target, other) in enumerate(resolved.effects):
                if effect.lever is not Lever.RELATION or not isinstance(target, Identity) or \
                        (entry.event.id, m) not in self.applied:
                    continue
                relation = str(effect.numbers["relation"])
                has = _relation_of(standing, k.index[target],
                                   -1 if other is None else k.index[other])
                if has != relation:
                    why = (" A stance is set only between two crowns, and they share one."
                           if has == "bloc" else "")
                    self.note(entry, m, Code.NOT_HELD,
                              f"At the century's end the rules have "
                              f"{_RELATION_WORDS[has].format(a=target, b=other)}, not "
                              f"{_RELATION_WORDS[relation].format(a=target, b=other)}.{why}",
                              where=target)
        for head, members, entry in self.union_clients:
            outside = [k.arrays.kingdoms[y] for y in members if int(standing.lord[y]) != head]
            for ident in outside:
                self.note(entry, None, Code.MISSED,
                          f"{ident} of its circle ends the century without the unifier as its "
                          "overlord.", where=ident)

    def settle_creeds(self, creed: I64, faith_ids: Sequence[Identity]) -> None:
        """Each court converted by hand against the creeds at the century's end."""
        k = self.kingdoms
        if k is None:
            return
        for entry in self.of_kind(EventKind.COURT_CONVERTED):
            if (entry.event.id, None) not in self.applied:
                continue
            roles = self.resolved[entry.event.id].roles
            if int(creed[k.index[roles["court"]]]) != faith_ids.index(roles["faith"]) + 1:
                self.note(entry, None, Code.NOT_HELD,
                          f"The court of {roles['court']} ends the century without the faith "
                          f"{roles['faith']}.", where=roles["court"])

    def settle(self) -> None:
        """What every century notes of its entries: a rising that found nothing to act on,
        harms a ward lists that no rule makes yet; and each entry's fit."""
        for entry in self.acting:
            event = entry.event
            if entry not in self.active:  # a strength's own years bring it in
                self.fit_levers(entry)
                fit = self.fits.get(event.id)
                if self.ledger is not None and fit is not None:
                    self.ledger.fit(entry, fit)
                continue
            if event.kind in WINNERS and not self.acted.get(event.id, 0):
                what = "client with an overlord" if event.kind is EventKind.CLIENT_ROSE \
                    else "province of a union"
                self.note(entry, None, Code.FOUND_NOTHING,
                          f"No {what} that could rise was found in its area this century.")
            for m, effect in enumerate(event.effects):
                if effect.lever is not Lever.PROTECT:
                    continue
                harms = effect.numbers.get("harms", ())
                listed = harms if isinstance(harms, tuple) else (harms,)
                waiting = [str(h) for h in listed if str(h) in _HARMS_WITHOUT_RULE]
                if waiting:
                    self.note(entry, m, Code.HARM_WITHOUT_RULE,
                              f"No rule makes {' or '.join(waiting)} yet (LW-E3): the ward has "
                              "nothing of it to turn away.")
            self.fit_levers(entry)
            fit = self.fits.get(event.id)
            if self.ledger is not None and fit is not None:
                self.ledger.fit(entry, fit)

    def bounds(self, events: Iterable[Event]) -> tuple[dict[Identity, int], dict[Identity, int]]:
        """What the dating stage is told of the century's entries (LW-R6): the latest year
        a row an entry causes may start in, its end's (an instant: its start's), where that
        lies in the century; and the earliest year of a row the rules write that changes what
        a relation or a court held for some years held, in the century those years end in
        without holding its last day (the pair's ``became_client`` and ``left_overlord``,
        the court's ``court_converted``). After years inside the century, that is the year
        after their last, where the century has one: what held before returns first
        (``facts_inside``)."""
        found = list(events)
        latest: dict[Identity, int] = {}
        earliest: dict[Identity, int] = {}
        by_entry = {e.event.id: e for e in self.active}
        for row in found:
            if row.kind in _DATED_BY_RULE or row.origin is not Origin.GENERATED:
                continue
            caps = [by_entry[c].latest() for c in row.caused_by if c in by_entry]
            caps = [c for c in caps if c < self.year]
            if caps:
                latest[row.id] = min(caps)
        k = self.kingdoms
        for entry in self.active:
            if not entry.ends_in(self.year) or k is None:
                continue
            inside = entry.inside(self.year)
            ended = min(entry.end // entry.days + inside, self.year)
            changes: list[tuple[frozenset[EventKind], frozenset[Identity]]] = []
            resolved = self.resolved.get(entry.event.id)
            if entry.event.kind is EventKind.COURT_CONVERTED and resolved is not None:
                changes.append((frozenset({EventKind.COURT_CONVERTED}),
                                frozenset({resolved.roles["court"]})))
            for effect, target, other in () if resolved is None else resolved.effects:
                if effect.lever is Lever.RELATION and isinstance(target, Identity):
                    pair = {target} if other is None else {target, other}
                    if inside and str(effect.numbers["relation"]) in _OF_OVERLORD:
                        pair = {target}  # any change of its overlord, by the row's client
                    changes.append((frozenset({EventKind.BECAME_CLIENT,
                                               EventKind.LEFT_OVERLORD}), frozenset(pair)))
            for kinds, named in changes:
                for row in found:
                    if row.kind in kinds and row.origin is Origin.GENERATED and \
                            named <= {p.id for p in row.who} and (
                                len(named) > 1 or row.who[0].id in named):
                        earliest[row.id] = max(earliest.get(row.id, ended), ended)
        return latest, earliest

    def after_dating(self, events: Iterable[Event]) -> None:
        """What only the century's dates show: rows an entry caused that start after its
        end (an instant: its start's year) because another cause, or the beginning of an
        entity they name, ends later (``caused_late``)."""
        caused: dict[Identity, list[Event]] = {}
        for row in events:
            if row.kind in _DATED_BY_RULE or row.origin is not Origin.GENERATED:
                continue
            for cause in row.caused_by:
                caused.setdefault(cause, []).append(row)
        for entry in self.active:
            cap = entry.latest()
            for row in sorted(caused.get(entry.event.id, ()), key=lambda r: str(r.id)):
                if row.start.year > cap:
                    self.note(entry, None, Code.CAUSED_LATE,
                              f"{row.kind} {row.id}, which it caused, starts in "
                              f"{row.start.year}, after its years, which run to {cap}: it "
                              "follows another cause, or the beginning of what it names, "
                              "that ends later.", where=row.id, when=row.start)

    def _states(self, entry: Entry) -> list[tuple[State, fates.Part, Identity | None]]:
        """The facts of state an entry sets this century: its court's creed and the
        overlord of each kingdom it names, with the part of it that does."""
        resolved = self.resolved.get(entry.event.id)
        if resolved is None:
            return []
        out: list[tuple[State, fates.Part, Identity | None]] = []
        if entry.event.kind is EventKind.COURT_CONVERTED:
            out.append(((resolved.roles["court"], Predicate.CREED), None,
                        resolved.roles["faith"]))
        for m, (effect, target, other) in enumerate(resolved.effects):
            if effect.lever is Lever.RELATION and isinstance(target, Identity) and \
                    str(effect.numbers["relation"]) in _OF_OVERLORD:
                out.append(((target, Predicate.OVERLORD), m, other))
        return out

    def _holds(self, born: Mapping[Identity, StandardDate]) -> dict[State, list[_Hold]]:
        """By state, the days each entry holds it, where one holds it inside the century.
        A kingdom that begins (``born``) after an entry's years left it nothing to act
        on."""
        out: dict[State, list[_Hold]] = {}
        for entry in self.active:
            inside = entry.inside(self.year)
            if not (inside or entry.forces(self.year)):
                continue
            for state, part, value in self._states(entry):
                first, start = entry.event.start, entry.start
                for named in (state[0], value):
                    birth = None if named is None else born.get(named)
                    if birth is not None and first_day(birth, entry.days) >= start:
                        # After the birth in the record's order: the subject's own facts
                        # carry that date.
                        first = (replace(birth, precision=Precision.YEAR) if birth.day is None
                                 else date_of(first_day(birth, entry.days) + 1, entry.days))
                        start = first_day(first, entry.days)
                if start < entry.end:
                    out.setdefault(state, []).append(
                        _Hold(entry, part, value, first, start, entry.end))
                elif inside:
                    self.note(entry, part, Code.FOUND_NOTHING,
                              f"What it names begins in {first.year}, after its years, which "
                              f"run to {entry.latest()}.", where=state[0])
        return {state: found for state, found in out.items()
                if any(h.entry.inside(self.year) for h in found)}

    def facts_inside(self, before: Mapping[State, Identity], born: Mapping[Identity, StandardDate],
                     ended: Mapping[Identity, StandardDate], facts: Iterable[Fact]
                     ) -> tuple[Fact, ...]:
        """The facts of the overlords and creeds that entries hold inside the century, by
        their own dates, once the century's rows are dated: each from its entry's start,
        and from the day it is over who or what held before, or its end where nothing did.
        ``before`` is what held at the century's start, ``born`` and ``ended`` when the
        century's things began and ended, ``facts`` the century's dated facts. A change of
        the rules' own that comes before that day stands instead."""
        held_by_rule: dict[State, list[Fact]] = {}
        for fact in sorted(facts, key=lambda f: f.at.sort_key()):
            held_by_rule.setdefault((fact.s, fact.p), []).append(fact)
        out: list[Fact] = []

        def write(state: State, was: Identity | None, now: Identity | None, at: StandardDate,
                  entry: Entry) -> None:
            if was != now:
                out.append(Fact(FactOp.END if now is None else FactOp.SET, state[0], state[1],
                                was if now is None else now, None, at, entry.event.id,
                                Origin.GENERATED, 0.0, 0.0))

        for state, holds in self._holds(born).items():
            rule = held_by_rule.get(state, [])
            mine = [h for h in holds if h.entry.inside(self.year)]
            changes = sorted([(h.end, 0, h.entry.number, h) for h in mine]
                             + [(h.start, 1, h.entry.number, h) for h in mine],
                             key=lambda c: c[:3])
            first = changes[0][3].first
            at_start = before.get(state)
            for fact in rule:
                if fact.at.sort_key() <= first.sort_key():
                    at_start = fact.o if fact.op is FactOp.SET else None
            now = at_start
            for day, begins, _, hold in changes:
                if begins:
                    write(state, now, hold.value, hold.first, hold.entry)
                    now = hold.value
                    continue
                over = hold.entry.over()
                if any(h.holds(day) and (h in mine or h.value == now) for h in holds):
                    continue  # another entry holds it from this day on
                changed = [f for f in rule
                           if first.sort_key() < f.at.sort_key() <= over.sort_key()]
                if changed:  # by the rules, in the century's last year
                    for fact in changed:
                        if fact.op is FactOp.SET:
                            now = fact.o
                        elif fact.o == now:
                            now = None
                    if changed[-1].op is FactOp.END:
                        # It ends what the rules had there, not what the entry holds.
                        write(state, now, None, over, hold.entry)
                        now = None
                    continue
                end = None if at_start is None else ended.get(at_start)
                back = None if end is not None and end.sort_key() <= over.sort_key() \
                    else at_start
                write(state, now, back, over, hold.entry)
                now = back
        return tuple(out)

    def row(self, entry: Entry, killed: Mapping[Identity, float], lon: F64, lat: F64) -> Event:
        """The record's row of an entry: its own date and years, kept by dating; its
        participants and the targets of its effects as resolved this century."""
        resolved = self.resolved.get(entry.event.id)
        who: list[tuple[Identity, str]] = []
        if resolved is not None:
            who += ((identity, role) for role, identity in resolved.roles.items())
        k = self.kingdoms
        if entry.event.kind is EventKind.UNION and k is not None and entry.event.where:
            node = self.place_node(entry, k.arrays.node_xyz)
            head = int(k.arrays.node_kingdom[node])
            if head >= 0:
                who.insert(0, (k.arrays.kingdoms[head], "unifier"))
        effects = effect_rows(resolved, entry, killed)
        fallback = (_place_of_entity(who[0][0], k, lon, lat) if who
                    else effects[0].target if effects and isinstance(effects[0].target, Place)
                    else Place(at=effects[0].target if effects and isinstance(
                        effects[0].target, Identity) else entry.event.id))
        return event_row(entry, who, effects, place_of(entry.event.where, fallback))


_OF_OVERLORD = ("client", "free")
"""The relations that set a kingdom's overlord."""

type State = tuple[Identity, Predicate]
"""What a fact of state is about: its subject and predicate (a single one)."""


@dataclass(frozen=True)
class _Hold:
    """A state an entry holds: by which of its effects (None: the entry), the object
    (None: no overlord) and its days, from the subject's and the object's beginning."""

    entry: Entry
    part: fates.Part
    value: Identity | None
    first: StandardDate
    start: int
    end: int

    def holds(self, day: int) -> bool:
        return self.start <= day < self.end


def _band(effect: AuthoredEffect) -> tuple[str, float, float]:
    """A size band as a claim: least and most people (0 and infinity where not given)."""
    least = effect.numbers.get("least")
    most = effect.numbers.get("most")
    return ("band", 0.0 if least is None else float(cast(float, least)),
            math.inf if most is None else float(cast(float, most)))


def _relation_things(relation: str, target: Identity, other: Identity | None
                     ) -> list[tuple[tuple[object, ...], str]]:
    """What a relation effect claims, with words naming each: the target's overlord (for
    ``client`` and ``free``) and how the two stand (for every relation with another)."""
    out: list[tuple[tuple[object, ...], str]] = []
    if relation in _OF_OVERLORD:
        out.append((("overlord", target), f"the overlord of {target}"))
    if other is not None:
        a, b = sorted((target, other), key=str)
        out.append((("stance", a, b), f"how {a} and {b} stand"))
    return out


_DATED_BY_RULE = frozenset({EventKind.UNION_BROKE, EventKind.SPARED})
"""Rows an entry causes that are not bound by its years: a union is broken at its end; a
ward's ``spared`` row follows the harm it turned away, and its fate notes its own."""


def _place_of_entity(identity: Identity, kingdoms: Kingdoms | None, lon: F64, lat: F64
                     ) -> Place:
    if kingdoms is not None:
        node = kingdoms.towns.get(identity)
        if node is None and identity in kingdoms.index:
            node = int(kingdoms.hearts[kingdoms.index[identity]])
        if node is not None:
            return rows.place_of(float(lon[node]), float(lat[node]))
    return Place(at=identity)


_RELATION_WORDS: Mapping[str, str] = {
    "hostile": "{a} and {b} hostile", "allied": "{a} and {b} allied",
    "neutral": "{a} and {b} neutral", "client": "{a} the client of {b}",
    "bloc": "{a} and {b} in one bloc", "free": "{a} free of any overlord",
    "held": "{a} the client of another",
}
"""How the fit note words a relation between kingdoms ``a`` and ``b``."""


def _relation_of(standing: relations.Standing, a: int, b: int) -> str:
    """How kingdom ``a`` stands to ``b`` (to any overlord when ``b`` is -1), as a key of
    ``_RELATION_WORDS``."""
    if b < 0:
        return "free" if standing.lord[a] < 0 else "held"
    if standing.lord[a] == b:
        return "client"
    ca, cb = int(standing.crown[a]), int(standing.crown[b])
    if ca == cb:
        return "bloc"
    code = relations.Code(int(standing.code[ca, cb]))
    return {relations.Code.HOSTILE: "hostile", relations.Code.ALLIED: "allied"}.get(
        code, "neutral")


# -- rows ------------------------------------------------------------------------------------


def place_of(where: Where | None, fallback: Place) -> Place:
    """The record's place of an authored event."""
    if where is None:
        return fallback
    if where.point is not None:
        point = where.point
        return Place(point.lon, point.lat, cell_of(point.lon, point.lat), where.at, where.km,
                     where.cells)
    if where.at is not None:
        return Place(at=where.at, km=where.km)
    return Place(cells=where.cells)


def event_row(entry: Entry, who: Sequence[tuple[Identity, str]], effects: Sequence[Effect],
              where: Place) -> Event:
    """The record's row of an authored event."""
    event = entry.event
    cause = event.cause
    causes: list[Identity] = []
    for c in (*(() if cause is None else cause.events), *event.lead_up.events):
        if c not in causes:
            causes.append(c)
    outcome: dict[str, Value] = dict(event.outcome)
    return Event(
        event.id, event.kind, event.start, event.lasts, where,
        tuple(Participant(identity, role) for identity, role in who), tuple(causes),
        event.part_of, tuple(effects), Origin.AUTHORED, event.importance, event.secrecy,
        Authored(str(event.strength), event.odds, None if cause is None else str(cause.kind),
                 None if cause is None else cause.by, outcome),
    )


def effect_rows(resolved: Resolved | None, entry: Entry, killed: Mapping[Identity, float]
                ) -> tuple[Effect, ...]:
    """The record's effects of an entry: targets resolved, ``with`` by identity, the
    people a ``people`` effect killed."""
    pairs: Iterable[tuple[AuthoredEffect, Identity | Where | Selector, Identity | None]] = (
        resolved.effects if resolved is not None
        else ((e, e.target, None) for e in entry.event.effects))
    out: list[Effect] = []
    for effect, target, other in pairs:
        numbers: dict[str, Value] = {name: ", ".join(value) if isinstance(value, tuple)
                                     else value for name, value in effect.numbers.items()}
        if other is not None:
            numbers["with"] = str(other)
        if effect.lever is Lever.PEOPLE:
            numbers["killed"] = float(killed.get(entry.event.id, 0.0))
        if isinstance(target, Identity):
            out.append(Effect(effect.lever, target, numbers))
        elif isinstance(target, Where):
            out.append(Effect(effect.lever, place_of(target, Place(at=entry.event.id)),
                              numbers))
    return tuple(out)


def unification_wars(year: int, taken: Iterable[tuple[int, int, Identity]],
                     ids_before: Sequence[Identity], hearts_before: I64, lon: F64, lat: F64,
                     *, clients: bool = False) -> dict[int, Event]:
    """A war of unification for each kingdom of last century a union set by hand took
    (``taken``: that kingdom, the unifier's kingdom of last century and the union's
    event): a ``conquest`` by the unifier, caused by the union; its effect is the rule
    over the kingdom, or in a union of clients the bond of client."""
    out: dict[int, Event] = {}
    for who, by, union in taken:
        heart = int(hearts_before[who])
        attacker, defender = ids_before[by], ids_before[who]
        effect = (Effect(Lever.RELATION, defender, {"relation": "client", "with": str(attacker)})
                  if clients else Effect(Lever.RULE, defender, {"to": str(attacker)}))
        out[who] = rows.event(
            EventKind.CONQUEST, year, rows.place_of(float(lon[heart]), float(lat[heart])),
            ((attacker, "attacker"), (defender, "defender")), caused_by=(union,),
            effects=(effect,),
        )
    return out

