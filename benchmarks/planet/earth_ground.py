# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Write Earth's relief at regional spacings, for the levels of stitched planets (ADR-0194).

    python tools/heavy.py -- python -m benchmarks.planet.relief_library EARTH ETOPO OUTPUT

``ETOPO`` is ETOPO 2022 at 30 arc seconds (surface elevation, NOAA, public domain). The
raster holds its land heights less the base the library's patches are measured from, within
those patches only.
"""

from pathlib import Path
from typing import Any

import numpy as np
import rasterio
from numpy.typing import NDArray
from rasterio.enums import Resampling
from rasterio.transform import from_origin
from rasterio.windows import Window

from map_maker.terrain.pipeline.planet_mesh import SphereMesh, sample_field
from map_maker.terrain.pipeline.planet_stitch import CELL_M, HALF, ReliefLibrary, block_offsets

type F64 = NDArray[np.float64]
type F32 = NDArray[np.float32]
type B = NDArray[np.bool_]

EARTH_RADIUS_M = 6371e3
NORTH, SOUTH = 76.0, -52.0  # the latitudes the raster spans
BLOCK_CELLS = 256
MARGIN_M = 25e3  # ground kept around a patch, for reading it smoothed
BASE_STEP = 0.05  # degrees between the points the smooth base is taken at
COARSE_CELLS = 8  # raster cells to a cell of the mask of patches
OVERVIEWS = (2, 4, 8)


def grid_vectors(lon_deg: NDArray[Any], lat_deg: NDArray[Any]) -> F64:
    """Unit vectors (n, 3) of every longitude at every latitude, row by row."""
    lon, lat = np.meshgrid(np.radians(lon_deg), np.radians(lat_deg))
    xyz = np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)
    return np.stack(xyz, axis=-1).reshape(-1, 3).astype(np.float64)


def base_grid(mesh: SphereMesh, base_m: F64) -> F32:
    """The patches' base at the middles of BASE_STEP cells, from 180 W and NORTH."""
    lat = NORTH - (np.arange(round((NORTH - SOUTH) / BASE_STEP)) + 0.5) * BASE_STEP
    lon = -180 + (np.arange(round(360 / BASE_STEP)) + 0.5) * BASE_STEP
    grid = np.empty((len(lat), len(lon)), dtype=np.float32)
    for i in range(0, len(lat), 100):
        points = grid_vectors(lon, lat[i : i + 100])
        grid[i : i + 100] = sample_field(mesh, points, base_m).reshape(-1, len(lon))
    return grid


def patch_mask(library: ReliefLibrary, lon: NDArray[Any], lat: NDArray[Any]) -> B:
    """Which cells of a longitude and latitude grid lie in a patch or its margin."""
    held = np.zeros((len(lat), len(lon)), dtype=bool)
    half = HALF * CELL_M + MARGIN_M
    reach = half * 2**0.5 / EARTH_RADIUS_M
    for place, turn in zip(library.place, library.turn, strict=True):
        middle = np.arcsin(place[2])
        rows = np.flatnonzero(np.abs(np.radians(lat) - middle) < reach)
        if not len(rows):
            continue
        widest = np.cos(min(abs(middle) + reach, 1.5))
        away = np.radians(lon) - np.arctan2(place[1], place[0])
        away = np.abs((away + np.pi) % (2 * np.pi) - np.pi)
        columns = np.flatnonzero(away < 1.1 * reach / widest)
        x, y = block_offsets(place, grid_vectors(lon[columns], lat[rows]), EARTH_RADIUS_M)
        u, v = np.cos(turn) * x + np.sin(turn) * y, np.cos(turn) * y - np.sin(turn) * x
        inside = (np.abs(u) < half) & (np.abs(v) < half)
        held[np.ix_(rows, columns)] |= inside.reshape(len(rows), len(columns))
    return held


def between(grid: F32, at: NDArray[Any], axis: int) -> F32:
    """``grid`` read linearly at fractional positions along one axis."""
    low = np.clip(np.floor(at).astype(np.int64), 0, grid.shape[axis] - 2)
    share = np.clip(at - low, 0, 1).astype(np.float32)
    share = share[:, None] if axis == 0 else share
    mixed = grid.take(low, axis) * (1 - share) + grid.take(low + 1, axis) * share
    return mixed.astype(np.float32)


def write_ground(
    heights: Path, output: Path, library: ReliefLibrary, base_m: F32, library_sha256: str
) -> None:
    """The raster ``adapters/earth_ground.py`` reads, in whole metres.

    ``base_m`` is the library's ``base_grid``; the raster names the library it belongs to.
    """
    latitude = np.degrees(np.arcsin(library.place[:, 2]))
    if latitude.max() > NORTH - 4 or latitude.min() < SOUTH + 4:
        raise SystemExit("Patches reach beyond the latitudes this tool writes.")
    with rasterio.Env(GDAL_CACHEMAX=128), rasterio.open(heights) as source:
        step, width = float(source.transform.a), int(source.width)
        first = round((float(source.transform.f) - NORTH) / step)
        cells = round((NORTH - SOUTH) / step)
        held = patch_mask(
            library, -180 + (np.arange(width // COARSE_CELLS) + 0.5) * COARSE_CELLS * step,
            NORTH - (np.arange(cells // COARSE_CELLS) + 0.5) * COARSE_CELLS * step,
        )
        across = (np.arange(width) + 0.5) * step / BASE_STEP - 0.5
        with rasterio.open(
            output, "w", driver="GTiff", dtype="int16", count=1, width=width, height=cells,
            crs="EPSG:4326", transform=from_origin(-180, NORTH, step, step), tiled=True,
            blockxsize=BLOCK_CELLS, blockysize=BLOCK_CELLS, compress="ZSTD", predictor=2,
            sparse_ok=True,
        ) as target:
            target.update_tags(library=library_sha256)
            for row in range(0, cells, BLOCK_CELLS):
                rows = slice(row, row + BLOCK_CELLS)
                there = Window.from_slices((first + rows.start, first + rows.stop), (0, width))
                height = np.maximum(source.read(1, window=there), 0).astype(np.float32)
                at = (np.arange(rows.start, rows.stop) + 0.5) * step / BASE_STEP - 0.5
                relief = height - between(between(base_m, at, 0), across, 1)
                coarse = held[rows.start // COARSE_CELLS : rows.stop // COARSE_CELLS]
                relief[~coarse.repeat(COARSE_CELLS, 0).repeat(COARSE_CELLS, 1)] = 0
                target.write(
                    np.rint(relief).astype(np.int16), 1,
                    window=Window.from_slices((rows.start, rows.stop), (0, width)),
                )
    with rasterio.Env(GDAL_CACHEMAX=128), rasterio.open(output, "r+") as target:
        target.build_overviews(OVERVIEWS, Resampling.average)
