# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Drawn river courses on the planet (ADR-0183).

A river drawn in the geology recipe is checked against the world before any heavy
work (``resolve_courses``), then snapped on every mesh a build erodes to an ordered
path of land nodes from its source to the sea or to the trunk it joins
(``place_courses``). A course may end in a drawn lake or run through one
(ADR-0184): the lake's nodes are left out of the course, which starts again below
the lake at its outlet. Erosion holds each path as the lowest descending line of its
valley (``CoursePaths.hold``), so the planet's own steepest-descent routing follows
it. A mesh too coarse to tell a course from an earlier one does not hold it there;
nothing is refused for size. The build reports what each course did
(``course_report``).
"""

import math
from collections import deque
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from itertools import pairwise

import numpy as np
import shapely
from numpy.typing import NDArray
from scipy.spatial import KDTree
from shapely.affinity import translate
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

from map_maker.terrain.domain.planet import MAX_PLANET_NODES
from map_maker.terrain.domain.world import WorldFrame
from map_maker.terrain.domain.world_geology import WorldGeologyRecipe
from map_maker.terrain.domain.world_structures import RIVER_JOIN_KM, DrawnRiver, river_outlets
from map_maker.terrain.pipeline.control import CancellationToken, check_cancelled
from map_maker.terrain.pipeline.planet_drawn_lakes import (
    PlacedLakes,
    lake_geometry,
    node_words,
    rounded_up,
)
from map_maker.terrain.pipeline.planet_evolution import CoursePaths, FlowState
from map_maker.terrain.pipeline.planet_forcing import source_xy
from map_maker.terrain.pipeline.planet_mesh import SphereMesh
from map_maker.terrain.pipeline.world import WorldMap

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]
type B = NDArray[np.bool_]

# A course is held on a mesh when its drawn line keeps this many spacings from every
# earlier course and is this many spacings long. At two spacings two snapped courses
# touched and water crossed between them (0.79 and 0.26 followed); at three both
# were followed (1.00 and 0.99).
COURSE_APART_SPACINGS = 3.0
# Courses may come closer within this many spacings of a confluence or of the coast.
# A tributary's point r from its confluence lies r sin(angle) from its trunk, so with
# less than the separation no tributary would ever be held; twice the separation
# holds tributaries joining at 30 degrees or more.
COURSE_EXCEPT_SPACINGS = 2 * COURSE_APART_SPACINGS
CHECK_STEP_M = 2e3  # drawn lines are checked against the world at this step
SNAP_STEP_SPACINGS = 0.25  # and snapped to a mesh from points this far apart
FOLLOW_STEP_M = 10e3  # the followed share samples the drawn line this often
RIVER_STEP_M = 5e3  # and the planet's river this often
# A course is honoured when the planet's final routing follows at least this share of
# it within one spacing (every trial gave 1.00; the rest allows the last leg to reach
# the sea a node aside) and reaches its outlet within this many spacings of the drawn
# mouth (the review's 40,000-node rerun: 1.0-1.6 spacings).
HONOURED_SHARE = 0.95
MOUTH_SPACINGS = 2.0
# Rivers touch where one ends on another: within twice the joining distance of
# the tributary's mouth.
CROSSING_REACH_KM = 2 * RIVER_JOIN_KM


@dataclass(frozen=True, slots=True)
class DrawnCourse:
    """A drawn river checked against the world, as unit vectors on the sphere."""

    id: str
    name: str
    line: F64  # (n, 3) the drawn line from its source to its mouth, CHECK_STEP_M apart
    mouth: F64  # where the drawn line reaches the sea, or its last point on its trunk
    outlet: int  # index of the course it ends on (always earlier), -1 for the sea or a lake
    length_m: float
    lake: int = -1  # index of the recipe's drawn lake it ends in, -1 for none


@dataclass(frozen=True, slots=True)
class Courses:
    """Drawn courses on one mesh, trunks before their tributaries.

    Each path holds the course's land nodes from its source on, then the sea node
    or trunk node it ends in. A course not ``enforced`` on the mesh drains as the
    land does there.
    """

    ids: tuple[str, ...]
    names: tuple[str, ...]
    paths: tuple[I64, ...]
    enforced: tuple[bool, ...]

    def __len__(self) -> int:
        return len(self.ids)

    def authored(self, size: int) -> B:
        """The land nodes of the enforced courses."""
        out = np.zeros(size, dtype=bool)
        for path, held in zip(self.paths, self.enforced, strict=True):
            if held:
                out[path[:-1]] = True
        return out

    def held(self, size: int, lakes: B | None = None, *, cut: bool = False) -> CoursePaths | None:
        """The enforced courses for erosion; None when none is.

        ``lakes`` marks drawn-lake nodes (ADR-0184). A course runs through a lake as one
        descending line, its lake nodes held like the rest: with the lake's nodes left
        out, the lake stood as a dam on the line, the river above it filled and drained
        backwards, and the lake flooded its valley. A course ending in a lake drains into
        it with no level to stay above. The lake's other nodes are neither lowered nor
        used as neighbours. With ``cut`` (the final ground once the beds are cut) a
        course is cut where it crosses a lake into a stretch that drains into the lake
        and one that starts below it, at its outlet; then no lake node is on a course.
        """
        kept = [p for p, held in zip(self.paths, self.enforced, strict=True) if held]
        if not kept:
            return None
        if lakes is not None:
            if cut:
                return _stretches(kept, self.authored(size) & ~lakes, lakes)
            on_course = self.authored(size)
            return CoursePaths(
                np.concatenate([p[:-1] for p in kept]).astype(np.int64),
                np.cumsum([0, *(len(p) - 1 for p in kept)]).astype(np.int64),
                np.array([-1 if lakes[p[-1]] else p[-1] for p in kept], dtype=np.int64),
                np.full(len(kept), -1, dtype=np.int64),
                on_course,
                lakes & ~on_course,
            )
        return CoursePaths(
            np.concatenate([p[:-1] for p in kept]).astype(np.int64),
            np.cumsum([0, *(len(p) - 1 for p in kept)]).astype(np.int64),
            np.array([p[-1] for p in kept], dtype=np.int64),
            np.full(len(kept), -1, dtype=np.int64),
            self.authored(size),
        )


def _stretches(paths: Sequence[I64], on_course: B, skip: B) -> CoursePaths:
    """``paths`` cut at ``skip`` nodes: each stretch starts below the skip node before
    it and drains into the skip node after it, or the path's end.

    A stretch draining into a lake has no level to stay above (exit -1): the lake's
    level is its spill, not known while the ground changes, and held above the
    lowest rim a river that is itself that rim stood higher than its own valley and
    left it (the feeder of the 2026-11-25 lake trials followed 32 %). Its last node
    may lie below the lake's level, which then takes it in.
    """
    nodes: list[list[int]] = []
    exits: list[int] = []
    heads: list[int] = []
    for path in paths:
        head, piece = -1, []
        for node in path[:-1].tolist():
            if skip[node]:
                if piece:
                    nodes.append(piece)
                    exits.append(-1)
                    heads.append(head)
                head, piece = node, []
            else:
                piece.append(node)
        if piece:
            nodes.append(piece)
            exits.append(-1 if skip[path[-1]] else int(path[-1]))
            heads.append(head)
    return CoursePaths(
        np.array([n for piece in nodes for n in piece], dtype=np.int64),
        np.cumsum([0, *(len(piece) for piece in nodes)]).astype(np.int64),
        np.array(exits, dtype=np.int64),
        np.array(heads, dtype=np.int64),
        on_course,
        skip,
    )


@dataclass(frozen=True, slots=True)
class CourseLimit:
    """Why a mesh does not hold a course, and the build size that would."""

    reason: str
    needs_nodes: int


@dataclass(frozen=True, slots=True)
class PlacedCourses:
    """Drawn courses snapped to one mesh, with why any is not held there."""

    nodes: int
    courses: Courses
    limits: tuple[CourseLimit | None, ...]


def unit(lon_deg: F64, lat_deg: F64) -> F64:
    lon, lat = np.radians(lon_deg), np.radians(lat_deg)
    return np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], axis=-1)


def lonlat_deg(xyz: F64) -> tuple[F64, F64]:
    return (
        np.degrees(np.arctan2(xyz[..., 1], xyz[..., 0])),
        np.degrees(np.arcsin(np.clip(xyz[..., 2], -1, 1))),
    )


def vertex_units(frame: WorldFrame, vertices: Sequence[tuple[float, float]]) -> F64:
    """A drawn line's points on the unit sphere."""
    lonlat = np.array([frame.source_to_lonlat(p, wrap=False) for p in vertices])
    return unit(lonlat[:, 0], lonlat[:, 1])


