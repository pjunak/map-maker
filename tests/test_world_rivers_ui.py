# pyright: reportPrivateUsage=false, reportUnknownMemberType=false
"""Drawing, editing and checking rivers in the Geology step, and the build's river report."""

import time
import tkinter as tk
from collections.abc import Iterator
from dataclasses import replace
from pathlib import Path
from typing import cast

import pytest
from test_world_geology_ui import click, edit, gesture, near, on_canvas, reply, wait

from map_maker.terrain import window, world_geology_ui
from map_maker.terrain.adapters.world_geology import write_geology
from map_maker.terrain.application.structure_report import structure_report
from map_maker.terrain.application.world import open_world
from map_maker.terrain.application.world_geology import open_geology
from map_maker.terrain.domain.geometry import Point2D
from map_maker.terrain.domain.world_structures import DrawnRiver, great_circle_line, river_outlets
from map_maker.terrain.ui_style import MAP_WARNING
from map_maker.terrain.world_geology_ui import GeologyEditor
from map_maker.terrain.world_river_ui import CAPTURE_WARNING, RIVERS, RiverForm

EXAMPLES = Path(__file__).parents[1] / "examples/world"
# On the four-shores example (see test_world_rivers.py): a trunk to the north coast, a
# tributary whose mouth is clicked on the trunk's second point, and a short river.
TRUNK = ((60.0, 60.0), (100.0, 62.0), (130.0, 58.0), (150.0, 56.0))
BRANCH = ((120.0, 85.0), (115.0, 72.0), (100.0, 62.0))
SHORT = ((264.5, 88.0), (268.0, 88.0))


@pytest.fixture
def app() -> Iterator[window.AppWindow]:
    try:
        root = tk.Tk()
    except tk.TclError as error:
        pytest.skip(f"Tk unavailable: {error}")
    root.withdraw()
    application = window.AppWindow(root)
    application.world_workspace.accept_world(
        open_world(EXAMPLES / "four-shores.world.json"), EXAMPLES / "four-shores.world.json"
    )
    yield application
    if not application._closed:
        application._close()


def shown(app: window.AppWindow, path: Path | None = None) -> GeologyEditor:
    app.root.deiconify()
    app.root.geometry("1160x760")
    editor = edit(app, path)
    app.root.update()
    editor.canvas.draw_now()
    return editor


def form(editor: GeologyEditor) -> RiverForm:
    river_form = editor.structure_forms[RIVERS.key]
    assert isinstance(river_form, RiverForm)
    return river_form


def draw_river(
    editor: GeologyEditor, points: tuple[Point2D, ...], name: str | None = None,
) -> None:
    """Click a river's points on the map, name it and finish it (Apply changes)."""
    editor.start_drawing(kind=RIVERS)
    for point in points:
        click(editor, point)
    if name is not None:
        form(editor).name.set(name)
    editor.apply()
    wait(editor)
    assert any(r.name == (name or "River 1") for r in editor.recipe.rivers), editor.status.get()


def option(canvas: tk.Canvas, item: int, name: str) -> str:
    return cast(str, canvas.itemcget(item, name))


def river(editor: GeologyEditor, name: str) -> DrawnRiver:
    return next(r for r in editor.recipe.rivers if r.name == name)


def test_drawing_a_river_and_a_tributary(app: window.AppWindow) -> None:
    editor = shown(app)
    editor.start_drawing(kind=RIVERS)
    assert editor.region_title.get() == "New river" and form(editor).name.get() == "River 1"
    assert editor.structure_part.winfo_manager() == "pack"
    assert editor.land_part.winfo_manager() == "" and editor.identity.winfo_manager() == ""
    assert form(editor).ends.get().startswith("Click its points")
    assert form(editor).limits.get().startswith("At the chosen build size (200,000 nodes")
    for point in (*TRUNK[:2], (140.0, 80.0)):
        click(editor, point)
    assert editor._draft is not None and len(editor._draft) == 3
    editor.canvas.focus_force()
    editor.canvas.event_generate("<BackSpace>")  # removes the last point, as for a province
    assert len(editor._draft) == 2
    for point in TRUNK[2:]:
        click(editor, point)
    editor.canvas.event_generate("<Return>")
    wait(editor)
    trunk = river(editor, "River 1")
    assert len(trunk.vertices) == 4
    assert all(near(a, b, 1.0) for a, b in zip(trunk.vertices, TRUNK, strict=True))
    assert editor._selected == trunk.id and editor.tree.parent(trunk.id) == "rivers"
    assert editor.region_title.get() == "River: River 1"
    assert form(editor).ends.get() == "Ends in the sea." and form(editor).standing.get() == ""
    assert len(editor._undo) == 1 and editor.dirty and "1 river" in editor.summary()
    # The tributary's last click lands beside the trunk and joins its line.
    draw_river(editor, BRANCH, "Branch")
    branch = river(editor, "Branch")
    assert river_outlets(editor.recipe.rivers, editor.world.project.frame)[branch.id] == trunk.id
    assert form(editor).ends.get() == "Ends on River 1: a tributary of it."
    assert editor.tree.item(branch.id, "text") == "Branch · ends on River 1"
    assert editor.tree.item(trunk.id, "text") == "River 1 · to the sea"
    assert len(editor._undo) == 2


