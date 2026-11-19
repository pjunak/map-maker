"""Unions and risings (LW-B7) on small synthetic worlds: merge, break, absorb, rise."""

import hashlib
from dataclasses import dataclass, replace
from typing import Any, cast

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain.chance import Salt
from map_maker.history.domain.dates import Precision
from map_maker.history.domain.ids import Identity, cell_of, generated
from map_maker.history.domain.record import Event, EventKind, Lever
from map_maker.history.domain.settings import Settings
from map_maker.history.domain.state import Snapshot
from map_maker.history.pipeline import falls, lineage, risings, town_records, unions
from map_maker.history.pipeline.draws import HashDraws
from map_maker.history.pipeline.lineage import ChangeKind
from map_maker.history.pipeline.relations import Borders, Code, Forced, Forcing, Standing, relate
from map_maker.history.pipeline.risings import ProvinceRising, TownSpots
from map_maker.history.pipeline.spans import March, Side, Spot
from map_maker.history.pipeline.unions import UnionTable

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]

RADIUS_KM = 6000.0
KM_PER_DEGREE = RADIUS_KM * np.pi / 180.0
M = 1_000_000.0
SEED = 20261119


def equator(*km: float) -> F64:
    """Unit vectors of places on the equator at the given km east of the first."""
    lon = np.radians(np.array(km) / KM_PER_DEGREE)
    return np.stack((np.cos(lon), np.sin(lon), np.zeros(len(km))), axis=1)


def i64(*values: int) -> I64:
    return np.array(values, dtype=np.int64)


class Fixed:
    """Draws that give every key the same uniform number."""

    def __init__(self, value: float) -> None:
        self.value = value

    def uniform(self, keys: I64, year: int, salt: Salt) -> F64:
        return np.full(len(keys), self.value)

    def normal(self, keys: I64, year: int, salt: Salt) -> F64:
        raise AssertionError("not drawn")

    def gumbel(self, keys: I64, year: int, salt: Salt) -> F64:
        raise AssertionError("not drawn")


def ids(kind: str, count: int, year: int = 1000) -> tuple[Identity, ...]:
    return tuple(generated(kind, year, cell_of(float(i), 0.0), 0) for i in range(count))


def union(place: int, kingdom: int, land: list[int], since: int = 700) -> UnionTable:
    return UnionTable(i64(place), np.array([since], dtype=np.int32), i64(kingdom),
                      np.zeros(len(land), dtype=np.int64), np.array(land, dtype=np.int64))


def no_unions() -> UnionTable:
    return UnionTable.none()


# -- merge -----------------------------------------------------------------------------


def test_a_merged_kingdom_goes_on_from_the_unifiers() -> None:
    # Places 0-5. A century ago kingdom 0 held 0-1 (the unifier, place 0), 1 held 2-4,
    # and 2 held 5; the union holds the land of 0 and 1.
    previous = i64(0, 0, 1, 1, 1, 2)
    people = np.array([1.0, 1.0, 3.0, 3.0, 3.0, 1.0]) * M
    # Settled anew: kingdom 0 with its heart at 0, 1 with its heart at 3, 2 at 5.
    own, hearts = i64(0, 0, 1, 1, 1, 2), i64(0, 3, 5)
    unit = equator(0, 100, 200, 300, 400, 900)
    settings = Settings().with_values({"RISE": 0.0})
    merger = unions.merge(1000, settings, HashDraws(SEED), union(0, 0, [0, 1]), own, hearts,
                          people, previous_own=previous, courts_before=i64(0, 3, 5),
                          unit=unit, radius_km=RADIUS_KM)
    assert merger.own.tolist() == [0, 0, 0, 0, 0, 1]
    assert merger.hearts.tolist() == [0, 5]
    assert merger.unions.kingdom.tolist() == [0]
    assert merger.merged is not None
    assert merger.merged.heads.tolist() == [0] and merger.merged.founders.tolist() == [0]
    # Most of the merged kingdom's people lived in kingdom 1, yet it goes on from 0.
    plain = lineage.link(previous, 3, merger.own, 2, people, people)
    assert plain.pred.tolist() == [1, 2]
    link = lineage.link(previous, 3, merger.own, 2, people, people, merged=merger.merged)
    assert link.pred.tolist() == [0, 2]
    taken = [c for c in link.changes if c.kind is ChangeKind.TAKEN]
    assert [(c.old, c.by, c.union) for c in taken] == [(1, 0, True)]
    fallen = falls.fall(previous, 3, merger.own, 2, np.zeros(6), people, people * 2, people,
                        settings.kingdoms, merged=merger.merged)
    assert 1 not in fallen.fell.tolist()  # taken into a union, not fallen


