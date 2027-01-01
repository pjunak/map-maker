"""Towns: their sites, founding years, deserted sites and sizes (LW-B4).

Ported from the research prototype (``settle.towns_at``, ``s2_sizes.make_base``,
``polity.fortresses`` and the ``feel`` and ``luck`` rules of ``t2_towns.py``), after the
reports on the [settlement gazetteer](docs/research/living-world/2026-11-10-settlement-gazetteer.md)
and [towns that recover](docs/research/living-world/2026-11-11-towns-that-recover.md).

Two stages of a century:

- **Town sites** (``place_sites``, before kingdoms): last century's towns keep their
  sites while they hold a market; deserted sites whose market holds enough people
  again are resettled before any new site is taken and keep their founding year; the
  rest are new towns. A town that holds no market is deserted and keeps its record.
- **Towns and courts** (``grow_towns``, after wars): the order of towns by trade, with
  borders and courts in it; a town's size moves towards what its trade calls for over
  ``LAG_UP`` or ``LAG_DOWN`` years. A fortune of its own multiplies its size and never
  its pull; a calamity takes a share at once and the town rebuilds; a market's loss, a
  sack, a court that left or lawless land cost it part of its place among towns; plunder
  leaves lasting scars, which add up. Courts are chosen here (``courts.py``) before the
  plunder is applied. A ward (LW-E2) keeps a conqueror who moves his court in from
  storming the town, and holds a town's size in its band.
"""

from collections.abc import Callable
from dataclasses import dataclass, replace
from typing import Any

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain import chance
from map_maker.history.domain.ids import Identity, key_number
from map_maker.history.domain.record import (
    Effect,
    Entity,
    EntityKind,
    Event,
    EventKind,
    Lever,
)
from map_maker.history.domain.settings import Settings
from map_maker.history.domain.state import CENTURY_YEARS, ROAD, TOWN, Column, Snapshot
from map_maker.history.pipeline import courts, wards
from map_maker.history.pipeline import town_records as rows
from map_maker.history.pipeline.draws import Draws
from map_maker.history.pipeline.markets import (
    LAND,
    LANDING,
    RANGES_H,
    REACH_RANGES,
    SEA,
    SHARES,
    Freight,
    Markets,
    Orders,
    TradeGround,
    carry,
    freight,
    market_sites,
    markets,
    orders,
)

type B = NDArray[np.bool_]
type I8 = NDArray[np.int8]
type U8 = NDArray[np.uint8]
type I32 = NDArray[np.int32]
type I64 = NDArray[np.int64]
type F32 = NDArray[np.float32]
type F64 = NDArray[np.float64]

SITES_STAGE = "history.town-sites"
SITES_ALGORITHM = "town-sites@2"
TOWNS_STAGE = "history.towns-courts"
TOWNS_ALGORITHM = "towns-courts@6"
ROADS_STAGE = "history.roads"
ROADS_ALGORITHM = "roads@1"
ORDERS = 3  # orders above the market town: 2, 3 and 4

CALAMITY = chance.salt("history.towns.calamity")
CALAMITY_LOSS = chance.salt("history.towns.calamity-loss")
CALAMITY_YEAR = chance.salt("history.towns.calamity-year")
FORTUNE = chance.salt("history.towns.fortune")
SCAR = chance.salt("history.towns.scar")

# Flags of a town in a century.
SACKED, NOBODYS, COURT_LOST, COURT_WON, STRUCK, BOOMED, BUSTED, RESETTLED = (
    1, 2, 4, 8, 16, 32, 64, 128,
)

