"""Map projections of world-frame (equirectangular) map images.

Every map theme is rendered once on the world frame; flat, globe and polar views
resample that image. ``MapTexture`` prepares an image once (latitude prefilter
and mip levels) and ``render`` draws any view of it at any size with compiled
kernels (``pipeline.sphere_views``), fast enough to turn a globe interactively.
Projections are pure functions of the image and the view, so the same build and
view always give the same picture. ``DrapeTextures`` prepares regional images
(``Drape``) that ``render`` shows over the world image where a view is zoomed in
on them.

The screen functions (``screen_lonlat``, ``lonlat_screen``, ``lonlat_screen_many``,
``grab``, ``zoomed``) use the same geometry analytically, so hover read-outs,
overlays and dragging agree with the drawn pixels. A globe zooms to
``MAX_GLOBE_ZOOM`` over the world map and further into drapes, until their own
texels fill the screen's pixels.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, replace
from math import acos, asin, atan2, cos, degrees, hypot, isfinite, pi, radians, sin, sqrt

import numpy as np
from numpy.typing import NDArray
from PIL import Image

from map_maker.terrain.pipeline.sphere_views import (
    DETAIL_FULL,
    DRAPE_FADE,
    FRAME_COLUMNS,
    fill_beyond_disc,
    globe_points,
    latitude_prefilter,
    polar_points,
    sample_view,
)

type F64 = NDArray[np.float64]
type Size = tuple[int, int]
type Point = tuple[float, float]

PROJECTIONS = ("equirectangular", "globe", "north-polar", "south-polar")
PROJECTION_LABELS = {
    "equirectangular": "Flat world",
    "globe": "Globe",
    "north-polar": "North polar",
    "south-polar": "South polar",
}
SPACE: tuple[int, int, int] = (10, 14, 24)
HALO: tuple[int, int, int] = (110, 160, 230)
GRATICULE: tuple[int, int, int] = (235, 235, 225)
GRATICULE_STEP_DEG = 30.0
GLOBE_DISC = 0.96  # globe diameter at zoom 1 as a fraction of the view, leaving room for the halo
MAX_GLOBE_ZOOM = 16.0  # over the world map alone; drapes let ``zoomed`` go further
SMALLEST_LEVEL_ROWS = 4


@dataclass(frozen=True, slots=True)
class MapProjection:
    """A view of the world.

    ``lon_deg``/``lat_deg`` centre a globe or a flat world, with north up. A
    globe's ``zoom`` enlarges it beyond the whole disc (1). Polar views show the
    pole out to ``limit_deg`` of latitude (0 = the equator), with ``lon_deg`` at
    the bottom of a north-polar view and at the top of a south-polar one, east
    to the right as is usual. How far a globe may zoom depends on what it shows,
    so ``zoomed`` limits it, not the projection; views of the world map alone
    stop at ``MAX_GLOBE_ZOOM``.
    """

    kind: str = "equirectangular"
    lon_deg: float = 0.0
    lat_deg: float = 0.0
    limit_deg: float = 0.0
    zoom: float = 1.0

    def __post_init__(self) -> None:
        if self.kind not in PROJECTIONS:
            raise ValueError(f"Unknown projection {self.kind!r}; use one of {PROJECTIONS}.")
        if not (np.isfinite(self.lon_deg) and -90 <= self.lat_deg <= 90):
            raise ValueError("The view centre must be a finite longitude and a latitude in ±90°.")
        if not -60 <= self.limit_deg <= 80:
            raise ValueError("Polar views reach a latitude between -60° and 80°.")
        if not (isfinite(self.zoom) and self.zoom >= 1) or (
            self.kind != "globe" and self.zoom != 1
        ):
            raise ValueError("Only a globe zooms, by a finite factor from 1 (the whole globe).")

    @property
    def polar_sign(self) -> float:
        return 1.0 if self.kind == "north-polar" else -1.0

    @property
    def polar_span_deg(self) -> float:
        """Angle from the pole to the edge of a polar view."""
        return 90.0 - self.polar_sign * self.limit_deg


@dataclass(frozen=True, slots=True, eq=False)
class MapTexture:
    """A world-frame image prepared for views: filtered for latitude and mip-mapped.

    ``data`` packs every level (RGB rows, largest first); level ``i`` starts at
    ``offsets[i]``. ``west_deg`` is the longitude of the image's left edge.
    """

    data: NDArray[np.uint8]
    offsets: NDArray[np.int64]
    widths: NDArray[np.int64]
    heights: NDArray[np.int64]
    west_deg: float

    @staticmethod
    def from_image(image: Image.Image, central_meridian_deg: float = 0.0) -> MapTexture:
        rgb = np.ascontiguousarray(np.asarray(image.convert("RGB"), dtype=np.uint8))
        level = Image.fromarray(latitude_prefilter(rgb))
        levels = [level]
        while level.height > SMALLEST_LEVEL_ROWS:
            level = level.reduce(2)
            levels.append(level)
        arrays = [np.asarray(level, dtype=np.uint8).ravel() for level in levels]
        offsets = np.cumsum([0, *(array.size for array in arrays[:-1])], dtype=np.int64)
        return MapTexture(
            np.concatenate(arrays), offsets,
            np.array([level.width for level in levels], dtype=np.int64),
            np.array([level.height for level in levels], dtype=np.int64),
            central_meridian_deg - 180.0,
        )


@dataclass(frozen=True, slots=True, eq=False)
class Drape:
    """A regional map to show over the world map.

    ``image`` is a square azimuthal equidistant view about ``centre`` (longitude
    and latitude in degrees), north up, its sides ``angle_rad`` of arc from the
    centre (window radius over planet radius). Only its inscribed disc is shown.
    """

    image: Image.Image
    centre: tuple[float, float]
    angle_rad: float

    def __post_init__(self) -> None:
        if self.image.width != self.image.height or self.image.width < 2:
            raise ValueError("A drape needs a square image at least two pixels wide.")
        lon, lat = self.centre
        if not (isfinite(lon) and -90 <= lat <= 90):
            raise ValueError("A drape's centre must be a finite longitude and a latitude in ±90°.")
        if not 0 < self.angle_rad < pi:
            raise ValueError("A drape must reach between 0 and 180° from its centre.")

    def interior_position(self, lon: float, lat: float) -> Point | None:
        """Window coordinates inside the opaque disc, using the renderer's axes."""
        east, north, centre = _axes(*self.centre)
        point = _unit(lon, lat)
        x, y = float(point @ east), float(point @ north)
        length = hypot(x, y)
        angle = atan2(length, float(point @ centre))
        if angle > (1 - DRAPE_FADE) * self.angle_rad:
            return None
        if length == 0:
            return 0.5, 0.5
        scale = angle / (2 * self.angle_rad * length)
        return 0.5 + x * scale, 0.5 - y * scale

    def key(self) -> tuple[int, tuple[float, float], float]:
        """Identifies the drape for caching: its image object and its geometry."""
        return id(self.image), self.centre, self.angle_rad


