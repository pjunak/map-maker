"""Vertex editing geometry: hit-testing on drawn copies and edits of open and closed shapes."""

import pytest

from map_maker.terrain.vertex_edit import (
    Point,
    delete_vertex,
    edge_point,
    insert_vertex,
    minimum_vertices,
    move_vertex,
    nearest_edge,
    nearest_vertex,
)

SQUARE = ((0.0, 0.0), (10.0, 0.0), (10.0, 10.0), (0.0, 10.0))


def drawn(vertices: tuple[Point, ...], *offsets: float) -> list[list[Point]]:
    """Copies drawn ``offset`` pixels east, as a screen does at the seam (2 px a unit)."""
    return [[(2 * x + offset, 2 * y) for x, y in vertices] for offset in offsets]


def test_nearest_vertex_takes_the_closest_within_tolerance_on_any_copy() -> None:
    copies = drawn(SQUARE, 0.0, 100.0)
    hit = nearest_vertex(copies, (21.0, 1.0), 6.0)
    assert hit is not None and (hit.index, hit.copy) == (1, 0)
    hit = nearest_vertex(copies, (102.0, 19.0), 6.0)  # the east copy's last vertex
    assert hit is not None and (hit.index, hit.copy) == (3, 1)
    assert nearest_vertex(copies, (10.0, 10.0), 6.0) is None
    # A copy outside the drawn bounds is not grabbable.
    assert nearest_vertex(copies, (102.0, 19.0), 6.0, bounds=(0.0, 0.0, 50.0, 50.0)) is None


def test_nearest_edge_gives_the_insert_position_including_a_closed_shape_last_edge() -> None:
    copies = drawn(SQUARE, 0.0)
    hit = nearest_edge(copies, (5.0, 2.0), 3.0, closed=True)
    assert hit is not None and hit.index == 1 and hit.t == pytest.approx(0.25)
    assert edge_point(SQUARE, hit) == pytest.approx((2.5, 0.0))
    closing = nearest_edge(copies, (-1.0, 10.0), 3.0, closed=True)  # vertex 3 back to 0
    assert closing is not None and closing.index == 4
    assert edge_point(SQUARE, closing) == pytest.approx((0.0, 5.0))
    assert insert_vertex(SQUARE, closing.index, (0.0, 5.0))[-1] == (0.0, 5.0)
    # An open line has no closing edge.
    assert nearest_edge(copies, (-1.0, 10.0), 3.0, closed=False) is None
    assert nearest_edge(copies, (10.0, 10.0), 3.0, closed=True) is None


def test_edge_hits_on_a_seam_copy_land_on_the_stored_edge() -> None:
    line = ((170.0, 5.0), (190.0, 5.0))  # stored east of a 180-wide frame
    copies = drawn(line, -360.0, 0.0)
    hit = nearest_edge(copies, (10.0, 11.0), 3.0, closed=False, bounds=(0.0, 0.0, 360.0, 180.0))
    assert hit is not None and hit.copy == 0
    assert edge_point(line, hit) == pytest.approx((185.0, 5.0))


def test_edits_return_new_shapes_and_keep_the_minimum() -> None:
    moved = move_vertex(SQUARE, 2, (12.0, 12.0))
    assert moved[2] == (12.0, 12.0) and SQUARE[2] == (10.0, 10.0)
    assert insert_vertex(SQUARE, 1, (5.0, 0.0))[:3] == ((0.0, 0.0), (5.0, 0.0), (10.0, 0.0))
    assert delete_vertex(SQUARE, 0, closed=True) == SQUARE[1:]
    assert minimum_vertices(True) == 3 and minimum_vertices(False) == 2
    with pytest.raises(ValueError, match="at least 3"):
        delete_vertex(SQUARE[:3], 0, closed=True)
    assert delete_vertex(SQUARE[:3], 0, closed=False) == SQUARE[1:3]
    with pytest.raises(ValueError, match="at least 2"):
        delete_vertex(SQUARE[:2], 0, closed=False)
    with pytest.raises(IndexError):
        move_vertex(SQUARE, 4, (0.0, 0.0))
    with pytest.raises(IndexError):
        insert_vertex(SQUARE, 5, (0.0, 0.0))