def densify(points: F64, step_rad: float) -> F64:
    """Points along the great-circle arcs between ``points``, at most ``step_rad`` apart."""
    parts: list[F64] = []
    for a, b in pairwise(points):
        angle = float(np.arctan2(np.linalg.norm(np.cross(a, b)), a @ b))
        n = max(math.ceil(angle / step_rad), 1)
        t = np.linspace(0.0, 1.0, n + 1)[:-1]
        if angle < 1e-12:
            parts.append(a[None])
            continue
        mixed = (np.sin((1 - t) * angle)[:, None] * a + np.sin(t * angle)[:, None] * b)
        parts.append(mixed / np.sin(angle))
    out = np.vstack([*parts, points[-1:]])
    return out / np.linalg.norm(out, axis=1, keepdims=True)


def arc_m(a: F64, b: F64, radius_m: float) -> F64:
    """Great-circle distances between unit vectors (row by row)."""
    chord = np.linalg.norm(a - b, axis=-1)
    return 2 * radius_m * np.arcsin(np.minimum(chord / 2, 1.0))


def line_length_m(line: F64, radius_m: float) -> float:
    return float(arc_m(line[:-1], line[1:], radius_m).sum()) if len(line) > 1 else 0.0


def _where(xyz: F64) -> str:
    lon, lat = lonlat_deg(xyz)
    return f"{float(lat):.1f}°, {float(lon):.1f}°"


