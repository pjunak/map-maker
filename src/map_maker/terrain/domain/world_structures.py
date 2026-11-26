"""Drawn ranges, river courses and lakes of a geology recipe (ADR-0181).

Each is a line or outline on the source map, placed like a province: its first
point anchors it in the world frame and the others may unwrap across the
longitude seam. This module holds the types, the list limits and the checks that
need only the recipe's frame. Whether a structure lies on land, where a river's
mouth is and how large a build must be to honour it are decided against the
world when the structure is built. The planet builds rivers (ADR-0183), lakes
(ADR-0184) and ranges (ADR-0185).
"""

from collections.abc import Sequence
from dataclasses import dataclass
from itertools import pairwise
from math import asin, atan2, ceil, cos, degrees, isfinite, radians, sin, sqrt
from re import fullmatch
from typing import Literal

from map_maker.terrain.domain.geometry import Point2D
from map_maker.terrain.domain.world import WorldFrame

type Foreland = Literal["left", "right", "none"]
FORELANDS: tuple[Foreland, ...] = ("left", "right", "none")

MAX_RANGES = 64
MAX_RANGE_VERTICES = 64
MIN_RANGE_SPACING_KM = 100.0  # between neighbouring vertices, so also the shortest range
RANGE_CREST_M = (300.0, 9000.0)
RANGE_WIDTH_KM = (1.0, 800.0)
DEFAULT_CREST_M = 3000.0  # a blank crest height inside the range
DEFAULT_END_CREST_M = 2000.0  # a blank crest height at either end
MAX_RIVERS = 128
MAX_RIVER_VERTICES = 256
RIVER_JOIN_KM = 1.0  # a mouth this close to another river's line ends on that river
MAX_LAKES = 64
MAX_LAKE_VERTICES = 128


def require_name(value: object, label: str) -> None:
    if not isinstance(value, str) or not value.strip() or len(value) > 256:
        raise ValueError(f"{label} needs 1-256 non-blank characters.")


def finite_number(value: object) -> bool:
    return not isinstance(value, bool) and isinstance(value, (int, float)) and isfinite(value)


def _identity(id_: str, name: str, prefix: str, label: str) -> None:
    require_name(id_, f"{label} ID")
    if not fullmatch(prefix + r"-[A-Za-z0-9][A-Za-z0-9_-]*", id_):
        raise ValueError(
            f"{label} ID must start with {prefix}- and use letters, digits, _ or -."
        )
    require_name(name, f"{label} name")


def _pairs(vertices: Sequence[Point2D]) -> bool:
    return all(len(p) == 2 and all(finite_number(v) for v in p) for p in vertices)


def _adjacent_distinct(vertices: Sequence[Point2D]) -> bool:
    return all(a != b for a, b in pairwise(vertices))


def _range_spacing(name: str) -> str:
    return (
        f"{name}: a range needs 2-{MAX_RANGE_VERTICES} vertices at least "
        f"{MIN_RANGE_SPACING_KM:g} km apart."
    )


@dataclass(frozen=True, slots=True)
class DrawnRange:
    """A mountain range drawn as its crest line.

    ``crest_m`` holds one crest height per vertex, blank for the default;
    ``width_km`` is the range's full width; ``foreland`` the side, seen from the
    first vertex, where a composite range's frontal ranges and foothills step down to
    the lowland ("none": both sides alike).
    """

    id: str
    name: str
    vertices: tuple[Point2D, ...]
    crest_m: tuple[float | None, ...]
    width_km: float
    foreland: Foreland

    def __post_init__(self) -> None:
        _identity(self.id, self.name, "range", "Range")
        if (
            not 2 <= len(self.vertices) <= MAX_RANGE_VERTICES
            or not _pairs(self.vertices) or not _adjacent_distinct(self.vertices)
        ):
            raise ValueError(_range_spacing(self.name))
        if len(self.crest_m) != len(self.vertices):
            raise ValueError(
                f"{self.name}: give one crest height per vertex (blank for the default)."
            )
        low, high = RANGE_CREST_M
        if any(c is not None and (not finite_number(c) or not low <= c <= high)
               for c in self.crest_m):
            raise ValueError(f"{self.name}: crest heights must be blank or 300-9,000 m.")
        low, high = RANGE_WIDTH_KM
        if not finite_number(self.width_km) or not low <= self.width_km <= high:
            raise ValueError(f"{self.name}: a range's width must be 1-800 km.")
        if self.foreland not in FORELANDS:
            raise ValueError(f"{self.name}: the foreland side must be left, right or none.")

    @property
    def crests_m(self) -> tuple[float, ...]:
        """Crest heights with blanks filled: lower at the ends than inside."""
        return filled_crests(self.crest_m)


