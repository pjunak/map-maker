"""Registry of map overlays: lines, points, areas and labels above any theme (ADR-0171).

An overlay is a named layer of geometry in world coordinates (longitude and latitude
in degrees on the planet's sphere) drawn above any map theme in every projection
(``overlay_draw``). Layers are registered here like themes (``map_views``) and
switched one by one in the app. A source feeds the layers it knows for a state of
the view, such as a history build for a year (``OverlaySource``). Areas are a value
per mesh node; their outlines and rings come from ``mesh_regions``.

Every overlay exports to GeoJSON (RFC 7946) and reads back with the same geometry.
Lines and rings keep their longitudes continuous across the antimeridian (values
may run past ±180° there) instead of being cut.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from enum import IntEnum
from functools import cached_property
from pathlib import Path
from typing import Any, Literal, Protocol, cast, runtime_checkable

import numpy as np
from numpy.typing import NDArray

type F64 = NDArray[np.float64]
type I32 = NDArray[np.int32]
type I64 = NDArray[np.int64]
type U8 = NDArray[np.uint8]
type B = NDArray[np.bool_]
type Kind = Literal["areas", "lines", "points", "labels"]
type Json = dict[str, Any]

GEOJSON_DIGITS = 9  # decimals of degrees written (well under a millimetre)


@dataclass(frozen=True, slots=True)
class OverlayLayer:
    id: str  # the layer's name in exports and the source's data
    label: str  # name in the app's layer list
    kind: Kind
    legend: str
    source: str  # what feeds it, such as "history"
    shown: bool = True  # on when its source is first opened


HISTORY = "history"
PLAYER = "player"  # a party's known land from a history's player export (``known_mask``)

# History's layers (fed by ``history.adapters.overlays``), in drawing order: areas
# first, then lines, points and the names on top.
OVERLAYS: tuple[OverlayLayer, ...] = (
    OverlayLayer(
        "kingdoms", "Kingdoms", "areas",
        "Each kingdom tinted, neighbours in different colours, with its borders.", HISTORY,
    ),
    OverlayLayer(
        "empires", "Empires", "areas",
        "A crown with its clients: a broad band in the crown's colour around an empire, a "
        "thin one around a smaller bloc.", HISTORY,
    ),
    OverlayLayer(
        "leagues", "Leagues", "areas",
        "Small kingdoms standing together in a league, outlined in teal dashes.", HISTORY,
        shown=False,
    ),
    OverlayLayer(
        "faiths", "Faiths", "areas",
        "The faith of the people of each place, a colour per faith; the old ways untinted.",
        HISTORY, shown=False,
    ),
    OverlayLayer(
        "divided", "Land disposed to division", "areas",
        "Violet: land that its river towns dispose to division.", HISTORY, shown=False,
    ),
    OverlayLayer(
        "relations", "Relations", "lines",
        "Between capitals: red = rival blocs, green = allied blocs, grey = a client to its "
        "overlord.", HISTORY, shown=False,
    ),
    OverlayLayer(
        "roads", "Roads", "lines",
        "Freight roads, wider for higher orders of trade; dashed blue = sea lanes. Lesser "
        "roads show as you zoom in.", HISTORY,
    ),
    OverlayLayer(
        "strongholds", "Strongholds", "points",
        "Strongholds by the barrier they hold: grey square = an open town's walls, brown "
        "triangle = a divide, blue diamond = a landing, teal square = a river.", HISTORY,
        shown=False,
    ),
    OverlayLayer(
        "towns", "Towns", "points",
        "Towns by size; smaller towns show as you zoom in.", HISTORY,
    ),
    OverlayLayer(
        "capitals", "Capitals", "points",
        "Seats of kingdoms (red stars), larger for an imperial seat.", HISTORY,
    ),
    OverlayLayer(
        "marches", "Wars", "points",
        "Where the wars of the century up to the year were decided: red star = a conquest, "
        "orange = a kingdom yielded, violet = a war of faith, black = a rising. The ways of "
        "armies are not stored in a build yet.", HISTORY, shown=False,
    ),
    OverlayLayer(
        "raids", "Raids", "points",
        "Raids of the century up to the year: red = raided, dark red = sacked, grey = "
        "turned back by a stronghold. Raid routes are not stored in a build yet.", HISTORY,
        shown=False,
    ),
    OverlayLayer(
        "names", "Names", "labels",
        "Names of the things of the layers shown, the more important first; no name covers "
        "another.", HISTORY,
    ),
    OverlayLayer(
        "unknown", "Unknown land", "areas",
        "Land the party does not know: blank paper on the parchment theme, flat grey on the "
        "others, where a map may not draw (the known level of a player export's map/known.npz "
        "is below the map's level).", PLAYER,
    ),
)
OVERLAY_BY_ID = {layer.id: layer for layer in OVERLAYS}


def layers_of(source: str) -> tuple[OverlayLayer, ...]:
    return tuple(layer for layer in OVERLAYS if layer.source == source)


def great_circle(lon: tuple[float, float], lat: tuple[float, float],
                 step_deg: float = 1.0) -> tuple[F64, F64]:
    """Points along the shorter great circle between two places, about ``step_deg``
    apart, so a line between them is drawn alike in every projection."""
    lam, phi = np.radians(lon), np.radians(lat)
    a, b = (np.array([np.cos(p) * np.cos(m), np.cos(p) * np.sin(m), np.sin(p)])
            for m, p in zip(lam, phi, strict=True))
    angle = float(np.arccos(np.clip(a @ b, -1.0, 1.0)))
    steps = max(1, int(np.ceil(np.degrees(angle) / step_deg)))
    t = np.linspace(0.0, 1.0, steps + 1)[:, None]
    if angle < 1e-12:
        points = np.repeat(a[None, :], steps + 1, axis=0)
    else:
        points = (np.sin((1 - t) * angle) * a + np.sin(t * angle) * b) / np.sin(angle)
    return (np.degrees(np.arctan2(points[:, 1], points[:, 0])),
            np.degrees(np.arcsin(np.clip(points[:, 2], -1.0, 1.0))))


class Shape(IntEnum):
    CIRCLE = 0
    SQUARE = 1
    DIAMOND = 2
    TRIANGLE = 3
    STAR = 4


def _texts(values: Sequence[str] | None, count: int, what: str) -> tuple[str, ...]:
    if values is None:
        return ("",) * count
    if len(values) != count:
        raise ValueError(f"{what}: expected {count} entries, got {len(values)}.")
    return tuple(values)


def _column(values: object, count: int, dtype: type[Any], what: str,
            width: int | None = None) -> NDArray[Any]:
    array = np.asarray(values, dtype=dtype)
    if width is None:
        array = np.broadcast_to(array, (count,)).copy() if array.ndim == 0 else array
        shape: tuple[int, ...] = (count,)
    else:
        array = np.broadcast_to(array, (count, width)).copy() if array.ndim == 1 else array
        shape = (count, width)
    if array.shape != shape:
        raise ValueError(f"{what}: expected shape {shape}, got {array.shape}.")
    array.setflags(write=False)
    return array


def _check_degrees(lon: F64, lat: F64) -> None:
    if lon.shape != lat.shape or not (np.isfinite(lon).all() and np.isfinite(lat).all()):
        raise ValueError("Positions must be finite longitudes and latitudes of one length.")
    if (np.abs(lat) > 90).any():
        raise ValueError("Latitudes must lie within ±90°.")


@dataclass(frozen=True, eq=False)
class Lines:
    """Polylines: line ``k`` runs through vertices ``starts[k]:starts[k + 1]``.

    ``width`` is in pixels, ``rank`` (0 to 1) orders lines, and a line is drawn only
    where the view shows at least ``min_scale`` pixels per kilometre.
    """

    lon: F64
    lat: F64
    starts: I64
    colour: U8  # (lines, 4) RGBA
    width: F64
    rank: F64
    min_scale: F64
    dashed: B
    ids: tuple[str, ...]
    names: tuple[str, ...]

    @staticmethod
    def of(parts: Sequence[tuple[F64, F64]], *, colour: object, width: object = 1.0,
           rank: object = 0.5, min_scale: object = 0.0, dashed: object = False,
           ids: Sequence[str] | None = None, names: Sequence[str] | None = None) -> Lines:
        """Lines from (longitudes, latitudes) of each; a style value may be one for all."""
        count = len(parts)
        sizes = [len(lon) for lon, _ in parts]
        if any(size < 2 for size in sizes):
            raise ValueError("A line needs at least two vertices.")
        lon = np.concatenate([np.asarray(p[0], np.float64) for p in parts]) if parts \
            else np.zeros(0)
        lat = np.concatenate([np.asarray(p[1], np.float64) for p in parts]) if parts \
            else np.zeros(0)
        starts = np.concatenate(([0], np.cumsum(sizes, dtype=np.int64))).astype(np.int64)
        return Lines(lon, lat, starts, _column(colour, count, np.uint8, "colour", 4),
                     _column(width, count, np.float64, "width"),
                     _column(rank, count, np.float64, "rank"),
                     _column(min_scale, count, np.float64, "min_scale"),
                     _column(dashed, count, np.bool_, "dashed"),
                     _texts(ids, count, "ids"), _texts(names, count, "names"))

    def __post_init__(self) -> None:
        _check_degrees(self.lon, self.lat)
        count = len(self.starts) - 1
        if count < 0 or self.starts[0] != 0 or self.starts[-1] != len(self.lon) or (
                np.diff(self.starts) < 2).any():
            raise ValueError("Line starts must rise from 0 to the vertex count, two or more apart.")
        for name in ("colour", "width", "rank", "min_scale", "dashed"):
            if len(getattr(self, name)) != count:
                raise ValueError(f"Lines need one {name} per line.")
        if len(self.ids) != count or len(self.names) != count:
            raise ValueError("Lines need one identity and name per line.")

    @property
    def count(self) -> int:
        return len(self.starts) - 1

    def part(self, k: int) -> tuple[F64, F64]:
        a, b = int(self.starts[k]), int(self.starts[k + 1])
        return self.lon[a:b], self.lat[a:b]


@dataclass(frozen=True, eq=False)
class Points:
    """Symbols at places. ``keep`` points are never thinned; others are thinned so no two
    lie closer than ``spacing`` pixels, the higher ``rank`` kept (``overlay_draw``)."""

    lon: F64
    lat: F64
    radius: F64  # pixels
    fill: U8  # (points, 4) RGBA
    outline: U8  # (points, 4) RGBA
    shape: NDArray[np.int8]
    rank: F64
    keep: B
    spacing: F64  # pixels; 0 never thinned
    ids: tuple[str, ...]
    names: tuple[str, ...]

    @staticmethod
    def of(lon: object, lat: object, *, radius: object, fill: object,
           outline: object = (40, 30, 20, 255), shape: object = Shape.CIRCLE,
           rank: object = 0.5, keep: object = False, spacing: object = 0.0,
           ids: Sequence[str] | None = None, names: Sequence[str] | None = None) -> Points:
        lon_a = np.asarray(lon, dtype=np.float64).reshape(-1)
        count = len(lon_a)
        return Points(lon_a, np.asarray(lat, dtype=np.float64).reshape(-1),
                      _column(radius, count, np.float64, "radius"),
                      _column(fill, count, np.uint8, "fill", 4),
                      _column(outline, count, np.uint8, "outline", 4),
                      _column(shape, count, np.int8, "shape"),
                      _column(rank, count, np.float64, "rank"),
                      _column(keep, count, np.bool_, "keep"),
                      _column(spacing, count, np.float64, "spacing"),
                      _texts(ids, count, "ids"), _texts(names, count, "names"))

    def __post_init__(self) -> None:
        _check_degrees(self.lon, self.lat)
        count = len(self.lon)
        for name in ("radius", "fill", "outline", "shape", "rank", "keep", "spacing"):
            if len(getattr(self, name)) != count:
                raise ValueError(f"Points need one {name} per point.")
        if len(self.ids) != count or len(self.names) != count:
            raise ValueError("Points need one identity and name per point.")

    @property
    def count(self) -> int:
        return len(self.lon)


@dataclass(frozen=True, eq=False)
class Labels:
    """Names placed by rank so that none overlaps another (``overlay_draw.place_labels``).

    A point label (``span_km`` 0) sits beside its place, ``offset`` pixels out; an area
    label is centred and shows only where ``span_km`` spans ``LABEL_SPAN_PX`` pixels.
    ``of_layer`` names the layer whose thing it names: its label shows only while that
    layer is shown and, for a point layer, only beside a point that was drawn.
    """

    lon: F64
    lat: F64
    text: tuple[str, ...]
    size: F64  # font size in pixels
    rank: F64
    span_km: F64
    offset: F64
    colour: U8  # (labels, 4)
    halo: U8  # (labels, 4)
    of_layer: tuple[str, ...]
    ids: tuple[str, ...]

    @staticmethod
    def of(lon: object, lat: object, text: Sequence[str], *, size: object, rank: object,
           span_km: object = 0.0, offset: object = 0.0, colour: object = (30, 25, 20, 255),
           halo: object = (250, 246, 236, 220), of_layer: Sequence[str] | str = "",
           ids: Sequence[str] | None = None) -> Labels:
        lon_a = np.asarray(lon, dtype=np.float64).reshape(-1)
        count = len(lon_a)
        layers = (of_layer,) * count if isinstance(of_layer, str) else tuple(of_layer)
        return Labels(lon_a, np.asarray(lat, dtype=np.float64).reshape(-1), tuple(text),
                      _column(size, count, np.float64, "size"),
                      _column(rank, count, np.float64, "rank"),
                      _column(span_km, count, np.float64, "span_km"),
                      _column(offset, count, np.float64, "offset"),
                      _column(colour, count, np.uint8, "colour", 4),
                      _column(halo, count, np.uint8, "halo", 4),
                      _texts(layers, count, "of_layer"), _texts(ids, count, "ids"))

    def __post_init__(self) -> None:
        _check_degrees(self.lon, self.lat)
        count = len(self.lon)
        for name in ("text", "size", "rank", "span_km", "offset", "colour", "halo", "of_layer",
                     "ids"):
            if len(getattr(self, name)) != count:
                raise ValueError(f"Labels need one {name} per label.")

    @property
    def count(self) -> int:
        return len(self.lon)


@dataclass(frozen=True, eq=False)
class Rings:
    """Closed rings of areas, each ring's vertices once (the last joins the first).

    Ring ``k`` belongs to region ``region[k]``; ``outer[k]`` is the ring it is a hole
    of, or ``k`` itself for an outer ring. Outer rings run counter-clockwise seen from
    above, holes clockwise.
    """

    lon: F64
    lat: F64
    starts: I64
    region: I64
    outer: I64

    def __post_init__(self) -> None:
        _check_degrees(self.lon, self.lat)
        count = len(self.starts) - 1
        if count < 0 or self.starts[0] != 0 or self.starts[-1] != len(self.lon) or (
                np.diff(self.starts) < 3).any():
            raise ValueError("Ring starts must rise from 0 to the vertex count, three apart.")
        if len(self.region) != count or len(self.outer) != count:
            raise ValueError("Rings need one region and outer ring each.")
        if count and not ((self.outer >= 0) & (self.outer < count)).all():
            raise ValueError("A hole must name a ring of the same set.")
        if count and not (self.outer[self.outer] == self.outer).all():
            raise ValueError("A hole's outer ring must be an outer ring.")

    @property
    def count(self) -> int:
        return len(self.starts) - 1

    def ring(self, k: int) -> tuple[F64, F64]:
        a, b = int(self.starts[k]), int(self.starts[k + 1])
        return self.lon[a:b], self.lat[a:b]


@dataclass(frozen=True, eq=False)
class Areas:
    """Regions as a value per mesh node (``region``, -1 for none), filled with ``fill``
    and outlined by ``outline``. ``rings`` are their outlines for export, worked out by
    ``make_rings`` when first asked for."""

    region: I32
    fill: U8  # (regions, 4) RGBA; alpha 0 leaves a region unfilled
    outline: Lines
    ids: tuple[str, ...]
    names: tuple[str, ...]
    make_rings: Callable[[], Rings] = field(repr=False)

    def __post_init__(self) -> None:
        count = len(self.fill)
        if self.fill.shape != (count, 4) or len(self.ids) != count or len(self.names) != count:
            raise ValueError("Areas need one fill, identity and name per region.")
        if len(self.region) and (self.region.min() < -1 or self.region.max() >= count):
            raise ValueError("A node's region must be -1 or a region of the set.")

    @cached_property
    def rings(self) -> Rings:
        rings = self.make_rings()
        if rings.count and (rings.region.min() < 0 or rings.region.max() >= self.count):
            raise ValueError("Every ring must belong to a region of the set.")
        return rings

    @property
    def count(self) -> int:
        return len(self.fill)


type Overlay = Lines | Points | Labels | Areas
type Shapes = Lines | Points | Labels | Rings


def kind_of(overlay: Overlay | Rings) -> Kind:
    if isinstance(overlay, Lines):
        return "lines"
    if isinstance(overlay, Points):
        return "points"
    if isinstance(overlay, Labels):
        return "labels"
    return "areas"


@dataclass(frozen=True)
class OverlaySet:
    """The overlays of one state of the view, by layer id, with what the source could
    not draw (a layer id and why)."""

    layers: Mapping[str, Overlay]
    missing: Mapping[str, str] = field(default_factory=dict[str, str])


class OverlaySource(Protocol):
    """What feeds overlays: a history build of the planet shown, for a year, or the
    player version of one at its date."""

    @property
    def name(self) -> str: ...

    @property
    def source(self) -> str:
        """The registry's source name of its themes (``MapTheme.source``)."""
        ...

    @property
    def layer_ids(self) -> tuple[str, ...]:
        """The registry's layers it feeds (``OverlayLayer.id``)."""
        ...

    @property
    def planet_sha256(self) -> str | None:
        """The planet build it was made on, or None when it does not say."""
        ...

    @property
    def years(self) -> tuple[int, int]:
        """The first and last year it has."""
        ...

    def caption(self, year: int) -> str:
        """What the view shows of it at ``year``, for the legend."""
        ...

    def overlays(self, year: int) -> OverlaySet: ...


