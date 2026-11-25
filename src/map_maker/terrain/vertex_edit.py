"""Vertex editing of outlines and lines, independent of Tk.

An editable shape is a tuple of vertices, closed (an outline: the last vertex joins
the first) or open (a line). Hit-testing works on the shape's drawn copies in canvas
pixels, so a shape drawn more than once (across the map's east-west seam) can be
grabbed on any copy; every copy lists the same vertices in the same order. Edits
return a new tuple and never change their input.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from math import hypot

type Point = tuple[float, float]
type Rect = tuple[float, float, float, float]


@dataclass(frozen=True, slots=True)
class VertexHit:
    """A vertex near the pointer: its index and the drawn copy it was found on."""

    index: int
    copy: int
    distance: float


@dataclass(frozen=True, slots=True)
class EdgeHit:
    """An edge near the pointer.

    ``index`` is where a vertex inserted on the edge goes (the edge runs from vertex
    ``index - 1`` to vertex ``index``, or to vertex 0 for a closed shape's last edge);
    ``t`` is the nearest point's share of the way along the edge.
    """

    index: int
    copy: int
    t: float
    distance: float


def minimum_vertices(closed: bool) -> int:
    """The fewest vertices a shape keeps: three for an outline, two for a line."""
    return 3 if closed else 2


def _inside(point: Point, bounds: Rect | None) -> bool:
    if bounds is None:
        return True
    left, top, right, bottom = bounds
    return left <= point[0] <= right and top <= point[1] <= bottom


def nearest_vertex(
    copies: Sequence[Sequence[Point]], pointer: Point, tolerance: float,
    bounds: Rect | None = None,
) -> VertexHit | None:
    """The vertex nearest ``pointer`` within ``tolerance`` on any copy, inside ``bounds``."""
    best: VertexHit | None = None
    for copy, points in enumerate(copies):
        for index, point in enumerate(points):
            distance = hypot(point[0] - pointer[0], point[1] - pointer[1])
            if distance <= tolerance and _inside(point, bounds) and (
                best is None or distance < best.distance
            ):
                best = VertexHit(index, copy, distance)
    return best


def nearest_edge(
    copies: Sequence[Sequence[Point]], pointer: Point, tolerance: float, *, closed: bool,
    bounds: Rect | None = None,
) -> EdgeHit | None:
    """The edge nearest ``pointer`` within ``tolerance`` on any copy.

    The nearest point on the edge must lie inside ``bounds``, so an edge is only
    found where it is drawn.
    """
    best: EdgeHit | None = None
    for copy, points in enumerate(copies):
        count = len(points)
        for start in range(count if closed and count > 2 else count - 1):
            (ax, ay), (bx, by) = points[start], points[(start + 1) % count]
            dx, dy = bx - ax, by - ay
            length2 = dx * dx + dy * dy
            if length2 == 0:
                continue
            t = min(1.0, max(0.0, ((pointer[0] - ax) * dx + (pointer[1] - ay) * dy) / length2))
            near = (ax + t * dx, ay + t * dy)
            distance = hypot(near[0] - pointer[0], near[1] - pointer[1])
            if distance <= tolerance and _inside(near, bounds) and (
                best is None or distance < best.distance
            ):
                best = EdgeHit(start + 1, copy, t, distance)
    return best


def edge_point(vertices: Sequence[Point], hit: EdgeHit) -> Point:
    """The point of the stored shape where ``hit`` lies on its edge.

    Copies are drawn by an affine map of the stored vertices, so the same share
    along the stored edge is the same point.
    """
    a, b = vertices[hit.index - 1], vertices[hit.index % len(vertices)]
    return a[0] + hit.t * (b[0] - a[0]), a[1] + hit.t * (b[1] - a[1])


def _check_index(vertices: Sequence[Point], index: int) -> None:
    if not 0 <= index < len(vertices):
        raise IndexError(f"Vertex {index} is not in a shape of {len(vertices)} vertices.")


def move_vertex(vertices: Sequence[Point], index: int, point: Point) -> tuple[Point, ...]:
    _check_index(vertices, index)
    return (*vertices[:index], point, *vertices[index + 1:])


def insert_vertex(vertices: Sequence[Point], index: int, point: Point) -> tuple[Point, ...]:
    """Insert ``point`` before vertex ``index`` (``len(vertices)`` appends it)."""
    if not 0 <= index <= len(vertices):
        raise IndexError(f"Cannot insert at {index} in a shape of {len(vertices)} vertices.")
    return (*vertices[:index], point, *vertices[index:])


def delete_vertex(vertices: Sequence[Point], index: int, *, closed: bool) -> tuple[Point, ...]:
    """Remove vertex ``index``; refused (``ValueError``) below the shape's minimum."""
    _check_index(vertices, index)
    floor = minimum_vertices(closed)
    if len(vertices) <= floor:
        raise ValueError(
            f"{'An outline' if closed else 'A line'} keeps at least {floor} "
            f"{'corners' if closed else 'points'}."
        )
    return (*vertices[:index], *vertices[index + 1:])
