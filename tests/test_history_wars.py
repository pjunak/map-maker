"""Wars, raids, strongholds and plunder (LW-B5) on small synthetic worlds.

The world is a row of nodes along the equator, 0.1 degree (about 10.5 km on a planet of
6,000 km) and an hour of march apart. Last century two kingdoms held it: west of node 20
and from node 20 on. Draws are fixed unless a test says otherwise.
"""

from dataclasses import dataclass, replace
from hashlib import sha256
from itertools import pairwise
from typing import Any, cast

import numpy as np
import pytest
from numpy.typing import NDArray

from map_maker.history.domain import chance
from map_maker.history.domain.ids import Identity, act_identity, cell_of, generated
from map_maker.history.domain.record import Effect, EntityKind, Event, EventKind, Lever
from map_maker.history.domain.settings import Settings
from map_maker.history.domain.state import Snapshot
from map_maker.history.pipeline import (
    courts,
    marches,
    markets,
    plunder,
    raids,
    strongholds,
    town_records,
    towns,
)
from map_maker.history.pipeline.draws import HashDraws
from map_maker.history.pipeline.lineage import Change, ChangeKind
from map_maker.history.pipeline.potential import rule_graph
from map_maker.history.pipeline.relations import Code
from map_maker.history.pipeline.spans import (
    Barrier,
    March,
    MarchGround,
    SackKind,
    Side,
    SpanSettings,
    plan,
    sack_dates,
)

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]

R_KM = 6000.0
STEP = 0.1  # degrees between nodes
COUNT = 40
SETTINGS = Settings()


class FixedDraws:
    """Draws that are the same for every key."""

    def __init__(self, uniform: float = 0.5, gumbel: float = 0.0) -> None:
        self.u, self.g = uniform, gumbel

    def uniform(self, keys: I64, year: int, salt: chance.Salt) -> F64:
        return np.full(len(keys), self.u)

    def normal(self, keys: I64, year: int, salt: chance.Salt) -> F64:
        return np.zeros(len(keys))

    def gumbel(self, keys: I64, year: int, salt: chance.Salt) -> F64:
        return np.full(len(keys), self.g)


def row(count: int = COUNT, step: float = STEP) -> tuple[I64, I64, F64, F64]:
    """A row of nodes along the equator: links (``ptr``, ``nbr``), longitudes, latitudes."""
    nbr: list[int] = []
    ptr = [0]
    for i in range(count):
        nbr += [j for j in (i - 1, i + 1) if 0 <= j < count]
        ptr.append(len(nbr))
    return (np.array(ptr, np.int64), np.array(nbr, np.int64),
            np.arange(count, dtype=np.float64) * step, np.zeros(count))


def unit_of(lon: F64, lat: F64) -> F64:
    lam, phi = np.radians(lon), np.radians(lat)
    return np.stack((np.cos(phi) * np.cos(lam), np.cos(phi) * np.sin(lam), np.sin(phi)), axis=1)


def kingdom(year: int, node: int) -> Identity:
    return generated(EntityKind.KINGDOM, year, cell_of(node * STEP, 0.0))


def town_ids(nodes: list[int], founded: int = 100) -> tuple[Identity, ...]:
    return tuple(generated(EntityKind.TOWN, founded, cell_of(n * STEP, 0.0)) for n in nodes)


# Raids and strongholds


def raid_ground(river: tuple[int, float] | None = None) -> raids.RaidGround:
    """The row as raids march it; ``river`` adds hours to the link from a node to the
    next, a river to cross."""
    ptr, nbr, lon, lat = row()
    src = np.repeat(np.arange(COUNT), np.diff(ptr))
    extra = np.zeros(len(nbr))
    kind = np.zeros(len(nbr), np.int8)
    if river is not None:
        node, hours = river
        across = ((src == node) & (nbr == node + 1)) | ((src == node + 1) & (nbr == node))
        extra[across], kind[across] = hours, Barrier.RIVER
    march = 1.0 + extra
    barriers = strongholds.Barriers(extra, kind, march)
    return raids.RaidGround(ptr, nbr, src, march, barriers, np.ones(COUNT, bool),
                            unit_of(lon, lat).astype(np.float32), R_KM)


