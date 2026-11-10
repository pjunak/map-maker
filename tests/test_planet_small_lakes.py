"""Lakes below the planet mesh on regional maps (ADR-0126)."""

from __future__ import annotations

from collections.abc import Callable
from math import pi, sqrt

import numpy as np
import pytest
from numpy.typing import NDArray

from map_maker.terrain.pipeline.planet_mesh import build_mesh
from map_maker.terrain.pipeline.planet_small_lakes import (
    CLASS_KM2,
    CLASS_SHARE,
    LakeSites,
    basin_depth,
    lake_sites,
    level_classes,
    small_lake_density,
)

PLANET_M = 6.0e6
SEED = 4242


type F64 = NDArray[np.float64]


def unit(lon_deg: float, lat_deg: float) -> F64:
    lon, lat = np.deg2rad(lon_deg), np.deg2rad(lat_deg)
    return np.array([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])


def uniform(per_km2: float) -> Callable[[F64], F64]:
    def density(xyz: F64) -> F64:
        return np.full(len(xyz), per_km2)

    return density


def test_levels_draw_lakes_at_least_a_fifth_of_their_spacing_across() -> None:
    assert level_classes(5000.0) == (2, 3)
    assert level_classes(1000.0) == (1, 2, 3)
    assert level_classes(200.0) == (0, 1, 2, 3)


def test_sites_are_fixed_to_the_world_and_shared_by_nested_levels() -> None:
    density = uniform(0.05)
    a = lake_sites(density, unit(10.0, 60.0), 30e3, 1000.0, PLANET_M, SEED)
    b = lake_sites(density, unit(10.3, 60.1), 30e3, 1000.0, PLANET_M, SEED)
    centre_a, centre_b = unit(10.0, 60.0), unit(10.3, 60.1)
    # Sites well inside both discs are the same sites.
    near = np.cos(20e3 / PLANET_M)
    both_a = (a.xyz @ centre_a > near) & (a.xyz @ centre_b > near)
    both_b = (b.xyz @ centre_a > near) & (b.xyz @ centre_b > near)
    assert both_a.sum() > 5
    np.testing.assert_array_equal(np.sort(a.radius_m[both_a]), np.sort(b.radius_m[both_b]))
    # A local map holds every province lake, and smaller ones.
    local = lake_sites(density, centre_a, 30e3, 200.0, PLANET_M, SEED)
    province = np.round(a.xyz, 12)
    finer = np.round(local.xyz, 12)
    matched = (np.abs(province[:, None, :] - finer[None, :, :]).max(axis=2) == 0).any(axis=1)
    assert matched.all() and len(finer) > len(province)


def test_lake_counts_and_sizes_follow_the_density_and_size_law() -> None:
    per_km2 = 0.02
    reach = 150e3
    sites = lake_sites(uniform(per_km2), unit(-40.0, 55.0), reach, 1000.0, PLANET_M, SEED)
    area_km2 = pi * (reach / 1e3) ** 2
    for k in (1, 2):
        mine = sites.kind == k
        expected = per_km2 * CLASS_SHARE[k] * area_km2
        assert abs(mine.sum() - expected) < 4 * sqrt(expected) + 0.05 * expected
        lake_km2 = pi * sites.radius_m[mine] ** 2 / 1e6
        assert np.all((lake_km2 >= CLASS_KM2[k] * 0.999) & (lake_km2 <= CLASS_KM2[k] * 10.001))
        # N(>A) ~ 1/A within the decade: the median area is 1/0.55 of the smallest.
        assert np.median(lake_km2) == pytest.approx(CLASS_KM2[k] / 0.55, rel=0.15)
    assert not np.any(sites.kind == 0)  # a province draws no lakes under 0.1 km²
    assert not len(lake_sites(uniform(0.0), unit(-40.0, 55.0), reach, 1000.0, PLANET_M, SEED).xyz)


def test_basins_are_as_large_as_their_lakes_and_end_beyond_them() -> None:
    sites = lake_sites(uniform(0.002), unit(100.0, -62.0), 60e3, 1000.0, PLANET_M, SEED)
    one = int(np.argmax(sites.radius_m))
    single = LakeSites(
        sites.xyz[[one]], sites.radius_m[[one]], sites.depth_m[[one]], sites.axis[[one]],
        sites.elongation[[one]], sites.kind[[one]],
    )
    # A fine grid of points around it.
    r = float(single.radius_m[0])
    step = r / 40
    offsets: F64 = np.arange(-160, 161, dtype=np.float64) * step
    east = np.cross([0, 0, 1.0], single.xyz[0])
    east /= np.linalg.norm(east)
    north = np.cross(single.xyz[0], east)
    gx, gy = np.meshgrid(offsets, offsets)
    plane = gx.ravel()[:, None] * east + gy.ravel()[:, None] * north
    points: F64 = single.xyz[0] + plane / PLANET_M
    points /= np.linalg.norm(points, axis=1, keepdims=True)
    depth = basin_depth(points, single, PLANET_M, SEED)
    assert depth.max() == pytest.approx(single.depth_m[0], rel=0.2)
    wet_m2 = (depth > 0).sum() * step**2
    assert wet_m2 == pytest.approx(pi * r**2, rel=0.35)
    far = np.hypot(gx, gy).ravel() > 3.5 * r
    assert np.all(depth[far] == 0.0)


def test_density_follows_cold_flat_wet_land_and_spares_ice() -> None:
    mesh = build_mesh(20_000, PLANET_M, 3)
    lat = np.rad2deg(mesh.lat)
    land = np.abs(lat) < 80
    flat = np.zeros(mesh.size)
    rough = 800 * np.sin(np.rad2deg(mesh.lon) * 3) * np.sin(lat * 3)
    wet = np.full(mesh.size, 900.0)
    pet = np.full(mesh.size, 600.0)
    cool = np.full(mesh.size, 9.0)
    hot = np.full(mesh.size, 27.0)
    base = small_lake_density(mesh, land, flat, cool, wet, pet, None, SEED)
    assert np.all(base[~land] == 0) and np.all(base[land] > 0)
    weight = mesh.area_m2 * land
    mean = float(np.sum(base * weight) / weight.sum())
    # About Earth's density of cool, flat, wet lowlands (46 per 1,000 km² at 50 m relief).
    assert 0.05 < mean < 0.5

    def share(relief: np.ndarray, warm: np.ndarray, precipitation: np.ndarray) -> float:
        density = small_lake_density(mesh, land, relief, warm, precipitation, pet, None, SEED)
        return float(np.sum(density * weight) / weight.sum()) / mean

    assert share(flat, hot, wet) < 0.1
    assert share(rough, cool, wet) < 0.5
    assert share(flat, cool, 0.1 * wet) < 0.2
    ice = np.where(lat > 60, 500.0, 0.0)
    iced = small_lake_density(mesh, land, flat, cool, wet, pet, ice, SEED)
    assert np.all(iced[lat > 60] == 0)
