# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false
# pyright: reportUnknownArgumentType=false, reportMissingTypeStubs=false
"""What a town is, asked of every standing town of a day at once (LW-K1, ADR-0174).

``Places`` holds the towns and kingdoms at a day as arrays: what the record says of them,
their size, faith and roads by the last snapshot, and their land. ``ask`` answers tests on
them. A test is one function here and one row of the table ``TESTS``: the form of its
argument and what it binds, which are the things it found and a text may name. Whoever asks
knows tests by that table only.

Distances are great circles in km, a range is ``[from, to)`` or ``[from]``, and a span of
years is counted back from ``since``, a day for each town. What a test finds is an index
into ``Places.towns``, ``kingdoms``, ``houses``, ``faiths`` or ``events``; -1 is nothing,
and for a faith the old ways.
"""

from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from enum import Enum
from math import isfinite
from types import MappingProxyType
from typing import Any, cast

import numpy as np
from numpy.typing import NDArray
from scipy.spatial import KDTree

from map_maker.history.domain.dates import StandardDate, first_day
from map_maker.history.domain.ground import Land
from map_maker.history.domain.ids import Identity, key_number
from map_maker.history.domain.knowledge import event_end
from map_maker.history.domain.record import EntityKind, Event, EventKind, Fact, FactOp, Predicate
from map_maker.history.domain.state import Snapshot
from map_maker.history.pipeline import faith, lineage, relations, towns
from map_maker.history.pipeline.pages import CenturyRows

type B = NDArray[np.bool_]
type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]

NONE = -1
NEAR_KM = 60.0  # how far the nearest town of a kind is looked for
GROWS_KM = 300.0  # the country a faith gains ground in
AT_KM = 0.5  # an event so near a town is at it


def unit(lon: Any, lat: Any) -> F64:
    """The direction of positions in degrees from the planet's centre."""
    lam, phi = np.radians(lon), np.radians(lat)
    return np.stack([np.cos(phi) * np.cos(lam), np.cos(phi) * np.sin(lam), np.sin(phi)], axis=-1)


def _none(count: int) -> I64:
    return np.full(count, NONE, dtype=np.int64)


@dataclass(frozen=True, eq=False)
class Spells:
    """What holds of each kingdom at a day: the object, the day since when and the object
    before it."""

    now: I64
    since: I64
    before: I64


