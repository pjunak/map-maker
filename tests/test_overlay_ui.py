# pyright: reportPrivateUsage=false, reportUnknownMemberType=false
"""The World map with a history's overlays (LW-I3): open a source for the planet shown,
choose the political map and the year, switch layers, export them; a test source stands
in for a history build."""

import json
import time
import tkinter as tk
from collections.abc import Callable, Iterator
from pathlib import Path

import numpy as np
import pytest

from map_maker.terrain import window
from map_maker.terrain.adapters.map_overlays import (
    HISTORY,
    Labels,
    Overlay,
    OverlaySet,
    OverlaySource,
    Points,
    Shape,
)
from map_maker.terrain.adapters.map_projection import MapProjection
from map_maker.terrain.adapters.mesh_regions import MeshEdges, area_overlay
from map_maker.terrain.domain.planet import PlanetSettings
from map_maker.terrain.pipeline.planet import PlanetResult

EXAMPLES = Path(__file__).parents[1] / "examples/world"
SMALL = PlanetSettings(nodes=6_000, duration_myr=4.0, step_kyr=250.0, climate_passes=1)
FILLS = np.array([(214, 150, 112, 105), (124, 160, 206, 105), (150, 182, 104, 105)], np.uint8)


class Source:
    source = HISTORY
    name = "test.history"
    years = (1, 300)
    layer_ids = ("kingdoms", "capitals", "names", "raids")
    planet_sha256 = None

    def caption(self, year: int) -> str:
        return f"History test.history, year {year}."

    def __init__(self, result: PlanetResult) -> None:
        self.result = result
        self.edges = MeshEdges.of(result.mesh.xyz, result.mesh.triangles)
        self.asked: list[int] = []
        land = np.flatnonzero(result.land)
        middle = land[len(land) // 2]
        x, y, z = result.mesh.xyz[middle]
        self.capital = (float(np.degrees(np.arctan2(y, x))), float(np.degrees(np.arcsin(z))))

    def overlays(self, year: int) -> OverlaySet:
        self.asked.append(year)
        lon = np.degrees(self.result.mesh.lon)
        parts = 3 if year < 200 else 2
        region = np.where(self.result.land, ((lon + 180) * parts // 360).astype(np.int32),
                          -1).astype(np.int32)
        kingdoms = area_overlay(self.edges, region, FILLS[:parts], outline=None,
                                ids=[f"k{k}" for k in range(parts)])
        lon0, lat0 = self.capital
        capitals = Points.of([lon0], [lat0], radius=6.0, fill=(255, 0, 0, 255),
                             outline=(255, 0, 0, 255), shape=Shape.STAR, keep=True, ids=["c"])
        names = Labels.of([lon0], [lat0], ["Seat"], size=12, rank=1.0, offset=6.0,
                          of_layer="capitals", ids=["c"])
        layers: dict[str, Overlay] = {"kingdoms": kingdoms, "capitals": capitals,
                                      "names": names}
        return OverlaySet(layers, {"raids": "Raid routes are not stored."})


@pytest.fixture
def opened() -> list[Source]:
    return []


@pytest.fixture
def app(opened: list[Source]) -> Iterator[window.AppWindow]:
    try:
        root = tk.Tk()
    except tk.TclError as error:
        pytest.skip(f"Tk unavailable: {error}")
    root.geometry("1200x800")
    root.withdraw()

    def opener(_path: Path, result: PlanetResult) -> OverlaySource:
        opened.append(Source(result))
        return opened[-1]

    application = window.AppWindow(root, overlays=opener)
    root.update()
    yield application
    if not application._closed:
        application._close()


def settle(app: window.AppWindow, condition: Callable[[], bool], seconds: float = 120) -> None:
    view = app.world_workspace
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        app.root.update()
        if (not view.busy and view.renders.idle and view.map_drawing.idle
                and view.overlay_drawing.idle and condition()):
            return
        time.sleep(0.01)
    raise AssertionError("The view did not settle.")


def red(image: object) -> int:
    from PIL import ImageTk

    assert isinstance(image, ImageTk.PhotoImage)
    pixels = np.asarray(ImageTk.getimage(image).convert("RGB")).astype(int)
    return int(((pixels[..., 0] > 230) & (pixels[..., 1] < 30) & (pixels[..., 2] < 30)).sum())


def test_a_history_opens_over_the_planet_with_its_year_and_layers(
        app: window.AppWindow, opened: list[Source], tmp_path: Path) -> None:
    workspace = app.world_workspace
    view = workspace.map_view
    workspace.load_world(EXAMPLES / "four-shores.world.json")
    settle(app, lambda: True)
    workspace.generate_planet(SMALL)
    settle(app, lambda: workspace.planet_run is not None)
    assert "Political" not in view.planet_layers()
    view.open_history(tmp_path / "any.history")
    settle(app, lambda: view.overlay_scene is not None)
    assert "Political" in view.planet_layers()
    assert view.overlay_choice is not None and view.overlay_choice.year == 300
    view.set_layer("Political")
    settle(app, lambda: view.flat.photo is not None and red(view.flat.photo) > 0)
    assert "History test.history, year 300" in view.legend.get()

    for kind in ("globe", "north-polar"):
        view.projection.set(kind)
        view.refresh()
        if kind == "globe":
            view.globe.set_projection(MapProjection("globe", *opened[0].capital))
        settle(app, lambda: view.globe.frame is not None
               and view.globe.frame.projection == view.globe.projection())
        if kind == "globe":
            assert red(view.globe.photo) > 0  # the capital is painted into the frame

    view.set_year(150)
    settle(app, lambda: view.overlay_choice is not None and view.overlay_choice.year == 150)
    assert opened[0].asked == [300, 150]
    view.set_overlays(frozenset())
    settle(app, lambda: view.globe.frame is not None and red(view.globe.photo) == 0)
    view.set_overlays(frozenset({"kingdoms", "capitals", "names"}))
    view.export_overlays(tmp_path / "shown.geojson")
    settle(app, lambda: (tmp_path / "shown.geojson").exists())
    layers = {f["properties"]["layer"] for f in json.loads(
        (tmp_path / "shown.geojson").read_text(encoding="utf-8"))["features"]}
    assert layers == {"kingdoms", "capitals", "names"}
