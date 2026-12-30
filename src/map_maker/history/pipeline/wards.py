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
in every century its years touch, on the whole century. Troubles have dates: a ward turns
away a pestilence that starts on a day it holds (``levers.event_days``). A lean spell
loses the days wards hold (LW-R8): one under way stops on a ward's first day and bites
again after its last (``Trouble.turned``).

A ``size_band`` scales the town's size into its band once it has grown (towns): the band
the century's snapshot holds (``authored.Century.bands``).

Every harm turned away is a ``spared`` event: one per town and cause (the war, raid or
trouble that would have harmed it; unrest and a fall into chaos without an event have
none), naming the town as its target and the attacker, caused by that cause and by the
wards that turned it away, with one ``protect`` effect per harm. The dating stage dates it
no earlier than the end of its cause and the start of its wards. A trouble's is dated on
the first day a ward turned it away, in the century that holds that day: a lean spell has
one for a town, however many wards and centuries it meets.
"""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, replace

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain.dates import Precision, StandardDate, date_of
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
ALGORITHM = "wards@6"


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
    that turned it away in the century (empty: all its wards of the town against the
    harm). ``day`` is the first day a ward turned a trouble away, which for a lean spell
    may lie in an earlier century."""

    town: Identity
    harm: str
    cause: Identity | None
    attacker: Identity | None = None
    by: tuple[Identity, ...] = ()
    day: int | None = None


@dataclass(frozen=True)
class Ward:
    """One ward's lever on a town: its event, the days it holds (from ``begin`` until
    ``end``, the first day it no longer holds), the harms it turns away and its band (None
    where it sets none)."""

    event: Identity
    begin: int
    end: int
    town: Identity
    harms: frozenset[str] = frozenset()
    least: float | None = None
    most: float | None = None

    def holds(self, day: int) -> bool:
        return self.begin <= day < self.end


def _ward(event: AuthoredEvent, effect_number: int, begin: int, end: int) -> Ward:
    effect = event.effects[effect_number]
    town = effect.target
    assert isinstance(town, Identity)
    if effect.lever is Lever.PROTECT:
        harms = effect.numbers["harms"]
        assert isinstance(harms, tuple)
        return Ward(event.id, begin, end, town, frozenset(str(h) for h in harms))
    least, most = effect.numbers["least"], effect.numbers["most"]
    assert isinstance(least, int | float) and isinstance(most, int | float)
    return Ward(event.id, begin, end, town, least=float(least), most=float(most))


@dataclass(frozen=True, eq=False)
class Wards:
    """The wards of one century, or of a scenario, in standard years of ``days`` days."""

    wards: tuple[Ward, ...]
    days: int = 360

    @classmethod
    def of(cls, events: Iterable[tuple[AuthoredEvent, int, int]], days: int) -> Wards:
        """The ``protect`` and ``size_band`` effects of ``events``, each with the days it
        holds (from, until). Bands of one town that do not meet were refused with the
        scenario (``authored.check``)."""
        return cls(tuple(_ward(event, n, begin, end) for event, begin, end in events
                         for n, effect in enumerate(event.effects)
                         if effect.lever in (Lever.PROTECT, Lever.SIZE_BAND)), days)

    def __bool__(self) -> bool:
        return bool(self.wards)

    def towns(self, harm: str) -> frozenset[Identity]:
        """The towns a ward of the century spares ``harm`` on the whole century (raids,
        sacks, conquest and unrest)."""
        return frozenset(w.town for w in self.wards if harm in w.harms)

    def towns_at(self, harm: str, day: int) -> frozenset[Identity]:
        """The towns a ward spares a trouble of ``harm`` that starts on ``day``."""
        return frozenset(w.town for w in self.wards if harm in w.harms and w.holds(day))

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
        return [w for w in self.wards if w.town == town and harm in w.harms]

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


@dataclass(frozen=True, eq=False)
class MarketArea:
    """The nodes whose nearest town on foot a town is at a century's start, and the year of
    the century it was founded in: it had a market area in every century after that."""

    nodes: I64
    founded: int


