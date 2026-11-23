"""Overlays of a source on the planet shown, for the app's views (ADR-0171).

The year and the layers switched on are settings of the view (``OverlayChoice``). An
``OverlayScene`` gives the frames of a view their overlays: area fills composed into the
world-frame image and into each regional map's image, so flat, globe and polar views
and regional drapes show them alike; the themes drawn from the source (the political
theme); and the lines, points and labels drawn on each shown frame. A year's overlays
are worked out once and kept with the last few years. A source that knows only some
land (``KnownLand``, a player export) has the ``unknown`` layer: it blanks the world map
where the known level is below 0 and a regional map of level L where it is below L, after
every fill, so no projection or drape shows what the party does not know.
"""

from __future__ import annotations

import threading
from collections.abc import Callable, Hashable
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from numpy.typing import NDArray
from PIL import Image

from map_maker.terrain.adapters.known_mask import paint_unknown
from map_maker.terrain.adapters.map_overlays import (
    OVERLAYS,
    Areas,
    KnownLand,
    Overlay,
    OverlayLayer,
    OverlaySet,
    OverlaySource,
)
from map_maker.terrain.adapters.map_views import MapTheme, source_themes
from map_maker.terrain.adapters.mesh_regions import NodeLookup
from map_maker.terrain.adapters.overlay_draw import (
    Drawn,
    ScreenFrame,
    compose_areas,
    draw_overlays,
    political,
)
from map_maker.terrain.pipeline.planet import PlanetResult

type F64 = NDArray[np.float64]
type B = NDArray[np.bool_]

KEPT_YEARS = 4
UNKNOWN = "unknown"  # the layer that blanks land a party does not know

# Opens an overlay source (a history build or its player export) for the planet shown;
# the command line, which may import history, gives the app one.
type OverlayOpener = Callable[[Path, PlanetResult], OverlaySource]


@dataclass(frozen=True)
class OverlayChoice:
    """What a view shows of a source: the year and the layers switched on."""

    year: int
    shown: frozenset[str]


