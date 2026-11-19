# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false
# pyright: reportUnknownArgumentType=false
"""Faiths: founded and split, the creed of every court, belief over the land, high seats,
the hours rule loses across a frontier of faith, and wars of faith (LW-B6).

Ported from the research prototype's ``faith.py`` after the reports
``docs/research/2026-11-13-faith-and-division.md`` and
``docs/research/2026-11-13-frontiers-of-faith-and-authored-situations.md``.
Two things are kept apart: what the people of a place believe (``belief``) and the faith
of the court that rules them (``creed``). Faith number 0 is the old ways, which change
nothing; faith ``k`` is the ``k``-th faith of the scenario.

- **Faiths planned.** A scenario that lists no faith gets ``FAITH_COUNT`` faiths
  founded in land of their own, their centuries spread from ``FAITH_FIRST`` to
  ``FAITH_LAST``, and ``FAITH_SCHISMS`` schisms from ``FAITH_SCHISM_FIRST`` to
  ``FAITH_SCHISM_LAST``, each in a year of its century drawn by hash, with zeal, mission
  and conversion drawn about the settings.
  ``resolve`` writes them into the scenario before the build, so the resolved scenario
  lists them; a place left open is chosen at the founding.
- **Founding** (stage ``faith-court``). A faith is founded in the century of its year,
  or, when that century settles no kingdom, in the first after it that does (a schism of
  a given parent once its parent is founded), in the town nearest its place, or with no
  place in one of the greatest towns: far from the people of every other faith if it
  can, a schism among the people of its parent. The people within ``found_h`` hours
  take it at once; its town is a high seat. A schism of ``auto`` parentage splits from
  the faith held at its place.
- **Courts.** A kingdom that goes on keeps its court's faith; one that begins takes the
  faith most of its people hold. A court takes the faith ``FAITH_COURT_TURNS`` of its
  people hold; a client court may take its crown's faith (``lord_turns`` a century); the
  court at a founding place takes the new faith, and courts of a schism's parent within
  ``schism_h`` hours take the schism with the chance ``schism_share``.
- **Belief** (stage ``faith-land``, after the towns and unions of the century). The
  people of the old ways take their court's faith (``FAITH_ADOPT``), people of another
  faith slowly (``convert``, fast between a schism and its parent); a faith's word goes
  ``mission_h`` hours into the old ways, and a young faith's ``rival_mission`` of that
  into other faiths. Belief moves by the hours of rule, so the sea it cannot cross stops it.
- **Seats.** The greatest towns of a faith's people become seats ``FAITH_SEAT_KM`` apart
  and high seats ``FAITH_HIGH_KM`` apart; a seat stays while its town stands.
- **Rule across a frontier** costs ``FAITH_BORDER_H`` more hours on every link between
  people of two faiths (``rule_hours``), read by the kingdoms of the next century.
- **Wars of faith.** A court newly made the client of an overlord whose court holds
  another faith was subjected by arms (``holy_wars``, after the final relations).
  LW-B5 marches the war and draws the sack of the client's capital (``FAITH_HOLY_SACK``).

Every draw is a hash of a place (a mesh node), the year and the rule's salt (``Draws``);
a planned faith's numbers are keyed by its number in the plan, and the town a faith with
no place is founded in by the town and the faith's identity. Rows are written undated
with the century; the last stage of the step dates them. Authored pins (LW-E1) and
deities (LW-J2) are not here.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, replace
from math import atan2, degrees, sqrt
from typing import Any

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain import chance
from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ids import Cell, Identity, generated
from map_maker.history.domain.record import (
    Effect,
    Entity,
    EntityKind,
    Event,
    EventKind,
    Fact,
    FactOp,
    Lever,
    Origin,
    Place,
    Predicate,
)
from map_maker.history.domain.scenario import FaithEntry, Scenario, faith_defaults
from map_maker.history.domain.selectors import Point
from map_maker.history.domain.settings import Settings
from map_maker.history.domain.state import CENTURY_YEARS, KINGDOM, PLACE, Column, Snapshot
from map_maker.history.pipeline import town_records as rows
from map_maker.history.pipeline.draws import Draws, HashDraws
from map_maker.history.pipeline.graphs import least_cost
from map_maker.history.pipeline.potential import RuleGraph

type B = NDArray[np.bool_]
type I16 = NDArray[np.int16]
type I32 = NDArray[np.int32]
type I64 = NDArray[np.int64]
type F32 = NDArray[np.float32]
type F64 = NDArray[np.float64]

PLAN_STAGE = "history.faiths"
PLAN_ALGORITHM = "faiths@2"
COURT_STAGE = "history.faith-court"
COURT_ALGORITHM = "faith-court@2"
LAND_STAGE = "history.faith-land"
LAND_ALGORITHM = "faith-land@1"

CANDIDATES = 200  # a faith with no place is founded in one of this many greatest towns
LEAST_PEOPLE = 1e-9  # a court's people are never taken below this in a share
# A faith planned before the history has no place yet: its identity takes its year, this
# cell (a whole face of the cube) and its number among the faiths planned for that year.
PLANNED_CELL = Cell(0, 0, 0, 0)

FOUNDED_IMPORTANCE = 0.9
CONVERTED_IMPORTANCE = 0.5
WAR_IMPORTANCE = 0.6

ZEAL = chance.salt("history.faith.zeal")  # a planned faith's zeal, keyed by its number
MISSION = chance.salt("history.faith.mission")  # its mission hours
CONVERT = chance.salt("history.faith.convert")  # its share converted a century
YEAR = chance.salt("history.faith.year")  # the year in its century a planned faith is founded
PLACE_DRAW = chance.salt("history.faith.place")  # the town a faith with no place is founded in
ADOPT = chance.salt("history.faith.adopt")  # whether a place's people take their court's faith
LORD = chance.salt("history.faith.lord")  # whether a client court takes its crown's faith
SPLIT = chance.salt("history.faith.split")  # whether a court of a schism's parent takes it

# The faith of the people of every place (0: the old ways) and of every court.
BELIEF = Column(PLACE, "belief", np.dtype(np.int16))
CREED = Column(KINGDOM, "creed", np.dtype(np.int16))
# One row per faith of the scenario, in its order: where it was founded (-1: not yet) and
# the faith it split from (0: none), decided at the founding for a schism of ``auto``.
FAITH = "faith"
HOLY = Column(FAITH, "holy", np.dtype(np.int64))
PARENT = Column(FAITH, "parent", np.dtype(np.int64))
# Seats and high seats, each in the order they were made: town node, faith, year.
SEAT = "faith_seat"
SEAT_NODE = Column(SEAT, "node", np.dtype(np.int64))
SEAT_FAITH = Column(SEAT, "faith", np.dtype(np.int16))
SEAT_SINCE = Column(SEAT, "since", np.dtype(np.int32))
HIGH = "faith_high"
HIGH_NODE = Column(HIGH, "node", np.dtype(np.int64))
HIGH_FAITH = Column(HIGH, "faith", np.dtype(np.int16))
HIGH_SINCE = Column(HIGH, "since", np.dtype(np.int32))


# -- the faiths of a scenario ---------------------------------------------------------------


@dataclass(frozen=True, eq=False)
class FaithBook:
    """The faiths of a scenario by number: faith ``k`` is ``ids[k - 1]``; row 0 of every
    array is the old ways (zeal 1, nothing else)."""

    ids: tuple[Identity, ...]
    places: tuple[Point | None, ...]
    founded: I64
    parent: I64  # the parent given in the scenario, 0 none
    auto: B  # a schism of the faith held at its place
    zeal: F64
    mission_h: F64
    convert: F64
    young: I64
    rival_mission: F64
    lord_turns: F64
    found_h: F64
    schism_h: F64
    schism_share: F64

    @classmethod
    def of(cls, faiths: Sequence[FaithEntry]) -> FaithBook:
        number = {faith.id: k + 1 for k, faith in enumerate(faiths)}
        if len(number) != len(faiths):
            raise ValueError("A faith is listed twice.")

        def column(name: str, old: float) -> F64:
            return np.array([old, *(float(getattr(f, name)) for f in faiths)], dtype=np.float64)

        parent = [0]
        for faith in faiths:
            if faith.parent is not None and faith.parent not in number:
                raise ValueError(f"{faith.id} splits from {faith.parent}, which is not listed.")
            parent.append(0 if faith.parent is None else number[faith.parent])
        return cls(
            tuple(f.id for f in faiths), tuple(f.place for f in faiths),
            np.array([0, *(f.founded for f in faiths)], dtype=np.int64),
            np.array(parent, dtype=np.int64),
            np.array([False, *(f.schism and f.parent is None for f in faiths)], dtype=bool),
            column("zeal", 1.0), column("mission_h", 0.0), column("convert", 0.0),
            np.array([0, *(f.young for f in faiths)], dtype=np.int64),
            column("rival_mission", 0.0), column("lord_turns", 0.0), column("found_h", 0.0),
            column("schism_h", 0.0), column("schism_share", 0.0),
        )

    @property
    def count(self) -> int:
        return len(self.ids)


def planned(settings: Settings, draws: Draws) -> tuple[FaithEntry, ...]:
    """The faiths a scenario that lists none is given: founded in land of their own
    first, then the schisms, each with its zeal, mission hours and conversion drawn
    about the settings (draws under the stage ``PLAN_STAGE``)."""
    rules = settings.faith
    n, m = rules.faith_count, rules.faith_schisms
    numbers = np.arange(1, n + m + 1, dtype=np.int64)
    zeal = draws.uniform(numbers, 0, ZEAL)
    mission = draws.uniform(numbers, 0, MISSION)
    convert = draws.uniform(numbers, 0, CONVERT)
    within = draws.uniform(numbers, 0, YEAR)

    def spread(first: int, last: int, count: int, i: int) -> int:
        return round((first + (last - first) * i / max(count - 1, 1)) / 100.0) * 100

    centuries = [spread(rules.faith_first, rules.faith_last, n, i) for i in range(n)]
    centuries += [spread(rules.faith_schism_first, rules.faith_schism_last, m, i)
                  for i in range(m)]
    # A year of the century that ends at the spread year: from 99 years before it to it.
    years = [c - CENTURY_YEARS + 1 + min(int(CENTURY_YEARS * float(u)), CENTURY_YEARS - 1)
             for c, u in zip(centuries, within.tolist(), strict=True)]
    own = faith_defaults(settings)
    counters: dict[int, int] = {}
    out: list[FaithEntry] = []
    for k, year in enumerate(years):
        counter = counters.get(year, 0)
        counters[year] = counter + 1
        values = {
            **own,
            "zeal": round(rules.faith_zeal * (0.5 + float(zeal[k])), 2),
            "mission_h": float(round(rules.faith_mission_h * (0.6 + 0.8 * float(mission[k])))),
            "convert": min(1.0, round(rules.faith_convert * (0.5 + float(convert[k])), 2)),
        }
        out.append(FaithEntry(
            generated(EntityKind.FAITH, year, PLANNED_CELL, counter), year, None, None,
            schism=k >= n, **values,  # pyright: ignore[reportArgumentType]
        ))
    return tuple(out)


def resolve(scenario: Scenario, seed: int) -> Scenario:
    """The scenario with its planned faiths when faiths are on and it lists none;
    ``seed`` is the stage seed of ``PLAN_STAGE``. The build writes this one out."""
    if not scenario.settings.faith.faith or scenario.faiths:
        return scenario
    return replace(scenario, faiths=planned(scenario.settings, HashDraws(seed)))


# -- the ground and the state ---------------------------------------------------------------


@dataclass(frozen=True, eq=False)
class FaithGround:
    """What faith reads of the planet: the plain hours of rule between neighbouring
    places, the unit vector of every place (float32, the precision distances between
    seats are compared at) and the planet's radius."""

    graph: RuleGraph
    unit: F32
    radius_km: float
    sources: I64 = field(init=False)

    def __post_init__(self) -> None:
        unit = np.asarray(self.unit, dtype=np.float32)
        if unit.shape != (self.graph.size, 3):
            raise ValueError("Faith needs one unit vector per place of the rule graph.")
        if not self.radius_km > 0:
            raise ValueError(f"The planet's radius must be positive, not {self.radius_km} km.")
        object.__setattr__(self, "unit", unit)
        object.__setattr__(self, "sources", self.graph.sources())

    @property
    def size(self) -> int:
        return self.graph.size

    def nearest(self, point: Point, among: I64 | None = None) -> int:
        """The place nearest ``point``, or among the places ``among``."""
        lon, lat = np.radians(point.lon), np.radians(point.lat)
        v = np.array([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)],
                     dtype=np.float32)
        if among is None:
            return int(np.argmax(self.unit @ v))
        return int(among[np.argmax(self.unit[among] @ v)])

    def around(self, node: int, hours: float) -> B:
        """The places within ``hours`` of rule of ``node``."""
        dist, _, _ = least_cost(self.graph.ptr, self.graph.nbr, self.graph.hours,
                                np.array([node], dtype=np.int64), np.zeros(1), float(hours))
        return np.isfinite(dist) & (dist <= hours)

    def position(self, node: int) -> tuple[float, float]:
        x, y, z = (float(c) for c in self.unit[node])
        return degrees(atan2(y, x)), degrees(atan2(z, sqrt(x * x + y * y)))