@dataclass(frozen=True, slots=True, eq=False)
class DrapeTextures:
    """Drapes prepared for views, in the order they lie on the map (last on top).

    Each image has its corners filled from inside its disc and is mip-mapped;
    ``data`` packs every level of every drape. Drape ``k`` has ``levels[k, 1]``
    levels from index ``levels[k, 0]`` of ``offsets`` and ``sizes``, and its
    geometry in row ``k`` of ``frames`` (``sphere_views.FRAME_COLUMNS``).
    """

    data: NDArray[np.uint8]
    offsets: NDArray[np.int64]
    sizes: NDArray[np.int64]
    levels: NDArray[np.int64]
    frames: F64

    @staticmethod
    def from_drapes(drapes: Sequence[Drape]) -> DrapeTextures:
        arrays: list[NDArray[np.uint8]] = []
        sizes: list[int] = []
        levels: list[tuple[int, int]] = []
        frames: list[list[float]] = []
        for drape in drapes:
            rgb = np.ascontiguousarray(np.asarray(drape.image.convert("RGB"), dtype=np.uint8))
            level = Image.fromarray(fill_beyond_disc(rgb))
            first = len(sizes)
            while True:
                arrays.append(np.asarray(level, dtype=np.uint8).ravel())
                sizes.append(level.width)
                if level.width <= SMALLEST_LEVEL_ROWS:
                    break
                level = level.reduce(2)
            levels.append((first, len(sizes) - first))
            east, north, centre = _axes(*drape.centre)
            frames.append([*centre, *east, *north, drape.angle_rad, cos(drape.angle_rad),
                           *_box(drape)])
        offsets = np.cumsum([0, *(array.size for array in arrays[:-1])], dtype=np.int64)
        return DrapeTextures(
            np.concatenate(arrays) if arrays else np.zeros(0, dtype=np.uint8),
            offsets[: len(sizes)],
            np.array(sizes, dtype=np.int64),
            np.array(levels, dtype=np.int64).reshape(-1, 2),
            np.array(frames, dtype=np.float64).reshape(-1, FRAME_COLUMNS),
        )


