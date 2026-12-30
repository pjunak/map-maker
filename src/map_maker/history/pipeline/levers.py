# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false
"""Levers: what an authored event may change, applied at the step that reads it
(ADR-0162, data model, levers; LW-E1).

Every effect of an event acts through one lever. A lever is honoured where a built rule
reads what it changes, at that rule's step:

- ``people``: a share of the people of an area killed, in the decade that holds the day
  the event starts on.
- ``harvest``: what the land of an area carries, times a factor, for the share of each
  decade its years cover.
- ``relation``: two kingdoms hostile, allied or neutral, one the client of the other, or
  one free of any overlord; in the final relations of every century of the event.
- ``belief``: a share of the places of an area or a kingdom take a faith, in the century
  of the event's start, before the courts choose.
- ``strength``: what a kingdom counts for in the relations, times a factor, in every
  century of its years.
- ``protect`` and ``size_band``: a ward on a town named by its identity, read by the rules
  that harm a town and by its size (``wards.py``, LW-E2).

The other levers have no rule that reads them yet; an effect through one is refused by
name (``REFUSED``), never ignored. Moving people (``people`` with ``to``) and a harvest
above 1 are refused too: no rule moves people, and the land never carries more than its
capacity.

This module checks an effect's numbers (``check``), turns ``people`` and ``harvest``
effects into what the people step reads (``people_levers``, made once per build), and
applies the kingdom levers of a century: the forced relations (``forced``), the strength
of kingdoms (``strengths``) and belief (``believe``). Resolving targets named by a
selector is ``authored.py``'s.
"""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from math import cos, isfinite, pi

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain import chance
from map_maker.history.domain.dates import DurationUnit, first_day
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.overrides import Area
from map_maker.history.domain.record import EntityKind, Event, Lever
from map_maker.history.domain.scenario import AuthoredEffect, AuthoredEvent, Where
from map_maker.history.domain.selectors import Point
from map_maker.history.pipeline.relations import Forced, Forcing
from map_maker.terrain.pipeline.planet_grid import face_angles

type B = NDArray[np.bool_]
type I16 = NDArray[np.int16]
type I64 = NDArray[np.int64]
type F64 = NDArray[np.float64]

BELIEF = chance.salt("history.levers.belief")  # which places of an area take a faith

REFUSED: Mapping[Lever, str] = {
    Lever.TOWN_DAMAGE: "damage to a town's size is the blow of a disaster or the scar of "
                       "plunder, which the rules draw themselves (the blow is LW-E3's)",
    Lever.SITE: "no rule founds, destroys or abandons a site at an event's word yet",
    Lever.ROUTE: "travel hours are fixed for a build; no rule closes a route",
    Lever.RULE: "kingdoms are settled from their people each century; set a union "
                "(kind 'union') to give a kingdom or a land to another",
    Lever.SHARES: "peoples per place come with several peoples (LW-H2)",
    Lever.KNOWLEDGE: "what is known of a row is the knowledge formula's (LW-G1)",
}
"""Levers no built rule reads yet, with the reason an effect through one is refused."""

RELATIONS: Mapping[str, Forcing] = {
    "hostile": Forcing.WAR, "allied": Forcing.ALLIED, "neutral": Forcing.NEUTRAL,
    "client": Forcing.CLIENT, "free": Forcing.CROWN,
}
"""What the ``relation`` lever sets: ``hostile`` is a war, which also keeps the two out of
one bloc; ``client`` makes the target the client of ``with``; ``free`` gives the target no
overlord."""


class LeverError(ValueError):
    """An effect that no rule can honour."""


# -- checking an effect ------------------------------------------------------------------------


def _number(effect: AuthoredEffect, name: str, default: float | None = None) -> float:
    value = effect.numbers.get(name, default)
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise LeverError(f"The {effect.lever} lever needs the number {name!r}.")
    return float(value)


def _text(effect: AuthoredEffect, name: str) -> str | None:
    value = effect.numbers.get(name)
    if value is None:
        return None
    if not isinstance(value, str):
        raise LeverError(f"The {effect.lever} lever's {name!r} is a word, not {value!r}.")
    return value


