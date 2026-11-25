# pyright: reportUnknownMemberType=false
"""Drag, insert and delete the vertices of one shape drawn on a ``FlatMapCanvas``.

A screen that edits outlines or lines owns one ``VertexHandles``. It says which shape
is editable now (``shape``), how its map coordinates reach the canvas and back, and
at which east-west offsets the shape is drawn; it draws the shape itself (using
``shown`` so a drag in progress is seen) and calls ``draw`` to add the handles.
Finished edits go to ``commit`` with the shape's new vertices, once per gesture; the
screen validates and applies them and calls ``reset`` when it is done. ``snap`` may
place a dragged vertex on something else, such as the line a river joins.

Gestures: a press within ``HANDLE_PX`` of a handle drags that vertex; a press within
``EDGE_PX`` of an edge (and not on a handle) inserts a vertex there, dragged on if
the pointer moves. Any other press is left to the canvas (panning and clicks).
"""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable, Sequence
from dataclasses import dataclass

from map_maker.terrain.map_canvas import FlatMapCanvas, PointerGrab
from map_maker.terrain.ui_style import MAP_BACKGROUND, MAP_HIGHLIGHT, MAP_TEXT
from map_maker.terrain.vertex_edit import (
    Point,
    delete_vertex,
    edge_point,
    insert_vertex,
    move_vertex,
    nearest_edge,
    nearest_vertex,
)

HANDLE_PX = 6.0  # a press this close to a vertex handle grabs the vertex
EDGE_PX = 5.0  # a press this close to an edge (off the handles) inserts a vertex
HANDLE_HALF = 3.5  # half the side of a drawn handle


@dataclass(frozen=True, slots=True)
class EditableShape:
    """The vertices (map coordinates) of the shape that can be edited now."""

    vertices: tuple[Point, ...]
    closed: bool


def _word(shape: EditableShape) -> str:
    """What a vertex is called in messages: an outline's corner, a line's point."""
    return "Corner" if shape.closed else "Point"


