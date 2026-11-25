# pyright: reportUnknownMemberType=false
"""Drawn structures in the Geology step: the parts every kind shares.

A kind of structure (rivers and lakes now; ranges later) is a line or an outline in
the geology recipe. Its ``StructureKind`` says how it is listed, named, drafted,
stored in the recipe, drawn and how it stands at the chosen build size; its
``StructureForm`` fills the form's structure slot from the checked structures
(``Checked``). The editor uses these parts for the kind's group in the list, drafting
by clicks, corner editing, picking it on the map and drawing it over the map, so a new
kind adds a kind and a form rather than new editor code.
"""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable, Sequence
from dataclasses import Field, dataclass, replace
from tkinter import ttk
from typing import Any, ClassVar, Protocol
from uuid import uuid4

from map_maker.terrain.application.world_rivers import RiverCourses, RiverLimits
from map_maker.terrain.domain.geometry import Point2D
from map_maker.terrain.domain.world import WorldFrame
from map_maker.terrain.domain.world_geology import WorldGeologyRecipe
from map_maker.terrain.domain.world_structures import great_circle_line
from map_maker.terrain.map_canvas import FlatMapCanvas
from map_maker.terrain.ui_components import field
from map_maker.terrain.ui_style import MAP_BACKGROUND, MAP_HIGHLIGHT, MAP_WARNING
from map_maker.terrain.vertex_edit import edge_point, minimum_vertices, nearest_edge

PICK_PX = 6.0  # a click this close to a drawn structure's line selects it, or joins it
LINE_STEP_KM = 25.0  # great-circle legs are drawn through points this far apart

type Copies = Sequence[Sequence[tuple[float, float]]]  # one shape's drawn copies, canvas px


class Structure(Protocol):
    """A drawn structure's dataclass: an ID, a name and its points on the source map."""

    __dataclass_fields__: ClassVar[dict[str, Field[Any]]]

    @property
    def id(self) -> str: ...

    @property
    def name(self) -> str: ...

    @property
    def vertices(self) -> tuple[Point2D, ...]: ...


class Limit(Protocol):
    """Why the chosen build size would not honour a structure."""

    @property
    def needs(self) -> str:
        """The size that would, in words."""
        ...


@dataclass(frozen=True)
class Checked:
    """The applied structures as a build would take them, at the chosen build size.

    ``courses`` is None when a build would refuse the drawn rivers and lakes, and
    ``problem`` then says why; ``limits`` are measured on what the world accepted.
    """

    recipe: WorldGeologyRecipe
    courses: RiverCourses | None
    limits: RiverLimits
    problem: str | None

    @property
    def refusal(self) -> str:
        """The build's refusal as a form shows it, or "" when there is none."""
        return (
            "" if self.problem is None
            else f"A build would refuse the drawn rivers and lakes: {self.problem}"
        )


class StructureForm(ttk.Frame):
    """A structure's form in the editor's structure slot: its name, then the kind's own.

    A kind's form adds its fields to ``body`` and extends ``snapshot``, ``load`` and
    ``read``; ``read`` builds the structure from the form and the drawn points, and
    raises ``ValueError`` with the domain's message when they are invalid.
    """

    def __init__(self, parent: tk.Misc, noun: str) -> None:
        super().__init__(parent, style="Panel.TFrame")
        self.name = tk.StringVar(self)
        self.name_entry = field(self, f"{noun} name", self.name, width=24)
        self.body = ttk.Frame(self, style="Panel.TFrame")
        self.body.pack(fill="x")

    def snapshot(self) -> tuple[str, ...]:
        return (self.name.get(),)

    def load(self, item: Structure | None, name: str) -> None:
        """Show ``item``, or a new structure called ``name`` being drafted."""
        self.name.set(item.name if item is not None else name)

    def read(self, id_: str, vertices: tuple[Point2D, ...], current: Structure | None) -> Structure:
        raise NotImplementedError

    def show(self, checked: Checked, item: Structure | None) -> None:
        """Show what the checks say of ``item``, or of a new one being drafted (None)."""

    def set_busy(self, busy: bool) -> None:
        self.name_entry["state"] = "disabled" if busy else "normal"


