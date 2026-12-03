# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""The sea floor's depth for age, long wave, plateaus and basins (ADR-0186, ADR-0189)."""

from functools import cache
from types import SimpleNamespace
from typing import cast

import numpy as np
from numpy.typing import NDArray
from scipy.spatial import KDTree

from map_maker.terrain.pipeline.planet_forcing import coast_distance
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, build_mesh
from map_maker.terrain.pipeline.planet_sea_features import (
    BACK_ARC_TARGET_M,
    ENCLOSED_TARGET_M,
    FAR_SEA_M,
    LONG_WAVE_AGE_BANDS_MYR,
    PLATEAU_ROUGH_M,
    PLATEAU_SHARE,
    PLATEAU_TOP_M,
    back_arc_basins,
    enclosed_seas,
    lift_basins,
    long_wave,
    long_wave_field,
    ocean_plateaus,
    weighted_quantile,
)
from map_maker.terrain.pipeline.planet_sea_floor import (
    MIN_SEA_DEPTH_M,
    OLD_FLOOR_DEPTH_M,
    OLD_FLOOR_FROM_MYR,
    RIDGE_DEPTH_M,
    ocean_floor,
    plate_floor_depth_m,
)
from map_maker.terrain.pipeline.planet_tectonics import Tectonics, plate_tectonics

type F64 = NDArray[np.float64]
type B = NDArray[np.bool_]

SEED, SEA_SEED = 3, 4
RADIUS = 2.0e6


@cache
def ocean_world() -> tuple[SphereMesh, B, F64, Tectonics]:
    """A north polar continent on a small planet (about 35 km between nodes)."""
    mesh = build_mesh(40_000, RADIUS, 6)
    land = mesh.xyz[:, 2] > 0.5
    coast = coast_distance(mesh, land)
    return mesh, land, coast, plate_tectonics(mesh, land, coast, SEED)


def test_depth_for_age_is_continuous_deepens_and_levels_off() -> None:
    age = np.linspace(0, 200, 4001)
    depth = plate_floor_depth_m(age)
    assert np.all(np.diff(depth) >= 0)
    assert abs(depth[0] - RIDGE_DEPTH_M) < 1e-9
    # No step where the young branch hands over to the old one.
    below, at = plate_floor_depth_m(np.array([OLD_FLOOR_FROM_MYR - 1e-9, OLD_FLOOR_FROM_MYR]))
    assert abs(at - below) < 1e-3
    assert depth[-1] < OLD_FLOOR_DEPTH_M and OLD_FLOOR_DEPTH_M - depth[-1] < 100


def test_the_long_wave_is_centred_in_each_age_band_and_skewed_shallow() -> None:
    mesh, land, coast, _ = ocean_world()
    water = ~land
    # Six latitude belts, each at the middle age of one band.
    edges = np.asarray(LONG_WAVE_AGE_BANDS_MYR, dtype=np.float64)
    middles = 0.5 * (edges[:-1] + edges[1:])[[0, 1, 3, 7, 11, 14]]
    belt = np.clip(((0.5 - mesh.xyz[:, 2]) / 1.5 * 6).astype(np.int64), 0, 5)
    age = middles[belt]
    past = coast
    n = long_wave_field(mesh, water, SEA_SEED)
    assert abs(float(np.std(n[water])) - 1.0) < 1e-9
    add = long_wave(mesh, water, age, past, np.ones(mesh.size), n)
    assert np.all(add[land] == 0)
    far = water & (past >= FAR_SEA_M)
    # Centred: in each band of the far sea half the area is raised, half lowered.
    for k in range(6):
        band = far & (belt == k)
        assert band.sum() > 200
        assert abs(weighted_quantile(add[band], mesh.area_m2[band], 0.5)) < 1e-6
    # The shallow side reaches farther than the deep side (Earth's residuals).
    p10, p90 = np.percentile(add[far], [10, 90])
    assert -p10 > 1.5 * p90 > 0
    # A sea area that keeps no structure gets no long wave; a different sea seed another one.
    assert np.all(long_wave(mesh, water, age, past, np.zeros(mesh.size), n) == 0)
    assert not np.array_equal(long_wave_field(mesh, water, SEA_SEED + 1), n)


