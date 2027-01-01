"""Spans of wars (LW-F0): a war's battles, sieges and campaigns in whole days.

A pure function gives a war its plan: the acts on its way, their days, its campaigns by
season, and so its span, the day it starts and the day it ends. The rule that writes a
war plans it with what that rule knows, dates the war with the span and dates the war's
results and sacks from the plan; no generated row is dated again
(``docs/strategy/living-world/rules.md``, "The plan of a war"; ADR-0160).

* **Days.** A day number is ``year * D + day - 1``, ``D`` the scenario's days a year.
  Every length is whole days, at least 1, and every end is exclusive.
* **Where the fighting is.** On the way where it enters the defender's land: a landing,
  a pass or a river crossing, else the border; the strongholds near the way; the
  decisive battle in the field before the target; the siege of the target.
* **Seasons.** Armies take the field in spring and go into winter quarters in autumn of
  the target's hemisphere: a march stops at the close, a siege runs through the winter.
* **Draws** are hashes of an act's identity (``ids.child``), the snapshot's year and the
  stage seed of the rule that writes the war, so plans do not depend on one another or
  on the order in which they are made.
"""

import heapq
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field, replace
from enum import IntEnum, StrEnum
from itertools import accumulate, pairwise
from math import asin, atan2, ceil, cos, degrees, exp, floor, inf, isfinite, radians, sin
from typing import Any

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain import chance
from map_maker.history.domain.dates import Duration, DurationUnit, StandardDate, date_of
from map_maker.history.domain.ids import Cell, Identity, cell_of, child
from map_maker.history.domain.record import EventKind, Place
from map_maker.history.domain.settings import Refine, Settings
from map_maker.history.domain.state import CENTURY_YEARS, check_century

type B = NDArray[np.bool_]
type I8 = NDArray[np.int8]
type I64 = NDArray[np.int64]
type F64 = NDArray[np.float64]

ALGORITHM = "spans@1"

FIGHT = chance.salt("refine.fight")  # a battle at a landing, a pass, a crossing or the border
FIELD = chance.salt("refine.field")  # the decisive battle
HOLD = chance.salt("refine.hold")  # the defender wins a battle of a war it loses
BATTLE = chance.salt("refine.battle")  # a battle's days
SIEGE = chance.salt("refine.siege")  # a siege's days
SET_OUT = chance.salt("refine.set_out")  # the days after the opening a campaign sets out
DAY = chance.salt("refine.day")  # the day of a sack that no act places

_SIEGE_SHRINK = 0.8  # each round of shortening multiplies the days of sieges by this
_SIEGE_FLOOR = 0.05  # and stops below this factor
_TOLERANCE = 1e-9  # float noise that rounding days up ignores (great-circle km, factors)


class SpanError(ValueError):
    """A war that cannot be planned inside its century: the build stops."""


class Side(StrEnum):
    ATTACKER = "attacker"
    DEFENDER = "defender"


class March(StrEnum):
    """What a war is, which gives its target and its winner (the table of LW-F0)."""

    KINGDOM_TAKEN = "kingdom_taken"  # a conquest that takes a kingdom: its capital
    LAND_TAKEN = "land_taken"  # a conquest of land, or a partition's share by force without
    # the capital: the last town on the way that went to the taker
    PARTITION = "partition"  # the share of a partition by force that holds the capital
    FAITH = "faith"  # a war of faith: the court's capital
    UNIFICATION = "unification"  # a war of unification: the capital
    RISING_PUT_DOWN = "rising_put_down"  # a province's seat
    BROKE_AWAY = "broke_away"  # a province's seat; the defender wins
    CLIENT_PUT_DOWN = "client_put_down"  # a client's court
    BROKE_FREE = "broke_free"  # a client's court; the defender wins
    YIELDED = "yielded"  # the capital, without a fight
    RAID = "raid"  # its stronghold, then its prizes

    @property
    def takes_target(self) -> bool:
        """The war takes its target or subjects its court: a siege ends it."""
        return self in _TAKES_TARGET

    @property
    def winner(self) -> Side | None:
        """Who wins a war of this kind; a raid ends as it ends."""
        if self is March.RAID:
            return None
        return Side.DEFENDER if self in _DEFENDER_WINS else Side.ATTACKER


_TAKES_TARGET = frozenset({March.KINGDOM_TAKEN, March.PARTITION, March.FAITH, March.UNIFICATION})
_DEFENDER_WINS = frozenset({March.BROKE_AWAY, March.BROKE_FREE})
# The decisive battle is fought with the chance P_FIELD; in other wars always.
_FIELD_CHANCE = _TAKES_TARGET | {March.RISING_PUT_DOWN, March.CLIENT_PUT_DOWN}


class Barrier(IntEnum):
    """The kind of a link in LW-B5's barrier arrays."""

    OPEN = 0
    RIVER = 1
    DIVIDE = 2
    LANDING = 3


class Ground(StrEnum):
    """Where an act is fought."""

    LANDING = "landing"
    PASS = "pass"
    CROSSING = "crossing"
    BORDER = "border"
    FIELD = "field"
    STRONGHOLD = "stronghold"
    TARGET = "target"
    AUTHORED = "authored"


class How(StrEnum):
    WON = "won"
    STORMED = "stormed"
    SURRENDERED = "surrendered"
    TAKEN = "taken"
    HELD = "held"


class Shortening(StrEnum):
    """The last step of shortening a war needed to end by its latest end."""

    NONE = "none"
    SETBACKS = "setbacks"
    SIEGES = "sieges"
    MARCHES = "marches"
    EARLIER = "earlier"


class Fit(StrEnum):
    """What became of an authored battle or siege a war was given."""

    HELD = "held"  # the war holds it
    NOT_HELD = "not_held"  # another century, too far from the way, or a raid or a yielding
    LATE = "late"  # no opening of its century from ``after`` on lets the army arrive in time
    BEYOND = "beyond"  # with it the war cannot end by its latest end


class SackKind(StrEnum):
    """How the rule came to write a sack of the war."""

    ON_WAY = "on_way"  # a town on the way it plundered
    TARGET = "target"  # the stormed target
    STRONGHOLD_TOWN = "stronghold_town"  # the town of the stronghold a raid took
    PRIZE = "prize"  # a raid's prize
    OTHER = "other"  # plunder off the way, or any other sack the rule wrote for the war


