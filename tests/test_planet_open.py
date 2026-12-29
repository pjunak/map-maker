# pyright: reportPrivateUsage=false, reportUnknownMemberType=false
# pyright: reportUnknownArgumentType=false, reportUnknownVariableType=false
"""A stored planet build opened as a planet again: the same fields, maps and regional
parents as when it was generated, and in the app a planet to explore without generating."""

import tkinter as tk
from collections.abc import Callable, Iterator
from dataclasses import fields, is_dataclass, replace
from functools import partial
from pathlib import Path
from typing import Any, cast

import numpy as np
import pytest
from PIL import Image
from test_planet_ui import settle, wait

from map_maker.terrain import window, world_ui
from map_maker.terrain.adapters.map_overlays import OverlaySource
from map_maker.terrain.adapters.planet_load import read_planet_parent, read_planet_result
from map_maker.terrain.adapters.world_geology import read_geology
from map_maker.terrain.adapters.world_wonders import read_wonders
from map_maker.terrain.application import build_memory, planet
from map_maker.terrain.application.planet import (
    PlanetRun,
    apply_wonders,
    export_planet,
    generate_planet_run,
    open_planet_run,
    planet_identity,
    with_names,
)
from map_maker.terrain.application.wonder_suggestions import suggest
from map_maker.terrain.application.world import open_world
from map_maker.terrain.domain.planet import PlanetSettings
from map_maker.terrain.domain.wonders import WonderSettings
from map_maker.terrain.pipeline.planet import PlanetResult
from map_maker.terrain.pipeline.planet_regional import RegionalParent

EXAMPLES = Path(__file__).parents[1] / "examples/world"
SMALL = PlanetSettings(nodes=6_000, duration_myr=4.0, step_kyr=250.0, climate_passes=1)


@pytest.fixture(scope="module")
def stored(tmp_path_factory: pytest.TempPathFactory) -> tuple[PlanetRun, Path]:
    """A generated planet with geology, placed and random wonders, and its build."""
    run = generate_planet_run(
        open_world(EXAMPLES / "four-shores.world.json").project,
        read_geology(EXAMPLES / "four-shores.geology.json")[0], SMALL,
        wonder_settings=WonderSettings(("crater", "chasm")),
        wonders=read_wonders(EXAMPLES / "four-shores.wonders.json")[0],
    )
    folder = tmp_path_factory.mktemp("stored") / "planet"
    export_planet(run, folder, width=256, maps=("relief",))
    return run, folder


def differences(a: Any, b: Any, path: str = "") -> list[str]:
    """Where two nested values differ, stored precision (float32) allowed."""
    if type(a) is not type(b):
        return [f"{path}: {type(a).__name__} and {type(b).__name__}"]
    if isinstance(a, np.ndarray):
        if a.shape != b.shape:
            return [f"{path}: {a.shape} and {b.shape}"]
        same = (np.allclose(a, b, rtol=1e-5, atol=1e-5, equal_nan=True)
                if a.dtype.kind == "f" else np.array_equal(a, b))
        return [] if same else [f"{path}: {float(np.mean(a != b)):.3g} of the values"]
    if is_dataclass(a):
        return [d for f in fields(a)
                for d in differences(getattr(a, f.name), getattr(b, f.name), f"{path}.{f.name}")]
    if isinstance(a, tuple):
        if len(a) != len(b):
            return [f"{path}: {len(a)} and {len(b)} items"]
        return [d for k, (p, q) in enumerate(zip(a, b, strict=True))
                for d in differences(p, q, f"{path}[{k}]")]
    if isinstance(a, float):
        return [] if np.isclose(a, b, rtol=1e-5, equal_nan=True) else [path]
    return [] if a == b else [path]


def test_a_stored_planet_opens_as_it_was_generated(stored: tuple[PlanetRun, Path]) -> None:
    run, folder = stored
    opened = open_planet_run(folder, preview_width=256)
    result = opened.result
    # A build does not keep these: seasonal winds, lake inflows, the regions' masks and
    # parts of the forcing that only the generation itself reads.
    unkept = (".climate.season_wind", ".lakes.inflow_m3_yr", ".regions", ".forcing.procedural",
              ".forcing.shield_rock", ".forcing.highland", ".flow.order", ".lakes.flow.order")
    found = [d for d in differences(run.result, result) if not d.startswith(unkept)]
    assert not found
    # The order is free among branches, but visits the same nodes, receivers first.
    order = result.flow.order
    assert np.array_equal(np.sort(order), np.sort(run.result.flow.order))
    place = np.full(result.mesh.size, -1)  # outlets are in no order
    place[order] = np.arange(len(order))
    assert np.all(place[result.flow.receiver[order]] < place[order])
    assert opened.base_sha256 == run.base_sha256
    assert opened.maps.labels == run.maps.labels
    for label in run.maps.labels:
        ours = np.asarray(opened.maps.draw(label).convert("RGB"), np.int16)
        theirs = np.asarray(
            replace(run, maps=type(run.maps)(run.result, 256, 2000.0)).maps.draw(label)
            .convert("RGB"), np.int16)
        assert np.mean(np.abs(ours - theirs)) < 0.5, label