def realm_now(year: int, code: int = Code.HOSTILE) -> tuple[courts.Realm, raids.Neighbours]:
    """Two kingdoms that go on from last century's, with a border of 50 km; the eastern one
    has a tenth of the western's people and sends no raid, but stands on its way."""
    own = np.where(np.arange(COUNT) < 20, 0, 1).astype(np.int64)
    hearts = np.array([5, 34], np.int64)
    ids = (kingdom(100, 5), kingdom(100, 34))
    realm = courts.Realm(own, hearts, np.zeros(COUNT), np.array([0, 1]), np.array([0, 1]),
                         np.array([0, 1]), ids, ids)
    neighbours = raids.Neighbours(
        np.array([0]), np.array([1]), np.array([50.0]), np.array([code], np.int8),
        np.array([3e6, 3e5]), np.array([-1, -1]),
    )
    return realm, neighbours


RAID_TOWNS = [5, 12, 23, 27, 34]  # the raider's capital and a town, then the raided's three


def raid(
    year: int = 100, draws: Any = None, river: tuple[int, float] | None = None,
    before: strongholds.Strongholds | None = None, code: int = Code.HOSTILE,
) -> raids.Raided:
    realm, neighbours = realm_now(year, code)
    ground = raid_ground(river)
    nodes = np.array(RAID_TOWNS, np.int64)
    _, _, lon, lat = row()
    return raids.raids(
        year, SETTINGS, draws or FixedDraws(0.9), ground, realm, neighbours, nodes,
        town_ids(RAID_TOWNS), np.array([0, 4]), np.ones(len(nodes)),
        before if before is not None else strongholds.Strongholds.none(), realm.own, lon, lat,
    )


def test_a_raid_follows_a_way_and_takes_one_prize() -> None:
    got = raid()
    (one,) = got.raids
    path = one.path.tolist()
    assert path[0] == 5  # from the raider's capital
    assert all(abs(a - b) == 1 for a, b in pairwise(path))
    # The first town on each way: the raided's at 23 and the raider's own at 12.
    assert got.gate.tolist() == [False, True, True, False, False]
    assert got.fell.tolist() == [False, False, True, False, False]
    # One prize: the town behind the fallen stronghold; the capital counts for little.
    assert got.prize.tolist() == [False, False, False, True, False]
    assert path[-1] == 27 and not one.turned_back
    assert got.taken.tolist() == [False, False, True, True, False]
    kinds = [e.kind for e in got.events]
    assert kinds == [EventKind.RAID, EventKind.FOUNDED, EventKind.FOUNDED]
    fort, _ = got.entities
    assert fort.kind is EntityKind.STRONGHOLD and fort.attrs["sub_kind"] == "open town"
    (draft,) = got.drafts
    assert draft.march is March.RAID and draft.winner is Side.ATTACKER
    assert draft.met is not None and draft.met.sacked and not draft.met.held
    assert [p.node for p in draft.prizes] == [27]
    # The capital is the next prize by the same scores, further along the whole road.
    assert [p.node for p in draft.ahead] == [34] and draft.road == (*range(5, 35),)
    assert [[blame.kind for blame in by] for by in got.by] == [
        [], [], [SackKind.STRONGHOLD_TOWN], [SackKind.PRIZE], []]


def test_a_stronghold_that_holds_turns_the_raid_back() -> None:
    got = raid(draws=FixedDraws(0.1))
    (one,) = got.raids
    assert one.turned_back and one.path.tolist()[-1] == 23
    assert got.held.tolist() == [False, False, True, False, False]
    assert not got.taken.any() and not got.prize.any()
    assert got.events[0].kind is EventKind.RAID_TURNED_BACK
    (draft,) = got.drafts
    assert draft.winner is Side.DEFENDER and draft.met is not None and draft.met.held
    assert draft.ahead == ()  # a stronghold that holds has no prize behind it
    assert got.sites.state.tolist() == [1, 0]  # the way into the raider's land saw no raid


def test_a_raid_has_one_identity_however_it_ends() -> None:
    won, lost = raid().events[0], raid(draws=FixedDraws(0.1)).events[0]
    assert won.kind is EventKind.RAID and lost.kind is EventKind.RAID_TURNED_BACK
    assert won.id == lost.id
    # Both are placed where the raid entered the raided land, at node 20.
    assert won.where == lost.where
    assert won.where.lon == pytest.approx(20 * STEP) and won.where.lat == 0.0