def filled_crests(crest_m: Sequence[float | None]) -> tuple[float, ...]:
    """Crest heights with blanks (None) filled by the defaults: lower at the ends."""
    last = len(crest_m) - 1
    return tuple(
        c if c is not None else DEFAULT_END_CREST_M if i in (0, last) else DEFAULT_CREST_M
        for i, c in enumerate(crest_m)
    )


@dataclass(frozen=True, slots=True)
class DrawnRiver:
    """A river course drawn from its source (first point) to its mouth (last point)."""

    id: str
    name: str
    vertices: tuple[Point2D, ...]

    def __post_init__(self) -> None:
        _identity(self.id, self.name, "river", "River")
        if not 2 <= len(self.vertices) <= MAX_RIVER_VERTICES or not _pairs(self.vertices):
            raise ValueError(f"{self.name}: a river needs 2-{MAX_RIVER_VERTICES} points.")
        if not _adjacent_distinct(self.vertices):
            raise ValueError(f"{self.name}: neighbouring river points must differ.")


@dataclass(frozen=True, slots=True)
class DrawnLake:
    """A lake outline; ``always_full`` keeps it full whatever the climate (fantastic)."""

    id: str
    name: str
    vertices: tuple[Point2D, ...]
    always_full: bool = False

    def __post_init__(self) -> None:
        _identity(self.id, self.name, "lake", "Lake")
        if (
            not 3 <= len(self.vertices) <= MAX_LAKE_VERTICES or not _pairs(self.vertices)
            or len(set(self.vertices)) != len(self.vertices)
        ):
            raise ValueError(
                f"{self.name}: a lake needs 3-{MAX_LAKE_VERTICES} distinct points; do not "
                "repeat the first point."
            )
        if type(self.always_full) is not bool:
            raise ValueError(f"{self.name}: always full is yes or no.")


def check_placement(
    name: str, vertices: Sequence[Point2D], frame: WorldFrame, *, closed: bool
) -> None:
    """One copy anchored in the frame by the first point; the rest may unwrap."""
    x0, y0, x1, y1 = frame.bounds
    xs, ys = zip(*vertices, strict=True)
    shape = "polygon" if closed else "line"
    if not x0 <= xs[0] <= x1 or min(ys) < y0 or max(ys) > y1:
        raise ValueError(f"{name}: anchor/latitude is outside the world frame.")
    if max(xs) - min(xs) > frame.width:
        raise ValueError(f"{name}: {shape} spans more than one world width.")
    ends = (*vertices[1:], vertices[0]) if closed else vertices[1:]
    if any(abs(a[0] - b[0]) > frame.width / 2 for a, b in zip(vertices, ends, strict=False)):
        raise ValueError(
            f"{name}: each edge must span at most half the world; "
            "add intermediate vertices or unwrap across the longitude seam."
        )


type _Vector = tuple[float, float, float]


def _unit(frame: WorldFrame, point: Point2D) -> _Vector:
    longitude, latitude = frame.source_to_lonlat(point, wrap=False)
    lon, lat = radians(longitude), radians(latitude)
    return (cos(lat) * cos(lon), cos(lat) * sin(lon), sin(lat))


def _dot(a: _Vector, b: _Vector) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross(a: _Vector, b: _Vector) -> _Vector:
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _angle(a: _Vector, b: _Vector) -> float:
    c = _cross(a, b)
    return atan2(sqrt(_dot(c, c)), _dot(a, b))


def _arc_angle(p: _Vector, a: _Vector, b: _Vector) -> float:
    """Angle from ``p`` to the shorter great-circle arc from ``a`` to ``b``."""
    n = _cross(a, b)
    size = sqrt(_dot(n, n))
    if size > 1e-15:
        n = (n[0] / size, n[1] / size, n[2] / size)
        s = _dot(p, n)
        q = (p[0] - s * n[0], p[1] - s * n[1], p[2] - s * n[2])
        if _dot(q, q) > 0 and _dot(_cross(a, q), n) >= 0 and _dot(_cross(q, b), n) >= 0:
            return asin(min(abs(s), 1.0))
    return min(_angle(p, a), _angle(p, b))