def _only(effect: AuthoredEffect, *names: str) -> None:
    extra = sorted(set(effect.numbers) - set(names))
    if extra:
        raise LeverError(f"The {effect.lever} lever takes {sorted(names)}, not {extra}.")


def _kingdom_target(effect: AuthoredEffect) -> None:
    if isinstance(effect.target, Where):
        raise LeverError(f"The {effect.lever} lever acts on a kingdom: name it by identity or "
                         "by a selector, not by a place.")
    if isinstance(effect.target, Identity) and effect.target.kind != EntityKind.KINGDOM:
        raise LeverError(f"The {effect.lever} lever acts on a kingdom, not {effect.target}.")


def _town_target(effect: AuthoredEffect) -> None:
    target = effect.target
    if not (isinstance(target, Identity) and target.kind == EntityKind.TOWN and
            target.generated):
        raise LeverError(f"The {effect.lever} lever acts on a town named by the identity a "
                         "build gave it (a town set by hand is LW-E4's), not "
                         f"{_shown(target)}.")


def _shown(target: object) -> str:
    return str(target) if isinstance(target, Identity) else "a place or a selector"


def _area_target(effect: AuthoredEffect, regions: Mapping[Identity, Area]) -> None:
    if area_of(effect.target, regions) is None:
        raise LeverError(f"The {effect.lever} lever acts on an area: a position with 'km', "
                         "cells, or a region of the scenario.")


def check(effect: AuthoredEffect, regions: Mapping[Identity, Area], *, lasting: bool) -> None:
    """Refuse an effect no rule can honour, naming why. ``lasting`` says whether its event
    has a duration (else it is an instant)."""
    lever = effect.lever
    if lever in REFUSED:
        raise LeverError(f"The {lever} lever is not honoured: {REFUSED[lever]}.")
    if lever is Lever.RELATION:
        _only(effect, "relation", "with")
        _kingdom_target(effect)
        relation = _text(effect, "relation")
        if relation not in RELATIONS:
            raise LeverError(f"A relation is one of {sorted(RELATIONS)}, not {relation!r}.")
        partner = _text(effect, "with")
        if (partner is None) != (relation == "free"):
            raise LeverError("A relation names the other kingdom in 'with' (a role of the "
                             "event or an identity), except 'free', which names none.")
    elif lever is Lever.BELIEF:
        _only(effect, "faith", "share")
        faith = _text(effect, "faith")
        if faith is None or Identity.parse(faith).kind != EntityKind.FAITH:
            raise LeverError("The belief lever names a faith of the scenario in 'faith'.")
        share = _number(effect, "share", 1.0)
        if not 0 < share <= 1:
            raise LeverError(f"The belief lever's share must be above 0 and at most 1, not "
                             f"{share}.")
        if isinstance(effect.target, Where):
            _area_target(effect, regions)
        else:
            _kingdom_target(effect)
    elif lever is Lever.STRENGTH:
        _only(effect, "factor", "years")
        _kingdom_target(effect)
        factor = _number(effect, "factor")
        if not (isfinite(factor) and factor > 0):
            raise LeverError(f"A strength factor must be positive, not {factor}.")
        _check_years(effect, lasting)
    elif lever is Lever.PEOPLE:
        if "to" in effect.numbers:
            raise LeverError("The people lever moves no people yet: no rule moves people to "
                             "another place.")
        _only(effect, "share")
        share = _number(effect, "share")
        if not 0 <= share <= 1:
            raise LeverError(f"The people lever's share must be 0 to 1, not {share}.")
        _area_target(effect, regions)
    elif lever is Lever.HARVEST:
        _only(effect, "factor", "years")
        factor = _number(effect, "factor")
        if not 0 <= factor <= 1:
            raise LeverError(f"A harvest factor must be 0 to 1 (the land never carries more "
                             f"than its capacity), not {factor}.")
        _check_years(effect, lasting)
        _area_target(effect, regions)
    elif lever is Lever.PROTECT:
        _only(effect, "harms")
        _town_target(effect)
    elif lever is Lever.SIZE_BAND:
        _only(effect, "least", "most")
        _town_target(effect)