class Places:
    """The towns and kingdoms of a history at the day ``day``.

    ``rows`` are the record's rows up to the day, ``events`` those of the hundred years
    before it and what still goes on. A town's size, faith, walls and roads are those of the
    first of ``snapshots``, the last one before the campaign began. A town founded since has
    the size of the next up to the day that holds it, or the middle one of the first where
    none does yet, and the faith the first has at its place: what it will have grown to by the
    end of the century lies ahead. ``earlier`` is the snapshot a century before the first.
    ``faiths`` are the scenario's, as snapshots number them, and ``land`` gives the land at
    mesh nodes. Arrays run over ``towns``; ``on`` are the towns that stand.
    """

    def __init__(self, rows: Sequence[CenturyRows], events: Iterable[Event],
                 snapshots: Sequence[Snapshot], earlier: Snapshot | None,
                 faiths: Sequence[Identity], land: Callable[[I64], Land], *, day: int,
                 days_per_year: int, radius_km: float) -> None:
        self.day, self.days_per_year, self.radius_km = day, days_per_year, radius_km
        self.events = tuple(sorted(events, key=lambda event: (event.start, str(event.id))))
        entities = [entity for century in rows for entity in century.entities]
        found = [entity for entity in entities if entity.kind is EntityKind.TOWN
                 and entity.id.generated and entity.where.lon is not None]
        self.towns = tuple(entity.id for entity in found)
        self.kingdoms = tuple(entity.id for entity in entities
                              if entity.kind is EntityKind.KINGDOM)
        self.town_index = {town: n for n, town in enumerate(self.towns)}
        self.kingdom_index = {kingdom: n for n, kingdom in enumerate(self.kingdoms)}
        self.born = np.array([self._number(entity.born) for entity in found], dtype=np.int64)
        self.lon = np.array([entity.where.lon for entity in found], dtype=np.float64)
        self.lat = np.array([entity.where.lat for entity in found], dtype=np.float64)
        self.xyz = unit(self.lon, self.lat).reshape(-1, 3)
        self.key = np.array([key_number(town) for town in self.towns], dtype=np.uint64)
        facts: dict[Predicate, list[Fact]] = {}
        for century in rows:
            for fact in century.facts:
                facts.setdefault(fact.p, []).append(fact)
        for listed in facts.values():  # by date, on one day an end before a set
            listed.sort(key=lambda fact: (fact.at.year, fact.at.day or 0,
                                          fact.op is FactOp.SET))
        self._read_kingdoms(facts, faiths)
        self._read_towns(facts)
        self._read_snapshots(snapshots, earlier)
        self.here = self.xyz[self.on]
        self.tree = KDTree(self.here)
        self.land = land(self.node[self.on])
        self._memo: dict[str, tuple[I64, F64]] = {}

    def _number(self, date: StandardDate) -> int:
        return first_day(date, self.days_per_year)

    # The record

    def _read_kingdoms(self, facts: Mapping[Predicate, Sequence[Fact]],
                       faiths: Sequence[Identity]) -> None:
        def spells(predicate: Predicate, index: dict[Identity, int]) -> Spells:
            held = Spells(*(_none(len(self.kingdoms)) for _ in range(3)))
            for fact in facts.get(predicate, ()):
                n = self.kingdom_index.get(fact.s)
                if n is None or fact.o is None:
                    continue
                thing = index.setdefault(fact.o, len(index))
                ends = fact.op is FactOp.END
                if ends != (held.now[n] == thing):
                    continue  # what is over already, or holds already
                if held.now[n] != NONE:
                    held.before[n] = held.now[n]
                held.now[n] = NONE if ends else thing
                held.since[n] = self._number(fact.at)
            return held

        houses: dict[Identity, int] = {}
        believed = {identity: n for n, identity in enumerate(faiths)}
        self.lord = spells(Predicate.OVERLORD, dict(self.kingdom_index))
        self.house = spells(Predicate.RULED_BY, houses)
        self.creed = spells(Predicate.CREED, believed)
        self.houses, self.faiths = tuple(houses), tuple(believed)
        self.crown = np.arange(len(self.kingdoms), dtype=np.int64)  # the head of its bloc
        for _ in range(8):  # rounds that follow any chain of overlords
            lord = self.lord.now[self.crown]
            self.crown = np.where(lord != NONE, lord, self.crown)

    def _read_towns(self, facts: Mapping[Predicate, Sequence[Fact]]) -> None:
        count = len(self.towns)
        self.stands = np.zeros(count, dtype=bool)
        self.deserted = _none(count)  # the day it was given up, if it is deserted
        for fact in facts.get(Predicate.STATE, ()):
            n = self.town_index.get(fact.s)
            if n is not None and fact.op is FactOp.SET:
                self.stands[n] = fact.v == "standing"
                self.deserted[n] = NONE if self.stands[n] else self._number(fact.at)
        # A town passes when one kingdom's hold gives way to another's on the same day. One
        # that was free or deserted in between was won or settled again.
        self.held, self.former, self.passed = _none(count), _none(count), _none(count)
        self.passed_by: dict[int, Identity | None] = {}  # the event, of a town that passed
        ended: dict[int, tuple[int, int]] = {}  # the kingdom whose hold ended, and the day
        for fact in facts.get(Predicate.BELONGS_TO, ()):
            n = self.town_index.get(fact.s)
            kingdom = None if fact.o is None else self.kingdom_index.get(fact.o)
            if n is None or kingdom is None:
                continue
            at = self._number(fact.at)
            if fact.op is FactOp.END:
                if self.held[n] == kingdom:
                    ended[n], self.held[n] = (kingdom, at), NONE
                continue
            last, until = ended.pop(n, (NONE, NONE))
            was = int(self.held[n]) if self.held[n] != NONE else last if until == at else NONE
            self.held[n] = kingdom
            if was != kingdom:
                self.former[n], self.passed[n] = was, NONE if was == NONE else at
                self.passed_by[n] = fact.by
        self.capital = _none(len(self.kingdoms))
        self.capital_of = _none(count)  # the kingdom it is or was the last capital of
        for fact in facts.get(Predicate.CAPITAL_OF, ()):
            n = self.town_index.get(fact.s)
            kingdom = None if fact.o is None else self.kingdom_index.get(fact.o)
            if n is None or kingdom is None:
                continue
            if fact.op is FactOp.SET:
                self.capital[kingdom] = n
            elif self.capital[kingdom] == n:
                self.capital[kingdom] = NONE
            self.capital_of[n] = kingdom
        self.is_capital = np.zeros(count, dtype=bool)
        self.is_capital[self.capital[self.capital != NONE]] = True

    # The snapshots

    def _read_snapshots(self, snapshots: Sequence[Snapshot], earlier: Snapshot | None) -> None:
        count, order = len(self.towns), np.argsort(self.key)

        def rows_of(snapshot: Snapshot) -> tuple[I64, I64]:
            """The towns a snapshot holds and their rows in it."""
            wanted = snapshot[towns.IDENTITY]
            at = order[np.minimum(np.searchsorted(self.key, wanted, sorter=order), count - 1)]
            row = np.flatnonzero(self.key[at] == wanted)
            return at[row], row

        def beliefs(snapshot: Snapshot, node: I64) -> I64:
            """The faith at nodes: a snapshot has 0 for the old ways and else the number of
            the faith plus one."""
            return snapshot[faith.BELIEF][node].astype(np.int64) - 1

        base = snapshots[0]
        middle = np.sort(base[towns.SIZE])[len(base[towns.SIZE]) // 2]
        self.size, self.node, self.belief = np.zeros(count), _none(count), _none(count)
        self.fort, self.links = np.zeros(count, dtype=bool), np.zeros(count, dtype=np.int64)
        for snapshot in snapshots:
            at, row = rows_of(snapshot)
            new = self.node[at] == NONE
            at, row = at[new], row[new]
            # A century's snapshot holds after its last day.
            ahead = snapshot is not base and (snapshot.year + 1) * self.days_per_year > self.day
            self.size[at] = middle if ahead else snapshot[towns.SIZE][row]
            self.node[at] = snapshot[towns.NODE][row]
            self.belief[at] = beliefs(base, self.node[at])
            if snapshot is base:  # a town founded since has neither yet
                self.fort[at] = snapshot[towns.FORT][row]
                ends = np.concatenate([snapshot[towns.ROAD_A], snapshot[towns.ROAD_B]])
                self.links[at] = np.bincount(
                    ends, minlength=snapshot.table(towns.TOWN).rows)[row]
        # A town founded and given up within one century is in no snapshot: nothing is known
        # of it that could be asked for.
        self.on = np.flatnonzero(self.stands & (self.node != NONE))
        self.belief_before = np.full(count, NONE - 1, dtype=np.int64)  # did not stand
        if earlier is not None:
            at, row = rows_of(earlier)
            self.belief_before[at] = beliefs(earlier, earlier[towns.NODE][row])
        keys, code = base[lineage.IDENTITY], base[relations.CODE]
        self._hostile = np.zeros((len(keys) + 1, len(keys) + 1), dtype=bool)
        self._hostile[:-1, :-1] = code == relations.Code.HOSTILE
        row_of = {int(key): n for n, key in enumerate(keys)}
        self._code_row = np.array([  # the last row, neutral to all, is of a kingdom begun since
            row_of.get(key_number(kingdom), len(keys)) if kingdom.generated else len(keys)
            for kingdom in (self.kingdoms[n] for n in self.crown)], dtype=np.int64)

    # What tests share

    def chord(self, km: float) -> float:
        """The straight line under a distance along the ground, on a sphere of radius 1."""
        return float(2 * np.sin(min(km / self.radius_km, np.pi) / 2))

    def km(self, chord: Any) -> Any:
        return 2 * self.radius_km * np.arcsin(np.minimum(np.asarray(chord) / 2, 1.0))

    def between(self, a: int, b: int) -> float:
        """The distance between two towns in km."""
        return float(self.km(np.linalg.norm(self.xyz[a] - self.xyz[b])))

    def within(self, point: F64, km: float) -> I64:
        """The standing towns within ``km`` of a point, as rows of ``on``, in order."""
        return np.sort(np.array(self.tree.query_ball_point(point, self.chord(km)),
                                dtype=np.int64))

    def of_kingdom(self, values: NDArray[Any], none: Any = NONE) -> NDArray[Any]:
        """For each standing town the value of its kingdom, ``none`` where it has none."""
        return np.append(values, none)[self.held[self.on]]  # -1 takes the last

    def years(self, day: I64, since: I64) -> F64:
        """For each standing town the years from a day to ``since``, nan without a day. What
        happened after ``since`` has just happened."""
        return np.where(day == NONE, np.nan, np.maximum(since - day, 0) / self.days_per_year)

    def nearest(self, name: str, suits: Callable[[I64, I64], B]) -> tuple[I64, F64]:
        """For each standing town the nearest other one within ``NEAR_KM`` that suits it, and
        its distance. Ever more of the nearest towns are looked at, since where they stand
        close many lie within that. The answer is kept under ``name``."""
        if name not in self._memo:
            count = len(self.on)
            town, far = _none(count), np.full(count, np.inf)
            left, k = np.arange(count), min(33, count)
            while len(left):
                tree: Any = self.tree  # its stub knows no list of neighbours
                chord, other = tree.query(self.here[left], k=np.arange(1, k + 1))
                km = self.km(chord)
                ok = (other != left[:, None]) & (km <= NEAR_KM) & suits(left[:, None], other)
                line, first = np.flatnonzero(ok.any(axis=1)), ok.argmax(axis=1)
                town[left[line]] = self.on[other[line, first[line]]]
                far[left[line]] = km[line, first[line]]
                left = left[~ok.any(axis=1) & (km[:, -1] < NEAR_KM)] if k < count else left[:0]
                k = min(4 * k, count)
            self._memo[name] = town, far
        return self._memo[name]

    def next_to(self, town: int) -> int:
        """The standing town nearest to one, at any distance."""
        chord, rows = self.tree.query(self.xyz[town], k=2)
        beside = [int(self.on[row]) for row in rows[np.isfinite(chord)]]
        return next((other for other in beside if other != town), NONE)

    def hostile(self, a: I64, b: I64) -> B:
        """Whether kingdoms, or the heads of their blocs, are hostile; -1 is no kingdom."""
        row = np.append(self._code_row, len(self._hostile) - 1)
        return self._hostile[row[a], row[b]]

    def other_faith(self) -> tuple[I64, F64]:
        """For each standing town with a faith the nearest one with another, at any distance.
        The old ways are none."""
        if "other_faith" not in self._memo:
            belief = self.belief[self.on]
            town, far = _none(len(belief)), np.full(len(belief), np.inf)
            for own in np.unique(belief[belief != NONE]):  # few faiths: a tree for each
                mine = np.flatnonzero(belief == own)
                rest = np.flatnonzero((belief != own) & (belief != NONE))
                if len(rest):
                    chord, n = KDTree(self.here[rest]).query(self.here[mine])
                    town[mine], far[mine] = self.on[rest[n]], self.km(chord)
            self._memo["other_faith"] = town, far
        return self._memo["other_faith"]

    def spot(self, event: Event) -> F64 | None:
        """Where an event happens: its position, else that of the town it is at."""
        where = event.where
        if where.lon is not None:
            return unit(where.lon, where.lat)
        n = None if where.at is None else self.town_index.get(where.at)
        return None if n is None else self.xyz[n]

    def end(self, event: Event) -> int:
        """The first day on which an event no longer goes on."""
        return self._number(event_end(event, self.days_per_year))


# The tests


@dataclass(frozen=True, eq=False)
class Answer:
    """The standing towns that pass, and by name what was found for each."""

    ok: B
    found: Mapping[str, I64]


class Form(Enum):
    """What the argument of a test is, in words."""

    RANGE = "a range, [from, to] or [from]"
    KM = "a distance in km"
    NEAR = f"a distance of at most {NEAR_KM:g} km"
    FLAG = "true or false"
    TRUE = "true"
    KINDS = "a list of event kinds"
    EVENT = "a table of kinds, km and years"
    FAITH = "one of court, other, old and book"


@dataclass(frozen=True)
class Test:
    """A test: how it is answered (the towns, its argument and the day for each town spans
    are counted from), the form of its argument, what it binds, and whether only a town in
    a kingdom can pass."""

    answer: Callable[[Places, Any, I64], tuple[B, Mapping[str, I64]]]
    form: Form
    binds: tuple[str, ...] = ()
    in_kingdom: bool = False


def _in(values: NDArray[Any], span: Sequence[float]) -> B:
    ok = values >= span[0]  # nan is in no range
    return ok & (values < span[1]) if len(span) == 2 else ok


def _of_town(value: Callable[[Places], NDArray[Any]]
             ) -> Callable[[Places, Any, I64], tuple[B, Mapping[str, I64]]]:
    """A test on one number or one yes or no of a town."""
    def answer(p: Places, wanted: Any, _: I64) -> tuple[B, Mapping[str, I64]]:
        found = value(p)
        return (found == wanted if isinstance(wanted, bool) else _in(found, wanted)), {}

    return answer


def _age(p: Places, span: Any, since: I64) -> tuple[B, Mapping[str, I64]]:
    return _in(p.years(p.born[p.on], since), span), {}


def _old_capital(p: Places, _: Any, __: I64) -> tuple[B, Mapping[str, I64]]:
    of = p.capital_of[p.on]
    return (of != NONE) & ~p.is_capital[p.on], {"old_kingdom": of}


def _next(p: Places, km: float, _: I64) -> tuple[B, Mapping[str, I64]]:
    town, far = p.nearest("next", lambda _, others: np.ones(others.shape, dtype=bool))
    return far <= km, {"next": town}


def _ruin(p: Places, km: float, _: I64) -> tuple[B, Mapping[str, I64]]:
    left = np.flatnonzero(p.deserted != NONE)
    if not len(left):
        return np.zeros(len(p.on), dtype=bool), {"ruin": _none(len(p.on))}
    chord, n = KDTree(p.xyz[left]).query(p.here)
    return p.km(chord) <= km, {"ruin": left[n]}


def _taken(p: Places, span: Any, since: I64) -> tuple[B, Mapping[str, I64]]:
    return ((p.held[p.on] != NONE) & _in(p.years(p.passed[p.on], since), span),
            {"former": p.former[p.on]})


def _client(p: Places, wanted: bool, _: I64) -> tuple[B, Mapping[str, I64]]:
    lord = p.of_kingdom(p.lord.now)
    return (p.held[p.on] != NONE) & ((lord != NONE) == wanted), {"overlord": lord}


def _spell(spells: Callable[[Places], Spells], name: str
           ) -> Callable[[Places, Any, I64], tuple[B, Mapping[str, I64]]]:
    """A test on how long what a kingdom has now has followed what it had before."""
    def answer(p: Places, span: Any, since: I64) -> tuple[B, Mapping[str, I64]]:
        of = spells(p)
        before = p.of_kingdom(of.before)
        return ((p.of_kingdom(of.now) != NONE) & (before != NONE)
                & _in(p.years(p.of_kingdom(of.since), since), span), {name: before})

    return answer


def _border(p: Places, km: float, _: I64) -> tuple[B, Mapping[str, I64]]:
    held = p.held[p.on]
    town, far = p.nearest("border", lambda own, others: (held[own] != NONE)
                          & (held[others] != NONE) & (held[own] != held[others]))
    return far <= km, {"over": town, "neighbour": np.append(p.held, NONE)[town]}


def _enemy(p: Places, km: float, _: I64) -> tuple[B, Mapping[str, I64]]:
    held = p.held[p.on]
    town, far = p.nearest("enemy", lambda own, others: p.hostile(held[own], held[others]))
    return far <= km, {"over": town, "neighbour": np.append(p.held, NONE)[town]}


def _faith(p: Places, wanted: str, _: I64) -> tuple[B, Mapping[str, I64]]:
    belief, court = p.belief[p.on], p.of_kingdom(p.creed.now)
    ok = {"court": (court != NONE) & (belief == court), "other": (court != NONE)
          & (belief != court), "old": belief == NONE, "book": belief != NONE}[wanted]
    return ok, {"court_faith": court}


def _faith_border(p: Places, km: float, _: I64) -> tuple[B, Mapping[str, I64]]:
    town, far = p.other_faith()
    return far <= km, {"over_faith": town, "other_faith": np.append(p.belief, NONE)[town]}


def _faith_grows(p: Places, span: Any, _: I64) -> tuple[B, Mapping[str, I64]]:
    town, _far = p.other_faith()
    other = np.append(p.belief, NONE)[town]
    grown = np.full(len(other), np.nan)
    for own in np.unique(other[other != NONE]):
        rows = np.flatnonzero(other == own)

        def count(belief: I64, own: Any = own, rows: I64 = rows) -> I64:
            holds = np.flatnonzero(belief[p.on] == own)
            if not len(holds):
                return np.zeros(len(rows), dtype=np.int64)
            return KDTree(p.here[holds]).query_ball_point(
                p.here[rows], p.chord(GROWS_KM), return_length=True)

        now, then = count(p.belief), count(p.belief_before)
        # A faith that is new there has as many times the towns as it has towns.
        grown[rows] = now / np.maximum(then, 1)
    return _in(grown, span), {}


def _faith_share(p: Places, span: Any, _: I64) -> tuple[B, Mapping[str, I64]]:
    held, size = p.held[p.on], p.size[p.on]
    court, kingdoms = p.of_kingdom(p.creed.now), len(p.kingdoms)
    ruled, own = held != NONE, (court != NONE) & (p.belief[p.on] == court)
    people = np.bincount(held[ruled], size[ruled], kingdoms)
    share = np.bincount(held[own], size[own], kingdoms) / np.maximum(people, 1e-9)
    return (court != NONE) & _in(p.of_kingdom(share, np.nan), span), {}


def _event(p: Places, wanted: Any, since: I64) -> tuple[B, Mapping[str, I64]]:
    found, best = _none(len(p.on)), np.full(len(p.on), np.inf)
    reach = max(wanted["km"], AT_KM)
    for n, event in enumerate(p.events):
        spot = p.spot(event) if event.kind.value in wanted["kinds"] else None
        if spot is None:
            continue
        rows = p.within(spot, reach)
        years = np.maximum(since[rows] - first_day(event.start, p.days_per_year), 0)
        chord = np.linalg.norm(p.here[rows] - spot, axis=1)
        hit = _in(years / p.days_per_year, wanted["years"]) & (chord < best[rows])
        found[rows[hit]], best[rows[hit]] = n, chord[hit]
    return found != NONE, {"event": found}


def _under(p: Places, kinds: Any, _: I64) -> tuple[B, Mapping[str, I64]]:
    found = _none(len(p.on))
    for n, event in enumerate(p.events):
        if event.kind.value in kinds and event.where.km is not None and p.end(event) > p.day:
            spot = p.spot(event)
            if spot is not None:
                found[p.within(spot, event.where.km)] = n
    return found != NONE, {"under": found}


TESTS: Mapping[str, Test] = MappingProxyType({
    "size": Test(_of_town(lambda p: p.size[p.on]), Form.RANGE),
    "age": Test(_age, Form.RANGE),
    "capital": Test(_of_town(lambda p: p.is_capital[p.on]), Form.FLAG, in_kingdom=True),
    "stronghold": Test(_of_town(lambda p: p.fort[p.on]), Form.FLAG),
    "held": Test(_of_town(lambda p: p.held[p.on] != NONE), Form.FLAG, in_kingdom=True),
    "old_capital": Test(_old_capital, Form.TRUE, ("old_kingdom",)),
    "roads": Test(_of_town(lambda p: p.links[p.on]), Form.RANGE),
    "next": Test(_next, Form.NEAR, ("next",)),
    "ruin": Test(_ruin, Form.KM, ("ruin",)),
    "taken": Test(_taken, Form.RANGE, ("former",), in_kingdom=True),
    "client": Test(_client, Form.FLAG, ("overlord",), in_kingdom=True),
    "house": Test(_spell(lambda p: p.house, "old_house"), Form.RANGE, ("old_house",), True),
    "creed": Test(_spell(lambda p: p.creed, "old_faith"), Form.RANGE, ("old_faith",), True),
    "border": Test(_border, Form.NEAR, ("over", "neighbour"), in_kingdom=True),
    "enemy": Test(_enemy, Form.NEAR, ("over", "neighbour"), in_kingdom=True),
    "faith": Test(_faith, Form.FAITH, ("court_faith",), in_kingdom=True),
    "faith_border": Test(_faith_border, Form.KM, ("over_faith", "other_faith")),
    "faith_grows": Test(_faith_grows, Form.RANGE),
    "faith_share": Test(_faith_share, Form.RANGE, in_kingdom=True),
    "event": Test(_event, Form.EVENT, ("event",)),
    "under": Test(_under, Form.KINDS, ("under",)),
    "river": Test(_of_town(lambda p: p.land.river_m3_s), Form.RANGE),
    "coast": Test(_of_town(lambda p: p.land.coast_km), Form.RANGE),
    "lake": Test(_of_town(lambda p: p.land.lake), Form.TRUE),
    "relief": Test(_of_town(lambda p: p.land.relief_m), Form.RANGE),
    "volcano": Test(_of_town(lambda p: p.land.volcano_km), Form.RANGE),
    "warm": Test(_of_town(lambda p: p.land.warm_c), Form.RANGE),
    "cold": Test(_of_town(lambda p: p.land.cold_c), Form.RANGE),
    "rain": Test(_of_town(lambda p: p.land.rain_mm), Form.RANGE),
    "wet": Test(_of_town(lambda p: p.land.wet), Form.RANGE),
    "rains": Test(_of_town(lambda p: p.land.wetter_half), Form.RANGE),
})
"""Every test that can be asked of a town (LW-K1, "The tests")."""

ANY, NOT = "any", "not"
_KINGLESS = ("old", "book")  # what ``faith`` asks without a court


def ask(places: Places, tests: Mapping[str, object], since: I64) -> Answer:
    """The standing towns for which every test of a table holds. ``any`` holds where one of
    its tables does and binds what each of them binds, from the first that holds; ``not``
    where its table does not, and binds nothing."""
    ok = np.ones(len(places.on), dtype=bool)
    found: dict[str, I64] = {}
    for name, argument in tests.items():
        if name == ANY:
            answers = [ask(places, table, since) for table in _tables(argument)]
            some = np.zeros(len(ok), dtype=bool)
            for slot in set.intersection(*(set(answer.found) for answer in answers)):
                found[slot] = _none(len(ok))
            for answer in answers:
                new = answer.ok & ~some
                for slot in set(answer.found) & set(found):
                    found[slot] = np.where(new, answer.found[slot], found[slot])
                some |= answer.ok
            ok &= some
        elif name == NOT:
            ok &= ~ask(places, cast(Mapping[str, object], argument), since).ok
        else:
            passed, bound = TESTS[name].answer(places, argument, since)
            ok &= passed
            found |= bound
    return Answer(ok, found)


def _tables(value: object) -> Sequence[Mapping[str, object]]:
    return cast(Sequence[Mapping[str, object]], value)


def check(tests: object, where: str = "tests") -> None:
    """Refuse a table of tests that ``ask`` could not answer, with the place of the fault."""
    if not isinstance(tests, Mapping):
        raise ValueError(f"{where}: expected a table of tests.")
    if not tests and where != "tests":
        raise ValueError(f"{where}: an empty table holds everywhere.")
    for name, argument in cast(Mapping[str, object], tests).items():
        if name == ANY:
            if not isinstance(argument, Sequence) or isinstance(argument, str) or not argument:
                raise ValueError(f"{where}.{name}: expected a list of tables of tests.")
            for n, table in enumerate(cast(Sequence[object], argument)):
                check(table, f"{where}.{name}[{n}]")
        elif name == NOT:
            check(argument, f"{where}.{name}")
        elif name not in TESTS:
            raise ValueError(f"{where}.{name} is no test.")
        elif not _fits(argument, TESTS[name].form):
            raise ValueError(f"{where}.{name}: expected {TESTS[name].form.value}, not "
                             f"{argument!r}.")


def _number(value: object) -> bool:
    return isinstance(value, int | float) and not isinstance(value, bool) and isfinite(value)


def _fits(value: object, form: Form) -> bool:
    if form in (Form.KM, Form.NEAR):
        return _number(value) and 0 <= cast(float, value) <= (
            NEAR_KM if form is Form.NEAR else np.inf)
    if form in (Form.FLAG, Form.TRUE):
        return isinstance(value, bool) and (value or form is Form.FLAG)
    if form is Form.FAITH:
        return value in ("court", "other", "old", "book")
    if form is Form.EVENT:
        table = cast(Mapping[str, object], value) if isinstance(value, Mapping) else {}
        return set(table) == {"kinds", "km", "years"} and _fits(table["kinds"], Form.KINDS) \
            and _fits(table["km"], Form.KM) and _fits(table["years"], Form.RANGE)
    items = list(cast(Sequence[object], value)) if isinstance(value, Sequence) else []
    if form is Form.KINDS:
        return bool(items) and all(
            isinstance(item, str) and item in {kind.value for kind in EventKind}
            for item in items)
    return len(items) in (1, 2) and all(map(_number, items)) \
        and (len(items) == 1 or cast(float, items[0]) < cast(float, items[1]))


def binds(tests: Mapping[str, object]) -> frozenset[str]:
    """What a table of tests binds wherever it holds."""
    out: set[str] = set()
    for name, argument in tests.items():
        if name == ANY:
            out |= frozenset.intersection(*(binds(table) for table in _tables(argument)))
        elif name != NOT and argument is not False and argument not in _KINGLESS:
            out |= set(TESTS[name].binds)
    return frozenset(out)


def in_kingdom(tests: Mapping[str, object]) -> bool:
    """Whether a table of tests holds in towns of a kingdom only."""
    return any(all(map(in_kingdom, _tables(argument))) if name == ANY
               else name != NOT and TESTS[name].in_kingdom and argument not in _KINGLESS
               and (argument is not False or name == "client")
               for name, argument in tests.items())