def test_no_way_is_taken_twice_however_close_the_ways_lie() -> None:
    _, _, lon, lat = row()
    at = unit_of(lon, lat).astype(np.float32)
    apart = float(np.cos(0.5 / R_KM))  # ways half a kilometre apart
    # In float32 the product of node 1's vector with itself falls short of that cosine.
    assert float(at[1] @ at[1]) < apart <= float(at[0] @ at[0])
    links = np.arange(100, 100 + COUNT, dtype=np.int64)
    assert raids.spaced(links[1:], at[1:], 3, apart) == [101, 102, 103]
    assert raids.spaced(links, at, 3, apart) == [100, 101, 102]


def test_ways_with_no_least_distance_send_as_many_raids_as_the_border_has() -> None:
    close = replace(SETTINGS, raids=replace(SETTINGS.raids, raid_way_km=0.0, raid_host=1e5))
    realm, neighbours = realm_now(100)
    nodes = np.array(RAID_TOWNS, np.int64)
    _, _, lon, lat = row()
    got = raids.raids(
        100, close, FixedDraws(0.9), raid_ground(), realm, neighbours, nodes,
        town_ids(RAID_TOWNS), np.array([0, 4]), np.ones(len(nodes)),
        strongholds.Strongholds.none(), realm.own, lon, lat,
    )
    assert len(got.raids) == 1  # the row has one link over the border, taken once


def test_a_kingdom_stands_behind_a_river_and_its_town_is_the_stronghold() -> None:
    held = raid(draws=FixedDraws(0.5), river=(25, 6.0))
    # Behind the river at node 26; the town at 27 lies 10.5 km off and holds it.
    assert held.sites.node.tolist()[0] == 26 and held.sites.kind[0] == Barrier.RIVER
    assert held.sites.town.tolist()[0] == 27
    assert held.gate.tolist() == [False, True, False, True, False]
    # Behind a barrier a stronghold holds with HOLD_SITE (0.6): the draw of 0.5 holds, and
    # the raid takes its prize in front of it.
    assert held.held[3] and held.prize.tolist() == [False, False, True, False, False]
    assert held.entities[0].attrs["sub_kind"] == "river"


def test_a_stronghold_is_kept_until_unused_for_three_centuries() -> None:
    first = raid(100)
    assert first.strongholds.node.tolist() == [23, 12]
    reused = raid(200, before=first.strongholds)
    assert not reused.entities and reused.strongholds.used.tolist() == [200, 200]
    assert reused.strongholds.built.tolist() == [100, 100]
    quiet = reused.strongholds
    for year in (300, 400):  # allies send no ways: the strongholds stand unused
        quiet = raid(year, before=quiet, code=Code.SAME_BLOC).strongholds
        assert quiet.node.tolist() == [23, 12]
    left = raid(500, before=quiet, code=Code.SAME_BLOC)
    assert not len(left.strongholds)
    gone = left.events
    assert [e.kind for e in gone] == [EventKind.ABANDONED] * 2
    assert gone[0].effects[0].lever is Lever.SITE
    assert gone[0].effects[0].numbers["abandon"] is True
    assert [e.who[0].id for e in gone] == [e.id for e in first.entities]


def test_stronghold_columns_round_trip_through_a_snapshot() -> None:
    got = raid()
    snapshot = Snapshot.of(100, got.columns())
    again = strongholds.Strongholds.of(snapshot)
    assert again.items() == got.strongholds.items()
    assert snapshot[raids.GATE].tolist() == got.gate.tolist()
    assert snapshot[raids.HELD].tolist() == got.held.tolist()


def test_barriers_are_rivers_divides_that_are_passes_and_landings() -> None:
    # Six nodes in a row; the last is sea. 0 and 1 drain to 0, 2 to 3, 3 is an outlet,
    # 4 drains into the sea. A big stream runs at 3 and 4.
    ptr, nbr, _, _ = row(6)
    src = np.repeat(np.arange(6), np.diff(ptr))
    land = np.array([True] * 5 + [False])
    receiver = np.array([-1, 0, 3, -1, 5, -1], np.int64)
    discharge = np.array([0.0, 0.0, 0.0, 60.0, 60.0, 0.0])

    def found(divide_h: float) -> strongholds.Barriers:
        walk = np.where(land[src] & land[nbr], 1.0, np.inf)
        rule = walk.copy()
        rule[((src == 1) & (nbr == 2)) | ((src == 2) & (nbr == 1))] = 1.0 + divide_h
        rule[((src == 3) & (nbr == 4)) | ((src == 4) & (nbr == 3))] = 21.0
        travel = np.where(land[src] & land[nbr], 1.0, 6.0)
        graph = rule_graph(ptr, nbr, rule, travel, SETTINGS.kingdoms)
        return strongholds.barriers(ptr, nbr, walk, rule, travel, graph, land, receiver,
                                    discharge, SETTINGS)

    def link(b: strongholds.Barriers, x: int, y: int) -> tuple[float, int, float]:
        q = int(np.flatnonzero((src == x) & (nbr == y))[0])
        return float(b.extra[q]), int(b.kind[q]), float(b.march_h[q])

    pass_ = found(80.0)
    assert link(pass_, 0, 1) == (0.0, Barrier.OPEN, 1.0)
    assert link(pass_, 1, 2) == (80.0, Barrier.DIVIDE, 81.0)
    assert link(pass_, 3, 4) == (20.0, Barrier.RIVER, 21.0)
    assert link(pass_, 4, 5)[:2] == (12.0, Barrier.LANDING)  # 6 h of travel and a landing
    weak = found(20.0)  # a divide under PASS_H is no pass: open, and marched as plain
    assert link(weak, 1, 2) == (0.0, Barrier.OPEN, 1.0)


