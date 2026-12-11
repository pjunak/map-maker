# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Drawn ranges on the planet (ADR-0185).

A range drawn in the geology recipe is a crest line with a crest height per vertex, a
width and a foreland side. It is checked against the world before any heavy work
(``resolve_ranges``), then placed on every mesh a build erodes (``place_ranges``).

Its belt replaces the generated uplift under it (``PlacedRanges.apply``): procedural
uplift above twice the median of the land beside the range (plate belts) is replaced
inside its foot, so a drawn crest lower than a plate belt is reachable, while hills and
plains keep their own uplift; basins and the late plateau pulse are removed under it. The
rock there loses the softening of the generated ranges (``Forcing.shield_rock``), so a
plate belt crossing a range leaves no step in its rock within a stretch, which the
stretch calibration cannot follow (one such stretch stood a third above its height).
A range at least ``COMPOSITE_MIN_WIDTH_M`` wide is a composite orogen (a main ridge of a
fifth of its width with flanking ranges, ``orogen_profile``); a narrower one is a single
ridge. Its rock is otherwise the rock already there: erosion makes the range, and calibration
finds the uplift that holds each stretch of the crest at its drawn height.

A mesh on which the main ridge's half-width is below ``RESOLVED_SPACINGS`` spacings
carries the range as its width-integrated uplift, widened to that half-width, and does
not calibrate it (``PlacedRange.shaped``). Nothing is refused for size; the build
reports what each range became (``range_report``).
"""

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field, replace
from hashlib import sha256
from itertools import pairwise
from typing import cast

import numpy as np
import shapely
from numpy.typing import NDArray
from scipy.spatial import KDTree
from shapely.geometry import Polygon
from shapely.ops import unary_union

from map_maker.terrain.domain.planet import MAX_PLANET_NODES
from map_maker.terrain.domain.seeds import stage_seed
from map_maker.terrain.domain.world_geology import WorldGeologyRecipe
from map_maker.terrain.domain.world_structures import Foreland
from map_maker.terrain.pipeline.control import CancellationToken, check_cancelled
from map_maker.terrain.pipeline.planet_forcing import (
    BELT_UPLIFT,
    Forcing,
    orogen_profile,
    ridge_profile,
    source_xy,
)
from map_maker.terrain.pipeline.planet_mesh import SphereMesh
from map_maker.terrain.pipeline.planet_noise import fbm3
from map_maker.terrain.pipeline.world import WorldMap

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]
type B = NDArray[np.bool_]

RANGE_STAGE_PREFIX = "planet.range."
# A range at least this wide is a composite orogen whose main ridge has a fifth of its
# width as half-width; its flanking ranges reach 2.4-2.5 main half-widths, inside the
# foot. Narrower, the composite's foothills (0.3 main half-widths) would be finer than a
# 3.2M mesh shapes, so it is a single ridge with half its width as half-width.
COMPOSITE_MIN_WIDTH_M = 300e3
COMPOSITE_MAIN_SHARE = 0.2
# A mesh shapes a range when its main ridge's half-width is at least this many spacings:
# a single ridge at least 3 spacings wide, a composite at least 7.5. Narrower, the mesh
# carries it as its width-integrated uplift: the profile widened to this half-width and
# scaled down by true / widened half-width. The narrowest range tried was 4 spacings (a
# 100 km ridge at 800,000 nodes, met to 1 %).
RESOLVED_SPACINGS = 1.5
# Each vertex has a calibration stretch centred on it; between vertices stretches fill
# the gap evenly at most this far apart, with linearly interpolated heights.
STRETCH_M = 100e3
# Procedural uplift above this many times the median of the land beside the range is
# replaced inside the foot: plate belts (2.2 mm/yr against 0.01-0.05 mm/yr of cratons
# and swells) are, hills and plains are not, so no moat forms beside the range.
CAP = 2.0
MEDIAN_BIN_M = 200e3  # the median is taken per this much of the line
# ... over the land beside it whose uplift is below this share of BELT_UPLIFT: a range
# drawn beside a plate belt took the belt into its median, kept the belt's uplift under
# its foot and stood 28 % high at 200,000 nodes.
BELT_SHARE = 0.1
RING_MIN_M = 100e3  # over the land within half the width (at least this) beyond the foot
QUIET_UPLIFT = 5e-5  # m/yr; the cap where no land lies beside a range
# Crest: the area-weighted 90th percentile of the ground within half a main half-width
# of the line, per stretch; at least one mesh spacing from the line, so a coarse mesh
# near the size that shapes a range still measures every stretch (a 100 km stretch of a
# strip 0.75 spacings either side holds two nodes on average at 80,000 nodes).
CREST_STRIP = 0.5
CREST_QUANTILE = 0.9
INITIAL_RELIEF_M = 4000.0  # first uplift scale: drawn height / this, of BELT_UPLIFT
# The calibration's power rule (as provinces'): the exponent each stretch's last
# correction showed, within these bounds (a floor of 0.3 made stretches overshoot and
# oscillate); each correction at most a factor of 3 either way.
POWER_BOUNDS = (0.5, 1.5)
STEP_BOUNDS = (0.33, 3.0)
# Stop rule: a stretch whose scale rose by at least STOP_RAISE while its crest grew by
# less than STOP_GROWTH no longer grows with uplift (the glacial buzzsaw, or a crest the
# rock cannot hold); it is not raised again on that mesh and is reported not reachable.
STOP_RAISE = 1.1
STOP_GROWTH = 1.01
# Extra calibration runs on the final mesh resume from its run's surface at this share of
# the history (before the plateau pulse at 80 %); each costs about half a full run.
RESUME_AT = 0.7
# A range is honoured when shaped, every summit and end within this share of its drawn
# height and all its stretches within RMS_TOLERANCE rms; a pass is reported, not held.
SUMMIT_TOLERANCE = 0.05
# A stretch that cannot reach its height is put down to a river crossing it (a water gap)
# when a river draining at least this much crosses its crest strip.
GAP_RIVER_M2 = 5_000e6
RMS_TOLERANCE = 0.07
CHECK_STEP_M = 2e3  # a drawn crest line is checked against the world at this step
# Where the replacement ends: the foot drawn in by up to FRONT_RAGGED of itself along the
# composite's own front noise (orogen_profile), blending out over FRONT_BLEND of the foot
# inside that edge (a full main half-width of a composite), so a plate belt or a plain
# the range crosses ends along an irregular line inside the foot. Moved both ways (the
# design's 1 + 0.35 noise), a single ridge's blend reached its crest line and left a
# crossing plate belt under it; moved outward only, the cap removed a parallel plate
# belt beyond the foot and dug a 145 m trough beside the range (800,000 nodes).
FRONT_NOISE = (1601, 3, 30.0)  # seed offset, octaves, frequency
# The crest wanders between its drawn points: each leg is displaced sideways by smooth
# noise along the line, zero at both drawn points, by at most WANDER_M * (leg /
# 1,000 km)^WANDER_EXPONENT times a leg's own share in WANDER_SHARE, and at most the
# range's width. Followed along the ridge from one point to another L apart, Earth's
# crests (ten ranges on ETOPO: Alps, Caucasus, Zagros, Tian Shan, Himalaya, Andes,
# Urals, Appalachians, Scandes, Great Dividing Range) depart from the straight line by
# 58, 69 and 85 km rms (L = 500, 750, 1,000 km; largest 95, 125, 140 km at the median)
# and this planet's
# plate belts by 32, 40 and 63 km rms (largest 55, 70, 115 km). A bulge of height h
# shaped as here departs by about 0.6 h rms, so 120 km at 1,000 km, 0.7 of it at the
# median share, puts a drawn range between its neighbouring plate belts and Earth.
WANDER_M = 120e3
WANDER_EXPONENT = 0.5
WANDER_SHARE = (0.4, 1.0)
# Legs shorter than WANDER_SHORT_M[0] stay straight; the wander grows to its full
# amplitude by WANDER_SHORT_M[1].
WANDER_SHORT_M = (200e3, 400e3)
# The noise along the line: wavelengths (m) and their weights. Shorter waves (300 km)
# and a taper with a slope at the drawn points made a snake of S-bends kinked at every
# point.
WANDER_WAVES = ((1500e3, 1.0), (700e3, 0.4))
# A leg whose wandered crest would leave the land is drawn in, halving its wander up to
# this many times, then kept straight.
WANDER_TRIES = 4
CREST_STEP_M = 10e3  # the wandered crest line is kept as points this far apart
STRAIGHT = 64  # halvings that leave a leg straight
FRONT_RAGGED = 0.35
FRONT_BLEND = 0.4


@dataclass(frozen=True, slots=True)
class RangeLine:
    """A drawn range checked against the world, with its calibration stretches.

    ``vertices`` are the drawn points (unit vectors); ``crest`` the wandered crest line
    through them (``wander_line``), as points CREST_STEP_M apart, every drawn point among
    them, and ``crest_along`` each point's distance along it. Stretch ``k`` is centred
    ``centres[k]`` metres along the crest with drawn height ``targets[k]`` and spans
    ``halves[k]`` (back, ahead); ``vertex_stretch[i]`` is vertex ``i``'s stretch.
    """

    id: str
    name: str
    vertices: F64
    crest_m: tuple[float, ...]
    width_m: float
    foreland: Foreland
    seed: int
    length_m: float
    centres: F64
    targets: F64
    halves: F64
    vertex_stretch: tuple[int, ...]
    crest: F64
    crest_along: F64

    @property
    def composite(self) -> bool:
        return self.width_m >= COMPOSITE_MIN_WIDTH_M

    @property
    def main_half_m(self) -> float:
        """The main ridge's half-width."""
        return self.width_m * COMPOSITE_MAIN_SHARE if self.composite else self.width_m / 2

    @property
    def foot_m(self) -> float:
        """The drawn foot: half the width from the crest line."""
        return self.width_m / 2

    @property
    def spacings(self) -> float:
        """How many mesh spacings wide a range must be to be shaped."""
        return RESOLVED_SPACINGS * self.width_m / self.main_half_m

    def needs_nodes(self, radius_m: float) -> int:
        """The smallest build size that shapes the range."""
        return rounded_up(math.ceil(
            4 * math.pi * radius_m**2 / (self.main_half_m / RESOLVED_SPACINGS) ** 2
        ))

    def passes(self) -> tuple[int, ...]:
        """Inner vertices drawn lower than both neighbours."""
        return tuple(i for i, kind in enumerate(vertex_kinds(self.crest_m)) if kind == "pass")