NO_DRAPES = DrapeTextures.from_drapes(())


def _box(drape: Drape) -> tuple[float, float, float, float]:
    """Latitude range, central longitude and longitude half-width around a drape's circle.

    A small circle of radius ``a`` about latitude ``φ`` spans ``asin(sin a / cos φ)``
    of longitude either side of its centre unless it reaches a pole. The box is
    widened slightly so rounding never cuts the circle.
    """
    lon, lat = drape.centre
    reach = degrees(drape.angle_rad)
    margin = 1e-6
    half = 180.0
    if abs(lat) + reach < 90.0:
        half = degrees(asin(min(1.0, sin(drape.angle_rad) / cos(radians(lat))))) + margin
    return lat - reach - margin, lat + reach + margin, lon, half


def view_radius(projection: MapProjection, size: Size) -> float:
    """Pixels from the centre of a globe or polar view to its rim."""
    short = float(min(size))
    if projection.kind == "globe":
        return GLOBE_DISC / 2 * short * projection.zoom
    return short / 2


def drape_zoom(drape: Drape, size: Size) -> float:
    """Globe zoom at which one of the drape's texels spans a pixel at the view's centre.

    There a pixel spans ``1 / view_radius`` radians of arc and a texel
    ``2 angle / width``; the orthographic globe is true to scale at its centre.
    """
    return drape.image.width / (GLOBE_DISC * min(size) * drape.angle_rad)


def zoom_limit(size: Size, lonlat: Point | None, drapes: Sequence[Drape]) -> float:
    """How far a globe may zoom in towards ``lonlat`` (degrees).

    ``MAX_GLOBE_ZOOM`` over the world map; where drapes cover the point, until
    the finest of them shows a texel per pixel (``drape_zoom``).
    """
    limit = MAX_GLOBE_ZOOM
    if lonlat is not None:
        lam, phi = radians(lonlat[0]), radians(lonlat[1])
        for drape in drapes:
            lon, lat = drape.centre
            if _angle(lam, phi, radians(lon), radians(lat)) < drape.angle_rad:
                limit = max(limit, drape_zoom(drape, size))
    return limit


def drapes_in_full(projection: MapProjection, size: Size, map_width: int) -> bool:
    """Whether drapes over a map ``map_width`` pixels wide show in full at the view's centre.

    The centre is where a globe or polar view is finest. Drapes replace the map
    entirely where a pixel spans at most half of its texels.
    """
    if projection.kind == "equirectangular":
        pixel = 2 * pi / size[0]
    else:
        reach = 1.0 if projection.kind == "globe" else radians(projection.polar_span_deg)
        pixel = reach / view_radius(projection, size)
    return pixel <= DETAIL_FULL * 2 * pi / map_width


def drapes_in_full_at(
    projection: MapProjection, size: Size, map_width: int, lon: float, lat: float,
) -> bool:
    """Check the local pixel footprint too, since the globe foreshortens at its rim."""
    if not drapes_in_full(projection, size, map_width):
        return False
    pixel = lonlat_screen(projection, size, lon, lat)
    if pixel is None:
        return False
    x, y = pixel
    # Match sample_view's larger of the two one-pixel steps, in degrees of arc.
    limit = DETAIL_FULL * 360 / map_width
    for dx, dy in ((1, 0), (0, 1)):
        other = screen_lonlat(projection, size, x + dx, y + dy)
        if other is None:
            other = screen_lonlat(projection, size, x - dx, y - dy)
        if other is None:
            return False
        if hypot(_wrap(other[0] - lon) * cos(radians(lat)), other[1] - lat) > limit:
            return False
    return True


