# pyright: reportPrivateUsage=false
"""Collision highlands and the swell's land share (ADR-0191, ADR-0144 revision 2026-12-10)."""

from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest
from test_planet_drawn_lakes import RADIUS_KM, _circle
from test_planet_rivers import _lonlat

from benchmarks.planet.sample_geology import sample_recipe
from benchmarks.planet.synthetic_world import WorldSpec, build_world
from map_maker.terrain.application.world import open_world
from map_maker.terrain.domain.world_structures import DrawnLake
from map_maker.terrain.pipeline import planet_forcing as pf
from map_maker.terrain.pipeline.planet_drawn_lakes import place_lakes, resolve_lakes
from map_maker.terrain.pipeline.planet_evolution import calibrated_relief, evolve
from map_maker.terrain.pipeline.planet_forcing import (
    Forcing,
    build_forcing,
    coast_distance,
    geology_regions,
    land_on_mesh,
    procedural_forcing,
)
from map_maker.terrain.pipeline.planet_highlands import (
    HIGHLAND_LIFT,
    CollisionHighlands,
    collision_highlands,
    held_lift,
)
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, build_mesh
from map_maker.terrain.pipeline.planet_tectonics import Tectonics

EARTH_M = 6371e3
CLOSING_M_YR = 0.03
HALF_M = 80e3  # the belt's main half-width
FORELAND_END = pf.FORELAND_OFFSET + pf.FORELAND_HALF


def _collision(
    nodes: int,
    *,
    west_deg: float,
    east_deg: float,
    half_lat_deg: float,
    seed: int = 5,
    closing_m_yr: float = CLOSING_M_YR,
    third_deg: float | None = None,
) -> CollisionHighlands:
    """Two plates meeting on the meridian at longitude 0 and closing at ``closing_m_yr``;
    land reaches ``west_deg`` onto the western (overriding) plate and ``east_deg`` onto
    the eastern (down-going) one, within ``half_lat_deg`` of the equator. With
    ``third_deg``, a third plate takes the western side beyond that longitude, across a
    boundary that does not close."""
    mesh = build_mesh(nodes, EARTH_M, 3)
    lon, lat = np.degrees(mesh.lon), np.degrees(mesh.lat)
    land = (lon > -west_deg) & (lon < east_deg) & (np.abs(lat) < half_lat_deg)
    plate = (mesh.xyz[:, 1] > 0).astype(np.int64)
    if third_deg is not None:
        plate[lon < -third_deg] = 2
    across = EARTH_M * np.arcsin(np.clip(mesh.xyz[:, 1], -1, 1))  # positive on the foreland
    zeros = np.zeros(mesh.size)
    closing = np.full(mesh.size, closing_m_yr)
    plates = Tectonics(
        plate, zeros, zeros, np.abs(across), across, closing, np.where(plate < 2, closing, 0.0),
        zeros, np.zeros((0, 3)), np.zeros((0, 3)), np.zeros(0), np.zeros((3, 3)),
        np.where(plate == 0, 1, 0), np.ones(mesh.size),
    )
    half = np.full(mesh.size, HALF_M)
    return collision_highlands(
        mesh, land, coast_distance(mesh, land), plates, across, half, FORELAND_END * half, seed
    )


def _mesh(nodes: int) -> SphereMesh:
    return build_mesh(nodes, EARTH_M, 3)


def test_a_highland_rises_behind_a_long_collision_on_the_overriding_plate() -> None:
    mesh = _mesh(40_000)
    found = _collision(40_000, west_deg=20.0, east_deg=7.0, half_lat_deg=20.0)
    core = found.weight > 0.5
    assert mesh.area_m2[core].sum() > 0.5e12
    assert np.all(mesh.lon[found.weight > 0] < 0)
    assert np.all((found.height_m[core] >= 2000.0) & (found.height_m[core] <= 4600.0))


