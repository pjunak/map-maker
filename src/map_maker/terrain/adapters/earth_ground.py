# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Earth's relief at regional spacings, for the levels of stitched planets (ADR-0194).

One raster of longitude and latitude holds Earth's land relief less the base of the
patches a planet is stitched from, at 30 arc seconds within those patches, with means
over 2, 4 and 8 cells as overviews.
"""

from dataclasses import dataclass
from math import pi
from pathlib import Path

import numpy as np
import rasterio
from numpy.typing import NDArray
from rasterio.windows import Window
from scipy.ndimage import map_coordinates

type F64 = NDArray[np.float64]

EARTH_RADIUS_M = 6371e3
# A mesh node stands for the ground around it: a Gaussian of this many spacings,
# taken at the point itself and at six about it.
SMOOTHING = 0.35
CELLS_PER_SPACING = 2.0  # the raster's cells are at most this fraction of a spacing


@dataclass(frozen=True)
class EarthGroundRaster:
    """``planet_stitch_levels.EarthGround`` read from the raster at ``path``."""

    path: Path

    def library_sha256(self) -> str | None:
        """The library of patches the raster was made with (``planet_stitch``)."""
        with rasterio.open(self.path) as source:
            return source.tags().get("library")

    def relief(self, points: F64, spacing_m: float) -> F64:
        around = _around(points, SMOOTHING * spacing_m / EARTH_RADIUS_M)
        with rasterio.open(self.path) as full:
            cell_m = abs(full.transform.e) * pi / 180 * EARTH_RADIUS_M
            coarser = [n for n in full.overviews(1) if n * cell_m * CELLS_PER_SPACING <= spacing_m]
            if not coarser:
                return _mean(full, around)
        with rasterio.open(self.path, overview_level=len(coarser) - 1) as means:
            return _mean(means, around)


def _mean(source: rasterio.DatasetReader, around: list[F64]) -> F64:
    weight = (0.25, *(0.125,) * 6)
    return sum(
        (share * _read(source, at) for share, at in zip(weight, around, strict=True)),
        np.zeros(len(around[0])),
    )


def _around(points: F64, sigma: float) -> list[F64]:
    """The points, and six each at the distance that gives them all a spread of ``sigma``."""
    pole = np.where(np.abs(points[:, 2:]) > 0.9, [[1.0, 0.0, 0.0]], [[0.0, 0.0, 1.0]])
    east = np.cross(pole, points)
    east /= np.linalg.norm(east, axis=1, keepdims=True)
    north = np.cross(points, east)
    # A ring holding three quarters of the weight spreads by r^2 * 3/8 to each side.
    r = sigma * (8 / 3) ** 0.5
    ring = [
        points + r * (np.cos(a) * east + np.sin(a) * north)
        for a in np.arange(6) * pi / 3
    ]
    return [points, *(p / np.linalg.norm(p, axis=1, keepdims=True) for p in ring)]


def _read(source: rasterio.DatasetReader, points: F64) -> F64:
    """Bilinear heights at unit vectors; 0 north and south of the raster."""
    at = source.transform
    middle = np.degrees(np.arctan2(points[:, 1].mean(), points[:, 0].mean()))
    lon = np.degrees(np.arctan2(points[:, 1], points[:, 0]))
    lon = middle + (lon - middle + 180) % 360 - 180  # without a jump at the date line
    column = (lon - at.c) / at.a
    row = (np.degrees(np.arcsin(np.clip(points[:, 2], -1, 1))) - at.f) / at.e
    left, top = int(np.floor(column.min())) - 1, int(np.floor(row.min())) - 1
    shape = int(np.ceil(row.max())) + 1 - top, int(np.ceil(column.max())) + 1 - left
    cells = np.zeros(shape)
    first, last = max(top, 0), min(top + shape[0], source.height)
    for start in (-source.width, 0, source.width):  # the raster goes round the Earth
        west, east = max(left, start), min(left + shape[1], start + source.width)
        if first < last and west < east:
            cells[first - top : last - top, west - left : east - left] = source.read(
                1, window=Window.from_slices((first, last), (west - start, east - start))
            )
    return np.asarray(map_coordinates(
        cells, [row - top - 0.5, column - left - 0.5], order=1, mode="nearest"
    ))