def _continuous_xy(frame: WorldFrame, river: DrawnRiver, line: F64) -> F64:
    """Source-map coordinates of a dense line, unwrapped from its anchored first point."""
    lon, lat = lonlat_deg(line)
    lon = np.degrees(np.unwrap(np.radians(lon)))
    x = river.vertices[0][0] + (lon - lon[0]) / 360 * frame.width
    y = frame.bounds[1] + (90 - lat) / 180 * frame.height
    return np.column_stack([x, y])


def resolve_courses(
    world: WorldMap,
    recipe: WorldGeologyRecipe,
    cancellation: CancellationToken | None = None,
) -> tuple[DrawnCourse, ...]:
    """The recipe's rivers checked against ``world``, trunks before their tributaries.

    Refuses, with a message naming the river, one whose source is at sea, one that
    crosses the sea on its way, one whose mouth reaches neither the sea, a drawn lake
    nor another river, one that crosses itself or another river except where it ends
    on it, and one that enters or leaves a drawn lake more than once. A mouth inside
    a drawn lake ends the river there, at the first point of its line in the lake.
    """
    if recipe.world != world.project:
        raise ValueError("Geology recipe belongs to a different world source, frame or ownership.")
    frame = world.project.frame
    radius_m = frame.radius_km * 1000
    land = unary_union(
        [Polygon(c.exterior, c.holes) for view in world.land for c in view.components]
    )
    shapely.prepare(land)
    lakes = [lake_geometry(lake, frame) for lake in recipe.lakes]
    for shape in lakes:
        shapely.prepare(shape)
    outlets = river_outlets(recipe.rivers, frame)
    index = {river.id: k for k, river in enumerate(recipe.rivers)}
    lines: list[F64] = []
    mouths: list[F64] = []
    joins: list[int] = []
    ends_in: list[int] = []
    dense_xy: list[F64] = []
    for river in recipe.rivers:
        check_cancelled(cancellation)
        line = densify(vertex_units(frame, river.vertices), CHECK_STEP_M / radius_m)
        x, y = source_xy(frame, line)
        on = np.asarray(shapely.contains_xy(land, x, y), dtype=bool)
        if not on[0]:
            raise ValueError(f"{river.name}: a river must start on land.")
        xy = _continuous_xy(frame, river, line)
        wet = np.flatnonzero(~on)
        if len(wet):
            back = np.flatnonzero(on[wet[0]:])
            if len(back):
                raise ValueError(
                    f"{river.name}: a river must run on land to its mouth; it crosses the sea "
                    f"near {_where(line[wet[0] + back[0]])}."
                )
        end = int(wet[0]) if len(wet) else len(line) - 1
        lake, enters = -1, end
        for k, shape in enumerate(lakes):
            # The line is unwrapped from its source: test its copies a world aside too.
            inside = np.zeros(end + 1, dtype=bool)
            for offset in (-frame.width, 0.0, frame.width):
                inside |= np.asarray(
                    shapely.contains_xy(shape, xy[: end + 1, 0] + offset, xy[: end + 1, 1]),
                    dtype=bool,
                )
            runs = np.flatnonzero(np.diff(np.r_[0, inside.astype(np.int8)]) == 1)
            if len(runs) > 1:
                raise ValueError(
                    f"{river.name}: a river may enter and leave {recipe.lakes[k].name} at "
                    "most once."
                )
            if inside[end]:
                lake, enters = k, int(runs[0])
        ends_in.append(-1 if len(wet) else lake)
        if len(wet):
            line = line[: wet[0] + 1]
            joins.append(-1)
        elif lake >= 0:
            line = line[: enters + 1]
            joins.append(-1)
        elif outlets[river.id] is None:
            raise ValueError(
                f"{river.name}: a river must end in the sea, in a drawn lake or on another river."
            )
        else:
            joins.append(index[str(outlets[river.id])])
        lines.append(line)
        mouths.append(line[-1])
        dense_xy.append(xy)
    _refuse_crossings(recipe.rivers, dense_xy, frame, joins, radius_m)
    depth = [0] * len(lines)
    for k in range(len(lines)):
        current, steps = joins[k], 0
        while current >= 0 and steps <= len(lines):
            steps += 1
            current = joins[current]
        depth[k] = steps
    order = sorted(range(len(lines)), key=lambda k: (depth[k], k))
    position = {k: i for i, k in enumerate(order)}
    return tuple(
        DrawnCourse(
            recipe.rivers[k].id, recipe.rivers[k].name, lines[k], mouths[k],
            -1 if joins[k] < 0 else position[joins[k]], line_length_m(lines[k], radius_m),
            ends_in[k],
        )
        for k in order
    )