def test_plateaus_raise_one_percent_of_the_sea_on_old_floor_far_from_land() -> None:
    mesh, land, coast, _ = ocean_world()
    water = ~land
    age = np.full(mesh.size, 100.0)
    lon = np.arctan2(mesh.xyz[:, 1], mesh.xyz[:, 0])
    depth = np.where(water, 5000.0 + 400.0 * np.sin(9 * lon), 0.0)
    ones = np.ones(mesh.size)
    lifted, raised = ocean_plateaus(mesh, water, depth, age, coast, ones, SEA_SEED)
    sea_m2 = mesh.area_m2[water].sum()
    share = mesh.area_m2[raised].sum() / sea_m2
    # Plateaus are added until the share, counted on a fixed lattice, is reached; the
    # last may overshoot it, and the mesh counts it a little differently.
    assert 0.9 * PLATEAU_SHARE <= share < 4 * PLATEAU_SHARE
    assert np.all(lifted <= depth) and np.all(lifted[land] == 0)
    assert lifted[water].min() >= PLATEAU_TOP_M[0] - PLATEAU_ROUGH_M - 800.0 - 1e-9
    # The top keeps the floor's relief: it is the floor lifted, not levelled.
    top = raised & (depth - lifted > 1500.0)
    assert np.ptp(lifted[top]) > 0.5 * np.ptp(depth[top])
    # The same plateaus again for the same seed.
    again, _ = ocean_plateaus(mesh, water, depth, age, coast, ones, SEA_SEED)
    assert np.array_equal(again, lifted)
    # None on young floor, none near land, none where a sea area keeps no structure.
    young_age = np.full(mesh.size, 20.0)
    young, none = ocean_plateaus(mesh, water, depth, young_age, coast, ones, SEA_SEED)
    assert not none.any() and np.array_equal(young, depth)
    near = np.minimum(coast, 500e3)
    _, none = ocean_plateaus(mesh, water, depth, age, near, ones, SEA_SEED)
    assert not none.any()
    flat, _ = ocean_plateaus(mesh, water, depth, age, coast, np.zeros(mesh.size), SEA_SEED)
    assert np.array_equal(flat, depth)


def test_plateaus_stand_in_the_same_places_on_every_mesh() -> None:
    raised, meshes, shares = [], [], []
    for nodes in (40_000, 90_000):
        mesh = build_mesh(nodes, RADIUS, 6)
        land = mesh.xyz[:, 2] > 0.5
        water = ~land
        coast = coast_distance(mesh, land)
        depth = np.where(water, 5000.0, 0.0)
        _, r = ocean_plateaus(
            mesh, water, depth, np.full(mesh.size, 100.0), coast, np.ones(mesh.size), SEA_SEED
        )
        raised.append(mesh.xyz[r] / np.linalg.norm(mesh.xyz[r], axis=1)[:, None])
        meshes.append(mesh)
        shares.append(mesh.area_m2[r].sum() / mesh.area_m2[water].sum())
    # The same plateaus: the share of sea raised agrees, and each mesh's raised nodes lie
    # within a node or two of the other's, but for specks only the finer mesh resolves.
    coarse, fine = raised
    assert len(coarse) > 100 and abs(shares[1] - shares[0]) < 0.05 * shares[0]
    spacing = float(np.sqrt(meshes[0].area_m2.mean()))
    for here, there in ((fine, coarse), (coarse, fine)):
        apart = KDTree(there).query(here)[0] * RADIUS
        assert np.quantile(apart, 0.99) < 1.5 * spacing


