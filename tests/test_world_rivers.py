"""Drawn rivers for the editor: the world check and the limits by build size; and the
report lines of drawn rivers and lakes."""

from dataclasses import replace
from itertools import pairwise
from math import pi, sqrt
from pathlib import Path

import pytest

from map_maker.terrain.application.structure_report import structure_report, structure_warning
from map_maker.terrain.application.world import open_world
from map_maker.terrain.application.world_rivers import (
    RiverCourses,
    check_rivers,
    river_limits,
)
from map_maker.terrain.domain.planet import MAX_PLANET_NODES
from map_maker.terrain.domain.world_geology import blank_geology
from map_maker.terrain.domain.world_structures import DrawnLake, DrawnRiver, great_circle_line
from map_maker.terrain.pipeline.world import WorldMap

FOUR_SHORES = Path(__file__).parents[1] / "examples/world/four-shores.world.json"
# On the four-shores example: a trunk to the north coast, a tributary ending on the
# trunk's second point, and a river about 250 km long to the east coast.
TRUNK = DrawnRiver(
    "river-trunk", "Trunk", ((60.0, 60.0), (100.0, 62.0), (130.0, 58.0), (150.0, 56.0))
)
BRANCH = DrawnRiver("river-branch", "Branch", ((120.0, 85.0), (115.0, 72.0), (100.0, 62.0)))
SHORT = DrawnRiver("river-short", "Short", ((264.5, 88.0), (268.0, 88.0)))


@pytest.fixture(scope="module")
def world() -> WorldMap:
    return open_world(FOUR_SHORES)


def test_rivers_are_checked_against_the_world_with_what_each_ends_in(world: WorldMap) -> None:
    recipe = replace(blank_geology(world.project), rivers=(BRANCH, TRUNK, SHORT))
    courses = check_rivers(world, recipe)
    assert courses.ends_on == {
        "river-trunk": None, "river-branch": "river-trunk", "river-short": None
    }
    assert [c.id for c in courses.drawn][-1] == "river-branch"  # trunks first
    assert all(len(c) == len(d.line) for c, d in zip(courses.coast_m, courses.drawn, strict=True))
    empty = check_rivers(world, blank_geology(world.project))
    assert empty.ends_on == {} and empty.drawn == ()


@pytest.mark.parametrize(("vertices", "message"), [
    (((300.0, 100.0), (180.0, 90.0)), "Bad: a river must start on land."),
    (((100.0, 60.0), (150.0, 140.0), (240.0, 150.0), (260.0, 160.0)),
     "Bad: a river must run on land to its mouth; it crosses the sea near"),
    (((60.0, 60.0), (100.0, 60.0)),
     "Bad: a river must end in the sea, in a drawn lake or on another river."),
])
def test_a_river_the_world_refuses_names_itself(
    world: WorldMap, vertices: tuple[tuple[float, float], ...], message: str
) -> None:
    bad = DrawnRiver("river-bad", "Bad", vertices)
    recipe = replace(blank_geology(world.project), rivers=(bad,))
    with pytest.raises(ValueError, match=message.replace(".", r"\.")):
        check_rivers(world, recipe)


def test_the_limits_follow_the_build_size_and_name_the_size_that_enforces(
    world: WorldMap,
) -> None:
    recipe = replace(blank_geology(world.project), rivers=(TRUNK, BRANCH, SHORT))
    courses = check_rivers(world, recipe)
    radius_m = world.project.frame.radius_km * 1000
    quick = river_limits(courses, 50_000)
    spacing_km = sqrt(4 * pi * radius_m**2 / 50_000) / 1e3
    assert quick.spacing_km == pytest.approx(spacing_km)
    assert quick.apart_km == pytest.approx(3 * spacing_km)
    assert quick.except_km == pytest.approx(6 * spacing_km)
    short = quick.rivers["river-short"]
    assert short is not None and short.reason.startswith("it is ") and "km long" in short.reason
    assert 50_000 < short.needs_nodes <= 200_000
    assert short.needs == f"needs {short.needs_nodes:,} nodes"
    assert quick.rivers["river-trunk"] is None and quick.rivers["river-branch"] is None
    standard = river_limits(courses, 200_000)
    assert all(limit is None for limit in standard.rivers.values())
    assert standard.apart_km < quick.apart_km
    with pytest.raises(ValueError, match="nodes"):
        river_limits(courses, MAX_PLANET_NODES + 1)
    assert river_limits(RiverCourses.none(world), 50_000).rivers == {}