def _refuse_crossings(
    rivers: Sequence[DrawnRiver],
    lines: Sequence[F64],
    frame: WorldFrame,
    joins: Sequence[int],
    radius_m: float,
) -> None:
    """Refuse a river crossing itself, or another except where one ends on the other."""
    shapes = [LineString(xy) for xy in lines]
    for river, shape in zip(rivers, shapes, strict=True):
        if not shape.is_simple:
            raise ValueError(f"{river.name}: a river may not cross itself.")
    x0, y0 = frame.bounds[0], frame.bounds[1]
    reach = CROSSING_REACH_KM * 1e3
    ends = [
        vertex_units(frame, river.vertices[-1:])[0] if join >= 0 else None
        for river, join in zip(rivers, joins, strict=True)
    ]
    for a in range(len(rivers)):
        for b in range(a + 1, len(rivers)):
            for offset in (-frame.width, 0.0, frame.width):
                met = shapes[a].intersection(translate(shapes[b], xoff=offset))
                if met.is_empty:
                    continue
                xy = shapely.get_coordinates(met)
                lon = frame.central_meridian_deg + (xy[:, 0] - x0) / frame.width * 360 - 180
                lat = 90 - (xy[:, 1] - y0) / frame.height * 180
                points = unit(lon, lat)
                near = np.zeros(len(points), dtype=bool)
                for end in (ends[a], ends[b]):
                    if end is not None:
                        near |= arc_m(points, end[None], radius_m) <= reach
                if not near.all():
                    raise ValueError(
                        f"{rivers[a].name} and {rivers[b].name} cross; a river may only end "
                        "on another."
                    )


def nodes_for(size: float, radius_m: float) -> int:
    """The node count whose mesh spacing is ``size`` metres."""
    return math.ceil(4 * math.pi * radius_m**2 / size**2)


class _Separation:
    """Distances between drawn courses, leaving out the stretches near confluences
    and the coast, which may lie closer."""

    def __init__(self, drawn: Sequence[DrawnCourse], coast_of: Sequence[F64]) -> None:
        self.drawn = drawn
        self.coast = coast_of
        self.trees = [KDTree(c.line) for c in drawn]
        self.confluences = np.array(
            [c.mouth for c in drawn if c.outlet >= 0], dtype=np.float64
        ).reshape(-1, 3)

    def closest(self, k: int, spacing_m: float, radius_m: float) -> tuple[float, int]:
        """The least distance (m) from course ``k`` to an earlier one, and which."""
        line = self.drawn[k].line
        free = self.coast[k] >= COURSE_EXCEPT_SPACINGS * spacing_m
        if len(self.confluences):
            to_join = arc_m(line[:, None, :], self.confluences[None], radius_m).min(axis=1)
            free &= to_join >= COURSE_EXCEPT_SPACINGS * spacing_m
        best, which = math.inf, -1
        if not free.any():
            return best, which
        for j in range(k):
            chord = np.asarray(self.trees[j].query(line[free])[0], dtype=np.float64)
            d = float(2 * radius_m * np.arcsin(min(float(chord.min()) / 2, 1.0)))
            if d < best:
                best, which = d, j
        return best, which

    def needs(self, k: int, spacing_m: float, radius_m: float) -> float:
        """The coarsest spacing (m) at which course ``k`` is held on its own account."""
        length = self.drawn[k].length_m / COURSE_APART_SPACINGS
        size = min(length, self.closest(k, spacing_m, radius_m)[0] / COURSE_APART_SPACINGS)
        for _ in range(8):  # the exempt stretches shrink with the spacing
            finer = min(length, self.closest(k, size, radius_m)[0] / COURSE_APART_SPACINGS)
            if finer >= size * 0.999:
                break
            size = finer
        return size


def place_courses(
    drawn: Sequence[DrawnCourse],
    mesh: SphereMesh,
    land: B,
    coast_m: F64,
    lakes: PlacedLakes | None = None,
) -> PlacedCourses:
    """``drawn`` snapped to ``mesh``, with each course held unless the mesh is too coarse.

    A course is held when its drawn line is at least ``COURSE_APART_SPACINGS``
    spacings long and as far from every earlier course (closer within
    ``COURSE_EXCEPT_SPACINGS`` of a confluence or the coast), its trunk is held and
    the drawn lake it ends in, if any, is one of ``lakes`` this mesh holds.
    """
    tree = KDTree(mesh.xyz)
    paths: list[I64] = []
    missing: dict[int, CourseLimit] = {}
    for course in drawn:
        trunk = None if course.outlet < 0 else paths[course.outlet]
        end = None
        if course.lake >= 0:
            if lakes is not None and lakes.held[course.lake]:
                end = lakes.lake == course.lake
            elif course.lake not in missing:
                name = "its lake" if lakes is None else lakes.shapes[course.lake].name
                missing[course.lake] = CourseLimit(
                    f"it ends in {name}, which is not built at this size",
                    0 if lakes is None else lakes.needs(course.lake, mesh.radius_m),
                )
        paths.append(snap_course(mesh, tree, land, course.line, trunk, end))
    coast = [
        coast_m[np.asarray(tree.query(c.line)[1], dtype=np.int64)] for c in drawn
    ]
    limits = course_limits(
        drawn, coast, mesh.spacing_m, mesh.radius_m, [len(p) >= 2 for p in paths],
        missing or None,
    )
    return PlacedCourses(
        mesh.size,
        Courses(
            tuple(c.id for c in drawn), tuple(c.name for c in drawn), tuple(paths),
            tuple(limit is None for limit in limits),
        ),
        limits,
    )


