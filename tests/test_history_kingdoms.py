"""Kingdoms settled each century, their falls and their lineage (LW-B2)."""

import hashlib
from dataclasses import replace

import numpy as np
import pytest
from numpy.typing import NDArray

from map_maker.history.domain.ids import cell_of, generated, key_number
from map_maker.history.domain.record import Event, EventKind
from map_maker.history.domain.settings import Kingdoms
from map_maker.history.domain.state import Snapshot
from map_maker.history.pipeline import falls, kingdoms, lineage, potential
from map_maker.history.pipeline.graphs import least_cost
from map_maker.history.pipeline.kingdoms import HEART, KINGDOM_OF
from map_maker.history.pipeline.lineage import EVER_RULED, IDENTITY, ChangeKind, Merged
from map_maker.history.pipeline.potential import Potentials, RuleGraph

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]

SETTINGS = replace(
    Kingdoms(), range_p=1.5, range_k=4.0, need_k=20_000.0, reach_k=5.0, thin=20.0, least=0.5,
    seat_u0=16.0, seat_dense=2.0, seat_min=0.3,
)


def lattice(width: int, height: int, hours: float = 1.0) -> RuleGraph:
    """A grid of places with links to their four neighbours, ``hours`` each."""
    ptr: list[int] = [0]
    nbr: list[int] = []
    for y in range(height):
        for x in range(width):
            for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
                if 0 <= x + dx < width and 0 <= y + dy < height:
                    nbr.append((y + dy) * width + x + dx)
            ptr.append(len(nbr))
    nbr_array = np.array(nbr, dtype=np.int64)
    return RuleGraph(np.array(ptr, dtype=np.int64), nbr_array, np.full(len(nbr), hours))


def positions(width: int, height: int) -> F64:
    """Unit vectors of a grid of places 0.2 degrees apart."""
    lon, lat = np.meshgrid(np.radians(0.2 * np.arange(width)), np.radians(0.2 * np.arange(height)))
    lon, lat = lon.ravel(), lat.ravel()
    return np.stack((np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)), axis=1)


def hours_between(graph: RuleGraph, a: int, b: int) -> float:
    dist, _, _ = least_cost(
        graph.ptr, graph.nbr, graph.hours, np.array([a]), np.zeros(1), np.inf
    )
    return float(dist[b])


def settled(
    graph: RuleGraph, people: F64, divided: NDArray[np.bool_] | None = None,
    settings: Kingdoms = SETTINGS,
) -> tuple[kingdoms.Settled, Potentials]:
    size = graph.size
    found = potential.potentials(graph, people, np.ones(size), settings)
    candidates = np.flatnonzero(people > 0).astype(np.int64)
    mask = np.zeros(size, dtype=bool) if divided is None else divided
    return (
        kingdoms.settle(graph, people, candidates, np.ones(size), found, mask, settings),
        found,
    )


# -- potential ----------------------------------------------------------------------------


def test_the_potential_keeps_the_people_and_is_flat_where_they_are() -> None:
    graph = lattice(12, 10)
    flat = potential.potential(graph, np.full(120, 7.0), 4.0)
    assert np.allclose(flat, 7.0, rtol=1e-4)
    peak = np.zeros(120)
    peak[5 * 12 + 6] = 1000.0
    near = potential.potential(graph, peak, 1.5)
    wide = potential.potential(graph, peak, 4.0)
    assert near.sum() == pytest.approx(1000.0, rel=1e-4)
    assert wide.sum() == pytest.approx(1000.0, rel=1e-4)
    # A wider range spreads the people further: less at the peak, more far away.
    assert wide[5 * 12 + 6] < near[5 * 12 + 6]
    assert wide[5 * 12 + 11] > near[5 * 12 + 11]
    row = near[5 * 12 + 6 : 5 * 12 + 12]
    assert (np.diff(row) < 0).all()


def test_long_hours_shade_the_potential_and_a_place_without_links_keeps_its_density() -> None:
    graph = lattice(10, 1)
    slow = graph.hours.copy()
    src = graph.sources()
    cut = ((src == 4) & (graph.nbr == 5)) | ((src == 5) & (graph.nbr == 4))
    slow[cut] = 50.0
    people = np.zeros(10)
    people[2] = 100.0
    open_land = potential.potential(graph, people, 4.0)
    shaded = potential.potential(graph.with_hours(slow), people, 4.0)
    assert shaded[7] < 0.01 * open_land[7]
    alone = RuleGraph(np.zeros(4, dtype=np.int64), np.zeros(0, dtype=np.int64), np.zeros(0))
    assert potential.potential(alone, np.array([1.0, 2.0, 3.0]), 4.0).tolist() == [1.0, 2.0, 3.0]


