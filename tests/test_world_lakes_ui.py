# pyright: reportPrivateUsage=false, reportUnknownMemberType=false
"""Drawing, editing and checking lakes in the Geology step, and rivers that meet them."""

import tkinter as tk
from collections.abc import Iterator
from dataclasses import replace
from math import cos, pi, sin
from pathlib import Path
from typing import cast

import pytest
from test_world_geology_ui import click, edit, gesture, near, on_canvas, reply, wait
from test_world_rivers_ui import form as river_form
from test_world_rivers_ui import shown

from map_maker.terrain import window, world_geology_ui
from map_maker.terrain.adapters.world_geology import write_geology
from map_maker.terrain.application.world import open_world
from map_maker.terrain.application.world_geology import open_geology
from map_maker.terrain.domain.geometry import Point2D
from map_maker.terrain.domain.world_structures import MAX_LAKES, DrawnLake, DrawnRiver
from map_maker.terrain.ui_style import MAP_LAKE, MAP_WARNING
from map_maker.terrain.world_geology_ui import GeologyEditor
from map_maker.terrain.world_lake_ui import ALWAYS_FULL, LAKES, LakeForm
from map_maker.terrain.world_river_ui import RIVERS

EXAMPLES = Path(__file__).parents[1] / "examples/world"
# On the four-shores example: a lake of about 386,000 km² that every preset builds, and
# one of about 12,000 km² that needs 360,000 nodes, with a river ending in it.
POOL = ((120.0, 95.0), (126.0, 95.0), (126.0, 100.0), (120.0, 100.0))
TINY = ((108.0, 78.0), (109.0, 78.0), (109.0, 79.0), (108.0, 79.0))
FEEDER = ((95.0, 85.0), (108.5, 78.5))
# A long river to the sea through an always-full lake on its middle bend (as in
# test_planet_drawn_lakes.py).
IRONFLOW = ((125.0, 100.0), (165.0, 88.0), (200.0, 90.0), (232.0, 100.0), (246.0, 112.0))
GLASSMERE = tuple(
    (200.0 + 2.0 * cos(t), 90.5 + 1.5 * sin(t)) for t in (2 * pi * k / 12 for k in range(12))
)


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


def form(editor: GeologyEditor) -> LakeForm:
    lake_form = editor.structure_forms[LAKES.key]
    assert isinstance(lake_form, LakeForm)
    return lake_form


def lake(editor: GeologyEditor, name: str) -> DrawnLake:
    return next(item for item in editor.recipe.lakes if item.name == name)


def draw_lake(
    editor: GeologyEditor, points: tuple[Point2D, ...], name: str, *, full: bool = False,
) -> None:
    """Draft a lake's corners, name it and apply; it must be accepted."""
    editor.start_drawing(kind=LAKES)
    editor._draft = list(points)
    form(editor).name.set(name)
    form(editor).always_full.set(full)
    editor.apply()
    wait(editor)
    assert any(item.name == name for item in editor.recipe.lakes), editor.status.get()


def draw_river(editor: GeologyEditor, points: tuple[Point2D, ...], name: str) -> None:
    editor.start_drawing(kind=RIVERS)
    editor._draft = list(points)
    river_form(editor).name.set(name)
    editor.apply()
    wait(editor)
    assert any(r.name == name for r in editor.recipe.rivers), editor.status.get()


def option(canvas: tk.Canvas, item: int, name: str) -> str:
    return cast(str, canvas.itemcget(item, name))