def test_the_down_going_plate_carries_it_only_beyond_its_foreland_basin() -> None:
    mesh = _mesh(40_000)
    lon = np.degrees(mesh.lon)
    # The overriding plate keeps it with less land than the other, ...
    fewer = _collision(40_000, west_deg=7.0, east_deg=20.0, half_lat_deg=20.0)
    assert fewer.weight.max() == 1.0 and np.all(lon[fewer.weight > 0] < 0)
    # ... but not on a strip: then the down-going plate carries it behind its foreland
    # basin, which stays.
    strip = _collision(40_000, west_deg=3.0, east_deg=20.0, half_lat_deg=20.0)
    on = strip.weight > 0
    assert strip.weight.max() == 1.0 and np.all(lon[on] > 0)
    basin_end_deg = np.degrees(FORELAND_END * HALF_M / EARTH_M)
    assert lon[on].min() >= basin_end_deg


def test_a_faster_collision_gives_a_higher_and_wider_highland() -> None:
    mesh = _mesh(40_000)
    found = [
        _collision(40_000, west_deg=20.0, east_deg=7.0, half_lat_deg=20.0, closing_m_yr=rate)
        for rate in (0.01, 0.03)
    ]
    slow, fast = (float(np.median(f.height_m[f.weight > 0.5])) for f in found)
    assert 2000.0 <= slow < fast <= 4600.0
    narrow, wide = (float((mesh.area_m2 * f.weight).sum()) for f in found)
    assert wide > 1.2 * narrow


def test_a_highland_fades_out_at_the_coast() -> None:
    # The west coast stands about 450 km behind the belt, inside the highland's width,
    # and is measured away from the stretch's ends, where their own taper lowers it.
    # The finer mesh puts the land nodes next to the sea about 28 km from the coast.
    mesh = _mesh(160_000)
    lon, lat = np.degrees(mesh.lon), np.degrees(mesh.lat)
    land = (lon > -4.0) & (lon < 7.0) & (np.abs(lat) < 20.0)
    coast = coast_distance(mesh, land)
    found = _collision(160_000, west_deg=4.0, east_deg=7.0, half_lat_deg=20.0)
    west = land & (lon < 0) & (np.abs(lat) < 10.0)
    shore = found.weight[west & (coast < 40e3)]
    assert shore.max() < 0.6 and np.median(shore) < 0.4
    assert found.weight[west & (np.abs(coast - 150e3) < 20e3)].min() > 0.9


def test_a_highland_fades_out_before_a_nearer_boundary_instead_of_stepping() -> None:
    # A third plate west of 4 degrees: past about 2 degrees its boundary is the nearer
    # one, and the highland is gone before that boundary rather than cut at it.
    mesh = _mesh(40_000)
    lon, lat = np.degrees(mesh.lon), np.degrees(mesh.lat)
    found = _collision(40_000, west_deg=20.0, east_deg=7.0, half_lat_deg=20.0, third_deg=4.0)
    mid = np.abs(lat) < 10.0
    assert found.weight[mid & (lon > -2.5) & (lon < -1.5)].max() > 0.9
    assert found.weight[mid & (lon > -4.0) & (lon < -3.0)].max() < 0.2
    assert not found.weight[lon < -4.0].any()


def test_no_highland_with_sea_on_one_side_or_under_the_length_ramp() -> None:
    assert not _collision(40_000, west_deg=20.0, east_deg=0.5, half_lat_deg=20.0).weight.any()
    assert not _collision(40_000, west_deg=20.0, east_deg=7.0, half_lat_deg=4.5).weight.any()


def test_the_same_collision_gives_the_same_highland_on_two_mesh_sizes() -> None:
    # About 1,500 km of boundary on land: over the length ramp, but not by much; and
    # about 1,200 km, inside the ramp (a stretch a hard minimum would keep on one mesh
    # and drop on the other).
    full: list[float] = []
    ramp: list[tuple[float, float]] = []
    for nodes in (40_000, 160_000):
        mesh = _mesh(nodes)
        found = _collision(nodes, west_deg=20.0, east_deg=7.0, half_lat_deg=7.5)
        full.append(float(mesh.area_m2[found.weight > 0.5].sum()))
        near = _collision(nodes, west_deg=20.0, east_deg=7.0, half_lat_deg=5.6)
        ramp.append((float(near.weight.max()), float((mesh.area_m2 * near.weight).sum())))
    assert min(full) > 0.2e12
    assert abs(full[0] - full[1]) < 0.25 * max(full)
    (top_a, area_a), (top_b, area_b) = ramp
    assert min(top_a, top_b) > 0.2 and max(top_a, top_b) < 0.8
    assert abs(top_a - top_b) < 0.1
    assert min(area_a, area_b) > 0 and abs(area_a - area_b) < 0.15e12