def test_a_way_stands_behind_the_strongest_barrier_within_reach() -> None:
    ground = raid_ground()
    extra = ground.barriers.extra.copy()
    kind = ground.barriers.kind.copy()
    for node, hours in ((22, 6.0), (24, 9.0)):
        across = ((ground.src == node) & (ground.nbr == node + 1)) | (
            (ground.src == node + 1) & (ground.nbr == node))
        extra[across], kind[across] = hours, Barrier.DIVIDE
    barriers = strongholds.Barriers(extra, kind, 1.0 + extra)
    path = np.arange(15, 35, dtype=np.int64)
    mine = path >= 20
    site = strongholds.site_at(path, mine, ground.ptr, ground.nbr, barriers, SETTINGS)
    assert int(path[site.at]) == 25 and site.hours == 9.0 and site.kind == Barrier.DIVIDE
    assert site.seen == 1 << Barrier.DIVIDE
    first = SETTINGS.with_values({"SITE_FIRST": True})
    site = strongholds.site_at(path, mine, ground.ptr, ground.nbr, barriers, first)
    assert int(path[site.at]) == 23 and site.hours == 6.0


# Wars


def war_world(power: tuple[float, float], creed: tuple[int, int] = (1, 1)
              ) -> tuple[courts.Realm, marches.Before, marches.Towns, list[Change]]:
    """Last century's two kingdoms, the eastern one taken by the western this century."""
    ptr, nbr, lon, lat = row()
    ground = markets.TradeGround(ptr, nbr, np.ones(len(nbr)), np.ones(len(nbr)),
                                 np.ones(COUNT, bool), np.ones(COUNT), np.ones(COUNT, bool),
                                 np.zeros(COUNT, bool), lon, lat)
    nodes = np.array(RAID_TOWNS, np.int64)
    owner = markets.markets(ground, nodes, np.ones(COUNT)).owner.astype(np.int64)
    town = marches.Towns(nodes, town_ids(RAID_TOWNS), np.full(len(nodes), 20_000.0), owner,
                         markets.freight(ground, nodes))
    old_own = np.where(np.arange(COUNT) < 20, 0, 1).astype(np.int64)
    before = marches.Before(
        old_own, np.array([5, 34]), np.array(power), np.array([0, 1]), np.array([-1, -1]),
        np.array([[0, Code.HOSTILE], [Code.HOSTILE, 0]], np.int8), np.array([5, 34]),
        np.array(creed),
    )
    ids = (kingdom(100, 5), kingdom(100, 34))
    realm = courts.Realm(np.zeros(COUNT, np.int64), np.array([5]), np.zeros(COUNT),
                         np.array([0]), np.array([0]), np.array([0, -1]), ids[:1], ids)
    return realm, before, town, [Change(ChangeKind.TAKEN, old=1, by=0)]


def fight(power: tuple[float, float], creed: tuple[int, int] = (1, 1), draws: Any = None
          ) -> tuple[marches.Wars, marches.Towns, courts.Realm, marches.Before]:
    realm, before, town, changes = war_world(power, creed)
    _, _, lon, lat = row()
    got = marches.wars(200, SETTINGS, draws or FixedDraws(), realm, before, changes, town,
                       np.ones(COUNT, bool), marches.Others(), (), lon, lat)
    return got, town, realm, before