def course_limits(
    drawn: Sequence[DrawnCourse],
    coast_of: Sequence[F64],
    spacing_m: float,
    radius_m: float,
    snapped: Sequence[bool] | None = None,
    lakes_missing: Mapping[int, CourseLimit] | None = None,
) -> tuple[CourseLimit | None, ...]:
    """Why a mesh of ``spacing_m`` would not hold each course, None where it would.

    ``coast_of`` gives each course's distance (m) to the coast at every point of its
    line. ``snapped`` says whether each course snapped to land nodes of its own on the
    mesh; without a mesh (None) that is assumed. ``lakes_missing`` gives, by drawn
    lake, why a course ending in it is not held: the mesh does not hold the lake.
    """
    separation = _Separation(drawn, coast_of)
    limits: list[CourseLimit | None] = []
    for k, course in enumerate(drawn):
        limit = None
        if course.length_m < COURSE_APART_SPACINGS * spacing_m:
            limit = f"it is {course.length_m / 1e3:,.0f} km long"
        else:
            distance, other = separation.closest(k, spacing_m, radius_m)
            if distance < COURSE_APART_SPACINGS * spacing_m:
                limit = f"it comes within {distance / 1e3:,.0f} km of {drawn[other].name}"
        if limit is None and snapped is not None and not snapped[k]:
            limit = "it snaps to no land node of its own"
        needs = 0
        if limit is not None:
            needs = rounded_up(nodes_for(separation.needs(k, spacing_m, radius_m), radius_m))
        lake_limit = None if lakes_missing is None else lakes_missing.get(course.lake)
        if lake_limit is not None:
            limit = limit or lake_limit.reason
            needs = max(needs, lake_limit.needs_nodes)
        trunk_limit = limits[course.outlet] if course.outlet >= 0 else None
        if trunk_limit is not None:
            trunk = drawn[course.outlet].name
            limit = limit or f"it ends on {trunk}, which is not enforced at this size"
            needs = max(needs, trunk_limit.needs_nodes)
        limits.append(None if limit is None else CourseLimit(limit, needs))
    return tuple(limits)


COAST_STEP_M = 5e3  # the drawn coast is sampled this often for ``line_coast_m``


def line_coast_m(world: WorldMap, drawn: Sequence[DrawnCourse]) -> list[F64]:
    """Distance (m) on the sphere from every point of each drawn line to the coast.

    Measured from the world's land outline without a mesh, so it stands in for a
    mesh's coast distance when no mesh is built. The frame's edges (the longitude
    seam and the poles) are not coast.
    """
    frame = world.project.frame
    radius_m = frame.radius_km * 1000
    land = unary_union(
        [Polygon(c.exterior, c.holes) for view in world.land for c in view.components]
    )
    step = min(frame.width / (2 * math.pi * radius_m), frame.height / (math.pi * radius_m))
    xy = shapely.get_coordinates(shapely.segmentize(land.boundary, step * COAST_STEP_M))
    x0, y0, x1, y1 = frame.bounds
    edge = 1e-9 * max(frame.width, frame.height)
    keep = (
        (np.abs(xy[:, 0] - x0) > edge) & (np.abs(xy[:, 0] - x1) > edge)
        & (np.abs(xy[:, 1] - y0) > edge) & (np.abs(xy[:, 1] - y1) > edge)
    )
    xy = xy[keep]
    if not len(xy):
        return [np.full(len(c.line), np.inf) for c in drawn]
    lon = frame.central_meridian_deg + (xy[:, 0] - x0) / frame.width * 360 - 180
    lat = 90 - (xy[:, 1] - y0) / frame.height * 180
    tree = KDTree(unit(lon, lat))
    return [
        2 * radius_m * np.arcsin(np.minimum(
            np.asarray(tree.query(c.line)[0], dtype=np.float64) / 2, 1.0
        ))
        for c in drawn
    ]


def _walk(ptr: I64, nbr: I64, xyz: F64, targets: I64) -> list[int]:
    """Neighbouring nodes from the first target through every other, without loops.

    ``ptr`` and ``nbr`` list each node's neighbours; ``xyz`` places the nodes.
    """
    path = [int(targets[0])]
    for goal in targets[1:].tolist():
        guard = 0
        while path[-1] != goal and guard < 10_000:
            guard += 1
            around = nbr[ptr[path[-1]]:ptr[path[-1] + 1]]
            if goal in around:
                path.append(goal)
                break
            path.append(int(around[np.argmax(xyz[around] @ xyz[goal])]))
    clean: list[int] = []
    seen: dict[int, int] = {}
    for node in path:
        if node in seen:
            del clean[seen[node] + 1:]
            seen = {n: i for i, n in enumerate(clean)}
            continue
        seen[node] = len(clean)
        clean.append(node)
    return clean


def _search(ptr: I64, nbr: I64, start: int, target: B, avoid: set[int]) -> list[int]:
    """The nodes after ``start`` on a shortest hop path to a ``target`` node."""
    previous = {start: -1}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        if target[node] and node != start:
            tail: list[int] = []
            while node != start:
                tail.append(node)
                node = previous[node]
            return tail[::-1]
        for n in nbr[ptr[node]:ptr[node + 1]].tolist():
            if n not in previous and n not in avoid:
                previous[n] = node
                queue.append(n)
    return []