def render(
    texture: MapTexture,
    projection: MapProjection,
    size: Size,
    *,
    graticule: bool = False,
    drapes: DrapeTextures = NO_DRAPES,
) -> Image.Image:
    """``texture`` drawn in ``projection`` on a view of ``size`` (width, height) pixels.

    ``drapes`` show inside their circles wherever a pixel is finer than a
    texel of ``texture``, fading into it at their rims.
    """
    width, height = size
    lon, lat, cover, light, glow = _view_points(projection, size)
    out = np.empty((height, width, 3), dtype=np.uint8)
    colours = np.array((SPACE, HALO, GRATICULE), dtype=np.float64)
    sample_view(lon, lat, cover, light, glow, texture.data, texture.offsets, texture.widths,
                texture.heights, texture.west_deg, drapes.data, drapes.offsets, drapes.sizes,
                drapes.levels, drapes.frames, GRATICULE_STEP_DEG if graticule else 0.0,
                colours, out)
    return Image.fromarray(out)


def _view_points(projection: MapProjection, size: Size
                 ) -> tuple[F64, F64, NDArray[np.float32], NDArray[np.float32],
                            NDArray[np.float32]]:
    """Longitude, latitude, cover (0 off the map), light and glow of every pixel."""
    width, height = size
    if width < 1 or height < 1:
        raise ValueError("Views need at least one pixel.")
    lon = np.empty((height, width))
    lat = np.empty((height, width))
    cover = np.ones((height, width), dtype=np.float32)
    light = np.ones((height, width), dtype=np.float32)
    glow = np.zeros((height, width), dtype=np.float32)
    if projection.kind == "globe":
        globe_points(width, height, view_radius(projection, size), _basis(projection),
                     lon, lat, cover, light, glow)
    elif projection.kind != "equirectangular":
        polar_points(width, height, view_radius(projection, size), projection.polar_sign,
                     projection.lon_deg, projection.polar_span_deg, lon, lat, cover, light, glow)
    else:
        lon[:] = projection.lon_deg + (np.arange(width) + 0.5) / width * 360 - 180
        lat[:] = (90 - (np.arange(height) + 0.5) / height * 180)[:, None]
    return lon, lat, cover, light, glow


def view_lonlat(projection: MapProjection, size: Size) -> tuple[F64, F64, NDArray[np.bool_]]:
    """The longitude and latitude (degrees) of every pixel of a view of ``size`` and
    whether the pixel shows the planet, as ``render`` draws it."""
    lon, lat, cover, _, _ = _view_points(projection, size)
    return lon, lat, cover > 0


def reproject(
    image: Image.Image,
    projection: MapProjection,
    size: int,
    *,
    central_meridian_deg: float = 0.0,
    graticule: bool = False,
) -> Image.Image:
    """A world-frame image shown in ``projection``; ``size`` is the output height.

    Globe and polar views are square; a flat world is twice as wide as high.
    """
    if size < 16:
        raise ValueError("Views need at least 16 pixels.")
    width = 2 * size if projection.kind == "equirectangular" else size
    texture = MapTexture.from_image(image, central_meridian_deg)
    return render(texture, projection, (width, size), graticule=graticule)


