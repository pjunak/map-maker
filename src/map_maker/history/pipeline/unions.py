"""Unions: kingdoms merged into one that lasts while its house stands (LW-B7).

Ported from the research prototype (``unions.py``), after the reports on
[kingdoms that merge](../../../../docs/research/2026-11-13-kingdoms-that-merge.md) and
[annexation with a reach](../../../../docs/research/2026-11-14-annexation-with-a-reach.md):

- **Merge.** Kingdoms are settled from each century's people as before; then every
  union makes one kingdom of every settled kingdom whose heart lies in its land, the
  land its kingdom held a century ago. The kingdom at the union's place is its head,
  else the most populous member; the merged kingdom goes on from the kingdom that held
  the union's place a century ago (``lineage.Merged``), keeps that court and house. A
  far province may rise against the merge (``risings.provinces``).
- **Break.** A union lasts while the house that rules it stands. When that house falls
  the union breaks up with the chance ``UNION_BREAKS``, and the kingdoms of its land are
  settled again as any others.
- **Absorb.** A client held ``ANNEX`` centuries by one crown whose heart lies within
  ``ANNEX_KM`` of the crown's is absorbed into the crown's union (begun for the purpose
  if the crown heads none), with the chance ``ANNEX_P``; with ``ANNEX_FREE`` never one
  whose heart lies in land disposed to division. A kingdom whose union broke up this
  century absorbs nobody. An absorbed client is merged in the next century.

A union's land is the land of a set of the century's kingdoms, so the snapshot keeps
those kingdoms (``union_land``), each with the century of the ``absorbed`` event that
brought it in, and the next century reads their land from the snapshot's kingdom of
each place. Rows are written undated with the century and their causes; draws are
hashes of a kingdom's heart, the year and the rule's salt.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain import chance
from map_maker.history.domain.ids import Identity, event_identity
from map_maker.history.domain.overrides import Local
from map_maker.history.domain.record import Effect, Event, EventKind, Lever
from map_maker.history.domain.settings import Settings
from map_maker.history.domain.state import KINGDOM, Column, Snapshot
from map_maker.history.pipeline import risings
from map_maker.history.pipeline import town_records as rows
from map_maker.history.pipeline.draws import Draws
from map_maker.history.pipeline.lineage import Merged
from map_maker.history.pipeline.risings import ProvinceRising, Units, km_between, place_at

type B = NDArray[np.bool_]
type I32 = NDArray[np.int32]
type I64 = NDArray[np.int64]
type F64 = NDArray[np.float64]

STAGE = "history.unions"
ALGORITHM = "unions@3"

BREAKS = chance.salt("history.unions.breaks")  # a union breaks up when its house falls
ABSORB = chance.salt("history.unions.absorb")  # a client held long enough is absorbed

IMPORTANCE = 0.0  # the knowledge tables (LW-G1) raise it

# One row per union: the place it is known by, the year it began and its kingdom in the
# century of the snapshot.
UNION_TABLE = "union"
UNION_PLACE = Column(UNION_TABLE, "place", np.dtype(np.int64))
UNION_SINCE = Column(UNION_TABLE, "since", np.dtype(np.int32))
UNION_KINGDOM = Column(UNION_TABLE, "kingdom", np.dtype(np.int64))
# One row per kingdom of the snapshot's century whose land a union holds, with the
# century of the ``absorbed`` event that brought it in (0: the union's own kingdom). A
# century without kingdoms carries the table, so that century is not always the last.
LAND_TABLE = "union_land"
LAND_UNION = Column(LAND_TABLE, "union", np.dtype(np.int64))
LAND_KINGDOM = Column(LAND_TABLE, "kingdom", np.dtype(np.int64))
LAND_ABSORBED = Column(LAND_TABLE, "absorbed", np.dtype(np.int32))
# Centuries each kingdom has been held by its crown (0: a crown).
HELD = Column(KINGDOM, "held", np.dtype(np.int32))


@dataclass(frozen=True, eq=False)
class UnionTable:
    """The unions: the place each is known by, the year it began, its kingdom (-1 none)
    and the kingdoms whose land it holds, as pairs (union row, kingdom) with the century
    each was absorbed in (0: the union's own kingdom)."""

    place: I64
    since: I32
    kingdom: I64
    land_union: I64
    land_kingdom: I64
    land_absorbed: I32

    def __post_init__(self) -> None:
        if not len(self.place) == len(self.since) == len(self.kingdom):
            raise ValueError("A union has a place, a year and a kingdom.")
        if not len(self.land_union) == len(self.land_kingdom) == len(self.land_absorbed):
            raise ValueError("A union's land is given as pairs of union and kingdom, each "
                             "with the century it was absorbed in.")
        if len(self.land_union) and not 0 <= int(self.land_union.min()) <= int(
                self.land_union.max()) < len(self.place):
            raise ValueError("The land of a union names a union that does not exist.")

    @classmethod
    def none(cls) -> UnionTable:
        empty = np.zeros(0, dtype=np.int64)
        return cls(empty, np.zeros(0, dtype=np.int32), empty, empty, empty,
                   np.zeros(0, dtype=np.int32))

    @classmethod
    def of(cls, snapshot: Snapshot) -> UnionTable:
        """The unions of ``snapshot``; none before the first union."""
        if not snapshot.has(UNION_PLACE):
            return cls.none()
        return cls(snapshot[UNION_PLACE], snapshot[UNION_SINCE], snapshot[UNION_KINGDOM],
                   snapshot[LAND_UNION], snapshot[LAND_KINGDOM], snapshot[LAND_ABSORBED])

    @property
    def count(self) -> int:
        return len(self.place)

    def holds(self, row: int) -> I64:
        """The kingdoms whose land the union ``row`` holds."""
        return self.land_kingdom[self.land_union == row]

    def columns(self) -> dict[Column[Any], NDArray[Any]]:
        return {
            UNION_PLACE: self.place.astype(np.int64), UNION_SINCE: self.since.astype(np.int32),
            UNION_KINGDOM: self.kingdom.astype(np.int64),
            LAND_UNION: self.land_union.astype(np.int64),
            LAND_KINGDOM: self.land_kingdom.astype(np.int64),
            LAND_ABSORBED: self.land_absorbed.astype(np.int32),
        }


# -- merge -------------------------------------------------------------------------------


@dataclass(frozen=True, eq=False)
class Merger:
    """The century's kingdoms once unions merged them: the kingdom of each place (-1
    nobody's), the hearts, the settled kingdom each merged kingdom is (``kept``), the
    merged kingdom each settled kingdom became part of (``into``), the unions with
    their kingdom this century (-1: no heart of the century lies in their land), what
    ``lineage`` and ``falls`` are told (None: nothing merged), the provinces that rose,
    and for each merged union (as ``merged`` lists them) the authored event that set it
    this century, if one did."""

    own: I64
    hearts: I64
    kept: I64
    into: I64
    unions: UnionTable
    merged: Merged | None
    provinces: tuple[ProvinceRising, ...]
    pinned_by: tuple[Identity | None, ...] = ()


@dataclass(frozen=True, eq=False)
class Pin:
    """A union set by hand (LW-E1) in a century of its years: the node of its place, the
    year it began, the land of its circle (per node), the year its years end, whether it
    ends with them (else it lasts while its house stands) and its event. While set it
    takes every kingdom with its heart in the circle by arms, and no province of it rises
    by the distance from its court."""

    place: int
    since: int
    circle: B
    until: float
    ends: bool
    event: Identity

    def holds(self, unions: UnionTable, row: int) -> bool:
        return int(unions.place[row]) == self.place and int(unions.since[row]) == self.since


def _pinned(pins: Sequence[Pin], unions: UnionTable, row: int) -> Pin | None:
    return next((pin for pin in pins if pin.holds(unions, row)), None)


def with_pins(unions: UnionTable, pins: Sequence[Pin]) -> UnionTable:
    """The unions with a row for every pin that has none yet, after the others."""
    new = [pin for pin in pins
           if not any(pin.holds(unions, row) for row in range(unions.count))]
    if not new:
        return unions
    return UnionTable(
        np.concatenate([unions.place, np.array([p.place for p in new], dtype=np.int64)]),
        np.concatenate([unions.since, np.array([p.since for p in new], dtype=np.int32)]),
        np.concatenate([unions.kingdom, np.full(len(new), -1, dtype=np.int64)]),
        unions.land_union, unions.land_kingdom, unions.land_absorbed,
    )


def merge(
    year: int, settings: Settings, draws: Draws, unions: UnionTable, own: I64, hearts: I64,
    people: F64, *, previous_own: I64 | None, courts_before: I64 | None, unit: Units,
    radius_km: float, pins: Sequence[Pin] = (), steer: risings.Steer | None = None,
) -> Merger:
    """Every union made one kingdom of the kingdoms settled in the century ``year``
    (``own``, ``hearts``). ``previous_own`` is the kingdom of each place a century ago,
    which gives each union's land, and ``courts_before`` the courts then (nodes, -1
    none): a province rises against its union's court, else against the head's heart.
    Unions take their members in their order, unions set by hand (``pins``, which begin
    a row when they have none) first; a kingdom belongs to one union at most. ``steer``
    holds what authored entries set for the provinces' risings."""
    count = len(hearts)
    unions = with_pins(unions, pins)
    if unions.count and previous_own is None and not pins:
        raise ValueError("Unions hold land of a century before, which is not given.")
    ruled = own >= 0
    power = np.bincount(own[ruled], weights=people[ruled], minlength=count)
    old_of_heart = (np.full(count, -1, dtype=np.int64) if previous_own is None
                    else previous_own[hearts])
    into = np.arange(count)
    taken = np.zeros(count, dtype=bool)
    kingdom = np.full(unions.count, -1, dtype=np.int64)
    heads: list[tuple[int, int]] = []
    rose: list[tuple[int, int, bool]] = []  # (settled kingdom, head, won)
    by_pin = {row: pin for row in range(unions.count)
              if (pin := _pinned(pins, unions, row)) is not None}
    order = [*by_pin, *(row for row in range(unions.count) if row not in by_pin)]
    for i in order:
        pin = by_pin.get(i)
        inside = np.isin(old_of_heart, unions.holds(i))
        if pin is not None:
            inside |= pin.circle[hearts]
        place = int(unions.place[i])
        head = int(own[place])
        if head >= 0:
            inside[head] = True
        members = np.flatnonzero(inside & ~taken)
        if len(members) == 0:
            continue
        if head < 0 or taken[head]:
            head = int(members[np.argmax(power[members])])
        before = int(unions.kingdom[i])
        court = -1
        if courts_before is not None and 0 <= before < len(courts_before):
            court = int(courts_before[before])
        if court < 0:
            court = int(hearts[head])
        held = steer if pin is None else risings.Steer(
            None if steer is None else steer.local, {} if steer is None else steer.odds,
            {} if steer is None else steer.forced, pinned=True)
        risen = risings.provinces(year, settings, draws, members, head, hearts, court, unit,
                                  radius_km, held)
        rose += [(y, head, won) for y, won in risen]
        gone = [y for y, won in risen if won]
        if gone:
            taken[gone] = True  # it stands alone this century
            members = members[~np.isin(members, gone)]
        into[members] = head
        taken[members] = True
        heads.append((i, head))
    heads.sort()
    if not heads:
        identity = np.arange(count, dtype=np.int64)
        return Merger(own.copy(), hearts.copy(), identity, identity.copy(),
                      _with_kingdoms(unions, kingdom), None, ())
    kept = np.flatnonzero(into == np.arange(count))
    index = np.full(count, -1, dtype=np.int64)
    index[kept] = np.arange(len(kept))
    relabel = index[into]
    merged_own = np.where(ruled, relabel[np.maximum(own, 0)], -1)
    for i, head in heads:
        kingdom[i] = index[head]
    founders: list[int] = []
    for i, head in heads:
        founder = int(previous_own[int(unions.place[i])]) if previous_own is not None else -1
        if founder < 0 and i in by_pin and previous_own is not None:
            # A union set by hand whose place was nobody's goes on from the kingdom that
            # held its head's heart.
            founder = int(previous_own[int(hearts[head])])
        founders.append(founder)
    merged = Merged(
        np.array([index[head] for _, head in heads], dtype=np.int64),
        np.array(founders, dtype=np.int64),
        np.array([i in by_pin for i, _ in heads], dtype=bool),
    )
    provinces = tuple(
        ProvinceRising(
            seat=int(hearts[y]), settled=y, crown=int(index[head]),
            kingdom=int(index[y]) if won else -1, won=won, people=float(power[y]),
            land=np.flatnonzero(own == y).astype(np.int64),
        ) for y, head, won in rose
    )
    return Merger(merged_own, hearts[kept], kept.astype(np.int64), relabel.astype(np.int64),
                  _with_kingdoms(unions, kingdom), merged, provinces,
                  tuple(by_pin[i].event if i in by_pin else None for i, _ in heads))


def _with_kingdoms(unions: UnionTable, kingdom: I64) -> UnionTable:
    return UnionTable(unions.place, unions.since, kingdom, unions.land_union,
                      unions.land_kingdom, unions.land_absorbed)


# -- after: unions break, clients are absorbed --------------------------------------------


@dataclass(frozen=True, eq=False)
class After:
    """The unions at the end of the century with the land they hold, how long each
    kingdom has been held by its crown, the unions that broke up (row of the merged
    unions, kingdom), the clients absorbed (client, crown) and the rows of ``unions``
    that began this century."""

    unions: UnionTable
    held: I32
    broke: tuple[tuple[int, int], ...]
    absorbed: tuple[tuple[int, int], ...]
    begun: tuple[int, ...]
    ended_by: Mapping[int, Identity] = field(default_factory=dict[int, Identity])

    def columns(self) -> dict[Column[Any], NDArray[Any]]:
        return {**self.unions.columns(), HELD: self.held.astype(np.int32)}


def after(
    year: int, settings: Settings, draws: Draws, unions: UnionTable, own: I64, hearts: I64,
    crown: I64, house_falls: I64, *, pred: I64, held_before: I32 | None,
    crown_before: I64 | None, disposed: B | None, unit: Units, radius_km: float,
    pins: Sequence[Pin] = (), local: Local | None = None,
) -> After:
    """The end of the century ``year``: unions whose house fell may break up, every
    other union holds the land of its kingdom, and clients long under one crown are
    absorbed. ``unions`` are those of the merge (their kingdom this century), ``crown``
    the final crowns of the century, ``house_falls`` the houses fallen in each kingdom,
    ``pred`` each kingdom's predecessor, ``held_before`` and ``crown_before`` last
    century's (None before the first kingdoms) and ``disposed`` the land disposed to
    division. A union set by hand (``pins``) holds while its years run past the century;
    one that ends with its years breaks up in the century they end (``ended_by`` names
    its event). ``local`` holds settings resolved per kingdom where scoped overrides set
    them (the absorbing settings by client, ``UNION_BREAKS`` by the union's kingdom)."""
    rules = settings.unions
    count = len(hearts)
    places: list[int] = []
    since: list[int] = []
    heads: list[int] = []
    land: list[list[int]] = []
    broke: list[tuple[int, int]] = []
    ended_by: dict[int, Identity] = {}
    fallen: set[int] = set()
    for i in range(unions.count):
        m = int(unions.kingdom[i])
        if m < 0:
            continue  # no heart of the century lay in its land
        pin = _pinned(pins, unions, i)
        breaks = (rules.union_breaks if local is None
                  else local.number("UNION_BREAKS", m, rules.union_breaks))
        if pin is not None and pin.until > year + 1:
            pass  # set by hand: it holds
        elif pin is not None and pin.ends:
            broke.append((i, m))
            ended_by[i] = pin.event
            fallen.add(m)
            continue
        elif house_falls[m] > 0 and float(
                draws.uniform(hearts[m:m + 1], year, BREAKS)[0]) < breaks:
            broke.append((i, m))
            fallen.add(m)
            continue
        places.append(int(unions.place[i]))
        since.append(int(unions.since[i]))
        heads.append(m)
        land.append([m])
    held = np.zeros(count, dtype=np.int64)
    absorbed: list[tuple[int, int]] = []
    begun: list[int] = []
    if rules.annex > 0 or (local is not None and local.any_above("ANNEX", 0.0)):
        held = _held(crown, pred, held_before, crown_before)
        by_head = {m: j for j, m in enumerate(heads)}
        if local is None:
            due = held >= rules.annex
        else:
            due = np.array([(least := local.number("ANNEX", y, rules.annex)) > 0
                            and held[y] >= least for y in range(count)], dtype=bool)
        for y in np.flatnonzero(due).tolist():
            free, chance_of, reach = rules.annex_free, rules.annex_p, rules.annex_km
            if local is not None:
                free = local.flag("ANNEX_FREE", y, free)
                chance_of = local.number("ANNEX_P", y, chance_of)
                reach = local.number("ANNEX_KM", y, reach)
            if free and disposed is not None and disposed[hearts[y]]:
                continue  # a people that governs itself is not absorbed
            if chance_of < 1.0 and float(
                    draws.uniform(hearts[y:y + 1], year, ABSORB)[0]) >= chance_of:
                continue
            c = int(crown[y])
            if c in fallen:
                continue
            if reach > 0 and km_between(
                    unit, int(hearts[y]), int(hearts[c]), radius_km) > reach:
                continue  # a court rules directly only what lies within its reach
            j = by_head.get(c)
            if j is None:
                j = len(heads)
                by_head[c] = j
                places.append(int(hearts[c]))
                since.append(year)
                heads.append(c)
                land.append([c])
                begun.append(j)
            land[j].append(y)
            absorbed.append((y, c))
    pairs = [(j, y) for j, members in enumerate(land) for y in members]
    table = UnionTable(
        np.array(places, dtype=np.int64), np.array(since, dtype=np.int32),
        np.array(heads, dtype=np.int64), np.array([j for j, _ in pairs], dtype=np.int64),
        np.array([y for _, y in pairs], dtype=np.int64),
        np.array([0 if y == heads[j] else year for j, y in pairs], dtype=np.int32),
    )
    return After(table, held.astype(np.int32), tuple(broke), tuple(absorbed), tuple(begun),
                 ended_by)


def _held(crown: I64, pred: I64, held_before: I32 | None, crown_before: I64 | None) -> I64:
    """Centuries each kingdom has been under its crown: one more than its predecessor's
    when that one was held by the predecessor of the same crown."""
    count = len(crown)
    if held_before is None or crown_before is None or len(held_before) == 0:
        return (crown != np.arange(count)).astype(np.int64)
    held = np.zeros(count, dtype=np.int64)
    for y in range(count):
        if crown[y] == y:
            continue
        x = int(pred[y])
        same = x >= 0 and crown_before[x] != x and pred[crown[y]] == crown_before[x]
        held[y] = (int(held_before[x]) if same else 0) + 1
    return held


def absorbed_identity(year: int, client: Identity, heart: int, unit: Units) -> Identity:
    """The identity of the ``absorbed`` event of the century ``year`` that brought the
    kingdom ``client`` (its heart at the node ``heart``) into a union: the step of the next
    century with kingdoms names it as the cause of the end of that kingdom (``year`` is
    the land's ``absorbed``)."""
    where = place_at(unit, heart)
    assert where.cell is not None
    return event_identity(EventKind.ABSORBED, year, where.cell, client)


def record_after(
    year: int, merged: UnionTable, done: After, kingdoms: Sequence[Identity], hearts: I64,
    unit: Units, house_fell: Mapping[int, Event] | None = None,
) -> tuple[Event, ...]:
    """The rows of the century's end: ``union_broke`` for every union that broke up,
    caused by the fall of its house (``house_fell`` by kingdom) or by the authored union
    whose years ended; ``absorbed`` for every client absorbed; ``union`` for every union
    begun, caused by its absorptions. ``merged`` are the unions of the merge,
    ``kingdoms`` and ``hearts`` the century's."""
    house_fell = house_fell or {}
    events: list[Event] = []
    for i, m in done.broke:
        fell = house_fell.get(m)
        cause = (done.ended_by[i],) if i in done.ended_by else (
            () if fell is None else (fell.id,))
        events.append(rows.event(
            EventKind.UNION_BROKE, year, place_at(unit, int(merged.place[i])),
            ((kingdoms[m], "kingdom"),), caused_by=cause, importance=IMPORTANCE,
        ))
    by_crown: dict[int, list[Identity]] = {}
    for y, c in done.absorbed:
        event = rows.event(
            EventKind.ABSORBED, year, place_at(unit, int(hearts[y])),
            ((kingdoms[y], "client"), (kingdoms[c], "crown")),
            effects=(Effect(Lever.RULE, kingdoms[y], {"to": str(kingdoms[c])}),),
            importance=IMPORTANCE,
        )
        if event.id != absorbed_identity(year, kingdoms[y], int(hearts[y]), unit):
            raise AssertionError("An absorbed event's identity follows absorbed_identity.")
        events.append(event)
        by_crown.setdefault(c, []).append(event.id)
    for j in done.begun:
        c = int(done.unions.kingdom[j])
        events.append(rows.event(
            EventKind.UNION, year, place_at(unit, int(done.unions.place[j])),
            ((kingdoms[c], "kingdom"),), caused_by=by_crown.get(c, ()), importance=IMPORTANCE,
        ))
    return tuple(events)
