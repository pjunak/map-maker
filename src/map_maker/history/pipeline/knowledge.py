# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false
# pyright: reportUnknownArgumentType=false, reportMissingTypeStubs=false
"""The levels of every row of a history for one observer (ADR-0166; LW-G1).

An **observer** is one or more home towns, a date, and optionally a people, a faith, a
kingdom and orders that replace those of every home. Its knowledge of each row comes from
the formula of ``domain/knowledge.py`` with these terms:

- **Hours.** One search per home over the snapshot at or before the date: its roads and
  sea lanes, and a walk at ``walk_kmh`` from every town to its ``nearest_towns`` nearest
  towns of the same landmass, so that the towns of a landmass form one part of the
  network however few roads they have (the snapshot keeps only roads of class 2 and
  more). A point takes the least, over the nearest towns of its part (the part of its
  nearest town), of a town's hours plus the great-circle distance at ``walk_kmh``; a
  point of a part that holds no home takes the great-circle distance from the home at
  ``unjoined_kmh``, and is at most a rumour ("no road, no news").
- **Weights.** The people of a town, the land of a kingdom, the kingdoms of a house or a
  league, the believers of a faith and the people of a people, per snapshot; an entity
  counts as it is now and at its greatest up to the date, and the higher level wins.
- **Bonds** per home: its kingdom, its largest people and its kingdom's creed at the date
  (or the observer's), when the row names them or they held the row's place at its date.
- **Secrecy** from the tables, the scenario's ``knowledge.rows`` and the latest
  ``knowledge`` effect up to the date.

What a row's place was at its date, and the weights per snapshot, do not depend on the
observer: they are worked out once per build (``Weights``) and kept beside it as a
cache. Nothing is stored in the build.
"""

from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from math import isfinite
from types import MappingProxyType
from typing import Any

import numpy as np
from numpy.typing import NDArray
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import KDTree

from map_maker.history.domain.dates import StandardDate
from map_maker.history.domain.ids import Identity, generated_of, key_number
from map_maker.history.domain.knowledge import (
    BEGINS_ENDS,
    CLIENTS_BONUS,
    FIXED,
    PART_OF,
    REIGN,
    SECRET_MEMBERSHIP,
    STRONGHOLD_ALONE,
    WEIGHT,
    WEIGHTED_KINDS,
    KnowledgeSettings,
    Level,
    after,
    caps,
    clamp_share,
    event_end,
    event_rule,
    event_secrecy,
    fixed_importance,
    holds_at,
    levels_of,
    named_by,
    people_importance,
    scores,
    settled,
    table_secrecy,
    years_between,
)
from map_maker.history.domain.record import (
    AGAIN,
    ENDS,
    Entity,
    EntityKind,
    Event,
    Fact,
    Lever,
    Origin,
    Place,
    Predicate,
)
from map_maker.history.domain.scenario import CauseKind, Scenario
from map_maker.history.domain.state import Snapshot
from map_maker.history.pipeline.graphs import least_cost
from map_maker.history.pipeline.telling import so_far, under_way

type B = NDArray[np.bool_]
type F64 = NDArray[np.float64]
type I8 = NDArray[np.int8]
type I32 = NDArray[np.int32]
type I64 = NDArray[np.int64]

NEAREST_QUERY = 32  # towns asked for a point, of which the nearest of its part count
SECRET_CAUSES = frozenset({CauseKind.DIVINE, CauseKind.UNEXPLAINED})


# The planet


@dataclass(frozen=True, eq=False)
class KnowledgePlanet:
    """What knowledge reads of a planet build: its radius, the unit vector of every mesh
    node, its land and the landmass of each land node (-1 at sea)."""

    radius_km: float
    xyz: F64
    land: B
    landmass: I32

    def __post_init__(self) -> None:
        if not (isfinite(self.radius_km) and self.radius_km > 0):
            raise ValueError("A planet's radius must be positive.")
        if self.xyz.ndim != 2 or self.xyz.shape[1] != 3:
            raise ValueError("Mesh nodes are unit vectors, one row each.")
        if self.land.shape != (len(self.xyz),) or self.landmass.shape != (len(self.xyz),):
            raise ValueError("Land and landmasses need one value per mesh node.")


def landmasses(triangles: I64, land: B) -> I32:
    """The landmass of every land node (by its first node), -1 at sea: land nodes joined by
    an edge of a triangle."""
    n = len(land)
    a = np.concatenate((triangles[:, 0], triangles[:, 1], triangles[:, 2]))
    b = np.concatenate((triangles[:, 1], triangles[:, 2], triangles[:, 0]))
    keep = land[a] & land[b]
    graph = coo_matrix((np.ones(int(keep.sum()), dtype=np.int8), (a[keep], b[keep])),
                       shape=(n, n)).tocsr()
    _, labels = connected_components(graph, directed=False)
    labels = labels.astype(np.int32)
    return np.where(land, labels, -1).astype(np.int32)


def unit(lon: float | F64, lat: float | F64) -> F64:
    phi, lam = np.radians(lat), np.radians(lon)
    return np.stack((np.cos(phi) * np.cos(lam), np.cos(phi) * np.sin(lam), np.sin(phi)), axis=-1)


def great_circle_km(a: F64, b: F64, radius_km: float) -> F64:
    """Great-circle distances between unit vectors, row by row (or one against many)."""
    dots = np.clip(np.sum(a * b, axis=-1), -1.0, 1.0)
    return np.arccos(dots) * radius_km


# The record in memory


@dataclass(frozen=True, eq=False)
class Record:
    """Every row of a build: entities and events by identity with their century folder,
    and the facts in file order."""

    entities: Mapping[Identity, Entity]
    events: Mapping[Identity, Event]
    facts: tuple[Fact, ...]
    centuries: tuple[int, ...]

    @classmethod
    def of(cls, centuries: Iterable[tuple[int, Sequence[Entity], Sequence[Event],
                                          Sequence[Fact]]]) -> Record:
        entities: dict[Identity, Entity] = {}
        events: dict[Identity, Event] = {}
        facts: list[Fact] = []
        years: list[int] = []
        for year, century_entities, century_events, century_facts in centuries:
            years.append(year)
            for entity in century_entities:
                if entity.id in entities:
                    raise ValueError(f"{entity.id} has two rows in the record.")
                entities[entity.id] = entity
            for event in century_events:
                if event.id in events:
                    raise ValueError(f"{event.id} has two rows in the record.")
                events[event.id] = event
            facts += century_facts
        return cls(MappingProxyType(entities), MappingProxyType(events), tuple(facts),
                   tuple(years))


def _column(snapshot: Snapshot, table: str, column: str, dtype: Any) -> NDArray[Any]:
    found = snapshot.tables.get(table)
    if found is None or column not in found.columns:
        return np.zeros(0, dtype=dtype)
    return np.asarray(found.columns[column]).astype(dtype, copy=False)


def snapshot_year(year: int, years: Sequence[int]) -> int:
    """The snapshot at or before a year; before the first, the first."""
    found = [y for y in years if y <= year]
    return found[-1] if found else years[0]