def screen_lonlat(projection: MapProjection, size: Size, x: float, y: float) -> Point | None:
    """Longitude and latitude (degrees) at view position (x, y), or None off the map.

    Positions are in pixels from the view's top-left corner; pixel centres are
    at half-pixel positions.
    """
    width, height = size
    if projection.kind == "equirectangular":
        if not (0 <= x <= width and 0 <= y <= height):
            return None
        return _wrap(projection.lon_deg + x / width * 360 - 180), 90 - y / height * 180
    radius = view_radius(projection, size)
    sx, sy = (x - width / 2) / radius, (height / 2 - y) / radius
    rho = hypot(sx, sy)
    if rho > 1:
        return None
    if projection.kind == "globe":
        sz = sqrt(max(0.0, 1 - rho * rho))
        right, up, toward = _basis(projection)
        vector = sx * right + sy * up + sz * toward
        return (_wrap(degrees(atan2(vector[1], vector[0]))),
                degrees(asin(max(-1.0, min(1.0, float(vector[2]))))))
    sign = projection.polar_sign
    lat = sign * (90 - rho * projection.polar_span_deg)
    return _wrap(projection.lon_deg + degrees(atan2(sx, -sign * sy))), lat


def lonlat_screen(projection: MapProjection, size: Size, lon: float, lat: float) -> Point | None:
    """View position of a longitude and latitude, or None where the view hides it."""
    width, height = size
    if projection.kind == "equirectangular":
        return ((lon - projection.lon_deg + 180) % 360 / 360 * width,
                (90 - lat) / 180 * height)
    radius = view_radius(projection, size)
    if projection.kind == "globe":
        right, up, toward = _basis(projection)
        point = _unit(lon, lat)
        if float(point @ toward) < 0:
            return None
        return width / 2 + float(point @ right) * radius, height / 2 - float(point @ up) * radius
    sign = projection.polar_sign
    rho = (90 - sign * lat) / projection.polar_span_deg
    if rho > 1:
        return None
    theta = radians(lon - projection.lon_deg)
    return width / 2 + rho * sin(theta) * radius, height / 2 + sign * rho * cos(theta) * radius


def lonlat_screen_many(
    projection: MapProjection, size: Size, lon: F64, lat: F64
) -> tuple[F64, F64, NDArray[np.bool_]]:
    """``lonlat_screen`` for arrays of longitudes and latitudes (degrees).

    Returns the view positions and whether the view shows each point; hidden
    points (the far side of a globe, beyond a polar view's rim) have positions
    too, which callers ignore.
    """
    width, height = size
    lon = np.asarray(lon, dtype=np.float64)
    lat = np.asarray(lat, dtype=np.float64)
    if projection.kind == "equirectangular":
        x = (lon - projection.lon_deg + 180) % 360 / 360 * width
        return x, (90 - lat) / 180 * height, np.ones(lon.shape, dtype=bool)
    radius = view_radius(projection, size)
    if projection.kind == "globe":
        right, up, toward = _basis(projection)
        lam, phi = np.radians(lon), np.radians(lat)
        point = np.stack((np.cos(phi) * np.cos(lam), np.cos(phi) * np.sin(lam), np.sin(phi)),
                         axis=-1)
        return (width / 2 + (point @ right) * radius, height / 2 - (point @ up) * radius,
                point @ toward >= 0)
    sign = projection.polar_sign
    rho = (90 - sign * lat) / projection.polar_span_deg
    theta = np.radians(lon - projection.lon_deg)
    x = width / 2 + rho * np.sin(theta) * radius
    return x, height / 2 + sign * rho * np.cos(theta) * radius, rho <= 1


def view_scale(projection: MapProjection, size: Size) -> float:
    """Pixels per radian of arc at the view's centre (along the meridian of a flat world)."""
    if projection.kind == "equirectangular":
        return size[1] / pi
    reach = 1.0 if projection.kind == "globe" else radians(projection.polar_span_deg)
    return view_radius(projection, size) / reach