def test_a_union_with_no_heart_in_its_land_merges_nothing_and_ends() -> None:
    # The union's place (3) lies in nobody's land and no heart lies in its land.
    previous, own, hearts = i64(0, 0, 1, -1), i64(1, 1, 0, -1), i64(2, 0)
    unit = equator(0, 10, 20, 30)
    merger = unions.merge(1000, Settings(), HashDraws(SEED), union(3, 1, [5]), own, hearts,
                          np.ones(4) * M, previous_own=previous, courts_before=None, unit=unit,
                          radius_km=RADIUS_KM)
    assert merger.merged is None and merger.unions.kingdom.tolist() == [-1]
    assert merger.own.tolist() == own.tolist()
    done = end(Settings(), World(merger.unions, own, hearts, i64(0, 1), i64(0, 0), i64(1, 0),
                                 None, None, None, unit))
    assert done.unions.count == 0 and done.broke == ()


# -- provinces -------------------------------------------------------------------------


def province_world(far_km: float) -> tuple[I64, I64, I64, F64, F64]:
    """A union of three kingdoms: the head at place 0, a near province at 300 km and a
    province at ``far_km``."""
    previous = i64(0, 0, 0)
    own, hearts = i64(0, 1, 2), i64(0, 1, 2)
    return previous, own, hearts, np.ones(3) * M, equator(0, 300, far_km)


def test_far_provinces_rise_more_often_than_near_ones() -> None:
    previous, own, hearts, people, unit = province_world(900.0)
    near = far = 0
    for year in range(100, 30100, 100):
        merger = unions.merge(year, Settings(), HashDraws(SEED), union(0, 0, [0]), own, hearts,
                              people, previous_own=previous, courts_before=i64(0), unit=unit,
                              radius_km=RADIUS_KM)
        settled = [p.settled for p in merger.provinces]
        near += settled.count(1)
        far += settled.count(2)
    assert near == 0  # within RISE_KM's first km of the court no province rises
    assert 0.2 < far / 300 < 0.4  # RISE 0.3 beyond its second


def test_a_province_that_wins_stands_as_a_kingdom_and_is_its_crowns_enemy() -> None:
    previous, own, hearts, people, unit = province_world(900.0)
    settings = Settings().with_values({"RISE": 1.0, "RISE_WINS": 1.0})
    merger = unions.merge(1000, settings, Fixed(0.0), union(0, 0, [0]), own, hearts, people,
                          previous_own=previous, courts_before=i64(0), unit=unit,
                          radius_km=RADIUS_KM)
    assert len(merger.provinces) == 1
    rising = merger.provinces[0]
    assert (rising.settled, rising.won) == (2, True)
    assert rising.kingdom >= 0 and merger.own[2] == rising.kingdom != rising.crown
    assert merger.own[:2].tolist() == [rising.crown] * 2
    assert rising.land.tolist() == [2]
    kingdoms = ids("kingdom", 2)
    towns = TownSpots(i64(0, 2), ids("town", 2), i64(0, 0, 1))
    rows = risings.record_provinces(1000, settings, merger.provinces, kingdoms, i64(0, -1),
                                    towns, unit)
    (event,) = rows.events
    assert event.kind is EventKind.PROVINCE_ROSE
    assert event.start.year == 1000 and event.start.precision is Precision.CENTURY
    assert rows.foes == (Forced(rising.crown, rising.kingdom, Forcing.HOSTILE, by=event),)
    (war,) = rows.wars
    assert war.march is March.BROKE_AWAY and war.winner is Side.DEFENDER
    assert war.parent == event.id and war.target == Spot(towns.ids[1], 2)
    assert war.defender == towns.ids[1] and war.attacker == kingdoms[rising.crown]
    planned = war.war(year=1000, placed=950, after=0, depth=0, way=(0, 1, 2))
    assert planned.land.tolist() == [2] and planned.winner is Side.DEFENDER


def test_a_province_put_down_stays_merged() -> None:
    previous, own, hearts, people, unit = province_world(900.0)
    settings = Settings().with_values({"RISE": 1.0, "RISE_WINS": 0.0})
    merger = unions.merge(1000, settings, Fixed(0.0), union(0, 0, [0]), own, hearts, people,
                          previous_own=previous, courts_before=i64(0), unit=unit,
                          radius_km=RADIUS_KM)
    (rising,) = merger.provinces
    assert not rising.won and rising.kingdom == -1
    assert merger.own.tolist() == [0, 0, 0]
    rows = risings.record_provinces(1000, settings, merger.provinces, ids("kingdom", 1),
                                    i64(0), TownSpots(i64(2), ids("town", 1), i64(-1, -1, 0)),
                                    unit)
    assert rows.foes == ()
    assert [w.march for w in rows.wars] == [March.RISING_PUT_DOWN]