_F64 = np.dtype(np.float64)
NODE = Column(TOWN, "node", np.dtype(np.int64))
IDENTITY = Column(TOWN, "identity", np.dtype(np.uint64))  # the key number of its identity
FOUNDED = Column(TOWN, "founded", np.dtype(np.int32))  # the year of the century it was founded in
SIZE = Column(TOWN, "size", _F64)  # people: trade, court and garrison
PEAK = Column(TOWN, "peak", _F64)
TRADE = Column(TOWN, "trade", _F64)  # people its trade holds, lagged
COURT = Column(TOWN, "court", _F64)  # people a court holds, lagged
SERVED = Column(TOWN, "served", _F64)  # people of its whole market area
STANDING = Column(TOWN, "standing", _F64)  # 1 for a court's town; what a former one keeps
FORTUNE_OF = Column(TOWN, "fortune", _F64)  # in logs
SCAR_OF = Column(TOWN, "scar", _F64)  # lasting loss of trade, in logs
SCAR_DUE = Column(TOWN, "scar_due", _F64)  # loss still to come
GOT = Column(TOWN, "got", _F64, ndim=2)  # trade held at orders 2 to 4 (0 where no centre)
LEVEL = Column(TOWN, "level", np.dtype(np.int8))
KINGDOM_OF = Column(TOWN, "kingdom", np.dtype(np.int32))
SEAT = Column(TOWN, "seat", np.dtype(np.int8))  # 1 royal, 2 imperial
FLAGS = Column(TOWN, "flags", np.dtype(np.uint8))
PLUNDERED = Column(TOWN, "plundered", np.dtype(np.bool_))
WHY = Column(TOWN, "why", np.dtype(np.uint8))
FORT = Column(TOWN, "fort", np.dtype(np.bool_))
# The roads: every freight link of class 2 and more (town to city, city to great city,
# great city to metropolis), between two towns of the freight graph (a town, or the
# number of towns plus a roadstead's number), with its hours, class and kind
# (``markets.LAND``, ``SEA``, ``LANDING``), and the mesh nodes of its way, from ``first``.
ROAD_A = Column(ROAD, "a", np.dtype(np.int64))
ROAD_B = Column(ROAD, "b", np.dtype(np.int64))
ROAD_HOURS = Column(ROAD, "hours", _F64)
ROAD_CLASS = Column(ROAD, "class", np.dtype(np.int8))
ROAD_KIND = Column(ROAD, "kind", np.dtype(np.int8))
ROAD_FIRST = Column(ROAD, "first", np.dtype(np.int64))
ROAD_NODES = "road_node"
ROAD_NODE = Column(ROAD_NODES, "node", np.dtype(np.int64))
LEAST_ROAD = 2  # links of this class and more are roads

DESERTED = "deserted"  # deserted sites, in the order they were left
DESERTED_NODE = Column(DESERTED, "node", np.dtype(np.int64))
DESERTED_FOUNDED = Column(DESERTED, "founded", np.dtype(np.int32))
DESERTED_PEAK = Column(DESERTED, "peak", _F64)


@dataclass(frozen=True, eq=False)
class TownTable:
    """Last century's towns as the next century reads them."""

    node: I64
    founded: I32
    size: F64
    peak: F64
    trade: F64
    court: F64
    served: F64
    standing: F64
    fortune: F64
    scar: F64
    scar_due: F64
    got: F64  # towns x ORDERS

    @classmethod
    def of(cls, snapshot: Snapshot) -> TownTable | None:
        """The towns of ``snapshot``; None before the first towns."""
        if not snapshot.has(NODE):
            return None
        return cls(
            snapshot[NODE], snapshot[FOUNDED], snapshot[SIZE], snapshot[PEAK], snapshot[TRADE],
            snapshot[COURT], snapshot[SERVED], snapshot[STANDING], snapshot[FORTUNE_OF],
            snapshot[SCAR_OF], snapshot[SCAR_DUE], snapshot[GOT],
        )

    def index(self, nodes: I64, size: int) -> I64:
        """Each node's row in this table (-1 none), for nodes below ``size``."""
        slot = np.full(size, -1, dtype=np.int64)
        slot[self.node] = np.arange(len(self.node))
        return slot[nodes]