def test_a_rivers_points_move_insert_and_delete_down_to_two(app: window.AppWindow) -> None:
    editor = shown(app)
    draw_river(editor, TRUNK, "Trunk")
    history = [editor.recipe]
    vertices = river(editor, "Trunk").vertices
    # Move: one undo step, resolved on release.
    gesture(editor, on_canvas(editor, vertices[1]), on_canvas(editor, (100.0, 66.0)))
    moved = river(editor, "Trunk").vertices
    assert near(moved[1], (100.0, 66.0)) and moved[0] == vertices[0]
    assert len(editor._undo) == 2
    history.append(editor.recipe)
    # Insert: a click on a leg, off the handles, adds a point there.
    middle = ((moved[2][0] + moved[3][0]) / 2, (moved[2][1] + moved[3][1]) / 2)
    gesture(editor, on_canvas(editor, middle))
    assert len(river(editor, "Trunk").vertices) == 5
    history.append(editor.recipe)
    # Delete down to two points with the Delete key, and no further.
    editor.canvas.focus_force()
    for count in (4, 3, 2):
        x, y = on_canvas(editor, river(editor, "Trunk").vertices[1])
        editor.canvas.event_generate("<Motion>", x=x, y=y)
        editor.canvas.event_generate("<Delete>")
        wait(editor)
        assert len(river(editor, "Trunk").vertices) == count
        history.append(editor.recipe)
    steps = len(editor._undo)
    x, y = on_canvas(editor, river(editor, "Trunk").vertices[0])
    editor.canvas.event_generate("<Motion>", x=x, y=y)
    editor.canvas.event_generate("<Delete>")
    assert "A line keeps at least 2 points." in editor.status.get()
    assert len(river(editor, "Trunk").vertices) == 2 and len(editor._undo) == steps
    for expected in reversed(history[:-1]):
        editor.undo()
        assert editor.recipe == expected
    editor.redo()
    assert editor.recipe == history[1]


def test_renaming_and_removing_rivers_are_one_undo_step_each(app: window.AppWindow) -> None:
    editor = shown(app)
    draw_river(editor, TRUNK, "Trunk")
    draw_river(editor, BRANCH, "Branch")
    steps = len(editor._undo)
    editor.tree.selection_set(river(editor, "Trunk").id)
    editor.update()
    form(editor).name.set("Branch")
    editor.apply()
    assert editor.status.get() == "River names must be unique." and editor.form_dirty
    form(editor).name.set("Greatwater")
    editor.apply()
    wait(editor)
    assert river(editor, "Greatwater") and len(editor._undo) == steps + 1
    assert editor.tree.item(river(editor, "Branch").id, "text") == "Branch · ends on Greatwater"
    # The trunk cannot go while a tributary ends on it.
    before = editor.recipe
    editor.delete()
    wait(editor)
    assert editor.recipe == before
    assert editor.status.get() == (
        "Branch: a river must end in the sea, in a drawn lake or on another river."
    )
    editor.tree.selection_set(river(editor, "Branch").id)
    editor.update()
    editor.delete()
    wait(editor)
    assert [r.name for r in editor.recipe.rivers] == ["Greatwater"]
    assert editor._selected.startswith("continent:") and len(editor._undo) == steps + 2
    editor.undo()
    assert editor.recipe == before
    editor.undo()
    assert [r.name for r in editor.recipe.rivers] == ["Trunk", "Branch"]