# -- after -------------------------------------------------------------------------------


@dataclass(frozen=True, eq=False)
class World:
    """What the end of a century reads."""

    unions: UnionTable
    own: I64
    hearts: I64
    crown: I64
    house_falls: I64
    pred: I64
    held_before: NDArray[np.int32] | None
    crown_before: I64 | None
    disposed: NDArray[np.bool_] | None
    unit: F64


def two_kingdoms(house_falls: int) -> World:
    """A union headed by kingdom 0 with its client 1, which was held a century already."""
    return World(
        unions=union(0, 0, [0]), own=i64(0, 0, 1, 1), hearts=i64(0, 2), crown=i64(0, 0),
        house_falls=i64(house_falls, 0), pred=i64(0, 1),
        held_before=np.array([0, 1], dtype=np.int32), crown_before=i64(0, 0), disposed=None,
        unit=equator(0, 100, 300, 400),
    )


def end(settings: Settings, world: World, year: int = 1000) -> unions.After:
    return unions.after(
        year, settings, HashDraws(SEED), world.unions, world.own, world.hearts, world.crown,
        world.house_falls, pred=world.pred, held_before=world.held_before,
        crown_before=world.crown_before, disposed=world.disposed, unit=world.unit,
        radius_km=RADIUS_KM,
    )


def test_a_union_breaks_only_when_its_house_falls() -> None:
    always = Settings().with_values({"UNION_BREAKS": 1.0})
    for year in range(100, 5100, 100):
        assert end(always, two_kingdoms(house_falls=0), year).broke == ()
    broke = end(always, two_kingdoms(house_falls=1))
    assert broke.broke == ((0, 0),)
    never = Settings().with_values({"UNION_BREAKS": 0.0})
    assert end(never, two_kingdoms(house_falls=1)).broke == ()


def test_a_kingdom_whose_union_broke_absorbs_nobody_that_century() -> None:
    always = Settings().with_values({"UNION_BREAKS": 1.0})
    standing = end(always, two_kingdoms(house_falls=0))
    assert standing.absorbed == ((1, 0),)
    broke = end(always, two_kingdoms(house_falls=1))
    assert broke.absorbed == () and broke.unions.count == 0


def test_a_client_held_long_enough_within_reach_is_absorbed() -> None:
    world = replace(two_kingdoms(house_falls=0), unions=no_unions())
    done = end(Settings(), world)
    assert done.held.tolist() == [0, 2]
    assert done.absorbed == ((1, 0),) and done.begun == (0,)
    assert done.unions.place.tolist() == [0] and done.unions.since.tolist() == [1000]
    assert done.unions.holds(0).tolist() == [0, 1]
    # Held one century only: not yet.
    young = end(Settings(), replace(world, held_before=np.zeros(2, dtype=np.int32)))
    assert young.held.tolist() == [0, 1] and young.absorbed == ()
    # Beyond the reach of the crown's court.
    far = end(Settings().with_values({"ANNEX_KM": 100.0}), world)
    assert far.absorbed == ()
    # In land disposed to division, with ANNEX_FREE.
    free = end(Settings().with_values({"ANNEX_FREE": True}),
               replace(world, disposed=np.array([False, False, True, False])))
    assert free.absorbed == ()
    # Under another crown than a century ago the count starts again.
    other = end(Settings(), replace(world, crown_before=i64(0, 1)))
    assert other.held.tolist() == [0, 1] and other.absorbed == ()
    # The next century the union makes one kingdom of the two.
    merger = unions.merge(1100, Settings(), HashDraws(SEED), done.unions, i64(0, 0, 1, 1),
                          i64(0, 2), np.ones(4) * M, previous_own=i64(0, 0, 1, 1),
                          courts_before=i64(0, 2), unit=equator(0, 100, 300, 400),
                          radius_km=RADIUS_KM)
    assert merger.own.tolist() == [0, 0, 0, 0]