@dataclass(frozen=True, eq=False)
class DesertedSites:
    """Deserted sites in the order they were left, with the town's founding year and
    the most people it had."""

    node: I64
    founded: I32
    peak: F64

    @classmethod
    def none(cls) -> DesertedSites:
        return cls(np.zeros(0, np.int64), np.zeros(0, np.int32), np.zeros(0))

    @classmethod
    def of(cls, snapshot: Snapshot) -> DesertedSites:
        if not snapshot.has(DESERTED_NODE):
            return cls.none()
        return cls(snapshot[DESERTED_NODE], snapshot[DESERTED_FOUNDED], snapshot[DESERTED_PEAK])

    def columns(self) -> dict[Column[Any], NDArray[Any]]:
        return {DESERTED_NODE: self.node, DESERTED_FOUNDED: self.founded, DESERTED_PEAK: self.peak}


def town_ids(ground: TradeGround, nodes: I64, founded: I32) -> tuple[Identity, ...]:
    """The identities of towns at ``nodes`` founded in the centuries ``founded``.

    Refused when two towns founded in one century share an identity cell, which only a
    mesh finer than the cells could make.
    """
    ids = tuple(
        rows.town_identity(float(ground.lon[node]), float(ground.lat[node]), int(year))
        for node, year in zip(nodes.tolist(), founded.tolist(), strict=True)
    )
    if len(set(ids)) != len(ids):
        raise ValueError("Two towns of one century lie in one identity cell; the mesh is too fine.")
    return ids


def _town_event(
    kind: EventKind, century: int, ground: TradeGround, node: int, town: Identity, effect: str,
) -> Event:
    where = rows.place_of(float(ground.lon[node]), float(ground.lat[node]))
    return rows.event(
        kind, century, where, ((town, "town"),),
        effects=(Effect(Lever.SITE, town, {effect: True}),),
    )


@dataclass(frozen=True, eq=False)
class Sites:
    """This century's town sites: last century's towns that hold a market, resettled
    deserted sites and new sites, in that order, with their founding years."""

    node: I64
    founded: I32
    resettled: B  # per town: a deserted site taken again this century
    deserted_peak: F64  # per town: the most people a resettled town had before, else 0
    held: B  # per town of last century: it still holds a market
    taken_again: B  # per deserted site of last century: resettled
    new: I64  # the nodes of new sites
    deserted: DesertedSites  # after this century
    markets: Markets
    freight: Freight
    entities: tuple[Entity, ...]
    events: tuple[Event, ...]

    @property
    def kept(self) -> I64:
        """The sites of last century's towns and deserted sites that hold a market."""
        return self.node[: len(self.node) - len(self.new)]


def place_sites(
    year: int, people: F64, ground: TradeGround, before: TownTable | None,
    deserted: DesertedSites,
) -> Sites:
    """The town sites of the century ending in ``year``, and their rows: ``founded`` for
    every new town, ``abandoned`` for every town that holds no market, ``resettled``
    for every deserted site taken again."""
    towns_before = before.node if before is not None else np.zeros(0, np.int64)
    founded_before = before.founded if before is not None else np.zeros(0, np.int32)
    kept, new = market_sites(ground, people, np.concatenate((towns_before, deserted.node)))
    held = np.isin(towns_before, kept)
    back = np.isin(deserted.node, kept)
    events: list[Event] = []
    entities: list[Entity] = []
    for node, founded in zip(deserted.node[back].tolist(), deserted.founded[back].tolist(),
                             strict=True):
        town = rows.town_identity(float(ground.lon[node]), float(ground.lat[node]), founded)
        events.append(_town_event(EventKind.RESETTLED, year, ground, node, town, "found"))
    left = DesertedSites(deserted.node[~back], deserted.founded[~back], deserted.peak[~back])
    if before is not None:
        gone = np.flatnonzero(~held)
        for node, founded in zip(towns_before[gone].tolist(), founded_before[gone].tolist(),
                                 strict=True):
            town = rows.town_identity(float(ground.lon[node]), float(ground.lat[node]), founded)
            events.append(_town_event(EventKind.ABANDONED, year, ground, node, town, "abandon"))
        left = DesertedSites(
            np.concatenate((left.node, towns_before[gone])),
            np.concatenate((left.founded, founded_before[gone])),
            np.concatenate((left.peak, before.peak[gone])),
        )
    founded_new = np.full(len(new), year, dtype=np.int32)
    for node, town in zip(new.tolist(), town_ids(ground, new, founded_new), strict=True):
        born = _town_event(EventKind.FOUNDED, year, ground, node, town, "found")
        events.append(born)
        entities.append(rows.entity(EntityKind.TOWN, town, born))
    count_held, count_back = int(held.sum()), int(back.sum())
    nodes = np.concatenate((kept, new))
    return Sites(
        node=nodes,
        founded=np.concatenate((founded_before[held], deserted.founded[back], founded_new)),
        resettled=np.concatenate((
            np.zeros(count_held, bool), np.ones(count_back, bool), np.zeros(len(new), bool),
        )),
        deserted_peak=np.concatenate((
            np.zeros(count_held), deserted.peak[back], np.zeros(len(new)),
        )),
        held=held, taken_again=back, new=new, deserted=left,
        markets=markets(ground, nodes, people), freight=freight(ground, nodes),
        entities=tuple(entities), events=tuple(events),
    )