@dataclass(frozen=True, eq=False)
class Seats:
    """Seats of faiths in the order they were made: the town's node, the faith and the
    year it became one."""

    node: I64
    faith: I64
    since: I32

    @classmethod
    def none(cls) -> Seats:
        return cls(np.zeros(0, np.int64), np.zeros(0, np.int64), np.zeros(0, np.int32))

    @classmethod
    def of(cls, held: Mapping[int, tuple[int, int]]) -> Seats:
        return cls(np.array(list(held), dtype=np.int64),
                   np.array([v[0] for v in held.values()], dtype=np.int64),
                   np.array([v[1] for v in held.values()], dtype=np.int32))

    def held(self) -> dict[int, tuple[int, int]]:
        return {int(n): (int(f), int(s)) for n, f, s in
                zip(self.node.tolist(), self.faith.tolist(), self.since.tolist(), strict=True)}


@dataclass(frozen=True, eq=False)
class FaithState:
    """Faith carried from century to century: the belief of every place, where each
    faith was founded (-1: not yet; row 0 the old ways), the faith each split from, and
    the seats and high seats."""

    belief: I16
    holy: I64
    parent: I64
    seats: Seats
    high: Seats

    @classmethod
    def start(cls, size: int, book: FaithBook) -> FaithState:
        return cls(np.zeros(size, np.int16), np.full(book.count + 1, -1, np.int64),
                   book.parent.copy(), Seats.none(), Seats.none())

    @classmethod
    def of(cls, snapshot: Snapshot, size: int, book: FaithBook) -> FaithState:
        """The state stored in ``snapshot``; the start before any century with faith."""
        if not snapshot.has(BELIEF):
            return cls.start(size, book)
        holy, parent = snapshot[HOLY], snapshot[PARENT]
        if len(holy) != book.count:
            raise ValueError(f"The snapshot holds {len(holy)} faiths, the scenario "
                             f"{book.count}.")

        def seats(node: Column[np.int64], faith: Column[np.int16],
                  since: Column[np.int32]) -> Seats:
            if not snapshot.has(node):
                return Seats.none()
            return Seats(snapshot[node].astype(np.int64), snapshot[faith].astype(np.int64),
                         snapshot[since].astype(np.int32))

        return cls(
            snapshot[BELIEF].astype(np.int16),
            np.concatenate(([-1], holy)).astype(np.int64),
            np.concatenate(([0], parent)).astype(np.int64),
            seats(SEAT_NODE, SEAT_FAITH, SEAT_SINCE), seats(HIGH_NODE, HIGH_FAITH, HIGH_SINCE),
        )

    def columns(self) -> dict[Column[Any], NDArray[Any]]:
        return {
            BELIEF: self.belief.astype(np.int16), HOLY: self.holy[1:].astype(np.int64),
            PARENT: self.parent[1:].astype(np.int64),
            SEAT_NODE: self.seats.node, SEAT_FAITH: self.seats.faith.astype(np.int16),
            SEAT_SINCE: self.seats.since, HIGH_NODE: self.high.node,
            HIGH_FAITH: self.high.faith.astype(np.int16), HIGH_SINCE: self.high.since,
        }


