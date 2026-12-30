"""Towns, courts and houses (LW-B4) on small synthetic worlds."""

from dataclasses import replace
from hashlib import sha256
from typing import Any

import numpy as np
import pytest
from numpy.typing import NDArray

from map_maker.history.domain import chance
from map_maker.history.domain.dates import Precision
from map_maker.history.domain.ids import Identity, cell_of, generated
from map_maker.history.domain.record import EventKind
from map_maker.history.domain.settings import Settings
from map_maker.history.domain.state import Snapshot
from map_maker.history.pipeline import courts, houses, markets, towns
from map_maker.history.pipeline.draws import HashDraws
from map_maker.history.pipeline.potential import RuleGraph

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]

SETTINGS = Settings()


class FixedDraws:
    """Draws that are the same for every key: no calamity, no fortune, even lots."""

    def __init__(self, uniform: float = 0.5, normal: float = 0.0, gumbel: float = 0.0) -> None:
        self.values = (uniform, normal, gumbel)

    def uniform(self, keys: I64, year: int, salt: chance.Salt) -> F64:
        return np.full(len(keys), self.values[0])

    def normal(self, keys: I64, year: int, salt: chance.Salt) -> F64:
        return np.full(len(keys), self.values[1])

    def gumbel(self, keys: I64, year: int, salt: chance.Salt) -> F64:
        return np.full(len(keys), self.values[2])


def line(count: int = 30, spacing: float = 0.5) -> markets.TradeGround:
    """Nodes in a row along the equator, an hour on foot apart, all habitable land."""
    nbr: list[int] = []
    ptr = [0]
    for i in range(count):
        nbr += [j for j in (i - 1, i + 1) if 0 <= j < count]
        ptr.append(len(nbr))
    links = len(nbr)
    return markets.TradeGround(
        np.array(ptr, dtype=np.int64), np.array(nbr, dtype=np.int64), np.ones(links),
        np.ones(links), np.ones(count, dtype=bool), np.ones(count), np.ones(count, dtype=bool),
        np.zeros(count, dtype=bool), np.arange(count, dtype=np.float64) * spacing, np.zeros(count),
    )


def people_at(count: int, **at: float) -> F64:
    people = np.zeros(count)
    for node, value in at.items():
        people[int(node.removeprefix("n"))] = value
    return people


def table(sites: towns.Sites, size: float) -> towns.TownTable:
    """Last century's towns of ``sites``, each of ``size`` people."""
    count = len(sites.node)
    full = np.full(count, size)
    zero = np.zeros(count)
    return towns.TownTable(
        sites.node, sites.founded, full, full, full, zero, sites.markets.served_all, zero, zero,
        zero, zero, np.zeros((count, towns.ORDERS)),
    )


def no_towns() -> towns.TownTable:
    empty = np.zeros(0)
    return towns.TownTable(
        np.zeros(0, np.int64), np.zeros(0, np.int32), empty, empty, empty, empty, empty, empty,
        empty, empty, empty, np.zeros((0, towns.ORDERS)),
    )


def kingdom_ids(year: int, hearts: list[int]) -> tuple[Identity, ...]:
    return tuple(generated("kingdom", year, cell_of(h * 0.5, 0.0)) for h in hearts)


def test_a_deserted_town_is_resettled_first_and_keeps_its_founding_year() -> None:
    ground = line()
    first = towns.place_sites(100, people_at(30, n5=6000), ground, None, towns.DesertedSites.none())
    assert first.new.tolist() == [5] and first.founded.tolist() == [100]
    born = first.entities[0].id
    second = towns.place_sites(
        200, people_at(30, n5=100), ground, table(first, 300.0), first.deserted
    )
    assert len(second.node) == 0 and second.deserted.node.tolist() == [5]
    assert second.deserted.founded.tolist() == [100] and second.deserted.peak.tolist() == [300.0]
    assert [e.kind for e in second.events] == [EventKind.ABANDONED]
    assert second.events[0].who[0].id == born
    # Without memory the town would stand at node 6, whose score is higher and whose
    # market takes node 5; the deserted site claims first.
    third = towns.place_sites(
        300, people_at(30, n5=4000, n6=4000, n7=2000), ground, no_towns(), second.deserted,
    )
    assert third.node.tolist() == [5] and third.founded.tolist() == [100]
    assert third.resettled.tolist() == [True] and third.deserted_peak.tolist() == [300.0]
    assert len(third.deserted.node) == 0 and third.taken_again.tolist() == [True]
    assert [e.kind for e in third.events] == [EventKind.RESETTLED]
    assert third.events[0].who[0].id == born
    fresh = towns.place_sites(
        300, people_at(30, n5=4000, n6=4000, n7=2000), ground, None, towns.DesertedSites.none(),
    )
    assert fresh.node.tolist() == [6]