def vertex_kinds(crest_m: Sequence[float]) -> tuple[str, ...]:
    """Each vertex's kind as the report names it from the drawn crest heights: "end" at
    either end, "pass" inside where it is lower than both neighbours, else "summit"."""
    last = len(crest_m) - 1
    return tuple(
        "end" if i in (0, last)
        else "pass" if c < crest_m[i - 1] and c < crest_m[i + 1]
        else "summit"
        for i, c in enumerate(crest_m)
    )


def range_seed(master_seed: int, range_id: str) -> int:
    """A range's own stage seed, from its ID.

    The stage is ``planet.range.`` and the first 16 hex digits of the ID's SHA-256: an ID
    may hold capitals and run to 256 characters, which stage names may not.
    """
    return stage_seed(
        master_seed, RANGE_STAGE_PREFIX + sha256(range_id.encode("utf-8")).hexdigest()[:16]
    )


def rounded_up(nodes: int) -> int:
    """``nodes`` rounded up to two significant figures."""
    scale = 10 ** max(len(str(nodes)) - 2, 0)
    return -(-nodes // scale) * scale


def _units(frame_lonlat: NDArray[np.float64]) -> F64:
    lon, lat = np.radians(frame_lonlat[:, 0]), np.radians(frame_lonlat[:, 1])
    return np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], axis=-1)