def test_rule_crosses_water_with_a_landing_and_only_links_both_ways() -> None:
    # Three places in a row: 0-1 over land, 1-2 over water (2 is across the sea).
    ptr = np.array([0, 1, 3, 4], dtype=np.int64)
    nbr = np.array([1, 0, 2, 1], dtype=np.int64)
    rule = np.array([2.0, 4.0, np.inf, np.inf])
    travel = np.array([1.0, 1.0, 5.0, 5.0])
    graph = potential.rule_graph(ptr, nbr, rule, travel, SETTINGS)
    assert graph.ptr.tolist() == [0, 1, 3, 4]
    assert graph.nbr.tolist() == [1, 0, 2, 1]
    landing = 5.0 + SETTINGS.port_rule_h - potential.SHORE_STEP_H
    assert graph.hours.tolist() == [3.0, 3.0, landing, landing]
    one_way = potential.rule_graph(ptr, nbr, np.array([2.0, np.inf, np.inf, np.inf]),
                                   np.full(4, np.inf), SETTINGS)
    assert len(one_way.nbr) == 0


# -- seats and land -----------------------------------------------------------------------


def test_seats_stand_a_reach_apart_and_every_settled_place_has_one_kingdom() -> None:
    graph = lattice(30, 30)
    people = np.full(900, 1000.0)
    result, found = settled(graph, people)
    hearts = result.hearts
    assert len(hearts) >= 4
    for i, a in enumerate(hearts.tolist()):
        for b in hearts[i + 1 :].tolist():
            assert hours_between(graph, a, b) >= SETTINGS.reach_k * SETTINGS.depth
    count = len(hearts)
    assert (result.own >= -1).all() and (result.own < count).all()
    assert (result.own[hearts] == np.arange(count)).all()
    ruled = found.near > SETTINGS.least
    assert (result.own[ruled] >= 0).all()
    assert (result.own[~ruled] == -1).all()


def test_seats_before_moving_inward_keep_a_reach_and_need_their_people() -> None:
    graph = lattice(30, 30)
    people = np.full(900, 1000.0)
    found = potential.potentials(graph, people, np.ones(900), SETTINGS)
    candidates = np.arange(900, dtype=np.int64)
    gap = kingdoms.spacing(found, np.zeros(900, dtype=bool), SETTINGS)
    first = kingdoms.seats(graph, people, candidates, found.wide, gap, SETTINGS)
    for i, a in enumerate(first.tolist()):
        for b in first[i + 1 :].tolist():
            assert hours_between(graph, a, b) >= SETTINGS.reach_k
    # A seat needs NEED_K people within its reach: none where too few live.
    few = kingdoms.seats(graph, np.full(900, 10.0), candidates, found.wide, gap, SETTINGS)
    assert len(few) == 0


def test_seats_stand_closer_in_land_disposed_to_division() -> None:
    graph = lattice(40, 20)
    people = np.full(800, 1000.0)
    divided = np.zeros(800, dtype=bool)
    divided.reshape(20, 40)[:, 20:] = True
    loose = replace(SETTINGS, need_k=4000.0)
    found = potential.potentials(graph, people, np.ones(800), loose)
    gap = kingdoms.spacing(found, divided, loose)
    assert gap[~divided].tolist() == [loose.reach_k] * int((~divided).sum())
    assert np.allclose(gap[divided], loose.seat_min * loose.reach_k)
    first = kingdoms.seats(graph, people, np.arange(800, dtype=np.int64), found.wide, gap, loose)
    east = divided[first]
    assert east.sum() > 2 * (~east).sum()
    seats_east = [int(s) for s in first.tolist() if divided[s]]
    spans = [
        hours_between(graph, a, b)
        for i, a in enumerate(seats_east) for b in seats_east[i + 1 :]
    ]
    assert min(spans) >= loose.seat_min * loose.reach_k
    assert min(spans) < loose.reach_k


def test_a_seat_moves_inside_its_borders() -> None:
    graph = lattice(30, 30)
    people = np.full(900, 1000.0)
    found = potential.potentials(graph, people, np.ones(900), SETTINGS)
    candidates = np.arange(900, dtype=np.int64)
    gap = kingdoms.spacing(found, np.zeros(900, dtype=bool), SETTINGS)
    first = kingdoms.seats(graph, people, candidates, found.wide, gap, SETTINGS)
    own, _ = kingdoms.flood(graph, found.near, first, SETTINGS)
    moved = kingdoms.centred(graph, own, first, found.wide, candidates, SETTINGS)
    assert (own[moved] == np.arange(len(first))).all()
    corner = int(np.flatnonzero(first == 0)[0]) if 0 in first.tolist() else None
    if corner is not None:
        assert moved[corner] != 0  # the corner of the grid lies on the border


