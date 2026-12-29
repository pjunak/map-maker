# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Reading Earth's relief at regional spacings from its raster (ADR-0194)."""

from pathlib import Path

import numpy as np
import pytest
import rasterio
from numpy.typing import NDArray
from rasterio.enums import Resampling
from rasterio.transform import from_origin

from map_maker.terrain.adapters import relief_library
from map_maker.terrain.adapters.earth_ground import EARTH_RADIUS_M, EarthGroundRaster

STEP = 1 / 30  # degrees, 3.7 km

type F64 = NDArray[np.float64]


def _vectors(lon: F64, lat: F64) -> F64:
    lon, lat = np.radians(lon), np.radians(lat)
    return np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], axis=1)


@pytest.fixture(scope="module")
def ground(tmp_path_factory: pytest.TempPathFactory) -> EarthGroundRaster:
    """Heights that rise with latitude and with the distance from Greenwich, 50 N to 10 S."""
    path = tmp_path_factory.mktemp("earth") / "ground.tif"
    rows, columns = round(60 / STEP), round(360 / STEP)
    lat = 50 - (np.arange(rows) + 0.5) * STEP
    lon = -180 + (np.arange(columns) + 0.5) * STEP
    checks = 200.0 * ((np.arange(rows)[:, None] + np.arange(columns)) % 2 - 0.5)
    heights = 20 * lat[:, None] + 10 * np.abs(lon) + checks
    with rasterio.open(
        path, "w", driver="GTiff", dtype="int16", count=1, width=columns, height=rows,
        crs="EPSG:4326", transform=from_origin(-180, 50, STEP, STEP), tiled=True,
        compress="deflate",
    ) as target:
        target.write(np.rint(heights).astype(np.int16), 1)
    with rasterio.open(path, "r+") as target:
        target.build_overviews((2, 4, 8), Resampling.average)
    return EarthGroundRaster(path)


@pytest.mark.parametrize("spacing_km", [15, 30, 60])
def test_heights_are_read_where_they_lie_and_averaged(
    ground: EarthGroundRaster, spacing_km: float
) -> None:
    rng = np.random.default_rng(3)
    # Across the date line, where the raster's edges meet, and elsewhere.
    for low, high in ((172, 188), (20, 32), (-120, -110)):
        lon, lat = rng.uniform(low, high, 300), rng.uniform(5, 40, 300)
        away = np.abs((lon + 180) % 360 - 180)
        read = ground.relief(_vectors(lon, lat), spacing_km * 1e3)
        inland = away < 180 - np.degrees(2 * spacing_km * 1e3 / EARTH_RADIUS_M)
        assert np.allclose(read[inland], (20 * lat + 10 * away)[inland], atol=12)
        assert np.allclose(read, 20 * lat + 10 * away, atol=30)


def test_ground_outside_the_raster_is_flat(ground: EarthGroundRaster) -> None:
    lon, lat = np.array([10.0, 11, 12]), np.array([-60.0, -61, -62])
    assert np.array_equal(ground.relief(_vectors(lon, lat), 5e3), np.zeros(3))


def test_a_missing_or_foreign_raster_is_refused(
    ground: EarthGroundRaster, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(relief_library, "GROUND", tmp_path / "none.tif")
    with pytest.raises(FileNotFoundError, match="how to make it"):
        relief_library.earth_levels()
    monkeypatch.setattr(relief_library, "GROUND", ground.path)
    with pytest.raises(ValueError, match="not made with the relief library"):
        relief_library.earth_levels()