@dataclass(frozen=True, eq=False)
class Forts:
    """Towns at both ends of the cheapest roads between the seats of hostile kingdoms,
    with the garrison each holds, and the land links (indices into the freight links)
    that are guarded, the cheapest, hostile, and across a border."""

    fort: B
    garrison: F64
    gate_links: I64
    main_links: I64
    hostile_links: I64
    border_links: I64


def fortresses(
    settings: Settings, graph: Freight, towns: I64, realm: courts.Realm, blocs: courts.Blocs,
    town_kingdom: I64,
) -> Forts:
    count = len(towns)
    land = graph.kind == 0
    a, b = graph.a[land], graph.b[land]
    ka, kb = town_kingdom[a], town_kingdom[b]
    apart = (ka >= 0) & (kb >= 0) & (ka != kb)
    hostile = np.zeros(len(a), dtype=bool)
    hostile[apart] = blocs.code[blocs.crown[ka[apart]], blocs.crown[kb[apart]]] == 1
    way = realm.dist_h[towns[a]] + realm.dist_h[towns[b]]
    nk = realm.count
    key = np.minimum(ka, kb) * nk + np.maximum(ka, kb)
    chosen = np.flatnonzero(hostile)
    best: dict[int, float] = {}
    for t in chosen.tolist():
        best[int(key[t])] = min(best.get(int(key[t]), np.inf), float(way[t]))
    gate = np.zeros(len(a), dtype=bool)
    main = np.zeros(len(a), dtype=bool)
    for t in chosen.tolist():
        gate[t] = way[t] <= settings.relations.gate_slack * best[int(key[t])]
        main[t] = way[t] == best[int(key[t])]
    fort = np.zeros(count, dtype=bool)
    fort[a[gate]] = True
    fort[b[gate]] = True
    per = np.bincount(town_kingdom[fort], minlength=nk).astype(np.float64)
    garrison = np.zeros(count)
    garrison[fort] = (
        settings.relations.garrison * blocs.power[town_kingdom[fort]] / per[town_kingdom[fort]]
    )
    links = np.flatnonzero(land)
    return Forts(fort, garrison, links[gate], links[main], links[hostile], links[apart])


@dataclass(frozen=True, eq=False)
class CourtPlan:
    """The courts the century brings to its towns (houses and house seat): the court of
    each kingdom (a node, -1 none) before it is chosen anew, the hours from every node to
    a border, last century's capitals (nodes), and the event that moved each court in
    the century so far (a new house), if any."""

    before: I64
    deep: F64
    capitals_before: I64
    moved_by: tuple[Identity | None, ...]