def great_circle_line(
    frame: WorldFrame, vertices: Sequence[Point2D], step_km: float
) -> tuple[Point2D, ...]:
    """A line's points along its great-circle legs, at most ``step_km`` apart.

    In source coordinates, unwrapped from the first point as the line is stored, so it
    can be drawn on the source map as the planet sees it. Every vertex is kept.
    """
    if len(vertices) < 2:
        return tuple(vertices)
    out: list[Point2D] = [vertices[0]]
    units = [_unit(frame, p) for p in vertices]
    for a, b, end in zip(units, units[1:], vertices[1:], strict=False):
        angle = _angle(a, b)
        steps = max(1, ceil(angle * frame.radius_km / step_km))
        for k in range(1, steps):
            t = k / steps
            wa, wb = sin((1 - t) * angle) / sin(angle), sin(t * angle) / sin(angle)
            x, y, z = (wa * a[i] + wb * b[i] for i in range(3))
            lon, lat = degrees(atan2(y, x)), degrees(asin(max(-1.0, min(1.0, z))))
            sx, sy = frame.lonlat_to_source((lon, lat))
            sx += round((out[-1][0] - sx) / frame.width) * frame.width
            out.append((sx, sy))
        out.append(end)
    return tuple(out)


def _ranges_spaced(ranges: Sequence[DrawnRange], frame: WorldFrame) -> None:
    least = MIN_RANGE_SPACING_KM / frame.radius_km
    for drawn in ranges:
        units = [_unit(frame, p) for p in drawn.vertices]
        if any(_angle(a, b) < least for a, b in pairwise(units)):
            raise ValueError(_range_spacing(drawn.name))


def river_outlets(rivers: Sequence[DrawnRiver], frame: WorldFrame) -> dict[str, str | None]:
    """The river each river ends on: its mouth within ``RIVER_JOIN_KM`` of that line.

    The nearest such river wins, then the first by ID; ``None`` when the mouth is on
    no other river (it must then reach the sea or a drawn lake, checked at build).
    """
    reach = RIVER_JOIN_KM / frame.radius_km
    lines = {r.id: [_unit(frame, p) for p in r.vertices] for r in rivers}
    spans = {i: [_angle(a, b) for a, b in pairwise(u)] for i, u in lines.items()}
    outlets: dict[str, str | None] = {}
    for river in rivers:
        mouth = lines[river.id][-1]
        best: tuple[float, str] | None = None
        for other in sorted(lines):
            if other == river.id:
                continue
            units = lines[other]
            for a, b, span in zip(units, units[1:], spans[other], strict=False):
                # The arc lies at least this far: from a, less the arc's own length.
                if _angle(mouth, a) - span > reach:
                    continue
                angle = _arc_angle(mouth, a, b)
                if angle <= reach and (best is None or angle < best[0]):
                    best = (angle, other)
        outlets[river.id] = None if best is None else best[1]
    return outlets


def _no_river_cycles(rivers: Sequence[DrawnRiver], frame: WorldFrame) -> None:
    outlets = river_outlets(rivers, frame)
    names = {r.id: r.name for r in rivers}
    for river in sorted(outlets):
        first = outlets[river]
        seen = {river}
        current = first
        while current is not None:
            if current == river:
                raise ValueError(
                    f"{names[river]} ends on {names[first or river]}, which leads back to "
                    f"{names[river]}; a river cannot flow into itself."
                )
            if current in seen:
                break  # a loop further down, reported from its own rivers
            seen.add(current)
            current = outlets[current]


def _unique(items: Sequence[DrawnRange | DrawnRiver | DrawnLake], label: str) -> None:
    if len({i.id for i in items}) != len(items):
        raise ValueError(f"{label} IDs must be unique.")
    if len({i.name.casefold() for i in items}) != len(items):
        raise ValueError(f"{label} names must be unique.")


def check_structures(
    ranges: Sequence[DrawnRange],
    rivers: Sequence[DrawnRiver],
    lakes: Sequence[DrawnLake],
    frame: WorldFrame,
) -> None:
    """The checks of the drawn structures that need only the world frame."""
    for items, limit, label, plural in (
        (ranges, MAX_RANGES, "Range", "ranges"),
        (rivers, MAX_RIVERS, "River", "rivers"),
        (lakes, MAX_LAKES, "Lake", "lakes"),
    ):
        if len(items) > limit:
            raise ValueError(f"A recipe supports at most {limit} {plural}.")
        _unique(items, label)
    for item in (*ranges, *rivers, *lakes):
        check_placement(item.name, item.vertices, frame, closed=isinstance(item, DrawnLake))
    _ranges_spaced(ranges, frame)
    _no_river_cycles(rivers, frame)