# Weights: the part of knowledge that does not depend on the observer


@dataclass(frozen=True, eq=False)
class Weights:
    """Per snapshot, the people behind every weighted entity (NaN where it is absent)
    and whether a kingdom had clients; per entity and event, the kingdom that held its
    place at its date and that kingdom's creed (a faith's number; 0 none); per event its
    W, the people it touched; per mesh node its landmass."""

    years: tuple[int, ...]
    ids: tuple[Identity, ...]
    weight: F64
    clients: B
    row_ids: tuple[Identity, ...]
    row_kingdom: tuple[Identity | None, ...]
    row_creed: NDArray[np.int16]
    row_weight: F64
    row_node: I64
    index: Mapping[Identity, int] = field(init=False)
    row_index: Mapping[Identity, int] = field(init=False)

    def __post_init__(self) -> None:
        if self.weight.shape != (len(self.ids), len(self.years)) \
                or self.clients.shape != self.weight.shape:
            raise ValueError("Weights need one value per entity and snapshot.")
        rows = len(self.row_ids)
        if len(self.row_kingdom) != rows or self.row_creed.shape != (rows,) \
                or self.row_weight.shape != (rows,) or self.row_node.shape != (rows,):
            raise ValueError("Row places need one value per row.")
        object.__setattr__(self, "index", MappingProxyType(
            {identity: n for n, identity in enumerate(self.ids)}))
        object.__setattr__(self, "row_index", MappingProxyType(
            {identity: n for n, identity in enumerate(self.row_ids)}))


class _Snap:
    """The tables of one snapshot that knowledge reads, by name."""

    def __init__(self, snapshot: Snapshot) -> None:
        self.year = snapshot.year
        self.people = _column(snapshot, "place", "people", np.float64)
        self.node_kingdom = _column(snapshot, "place", "kingdom", np.int64)
        self.belief = _column(snapshot, "place", "belief", np.int64)
        self.kingdom_number = _column(snapshot, "kingdom", "identity", np.uint64)
        self.kingdom_ids = [generated_of(EntityKind.KINGDOM, int(n))
                            for n in self.kingdom_number.tolist()]
        self.lord = _column(snapshot, "kingdom", "lord", np.int64)
        self.creed = _column(snapshot, "kingdom", "creed", np.int64)
        self.house = _column(snapshot, "kingdom", "house", np.uint64)
        self.capital = _column(snapshot, "kingdom", "capital", np.int64)
        self.league_of = _column(snapshot, "kingdom", "league", np.int64)
        self.league_first = _column(snapshot, "league", "first", np.int64)
        self.league_key = _column(snapshot, "league", "key", np.uint64)
        self.town_node = _column(snapshot, "town", "node", np.int64)
        self.town_size = _column(snapshot, "town", "size", np.float64)
        self.town_kingdom = _column(snapshot, "town", "kingdom", np.int64)
        self.town_ids = [generated_of(EntityKind.TOWN, int(n))
                         for n in _column(snapshot, "town", "identity", np.uint64).tolist()]
        self.high_node = _column(snapshot, "faith_high", "node", np.int64)
        self.high_faith = _column(snapshot, "faith_high", "faith", np.int64)
        self.holy = _column(snapshot, "faith", "holy", np.int64)
        self.stronghold_node = _column(snapshot, "stronghold", "node", np.int64)
        self.road_a = _column(snapshot, "road", "a", np.int64)
        self.road_b = _column(snapshot, "road", "b", np.int64)
        self.road_hours = _column(snapshot, "road", "hours", np.float64)
        kingdoms = len(self.kingdom_ids)
        if len(self.people) and kingdoms:
            held = self.node_kingdom >= 0
            self.land = np.bincount(self.node_kingdom[held], weights=self.people[held],
                                    minlength=kingdoms)[:kingdoms]
        else:
            self.land = np.zeros(kingdoms)
        self.has_clients = np.zeros(kingdoms, dtype=bool)
        lords = self.lord[(self.lord >= 0) & (self.lord < kingdoms)]
        self.has_clients[lords] = True
        self.town_index = {identity: t for t, identity in enumerate(self.town_ids)}
        self.kingdom_index = {identity: k for k, identity in enumerate(self.kingdom_ids)}

    def faith_believers(self, faiths: int) -> F64:
        if not len(self.belief):
            return np.zeros(faiths + 1)
        held = self.belief >= 0
        return np.bincount(self.belief[held], weights=self.people[held],
                           minlength=faiths + 1)[:faiths + 1]

    def weights(self, scenario: Scenario) -> dict[Identity, tuple[float, bool]]:
        """The people behind every weighted entity of this snapshot."""
        found: dict[Identity, tuple[float, bool]] = {}
        for t, identity in enumerate(self.town_ids):
            found[identity] = (float(self.town_size[t]), False)
        for k, identity in enumerate(self.kingdom_ids):
            found[identity] = (float(self.land[k]), bool(self.has_clients[k]))
        houses: dict[int, float] = {}
        for k, number in enumerate(self.house.tolist()):
            if number:
                houses[number] = houses.get(number, 0.0) + float(self.land[k])
        for number, people in houses.items():
            found[generated_of(EntityKind.HOUSE, number)] = (people, False)
        for first, key in zip(self.league_first.tolist(), self.league_key.tolist(), strict=True):
            members = self.league_of == first
            found[generated_of(EntityKind.LEAGUE, key)] = (float(self.land[members].sum()), False)
        believers = self.faith_believers(len(scenario.faiths))
        for f, faith in enumerate(scenario.faiths, start=1):
            found[faith.id] = (float(believers[f]), False)
        everyone = float(self.people.sum())
        for n, race in enumerate(scenario.races):
            # One people per place until several peoples share the land (track H): the
            # reference people holds every place.
            for m, people in enumerate(race.peoples):
                found[people.id] = (everyone if n == 0 and m == 0 else 0.0, False)
            found[race.id] = (everyone if n == 0 else 0.0, False)
        return found


def _point_of(place: Place, positions: Callable[[Identity], F64 | None]) -> F64 | None:
    """A place's point as a unit vector: its position, its entity's, or the centre of its
    circle; cells by their mean direction."""
    if place.lon is not None and place.lat is not None:
        return unit(place.lon, place.lat)
    if place.at is not None:
        return positions(place.at)
    if place.cells:
        from map_maker.history.domain.knowledge import cell_centre

        found = np.array([unit(*cell_centre(cell)) for cell in place.cells]).sum(axis=0)
        norm = float(np.linalg.norm(found))
        return found / norm if norm > 0 else None
    return None


class Points:
    """The point of every entity of the record as a unit vector, following ``at``."""

    def __init__(self, record: Record) -> None:
        self._record = record
        self._cache: dict[Identity, F64 | None] = {}

    def __call__(self, identity: Identity) -> F64 | None:
        if identity in self._cache:
            return self._cache[identity]
        self._cache[identity] = None  # a place that leads back to itself has none
        entity = self._record.entities.get(identity)
        found = None if entity is None else _point_of(entity.where, self)
        self._cache[identity] = found
        return found

    def of_event(self, event: Event) -> F64 | None:
        return _point_of(event.where, self)


