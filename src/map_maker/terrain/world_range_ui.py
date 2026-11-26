"""Drawn ranges in the Geology step: their kind and their form (ADR-0185).

A range is its crest line, drawn from one end to the other, with a crest height per
point, a width and a foreland side. The planet wanders the crest between the drawn
points, so the map shows the crest and the foot the build shapes (from the checked
ranges) rather than the straight legs between the points.
"""

from __future__ import annotations

import tkinter as tk
from collections.abc import Mapping
from dataclasses import replace
from math import dist
from tkinter import ttk
from typing import cast

from map_maker.terrain.application.world_ranges import RangeLimit, RangeLimits, crest_kinds
from map_maker.terrain.domain.geometry import Point2D
from map_maker.terrain.domain.world_geology import WorldGeologyRecipe
from map_maker.terrain.domain.world_structures import (
    DEFAULT_CREST_M,
    DEFAULT_END_CREST_M,
    FORELANDS,
    MAX_RANGE_VERTICES,
    MIN_RANGE_SPACING_KM,
    DrawnRange,
    Foreland,
    filled_crests,
)
from map_maker.terrain.ui_components import SegmentedChoice, field, hint
from map_maker.terrain.ui_style import GAP, MAP_RANGE
from map_maker.terrain.world_structures_ui import (
    Checked,
    Shaped,
    Structure,
    StructureForm,
    StructureKind,
)

DEFAULT_WIDTH_KM = 200.0
FORELAND_TEXT: dict[Foreland, str] = {"left": "Left", "right": "Right", "none": "None"}
CREST_HELP = (
    f"Metres, 300-9,000, at each point from the first. Blank: {DEFAULT_CREST_M:,.0f} m "
    f"inside, {DEFAULT_END_CREST_M:,.0f} m at the ends. A point lower than both neighbours "
    "is a pass; the build reports it rather than holding it."
)
WIDTH_HELP = (
    "Foot to foot, 1-800 km. At 300 km or wider it is a composite range: a main ridge "
    "with flanking ranges; narrower, a single ridge."
)
FORELAND_HELP = (
    "Seen from the first point: the side where a composite range's frontal range and "
    "foothills step down to the lowland; the hinterland range stands on the other. None: "
    "alike on both sides. A single ridge has no sides."
)
RANGE_RULES = (
    "The crest wanders between the points you draw, up to about 120 km on a 1,000 km leg "
    "(never more than the width), and returns to every point; legs under 200 km stay "
    "straight, so add points where the crest must go. The map shows the crest and foot "
    "the build shapes, for the Generate step's seed. Erosion makes the valleys and peaks."
)
DRAFTING = (
    f"Click its crest points on the map from one end to the other, at least two and "
    f"{MIN_RANGE_SPACING_KM:,.0f} km apart, then Apply changes. Every point must be on land "
    "and no leg may cross the sea."
)


def limits_text(limits: RangeLimits) -> str:
    """The narrowest ranges the chosen build size shapes, in kilometres."""
    return (
        f"At the chosen build size ({limits.nodes:,} nodes, a point every "
        f"{limits.spacing_km:,.0f} km) a single ridge is shaped when it is at least "
        f"{limits.single_km:,.0f} km wide, and a composite range when it is at least "
        f"{limits.composite_km:,.0f} km wide. A narrower range is not refused: the build "
        "carries its uplift spread wider and lower, does not calibrate its heights and "
        "says so."
    )


def carried(item: DrawnRange, limit: RangeLimit, limits: RangeLimits) -> str:
    """A range the chosen size would carry: why, and the size that would shape it."""
    composite = item.width_km >= 300
    least = limits.composite_km if composite else limits.single_km
    kind = "a composite range" if composite else "a single ridge"
    return (
        f"Carried, not shaped, at {limits.nodes:,} nodes: it is {item.width_km:,.0f} km "
        f"wide, and {kind} needs at least {least:,.0f} km at this size; {limit.needs}."
    )