class OverlayScene:
    """A source's overlays on one planet: ``land`` is the land of every mesh node and
    ``lookup`` finds the node nearest any point. Thread-safe for one worker at a time."""

    def __init__(self, source: OverlaySource, land: B, lookup: NodeLookup) -> None:
        if len(land) != lookup.size:
            raise ValueError("The land mask needs one value per mesh node.")
        self.source = source
        self.land = np.asarray(land, dtype=bool)
        self.lookup = lookup
        fed = set(source.layer_ids)
        self.layers: tuple[OverlayLayer, ...] = tuple(
            layer for layer in OVERLAYS if layer.id in fed)
        self.themes: tuple[MapTheme, ...] = source_themes(source.source)
        self.known: KnownLand | None = source if isinstance(source, KnownLand) else None
        self._years: dict[int, OverlaySet] = {}
        self._windows: dict[Hashable, NDArray[np.int32]] = {}
        self._known: dict[Hashable, NDArray[np.int8]] = {}
        self._lock = threading.Lock()

    def default_choice(self) -> OverlayChoice:
        """The last year with the layers that are on when a source is first opened."""
        return OverlayChoice(self.source.years[1],
                             frozenset(layer.id for layer in self.layers if layer.shown))

    def overlays(self, year: int) -> OverlaySet:
        with self._lock:
            found = self._years.get(year)
            if found is None:
                found = self.source.overlays(year)
                if len(self._years) >= KEPT_YEARS:
                    self._years.pop(next(iter(self._years)))
                self._years[year] = found
            return found

    def ready(self, year: int) -> bool:
        """Whether the overlays of ``year`` are worked out already."""
        return year in self._years

    def shown(self, choice: OverlayChoice) -> list[tuple[str, Overlay]]:
        """The layers switched on, in registry (drawing) order."""
        found = self.overlays(choice.year).layers
        return [(layer.id, found[layer.id]) for layer in self.layers
                if layer.id in choice.shown and layer.id in found]

    def _compose(self, image: Image.Image, nearest: NDArray[np.integer], land: B,
                 theme: MapTheme | None, choice: OverlayChoice,
                 base: Image.Image | None, inside: B | None = None) -> Image.Image:
        areas = [(name, o) for name, o in self.shown(choice) if isinstance(o, Areas)]
        out = image
        if theme is not None and theme.source == self.source.source:
            filled = self.overlays(choice.year).layers.get(theme.areas or "")
            if base is None or not isinstance(filled, Areas):
                raise ValueError(f"The {theme.label} map needs its base map and its areas.")
            out = political(base, filled.region[nearest], filled.fill, mask=land,
                            inside=inside)
            areas = [(name, o) for name, o in areas if name != theme.areas]
        for _, overlay in areas:
            if (overlay.fill[:, 3] > 0).any():
                out = compose_areas(out, overlay.region[nearest], overlay.fill, mask=land)
        return out

    def _blank(self, image: Image.Image, key: Hashable, lonlat: Callable[[], tuple[F64, F64]],
               level: int, choice: OverlayChoice, shown: str,
               inside: B | None = None) -> Image.Image:
        """``image`` with the unknown overlay where the known level is below ``level``,
        when the source knows only some land and the layer is on."""
        known = self.known
        if known is None or UNKNOWN not in choice.shown:
            return image
        levels = self._known.get(key)
        if levels is None:
            lon, lat = lonlat()
            levels = known.known_levels(lon, lat).reshape(image.height, image.width)
            self._known[key] = levels
        hidden = levels < level
        if inside is not None:
            hidden &= inside
        return paint_unknown(image, hidden, shown)

    def world(self, image: Image.Image, central_meridian_deg: float, choice: OverlayChoice,
              theme: MapTheme | None = None, base: Image.Image | None = None, *,
              shown: str = "") -> Image.Image:
        """A world-frame image (equirectangular, ``central_meridian_deg`` in its middle)
        with the shown areas filled in; for a source ``theme``, that theme drawn on
        ``base``, the world-frame image of its base theme. ``shown`` names the theme on
        screen, whose unknown land is blank paper or grey (``known_mask.unknown_fill``)."""
        rows, columns = image.height, image.width
        nearest = self.lookup.world(rows, columns, central_meridian_deg)
        out = self._compose(image, nearest, self.land[nearest], theme, choice, base)

        def lonlat() -> tuple[F64, F64]:
            lon = central_meridian_deg - 180 + (np.arange(columns) + 0.5) / columns * 360
            lat = 90 - (np.arange(rows) + 0.5) / rows * 180
            glon, glat = np.meshgrid(lon, lat)
            return glon, glat

        return self._blank(out, ("world", rows, columns, central_meridian_deg), lonlat, 0,
                           choice, shown)

    def window(self, image: Image.Image, key: Hashable, points: F64, land: B,
               choice: OverlayChoice, theme: MapTheme | None = None,
               base: Image.Image | None = None, inside: B | None = None, *,
               level: int = 1, shown: str = "") -> Image.Image:
        """A regional map's image with the shown areas filled in. ``points`` are the unit
        vectors of its pixels (rows first), ``land`` its own land, which limits fills to
        its coasts, ``inside`` the pixels it maps (its disc) and ``level`` its map level
        (1 region, 2 province, 3 local); ``key`` identifies the window for the nearest
        nodes kept. ``shown`` is as for ``world``."""
        nearest = self._windows.get(key)
        if nearest is None:
            nearest = self.lookup.nearest(points).reshape(image.height, image.width)
            self._windows[key] = nearest
        out = self._compose(image, nearest, np.asarray(land, dtype=bool), theme, choice, base,
                            inside)

        def lonlat() -> tuple[F64, F64]:
            return (np.degrees(np.arctan2(points[:, 1], points[:, 0])),
                    np.degrees(np.arcsin(np.clip(points[:, 2], -1.0, 1.0))))

        return self._blank(out, ("window", key), lonlat, level, choice, shown, inside)

    def paint(self, image: Image.Image, frame: ScreenFrame, choice: OverlayChoice
              ) -> tuple[Image.Image, Drawn]:
        """A shown frame with the outlines, lines, points and names of the shown layers."""
        return draw_overlays(image, frame, self.shown(choice))