def test_drawing_a_lake_by_clicks_lists_it_and_counts_it(app: window.AppWindow) -> None:
    editor = shown(app)
    editor.start_drawing(kind=LAKES)
    assert editor.region_title.get() == "New lake" and form(editor).name.get() == "Lake 1"
    assert editor.structure_part.winfo_manager() == "pack"
    assert form(editor).winfo_manager() == "pack"
    assert editor.structure_forms[RIVERS.key].winfo_manager() == ""
    assert form(editor).facts.get().startswith("Click at least three corners")
    assert form(editor).limits.get().startswith("At the chosen build size (200,000 nodes")
    assert str(form(editor).always_full_input.cget("text")) == ALWAYS_FULL
    for point in (*POOL[:3], (110.0, 110.0)):
        click(editor, point)
    assert editor._draft is not None and len(editor._draft) == 4
    editor.canvas.focus_force()
    editor.canvas.event_generate("<BackSpace>")
    click(editor, POOL[3])
    editor.canvas.event_generate("<Return>")
    wait(editor)
    pool = lake(editor, "Lake 1")
    assert all(near(a, b) for a, b in zip(pool.vertices, POOL, strict=True))
    assert not pool.always_full
    assert editor._selected == pool.id and editor.tree.parent(pool.id) == "lakes"
    assert editor.tree.item(pool.id, "text") == "Lake 1"
    assert editor.region_title.get() == "Lake: Lake 1"
    assert form(editor).facts.get().startswith("Its outline covers about ")
    assert form(editor).standing.get() == "" and form(editor).standing_label.winfo_manager() == ""
    assert len(editor._undo) == 1 and editor.summary() == "0 provinces · 1 lake · unsaved"
    # Unselected, it is drawn as a closed outline in the lake colour, with no arrow.
    editor.tree.selection_set("ocean")
    editor.update()
    editor.canvas.draw_overlay()
    canvas = editor.canvas
    outlines = [i for i in canvas.find_all()
                if str(canvas.type(i)) == "line" and option(canvas, i, "fill") == MAP_LAKE]
    assert outlines and all(option(canvas, i, "arrow") == "none" for i in outlines)
    coordinates = canvas.coords(outlines[0])
    assert coordinates[:2] == coordinates[-2:]  # closed back to its first corner
    # A click on its shore selects it.
    click(editor, ((POOL[0][0] + POOL[1][0]) / 2, POOL[0][1]))
    assert editor._selected == pool.id


def test_a_lakes_corners_move_insert_and_delete_down_to_three(app: window.AppWindow) -> None:
    editor = shown(app)
    # Wide enough on the map to press its corners and edges apart.
    draw_lake(editor, ((100.0, 90.0), (140.0, 90.0), (140.0, 110.0), (100.0, 110.0)), "Pool")
    history = [editor.recipe]
    vertices = lake(editor, "Pool").vertices
    start, middle, end = (on_canvas(editor, p) for p in (vertices[1], (138.0, 92.0), (136.0, 94.0)))
    gesture(editor, start, middle, end)
    moved = lake(editor, "Pool").vertices
    assert near(moved[1], (136.0, 94.0)) and moved[0] == vertices[0]
    assert len(editor._undo) == 2
    history.append(editor.recipe)
    # The closing edge, from the last corner back to the first, takes a new corner too.
    gesture(editor, on_canvas(editor, (100.0, 100.0)))
    inserted = lake(editor, "Pool").vertices
    assert len(inserted) == 5 and near(inserted[-1], (100.0, 100.0))
    history.append(editor.recipe)
    editor.canvas.focus_force()
    for count in (4, 3):
        x, y = on_canvas(editor, lake(editor, "Pool").vertices[-1])
        editor.canvas.event_generate("<Motion>", x=x, y=y)
        editor.canvas.event_generate("<Delete>")
        wait(editor)
        assert len(lake(editor, "Pool").vertices) == count
        history.append(editor.recipe)
    steps = len(editor._undo)
    x, y = on_canvas(editor, lake(editor, "Pool").vertices[0])
    editor.canvas.event_generate("<Motion>", x=x, y=y)
    editor.canvas.event_generate("<Delete>")
    assert "An outline keeps at least 3 corners." in editor.status.get()
    assert len(editor._undo) == steps
    for expected in reversed(history[:-1]):
        editor.undo()
        assert editor.recipe == expected
    editor.redo()
    assert editor.recipe == history[1]


def test_renaming_always_full_and_deleting_are_one_undo_step_each(app: window.AppWindow) -> None:
    editor = shown(app)
    draw_lake(editor, POOL, "Pool")
    draw_lake(editor, TINY, "Tinymere")
    steps = len(editor._undo)
    editor.tree.selection_set(lake(editor, "Pool").id)
    editor.update()
    form(editor).name.set("Tinymere")
    editor.apply()
    assert editor.status.get() == "Lake names must be unique." and editor.form_dirty
    form(editor).name.set("Greatmere")
    form(editor).always_full.set(True)
    assert editor.form_dirty
    editor.apply()
    wait(editor)
    great = lake(editor, "Greatmere")
    assert great.always_full and len(editor._undo) == steps + 1
    assert editor.tree.item(great.id, "text") == "Greatmere · always full"
    assert form(editor).always_full.get()
    editor.delete()
    wait(editor)
    assert [item.name for item in editor.recipe.lakes] == ["Tinymere"]
    assert editor._selected.startswith("continent:") and len(editor._undo) == steps + 2
    assert "1 lake" in editor.summary()
    editor.undo()
    assert lake(editor, "Greatmere").always_full
    editor.undo()
    assert [(i.name, i.always_full) for i in editor.recipe.lakes] == [
        ("Pool", False), ("Tinymere", False)
    ]
    editor.redo()
    assert lake(editor, "Greatmere").always_full