def _row_point(row: Entity | Event, points: Points) -> F64 | None:
    return points(row.id) if isinstance(row, Entity) else points.of_event(row)


def _row_date(row: Entity | Event) -> StandardDate:
    return row.born if isinstance(row, Entity) else row.start


def _event_weight(event: Event, snap: _Snap, weights: Mapping[Identity, tuple[float, bool]],
                  tree: KDTree | None, radius_km: float) -> float:
    """W of an event: the people of the target of its first effect (an entity's weight,
    the people of a circle), else of its first participant, at its snapshot."""
    def of(identity: Identity | None) -> float | None:
        if identity is None:
            return None
        found = weights.get(identity)
        return None if found is None else found[0]

    if event.effects:
        target = event.effects[0].target
        if isinstance(target, Identity):
            found = of(target)
            if found is not None:
                return found
        else:
            found = of(target.at)
            if found is not None:
                return found
            if target.km is not None and tree is not None and len(snap.people) \
                    and target.lon is not None and target.lat is not None:
                chord = 2 * np.sin(target.km / radius_km / 2)
                nodes = tree.query_ball_point(unit(target.lon, target.lat), chord)
                return float(snap.people[np.asarray(nodes, dtype=np.int64)].sum())
    for participant in event.who:
        found = of(participant.id)
        if found is not None:
            return found
    return 0.0


def make_weights(record: Record, scenario: Scenario, snapshots: Callable[[int], Snapshot],
                 planet: KnowledgePlanet) -> Weights:
    """The weights of every snapshot and the place of every row at its date, reading one
    snapshot at a time."""
    years = record.centuries
    if not years:
        raise ValueError("A history without centuries has no knowledge.")
    tree = KDTree(planet.xyz)
    points = Points(record)
    rows: list[Entity | Event] = [*record.entities.values(), *record.events.values()]
    by_snapshot: dict[int, list[int]] = {}
    for n, row in enumerate(rows):
        by_snapshot.setdefault(snapshot_year(_row_date(row).year, years), []).append(n)
    row_kingdom: list[Identity | None] = [None] * len(rows)
    row_creed = np.zeros(len(rows), dtype=np.int16)
    row_weight = np.full(len(rows), np.nan)
    row_node = np.full(len(rows), -1, dtype=np.int64)
    per_year: list[dict[Identity, tuple[float, bool]]] = []
    for year in years:
        snap = _Snap(snapshots(year))
        found = snap.weights(scenario)
        per_year.append(found)
        chosen = by_snapshot.get(year, [])
        located = [(n, point) for n in chosen
                   if (point := _row_point(rows[n], points)) is not None]
        if located and len(snap.node_kingdom):
            nodes = np.asarray(tree.query(np.array([p for _, p in located]))[1], dtype=np.int64)
            for (n, _), node in zip(located, nodes.tolist(), strict=True):
                row_node[n] = node
                k = int(snap.node_kingdom[node])
                if 0 <= k < len(snap.kingdom_ids):
                    row_kingdom[n] = snap.kingdom_ids[k]
                    row_creed[n] = int(snap.creed[k]) if len(snap.creed) else 0
        for n in chosen:
            row = rows[n]
            if isinstance(row, Event):
                row_weight[n] = _event_weight(row, snap, found, tree, planet.radius_km)
    ids = sorted({identity for found in per_year for identity in found}, key=str)
    index = {identity: n for n, identity in enumerate(ids)}
    weight = np.full((len(ids), len(years)), np.nan)
    clients = np.zeros((len(ids), len(years)), dtype=bool)
    for y, found in enumerate(per_year):
        for identity, (people, bonus) in found.items():
            weight[index[identity], y] = people
            clients[index[identity], y] = bonus
    return Weights(tuple(years), tuple(ids), weight, clients, tuple(row.id for row in rows),
                   tuple(row_kingdom), row_creed, row_weight, row_node)


def weights_at(weights: Weights, state: Snapshot, began: int, present: int, scenario: Scenario
               ) -> Weights:
    """The weights a campaign reads: those of the snapshots before the year it ``began`` in, and
    in the year of its present those of its own state. What a thing weighs in a later snapshot
    of the build is ahead of the campaign, or was changed by it."""
    old = [y for y, year in enumerate(weights.years) if year < began]
    now = _Snap(state).weights(scenario)
    ids = (*weights.ids, *sorted(now.keys() - weights.index.keys(), key=str))
    weight = np.full((len(ids), len(old) + 1), np.nan)
    clients = np.zeros(weight.shape, dtype=bool)
    weight[:len(weights.ids), :-1] = weights.weight[:, old]
    clients[:len(weights.ids), :-1] = weights.clients[:, old]
    for n, identity in enumerate(ids):
        weight[n, -1], clients[n, -1] = now.get(identity, (np.nan, False))
    return replace(weights, years=(*(weights.years[y] for y in old), present), ids=ids,
                   weight=weight, clients=clients)


# The observer


@dataclass(frozen=True)
class Observer:
    """One or more home towns and a date; a people, a faith, a kingdom and orders, when
    given, replace those of every home. The source is ``common`` (LW-G2 adds others)."""

    homes: tuple[Identity, ...]
    date: StandardDate
    people: Identity | None = None
    faith: Identity | None = None
    kingdom: Identity | None = None
    orders: tuple[Identity, ...] = ()

    def __post_init__(self) -> None:
        if not self.homes:
            raise ValueError("An observer needs at least one home town.")
        if len(set(self.homes)) != len(self.homes):
            raise ValueError("A home town is listed twice.")
        for home in self.homes:
            if home.kind != EntityKind.TOWN:
                raise ValueError(f"A home is a town, not {home}.")
        for given, kind in ((self.people, EntityKind.PEOPLE), (self.faith, EntityKind.FAITH),
                            (self.kingdom, EntityKind.KINGDOM)):
            if given is not None and given.kind != kind:
                raise ValueError(f"{given} is not a {kind}.")
        for order in self.orders:
            if order.kind != EntityKind.ORDER:
                raise ValueError(f"{order} is not an order.")


@dataclass(frozen=True)
class Home:
    """What a home gives the observer at the date: its kingdom, its largest people and
    its kingdom's creed, each replaced by the observer's when given."""

    town: Identity
    kingdom: Identity | None
    people: Identity | None
    faith: Identity | None


# Hours