def snap_course(
    mesh: SphereMesh, tree: KDTree, land: B, line: F64, trunk: I64 | None,
    end: B | None = None,
) -> I64:
    """A drawn line as neighbouring mesh nodes: its land nodes, then the node it ends in.

    A course reaching the sea ends at its first water node, searching on to the
    nearest one if the drawn mouth snaps to land; one ending in a drawn lake ends at
    its first node of ``end``, the lake's, alike. A tributary ends where it first
    reaches its trunk's path: at the trunk node it steps onto or, from a node beside
    the trunk, at the trunk's neighbour farthest downstream.
    """
    points = densify(line, SNAP_STEP_SPACINGS * mesh.spacing_m / mesh.radius_m)
    path = _walk(mesh.ptr, mesh.nbr, mesh.xyz, np.asarray(tree.query(points)[1], dtype=np.int64))
    water = ~land if end is None else ~land | end
    target = water.copy()
    along = np.full(mesh.size, -1, dtype=np.int64)
    if trunk is not None:
        along[trunk[:-1]] = np.arange(len(trunk) - 1)
        target |= along >= 0

    def cut(nodes: list[int]) -> I64 | None:
        for k, node in enumerate(nodes):
            if water[node]:
                return np.array(nodes[: k + 1], dtype=np.int64)
            if along[node] >= 0:  # stepped onto the trunk: that node is the exit
                return np.array(nodes[: k + 1], dtype=np.int64)
            if trunk is not None:
                around = mesh.nbr[mesh.ptr[node]:mesh.ptr[node + 1]]
                joined = around[along[around] >= 0]
                if len(joined):
                    exit_ = int(joined[np.argmax(along[joined])])
                    return np.array([*nodes[: k + 1], exit_], dtype=np.int64)
        return None

    found = cut(path)
    if found is None:
        found = cut(path + _search(mesh.ptr, mesh.nbr, path[-1], target, set(path)))
    if found is None:  # a mesh with no reachable water: the course holds nothing
        return np.array(path[-1:], dtype=np.int64)
    return found


def course_sequences(
    courses: Courses,
    planet: SphereMesh,
    ptr: I64,
    nbr: I64,
    at: F64,
    spacing_m: float,
    fixed: B,
    open_rim: B | None = None,
) -> CoursePaths | None:
    """The enforced courses where they cross a regional graph of nodes, for ``hold``.

    ``courses`` lie on the ``planet`` mesh; ``at`` places each node of the graph
    (``ptr``, ``nbr``, about ``spacing_m`` apart) among the planet's rivers. Each
    course's line, node to node on the planet, is walked over the graph a
    neighbour at a time, trunks first, and cut into stretches between ``fixed``
    nodes (rim, sea, lakes): a stretch starts at the course's source or past the
    fixed node it enters by, and starts below that node; it ends at the fixed node
    it reaches, or on an earlier course it steps onto or beside (its trunk), at
    that course's node farthest downstream. A stretch that would stop inside runs
    on to the nearest such node: ending inside, its last node was a pit that
    routing filled back up (a trial kept 25 % of the course). Fixed nodes in
    ``open_rim`` give no level to start below or stay above. None where no
    course crosses the graph.
    """
    size = len(at)
    centre = at.mean(axis=0)
    centre /= np.linalg.norm(centre)
    reach = float(np.arccos(np.clip(at @ centre, -1, 1)).max())
    near_cos = np.cos(min(reach + 2 * planet.spacing_m / planet.radius_m, np.pi))
    tree = KDTree(at)
    gap = 2 * np.sin(spacing_m / planet.radius_m / 2)  # one spacing, as a chord
    along = np.full(size, -1, dtype=np.int64)  # order along the courses held so far
    nodes: list[I64] = []
    exits: list[int] = []
    heads: list[int] = []
    counter = 0
    rim = np.zeros(size, dtype=bool) if open_rim is None else open_rim

    def cut(walk: list[int], pieces: list[tuple[int, list[int], int]], own: set[int]) -> bool:
        """``walk`` cut into ``pieces`` (head, nodes, exit); True where the course ends."""
        head, piece = -1, []

        def close(exit_: int) -> None:
            if exit_ < 0:  # run on to the nearest node it can drain to
                tail = _search(ptr, nbr, piece[-1], fixed | (along >= 0), own | set(piece))
                if not tail:
                    return  # nothing to drain to: the stretch holds nothing
                piece.extend(tail[:-1])
                exit_ = tail[-1]
            pieces.append((head, piece, exit_))
            own.update(piece)

        for node in walk:
            if along[node] >= 0:  # stepped onto an earlier course: it ends there
                if piece:
                    close(node)
                return True
            if fixed[node] or node in own:  # past a fixed node, or back over itself
                if piece:
                    close(node if fixed[node] else -1)
                head, piece = (node if fixed[node] else -1), []
                continue
            piece.append(node)
            around = nbr[ptr[node]:ptr[node + 1]]
            joined = around[along[around] >= 0]
            if len(joined):  # beside an earlier course: into its farthest node down
                close(int(joined[np.argmax(along[joined])]))
                return True
        if piece:
            close(-1)
        return False

    for path, held in zip(courses.paths, courses.enforced, strict=True):
        if not held or len(path) < 2:
            continue
        near = planet.xyz[path] @ centre >= near_cos
        segment = (near[:-1] | near[1:]).astype(np.int8)
        pieces: list[tuple[int, list[int], int]] = []
        own: set[int] = set()
        runs = np.flatnonzero(np.diff(np.r_[0, segment, 0]))
        ended = False
        for a, b in zip(runs[::2], runs[1::2], strict=True):
            points = densify(
                planet.xyz[path[a:b + 1]], SNAP_STEP_SPACINGS * spacing_m / planet.radius_m
            )
            chord, found = tree.query(points)
            index = np.asarray(found, dtype=np.int64)
            inside = (np.asarray(chord) <= gap).astype(np.int8)
            # Each run of points over the graph is walked on its own.
            edges = np.flatnonzero(np.diff(np.r_[0, inside, 0]))
            for first, stop in zip(edges[::2], edges[1::2], strict=True):
                targets = index[first:stop]
                targets = targets[np.r_[True, targets[1:] != targets[:-1]]]
                ended = cut(_walk(ptr, nbr, at, targets), pieces, own)
                if ended:
                    break
            if ended:
                break
        for head, piece, exit_ in pieces:
            along[piece] = np.arange(counter, counter + len(piece))
            counter += len(piece)
            nodes.append(np.asarray(piece, dtype=np.int64))
            exits.append(-1 if rim[exit_] else exit_)
            heads.append(-1 if head < 0 or rim[head] else head)
    if not nodes:
        return None
    return CoursePaths(
        np.concatenate(nodes),
        np.cumsum([0, *(len(n) for n in nodes)]).astype(np.int64),
        np.array(exits, dtype=np.int64),
        np.array(heads, dtype=np.int64),
        along >= 0,
    )