@dataclass(frozen=True, eq=False)
class Harm:
    """What wars, raids and plunder did to this century's towns (LW-B5): sacked
    capitals, towns in land nobody rules where a kingdom was, plundered towns and why
    (bits of the plunder's causes), the sum of each town's lasting losses in logs of its
    trade, the share that a storm of a town by the event of its taking adds to them (None:
    nothing), the wars of last century's kingdoms, and last century's kingdom of each
    node."""

    sacked: B
    nobody: B
    plundered: B
    why: U8
    shock: F64
    storm: Callable[[int, Identity | None], float | None]
    wars: tuple[courts.War, ...]
    own_before: I64


@dataclass(frozen=True, eq=False)
class Grown:
    """The towns and courts at the end of a century, with the steps between."""

    index: I64  # each town's row in last century's table, -1 new
    friction: F32
    standing: F64
    hit: F64  # share of its market lost in the century
    struck: B  # a calamity of its own
    local: F64  # share of its people the calamity took
    damage: F64  # share of its place among towns lost
    start: tuple[F64, ...]  # where each order's competition started
    orders: Orders
    plain_target: F64  # what its trade calls for, without fortune or scar
    fortune: F64
    capital: I64  # per kingdom: its court's town
    moved_in: B
    scar: F64
    scar_due: F64
    trade_target: F64
    seats: courts.Seats
    forts: Forts
    court_target: F64
    trade: F64
    court: F64
    size: F64
    capital_node: I64
    flags: U8
    peak: F64
    plundered: B
    why: U8
    stormed: I64  # per kingdom: the town a conqueror who moved in stormed (-1 none)
    stormed_by: tuple[Identity | None, ...]  # per kingdom: the event of that taking
    identity: NDArray[np.uint64]  # per town: the key number of its identity
    events: tuple[Event, ...]
    turned: tuple[tuple[int, Identity | None, Identity], ...] = ()  # storms a ward turned
    # away: the town, the event of the taking and the conqueror
    unbanded: F64 | None = None  # per town: its size before a ward's band held it

    def columns(self, sites: Sites) -> dict[Column[Any], NDArray[Any]]:
        got = np.zeros((len(sites.node), ORDERS))
        for order, held in enumerate(self.orders.got[1:]):
            got[:, order] = held
        return {
            NODE: sites.node, IDENTITY: self.identity, FOUNDED: sites.founded, SIZE: self.size,
            PEAK: self.peak,
            TRADE: self.trade, COURT: self.court, SERVED: sites.markets.served_all,
            STANDING: self.standing, FORTUNE_OF: self.fortune, SCAR_OF: self.scar,
            SCAR_DUE: self.scar_due, GOT: got, LEVEL: self.orders.level.astype(np.int8),
            KINGDOM_OF: self.seats.town_kingdom.astype(np.int32),
            SEAT: self.seats.seat.astype(np.int8), FLAGS: self.flags,
            PLUNDERED: self.plundered, WHY: self.why, FORT: self.forts.fort,
            courts.CAPITAL: self.capital_node, courts.MOVED_IN: self.moved_in,
            **sites.deserted.columns(),
        }


def _lag(target: F64, was: F64, up: float, down: float) -> F64:
    gap = target - was
    rate = np.full(gap.shape, float(1 - np.exp(-CENTURY_YEARS / down)))
    rate[gap > 0] = float(1 - np.exp(-CENTURY_YEARS / up))
    return was + gap * rate


def scar_shock(settings: Settings, draws: Draws, towns: I64, year: int) -> F64:
    """How severe a plunder of each town at ``towns`` is in the century ``year``: the shock
    the first one deals, in logs of its trade. The plunder rule makes the lasting
    ``town_damage`` of its rows from it, and the towns stage scars the town by those."""
    wars = settings.wars
    low, high = wars.war_scar_lo, wars.war_scar_hi
    return low + (high - low) * draws.uniform(towns, year, SCAR)