# -- lineage and falls --------------------------------------------------------------------


def numbers(count: int) -> NDArray[np.uint64]:
    kingdoms = [generated("kingdom", 100, cell_of(float(k), 1.0)) for k in range(count)]
    return np.array([key_number(kingdom) for kingdom in kingdoms], dtype=np.uint64)


def test_a_kingdom_that_keeps_most_of_its_land_keeps_its_identity() -> None:
    xyz = positions(10, 1)
    before = np.full(10, 100.0)
    old = np.array([0] * 5 + [1] * 5, dtype=np.int64)
    new = np.array([0] * 6 + [1] * 4, dtype=np.int64)  # the first takes a place of the second
    link = lineage.link(old, 2, new, 2, before, before)
    assert link.pred.tolist() == [0, 1] and link.succ.tolist() == [0, 1]
    assert link.kept == pytest.approx(0.9)
    taken = [c for c in link.changes if c.kind is ChangeKind.LAND]
    assert taken == [lineage.Change(ChangeKind.LAND, old=1, by=0, people=100.0, share=0.2)]
    ids = numbers(2)
    rows = lineage.record(200, link, ids, np.array([2, 7]), np.array([2, 7]), xyz)
    assert rows.identities.tolist() == ids.tolist()
    assert rows.entities == () and rows.events == ()


def test_kingdoms_end_by_partition_and_by_being_taken_and_begin_on_new_land() -> None:
    xyz = positions(20, 1)
    people = np.full(20, 100.0)
    before = people.copy()
    before[15:] = 0.0  # empty a century ago
    people[7] = 0.0  # so the second kingdom's people split evenly
    old = np.array([0] * 5 + [1] * 5 + [2] * 5 + [-1] * 5, dtype=np.int64)
    # 0 goes on and takes all of 2; 1 is split evenly between 0 and a new kingdom, which
    # rises from its fall; a kingdom is founded on the empty land.
    new = np.array([0] * 5 + [0] * 3 + [1] * 2 + [0] * 5 + [2] * 5, dtype=np.int64)
    link = lineage.link(old, 3, new, 3, people, before)
    kinds = [(c.kind, c.old, c.new) for c in link.changes]
    assert (ChangeKind.TAKEN, 2, -1) in kinds
    assert (ChangeKind.PARTITIONED, 1, -1) in kinds
    assert (ChangeKind.FOUNDED, -1, 2) in kinds
    partition = next(c for c in link.changes if c.kind is ChangeKind.PARTITIONED)
    assert partition.among == ((0, 0.5), (1, 0.5))
    rows = lineage.record(300, link, numbers(3), np.array([2, 7, 12]),
                          np.array([2, 8, 17]), xyz)
    by_kind: dict[EventKind, list[Event]] = {}
    for event in rows.events:
        by_kind.setdefault(event.kind, []).append(event)
    ends = by_kind[EventKind.KINGDOM_ENDED]
    assert len(ends) == 2 and len(by_kind[EventKind.PARTITIONED]) == 1
    split = by_kind[EventKind.PARTITIONED][0]
    assert any(end.caused_by == (split.id,) for end in ends)
    assert [p.role for p in split.who] == ["kingdom", "taker", "taker"]
    # The new kingdoms are entities with identities from the year and their heart's cell.
    began = sorted(entity.attrs["began"] for entity in rows.entities)
    assert began == ["founded", "rose_from_a_fall"]
    for entity in rows.entities:
        assert entity.id == generated("kingdom", 300, entity.where.cell or cell_of(0, 0))
    assert len({int(n) for n in rows.identities}) == 3
    assert all(event.start.year == 300 and event.start.precision == "century"
               for event in rows.events)


def ending_kingdom(lost: float) -> tuple[I64, F64, F64, F64, F64]:
    """Two old kingdoms; the second's land falls to the first, whose rule reaches only
    part of it. Its people end the century ``lost`` below where they began."""
    old = np.array([0] * 10 + [1] * 10, dtype=np.int64)
    before = np.full(20, 100.0)
    people = before.copy()
    people[10:] *= 1 - lost
    low = people * 0.8 if lost else people.copy()
    dist = np.concatenate((np.arange(10.0), 10.0 + np.arange(10.0)))
    return old, before, people, low, dist