def test_the_same_seed_gives_the_same_highlands() -> None:
    one = _collision(40_000, west_deg=20.0, east_deg=7.0, half_lat_deg=20.0, seed=5)
    two = _collision(40_000, west_deg=20.0, east_deg=7.0, half_lat_deg=20.0, seed=5)
    other = _collision(40_000, west_deg=20.0, east_deg=7.0, half_lat_deg=20.0, seed=6)
    assert np.array_equal(one.weight, two.weight)
    assert np.array_equal(one.height_m, two.height_m)
    assert not np.array_equal(one.height_m, other.height_m)


def _swell_share(mesh: SphereMesh, land: np.ndarray, seed: int) -> float:
    forcing = procedural_forcing(mesh, land, coast_distance(mesh, land), seed, 1)
    unit = pf.SLOW_PULSE_SHARE * pf.SWELL_UPLIFT / pf.PLATEAU_PULSE_FRACTION
    swell = forcing.pulse_uplift[land] / (unit * forcing.uplift_texture[land])
    return float(np.mean(swell > 0.5))


def test_the_swell_covers_the_same_share_of_every_land() -> None:
    mesh = _mesh(20_000)
    lon, lat = np.degrees(mesh.lon), np.degrees(mesh.lat)
    lands = (lat > 15.0, (np.abs(lon) < 60.0) & (np.abs(lat) < 40.0))
    shares = [_swell_share(mesh, land, seed) for land in lands for seed in (1, 2, 3, 4)]
    assert np.allclose(shares, pf.SWELL_LAND_SHARE, atol=0.01), shares


def test_a_highland_stands_under_its_target_and_above_the_ground_without_it() -> None:
    mesh = _mesh(20_000)
    centre = np.array([1.0, 0.0, 0.0])
    angle = np.degrees(np.arccos(np.clip(mesh.xyz @ centre, -1, 1)))
    land = angle < 30.0
    weight = np.clip((12.0 - angle) / 4.0, 0.0, 1.0)
    target = 3000.0
    steady = np.where(land, 2e-5, 0.0)
    steps, step_yr = 40, 2.5e5

    def run(lifted: bool) -> np.ndarray:
        forcing = Forcing(
            steady, np.zeros(mesh.size), np.full(mesh.size, 3e-6), land,
            highland_lift=HIGHLAND_LIFT * weight if lifted else None,
            highland_height_m=np.where(weight > 0, target, 0.0) if lifted else None,
        )
        return evolve(
            mesh, ~land, forcing, np.where(land, 1.0, 0.0), steps=steps, step_yr=step_yr,
            area_exponent=0.45, process_area_m2=1e10,
        ).elevation

    lifted, bare = run(True), run(False)
    core = weight >= 1.0
    steady_m = 2e-5 * steps * step_yr
    # Above the target only the steady uplift raises it.
    assert lifted[core].max() <= target + steady_m
    assert np.median(lifted[core]) > np.median(bare[core]) + 500.0
    # A part weight aims at that part of the target: it lowers the height, not the speed.
    half = (weight > 0.4) & (weight < 0.6)
    assert half.any() and lifted[half].max() <= 0.6 * target + steady_m


def test_the_lift_stops_at_the_target_however_long_the_step() -> None:
    h = np.array([0.0, 1400.0, 1600.0, 2900.0])
    height = np.full(4, 3000.0)
    half = held_lift(np.full(4, 0.5 * HIGHLAND_LIFT), height, h)
    assert half[1] > 0 and half[2] == 0 and half[3] == 0  # half the weight, half the target
    step_yr = 5e6  # PlanetSettings allows steps this long
    full = held_lift(np.full(4, HIGHLAND_LIFT), height, h, step_yr)
    assert np.all(h + full * step_yr <= height + 1e-9)
    assert np.isclose(full[0], HIGHLAND_LIFT) and np.isclose(full[3] * step_yr, 100.0)