def grow_towns(
    year: int, settings: Settings, draws: Draws, ground: TradeGround, sites: Sites,
    before: TownTable | None, realm: courts.Realm, blocs: courts.Blocs, plan: CourtPlan,
    harm: Harm, stands: Callable[[int, Identity | None], bool] | None = None,
    band: tuple[F64, F64] | None = None,
) -> Grown:
    """The towns and courts of the century ending in ``year``. ``stands`` says whether the
    storm of a town by the event of its taking stands against the wards of the century's
    last day (LW-R8), ``band`` the least and most people a ward holds each town to
    (LW-E2)."""
    towns_cfg, wars_cfg = settings.towns, settings.wars
    towns = sites.node
    count = len(towns)
    served_all = sites.markets.served_all
    n = realm.count
    friction = blocs.friction.copy()
    friction[n, :] = settings.relations.lawless
    friction[:, n] = settings.relations.lawless
    royal = courts.court_towns(plan.before, towns, sites.markets.owner, realm.hearts)
    flags = np.zeros(count, dtype=np.uint8)
    flags[sites.resettled] |= RESETTLED
    flags[harm.sacked] |= SACKED
    flags[harm.nobody] |= NOBODYS
    plundered = np.zeros(count, dtype=bool)
    why = harm.why.copy()
    index = np.full(count, -1, dtype=np.int64)
    hit = np.zeros(count)
    struck = np.zeros(count, dtype=bool)
    local = np.zeros(count)
    damage = np.zeros(count)
    start: tuple[F64, ...] = ()
    standing = courts.standing(settings, royal, None)
    if before is not None:
        index = before.index(towns, ground.size)
        old = index >= 0
        at = np.maximum(index, 0)
        was_served = np.where(old, before.served[at], 0.0)
        lost = np.clip(1 - served_all / np.maximum(was_served, 1.0), 0, 1)
        hit = np.where(was_served > 0, lost, 0.0)
        standing = courts.standing(settings, royal, np.where(old, before.standing[at], 0.0))
        struck = (draws.uniform(towns, year, CALAMITY) < towns_cfg.calamity) & old
        flags[struck] |= STRUCK
        plundered = harm.plundered & old
        low, high = towns_cfg.calamity_loss
        local = np.where(
            struck | (plundered & wars_cfg.war_blow),
            low + (high - low) * draws.uniform(towns, year, CALAMITY_LOSS), 0.0,
        )
        damage = np.maximum.reduce([
            np.minimum(1.0, 2 * hit), wars_cfg.sack_damage * harm.sacked, harm.nobody * 1.0,
            wars_cfg.war_damage * plundered,
            towns_cfg.court_damage * ((standing > 0) & (standing < 1)),
        ])
        keep = 1 - damage
        own = served_all
        starts: list[F64] = []
        for order in range(ORDERS):
            was = np.where(old, before.got[at, order], 0.0)
            starts.append(np.where(was > own, own * (was / np.maximum(own, 1.0)) ** keep, own))
        start = tuple(starts)
    pull = ground.site_bonus[towns] * (1 + (towns_cfg.seat_pull - 1) * standing)
    town_kingdom = realm.own[towns]
    realm_row = np.where(town_kingdom >= 0, town_kingdom, friction.shape[0] - 1)
    held = orders(sites.freight, served_all, pull, realm_row, friction, start or None)
    plain_target = held.size()
    turn = draws.normal(towns, year, FORTUNE)
    had = np.zeros(count) if before is None else np.where(
        index >= 0, before.fortune[np.maximum(index, 0)], 0.0
    )
    fortune = towns_cfg.fortune_keep * had + towns_cfg.fortune_turn * turn
    flags[turn >= towns_cfg.marked] |= BOOMED
    flags[turn <= -towns_cfg.marked] |= BUSTED
    capital = courts.capitals(
        settings, realm, sites.markets.owner, towns, town_kingdom, plain_target, plan.deep,
        plan.before,
    )
    moved = courts.move_in(
        settings, realm, capital, towns, plain_target, harm.wars, harm.own_before,
        plan.capitals_before,
    )
    capital = moved.capital
    turned: list[tuple[int, Identity | None, Identity]] = []
    if stands is not None:
        storms = moved.stormed.copy()
        for y in np.flatnonzero(moved.stormed >= 0).tolist():
            t = int(moved.stormed[y])
            if not stands(t, moved.cause[y]):
                turned.append((t, moved.cause[y], realm.ids[y]))
                storms[y] = -1  # he moves in without storming it
        moved = replace(moved, stormed=storms)
    shock = plundered * harm.shock
    for y in np.flatnonzero(moved.stormed >= 0).tolist():
        t = int(moved.stormed[y])
        plundered[t] = True
        why[t] |= 8
        share = harm.storm(t, moved.cause[y])
        if share is not None:
            shock[t] -= np.log1p(-share)
    old = index >= 0
    at = np.maximum(index, 0)
    scar_was = np.zeros(count) if before is None else np.where(old, before.scar[at], 0.0)
    due = np.zeros(count) if before is None else np.where(old, before.scar_due[at], 0.0)
    scar = wars_cfg.war_scar_keep * scar_was
    scar = scar + wars_cfg.war_scar_later * due
    scar = scar + wars_cfg.war_scar_now * shock
    scar_due = (1 - wars_cfg.war_scar_later) * due + (1 - wars_cfg.war_scar_now) * shock
    trade_target = plain_target * np.exp(fortune - scar)
    seats = courts.seats_of(realm, blocs, towns, served_all, capital)
    forts = fortresses(settings, sites.freight, towns, realm, blocs, seats.town_kingdom)
    court_target = courts.court_target(settings, seats)
    if before is None:
        trade, court = trade_target, court_target
    else:
        trade_was = np.where(old, before.trade[at], SHARES[0] * served_all)
        court_was = np.where(old, before.court[at], 0.0)
        blow = np.maximum(hit, wars_cfg.sack * harm.sacked)
        trade_was = trade_was * (1 - blow)
        trade = _lag(trade_target, trade_was, towns_cfg.lag_up, towns_cfg.lag_down)
        since = CENTURY_YEARS * draws.uniform(towns, year, CALAMITY_YEAR)
        trade = trade * (1 - local * np.exp(-since / towns_cfg.lag_up))
        court = courts.court_lag(settings, court_target, court_was, CENTURY_YEARS)
    size = trade + court + forts.garrison
    unbanded: F64 | None = None
    if band is not None:
        kept = wards.hold(trade, court, size, band)
        trade, court, size, unbanded = kept.trade, kept.court, kept.size, kept.was
    capital_node = np.where(capital >= 0, towns[np.maximum(capital, 0)], -1)
    if len(plan.capitals_before):
        slot = np.full(ground.size, -1, dtype=np.int64)
        slot[towns] = np.arange(count)
        before_caps = plan.capitals_before[plan.capitals_before >= 0]
        now_caps = capital_node[capital_node >= 0]
        lost = slot[np.setdiff1d(before_caps, now_caps)]
        flags[lost[lost >= 0]] |= COURT_LOST
        won = slot[np.setdiff1d(now_caps, before_caps)]
        flags[won[won >= 0]] |= COURT_WON
    if before is None:
        peak = size
    else:
        peak = np.maximum(size, np.where(old, before.peak[at], sites.deserted_peak))
    causes = [
        moved.cause[y] if moved.moved[y] else (
            plan.moved_by[y] if plan.before[y] == capital_node[y] else None
        )
        for y in range(n)
    ]
    events = courts.court_moves(
        year, realm, plan.capitals_before, capital_node,
        _town_lookup(ground, sites, before), ground.lon, ground.lat, causes,
    )
    stormed_by = tuple(moved.cause[y] if moved.stormed[y] >= 0 else None for y in range(n))
    identity = np.array(
        [key_number(town) for town in town_ids(ground, towns, sites.founded)], dtype=np.uint64)
    return Grown(
        index, friction, standing, hit, struck, local, damage, start, held, plain_target,
        fortune, capital, moved.moved, scar, scar_due,
        trade_target, seats, forts, court_target, trade, court, size, capital_node, flags, peak,
        plundered, why, moved.stormed, stormed_by, identity, events, tuple(turned), unbanded,
    )


