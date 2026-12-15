"""Orographic rain below the moisture mesh (ADR-0125)."""

from __future__ import annotations

import numpy as np
import pytest

from map_maker.terrain.pipeline.planet_climate import downscale_climate, simulate_climate
from map_maker.terrain.pipeline.planet_forcing import coast_distance
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, build_mesh
from map_maker.terrain.pipeline.planet_orographic import linear_response

RADIUS = 2.0e6


def test_linear_theory_rains_on_the_windward_side_and_dries_the_lee() -> None:
    step = 5e3
    x = (np.arange(160) - 80) * step
    hill = 1500 * np.exp(-((x[None, :] / 25e3) ** 2 + (x[:, None] / 60e3) ** 2))
    westerly = linear_response(hill, step, 10.0, 0.0)
    row = westerly[80]
    windward, lee = row[70:80].mean(), row[82:100].mean()
    assert windward > 0.05 and lee < -0.02
    # The response is linear and mirrors with the wind.
    easterly = linear_response(hill, step, -10.0, 0.0)
    assert easterly[80, 81:91].mean() > 0.05 and easterly[80, 60:78].mean() < -0.02
    np.testing.assert_allclose(linear_response(2 * hill, step, 10.0, 0.0), 2 * westerly, atol=1e-12)
    assert np.abs(linear_response(np.zeros_like(hill), step, 10.0, 0.0)).max() == 0.0


def test_downscaled_rain_follows_ranges_the_moisture_mesh_cannot_resolve() -> None:
    coarse = build_mesh(4_000, RADIUS, 5)  # about 110 km
    fine = build_mesh(60_000, RADIUS, 5)  # about 29 km

    def continent(
        mesh: SphereMesh, ridge_m: float
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        lon, lat = np.rad2deg(mesh.lon), np.rad2deg(mesh.lat)
        land = (np.abs(lat - 45) < 20) & (np.abs(lon) < 40)
        # A north-south range 70 km wide in the westerlies.
        x = np.deg2rad(lon) * RADIUS * np.cos(np.deg2rad(lat))
        relief = np.where(land, 300 + ridge_m * np.exp(-((x / 35e3) ** 2)), 0.0)
        return land, relief, coast_distance(mesh, land), x, lat

    land_c, relief_c, coast_c, _, _ = continent(coarse, 2500.0)
    moisture = simulate_climate(coarse, relief_c, land_c, coast_c)
    land, relief, coast, x, lat = continent(fine, 2500.0)
    ranged = downscale_climate(coarse, moisture, fine, relief, land, coast)
    # The same moisture over fine relief without the range: rain as interpolated.
    _, plain, _, _, _ = continent(fine, 0.0)
    flat = downscale_climate(coarse, moisture, fine, plain, land, coast)
    band = land & (np.abs(lat - 45) < 8)
    windward = band & (x > -90e3) & (x < -20e3)
    lee = band & (x > 30e3) & (x < 100e3)
    # Sea nodes have zero rain in both runs. Compare only the sampled land.
    far = band & (np.abs(x) > 600e3) & (np.abs(x) < 1500e3)
    sample = windward | lee | far
    assert np.all(flat.precipitation_mm[sample] > 0)
    rain = np.divide(
        ranged.precipitation_mm, flat.precipitation_mm,
        out=np.full(fine.size, np.nan), where=sample,
    )
    assert rain[windward].mean() > 1.15 * rain[lee].mean()
    assert rain[lee].mean() < 0.95
    # Far from the range, and over flat land, rain is the moisture mesh's.
    assert np.median(rain[far]) == pytest.approx(1.0, abs=0.05)
    # The land mean stays the declared target.
    weight = fine.area_m2 * land
    mean = float(np.sum(ranged.precipitation_mm * weight) / weight.sum())
    assert mean == pytest.approx(800.0)
    assert ranged.season_wind_east.shape == ranged.season_wind_north.shape == (2, fine.size)
