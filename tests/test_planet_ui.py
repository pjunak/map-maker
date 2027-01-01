# pyright: reportPrivateUsage=false, reportUnknownMemberType=false
"""Real Tk World-tab planet workflow: generate, view maps in any projection, zoom to
regional detail, export, cancel and invalidate."""

import json
import time
import tkinter as tk
from collections.abc import Callable, Iterator
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
from PIL import Image
from test_globe_model import read_glb

from map_maker.terrain import window, world_ui, world_view
from map_maker.terrain.adapters import planet_maps
from map_maker.terrain.adapters.map_projection import MAX_GLOBE_ZOOM, PROJECTIONS, MapProjection
from map_maker.terrain.adapters.map_views import PREVIEW_LAYERS, THEMES, MapTheme
from map_maker.terrain.domain.planet import PlanetSettings

EXAMPLES = Path(__file__).parents[1] / "examples/world"
SMALL = PlanetSettings(nodes=6_000, duration_myr=4.0, step_kyr=250.0, climate_passes=1)


@pytest.fixture
def app(monkeypatch: pytest.MonkeyPatch) -> Iterator[window.AppWindow]:
    try:
        root = tk.Tk()
    except tk.TclError as error:
        pytest.skip(f"Tk unavailable: {error}")
    root.geometry("1200x800")
    root.withdraw()
    # A modal error on a hidden test window would block root.update() indefinitely.
    errors: list[str] = []

    def collect_error(title: str, message: str, **_options: object) -> None:
        errors.append(f"{title} - {message}")

    monkeypatch.setattr(world_ui.messagebox, "showerror", collect_error)
    application = window.AppWindow(root)
    root.update()
    yield application
    if not application._closed:
        application._close()
    assert not errors, errors


def wait(app: window.AppWindow, seconds: float = 120) -> None:
    deadline = time.monotonic() + seconds
    while app.world_workspace.busy and time.monotonic() < deadline:
        app.root.update()
        time.sleep(0.02)
    app.root.update()
    assert not app.world_workspace.busy


def settle(app: window.AppWindow, condition: Callable[[], bool], seconds: float = 30) -> None:
    """Pump Tk until background view renders and map drawing are delivered and
    ``condition`` holds."""
    view = app.world_workspace
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        app.root.update()
        if view.renders.idle and view.map_drawing.idle and condition():
            return
        time.sleep(0.01)
    raise AssertionError("The view did not finish rendering.")


def drawn(app: window.AppWindow) -> list[str]:
    run = app.world_workspace.planet_run
    assert run is not None
    return [label for label in run.maps.labels if run.maps.image(label) is not None]


def globe_current(app: window.AppWindow) -> bool:
    """The globe shows a frame of its current view."""
    globe = app.world_workspace.map_view.globe
    frame = globe.frame
    return frame is not None and frame.projection == globe.projection()


def planet_app(app: window.AppWindow) -> None:
    view = app.world_workspace
    view.load_world(EXAMPLES / "four-shores.world.json")
    wait(app)
    view.generate_planet(SMALL)
    wait(app)
    assert view.planet_run is not None