def _town_lookup(
    ground: TradeGround, sites: Sites, before: TownTable | None
) -> Callable[[int], Identity | None]:
    """The identity of the town at a node this century, else last century."""
    founded = dict(zip(sites.node.tolist(), sites.founded.tolist(), strict=True))
    if before is not None:
        for node, year in zip(before.node.tolist(), before.founded.tolist(), strict=True):
            founded.setdefault(node, year)

    def lookup(node: int) -> Identity | None:
        if node not in founded:
            return None
        return rows.town_identity(float(ground.lon[node]), float(ground.lat[node]), founded[node])

    return lookup


@dataclass(frozen=True, eq=False)
class Roads:
    """The class of every freight link (1 to 4) with the flows of trade of orders 2 to 4
    over it, and the roads: the links of class ``LEAST_ROAD`` and more (``link``, indices
    into the freight links) with the mesh nodes of each, ``nodes[first[i]:first[i + 1]]``
    (the last to the end)."""

    klass: I8
    flows: tuple[F64, ...]
    link: I64
    a: I64
    b: I64
    hours: F64
    kind: I8
    first: I64
    nodes: I64

    def columns(self) -> dict[Column[Any], NDArray[Any]]:
        return {
            ROAD_A: self.a, ROAD_B: self.b, ROAD_HOURS: self.hours,
            ROAD_CLASS: self.klass[self.link].astype(np.int8), ROAD_KIND: self.kind,
            ROAD_FIRST: self.first, ROAD_NODE: self.nodes,
        }