class _Network:
    """The roads, sea lanes and walks of a snapshot's towns, and the parts they join."""

    def __init__(self, snap: _Snap, planet: KnowledgePlanet, settings: KnowledgeSettings
                 ) -> None:
        towns = len(snap.town_ids)
        self.towns = towns
        self.xyz = planet.xyz[snap.town_node] if towns else np.zeros((0, 3))
        self.landmass = planet.landmass[snap.town_node] if towns else np.zeros(0, np.int32)
        self.radius_km = planet.radius_km
        self.walk_kmh = settings.walk_kmh
        self.nearest = settings.nearest_towns
        nodes = max([towns, *(int(x) + 1 for x in (snap.road_a.max(initial=-1),
                                                   snap.road_b.max(initial=-1)))])
        self.nodes = nodes
        a, b, hours = [snap.road_a], [snap.road_b], [snap.road_hours]
        self.tree = KDTree(self.xyz) if towns else None
        if towns > 1 and self.tree is not None:
            k = min(self.nearest + 1, towns)
            distance, near = self.tree.query(self.xyz, k=k)
            near = np.asarray(near, dtype=np.int64).reshape(towns, k)[:, 1:]
            chord = np.asarray(distance, dtype=np.float64).reshape(towns, k)[:, 1:]
            here = np.repeat(np.arange(towns, dtype=np.int64), k - 1)
            there = near.ravel()
            same = (self.landmass[here] == self.landmass[there]) & (self.landmass[here] >= 0)
            km = 2 * np.arcsin(np.clip(chord.ravel() / 2, 0, 1)) * planet.radius_km
            a.append(here[same])
            b.append(there[same])
            hours.append(km[same] / settings.walk_kmh)
        ua, ub, uh = np.concatenate(a), np.concatenate(b), np.concatenate(hours)
        order = np.argsort(np.concatenate((ua, ub)), kind="stable")
        source = np.concatenate((ua, ub))[order]
        self.nbr = np.concatenate((ub, ua))[order].astype(np.int64)
        self.cost = np.concatenate((uh, uh))[order].astype(np.float64)
        self.ptr = np.searchsorted(source, np.arange(nodes + 1)).astype(np.int64)
        graph = coo_matrix((np.ones(len(ua), dtype=np.int8), (ua, ub)), shape=(nodes, nodes))
        _, parts = connected_components(graph, directed=False)
        self.part = parts.astype(np.int64)

    def nearest_towns(self, points: F64) -> tuple[I64, F64, I64]:
        """For every point, the nearest towns of its part (-1 to pad) with their
        distances in km, and the part (-1 with no town)."""
        n = len(points)
        k = min(NEAREST_QUERY, self.towns)
        if not n or self.tree is None or not k:
            return (np.full((n, 1), -1, np.int64), np.full((n, 1), np.inf),
                    np.full(n, -1, np.int64))
        chord, near = self.tree.query(points, k=k)
        near = np.asarray(near, dtype=np.int64).reshape(n, k)
        km = 2 * np.arcsin(np.clip(np.asarray(chord).reshape(n, k) / 2, 0, 1)) * self.radius_km
        part = self.part[near[:, 0]]
        keep = self.part[near] == part[:, None]
        # The towns of the point's part to the front, nearest first.
        order = np.argsort(~keep, axis=1, kind="stable")
        towns = np.take_along_axis(np.where(keep, near, -1), order, axis=1)[:, :self.nearest]
        km = np.take_along_axis(np.where(keep, km, np.inf), order, axis=1)[:, :self.nearest]
        return towns, km, part

    def search(self, home: F64, home_town: int | None) -> F64:
        """Hours of every node of the network from a home: from its town, or for a home
        the snapshot does not hold, from the nearest towns of its part on foot."""
        if home_town is not None:
            sources = np.array([home_town], dtype=np.int64)
            start = np.zeros(1)
        else:
            towns, km, _ = self.nearest_towns(home[None, :])
            keep = towns[0] >= 0
            sources = towns[0][keep]
            start = km[0][keep] / self.walk_kmh
            if not len(sources):
                return np.full(self.nodes, np.inf)
        hours, _, _ = least_cost(self.ptr, self.nbr, self.cost, sources, start, np.inf)
        return hours


@dataclass(frozen=True, eq=False)
class HomeHours:
    """Hours of a snapshot's towns from one home, and whether each town lies in a part of
    the network that holds no home."""

    town: F64
    unjoined: B
    point: Callable[[F64], tuple[F64, B]]


def _home_hours(network: _Network, home_xyz: F64, home_town: int | None,
                settings: KnowledgeSettings) -> HomeHours:
    graph = network.search(home_xyz, home_town)
    town = graph[:network.towns].copy()
    reached = np.isfinite(town)
    far = great_circle_km(network.xyz, home_xyz[None, :], network.radius_km) \
        / settings.unjoined_kmh
    unjoined = ~reached
    town[unjoined] = far[unjoined]

    def point(points: F64) -> tuple[F64, B]:
        if not len(points):
            return np.zeros(0), np.zeros(0, dtype=bool)
        towns, km, part = network.nearest_towns(points)
        known = towns >= 0
        through = np.where(known & reached[np.maximum(towns, 0)],
                           graph[np.maximum(towns, 0)] + km / settings.walk_kmh, np.inf)
        hours = through.min(axis=1)
        lost = ~np.isfinite(hours)
        if lost.any():
            hours[lost] = great_circle_km(points[lost], home_xyz[None, :],
                                          network.radius_km) / settings.unjoined_kmh
        return hours, lost | (part < 0)

    return HomeHours(town, unjoined, point)


# Levels


@dataclass(frozen=True, eq=False)
class Assessment:
    """The levels of every row for one observer and how each was reached.

    Rows are entities (of the record and the scenario's peoples, races and deities),
    then events, then facts, in ``rows``; per row its level, its best score and, for the
    home and the count that gave it, its terms. ``forced`` marks the common knowledge of
    a home (its town, its facts, its kingdom, house and capital). ``told`` are the events as
    they are told at the date and ``running`` those under way then."""

    observer: Observer
    homes: tuple[Home, ...]
    snapshot: int
    entity_ids: tuple[Identity, ...]
    event_ids: tuple[Identity, ...]
    told: Mapping[Identity, Event]
    running: frozenset[Identity]
    facts: tuple[Fact, ...]
    level: I8
    score: F64
    importance: F64
    hours: F64
    age: F64
    bonds: F64
    secrecy: F64
    greatest: B
    unjoined: B
    capped: I8
    forced: B
    home_of: I64
    index: Mapping[Identity, int]

    def of(self, identity: Identity) -> int:
        try:
            return self.index[identity]
        except KeyError:
            raise KeyError(f"{identity} is not a row of the record or the scenario.") from None

    def level_of(self, identity: Identity) -> Level:
        return Level(int(self.level[self.of(identity)]))

    @property
    def entities(self) -> int:
        return len(self.entity_ids)

    @property
    def events(self) -> int:
        return len(self.event_ids)