def test_planet_maps_follow_the_registry_in_every_projection(
    app: window.AppWindow, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from map_maker.terrain import world_view

    view = app.world_workspace
    view.load_world(EXAMPLES / "four-shores.world.json")
    wait(app)
    panel, maps = view.result_panel, view.map_view
    assert str(panel.export_button["state"]) == "disabled"
    assert not view.rail.enabled("explore")
    assert str(maps.group_choice.buttons["Planet"]["state"]) == "disabled"
    view.generate_planet(SMALL)
    assert view.busy and view.status_bar.cancel_button.winfo_manager() == "grid"
    wait(app)
    run = view.planet_run
    assert run is not None and panel.run is run and maps.probe is not None
    # A new planet opens the Explore step, whose actions now work.
    assert view.step == "explore" and view.rail.enabled("explore")
    assert str(panel.zoom_button["state"]) == "normal"
    assert run.maps.labels == PREVIEW_LAYERS
    assert maps.display_layer.get() == "Planet atlas" and maps.group.get() == "Planet"
    assert tuple(maps.layer_input.cget("values")) == PREVIEW_LAYERS
    assert "points about" in panel.detail.get() and "need climate" not in panel.detail.get()
    # Only the map shown was drawn with the planet; it shows at once.
    assert drawn(app) == ["Planet atlas"]
    maps.draw_now()
    assert maps.photo is not None
    # Another map is drawn in the background when first chosen, and kept.
    maps.set_layer("Planet rainfall")
    assert maps.display_layer.get() == "Planet rainfall"
    assert not maps.planet_maps.ready("Planet rainfall")
    maps.draw_now()
    assert maps.photo is None and maps.flat.placeholder == ("Planet rainfall", world_view.DRAWING)
    settle(app, lambda: maps.planet_maps.ready("Planet rainfall"))
    maps.draw_now()
    assert maps.photo is not None and drawn(app) == ["Planet atlas", "Planet rainfall"]
    rain = run.maps.image("Planet rainfall")
    maps.set_layer("Planet atlas")
    maps.set_layer("Planet rainfall")
    assert app.world_workspace.map_drawing.idle and run.maps.image("Planet rainfall") is rain
    for theme in THEMES:
        maps.set_layer(theme.label)
        settle(app, lambda theme=theme: maps.planet_maps.ready(theme.label))
        maps.draw_now()
        assert maps.photo is not None and maps.legend.get().startswith(theme.legend)
    assert drawn(app) == list(PREVIEW_LAYERS)
    # Every projection draws, globe and polar views off the Tk thread.
    maps.set_layer("Planet relief")
    for kind in PROJECTIONS:
        maps.projection.set(kind)
        maps.refresh()
        if kind != "equirectangular":
            settle(app, lambda: globe_current(app))
        assert maps.photo is not None
    maps.projection.set("globe")
    maps.refresh()
    settle(app, lambda: globe_current(app))
    centre = maps.globe.to_lonlat(maps.globe.winfo_width() / 2, maps.globe.winfo_height() / 2)
    assert centre is not None
    maps._hover_globe(centre)
    assert "°" in maps.inspection.get() and ("Ground" in maps.inspection.get()
                                              or "Sea" in maps.inspection.get())
    # Dragging turns the globe; picking a region previews its circle on the globe.
    before = maps.globe.lon
    maps.globe._press_left(SimpleNamespace(x=200, y=200))  # type: ignore[arg-type]
    maps.globe._drag(SimpleNamespace(x=260, y=180))  # type: ignore[arg-type]
    maps.globe._release(SimpleNamespace(x=260, y=180))  # type: ignore[arg-type]
    settle(app, lambda: globe_current(app))
    assert maps.globe.lon != before
    maps.start_picking()
    shown = maps.globe.projection()
    maps._hover_globe((shown.lon_deg, shown.lat_deg))
    assert maps.globe.find_withtag("overlay") and any(
        maps.globe.type(item) == "line" for item in maps.globe.find_withtag("overlay")
    )
    maps.escape()
    # Saving writes what is shown.
    render = maps.current_image()
    assert render is not None
    maps.save_image(tmp_path / "globe.png", render)
    wait(app)
    assert (tmp_path / "globe.png").stat().st_size > 0
    # The shown planet map can be saved as a 3D globe model.
    maps.write_globe(tmp_path / "planet.glb", maps.display_layer.get())
    wait(app)
    assert read_glb((tmp_path / "planet.glb").read_bytes()).document["nodes"][0]["extras"][
        "map"
    ] == maps.display_layer.get()
    assert str(view.result_panel.globe_button["state"]) == "normal"
    # ...and the shown globe turning once, as an animated image (small here, for speed).
    monkeypatch.setattr(world_view, "SPIN_PIXELS", 64)
    monkeypatch.setattr(world_view, "SPIN_FRAMES", 8)
    maps.write_spin(tmp_path / "spin.webp")
    wait(app)
    with Image.open(tmp_path / "spin.webp") as spin:
        assert getattr(spin, "n_frames", 1) == 8 and spin.size == (64, 64)
    assert str(view.result_panel.spin_button["state"]) == "normal"
    # A new registry theme appears without UI code once it has a painter.
    extra = MapTheme("political", "Political", "Realms and borders.")
    by_label = {t.label: t for t in (*THEMES, extra)}
    with monkeypatch.context() as patch:
        for module in (world_view, planet_maps):
            patch.setattr(module, "THEMES", (*THEMES, extra))
            patch.setattr(module, "THEME_BY_LABEL", by_label)
        patch.setitem(planet_maps._PAINTERS, "political", lambda m: m.draw("Planet relief"))
        maps.set_planet(replace(run, maps=planet_maps.PlanetMaps(run.result, 512, 25_000.0)),
                        maps.probe)
        assert "Political" in maps.layer_input.cget("values")
        maps.set_layer("Political")
        assert maps.display_layer.get() == "Political"
        assert maps.legend.get() == "Realms and borders."
        settle(app, lambda: maps.planet_maps.ready("Political"))
        maps.draw_now()
        assert maps.photo is not None
    maps.set_planet(run, maps.probe)
    destination = tmp_path / "planet"
    asked = short_of_memory(monkeypatch, [False, True])
    view.export_planet(destination)
    wait(app)
    assert len(asked) == 1 and "planet export" in asked[0]
    assert not destination.exists() and view.planet_run is run
    # Exercise the real writer on a smaller raster after accepting the warning.
    monkeypatch.setattr(world_ui, "DEFAULT_RASTER_WIDTH", 1024)
    view.export_planet(destination)
    wait(app)
    assert len(asked) == 2
    manifest = json.loads((destination / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["settings"]["nodes"] == SMALL.nodes
    assert manifest["raster"]["width"] == 1024
    # Editing the world invalidates the planet and returns the viewer to the source.
    view.values["radius"].set("5000")
    app.root.update()
    assert view.planet_run is None and maps.display_layer.get() == "Source"
    assert maps.planet_run is None and str(panel.export_button["state"]) == "disabled"
    assert view.step == "generate" and not view.rail.enabled("explore")


def test_globe_shows_a_map_once_it_is_drawn(app: window.AppWindow) -> None:
    planet_app(app)
    maps = app.world_workspace.map_view
    run = app.world_workspace.planet_run
    assert run is not None
    maps.projection.set("globe")
    maps.set_layer("Planet temperature")
    assert maps.globe.image is None and maps.current_image() is None
    texts: list[str] = [maps.globe.itemcget(item, "text") for item in maps.globe.find_all()]
    assert texts == [world_view.DRAWING]
    settle(app, lambda: globe_current(app))
    assert maps.globe.image is run.maps.image("Planet temperature")
    assert maps.current_image() is not None


def test_planet_cancel_and_changed_inputs_never_install_results(app: window.AppWindow) -> None:
    view = app.world_workspace
    view.load_world(EXAMPLES / "four-shores.world.json")
    wait(app)
    view.generate_planet(SMALL)
    view.cancel_job()
    wait(app)
    assert view.planet_run is None and "cancelled" in view.status.get()
    view.generate_planet(SMALL)
    view.values["radius"].set("5000")
    wait(app)
    assert view.planet_run is None
    view.map_view.set_layer("Planet relief")
    assert view.map_view.display_layer.get() == "Source"


def test_planet_panel_rejects_an_invalid_seed(app: window.AppWindow) -> None:
    panel = app.world_workspace.planet_panel
    panel.seed.set("not a number")
    panel.request_generate()
    assert "Seed" in panel.message.get()
    assert not app.world_workspace.busy


def test_planet_panel_chooses_wonder_kinds(app: window.AppWindow) -> None:
    panel = app.world_workspace.planet_panel
    assert panel.wonder_settings().random == ()
    panel.wonders["chasm"].set(True)
    panel.wonders["titan"].set(True)
    assert panel.wonder_settings().random == ("titan", "chasm")  # catalog order
    panel._wonders_changed()
    assert panel.wonder_section.title == "Wonders · 2 chosen"
    panel.new_seed()
    assert 0 <= panel.settings().seed <= 0xFFFFFFFF
    panel.set_busy(True)
    assert all(str(check["state"]) == "disabled" for check in panel.wonder_inputs)
    panel.set_busy(False)


def test_the_generate_step_reports_drawn_rivers_and_lakes_alike(app: window.AppWindow) -> None:
    from map_maker.terrain.application.structure_report import structure_report

    panel = app.world_workspace.planet_panel
    river = {"name": "Trunk", "message": "Trunk: enforced at this size; …", "honoured": True,
             "not_honoured_because": None}
    lake = {"name": "Pond", "message": "Pond is skipped at this size …", "honoured": False,
            "not_honoured_because": "it is skipped at this size"}
    lines = structure_report({"structures": {"rivers": [river], "lakes": [lake]}})
    panel.show_structures(lines)
    shown = [(str(label.cget("text")), str(label.cget("style"))) for label in panel.structure_lines]
    assert shown == [
        (river["message"], "Body.TLabel"), (lake["message"], "Body.TLabel"),
        ("WARNING: drawn lake Pond is not honoured: it is skipped at this size.",
         "Warning.TLabel"),
    ]
    assert panel.structure_title.winfo_manager() == "pack"
    # Hundreds of rivers held in inlets are counted; only those not honoured are named.
    dry = {**river, "name": "Dry", "honoured": False, "not_honoured_because": "it is dry"}
    panel.show_structures(structure_report({"structures": {"rivers": [river] * 30 + [dry]}}))
    assert [str(label.cget("text")) for label in panel.structure_lines] == [
        "30 of 31 drawn rivers are honoured; the build's manifest.json describes each.",
        "WARNING: drawn river Dry is not honoured: it is dry.",
    ]
    panel.show_structures(())
    assert panel.structure_lines == [] and panel.structure_title.winfo_manager() == ""


def test_planet_probe_describes_sea_land_climate_and_lakes(app: window.AppWindow) -> None:
    from map_maker.terrain.application.map_probes import PlanetProbe
    from map_maker.terrain.pipeline.planet_koppen import KOPPEN

    planet_app(app)
    run = app.world_workspace.planet_run
    assert run is not None
    result = run.result
    probe = PlanetProbe(result)
    lon, lat = np.rad2deg(result.mesh.lon), np.rad2deg(result.mesh.lat)
    sea, land = int(np.flatnonzero(~result.land)[0]), int(np.flatnonzero(result.land)[0])
    assert probe.describe(float(lon[sea]), float(lat[sea])).startswith("Sea")
    text = probe.describe(float(lon[land]), float(lat[land]))
    assert text.startswith("Ground") and "mm/yr" in text and "°C" in text
    assert any(f" {code} " in text for code in KOPPEN[1:])
    volcanoes = result.volcanoes
    if len(volcanoes):
        x, y, z = (float(c) for c in volcanoes.xyz[0])
        on_volcano = probe.describe(
            float(np.degrees(np.arctan2(y, x))), float(np.degrees(np.arcsin(z)))
        )
        assert "volcano" in on_volcano or "caldera" in on_volcano or "seamount" in on_volcano


def test_zoom_to_region_drills_down_in_the_map_and_reuses_cached_tiles(
    app: window.AppWindow, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from map_maker.terrain.domain.planet import RegionalSettings

    monkeypatch.setattr(world_ui, "user_tile_cache", lambda: tmp_path / "cache")
    monkeypatch.setattr(world_ui, "REGION_PIXELS", 160)
    coarse = RegionalSettings(
        spacing_km=40, process_area_km2=4_000, calibration_iterations=1, tile_km=1500,
        halo_km=200,
    )
    province = RegionalSettings(
        spacing_km=10, process_area_km2=2_400, calibration_iterations=1, tile_km=400,
        halo_km=100,
    )
    original = world_ui.region_window

    def coarse_window(*args: object, **kwargs: object) -> object:
        return original(*args, levels=(coarse, province), **kwargs)  # type: ignore[arg-type]

    monkeypatch.setattr(world_ui, "region_window", coarse_window)
    view = app.world_workspace
    view.region_workers = 1
    planet_app(app)
    maps = view.map_view
    assert str(maps.pick_button["state"]) == "normal"
    # Picking: click the map, then the region opens in the same view.
    maps.picking.set(True)
    maps._picking_changed()
    maps.region_radius.set("600 km")
    maps._hover_flat((0.5, 0.45))
    assert maps._pick_at is not None and "radius 600 km" in maps.inspection.get()
    x, y = maps.flat.to_canvas(0.5, 0.45)
    maps._click_flat((0.5, 0.45), SimpleNamespace(x=x, y=y, state=0))  # type: ignore[arg-type]
    assert view.busy and not maps.picking.get()
    wait(app)
    assert maps.level == 1 and len(maps.levels) == 1
    level = maps.levels[0]
    assert level.run.window.tiles and abs(level.run.window.radius_m - 600e3) < 1
    assert maps.display_layer.get() == "Planet atlas"
    assert str(maps.projection_input["state"]) == "disabled"
    maps.draw_now()
    assert maps.photo is not None
    assert "of centre" in maps.describe_at(0.5, 0.5)
    # Other regional maps render in the background and are kept.
    maps.set_layer("Planet topographic")
    settle(app, lambda: "topographic" in level.images)
    assert level.theme_id == "topographic" and maps.legend.get().startswith("Atlas-style")
    maps.set_layer("Planet plates")  # not available for a region
    assert maps.display_layer.get() == "Planet topographic"
    tiles = sorted((tmp_path / "cache").rglob("tile-*.npz"))
    stamps = [p.stat().st_mtime_ns for p in tiles]
    # Drill down again: a province inside the region, picked on the regional map.
    assert str(maps.pick_button["state"]) == "normal"
    assert maps.pick_button.cget("text") == "Zoom to province"
    maps.picking.set(True)
    maps._picking_changed()
    maps.region_radius.set("150 km")
    maps._hover_flat((0.5, 0.5))
    assert maps._pick_at is not None
    maps._click_flat((0.5, 0.5), SimpleNamespace(state=0))  # type: ignore[arg-type]
    wait(app)
    assert maps.level == 2 and [lvl.run.level for lvl in maps.levels] == [1, 2]
    assert maps.levels[1].title.startswith("Province")
    settle(app, lambda: maps.levels[1].theme_id == "topographic")  # keeps the shown map
    assert len(maps.crumbs.winfo_children()) == 5  # World / Region / Province
    assert "°" in maps.describe_at(0.5, 0.5)
    maps.go_to_level(1)
    maps.draw_now()  # the province is outlined on the region
    assert maps.level == 1 and len(maps.levels) == 2
    # Back to the world keeps its map; the region is outlined there.
    maps.go_to_level(0)
    assert maps.level == 0 and maps.display_layer.get() == "Planet atlas"
    assert str(maps.pick_button["state"]) == "normal"
    # The globe shows opened regions drawn in the shown map over it, deepest last.
    maps.projection.set("globe")
    maps.set_layer("Planet topographic")
    drapes = maps.globe.drapes
    assert [d.image for d in drapes] == [lvl.images["topographic"].image for lvl in maps.levels]
    window = maps.levels[1].run.window
    assert drapes[1].centre == window.centre
    assert drapes[1].angle_rad == pytest.approx(window.radius_m / window.planet_m)
    settle(app, lambda: globe_current(app))

    def outlines() -> int:
        """Overlay items drawn two pixels wide: region outlines."""
        widths: list[str] = [maps.globe.itemcget(item, "width")
                             for item in maps.globe.find_withtag("overlay")]
        return sum(1 for width in widths if float(width) == 2)

    assert outlines() >= 2  # the whole globe outlines the regions
    maps._hover_globe(window.centre)
    assert "of centre" not in maps.inspection.get()
    maps.globe.set_projection(MapProjection("globe", *window.centre, zoom=MAX_GLOBE_ZOOM))
    settle(app, lambda: globe_current(app))
    assert outlines() == 0  # zoomed in, their maps show instead
    # Hover reads the same pixel as the flat map, deepest drawn level first.
    from map_maker.terrain.application.map_probes import region_readout, window_lonlat

    point = window_lonlat(window, 0.52, 0.48)
    maps._hover_globe(point)
    assert maps.inspection.get() == "Province · " + region_readout(window, 0.52, 0.48)
    parent = level.run.window
    maps._hover_globe(window_lonlat(parent, 0.8, 0.5))
    assert maps.inspection.get() == "Region · " + region_readout(parent, 0.8, 0.5)
    # Smaller windows should distinguish neighbouring pixels even within a kilometre.
    fine = replace(window, radius_m=8000.0)
    assert "+50 m E" in region_readout(fine, 0.5, 0.5)
    assert "+150 m E" in region_readout(fine, 0.51, 0.5)
    # A 3D globe of the shown map carries the regional maps drawn in it, deepest last.
    maps.write_globe(tmp_path / "regions.glb", "Planet topographic")
    wait(app)
    model = read_glb((tmp_path / "regions.glb").read_bytes())
    materials = [material["name"] for material in model.document["materials"]]
    assert materials[3:] == ["regional map 1", "regional map 2"]
    assert "with 2 regional maps" in view.status.get()
    maps.set_layer("Planet atlas")
    maps.projection.set("equirectangular")
    maps.refresh()
    lon, lat = level.run.window.centre
    view.zoom_region(lon, lat, 600)
    wait(app)
    assert tiles and [p.stat().st_mtime_ns for p in tiles] == stamps
    view.export_region(maps.levels[0].run, tmp_path / "region")
    wait(app)
    assert (tmp_path / "region" / "manifest.json").exists()
    # A new planet clears regional levels made from the old one.
    assert view.planet_run is not None
    maps.set_planet(replace(view.planet_run), maps.probe)
    assert maps.level == 0 and not maps.levels


def short_of_memory(monkeypatch: pytest.MonkeyPatch, answers: list[bool]) -> list[str]:
    """The machine has 1 MiB free; the "Build anyway" dialog gives ``answers`` in turn."""
    from map_maker.terrain.application import build_memory

    monkeypatch.setattr(build_memory, "available_memory_bytes", lambda: 2**20)
    asked: list[str] = []

    def ask(_parent: object, message: str) -> bool:
        asked.append(message)
        return answers.pop(0)

    monkeypatch.setattr(world_ui, "ask_build_anyway", ask)
    return asked


def test_planet_generation_asks_before_starting_without_enough_memory(
    app: window.AppWindow, monkeypatch: pytest.MonkeyPatch
) -> None:
    view = app.world_workspace
    view.load_world(EXAMPLES / "four-shores.world.json")
    wait(app)
    asked = short_of_memory(monkeypatch, [False, True])
    view.generate_planet(SMALL)
    wait(app)
    assert len(asked) == 1 and "only 0.0 GiB is available" in asked[0]
    assert view.planet_run is None and "not enough memory" in view.status.get()
    view.generate_planet(SMALL)  # this time the user chooses Build anyway
    wait(app)
    assert len(asked) == 2 and view.planet_run is not None


def test_zoom_asks_before_starting_without_enough_memory(
    app: window.AppWindow, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    from map_maker.terrain.pipeline.control import GenerationCancelled

    monkeypatch.setattr(world_ui, "user_tile_cache", lambda: tmp_path / "cache")
    view = app.world_workspace
    view.region_workers = 1
    planet_app(app)
    asked = short_of_memory(monkeypatch, [False, True])
    view.zoom_region(10.0, 20.0, 300)
    wait(app)
    assert len(asked) == 1 and "regional build" in asked[0] and not view.map_view.levels
    assert not (tmp_path / "cache").exists()
    started: list[object] = []

    original = world_ui.region_window

    def window_stub(*args: object, **kwargs: object) -> object:
        if not kwargs["low_memory_ok"]:
            return original(*args, **kwargs)  # type: ignore[arg-type]  # refuses
        started.append(kwargs["low_memory_ok"])
        raise GenerationCancelled

    monkeypatch.setattr(world_ui, "region_window", window_stub)
    view.zoom_region(10.0, 20.0, 300)  # Build anyway: the build starts without a check
    wait(app)
    assert len(asked) == 2 and started == [True]


def test_build_anyway_dialog_answers_by_its_buttons(app: window.AppWindow) -> None:
    from tkinter import ttk

    from map_maker.terrain.ui_components import ask_build_anyway

    def press(label: str) -> None:
        dialogs = [w for w in app.root.winfo_children() if isinstance(w, tk.Toplevel)]
        assert len(dialogs) == 1
        pending: list[tk.Misc] = [dialogs[0]]
        while pending:
            widget = pending.pop()
            if isinstance(widget, ttk.Button) and widget.cget("text") == label:
                widget.invoke()
                return
            pending.extend(widget.winfo_children())
        raise AssertionError(f"No {label} button.")

    for label, expected in (("Build anyway", True), ("Cancel", False)):
        app.root.after(50, press, label)
        assert ask_build_anyway(app.root, "This build needs more memory.") is expected