@runtime_checkable
class KnownLand(Protocol):
    """A source that knows only some land (a player export): the ``unknown`` layer blanks
    the rest where a map may not draw."""

    def known_levels(self, lon: NDArray[np.float64], lat: NDArray[np.float64]
                     ) -> NDArray[np.int8]:
        """The known level at each position (degrees): -1 unknown, 0 the planet map, or
        the finest regional map level known there (``known_mask.known_level``)."""
        ...


# GeoJSON


def _hex(colour: NDArray[np.uint8]) -> str:
    return "#" + "".join(f"{int(c):02x}" for c in colour)


def _rgba(text: object) -> tuple[int, int, int, int]:
    if not isinstance(text, str) or len(text) != 9 or not text.startswith("#"):
        raise ValueError(f"Not an RGBA colour: {text!r}.")
    return cast(tuple[int, int, int, int],
                tuple(int(text[k:k + 2], 16) for k in range(1, 9, 2)))


def _unwrapped(lon: F64) -> F64:
    """Longitudes without jumps of more than 180° between neighbours, the first in ±180°."""
    if len(lon) < 2:
        return lon.copy()
    steps = (np.diff(lon) + 180.0) % 360.0 - 180.0
    return np.concatenate(([lon[0]], lon[0] + np.cumsum(steps)))