def test_a_kingdom_taken_by_force_is_sacked_and_the_army_plunders_its_way() -> None:
    got, _, _, _ = fight((4.5e6, 3e6))
    assert not got.yielded
    (army,) = got.armies
    assert army.kind is courts.WarKind.TAKEN
    (conquest,) = got.events
    assert conquest.kind is EventKind.CONQUEST and army.cause == conquest.id
    assert got.sacked.tolist() == [False, False, False, False, True]  # the capital at 34
    blame = got.sacked_by[4]
    assert blame is not None and blame.cause == conquest.id and blame.kind is SackKind.TARGET
    # The loser's towns on the way, at 20,000 people, are plundered with WAR_MARCH.
    assert got.chance.tolist() == [0.0, 0.0, 1.0, 1.0, 1.0]
    (march,) = got.marched
    assert march.towns.tolist() == [5, 12, 23, 27, 34]
    (draft,) = got.drafts
    assert draft.march is March.KINGDOM_TAKEN and draft.stormed
    assert draft.target is not None and draft.target.node == 34


def test_a_kingdom_yields_to_a_crown_with_twice_its_people_and_is_not_sacked() -> None:
    got, _, _, _ = fight((6e6, 3e6))
    assert got.yielded == frozenset({1})
    (army,) = got.armies
    assert army.kind is courts.WarKind.YIELDED
    assert [e.kind for e in got.events] == [EventKind.YIELDED]
    assert not got.sacked.any() and not got.chance.any()
    (draft,) = got.drafts
    assert draft.march is March.YIELDED and not draft.stormed


def test_a_war_of_faith_is_fought_out_however_strong_the_crown() -> None:
    got, _, _, _ = fight((6e6, 3e6), creed=(1, 2))
    assert not got.yielded and got.crusade == frozenset({1})
    assert got.sacked[4]


def test_a_conqueror_moves_into_the_largest_town_he_took_by_storm() -> None:
    got, town, realm, before = fight((4.5e6, 3e6))
    size = np.array([100.0, 20.0, 30.0, 40.0, 80.0])  # the loser's capital is the largest
    moved = courts.move_in(SETTINGS, realm, np.array([0], np.int64), town.node, size,
                           got.armies, before.own, before.capital)
    assert moved.capital.tolist() == [4] and moved.stormed.tolist() == [4]
    assert moved.cause[0] == got.events[0].id
    yielded, *_ = fight((6e6, 3e6))
    calm = courts.move_in(SETTINGS, realm, np.array([0], np.int64), town.node, size,
                          yielded.armies, before.own, before.capital)
    assert calm.capital.tolist() == [4] and calm.stormed.tolist() == [-1]


# Plunder


def shock_of(nodes: NDArray[np.int64], year: int) -> NDArray[np.float64]:
    """The towns' scar of a plunder, as the towns stage draws it."""
    return towns.scar_shock(SETTINGS, FixedDraws(0.5), nodes, year)


def charged(done: plunder.Plundered, ids: tuple[Identity, ...], shock: NDArray[np.float64]
            ) -> tuple[Event, ...]:
    """The rows of a plunder with what each does to its town, all of them on one date."""
    return plunder.charged(done.events, done.acts, ids, shock, SETTINGS.wars.sack)


def share_of(shock: float) -> float:
    """The share of its trade a first harm of this severity takes."""
    return float(1 - np.exp(-shock))


def peace_of(got: marches.Wars, capital: int) -> plunder.Peace:
    return plunder.Peace(got.now_own, got.grow, np.array([0]), np.array([capital]),
                         np.array([capital]))