def _angle(a: F64, b: F64) -> float:
    return float(np.arctan2(np.linalg.norm(np.cross(a, b)), a @ b))


def _densify(points: F64, step_rad: float) -> F64:
    parts: list[F64] = []
    for a, b in pairwise(points):
        angle = _angle(a, b)
        n = max(math.ceil(angle / step_rad), 1)
        t = np.linspace(0.0, 1.0, n + 1)[:-1]
        parts.append((np.sin((1 - t) * angle)[:, None] * a + np.sin(t * angle)[:, None] * b)
                     / np.sin(angle))
    out = np.vstack([*parts, points[-1:]])
    return out / np.linalg.norm(out, axis=1, keepdims=True)


def _where(xyz: F64) -> str:
    lon = math.degrees(math.atan2(float(xyz[1]), float(xyz[0])))
    lat = math.degrees(math.asin(max(-1.0, min(1.0, float(xyz[2])))))
    return f"{lat:.1f}°, {lon:.1f}°"


def wander_amplitude_m(leg_m: float, width_m: float) -> float:
    """The most a leg of ``leg_m`` may wander from its straight line."""
    t = min(max((leg_m - WANDER_SHORT_M[0]) / (WANDER_SHORT_M[1] - WANDER_SHORT_M[0]), 0.0), 1.0)
    grow = t * t * (3 - 2 * t)
    return min(WANDER_M * (leg_m / 1e6) ** WANDER_EXPONENT, width_m) * grow


def wander_line(
    vertices: F64, width_m: float, seed: int, radius_m: float, shrink: Sequence[int] = ()
) -> tuple[F64, tuple[int, ...]]:
    """The crest line through ``vertices``: each leg's points CREST_STEP_M apart,
    displaced sideways by smooth noise along the line, zero at both ends of every leg.

    Leg ``k`` wanders at most ``wander_amplitude_m`` times its share (drawn from
    ``seed``), halved ``shrink[k]`` times. Returns the points and each vertex's index
    among them. It depends only on the drawn line, the width and the seed, so every mesh
    sees the same crest.
    """
    rng = np.random.default_rng([seed, 4141])
    phases = rng.uniform(0.0, 2 * np.pi, len(WANDER_WAVES))
    shares = rng.uniform(*WANDER_SHARE, max(len(vertices) - 1, 1))
    points: list[F64] = [vertices[:1]]
    at: list[int] = [0]
    start = 0.0
    for k, (a, b) in enumerate(pairwise(vertices)):
        angle = _angle(a, b)
        leg = angle * radius_m
        n = max(math.ceil(leg / CREST_STEP_M), 1)
        tt = np.linspace(0.0, 1.0, n + 1)[1:]
        p = (
            np.sin((1 - tt) * angle)[:, None] * a + np.sin(tt * angle)[:, None] * b
        ) / np.sin(angle)
        halvings = shrink[k] if k < len(shrink) else 0
        amplitude = (
            0.0 if halvings >= STRAIGHT
            else wander_amplitude_m(leg, width_m) * shares[k] * 0.5**halvings
        )
        if amplitude > 0:
            s = start + tt * leg
            noise = sum(
                weight * np.sin(2 * np.pi * s / length + phase)
                for (length, weight), phase in zip(WANDER_WAVES, phases, strict=True)
            )
            shape = np.sin(np.pi * tt) ** 2 * noise  # level at the drawn points: no kink
            top = float(np.max(np.abs(shape)))
            if top > 0:
                offset = amplitude * shape / top / radius_m
                normal = np.cross(a, b)
                normal /= np.linalg.norm(normal)
                p = np.cos(offset)[:, None] * p + np.sin(offset)[:, None] * normal
        points.append(p / np.linalg.norm(p, axis=1, keepdims=True))
        at.append(at[-1] + n)
        start += leg
    out = np.vstack(points)
    out[np.array(at)] = vertices  # the drawn points exactly
    return out, tuple(at)


def wander_on_land(
    vertices: F64, width_m: float, seed: int, radius_m: float, on_land: Callable[[F64], B]
) -> tuple[F64, tuple[int, ...]]:
    """``wander_line`` with each leg whose crest leaves the land (``on_land`` false at
    one of its points) wandering half as far, up to WANDER_TRIES times, then straight.

    A straight leg is kept even if a point of it samples water: the drawn line was
    already checked against the world at CHECK_STEP_M, and the crest's points lie at
    other places along it (a water body narrower than that step).
    """
    shrink = [0] * (len(vertices) - 1)
    while True:
        points, at = wander_line(vertices, width_m, seed, radius_m, shrink)
        dry = on_land(points)
        wet = [
            k for k in range(len(shrink))
            if shrink[k] < STRAIGHT and not dry[at[k]:at[k + 1] + 1].all()
        ]
        if not wet:
            return points, at
        for k in wet:
            shrink[k] = shrink[k] + 1 if shrink[k] < WANDER_TRIES else STRAIGHT


