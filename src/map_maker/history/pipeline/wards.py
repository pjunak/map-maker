# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false
"""Wards (LW-E2, ADR-0162): a town spared listed harms, and held in a size band, for the
years of an authored event.

A ward is an authored event with the ``protect`` lever (a list of harms) or the
``size_band`` lever (``least`` and ``most`` people) on a town named by its identity. The
rules that harm a town ask which towns a ward spares, leave those alone and say what they
turned away (``Turned``):

- ``raid`` (raids): the town is never a raid's prize and its stronghold holds; the raid
  takes another prize by its own rule.
- ``sack`` (plunder): armies on their march or in land that changed hands pass it by.
- ``conquest`` (wars, towns): its capital is not sacked when its kingdom is taken,
  partitioned, subjected or falls into chaos, and a conqueror who moves his court in moves
  in without storming it.
- ``unrest`` (plunder): it is not plundered in unrest.
- ``pestilence``, ``drought``, ``cold_spell`` (people): its market area at the century's
  start loses no people to them; a pestilence does not name the town as reached.
- ``flood``, ``eruption``, ``earthquake``, ``sea_wave``: no rule makes them yet (LW-E3).

These rules decide once a century, so a ward against raids, sacks, conquest or unrest acts
in every century its years touch, on the whole century. Troubles have dates (LW-R6): a
ward turns away a trouble that starts in its years (an instant ward: in its year). A lean
spell that starts in them is turned away whole, also in a century after the ward's years
(the ward is then ``lingering`` there: brought in only where such a spell reaches its
town's market area, and only for that, even when a ``strength`` of its own still acts);
one under way at the ward's start is not turned away (``UnderWay``).

A ``size_band`` scales the town's size into its band once it has grown (towns): the band
the century's snapshot holds (``authored.Century.bands``).

Every harm turned away is a ``spared`` event: one per town and cause (the war, raid or
trouble that would have harmed it; unrest and a fall into chaos without an event have
none), naming the town as its target and the attacker, caused by that cause and by the
wards that turned it away, with one ``protect`` effect per harm. The dating stage dates it
no earlier than the end of its cause and the start of its wards. A drought or cold spell
that lasts into later centuries is turned away once in each.
"""

import math
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, replace

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ids import Identity, event_identity, key_number
from map_maker.history.domain.record import (
    Effect,
    EntityKind,
    Event,
    EventKind,
    Lever,
    Origin,
    Participant,
)
from map_maker.history.domain.scenario import HARMS, AuthoredEvent
from map_maker.history.domain.state import CENTURY_YEARS
from map_maker.history.pipeline import town_records as rows
from map_maker.history.pipeline.markets import TradeGround, markets
from map_maker.history.pipeline.troubles import LIFT_YEARS, Trouble

type B = NDArray[np.bool_]
type I64 = NDArray[np.int64]
type F64 = NDArray[np.float64]

STAGE = "history.wards"
ALGORITHM = "wards@4"


RAID, SACK, CONQUEST, UNREST = "raid", "sack", "conquest", "unrest"
TROUBLES: Mapping[EventKind, str] = {
    EventKind.PESTILENCE: "pestilence", EventKind.DROUGHT: "drought",
    EventKind.COLD_SPELL: "cold_spell",
}
"""The harm each kind of trouble is."""


class WardError(ValueError):
    """Wards that cannot hold together: the build stops."""


@dataclass(frozen=True)
class Turned:
    """A harm a ward turned away from a town: the town, the harm, the event that would
    have caused it (None for unrest), the kingdom that brought it, if any, and the wards
    that turned it away (a trouble's: those whose years hold its start; empty: the
    century's wards of the town against the harm)."""

    town: Identity
    harm: str
    cause: Identity | None
    attacker: Identity | None = None
    by: tuple[Identity, ...] = ()


@dataclass(frozen=True)
class UnderWay:
    """A lean spell under way at a ward's start, which the ward does not turn away: the
    town, the harm, the spell and the ward."""

    town: Identity
    harm: str
    cause: Identity
    ward: Identity


@dataclass(frozen=True)
class Ward:
    """One ward's lever on a town: its event, its years (from ``begin`` until ``end``, in
    years from the start of the history), the harms it turns away and its band (None where
    it sets none). A ``lingering`` ward's years do not touch the century: it is there for a
    lean spell that started in them."""

    event: Identity
    begin: float
    end: float
    town: Identity
    harms: frozenset[str] = frozenset()
    least: float | None = None
    most: float | None = None
    lingering: bool = False

    @property
    def start(self) -> int:
        """The year it starts."""
        return math.floor(self.begin)

    def holds(self, when: float) -> bool:
        """Whether its years hold the time ``when``; an instant ward holds its year."""
        return holds(self.begin, self.end, when)