@pytest.mark.parametrize(("points", "message"), [
    (((295.0, 95.0), (305.0, 95.0), (305.0, 105.0), (295.0, 105.0)),
     "Lake 1: a lake must lie on land and be a simple outline."),
    (((120.0, 95.0), (126.0, 100.0), (126.0, 95.0), (120.0, 100.0)),
     "Lake 1: a lake must lie on land and be a simple outline."),
    (((120.0, 95.0), (126.0, 95.0)), "Lake 1: a lake needs 3-128 distinct points"),
    (((122.0, 96.0), (128.0, 96.0), (128.0, 102.0), (122.0, 102.0)),
     "Pool and Lake 1 overlap; lakes may not overlap."),
])
def test_a_lake_the_world_refuses_stays_a_draft_with_the_reason(
    app: window.AppWindow, points: tuple[Point2D, ...], message: str,
) -> None:
    editor = edit(app)
    draw_lake(editor, POOL, "Pool")
    before = editor.recipe
    editor.start_drawing(kind=LAKES)
    editor._draft = list(points)
    editor.apply()
    wait(editor)
    assert editor.status.get().startswith(message)
    assert editor.recipe == before and editor._draft == list(points)
    editor.revert()
    assert editor._draft is None and editor.recipe == before


def test_a_river_entering_a_lake_twice_is_refused(app: window.AppWindow) -> None:
    editor = edit(app)
    draw_lake(editor, POOL, "Pool")
    editor.start_drawing(kind=RIVERS)
    editor._draft = [(115.0, 97.0), (123.0, 97.0), (123.0, 103.0), (124.0, 103.0),
                     (124.0, 96.0), (130.0, 96.0)]
    editor.apply()
    wait(editor)
    assert editor.status.get() == "River 1: a river may enter and leave Pool at most once."