def test_rows_are_undated_with_the_century() -> None:
    sites = towns.place_sites(100, people_at(30, n5=6000), line(), None, towns.DesertedSites.none())
    for event in sites.events:
        assert (event.start.year, event.start.precision) == (100, Precision.CENTURY)
    assert sites.entities[0].born.year == 100


def two_kingdoms(ground: markets.TradeGround, people: F64, year: int = 100) -> dict[str, Any]:
    """Towns at nodes 5 and 25, each the heart of a kingdom of its half of the line."""
    sites = towns.place_sites(year, people, ground, None, towns.DesertedSites.none())
    size = ground.size
    own = np.where(np.arange(size) < size // 2, 0, 1).astype(np.int64)
    realm = courts.Realm(
        own, np.array([5, 25], np.int64), np.zeros(size), np.array([-1, -1], np.int64),
        np.array([-1, -1], np.int64), np.zeros(0, np.int64), kingdom_ids(year, [5, 25]), (),
    )
    power = np.array([people[own == 0].sum(), people[own == 1].sum()])
    friction = np.full((3, 3), 0.5, dtype=np.float32)
    np.fill_diagonal(friction, 1.0)
    blocs = courts.Blocs(
        np.array([0, 1], np.int64), np.zeros(2, bool), np.zeros((2, 2), np.int8), power, friction,
    )
    plan = towns.CourtPlan(
        np.full(2, -1, np.int64), np.full(size, 100.0), np.zeros(0, np.int64), (None, None),
    )
    count = len(sites.node)
    harm = towns.Harm(
        np.zeros(count, bool), np.zeros(count, bool), np.zeros(count, bool),
        np.zeros(count, np.uint8), np.zeros(count), lambda t, taking: None, (),
        np.full(size, -1, np.int64),
    )
    return dict(sites=sites, realm=realm, blocs=blocs, plan=plan, harm=harm)


def test_a_larger_market_makes_a_larger_town() -> None:
    ground = line()
    people = people_at(30, n5=20000, n25=6000)
    world = two_kingdoms(ground, people)
    grown = towns.grow_towns(100, SETTINGS, FixedDraws(), ground, before=None, **world)
    sites: towns.Sites = world["sites"]
    big, small = sites.node.tolist().index(5), sites.node.tolist().index(25)
    assert sites.markets.served_all[big] > sites.markets.served_all[small]
    assert grown.plain_target[big] > grown.plain_target[small]
    assert grown.size[big] > grown.size[small]
    assert grown.capital_node.tolist() == [5, 25]


def test_the_scars_of_a_century_and_of_a_storm_add_up(monkeypatch: pytest.MonkeyPatch) -> None:
    """The settings take half a shock at once and leave the rest due."""
    ground = line()
    world = two_kingdoms(ground, people_at(30, n5=20000, n25=6000))
    sites: towns.Sites = world["sites"]
    first, t = (sites.node.tolist().index(n) for n in (5, 25))
    taking = Identity.parse("event-0000000000ab")
    calm = towns.grow_towns(100, SETTINGS, FixedDraws(), ground, before=None, **world)
    before = towns.TownTable.of(Snapshot.of(100, calm.columns(sites)))
    assert before is not None and not before.scar.any() and not before.scar_due.any()

    def storm(*_: Any) -> courts.MovedIn:
        return courts.MovedIn(np.array([first, t], np.int64), np.array([True, False]),
                              np.array([t, -1], np.int64), (taking, None))

    asked: list[tuple[int, Identity | None]] = []

    def next_share(town: int, by: Identity | None) -> float | None:
        asked.append((town, by))
        return 0.1 if len(asked) == 1 else None

    monkeypatch.setattr(courts, "move_in", storm)
    shock = np.zeros(len(sites.node))
    shock[[first, t]] = -np.log1p(-0.4) - np.log1p(-0.2), -np.log1p(-0.2)
    world["harm"] = replace(world["harm"], plundered=shock > 0, shock=shock, storm=next_share)
    grown = towns.grow_towns(200, SETTINGS, FixedDraws(), ground, before=before, **world)
    assert grown.scar[first] == pytest.approx(shock[first] / 2)
    assert grown.scar[t] == pytest.approx((shock[t] - np.log1p(-0.1)) / 2)
    assert grown.scar_due.tolist() == pytest.approx(grown.scar.tolist())
    assert shock[t] == -np.log1p(-0.2)  # the century's own harm is left as it was
    # A storm by a war whose sack has the town's loss adds nothing.
    again = towns.grow_towns(200, SETTINGS, FixedDraws(), ground, before=before, **world)
    assert again.scar[t] == pytest.approx(shock[t] / 2) and again.plundered[t]
    # A town founded in the century has no row of a plunder, so only the storm marks it.
    young = towns.grow_towns(100, SETTINGS, FixedDraws(), ground, before=None, **world)
    assert not young.scar.any() and np.flatnonzero(young.plundered).tolist() == [t]
    assert asked == [(t, taking)] * 3


def test_a_repeat_run_gives_identical_hashes() -> None:
    ground = line()
    people = people_at(30, n5=20000, n25=6000)

    def digest() -> str:
        world = two_kingdoms(ground, people)
        grown = towns.grow_towns(100, SETTINGS, HashDraws(7), ground, before=None, **world)
        hashed = sha256()
        for value in grown.columns(world["sites"]).values():
            hashed.update(np.ascontiguousarray(value).tobytes())
        for event in (*world["sites"].events, *grown.events):
            hashed.update(repr(event).encode())
        return hashed.hexdigest()

    assert digest() == digest()


def test_town_columns_round_trip_through_a_snapshot() -> None:
    ground = line()
    people = people_at(30, n5=20000, n25=6000)
    world = two_kingdoms(ground, people)
    grown = towns.grow_towns(100, SETTINGS, HashDraws(7), ground, before=None, **world)
    snapshot = Snapshot.of(100, grown.columns(world["sites"]))
    again = towns.TownTable.of(snapshot)
    assert again is not None
    assert np.array_equal(again.size, grown.size)
    assert np.array_equal(again.node, world["sites"].node)
    assert towns.TownTable.of(Snapshot.empty(0)) is None


def realm_of(own: I64, hearts: list[int], pred: list[int], succ: list[int]) -> courts.Realm:
    return courts.Realm(
        own, np.array(hearts, np.int64), np.zeros(len(own)), np.array(pred, np.int64),
        np.array(pred, np.int64), np.array(succ, np.int64), kingdom_ids(200, hearts),
        tuple(generated("kingdom", 100, cell_of(0.0, 0.0), i) for i in range(len(succ))),
    )


@pytest.mark.parametrize(("rival", "stays"), [(2.5, True), (3.5, False)])
def test_a_capital_stays_unless_a_town_well_inside_is_several_times_its_size(
    rival: float, stays: bool
) -> None:
    town_nodes = np.array([2, 8], np.int64)
    realm = realm_of(np.zeros(10, np.int64), [2], [0], [0])
    owner = np.zeros(10, np.int32)
    capital = courts.capitals(
        SETTINGS, realm, owner, town_nodes, np.zeros(2, np.int64), np.array([100.0, 100.0 * rival]),
        np.full(10, 100.0), np.array([2], np.int64),
    )
    assert capital.tolist() == ([0] if stays else [1])


def test_a_capital_outside_its_kingdom_moves_to_the_largest_town() -> None:
    town_nodes = np.array([2, 8], np.int64)
    own = np.array([1, 1, 1, 1, 1, 0, 0, 0, 0, 0], np.int64)
    realm = realm_of(own, [8, 2], [0, -1], [0])
    capital = courts.capitals(
        SETTINGS, realm, np.zeros(10, np.int32), town_nodes, own[town_nodes],
        np.array([1000.0, 10.0]), np.full(10, 100.0), np.array([2, -1], np.int64),
    )
    assert capital.tolist() == [1, 0]


def test_a_court_adds_people_slowly_and_leaves_faster() -> None:
    came = courts.court_lag(SETTINGS, np.array([1000.0]), np.array([0.0]), 100)
    left = courts.court_lag(SETTINGS, np.array([0.0]), np.array([1000.0]), 100)
    assert 0 < came[0] < 1000 - left[0] < 1000
    assert came[0] == pytest.approx(1000 * (1 - np.exp(-100 / 300)))


def test_a_conqueror_moves_into_the_largest_town_he_stormed() -> None:
    town_nodes = np.array([1, 3, 6], np.int64)
    own_before = np.array([0, 0, 0, 0, 1, 1, 1, 1], np.int64)
    own = np.zeros(8, np.int64)
    realm = realm_of(own, [1], [0], [0, -1])
    wars = (courts.War(0, 1, courts.WarKind.TAKEN),)
    moved = courts.move_in(
        SETTINGS, realm, np.array([0], np.int64), town_nodes, np.array([100.0, 20.0, 80.0]), wars,
        own_before, np.array([1, 6], np.int64),
    )
    assert moved.capital.tolist() == [2] and moved.moved.tolist() == [True]
    assert moved.stormed.tolist() == [2]
    yielded = courts.move_in(
        SETTINGS, realm, np.array([0], np.int64), town_nodes, np.array([100.0, 20.0, 80.0]),
        (courts.War(0, 1, courts.WarKind.YIELDED),), own_before, np.array([1, 6], np.int64),
    )
    assert yielded.capital.tolist() == [2] and yielded.stormed.tolist() == [-1]
    small = courts.move_in(
        SETTINGS, realm, np.array([0], np.int64), town_nodes, np.array([100.0, 20.0, 30.0]), wars,
        own_before, np.array([1, 6], np.int64),
    )
    assert small.capital.tolist() == [0] and not small.moved.any()


def rule(
    year: int, before: houses.HouseTable | None, pred: list[int], succ: list[int]
) -> houses.Houses:
    ground = line(10)
    realm = courts.Realm(
        np.zeros(10, np.int64), np.array([3], np.int64), np.zeros(10), np.array(pred, np.int64),
        np.array(pred, np.int64), np.array(succ, np.int64),
        (generated("kingdom", year, cell_of(1.5, 0.0), 0),),
        tuple(generated("kingdom", year - 100, cell_of(1.5, 0.0), 0) for _ in succ),
    )
    graph = RuleGraph(ground.ptr.astype(np.int64), ground.nbr.astype(np.int64),
                      np.ones(len(ground.nbr)))
    return houses.rule_houses(
        year, SETTINGS, FixedDraws(), realm, graph, before, np.zeros(len(succ), np.int64) - 1,
        np.zeros(0, np.int64), None, ground.lon, ground.lat,
    )


def test_a_house_lasts_its_drawn_life_and_ends_with_its_kingdom() -> None:
    first = rule(100, None, [-1], [])
    # Begun half way through the century, with the median life of 170 years.
    assert (first.table.since[0], first.table.falls[0], first.table.number[0]) == (50, 220, 1)
    assert [e.kind for e in first.events] == [EventKind.HOUSE_BEGAN]
    second = rule(200, first.table, [0], [0])
    assert second.fell.tolist() == [0] and second.table.identity[0] == first.table.identity[0]
    assert not second.events
    third = rule(300, second.table, [0], [0])
    assert third.fell.tolist() == [1]
    assert (third.table.since[0], third.table.falls[0], third.table.number[0]) == (220, 390, 2)
    fell, began = third.events
    assert (fell.kind, began.kind) == (EventKind.HOUSE_FELL, EventKind.HOUSE_BEGAN)
    assert began.caused_by == (fell.id,)
    # The year the house fell and the next began, as the rule drew it.
    assert third.years == {fell.id: 220, began.id: 220}
    assert first.years == {first.events[0].id: 50}
    ended = rule(400, third.table, [-1], [-1])
    assert ended.ended.tolist() == [True]
    assert ended.events[0].kind == EventKind.HOUSE_FELL
    assert ended.table.identity[0] != third.table.identity[0]


def test_a_new_house_never_sits_in_a_former_capital() -> None:
    realm = courts.Realm(
        np.zeros(10, np.int64), np.array([3], np.int64), np.zeros(10), np.array([0], np.int64),
        np.array([0], np.int64), np.array([0], np.int64), kingdom_ids(200, [3]),
        kingdom_ids(100, [3]),
    )
    town_nodes = np.array([3, 6, 8], np.int64)
    before = towns.TownTable(
        town_nodes, np.full(3, 100, np.int32), np.full(3, 1000.0), np.full(3, 1000.0),
        np.array([1000.0, 900.0, 900.0]), np.zeros(3), np.zeros(3), np.array([1.0, 0.4, 0.0]),
        np.zeros(3), np.zeros(3), np.zeros(3), np.zeros((3, towns.ORDERS)),
    )
    empty = np.zeros(1, np.int32)
    state = houses.Houses(
        np.array([3], np.int64), 0, np.full(10, 100.0),
        houses.HouseTable(np.zeros(1, np.uint64), np.zeros(1, np.int64), empty, empty, empty),
        np.array([1], np.int64), np.zeros(1, bool), (None,), (), (), {},
    )
    # Node 6 holds as much trade as node 8, but a court sat there (standing 0.4).
    seated = houses.house_seat(200, SETTINGS, FixedDraws(), realm, state, town_nodes, before)
    assert seated.court.tolist() == [8] and seated.moved.tolist() == [True]


def test_coastal_towns_trade_by_sea_through_their_roadsteads() -> None:
    # Land at nodes 0-9 and 15-24, sea between; towns on both shores.
    base = line(25)
    sea = (np.arange(25) >= 10) & (np.arange(25) < 15)
    ground = markets.TradeGround(
        base.ptr, base.nbr, base.walk_h, base.freight_h, ~sea, base.site_bonus, ~sea, sea,
        base.lon, base.lat,
    )
    graph = markets.freight(ground, np.array([9, 15], np.int64))
    assert graph.roadsteads.tolist() == [10, 14] and graph.size == 4
    assert sorted(graph.kind.tolist()) == [markets.SEA, markets.LANDING, markets.LANDING]
    assert graph.port.tolist() == [True, True]
    assert markets.LAND not in graph.kind.tolist()  # no way over land crosses the sea


def test_towns_are_linked_where_their_areas_meet() -> None:
    graph = markets.freight(line(30), np.array([5, 10, 15], np.int64))
    pairs = sorted(zip(graph.a.tolist(), graph.b.tolist(), strict=True))
    assert pairs == [(0, 1), (1, 2)]
    assert graph.link_hours.tolist() == [5.0, 5.0]


def test_roads_carry_trade_to_the_centres_and_keep_their_ways() -> None:
    graph = markets.freight(line(30), np.array([5, 10, 15, 25], np.int64))
    demand = np.array([100.0, 300.0, 100.0, 50.0])
    # Town 1 is the city of towns 0 and 2; town 3 lies beyond the reach of order 2.
    up = np.array([1, 1, 1, -1], np.int64)
    held = markets.Orders((demand, np.array([0.0, 500.0, 0.0, 0.0])), (up,), (3,))
    made = towns.roads(graph, held)
    links = sorted(zip(graph.a.tolist(), graph.b.tolist(), strict=True))
    assert links == [(0, 1), (1, 2), (2, 3)]
    klass = {(int(a), int(b)): int(k) for a, b, k in zip(graph.a, graph.b, made.klass,
                                                          strict=True)}
    assert klass == {(0, 1): 2, (1, 2): 2, (2, 3): 1}
    (flow,) = made.flows
    assert sorted(flow.tolist()) == [0.0, 100.0, 100.0]
    ways = [made.nodes[a:b].tolist() for a, b in zip(
        made.first, np.append(made.first[1:], len(made.nodes)), strict=True)]
    assert sorted(ways) == [list(range(5, 11)), list(range(10, 16))]
    columns = made.columns()
    assert columns[towns.ROAD_CLASS].tolist() == [2, 2] and len(columns[towns.ROAD_NODE]) == 12