def holds(begin: float, end: float, when: float) -> bool:
    """Whether the years of a ward from ``begin`` until ``end`` hold the time ``when``; an
    instant ward (``end`` at ``begin``) holds its year."""
    if end > begin:
        return begin <= when < end
    return math.floor(when) == math.floor(begin)


def after(begin: float, end: float) -> float:
    """The time a ward's years end: ``end``, or the start of the year after an instant's."""
    return end if end > begin else math.floor(begin) + 1.0


def _ward(event: AuthoredEvent, effect_number: int, begin: float, end: float,
          lingering: bool) -> Ward:
    effect = event.effects[effect_number]
    town = effect.target
    assert isinstance(town, Identity)
    if effect.lever is Lever.PROTECT:
        harms = effect.numbers["harms"]
        assert isinstance(harms, tuple)
        return Ward(event.id, begin, end, town, frozenset(str(h) for h in harms),
                    lingering=lingering)
    least, most = effect.numbers["least"], effect.numbers["most"]
    assert isinstance(least, int | float) and isinstance(most, int | float)
    return Ward(event.id, begin, end, town, least=float(least), most=float(most),
                lingering=lingering)


@dataclass(frozen=True, eq=False)
class Wards:
    """The wards of one century."""

    wards: tuple[Ward, ...]

    @classmethod
    def of(cls, year: int, events: Iterable[tuple[AuthoredEvent, float, float]]) -> Wards:
        """The ``protect`` and ``size_band`` effects of the century ``year``'s ``events``,
        each with its years (from, until). Bands of one town that do not meet were refused
        with the scenario (``authored.check``)."""
        first = year - CENTURY_YEARS + 1
        return cls(tuple(_ward(event, n, begin, end, end <= first and begin < first)
                         for event, begin, end in events
                         for n, effect in enumerate(event.effects)
                         if effect.lever in (Lever.PROTECT, Lever.SIZE_BAND)))

    def __bool__(self) -> bool:
        return bool(self.wards)

    def towns(self, harm: str) -> frozenset[Identity]:
        """The towns a ward of the century spares ``harm`` on the whole century (raids,
        sacks, conquest and unrest)."""
        return frozenset(w.town for w in self.wards if harm in w.harms and not w.lingering)

    def towns_at(self, harm: str, when: float) -> frozenset[Identity]:
        """The towns a ward spares a trouble of ``harm`` that starts at ``when``."""
        return frozenset(w.town for w in self.wards if harm in w.harms and w.holds(when))

    def spares(self, harm: str, town_ids: Sequence[Identity]) -> B | None:
        """Per town of ``town_ids``, whether a ward spares it ``harm``; None when no ward
        of the century does."""
        towns = self.towns(harm)
        if not towns:
            return None
        return np.array([t in towns for t in town_ids], dtype=bool)

    @property
    def troubles(self) -> frozenset[str]:
        """The harms of troubles the century's wards turn away."""
        return frozenset(h for w in self.wards for h in w.harms if h in TROUBLES.values())

    def by(self, town: Identity, harm: str) -> list[Ward]:
        """The wards of the century that turn ``harm`` away from ``town`` on the whole
        century."""
        return [w for w in self.wards
                if w.town == town and harm in w.harms and not w.lingering]

    def turned_by(self, turned: Turned) -> list[Ward]:
        """The wards that turned ``turned`` away."""
        if not turned.by:
            return self.by(turned.town, turned.harm)
        return [w for w in self.wards if w.event in turned.by and w.town == turned.town
                and turned.harm in w.harms]


# -- sizes ----------------------------------------------------------------------------------------


@dataclass(frozen=True, eq=False)
class Held:
    """Sizes held in their bands: the town's trade, court and size after, and its size
    before."""

    trade: F64
    court: F64
    size: F64
    was: F64


def hold(trade: F64, court: F64, size: F64, band: tuple[F64, F64]) -> Held:
    """Scale every banded town's size (trade, court and garrison alike) into its band; a
    town of no size takes the least of its band as trade."""
    least, most = band
    banded = np.flatnonzero((least > 0) | np.isfinite(most))
    trade, court, out = trade.copy(), court.copy(), size.copy()
    was = size[banded]
    target = np.clip(was, least[banded], most[banded])
    scale = np.where(was > 0, target / np.where(was > 0, was, 1.0), 0.0)
    trade[banded] = trade[banded] * scale + np.where(was > 0, 0.0, target)
    court[banded] = court[banded] * scale
    out[banded] = target
    return Held(trade, court, out, size)


# -- troubles -------------------------------------------------------------------------------------