def rule_hours(graph: RuleGraph, belief: NDArray[Any], border_h: float) -> RuleGraph:
    """The hours of rule with ``border_h`` more on every link between people of two
    faiths (the old ways are no faith): rule reaches less far across a frontier."""
    if border_h <= 0:
        return graph
    a, b = belief[graph.sources()], belief[graph.nbr]
    return graph.with_hours(graph.hours + np.where((a != b) & (a > 0) & (b > 0), border_h, 0.0))


def creeds_of(snapshot: Snapshot) -> I64 | None:
    """Last century's creed of every court; None before the first."""
    return snapshot[CREED].astype(np.int64) if snapshot.has(CREED) else None


# -- stage 1: founding and the faith of courts -----------------------------------------------


@dataclass(frozen=True, eq=False)
class Realm:
    """What the faith of courts reads of the century's kingdoms: the kingdom of every
    place (-1 none), each kingdom's heart, the kingdom of last century it goes on from
    (-1 none) and the crown of its bloc in the plain relations."""

    own: I64
    hearts: I64
    pred: I64
    crown: I64

    @property
    def count(self) -> int:
        return len(self.hearts)


@dataclass(frozen=True, eq=False)
class CourtFaiths:
    """The faith of courts in a century: the state after the foundings, the faiths
    founded (faith, place) in order, the creed of each court and the share of its people
    holding each faith; which courts took their people's faith (``turned``), their
    crown's (``bowed``), the faith whose founding converted each (``by_founding``, 0
    none) and how many courts of a schism's parent took the schism (``split``)."""

    state: FaithState
    founded: tuple[tuple[int, int], ...]
    creed: I64
    share: F64
    turned: B
    bowed: B
    by_founding: I64
    split: int