def trace(receiver: I64, start: int, stop: B) -> I64:
    """Nodes from ``start`` down ``receiver`` to the sea, or to the first ``stop`` node."""
    out = [start]
    node = start
    for _ in range(len(receiver)):
        r = int(receiver[node])
        if r < 0:
            break
        out.append(r)
        if stop[r]:
            break
        node = r
    return np.array(out, dtype=np.int64)


def followed_share(mesh: SphereMesh, river: I64, line: F64) -> float:
    """Share of the drawn ``line`` within one mesh spacing of the ``river`` nodes."""
    return float(np.mean(_followed(mesh, river, line)[1]))


def _followed(
    mesh: SphereMesh, river: I64, line: F64, skip: B | None = None
) -> tuple[F64, B]:
    """Points along the drawn ``line`` and whether each lies within a spacing of ``river``.

    Points nearest a ``skip`` node (a drawn lake's, which a river crosses to its
    outlet rather than along the line) are left out, unless that leaves none.
    """
    points = densify(line, FOLLOW_STEP_M / mesh.radius_m)
    if skip is not None:
        on = skip[np.asarray(KDTree(mesh.xyz).query(points)[1], dtype=np.int64)]
        if not on.all():
            points = points[~on]
    course = (
        densify(mesh.xyz[river], RIVER_STEP_M / mesh.radius_m) if len(river) > 1
        else mesh.xyz[river]
    )
    chord = np.asarray(KDTree(course).query(points)[0], dtype=np.float64)
    distance = 2 * mesh.radius_m * np.arcsin(np.minimum(chord / 2, 1.0))
    return points, distance <= mesh.spacing_m


def deepest_cut_m(
    mesh: SphereMesh, land: B, ground_m: F64, path: I64, on_course: B, skip: B | None = None
) -> float:
    """How far (m) the course's land nodes lie at most below their lowest bank.

    ``skip`` nodes (drawn lakes) are neither course nor bank.
    """
    deepest = 0.0
    bank = land & ~on_course if skip is None else land & ~on_course & ~skip
    for node in path[:-1].tolist():
        if skip is not None and skip[node]:
            continue
        around = mesh.nbr[mesh.ptr[node]:mesh.ptr[node + 1]]
        banks = around[bank[around]]
        if len(banks):
            deepest = max(deepest, float(ground_m[banks].min() - ground_m[node]))
    return deepest