@dataclass(frozen=True)
class Spot:
    """A town or a stronghold: its identity and its mesh node."""

    id: Identity
    node: int

    def __post_init__(self) -> None:
        if self.node < 0:
            raise ValueError(f"{self.id} needs a mesh node, not {self.node}.")


@dataclass(frozen=True)
class Met:
    """The stronghold a raid met on its way, whether it held, and whether its town was
    sacked when it fell."""

    stronghold: Spot
    held: bool
    sacked: bool = False

    def __post_init__(self) -> None:
        if self.held and self.sacked:
            raise ValueError(f"The town of {self.stronghold.id} is not sacked: it held.")


@dataclass(frozen=True)
class Authored:
    """An authored battle or siege with a date; LW-E1 resolves its sides into the war's
    roles. ``how`` defaults to ``won`` for a battle and ``taken`` or ``held`` for a siege."""

    id: Identity
    kind: EventKind
    start: StandardDate
    days: int
    lon: float
    lat: float
    winner: Side
    how: How | None = None

    def __post_init__(self) -> None:
        if self.kind not in (EventKind.BATTLE, EventKind.SIEGE):
            raise ValueError(f"{self.id} must be a battle or a siege, not {self.kind}.")
        if self.start.day is None:
            raise ValueError(f"{self.id} needs a date known to the day.")
        if self.days < 1:
            raise ValueError(f"{self.id} must last at least a day, not {self.days}.")
        if not (isfinite(self.lon) and isfinite(self.lat) and -90 <= self.lat <= 90):
            raise ValueError(f"{self.id} lies at ({self.lon}, {self.lat}), not on the globe.")
        if self.how is None:
            if self.kind is EventKind.BATTLE:
                how = How.WON
            else:
                how = How.TAKEN if self.winner is Side.ATTACKER else How.HELD
            object.__setattr__(self, "how", how)


@dataclass(frozen=True, eq=False)
class War:
    """What the rule that writes a war knows when it writes it.

    ``year`` is the snapshot's year, ``placed`` the year of the war from
    ``placement.place`` given the end dates of its causes, ``after`` the day number of
    the latest end of its causes (in a build continued with a campaign, also the day
    after the present) and ``depth`` the number of the century's wars in its chain of
    causes. ``way`` holds the nodes of a march's towns from the attacker's capital to
    the target, or a raid's mesh path; ``road`` holds the whole road the raid was sent on,
    which that path begins, and ``ahead`` the towns it would take next (LW-R8).
    ``land`` holds the defender's nodes and
    ``strongholds`` those standing in the snapshot before the century. In a build
    continued with a campaign, ``present`` is the present's day number and ``kept`` the
    acts the campaign already holds. ``setting_out`` is the last day the first campaign
    may set out on (the last day of an authored entry that caused the war, LW-R6), kept
    where the war's causes end no later.
    """

    parent: Identity
    march: March
    attacker: Identity
    defender: Identity
    winner: Side
    year: int
    placed: int
    after: int
    depth: int
    way: tuple[int, ...]
    land: I64
    strongholds: tuple[Spot, ...] = ()
    target: Spot | None = None
    stormed: bool = False
    met: Met | None = None
    prizes: tuple[Spot, ...] = ()
    road: tuple[int, ...] = ()
    ahead: tuple[Spot, ...] = ()
    authored: Authored | None = None
    present: int | None = None
    kept: frozenset[Identity] = frozenset()
    setting_out: int | None = None

    def __post_init__(self) -> None:
        check_century(self.year)
        if not self.year - CENTURY_YEARS < self.placed <= self.year:
            raise ValueError(f"War {self.parent} of the century of {self.year} is placed in "
                             f"{self.placed}.")
        if self.depth < 0:
            raise ValueError(f"War {self.parent}: depth must not be negative, not {self.depth}.")
        way = tuple(int(node) for node in self.way)
        if not way or min(way) < 0:
            raise ValueError(f"War {self.parent} needs a way of mesh nodes.")
        object.__setattr__(self, "way", way)
        land = np.unique(np.asarray(self.land, dtype=np.int64))
        land.flags.writeable = False
        object.__setattr__(self, "land", land)
        expected = self.march.winner
        if expected is not None and self.winner is not expected:
            raise ValueError(f"War {self.parent} ({self.march}) is won by the {expected}.")
        if self.stormed and not self.march.takes_target:
            raise ValueError(f"War {self.parent} ({self.march}) does not take its target.")
        if self.march is March.RAID:
            if self.target is not None or self.strongholds:
                raise ValueError(f"Raid {self.parent} has a stronghold it met, not a target.")
            if self.met is not None:
                winner = Side.DEFENDER if self.met.held else Side.ATTACKER
                if self.winner is not winner:
                    raise ValueError(f"Raid {self.parent} is won by the {winner}.")
        else:
            if self.target is None or self.target.node != way[-1]:
                raise ValueError(f"War {self.parent} needs a target where its way ends.")
            if self.met is not None or self.prizes or self.road or self.ahead:
                raise ValueError(f"War {self.parent} is a march: only raids meet strongholds "
                                 "and take prizes.")
        if self.road and self.road[:len(way)] != way:
            raise ValueError(f"Raid {self.parent} leaves the road it was sent on.")


@dataclass(frozen=True, eq=False)
class MarchGround:
    """What a plan reads from the ground: the march graph by links (``ptr``, ``nbr``) with
    the hours of march of each, sailable water included; LW-B5's barriers (the hours a
    link adds and its ``Barrier`` kind); the planet's land, discharge and unit vectors."""

    radius_km: float
    xyz: F64
    ptr: I64
    nbr: I64
    hours: F64
    barrier_h: F64
    barrier: I8
    land: B
    discharge_m3_s: F64

    def __post_init__(self) -> None:
        if not (isfinite(self.radius_km) and self.radius_km > 0):
            raise ValueError(f"A planet's radius must be positive, not {self.radius_km} km.")
        for name, dtype in (("xyz", np.float64), ("ptr", np.int64), ("nbr", np.int64),
                            ("hours", np.float64), ("barrier_h", np.float64),
                            ("barrier", np.int8), ("land", np.bool_),
                            ("discharge_m3_s", np.float64)):
            object.__setattr__(self, name, np.asarray(getattr(self, name), dtype=dtype))
        nodes, links = len(self.xyz), len(self.nbr)
        shapes = {"xyz": (nodes, 3), "ptr": (nodes + 1,), "nbr": (links,), "hours": (links,),
                  "barrier_h": (links,), "barrier": (links,), "land": (nodes,),
                  "discharge_m3_s": (nodes,)}
        for name, shape in shapes.items():
            if getattr(self, name).shape != shape:
                raise ValueError(f"March ground field {name} has shape "
                                 f"{getattr(self, name).shape}, not {shape}.")
        if self.ptr[0] != 0 or self.ptr[-1] != links or (np.diff(self.ptr) < 0).any():
            raise ValueError("Neighbour offsets must rise from 0 to the number of links.")