def found(
    year: int, settings: Settings, book: FaithBook, draws: Draws, ground: FaithGround,
    state: FaithState, towns: I64, served: F64,
) -> tuple[FaithState, tuple[tuple[int, int], ...]]:
    """The faiths founded in the century that ends at ``year``, and the state after
    them: every faith whose year has come and that is not founded yet, in the scenario's
    order, so that one whose century settled no kingdom is founded in this one; a schism
    of a given parent waits until its parent is founded. ``towns`` are the century's
    towns and ``served`` the people each serves."""
    belief, holy, parent = state.belief.copy(), state.holy.copy(), state.parent.copy()
    seats, high = state.seats.held(), state.high.held()
    out: list[tuple[int, int]] = []
    for faith in range(1, book.count + 1):
        if int(book.founded[faith]) > year or holy[faith] >= 0:
            continue  # its year has not come, or it is founded
        if book.parent[faith] > 0 and holy[book.parent[faith]] < 0:
            continue  # a schism waits for its parent
        schism = book.parent[faith] > 0 or bool(book.auto[faith])
        point = book.places[faith - 1]
        if point is not None:
            place = ground.nearest(point, towns if len(towns) else None)
        else:
            if not len(towns):
                raise ValueError(f"{book.ids[faith - 1]} has no place and the century of "
                                 f"{year} has no town to found it in.")
            order = np.argsort(-served, kind="stable")[:CANDIDATES]
            cand = towns[order]
            held = belief[cand]
            if schism:  # a great town among the people of its parent
                if book.parent[faith] > 0:
                    ok = held == book.parent[faith]
                else:  # or of a faith that has had no schism yet and is none
                    split = set(parent[parent > 0].tolist()) | set(
                        np.flatnonzero(parent > 0).tolist())
                    ok = (held > 0) & ~np.isin(held, list(split))
                    if not ok.any():
                        ok = held > 0
                if ok.any():
                    cand, order = cand[ok], order[ok]
            else:  # a great town far from the people of every other faith, if there is one
                taken = np.flatnonzero(belief > 0).astype(np.int64)
                if len(taken):
                    dist, _, _ = least_cost(
                        ground.graph.ptr, ground.graph.nbr, ground.graph.hours, taken,
                        np.zeros(len(taken)), float(settings.faith.faith_far_h))
                    far = ~np.isfinite(dist[cand])
                    if far.any():
                        cand, order = cand[far], order[far]
            # A lot per town and faith: the faith's identity stands in the year's place.
            lot = draws.gumbel(cand, chance.key_number(book.ids[faith - 1]) >> 33, PLACE_DRAW)
            place = int(cand[int(np.argmax(np.log(np.maximum(served[order], 1.0)) + lot))])
        if book.auto[faith]:
            parent[faith] = int(belief[place])
        belief[ground.around(place, float(book.found_h[faith]))] = faith
        holy[faith] = place
        seats[place] = (faith, year)
        high[place] = (faith, year)
        out.append((faith, place))
    after = FaithState(belief, holy, parent, Seats.of(seats), Seats.of(high))
    return after, tuple(out)


