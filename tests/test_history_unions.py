"""Unions and risings (LW-B7) on small synthetic worlds: merge, break, absorb, rise."""

import hashlib
from dataclasses import dataclass, replace
from typing import Any, cast

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain import placement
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
                      np.zeros(len(land), dtype=np.int64), np.array(land, dtype=np.int64),
                      np.array([0 if y == kingdom else since for y in land], dtype=np.int32))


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
    rows = risings.record_provinces(1000, settings, merger.provinces, kingdoms, towns, unit)
    (event,) = rows.events
    assert event.kind is EventKind.PROVINCE_ROSE
    assert event.start.year == 1000 and event.start.precision is Precision.CENTURY
    assert [(p.id, p.role) for p in event.who] == [
        (kingdoms[rising.crown], "crown"), (towns.ids[1], "province"),
        (kingdoms[rising.kingdom], "kingdom")]
    assert rows.foes == (Forced(rising.crown, rising.kingdom, Forcing.HOSTILE, by=event),)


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
                                    TownSpots(i64(2), ids("town", 1), i64(-1, -1, 0)), unit)
    assert rows.foes == ()
    assert [e.kind for e in rows.events] == [EventKind.PROVINCE_ROSE]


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
    assert done.unions.land_absorbed.tolist() == [0, 1000]  # the client came in this century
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
                              ((kingdoms[0], "kingdom"),))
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
    # The next century names the event that brought the client in by the same formula.
    assert unions.absorbed_identity(1000, kingdoms[1], 2, unit) == absorbed.id


def test_union_columns_round_trip_through_a_snapshot() -> None:
    world = two_kingdoms(house_falls=0)
    done = end(Settings(), world)
    back = UnionTable.of(Snapshot.of(1000, done.columns()))
    for name in ("place", "since", "kingdom", "land_union", "land_kingdom", "land_absorbed"):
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
    rows = risings.record_clients(1000, settled, kingdoms, i64(0, 1), weak["unit"])
    (event,) = rows.events
    assert event.kind is EventKind.CLIENT_ROSE and rows.rose == {1: event}
    assert rows.foes == (Forced(0, 1, Forcing.HOSTILE, by=event),)


def test_the_year_of_a_client_s_rising_is_drawn_like_the_date_of_its_war() -> None:
    settings = Settings().with_values({"REVOLT": 1.0, "PACT": 0.0})
    world = client_world(10.0, 1.0)
    risen, settled = rise(world, settings)
    kingdoms, hearts = ids("kingdom", 2), i64(0, 1)
    (row,) = risings.record_clients(1000, settled, kingdoms, hearts, world["unit"]).events

    def drawn(held: dict[int, tuple[int, int]]) -> int:
        return risings.years(1000, risen.risings, kingdoms, hearts, world["unit"], SEED, held)[1]

    alone = placement.place(row.id, 1000, SEED).year
    assert drawn({}) == alone and 901 <= alone <= 1000
    # Within the years of an entry that makes it rise: from its start until its last year.
    assert drawn({1: (800, 1000)}) == alone
    for first, last in ((901, 910), (950, 955), (1000, 1000)):
        assert first <= drawn({1: (first, last)}) <= last


def two_clients(powers: tuple[float, float, float], forced: Any, strength: F64 | None,
                hours: tuple[float, float, float] = (50.0, 50.0, 50.0)) -> Standing:
    """The kingdoms 1 and 2 on either side of 0, with a border between them. ``hours`` of
    rule lie between 0 and 1, 0 and 2, 1 and 2."""
    flat = np.zeros(3)
    borders = Borders(i64(0, 0, 1), i64(1, 2, 2), np.full(3, 100.0), np.full(3, 100.0),
                      np.full(3, 2000.0), flat, flat, flat, flat, np.array(hours))
    return relate(np.array(powers) * M, borders, Settings().with_values({"PACT": 0.0}),
                  forced=forced, factor=strength)


def test_an_overlord_forced_on_the_head_of_his_bloc_goes_free() -> None:
    # The second subjects the first and the first the crown, its two neighbours' least.
    powers = (1.0, 2.0, 7.0)
    chain = [Forced(1, 0, Forcing.CLIENT)]
    assert two_clients(powers, chain, None).lord.tolist() == [1, 2, -1]
    done = two_clients(powers, [*chain, Forced(0, 2, Forcing.CLIENT)], None)
    assert done.lord.tolist() == [-1, 2, 0] and done.crown.tolist() == [0, 0, 0]