def test_plunder_goes_through_the_town_damage_lever() -> None:
    got, town, realm, _ = fight((4.5e6, 3e6))
    struck = plunder.Struck(got.chance, got.chance_by, got.sacked, got.sacked_by,
                            np.zeros(5, bool), np.zeros(5, bool), np.zeros(5, bool), ((),) * 5)
    _, _, lon, lat = row()
    unit = unit_of(lon, lat).astype(np.float32)
    done = plunder.plunder(200, SETTINGS, FixedDraws(0.5), town.node, town.ids,
                           np.ones(5, bool), struck, peace_of(got, 0), realm.ids, got.drafts,
                           unit, R_KM, lon, lat)
    # Towns 2 to 4 lie on the march (chance 1); the capital at 0 sits.
    assert done.plundered.tolist() == [False, False, True, True, True]
    assert done.why.tolist() == [0, 0, 1, 1, 1]
    assert not any(e.effects for e in done.events)  # proposals, until they are judged
    sacks = charged(done, town.ids, shock_of(town.node, 200))
    assert all(e.kind is EventKind.SACK for e in sacks)
    assert len(sacks) == 3 and all(e.caused_by == (got.events[0].id,) for e in sacks)
    capital = next(e for e in sacks if e.who[0].id == town.ids[4])
    lasting = [eff.numbers["lasting"] for eff in capital.effects]
    assert lasting == [False, True]  # the sack's blow and the plunder's lasting loss
    sacked, plundered, why = plunder.felt(sacks, done.acts, town.ids)
    assert sacked.tolist() == got.sacked.tolist()
    assert (plundered.tolist(), why.tolist()) == (done.plundered.tolist(), done.why.tolist())
    # Without the capital's row and act, as once a ward turned them away, the town is spared.
    sacked, plundered, why = plunder.felt(
        [e for e in sacks if e is not capital], [a for a in done.acts if a.town != 4], town.ids)
    assert not sacked.any() and plundered.tolist() == [False, False, True, True, False]
    assert why.tolist() == [0, 0, 1, 1, 0]
    (draft,) = done.drafts
    kinds = {sack.town.node: kind for sack, kind in draft.sacks}
    assert kinds == {23: SackKind.ON_WAY, 27: SackKind.ON_WAY, 34: SackKind.TARGET}


@dataclass(frozen=True, eq=False)
class Storms:
    """Conquerors who moved in, as the towns stage tells them."""

    stormed: NDArray[np.int64]
    stormed_by: tuple[Identity | None, ...]


def test_a_conqueror_who_moves_in_sacks_the_town_he_stormed() -> None:
    got, town, realm, _ = fight((4.5e6, 3e6))
    struck = plunder.Struck(got.chance, got.chance_by, got.sacked, got.sacked_by,
                            np.zeros(5, bool), np.zeros(5, bool), np.zeros(5, bool), ((),) * 5)
    _, _, lon, lat = row()
    shock = shock_of(town.node, 200)
    done = plunder.plunder(200, SETTINGS, FixedDraws(0.5), town.node, town.ids,
                           np.ones(5, bool), struck, peace_of(got, 0), realm.ids, got.drafts,
                           unit_of(lon, lat).astype(np.float32), R_KM, lon, lat)
    harms = charged(done, town.ids, shock)
    scars = plunder.Scars.of(harms, town.ids, shock)
    taking = got.events[0].id
    # The capital he stormed already has its sack, and the loss of it: nothing changes.
    assert scars.storm(4, taking) is None
    same = plunder.storm(200, Storms(np.array([4]), (taking,)), town.node, town.ids, scars,
                         harms, done.drafts, lon, lat)
    assert same == (harms, frozenset())
    # A town of his own way that nobody plundered gets a sack caused by the taking.
    events, added = plunder.storm(
        200, Storms(np.array([1]), (taking,)), town.node, town.ids, scars, harms,
        done.drafts, lon, lat)
    (sack,) = events[len(harms):]
    assert sack.kind is EventKind.SACK and sack.caused_by == (taking,)
    assert sack.id == act_identity("sack", taking, town.ids[1])
    assert added == {sack.id}
    assert sack.who[0].id == town.ids[1] and sack.who[1].role == "attacker"
    (lasting,) = sack.effects
    assert lasting.numbers == {"share": share_of(shock[1]), "lasting": True}
    _, plundered = plunder.damage(events, town.ids)
    assert plundered.tolist() == [False, True, True, True, True]