@dataclass(frozen=True)
class StructureKind:
    """One kind of drawn structure as the editor lists, drafts, stores and draws it.

    ``key`` is the ID prefix (IDs are ``key-…``); ``items`` and ``store`` read and
    replace the kind's list in a recipe; ``form`` makes the kind's form. ``label`` is a
    structure's line in the list and ``limit`` why the chosen build size would not
    honour it (None when it would).
    """

    key: str
    noun: str  # "River": in default names and messages
    group: str  # the list's group row
    closed: bool  # an outline (True) or a line from its first point to its last
    great_circles: bool  # its legs are great circles on the planet, not straight on the map
    joins: bool  # a point placed on another of its kind's lines lands on it (a tributary)
    max_points: int
    colour: str  # on the map
    items: Callable[[WorldGeologyRecipe], Sequence[Structure]]
    store: Callable[[WorldGeologyRecipe, tuple[Structure, ...]], WorldGeologyRecipe]
    form: Callable[[tk.Misc], StructureForm]
    label: Callable[[Checked, Structure], str]
    limit: Callable[[RiverLimits, str], Limit | None]
    draft_status: str  # what to do while drafting one

    @property
    def group_id(self) -> str:
        return self.key + "s"

    @property
    def min_points(self) -> int:
        return minimum_vertices(self.closed)

    def line(self, frame: WorldFrame, vertices: Sequence[Point2D]) -> tuple[Point2D, ...]:
        """The points to draw ``vertices`` through on the source map, as the planet sees them."""
        if self.great_circles:
            return great_circle_line(frame, vertices, LINE_STEP_KM)
        return tuple(vertices)

    def owns(self, key: str) -> bool:
        return key.startswith(self.key + "-")

    def new_id(self) -> str:
        return f"{self.key}-{uuid4().hex}"

    def find(self, recipe: WorldGeologyRecipe, id_: str) -> Structure | None:
        return next((item for item in self.items(recipe) if item.id == id_), None)

    def put(self, recipe: WorldGeologyRecipe, item: Structure) -> WorldGeologyRecipe:
        """``recipe`` with ``item`` replacing the one of its ID, or added last."""
        items = tuple(self.items(recipe))
        if any(i.id == item.id for i in items):
            return self.store(recipe, tuple(item if i.id == item.id else i for i in items))
        return self.store(recipe, (*items, item))

    def moved(self, item: Structure, vertices: tuple[Point2D, ...]) -> Structure:
        """``item`` with its points edited; ``ValueError`` when they are invalid."""
        return replace(item, vertices=vertices)

    def remove(self, recipe: WorldGeologyRecipe, id_: str) -> WorldGeologyRecipe:
        return self.store(recipe, tuple(i for i in self.items(recipe) if i.id != id_))

    def next_name(self, recipe: WorldGeologyRecipe) -> str:
        names = {i.name.casefold() for i in self.items(recipe)}
        number = 1
        while f"{self.noun} {number}".casefold() in names:
            number += 1
        return f"{self.noun} {number}"


def kind_of(kinds: Sequence[StructureKind], key: str) -> StructureKind | None:
    """The kind whose IDs ``key`` belongs to."""
    return next((kind for kind in kinds if kind.owns(key)), None)


def unwrap_next(previous: Point2D | None, position: Point2D, width: float) -> Point2D:
    """A clicked point placed the world copy nearest the previous point of a draft.

    So a line or outline drawn across the map's left or right edge continues past it.
    """
    if previous is None:
        return position
    return position[0] + round((previous[0] - position[0]) / width) * width, position[1]


def pick_structure(
    shapes: Sequence[tuple[str, Copies, bool]],
    pointer: tuple[float, float],
    bounds: tuple[float, float, float, float],
    tolerance: float = PICK_PX,
) -> str | None:
    """The ID of the structure whose drawn line passes nearest ``pointer``.

    ``shapes`` lists each structure's ID, its drawn copies in canvas pixels and
    whether it is closed. Only lines within ``tolerance`` pixels, where they are
    drawn inside ``bounds``, count; None when there is none.
    """
    best: tuple[float, str] | None = None
    for id_, copies, closed in shapes:
        hit = nearest_edge(copies, pointer, tolerance, closed=closed, bounds=bounds)
        if hit is not None and (best is None or hit.distance < best[0]):
            best = (hit.distance, id_)
    return None if best is None else best[1]


def snap_point(
    lines: Sequence[tuple[Sequence[Point2D], Copies, bool]],
    offsets: Sequence[float],
    pointer: tuple[float, float],
    bounds: tuple[float, float, float, float],
    tolerance: float = PICK_PX,
) -> Point2D | None:
    """The point on the nearest drawn line within ``tolerance`` pixels of ``pointer``.

    ``lines`` lists each line's drawn points on the source map, their copies in canvas
    pixels (drawn ``offsets`` east of the stored line) and whether it is closed. The
    point is where the pointer is, on that copy, so a river's mouth placed there lies on
    the line it joins. None when no line is that close.
    """
    best: tuple[float, Sequence[Point2D], int, Point2D] | None = None
    for points, copies, closed in lines:
        hit = nearest_edge(copies, pointer, tolerance, closed=closed, bounds=bounds)
        if hit is not None and (best is None or hit.distance < best[0]):
            best = (hit.distance, points, hit.copy, edge_point(points, hit))
    if best is None:
        return None
    x, y = best[3]
    return x + offsets[best[2]], y


def draw_structure(
    canvas: FlatMapCanvas,
    copies: Copies,
    *,
    closed: bool,
    colour: str,
    selected: bool,
    warned: bool = False,
    label: str = "",
) -> None:
    """One structure over the map, on each drawn copy.

    A line shows its direction with a dot at its first point and an arrow at its last.
    A structure the chosen build size would not honour (``warned``) is dashed in the
    warning colour; the selected one is wider and highlighted.
    """
    left, top, right, bottom = canvas.map_rect()
    fill = MAP_HIGHLIGHT if selected else MAP_WARNING if warned else colour
    for points in copies:
        if not points:
            continue
        if len(points) == 1:
            x, y = points[0]
            canvas.create_oval(x - 4, y - 4, x + 4, y + 4, fill=fill, outline=MAP_BACKGROUND)
            continue
        coordinates = [v for point in (*points, points[0]) for v in point] if closed else [
            v for point in points for v in point
        ]
        line = canvas.create_line(
            *coordinates, fill=fill, width=4 if selected else 2, dash=(6, 3) if warned else (),
        )
        if not closed:  # a line runs from its first point to the arrow at its last
            canvas.itemconfigure(line, arrow="last", arrowshape=(10, 12, 4))
        x, y = points[0]
        if not closed:
            canvas.create_oval(x - 3, y - 3, x + 3, y + 3, fill=fill, outline=MAP_BACKGROUND)
        if label and left <= x <= right and top <= y <= bottom:
            canvas.create_text(x + 6, y - 6, text=label, fill=fill, anchor="sw")