def courts(
    year: int, settings: Settings, book: FaithBook, draws: Draws, ground: FaithGround,
    state: FaithState, realm: Realm, people: F64, creed_before: I64 | None,
    founded: Sequence[tuple[int, int]],
) -> CourtFaiths:
    """The faith of every court of the century (``state`` after the foundings)."""
    n, width = realm.count, book.count + 1
    own, belief = realm.own, state.belief.astype(np.int64)
    ok = own >= 0
    share = np.bincount(own[ok] * width + belief[ok], weights=people[ok],
                        minlength=n * width).reshape(n, width)
    total = np.maximum(share.sum(axis=1), LEAST_PEOPLE)
    major = share.argmax(axis=1).astype(np.int64)
    frac = share.max(axis=1) / total
    creed = major.copy()
    if creed_before is not None and len(creed_before):
        creed = np.where(realm.pred >= 0, creed_before[np.maximum(realm.pred, 0)], major)
    turned = (major != creed) & (major > 0) & (frac >= settings.faith.faith_court_turns)
    creed[turned] = major[turned]
    over = creed[realm.crown]
    bowed = ((realm.crown != np.arange(n)) & (over > 0) & (over != creed) & ~turned
             & (draws.uniform(realm.hearts, year, LORD) < book.lord_turns[over]))
    creed[bowed] = over[bowed]
    by_founding = np.zeros(n, dtype=np.int64)
    split = 0
    for faith, place in founded:  # the court at the place; near it the courts of its parent
        if own[place] >= 0:
            creed[own[place]] = faith
            by_founding[own[place]] = faith
        first = int(state.parent[faith])
        if first > 0 and book.schism_share[faith] > 0:
            near = ground.around(place, float(book.schism_h[faith]))[realm.hearts]
            take = near & (creed == first) & (
                draws.uniform(realm.hearts, year, SPLIT) < book.schism_share[faith])
            creed[take] = faith
            by_founding[take] = faith
            split += int(take.sum())
    return CourtFaiths(state, tuple(founded), creed, share / total[:, None], turned, bowed,
                       by_founding, split)


