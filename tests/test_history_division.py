"""Land disposed to division by river towns (LW-B8)."""

import hashlib
from dataclasses import replace

import numpy as np
import pytest
from numpy.typing import NDArray

from map_maker.history.domain.settings import Division
from map_maker.history.domain.state import Snapshot
from map_maker.history.pipeline import towns
from map_maker.history.pipeline.division import (
    DIVIDED,
    RiverGround,
    carried,
    columns,
    divided,
)

type B = NDArray[np.bool_]
type I64 = NDArray[np.int64]

RULES = Division()  # boats from 300 m3/s, 80,000 people within 150 km, towns from 2,000
PLACES = 40  # along the equator, 10 km apart
RIVER = 20  # the first 20 places lie on a river of 500 m3/s
TOWNS = np.array([0, 5, 10, 30], dtype=np.int64)  # three on the river, one 200 km off it
# Market areas: 0-2, 3-7 and 8-12 to the river towns, 13-19 nobody's, 20-39 the fourth.
OWNER = np.array([0] * 3 + [1] * 5 + [2] * 5 + [-1] * 7 + [3] * 20, dtype=np.int32)
RIVER_LAND = np.arange(PLACES) < 13


def ground(river_m3_s: float = 500.0) -> RiverGround:
    lon = np.arange(PLACES) * 10.0 / 6000.0
    xyz = np.stack((np.cos(lon), np.sin(lon), np.zeros(PLACES)), axis=1)
    discharge = np.where(np.arange(PLACES) < RIVER, river_m3_s, 0.0)
    return RiverGround(6000.0, xyz, discharge)


def before(nodes: list[int], sizes: list[float]) -> towns.TownTable:
    """Last century's towns at ``nodes`` with ``sizes`` people."""
    count = len(nodes)
    zero = np.zeros(count)
    size = np.array(sizes, dtype=np.float64)
    return towns.TownTable(
        np.array(nodes, dtype=np.int64), np.full(count, 100, np.int32), size, size, size, zero,
        zero, zero, zero, zero, zero, np.zeros((count, towns.ORDERS)),
    )


def run(
    last: towns.TownTable | None, was: B | None = None, *, year: int = 300,
    rules: Division = RULES, world: RiverGround | None = None, sites: I64 = TOWNS,
) -> B:
    return divided(year, world or ground(), sites, OWNER, last, was, rules)


THICK = before([0, 5, 10, 30], [30_000.0, 30_000.0, 30_000.0, 50_000.0])


def test_thick_river_towns_dispose_their_market_areas() -> None:
    mask = run(THICK)
    np.testing.assert_array_equal(mask, RIVER_LAND)


def test_the_threshold_is_inclusive_and_the_town_beyond_reach_is_not_disposed() -> None:
    mask = run(before([0, 5, 30], [40_000.0, 40_000.0, 900_000.0]))
    # 80,000 people in river towns within 150 km of each river town; none within 150 km
    # of the town 200 km off the river, however large it is.
    np.testing.assert_array_equal(mask, RIVER_LAND)


def test_thin_river_towns_do_not() -> None:
    assert not run(before([0, 5, 10], [20_000.0, 20_000.0, 20_000.0])).any()


def test_a_town_below_water_town_does_not_count() -> None:
    # 79,000 people in towns of 2,000 and more; the town of 1,999 would make 80,999.
    assert not run(before([0, 5, 10], [39_500.0, 39_500.0, 1_999.0])).any()
    assert run(before([0, 5, 10], [39_000.0, 39_000.0, 2_000.0])).any()


def test_towns_off_a_river_that_carries_boats_do_not() -> None:
    assert not run(THICK, world=ground(river_m3_s=200.0)).any()
    assert not run(THICK, world=ground(river_m3_s=300.0)).any()  # more than WATER_Q only
    assert run(THICK, world=ground(river_m3_s=300.5)).any()


def test_only_this_centurys_towns_count_with_last_centurys_size() -> None:
    # A town new this century counts nothing; a town that is gone counts nothing.
    assert not run(before([0, 5], [40_000.0, 40_000.0]), sites=np.array([0, 7, 10, 30])).any()
    assert not run(before([0, 5, 12], [40_000.0, 40_000.0, 40_000.0]),
                   sites=np.array([0, 7, 10, 30])).any()


def test_nothing_is_disposed_in_the_first_century() -> None:
    assert not run(None, year=100).any()
    assert not run(None, np.zeros(PLACES, dtype=bool), year=100).any()


def test_land_once_disposed_stays_so_with_the_keep_setting() -> None:
    first = run(THICK, year=300)
    thin = before([0, 5, 10], [10_000.0, 10_000.0, 10_000.0])
    np.testing.assert_array_equal(run(thin, first, year=400), first)
    assert not run(thin, first, year=400, rules=replace(RULES, water_keep=False)).any()


def test_kept_land_and_new_land_join() -> None:
    was = np.zeros(PLACES, dtype=bool)
    was[25:30] = True
    np.testing.assert_array_equal(run(THICK, was), RIVER_LAND | was)


def test_water_from_holds_new_land_back_but_keeps_the_old() -> None:
    late = replace(RULES, water_from=500)
    assert not run(THICK, year=400, rules=late).any()
    assert run(THICK, year=500, rules=late).any()
    was = np.zeros(PLACES, dtype=bool)
    was[30] = True
    np.testing.assert_array_equal(run(THICK, was, year=400, rules=late), was)


def test_a_repeat_run_has_identical_hashes() -> None:
    def digest() -> str:
        return hashlib.sha256(run(THICK).tobytes()).hexdigest()

    assert digest() == digest()


def test_the_mask_is_carried_in_the_snapshot() -> None:
    mask = run(THICK)
    snapshot = Snapshot.of(300, columns(mask))
    got = carried(snapshot)
    assert got is not None
    assert got.dtype == np.bool_
    np.testing.assert_array_equal(got, mask)
    np.testing.assert_array_equal(snapshot[DIVIDED], mask)
    assert carried(Snapshot.empty(0)) is None


def test_inputs_that_do_not_fit_are_refused() -> None:
    world = ground()
    with pytest.raises(ValueError, match="Market owners"):
        divided(300, world, TOWNS, OWNER[:-1], THICK, None, RULES)
    with pytest.raises(ValueError, match="not among"):
        divided(300, world, TOWNS[:3], OWNER, THICK, None, RULES)
    with pytest.raises(ValueError, match="carried mask"):
        divided(300, world, TOWNS, OWNER, THICK, np.zeros(3, dtype=bool), RULES)
    with pytest.raises(ValueError, match="multiple of 100"):
        divided(350, world, TOWNS, OWNER, THICK, None, RULES)
    with pytest.raises(ValueError, match="radius"):
        RiverGround(0.0, world.xyz, world.discharge_m3_s)
    with pytest.raises(ValueError, match="shape"):
        RiverGround(6000.0, world.xyz, world.discharge_m3_s[:-1])