def test_two_close_rivers_name_each_other_until_the_size_tells_them_apart(
    world: WorldMap,
) -> None:
    # Parallel to the trunk 2 degrees (about 200 km) south, ending at the same coast.
    near = DrawnRiver(
        "river-near", "Near", ((60.0, 62.0), (100.0, 64.0), (130.0, 60.0), (150.0, 58.0))
    )
    courses = check_rivers(world, replace(blank_geology(world.project), rivers=(TRUNK, near)))
    limit = river_limits(courses, 50_000).rivers["river-near"]
    assert limit is not None and "of Trunk" in limit.reason
    assert river_limits(courses, limit.needs_nodes).rivers["river-near"] is None


def test_a_river_ending_in_a_lake_the_size_skips_is_not_enforced(world: WorldMap) -> None:
    # Tinymere (about 12,000 km²) needs 360,000 nodes; Feeder ends in it, Trunk passes by.
    tiny = DrawnLake(
        "lake-tiny", "Tinymere", ((108.0, 78.0), (109.0, 78.0), (109.0, 79.0), (108.0, 79.0))
    )
    feeder = DrawnRiver("river-feeder", "Feeder", ((95.0, 85.0), (108.5, 78.5)))
    recipe = replace(blank_geology(world.project), rivers=(TRUNK, feeder), lakes=(tiny,))
    courses = check_rivers(world, recipe)
    assert courses.ends_in == {"river-trunk": None, "river-feeder": "lake-tiny"}
    assert courses.ends_on["river-feeder"] is None and courses.through["river-feeder"] == ()
    assert [s.id for s in courses.lakes.shapes] == ["lake-tiny"]
    standard = river_limits(courses, 200_000)
    lake = standard.lakes.lakes["lake-tiny"]
    assert lake is not None and lake.needs_nodes == 360_000
    limit = standard.rivers["river-feeder"]
    assert limit is not None and limit.reason == (
        "it ends in Tinymere, which is not built at this size"
    )
    assert limit.needs_nodes == lake.needs_nodes and standard.rivers["river-trunk"] is None
    held = river_limits(courses, lake.needs_nodes)
    assert held.lakes.lakes["lake-tiny"] is None and held.rivers["river-feeder"] is None
    # Lakes are checked without rivers too, and refused first.
    alone = check_rivers(world, replace(recipe, rivers=()))
    assert alone.drawn == () and [s.id for s in alone.lakes.shapes] == ["lake-tiny"]
    at_sea = replace(tiny, vertices=((295.0, 95.0), (305.0, 95.0), (305.0, 105.0)))
    with pytest.raises(ValueError, match="Tinymere: a lake must lie on land"):
        check_rivers(world, replace(recipe, lakes=(at_sea,)))


def test_the_report_lines_are_what_the_build_recorded() -> None:
    held = {"name": "Trunk", "message": "Trunk: enforced at this size; …", "honoured": True,
            "not_honoured_because": None}
    lost = {"name": "Short", "message": "Short is not enforced at this size …",
            "honoured": False, "not_honoured_because": "it is not enforced at this size"}
    dry = {"name": "Pond", "message": "Pond: built at this size …", "honoured": False,
           "not_honoured_because": "water covers only 10% of its outline"}
    # Lakes come after rivers, whatever the order the metrics hold them in.
    lines = structure_report({"structures": {"lakes": [dry], "rivers": [held, lost]}})
    assert [(line.kind, line.name, line.message) for line in lines] == [
        ("rivers", "Trunk", held["message"]), ("rivers", "Short", lost["message"]),
        ("lakes", "Pond", dry["message"]),
    ]
    assert lines[0].warning is None
    assert lines[1].warning == structure_warning("river", lost) == (
        "WARNING: drawn river Short is not honoured: it is not enforced at this size."
    )
    assert lines[2].warning == (
        "WARNING: drawn lake Pond is not honoured: water covers only 10% of its outline."
    )
    assert structure_report({"hypsometry_m": {}}) == ()


def test_a_great_circle_line_keeps_its_points_and_bows_towards_the_pole(
    world: WorldMap,
) -> None:
    frame = world.project.frame
    line = great_circle_line(frame, TRUNK.vertices, 25.0)
    assert line[0] == TRUNK.vertices[0] and line[-1] == TRUNK.vertices[-1]
    assert all(v in line for v in TRUNK.vertices)
    # Between two northern points the arc runs north of the straight map line.
    first = great_circle_line(frame, TRUNK.vertices[:2], 25.0)
    middle = first[len(first) // 2]
    assert middle[1] < 61.0
    steps = [frame.distance_km(frame.source_to_lonlat(a), frame.source_to_lonlat(b))
             for a, b in pairwise(line)]
    assert max(steps) <= 25.0 + 1e-6
    # Across the seam the points stay unwrapped from the first.
    seam = great_circle_line(frame, ((365.0, 92.0), (375.0, 92.0)), 25.0)
    assert all(365.0 <= x <= 375.0 for x, _ in seam)
