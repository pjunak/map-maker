# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Inspectable geology coverage colours; source/context images remain independent."""

from collections.abc import Iterable, Sequence

import numpy as np
from numpy.typing import NDArray
from PIL import Image, ImageChops, ImageDraw
from shapely.geometry import Polygon
from shapely.geometry.base import BaseGeometry

from map_maker.terrain.adapters.viewport import MapViewport
from map_maker.terrain.adapters.world_render import OCEAN
from map_maker.terrain.domain.sea_floor import SeaSetting
from map_maker.terrain.domain.world import WorldFrame
from map_maker.terrain.domain.world_geology import GeologicalSetting
from map_maker.terrain.pipeline.world import WorldMap
from map_maker.terrain.pipeline.world_geology import OCEAN_DEFAULT_ID, GeologyCoverage, SeaRegion

SETTING_COLOURS: dict[GeologicalSetting, str] = {
    "unspecified": "#87999b",
    "stable-interior": "#84bd9b",
    "active-belt": "#dc986c",
    "rift": "#c78cbf",
    "volcanic": "#dcce78",
    "sedimentary-basin": "#86b3d3",
}
# Water a province's sea part governs: muted blues, drawn striped so they never read
# as land coverage.
SEA_COLOURS: dict[SeaSetting, str] = {
    "automatic": "#50707a",
    "shelf-sea": "#5fa7a3",
    "marginal-basin": "#3f6f99",
    "ocean-plateau": "#6c7fb0",
    "deep-basin": "#28406e",
}
SEA_STRIPE = "#0b1d22"
SEA_STRIPE_PX = 6
# Preview depths (m below sea level) and their colours: shelves light, deep floors dark.
PREVIEW_DEPTH_STOPS: tuple[tuple[float, tuple[int, int, int]], ...] = (
    (0.0, (196, 232, 230)),
    (140.0, (150, 212, 214)),
    (500.0, (104, 176, 200)),
    (2000.0, (62, 128, 178)),
    (4000.0, (34, 78, 138)),
    (6000.0, (14, 34, 80)),
)
PREVIEW_LAND = (126, 126, 112)
PREVIEW_COAST = (24, 40, 44)
MAX_PIXELS = 16_777_216


def _check_size(size: tuple[int, int]) -> None:
    if size[0] <= 0 or size[1] <= 0 or size[0] * size[1] > MAX_PIXELS:
        raise ValueError("Geology preview must contain 1-16,777,216 pixels.")


def _polygons(geometry: BaseGeometry) -> list[Polygon]:
    if isinstance(geometry, Polygon):
        return [] if geometry.is_empty else [geometry]
    return [p for part in getattr(geometry, "geoms", ()) for p in _polygons(part)]


def _paint(
    image: Image.Image,
    rings: Sequence[Sequence[tuple[float, float]]],
    colour: str,
    stripes: Image.Image | None = None,
) -> None:
    """Fill the polygon of ``rings`` (exterior first) with ``colour``, optionally striped."""
    width, height = image.size
    x0 = max(0, int(min(x for x, _ in rings[0])))
    y0 = max(0, int(min(y for _, y in rings[0])))
    x1 = min(width, int(max(x for x, _ in rings[0])) + 2)
    y1 = min(height, int(max(y for _, y in rings[0])) + 2)
    if x1 <= x0 or y1 <= y0:
        return
    with Image.new("L", (x1 - x0, y1 - y0)) as mask:
        painter = ImageDraw.Draw(mask)
        for i, ring in enumerate(rings):
            painter.polygon([(x - x0, y - y0) for x, y in ring], fill=255 if i == 0 else 0)
        image.paste(colour, (x0, y0, x1, y1), mask)
        if stripes is not None:
            with stripes.crop((x0, y0, x1, y1)) as cut, ImageChops.multiply(mask, cut) as lines:
                image.paste(SEA_STRIPE, (x0, y0, x1, y1), lines)


def _stripes(size: tuple[int, int]) -> Image.Image:
    """A mask of thin diagonal lines over the whole image."""
    width, height = size
    y, x = np.mgrid[0:height, 0:width]
    return Image.fromarray(np.where((x + y) % SEA_STRIPE_PX == 0, 255, 0).astype(np.uint8))


def render_geology(
    coverage: GeologyCoverage,
    viewport: MapViewport,
    size: tuple[int, int],
    seas: Sequence[SeaRegion] = (),
) -> Image.Image:
    """Land coverage by setting, and the water of each sea part striped by its setting.

    ``seas`` are resolved sea regions; the ocean default's is not drawn (it is the
    unpainted water).
    """
    _check_size(size)
    frame = coverage.recipe.world.frame
    left, top, right, bottom = viewport.rect(size, (frame.width, frame.height))
    sx, sy = (right - left) / frame.width, (bottom - top) / frame.height

    def ring(points: Iterable[Sequence[float]]) -> list[tuple[float, float]]:
        return [(left + (p[0] - frame.bounds[0]) * sx, top + (p[1] - frame.bounds[1]) * sy)
                for p in points]

    image = Image.new("RGB", size, OCEAN)
    try:
        for region in coverage.regions:
            for component in region.components:
                _paint(image, [ring(r) for r in (component.exterior, *component.holes)],
                       SETTING_COLOURS[region.profile.setting])
        parts = [s for s in seas if s.id != OCEAN_DEFAULT_ID]
        if parts:
            with _stripes(size) as stripes:
                for sea in parts:
                    for polygon in _polygons(sea.geometry):
                        rings = [ring(polygon.exterior.coords),
                                 *(ring(hole.coords) for hole in polygon.interiors)]
                        _paint(image, rings, SEA_COLOURS[sea.profile.setting], stripes)
        return image
    except BaseException:
        image.close()
        raise


def sea_floor_image(depth_m: NDArray[np.float64]) -> Image.Image:
    """Colours of a preview depth raster (m below sea level; NaN is land)."""
    land = np.isnan(depth_m)
    depth = np.nan_to_num(depth_m, nan=0.0)
    xs = np.array([d for d, _ in PREVIEW_DEPTH_STOPS])
    rgb = np.stack(
        [np.interp(depth, xs, [c[k] for _, c in PREVIEW_DEPTH_STOPS]) for k in range(3)], axis=-1
    )
    rgb[land] = PREVIEW_LAND
    return Image.fromarray(np.rint(rgb).astype(np.uint8))


def render_sea_floor(
    image: Image.Image,
    world: WorldMap,
    viewport: MapViewport,
    size: tuple[int, int],
) -> Image.Image:
    """A ``sea_floor_image`` over the world frame in ``viewport``, with the drawn coasts."""
    _check_size(size)
    frame: WorldFrame = world.project.frame
    left, top, right, bottom = viewport.rect(size, (frame.width, frame.height))
    sx, sy = image.width / (right - left), image.height / (bottom - top)
    view = image.transform(
        size, Image.Transform.AFFINE, (sx, 0, -left * sx, 0, sy, -top * sy),
        resample=Image.Resampling.BILINEAR, fillcolor=OCEAN,
    )
    painter = ImageDraw.Draw(view)
    fx, fy = (right - left) / frame.width, (bottom - top) / frame.height
    for feature in world.land:
        for component in feature.components:
            for ring in (component.exterior, *component.holes):
                painter.line(
                    [(left + (x - frame.bounds[0]) * fx, top + (y - frame.bounds[1]) * fy)
                     for x, y in ring],
                    fill=PREVIEW_COAST, width=1,
                )
    return view