def settled_by_year(powers: tuple[float, float, float], drawn: dict[int, int],
                    share: float | None, crown_in: dict[int, float],
                    hours: tuple[float, float, float] = (50.0, 50.0, 50.0),
                    ) -> tuple[dict[int, bool], list[int]]:
    """Kingdoms 1 and 2, clients of 0 that rise in the years ``drawn``: whether each breaks
    free, and the overlords. ``share`` is what the crown counts for in the century,
    ``crown_in`` in a year (else 1). Whoever breaks free is its crown's enemy."""
    risen = [risings.ClientRising(y, 0, y, 0, 1500.0, 1.0, 0.0, 0.0) for y in drawn]

    def factor(crown: float | None) -> F64 | None:
        return None if crown is None else np.array([crown, 1.0, 1.0])

    done = risings.settle_by_year(
        risen, drawn,
        lambda strength, forced, given: two_clients(powers, (*given, *forced), strength, hours),
        (), Settings(), factor(share), lambda year: factor(crown_in.get(year)))
    assert done.foes == tuple(Forced(0, r.client, Forcing.HOSTILE)
                              for r in done.risings if r.won)
    assert all(r.won or done.standing.code[0, r.client] != Code.HOSTILE for r in done.risings)
    return {r.client: r.won for r in done.risings}, done.standing.lord.tolist()


def test_each_rising_is_decided_by_the_strengths_of_its_year() -> None:
    # A crown of 3 million subjects none of 2 million; counting five times it does.
    powers, drawn = (3.0, 2.0, 2.0), {1: 940, 2: 960}
    assert settled_by_year(powers, drawn, None, {}) == ({1: True, 2: True}, [-1, -1, -1])
    # Blessed from 950 on, by the share of the century three times: that alone would put
    # both down.
    assert settled_by_year(powers, drawn, 3.0, {960: 5.0}) == (
        {1: True, 2: False}, [-1, -1, 0])
    # Blessed in 960 only: the share alone would free both.
    assert settled_by_year(powers, drawn, 1.04, {960: 5.0}) == (
        {1: True, 2: False}, [-1, -1, 0])
    # The century's strengths decide as the years do: nothing is pinned.
    assert settled_by_year(powers, drawn, 5.0, {940: 5.0, 960: 5.0}) == (
        {1: False, 2: False}, [-1, 0, 0])


def test_an_outcome_given_to_one_rising_leaves_another_its_own() -> None:
    # Kept as a client in 940, the first kingdom adds its weight to the crown's, and the two
    # together could subject the second, which broke free in 960.
    powers, drawn = (3.0, 2.0, 2.2), {1: 940, 2: 960}
    assert settled_by_year(powers, {1: 940}, 1.0, {940: 5.0}) == ({1: False}, [-1, 0, 0])
    assert settled_by_year(powers, drawn, 1.0, {940: 5.0}) == (
        {1: False, 2: True}, [-1, 0, -1])


def test_a_client_that_grows_to_head_its_old_crown_broke_free_in_its_year() -> None:
    # In 940 the crown counts for a tenth and the client subjects it.
    won, lords = settled_by_year((3.0, 2.0, 1.0), {1: 940}, 2.0, {940: 0.1})
    assert won == {1: True} and lords[1] == -1


def test_a_strength_after_a_rising_changes_only_the_relations() -> None:
    # Free in 940, the client could subject its old crown, cursed since; the two are enemies.
    assert settled_by_year((3.0, 2.5, 2.0), {1: 940}, 0.1, {}) == ({1: True}, [-1, -1, -1])
    # Put down in 940; the crown, cursed since, falls to the third kingdom, whose rule does
    # not reach the client.
    assert settled_by_year((3.0, 2.0, 3.9), {1: 940}, 0.1, {940: 5.0},
                           hours=(600.0, 600.0, 2000.0)) == ({1: False}, [2, -1, -1])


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
                       i64(0, 0, 0, 1, 1), i64(0, 1, 2, 4, 5),
                       np.array([0, 900, 900, 0, 900], dtype=np.int32))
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
                                    TownSpots(hearts, ids("town", 10), own), unit)
    events += rows.events
    provinces: tuple[ProvinceRising, ...] = merger.provinces
    return _digest(merger.own, merger.hearts, done.held, *done.columns().values(), events,
                   [(p.seat, p.won, p.land) for p in provinces])


def test_a_repeat_run_gives_identical_hashes() -> None:
    assert century(SEED) == century(SEED)
    assert century(SEED) != century(SEED + 1)