def faith_court(
    year: int, settings: Settings, book: FaithBook, draws: Draws, ground: FaithGround,
    state: FaithState, towns: I64, served: F64, realm: Realm, people: F64,
    creed_before: I64 | None,
) -> CourtFaiths:
    """Stage ``faith-court``: the faiths founded in the century, then the creed of every
    court. ``creed_before`` is last century's creed by kingdom (None in the first)."""
    after, founded_now = found(year, settings, book, draws, ground, state, towns, served)
    return courts(year, settings, book, draws, ground, after, realm, people, creed_before,
                  founded_now)


# -- stage 2: belief over the land and the seats ----------------------------------------------


@dataclass(frozen=True, eq=False)
class LandFaiths:
    """Belief and seats at the end of the century, with what moved: places of the old
    ways that took their court's faith, places converted to it, places the word reached,
    places a young faith won from another, and every place that changed; and the high
    seats made in the century (rows of ``state.high``)."""

    state: FaithState
    took_court: int
    converted: int
    reached: int
    won: int
    changed: int
    new_high: tuple[int, ...]


def spread(
    year: int, settings: Settings, book: FaithBook, draws: Draws, ground: FaithGround,
    state: FaithState, own: I64, creed: I64,
) -> tuple[I16, dict[str, int]]:
    """The belief of every place after the century, and how many places moved how."""
    graph = ground.graph
    belief = state.belief.astype(np.int64)
    before = belief.copy()
    court = np.zeros(ground.size, dtype=np.int64)  # the faith of each place's court
    ruled = own >= 0
    court[ruled] = creed[own[ruled]]
    draw = draws.uniform(np.arange(ground.size, dtype=np.int64), year, ADOPT)
    adopt = settings.faith.faith_adopt
    old = (belief == 0) & (court > 0)
    took = old & (draw < adopt)
    belief[took] = court[took]
    other = (belief > 0) & (court > 0) & (court != belief)
    kin = other & ((state.parent[court] == belief) | (state.parent[belief] == court))
    take = other & (draw < np.where(kin, adopt, book.convert[court]))
    belief[take] = court[take]
    # The word goes out from the edge of every faith into the land of the old ways.
    src, nbr = ground.sources, graph.nbr
    edge = (belief[src] > 0) & (belief[nbr] == 0)
    sources = np.unique(src[edge])
    reached = 0
    if len(sources):
        dist, owner, _ = least_cost(graph.ptr, nbr, graph.hours, sources,
                                    np.zeros(len(sources)), float(book.mission_h.max()))
        faith = belief[sources[np.maximum(owner, 0)]]
        got = (belief == 0) & (owner >= 0) & (dist <= book.mission_h[faith])
        belief[got] = faith[got]
        reached = int(got.sum())
    won = 0
    for g in range(1, book.count + 1):  # a young faith also wins people of other faiths
        limit = float(book.mission_h[g] * book.rival_mission[g])
        if (state.holy[g] < 0 or year - int(book.founded[g]) >= 100 * int(book.young[g])
                or book.rival_mission[g] <= 0):
            continue
        edge = (belief[src] == g) & (belief[nbr] != g) & (belief[nbr] > 0)
        sources = np.unique(src[edge])
        if len(sources):
            dist, owner, _ = least_cost(graph.ptr, nbr, graph.hours, sources,
                                        np.zeros(len(sources)), limit)
            got = (belief > 0) & (belief != g) & (owner >= 0) & (dist <= limit)
            belief[got] = g
            won += int(got.sum())
    moved = {"took_court": int(took.sum()), "converted": int(take.sum()), "reached": reached,
             "won": won, "changed": int((belief != before).sum())}
    return belief.astype(np.int16), moved


