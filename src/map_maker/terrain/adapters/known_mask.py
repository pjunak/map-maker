"""The land a party knows, as a history's player export writes it (``map/known.npz``,
``schemas/history/player-v1.schema.json``), and the ``unknown`` overlay that blanks the
rest (ADR-0166).

The file holds ``planet.known``, one byte per cell of the cubed sphere at one level
(6 x 2^level x 2^level; 1 known on the planet map), and areas as ``area.lon``,
``area.lat``, ``area.km`` and ``area.map`` (terrain's map level: 1 region, 2 province,
3 local). The **known level** at a position is the highest of 0 where its planet cell is
1 and the level of every area whose disc holds it; -1 where neither applies. The planet
map draws where it is 0 or more; a regional window of level L where it is L or more.
In the version of a campaign ``planet.told`` holds the cells known by what the party was
told or saw, which count alike, and ``area.told`` is 1 for the maps it saw.
Terrain reads the file without importing history.
"""

from dataclasses import dataclass
from math import pi
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray
from PIL import Image

from map_maker.terrain.adapters.archives import ArchiveError, decode_archive
from map_maker.terrain.adapters.overlay_draw import PAPER
from map_maker.terrain.pipeline.planet_grid import face_angles

type F64 = NDArray[np.float64]
type I8 = NDArray[np.int8]
type B = NDArray[np.bool_]

KNOWN_FILE = "map/known.npz"
UNKNOWN_GREY = (176, 176, 172)  # the unknown overlay's fill on every theme but parchment
PAPER_THEMES = frozenset({"parchment"})  # themes whose unknown land is blank paper


@dataclass(frozen=True, eq=False)
class KnownMask:
    """The known cells of the planet map and the areas known in finer detail."""

    planet: NDArray[np.uint8]
    areas: F64

    def __post_init__(self) -> None:
        shape = self.planet.shape
        if len(shape) != 3 or shape[0] != 6 or shape[1] != shape[2] or shape[1] < 1 \
                or shape[1] & (shape[1] - 1):
            raise ValueError("Known cells are 6 faces of 2^level by 2^level.")
        if self.areas.ndim != 2 or self.areas.shape[1] != 4:
            raise ValueError("Known areas are rows of longitude, latitude, km and map level.")

    @property
    def level(self) -> int:
        return int(self.planet.shape[1]).bit_length() - 1


def read_mask(path: Path) -> KnownMask:
    """The known land of a player export (its folder) or of its ``known.npz``."""
    file = path / KNOWN_FILE if path.is_dir() else path
    try:
        data = file.read_bytes()
    except OSError as error:
        raise ValueError(f"{file} is not the known land of a player export ({error}).") \
            from None
    return decode_mask(data, str(file))


def decode_mask(data: bytes, where: str) -> KnownMask:
    """The known land in the bytes of a ``known.npz``; ``where`` names them in errors."""
    try:
        tables = decode_archive(data, where)
        planet = np.asarray(tables["planet"]["known"], dtype=np.uint8)
        if "told" in tables["planet"]:
            planet = np.maximum(planet, np.asarray(tables["planet"]["told"], dtype=np.uint8))
        area = tables.get("area", {})
        columns: list[NDArray[Any]] = [np.asarray(area.get(name, np.zeros(0)), dtype=np.float64)
                                       for name in ("lon", "lat", "km", "map")]
        return KnownMask(planet, np.stack(columns, axis=1).reshape(-1, 4))
    except (ArchiveError, KeyError, ValueError) as error:
        raise ValueError(f"{where} is not the known land of a player export ({error}).") \
            from None


def _unit(lon: F64, lat: F64) -> F64:
    phi, lam = np.radians(lat), np.radians(lon)
    return np.stack((np.cos(phi) * np.cos(lam), np.cos(phi) * np.sin(lam), np.sin(phi)), axis=-1)


def known_level(mask: KnownMask, lon: F64, lat: F64, radius_km: float) -> I8:
    """The known level at each position (degrees): -1 unknown, 0 the planet map, or the
    map level of the finest area that holds it."""
    if not radius_km > 0:
        raise ValueError("A planet's radius must be positive.")
    lon = np.asarray(lon, dtype=np.float64)
    shape = lon.shape
    lat = np.asarray(lat, dtype=np.float64).ravel()
    placed = np.isfinite(lon.ravel()) & np.isfinite(lat)  # a view's pixels off the planet
    found = np.full(placed.shape, -1, dtype=np.int8)
    xyz = _unit(lon.ravel()[placed], lat[placed])
    face, a, b = face_angles(xyz)
    edge = 2**mask.level
    width = pi / 2 / edge
    i = np.clip(np.floor((a + pi / 4) / width), 0, edge - 1).astype(np.int64)
    j = np.clip(np.floor((b + pi / 4) / width), 0, edge - 1).astype(np.int64)
    known = np.where(mask.planet[face, i, j] == 1, 0, -1).astype(np.int8)
    for area_lon, area_lat, km, level in mask.areas.tolist():
        centre = _unit(np.array([area_lon]), np.array([area_lat]))[0]
        inside = xyz @ centre >= np.cos(km / radius_km)
        known = np.where(inside, np.maximum(known, int(level)), known).astype(np.int8)
    found[placed] = known
    return found.reshape(shape)


def unknown_fill(theme: str) -> tuple[int, int, int]:
    """What the unknown overlay paints: blank paper on the parchment theme, flat grey on
    the others."""
    return PAPER if theme in PAPER_THEMES else UNKNOWN_GREY


def paint_unknown(image: Image.Image, unknown: B, theme: str) -> Image.Image:
    """``image`` with the unknown overlay's fill where ``unknown`` (one value per pixel,
    rows first)."""
    mode = "RGBA" if image.mode == "RGBA" else "RGB"
    pixels = np.array(image.convert(mode))
    if unknown.shape != pixels.shape[:2]:
        raise ValueError("The unknown land needs one value per pixel of the image.")
    pixels[unknown, :3] = unknown_fill(theme)
    if mode == "RGBA":
        pixels[unknown, 3] = 255
    return Image.fromarray(pixels, mode)
