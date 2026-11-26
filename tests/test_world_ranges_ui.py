# pyright: reportPrivateUsage=false, reportUnknownMemberType=false
"""Drawing, editing and checking ranges in the Geology step."""

import itertools
import tkinter as tk
from collections.abc import Iterator
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from typing import cast

import pytest
from test_world_geology_ui import click, edit, gesture, near, on_canvas, reply, wait
from test_world_lakes_ui import POOL, draw_lake
from test_world_lakes_ui import form as lake_form
from test_world_rivers_ui import TRUNK, shown
from test_world_rivers_ui import form as river_form

from map_maker.terrain import window, world_geology_ui, world_structures_ui
from map_maker.terrain.adapters.world_geology import write_geology
from map_maker.terrain.application.world import open_world
from map_maker.terrain.application.world_geology import open_geology
from map_maker.terrain.domain.geometry import Point2D
from map_maker.terrain.domain.world_structures import MAX_RANGES, DrawnLake, DrawnRange, DrawnRiver
from map_maker.terrain.ui_style import MAP_RANGE, MAP_WARNING
from map_maker.terrain.world_geology_ui import GeologyEditor
from map_maker.terrain.world_range_ui import RANGES, RangeForm, moved
from map_maker.terrain.world_river_ui import RIVERS

EXAMPLES = Path(__file__).parents[1] / "examples/world"
# On the four-shores example (one source unit is a degree, about 113 km), across the
# west continent: legs of 1,000-2,800 km, so the crest wanders.
RIDGE = ((110.0, 60.0), (130.0, 62.0), (150.0, 75.0), (165.0, 95.0))
SHORT = ((150.0, 80.0), (160.0, 82.0), (170.0, 85.0))


