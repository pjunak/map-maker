# pyright: reportUnknownMemberType=false
"""The World workspace's Geology step: authored geology over the retained world.

The editor is a sidebar page (this frame) plus its own map (``self.map``), which the
workspace shows in place of the world map while the step is open. Its work runs on
the workspace's job runner, so it shares one status bar and one job at a time.
"""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable
from dataclasses import dataclass, replace
from math import floor
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import Literal, cast
from uuid import uuid4

from PIL import Image

from map_maker.terrain.adapters.viewport import MapViewport
from map_maker.terrain.adapters.world_context_render import (
    CONTEXT_LAYERS,
    ContextLayer,
    render_world_context,
)
from map_maker.terrain.adapters.world_geology import GEOLOGY_EXTENSION, geology_file_hash
from map_maker.terrain.adapters.world_geology_render import (
    SEA_COLOURS,
    SETTING_COLOURS,
    render_geology,
    render_sea_floor,
    sea_floor_image,
)
from map_maker.terrain.adapters.world_render import OCEAN, render_world_source
from map_maker.terrain.application.world_context import WorldContextRun
from map_maker.terrain.application.world_geology import (
    SEA_PREVIEW_NODES,
    GeologyFile,
    SeaFloorPreview,
    open_geology,
    preview_sea_floor,
    save_geology,
    sea_coverage,
    sea_part_at,
)
from map_maker.terrain.application.world_ranges import (
    RangeLimits,
    RangeLines,
    check_ranges,
    range_limits,
)
from map_maker.terrain.application.world_rivers import (
    RiverCourses,
    RiverLimits,
    check_rivers,
    river_limits,
)
from map_maker.terrain.domain.geometry import Point2D
from map_maker.terrain.domain.planet import PlanetSettings
from map_maker.terrain.domain.sea_floor import SEA_SETTING_TEXT, SeaSetting
from map_maker.terrain.domain.world_context import EXPOSURE_BEARINGS
from map_maker.terrain.domain.world_geology import (
    GEOLOGICAL_SETTINGS,
    MAX_PROVINCE_VERTICES,
    SETTING_TEXT,
    ContinentGeology,
    GeologicalSetting,
    GeologyProfile,
    GeologyProvince,
    WorldGeologyRecipe,
    blank_geology,
    follow_world,
)
from map_maker.terrain.map_canvas import FlatMapCanvas, Rect
from map_maker.terrain.pipeline.control import CancellationToken
from map_maker.terrain.pipeline.planet_sea_floor import SeaTarget
from map_maker.terrain.pipeline.world import WorldMap
from map_maker.terrain.pipeline.world_geology import (
    OCEAN_DEFAULT_ID,
    OCEAN_DEFAULT_NAME,
    GeologyCoverage,
    SeaRegion,
    resolve_geology,
)
from map_maker.terrain.ui_components import (
    Collapsible,
    MapInfoStrip,
    WrappingLabel,
    button_row,
    field,
    hint,
    section,
)
from map_maker.terrain.ui_jobs import JobRunner, Report
from map_maker.terrain.ui_style import GAP, MAP_FRAME, MAP_HIGHLIGHT, MAP_TEXT
from map_maker.terrain.vertex_handles_ui import EditableShape, VertexHandles
from map_maker.terrain.world_lake_ui import LAKES
from map_maker.terrain.world_landform_ui import WorldLandformForm
from map_maker.terrain.world_range_ui import RANGES
from map_maker.terrain.world_river_ui import RIVERS
from map_maker.terrain.world_sea_ui import WorldSeaForm
from map_maker.terrain.world_structures_ui import (
    Checked,
    Copies,
    Shaped,
    Structure,
    StructureKind,
    draw_structure,
    kind_of,
    pick_structure,
    reading_order,
    snap_point,
    unwrap_next,
)
from map_maker.terrain.world_view import CONTEXT_LEGENDS

SETTING_BY_LABEL: dict[str, GeologicalSetting] = {
    SETTING_TEXT[setting][0]: setting for setting in GEOLOGICAL_SETTINGS
}

OCEAN_ID = OCEAN_DEFAULT_ID
COVERAGE = "Geology coverage"
SOURCE = "Source"
PREVIEW = "Sea floor preview"
LEGENDS = {
    COVERAGE: "Colours: geological settings; striped water: sea parts (keys in the sidebar). "
    "Dashed outlines: provinces. Lilac lines: drawn ranges' crests, dotted around their "
    "foot; blue lines: drawn rivers, arrow at the mouth; aqua outlines: drawn lakes; dashed "
    "orange: carried, not enforced or skipped at the chosen build size. The selected one is "
    "bold.",
    SOURCE: "Your source map, for placing provinces.",
    PREVIEW: "Preview depth below sea level: light shelves (0-140 m) to dark deep floor "
    "(6,000 m). No erosion or rivers: shelves widened by river sediment are missing.",
    **CONTEXT_LEGENDS,
}
PREVIEW_NOTE = (
    "Runs only the sea floor, on a {nodes:,}-node mesh, in a few seconds. Without erosion and "
    "rivers it lacks the shelves river sediment widens, so a built planet differs there and "
    "in detail. It uses the Generate step's seed."
)
HINT = (
    "Drag to pan · wheel to zoom · F fits · click a range, a river, a lake, a region or "
    "water to select it"
)
# Kinds of drawn structure the editor lists, draws and edits, in list order.
KINDS: tuple[StructureKind, ...] = (RANGES, RIVERS, LAKES)
# What can be selected to edit its corners or points, in words.
EDITABLE = ", ".join(["a province", *(f"a {k.noun.lower()}" for k in KINDS[:-1])]) + (
    f" or a {KINDS[-1].noun.lower()}"
)
EDIT_HINT = (
    "Drag a corner to move it · click an edge to add one · Delete removes the corner "
    "under the pointer"
)
DRAW_HINT = "Click to add corners · Enter finishes · Backspace removes · Escape cancels"
LINE_HINT = "Click to add points · Enter finishes · Backspace removes · Escape cancels"


type _Mode = Literal["initial", "edit", "open", "save", "follow", "seed"]
# The Generate step's seed, or why it is not one.
type _Seed = int | str


@dataclass(frozen=True)
class _Structures:
    """The drawn structures as the world accepts them, or why a build would refuse them.

    Rivers and lakes are checked together (``courses``, ``problem``), ranges apart
    (``ranges``, ``range_problem``), their crests wandered by ``seed``.
    """

    courses: RiverCourses | None = None
    problem: str | None = None
    ranges: RangeLines | None = None
    range_problem: str | None = None
    seed: _Seed | None = None


# Checks a resolved recipe's structures in the worker.
type _Check = Callable[[WorldGeologyRecipe, CancellationToken], _Structures]


@dataclass(frozen=True)
class _Resolved:
    """An applied recipe as resolved: what the editor shows, and what undo restores."""

    coverage: GeologyCoverage
    seas: tuple[SeaRegion, ...]  # sea parts' water and the ocean default's; () without parts
    structures: _Structures = _Structures()


@dataclass(frozen=True)
class _Result:
    state: _Resolved
    mode: _Mode
    file: GeologyFile | None = None


def _check_rivers(
    world: WorldMap, recipe: WorldGeologyRecipe, token: CancellationToken, *, refuse: bool
) -> tuple[RiverCourses | None, str | None]:
    """The recipe's lakes and rivers checked against the world; with ``refuse`` a refusal
    raises."""
    try:
        return check_rivers(world, recipe, token), None
    except ValueError as error:
        if refuse:
            raise
        return None, str(error)


def _check_ranges(
    world: WorldMap, recipe: WorldGeologyRecipe, seed: _Seed, token: CancellationToken, *,
    refuse: bool,
) -> tuple[RangeLines | None, str | None]:
    """The recipe's ranges checked against the world, their crests wandered by ``seed``;
    with ``refuse`` a refusal raises."""
    try:
        if isinstance(seed, str):
            if recipe.ranges:
                raise ValueError(f"their crests wander with the Generate step's seed: {seed}")
            return RangeLines.none(world), None
        return check_ranges(world, recipe, seed, token), None
    except ValueError as error:
        if refuse:
            raise
        return None, str(error)


def _check_all(world: WorldMap, seed: _Seed) -> _Check:
    """Check every structure without refusing, so an opened or carried recipe can be
    fixed in the editor."""

    def check(recipe: WorldGeologyRecipe, token: CancellationToken) -> _Structures:
        return _Structures(
            *_check_rivers(world, recipe, token, refuse=False),
            *_check_ranges(world, recipe, seed, token, refuse=False),
            seed,
        )

    return check