class VertexHandles:
    def __init__(
        self,
        canvas: FlatMapCanvas,
        *,
        shape: Callable[[], EditableShape | None],
        to_canvas: Callable[[Point], Point],
        to_map: Callable[[Point], Point],
        offsets: Callable[[], Sequence[float]],
        commit: Callable[[str, tuple[Point, ...]], None],
        snap: Callable[[Point], Point | None] = lambda _point: None,
    ) -> None:
        self.canvas = canvas
        self._shape = shape
        self._to_canvas = to_canvas
        self.to_map = to_map
        self._offsets = offsets
        self.commit = commit
        self.snap = snap  # a canvas position to the map point a dragged vertex snaps to
        self.preview: tuple[Point, ...] | None = None  # a drag, or an edit being applied
        self.active: int | None = None  # the vertex last grabbed or inserted
        self.hovered: int | None = None
        canvas.grab = self._grab
        canvas.bind("<Motion>", self._motion, add="+")
        canvas.bind("<Leave>", lambda _e: self._hover(None), add="+")

    def shown(self, vertices: tuple[Point, ...]) -> tuple[Point, ...]:
        """What to draw for the editable shape: the edit in progress, else ``vertices``."""
        return vertices if self.preview is None else self.preview

    def reset(self) -> None:
        """Drop the edit in progress (it was applied or refused)."""
        self.preview = None

    def forget(self) -> None:
        """Another shape, or another version of it: drop the edit and the chosen vertex."""
        self.preview, self.active, self.hovered = None, None, None

    def copies(self, vertices: Sequence[Point]) -> list[list[Point]]:
        """Canvas positions of ``vertices`` on every drawn copy."""
        return [
            [self._to_canvas((x + offset, y)) for x, y in vertices] for offset in self._offsets()
        ]

    def draw(self, canvas: FlatMapCanvas) -> None:
        """Draw the editable shape's handles (call from the screen's overlay)."""
        shape = self._shape()
        if shape is None:
            return
        rect = canvas.map_rect()
        for points in self.copies(self.shown(shape.vertices)):
            for index, (x, y) in enumerate(points):
                if not (rect[0] <= x <= rect[2] and rect[1] <= y <= rect[3]):
                    continue
                size = HANDLE_HALF + (1.5 if index == self.hovered else 0.0)
                canvas.create_rectangle(
                    x - size, y - size, x + size, y + size,
                    fill=MAP_HIGHLIGHT if index in (self.active, self.hovered) else MAP_TEXT,
                    outline=MAP_BACKGROUND,
                )

    def delete(self) -> bool:
        """Delete the hovered vertex, else the active one; False when there is none.

        Raises ``ValueError`` when the shape would fall below its minimum.
        """
        shape = self._shape()
        target = self.hovered if self.hovered is not None else self.active
        if shape is None or target is None or target >= len(shape.vertices):
            return False
        vertices = delete_vertex(shape.vertices, target, closed=shape.closed)
        self.active = self.hovered = None
        self.preview = vertices
        self.commit(f"{_word(shape)} deleted", vertices)
        return True

    # Pointer

    def _hits(self, point: Point) -> tuple[EditableShape, int | None, Point | None, int]:
        """The shape, the vertex under ``point`` (or where one is inserted) and its copy."""
        shape = self._shape()
        assert shape is not None
        copies, rect = self.copies(shape.vertices), self.canvas.map_rect()
        vertex = nearest_vertex(copies, point, HANDLE_PX, rect)
        if vertex is not None:
            return shape, vertex.index, None, vertex.copy
        edge = nearest_edge(copies, point, EDGE_PX, closed=shape.closed, bounds=rect)
        if edge is not None:
            return shape, edge.index, edge_point(shape.vertices, edge), edge.copy
        return shape, None, None, -1

    def _grab(self, point: Point) -> PointerGrab | None:
        if self._shape() is None:
            return None
        shape, index, inserted, copy = self._hits(point)
        if index is None:
            return None
        vertices = shape.vertices
        if inserted is not None:
            vertices = insert_vertex(vertices, index, inserted)
            self.preview = vertices
        self.active = index
        self.canvas.draw_overlay()
        return _VertexDrag(self, shape, vertices, index, self._offsets()[copy],
                           inserted is not None)

    def _motion(self, event: tk.Event[tk.Misc]) -> None:
        self._hover((float(event.x), float(event.y)))

    def _hover(self, point: Point | None) -> None:
        index, shape = None, self._shape()
        if point is not None and shape is not None:
            hit = nearest_vertex(self.copies(shape.vertices), point, HANDLE_PX,
                                 self.canvas.map_rect())
            index = None if hit is None else hit.index
        if index != self.hovered:
            self.hovered = index
            self.canvas.configure(cursor="fleur" if index is not None else "")
            self.canvas.draw_overlay()


class _VertexDrag:
    """One press on a handle or an edge, until the button is let go."""

    def __init__(
        self, handles: VertexHandles, shape: EditableShape, vertices: tuple[Point, ...],
        index: int, offset: float, inserted: bool,
    ) -> None:
        self.handles, self.before, self.vertices = handles, shape.vertices, vertices
        self.word = _word(shape)
        self.index, self.offset, self.inserted = index, offset, inserted

    def move(self, point: Point) -> None:
        snapped = self.handles.snap(point)
        x, y = snapped if snapped is not None else self.handles.to_map(point)
        # The copy grabbed is drawn ``offset`` east of the stored shape.
        self.vertices = move_vertex(self.vertices, self.index, (x - self.offset, y))
        self.handles.preview = self.vertices
        self.handles.canvas.draw_overlay()

    def release(self, point: Point, *, dragged: bool) -> None:
        if dragged:
            self.move(point)
        if self.vertices == self.before:
            self.cancel()
            return
        self.handles.preview = self.vertices
        self.handles.commit(
            f"{self.word} added" if self.inserted else f"{self.word} moved", self.vertices
        )

    def cancel(self) -> None:
        self.handles.preview = None
        self.handles.canvas.draw_overlay()