@pytest.mark.parametrize(("points", "message"), [
    (((300.0, 100.0), (180.0, 90.0)), "River 1: a river must start on land."),
    (((100.0, 60.0), (150.0, 140.0), (240.0, 150.0), (260.0, 160.0)),
     "River 1: a river must run on land to its mouth; it crosses the sea near"),
    (((60.0, 60.0), (100.0, 60.0)),
     "River 1: a river must end in the sea, in a drawn lake or on another river."),
    (((60.0, 60.0),), "River 1: a river needs 2-256 points."),
])
def test_a_river_the_world_refuses_stays_a_draft_with_the_reason(
    app: window.AppWindow, points: tuple[Point2D, ...], message: str,
) -> None:
    editor = edit(app)
    before = editor.recipe
    editor.start_drawing(kind=RIVERS)
    editor._draft = list(points)
    editor.apply()
    wait(editor)
    assert editor.status.get().startswith(message)
    assert editor.recipe == before and editor._draft == list(points)
    editor.revert()
    assert editor._draft is None and editor.recipe == before


def test_crossings_and_loops_are_refused_with_their_messages(app: window.AppWindow) -> None:
    editor = shown(app)
    draw_river(editor, TRUNK, "Trunk")
    draw_river(editor, BRANCH, "Branch")
    accepted, steps = editor.recipe, len(editor._undo)
    editor.start_drawing(kind=RIVERS)
    editor._draft = [(125.0, 75.0), (125.0, 30.0)]
    editor.apply()
    wait(editor)
    assert editor.status.get() == "Trunk and River 1 cross; a river may only end on another."
    assert editor.recipe == accepted and editor._draft is not None
    editor.revert()
    # Dragging the trunk's mouth onto its tributary would make them flow into each other.
    trunk = river(editor, "Trunk")
    editor.tree.selection_set(trunk.id)
    editor.update()
    gesture(editor, on_canvas(editor, trunk.vertices[-1]), on_canvas(editor, BRANCH[1]))
    assert editor.recipe == accepted and editor.handles.preview is None
    status = editor.status.get()
    assert status.startswith("River edit undone: ") and "a river cannot flow into itself" in status
    assert len(editor._undo) == steps


def test_the_limits_and_marks_follow_the_chosen_build_size(app: window.AppWindow) -> None:
    editor = shown(app)
    panel = app.world_workspace.planet_panel
    draw_river(editor, SHORT, "Short")
    short = river(editor, "Short")
    assert form(editor).standing.get() == "" and "155 km" in form(editor).limits.get()
    assert form(editor).standing_label.winfo_manager() == ""
    assert CAPTURE_WARNING.startswith("A river drawn against the land's natural drainage")
    panel.detail_preset.set("Quick")
    standing = form(editor).standing.get()
    assert standing.startswith("Not enforced at 50,000 nodes: it is ") and "needs" in standing
    assert form(editor).standing_label.winfo_manager() == "pack"
    assert "309 km" in form(editor).limits.get()
    assert editor.tree.item(short.id, "text").endswith("not enforced at this size")
    # On the map, unselected, it is dashed in the warning colour and names the size.
    editor.tree.selection_set("ocean")
    editor.update()
    editor.canvas.draw_overlay()
    canvas = editor.canvas
    marked = [i for i in canvas.find_all()
              if str(canvas.type(i)) == "line" and option(canvas, i, "fill") == MAP_WARNING]
    assert marked and all(option(canvas, i, "dash") for i in marked)
    labels = [option(canvas, i, "text") for i in canvas.find_all()
              if str(canvas.type(i)) == "text"]
    assert any(label.startswith("Short · needs ") for label in labels)
    panel.detail_preset.set("Standard")
    assert editor.tree.item(short.id, "text") == "Short · to the sea"
    canvas.draw_overlay()
    assert not [i for i in canvas.find_all() if str(canvas.type(i)) != "image"
                and option(canvas, i, "fill") == MAP_WARNING]