def test_rows_of_the_end_of_a_century() -> None:
    kingdoms = ids("kingdom", 2)
    unit = equator(0, 100, 300, 400)
    fell = town_records.event(EventKind.HOUSE_FELL, 1000, town_records.place_of(0.0, 0.0),
                              ((kingdoms[0], "kingdom"),), importance=0.0)
    broke = end(Settings().with_values({"UNION_BREAKS": 1.0}), two_kingdoms(house_falls=1))
    (event,) = unions.record_after(1000, union(0, 0, [0]), broke, kingdoms, i64(0, 2), unit,
                                   {0: fell})
    assert event.kind is EventKind.UNION_BROKE and event.caused_by == (fell.id,)
    world = replace(two_kingdoms(house_falls=0), unions=no_unions())
    done = end(Settings(), world)
    events = unions.record_after(1000, no_unions(), done, kingdoms, i64(0, 2), unit)
    absorbed, begun = events
    assert absorbed.kind is EventKind.ABSORBED and begun.kind is EventKind.UNION
    assert [p.id for p in absorbed.who] == [kingdoms[1], kingdoms[0]]
    assert absorbed.effects[0].lever is Lever.RULE
    assert begun.caused_by == (absorbed.id,)
    assert all(e.start.year == 1000 and e.start.precision is Precision.CENTURY for e in events)


def test_union_columns_round_trip_through_a_snapshot() -> None:
    world = two_kingdoms(house_falls=0)
    done = end(Settings(), world)
    back = UnionTable.of(Snapshot.of(1000, done.columns()))
    for name in ("place", "since", "kingdom", "land_union", "land_kingdom"):
        assert np.array_equal(getattr(back, name), getattr(done.unions, name))
    assert UnionTable.of(Snapshot.empty(1000)).count == 0


# -- clients -----------------------------------------------------------------------------


def client_world(lord_people: float, client_people: float) -> dict[str, Any]:
    """Kingdom 0 held kingdom 1 as a client a century ago; its court lies 1,500 km away."""
    return dict(
        power=np.array([lord_people, client_people]) * M,
        borders=Borders(i64(0), i64(1), np.array([100.0]), np.array([100.0]),
                        np.array([2000.0]), np.zeros(1), np.zeros(1), np.zeros(1), np.zeros(1),
                        np.array([50.0])),
        unit=equator(0, 1500),
    )


def rise(world: dict[str, Any], settings: Settings
         ) -> tuple[risings.RisenClients, risings.SettledClients]:
    risen = risings.rise_clients(
        1000, settings, Fixed(0.5), bond=i64(-1, 0), pred=i64(0, 1), succ=i64(0, 1),
        crown_before=i64(0, 0), courts_before=i64(0, -1), hearts_before=i64(0, 1),
        hearts=i64(0, 1), creed=None, disposed=None, unit=world["unit"], radius_km=RADIUS_KM,
    )

    def final(pins: Any) -> Standing:
        return relate(world["power"], world["borders"], settings, bond=risen.bond, forced=pins)

    return risen, risings.settle_clients(risen.risings, final, (), settings)


def test_a_far_client_rises_and_strength_decides() -> None:
    settings = Settings().with_values({"REVOLT": 1.0, "PACT": 0.0})
    strong = client_world(10.0, 1.0)
    risen, settled = rise(strong, settings)
    assert risen.bond is not None and risen.bond.tolist() == [-1, -1]  # the bond is broken
    (rising,) = settled.risings
    assert (rising.client, rising.crown, rising.won) == (1, 0, False)
    assert settled.standing.lord.tolist() == [-1, 0] and settled.foes == ()
    # An overlord who kept the client only by its loyalty cannot subject it anew.
    weak = client_world(1.5, 1.0)
    loyal = relate(weak["power"], weak["borders"], settings, bond=i64(-1, 0))
    assert loyal.lord.tolist() == [-1, 0]
    _, settled = rise(weak, settings)
    (rising,) = settled.risings
    assert rising.won and settled.standing.lord.tolist() == [-1, -1]
    assert settled.foes == (Forced(0, 1, Forcing.HOSTILE),)
    assert settled.standing.code[0, 1] == Code.HOSTILE
    kingdoms = ids("kingdom", 2)
    rows = risings.record_clients(1000, settled, kingdoms, i64(0, 1), i64(0, 1), i64(0, 1),
                                  TownSpots(i64(0, 1), ids("town", 2), i64(0, 1)),
                                  weak["unit"])
    (event,) = rows.events
    assert event.kind is EventKind.CLIENT_ROSE and rows.rose == {1: event}
    assert rows.foes == (Forced(0, 1, Forcing.HOSTILE, by=event),)
    (war,) = rows.wars
    assert war.march is March.BROKE_FREE and war.winner is Side.DEFENDER
    assert war.attacker == kingdoms[0] and war.defender == kingdoms[1]
    assert war.target == Spot(ids("town", 2)[1], 1) and war.land.tolist() == [1]