def _check_years(effect: AuthoredEffect, lasting: bool) -> None:
    """An effect that lasts has years: its own, or its event's."""
    if "years" in effect.numbers:
        years = _number(effect, "years")
        if not (isfinite(years) and years > 0):
            raise LeverError(f"The {effect.lever} lever's years must be positive, not {years}.")
    elif not lasting:
        raise LeverError(f"The {effect.lever} lever of an instant event needs 'years'.")


# -- days ------------------------------------------------------------------------------------------


def event_days(event: AuthoredEvent, days_per_year: int) -> tuple[int, int]:
    """The days an event holds: its first day and the first day after it. An instant holds
    the day it is dated to, or the whole year where no day is given."""
    first = first_day(event.start, days_per_year)
    if event.lasts is None:
        return first, first + (days_per_year if event.start.day is None else 1)
    unit = days_per_year if event.lasts.unit is DurationUnit.YEARS else 1
    return first, first + event.lasts.amount * unit


def effect_days(effect: AuthoredEffect, event: tuple[int, int], days_per_year: int
                ) -> tuple[int, int]:
    """The days an effect that lasts holds: from its event's first day for its own
    ``years`` (whole days, at least one), else its event's days."""
    if "years" not in effect.numbers:
        return event
    return event[0], event[0] + max(round(_number(effect, "years") * days_per_year), 1)


# -- areas -----------------------------------------------------------------------------------------


def area_of(target: Identity | Where | object, regions: Mapping[Identity, Area]) -> Area | None:
    """The area a target names: a circle about a position, cells, or a region."""
    if isinstance(target, Where):
        if target.area is not None:
            return target.area
        if target.at is not None and target.point is None and target.km is None:
            return regions.get(target.at)
        return None
    if isinstance(target, Identity):
        return regions.get(target)
    return None


def area_nodes(area: Area, xyz: F64, radius_km: float) -> B:
    """The mesh nodes (unit vectors ``xyz``) inside an area."""
    if area.circle is not None:
        centre = np.asarray(area.circle.centre.unit())
        return xyz @ centre >= cos(min(area.circle.km / radius_km, pi))
    inside = np.zeros(len(xyz), dtype=bool)
    face, a, b = face_angles(xyz)
    for level in sorted({cell.level for cell in area.cells}):
        edge = 2**level
        width = pi / 2 / edge
        i = np.clip(np.floor((a + pi / 4) / width), 0, edge - 1).astype(np.int64)
        j = np.clip(np.floor((b + pi / 4) / width), 0, edge - 1).astype(np.int64)
        for cell in area.cells:
            if cell.level == level:
                inside |= (face == cell.face) & (i == cell.i) & (j == cell.j)
    return inside


# -- people: in the decade -------------------------------------------------------------------------


@dataclass(frozen=True, eq=False)
class Cut:
    """A share of the people of some places killed on the day the event starts."""

    event: Identity
    day: int
    nodes: I64
    share: float


@dataclass(frozen=True, eq=False)
class Harvest:
    """What some places carry, times ``factor`` from the day ``first`` until the day
    ``after``, the first it no longer holds."""

    event: Identity
    first: int
    after: int
    nodes: I64
    factor: float