def test_a_storm_of_a_town_another_army_sacked_is_a_sack_of_its_own() -> None:
    got, town, realm, _ = fight((4.5e6, 3e6))
    struck = plunder.Struck(got.chance, got.chance_by, got.sacked, got.sacked_by,
                            np.zeros(5, bool), np.zeros(5, bool), np.zeros(5, bool), ((),) * 5)
    _, _, lon, lat = row()
    shock = shock_of(town.node, 200)
    done = plunder.plunder(200, SETTINGS, FixedDraws(0.5), town.node, town.ids,
                           np.ones(5, bool), struck, peace_of(got, 0), realm.ids, got.drafts,
                           unit_of(lon, lat).astype(np.float32), R_KM, lon, lat)
    harms = charged(done, town.ids, shock)
    first = got.events[0].id
    # A second war of the century, by the same roads: its conqueror storms town 2, which
    # the first war's army plundered on its way.
    second = replace(got.events[0], id=Identity("event", "the-second-war")).id
    (plan_first,) = done.drafts
    plans = (plan_first, replace(plan_first, parent=second, attacker=town.ids[0], sacks=()))
    was = next(e for e in harms if e.kind is EventKind.SACK and e.who[0].id == town.ids[2])
    assert was.caused_by == (first,)
    scars = plunder.Scars.of(harms, town.ids, shock)
    events, added = plunder.storm(200, Storms(np.array([2]), (second,)), town.node,
                                  town.ids, scars, harms, plans, lon, lat)
    assert events[:len(harms)] == harms  # the first war's sack is as it was
    (sack,) = events[len(harms):]
    assert sack.kind is EventKind.SACK and sack.caused_by == (second,) and sack.id != was.id
    assert added == {sack.id} and sack.where == was.where
    assert [who.id for who in sack.who] == [town.ids[2], town.ids[0]]  # by its own attacker
    # It is the town's second harm of the century, and takes half of what the first took.
    s = share_of(shock[2])
    assert [e.numbers for e in was.effects] == [{"share": s, "lasting": True}]
    assert [e.numbers for e in sack.effects] == [{"share": s / 2, "lasting": True}]
    assert scars.storm(2, second) == s / 2
    both = plunder.Scars.of(events, town.ids, shock)
    assert both.shock[2] == pytest.approx(-np.log1p(-s) - np.log1p(-s / 2))
    assert (scars.count[2], both.count[2]) == (1, 2)


def test_a_storm_brings_the_first_lasting_loss_to_a_town_that_has_none() -> None:
    got, town, _, _ = fight((4.5e6, 3e6))
    _, _, lon, lat = row()
    shock = shock_of(town.node, 200)
    first = got.events[0].id
    second = replace(got.events[0], id=Identity("event", "the-second-war")).id
    # Town 4, the capital the first war sacked: a sack with the blow that does not last.
    blow = Effect(Lever.TOWN_DAMAGE, town.ids[4], {"share": 0.5, "lasting": False})
    place = town_records.place_of(float(lon[town.node[4]]), float(lat[town.node[4]]))
    was = town_records.event(EventKind.SACK, 200, place, [(town.ids[4], "town")],
                             caused_by=(first,), effects=(blow,),
                             identity=act_identity("sack", first, town.ids[4]))
    scars = plunder.Scars.of((was,), town.ids, shock)
    assert not scars.count.any() and not scars.shock.any()  # the blow is no lasting loss
    events, added = plunder.storm(200, Storms(np.array([4]), (second,)), town.node,
                                  town.ids, scars, (was,), (), lon, lat)
    assert events[0] == was
    (lasting,) = events[1].effects
    assert lasting.numbers == {"share": share_of(shock[4]), "lasting": True}
    assert added == {events[1].id}
    # Stormed by the war that sacked it: one act.
    (sack,), added = plunder.storm(200, Storms(np.array([4]), (first,)), town.node, town.ids,
                                   scars, (was,), (), lon, lat)
    assert sack == replace(was, effects=(blow, lasting)) and not added


def test_a_town_far_from_its_court_is_plundered_in_unrest() -> None:
    _, _, lon, lat = row(10, 1.0)
    nodes = np.array([0, 3, 7], np.int64)
    ids = tuple(generated(EntityKind.TOWN, 100, cell_of(float(n), 0.0)) for n in nodes)
    none: tuple[None, ...] = (None,) * 3
    struck = plunder.Struck(np.zeros(3), none, np.zeros(3, bool), none, np.zeros(3, bool),
                            np.zeros(3, bool), np.zeros(3, bool), ((),) * 3)
    peace = plunder.Peace(np.zeros(3, np.int64), np.ones(3), np.array([0]), np.array([0]),
                          np.array([0]))
    unit = unit_of(lon, lat).astype(np.float32)
    # 314 km from the court is within its peace; 733 km lies beyond UNREST_KM's 600.
    done = plunder.plunder(100, SETTINGS, FixedDraws(0.1), nodes, ids, np.ones(3, bool),
                           struck, peace, (kingdom(100, 0),), (), unit, R_KM, lon, lat)
    assert done.plundered.tolist() == [False, False, True]
    assert done.why.tolist() == [0, 0, plunder.IN_UNREST]
    (event,) = charged(done, ids, shock_of(nodes, 100))
    assert event.kind is EventKind.UNREST and event.effects[0].numbers["lasting"] is True


# Dates and repeats