def _coords(lon: F64, lat: F64) -> list[list[float]]:
    return [[round(float(x), GEOJSON_DIGITS), round(float(y), GEOJSON_DIGITS)]
            for x, y in zip(_unwrapped(lon), lat, strict=True)]


def _wrap(lon: F64) -> F64:
    return (lon + 180.0) % 360.0 - 180.0


def overlay_features(layer: str, overlay: Overlay) -> list[Json]:
    """GeoJSON features of a layer; every feature names its layer in its properties."""
    features: list[Json] = []

    def feature(geometry: Json, properties: Json) -> None:
        features.append({"type": "Feature", "geometry": geometry,
                         "properties": {"layer": layer, **properties}})

    if isinstance(overlay, Lines):
        for k in range(overlay.count):
            lon, lat = overlay.part(k)
            feature({"type": "LineString", "coordinates": _coords(lon, lat)}, {
                "id": overlay.ids[k], "name": overlay.names[k],
                "colour": _hex(overlay.colour[k]), "width": float(overlay.width[k]),
                "rank": float(overlay.rank[k]), "min_scale": float(overlay.min_scale[k]),
                "dashed": bool(overlay.dashed[k]),
            })
    elif isinstance(overlay, Points):
        for k in range(overlay.count):
            feature({"type": "Point", "coordinates": _coords(overlay.lon[k:k + 1],
                                                             overlay.lat[k:k + 1])[0]}, {
                "id": overlay.ids[k], "name": overlay.names[k],
                "radius": float(overlay.radius[k]), "fill": _hex(overlay.fill[k]),
                "outline": _hex(overlay.outline[k]), "shape": Shape(int(overlay.shape[k])).name
                .lower(), "rank": float(overlay.rank[k]), "keep": bool(overlay.keep[k]),
                "spacing": float(overlay.spacing[k]),
            })
    elif isinstance(overlay, Labels):
        for k in range(overlay.count):
            feature({"type": "Point", "coordinates": _coords(overlay.lon[k:k + 1],
                                                             overlay.lat[k:k + 1])[0]}, {
                "id": overlay.ids[k], "text": overlay.text[k], "size": float(overlay.size[k]),
                "rank": float(overlay.rank[k]), "span_km": float(overlay.span_km[k]),
                "offset": float(overlay.offset[k]), "colour": _hex(overlay.colour[k]),
                "halo": _hex(overlay.halo[k]), "of": overlay.of_layer[k],
            })
    else:
        rings = overlay.rings
        for region in range(overlay.count):
            polygons: list[list[list[list[float]]]] = []
            for k in np.flatnonzero((rings.region == region) & (rings.outer == np.arange(
                    rings.count))).tolist():
                parts = [k, *np.flatnonzero((rings.outer == k) & (np.arange(rings.count) != k))
                         .tolist()]
                polygon: list[list[list[float]]] = []
                for part in parts:
                    lon, lat = rings.ring(part)
                    # A GeoJSON ring repeats its first position at its end.
                    polygon.append(_coords(np.append(lon, lon[0]), np.append(lat, lat[0])))
                polygons.append(polygon)
            if polygons:
                feature({"type": "MultiPolygon", "coordinates": polygons}, {
                    "id": overlay.ids[region], "name": overlay.names[region],
                    "fill": _hex(overlay.fill[region]),
                })
    return features