def high_seats(
    year: int, settings: Settings, book: FaithBook, ground: FaithGround, state: FaithState,
    towns: I64, size: F64,
) -> tuple[Seats, Seats, tuple[int, ...]]:
    """Seats and high seats after the century, and the nodes that became high seats in
    it: the greatest towns of a faith's people with ``FAITH_SEAT_PEOPLE``, high seats
    ``FAITH_HIGH_KM`` apart and seats ``FAITH_SEAT_KM`` apart (a high seat is a seat). A
    seat stays while its town stands, whatever its people come to believe."""
    rules = settings.faith
    standing = set(towns.tolist())
    seats = {q: v for q, v in state.seats.held().items() if q in standing}
    high = {q: v for q, v in state.high.held().items() if q in standing}
    made: list[int] = []
    held = state.belief[towns]
    for store, km in ((high, rules.faith_high_km), (seats, rules.faith_seat_km)):
        gap = np.cos(km / ground.radius_km)
        for faith in range(1, book.count + 1):
            mine = (held == faith) & (size >= rules.faith_seat_people)
            have = [q for q, (g, _) in store.items() if g == faith]
            for i in np.flatnonzero(mine)[np.argsort(-size[mine], kind="stable")].tolist():
                node = int(towns[i])
                if node in store:
                    continue
                if not have or float((ground.unit[have] @ ground.unit[node]).max()) < gap:
                    store[node] = (faith, year)
                    have.append(node)
                    if store is high:
                        made.append(node)
        if store is high:
            for node, v in high.items():
                seats.setdefault(node, v)
    return Seats.of(seats), Seats.of(high), tuple(made)


def faith_land(
    year: int, settings: Settings, book: FaithBook, draws: Draws, ground: FaithGround,
    state: FaithState, own: I64, creed: I64, towns: I64, size: F64,
) -> LandFaiths:
    """Stage ``faith-land``: belief spreads over the century, then the seats. ``state``
    is the one after the faith of courts; ``towns`` and ``size`` the century's towns at
    their final size."""
    belief, moved = spread(year, settings, book, draws, ground, state, own, creed)
    spread_state = replace(state, belief=belief)
    seats, high, made = high_seats(year, settings, book, ground, spread_state, towns, size)
    return LandFaiths(replace(spread_state, seats=seats, high=high), new_high=made, **moved)


# -- wars of faith -----------------------------------------------------------------------------


@dataclass(frozen=True)
class HolyWar:
    """A court subjected by arms by an overlord of another faith in the century: the
    overlord and the client (kingdoms of the century) and the kingdoms of last century
    they go on from, whose capitals the army marches between."""

    overlord: int
    client: int
    overlord_before: int
    client_before: int


def holy_wars(
    settings: Settings, lord: I64, pred: I64, lord_before: I64, creed: I64,
) -> tuple[HolyWar, ...]:
    """Courts newly made clients (final relations ``lord``) by an overlord whose court
    holds another faith; a kingdom that is new, or whose overlord already held it, was
    not subjected by arms. ``FAITH_HOLY`` 0 makes no war of faith."""
    if settings.faith.faith_holy <= 0:
        return ()
    out: list[HolyWar] = []
    for y in np.flatnonzero(lord >= 0).tolist():
        x = int(lord[y])
        py, px = int(pred[y]), int(pred[x])
        if py < 0 or px < 0 or int(lord_before[py]) == px:
            continue
        if creed[x] > 0 and creed[x] != creed[y]:
            out.append(HolyWar(x, y, px, py))
    return tuple(out)


# -- the record --------------------------------------------------------------------------------


@dataclass(frozen=True)
class Record:
    """Rows of one stage of faith, undated with the century, and the events that
    converted each court (by kingdom) for the rows of later stages."""

    entities: tuple[Entity, ...]
    events: tuple[Event, ...]
    facts: tuple[Fact, ...]
    converted: Mapping[int, Event] = field(default_factory=dict[int, Event])


def _place(ground: FaithGround, node: int) -> Place:
    lon, lat = ground.position(node)
    return rows.place_of(lon, lat)


def _origin(identity: Identity) -> Origin:
    return Origin.GENERATED if identity.generated else Origin.AUTHORED


def _fact(op: FactOp, subject: Identity, predicate: Predicate, target: Identity, year: int,
          by: Event | None) -> Fact:
    return Fact(op, subject, predicate, target, None, StandardDate(year, None, Precision.CENTURY),
                None if by is None else by.id, Origin.GENERATED, 0.0, 0.0)