@dataclass(frozen=True)
class SpanSettings:
    """The settings a plan reads and the scenario's days a year."""

    settings: Settings = field(default_factory=Settings)
    days_per_year: int = 360

    def __post_init__(self) -> None:
        if self.days_per_year < 1:
            raise ValueError(f"A year must have at least one day, not {self.days_per_year}.")

    @property
    def refine(self) -> Refine:
        return self.settings.refine


@dataclass(frozen=True)
class Span:
    """Day numbers from ``start`` up to, not including, ``end``."""

    start: int
    end: int
    days_per_year: int

    def __post_init__(self) -> None:
        if self.end <= self.start:
            raise ValueError(f"A span ends after it starts, not {self.start} to {self.end}.")

    @property
    def start_date(self) -> StandardDate:
        return date_of(self.start, self.days_per_year)

    @property
    def end_date(self) -> StandardDate:
        """The first day after the span."""
        return date_of(self.end, self.days_per_year)

    @property
    def lasts(self) -> Duration:
        return Duration(self.end - self.start, DurationUnit.DAYS)


@dataclass(frozen=True)
class Campaign:
    """A season's march of a war's army: its identity, its days and the place it sets out
    from."""

    id: Identity
    start: int
    end: int
    where: Place


@dataclass(frozen=True)
class Act:
    """A battle or a siege of a plan.

    ``index`` is the position on the way of the node it is fought at; ``where`` is its
    place (``at`` the town or stronghold besieged). ``sacked``: the place is sacked from
    the act's end. ``campaign`` is the index of the campaign that holds it, none in a
    raid.
    """

    id: Identity
    kind: EventKind
    ground: Ground
    index: int
    where: Place
    start: int
    end: int
    winner: Side
    how: How
    setback: bool
    sacked: bool
    campaign: int | None
    authored: bool


@dataclass(frozen=True)
class Plan:
    """A war's plan: its span, acts and campaigns, the mesh way it marched with the day
    it first reached each node, and a raid's prizes with the day each was reached.

    ``road`` is the whole road of a raid with the day it would reach each node, and
    ``ahead`` the towns it would take next with their positions on it (``sent_on``).
    ``shortened`` names the last step of shortening the war needed; ``authored`` what
    became of an authored act it was given.
    """

    war: Identity
    year: int
    days_per_year: int
    sack_days: int
    start: int
    end: int
    acts: tuple[Act, ...]
    campaigns: tuple[Campaign, ...]
    way: tuple[int, ...]
    arrivals: tuple[int | None, ...]
    prizes: tuple[tuple[Identity, int], ...]
    shortened: Shortening
    authored: Fit | None
    road: tuple[tuple[int, int], ...] = ()
    ahead: tuple[tuple[Identity, int], ...] = ()

    @property
    def span(self) -> Span:
        return Span(self.start, self.end, self.days_per_year)

    def arrival(self, node: int) -> int | None:
        """The day the army first reached ``node`` of its way; none if it never did."""
        for at, day in zip(self.way, self.arrivals, strict=True):
            if at == node and day is not None:
                return day
        return None

    def sent_on(self, town: Identity) -> Plan:
        """The plan of a raid that went on to ``town``, one of those ``ahead``, and took it
        as a prize: its way and its end reach at least there."""
        index = dict(self.ahead)[town]
        day = self.road[index][1]
        size = max(index + 1, len(self.way))
        arrivals = (*self.arrivals, *(None,) * (size - len(self.arrivals)))
        return replace(
            self, end=max(self.end, day + self.sack_days),
            way=tuple(node for node, _ in self.road[:size]),
            arrivals=tuple(self.road[i][1] if i <= index else at
                           for i, at in enumerate(arrivals)),
            prizes=(*self.prizes, (town, day)))


@dataclass(frozen=True)
class Sack:
    """A sack row the rule writes for a war: its identity and the town sacked."""

    id: Identity
    town: Spot


# Days and seasons


def day_number(date: StandardDate, days_per_year: int) -> int:
    """The day number of a date known to the day."""
    if date.day is None or not 1 <= date.day <= days_per_year:
        raise ValueError(f"{date} is not a day of a year of {days_per_year} days.")
    return date.year * days_per_year + date.day - 1


def latest_end(year: int, depth: int, settings: SpanSettings) -> int:
    """The latest end of a war of the century of ``year`` with ``depth`` wars of the
    century in its chain of causes: the first day after the century less
    ``ROOM_DAYS - depth`` days, so each war that may follow it in the chain has a day.

    A chain deeper than ``ROOM_DAYS - 1`` raises ``SpanError``."""
    check_century(year)
    room = settings.refine.room_days
    if depth < 0:
        raise ValueError(f"Depth must not be negative, not {depth}.")
    if depth >= room:
        raise SpanError(f"A war of the century of {year} follows {depth} wars of the century "
                        f"in its chain of causes; ROOM_DAYS ({room}) leaves room for "
                        f"{room - 1}.")
    return (year + 1) * settings.days_per_year - (room - depth)


def _round(value: float) -> int:
    return floor(value + 0.5)


