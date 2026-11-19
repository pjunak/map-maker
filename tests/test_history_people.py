"""What the land carries, travel, people and troubles on small synthetic grounds (LW-B1)."""

from hashlib import sha256
from typing import Any

import numpy as np
import pytest
from numpy.typing import NDArray

from map_maker.history.domain.dates import Precision
from map_maker.history.domain.ground import Climate, Ground, GroundMesh, Water
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.record import EventKind, Lever
from map_maker.history.domain.settings import Settings
from map_maker.history.domain.state import Snapshot
from map_maker.history.pipeline import capacity as cap
from map_maker.history.pipeline import people as pp
from map_maker.history.pipeline import travel as tr
from map_maker.history.pipeline import troubles as tb
from map_maker.terrain.pipeline.planet_mesh import build_mesh

RADIUS_M = 6_000_000.0
SETTINGS = Settings()
SEED = 20261119


def synthetic_ground(nodes: int = 3000) -> Ground:
    """A world with one large continent, warm in the middle, dry in the west."""
    mesh = build_mesh(nodes, RADIUS_M, seed=5)
    x, y, z = mesh.xyz.T
    land = z > -0.3
    temperature = 25 - 30 * z**2
    rain = 300 + 1200 * (0.5 + 0.5 * x)

    def f32(values: NDArray[Any]) -> NDArray[np.float32]:
        return np.asarray(values, dtype=np.float32)

    return Ground(
        planet_sha256="b" * 64,
        mesh=GroundMesh(RADIUS_M, mesh.xyz, mesh.triangles, mesh.ptr, mesh.nbr, mesh.length_m,
                        mesh.area_m2),
        land=land,
        elevation_m=f32(np.where(land, 300 * (1 + y), -2000)),
        coast_distance_m=f32(np.abs(z + 0.3) * RADIUS_M),
        water=Water(np.full(nodes, -1, np.int32), np.full(nodes, -1, np.int32),
                    np.zeros(0, dtype=bool), f32(np.zeros(nodes))),
        climate=Climate(f32(temperature), f32(temperature + 8), f32(rain), f32(rain),
                        f32(np.full(nodes, 900.0)), np.full(nodes, 3, np.int8),
                        f32(np.where(z > 0.95, 100.0, 0.0))),
        basin_depth_m=None,
        flood_basalt=None,
    )


class World:
    def __init__(self) -> None:
        self.ground = synthetic_ground()
        people = SETTINGS.people
        self.fields = cap.land_fields(self.ground, people)
        self.capacity = cap.capacity(self.ground, self.fields, cap.LOWLANDERS, people)
        self.walk = tr.walk_hours(self.ground, self.fields, cap.LOWLANDERS, people)
        travel = tr.travel_hours(self.ground, self.fields, cap.LOWLANDERS, people)
        seeds = pp.homelands(self.ground, self.capacity)
        self.settlement = pp.settle(self.ground, self.capacity, travel, seeds, cap.LOWLANDERS,
                                    people)
        self.troubles = tb.prepare(self.ground, self.fields, self.capacity, self.walk,
                                   cap.LOWLANDERS, SETTINGS)


@pytest.fixture(scope="module")
def world() -> World:
    return World()


def run(world: World, troubles: list[tb.Trouble], last: int,
        settings: Settings = SETTINGS) -> list[pp.Century]:
    snapshot, out = Snapshot.empty(0), list[pp.Century]()
    for year in range(100, last + 1, 100):
        century = pp.step(snapshot, world.settlement, troubles, year, settings.people)
        snapshot = Snapshot.of(year, century.columns())
        out.append(century)
    return out


def test_the_land_carries_people_where_it_is_warm_and_watered(world: World) -> None:
    k, ok = world.capacity.k, world.capacity.habitable
    assert (k[~ok] == 0).all() and (k[ok] >= 0).all()
    x = world.ground.mesh.xyz[:, 0]
    temperate = ok & (np.abs(world.ground.mesh.xyz[:, 2]) < 0.4)
    assert k[temperate & (x > 0.5)].mean() > k[temperate & (x < -0.5)].mean()
    assert (world.walk[np.isfinite(world.walk)] > 0).all()
    src = cap.link_sources(world.ground)
    assert np.isinf(world.walk[~(ok[src] & ok[world.ground.mesh.nbr])]).all()