@pytest.fixture(scope="module")
def synthetic(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return build_world(WorldSpec(seed=7, columns=512), tmp_path_factory.mktemp("w"), "w")


def _everywhere(mesh: SphereMesh, land: np.ndarray, *_: object) -> CollisionHighlands:
    on = np.where(land, 1.0, 0.0)
    return CollisionHighlands(on, np.where(land, 3000.0, 0.0), on)


def _nowhere(mesh: SphereMesh, land: np.ndarray, *_: object) -> CollisionHighlands:
    return CollisionHighlands(*(np.zeros(mesh.size) for _ in range(3)))


def test_a_highland_lifts_out_the_plateau_and_the_basins_under_it_but_not_rift_floors(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    mesh = _mesh(40_000)
    land = (np.abs(np.degrees(mesh.lon)) < 90.0) & (np.abs(np.degrees(mesh.lat)) < 50.0)
    coast = coast_distance(mesh, land)

    def forcing(highlands: object) -> pf.ProceduralForcing:
        monkeypatch.setattr(pf, "collision_highlands", highlands)
        return procedural_forcing(mesh, land, coast, 11, 12)

    bare, lifted = forcing(_nowhere), forcing(_everywhere)
    # The plateau term gives way (and nothing else rises for it).
    assert np.all(lifted.uplift <= bare.uplift + 1e-15)
    assert (lifted.uplift < bare.uplift - 1e-6).any()
    # Rift floors stay ...
    for name in ("FORELAND_DEPTH_M", "INTERMONTANE_DEPTH_M", "PLATFORM_DEPTH_M"):
        monkeypatch.setattr(pf, name, 0.0)
    rifts = forcing(_nowhere).basin_depth_m
    assert rifts.max() > 100.0
    assert np.array_equal(forcing(_everywhere).basin_depth_m, rifts)
    # ... and every other basin goes.
    monkeypatch.undo()
    monkeypatch.setattr(pf, "RIFT_DEPTH_M", 0.0)
    assert forcing(_nowhere).basin_depth_m.max() > 500.0
    assert not forcing(_everywhere).basin_depth_m.any()


def test_authored_regions_and_drawn_lakes_take_a_highland_s_lift(
    synthetic: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A highland over all land, to see where the authored inputs take it away.
    monkeypatch.setattr(pf, "collision_highlands", _everywhere)
    world = open_world(synthetic)
    recipe = sample_recipe(synthetic)
    mesh = build_mesh(20_000, world.project.frame.radius_km * 1000, 2)
    land = land_on_mesh(world, mesh)
    coast = coast_distance(mesh, land)
    regions = geology_regions(world, recipe, mesh, land)
    forcing = build_forcing(
        mesh, land, coast, regions, np.ones(len(regions.intents)), 1, 4e-6, 6e6, highland_seed=2
    )
    bare = build_forcing(mesh, land, coast, None, np.ones(0), 1, 4e-6, 6e6, highland_seed=2)
    assert forcing.highland_lift is not None and bare.highland_lift is not None
    # The authored uplift replaces the procedural, the highland's lift with it.
    authored = np.isin(regions.region, [k for k, i in enumerate(regions.intents) if i is not None])
    share = forcing.highland_lift / HIGHLAND_LIFT
    assert np.array_equal(bare.highland_lift, np.where(land, HIGHLAND_LIFT, 0.0))
    assert share[authored].max() <= 0.5 + 1e-9 and (share[authored] == 0).any()
    assert np.isclose(share[land & ~authored].max(), 1.0)
    # A drawn lake scales it like the rest of the uplift.
    node = int(np.flatnonzero(land)[np.argmax(coast[land])])
    lake = DrawnLake("lake-in", "Inmere", _circle(world.project.frame, _lonlat(mesh.xyz[node]),
                                                  RADIUS_KM))
    placed = place_lakes(resolve_lakes(world, replace(recipe, lakes=(lake,))), mesh, land,
                         world.project.frame)
    assert placed.uplift_keep is not None and placed.mask.any()
    relief = calibrated_relief(
        mesh, land, coast, None, np.ones(mesh.size), seed=1, highland_seed=2, erodibility=4e-6,
        steps=4, step_yr=2.5e5, area_exponent=0.45, process_area_m2=1e10, iterations=0,
        uplift_keep=placed.uplift_keep,
    )
    assert relief.forcing.highland_lift is not None
    assert np.allclose(relief.forcing.highland_lift, bare.highland_lift * placed.uplift_keep)
    assert np.all(relief.forcing.highland_lift[placed.mask] == 0)