def test_a_near_client_of_its_own_faith_does_not_rise() -> None:
    settings = Settings().with_values({"REVOLT": 1.0, "REVOLT_FAITH": 1.0})
    near = client_world(10.0, 1.0) | {"unit": equator(0, 500)}
    risen = risings.rise_clients(
        1000, settings, Fixed(0.0), bond=i64(-1, 0), pred=i64(0, 1), succ=i64(0, 1),
        crown_before=i64(0, 0), courts_before=i64(0, -1), hearts_before=i64(0, 1),
        hearts=i64(0, 1), creed=i64(1, 1), disposed=None, unit=near["unit"],
        radius_km=RADIUS_KM,
    )
    assert risen.risings == ()
    other = risings.rise_clients(
        1000, settings, Fixed(0.99), bond=i64(-1, 0), pred=i64(0, 1), succ=i64(0, 1),
        crown_before=i64(0, 0), courts_before=i64(0, -1), hearts_before=i64(0, 1),
        hearts=i64(0, 1), creed=i64(1, 2), disposed=None, unit=near["unit"],
        radius_km=RADIUS_KM,
    )
    assert [(r.client, r.faith) for r in other.risings] == [(1, 1.0)]
    # Without loyal overlords there is no bond to break.
    unbound = risings.rise_clients(
        1000, settings, Fixed(0.0), bond=None, pred=i64(0, 1), succ=i64(0, 1),
        crown_before=i64(0, 0), courts_before=i64(0, -1), hearts_before=i64(0, 1),
        hearts=i64(0, 1), creed=i64(1, 2), disposed=None, unit=near["unit"],
        radius_km=RADIUS_KM,
    )
    assert unbound.risings == () and unbound.bond is None


# -- repeat ------------------------------------------------------------------------------


def _digest(*parts: object) -> str:
    h = hashlib.sha256()
    for part in parts:
        if isinstance(part, np.ndarray):
            h.update(np.ascontiguousarray(cast(NDArray[Any], part)).tobytes())
        else:
            h.update(repr(part).encode())
    return h.hexdigest()


def century(seed: int) -> str:
    """A century on a random world of 40 places: merge, after, rows; its digest."""
    rng = np.random.default_rng(7)
    places = 40
    unit = equator(*np.sort(rng.uniform(0, 4000, places)).tolist())
    previous = np.repeat(np.arange(8), 5).astype(np.int64)
    own = np.repeat(np.arange(10), 4).astype(np.int64)
    hearts = np.arange(0, 40, 4, dtype=np.int64)
    people = rng.uniform(1, 5, places) * M
    table = UnionTable(i64(0, 20), np.array([500, 700], dtype=np.int32), i64(0, 4),
                       i64(0, 0, 0, 1, 1), i64(0, 1, 2, 4, 5))
    settings = Settings().with_values({"RISE": 0.9, "UNION_BREAKS": 0.5})
    draws = HashDraws(seed)
    merger = unions.merge(1000, settings, draws, table, own, hearts, people,
                          previous_own=previous, courts_before=np.arange(0, 40, 5),
                          unit=unit, radius_km=RADIUS_KM)
    count = len(merger.hearts)
    crown = np.where(np.arange(count) % 3 == 1, np.arange(count) - 1, np.arange(count))
    done = unions.after(1000, settings, draws, merger.unions, merger.own, merger.hearts, crown,
                        np.arange(count) % 2, pred=np.arange(count), held_before=np.ones(
                            count, dtype=np.int32), crown_before=crown, disposed=None,
                        unit=unit, radius_km=RADIUS_KM)
    kingdoms = ids("kingdom", count)
    events: list[Event] = list(unions.record_after(1000, merger.unions, done, kingdoms,
                                                   merger.hearts, unit))
    rows = risings.record_provinces(1000, settings, merger.provinces, kingdoms,
                                    np.arange(count), TownSpots(hearts, ids("town", 10),
                                                                own), unit)
    events += rows.events
    provinces: tuple[ProvinceRising, ...] = merger.provinces
    return _digest(merger.own, merger.hearts, done.held, *done.columns().values(), events,
                   [(p.seat, p.won, p.land) for p in provinces], [w.parent for w in rows.wars])


def test_a_repeat_run_gives_identical_hashes() -> None:
    assert century(SEED) == century(SEED)
    assert century(SEED) != century(SEED + 1)