@dataclass(frozen=True, eq=False)
class Importance:
    """The importance of every row up to a date, as the formula takes it (data model: a
    generated row's is that of the knowledge tables): an entity's as it is at the date
    and at its greatest up to it (where it has a weight), with the years since each; an
    event's. ``year`` is the snapshot it reads."""

    year: int
    now: Mapping[Identity, float]
    best: Mapping[Identity, float]
    age_now: Mapping[Identity, float]
    age_best: Mapping[Identity, float]
    event: Mapping[Identity, float]
    ended: frozenset[Identity] = frozenset()

    def of(self, identity: Identity) -> float:
        """A row's importance at the date: an entity's as it is then, an event's; 0 for a
        row after the date."""
        found = self.now.get(identity)
        return self.event.get(identity, 0.0) if found is None else found

    def ranked(self, identity: Identity) -> float:
        """The importance by which a row is ranked among others: an entity that ended by
        the date at its greatest, since as it is now it weighs nothing; any other row as
        it is at the date."""
        if identity in self.ended and identity in self.best:
            return max(self.best[identity], self.now.get(identity, 0.0))
        return self.of(identity)

    def values(self) -> Mapping[Identity, float]:
        """The one importance of every row up to the date: an entity's and a scenario
        row's as it is ranked (``ranked``), an event's (``event``). Readers take a row's
        importance from here, never from the row itself."""
        return MappingProxyType({**{i: self.ranked(i) for i in self.now}, **self.event})


def _ends(record: Record) -> dict[Identity, list[tuple[StandardDate, bool]]]:
    """For each entity the dates of the events that end it (True) or take it back."""
    found: dict[Identity, list[tuple[StandardDate, bool]]] = {}
    for event in record.events.values():
        if event.who and (event.kind in ENDS or event.kind in AGAIN):
            found.setdefault(event.who[0].id, []).append((event.start, event.kind in ENDS))
    for dates in found.values():
        dates.sort(key=lambda item: item[0].sort_key())
    return found


def _ended(dates: list[tuple[StandardDate, bool]] | None, date: StandardDate
           ) -> StandardDate | None:
    """When an entity ended, as at a date: the last ending up to the date, unless a
    taking-back followed."""
    last = None
    for when, ends in dates or ():
        if after(when, date):
            break
        last = when if ends else None
    return last


class Secrecies:
    """The secrecy of the rows of a record at a date: by the tables, the settings of the
    scenario and the ``knowledge`` effects of the events up to it."""

    def __init__(self, record: Record, scenario: Scenario, settings: KnowledgeSettings,
                 date: StandardDate) -> None:
        self._entities = record.entities
        self._settings = settings
        self._set = _secrecy_effects(record.events.values(), date)
        self._secret_causes = frozenset(
            event.id for event in scenario.events
            if event.cause is not None and event.cause.kind in SECRET_CAUSES)

    def _now(self, identity: Identity, value: float) -> float:
        given = self._settings.rows.get(identity)
        if given is not None and given.secrecy is not None:
            value = given.secrecy
        return self._set.get(identity, value)

    def entity(self, identity: Identity) -> float:
        """That of an entity, or of a row the scenario alone holds."""
        entity = self._entities.get(identity)
        written = 0.0 if entity is None else entity.secrecy
        origin = Origin.AUTHORED if entity is None else entity.origin
        sub_kind = None if entity is None else entity.attrs.get("sub_kind")
        return self._now(identity, settled(
            written, table_secrecy(identity.kind, sub_kind, self._settings), origin))

    def event(self, event: Event) -> float:
        return self._now(event.id, settled(event.secrecy, event_secrecy(
            event.kind, event.id in self._secret_causes, self._settings), event.origin))

    def fact(self, fact: Fact) -> float:
        """That of a fact itself; what it names may be secret beside it."""
        cult = None if fact.p is not Predicate.MEMBER_OF or fact.o is None \
            else self._entities.get(fact.o)
        return settled(fact.secrecy, SECRET_MEMBERSHIP if (
            cult is not None and cult.kind is EntityKind.ORDER
            and cult.attrs.get("sub_kind") == "cult") else 0.0, fact.origin)


def _secrecy_effects(events: Iterable[Event], date: StandardDate) -> dict[Identity, float]:
    """The secrecy each ``knowledge`` effect up to the date sets; the latest wins."""
    found: dict[Identity, tuple[tuple[int, int, int], str, float]] = {}
    for event in events:
        if after(event.start, date):
            continue
        for effect in event.effects:
            if effect.lever is not Lever.KNOWLEDGE or not isinstance(effect.target, Identity):
                continue
            value = effect.numbers.get("secrecy")
            if isinstance(value, bool) or not isinstance(value, int | float):
                continue
            key = (event.start.sort_key(), str(event.id))
            before = found.get(effect.target)
            if before is None or before[:2] <= key:
                found[effect.target] = (*key, clamp_share(float(value)))
    return {identity: value for identity, (_, _, value) in found.items()}


