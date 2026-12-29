# pyright: reportUnknownMemberType=false
"""Draw overlays (``map_overlays``) above a map in any projection.

Areas are filled into a frame's image before it is shown: the world-frame image that
flat, globe and polar views resample, and each regional map's image, by the region
of every pixel's nearest mesh node (``mesh_regions.NodeLookup``). So a filled area
is the same in every projection and on regional maps. Lines, points and labels are
drawn on each shown frame through a ``ScreenFrame``, which maps longitude and
latitude to the frame's pixels exactly as its projection draws them.

Levels of detail: lines show from a scale (``Lines.min_scale``); points are thinned so
that no two lie within their spacing, the higher ranked kept, while ``keep`` points
(capitals) always show; labels are placed by rank and never overlap one another or a
kept point.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, field
from functools import cache
from math import hypot, pi

import numpy as np
from numpy.typing import NDArray
from PIL import Image, ImageDraw, ImageFont

from map_maker.terrain.adapters.map_overlays import Areas, Labels, Lines, Overlay, Points, Shape
from map_maker.terrain.adapters.map_projection import (
    MapProjection,
    lonlat_screen_many,
    view_scale,
)
from map_maker.terrain.pipeline.planet_patch import forward_aeqd

type F64 = NDArray[np.float64]
type B = NDArray[np.bool_]
type Box = tuple[float, float, float, float]
type Project = Callable[[F64, F64], tuple[F64, F64, B]]

LABEL_SPAN_PX = 60.0  # an area label shows where its area spans this many pixels
LABEL_HALO_PX = 2
LABEL_GAP_PX = 2.0  # between a point and its label
LABEL_SPACE_PX = 3.0  # kept clear around every label
DASH_PX = (7.0, 5.0)  # on, off
PAPER = (244, 239, 226)
QUIET_COLOUR = 0.3  # share of a theme's own colour a quiet base keeps
QUIET_PAPER = 0.45  # share of paper in a quiet base
POLITICAL_ALPHA = 175  # strength of the political theme's colours over its quiet base
POLITICAL_SEA = (198, 216, 228)  # a political map's water, pale blue
POLITICAL_SEA_SHARE = 0.75  # how much of that blue covers the quiet base's own water
GRID_PX = 48.0  # bucket size for label overlap tests


@dataclass(frozen=True)
class ScreenFrame:
    """How a shown frame places world positions: ``project`` maps longitudes and
    latitudes (degrees) to pixels and says which it shows. ``px_per_km`` is the scale at
    the frame's centre; a step between neighbouring vertices longer than ``seam`` pixels
    breaks a line (a flat world's edge); thinning cells are counted from ``origin``.
    Marks show only inside ``clip`` (left, top, right, bottom; None: the whole frame), and
    only in the disc inscribed in it when ``disc`` (a regional map)."""

    size: tuple[int, int]
    project: Project
    px_per_km: float
    seam: float | None = None
    origin: tuple[float, float] = (0.0, 0.0)
    clip: tuple[float, float, float, float] | None = None
    disc: bool = False

    def bounds(self) -> tuple[float, float, float, float]:
        """Where marks may show: ``clip`` within the frame."""
        width, height = self.size
        if self.clip is None:
            return 0.0, 0.0, float(width), float(height)
        left, top, right, bottom = self.clip
        return max(0.0, left), max(0.0, top), min(float(width), right), min(float(height),
                                                                            bottom)

    def mask(self) -> NDArray[np.bool_] | None:
        """Pixels where marks may show, or None for every pixel."""
        if self.clip is None:
            return None
        width, height = self.size
        x = np.arange(width) + 0.5
        y = (np.arange(height) + 0.5)[:, None]
        left, top, right, bottom = self.clip
        if self.disc:
            cx, cy = (left + right) / 2, (top + bottom) / 2
            r = min(right - left, bottom - top) / 2
            return (x - cx) ** 2 + (y - cy) ** 2 <= r * r
        return (x >= left) & (x <= right) & (y >= top) & (y <= bottom)


def projection_frame(projection: MapProjection, size: tuple[int, int],
                     radius_km: float) -> ScreenFrame:
    """A frame of ``map_projection.render``: a flat world, globe or polar view."""
    seam = size[0] / 2 if projection.kind == "equirectangular" else None
    return ScreenFrame(
        size, lambda lon, lat: lonlat_screen_many(projection, size, lon, lat),
        view_scale(projection, size) / radius_km, seam,
    )


def flat_frame(rect: tuple[float, float, float, float], size: tuple[int, int],
               central_meridian_deg: float, radius_km: float) -> ScreenFrame:
    """The world frame (equirectangular, ``central_meridian_deg`` in the middle) shown in
    canvas rectangle ``rect`` (left, top, right, bottom) of a ``size`` canvas."""
    left, top, right, bottom = rect
    width, height = right - left, bottom - top

    def project(lon: F64, lat: F64) -> tuple[F64, F64, B]:
        u = (np.asarray(lon) - central_meridian_deg + 180) % 360 / 360
        x, y = left + u * width, top + (90 - np.asarray(lat)) / 180 * height
        return x, y, np.ones(np.shape(x), dtype=bool)

    return ScreenFrame(size, project, height / (pi * radius_km), width / 2, (left, top),
                       rect)


def window_frame(centre: tuple[float, float], radius_m: float, planet_m: float,
                 rect: tuple[float, float, float, float], size: tuple[int, int]) -> ScreenFrame:
    """A regional map (azimuthal equidistant about ``centre``, ``radius_m`` from it to its
    sides, north up) shown in canvas rectangle ``rect`` of a ``size`` canvas."""
    left, top, right, bottom = rect
    lon0, lat0 = centre

    def project(lon: F64, lat: F64) -> tuple[F64, F64, B]:
        lam, phi = np.radians(np.asarray(lon)), np.radians(np.asarray(lat))
        xyz = np.stack((np.cos(phi) * np.cos(lam), np.cos(phi) * np.sin(lam), np.sin(phi)),
                       axis=-1).reshape(-1, 3)
        plane = forward_aeqd(xyz, lon0, lat0, planet_m) if len(xyz) else np.zeros((0, 2))
        u = (plane[:, 0] + radius_m) / (2 * radius_m)
        v = (radius_m - plane[:, 1]) / (2 * radius_m)
        shown = np.hypot(plane[:, 0], plane[:, 1]) < planet_m * pi / 2
        shape = np.shape(lon)
        return ((left + u * (right - left)).reshape(shape),
                (top + v * (bottom - top)).reshape(shape), shown.reshape(shape))

    return ScreenFrame(size, project, (right - left) / (2 * radius_m / 1000), None, (left, top),
                       rect, disc=True)


# Areas


def compose_areas(image: Image.Image, regions: NDArray[np.integer], fill: NDArray[np.uint8],
                  *, mask: B | None = None, multiply: bool = False) -> Image.Image:
    """``image`` with every pixel of a region tinted by its ``fill`` (RGBA; alpha is the
    strength). ``regions`` holds a region per pixel (-1 none) and ``mask`` limits the
    tint. ``multiply`` darkens by the colour, keeping relief shading, instead of mixing."""
    rgb = np.asarray(image.convert("RGB"), dtype=np.float32)
    if regions.shape != rgb.shape[:2]:
        raise ValueError("Regions need one value per pixel of the image.")
    inside = regions >= 0
    if mask is not None:
        inside &= mask
    colour = fill[np.maximum(regions, 0)].astype(np.float32)
    alpha = np.where(inside, colour[..., 3] / 255.0, 0.0)[..., None]
    if multiply:
        out = rgb * (1 - alpha + alpha * colour[..., :3] / 255.0)
    else:
        out = rgb * (1 - alpha) + colour[..., :3] * alpha
    return Image.fromarray(np.clip(np.round(out), 0, 255).astype(np.uint8))


def quiet(image: Image.Image) -> Image.Image:
    """A theme's image faded towards paper and grey: a quiet base for political colours."""
    rgb = np.asarray(image.convert("RGB"), dtype=np.float32)
    grey = (rgb @ np.array([0.299, 0.587, 0.114], dtype=np.float32))[..., None]
    toned = QUIET_COLOUR * rgb + (1 - QUIET_COLOUR) * grey
    out = (1 - QUIET_PAPER) * toned + QUIET_PAPER * np.array(PAPER, dtype=np.float32)
    return Image.fromarray(np.clip(np.round(out), 0, 255).astype(np.uint8))


def political(base: Image.Image, regions: NDArray[np.integer], fill: NDArray[np.uint8],
              *, mask: B | None = None, inside: B | None = None) -> Image.Image:
    """A political map: ``base`` made quiet with its water (off ``mask``, the frame's
    land) pale blue, each region in its fill colour at ``POLITICAL_ALPHA``, multiplied
    so the relief still shows. Pixels off ``inside`` (beyond a regional map's disc) are
    left as ``base`` has them."""
    strong = np.array(fill, dtype=np.uint8, copy=True).reshape(-1, 4)
    strong[:, 3] = POLITICAL_ALPHA
    ground = quiet(base)
    if mask is not None:
        rgb = np.asarray(ground, dtype=np.float32)
        sea = np.array(POLITICAL_SEA, dtype=np.float32)
        water = (~mask)[..., None]
        rgb = np.where(water, POLITICAL_SEA_SHARE * sea + (1 - POLITICAL_SEA_SHARE) * rgb, rgb)
        ground = Image.fromarray(np.clip(np.round(rgb), 0, 255).astype(np.uint8))
    drawn = compose_areas(ground, regions, strong, mask=mask, multiply=True)
    if inside is None:
        return drawn
    kept = np.where(inside[..., None], np.asarray(drawn), np.asarray(base.convert("RGB")))
    return Image.fromarray(kept.astype(np.uint8))


# Drawing


@dataclass
class Drawn:
    """What a drawing showed: points by layer (their ids), labels placed, their boxes."""

    points: dict[str, set[str]] = field(default_factory=dict[str, set[str]])
    point_count: dict[str, int] = field(default_factory=dict[str, int])
    labels: list[tuple[str, Box]] = field(default_factory=list[tuple[str, Box]])


def draw_overlays(image: Image.Image, frame: ScreenFrame,
                  layers: Sequence[tuple[str, Overlay]]) -> tuple[Image.Image, Drawn]:
    """``image`` (the frame's pixels, areas already filled) with the outlines, lines,
    points and labels of ``layers`` (only those to show), in that order."""
    if image.size != frame.size:
        raise ValueError("The image must be the frame's size.")
    layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    drawn = Drawn()
    for _, overlay in layers:
        if isinstance(overlay, Areas):
            _draw_lines(draw, frame, overlay.outline)
    for _, overlay in layers:
        if isinstance(overlay, Lines):
            _draw_lines(draw, frame, overlay)
    kept: list[Box] = []
    for name, overlay in layers:
        if isinstance(overlay, Points):
            ids, boxes = _draw_points(draw, frame, overlay)
            drawn.points[name] = ids
            drawn.point_count[name] = len(ids)
            kept.extend(boxes)
    shown = {name for name, _ in layers}
    labels = [overlay for _, overlay in layers if isinstance(overlay, Labels)]
    for placed in place_labels(frame, labels, shown, drawn.points, kept):
        draw.text((placed.x, placed.y), placed.text, font=_font(placed.size),
                  fill=placed.colour, stroke_width=LABEL_HALO_PX, stroke_fill=placed.halo)
        drawn.labels.append((placed.text, placed.box))
    inside = frame.mask()
    if inside is not None:
        alpha = np.asarray(layer.getchannel("A"))
        layer.putalpha(Image.fromarray(np.where(inside, alpha, 0).astype(np.uint8)))
    out = image.convert("RGBA")
    out.alpha_composite(layer)
    return out.convert("RGB"), drawn


def _runs(frame: ScreenFrame, lines: Lines, chosen: B) -> list[tuple[int, F64, F64]]:
    """Pieces of the chosen lines the frame shows: (line, x, y) for every run of two or
    more vertices joined by shown steps, broken at hidden vertices and seams."""
    if not chosen.any():
        return []
    x, y, shown = frame.project(lines.lon, lines.lat)
    width, height = frame.size
    step_ok = shown[:-1] & shown[1:]
    if frame.seam is not None:
        step_ok &= np.abs(np.diff(x)) <= frame.seam
    # Neither end inside the frame and both beyond one side: not drawn.
    out_x = ((x[:-1] < 0) & (x[1:] < 0)) | ((x[:-1] > width) & (x[1:] > width))
    out_y = ((y[:-1] < 0) & (y[1:] < 0)) | ((y[:-1] > height) & (y[1:] > height))
    step_ok &= ~(out_x | out_y)
    owner = np.repeat(np.arange(lines.count), np.diff(lines.starts))
    step_ok &= (owner[:-1] == owner[1:]) & chosen[owner[:-1]]
    flags = np.concatenate(([False], step_ok, [False])).astype(np.int8)
    begins = np.flatnonzero(np.diff(flags) == 1)
    ends = np.flatnonzero(np.diff(flags) == -1)
    return [(int(owner[a]), x[a:b + 1], y[a:b + 1]) for a, b in zip(begins, ends, strict=True)]


def _dashes(x: F64, y: F64) -> list[list[tuple[float, float]]]:
    """A polyline cut into dashes of ``DASH_PX``."""
    on, off = DASH_PX
    pieces: list[list[tuple[float, float]]] = []
    current: list[tuple[float, float]] = []
    position, drawing = 0.0, True
    for k in range(len(x) - 1):
        x0, y0, x1, y1 = float(x[k]), float(y[k]), float(x[k + 1]), float(y[k + 1])
        length = hypot(x1 - x0, y1 - y0)
        travelled = 0.0
        while travelled < length:
            limit = (on if drawing else off) - position
            step = min(limit, length - travelled)
            t0, t1 = travelled / length, (travelled + step) / length
            if drawing:
                if not current:
                    current.append((x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0))
                current.append((x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1))
            travelled += step
            position += step
            if position >= (on if drawing else off) - 1e-9:
                if drawing and len(current) >= 2:
                    pieces.append(current)
                current, position, drawing = [], 0.0, not drawing
    if drawing and len(current) >= 2:
        pieces.append(current)
    return pieces


def _draw_lines(draw: ImageDraw.ImageDraw, frame: ScreenFrame, lines: Lines) -> None:
    if not lines.count:
        return
    chosen = lines.min_scale <= frame.px_per_km
    order = sorted(_runs(frame, lines, chosen), key=lambda run: (lines.rank[run[0]], run[0]))
    for line, x, y in order:
        colour = tuple(int(c) for c in lines.colour[line])
        width = max(1, round(float(lines.width[line])))
        if lines.dashed[line]:
            for piece in _dashes(x, y):
                draw.line(piece, fill=colour, width=width)
        else:
            draw.line(list(zip(x.tolist(), y.tolist(), strict=True)), fill=colour, width=width,
                      joint="curve" if width > 2 else None)


def thin(frame: ScreenFrame, points: Points) -> NDArray[np.int64]:
    """Indices of the points a frame shows, highest rank first: every shown ``keep``
    point, points with no spacing, and of the rest the best of each cell of its spacing
    (cells counted from the frame's origin) not taken by a better or kept point."""
    if not points.count:
        return np.zeros(0, dtype=np.int64)
    x, y, shown = frame.project(points.lon, points.lat)
    width, height = frame.size
    margin = points.radius
    inside = shown & (x >= -margin) & (x <= width + margin) & (y >= -margin) & (
        y <= height + margin)
    order = np.lexsort((np.arange(points.count), -points.rank))
    order = order[inside[order]]
    keep = order[points.keep[order]]
    free = order[~points.keep[order] & (points.spacing[order] <= 0)]
    thinned = order[~points.keep[order] & (points.spacing[order] > 0)]
    if not len(thinned):
        return np.concatenate((keep, free))
    candidates = np.concatenate((keep, thinned))
    spacing = np.where(points.spacing[candidates] > 0, points.spacing[candidates],
                       points.radius[candidates] * 2 + 1)
    # Cells of each point's own spacing; kept points claim cells of every spacing used.
    sizes = np.unique(points.spacing[thinned])
    chosen = np.zeros(len(candidates), dtype=bool)
    chosen[: len(keep)] = True
    for size in sizes.tolist():
        cx = np.floor((x[candidates] - frame.origin[0]) / size).astype(np.int64)
        cy = np.floor((y[candidates] - frame.origin[1]) / size).astype(np.int64)
        key = cx * 1_000_003 + cy
        mine = (spacing == size) | (np.arange(len(candidates)) < len(keep))
        index = np.flatnonzero(mine)
        _, first = np.unique(key[index], return_index=True)
        winners = index[first]
        chosen[winners[winners >= len(keep)]] = True
    picked = candidates[chosen]
    return np.concatenate((picked[np.argsort(-points.rank[picked], kind="stable")], free))


def _symbol(x: float, y: float, r: float, shape: int) -> list[tuple[float, float]] | None:
    if shape == Shape.DIAMOND:
        return [(x, y - r), (x + r, y), (x, y + r), (x - r, y)]
    if shape == Shape.TRIANGLE:
        return [(x, y - r), (x + 0.87 * r, y + 0.5 * r), (x - 0.87 * r, y + 0.5 * r)]
    if shape == Shape.STAR:
        angles = np.arange(10) * pi / 5 - pi / 2
        reach = np.where(np.arange(10) % 2 == 0, r, r * 0.45)
        return list(zip((x + reach * np.cos(angles)).tolist(),
                        (y + reach * np.sin(angles)).tolist(), strict=True))
    return None


def _draw_points(draw: ImageDraw.ImageDraw, frame: ScreenFrame, points: Points
                 ) -> tuple[set[str], list[Box]]:
    """Draw the thinned points, lowest rank first; return their ids and the boxes of the
    kept ones (labels keep clear of them)."""
    picked = thin(frame, points)
    if not len(picked):
        return set(), []
    x, y, _ = frame.project(points.lon[picked], points.lat[picked])
    boxes: list[Box] = []
    for k in range(len(picked) - 1, -1, -1):
        n = int(picked[k])
        r = float(points.radius[n])
        px, py = float(x[k]), float(y[k])
        fill = tuple(int(c) for c in points.fill[n])
        outline = tuple(int(c) for c in points.outline[n])
        polygon = _symbol(px, py, r, int(points.shape[n]))
        if polygon is not None:
            draw.polygon(polygon, fill=fill, outline=outline)
        elif points.shape[n] == Shape.SQUARE:
            draw.rectangle((px - r, py - r, px + r, py + r), fill=fill, outline=outline)
        else:
            draw.ellipse((px - r, py - r, px + r, py + r), fill=fill, outline=outline)
        if points.keep[n]:
            boxes.append((px - r, py - r, px + r, py + r))
    return {points.ids[int(n)] for n in picked}, boxes


# Labels


# Map serifs with accented letters, which Pillow's own font lacks (Windows, then Linux).
LABEL_FONTS = ("georgia.ttf", "DejaVuSerif.ttf", "LiberationSerif-Regular.ttf")


@cache
def _font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for name in LABEL_FONTS:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


@dataclass(frozen=True)
class Placed:
    text: str
    x: float  # where the text is drawn from
    y: float
    box: Box  # what it covers, its halo included
    size: int
    colour: tuple[int, ...]
    halo: tuple[int, ...]


class _Buckets:
    """Boxes in a grid of ``GRID_PX`` cells, for quick overlap tests."""

    def __init__(self) -> None:
        self.cells: dict[tuple[int, int], list[Box]] = {}

    def _keys(self, box: Box) -> Iterable[tuple[int, int]]:
        x0, y0, x1, y1 = (int(np.floor(v / GRID_PX)) for v in box)
        return ((i, j) for i in range(x0, x1 + 1) for j in range(y0, y1 + 1))

    def hits(self, box: Box) -> bool:
        return any(box[0] < other[2] and other[0] < box[2] and box[1] < other[3]
                   and other[1] < box[3]
                   for key in self._keys(box) for other in self.cells.get(key, ()))

    def add(self, box: Box) -> None:
        for key in self._keys(box):
            self.cells.setdefault(key, []).append(box)


def place_labels(frame: ScreenFrame, labels: Sequence[Labels], shown: set[str],
                 drawn_points: dict[str, set[str]], obstacles: Sequence[Box] = ()
                 ) -> list[Placed]:
    """Labels placed by rank, highest first: each at the first of its places (centred for
    an area; right, left, above or below its point) that lies inside the frame and
    overlaps no label placed before nor an obstacle. A label of a hidden layer, of a
    point not drawn, or of an area spanning under ``LABEL_SPAN_PX`` is left out, and a
    thing is named once: a label whose identity was placed already is skipped."""
    entries: list[tuple[float, int, int, Labels]] = []
    projected = {s: frame.project(group.lon, group.lat) for s, group in enumerate(labels)}
    for s, group in enumerate(labels):
        visible = projected[s][2]
        for k in range(group.count):
            layer = group.of_layer[k]
            if (layer and layer not in shown) or not visible[k]:
                continue
            if group.span_km[k] > 0:
                if group.span_km[k] * frame.px_per_km < LABEL_SPAN_PX:
                    continue
            elif layer in drawn_points and group.ids[k] not in drawn_points[layer]:
                continue
            entries.append((-float(group.rank[k]), s, k, group))
    entries.sort(key=lambda e: (e[0], e[1], e[2]))
    low_x, low_y, high_x, high_y = frame.bounds()
    taken = _Buckets()
    for box in obstacles:
        taken.add(box)
    placed: list[Placed] = []
    named: set[str] = set()
    for _, s, k, group in entries:
        if group.ids[k] and group.ids[k] in named:
            continue
        x, y = float(projected[s][0][k]), float(projected[s][1][k])
        size = max(6, round(float(group.size[k])))
        font = _font(size)
        text = group.text[k]
        x0, y0, x1, y1 = font.getbbox(text, stroke_width=LABEL_HALO_PX)
        w, h = x1 - x0, y1 - y0
        gap = float(group.offset[k]) + LABEL_GAP_PX
        if group.span_km[k] > 0:
            spots = [(x - w / 2, y - h / 2)]
        else:
            spots = [(x + gap, y - h / 2), (x - gap - w, y - h / 2),
                     (x - w / 2, y - gap - h), (x - w / 2, y + gap)]
        for left, top in spots:
            box = (left, top, left + w, top + h)
            if (box[0] < low_x or box[1] < low_y or box[2] > high_x or box[3] > high_y
                    or taken.hits(box)):
                continue
            pad = LABEL_SPACE_PX
            taken.add((box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad))
            if group.ids[k]:
                named.add(group.ids[k])
            placed.append(Placed(text, left - x0, top - y0, box, size,
                                 tuple(int(c) for c in group.colour[k]),
                                 tuple(int(c) for c in group.halo[k])))
            break
    return placed


def region_pixels(areas: Areas, nearest: NDArray[np.integer]) -> NDArray[np.int32]:
    """The region of each pixel of a frame, from the nearest node of each pixel."""
    return areas.region[nearest]