def _along(points: F64, radius_m: float) -> F64:
    steps = np.arctan2(
        np.linalg.norm(np.cross(points[:-1], points[1:]), axis=1),
        np.sum(points[:-1] * points[1:], axis=1),
    )
    return np.r_[0.0, np.cumsum(steps)] * radius_m


def stretches(
    along_m: Sequence[float], crest_m: Sequence[float]
) -> tuple[F64, F64, F64, tuple[int, ...]]:
    """Stretch centres, drawn heights, (back, ahead) spans and each vertex's stretch."""
    centres: list[float] = []
    targets: list[float] = []
    at_vertex: list[int] = []
    for k, start in enumerate(along_m):
        at_vertex.append(len(centres))
        centres.append(start)
        targets.append(crest_m[k])
        if k + 1 < len(along_m):
            gap = along_m[k + 1] - start
            extra = max(math.ceil(gap / STRETCH_M) - 1, 0)
            for j in range(1, extra + 1):
                s = start + gap * j / (extra + 1)
                centres.append(s)
                targets.append(float(np.interp(s, along_m, crest_m)))
    c = np.array(centres)
    gaps = np.diff(c)
    halves = np.stack([np.r_[gaps[0], gaps] / 2, np.r_[gaps, gaps[-1]] / 2], axis=1)
    return c, np.array(targets), halves, tuple(at_vertex)


def resolve_ranges(
    world: WorldMap,
    recipe: WorldGeologyRecipe,
    master_seed: int,
    cancellation: CancellationToken | None = None,
) -> tuple[RangeLine, ...]:
    """The recipe's ranges checked against ``world``, in recipe order.

    Refuses, with a message naming the range, a crest line with a vertex at sea or a leg
    crossing the sea. The recipe itself already holds the other limits: at most 64
    ranges, 2-64 vertices at least 100 km apart, crests of 300-9,000 m and widths of
    1-800 km.
    """
    if recipe.world != world.project:
        raise ValueError("Geology recipe belongs to a different world source, frame or ownership.")
    frame = world.project.frame
    radius_m = frame.radius_km * 1000
    land = unary_union(
        [Polygon(c.exterior, c.holes) for view in world.land for c in view.components]
    )
    shapely.prepare(land)
    lines: list[RangeLine] = []
    for drawn in recipe.ranges:
        check_cancelled(cancellation)
        vertices = _units(np.array(
            [frame.source_to_lonlat(p, wrap=False) for p in drawn.vertices], dtype=np.float64
        ))
        dense = _densify(vertices, CHECK_STEP_M / radius_m)
        x, y = source_xy(frame, dense)
        on = np.asarray(shapely.contains_xy(land, x, y), dtype=bool)
        if not on.all():
            raise ValueError(
                f"{drawn.name}: a range must lie on land; it crosses the sea near "
                f"{_where(dense[int(np.argmin(on))])}."
            )
        seed = range_seed(master_seed, drawn.id)
        width = drawn.width_km * 1e3

        def on_land(points: F64) -> B:
            x, y = source_xy(frame, points)
            return np.asarray(shapely.contains_xy(land, x, y), dtype=bool)

        points, at = wander_on_land(vertices, width, seed, radius_m, on_land)
        along = _along(points, radius_m)
        crest = drawn.crests_m
        centres, targets, halves, at_vertex = stretches([float(along[i]) for i in at], crest)
        lines.append(RangeLine(
            drawn.id, drawn.name, vertices, crest, width, drawn.foreland, seed,
            float(along[-1]), centres, targets, halves, at_vertex, points, along,
        ))
    return tuple(lines)


def crest_coordinates(
    xyz: F64, crest: F64, along_m: F64, radius_m: float
) -> tuple[F64, F64, F64]:
    """Distance (m) of each point to a dense crest line, its signed cross-track distance
    (m, positive left of the line seen from its first point) and its position along the
    line (m, ``along_m`` per crest point), from the segments beside each point's three
    nearest crest points."""
    tree = KDTree(crest)
    _, near = tree.query(xyz, k=min(3, len(crest)))
    near = np.asarray(near, dtype=np.int64).reshape(len(xyz), -1)
    last = len(crest) - 2
    segments = np.clip(np.concatenate([near - 1, near], axis=1), 0, last)
    a, b = crest[segments], crest[segments + 1]
    normal = np.cross(a, b)
    normal /= np.maximum(np.linalg.norm(normal, axis=2, keepdims=True), 1e-15)
    span = np.arctan2(np.linalg.norm(np.cross(a, b), axis=2), np.sum(a * b, axis=2))
    p = xyz[:, None, :]
    side = np.sum(p * normal, axis=2)
    proj = p - side[..., None] * normal
    proj /= np.maximum(np.linalg.norm(proj, axis=2, keepdims=True), 1e-12)
    t = np.arctan2(np.sum(np.cross(a, proj) * normal, axis=2), np.sum(proj * a, axis=2))
    inside = (t >= 0) & (t <= span)
    da = np.arccos(np.clip(np.sum(p * a, axis=2), -1, 1))
    db = np.arccos(np.clip(np.sum(p * b, axis=2), -1, 1))
    d = np.where(inside, np.abs(np.arcsin(np.clip(side, -1, 1))), np.minimum(da, db))
    best = np.argmin(d, axis=1)
    rows = np.arange(len(xyz))
    seg = segments[rows, best]
    distance = d[rows, best] * radius_m
    signed = np.arcsin(np.clip(side[rows, best], -1, 1)) * radius_m
    along = along_m[seg] + np.clip(t[rows, best], 0, span[rows, best]) * radius_m
    return distance, signed, along