def market_areas(ground: TradeGround, nodes: I64, keys: NDArray[np.uint64],
                 wanted: Iterable[Identity]) -> dict[Identity, I64]:
    """The market area (the nodes whose nearest town on foot it is) of each town of
    ``wanted`` among the towns at ``nodes`` with the identity key numbers ``keys``; a town
    not among them has none."""
    index = {int(k): t for t, k in enumerate(keys.tolist())}
    found = {town: index[key_number(town)] for town in wanted if key_number(town) in index}
    if not found:
        return {}
    owner = markets(ground, nodes, np.zeros(ground.size)).owner
    return {town: np.flatnonzero(owner == t).astype(np.int64) for town, t in found.items()}


def spare_troubles(troubles: Sequence[Trouble], wards: Wards, areas: Mapping[Identity, I64],
                   year: int
                   ) -> tuple[tuple[Trouble, ...], tuple[Turned, ...], tuple[UnderWay, ...]]:
    """``troubles`` without the places of the market areas ``areas`` of the towns whose
    wards turn them away (those whose years hold the trouble's start, the year the record
    dates it by); the harms turned
    away from each town by the troubles that act in the century ``year``; and the lean
    spells under way at the start of a ward of the century, which it leaves."""
    out: list[Trouble] = []
    turned: list[Turned] = []
    under: list[UnderWay] = []
    for trouble in troubles:
        harm = TROUBLES[trouble.kind]
        towns = sorted({w.town for w in wards.wards if harm in w.harms and w.town in areas},
                       key=str)
        keep = np.ones(len(trouble.nodes), dtype=bool)
        acts = trouble.acts(year - CENTURY_YEARS, year)
        for town in towns:
            inside = np.isin(trouble.nodes, areas[town])
            mine = [w for w in wards.wards if w.town == town and harm in w.harms]
            holding = sorted({w.event for w in mine if w.holds(float(trouble.year))}, key=str)
            if holding:
                if inside.any() and acts:
                    turned.append(Turned(town, harm, trouble.id, by=tuple(holding)))
                keep &= ~inside
            elif trouble.lean and inside.any() and acts:
                under += (UnderWay(town, harm, trouble.id, w.event) for w in mine
                          if not w.lingering
                          and trouble.year < w.begin < trouble.end + LIFT_YEARS)
        out.append(trouble if keep.all() else replace(
            trouble, nodes=trouble.nodes[keep], cut=trouble.cut[keep]))
    return tuple(out), tuple(turned), tuple(dict.fromkeys(under))


def unreached(reached: Sequence[tuple[Identity, float]], spared: frozenset[Identity]
              ) -> tuple[tuple[Identity, float], ...]:
    """The towns a pestilence reached, without those a ward spared it
    (``Wards.towns_at`` its start)."""
    return tuple((town, share) for town, share in reached if town not in spared)


# -- rows -----------------------------------------------------------------------------------------


def _clamp(year: int, drawn: int) -> int:
    return min(max(drawn, year - CENTURY_YEARS + 1), year)


def spared(year: int, turned: Iterable[Turned], wards: Wards, nodes: Mapping[Identity, int],
           lon: F64, lat: F64) -> tuple[tuple[Event, ...], dict[Identity, int]]:
    """The ``spared`` events of the century ending in ``year``, one per town and cause,
    and the year each that has a cause takes at the earliest (the start of its wards, held
    in the century). ``nodes`` holds the node of every town of the century."""
    groups: dict[tuple[Identity, Identity | None], list[Turned]] = {}
    for t in turned:
        groups.setdefault((t.town, t.cause), []).append(t)
    events: list[Event] = []
    fixed: dict[Identity, int] = {}
    for (town, cause), found in sorted(groups.items(), key=lambda g: (str(g[0][0]),
                                                                       str(g[0][1]))):
        harms = sorted({t.harm for t in found}, key=HARMS.index)
        by = sorted({w.event: w.start for t in found for w in wards.turned_by(t)}.items(),
                    key=lambda pair: str(pair[0]))
        if not by:
            raise WardError(f"{town} was spared {harms} by no ward.")
        node = nodes[town]
        where = rows.place_of(float(lon[node]), float(lat[node]))
        assert where.cell is not None
        attackers = list(dict.fromkeys(t.attacker for t in found if t.attacker is not None))
        who = (Participant(town, "target"),
               *(Participant(a, "attacker") for a in attackers if a.kind == EntityKind.KINGDOM))
        identity = event_identity(EventKind.SPARED, year, where.cell,
                                  town if cause is None else cause)
        causes = (*(() if cause is None else (cause,)), *(event for event, _ in by))
        effects = tuple(Effect(Lever.PROTECT, town, {"harms": harm}) for harm in harms)
        events.append(Event(
            identity, EventKind.SPARED, StandardDate(year, None, Precision.CENTURY), None,
            where, who, causes, None, effects, Origin.GENERATED, 0.0, 0.0))
        if cause is not None:
            fixed[identity] = _clamp(year, max(start for _, start in by))
    return tuple(events), fixed