class Knowledge:
    """The levels of every row of a record for observers, with the settings, the weights
    and the snapshots of a build."""

    def __init__(self, record: Record, scenario: Scenario, weights: Weights,
                 snapshots: Callable[[int], Snapshot], planet: KnowledgePlanet,
                 settings: KnowledgeSettings) -> None:
        self.record = record
        self.scenario = scenario
        self.weights = weights
        self.planet = planet
        self.settings = settings
        self._snapshots = snapshots
        self._points = Points(record)
        self._ends = _ends(record)
        self.days = scenario.calendar.days_per_year
        self.reference_people = scenario.races[0].peoples[0].id
        self.faith_ids = tuple(faith.id for faith in scenario.faiths)
        self.faith_deities = {faith.id: faith.deities for faith in scenario.faiths}
        self.scenario_rows = (
            *(people.id for race in scenario.races for people in race.peoples),
            *(race.id for race in scenario.races),
            *(deity.id for deity in scenario.deities),
        )

    def events(self, date: StandardDate) -> list[Event]:
        """The events that have begun by a date, as they are told at it."""
        return [so_far(event, date, self.days) for event in self.record.events.values()
                if not after(event.start, date)]

    # Values per entity

    def _weight(self, identity: Identity, year: int) -> tuple[float, bool] | None:
        n = self.weights.index.get(identity)
        if n is None:
            return None
        y = self.weights.years.index(snapshot_year(year, self.weights.years))
        value = self.weights.weight[n, y]
        return None if np.isnan(value) else (float(value), bool(self.weights.clients[n, y]))

    def _touched(self, event: Event) -> float:
        """W of an event by its first participant with a weight, as ``_event_weight`` finds it
        for an event without effects."""
        found = (self._weight(p.id, event.start.year) for p in event.who)
        return next((weight[0] for weight in found if weight is not None), 0.0)

    def _importance_of_weight(self, identity: Identity, value: tuple[float, bool]) -> float:
        bonus = CLIENTS_BONUS if identity.kind == EntityKind.KINGDOM and value[1] else 0.0
        return clamp_share(people_importance(value[0]) + bonus)

    def counts(self, identity: Identity, date: StandardDate
               ) -> tuple[tuple[float, int] | None, tuple[float, int] | None]:
        """An entity's importance as it is now (with the year it is read from) and at its
        greatest up to the date (with that snapshot's year); None without a weight."""
        n = self.weights.index.get(identity)
        if n is None:
            return None, None
        years = self.weights.years
        row = self.weights.weight[n]
        present = [y for y in range(len(years)) if not np.isnan(row[y])]
        if not present:
            return None, None
        upto = [y for y in present if years[y] <= date.year]
        snapshot = snapshot_year(date.year, years)
        ended = _ended(self._ends.get(identity), date)
        if ended is not None:  # its weight at its end
            before = [y for y in present if years[y] <= ended.year]
            now_y = before[-1] if before else present[0]
        elif years.index(snapshot) in present:
            now_y = years.index(snapshot)
        else:  # not in the snapshot of the date: the last before it, else its first
            now_y = upto[-1] if upto else present[0]
        now = self._importance_of_weight(identity, (float(row[now_y]),
                                                    bool(self.weights.clients[n, now_y])))
        if not upto:
            return (now, years[now_y]), None
        best = max(upto, key=lambda y: (self._importance_of_weight(
            identity, (float(row[y]), bool(self.weights.clients[n, y]))), -y))
        greatest = self._importance_of_weight(identity, (float(row[best]),
                                                         bool(self.weights.clients[n, best])))
        return (now, years[now_y]), (greatest, years[best])

    def importance(self, date: StandardDate, snap: _Snap | None = None) -> Importance:
        """The importance of every entity, scenario row and event up to ``date``, as the
        formula takes it (``snap``: the snapshot of the date when already read)."""
        s = self.settings
        year = snapshot_year(date.year, self.record.centuries)
        if snap is None:
            snap = _Snap(self._snapshots(year))
        node_town = {node: t for t, node in enumerate(snap.town_node.tolist())}
        rows_set = s.rows
        importance_cache: dict[Identity, float] = {}
        greatest_cache: dict[Identity, float] = {}

        def entity_values(identity: Identity) -> tuple[float, float | None, float, float]:
            """Importance now, at its greatest, and the ages of both."""
            entity = self.record.entities.get(identity)
            sub_kind = None if entity is None else entity.attrs.get("sub_kind")
            written = 0.0 if entity is None else entity.importance
            origin = Origin.AUTHORED if entity is None else entity.origin
            ended = _ended(self._ends.get(identity), date)
            age = 0.0 if ended is None else years_between(ended, date, self.days)
            fixed = fixed_importance(identity.kind, sub_kind, s)
            best: float | None = None
            age_of_best = 0.0
            if fixed is not None:
                now = fixed
            elif identity.kind in WEIGHTED_KINDS:
                current, greatest = self.counts(identity, date)
                now = 0.0 if current is None else current[0]
                if greatest is not None:
                    best = greatest[0]
                    age_of_best = max(float(date.year - greatest[1]), 0.0)
            elif identity.kind == EntityKind.STRONGHOLD:
                town = None if entity is None else self._town_at(entity, snap, node_town)
                now = STRONGHOLD_ALONE if town is None else people_importance(town)
            else:
                at = None if entity is None else entity.where.at
                found = None if at is None else self._weight(at, date.year)
                now = 0.0 if found is None else people_importance(found[0])
            now = settled(written, now, origin)
            if best is not None:
                best = settled(written, best, origin)
            given = rows_set.get(identity)
            if given is not None and given.importance is not None:
                now, best = given.importance, None
            return now, best, age, age_of_best

        now_of: dict[Identity, float] = {}
        best_of: dict[Identity, float] = {}
        ended_by_date = frozenset(i for i, ends in self._ends.items()
                                  if _ended(ends, date) is not None)
        age_now: dict[Identity, float] = {}
        age_best: dict[Identity, float] = {}
        entity_ids = [*(e.id for e in self.record.entities.values() if not after(e.born, date)),
                      *self.scenario_rows]
        for identity in entity_ids:
            now, best, age, age_of_best = entity_values(identity)
            now_of[identity] = now
            importance_cache[identity] = now
            greatest_cache[identity] = now if best is None else max(now, best)
            age_now[identity] = age
            if best is not None:
                best_of[identity] = best
                age_best[identity] = age_of_best

        events = self.events(date)
        event_index = {e.id: k for k, e in enumerate(events)}
        event_importance: dict[Identity, float] = {}

        def event_value(event: Event, path: tuple[Identity, ...] = ()) -> float:
            if event.id in event_importance:
                return event_importance[event.id]
            rule, change = event_rule(event.kind, s)
            row = self.weights.row_index.get(event.id)
            w = 0.0 if row is None else float(self.weights.row_weight[row])
            if not event.effects and under_way(self.record.events[event.id], date, self.days):
                w = self._touched(event)  # its row's may be that of what its end brings
            w = 0.0 if np.isnan(w) else w
            if rule == BEGINS_ENDS and event.who:
                first = event.who[0].id
                base = greatest_cache.get(first)
                if base is None:
                    base, _, _, _ = entity_values(first)
                value = base + change
            elif rule == PART_OF and event.part_of is not None \
                    and event.part_of in event_index and event.part_of not in path:
                value = event_value(events[event_index[event.part_of]],
                                    (*path, event.id)) + change
            elif rule == REIGN:
                kingdom = next((p.id for p in event.who if p.id.kind == EntityKind.KINGDOM),
                               None)
                value = (0.0 if kingdom is None else importance_cache.get(kingdom, 0.0)) + change
            elif rule == FIXED:
                value = change
            else:  # weight, and a refinement with no event it refines
                value = people_importance(w) + (change if rule == WEIGHT else 0.0)
            value = settled(event.importance, clamp_share(value), event.origin)
            given = rows_set.get(event.id)
            if given is not None and given.importance is not None:
                value = given.importance
            event_importance[event.id] = value
            return value

        for event in events:
            event_value(event)
        return Importance(year, MappingProxyType(now_of), MappingProxyType(best_of),
                          MappingProxyType(age_now), MappingProxyType(age_best),
                          MappingProxyType(event_importance), ended_by_date)

    # The assessment

    def homes(self, observer: Observer) -> tuple[Home, ...]:
        """What each home gives at the date: its kingdom (the one it belongs to), the
        largest people (the reference people until several peoples share the land) and
        its kingdom's creed, replaced by the observer's."""
        held = holds_at([f for f in self.record.facts
                         if f.p in (Predicate.BELONGS_TO, Predicate.CREED)], observer.date)
        belongs = {f.s: f.o for f in held if f.p is Predicate.BELONGS_TO}
        creeds = {f.s: f.o for f in held if f.p is Predicate.CREED}
        found: list[Home] = []
        for town in observer.homes:
            entity = self.record.entities.get(town)
            if entity is None:
                raise ValueError(f"{town} is not a town of this history.")
            if after(entity.born, observer.date) \
                    or _ended(self._ends.get(town), observer.date) is not None:
                raise ValueError(f"{town} does not stand in {observer.date.year}.")
            kingdom = observer.kingdom or belongs.get(town)
            faith = observer.faith or (None if kingdom is None else creeds.get(kingdom))
            found.append(Home(town, kingdom, observer.people or self.reference_people, faith))
        return tuple(found)

    def assess(self, observer: Observer) -> Assessment:
        """The level of every row for ``observer``."""
        s = self.settings
        date = observer.date
        homes = self.homes(observer)
        year = snapshot_year(date.year, self.record.centuries)
        snap = _Snap(self._snapshots(year))
        network = _Network(snap, self.planet, s)
        secrecies = Secrecies(self.record, self.scenario, s, date)

        entities = [e for e in self.record.entities.values() if not after(e.born, date)]
        scenario_ids = list(self.scenario_rows)
        events = self.events(date)
        running = frozenset(e.id for e in events
                            if under_way(self.record.events[e.id], date, self.days))
        facts = [f for f in self.record.facts if not after(f.at, date)]
        entity_ids = tuple([e.id for e in entities] + scenario_ids)
        n_ent = len(entity_ids)
        n_ev = len(events)
        n = n_ent + n_ev
        index = {identity: k for k, identity in enumerate(entity_ids)}
        index.update({e.id: n_ent + k for k, e in enumerate(events)})

        # Hours per home: towns of the snapshot, then points and sets of towns.
        home_hours: list[HomeHours] = []
        for home in homes:
            home_xyz = self._points(home.town)
            if home_xyz is None:
                raise ValueError(f"{home.town} has no place.")
            home_hours.append(_home_hours(network, home_xyz, snap.town_index.get(home.town), s))
        points = np.zeros((n, 3))
        has_point = np.zeros(n, dtype=bool)
        town_sets: dict[int, I64] = {}
        kingdom_towns: dict[int, list[int]] = {}
        for t, k in enumerate(snap.town_kingdom.tolist()):
            kingdom_towns.setdefault(k, []).append(t)
        creed_towns: dict[int, list[int]] = {}
        for k, faith in enumerate(snap.creed.tolist()):
            creed_towns.setdefault(faith, []).extend(kingdom_towns.get(k, []))
        house_kingdoms: dict[int, list[int]] = {}
        for k, number in enumerate(snap.house.tolist()):
            if number:
                house_kingdoms.setdefault(number, []).append(k)
        node_town = {node: t for t, node in enumerate(snap.town_node.tolist())}

        def towns_of_kingdoms(kingdoms: Iterable[int]) -> list[int]:
            return [t for k in kingdoms for t in kingdom_towns.get(k, [])]

        everyone = np.arange(network.towns, dtype=np.int64)
        for k, identity in enumerate(entity_ids):
            members: list[int] | None = None
            kind = identity.kind
            if kind == EntityKind.TOWN and identity in snap.town_index:
                members = [snap.town_index[identity]]
            elif kind == EntityKind.KINGDOM and identity in snap.kingdom_index:
                members = kingdom_towns.get(snap.kingdom_index[identity])
            elif kind == EntityKind.HOUSE and identity.generated:
                members = towns_of_kingdoms(house_kingdoms.get(key_number(identity), []))
            elif kind == EntityKind.LEAGUE and identity.generated:
                number = key_number(identity)
                firsts = [first for first, key in zip(snap.league_first.tolist(),
                                                      snap.league_key.tolist(), strict=True)
                          if key == number]
                members = towns_of_kingdoms(
                    kk for kk, first in enumerate(snap.league_of.tolist()) if first in firsts)
            elif kind == EntityKind.FAITH and identity in self.faith_ids:
                f = self.faith_ids.index(identity) + 1
                members = creed_towns.get(f) or [
                    node_town[node] for node, faith in zip(snap.high_node.tolist(),
                                                           snap.high_faith.tolist(), strict=True)
                    if faith == f and node in node_town]
                if not members and f - 1 < len(snap.holy) and snap.holy[f - 1] >= 0:
                    points[k] = self.planet.xyz[snap.holy[f - 1]]
                    has_point[k] = True
            elif kind in (EntityKind.PEOPLE, EntityKind.RACE):
                if identity in (self.reference_people, self.scenario.races[0].id):
                    members = everyone.tolist()
            elif kind == EntityKind.DEITY:
                faiths = [f for f, faith in enumerate(self.faith_ids, start=1)
                          if identity in self.faith_deities.get(faith, ())]
                members = [t for f in faiths for t in creed_towns.get(f, [])]
            if members:
                town_sets[k] = np.asarray(members, dtype=np.int64)
            elif not has_point[k]:
                point = self._points(identity)
                if point is not None:
                    points[k] = point
                    has_point[k] = True
        for k, event in enumerate(events):
            point = self._points.of_event(event)
            if point is not None:
                points[n_ent + k] = point
                has_point[n_ent + k] = True

        homes_count = len(homes)
        hours = np.full((homes_count, n), np.inf)
        unjoined = np.ones((homes_count, n), dtype=bool)
        located = np.flatnonzero(has_point)
        for h, found in enumerate(home_hours):
            point_hours, point_lost = found.point(points[located])
            hours[h, located] = point_hours
            unjoined[h, located] = point_lost
            for k, towns_in in town_sets.items():
                best = int(np.argmin(found.town[towns_in]))
                hours[h, k] = found.town[towns_in][best]
                unjoined[h, k] = bool(found.unjoined[towns_in].all())

        # Importance, age and secrecy: as it is now and at its greatest.
        values = self.importance(date, snap)
        importance_now = np.zeros(n)
        importance_best = np.full(n, np.nan)
        age_now = np.zeros(n)
        age_best = np.zeros(n)
        secrecy = np.zeros(n)
        for k, identity in enumerate(entity_ids):
            importance_now[k] = values.now[identity]
            if identity in values.best:
                importance_best[k] = values.best[identity]
                age_best[k] = values.age_best[identity]
            age_now[k] = values.age_now[identity]
            secrecy[k] = secrecies.entity(identity)

        for k, event in enumerate(events):
            r = n_ent + k
            importance_now[r] = values.event[event.id]
            age_now[r] = 0.0 if event.id in running else years_between(
                event_end(event, self.days), date, self.days)
            secrecy[r] = secrecies.event(event)

        # Bonds per home.
        rows_named: list[frozenset[Identity]] = [
            *(named_by(self.record.entities[i]) if i in self.record.entities
              else frozenset({i}) for i in entity_ids),
            *(named_by(e) for e in events)]
        place_kingdom: list[Identity | None] = []
        place_creed = np.zeros(n, dtype=np.int64)
        has_place = np.zeros(n, dtype=bool)
        # An event's place at its date; an entity's place as it is at the snapshot of the
        # observer's date (a town belongs to the kingdom that holds it now).
        for k, identity in enumerate([*entity_ids, *(e.id for e in events)]):
            row = self.weights.row_index.get(identity)
            if row is None:
                place_kingdom.append(None)
                continue
            has_place[k] = True
            node = int(self.weights.row_node[row])
            if k < n_ent and node >= 0 and len(snap.node_kingdom):
                held = int(snap.node_kingdom[node])
                town = snap.town_index.get(identity)
                if town is not None:
                    held = int(snap.town_kingdom[town])
                found = snap.kingdom_ids[held] if 0 <= held < len(snap.kingdom_ids) else None
                place_kingdom.append(found)
                if found is not None and len(snap.creed):
                    place_creed[k] = int(snap.creed[held])
            else:
                place_kingdom.append(self.weights.row_kingdom[row])
                place_creed[k] = int(self.weights.row_creed[row])
        orders = frozenset(observer.orders)
        bonds = np.zeros((homes_count, n))
        member = np.zeros(n, dtype=bool)
        for k, named in enumerate(rows_named):
            if orders & named:
                member[k] = True
        for h, home in enumerate(homes):
            faith_number = (self.faith_ids.index(home.faith) + 1
                            if home.faith in self.faith_ids else -1)
            deities = frozenset(self.faith_deities.get(home.faith, ())) \
                if home.faith is not None else frozenset()
            for k, named in enumerate(rows_named):
                total = 0.0
                if home.kingdom is not None and (home.kingdom in named
                                                 or place_kingdom[k] == home.kingdom):
                    total += s.bond_kingdom
                if home.people is not None and (home.people in named or (
                        has_place[k] and home.people == self.reference_people)):
                    total += s.bond_people
                if home.faith is not None and (home.faith in named or (deities & named) or (
                        faith_number > 0 and place_creed[k] == faith_number)):
                    total += s.bond_faith
                if member[k]:
                    total += s.bond_order
                bonds[h, k] = total

        # Scores: per home, as now and at its greatest; the best wins.
        insider = np.zeros(n, dtype=bool)
        source = np.zeros(n)
        best_score = np.full(n, -np.inf)
        best_level = np.zeros(n, dtype=np.int8)
        best_home = np.zeros(n, dtype=np.int64)
        used_greatest = np.zeros(n, dtype=bool)
        used_unjoined = np.zeros(n, dtype=bool)
        cap = caps(secrecy, insider, member, s)
        has_best = ~np.isnan(importance_best)
        for h in range(homes_count):
            for greatest in (False, True):
                imp = np.where(has_best, importance_best, importance_now) if greatest \
                    else importance_now
                age = np.where(has_best, age_best, age_now) if greatest else age_now
                found = scores(imp, hours[h], age, bonds[h], source, secrecy, insider, member, s)
                if greatest:
                    found = np.where(has_best, found, -np.inf)
                lvl = np.minimum(levels_of(found, s), cap)
                lvl = np.where(unjoined[h], np.minimum(lvl, Level.RUMOUR), lvl).astype(np.int8)
                better = (lvl > best_level) | ((lvl == best_level) & (found > best_score))
                best_level = np.where(better, lvl, best_level).astype(np.int8)
                best_score = np.where(better, found, best_score)
                best_home = np.where(better, h, best_home)
                used_greatest = np.where(better, greatest, used_greatest)
                used_unjoined = np.where(better, unjoined[h], used_unjoined)
        rows_all = np.arange(n)
        chosen_importance = np.where(used_greatest & has_best, importance_best, importance_now)
        chosen_age = np.where(used_greatest & has_best, age_best, age_now)
        chosen_hours = hours[best_home, rows_all] if n else np.zeros(0)
        chosen_bonds = bonds[best_home, rows_all] if n else np.zeros(0)

        # The common knowledge of a home: its town, its people, its kingdom, ruler and
        # capital.
        forced = np.zeros(n, dtype=bool)
        held = holds_at([f for f in facts if f.p in (Predicate.RULED_BY, Predicate.CAPITAL_OF)],
                        date)
        rulers = {f.s: f.o for f in held if f.p is Predicate.RULED_BY}
        capitals = {f.o: f.s for f in held if f.p is Predicate.CAPITAL_OF}
        for home in homes:
            k = index[home.town]
            best_level[k] = Level.DETAILED
            forced[k] = True
            ours = (home.people,) if home.kingdom is None else (
                home.people, home.kingdom, rulers.get(home.kingdom), capitals.get(home.kingdom))
            for other in ours:
                if other is not None and other in index:
                    k = index[other]
                    if best_level[k] < Level.KNOWN:
                        best_level[k] = Level.KNOWN
                        forced[k] = True

        # Facts: the lower of their subject's and object's scores, less their own
        # secrecy's penalty, then their own caps; never above their subject or object.
        home_towns = frozenset(home.town for home in homes)
        holding = {id(f) for f in holds_at(facts, date)}
        fact_level = np.zeros(len(facts), dtype=np.int8)
        fact_score = np.full(len(facts), -np.inf)
        fact_secrecy = np.zeros(len(facts))
        fact_forced = np.zeros(len(facts), dtype=bool)
        for k, fact in enumerate(facts):
            s_k = index.get(fact.s)
            o_k = None if fact.o is None else index.get(fact.o)
            if s_k is None or (fact.o is not None and o_k is None):
                continue
            value = secrecies.fact(fact)
            fact_secrecy[k] = value
            base = best_score[s_k] if o_k is None else min(best_score[s_k], best_score[o_k])
            fact_member = bool(member[s_k] or (o_k is not None and member[o_k]))
            penalty = 0.0 if fact_member else s.secrecy_points * value
            fact_score[k] = base - penalty
            lvl = int(levels_of(np.array([fact_score[k]]), s)[0])
            lvl = min(lvl, int(caps(np.array([value]), np.array([False]),
                                    np.array([fact_member]), s)[0]))
            top = int(best_level[s_k]) if o_k is None else min(int(best_level[s_k]),
                                                              int(best_level[o_k]))
            lvl = min(lvl, top)
            if fact.s in home_towns and id(fact) in holding:
                lvl = Level.DETAILED
                fact_forced[k] = True
            fact_level[k] = lvl

        return Assessment(
            observer=observer, homes=homes, snapshot=year, entity_ids=entity_ids,
            told=MappingProxyType({e.id: e for e in events}), running=running,
            event_ids=tuple(e.id for e in events), facts=tuple(facts),
            level=np.concatenate((best_level, fact_level)).astype(np.int8),
            score=np.concatenate((best_score, fact_score)),
            importance=np.concatenate((chosen_importance, np.zeros(len(facts)))),
            hours=np.concatenate((chosen_hours, np.zeros(len(facts)))),
            age=np.concatenate((chosen_age, np.zeros(len(facts)))),
            bonds=np.concatenate((chosen_bonds, np.zeros(len(facts)))),
            secrecy=np.concatenate((secrecy, fact_secrecy)),
            greatest=np.concatenate((used_greatest & has_best, np.zeros(len(facts), bool))),
            unjoined=np.concatenate((used_unjoined, np.zeros(len(facts), bool))),
            capped=np.concatenate((cap, np.zeros(len(facts), np.int8))),
            forced=np.concatenate((forced, fact_forced)),
            home_of=np.concatenate((best_home, np.zeros(len(facts), np.int64))),
            index=MappingProxyType(index),
        )

    def _town_at(self, entity: Entity, snap: _Snap, node_town: Mapping[int, int]
                 ) -> float | None:
        """The people of the town a stronghold stands at: the town of its place, else
        the town at its mesh node."""
        if entity.where.at is not None and entity.where.at in snap.town_index:
            return float(snap.town_size[snap.town_index[entity.where.at]])
        point = self._points(entity.id)
        if point is None or not len(snap.stronghold_node):
            return None
        nodes = snap.stronghold_node
        near = int(np.argmax(self.planet.xyz[nodes] @ point))
        town = node_town.get(int(nodes[near]))
        return None if town is None else float(snap.town_size[town])