def _smooth(x: F64, a: F64 | float, b: F64 | float) -> F64:
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def replacement_edge(line: RangeLine, xyz: F64, foot_m: float) -> tuple[F64, float]:
    """Where the replacement of generated uplift ends (m from the line, per point) and
    how far inside that it blends out.

    The edge lies 0.65-1 foot out along the composite's own front noise, so a plate belt
    or a plain the range crosses ends along a ragged line, not a straight one along the
    foot; the blend inside it is FRONT_BLEND of the foot.
    """
    offset, octaves, frequency = FRONT_NOISE
    noise = fbm3(xyz, line.seed + offset, octaves, frequency)
    return foot_m * (1 - FRONT_RAGGED * np.clip(0.5 + 0.5 * noise, 0.0, 1.0)), (
        FRONT_BLEND * foot_m
    )


@dataclass(frozen=True, slots=True)
class PlacedRange:
    """One range on one mesh: the nodes it may touch and their line coordinates."""

    nodes: I64
    distance_m: F64
    across_m: F64  # signed across the line, positive on the foreland side
    along_m: F64
    half_m: float  # main half-width on this mesh: widened where it is carried
    shaped: bool


@dataclass(frozen=True, slots=True)
class PlacedRanges:
    """The drawn ranges on one mesh, in recipe order."""

    lines: tuple[RangeLine, ...]
    nodes: int
    spacing_m: float
    ranges: tuple[PlacedRange, ...]
    feet: B  # land within any range's drawn foot, left out of province measures

    @property
    def calibrating(self) -> bool:
        """Whether this mesh shapes, and so calibrates, any range."""
        return any(r.shaped for r in self.ranges)

    def apply(self, forcing: Forcing, land: B, xyz: F64, scales: Sequence[F64]) -> Forcing:
        """``forcing`` with each range's belt replacing generated uplift under it.

        ``scales`` holds each range's uplift per stretch, as a share of BELT_UPLIFT.
        Inside the foot, uplift above CAP times the median of the land beside the range
        is replaced by the belt, the pulse is removed and the rock becomes shield rock
        (``Forcing.shield_rock``) as far as the uplift is replaced, and so is a collision
        highland's lift (``Forcing.highland_lift``); basins are removed
        over the foot and out to the replacement's edge mirrored beyond it, and blend
        back over the blend beyond that. Land beyond the foot keeps its uplift and rock
        exactly.
        """
        steady = forcing.steady_uplift.copy()
        shielded = np.zeros(len(steady))
        pulse = forcing.pulse_uplift.copy()
        lift = None if forcing.highland_lift is None else forcing.highland_lift.copy()
        basin = None if forcing.basin_depth_m is None else forcing.basin_depth_m.copy()
        for line, placed, scale in zip(self.lines, self.ranges, scales, strict=True):
            idx = placed.nodes
            if not len(idx):
                continue
            d, s = placed.distance_m, placed.along_m
            half = placed.half_m
            gain = line.main_half_m / half
            p = xyz[idx]
            if line.composite:
                profile = orogen_profile(
                    placed.across_m, np.full(len(idx), half), p, line.seed, np.ones(len(idx))
                )
            else:
                profile = ridge_profile(d, np.full(len(idx), half))
            belt = BELT_UPLIFT * np.interp(s, line.centres, scale) * gain * profile
            foot = max(line.foot_m, half * (2.5 if line.composite else 1.0))
            on = land[idx]
            # The belt stays within its foot.
            keep_belt = np.where(on, 1 - _smooth(d, foot - 0.5 * half, foot), 0.0)
            edge, blend = replacement_edge(line, p, foot)
            replaced = np.where(on, 1 - _smooth(d, edge - blend, edge), 0.0)
            f = steady[idx]
            cap = _cap(f, on, d, s, foot, line)
            steady[idx] = (1 - replaced) * f + replaced * np.minimum(f, cap) + keep_belt * belt
            pulse[idx] = (1 - replaced) * pulse[idx]
            if lift is not None:
                lift[idx] = (1 - replaced) * lift[idx]
            shielded[idx] = np.maximum(shielded[idx], replaced)
            if basin is not None:
                # Basins are not uplift: removed over the whole foot, to the edge mirrored
                # outside it, and blended back beyond that, so no plain lies under a flank
                # and plains beside it end along a ragged line; removing them digs nothing.
                beyond = 2 * foot - edge
                gone = np.where(on, 1 - _smooth(d, beyond, beyond + blend), 0.0)
                basin[idx] = (1 - gone) * basin[idx]
        erodibility = forcing.erodibility
        if forcing.shield_rock is not None:
            erodibility = erodibility * (1 - shielded * (1 - forcing.shield_rock))
        return replace(
            forcing, steady_uplift=np.where(land, steady, 0.0), pulse_uplift=pulse,
            basin_depth_m=basin, erodibility=erodibility, highland_lift=lift,
        )

    def crests(self, h: F64, land: B, area_m2: F64, exclude: B | None) -> tuple[F64, ...]:
        """Each range's crest per stretch on ``h``; NaN where no node measures it.
        ``exclude`` nodes (drawn river corridors and lakes) are left out."""
        out: list[F64] = []
        for line, placed in zip(self.lines, self.ranges, strict=True):
            idx = placed.nodes
            reach = max(CREST_STRIP * line.main_half_m, self.spacing_m)
            strip = land[idx] & (placed.distance_m <= reach)
            if exclude is not None:
                strip &= ~exclude[idx]
            values = np.full(len(line.centres), np.nan)
            s = placed.along_m
            for k, (centre, (back, ahead)) in enumerate(
                zip(line.centres, line.halves, strict=True)
            ):
                inside = strip & (s >= centre - back) & (s < centre + ahead)
                if inside.any():
                    values[k] = _weighted_quantile(h[idx][inside], area_m2[idx][inside])
            out.append(values)
        return tuple(out)