def test_a_click_near_a_river_selects_it_before_the_province_under_it(
    app: window.AppWindow,
) -> None:
    editor = shown(app)
    draw_river(editor, TRUNK, "Trunk")
    editor.start_drawing()
    editor.values["name"].set("Lowland")
    editor.values["priority"].set("10")
    editor._draft = [(90.0, 52.0), (140.0, 52.0), (140.0, 72.0), (90.0, 72.0)]
    editor.apply()
    wait(editor)
    province = editor._selected
    assert province.startswith("province-")
    # A point on the drawn great-circle leg between the trunk's second and third points.
    leg = great_circle_line(editor.world.project.frame, TRUNK[1:3], 25.0)
    click(editor, leg[len(leg) // 2])
    assert editor._selected == river(editor, "Trunk").id
    click(editor, (115.0, 69.0))
    assert editor._selected == province


def test_saving_and_reopening_keeps_every_field(
    app: window.AppWindow, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    from geology_structures import full_recipe

    full = full_recipe()
    rivers = (  # in ID order, as the recipe file stores them
        DrawnRiver("river-branch", "Branch", BRANCH),
        DrawnRiver("river-trunk", "Trunk", TRUNK),
    )
    recipe = replace(full, rivers=rivers)
    path = tmp_path / "rivers.geology.json"
    write_geology(recipe, path, None)
    editor = shown(app, path)
    assert editor.recipe == recipe and editor.structure_problem is None
    editor.tree.selection_set("river-branch")
    editor.update()
    assert form(editor).ends.get() == "Ends on Trunk: a tributary of it."
    form(editor).name.set("Brook")
    editor.apply()
    wait(editor)
    monkeypatch.setattr(world_geology_ui.filedialog, "asksaveasfilename", reply(str(path)))
    editor.save()
    wait(editor)
    assert not editor.dirty
    app.world_workspace.stop_geology()
    saved = open_geology(path).coverage.recipe
    assert saved.rivers == (replace(rivers[0], name="Brook"), rivers[1])
    assert (saved.sea, saved.provinces, saved.ranges, saved.lakes, saved.defaults) == (
        full.sea, full.provinces, full.ranges, full.lakes, full.defaults
    )


def test_a_recipe_whose_rivers_the_world_refuses_opens_and_says_why(
    app: window.AppWindow, tmp_path: Path,
) -> None:
    from geology_structures import full_recipe

    path = tmp_path / "full.geology.json"
    write_geology(full_recipe(), path, None)
    editor = edit(app, path)
    problem = "Silverrun: a river must end in the sea, in a drawn lake or on another river."
    assert editor.structure_problem == problem and problem in editor.status.get()
    editor.tree.selection_set("river-brook")
    editor.update()
    assert form(editor).standing.get() == (
        f"A build would refuse the drawn rivers and lakes: {problem}"
    )


def test_the_generate_step_shows_the_report_and_warns_of_a_river_not_honoured(
    app: window.AppWindow,
) -> None:
    from map_maker.terrain.domain.planet import PlanetSettings

    view = app.world_workspace
    editor = edit(app)
    editor.start_drawing(kind=RIVERS)
    form(editor).name.set("Trunk")
    editor._draft = list(TRUNK)
    editor.apply()
    wait(editor)
    editor.start_drawing(kind=RIVERS)
    form(editor).name.set("Short")
    editor._draft = list(SHORT)
    editor.apply()
    wait(editor)
    assert len(editor.recipe.rivers) == 2
    view.generate_planet(PlanetSettings(nodes=6_000, duration_myr=4.0, step_kyr=250.0,
                                        climate_passes=0))
    deadline = time.monotonic() + 180
    while view.busy and time.monotonic() < deadline:
        app.root.update()
        time.sleep(0.02)
    run = view.planet_run
    assert run is not None
    report = structure_report(run.result.metrics)
    panel = view.planet_panel
    shown_text = [str(label.cget("text")) for label in panel.structure_lines]
    assert shown_text == [
        *(line.message for line in report), *(line.warning for line in report if line.warning)
    ]
    short = next(line for line in report if line.name == "Short")
    assert short.message.startswith("Short is not enforced at this size")
    assert short.warning is not None and short.warning.startswith(
        "WARNING: drawn river Short is not honoured: it is not enforced at this size"
    )
    warnings = [
        label for label in panel.structure_lines if str(label.cget("style")) == "Warning.TLabel"
    ]
    assert [str(label.cget("text")) for label in warnings] == [
        line.warning for line in report if line.warning
    ]
    assert panel.structure_title.winfo_manager() == "pack"
    honoured = sum(line.warning is None for line in report)
    assert f"Drawn rivers: {honoured} of 2 honoured" in view.result_panel.detail.get()
    # Inputs changing clears the report with the planet.
    view._clear_planet()
    assert panel.structure_lines == [] and panel.structure_title.winfo_manager() == ""