@dataclass(frozen=True)
class Seasons:
    """The campaigning seasons of one hemisphere: the season of year ``y`` runs from the
    day number ``y * D + opens`` up to, not including, ``y * D + closes``."""

    days_per_year: int
    opens: int
    closes: int

    @classmethod
    def of(cls, north: bool, refine: Refine, days_per_year: int) -> Seasons:
        midsummer = _round(refine.midsummer * days_per_year) + (0 if north else days_per_year // 2)
        return cls(days_per_year,
                   midsummer - _round(refine.season_opens * days_per_year) - 1,
                   midsummer + _round(refine.season_closes * days_per_year) - 1)

    def opening(self, year: int) -> int:
        return year * self.days_per_year + self.opens

    def closing(self, year: int) -> int:
        return year * self.days_per_year + self.closes

    def close_of(self, day: int) -> int | None:
        """The closing of the season holding ``day``; none between seasons."""
        year = (day - self.opens) // self.days_per_year  # of the last opening by then
        closing = self.closing(year)
        return closing if day < closing else None

    def next_opening(self, day: int) -> int:
        """The first opening at or after ``day``."""
        return self.opening(-((self.opens - day) // self.days_per_year))

    def campaign_close(self, day: int) -> int:
        """The close of a campaign that starts on ``day``: of the season holding it, or of
        the next season when it starts between seasons."""
        year = (day - self.opens) // self.days_per_year
        closing = self.closing(year)
        return closing if day < closing else self.closing(year + 1)


# The way


def _unit(lon: float, lat: float) -> F64:
    phi, lam = radians(lat), radians(lon)
    return np.array([cos(phi) * cos(lam), cos(phi) * sin(lam), sin(phi)])


def _place(u: F64, at: Identity | None = None) -> Place:
    lon = degrees(atan2(float(u[1]), float(u[0])))
    lat = degrees(asin(max(-1.0, min(1.0, float(u[2]) / float(np.linalg.norm(u))))))
    return Place(lon=lon, lat=lat, cell=cell_of(lon, lat), at=at)


def _km_to(ground: MarchGround, nodes: I64, point: F64) -> F64:
    """Great-circle km from each of ``nodes`` to the unit vector ``point``."""
    chord = np.linalg.norm(ground.xyz[nodes] - point, axis=1)
    return 2 * ground.radius_km * np.arcsin(np.minimum(chord / 2, 1.0))


def _link(ground: MarchGround, a: int, b: int) -> int:
    """The link from ``a`` to ``b``; -1 when they are not neighbours."""
    lo, hi = int(ground.ptr[a]), int(ground.ptr[a + 1])
    hit = np.flatnonzero(ground.nbr[lo:hi] == b)
    return lo + int(hit[0]) if len(hit) else -1


def _cheapest(ground: MarchGround, a: int, b: int) -> list[int] | None:
    """The cheapest way of march from ``a`` to ``b``, the same on every run; none when
    ``b`` cannot be reached."""
    dist: dict[int, float] = {a: 0.0}
    back: dict[int, int] = {}
    heap: list[tuple[float, int]] = [(0.0, a)]
    while heap:
        d, x = heapq.heappop(heap)
        if x == b:
            break
        if d > dist[x]:
            continue
        lo, hi = int(ground.ptr[x]), int(ground.ptr[x + 1])
        neighbours: list[int] = ground.nbr[lo:hi].tolist()
        hours: list[float] = ground.hours[lo:hi].tolist()
        for y, h in zip(neighbours, hours, strict=True):
            nd = d + h
            if isfinite(h) and nd < dist.get(y, inf):
                dist[y] = nd
                back[y] = x
                heapq.heappush(heap, (nd, y))
    else:
        return None
    path = [b]
    while path[-1] != a:
        path.append(back[path[-1]])
    return path[::-1]


def _way(war: War, ground: MarchGround) -> tuple[int, ...]:
    """A march's towns joined by the cheapest way between each two; straight from the
    first to the last when a leg has none. A raid's path is used as it is."""
    if war.march is March.RAID or len(war.way) == 1:
        return war.way
    nodes = [war.way[0]]
    for a, b in pairwise(war.way):
        leg = _cheapest(ground, a, b)
        if leg is None:
            return (war.way[0], war.way[-1])
        nodes.extend(leg[1:])
    return tuple(nodes)


def _step_days(ground: MarchGround, way: Sequence[int], refine: Refine) -> list[float]:
    """Days of each step of the way: great-circle km over the army's pace on land, over
    the fleet's when either node is off land."""
    nodes = np.asarray(way, dtype=np.int64)
    if len(nodes) < 2:
        return []
    chord = np.linalg.norm(np.diff(ground.xyz[nodes], axis=0), axis=1)
    km = 2 * ground.radius_km * np.arcsin(np.minimum(chord / 2, 1.0))
    land = ground.land[nodes]
    on_land = land[:-1] & land[1:]
    days = np.where(on_land, km / refine.army_km_day, km / refine.fleet_km_day)
    return [float(value) for value in days]


def _ceil(days: float) -> int:
    return ceil(days - _TOLERANCE)


# Where the fighting is


@dataclass(frozen=True)
class _Draft:
    """An act before it is timed."""

    kind: EventKind
    ground: Ground
    index: int
    where: Place
    winner: Side = Side.ATTACKER
    how: How = How.WON
    setback: bool = False
    sacked: bool = False
    authored: Authored | None = None


_ORDER = {EventKind.BATTLE: 0, EventKind.SIEGE: 1}  # at one node: battle, then siege


def _identities(drafts: Sequence[_Draft], parent: Identity) -> list[Identity]:
    """Child identities in the order of the plan; authored acts keep their own and are
    not counted."""
    counters: dict[tuple[EventKind, Cell], int] = {}
    out: list[Identity] = []
    for draft in drafts:
        if draft.authored is not None:
            out.append(draft.authored.id)
            continue
        assert draft.where.cell is not None
        key = (draft.kind, draft.where.cell)
        out.append(child(draft.kind.value, parent, draft.where.cell, counters.get(key, 0)))
        counters[key] = counters.get(key, 0) + 1
    return out


def _barriers(way: Sequence[int], ground: MarchGround, settings: SpanSettings, inside: B,
              field_at: int) -> list[_Draft]:
    """Landings, passes and crossings where the way enters the defender's land, before the
    field battle's node, in the order of the way."""
    refine, raids = settings.refine, settings.settings.raids
    out: list[tuple[int, int, _Draft]] = []
    xyz = ground.xyz
    for i, (a, b) in enumerate(pairwise(way)):
        if not ground.land[a] and inside[i + 1] and i + 1 < field_at:
            out.append((i + 1, 0, _Draft(EventKind.BATTLE, Ground.LANDING, i + 1, _place(xyz[b]))))
    least = {Barrier.RIVER: raids.part_h, Barrier.DIVIDE: max(raids.part_h, raids.pass_h)}
    kinds: list[Barrier] = []
    added: list[float] = []
    for a, b in pairwise(way):
        link = _link(ground, a, b)
        kind = Barrier(int(ground.barrier[link])) if link >= 0 else Barrier.OPEN
        hours = float(ground.barrier_h[link]) if link >= 0 else 0.0
        kinds.append(kind if kind in least and hours >= least[kind] else Barrier.OPEN)
        added.append(hours)
    i = 0
    while i < len(kinds):
        kind = kinds[i]
        if kind is Barrier.OPEN:
            i += 1
            continue
        j, top = i, i
        while j < len(kinds) and kinds[j] is kind:
            if added[j] > added[top]:
                top = j
            j += 1
        if (inside[j] or inside[top + 1]) and top < field_at:
            q = float(ground.discharge_m3_s[list(way[i:j + 1])].max())
            if kind is Barrier.DIVIDE or q >= refine.crossing_q:
                middle = xyz[way[top]] + xyz[way[top + 1]]
                ground_of = Ground.PASS if kind is Barrier.DIVIDE else Ground.CROSSING
                out.append((top, 1, _Draft(EventKind.BATTLE, ground_of, top, _place(middle))))
        i = j
    out.sort(key=lambda item: item[:2])
    return [draft for _, _, draft in out]


def _sieges(war: War, way: Sequence[int], ground: MarchGround, settings: SpanSettings,
            target_at: int) -> list[_Draft]:
    """The first ``MAX_SIEGES`` strongholds in the defender's land within ``FORT_WAY_KM``
    of the way before the target, each at its nearest node of the way."""
    if not war.strongholds:
        return []
    stretch = np.asarray(way[:target_at + 1], dtype=np.int64)
    nodes = np.asarray([spot.node for spot in war.strongholds], dtype=np.int64)
    ours = np.isin(nodes, war.land)
    found: list[tuple[int, str, Spot]] = []
    for spot, mine in zip(war.strongholds, ours.tolist(), strict=True):
        if not mine or spot.node == way[target_at]:
            continue
        km = _km_to(ground, stretch, ground.xyz[spot.node])
        at = int(np.argmin(km))
        if km[at] <= settings.settings.raids.fort_way_km and at < target_at:
            found.append((at, str(spot.id), spot))
    found.sort(key=lambda item: item[:2])
    return [
        _Draft(EventKind.SIEGE, Ground.STRONGHOLD, at, _place(ground.xyz[spot.node], spot.id),
               how=How.TAKEN)
        for at, _, spot in found[:settings.refine.max_sieges]
    ]


def _candidates(war: War, way: Sequence[int], ground: MarchGround, settings: SpanSettings,
                seed: int) -> list[_Draft]:
    """The acts of a march drawn on its way, in the order of the way, before outcomes."""
    if war.march is March.YIELDED:
        return []
    refine = settings.refine
    assert war.target is not None
    nodes = np.asarray(way, dtype=np.int64)
    target_at = len(way) - 1
    inside = np.isin(nodes, war.land)
    far = inside & (_km_to(ground, nodes, ground.xyz[war.target.node]) >= refine.field_km)
    far[target_at:] = False
    field_at = int(np.flatnonzero(far)[-1]) if far.any() else target_at
    taken: dict[tuple[EventKind, Cell], int] = {}
    acts: list[_Draft] = []

    def drawn(draft: _Draft, salt: chance.Salt, p: float) -> bool:
        assert draft.where.cell is not None
        key = (draft.kind, draft.where.cell)
        identity = child(draft.kind.value, war.parent, draft.where.cell, taken.get(key, 0))
        return chance.uniform(identity, war.year, salt, seed) < p

    def accept(draft: _Draft) -> None:
        assert draft.where.cell is not None
        key = (draft.kind, draft.where.cell)
        taken[key] = taken.get(key, 0) + 1
        acts.append(draft)

    for draft in _barriers(way, ground, settings, inside, field_at):
        if drawn(draft, FIGHT, refine.p_barrier):
            accept(draft)
    first = np.flatnonzero(inside[:field_at])
    if not acts and len(first):
        border = _Draft(EventKind.BATTLE, Ground.BORDER, int(first[0]),
                        _place(ground.xyz[way[int(first[0])]]))
        if drawn(border, FIGHT, refine.p_border):
            accept(border)
    if war.winner is Side.ATTACKER:
        for draft in _sieges(war, way, ground, settings, target_at):
            accept(draft)
    decisive = _Draft(EventKind.BATTLE, Ground.FIELD, field_at, _place(ground.xyz[way[field_at]]))
    if war.march not in _FIELD_CHANCE or drawn(decisive, FIELD, refine.p_field):
        accept(decisive)
    if war.march.takes_target:
        how = How.STORMED if war.stormed else How.SURRENDERED
        accept(_Draft(EventKind.SIEGE, Ground.TARGET, target_at,
                      _place(ground.xyz[war.target.node], war.target.id), how=how,
                      sacked=war.stormed))
    return sorted(acts, key=lambda draft: (draft.index, _ORDER[draft.kind]))


def _decide(drafts: Sequence[_Draft], war: War, settings: SpanSettings,
            seed: int) -> list[_Draft]:
    """Winners and setbacks: the last act goes to the war's winner; in a war the attacker
    wins, the first ``MAX_SETBACKS`` battles drawn for the defender are setbacks, each
    fought again by the attacker. An authored act's outcome is the owner's."""
    refine = settings.refine
    out: list[_Draft] = []
    setbacks = 0
    last = len(drafts) - 1

    def again(draft: _Draft) -> _Draft:
        how = How.WON if draft.kind is EventKind.BATTLE else How.TAKEN
        return replace(draft, winner=war.winner, how=how, setback=False, sacked=False,
                       authored=None)

    for i, draft in enumerate(drafts):
        if draft.authored is not None:
            lost = draft.authored.winner is not war.winner
            out.append(replace(draft, winner=draft.authored.winner, setback=lost))
            if lost:
                out.append(again(draft))
            continue
        if draft.kind is EventKind.SIEGE:
            out.append(replace(draft, winner=Side.ATTACKER))
            continue
        if i == last:
            out.append(replace(draft, winner=war.winner))
            continue
        hold = (refine.p_hold_barrier
                if draft.ground in (Ground.LANDING, Ground.PASS, Ground.CROSSING)
                else refine.p_hold_field)
        identity = _identities([*out, draft], war.parent)[-1]
        if (war.winner is Side.ATTACKER and setbacks < refine.max_setbacks
                and chance.uniform(identity, war.year, HOLD, seed) < hold):
            setbacks += 1
            out.append(replace(draft, winner=Side.DEFENDER, setback=True))
            out.append(again(draft))
        else:
            out.append(replace(draft, winner=Side.ATTACKER))
    return out


def _raid(war: War, way: Sequence[int], ground: MarchGround
          ) -> tuple[list[_Draft], list[tuple[int, Spot]], list[tuple[Identity, int]]]:
    """A raid's siege at the stronghold it met, its prizes, each at its nearest node of
    the way, and the towns ahead of it, each at its nearest node of the road. A raid held
    at its stronghold took its prizes before it: the raid rule measures them along the way
    from where the raid entered the land, so a prize whose nearest node lies past the
    siege's is taken at the siege's node."""
    nodes = np.asarray(way, dtype=np.int64)
    road = np.asarray(war.road or way, dtype=np.int64)

    def nearest(spot: Spot, nodes: I64 = nodes) -> int:
        return int(np.argmin(_km_to(ground, nodes, ground.xyz[spot.node])))

    acts: list[_Draft] = []
    if war.met is not None:
        met = war.met
        acts.append(_Draft(
            EventKind.SIEGE, Ground.STRONGHOLD, nearest(met.stronghold),
            _place(ground.xyz[met.stronghold.node], met.stronghold.id),
            winner=Side.DEFENDER if met.held else Side.ATTACKER,
            how=How.HELD if met.held else How.TAKEN, sacked=met.sacked))
    last = acts[0].index if war.met is not None and war.met.held else len(way) - 1
    prizes = sorted(((min(nearest(prize), last), prize) for prize in war.prizes),
                    key=lambda item: item[0])
    last = last if war.met is not None and war.met.held else len(road) - 1
    return acts, prizes, [(town.id, min(nearest(town, road), last)) for town in war.ahead]


# Time


class _Late(Exception):
    """The army cannot reach an authored act by its date."""


@dataclass(frozen=True)
class _Pace:
    sieges: float = 1.0  # the factor on the days of generated sieges
    quick: bool = False  # marches take no time and every generated act a day


@dataclass(frozen=True)
class _Timed:
    start: int
    end: int
    acts: tuple[Act, ...]
    campaigns: tuple[Campaign, ...]
    arrivals: tuple[int | None, ...]
    prizes: tuple[tuple[Identity, int], ...]
    road: tuple[tuple[int, int], ...] = ()


def _act_days(draft: _Draft, identity: Identity, war: War, settings: SpanSettings, seed: int,
              pace: _Pace) -> int:
    if draft.authored is not None:
        return draft.authored.days
    if pace.quick:
        return 1
    refine = settings.refine
    if draft.kind is EventKind.BATTLE:
        u = chance.uniform(identity, war.year, BATTLE, seed)
        return 1 if u >= refine.battle_long else 2 + min(int(2 * u / refine.battle_long), 1)
    if war.march is March.RAID:
        median, spread = refine.raid_siege_days, refine.raid_siege_spread
    else:
        median, spread = refine.siege_days, refine.siege_spread
    z = chance.normal(identity, war.year, SIEGE, seed)
    days = median * exp(min(spread * z, 700.0))
    whole = ceil(min(max(days, refine.siege_min), refine.siege_max))
    return max(1, _ceil(whole * pace.sieges)) if pace.sieges < 1 else whole


def _set_out_days(campaign: Identity, war: War, settings: SpanSettings, seed: int) -> int:
    u = chance.uniform(campaign, war.year, SET_OUT, seed)
    return floor(u * settings.refine.set_out * settings.days_per_year)


def _first_campaign(war: War, way: Sequence[int], ground: MarchGround) -> tuple[Identity, Place]:
    where = _place(ground.xyz[way[0]])
    assert where.cell is not None
    return child(EventKind.CAMPAIGN.value, war.parent, where.cell, 0), where


def _setting_out(war: War, way: Sequence[int], ground: MarchGround, seasons: Seasons,
                 year: int, latest: int, settings: SpanSettings, seed: int) -> int:
    """The day the first campaign sets out: the opening of the season of ``year`` plus its
    days, or ``after`` if later; outside a season, the next opening plus its days unless
    that opening comes at or after the latest end, or that day after the war's
    ``setting_out``. Never before the century, nor after ``setting_out`` where ``after``
    allows."""
    first, _ = _first_campaign(war, way, ground)
    days = _set_out_days(first, war, settings, seed)
    century = (war.year - CENTURY_YEARS + 1) * settings.days_per_year
    start = max(seasons.opening(year) + days, war.after, century)
    if war.march is not March.RAID and seasons.close_of(start) is None:
        opening = seasons.next_opening(start)
        if opening < latest and (war.setting_out is None or opening + days <= war.setting_out):
            start = opening + days
    if war.setting_out is not None and start > war.setting_out >= max(war.after, century):
        start = war.setting_out
    return start


def _time_march(war: War, way: Sequence[int], drafts: Sequence[_Draft], ground: MarchGround,
                steps: Sequence[float], seasons: Seasons, start: int, settings: SpanSettings,
                seed: int, pace: _Pace) -> _Timed:
    """March node by node within seasons and fight each act on arrival."""
    ids = _identities(drafts, war.parent)
    xyz = ground.xyz
    first, first_where = _first_campaign(war, way, ground)
    counters: dict[Cell, int] = {}
    assert first_where.cell is not None
    counters[first_where.cell] = 1
    # Each campaign: identity, start, end (set when it ends), place it sets out from.
    camps: list[list[Any]] = [[first, start, None, first_where]]
    close = seasons.campaign_close(start)
    arrivals: list[int | None] = [None] * len(way)
    arrivals[0] = start
    t = stretch = start
    acc = 0.0
    cur = 0
    stuck: int | None = None
    pending: tuple[Place, int, bool] | None = None  # place, day, whether it lies in a season
    present = war.present
    acts: list[Act] = []

    def open_campaign(where: Place, day: int, at_once: bool, by: int | None = None) -> int:
        """A campaign from ``where``: on ``day``, or on the first opening after it plus its
        days; no later than ``by``."""
        nonlocal close, t, stretch, acc
        assert where.cell is not None
        n = counters.get(where.cell, 0)
        counters[where.cell] = n + 1
        ident = child(EventKind.CAMPAIGN.value, war.parent, where.cell, n)
        if not at_once:
            day = seasons.next_opening(day) + _set_out_days(ident, war, settings, seed)
        if by is not None:
            day = min(day, by)
        camps.append([ident, day, None, where])
        close = seasons.campaign_close(day)
        t = stretch = day
        acc = 0.0
        return day

    def march_to(index: int) -> None:
        nonlocal acc, cur, stuck
        while cur < index:
            step = 0.0 if pace.quick else steps[cur]
            arrival = stretch + _ceil(acc + step)
            if arrival >= close:  # winter: the next campaign sets out from the node reached
                if stuck == cur:
                    raise SpanError(f"War {war.parent}: a step of its way takes longer than a "
                                    "season.")
                stuck = cur
                camps[-1][2] = close
                open_campaign(_place(xyz[way[cur]]), close, at_once=False)
                continue
            acc += step
            cur += 1
            stuck = None
            if arrivals[cur] is None:
                arrivals[cur] = arrival

    for draft, identity in zip(drafts, ids, strict=True):
        if pending is not None:
            open_campaign(*pending)
            pending = None
        march_to(draft.index)
        start_at = max(t, stretch + _ceil(acc))
        bound: int | None = None
        if draft.authored is not None:
            bound = day_number(draft.authored.start, settings.days_per_year)
            if start_at > bound:
                raise _Late
        elif present is not None and identity not in war.kept:
            bound, present = present + 1, None
        if bound is not None and bound > start_at:
            while close <= bound:  # a closing day falls while the army waits
                camps[-1][2] = close
                open_campaign(draft.where, close, at_once=False, by=bound)
            start_at = bound
        end = start_at + _act_days(draft, identity, war, settings, seed, pace)
        acts.append(Act(identity, draft.kind, draft.ground, draft.index, draft.where, start_at,
                        end, draft.winner, draft.how, draft.setback, draft.sacked,
                        len(camps) - 1, draft.authored is not None))
        t = stretch = end
        acc = 0.0
        stuck = None
        if draft.setback:
            camps[-1][2] = end
            pending = (draft.where, end, False)
        elif end > close:
            camps[-1][2] = end
            pending = (draft.where, end, seasons.close_of(end) is not None)
    if acts:
        end = acts[-1].end + (settings.refine.sack_days if acts[-1].sacked else 0)
    else:
        march_to(len(way) - 1)
        end = stretch + _ceil(acc)
    end = max(end, start + 1)
    camps[-1][2] = max(end, camps[-1][1])
    campaigns = tuple(Campaign(*camp) for camp in camps) if acts else ()
    return _Timed(start, end, tuple(acts), campaigns, tuple(arrivals), ())


def _time_raid(war: War, way: Sequence[int], drafts: Sequence[_Draft],
               prizes: Sequence[tuple[int, Spot]], steps: Sequence[float], start: int,
               settings: SpanSettings, seed: int, pace: _Pace) -> _Timed:
    """A raid marches without seasons; it sacks its prizes on arrival without stopping and
    ends with its siege or its last sack, or the day after it reaches the defender's land.
    ``steps`` are those of its whole road."""
    sack_days = settings.refine.sack_days
    cum = [0.0, *accumulate(0.0 if pace.quick else step for step in steps)]
    ids = _identities(drafts, war.parent)
    acts: list[Act] = []
    ends: list[int] = []
    siege_at, siege_end = len(way), start

    def arrive(index: int) -> int:
        if index <= siege_at:
            return start + _ceil(cum[index])
        return siege_end + _ceil(cum[index] - cum[siege_at])

    for draft, identity in zip(drafts, ids, strict=True):
        siege_at = draft.index
        begin = start + _ceil(cum[siege_at])
        if war.present is not None and identity not in war.kept:
            begin = max(begin, war.present + 1)
        siege_end = begin + _act_days(draft, identity, war, settings, seed, pace)
        acts.append(Act(identity, draft.kind, draft.ground, draft.index, draft.where, begin,
                        siege_end, draft.winner, draft.how, False, draft.sacked, None, False))
        ends.append(siege_end + (sack_days if draft.sacked else 0))
    reached = siege_at if acts else 0
    taken: list[tuple[Identity, int]] = []
    for index, prize in prizes:
        day = arrive(index)
        taken.append((prize.id, day))
        ends.append(day + sack_days)
        reached = max(reached, index)
    if not ends:
        inside = np.flatnonzero(np.isin(np.asarray(way, dtype=np.int64), war.land))
        reached = int(inside[0]) if len(inside) else len(way) - 1
        ends.append(arrive(reached) + 1)
    arrivals = tuple(arrive(i) if i <= reached else None for i in range(len(way)))
    return _Timed(start, max(ends), tuple(acts), (), arrivals, tuple(taken),
                  tuple((node, arrive(i)) for i, node in enumerate(war.road)))


# Shortening


def _without_last_setback(drafts: Sequence[_Draft]) -> list[_Draft] | None:
    """The last generated setback won by the attacker, without its battle fought again."""
    for k in range(len(drafts) - 1, -1, -1):
        draft = drafts[k]
        if draft.setback and draft.authored is None:
            return [*drafts[:k], replace(draft, winner=Side.ATTACKER, setback=False),
                    *drafts[k + 2:]]
    return None


def _fit(war: War, way: Sequence[int], drafts: Sequence[_Draft], ground: MarchGround,
         prizes: Sequence[tuple[int, Spot]], steps: Sequence[float], seasons: Seasons,
         start: int, latest: int, settings: SpanSettings, seed: int
         ) -> tuple[_Timed, Shortening]:
    """Time the plan, then shorten it to end by ``latest``: fewer setbacks, shorter sieges,
    no time for marches and a day for each act, an earlier setting out. A war with an
    authored act does not set out earlier; its act stays where it is."""

    def timed(ds: Sequence[_Draft], day: int, pace: _Pace) -> _Timed:
        if war.march is March.RAID:
            return _time_raid(war, way, ds, prizes, steps, day, settings, seed, pace)
        return _time_march(war, way, ds, ground, steps, seasons, day, settings, seed, pace)

    result = timed(drafts, start, _Pace())
    how = Shortening.NONE
    while result.end > latest:
        fewer = _without_last_setback(drafts)
        if fewer is None:
            break
        drafts = fewer
        result, how = timed(drafts, start, _Pace()), Shortening.SETBACKS
    factor = 1.0
    while result.end > latest:
        factor *= _SIEGE_SHRINK
        if factor < _SIEGE_FLOOR:
            break
        result, how = timed(drafts, start, _Pace(sieges=factor)), Shortening.SIEGES
    if result.end > latest:
        result, how = timed(drafts, start, _Pace(quick=True)), Shortening.MARCHES
    if war.authored is None or all(draft.authored is None for draft in drafts):
        least = max(war.after, (war.year - CENTURY_YEARS + 1) * settings.days_per_year)
        day = start
        while result.end > latest and day > least:
            day -= 1
            result, how = timed(drafts, day, _Pace(quick=True)), Shortening.EARLIER
    return result, how


# The plan


def plan(war: War, ground: MarchGround, settings: SpanSettings, seed: int) -> Plan:
    """The plan of ``war`` on ``ground``, drawn with the stage seed of the rule that writes
    it. Raises ``SpanError`` when the war cannot end in its century."""
    try:
        latest = latest_end(war.year, war.depth, settings)
    except SpanError as error:
        raise SpanError(f"War {war.parent}: {error}") from None
    way = _way(war, ground)
    target = war.target.node if war.target is not None else way[-1]
    seasons = Seasons.of(bool(ground.xyz[target][2] >= 0), settings.refine,
                         settings.days_per_year)
    steps = _step_days(ground, war.road or way, settings.refine)
    prizes: list[tuple[int, Spot]] = []
    ahead: list[tuple[Identity, int]] = []
    if war.march is March.RAID:
        drafts, prizes, ahead = _raid(war, way, ground)
        generated = drafts
    else:
        generated = _candidates(war, way, ground, settings, seed)
        drafts = _decide(generated, war, settings, seed)
    fit: Fit | None = None
    if war.authored is not None:
        held = _hold(war, way, generated, ground, steps, seasons, latest, settings, seed)
        if not isinstance(held, Fit):
            return _plan_of(war, way, *held, settings, Fit.HELD)
        fit = held
    start = _setting_out(war, way, ground, seasons, war.placed, latest, settings, seed)
    result, how = _fit(war, way, drafts, ground, prizes, steps, seasons, start, latest,
                       settings, seed)
    if result.end > latest:
        raise SpanError(f"War {war.parent} cannot end by {date_of(latest, settings.days_per_year)}"
                        f", the latest end of a war of the century of {war.year} at depth "
                        f"{war.depth}.")
    return replace(_plan_of(war, way, result, how, settings, fit), ahead=tuple(ahead))


def _plan_of(war: War, way: tuple[int, ...], result: _Timed, how: Shortening,
             settings: SpanSettings, fit: Fit | None) -> Plan:
    return Plan(war.parent, war.year, settings.days_per_year, settings.refine.sack_days,
                result.start, result.end, result.acts, result.campaigns, way, result.arrivals,
                result.prizes, how, fit, result.road)


def _hold(war: War, way: Sequence[int], generated: Sequence[_Draft], ground: MarchGround,
          steps: Sequence[float], seasons: Seasons, latest: int, settings: SpanSettings,
          seed: int) -> tuple[_Timed, Shortening] | Fit:
    """The war timed around its authored act, set out on the latest opening from which the
    army reaches it by its date; or why the act stands alone."""
    authored = war.authored
    assert authored is not None
    refine, days = settings.refine, settings.days_per_year
    fixed = day_number(authored.start, days)
    first = war.year - CENTURY_YEARS + 1
    if war.march in (March.RAID, March.YIELDED) or not first <= authored.start.year <= war.year:
        return Fit.NOT_HELD
    nodes = np.asarray(way, dtype=np.int64)
    km = _km_to(ground, nodes, _unit(authored.lon, authored.lat))
    near = int(np.argmin(km))
    if km[near] > refine.authored_km:
        return Fit.NOT_HELD
    where = Place(lon=authored.lon, lat=authored.lat, cell=cell_of(authored.lon, authored.lat))
    assert authored.how is not None
    act = _Draft(authored.kind, Ground.AUTHORED, near, where, authored.winner, authored.how,
                 authored=authored)
    merge = _km_to(ground, nodes, ground.xyz[way[near]])
    kept = [draft for draft in generated
            if draft.kind is not EventKind.BATTLE or merge[draft.index] > refine.merge_km]
    ordered = sorted([act, *kept], key=lambda draft: (
        draft.index, _ORDER[draft.kind], draft.authored is None))
    drafts = _decide(ordered, war, settings, seed)
    year = authored.start.year if seasons.opening(authored.start.year) <= fixed else (
        authored.start.year - 1)
    least = max(war.after, first * days)
    first_campaign, _ = _first_campaign(war, way, ground)
    set_out = _set_out_days(first_campaign, war, settings, seed)
    while year >= first:
        start = _setting_out(war, way, ground, seasons, year, latest, settings, seed)
        try:
            result, how = _fit(war, way, drafts, ground, [], steps, seasons, start, latest,
                               settings, seed)
        except _Late:
            if seasons.opening(year) + set_out <= least:
                return Fit.LATE  # every earlier opening sets out the same day
            year -= 1
            continue
        return (result, how) if result.end <= latest else Fit.BEYOND
    return Fit.LATE


# Dating the war's rows


def sack_dates(plan: Plan, sack: Sack, kind: SackKind, seed: int) -> Span:
    """The days of a sack the rule wrote for the war of ``plan``, drawn with the rule's
    stage seed when no act places it."""
    days = plan.sack_days
    if kind is SackKind.ON_WAY:
        arrival = plan.arrival(sack.town.node)
        if plan.acts and arrival is not None and arrival < plan.acts[-1].start:
            return Span(arrival + 1, min(arrival + 1 + days, plan.end), plan.days_per_year)
    elif kind is SackKind.TARGET or kind is SackKind.STRONGHOLD_TOWN:
        ground = Ground.TARGET if kind is SackKind.TARGET else Ground.STRONGHOLD
        act = next((act for act in plan.acts if act.ground is ground and act.sacked), None)
        if act is None:
            raise ValueError(f"War {plan.war} sacks no town after a siege of its {ground}.")
        return Span(act.end, act.end + days, plan.days_per_year)
    elif kind is SackKind.PRIZE:
        day = dict(plan.prizes).get(sack.town.id)
        if day is None:
            raise ValueError(f"{sack.town.id} is not a prize of {plan.war}.")
        return Span(day, day + days, plan.days_per_year)
    length = plan.end - plan.start
    u = chance.uniform(sack.id, plan.year, DAY, seed)
    day = plan.start + min(int(u * length), length - 1)
    return Span(day, min(day + days, plan.end), plan.days_per_year)


def result_date(plans: Iterable[Plan]) -> StandardDate:
    """The date of a result that one or several wars decided: the last of their ends."""
    chosen = tuple(plans)
    if not chosen:
        raise ValueError("A result needs the plan of at least one war.")
    days = {plan.days_per_year for plan in chosen}
    if len(days) != 1:
        raise ValueError("The plans of one result share one calendar.")
    return date_of(max(plan.end for plan in chosen), days.pop())