def _cap(f: F64, on: B, d: F64, s: F64, foot: float, line: RangeLine) -> F64:
    """CAP times the median uplift of the land beside the range outside plate belts, per
    MEDIAN_BIN_M along it (all the land beside it where fewer than 3 nodes lie outside)."""
    ring = on & (d > foot) & (d < foot + max(line.foot_m, RING_MIN_M))
    quiet = ring & (f < BELT_SHARE * BELT_UPLIFT)
    centres: list[float] = []
    values: list[float] = []
    for start in np.arange(0.0, line.length_m + MEDIAN_BIN_M, MEDIAN_BIN_M):
        bin_ = (s >= start) & (s < start + MEDIAN_BIN_M)
        inside = quiet & bin_
        if inside.sum() < 3:
            inside = ring & bin_
        if inside.sum() >= 3:
            centres.append(start + MEDIAN_BIN_M / 2)
            values.append(CAP * float(np.median(f[inside])))
    if not centres:
        return np.full(len(f), CAP * QUIET_UPLIFT)
    return np.interp(s, centres, values)


def _weighted_quantile(values: F64, weights: F64) -> float:
    order = np.argsort(values, kind="stable")
    cumulative = np.cumsum(weights[order]) / weights.sum()
    return float(values[order][min(np.searchsorted(cumulative, CREST_QUANTILE), len(values) - 1)])


def place_ranges(lines: Sequence[RangeLine], mesh: SphereMesh, land: B) -> PlacedRanges:
    """``lines`` on ``mesh``: the nodes within reach of each and their line coordinates."""
    placed: list[PlacedRange] = []
    feet = np.zeros(mesh.size, dtype=bool)
    least = RESOLVED_SPACINGS * mesh.spacing_m
    for line in lines:
        half = max(line.main_half_m, least)
        foot = max(line.foot_m, half * (2.5 if line.composite else 1.0))
        reach = foot * (1 + FRONT_RAGGED + FRONT_BLEND) + max(line.foot_m, RING_MIN_M)
        near = np.zeros(mesh.size, dtype=bool)
        for a, b in pairwise(line.vertices):
            middle = (a + b) / np.linalg.norm(a + b)
            leg = _angle(a, b)
            wander = wander_amplitude_m(leg * mesh.radius_m, line.width_m)
            limit = min(leg / 2 + (reach + wander) / mesh.radius_m, math.pi)
            near |= mesh.xyz @ middle >= math.cos(limit)
        idx = np.flatnonzero(near).astype(np.int64)
        d, signed, along = crest_coordinates(
            mesh.xyz[idx], line.crest, line.crest_along, mesh.radius_m
        )
        keep = d <= reach
        idx, d, signed, along = idx[keep], d[keep], signed[keep], along[keep]
        # Positive on the foreland side; without one, both sides step down alike.
        side = np.where(signed >= 0, 1.0, -1.0)
        across = {"left": side * d, "right": -side * d, "none": d}[line.foreland]
        placed.append(PlacedRange(idx, d, across, along, half, line.main_half_m >= least))
        feet[idx[land[idx] & (d <= foot)]] = True
    return PlacedRanges(tuple(lines), mesh.size, mesh.spacing_m, tuple(placed), feet)


def corridor(mesh: SphereMesh, on_course: B) -> B:
    """Drawn river nodes and their neighbours: about one spacing either side."""
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    out = on_course.copy()
    out[src[on_course[mesh.nbr]]] = True
    return out


@dataclass(slots=True)
class RangeCalibration:
    """Stretch calibration of the ranges on one mesh, over the runs made on it.

    ``scale`` holds each range's uplift per stretch (a share of BELT_UPLIFT). Each run's
    crests update it by the power rule; the first update on a mesh uses exponent 1.
    ``unreachable`` marks stretches the stop rule holds: not raised again on this mesh.
    """

    placed: PlacedRanges
    scale: list[F64]
    unreachable: list[B] = field(default_factory=list[B])
    power: list[F64] = field(default_factory=list[F64])
    last: list[tuple[F64, F64]] | None = None  # (scale, crest) of the last update
    seconds: float = 0.0  # time of the relief runs made only for the ranges
    updates: int = 0  # corrections made on this mesh

    def __post_init__(self) -> None:
        if not self.unreachable:
            self.unreachable = [np.zeros(len(s), dtype=bool) for s in self.scale]
        if not self.power:
            self.power = [np.ones(len(s)) for s in self.scale]

    def update(self, crests: Sequence[F64]) -> None:
        """Rescale each shaped range's stretches towards their drawn heights."""
        previous = self.last
        self.last = [(s.copy(), c.copy()) for s, c in zip(self.scale, crests, strict=True)]
        self.updates += 1
        for r, (line, placed) in enumerate(zip(self.placed.lines, self.placed.ranges, strict=True)):
            if not placed.shaped:
                continue
            scale, crest = self.scale[r], crests[r]
            new = scale.copy()
            for k in range(len(scale)):
                value = float(crest[k])
                if not np.isfinite(value):
                    continue
                power = 1.0 if previous is None else float(self.power[r][k])
                if previous is not None:
                    before_scale, before = float(previous[r][0][k]), float(previous[r][1][k])
                    step = math.log(scale[k] / before_scale)
                    if abs(step) > 0.01 and np.isfinite(before) and before > 0:
                        if step > math.log(STOP_RAISE) and value < STOP_GROWTH * before:
                            self.unreachable[r][k] = True
                        else:
                            power = float(np.clip(
                                math.log(max(value, 1.0) / before) / step, *POWER_BOUNDS
                            ))
                            self.power[r][k] = power
                factor = (float(line.targets[k]) / max(value, 1.0)) ** (1 / power)
                if self.unreachable[r][k] and factor > 1:
                    continue  # never raised again on this mesh; lowering stays allowed
                new[k] = scale[k] * float(np.clip(factor, *STEP_BOUNDS))
            self.scale[r] = new