def test_rule_is_slower_across_divides_and_sites_draw_by_the_coast(world: World) -> None:
    rule = tr.rule_hours(world.ground, world.fields, world.walk, SETTINGS.people)
    walk = world.walk
    finite = np.isfinite(walk)
    assert (np.isfinite(rule) == finite).all() and (rule[finite] >= walk[finite]).all()
    # Every place of this ground drains to itself, so every link crosses a divide.
    src = cap.link_sources(world.ground)
    relief = cap.mesh_relief(world.ground, world.fields.height_m)
    added = tr.RULE_DIVIDE * 0.5 * (relief[src] + relief[world.ground.mesh.nbr])
    np.testing.assert_allclose(rule[finite], (walk + added)[finite])
    bonus = cap.site_bonus(world.ground, world.fields)
    coast = (world.ground.coast_distance_m < cap.SITE_COAST_SPACINGS * world.fields.spacing_m)
    expected = 1.0 + 0.2 * (coast & world.fields.land)  # no river runs on this ground
    np.testing.assert_array_equal(bonus, expected)


def test_seafaring_sails_and_freight_is_cheap_at_sea(world: World) -> None:
    people = SETTINGS.people
    travel = tr.travel_hours(world.ground, world.fields, cap.LOWLANDERS, people)
    freight = tr.freight_hours(world.ground, world.fields, world.walk, cap.LOWLANDERS, people)
    sea = np.isinf(world.walk) & np.isfinite(travel)
    assert sea.any()
    assert (freight[sea] < travel[sea]).all()


def test_settlers_spread_from_the_homelands(world: World) -> None:
    arrived = world.settlement.arrived
    assert (arrived[np.isfinite(arrived)] > -1000).all()
    assert (arrived < 0).any() and (np.isfinite(arrived) & (arrived > 300)).any()
    people = run(world, [], 300)
    settled = [int((century.people > 0).sum()) for century in people]
    assert settled == sorted(settled) and settled[0] < settled[-1]


def test_without_troubles_the_steps_equal_the_closed_form(world: World) -> None:
    for year, century in zip((100, 200, 300), run(world, [], 300), strict=True):
        plain = pp.closed_form(world.settlement, SETTINGS.people, year)
        np.testing.assert_allclose(century.people, plain, rtol=1e-9, atol=1e-9)
        assert (century.low <= century.people).all()
        np.testing.assert_array_equal(century.peak, century.people)


def test_a_drought_lowers_what_dry_land_carries(world: World) -> None:
    ok = world.capacity.k > 0
    drought, cold = world.troubles.drought, world.troubles.cold
    assert ((drought <= 1) & (cold <= 1)).all() and (drought[ok] < 1).any()
    aridity = world.fields.aridity
    dry, wet = ok & (aridity < 0.7), ok & (aridity > 1.2)
    assert drought[dry].mean() < drought[wet].mean()
    plain = run(world, [], 300)[-1].people
    # Centred on the most people among land that loses to a drought.
    centre = world.ground.mesh.xyz[int(np.argmax(np.where(drought < 0.9, plain, 0)))]
    spell = tb.lean_spell(world.troubles, Identity("event", "dry"), EventKind.DROUGHT, 150.0,
                          120.0, centre, 1500.0, 1.0)
    assert spell is not None and (spell.cut > 0).all()
    lean = run(world, [spell], 300)[-1].people
    hit = np.zeros(len(plain), dtype=bool)
    hit[spell.nodes] = True
    assert (lean[hit] <= plain[hit] + 1e-9).all() and (lean[hit] < plain[hit]).any()
    np.testing.assert_array_equal(lean[~hit], plain[~hit])


def test_people_regrow_at_the_recovery_rate() -> None:
    settlement = pp.Settlement(np.full(3, 1000.0), np.full(3, -1e4), 0.007)
    plague = tb.Trouble(Identity("event", "plague"), EventKind.PESTILENCE, 105.0, 105.0,
                        (1.0, 0.0, 0.0), 0.0, 0.5, 100.0, np.arange(3), np.full(3, 0.5, np.float32))
    for recovery, rate in ((SETTINGS.people.recovery, 0.02), (0.0, 0.007)):
        settings = SETTINGS.with_values({"RECOVERY": recovery})
        snapshot = Snapshot.empty(0)
        before = pp.step(snapshot, settlement, [plague], 100, settings.people)
        after = pp.step(Snapshot.of(100, before.columns()), settlement, [plague], 200,
                        settings.people)
        k = 1000.0
        halved = np.full(3, before.people[0])
        # Ten years of growth at capacity, then the pestilence halves everyone at 110.
        n110 = k / (1 + (k / halved - 1) * np.exp(-0.007 * 10)) * 0.5
        expected = k / (1 + (k / n110 - 1) * np.exp(-rate * 90))
        np.testing.assert_allclose(after.people, expected, rtol=1e-12)
        np.testing.assert_allclose(after.low, n110, rtol=1e-12)
        assert after.killed[plague.id] == pytest.approx(3 * n110[0])