def geojson(layers: Iterable[tuple[str, Overlay]]) -> Json:
    """A FeatureCollection of the given layers, in order."""
    return {"type": "FeatureCollection",
            "features": [f for layer, overlay in layers for f in overlay_features(layer, overlay)]}


def write_geojson(path: Path, layers: Iterable[tuple[str, Overlay]]) -> Path:
    """Write the layers as one GeoJSON file at ``path``."""
    text = json.dumps(geojson(layers), ensure_ascii=False, separators=(",", ":"))
    path.write_text(text + "\n", encoding="utf-8")
    return path


def _list(value: object, where: str) -> list[Any]:
    if not isinstance(value, list):
        raise ValueError(f"{where}: expected a list.")
    return cast(list[Any], value)


def _positions(value: object, where: str) -> tuple[F64, F64]:
    rows = _list(value, where)
    array = np.array(rows, dtype=np.float64).reshape(len(rows), -1)
    if array.shape[1] != 2:
        raise ValueError(f"{where}: positions must be [longitude, latitude].")
    return _wrap(array[:, 0]), array[:, 1]


def read_layers(document: Json) -> dict[str, Shapes]:
    """The geometry of every layer of a GeoJSON document written by ``geojson``: lines,
    points and labels with their styles, and the rings of areas."""
    features = _list(document.get("features"), "features")
    grouped: dict[str, list[Json]] = {}
    for n, item in enumerate(features):
        if not isinstance(item, dict):
            raise ValueError(f"features[{n}]: expected an object.")
        value = cast(Json, item)
        properties = value.get("properties")
        if not isinstance(properties, dict) or not isinstance(
                cast(Json, properties).get("layer"), str):
            raise ValueError(f"features[{n}]: every feature names its layer.")
        grouped.setdefault(cast(str, cast(Json, properties)["layer"]), []).append(value)
    return {layer: _read_layer(layer, items) for layer, items in grouped.items()}