def test_the_pictures_of_a_build_are_shown_not_drawn_again(
    stored: tuple[PlanetRun, Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    _, folder = stored
    opened = open_planet_run(folder, preview_width=256, shown=("Planet relief",))
    with Image.open(folder / "relief.png") as picture:
        kept = np.asarray(picture.convert("RGB"))
    shown = opened.maps.image("Planet relief")
    assert shown is not None and np.array_equal(np.asarray(shown), kept)
    # Too narrow for the app: every map is drawn at the app's width.
    monkeypatch.setattr(planet, "DEFAULT_PREVIEW_WIDTH", 512)
    assert open_planet_run(folder).maps.draw("Planet relief").size == (512, 256)
    # Opening is refused like a build when memory is short, unless told to go ahead.
    monkeypatch.setattr(build_memory, "available_memory_bytes", lambda: 10**6)
    with pytest.raises(build_memory.NotEnoughMemory, match="planet opening"):
        open_planet_run(folder, preview_width=256)
    assert open_planet_run(folder, preview_width=256, low_memory_ok=True).opened is not None


def test_an_opened_planet_zooms_like_its_build(stored: tuple[PlanetRun, Path]) -> None:
    _, folder = stored
    opened = read_planet_result(folder)
    loaded = read_planet_parent(folder)
    # Tiles are cached beside the build under its base, so their parent must be the same.
    assert (opened.build_sha256, opened.base_sha256) == (loaded.build_sha256, loaded.base_sha256)
    assert not differences(opened.tiles, loaded.tiles)
    assert not differences(RegionalParent.from_result(opened.result), loaded.parent)


def test_an_opened_planet_says_what_it_cannot_do(
    stored: tuple[PlanetRun, Path], tmp_path: Path
) -> None:
    opened = open_planet_run(stored[1], preview_width=256)
    assert opened.opened is not None and planet_identity(opened) == opened.opened.build_sha256
    for refused in (
        partial(apply_wonders, opened, WonderSettings(), None),
        partial(export_planet, opened, tmp_path / "again"),
        partial(suggest, opened, ("crater",)),
    ):
        with pytest.raises(ValueError, match="Generate the planet again"):
            refused()
    assert not (tmp_path / "again").exists()
    with pytest.raises(ValueError, match="not a completed planet build"):
        open_planet_run(tmp_path)


def test_new_names_give_the_planet_of_the_renamed_world(stored: tuple[PlanetRun, Path]) -> None:
    project = open_world(EXAMPLES / "four-shores.world.json").project
    continents = (replace(project.continents[0], name="Vysočina"), *project.continents[1:])
    renamed = replace(project, name="Jiný svět", continents=continents)
    plain = generate_planet_run(project, None, SMALL)
    again = generate_planet_run(renamed, None, SMALL)
    named = with_names(plain, renamed)
    assert (named.base_sha256, named.inputs) == (again.base_sha256, again.inputs)
    assert not differences(again.result, named.result)
    assert with_names(plain, project) is plain
    with pytest.raises(ValueError, match="more than its names"):
        with_names(plain, replace(renamed, coast_detail_km=50.0))
    with pytest.raises(ValueError, match="opened from a build"):
        with_names(open_planet_run(stored[1], preview_width=256), renamed)


class Source:
    """A history that says which planet build it was made on."""

    source = "history"
    name = "test.history"
    years = (1, 100)
    layer_ids = ()

    def __init__(self, planet_sha256: str | None) -> None:
        self.planet_sha256 = planet_sha256


@pytest.fixture
def asked(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """The questions and errors shown; a question is answered by its first letter in
    ``answers`` (see ``answer``)."""
    shown: list[str] = []

    def error(_title: str, message: str, **_options: object) -> None:
        shown.append(message)

    monkeypatch.setattr(world_ui.messagebox, "showerror", error)
    return shown


@pytest.fixture
def app(asked: list[str]) -> Iterator[tuple[window.AppWindow, list[str | None]]]:
    try:
        root = tk.Tk()
    except tk.TclError as error:
        pytest.skip(f"Tk unavailable: {error}")
    root.geometry("1200x800")
    root.withdraw()
    built_on: list[str | None] = []

    def opener(_path: Path, _result: PlanetResult) -> OverlaySource:
        return cast(OverlaySource, Source(built_on[-1]))

    application = window.AppWindow(root, overlays=opener)
    root.update()
    yield application, built_on
    if not application._closed:
        application._close()


def answer(monkeypatch: pytest.MonkeyPatch, asked: list[str], reply: bool | None) -> None:
    def ask(title: str, _message: str, **_options: object) -> bool | None:
        asked.append(title)
        return reply

    monkeypatch.setattr(world_ui.messagebox, "askyesnocancel", ask)


def test_the_app_opens_a_stored_planet(
    app: tuple[window.AppWindow, list[str | None]], stored: tuple[PlanetRun, Path],
    asked: list[str],
) -> None:
    application, built_on = app
    view = application.world_workspace
    view.load_planet(stored[1])
    wait(application)
    run = view.planet_run
    assert not asked and run is not None and run.opened is not None
    assert view.step == "explore" and not view.unsaved
    assert "geology recipe and wonders" in view.status.get()
    # The Generate step holds what made it, and says that it cannot name this size.
    panel = view.planet_panel
    assert panel.seed.get() == str(SMALL.seed) and panel.wonder_settings().random == (
        "crater", "chasm")
    assert "6,000 mesh nodes" in panel.message.get()
    settle(application, lambda: view.map_view.current_image() is not None)
    assert str(view.result_panel.export_button.cget("state")) == "disabled"
    # Names are labels: a new one keeps the planet, a new size does not.
    view.values["name"].set("Renamed")
    assert view.planet_run is run
    # A history built on another build is refused; one on this build opens.
    built_on.append("0" * 64)
    view.map_view.open_history(stored[1])
    wait(application)
    assert view.map_view.overlay_scene is None and "another planet build" in asked.pop()
    view.values["radius"].set("5000")
    assert view.planet_run is None


def test_the_app_asks_before_losing_a_generated_planet(
    app: tuple[window.AppWindow, list[str | None]], asked: list[str],
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path,
) -> None:
    application, _ = app
    view = application.world_workspace
    view.load_world(EXAMPLES / "four-shores.world.json")
    wait(application)
    view.generate_planet(SMALL)
    view.values["name"].set("Named while generating")
    wait(application)
    run = view.planet_run
    assert run is not None and run.base is not None
    view.values["name"].set("Four shores")  # as saved, so only the planet can be lost
    view._saved_signature = view._signature()
    went: list[int] = []
    answer(monkeypatch, asked, None)
    view.guard(lambda: went.append(1))
    assert asked == ["Keep this planet?"] and not went
    answer(monkeypatch, asked, True)

    def choose(_parent: object) -> Path:
        return tmp_path / "kept"

    monkeypatch.setattr(world_ui, "choose_planet_folder", choose)
    monkeypatch.setattr(world_ui, "DEFAULT_RASTER_WIDTH", 256)
    view.guard(lambda: went.append(2))
    wait(application)
    assert went == [2] and (tmp_path / "kept" / "manifest.json").is_file()
    asked.clear()
    view.guard(lambda: went.append(3))  # stored by now: nothing to ask
    assert went == [2, 3] and not asked
    # Applying wonders makes a planet that no build has.
    view.apply_wonders()
    wait(application)
    answer(monkeypatch, asked, False)
    view.guard(lambda: went.append(4))
    assert went == [2, 3, 4] and asked == ["Keep this planet?"]


def test_a_failed_image_save_keeps_the_old_file(
    app: tuple[window.AppWindow, list[str | None]], asked: list[str], tmp_path: Path
) -> None:
    application, _ = app
    maps = application.world_workspace.map_view
    target = tmp_path / "map.png"

    def broken() -> Image.Image:
        raise ValueError("cannot draw")

    good: Callable[[], Image.Image] = lambda: Image.new("RGB", (4, 4), "red")  # noqa: E731
    maps.save_image(target, good)
    wait(application)
    kept = target.read_bytes()
    maps.save_image(target, broken)
    wait(application)
    assert target.read_bytes() == kept and asked == ["cannot draw"]
    assert list(tmp_path.iterdir()) == [target]
