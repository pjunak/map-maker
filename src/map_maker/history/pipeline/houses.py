"""Ruling houses: houses that fall and begin, and the seat a new house takes (LW-B4).

Ported from the ``house`` rule of the research prototype's ``t2_towns.py``, after the
report on [ruling houses](../../../../docs/research/2026-11-11-ruling-houses.md):

- Every kingdom has a ruling house. A house lasts ``HOUSE_YEARS`` at the median, a
  lognormal with ``HOUSE_SPREAD``, drawn from its kingdom's heart and the year it
  began; it ends when its kingdom ends. A kingdom that goes on keeps its house.
- When a house falls and the kingdom goes on, the next house takes the throne that
  year and draws its own life.
- **House seat** (after relations): a new house sits in a town of its kingdom drawn by
  trade among those the court could hold (no less than a ``SEAT_HOLD``-th of the
  largest well inside), the sitting capital counting ``HOME_STAY`` times; never in a
  former capital (standing ``HOUSE_FRESH`` or more). So the court often stays and
  sometimes moves.

The ``houses`` stage also brings each kingdom's court into the century and the hours
from every place to a border (``courts.py``), as the prototype does between the
courts' faith and relations. A house's years stay whole years as the prototype has
them; its rows are written undated with the century.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain import chance
from map_maker.history.domain.ids import Identity, generated_of, key_number
from map_maker.history.domain.record import Entity, EntityKind, Event, EventKind
from map_maker.history.domain.settings import Settings
from map_maker.history.domain.state import CENTURY_YEARS, KINGDOM, Column, Snapshot
from map_maker.history.pipeline import courts
from map_maker.history.pipeline import town_records as rows
from map_maker.history.pipeline.draws import Draws
from map_maker.history.pipeline.potential import RuleGraph
from map_maker.history.pipeline.towns import TownTable

type B = NDArray[np.bool_]
type I32 = NDArray[np.int32]
type I64 = NDArray[np.int64]
type U64 = NDArray[np.uint64]
type F64 = NDArray[np.float64]

STAGE = "history.houses"
ALGORITHM = "houses@1"
SEAT_STAGE = "history.house-seat"
SEAT_ALGORITHM = "house-seat@1"
LEAST_YEARS = 10.0  # a house rules at least this long

BEGUN = chance.salt("history.houses.begun")  # the year in its century a new kingdom's house began
LIFE = chance.salt("history.houses.life")  # a house's life, keyed by the year it began
SEAT = chance.salt("history.houses.seat")  # the town a new house sits in

HOUSE = Column(KINGDOM, "house", np.dtype(np.uint64))  # the house's identity, as a key number
HOUSE_HEART = Column(KINGDOM, "house_heart", np.dtype(np.int64))  # the heart when it began
HOUSE_SINCE = Column(KINGDOM, "house_since", np.dtype(np.int32))
HOUSE_FALLS = Column(KINGDOM, "house_falls", np.dtype(np.int32))  # the year its life runs out
HOUSE_NUMBER = Column(KINGDOM, "house_number", np.dtype(np.int32))  # houses of the kingdom so far


@dataclass(frozen=True, eq=False)
class HouseTable:
    """The ruling house of every kingdom of a century."""

    identity: U64
    heart: I64
    since: I32
    falls: I32
    number: I32

    @classmethod
    def of(cls, snapshot: Snapshot) -> HouseTable | None:
        """The houses of ``snapshot``; None before the first kingdoms."""
        if not snapshot.has(HOUSE):
            return None
        return cls(
            snapshot[HOUSE], snapshot[HOUSE_HEART], snapshot[HOUSE_SINCE], snapshot[HOUSE_FALLS],
            snapshot[HOUSE_NUMBER],
        )

    def columns(self) -> dict[Column[Any], NDArray[Any]]:
        return {
            HOUSE: self.identity, HOUSE_HEART: self.heart, HOUSE_SINCE: self.since,
            HOUSE_FALLS: self.falls, HOUSE_NUMBER: self.number,
        }


@dataclass(frozen=True, eq=False)
class Houses:
    """What the ``houses`` stage makes: each kingdom's court as it enters the century
    (a node, -1 none) and how many sat in an old seat, the hours from every node to a
    border, each kingdom's house, how many of its houses fell in the century, whether
    each kingdom of last century saw its house end with it, and the rows."""

    court: I64
    old_seats: int
    deep: F64
    table: HouseTable
    fell: I64
    ended: B
    began: tuple[Event | None, ...]  # per kingdom: the last house that began in the century
    entities: tuple[Entity, ...]
    events: tuple[Event, ...]
    # The year the rule drew for each ``house_began`` and for each ``house_fell`` of a
    # house another followed, by event.
    years: Mapping[Identity, int]


def _house_life(settings: Settings, draws: Draws, heart: int, year: int) -> float:
    z = float(draws.normal(np.array([heart], dtype=np.int64), year, LIFE)[0])
    return settings.towns.house_years * float(np.exp(settings.towns.house_spread * z))


def rule_houses(
    year: int, settings: Settings, draws: Draws, realm: courts.Realm, graph: RuleGraph,
    before: HouseTable | None, capitals_before: I64, towns: I64, towns_before: TownTable | None,
    lon: F64, lat: F64,
) -> Houses:
    """The houses of the century ending in ``year``, with the court each kingdom brings
    and the hours to a border."""
    if towns_before is None:
        court, old_seats = courts.carried_capital(
            settings, realm, capitals_before, towns, np.zeros(0, np.int64), np.zeros(0),
            np.zeros(0),
        )
    else:
        court, old_seats = courts.carried_capital(
            settings, realm, capitals_before, towns, towns_before.node, towns_before.standing,
            towns_before.size,
        )
    deep = courts.depth(graph, realm.own, settings.kingdoms.reach_k)
    n = realm.count
    hearts = realm.hearts
    linked = before is not None and len(realm.succ) > 0
    identity = np.zeros(n, dtype=np.uint64)
    heart = np.zeros(n, dtype=np.int64)
    since = np.zeros(n, dtype=np.int32)
    falls = np.zeros(n, dtype=np.int32)
    number = np.zeros(n, dtype=np.int32)
    fell = np.zeros(n, dtype=np.int64)
    ended = np.zeros(len(realm.succ), dtype=bool)
    began: list[Event | None] = [None] * n
    entities: list[Entity] = []
    events: list[Event] = []
    years: dict[Identity, int] = {}

    def where(node: int) -> rows.Place:
        return rows.place_of(float(lon[node]), float(lat[node]))

    if before is not None and linked:
        for x in np.flatnonzero(realm.succ < 0).tolist():  # a house ends with its kingdom
            ended[x] = True
            house = generated_of(EntityKind.HOUSE, int(before.identity[x]))
            events.append(rows.event(
                EventKind.HOUSE_FELL, year, where(int(before.heart[x])),
                ((house, "house"), (realm.ids_before[x], "kingdom")),
                importance=rows.HOUSE_IMPORTANCE,
            ))
    for y in range(n):
        x = int(realm.pred[y]) if linked else -1
        counter = 0
        h = int(hearts[y])
        if x >= 0 and before is not None:
            house = generated_of(EntityKind.HOUSE, int(before.identity[x]))
            heart_y, since_y, falls_y, number_y = (
                int(before.heart[x]), int(before.since[x]), int(before.falls[x]),
                int(before.number[x]),
            )
        else:
            begun = year - CENTURY_YEARS * float(draws.uniform(hearts[y:y + 1], year, BEGUN)[0])
            life = _house_life(settings, draws, h, int(begun))
            heart_y, since_y, number_y = h, round(begun), 1
            falls_y = round(begun + max(life, LEAST_YEARS))
            house = rows.house_identity(float(lon[h]), float(lat[h]), year, counter)
            counter += 1
            start = rows.event(
                EventKind.HOUSE_BEGAN, year, where(h),
                ((house, "house"), (realm.ids[y], "kingdom")),
                importance=rows.HOUSE_IMPORTANCE,
            )
            events.append(start)
            entities.append(rows.entity(EntityKind.HOUSE, house, start, rows.HOUSE_IMPORTANCE))
            began[y] = start
            years[start.id] = since_y
        while falls_y <= year:  # the house fell in this century and the next took the throne
            end = rows.event(
                EventKind.HOUSE_FELL, year, where(heart_y),
                ((house, "house"), (realm.ids[y], "kingdom")),
                importance=rows.HOUSE_IMPORTANCE,
            )
            life = _house_life(settings, draws, h, falls_y)
            heart_y, since_y, falls_y, number_y = (
                h, falls_y, round(falls_y + max(life, LEAST_YEARS)), number_y + 1,
            )
            house = rows.house_identity(float(lon[h]), float(lat[h]), year, counter)
            counter += 1
            start = rows.event(
                EventKind.HOUSE_BEGAN, year, where(h),
                ((house, "house"), (realm.ids[y], "kingdom")),
                caused_by=(end.id,), importance=rows.HOUSE_IMPORTANCE,
            )
            events += (end, start)
            entities.append(rows.entity(EntityKind.HOUSE, house, start, rows.HOUSE_IMPORTANCE))
            began[y] = start
            years[end.id] = years[start.id] = since_y
            fell[y] += 1
        identity[y] = key_number(house)
        heart[y], since[y], falls[y], number[y] = heart_y, since_y, falls_y, number_y
    return Houses(
        court, old_seats, deep, HouseTable(identity, heart, since, falls, number), fell, ended,
        tuple(began), tuple(entities), tuple(events), years,
    )


@dataclass(frozen=True, eq=False)
class HouseSeat:
    """Each kingdom's court after new houses chose their seats (a node, -1 none), which
    courts a new house moved, and the house that moved each."""

    court: I64
    moved: B
    moved_by: tuple[Identity | None, ...]


def house_seat(
    year: int, settings: Settings, draws: Draws, realm: courts.Realm, houses: Houses,
    towns: I64, towns_before: TownTable | None,
) -> HouseSeat:
    """The seat of every house that took the throne in the century ending in ``year``."""
    n = realm.count
    court = houses.court.copy()
    moved = np.zeros(n, dtype=bool)
    moved_by: list[Identity | None] = [None] * n
    if towns_before is None:
        return HouseSeat(court, moved, tuple(moved_by))
    cfg = settings.towns
    size = len(realm.own)
    j = towns_before.index(towns, size)
    was_trade = np.where(j >= 0, towns_before.trade[np.maximum(j, 0)], 0.0)
    if cfg.house_fresh > 0:
        had = np.where(j >= 0, towns_before.standing[np.maximum(j, 0)], 0.0)
        old_court = had >= cfg.house_fresh
    else:
        old_court = np.zeros(len(towns), dtype=bool)
    slot = np.full(size, -1, dtype=np.int64)
    slot[towns] = np.arange(len(towns))
    tk = realm.own[towns]
    well = settings.kingdoms.depth * settings.kingdoms.reach_k
    score = was_trade * np.minimum(1.0, houses.deep[towns] / well)
    for y in np.flatnonzero(houses.fell > 0).tolist():
        sit = int(slot[court[y]]) if court[y] >= 0 else -1
        if sit < 0 or tk[sit] != y:
            continue
        mine = np.flatnonzero(tk == y)
        top = score[mine].max() / cfg.seat_hold
        cand = mine[(score[mine] >= top) & (mine != sit) & ~old_court[mine]]
        if len(cand) == 0:
            continue
        choice = np.concatenate(([sit], cand))
        weight = np.concatenate(([cfg.home_stay * max(was_trade[sit], top)], score[cand]))
        lot = draws.gumbel(towns[choice], year, SEAT)
        pick = int(np.argmax(np.log(np.maximum(weight, 1e-9)) + lot))
        if pick > 0:
            court[y] = towns[choice[pick]]
            moved[y] = True
            start = houses.began[y]
            moved_by[y] = None if start is None else start.id
    return HouseSeat(court, moved, tuple(moved_by))