def _passes(crest_m: tuple[float | None, ...]) -> list[int]:
    return [i for i, kind in enumerate(crest_kinds(crest_m)) if kind == "pass"]


def _numbers(indices: list[int]) -> str:
    words = [str(i + 1) for i in indices]
    return words[0] if len(words) == 1 else ", ".join(words[:-1]) + " and " + words[-1]


def _facts(checked: Checked, item: DrawnRange) -> str:
    """A range's profile, length and passes, as the world accepted it."""
    lines = checked.ranges
    line = None if lines is None else next((r for r in lines.lines if r.id == item.id), None)
    passes = _passes(item.crest_m)
    pass_text = (
        "" if not passes
        else f" Point {_numbers(passes)} is a pass." if len(passes) == 1
        else f" Points {_numbers(passes)} are passes."
    )
    if line is None:
        return pass_text.strip()
    profile = (
        f"A composite range: a main ridge {2 * line.main_half_m / 1e3:,.0f} km wide on the "
        "crest, with flanking ranges out to the foot."
        if line.composite else f"A single ridge {line.width_m / 1e3:,.0f} km wide."
    )
    return (
        f"{profile} Its crest runs about {line.length_m / 1e3:,.0f} km through "
        f"{len(item.vertices)} points.{pass_text}"
    )


def _label(checked: Checked, item: Structure) -> str:
    """A range's line in the list: its width, passes and whether the size shapes it."""
    drawn = cast(DrawnRange, item)
    passes = len(_passes(drawn.crest_m))
    pass_text = "" if not passes else f" · {passes} pass{'es' * (passes != 1)}"
    carry = (
        "" if checked.range_limits.ranges.get(item.id) is None else " · carried at this size"
    )
    return f"{item.name} · {drawn.width_km:,.0f} km{pass_text}{carry}"


def _number(text: str, what: str) -> float | None:
    text = text.strip().replace(",", "")
    if not text:
        return None
    try:
        return float(text)
    except ValueError as error:
        raise ValueError(f"{what} is a number, or blank.") from error