def _digest(arrays: list[NDArray[Any]]) -> str:
    digest = sha256()
    for array in arrays:
        digest.update(np.ascontiguousarray(array).tobytes())
    return digest.hexdigest()


def test_a_repeat_run_and_a_continued_run_are_identical(world: World) -> None:
    def schedule() -> list[tb.Trouble]:
        found: list[tb.Trouble] = []
        for year in (100, 200, 300):
            found += tb.century(world.troubles, SETTINGS, SEED, year)
        return found

    first, second = schedule(), schedule()
    assert first, "the synthetic world should meet troubles"
    assert [t.id for t in first] == [t.id for t in second]
    assert _digest([t.cut for t in first]) == _digest([t.cut for t in second])
    one = run(world, first, 300)
    two = run(world, second, 300)
    assert _digest([c.people for c in one]) == _digest([c.people for c in two])
    # Stepping 100 to 300 at once gives the people and peak of two centuries.
    at_100 = Snapshot.of(100, one[0].columns())
    whole = pp.step(at_100, world.settlement, first, 300, SETTINGS.people)
    np.testing.assert_array_equal(whole.people, one[-1].people)
    np.testing.assert_array_equal(whole.peak, one[-1].peak)
    np.testing.assert_array_equal(whole.low, one[-1].low)


def test_the_schedule_is_drawn_by_century_and_written_as_events(world: World) -> None:
    other = tb.century(world.troubles, SETTINGS, SEED + 1, 200)
    found = tb.century(world.troubles, SETTINGS, SEED, 200)
    assert [t.start for t in found] != [t.start for t in other]
    assert all(100 < t.start <= 200 for t in found)
    assert tb.century(world.troubles, SETTINGS.with_values({"TROUBLES": 0.0}), SEED, 200) == ()
    rows = tb.events(found, {t.id: 7.0 for t in found})
    assert len({row.id for row in rows}) == len(rows)
    for row, trouble in zip(rows, found, strict=True):
        assert 101 <= row.start.year <= 200 and row.start.precision is Precision.YEAR
        (effect,) = row.effects
        if trouble.lean:
            assert effect.lever is Lever.HARVEST and row.lasts is not None
            assert row.where.km == trouble.radius_km
        else:
            assert effect.lever is Lever.PEOPLE and effect.numbers["killed"] == 7.0
            assert row.lasts is None


def test_a_pestilence_kills_a_share_at_once(world: World) -> None:
    centre = world.ground.mesh.xyz[int(np.argmax(world.capacity.k))]
    waves = [(np.array([1.0, 0.0, 0.0]), 0.0)] * tb.PEST_WAVES
    plague = tb.pestilence(world.troubles, Identity("event", "plague"), 250.0, centre, 400.0,
                           0.4, waves)
    assert plague is not None and (plague.cut <= 0.4).all() and (plague.cut > 0).all()
    plain = run(world, [], 300)[-1]
    hit = run(world, [plague], 300)[-1]
    assert hit.killed[plague.id] > 0
    assert hit.people.sum() < plain.people.sum()
    assert (hit.low <= plain.low + 1e-9).all()


def test_a_pestilence_names_the_towns_whose_markets_it_reached(world: World) -> None:
    centre = world.ground.mesh.xyz[int(np.argmax(world.capacity.k))]
    waves = [(np.array([1.0, 0.0, 0.0]), 0.0)] * tb.PEST_WAVES
    plague = tb.pestilence(world.troubles, Identity("event", "plague"), 250.0, centre, 400.0,
                           0.4, waves)
    assert plague is not None
    k = world.capacity.k
    owner = np.full(world.ground.size, -1, dtype=np.int64)
    struck = plague.nodes[: len(plague.nodes) // 2]
    spared = np.setdiff1d(np.flatnonzero(k > 0), plague.nodes)[:20]
    owner[struck], owner[spared[:10]], owner[spared[10:]] = 0, 0, 1
    towns = (Identity("town", "struck"), Identity("town", "spared"))
    reached = tb.reached(plague, owner, towns, k)
    share = float((plague.cut[: len(struck)] * k[struck]).sum() / k[owner == 0].sum())
    assert reached == ((towns[0], pytest.approx(share)),) and 0 < share < 0.4
    (row,) = tb.events((plague,), {plague.id: 9.0}, {plague.id: reached})
    at_place, at_town = row.effects
    assert at_place.numbers["killed"] == 9.0 and at_town.target == towns[0]
    assert at_town.lever is Lever.PEOPLE and at_town.numbers == {"share": reached[0][1]}