def _resolve(
    world: WorldMap, recipe: WorldGeologyRecipe, mode: _Mode, token: CancellationToken,
    check: _Check,
) -> _Result:
    """Land and sea coverage of ``recipe`` and its structures (``check``); a refusal
    stops the edit."""
    coverage = resolve_geology(world, recipe, token)
    seas = sea_coverage(world, coverage.recipe, token)
    return _Result(_Resolved(coverage, seas, check(coverage.recipe, token)), mode)


def target_line(target: SeaTarget) -> str:
    """One authored area's floor target against the preview's measured median."""
    setting = SEA_SETTING_TEXT[cast(SeaSetting, target.setting)][0]
    head = f"{target.name} · {setting}"
    if target.target_m is None:
        return f"{head}: no floor target"
    if target.measured_m is None:
        return f"{head}: target {target.target_m:,.0f} m, not resolved at this mesh"
    broad = " (broad measure)" if target.measure == "fallback" else ""
    return f"{head}: target {target.target_m:,.0f} m, measured {target.measured_m:,.0f} m{broad}"


class GeologyEditor(ttk.Frame):
    def __init__(
        self,
        parent: tk.Misc,
        map_parent: tk.Misc,
        world: WorldMap,
        context: WorldContextRun | None = None,
        *,
        jobs: JobRunner,
        status: tk.StringVar,
        on_change: Callable[[], None] = lambda: None,
        recipe: WorldGeologyRecipe | None = None,
        seed: Callable[[], int] = lambda: PlanetSettings().seed,
        nodes: Callable[[], int] = lambda: PlanetSettings().nodes,
    ) -> None:
        super().__init__(parent, style="Panel.TFrame")
        self.world = world
        self.context = context
        self.jobs = jobs
        self.status = status
        self.on_change = on_change
        self.seed = seed  # the master seed a preview uses; raises ValueError when invalid
        self.nodes = nodes  # the build size chosen for the planet: structure limits use it
        self.file: GeologyFile | None = None
        self.recipe = recipe or blank_geology(world.project)
        self.coverage: GeologyCoverage | None = None
        self.seas: tuple[SeaRegion, ...] = ()
        self.courses: RiverCourses | None = None  # None until resolved, or when refused
        self.structure_problem: str | None = None  # why a build would refuse rivers or lakes
        self.ranges: RangeLines | None = None  # None until resolved, or when refused
        self.range_problem: str | None = None  # why a build would refuse the ranges
        self.range_seed: _Seed | None = None  # the seed the ranges' crests wander by
        self._limits_cache: tuple[RiverCourses, int, RiverLimits] | None = None
        self._range_limits_cache: tuple[RangeLines, int, RangeLimits] | None = None
        self.preview: SeaFloorPreview | None = None
        self._preview_image: Image.Image | None = None
        self._saved_recipe: WorldGeologyRecipe | None = None
        self._undo: list[_Resolved] = []
        self._redo: list[_Resolved] = []
        self._controls: list[tuple[ttk.Widget, str]] = []
        self._field_widgets: dict[str, ttk.Widget] = {}
        self._selected = "continent:" + world.continents[0].id
        self._next_selected = self._selected
        self._draft: list[Point2D] | None = None
        self._draft_id: str | None = None  # a province's or a structure's ID
        self._undone = "Outline"  # what an edit refused after the fact undid
        self._loaded_form: tuple[str, ...] = ()
        self._closed = False
        self.values = {
            key: tk.StringVar(self)
            for key in ("name", "priority", "setting", "crust", "rejuvenation", "duration")
        }
        self.setting_label = tk.StringVar(self)
        self.setting_help = tk.StringVar(self)
        self.layer = tk.StringVar(self, value=COVERAGE)
        self.bearing = tk.StringVar(self, value="N")
        self.file_label = tk.StringVar(self)
        self.region_title = tk.StringVar(self)
        self.detail = tk.StringVar(self)
        self.legend = tk.StringVar(self, value=LEGENDS[COVERAGE])
        self.inspection = tk.StringVar(self, value=HINT)
        self.sea_title = tk.StringVar(self)
        self.sea_help = tk.StringVar(self)
        self.preview_text = tk.StringVar(self)
        self._build()
        self.map = self._build_map(map_parent)
        self.values["setting"].trace_add("write", self._setting_changed)
        self.setting_label.trace_add("write", self._setting_chosen)
        self._populate()
        self._load_form()
        self._show_file()
        self._show_preview()
        self.canvas.bind("<Return>", lambda _e: self._key(self.apply))
        self.canvas.bind("<Escape>", lambda _e: self._key(self._escape))
        self.canvas.bind("<BackSpace>", lambda _e: self._key(self.remove_vertex))
        self.canvas.bind("<Delete>", lambda _e: self._key(self.delete_corner))
        self.canvas.bind("f", lambda _e: self._key(self.fit))
        # The seed is set in the Generate step: shown again, the ranges follow it.
        self.map.bind("<Map>", lambda _e: self.follow_seed(), add="+")

    def start(self) -> None:
        """Resolve the starting recipe; until then the map shows no coverage."""
        recipe, world, check = self.recipe, self.world, _check_all(self.world, self._seed())
        self._work(
            "Resolving continent defaults",
            lambda token: _resolve(world, recipe, "initial", token, check),
        )

    def _seed(self) -> _Seed:
        """The Generate step's seed, which wanders the ranges' crests, or why it is not
        one."""
        try:
            return self.seed()
        except ValueError as error:
            return str(error)

    @staticmethod
    def _key(action: Callable[[], None]) -> str:
        action()
        return "break"

    @property
    def busy(self) -> bool:
        return self.jobs.busy

    @property
    def viewport(self) -> MapViewport:
        return self.canvas.viewport

    @property
    def form_dirty(self) -> bool:
        return self._form() != self._loaded_form

    @property
    def editing(self) -> bool:
        """An unapplied form edit or an unfinished outline."""
        return self.form_dirty or self._draft is not None

    @property
    def dirty(self) -> bool:
        return self.recipe != self._saved_recipe or self.editing

    def summary(self) -> str:
        """One line on what this recipe sets, for the step list and other steps."""
        provinces = len(self.recipe.provinces)
        parts = [f"{provinces} province{'s' * (provinces != 1)}"]
        seas = sum(p.sea is not None for p in self.recipe.provinces)
        if seas:
            parts.append(f"{seas} sea part{'s' * (seas != 1)}")
        if not self.recipe.sea.automatic:
            parts.append("ocean: " + SEA_SETTING_TEXT[self.recipe.sea.setting][0].lower())
        for kind in KINDS:
            count = len(kind.items(self.recipe))
            if count:
                parts.append(f"{count} {kind.noun.lower()}{'s' * (count != 1)}")
        if self.dirty:
            parts.append("unsaved")
        return " · ".join(parts)

    def _button(
        self, parent: tk.Misc, text: str, command: Callable[[], None], *, style: str = "Quiet"
    ) -> ttk.Button:
        # Small buttons fit their text, so a row of them fits the sidebar.
        width: int | Literal[""] = len(text) + 1 + text.count("…") if style == "Small" else ""
        button = ttk.Button(parent, text=text, command=command, style=f"{style}.TButton",
                            width=width)
        self._controls.append((button, "normal"))
        return button

    # Layout

    def _build(self) -> None:
        recipe = button_row(self, pady=(0, 0))
        WrappingLabel(recipe, textvariable=self.file_label, style="Body.TLabel").pack(fill="x")
        files = button_row(self, pady=(GAP // 2, 0))
        for text, command in (
            ("Open…", self.choose_open),
            ("Save", self.save),
            ("Save As…", lambda: self.save(save_as=True)),
        ):
            self._button(files, text, command, style="Small").pack(side="left", padx=(0, 2))
        for text, command in (("Redo", self.redo), ("Undo", self.undo)):
            self._button(files, text, command, style="Small").pack(side="right", padx=(2, 0))
        self._build_regions()
        self._build_region_form()
        self._build_preview()

    def _build_regions(self) -> None:
        box = section(self, "Regions")
        hint(box, "Every continent has a default, and the ocean default sets the sea floor. "
             "Draw provinces to give part of the land, or with a sea part the water inside "
             "the outline, its own geology; where provinces overlap, the higher priority wins. "
             "Draw ranges, rivers and lakes to set where the planet's mountains stand, its "
             "rivers run and its lakes lie.")
        tree_frame = ttk.Frame(box, style="Panel.TFrame")
        tree_frame.pack(fill="x", pady=(GAP // 2, 0))
        tree_frame.columnconfigure(0, weight=1)
        self.tree = ttk.Treeview(tree_frame, show="tree", selectmode="browse", height=8)
        self.tree.column("#0", width=260)
        self.tree.grid(row=0, column=0, sticky="nsew")

        def scroll_tree(*args: str) -> None:
            self.tree.yview(*args)

        bar = ttk.Scrollbar(tree_frame, orient="vertical", command=scroll_tree)
        bar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=bar.set)
        self.tree.bind("<<TreeviewSelect>>", self._selection)
        tools = button_row(box, pady=(GAP // 2, 0))
        for text, action in (
            ("Draw province", self.start_drawing),
            ("Redraw outline", lambda: self.start_drawing(redraw=True)),
            ("Delete", self.delete),
        ):
            self._button(tools, text, action, style="Small").pack(side="left", padx=(0, 4))
        structures = button_row(box, pady=(GAP // 2, 0))
        for kind in KINDS:
            self._button(
                structures, f"New {kind.noun.lower()}",
                lambda kind=kind: self.start_drawing(kind=kind), style="Small",
            ).pack(side="left", padx=(0, 4))
        key = ttk.Frame(box, style="Panel.TFrame")
        key.pack(fill="x", pady=(GAP, 0))
        for row, (setting, colour) in enumerate(SETTING_COLOURS.items()):
            tk.Label(key, background=colour, width=2).grid(
                row=row // 2, column=row % 2 * 2, padx=(0, 5), pady=1
            )
            ttk.Label(key, text=SETTING_TEXT[setting][0], style="Help.TLabel").grid(
                row=row // 2, column=row % 2 * 2 + 1, sticky="w", padx=(0, 7)
            )
        ttk.Label(box, text="Water of sea parts (striped on the map)", style="Help.TLabel").pack(
            anchor="w", pady=(GAP // 2, 0)
        )
        sea_key = ttk.Frame(box, style="Panel.TFrame")
        sea_key.pack(fill="x")
        for row, (sea_setting, colour) in enumerate(SEA_COLOURS.items()):
            tk.Label(sea_key, background=colour, width=2).grid(
                row=row // 2, column=row % 2 * 2, padx=(0, 5), pady=1
            )
            ttk.Label(sea_key, text=SEA_SETTING_TEXT[sea_setting][0], style="Help.TLabel").grid(
                row=row // 2, column=row % 2 * 2 + 1, sticky="w", padx=(0, 7)
            )

    def _build_region_form(self) -> None:
        ttk.Label(self, textvariable=self.region_title, style="Section.TLabel").pack(
            anchor="w", pady=(2 * GAP, 0)
        )
        self.detail_label = WrappingLabel(self, textvariable=self.detail, style="Help.TLabel")
        self.detail_label.pack(fill="x")
        self.identity = ttk.Frame(self, style="Panel.TFrame")
        self.identity.pack(fill="x")
        for key, label, help_text in (
            ("name", "Province name", ""),
            ("priority", "Priority", "0-100. Where provinces overlap, the higher one wins."),
        ):
            entry = field(self.identity, label, self.values[key], width=24 if key == "name" else 6,
                          help=help_text)
            self._field_widgets[key] = entry
            self._controls.append((entry, "normal"))
        self.land_part = ttk.Frame(self, style="Panel.TFrame")
        self.land_part.pack(fill="x")
        land = self.land_part
        box = ttk.Frame(land, style="Panel.TFrame")
        box.pack(fill="x", pady=(GAP, 0))
        ttk.Label(box, text="Geological setting", style="Body.TLabel").pack(anchor="w")
        setting = ttk.Combobox(
            box, textvariable=self.setting_label, state="readonly", width=24,
            values=tuple(SETTING_TEXT[s][0] for s in GEOLOGICAL_SETTINGS),
        )
        setting.pack(anchor="w", pady=(2, 0))
        self._field_widgets["setting"] = setting
        self._controls.append((setting, "readonly"))
        hint(box, textvariable=self.setting_help)
        for key, label, help_text in (
            ("crust", "Crust age",
             "How old the rock is. Crust older than 1,000 million years is harder and "
             "erodes more slowly. Blank: unknown."),
            ("rejuvenation", "Time since uplift",
             "When its mountains last rose. Older ranges are lower and smoother; "
             "0 means still rising. Blank: unknown."),
        ):
            entry = field(land, label, self.values[key], unit="million years", width=10,
                          help=help_text)
            self._field_widgets[key] = entry
            self._controls.append((entry, "normal"))
        landform = Collapsible(land, "Exact landform (optional)")
        landform.pack(fill="x", pady=(GAP, 0))
        hint(landform.body, "Sets heights directly instead of the setting's usual ones.")
        self.landform_form = WorldLandformForm(landform.body)
        self.landform_form.pack(fill="x")
        self.landform_section = landform
        more = Collapsible(land, "Recorded only")
        more.pack(fill="x", pady=(GAP // 2, 0))
        entry = field(more.body, "Simulation span", self.values["duration"],
                      unit="million years", width=10,
                      help="Kept with the recipe for later tools; generation does not use it.")
        self._field_widgets["duration"] = entry
        self._controls.append((entry, "normal"))
        self.sea_part = ttk.Frame(self, style="Panel.TFrame")
        self.sea_part.pack(fill="x")
        ttk.Label(self.sea_part, textvariable=self.sea_title, style="Body.TLabel").pack(
            anchor="w", pady=(GAP, 0)
        )
        hint(self.sea_part, textvariable=self.sea_help)
        self.sea_form = WorldSeaForm(self.sea_part)
        self.sea_form.pack(fill="x")
        # The structure slot: the selected structure kind's form.
        self.structure_part = ttk.Frame(self, style="Panel.TFrame")
        self.structure_part.pack(fill="x")
        self.structure_forms = {kind.key: kind.form(self.structure_part) for kind in KINDS}
        actions = button_row(self)
        actions.columnconfigure((0, 1), weight=1)
        self._button(actions, "Apply changes", self.apply, style="Accent").grid(
            row=0, column=0, sticky="ew", padx=(0, 3)
        )
        self._button(actions, "Revert", self.revert).grid(
            row=0, column=1, sticky="ew", padx=(3, 0)
        )

    def _build_preview(self) -> None:
        box = section(self, "Sea floor preview")
        hint(box, PREVIEW_NOTE.format(nodes=SEA_PREVIEW_NODES))
        row = button_row(box, pady=(GAP // 2, 0))
        self._button(row, "Preview sea floor", self.preview_sea, style="Small").pack(side="left")
        self.preview_label = WrappingLabel(box, textvariable=self.preview_text,
                                           style="Body.TLabel")
        self.preview_label.pack(fill="x", pady=(GAP // 2, 0))

    def _build_map(self, parent: tk.Misc) -> ttk.Frame:
        frame_widget = ttk.Frame(parent, style="Panel.TFrame")
        frame_widget.columnconfigure(0, weight=1)
        frame_widget.rowconfigure(1, weight=1)
        view_tools = ttk.Frame(frame_widget, style="Toolbar.TFrame", padding=GAP)
        view_tools.grid(row=0, column=0, sticky="ew")
        ttk.Label(view_tools, text="Geology", style="Section.TLabel").pack(side="left")
        self.layer_input = ttk.Combobox(
            view_tools, textvariable=self.layer, state="readonly", width=24
        )
        self.layer_input.pack(side="left", padx=GAP)
        self.layer_input.bind("<<ComboboxSelected>>", lambda _e: self._layer_changed())
        self.look_label = ttk.Label(view_tools, text="Look", style="Body.TLabel")
        self.bearing_input = ttk.Combobox(
            view_tools, textvariable=self.bearing, values=EXPOSURE_BEARINGS,
            state="readonly", width=4,
        )
        self.bearing_input.bind("<<ComboboxSelected>>", lambda _e: self.canvas.redraw())
        ttk.Button(view_tools, text="Fit", style="Small.TButton", command=self.fit).pack(
            side="right"
        )
        frame = self.world.project.frame
        self.canvas = FlatMapCanvas(
            frame_widget, background=OCEAN, on_click=self._click, on_hover=self._hover
        )
        self.canvas.configure(takefocus=True)
        self.canvas.overlay = self._overlay
        self.handles = VertexHandles(
            self.canvas, shape=self._editable_outline, to_canvas=self._canvas_point,
            to_map=self._map_point, offsets=self._copy_offsets, commit=self._edit_outline,
            snap=self._snap,
        )
        self.canvas.show(self._render, (frame.width, frame.height))
        self.canvas.grid(row=1, column=0, sticky="nsew")
        MapInfoStrip(frame_widget, self.legend, self.inspection).grid(
            row=2, column=0, sticky="ew"
        )
        self._sync_layers()
        return frame_widget

    def _sync_layers(self) -> None:
        own = (COVERAGE, SOURCE, *((PREVIEW,) if self.preview else ()))
        self.layer_input.configure(values=(*own, *(CONTEXT_LAYERS if self.context else ())))
        if self.layer.get() not in own and (
            self.context is None or self.layer.get() not in CONTEXT_LAYERS
        ):
            self.layer.set(COVERAGE)
        if self.context is not None:
            self.look_label.pack(side="left")
            self.bearing_input.pack(side="left", padx=4)
        else:
            self.look_label.pack_forget()
            self.bearing_input.pack_forget()
        self._layer_changed()

    def set_context(self, context: WorldContextRun | None) -> None:
        """Offer the world's current geographic context as backgrounds."""
        self.context = context
        self._sync_layers()

    def _layer_changed(self) -> None:
        self.legend.set(LEGENDS.get(self.layer.get(), ""))
        self.canvas.redraw()

    # Form and selection

    def _setting_changed(self, *_args: str) -> None:
        setting = cast(GeologicalSetting, self.values["setting"].get())
        if setting in SETTING_TEXT:
            label, meaning = SETTING_TEXT[setting]
            if self.setting_label.get() != label:
                self.setting_label.set(label)
            self.setting_help.set(meaning)

    def _setting_chosen(self, *_args: str) -> None:
        setting = SETTING_BY_LABEL.get(self.setting_label.get())
        if setting is not None and self.values["setting"].get() != setting:
            self.values["setting"].set(setting)

    def _form(self) -> tuple[str, ...]:
        return (
            *tuple(v.get() for v in self.values.values()),
            *self.landform_form.snapshot(),
            *self.sea_form.snapshot(),
            *(value for form in self.structure_forms.values() for value in form.snapshot()),
        )

    @staticmethod
    def _is_default(key: str) -> bool:
        """A continent default or the ocean default: neither drawn nor deletable."""
        return key.startswith("continent:") or key == OCEAN_ID

    def _populate(self) -> None:
        self.tree.delete(*self.tree.get_children())
        self.tree.insert("", "end", iid="defaults", text="Defaults · continents and ocean",
                         open=True)
        self.tree.insert(
            "", "end", iid="provinces", text="Provinces · higher priority wins", open=True
        )
        for c in self.world.continents:
            self.tree.insert("defaults", "end", iid="continent:" + c.id, text=c.name)
        self.tree.insert(
            "defaults", "end", iid=OCEAN_ID,
            text=f"{OCEAN_DEFAULT_NAME} · {SEA_SETTING_TEXT[self.recipe.sea.setting][0]}",
        )
        for p in sorted(self.recipe.provinces, key=lambda p: (-p.priority, p.name)):
            sea = "" if p.sea is None else f" · sea: {SEA_SETTING_TEXT[p.sea.setting][0]}"
            self.tree.insert("provinces", "end", iid=p.id,
                             text=f"{p.name} · priority {p.priority}{sea}")
        for kind in KINDS:
            self.tree.insert("", "end", iid=kind.group_id, text=kind.group, open=True)
            for item in sorted(kind.items(self.recipe), key=lambda i: reading_order(i.name)):
                self.tree.insert(kind.group_id, "end", iid=item.id,
                                 text=self._structure_label(kind, item))
        if self.tree.exists(self._selected):
            self.tree.selection_set(self._selected)
            self.tree.see(self._selected)

    def _show_parts(
        self, *, identity: bool, land: bool, sea: bool, structure: StructureKind | None = None
    ) -> None:
        """Show the form's parts that apply to the selection, in their order.

        A structure shows only the structure slot, holding its kind's form.
        """
        anchor: ttk.Widget = self.detail_label
        for part, shown in ((self.identity, identity), (self.land_part, land),
                            (self.sea_part, sea), (self.structure_part, structure is not None)):
            if shown:
                part.pack(fill="x", after=anchor)
                anchor = part
            else:
                part.pack_forget()
        for key, form in self.structure_forms.items():
            if structure is not None and key == structure.key:
                form.pack(fill="x")
            else:
                form.pack_forget()

    # Drawn structures

    def _structure_key(self) -> str:
        """The structure being drafted or selected (its ID), when it is one."""
        return self._draft_id if self._draft is not None and self._draft_id else self._selected

    def _selected_structure(self) -> tuple[StructureKind, Structure] | None:
        """The selected structure (not one being drafted) and its kind."""
        kind = kind_of(KINDS, self._selected)
        item = None if kind is None else kind.find(self.recipe, self._selected)
        return None if kind is None or item is None else (kind, item)

    def _limits(self) -> RiverLimits:
        """The river and lake limits at the chosen build size, for the applied ones."""
        courses = self.courses or RiverCourses.none(self.world)
        nodes = self.nodes()
        cached = self._limits_cache
        if cached is None or cached[0] is not courses or cached[1] != nodes:
            cached = (courses, nodes, river_limits(courses, nodes))
            self._limits_cache = cached
        return cached[2]

    def _range_limits(self) -> RangeLimits:
        """The range limits at the chosen build size, for the applied ranges."""
        lines = self.ranges or RangeLines.none(self.world)
        nodes = self.nodes()
        cached = self._range_limits_cache
        if cached is None or cached[0] is not lines or cached[1] != nodes:
            cached = (lines, nodes, range_limits(lines, nodes))
            self._range_limits_cache = cached
        return cached[2]

    def _checked(self) -> Checked:
        """The applied structures as a build would take them, at the chosen build size."""
        return Checked(
            self.recipe, self.courses, self._limits(), self.structure_problem, self.ranges,
            self._range_limits(), self.range_problem,
        )

    def _structure_label(self, kind: StructureKind, item: Structure) -> str:
        return kind.label(self._checked(), item)

    def _show_structure(self, kind: StructureKind) -> None:
        """The kind's form shows what the checks say of the selected or drafted one."""
        item = kind.find(self.recipe, self._structure_key()) if self._draft is None else None
        self.structure_forms[kind.key].show(self._checked(), item)

    def refresh_limits(self) -> None:
        """Show the structures' limits and marks for a newly chosen build size."""
        self._populate()
        kind = kind_of(KINDS, self._structure_key())
        if kind is not None:
            self._show_structure(kind)
        self.canvas.draw_overlay()

    def _load_structure_form(self, kind: StructureKind) -> None:
        key = self._structure_key()
        item = kind.find(self.recipe, key)  # None for a new one; a redrawn one keeps its name
        form = self.structure_forms[kind.key]
        form.load(item, kind.next_name(self.recipe))
        if self._draft is not None:
            form.set_points(len(self._draft))
        self._loaded_form = self._form()
        self._show_parts(identity=False, land=False, sea=False, structure=kind)
        self.region_title.set(
            f"New {kind.noun.lower()}" if item is None else f"{kind.noun}: {item.name}"
        )
        word = "corners" if kind.closed else "points"
        self.detail.set(
            f"Redrawing: click its new {word}, then Apply changes."
            if self._draft is not None and item is not None else ""
        )
        self._show_structure(kind)

    def _sea_region(self, key: str) -> SeaRegion | None:
        return next((s for s in self.seas if s.id == key), None)

    def _load_form(self) -> None:
        kind = kind_of(KINDS, self._structure_key())
        if kind is not None:
            self._load_structure_form(kind)
            return
        province = self._selected_province()
        ocean = self._selected == OCEAN_ID and self._draft is None
        sea = None
        if province:
            name, priority, profile = province.name, str(province.priority), province.profile
            sea = province.sea
        elif ocean:
            name, priority, profile = OCEAN_DEFAULT_NAME, "0", GeologyProfile()
            sea = self.recipe.sea
        else:
            owner = self._selected.removeprefix("continent:")
            default = next((d for d in self.recipe.defaults if d.continent_id == owner), None)
            name = next((c.name for c in self.world.continents if c.id == owner), "New province")
            priority, profile = "0", default.profile if default else GeologyProfile()
        for key, value in zip(
            self.values,
            (
                name,
                priority,
                profile.setting,
                "" if profile.crust_age_ma is None else str(profile.crust_age_ma),
                "" if profile.rejuvenation_age_ma is None else str(profile.rejuvenation_age_ma),
                "" if profile.evolution_duration_ma is None else str(profile.evolution_duration_ma),
            ),
            strict=True,
        ):
            self.values[key].set(value)
        self.landform_form.load(profile.landform)
        if profile.landform is not None and not self.landform_section.expanded:
            self.landform_section.toggle()
        self.sea_form.load(sea, allow_off=not ocean)
        self._loaded_form = self._form()
        continent = self._selected.startswith("continent:") and self._draft is None
        self.region_title.set(
            f"{name} · continent default" if continent
            else f"{name} · all water no sea part claims" if ocean
            else f"New province: {name}" if province is None else f"Province: {name}"
        )
        self._show_parts(identity=not (continent or ocean), land=not ocean, sea=not continent)
        self.sea_title.set("Sea profile" if ocean else "Sea part")
        self.sea_help.set(
            "The sea floor of all water that no province's sea part claims." if ocean
            else "Off leaves the water inside the outline to the ocean default. A sea part "
            "claims it, by priority as on land; the outline still gives the land it covers "
            "this province's land settings, so draw a sea area over water."
        )
        self._lock_identity_fields()
        region = (
            next((r for r in self.coverage.regions if r.id == self._selected), None)
            if self.coverage
            else None
        )
        water = self._sea_region(self._selected)
        if ocean:
            self.detail.set(
                f"Governs {water.area_km2:,.0f} km² of water that no sea part claims."
                if water else "Governs all water: no province has a sea part."
            )
            return
        self.detail.set(
            ("Covers no land." if region.province and region.area_km2 == 0
             else f"Covers {region.area_km2:,.0f} km² of land"
             + (" (this province wins there)." if region.province
                else " not claimed by a province."))
            + ("" if continent
               else f" Its sea part governs {water.area_km2:,.0f} km² of water." if water
               else " It claims no water.")
            if region
            else "Click at least three corners on the map, then Apply changes."
            if self._draft is not None
            else ""
        )

    def _lock_identity_fields(self) -> None:
        state = (
            "disabled"
            if self.busy
            else ("readonly" if self._is_default(self._selected) else "normal")
        )
        for key in ("name", "priority"):
            self._field_widgets[key]["state"] = state

    def _selection(self, _event: tk.Event[tk.Misc] | None = None) -> None:
        selection = self.tree.selection()
        if not selection or selection[0] == self._selected:
            return
        if self.busy or self.form_dirty or self._draft is not None:
            self.status.set("Apply or revert the current edit before selecting another region.")
            if self.tree.exists(self._selected):
                self.tree.selection_set(self._selected)
            return
        if selection[0] in ("defaults", "provinces", *(k.group_id for k in KINDS)):
            return
        self._selected = selection[0]
        self.handles.forget()
        self._load_form()
        self.canvas.redraw()

    def _profile(self) -> GeologyProfile:
        values = [self.values[key].get().strip() for key in ("crust", "rejuvenation", "duration")]
        try:
            ages = [float(value) if value else None for value in values]
        except ValueError as error:
            raise ValueError("Ages are numbers of million years, or blank.") from error
        return GeologyProfile(
            cast(GeologicalSetting, self.values["setting"].get()),
            *ages,
            landform=self.landform_form.read(),
        )

    def _candidate(self) -> WorldGeologyRecipe:
        key = self._structure_key()
        kind = kind_of(KINDS, key)
        if kind is not None:
            current = kind.find(self.recipe, key)
            vertices = (
                tuple(self._draft) if self._draft is not None
                else current.vertices if current else ()
            )
            item = self.structure_forms[kind.key].read(key, vertices, current)
            self._next_selected = key
            return kind.put(self.recipe, item)
        if self._draft is None and self._selected == OCEAN_ID:
            sea = self.sea_form.read()
            if sea is None:
                raise ValueError("The ocean default always has a sea profile.")
            self._next_selected = OCEAN_ID
            return replace(self.recipe, sea=sea)
        profile = self._profile()
        if self._draft is not None or not self._is_default(self._selected):
            current = next((p for p in self.recipe.provinces if p.id == self._selected), None)
            try:
                priority = int(self.values["priority"].get())
            except ValueError as error:
                raise ValueError("Priority is a whole number from 0 to 100.") from error
            province = GeologyProvince(
                self._draft_id or self._selected,
                self.values["name"].get().strip(),
                tuple(self._draft)
                if self._draft is not None
                else current.vertices
                if current
                else (),
                priority,
                profile,
                self.sea_form.read(),
            )
            self._next_selected = province.id
            return replace(
                self.recipe,
                provinces=(*(p for p in self.recipe.provinces if p.id != province.id), province),
            )
        if (
            self.values["name"].get() != self._loaded_form[0]
            or self.values["priority"].get() != "0"
        ):
            raise ValueError(
                "Rename continents in the Source map step; priorities apply to provinces."
            )
        owner = self._selected.removeprefix("continent:")
        self._next_selected = self._selected
        return replace(
            self.recipe,
            defaults=tuple(
                ContinentGeology(owner, profile) if d.continent_id == owner else d
                for d in self.recipe.defaults
            ),
        )

    # Editing

    def _resolve_edit(
        self, label: str, candidate: WorldGeologyRecipe, after: Callable[[], None] | None = None,
    ) -> None:
        """Resolve an edited recipe.

        Its rivers and lakes, and its ranges, are checked again only when they changed (the
        ranges also when the seed did), and an edit that changes them is refused when the
        world refuses them.
        """
        world, earlier, seed = self.world, self._state().structures, self._seed()
        rivers_same = (candidate.rivers, candidate.lakes) == (self.recipe.rivers, self.recipe.lakes)
        ranges_same = candidate.ranges == self.recipe.ranges

        def check(recipe: WorldGeologyRecipe, token: CancellationToken) -> _Structures:
            courses, problem = (
                (earlier.courses, earlier.problem) if rivers_same
                else _check_rivers(world, recipe, token, refuse=True)
            )
            ranges, range_problem = (
                (earlier.ranges, earlier.range_problem) if ranges_same and seed == earlier.seed
                else _check_ranges(world, recipe, seed, token, refuse=not ranges_same)
            )
            return _Structures(courses, problem, ranges, range_problem, seed)

        self._work(label, lambda token: _resolve(world, candidate, "edit", token, check), after)

    def follow_seed(self) -> None:
        """Wander the ranges' crests again when the Generate step's seed has changed.

        Only between edits: an edit in progress is applied with the seed it then has.
        """
        if self.busy or self.editing or self.coverage is None:
            return
        seed = self._seed()
        if seed == self.range_seed:
            return
        state, world = self._state(), self.world

        def work(token: CancellationToken) -> _Result:
            ranges, problem = _check_ranges(
                world, state.coverage.recipe, seed, token, refuse=False
            )
            structures = replace(state.structures, ranges=ranges, range_problem=problem,
                                 seed=seed)
            return _Result(replace(state, structures=structures), "seed")

        self._work("Drawing the ranges' crests for the Generate step's seed", work)

    def apply(self, after: Callable[[], None] | None = None) -> None:
        if self.busy:
            return
        try:
            candidate = self._candidate()
        except ValueError as error:
            self.status.set(str(error))
            return
        self._resolve_edit(
            "Resolving province priorities, land and sea coverage, ranges, rivers and lakes",
            candidate, after,
        )

    def start_drawing(self, *, redraw: bool = False, kind: StructureKind | None = None) -> None:
        """Draft a new province or ``kind`` of structure, or redraw the selected one."""
        if self.busy or self.form_dirty or self._draft is not None:
            self.status.set("Apply or revert the current edit before drawing.")
            return
        if redraw:
            selected = self._selected_structure()
            kind = None if selected is None else selected[0]
            if selected is None and self._selected_province() is None:
                self.status.set(f"Select {EDITABLE} to redraw it.")
                return
        self._draft = []
        self._draft_id = (
            self._selected if redraw
            else kind.new_id() if kind is not None
            else "province-" + uuid4().hex
        )
        self.handles.forget()
        if not redraw:
            self._selected = self._draft_id
            self.tree.selection_remove(*self.tree.selection())
            self._load_form()
            if kind is None:
                names = {p.name for p in self.recipe.provinces}
                number = 1
                while f"Province {number}" in names:
                    number += 1
                self.values["name"].set(f"Province {number}")
        elif kind is not None:
            self._load_form()
        self.status.set(
            kind.draft_status if kind is not None else
            "Click the province's corners on the map. Enter: finish · Backspace: remove the "
            "last corner · Escape: cancel. An outline may cross the map's left/right edge."
        )
        self.inspection.set(self._idle_hint())
        self.canvas.configure(cursor="crosshair")
        self.canvas.focus_set()
        self.canvas.redraw()

    def remove_vertex(self) -> None:
        if not self.busy and self._draft:
            self._draft.pop()
            self._draft_points()
            self.canvas.redraw()

    def _draft_points(self) -> None:
        """A drafted structure's form follows its number of points."""
        kind = kind_of(KINDS, self._structure_key())
        if kind is not None and self._draft is not None:
            self.structure_forms[kind.key].set_points(len(self._draft))

    def delete_corner(self) -> None:
        """Delete the selected shape's corner or point under the pointer, else the last chosen."""
        if self.busy or self._draft is not None:
            return  # a draft's corners go with Backspace
        if self._editable_outline() is None:
            self.status.set(
                "Apply or revert the current edit first."
                if self.form_dirty and not self._is_default(self._selected)
                else f"Select {EDITABLE} to edit its corners or points."
            )
            return
        try:
            deleted = self.handles.delete()
        except ValueError as error:
            self.status.set(str(error))
            return
        if not deleted:
            self.status.set(
                "Point at a corner or point of the selected shape, then press Delete."
            )

    def _selected_province(self) -> GeologyProvince | None:
        return next((p for p in self.recipe.provinces if p.id == self._selected), None)

    def _editable_outline(self) -> EditableShape | None:
        """The selected province's outline or structure, when nothing else is being edited."""
        if self.busy or self._draft is not None or self.form_dirty:
            return None
        province = self._selected_province()
        if province is not None:
            return EditableShape(province.vertices, closed=True)
        structure = self._selected_structure()
        if structure is None:
            return None
        kind, item = structure
        return EditableShape(item.vertices, closed=kind.closed)

    def _edit_outline(self, description: str, vertices: tuple[Point2D, ...]) -> None:
        """Apply a moved, added or deleted corner or point, or undo it when it is refused."""
        frame = self.world.project.frame
        # The first corner anchors the outline in the frame; the rest unwrap from it.
        shift = floor((vertices[0][0] - frame.bounds[0]) / frame.width) * frame.width
        vertices = tuple((x - shift, y) for x, y in vertices)
        province = self._selected_province()
        structure = self._selected_structure()
        self._undone = "Outline" if structure is None else structure[0].noun
        try:
            if structure is not None:
                kind, item = structure
                edited_id = item.id
                candidate = kind.put(self.recipe, kind.moved(item, vertices))
            else:
                assert province is not None
                edited = replace(province, vertices=vertices)
                edited_id = edited.id
                candidate = replace(
                    self.recipe,
                    provinces=tuple(
                        edited if p.id == edited.id else p for p in self.recipe.provinces
                    ),
                )
        except ValueError as error:
            self.handles.reset()
            self.canvas.draw_overlay()
            self.status.set(f"{self._undone} edit undone: {error}")
            return
        self._next_selected = edited_id
        self._resolve_edit(
            f"{description}; resolving land, sea, ranges, rivers and lakes", candidate
        )

    def _escape(self) -> None:
        """Escape ends a corner drag in progress; otherwise it reverts the current edit."""
        if self.canvas.cancel_grab():
            self.status.set("Corner edit cancelled.")
        else:
            self.revert()

    def revert(self) -> None:
        if self.busy:
            return
        self._end_draft()
        if not self.tree.exists(self._selected):
            self._selected = "continent:" + self.world.continents[0].id
        self._load_form()
        self._populate()
        self.status.set("Unapplied edit discarded.")
        self.canvas.redraw()

    def _end_draft(self) -> None:
        self._draft = None
        self._draft_id = None
        self.canvas.configure(cursor="")

    def delete(self) -> None:
        if self.busy or self.form_dirty or self._draft is not None:
            self.status.set("Apply or revert the current edit before deleting.")
            return
        if self._is_default(self._selected):
            self.status.set("Defaults cannot be deleted; choose Automatic instead.")
            return
        structure = self._selected_structure()
        candidate = (
            replace(self.recipe,
                    provinces=tuple(p for p in self.recipe.provinces if p.id != self._selected))
            if structure is None else structure[0].remove(self.recipe, self._selected)
        )
        self._next_selected = "continent:" + self.world.continents[0].id
        self._resolve_edit("Checking coverage and structures after deletion", candidate)

    def _history(self, undo: bool) -> None:
        source, target = (self._undo, self._redo) if undo else (self._redo, self._undo)
        if self.busy or self.form_dirty or self._draft is not None:
            self.status.set("Apply or revert the current edit before using history.")
            return
        if source and self.coverage:
            target.append(self._state())
            self._restore(source.pop())
            self.handles.forget()
            if not self._is_default(self._selected) and self._selected_province() is None and (
                self._selected_structure() is None
            ):
                self._selected = "continent:" + self.world.continents[0].id
            self._populate()
            self._load_form()
            self.status.set("Geology edit undone." if undo else "Geology edit restored.")
            self.canvas.redraw()
            self._changed()
            self._show_preview()
            self.follow_seed()  # the state restored may predate a new seed

    def _state(self) -> _Resolved:
        assert self.coverage is not None
        return _Resolved(
            self.coverage, self.seas,
            _Structures(self.courses, self.structure_problem, self.ranges, self.range_problem,
                        self.range_seed),
        )

    def _restore(self, state: _Resolved) -> None:
        self.coverage, self.seas = state.coverage, state.seas
        structures = state.structures
        self.courses, self.structure_problem = structures.courses, structures.problem
        self.ranges, self.range_problem = structures.ranges, structures.range_problem
        self.range_seed = structures.seed
        self.recipe = state.coverage.recipe

    def undo(self) -> None:
        self._history(True)

    def redo(self) -> None:
        self._history(False)

    # The world it belongs to

    def follow(self, world: WorldMap) -> None:
        """Carry the recipe over to an edited version of its world (same source map)."""
        if self.busy:
            return
        try:
            candidate = follow_world(self.recipe, world.project)
        except ValueError as error:
            self.status.set(f"Geology cannot follow the edited world: {error}")
            return

        check = _check_all(world, self._seed())

        def work(token: CancellationToken) -> _Result:
            return _resolve(world, candidate, "follow", token, check)

        def failed(error: Exception) -> None:
            self.status.set(
                f"Geology no longer fits the edited world: {error} Undo the world edit, or "
                "remove geology to continue without it."
            )

        self._end_draft()
        self.jobs.start(
            "Moving geology to the edited world",
            lambda _report, token: work(token),
            lambda result: self._followed(world, result),
            failed=failed, cancelled=self._job_cancelled,
        )

    def _followed(self, world: WorldMap, result: _Result) -> None:
        self.world = world
        self.preview = self._preview_image = None  # made on the world before the edit
        self._sync_layers()
        self.handles.forget()
        self._undo.clear()
        self._redo.clear()
        known = {"continent:" + c.id for c in world.continents}
        if self._selected.startswith("continent:") and self._selected not in known:
            self._selected = "continent:" + world.continents[0].id
        self._finished(result, None)
        frame = world.project.frame
        self.canvas.show(self._render, (frame.width, frame.height))

    # Jobs

    def _work(
        self,
        label: str,
        action: Callable[[CancellationToken], _Result],
        after: Callable[[], None] | None = None,
        *,
        cancellable: bool = True,
    ) -> None:
        def work(_report: Report, token: CancellationToken) -> _Result:
            return action(token)

        self.jobs.start(label, work, lambda result: self._finished(result, after),
                        cancellable=cancellable, failed=self._job_failed,
                        cancelled=self._job_cancelled)

    def set_busy(self, busy: bool) -> None:
        self.landform_form.set_busy(busy)
        self.sea_form.set_busy(busy)
        for form in self.structure_forms.values():
            form.set_busy(busy)
        for widget, normal in self._controls:
            widget["state"] = "disabled" if busy else normal
        self._lock_identity_fields()

    def _job_failed(self, error: Exception) -> None:
        edited = self.handles.preview is not None
        self.handles.reset()
        self.canvas.draw_overlay()
        self.status.set(f"{self._undone} edit undone: {error}" if edited else str(error))

    def _job_cancelled(self) -> None:
        self.handles.reset()
        self.canvas.draw_overlay()
        self.status.set("Cancelled; previous geology retained.")

    def _finished(self, event: _Result, after: Callable[[], None] | None) -> None:
        if event.mode == "edit" and self.coverage and event.state.coverage.recipe != self.recipe:
            self._undo.append(self._state())
            self._undo = self._undo[-20:]
            self._redo.clear()
        self._restore(event.state)
        coverage = event.state.coverage
        if event.mode in ("open", "save"):
            self.file = event.file
            self._saved_recipe = self.recipe
        self.handles.reset()
        if event.mode == "open":
            self._undo.clear()
            self._redo.clear()
            self.handles.forget()
            self._next_selected = "continent:" + self.world.continents[0].id
        if event.mode in ("edit", "open"):
            self._selected = self._next_selected
        self._end_draft()
        self._populate()
        self._load_form()
        self._show_file()
        parts = [s for s in self.seas if s.id != OCEAN_ID]
        water = (
            f"; {len(parts)} sea part{'s govern' if len(parts) != 1 else ' governs'} "
            f"{sum(s.area_km2 for s in parts):,.0f} km² of water"
            if parts else ""
        )
        self.status.set(
            f"Geology: {len(self.recipe.provinces)} provinces cover "
            f"{sum(r.area_km2 for r in coverage.regions):,.0f} km² of land{water}. "
            + (
                f"Saved {self.file.path.name}."
                if event.mode == "save" and self.file
                else "Opened " + self.file.path.name + "."
                if event.mode == "open" and self.file
                else "Moved to the edited world; save the recipe to keep it."
                if event.mode == "follow"
                else "Every continent starts as Automatic: choose its setting, or draw "
                "provinces."
                if event.mode == "initial"
                else "The ranges' crests follow the Generate step's seed."
                if event.mode == "seed"
                else "Applied."
            )
            + (
                f" A build would refuse its drawn rivers and lakes: {self.structure_problem}"
                if self.structure_problem is not None else ""
            )
            + (
                f" A build would refuse its drawn ranges: {self.range_problem}"
                if self.range_problem is not None else ""
            )
        )
        self.inspection.set(self._idle_hint())
        self.canvas.redraw()
        self._changed()
        self._show_preview()
        if after:
            after()

    # Sea floor preview

    def preview_sea(self) -> None:
        """Run the sea-floor stage alone for the applied recipe and show it as a layer."""
        if self.busy:
            return
        if self.editing:
            self.status.set("Apply or revert the current edit before previewing the sea floor.")
            return
        try:
            seed = self.seed()
        except ValueError as error:
            self.status.set(f"The preview uses the Generate step's seed: {error}")
            return
        world, recipe = self.world, self.recipe

        def work(report: Report, token: CancellationToken) -> tuple[SeaFloorPreview, Image.Image]:
            report(None, f"Sea floor on a {SEA_PREVIEW_NODES:,}-node mesh")
            preview = preview_sea_floor(world, recipe, seed, cancellation=token)
            return preview, sea_floor_image(preview.depth_m)

        self.jobs.start("Previewing the sea floor", work, self._previewed,
                        failed=self._job_failed, cancelled=self._preview_cancelled)

    def _previewed(self, result: tuple[SeaFloorPreview, Image.Image]) -> None:
        if result[0].recipe.world != self.world.project:
            self.status.set("The world changed during the preview; preview again.")
            return
        self.preview, self._preview_image = result
        self._sync_layers()
        self.layer.set(PREVIEW)
        self._layer_changed()
        self._show_preview()
        self.status.set(
            f"Sea floor preview ready in {result[0].seconds:.1f} s on a "
            f"{result[0].nodes:,}-node mesh."
        )

    def _preview_cancelled(self) -> None:
        self.status.set("Sea floor preview cancelled.")

    def _show_preview(self) -> None:
        preview = self.preview
        if preview is None:
            self.preview_text.set("")
            return
        lines = [target_line(t) for t in preview.targets] or [
            "No authored sea profiles: the whole floor is the generator's own."
        ]
        if preview.recipe != self.recipe:
            lines.append("Made with an earlier version of the recipe; preview again.")
        self.preview_text.set("\n".join(lines))

    def _changed(self) -> None:
        self._show_file()
        self.on_change()

    def _show_file(self) -> None:
        if self.file is None:
            self.file_label.set("Recipe not saved yet. Save it to reuse it in another session.")
        else:
            self.file_label.set(
                f"Recipe: {self.file.path.name}"
                + (" · unsaved changes" if self.dirty else " · saved")
            )

    def cancel(self) -> None:
        self.jobs.cancel()

    # Files

    def choose_open(self) -> None:
        def choose() -> None:
            path = filedialog.askopenfilename(
                parent=self,
                title="Open a geology recipe",
                filetypes=[("Geology recipe", "*.geology.json")],
            )
            if path:
                self.load(Path(path))

        self.guard(choose)

    def load(self, path: Path) -> None:
        world = self.world
        check = _check_all(world, self._seed())

        def operation(token: CancellationToken) -> _Result:
            result = open_geology(path, world, token)
            recipe = result.coverage.recipe
            return _Result(
                _Resolved(result.coverage, sea_coverage(world, recipe, token),
                          check(recipe, token)),
                "open", result,
            )

        self._work("Opening and checking the geology recipe", operation)

    def save(self, *, save_as: bool = False, after: Callable[[], None] | None = None) -> None:
        if self.busy:
            return
        if self.form_dirty or self._draft is not None:
            self.apply(lambda: self.save(save_as=save_as, after=after))
            return
        if self.coverage is None:
            return
        path = self.file.path if self.file else None
        expected = self.file.sha256 if self.file else None
        if path is None or save_as:
            name = filedialog.asksaveasfilename(
                parent=self,
                title="Save the geology recipe",
                defaultextension=GEOLOGY_EXTENSION,
                initialfile=path.name if path else "world.geology.json",
                filetypes=[("Geology recipe", "*.geology.json")],
            )
            if not name:
                return
            path = Path(name)
            try:
                # Same path must keep the loaded fingerprint, even through Save As.
                if self.file is None or path.resolve() != self.file.path.resolve():
                    expected = geology_file_hash(path)
            except (OSError, ValueError) as error:
                self.status.set(str(error))
                return
        state, target = self._state(), path

        def operation(_token: CancellationToken) -> _Result:
            result = save_geology(state.coverage, target, expected)
            return _Result(replace(state, coverage=result.coverage), "save", result)

        self._work(
            "Validating and saving the geology recipe", operation, after, cancellable=False
        )

    def guard(self, action: Callable[[], None]) -> None:
        if self.busy:
            self.status.set("Finish or cancel the current job before continuing.")
            return
        if not self.dirty:
            action()
            return
        answer = messagebox.askyesnocancel(
            "Save the geology recipe?",
            "Save the geology recipe before continuing? Unfinished or invalid provinces must "
            "be fixed or cancelled before saving.",
            parent=self,
        )
        if answer is True:
            self.save(after=action)
        elif answer is False:
            action()

    # Map

    def fit(self) -> None:
        self.canvas.fit()

    def _source_point(self, point: tuple[float, float]) -> Point2D:
        frame = self.world.project.frame
        return (frame.bounds[0] + point[0] * frame.width,
                frame.bounds[1] + point[1] * frame.height)

    def _canvas_point(self, point: Point2D) -> tuple[float, float]:
        """Canvas position of a source point (east of the frame: off the right edge)."""
        frame = self.world.project.frame
        return self.canvas.to_canvas((point[0] - frame.bounds[0]) / frame.width,
                                     (point[1] - frame.bounds[1]) / frame.height)

    def _map_point(self, point: tuple[float, float]) -> Point2D:
        """Source point under a canvas position, also beyond the frame."""
        left, top, right, bottom = self.canvas.map_rect()
        return self._source_point(((point[0] - left) / (right - left),
                                   (point[1] - top) / (bottom - top)))

    def _copy_offsets(self) -> tuple[float, ...]:
        """Outlines are drawn once a world width west and east of their stored place too."""
        width = self.world.project.frame.width
        return (-width, 0.0, width)

    def _idle_hint(self) -> str:
        kind = kind_of(KINDS, self._structure_key())
        if self._draft is not None:
            return DRAW_HINT if kind is None or kind.closed else LINE_HINT
        if self._selected_province() is not None:
            return EDIT_HINT
        structure = self._selected_structure()
        if structure is not None:  # an outline has corners, a line points
            return EDIT_HINT if structure[0].closed else EDIT_HINT.replace("corner", "point")
        return HINT

    def _click(self, point: tuple[float, float], _event: tk.Event[tk.Misc]) -> None:
        """A click the canvas did not hand to a drag: the click rule.

        A draft takes every click as its next point. Otherwise a click within
        ``PICK_PX`` of a drawn structure's line selects the nearest one; else it
        selects what governs the point (``_governing``). Presses on the selected
        shape's handles and edges never get here: they edit it.
        """
        if self.busy:
            return
        position = self._source_point(point)
        if self._draft is not None:
            kind = kind_of(KINDS, self._structure_key())
            most = MAX_PROVINCE_VERTICES if kind is None else kind.max_points
            word = "corners" if kind is None or kind.closed else "points"
            if len(self._draft) >= most:
                noun = "A province" if kind is None else f"A {kind.noun.lower()}"
                self.status.set(f"{noun} has at most {most} {word}.")
                return
            snapped = self._snap(self.canvas.to_canvas(*point))
            self._draft.append(unwrap_next(
                self._draft[-1] if self._draft else None,
                position if snapped is None else snapped, self.world.project.frame.width,
            ))
            self.status.set(
                f"{len(self._draft)} {word} · Enter or Apply changes finishes. "
                f"Backspace removes the last {word[:-1]}; Escape cancels."
            )
            self._draft_points()
            self.canvas.draw_overlay()
        elif self.coverage and not self.form_dirty:
            picked = self._structure_at(self.canvas.to_canvas(*point))
            self.tree.selection_set(picked or self._governing(position))

    def _line_copies(
        self, kind: StructureKind, vertices: tuple[Point2D, ...]
    ) -> list[list[tuple[float, float]]]:
        """A structure's drawn line (great-circle legs where the planet uses them), in
        canvas pixels on every copy."""
        return self.handles.copies(kind.line(self.world.project.frame, vertices))

    def _shown_line(
        self, checked: Checked, kind: StructureKind, item: Structure,
        vertices: tuple[Point2D, ...],
    ) -> tuple[list[list[tuple[float, float]]], Shaped | None]:
        """A structure's line as drawn, in canvas pixels on every copy: what the build
        shapes of the applied structure where its kind says, else its drawn line (also
        while its points are being edited)."""
        shaped = kind.shaped(checked, item.id) if vertices == item.vertices else None
        if shaped is None:
            return self._line_copies(kind, vertices), None
        return self.handles.copies(shaped.line), shaped

    def _structure_at(self, pointer: tuple[float, float]) -> str | None:
        """The drawn structure whose line passes within ``PICK_PX`` of ``pointer``."""
        checked = self._checked()
        shapes = [
            (item.id, self._shown_line(checked, kind, item, item.vertices)[0], kind.closed)
            for kind in KINDS for item in kind.items(self.recipe)
        ]
        return pick_structure(shapes, pointer, self.canvas.map_rect())

    def _snap(self, pointer: tuple[float, float]) -> Point2D | None:
        """Where a point placed at ``pointer`` joins another line of its kind.

        For a kind that joins (rivers), drafting or dragging a point within ``PICK_PX``
        of another of its lines puts it on that line, so a mouth placed there makes a
        tributary.
        """
        key = self._structure_key()
        kind = kind_of(KINDS, key)
        if kind is None or not kind.joins:
            return None
        frame = self.world.project.frame
        lines: list[tuple[tuple[Point2D, ...], Copies, bool]] = []
        for item in kind.items(self.recipe):
            if item.id != key:
                points = kind.line(frame, item.vertices)
                lines.append((points, self.handles.copies(points), kind.closed))
        return snap_point(lines, self._copy_offsets(), pointer, self.canvas.map_rect())

    def _governing(self, position: Point2D) -> str:
        """What governs ``position`` after priority: the click rule's choice.

        On land the province whose land coverage holds it, else its continent default;
        on water the province whose sea part holds it, else the ocean default.
        """
        assert self.coverage is not None
        region = self.coverage.at(position)
        if region is not None:
            return region.id
        sea = sea_part_at(self.seas, self.world.project.frame, position)
        return OCEAN_ID if sea is None else sea.id

    def _preview_depth(self, position: Point2D) -> float | None:
        preview = self.preview
        if preview is None or self.layer.get() != PREVIEW:
            return None
        frame = self.world.project.frame
        rows, columns = preview.depth_m.shape
        column = int((position[0] - frame.bounds[0]) % frame.width / frame.width * columns)
        row = int((position[1] - frame.bounds[1]) / frame.height * rows)
        if not 0 <= row < rows:
            return None
        depth = float(preview.depth_m[row, min(column, columns - 1)])
        return None if depth != depth else depth  # NaN: land

    def _hover(self, point: tuple[float, float] | None) -> None:
        if point is None or self.coverage is None:
            self.inspection.set(self._idle_hint())
            return
        position = self._source_point(point)
        region = self.coverage.at(position)
        longitude, latitude = self.world.project.frame.source_to_lonlat(position)
        if region is None:
            sea = sea_part_at(self.seas, self.world.project.frame, position)
            profile = self.recipe.sea if sea is None else sea.profile
            name = OCEAN_DEFAULT_NAME if sea is None else sea.name
            target = profile.target_m
            text = (
                f"Water · {name} · {SEA_SETTING_TEXT[profile.setting][0]}"
                + ("" if target is None else f" · floor target {target:,.0f} m")
            )
            depth = self._preview_depth(position)
            if depth is not None:
                text += f" · preview depth {depth:,.0f} m"
        else:
            p = region.profile
            ages = " · ".join(
                f"{label} {value:g} Ma" if value is not None else f"{label} unknown"
                for label, value in (
                    ("crust", p.crust_age_ma),
                    ("uplift", p.rejuvenation_age_ma),
                )
            )
            text = f"{region.name} · {SETTING_TEXT[p.setting][0]} · {ages}"
        self.inspection.set(f"{latitude:.2f}°, {longitude:.2f}° · {text}")

    def _render(self, viewport: MapViewport, size: tuple[int, int]) -> Image.Image:
        project = self.world.project
        image = self._preview_image
        if self.layer.get() == PREVIEW and image is not None:
            return render_sea_floor(image, self.world, viewport, size)
        if self.layer.get() == COVERAGE and self.coverage:
            return render_geology(self.coverage, viewport, size, self.seas)
        if self.context and self.layer.get() in CONTEXT_LAYERS:
            return render_world_context(
                self.context.context, viewport, size, cast(ContextLayer, self.layer.get()),
                EXPOSURE_BEARINGS.index(self.bearing.get()),
            )
        return render_world_source(
            project.source, project.frame.bounds, project.assignments, viewport, size,
            show_excluded=False,
        )

    def _overlay(self, canvas: FlatMapCanvas, rect: Rect) -> None:
        frame = self.world.project.frame
        left, top, right, bottom = rect
        sx, sy = (right - left) / frame.width, (bottom - top) / frame.height

        def at(x: float, y: float) -> tuple[float, float]:
            return left + (x - frame.bounds[0]) * sx, top + (y - frame.bounds[1]) * sy

        outlines = [
            (self.handles.shown(p.vertices) if p.id == self._selected else p.vertices, p.name,
             p.id == self._selected)
            for p in self.recipe.provinces
        ]
        drafting = kind_of(KINDS, self._structure_key()) if self._draft else None
        if self._draft and drafting is None:
            outlines.append((tuple(self._draft), "Draft", True))
        for vertices, name, selected in outlines:
            if len(vertices) == 1:
                x, y = at(*vertices[0])
                canvas.create_oval(x - 4, y - 4, x + 4, y + 4, fill=MAP_HIGHLIGHT, outline=OCEAN)
                continue
            for offset in self._copy_offsets():
                points = [at(x + offset, y) for x, y in vertices]
                canvas.create_line(
                    *(v for point in (*points, points[0]) for v in point),
                    fill=MAP_HIGHLIGHT if selected else MAP_TEXT,
                    width=3 if selected else 1,
                    dash=(5, 3),
                )
                x, y = points[0]
                if left <= x <= right and top <= y <= bottom:
                    canvas.create_text(x + 5, y - 9, text=name, fill=MAP_HIGHLIGHT, anchor="sw")
        self._draw_structures(canvas)
        if self._draft and drafting is not None:
            draw_structure(
                canvas, self._line_copies(drafting, tuple(self._draft)), closed=drafting.closed,
                colour=drafting.colour, selected=True, label=f"New {drafting.noun.lower()}",
            )
        self.handles.draw(canvas)
        if self.coverage and self._selected.startswith("continent:"):
            selected_region = next(
                (r for r in self.coverage.regions if r.id == self._selected), None
            )
            if selected_region:
                for component in selected_region.components:
                    for ring in (component.exterior, *component.holes):
                        canvas.create_line(
                            *(v for x, y in ring for v in at(x, y)),
                            fill=MAP_HIGHLIGHT,
                            width=2,
                        )
        # Cover off-frame copies without touching the source image.
        width, height = canvas.size()
        for bounds in (
            (0, 0, max(0, left), height),
            (min(width, right), 0, width, height),
            (0, 0, width, max(0, top)),
            (0, min(height, bottom), width, height),
        ):
            canvas.create_rectangle(*bounds, fill=OCEAN, outline="")
        canvas.create_rectangle(left, top, right, bottom, outline=MAP_FRAME)

    def _draw_structures(self, canvas: FlatMapCanvas) -> None:
        """Every drawn structure; one the chosen build size would not honour is marked."""
        checked = self._checked()
        for kind in KINDS:
            for item in kind.items(self.recipe):
                selected = item.id == self._selected
                vertices = self.handles.shown(item.vertices) if selected else item.vertices
                copies, shaped = self._shown_line(checked, kind, item, vertices)
                limit = kind.limit(checked, item.id)
                draw_structure(
                    canvas, copies, closed=kind.closed,
                    colour=kind.colour, selected=selected, warned=limit is not None,
                    label=item.name if limit is None else f"{item.name} · {limit.needs}",
                    outlines=() if shaped is None
                    else [self.handles.copies(ring) for ring in shaped.outlines],
                    dots=() if shaped is None else self.handles.copies(vertices),
                    notes=kind.notes(item),
                )

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        self.map.destroy()
        self.destroy()
