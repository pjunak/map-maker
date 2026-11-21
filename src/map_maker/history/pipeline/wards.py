# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false
"""Wards (LW-E2, ADR-0162): a town spared listed harms, and held in a size band, for the
years of an authored event.

A ward is an authored event with the ``protect`` lever (a list of harms) or the
``size_band`` lever (``least`` and ``most`` people) on a town named by its identity. Like
every authored event it acts in every century its years touch. The rules that harm a town
ask which towns a ward spares, leave those alone and say what they turned away
(``Turned``):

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

A ``size_band`` scales the town's size into its band once it has grown (towns).

Every harm turned away is a ``spared`` event: one per town and cause (the war, raid or
trouble that would have harmed it; unrest and a fall into chaos without an event have
none), naming the town as its target and the attacker, caused by that cause and by the
wards that turned it away, with one ``protect`` effect per harm. The dating stage dates it
no earlier than the end of its cause and the start of its wards. A drought or cold spell
that lasts into later centuries is turned away once in each.
"""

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
from map_maker.history.pipeline.troubles import Trouble

type B = NDArray[np.bool_]
type I64 = NDArray[np.int64]
type F64 = NDArray[np.float64]

STAGE = "history.wards"
ALGORITHM = "wards@1"

SPARED_IMPORTANCE = 0.3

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
    have caused it (None for unrest) and the kingdom that brought it, if any."""

    town: Identity
    harm: str
    cause: Identity | None
    attacker: Identity | None = None


@dataclass(frozen=True)
class Ward:
    """One ward's lever on a town: its event and the year it starts, the harms it turns
    away and its band (None where it sets none)."""

    event: Identity
    start: int
    town: Identity
    harms: frozenset[str] = frozenset()
    least: float | None = None
    most: float | None = None


def _ward(event: AuthoredEvent, effect_number: int) -> Ward:
    effect = event.effects[effect_number]
    town = effect.target
    assert isinstance(town, Identity)
    if effect.lever is Lever.PROTECT:
        harms = effect.numbers["harms"]
        assert isinstance(harms, tuple)
        return Ward(event.id, event.start.year, town, frozenset(str(h) for h in harms))
    least, most = effect.numbers["least"], effect.numbers["most"]
    assert isinstance(least, int | float) and isinstance(most, int | float)
    return Ward(event.id, event.start.year, town, least=float(least), most=float(most))


@dataclass(frozen=True, eq=False)
class Wards:
    """The wards of one century."""

    wards: tuple[Ward, ...]

    @classmethod
    def of(cls, events: Iterable[AuthoredEvent]) -> Wards:
        """The ``protect`` and ``size_band`` effects of the century's active ``events``."""
        found = tuple(_ward(event, n) for event in events
                      for n, effect in enumerate(event.effects)
                      if effect.lever in (Lever.PROTECT, Lever.SIZE_BAND))
        out = cls(found)
        for town in sorted({w.town for w in found}, key=str):
            least, most = out.band_of(town)
            if least > most:
                raise WardError(f"The size bands of {town} in one century do not meet: at "
                                f"least {least:g} and at most {most:g} people.")
        return out

    def __bool__(self) -> bool:
        return bool(self.wards)

    def towns(self, harm: str) -> frozenset[Identity]:
        return frozenset(w.town for w in self.wards if harm in w.harms)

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

    def band_of(self, town: Identity) -> tuple[float, float]:
        """The band of a town: the greatest least and the smallest most of its wards."""
        least = max((w.least for w in self.wards if w.town == town and w.least is not None),
                    default=0.0)
        most = min((w.most for w in self.wards if w.town == town and w.most is not None),
                   default=float("inf"))
        return least, most

    def band(self, town_ids: Sequence[Identity]) -> tuple[F64, F64] | None:
        """The least and most people of every town of ``town_ids`` (0 and infinity where no
        band holds); None when no ward of the century sets a band."""
        banded = {w.town for w in self.wards if w.least is not None}
        if not banded:
            return None
        least = np.zeros(len(town_ids))
        most = np.full(len(town_ids), np.inf)
        for t, town in enumerate(town_ids):
            if town in banded:
                least[t], most[t] = self.band_of(town)
        return least, most

    def by(self, town: Identity, harm: str) -> list[Ward]:
        """The wards that turn ``harm`` away from ``town``."""
        return [w for w in self.wards if w.town == town and harm in w.harms]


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
                   year: int) -> tuple[tuple[Trouble, ...], tuple[Turned, ...]]:
    """``troubles`` without the places of the market areas ``areas`` of the towns whose
    wards turn their kind away, and the harms turned away from each town by the troubles
    that act in the century ``year``."""
    out: list[Trouble] = []
    turned: list[Turned] = []
    for trouble in troubles:
        harm = TROUBLES[trouble.kind]
        towns = sorted((t for t in wards.towns(harm) if t in areas), key=str)
        if not towns:
            out.append(trouble)
            continue
        keep = np.ones(len(trouble.nodes), dtype=bool)
        for town in towns:
            inside = np.isin(trouble.nodes, areas[town])
            if inside.any() and trouble.acts(year - CENTURY_YEARS, year):
                turned.append(Turned(town, harm, trouble.id))
            keep &= ~inside
        out.append(trouble if keep.all() else replace(
            trouble, nodes=trouble.nodes[keep], cut=trouble.cut[keep]))
    return tuple(out), tuple(turned)


def unreached(reached: Sequence[tuple[Identity, float]], spared: frozenset[Identity]
              ) -> tuple[tuple[Identity, float], ...]:
    """The towns a pestilence reached, without those a ward spared it."""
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
        by = sorted({w.event: w.start for h in harms for w in wards.by(town, h)}.items(),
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
            where, who, causes, None, effects, Origin.GENERATED, SPARED_IMPORTANCE, 0.0))
        if cause is not None:
            fixed[identity] = _clamp(year, max(start for _, start in by))
    return tuple(events), fixed