def test_a_sea_behind_a_narrow_opening_is_lifted_and_the_open_ocean_is_not() -> None:
    mesh = build_mesh(40_000, RADIUS, 6)
    z, lon = mesh.xyz[:, 2], np.arctan2(mesh.xyz[:, 1], mesh.xyz[:, 0])
    # A ring of land around a north polar sea 1,400 km across, cut by a strait 200 km wide.
    colatitude = np.arccos(np.clip(z, -1, 1)) * RADIUS
    ring = (colatitude > 700e3) & (colatitude < 1400e3)
    strait = np.abs(lon) * colatitude < 100e3
    land = ring & ~strait
    water = ~land
    coast = coast_distance(mesh, land)
    weight, sea = enclosed_seas(mesh, water, coast)
    inner = water & (colatitude < 300e3)
    ocean = water & (colatitude > 2000e3)
    assert weight[inner].min() > 0.99 and np.all(weight[ocean] == 0) and np.all(weight[land] == 0)
    assert len(np.unique(sea[inner])) == 1 and np.all(sea[ocean] == -1)
    # The sea's water edge lies halfway along the strait (where the nearest interior
    # node changes); the weight rises from there inwards.
    middle = water & strait & (colatitude > 1000e3) & (colatitude < 1100e3)
    mouth = water & strait & (colatitude > 700e3) & (colatitude < 780e3)
    assert weight[middle].min() < 0.5 and weight[mouth].min() > 0.9
    depth = np.where(water, 4500.0 + 300.0 * np.sin(5 * lon), 0.0)
    lifted = lift_basins(depth, weight, sea, ENCLOSED_TARGET_M, mesh.area_m2)
    assert np.all(lifted <= depth + 1e-9)
    assert abs(np.median(lifted[inner]) - ENCLOSED_TARGET_M) < 150
    # It keeps 0.3 of the relief about the sea's median.
    spread = np.ptp(lifted[inner]) / np.ptp(depth[inner])
    assert 0.25 < spread < 0.35
    assert np.array_equal(lifted[ocean], depth[ocean])


def test_each_basin_is_lifted_about_its_own_median() -> None:
    # Two basins, one 1 km deeper than the other, each with +-200 m of relief.
    relief = np.array([-200.0, 0.0, 200.0])
    depth = np.concatenate([5000.0 + relief, 6000.0 + relief, [5500.0]])
    weight = np.array([1.0] * 6 + [0.0])
    basin = np.array([0, 0, 0, 1, 1, 1, -1])
    lifted = lift_basins(depth, weight, basin, BACK_ARC_TARGET_M, np.ones(7))
    assert np.allclose(lifted[:3], BACK_ARC_TARGET_M + 0.3 * relief)
    assert np.allclose(lifted[3:6], BACK_ARC_TARGET_M + 0.3 * relief)
    assert lifted[6] == depth[6]


def test_back_arc_basins_lie_behind_closing_boundaries_in_separate_basins() -> None:
    mesh, _, _, _ = ocean_world()
    water = np.ones(mesh.size, dtype=bool)
    lon = np.arctan2(mesh.xyz[:, 1], mesh.xyz[:, 0])
    # A boundary along the meridian 0, its overriding side to the east, closing fast.
    behind = lon * RADIUS * np.cos(np.arcsin(mesh.xyz[:, 2]))
    plates = cast(Tectonics, SimpleNamespace(
        across_m=-behind, convergence=np.full(mesh.size, 0.06), side=np.ones(mesh.size)
    ))
    coast = np.full(mesh.size, 1e7)
    w, basin = back_arc_basins(mesh, water, coast, plates, SEA_SEED)
    assert w.max() > 0.99
    assert np.all(w[(behind < 250e3) | (behind > 1100e3)] == 0)
    # Broken along strike into several basins, whose far edges lie at different
    # distances behind the boundary.
    labels = np.unique(basin[w > 0.5])
    assert len(labels) >= 2
    far_edges = [behind[(basin == k) & (w > 0.5)].max() for k in labels]
    assert np.ptp(far_edges) > 100e3
    # Nothing on land or near the coast.
    near, _ = back_arc_basins(mesh, water, np.full(mesh.size, 100e3), plates, SEA_SEED)
    assert np.all(near == 0)


def test_the_floor_keeps_its_invariants_and_the_sea_seed_moves_only_sea_features() -> None:
    mesh, land, coast, plates = ocean_world()
    water = ~land
    depth = -ocean_floor(mesh, coast, water, SEED, SEA_SEED, None, plates)
    assert np.all(np.isfinite(depth)) and np.all(depth[land] == 0)
    assert depth[water].min() >= MIN_SEA_DEPTH_M
    assert np.array_equal(-ocean_floor(mesh, coast, water, SEED, SEA_SEED, None, plates), depth)
    other = -ocean_floor(mesh, coast, water, SEED, SEA_SEED + 1, None, plates)
    assert not np.array_equal(other, depth)
    # Within 50 km past the shelf edge (shelves are at least 10 km wide), where neither
    # the plate-frame texture nor the long wave, plateaus or basins act, the margins,
    # trenches and their strike field stay on the forcing seed alone.
    near = water & (coast < 60e3) & (enclosed_seas(mesh, water, coast)[0] == 0)
    assert near.sum() > 100 and np.array_equal(other[near], depth[near])