def court_record(
    year: int, book: FaithBook, ground: FaithGround, before: FaithState, result: CourtFaiths,
    realm: Realm, creed_before: I64 | None, kingdoms: Sequence[Identity],
    towns: I64, town_ids: Sequence[Identity],
) -> Record:
    """The rows of stage ``faith-court``: each faith founded (an entity and a
    ``faith_founded`` or ``schism`` event; its town a high seat, ending a high seat of
    another faith there), each court that changed its faith (``court_converted``, caused
    by a founding that converted it) and the ``creed`` of every court that began or
    changed. ``before`` is the state the century received; ``kingdoms`` the identities
    of the century's kingdoms (a kingdom that goes on keeps its identity)."""
    if len(kingdoms) != realm.count or len(town_ids) != len(towns):
        raise ValueError("One identity per kingdom and per town.")
    date = StandardDate(year, None, Precision.CENTURY)
    town_at = {int(node): i for i, node in enumerate(towns.tolist())}
    old_high = before.high.held()
    entities: list[Entity] = []
    events: list[Event] = []
    facts: list[Fact] = []
    founding: dict[int, Event] = {}
    for faith, node in result.founded:
        ident = book.ids[faith - 1]
        where = _place(ground, node)
        first = int(result.state.parent[faith])
        schism = first > 0
        who = [(ident, "faith")] + ([(book.ids[first - 1], "parent")] if schism else [])
        event = rows.event(
            EventKind.SCHISM if schism else EventKind.FAITH_FOUNDED, year, where, who,
            effects=(Effect(Lever.BELIEF, where, {"faith": str(ident), "share": 1.0,
                                                  "hours": float(book.found_h[faith])}),),
            importance=FOUNDED_IMPORTANCE,
        )
        events.append(event)
        founding[faith] = event
        entities.append(Entity(ident, EntityKind.FAITH, date, where, _origin(ident),
                               FOUNDED_IMPORTANCE, 0.0,
                               {"sub_kind": "schism"} if schism else {}, ()))
        town = town_at.get(node)
        if town is None:
            continue
        was = old_high.get(node)
        if was is not None and was[0] != faith:
            facts.append(_fact(FactOp.END, town_ids[town], Predicate.HIGH_SEAT_OF,
                               book.ids[was[0] - 1], year, event))
        facts.append(_fact(FactOp.SET, town_ids[town], Predicate.HIGH_SEAT_OF, ident, year,
                           event))
    converted: dict[int, Event] = {}
    for y in range(realm.count):
        now = int(result.creed[y])
        x = int(realm.pred[y])
        was = (int(creed_before[x]) if creed_before is not None and len(creed_before)
               and x >= 0 else -1)  # -1: a new kingdom, or no creed known before
        if now == 0 or was == now:
            continue
        cause = founding.get(int(result.by_founding[y]))
        by: Event | None = None
        if was >= 0:  # a court that goes on changed its faith
            who = [(kingdoms[y], "court"), (book.ids[now - 1], "faith")]
            if was > 0:
                who.append((book.ids[was - 1], "former_faith"))
            by = rows.event(EventKind.COURT_CONVERTED, year, _place(ground, int(realm.hearts[y])),
                            who, caused_by=() if cause is None else (cause.id,),
                            importance=CONVERTED_IMPORTANCE)
            events.append(by)
            converted[y] = by
        if now > 0:
            facts.append(_fact(FactOp.SET, kingdoms[y], Predicate.CREED, book.ids[now - 1],
                               year, by))
    return Record(tuple(entities), tuple(events), tuple(facts), converted)


def land_record(
    year: int, book: FaithBook, result: LandFaiths, towns: I64, town_ids: Sequence[Identity],
) -> Record:
    """The rows of stage ``faith-land``: a ``high_seat_of`` fact for each town that
    became a high seat. A seat ends with its town, whose end closes the fact."""
    if len(town_ids) != len(towns):
        raise ValueError("One identity per town.")
    town_at = {int(node): i for i, node in enumerate(towns.tolist())}
    high = result.state.high.held()
    facts = [
        _fact(FactOp.SET, town_ids[town_at[node]], Predicate.HIGH_SEAT_OF,
              book.ids[high[node][0] - 1], year, None)
        for node in result.new_high
    ]
    return Record((), (), tuple(facts))


def war_record(
    year: int, ground: FaithGround, wars: Sequence[HolyWar], hearts: I64,
    kingdoms: Sequence[Identity], converted: Mapping[int, Event],
) -> Record:
    """A ``war_of_faith`` event for each court subjected by arms, at the client's heart,
    caused by the conversion of either court in the century; its effect is the bond of
    client to overlord. The march, its span and the sack are LW-B5's."""
    events: list[Event] = []
    for war in wars:
        causes = tuple(converted[k].id for k in (war.overlord, war.client) if k in converted)
        overlord, client = kingdoms[war.overlord], kingdoms[war.client]
        events.append(rows.event(
            EventKind.WAR_OF_FAITH, year, _place(ground, int(hearts[war.client])),
            ((overlord, "attacker"), (client, "defender")), caused_by=causes,
            effects=(Effect(Lever.RELATION, client, {"relation": "client",
                                                      "with": str(overlord)}),),
            importance=WAR_IMPORTANCE,
        ))
    return Record((), tuple(events), ())


def unit_vectors(lon_deg: F64, lat_deg: F64) -> F32:
    """Unit vectors of places given in degrees, as faith compares them."""
    lon, lat = np.radians(lon_deg), np.radians(lat_deg)
    return np.stack((np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)),
                    axis=1).astype(np.float32)