class RangeForm(StructureForm):
    """A range's name, width, foreland side, crest heights, standing and the rules."""

    def __init__(self, parent: tk.Misc) -> None:
        super().__init__(parent, "Range")
        self.width = tk.StringVar(self)
        self.width_entry = field(self.body, "Width", self.width, unit="km", width=8,
                                 help=WIDTH_HELP)
        box = ttk.Frame(self.body, style="Panel.TFrame")
        box.pack(fill="x", pady=(GAP, 0))
        ttk.Label(box, text="Foreland side", style="Body.TLabel").pack(anchor="w")
        self.foreland = tk.StringVar(self, value="none")
        self.foreland_input = SegmentedChoice(
            box, self.foreland, [(value, FORELAND_TEXT[value]) for value in FORELANDS]
        )
        self.foreland_input.pack(anchor="w", pady=(2, 0))
        hint(box, FORELAND_HELP)
        ttk.Label(self.body, text="Crest heights", style="Body.TLabel").pack(
            anchor="w", pady=(GAP, 0)
        )
        hint(self.body, CREST_HELP)
        self.points = ttk.Frame(self.body, style="Panel.TFrame")
        self.points.pack(fill="x", pady=(2, 0))
        # One height per point; the variables outlive their rows, so a draft that loses
        # and regains points keeps what was typed.
        self.crests: list[tk.StringVar] = []
        self._rows: list[tuple[ttk.Label, ttk.Entry, ttk.Label, ttk.Label]] = []
        self.marks: list[tk.StringVar] = []
        self.count = 0
        self.facts = tk.StringVar(self)
        self.standing = tk.StringVar(self)
        self.limits = tk.StringVar(self)
        hint(self.body, textvariable=self.facts, style="Body.TLabel").pack_configure(pady=(GAP, 0))
        self.standing_label = hint(self.body, textvariable=self.standing, style="Warning.TLabel")
        self.limits_label = hint(self.body, textvariable=self.limits)
        hint(self.body, RANGE_RULES).pack_configure(pady=(GAP, 0))
        self._busy = False

    def _row(self, index: int) -> None:
        """Make point ``index``'s row (and its height) when it does not exist yet."""
        while len(self.crests) <= index:
            variable = tk.StringVar(self)
            variable.trace_add("write", self._typed_changed)
            self.crests.append(variable)
        while len(self._rows) <= index:
            k = len(self._rows)
            mark = tk.StringVar(self)
            self.marks.append(mark)
            self._rows.append((
                ttk.Label(self.points, text=f"Point {k + 1}", style="Body.TLabel"),
                ttk.Entry(self.points, textvariable=self.crests[k], width=8),
                ttk.Label(self.points, text="m", style="Body.TLabel"),
                ttk.Label(self.points, textvariable=mark, style="Help.TLabel"),
            ))

    def set_points(self, count: int) -> None:
        """Show a height for each of ``count`` points."""
        for index in range(count):
            self._row(index)
        for index, row in enumerate(self._rows):
            for column, widget in enumerate(row):
                if index < count:
                    widget.grid(row=index, column=column, sticky="w", padx=(0, GAP // 2),
                                pady=1)
                    if column == 1:
                        widget["state"] = "disabled" if self._busy else "normal"
                else:
                    widget.grid_remove()
        self.count = count
        self._mark()

    def _typed_changed(self, *_args: str) -> None:
        self._mark()

    def _typed(self) -> tuple[float | None, ...] | None:
        """The heights as typed, or None while one is not a number."""
        try:
            return tuple(
                _number(self.crests[i].get(), "A crest height") for i in range(self.count)
            )
        except ValueError:
            return None

    def _mark(self) -> None:
        """Name each shown point as the build will: an end, a pass or a summit."""
        typed = self._typed()
        kinds = crest_kinds(typed) if typed is not None and self.count else ()
        for index in range(self.count):
            kind = kinds[index] if kinds else ""
            blank = typed is not None and typed[index] is None
            default = filled_crests(typed)[index] if blank and typed is not None else None
            self.marks[index].set(
                kind + ("" if default is None else f" · {default:,.0f} m")
            )

    def snapshot(self) -> tuple[str, ...]:
        return (
            *super().snapshot(), self.width.get(), self.foreland.get(),
            *(self.crests[i].get() for i in range(self.count)),
        )

    def load(self, item: Structure | None, name: str) -> None:
        super().load(item, name)
        drawn = cast(DrawnRange | None, item)
        self.width.set(f"{(DEFAULT_WIDTH_KM if drawn is None else drawn.width_km):g}")
        self.foreland.set("none" if drawn is None else drawn.foreland)
        heights = () if drawn is None else drawn.crest_m
        for index, height in enumerate(heights):
            self._row(index)
            self.crests[index].set("" if height is None else f"{height:g}")
        for variable in self.crests[len(heights):]:
            variable.set("")
        self.set_points(len(heights))

    def read(
        self, id_: str, vertices: tuple[Point2D, ...], current: Structure | None
    ) -> DrawnRange:
        width = _number(self.width.get(), "A range's width")
        if width is None:
            raise ValueError("Give the range's width: 1-800 km, foot to foot.")
        crests = tuple(
            _number(self.crests[i].get(), f"Point {i + 1}'s crest height")
            if i < len(self.crests) else None
            for i in range(len(vertices))
        )
        return DrawnRange(
            id_, self.name.get().strip(), vertices, crests, width,
            cast(Foreland, self.foreland.get()),
        )

    def show(self, checked: Checked, item: Structure | None) -> None:
        limits = checked.range_limits
        if item is None:
            facts, standing = DRAFTING, ""
        else:
            drawn = cast(DrawnRange, item)
            facts = _facts(checked, drawn)
            limit = limits.ranges.get(item.id)
            standing = "" if limit is None else carried(drawn, limit, limits)
        self.facts.set(facts)
        self.standing.set(checked.range_refusal or standing)
        self.limits.set(limits_text(limits))
        if self.standing.get():
            self.standing_label.pack(fill="x", pady=(2, 0), before=self.limits_label)
        else:
            self.standing_label.pack_forget()

    def set_busy(self, busy: bool) -> None:
        super().set_busy(busy)
        self._busy = busy
        state = "disabled" if busy else "normal"
        self.width_entry["state"] = state
        for value in FORELANDS:
            self.foreland_input.set_enabled(value, not busy)
        for _label, entry, _unit, _mark in self._rows:
            entry["state"] = state


def _store(recipe: WorldGeologyRecipe, items: tuple[Structure, ...]) -> WorldGeologyRecipe:
    return replace(recipe, ranges=tuple(cast(DrawnRange, i) for i in items))


def _first_change(a: tuple[Point2D, ...], b: tuple[Point2D, ...]) -> int:
    """The first index where two point lists differ, or the shorter one's length."""
    return next((i for i, (p, q) in enumerate(zip(a, b, strict=False)) if p != q),
                min(len(a), len(b)))


def moved(item: Structure, vertices: tuple[Point2D, ...]) -> DrawnRange:
    """A range with its points edited on the map, its heights kept with their points.

    A point added on a leg takes the height the crest has there (the straight slope
    between its neighbours), blank where both are blank inside the range; a deleted
    point takes its height with it. ``ValueError`` when the result is invalid.
    """
    drawn = cast(DrawnRange, item)
    before, crests = drawn.vertices, list(drawn.crest_m)
    if len(vertices) == len(before) + 1:
        k = _first_change(before, vertices)
        if 0 < k < len(before):
            a, b = before[k - 1], before[k]
            filled = filled_crests(drawn.crest_m)
            span = dist(a, b)
            t = dist(a, vertices[k]) / span if span else 0.5
            height = filled[k - 1] + t * (filled[k] - filled[k - 1])
            blank = crests[k - 1] is None and crests[k] is None and height == DEFAULT_CREST_M
            crests.insert(k, None if blank else float(round(height)))
        else:
            crests.insert(k, None)
    elif len(vertices) == len(before) - 1:
        del crests[_first_change(vertices, before)]
    return replace(drawn, vertices=vertices, crest_m=tuple(crests))


def _shaped(checked: Checked, id_: str) -> Shaped | None:
    """The crest and foot the build shapes, from the checked ranges."""
    lines = checked.ranges
    if lines is None:
        return None
    k = next((k for k, line in enumerate(lines.lines) if line.id == id_), None)
    if k is None:
        return None
    shape = lines.shapes[k]
    return Shaped(shape.crest, shape.foot)


def _notes(item: Structure) -> Mapping[int, str]:
    return {k: "pass" for k in _passes(cast(DrawnRange, item).crest_m)}


RANGES = StructureKind(
    key="range",
    noun="Range",
    group="Ranges · drawn as their crest",
    closed=False,
    great_circles=True,
    joins=False,
    max_points=MAX_RANGE_VERTICES,
    colour=MAP_RANGE,
    items=lambda recipe: recipe.ranges,
    store=_store,
    form=RangeForm,
    label=_label,
    limit=lambda checked, id_: checked.range_limits.ranges.get(id_),
    draft_status=(
        "Click the range's crest points from one end to the other, at least "
        f"{MIN_RANGE_SPACING_KM:,.0f} km apart. Enter: finish · Backspace: remove the last "
        "point · Escape: cancel. Its foreland side is seen from the first point."
    ),
    moved=moved,
    shaped=_shaped,
    notes=_notes,
)