def _trace(prev: NDArray[np.integer], node: int) -> list[int]:
    """Mesh nodes from ``node`` back to the source of its search."""
    path = [int(node)]
    while prev[path[-1]] >= 0:
        path.append(int(prev[path[-1]]))
    return path


def roads(graph: Freight, held: Orders) -> Roads:
    """The roads of the century: every child town of an order sends the trade it holds at
    the order below along the cheapest freight way to its centre, within ``REACH_RANGES``
    ranges of that order, and every link it uses is of that order's class or more
    (``s4_types.routes`` and ``t2_towns.save_roads`` of the research prototype)."""
    count = len(held.got[0])
    links = len(graph.a)
    klass = np.ones(links, dtype=np.int64)
    flows: list[F64] = []
    for level, (range_h, up, trade) in enumerate(
            zip(RANGES_H, held.parent, held.got, strict=False), start=2):
        child = np.flatnonzero((up >= 0) & (trade > 0) & (up != np.arange(count)))
        centres, inverse = np.unique(up[child], return_inverse=True)
        order = np.argsort(inverse, kind="stable")
        kid_ptr = np.concatenate(([0], np.cumsum(np.bincount(inverse, minlength=len(centres)))))
        flow = np.zeros(links)
        carry(graph.ptr, graph.nbr, graph.hours, graph.entry_link, centres.astype(np.int64),
              kid_ptr.astype(np.int64), child[order].astype(np.int64),
              trade.astype(np.float64), REACH_RANGES * range_h, flow, klass, level)
        flows.append(flow)
    link = np.flatnonzero(klass >= LEAST_ROAD)
    prev = {LAND: graph.land_prev, SEA: graph.sea_prev}
    nodes: list[int] = []
    first: list[int] = []
    for i in link.tolist():
        first.append(len(nodes))
        u, v, kind = int(graph.u[i]), int(graph.v[i]), int(graph.kind[i])
        if kind == LANDING:
            nodes += [u, v]
        else:
            nodes += _trace(prev[kind], u)[::-1] + _trace(prev[kind], v)
    return Roads(
        klass.astype(np.int8), tuple(flows), link, graph.a[link].astype(np.int64),
        graph.b[link].astype(np.int64), graph.link_hours[link].astype(np.float64),
        graph.kind[link].astype(np.int8), np.array(first, dtype=np.int64),
        np.array(nodes, dtype=np.int64),
    )