def march_ground() -> MarchGround:
    ptr, nbr, lon, lat = row()
    links = len(nbr)
    return MarchGround(R_KM, unit_of(lon, lat), ptr, nbr, np.ones(links), np.zeros(links),
                       np.zeros(links, np.int8), np.ones(COUNT, bool), np.zeros(COUNT))


def test_drafts_are_planned_once_their_causes_are_dated() -> None:
    got, town, realm, _ = fight((4.5e6, 3e6))
    _, _, lon, lat = row()
    unit = unit_of(lon, lat).astype(np.float32)
    struck = plunder.Struck(got.chance, got.chance_by, got.sacked, got.sacked_by,
                            np.zeros(5, bool), np.zeros(5, bool), np.zeros(5, bool), ((),) * 5)
    done = plunder.plunder(200, SETTINGS, FixedDraws(0.5), town.node, town.ids,
                           np.ones(5, bool), struck, peace_of(got, 0), realm.ids, got.drafts,
                           unit, R_KM, lon, lat)
    terms = SpanSettings(SETTINGS, 360)
    ground = march_ground()
    (draft,) = done.drafts
    war = draft.war(placed=150, after=150 * 360, depth=0)
    planned = plan(war, ground, terms, 7)
    assert 150 * 360 <= planned.start < planned.end <= 201 * 360
    for sack, kind in draft.sacks:
        span = sack_dates(planned, sack, kind, 7)
        assert planned.start <= span.start < span.end <= planned.end + 3
    raided = raid(200, draws=FixedDraws(0.9))
    (attack,) = raided.drafts
    planned = plan(attack.war(placed=150, after=150 * 360, depth=0), ground, terms, 7)
    assert planned.prizes and planned.prizes[0][0] == attack.prizes[0].id


def digest(*values: Any) -> str:
    h = sha256()
    for value in values:
        if isinstance(value, np.ndarray):
            array = cast(NDArray[Any], value)
            h.update(np.ascontiguousarray(array).tobytes())
        else:
            h.update(repr(value).encode())
    return h.hexdigest()


def run_all(seed: int) -> str:
    draws = HashDraws(seed)
    got, town, realm, _ = fight((4.5e6, 3e6), draws=draws)
    raided = raid(200, draws=draws)
    _, _, lon, lat = row()
    unit = unit_of(lon, lat).astype(np.float32)
    struck = plunder.Struck.of(got, replace(raided, by=(None,) * 5))
    done = plunder.plunder(200, SETTINGS, draws, town.node, town.ids, np.ones(5, bool), struck,
                           peace_of(got, 0), realm.ids, got.drafts + raided.drafts, unit, R_KM,
                           lon, lat)
    return digest(got.sacked, got.chance, got.events, raided.taken, raided.held, raided.events,
                  raided.strongholds.node, done.plundered, done.why, done.events, done.acts,
                  charged(done, town.ids, towns.scar_shock(SETTINGS, draws, town.node, 200)),
                  [d.sacks for d in done.drafts])


def test_a_repeat_run_gives_identical_hashes() -> None:
    assert run_all(20261119) == run_all(20261119)


def test_rows_are_undated_with_the_century() -> None:
    got = raid(300)
    for event in got.events:
        assert event.start.year == 300 and event.start.precision.value == "century"
    assert got.entities[0].born.year == 300


def test_a_raid_needs_strength() -> None:
    realm, neighbours = realm_now(100)
    weak = replace(neighbours, power=np.array([3e5, 3e6]))  # now the eastern one is strong
    ground = raid_ground()
    nodes = np.array(RAID_TOWNS, np.int64)
    _, _, lon, lat = row()
    got = raids.raids(100, SETTINGS, FixedDraws(0.9), ground, realm, weak, nodes,
                      town_ids(RAID_TOWNS), np.array([0, 4]), np.ones(5),
                      strongholds.Strongholds.none(), realm.own, lon, lat)
    # The weak kingdom sends a tenth of a raid and its draw of 0.9 sends none; the strong one
    # raids it.
    assert [(r.by, r.on) for r in got.raids] == [(1, 0)]
    assert got.plan[1] == 1


@pytest.mark.parametrize("year", [100, 2000])
def test_stronghold_identities_hold_their_year_and_place(year: int) -> None:
    identity = strongholds.stronghold_identity(2.3, 0.0, year)
    assert identity == generated(EntityKind.STRONGHOLD, year, cell_of(2.3, 0.0))