def test_a_recipe_holding_as_many_lakes_as_it_may_takes_no_more(
    app: window.AppWindow, tmp_path: Path,
) -> None:
    from geology_structures import example_recipe

    lakes = tuple(
        DrawnLake(f"lake-{k:02d}", f"Mere {k}", ((x, y), (x + 0.5, y), (x + 0.5, y + 0.5)))
        for k, (x, y) in enumerate(
            (60.0 + 2 * (k % 8), 60.0 + 2 * (k // 8)) for k in range(MAX_LAKES)
        )
    )
    path = tmp_path / "many.geology.json"
    write_geology(replace(example_recipe(), lakes=lakes), path, None)
    editor = edit(app, path)
    assert len(editor.recipe.lakes) == MAX_LAKES
    before = editor.recipe
    editor.start_drawing(kind=LAKES)
    editor._draft = list(TINY)
    editor.apply()
    wait(editor)
    assert editor.status.get() == f"A recipe supports at most {MAX_LAKES} lakes."
    assert editor.recipe == before


def test_a_lake_the_size_skips_is_marked_and_so_is_the_river_ending_in_it(
    app: window.AppWindow,
) -> None:
    editor = shown(app)
    panel = app.world_workspace.planet_panel
    draw_lake(editor, TINY, "Tinymere")
    tiny = lake(editor, "Tinymere")
    standing = form(editor).standing.get()
    assert standing.startswith("Skipped at 200,000 nodes: it covers about 11,9")
    assert standing.endswith("; needs 360,000 nodes.")
    assert form(editor).standing_label.winfo_manager() == "pack"
    assert "8 points of the mesh: about 21,2" in form(editor).limits.get()
    assert editor.tree.item(tiny.id, "text") == "Tinymere · skipped at this size"
    draw_river(editor, FEEDER, "Feeder")
    feeder = editor._selected
    assert river_form(editor).ends.get() == "Ends in Tinymere."
    assert river_form(editor).standing.get() == (
        "Not enforced at 200,000 nodes: it ends in Tinymere, which is not built at this "
        "size; needs 360,000 nodes."
    )
    assert editor.tree.item(feeder, "text") == (
        "Feeder · ends in Tinymere · not enforced at this size"
    )
    assert editor.summary() == "0 provinces · 1 river · 1 lake · unsaved"
    editor.tree.selection_set(tiny.id)
    editor.update()
    assert form(editor).facts.get().endswith("Rivers ending in it: Feeder.")
    # On the map both are dashed in the warning colour and name the size they need, zoomed
    # in so far that both names have room.
    editor.tree.selection_set("ocean")
    editor.update()
    canvas = editor.canvas
    canvas.zoom_by(8, on_canvas(editor, (106.0, 79.5)))
    canvas.draw_now()
    labels = [option(canvas, i, "text") for i in canvas.find_all()
              if str(canvas.type(i)) == "text"]
    assert "Tinymere · needs 360,000 nodes" in labels
    assert "Feeder · needs 360,000 nodes" in labels
    # A size that builds the lake enforces the river too.
    panel.detail_preset.set("Detailed")
    assert editor.tree.item(tiny.id, "text") == "Tinymere"
    assert editor.tree.item(feeder, "text") == "Feeder · ends in Tinymere"
    canvas.draw_overlay()
    assert not [i for i in canvas.find_all() if str(canvas.type(i)) != "image"
                and option(canvas, i, "fill") == MAP_WARNING]


def test_a_river_through_a_lake_names_it_and_the_lake_names_the_river(
    app: window.AppWindow,
) -> None:
    editor = edit(app)
    draw_lake(editor, GLASSMERE, "Glassmere", full=True)
    draw_river(editor, IRONFLOW, "Ironflow")
    assert river_form(editor).ends.get() == "Ends in the sea. Runs through Glassmere."
    assert editor.tree.item(editor._selected, "text") == "Ironflow · to the sea"
    editor.tree.selection_set(lake(editor, "Glassmere").id)
    editor.update()
    assert form(editor).facts.get().endswith("Rivers through it: Ironflow.")
    assert editor.tree.item(editor._selected, "text") == "Glassmere · always full"


def test_saving_and_reopening_keeps_every_lake_field(
    app: window.AppWindow, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    editor = edit(app)
    draw_lake(editor, POOL, "Pool", full=True)
    draw_lake(editor, TINY, "Tinymere")
    draw_river(editor, FEEDER, "Feeder")
    path = tmp_path / "lakes.geology.json"
    monkeypatch.setattr(world_geology_ui.filedialog, "asksaveasfilename", reply(str(path)))
    editor.save()
    wait(editor)
    assert not editor.dirty
    expected = (editor.recipe.lakes, editor.recipe.rivers)
    app.world_workspace.stop_geology()
    saved = open_geology(path).coverage.recipe
    assert sorted(saved.lakes, key=lambda i: i.id) == sorted(expected[0], key=lambda i: i.id)
    assert saved.rivers == expected[1]
    editor = edit(app, path)
    assert editor.structure_problem is None
    pool = lake(editor, "Pool")
    editor.tree.selection_set(pool.id)
    editor.update()
    assert form(editor).always_full.get() and not editor.form_dirty
    assert editor.tree.item(pool.id, "text") == "Pool · always full"


def test_a_recipe_whose_lakes_the_world_refuses_opens_and_says_why(
    app: window.AppWindow, tmp_path: Path,
) -> None:
    from geology_structures import example_recipe

    sea = DrawnLake("lake-sea", "Seamere",
                    ((295.0, 95.0), (305.0, 95.0), (305.0, 105.0), (295.0, 105.0)))
    path = tmp_path / "sea.geology.json"
    write_geology(replace(example_recipe(), lakes=(sea,),
                          rivers=(DrawnRiver("river-feeder", "Feeder", FEEDER),)), path, None)
    editor = edit(app, path)
    problem = "Seamere: a lake must lie on land and be a simple outline."
    assert editor.structure_problem == problem and problem in editor.status.get()
    editor.tree.selection_set("lake-sea")
    editor.update()
    assert form(editor).standing.get() == (
        f"A build would refuse the drawn rivers and lakes: {problem}"
    )