def market_areas(ground: TradeGround, nodes: I64, keys: NDArray[np.uint64],
                 founded: NDArray[np.integer], wanted: Iterable[Identity]
                 ) -> dict[Identity, MarketArea]:
    """The market area of each town of ``wanted`` among the towns at ``nodes`` with the
    identity key numbers ``keys``; a town not among them has none."""
    index = {int(k): t for t, k in enumerate(keys.tolist())}
    found = {town: index[key_number(town)] for town in wanted if key_number(town) in index}
    if not found:
        return {}
    owner = markets(ground, nodes, np.zeros(ground.size)).owner
    return {town: MarketArea(np.flatnonzero(owner == t).astype(np.int64), int(founded[t]))
            for town, t in found.items()}


def _merged(spans: Iterable[tuple[int, int]]) -> tuple[tuple[int, int], ...]:
    """Spans of days (from, until) in order, those that meet as one and empty ones left
    out."""
    out: list[tuple[int, int]] = []
    for begin, end in sorted(span for span in spans if span[0] < span[1]):
        if out and begin <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], end))
        else:
            out.append((begin, end))
    return tuple(out)


def spare_troubles(troubles: Sequence[Trouble], wards: Wards,
                   areas: Mapping[Identity, MarketArea], year: int
                   ) -> tuple[tuple[Trouble, ...], tuple[Turned, ...]]:
    """``troubles`` as the people step of the century ``year`` meets them, and what was
    turned away from each town in it. ``wards`` are the scenario's, of any century, and
    ``areas`` the market areas of the towns the century's wards name.

    A pestilence loses its places in the market area of a town a ward holds on its first
    day. A lean spell is parted there: those places make a spell of their own, which the
    days wards hold are taken out of."""
    days = wards.days
    first, after = (year - CENTURY_YEARS + 1) * days, (year + 1) * days
    out: list[Trouble] = []
    turned: list[Turned] = []
    for trouble in troubles:
        harm = TROUBLES[trouble.kind]
        begin, end = trouble.days(days)
        keep = np.ones(len(trouble.nodes), dtype=bool)
        parted: list[Trouble] = []
        for town, area in sorted(areas.items(), key=lambda item: str(item[0])):
            inside = np.isin(trouble.nodes, area.nodes)
            since = max(begin, (area.founded + 1) * days)
            mine = [w for w in wards.wards if w.town == town and harm in w.harms]
            now = {w.event for w in mine
                   if max(w.begin, since, first) < min(w.end, end, after)}
            if not (now and inside.any()):
                continue
            away = _merged((max(w.begin, since), min(w.end, end)) for w in mine)
            turned.append(Turned(town, harm, trouble.id, by=tuple(sorted(now, key=str)),
                                 day=away[0][0]))
            keep &= ~inside
            if trouble.lean:
                parted.append(replace(trouble, nodes=trouble.nodes[inside],
                                      cut=trouble.cut[inside], turned=away))
        out.append(trouble if keep.all() else replace(
            trouble, nodes=trouble.nodes[keep], cut=trouble.cut[keep]))
        out += parted
    return tuple(out), tuple(turned)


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
    and the year each that has a cause and no day takes at the earliest (the start of its
    wards, held in the century). A lean spell first turned away in an earlier century has
    its row there. ``nodes`` holds the node of every town of the century."""
    first = (year - CENTURY_YEARS + 1) * wards.days
    groups: dict[tuple[Identity, Identity | None], list[Turned]] = {}
    for t in turned:
        groups.setdefault((t.town, t.cause), []).append(t)
    events: list[Event] = []
    fixed: dict[Identity, int] = {}
    for (town, cause), found in sorted(groups.items(), key=lambda g: (str(g[0][0]),
                                                                       str(g[0][1]))):
        day = found[0].day  # a trouble is one harm to a town
        if day is not None and day < first:
            continue
        harms = sorted({t.harm for t in found}, key=HARMS.index)
        by = sorted({w.event: w.begin for t in found for w in wards.turned_by(t)
                     if day is None or w.holds(day)}.items(), key=lambda pair: str(pair[0]))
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
            identity, EventKind.SPARED,
            StandardDate(year, None, Precision.CENTURY) if day is None
            else date_of(day, wards.days),
            None, where, who, causes, None, effects, Origin.GENERATED, 0.0, 0.0))
        if cause is not None and day is None:
            fixed[identity] = _clamp(year, max(begin for _, begin in by) // wards.days)
    return tuple(events), fixed