def course_report(
    drawn: Sequence[DrawnCourse],
    placed: PlacedCourses,
    coarse: Sequence[PlacedCourses],
    mesh: SphereMesh,
    land: B,
    ground_m: F64,
    flow: FlowState,
    discharge_m3_s: F64,
    lakes: PlacedLakes | None = None,
) -> list[dict[str, object]]:
    """What each course did on the finished planet, measured on its final routing.

    The share of the drawn line within one spacing of the river traced from the
    course's source by the planet's final receivers; the drainage area and discharge
    where that river ends (at the sea or on its trunk); the distance from there to
    the drawn mouth; and the deepest cut below its banks. Also whether this mesh and
    each coarser one held it, and the build size that would.

    A course is ``honoured`` when this mesh enforces it, the routing follows at least
    ``HONOURED_SHARE`` of it, and its water reaches its outlet (the sea, or the river
    it ends on) within ``MOUTH_SPACINGS`` spacings of the drawn mouth; otherwise
    ``not_honoured_because`` says why in plain words. Nothing is refused for it. A
    course ending in a drawn lake reaches it at its outline; the drawn line over
    ``lakes`` is left out of the followed share, as rivers cross a lake to its outlet.
    """
    courses = placed.courses
    skip = None if lakes is None or not lakes.mask.any() else lakes.mask
    on_course = courses.authored(mesh.size)
    if skip is not None:
        on_course &= ~skip
    tree = KDTree(mesh.xyz)
    entries: list[dict[str, object]] = []
    for k, course in enumerate(drawn):
        path = courses.paths[k]
        stop = np.zeros(mesh.size, dtype=bool)
        if course.outlet >= 0:
            stop[courses.paths[course.outlet][:-1]] = True
        into_lake = course.lake >= 0 and lakes is not None and lakes.held[course.lake]
        if into_lake:
            assert lakes is not None
            stop |= lakes.lake == course.lake
        source = int(tree.query(course.line[0])[1])
        river = trace(flow.receiver, source, stop)
        last = int(river[-2]) if len(river) > 1 else source
        points, near = _followed(mesh, river, course.line, skip)
        share = float(np.mean(near))
        area_km2 = float(flow.area_m2[last]) / 1e6
        discharge = float(discharge_m3_s[last])
        off_km = float(arc_m(mesh.xyz[river[-1]], course.mouth, mesh.radius_m)) / 1e3
        cut = deepest_cut_m(mesh, land, ground_m, path, on_course, skip)
        limit = placed.limits[k]
        ends = (
            drawn[course.outlet].name if course.outlet >= 0
            else lakes.shapes[course.lake].name if course.lake >= 0 and lakes is not None
            else "the sea"
        )
        reached = (
            bool(stop[river[-1]]) if course.outlet >= 0 or into_lake
            else course.lake < 0 and not land[river[-1]]
        )
        at = f"where it reaches {ends}" if reached else "where its water ends"
        measured = (
            f"the planet's rivers follow {share:.0%} of it; {at} it drains "
            f"{area_km2:,.0f} km² ({discharge:,.0f} m³/s), {off_km:,.0f} km from the drawn "
            f"mouth; it lies up to {cut:,.0f} m below its banks."
        )
        honoured = ""
        if limit is None:
            message = f"{course.name}: enforced at this size; {measured}"
        else:
            honoured = (
                f"it needs {node_words(limit.needs_nodes)} nodes "
                f"({COURSE_APART_SPACINGS:g} x {nodes_spacing_km(limit.needs_nodes, mesh):.1f} km)"
                if limit.needs_nodes <= MAX_PLANET_NODES
                else f"no build size enforces it ({node_words(MAX_PLANET_NODES)} nodes at most)"
            )
            message = (
                f"{course.name} is not enforced at this size and drains as the land does: "
                f"{limit.reason}; {honoured}. Measured: {measured}"
            )
        # Honoured: held, followed, and its water reaches its outlet near the drawn mouth.
        why: list[str] = []
        if limit is not None:
            why.append(f"it is not enforced at this size ({limit.reason}; {honoured})")
        if not reached:
            where = _where(mesh.xyz[river[-1]])
            fell = (
                course.outlet >= 0 and len(path) > 2
                and float(ground_m[path[:-2]].min()) < float(ground_m[path[-1]])
            )
            why.append(
                f"its water does not reach {ends}: it ends inland near {where}"
                + (
                    f", because its valley falls lower than {ends} where it joins; redraw it "
                    f"to fall towards the confluence"
                    if fell else ""
                )
            )
        elif share < HONOURED_SHARE and limit is None:
            leave = _where(points[int(np.argmin(near))])
            why.append(f"the planet's rivers leave it near {leave} (they follow {share:.0%})")
        reach_km = MOUTH_SPACINGS * mesh.spacing_m / 1e3
        if reached and off_km > reach_km:
            why.append(
                f"it reaches {ends} {off_km:,.0f} km from the drawn mouth, more than "
                f"{MOUTH_SPACINGS:g} mesh spacings ({reach_km:,.0f} km)"
            )
        entries.append({
            "id": course.id,
            "name": course.name,
            "ends_on": None if course.outlet < 0 else drawn[course.outlet].id,
            "ends_in_lake": (
                None if course.lake < 0 or lakes is None else lakes.shapes[course.lake].id
            ),
            "enforced": courses.enforced[k],
            "not_enforced_because": None if limit is None else limit.reason,
            "needs_nodes": None if limit is None else limit.needs_nodes,
            "coarser_meshes": [
                {"nodes": c.nodes, "enforced": c.courses.enforced[k]} for c in coarse
            ],
            "followed_share": round(share, 3),
            "mouth_area_km2": round(area_km2, 1),
            "mouth_discharge_m3_s": round(discharge, 2),
            "mouth_distance_km": round(off_km, 1),
            "deepest_cut_m": round(cut, 1),
            "length_km": round(course.length_m / 1e3, 1),
            "honoured": not why,
            "not_honoured_because": "; ".join(why) if why else None,
            "message": message,
        })
    return entries


def nodes_spacing_km(nodes: int, mesh: SphereMesh) -> float:
    """The mesh spacing (km) of a build of ``nodes`` nodes on ``mesh``'s sphere."""
    return math.sqrt(4 * math.pi * mesh.radius_m**2 / nodes) / 1e3