def _read_layer(layer: str, items: list[Json]) -> Shapes:
    types = {cast(Json, item["geometry"])["type"] for item in items}
    props = [cast(Json, item["properties"]) for item in items]
    geometry = [cast(Json, item["geometry"]) for item in items]
    if types == {"LineString"}:
        parts = [_positions(g["coordinates"], f"{layer} line") for g in geometry]
        return Lines.of(parts, colour=[_rgba(p["colour"]) for p in props],
                        width=[p["width"] for p in props], rank=[p["rank"] for p in props],
                        min_scale=[p["min_scale"] for p in props],
                        dashed=[p["dashed"] for p in props], ids=[p["id"] for p in props],
                        names=[p["name"] for p in props])
    if types == {"Point"} and "text" in props[0]:
        lon, lat = _positions([g["coordinates"] for g in geometry], f"{layer} labels")
        return Labels.of(lon, lat, [p["text"] for p in props], size=[p["size"] for p in props],
                         rank=[p["rank"] for p in props], span_km=[p["span_km"] for p in props],
                         offset=[p["offset"] for p in props],
                         colour=[_rgba(p["colour"]) for p in props],
                         halo=[_rgba(p["halo"]) for p in props],
                         of_layer=[p["of"] for p in props], ids=[p["id"] for p in props])
    if types == {"Point"}:
        lon, lat = _positions([g["coordinates"] for g in geometry], f"{layer} points")
        return Points.of(lon, lat, radius=[p["radius"] for p in props],
                         fill=[_rgba(p["fill"]) for p in props],
                         outline=[_rgba(p["outline"]) for p in props],
                         shape=[Shape[str(p["shape"]).upper()] for p in props],
                         rank=[p["rank"] for p in props], keep=[p["keep"] for p in props],
                         spacing=[p["spacing"] for p in props], ids=[p["id"] for p in props],
                         names=[p["name"] for p in props])
    if types == {"MultiPolygon"}:
        lons: list[F64] = []
        lats: list[F64] = []
        region: list[int] = []
        outer: list[int] = []
        for k, g in enumerate(geometry):
            for polygon in _list(g["coordinates"], f"{layer} area"):
                first = len(region)
                for n, ring in enumerate(_list(polygon, f"{layer} polygon")):
                    lon, lat = _positions(ring, f"{layer} ring")
                    lons.append(lon[:-1])
                    lats.append(lat[:-1])
                    region.append(k)
                    outer.append(first if n else len(region) - 1)
        sizes = [len(lon) for lon in lons]
        return Rings(np.concatenate(lons) if lons else np.zeros(0),
                     np.concatenate(lats) if lats else np.zeros(0),
                     np.concatenate(([0], np.cumsum(sizes, dtype=np.int64))).astype(np.int64),
                     np.array(region, dtype=np.int64), np.array(outer, dtype=np.int64))
    raise ValueError(f"Layer {layer} mixes geometry types {sorted(types)}.")


def read_geojson(path: Path) -> dict[str, Shapes]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict) or cast(Json, value).get("type") != "FeatureCollection":
        raise ValueError(f"{path} is not a GeoJSON FeatureCollection.")
    return read_layers(cast(Json, value))