def test_a_kingdom_that_ends_while_its_land_loses_people_falls_into_chaos() -> None:
    old, before, people, low, dist = ending_kingdom(0.5)
    own = np.zeros(20, dtype=np.int64)
    settings = replace(SETTINGS, reach_k=14.0)
    fallen = falls.fall(old, 2, own, 1, dist, people, before, low, settings)
    assert fallen.fell.tolist() == [1]
    assert fallen.lawless.tolist() == [False] * 15 + [True] * 5
    assert (fallen.own[15:] == -1).all() and (fallen.own[:15] == 0).all()
    link = lineage.link(old, 2, fallen.own, 1, people, before, fell=fallen.fell)
    assert [c.kind for c in link.changes] == [ChangeKind.FELL_INTO_CHAOS]
    rows = lineage.record(500, link, numbers(2), np.array([0, 10]), np.array([0]),
                          positions(20, 1))
    chaos, end = rows.events
    assert chaos.kind is EventKind.FELL_INTO_CHAOS and end.kind is EventKind.KINGDOM_ENDED
    assert end.caused_by == (chaos.id,)


def test_a_kingdom_taken_without_loss_of_people_or_by_a_union_does_not_fall() -> None:
    old, before, people, low, dist = ending_kingdom(0.0)
    own = np.zeros(20, dtype=np.int64)
    settings = replace(SETTINGS, reach_k=14.0)
    calm = falls.fall(old, 2, own, 1, dist, people, before, low, settings)
    assert calm.fell.tolist() == [] and not calm.lawless.any()
    old, before, people, low, dist = ending_kingdom(0.5)
    union = Merged(np.array([0]), np.array([0]), np.array([True]))
    merged = falls.fall(old, 2, own, 1, dist, people, before, low, settings, merged=union)
    assert merged.fell.tolist() == []
    link = lineage.link(old, 2, own, 1, people, before, merged=union)
    assert [(c.kind, c.union) for c in link.changes] == [(ChangeKind.TAKEN, True)]


def test_a_union_goes_on_from_the_kingdom_at_its_place() -> None:
    before = np.full(20, 100.0)
    old = np.array([0] * 8 + [1] * 12, dtype=np.int64)
    own = np.zeros(20, dtype=np.int64)
    plain = lineage.link(old, 2, own, 1, before, before)
    assert plain.pred.tolist() == [1]
    union = Merged(np.array([0]), np.array([0]), np.array([False]))
    merged = lineage.link(old, 2, own, 1, before, before, merged=union)
    assert merged.pred.tolist() == [0] and merged.succ.tolist() == [0, -1]
    assert [(c.kind, c.old, c.by) for c in merged.changes] == [(ChangeKind.TAKEN, 1, 0)]


# -- the whole stage ----------------------------------------------------------------------


def century(
    graph: RuleGraph, people: F64, before: F64, previous: tuple[I64, int] | None, year: int,
    xyz: F64,
) -> tuple[kingdoms.Settled, falls.Fallen, lineage.Record]:
    result, _ = settled(graph, people)
    count = len(result.hearts)
    old, old_count = previous if previous is not None else (np.full(graph.size, -1), 0)
    fallen = falls.fall(old, old_count, result.own, count, result.dist, people, before,
                        np.minimum(people, before), SETTINGS)
    link = lineage.link(old, old_count, fallen.own, count, people, before, fell=fallen.fell)
    hearts_before = np.zeros(old_count, dtype=np.int64)
    rows = lineage.record(year, link, np.zeros(old_count, dtype=np.uint64), hearts_before,
                          result.hearts, xyz)
    return result, fallen, rows


def digest(*arrays: NDArray[np.generic]) -> str:
    h = hashlib.sha256()
    for array in arrays:
        h.update(np.ascontiguousarray(array).tobytes())
    return h.hexdigest()


def test_a_repeat_run_gives_identical_hashes_and_rows() -> None:
    rng = np.random.default_rng(7)
    graph = lattice(24, 18)
    people = rng.uniform(200.0, 2000.0, graph.size)
    xyz = positions(24, 18)
    runs = [century(graph, people, people, None, 100, xyz) for _ in range(2)]
    (a, fa, ra), (b, fb, rb) = runs
    assert digest(a.own, a.hearts, a.dist, fa.own, ra.identities) == digest(
        b.own, b.hearts, b.dist, fb.own, rb.identities
    )
    assert ra.entities == rb.entities and ra.events == rb.events
    assert len(ra.entities) == len(a.hearts)
    snapshot = Snapshot.of(100, {
        KINGDOM_OF: fa.own.astype(np.int32), HEART: a.hearts, IDENTITY: ra.identities,
        EVER_RULED: lineage.ever_ruled(None, fa.own),
    })
    assert snapshot[KINGDOM_OF].tolist() == fa.own.tolist()