@dataclass(frozen=True, eq=False)
class PeopleLevers:
    """The ``people`` and ``harvest`` effects of a scenario, as the people step reads
    them. It asks by days: from ``first`` until ``after``, not included."""

    cuts: tuple[Cut, ...] = ()
    harvests: tuple[Harvest, ...] = ()

    def __bool__(self) -> bool:
        return bool(self.cuts or self.harvests)

    def acting(self, first: int, after: int) -> PeopleLevers:
        """Those that change people in the days ``first`` until ``after``."""
        return PeopleLevers(
            tuple(c for c in self.cuts if first <= c.day < after),
            tuple(h for h in self.harvests if h.first < after and h.after > first),
        )

    def lower(self, carries: F64, slot: I64, first: int, after: int) -> None:
        """Lower in place what the settled places carry in the decade of the days ``first``
        until ``after``: each harvest's factor for the share of the decade it lasts.
        ``slot`` is the settled place of every node (-1 none)."""
        for h in sorted(self.harvests, key=lambda h: (h.first, str(h.event))):
            overlap = min(h.after, after) - max(h.first, first)
            if overlap <= 0:
                continue
            places = slot[h.nodes]
            places = places[places >= 0]
            carries[places] *= 1.0 - (1.0 - h.factor) * overlap / (after - first)

    def kill(self, people: F64, slot: I64, first: int, after: int,
             killed: dict[Identity, float]) -> None:
        """Kill the shares of the cuts whose day lies in the days ``first`` until
        ``after``."""
        for c in sorted(self.cuts, key=lambda c: (c.day, str(c.event))):
            if not first <= c.day < after:
                continue
            places = slot[c.nodes]
            places = places[places >= 0]
            dead = people[places] * c.share
            people[places] -= dead
            killed[c.event] = killed.get(c.event, 0.0) + float(dead.sum())


def people_levers(events: Iterable[AuthoredEvent], regions: Mapping[Identity, Area], xyz: F64,
                  radius_km: float, days_per_year: int) -> PeopleLevers:
    """The ``people`` and ``harvest`` effects of ``events`` on the mesh ``xyz``."""
    cuts: list[Cut] = []
    harvests: list[Harvest] = []
    for event in events:
        days = event_days(event, days_per_year)
        for effect in event.effects:
            if effect.lever not in (Lever.PEOPLE, Lever.HARVEST):
                continue
            area = area_of(effect.target, regions)
            if area is None:
                raise LeverError(f"{event.id}: the {effect.lever} lever acts on an area.")
            nodes = np.flatnonzero(area_nodes(area, xyz, radius_km)).astype(np.int64)
            if effect.lever is Lever.PEOPLE:
                cuts.append(Cut(event.id, days[0], nodes, _number(effect, "share")))
            else:
                harvests.append(Harvest(event.id, *effect_days(effect, days, days_per_year),
                                        nodes, _number(effect, "factor")))
    return PeopleLevers(tuple(cuts), tuple(harvests))


# -- kingdoms: at the century ----------------------------------------------------------------------


@dataclass(frozen=True)
class Relation:
    """A ``relation`` effect resolved to this century's kingdoms: ``target`` is the
    kingdom the effect names, ``other`` the one in ``with`` (-1 for ``free``)."""

    target: int
    other: int
    relation: str


def forced(relations: Sequence[Relation], by: Event | None) -> tuple[Forced, ...]:
    """The forced relations of ``relations``, each with its event."""
    out: list[Forced] = []
    for r in relations:
        what = RELATIONS[r.relation]
        if what is Forcing.CROWN:
            out.append(Forced(r.target, r.target, what, by=by))
        elif what is Forcing.CLIENT:  # the target is the client of the other
            out.append(Forced(r.other, r.target, what, by=by))
        else:
            out.append(Forced(r.target, r.other, what, by=by))
    return tuple(out)


def strengths(count: int, factors: Iterable[tuple[int, float]]) -> F64 | None:
    """What each of ``count`` kingdoms counts for, as a factor; None when no factor is
    given."""
    given = list(factors)
    if not given:
        return None
    out = np.ones(count)
    for kingdom, factor in given:
        out[kingdom] *= factor
    return out


def believe(belief: NDArray[np.integer], places: B, faith: int, share: float, year: int,
            seed: int) -> I16:
    """``belief`` after ``share`` of ``places`` took the faith number ``faith``: every
    place when the share is 1, else those a hash of the place and the year picks."""
    after = belief.astype(np.int16, copy=True)
    nodes = np.flatnonzero(places)
    if share < 1:
        drawn = chance.uniform_many(nodes.astype(np.uint64), year, BELIEF, seed)
        nodes = nodes[drawn < share]
    after[nodes] = faith
    return after


def point_of(where: Where, places: Mapping[Identity, Point]) -> Point | None:
    """The position of a place: its own, or that of the entity it names."""
    if where.point is not None:
        return where.point
    if where.at is not None:
        return places.get(where.at)
    return None
