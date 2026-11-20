"""Overlays of a source on the planet shown, for the app's views (ADR-0171).

The year and the layers switched on are settings of the view (``OverlayChoice``). An
``OverlayScene`` gives the frames of a view their overlays: area fills composed into the
world-frame image and into each regional map's image, so flat, globe and polar views
and regional drapes show them alike; the themes drawn from the source (the political
theme); and the lines, points and labels drawn on each shown frame. A year's overlays
are worked out once and kept with the last few years.
"""

from __future__ import annotations

import threading
from collections.abc import Callable, Hashable
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from numpy.typing import NDArray
from PIL import Image

from map_maker.terrain.adapters.map_overlays import (
    Areas,
    Overlay,
    OverlayLayer,
    OverlaySet,
    OverlaySource,
    layers_of,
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

# Opens an overlay source (a history build) for the planet shown; the command line,
# which may import history, gives the app one.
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
        self.layers: tuple[OverlayLayer, ...] = layers_of(source.source)
        self.themes: tuple[MapTheme, ...] = source_themes(source.source)
        self._years: dict[int, OverlaySet] = {}
        self._windows: dict[Hashable, NDArray[np.int32]] = {}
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

    def world(self, image: Image.Image, central_meridian_deg: float, choice: OverlayChoice,
              theme: MapTheme | None = None, base: Image.Image | None = None) -> Image.Image:
        """A world-frame image (equirectangular, ``central_meridian_deg`` in its middle)
        with the shown areas filled in; for a source ``theme``, that theme drawn on
        ``base``, the world-frame image of its base theme."""
        nearest = self.lookup.world(image.height, image.width, central_meridian_deg)
        return self._compose(image, nearest, self.land[nearest], theme, choice, base)

    def window(self, image: Image.Image, key: Hashable, points: F64, land: B,
               choice: OverlayChoice, theme: MapTheme | None = None,
               base: Image.Image | None = None, inside: B | None = None) -> Image.Image:
        """A regional map's image with the shown areas filled in. ``points`` are the unit
        vectors of its pixels (rows first), ``land`` its own land, which limits fills to
        its coasts, and ``inside`` the pixels it maps (its disc); ``key`` identifies the
        window for the nearest nodes kept."""
        nearest = self._windows.get(key)
        if nearest is None:
            nearest = self.lookup.nearest(points).reshape(image.height, image.width)
            self._windows[key] = nearest
        return self._compose(image, nearest, np.asarray(land, dtype=bool), theme, choice, base,
                             inside)

    def paint(self, image: Image.Image, frame: ScreenFrame, choice: OverlayChoice
              ) -> tuple[Image.Image, Drawn]:
        """A shown frame with the outlines, lines, points and names of the shown layers."""
        return draw_overlays(image, frame, self.shown(choice))