def initial_scales(lines: Sequence[RangeLine]) -> list[F64]:
    """Each stretch's first uplift: its drawn height over INITIAL_RELIEF_M."""
    return [line.targets / INITIAL_RELIEF_M for line in lines]


def resume_step(steps: int) -> int:
    """The step the final mesh's extra calibration runs resume from."""
    return steps - max(1, round(steps * (1 - RESUME_AT)))


@dataclass(frozen=True, slots=True)
class RangeOutcome:
    """What the build did with the ranges, for the report.

    ``placed`` is the final mesh's placement and ``coarser`` the coarser meshes eroded
    first; ``unreachable`` holds the final mesh's stop-rule flags, ``runs`` the extra
    calibration runs made on it and ``seconds`` the relief runs the ranges added.
    """

    placed: PlacedRanges
    coarser: tuple[PlacedRanges, ...]
    unreachable: tuple[B, ...]
    runs: int
    seconds: float


def _pct(value: float, target: float) -> float:
    return 100 * (value / target - 1)


def _rounded(value: float, digits: int = 1) -> float | None:
    return round(value, digits) if np.isfinite(value) else None


@dataclass(frozen=True, slots=True)
class _Vertex:
    index: int
    kind: str  # "summit", "end" or "pass"
    drawn_m: float
    crest_m: float  # NaN where not measured
    crossed: bool  # a drawn river or lake covers its crest: left out

    @property
    def miss_pct(self) -> float:
        return _pct(self.crest_m, self.drawn_m)

    def entry(self) -> dict[str, object]:
        return {
            "vertex": self.index, "kind": self.kind, "drawn_m": round(self.drawn_m, 1),
            "crest_m": _rounded(self.crest_m), "miss_pct": _rounded(self.miss_pct),
            "crossed": self.crossed,
        }

    def words(self) -> str:
        head = f"{self.kind} {self.index + 1}: "
        if self.crossed:
            return head + "crossed by a drawn river or lake, not measured"
        if not np.isfinite(self.crest_m):
            return head + "not measured"
        return f"{head}{self.crest_m:,.0f} m for {self.drawn_m:,.0f} m ({self.miss_pct:+.0f}%)"