@pytest.fixture(autouse=True)
def fixed_ids(monkeypatch: pytest.MonkeyPatch) -> None:
    """Drawn structures get a new random ID, and a range's crest wanders by its own seed
    drawn from that ID: the crest's shape differed on every run. These tests get the same
    IDs every time, so the same crests."""
    counter = itertools.count(1)
    monkeypatch.setattr(
        world_structures_ui, "uuid4", lambda: SimpleNamespace(hex=f"{next(counter):032x}")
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


def form(editor: GeologyEditor) -> RangeForm:
    range_form = editor.structure_forms[RANGES.key]
    assert isinstance(range_form, RangeForm)
    return range_form


def ridge(editor: GeologyEditor, name: str) -> DrawnRange:
    return next(item for item in editor.recipe.ranges if item.name == name)


def draw_range(
    editor: GeologyEditor, points: tuple[Point2D, ...], name: str, *,
    crests: tuple[str, ...] = (), width: str = "200", foreland: str = "none",
) -> None:
    """Draft a range's points, fill its form and apply; it must be accepted."""
    editor.start_drawing(kind=RANGES)
    editor._draft = list(points)
    editor._draft_points()
    form(editor).name.set(name)
    for variable, value in zip(form(editor).crests, crests, strict=False):
        variable.set(value)
    form(editor).width.set(width)
    form(editor).foreland.set(foreland)
    editor.apply()
    wait(editor)
    assert any(item.name == name for item in editor.recipe.ranges), editor.status.get()


def option(canvas: tk.Canvas, item: int, name: str) -> str:
    return cast(str, canvas.itemcget(item, name))


def lines_in(editor: GeologyEditor, colour: str, *, dotted: bool) -> list[int]:
    """The map's lines in ``colour``: the foot's dotted rings, or the crest's line."""
    canvas = editor.canvas
    return [
        i for i in canvas.find_all()
        if str(canvas.type(i)) == "line" and option(canvas, i, "fill") == colour
        and (option(canvas, i, "dash") == "2 4") == dotted
    ]


def unselect(editor: GeologyEditor) -> None:
    editor.tree.selection_set("ocean")
    editor.update()
    editor.canvas.draw_overlay()


def test_drawing_a_range_by_clicks_lists_it_and_counts_it(app: window.AppWindow) -> None:
    editor = shown(app)
    editor.start_drawing(kind=RANGES)
    assert editor.region_title.get() == "New range" and form(editor).name.get() == "Range 1"
    assert form(editor).winfo_manager() == "pack"
    assert editor.structure_forms[RIVERS.key].winfo_manager() == ""
    assert form(editor).facts.get().startswith("Click its crest points")
    assert form(editor).limits.get().startswith("At the chosen build size (200,000 nodes")
    assert form(editor).count == 0
    for point in (*RIDGE[:3], (100.0, 100.0)):
        click(editor, point)
    assert form(editor).count == 4
    editor.canvas.focus_force()
    editor.canvas.event_generate("<BackSpace>")
    assert form(editor).count == 3
    click(editor, RIDGE[3])
    assert form(editor).count == 4
    form(editor).crests[1].set("4,200")
    editor.canvas.event_generate("<Return>")
    wait(editor)
    drawn = ridge(editor, "Range 1")
    assert all(near(a, b) for a, b in zip(drawn.vertices, RIDGE, strict=True))
    assert drawn.crest_m == (None, 4200.0, None, None)
    assert (drawn.width_km, drawn.foreland) == (200.0, "none")
    assert editor._selected == drawn.id and editor.tree.parent(drawn.id) == "ranges"
    assert editor.tree.item(drawn.id, "text") == "Range 1 · 200 km"
    assert editor.region_title.get() == "Range: Range 1"
    assert form(editor).facts.get().startswith("A single ridge 200 km wide. Its crest runs about")
    assert form(editor).standing.get() == "" and form(editor).standing_label.winfo_manager() == ""
    assert len(editor._undo) == 1 and editor.summary() == "0 provinces · 1 range · unsaved"
    # Unselected, the map shows the wandered crest through the drawn points, the foot
    # around it and the drawn points; a click on the crest selects it.
    unselect(editor)
    crest = lines_in(editor, MAP_RANGE, dotted=False)
    feet = lines_in(editor, MAP_RANGE, dotted=True)
    assert crest and feet
    coordinates = editor.canvas.coords(crest[1])  # the copy on the frame
    assert len(coordinates) // 2 > 100  # points 10 km apart, not three straight legs
    assert editor.ranges is not None
    shape = editor.ranges.shapes[0]
    assert shape.crest[0] == drawn.vertices[0] and near(shape.crest[-1], drawn.vertices[-1], 1e-6)
    # It leaves the straight legs: the crest the build shapes, not a ruler.
    middle = shape.crest[len(shape.crest) // 6]
    straight = (RIDGE[0][1] + (RIDGE[1][1] - RIDGE[0][1]) * (middle[0] - RIDGE[0][0]) / 20.0)
    assert abs(middle[1] - straight) > 0.05
    dots = [i for i in editor.canvas.find_all() if str(editor.canvas.type(i)) == "oval"
            and option(editor.canvas, i, "fill") == MAP_RANGE]
    assert len(dots) >= len(RIDGE)
    click(editor, middle)
    assert editor._selected == drawn.id


def test_crest_heights_mark_passes_and_keep_their_points_through_map_edits(
    app: window.AppWindow,
) -> None:
    editor = shown(app)
    editor.start_drawing(kind=RANGES)
    for point in RIDGE:
        click(editor, point)
    marks = form(editor).marks
    for variable, value in zip(form(editor).crests, ("", "4000", "1800", "3500"), strict=True):
        variable.set(value)
    assert [m.get() for m in marks[:4]] == ["end · 2,000 m", "summit", "pass", "end"]
    form(editor).crests[2].set("x")
    assert [m.get() for m in marks[:4]] == ["", "", "", ""]
    form(editor).crests[2].set("1800")
    form(editor).name.set("Saddleback")
    editor.apply()
    wait(editor)
    drawn = ridge(editor, "Saddleback")
    assert drawn.crest_m == (None, 4000.0, 1800.0, 3500.0)
    assert editor.tree.item(drawn.id, "text") == "Saddleback · 200 km · 1 pass"
    assert form(editor).facts.get().endswith("through 4 points. Point 3 is a pass.")
    texts = [option(editor.canvas, i, "text") for i in editor.canvas.find_all()
             if str(editor.canvas.type(i)) == "text"]
    assert "pass" in texts
    # A point added on the first leg takes the crest's height there; a deleted point
    # takes its height with it; a moved one keeps it.
    a, b = (on_canvas(editor, p) for p in RIDGE[:2])
    gesture(editor, ((a[0] + b[0]) // 2, (a[1] + b[1]) // 2))
    added = ridge(editor, "Saddleback")
    assert len(added.vertices) == 5 and added.crest_m[0] is None
    assert added.crest_m[1] is not None and 2900 <= added.crest_m[1] <= 3100
    assert added.crest_m[2:] == (4000.0, 1800.0, 3500.0)
    assert form(editor).count == 5 and form(editor).crests[1].get() == f"{added.crest_m[1]:g}"
    x, y = on_canvas(editor, added.vertices[3])
    editor.canvas.focus_force()
    editor.canvas.event_generate("<Motion>", x=x, y=y)
    editor.canvas.event_generate("<Delete>")
    wait(editor)
    deleted = ridge(editor, "Saddleback")
    assert deleted.crest_m == (None, added.crest_m[1], 4000.0, 3500.0)
    assert "pass" not in editor.tree.item(deleted.id, "text")
    start, end = on_canvas(editor, deleted.vertices[2]), on_canvas(editor, (152.0, 78.0))
    gesture(editor, start, end)
    assert ridge(editor, "Saddleback").crest_m == deleted.crest_m
    assert len(editor._undo) == 4
    editor.undo()
    assert ridge(editor, "Saddleback") == deleted
    editor.undo()
    assert ridge(editor, "Saddleback") == added


def test_moved_keeps_heights_with_their_points() -> None:
    drawn = DrawnRange("range-a", "A", ((0.0, 0.0), (10.0, 0.0), (20.0, 0.0)),
                       (1000.0, 5000.0, None), 100.0, "left")
    inserted = moved(drawn, ((0.0, 0.0), (2.5, 0.0), (10.0, 0.0), (20.0, 0.0)))
    assert inserted.crest_m == (1000.0, 2000.0, 5000.0, None)
    between_blanks = replace(drawn, crest_m=(None, None, None, None),
                             vertices=((0.0, 0.0), (10.0, 0.0), (20.0, 0.0), (30.0, 0.0)))
    assert moved(between_blanks, ((0.0, 0.0), (10.0, 0.0), (15.0, 0.0), (20.0, 0.0),
                                  (30.0, 0.0))).crest_m == (None, None, None, None, None)
    assert moved(drawn, ((0.0, 0.0), (20.0, 0.0))).crest_m == (1000.0, None)
    assert moved(drawn, ((10.0, 0.0), (20.0, 0.0))).crest_m == (5000.0, None)
    assert moved(drawn, ((0.0, 1.0), (10.0, 1.0), (20.0, 1.0))).crest_m == drawn.crest_m


def test_width_and_foreland_are_edited_and_a_wide_range_is_composite(
    app: window.AppWindow,
) -> None:
    editor = shown(app)
    draw_range(editor, RIDGE, "Spine")
    narrow = editor.ranges
    assert narrow is not None
    steps = len(editor._undo)
    form(editor).width.set("900")
    editor.apply()
    assert editor.status.get() == "Spine: a range's width must be 1-800 km."
    assert editor.form_dirty and len(editor._undo) == steps
    form(editor).width.set("wide")
    editor.apply()
    assert editor.status.get() == "A range's width is a number, or blank."
    form(editor).width.set("450")
    form(editor).foreland.set("left")
    editor.apply()
    wait(editor)
    spine = ridge(editor, "Spine")
    assert (spine.width_km, spine.foreland) == (450.0, "left") and len(editor._undo) == steps + 1
    assert form(editor).foreland.get() == "left" and not editor.form_dirty
    assert form(editor).facts.get().startswith(
        "A composite range: a main ridge 180 km wide on the crest"
    )
    # The crest and foot are drawn again for the new width: the foot is wider.
    assert editor.ranges is not None and editor.ranges is not narrow

    def span(lines: object) -> float:
        foot = cast(tuple[tuple[Point2D, ...], ...], lines)
        ys = [y for ring in foot for _x, y in ring]
        return max(ys) - min(ys)

    assert span(editor.ranges.shapes[0].foot) > span(narrow.shapes[0].foot) + 2
    editor.undo()
    assert ridge(editor, "Spine").width_km == 200.0


@pytest.mark.parametrize(("points", "crests", "message"), [
    (((300.0, 100.0), (310.0, 100.0)), (), "Range 1: a range must lie on land; it crosses the "
     "sea near"),
    (((100.0, 60.0), (150.0, 140.0)), (), "Range 1: a range must lie on land; it crosses the "
     "sea near"),
    (((150.0, 80.0), (150.0, 80.8)), (), "Range 1: a range needs 2-64 vertices at least 100 km "
     "apart."),
    (((150.0, 80.0),), (), "Range 1: a range needs 2-64 vertices at least 100 km apart."),
    (SHORT, ("", "9500", ""), "Range 1: crest heights must be blank or 300-9,000 m."),
    (SHORT, ("", "high", ""), "Point 2's crest height is a number, or blank."),
    (((150.0, 80.0), (160.0, 82.0)), (), "Range names must be unique."),
])
def test_a_range_the_build_refuses_stays_a_draft_with_the_reason(
    app: window.AppWindow, points: tuple[Point2D, ...], crests: tuple[str, ...], message: str,
) -> None:
    editor = edit(app)
    draw_range(editor, RIDGE, "Spine")
    before = editor.recipe
    editor.start_drawing(kind=RANGES)
    editor._draft = list(points)
    editor._draft_points()
    if message.startswith("Range names"):
        form(editor).name.set("spine")
    for variable, value in zip(form(editor).crests, crests, strict=False):
        variable.set(value)
    editor.apply()
    wait(editor)
    assert editor.status.get().startswith(message)
    assert editor.recipe == before and editor._draft == list(points)
    editor.revert()
    assert editor._draft is None and editor.recipe == before


def test_a_recipe_holding_as_many_ranges_as_it_may_takes_no_more(
    app: window.AppWindow, tmp_path: Path,
) -> None:
    from geology_structures import example_recipe

    ranges = tuple(  # north-south ridges a degree (113 km) long, on the west continent
        DrawnRange(f"range-{k:02d}", f"Ridge {k}", ((x, y), (x, y + 1.0)), (None, None), 50.0,
                   "none")
        for k, (x, y) in enumerate(
            (106.0 + 2 * (k % 16), 60.0 + 3 * (k // 16)) for k in range(MAX_RANGES)
        )
    )
    path = tmp_path / "many.geology.json"
    write_geology(replace(example_recipe(), ranges=ranges), path, None)
    editor = edit(app, path)
    assert len(editor.recipe.ranges) == MAX_RANGES and editor.range_problem is None
    assert f"{MAX_RANGES} ranges" in editor.summary()
    before = editor.recipe
    editor.start_drawing(kind=RANGES)
    editor._draft = list(SHORT)
    editor.apply()
    wait(editor)
    assert editor.status.get() == f"A recipe supports at most {MAX_RANGES} ranges."
    assert editor.recipe == before


def test_a_range_the_size_carries_is_marked_with_the_size_that_shapes_it(
    app: window.AppWindow,
) -> None:
    editor = shown(app)
    panel = app.world_workspace.planet_panel
    draw_range(editor, SHORT, "Hillridge", width="100")
    hill = ridge(editor, "Hillridge")
    limits = editor._range_limits()
    limit = limits.ranges[hill.id]
    assert limit is not None
    standing = form(editor).standing.get()
    assert standing == (
        f"Carried, not shaped, at 200,000 nodes: it is 100 km wide, and a single ridge needs "
        f"at least {limits.single_km:,.0f} km at this size; needs {limit.needs_nodes:,} nodes."
    )
    assert form(editor).standing_label.winfo_manager() == "pack"
    assert f"at least {limits.single_km:,.0f} km wide, and a composite" in form(editor).limits.get()
    assert editor.tree.item(hill.id, "text") == "Hillridge · 100 km · carried at this size"
    unselect(editor)
    labels = [option(editor.canvas, i, "text") for i in editor.canvas.find_all()
              if str(editor.canvas.type(i)) == "text"]
    assert f"Hillridge · needs {limit.needs_nodes:,} nodes" in labels
    assert lines_in(editor, MAP_WARNING, dotted=False) and lines_in(editor, MAP_WARNING,
                                                                      dotted=True)
    # A size that shapes it clears the marks.
    panel.detail_preset.set("Detailed")
    assert editor.tree.item(hill.id, "text") == "Hillridge · 100 km"
    editor.canvas.draw_overlay()
    assert not [i for i in editor.canvas.find_all() if str(editor.canvas.type(i)) != "image"
                and option(editor.canvas, i, "fill") == MAP_WARNING]


def test_saving_and_reopening_keeps_every_range_field(
    app: window.AppWindow, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    editor = edit(app)
    draw_range(editor, RIDGE, "Spine", crests=("2500", "", "1500", "4100.5"), width="420",
               foreland="right")
    draw_range(editor, SHORT, "Hillridge", width="150")
    path = tmp_path / "ranges.geology.json"
    monkeypatch.setattr(world_geology_ui.filedialog, "asksaveasfilename", reply(str(path)))
    editor.save()
    wait(editor)
    assert not editor.dirty
    expected = sorted(editor.recipe.ranges, key=lambda r: r.id)
    app.world_workspace.stop_geology()
    saved = open_geology(path).coverage.recipe
    assert sorted(saved.ranges, key=lambda r: r.id) == expected
    editor = edit(app, path)
    assert editor.range_problem is None
    spine = ridge(editor, "Spine")
    assert spine.crest_m == (2500.0, None, 1500.0, 4100.5)
    editor.tree.selection_set(spine.id)
    editor.update()
    assert [v.get() for v in form(editor).crests[:4]] == ["2500", "", "1500", "4100.5"]
    assert (form(editor).width.get(), form(editor).foreland.get()) == ("420", "right")
    assert not editor.form_dirty


def test_a_recipe_whose_ranges_the_world_refuses_opens_and_says_why(
    app: window.AppWindow, tmp_path: Path,
) -> None:
    from geology_structures import example_recipe

    sea = DrawnRange("range-sea", "Searidge", ((300.0, 100.0), (310.0, 100.0)), (None, None),
                     100.0, "none")
    lake = DrawnLake("lake-pool", "Pool", POOL)
    path = tmp_path / "sea.geology.json"
    write_geology(replace(example_recipe(), ranges=(sea,), lakes=(lake,),
                          rivers=(DrawnRiver("river-trunk", "Trunk", TRUNK),)), path, None)
    editor = edit(app, path)
    problem = editor.range_problem
    assert problem is not None and problem.startswith("Searidge: a range must lie on land")
    assert f"A build would refuse its drawn ranges: {problem}" in editor.status.get()
    # Rivers and lakes are checked apart and stand.
    assert editor.structure_problem is None and editor.courses is not None
    editor.tree.selection_set("range-sea")
    editor.update()
    assert form(editor).standing.get() == f"A build would refuse the drawn ranges: {problem}"
    assert editor.tree.item("range-sea", "text") == "Searidge · 100 km"
    editor.tree.selection_set("lake-pool")
    editor.update()
    assert lake_form(editor).standing.get() == ""


def test_rivers_and_lakes_keep_working_beside_a_range(app: window.AppWindow) -> None:
    from test_world_lakes_ui import draw_river

    editor = shown(app)
    draw_range(editor, RIDGE, "Spine")
    ranges = editor.ranges
    draw_lake(editor, POOL, "Pool")
    draw_river(editor, TRUNK, "Trunk")
    # A river or lake edit keeps the ranges' check; the river and lake read as before.
    assert editor.ranges is ranges
    assert river_form(editor).ends.get() == "Ends in the sea."
    assert editor.summary() == "0 provinces · 1 range · 1 river · 1 lake · unsaved"
    assert [editor.tree.parent(i) for i in ("ranges", "rivers", "lakes")] == ["", "", ""]
    assert editor.tree.get_children("")[-3:] == ("ranges", "rivers", "lakes")


def test_the_crest_follows_the_generate_steps_seed(app: window.AppWindow) -> None:
    editor = shown(app)
    view = app.world_workspace
    panel = view.planet_panel
    draw_range(editor, RIDGE, "Spine")
    assert editor.ranges is not None
    before = editor.ranges.shapes[0].crest
    editor.follow_seed()
    assert not editor.busy  # the same seed: nothing to do
    # A new seed in the Generate step; back in the Geology step the crest follows it.
    view.show_step("generate")
    app.root.update()
    panel.seed.set(str(int(panel.seed.get()) + 1))
    view.show_step("geology")
    app.root.update()
    wait(editor)
    assert editor.ranges is not None and editor.ranges.shapes[0].crest != before
    assert "The ranges' crests follow the Generate step's seed." in editor.status.get()
    assert editor.ranges.shapes[0].crest[0] == before[0]
    assert len(editor._undo) == 1  # not an edit
    panel.seed.set("not a seed")
    editor.follow_seed()
    wait(editor)
    assert editor.ranges is None and editor.range_problem is not None
    assert editor.range_problem.startswith("their crests wander with the Generate step's seed")