def grab(
    projection: MapProjection, size: Size, lonlat: Point, x: float, y: float
) -> MapProjection | None:
    """The view that puts ``lonlat`` under view position (x, y), north up, same zoom.

    Dragging uses it so the ground under the cursor follows the cursor. A globe
    turns about its centre (the nearest of the up to four solutions); a polar
    view turns about the pole. None where no such view exists, such as a pole
    dragged sideways on a north-up globe.
    """
    width, height = size
    if projection.kind == "equirectangular":
        return None
    radius = view_radius(projection, size)
    sx, sy = (x - width / 2) / radius, (height / 2 - y) / radius
    if hypot(sx, sy) > 1:
        return None
    lam, phi = radians(lonlat[0]), radians(lonlat[1])
    if projection.kind != "globe":
        sign = projection.polar_sign
        return replace(projection, lon_deg=_wrap(lonlat[0] - degrees(atan2(sx, -sign * sy))))
    # Screen x = cos φ sin(λ - λ0) and y = sin φ cos φ0 - cos φ cos(λ - λ0) sin φ0.
    lam0, phi0 = radians(projection.lon_deg), radians(projection.lat_deg)
    if cos(phi) < 1e-9:
        if abs(sx) > 1e-9:
            return None
        turns = [lam - lam0]
    else:
        s = sx / cos(phi)
        if abs(s) > 1:
            return None
        turns = [asin(s), pi - asin(s)]
    best: tuple[float, float, float] | None = None
    for turn in turns:
        a, b = sin(phi), cos(phi) * cos(turn)
        r = hypot(a, b)
        if r < 1e-12 or abs(sy) > r:
            continue
        offset = atan2(b, a)
        for branch in (acos(sy / r), -acos(sy / r)):
            centre_lat = (branch - offset + pi) % (2 * pi) - pi
            if abs(centre_lat) > pi / 2 + 1e-12:
                continue
            facing = cos(centre_lat) * b + sin(centre_lat) * a
            if facing < -1e-9:
                continue
            centre_lon = lam - turn
            moved = _angle(lam0, phi0, centre_lon, centre_lat)
            if best is None or moved < best[0]:
                best = (moved, centre_lon, centre_lat)
    if best is None:
        return None
    return replace(projection, lon_deg=_wrap(degrees(best[1])),
                   lat_deg=max(-90.0, min(90.0, degrees(best[2]))))


def zoomed(
    projection: MapProjection, size: Size, factor: float, x: float, y: float,
    drapes: Sequence[Drape] = (),
) -> MapProjection:
    """``projection`` zoomed in by ``factor`` (below 1 zooms out).

    A globe keeps the ground under (x, y) in place and zooms in as far as
    ``zoom_limit`` allows there, so only towards ``drapes`` beyond
    ``MAX_GLOBE_ZOOM``. A view already deeper, turned away from its drape,
    keeps its zoom until zoomed out. A polar view zooms about its pole, between
    30° and 150° from it.
    """
    if projection.kind == "globe":
        under = screen_lonlat(projection, size, x, y)
        deepest = max(projection.zoom, zoom_limit(size, under, drapes))
        zoom = max(1.0, min(deepest, projection.zoom * factor))
        target = replace(projection, zoom=zoom)
        moved = None if under is None else grab(target, size, under, x, y)
        return moved or target
    if projection.kind == "equirectangular":
        return projection
    span = min(150.0, max(30.0, projection.polar_span_deg / factor))
    return replace(projection, limit_deg=projection.polar_sign * (90.0 - span))


def _basis(projection: MapProjection) -> F64:
    """World directions of a globe view's right, up and towards-the-viewer axes."""
    return _axes(projection.lon_deg, projection.lat_deg)


def _axes(lon_deg: float, lat_deg: float) -> F64:
    """World directions of east, north and up (outwards) at a point of the sphere."""
    lam, phi = radians(lon_deg), radians(lat_deg)
    return np.array((
        (-sin(lam), cos(lam), 0.0),
        (-sin(phi) * cos(lam), -sin(phi) * sin(lam), cos(phi)),
        (cos(phi) * cos(lam), cos(phi) * sin(lam), sin(phi)),
    ))


def _unit(lon: float, lat: float) -> F64:
    lam, phi = radians(lon), radians(lat)
    return np.array((cos(phi) * cos(lam), cos(phi) * sin(lam), sin(phi)))


def _angle(lon_a: float, lat_a: float, lon_b: float, lat_b: float) -> float:
    """Great-circle angle between two points given in radians."""
    c = sin(lat_a) * sin(lat_b) + cos(lat_a) * cos(lat_b) * cos(lon_a - lon_b)
    return acos(max(-1.0, min(1.0, c)))


def _wrap(lon: float) -> float:
    return (lon + 180.0) % 360.0 - 180.0