def range_report(
    outcome: RangeOutcome,
    mesh: SphereMesh,
    land: B,
    ground_m: F64,
    exclude: B | None,
    drainage_m2: F64 | None = None,
) -> list[dict[str, object]]:
    """What each drawn range became on the finished planet.

    Whether this build shaped it (else it carried it, with the size that would shape
    it), and its crest per stretch on the finished ground against the drawn heights:
    summits and ends, passes (reported, not held), the rms over all stretches and the
    stretches the calibration could not raise further. A range is ``honoured`` when
    shaped, every summit and end within SUMMIT_TOLERANCE and all stretches within
    RMS_TOLERANCE rms. ``exclude`` nodes (drawn river corridors, lakes) are not crest.
    """
    placed = outcome.placed
    crests = placed.crests(ground_m, land, mesh.area_m2, exclude)
    bare = crests if exclude is None else placed.crests(ground_m, land, mesh.area_m2, None)
    owner = "the ranges' calibration" if len(placed.lines) > 1 else "its calibration"
    added = f"{owner} added {outcome.seconds:,.0f} s to this build"
    entries: list[dict[str, object]] = []
    for r, (line, here) in enumerate(zip(placed.lines, placed.ranges, strict=True)):
        crest = crests[r]
        misses = np.array([_pct(c, t) for c, t in zip(crest, line.targets, strict=True)])
        measured = np.isfinite(misses)
        crossed = ~measured & np.isfinite(bare[r])
        rms = float(np.sqrt(np.mean(misses[measured] ** 2))) if measured.any() else None
        kinds = vertex_kinds(line.crest_m)
        vertices = [
            _Vertex(i, kinds[i], line.crest_m[i], float(crest[k]), bool(crossed[k]))
            for i, k in enumerate(line.vertex_stretch)
        ]
        stuck = (
            [int(k) for k in np.flatnonzero(outcome.unreachable[r])] if here.shaped else []
        )
        entry: dict[str, object] = {
            "id": line.id, "name": line.name,
            "profile": "composite" if line.composite else "single ridge",
            "width_km": round(line.width_m / 1e3, 1),
            "foreland": line.foreland,
            "length_km": round(line.length_m / 1e3, 1),
            "shaped": here.shaped,
            "needs_nodes": None if here.shaped else line.needs_nodes(mesh.radius_m),
            "coarser_meshes": [
                {"nodes": c.nodes, "shaped": c.ranges[r].shaped} for c in outcome.coarser
            ],
            "calibration_runs": outcome.runs if here.shaped else 0,
            "added_seconds": round(outcome.seconds, 1),
            "stretches": [
                {"along_km": round(float(c) / 1e3, 1), "drawn_m": round(float(t), 1),
                 "crest_m": _rounded(float(v)), "reachable": k not in stuck,
                 "crossed": bool(crossed[k])}
                for k, (c, t, v) in enumerate(zip(line.centres, line.targets, crest, strict=True))
            ],
            "vertices": [v.entry() for v in vertices],
            "rms_pct": None if rms is None else round(rms, 1),
        }
        listed = "; ".join(v.words() for v in vertices)
        why: list[str] = []
        if not here.shaped:
            needs = line.needs_nodes(mesh.radius_m)
            size = (
                f"it needs {_words(needs)} nodes ({line.spacings:g} x "
                f"{math.sqrt(4 * math.pi * mesh.radius_m**2 / needs) / 1e3:.1f} km)"
                if needs <= MAX_PLANET_NODES
                else f"no build size shapes it ({_words(MAX_PLANET_NODES)} nodes at most)"
            )
            why.append(
                f"it is carried, not shaped: it is {line.width_m / 1e3:,.0f} km wide; {size}"
            )
            message = (
                f"{line.name} is carried, not shaped, at this size ({line.width_m / 1e3:,.0f} "
                f"km wide): its uplift is spread over {RESOLVED_SPACINGS:g} mesh spacings "
                f"either side and not calibrated; {size}. Measured: {listed}."
            )
        else:
            held = [abs(v.miss_pct) for v in vertices if v.kind != "pass" and not v.crossed]
            worst = max((m for m in held if np.isfinite(m)), default=None)
            kind = "a composite range" if line.composite else "a single ridge"
            message = (
                f"{line.name}: shaped at this size as {kind} {line.width_m / 1e3:,.0f} km wide; "
                f"after {outcome.runs} calibration runs on this mesh its crest stands "
                + ("(not measured)" if rms is None else f"{rms:.1f}% rms")
                + f" from its drawn heights over {len(line.centres)} stretches; {listed}; "
                + f"{added}."
            )
            if (~measured & ~crossed).any():
                why.append(
                    f"{int((~measured & ~crossed).sum())} of its stretches have no mesh node "
                    "on the crest to measure"
                )
            if worst is not None and worst > 100 * SUMMIT_TOLERANCE:
                why.append(
                    f"a summit or end stands {worst:.0f}% from its drawn height, more than "
                    f"{100 * SUMMIT_TOLERANCE:g}%"
                )
            if rms is not None and rms > 100 * RMS_TOLERANCE:
                why.append(
                    f"its crest stands {rms:.1f}% rms from its drawn heights, more than "
                    f"{100 * RMS_TOLERANCE:g}%"
                )
        if stuck:
            rivers = _gap_rivers(line, here, mesh.spacing_m, stuck, drainage_m2)
            for k, area in zip(stuck, rivers, strict=True):
                stretch = cast(list[dict[str, object]], entry["stretches"])[k]
                stretch["gap_river_km2"] = None if area is None else round(area / 1e6)
            message += (
                f" {len(stuck)} stretch(es) did not grow with more uplift and are not "
                "reachable: " + "; ".join(
                    f"at {line.centres[k] / 1e3:,.0f} km along it it stands at "
                    + ("?" if not np.isfinite(crest[k]) else f"{crest[k]:,.0f} m")
                    + f" for {line.targets[k]:,.0f} m"
                    + (
                        f", where a river draining {area / 1e6:,.0f} km² crosses the crest and "
                        "holds it down: move the line off that river, or draw a pass there"
                        if area is not None
                        else ", where more uplift no longer raises it (glaciers or the rock "
                        "cap it): draw it lower there"
                    )
                    for k, area in zip(stuck, rivers, strict=True)
                ) + "."
            )
            if why:
                # The warning says what holds the range down, as the report line does.
                crossing = [area for area in rivers if area is not None]
                if crossing:
                    why.append(
                        f"{len(crossing)} stretch(es) are held down where rivers cross the "
                        f"crest (the largest draining {max(crossing) / 1e6:,.0f} km²): move "
                        "the line off them, or draw passes there"
                    )
                if len(crossing) < len(stuck):
                    why.append(
                        f"{len(stuck) - len(crossing)} stretch(es) no longer rise with more "
                        "uplift: draw the range lower there"
                    )
        entry["honoured"] = not why
        entry["not_honoured_because"] = "; ".join(why) if why else None
        entry["message"] = message
        entries.append(entry)
    return entries


def _gap_rivers(
    line: RangeLine,
    placed: PlacedRange,
    spacing_m: float,
    stuck: Sequence[int],
    drainage_m2: F64 | None,
) -> list[float | None]:
    """Per stuck stretch, the largest drainage area (m²) of a river crossing its crest
    strip if one drains at least GAP_RIVER_M2, else None."""
    out: list[float | None] = []
    for k in stuck:
        if drainage_m2 is None:
            out.append(None)
            continue
        reach = max(CREST_STRIP * line.main_half_m, spacing_m)
        back, ahead = line.halves[k]
        s = placed.along_m
        inside = (placed.distance_m <= reach) & (s >= line.centres[k] - back) & (
            s < line.centres[k] + ahead
        )
        area = float(drainage_m2[placed.nodes[inside]].max()) if inside.any() else 0.0
        out.append(area if area >= GAP_RIVER_M2 else None)
    return out


def _words(nodes: int) -> str:
    if nodes >= 1_000_000:
        return f"{nodes / 1e6:.1f} million"
    return f"{nodes:,}"
