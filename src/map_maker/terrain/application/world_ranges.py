"""Drawn ranges for the editor (ADR-0185).

The editor checks a recipe's ranges against the world as a build does before any heavy
work, and works out, without building a mesh, which ranges a build of a given size
would carry instead of shaping, and the size that would shape them. It draws each
range as the build shapes it: the wandered crest and the foot around it.
"""

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import cast

import numpy as np
import shapely
from numpy.typing import NDArray
from shapely.geometry import Polygon

from map_maker.terrain.domain.geometry import Point2D
from map_maker.terrain.domain.planet import MAX_PLANET_NODES
from map_maker.terrain.domain.world import WorldFrame
from map_maker.terrain.domain.world_geology import WorldGeologyRecipe
from map_maker.terrain.domain.world_structures import filled_crests
from map_maker.terrain.pipeline.control import CancellationToken
from map_maker.terrain.pipeline.planet_drawn_lakes import node_words
from map_maker.terrain.pipeline.planet_forcing import source_xy
from map_maker.terrain.pipeline.planet_ranges import (
    COMPOSITE_MAIN_SHARE,
    COMPOSITE_MIN_WIDTH_M,
    RESOLVED_SPACINGS,
    RangeLine,
    resolve_ranges,
    vertex_kinds,
)
from map_maker.terrain.pipeline.world import WorldMap

type _F64 = NDArray[np.float64]

CAP_STEPS = 12  # points on each rounded end of a drawn foot


@dataclass(frozen=True)
class RangeShape:
    """A range as the build shapes it, on the source map, unwrapped from its first point
    as the drawn line is stored.

    ``crest`` is the wandered crest line through the drawn points; ``foot`` the outline
    (one or more rings) of the land within half the width of it, with rounded ends.
    """

    crest: tuple[Point2D, ...]
    foot: tuple[tuple[Point2D, ...], ...]


@dataclass(frozen=True)
class RangeLines:
    """A recipe's ranges as the world accepts them, in recipe order.

    Each line's ``crest`` is the wandered crest the build shapes (ADR-0185, revision
    2026-11-26), as points on the unit sphere through the drawn points; ``shapes`` holds
    the same crest and the range's foot on the source map, for an editor to draw.
    """

    lines: tuple[RangeLine, ...]
    radius_m: float
    shapes: tuple[RangeShape, ...]

    @classmethod
    def none(cls, world: WorldMap) -> RangeLines:
        """No ranges: what a recipe without them has."""
        return cls((), world.project.frame.radius_km * 1000, ())


def check_ranges(
    world: WorldMap,
    recipe: WorldGeologyRecipe,
    seed: int,
    cancellation: CancellationToken | None = None,
) -> RangeLines:
    """The recipe's ranges checked against ``world`` as a build checks them.

    Raises the build's refusal (``ValueError`` naming the range): a vertex at sea or a
    leg crossing the sea.
    """
    if not recipe.ranges:
        return RangeLines.none(world)
    frame = world.project.frame
    lines = resolve_ranges(world, recipe, seed, cancellation)
    return RangeLines(
        lines, frame.radius_km * 1000,
        tuple(
            range_shape(frame, line, drawn.vertices[0])
            for line, drawn in zip(lines, recipe.ranges, strict=True)
        ),
    )


def crest_kinds(crest_m: Sequence[float | None]) -> tuple[str, ...]:
    """Each point's kind as a build reports it ("end", "pass" or "summit"), from crest
    heights as drawn (None: the default)."""
    return vertex_kinds(filled_crests(crest_m))


def _on_map(frame: WorldFrame, xyz: _F64, anchor_x: float) -> tuple[Point2D, ...]:
    """Unit vectors along a line as source points, unwrapped from ``anchor_x``."""
    xs, ys = source_xy(frame, xyz)
    steps = np.diff(xs)
    steps -= np.round(steps / frame.width) * frame.width
    unwrapped = np.concatenate([xs[:1], xs[0] + np.cumsum(steps)])
    shift = round((anchor_x - float(unwrapped[0])) / frame.width) * frame.width
    return tuple((float(x) + shift, float(y)) for x, y in zip(unwrapped, ys, strict=True))


def _unit(v: _F64) -> _F64:
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def range_shape(frame: WorldFrame, line: RangeLine, first: Point2D) -> RangeShape:
    """``line``'s wandered crest and its foot on the source map, unwrapped from the drawn
    first point ``first``.

    The foot's sides lie half the width from the crest, across the line's direction
    (left is the side of the normal ``a x b`` seen from the first point, as the build
    measures it), with a half circle around each end. Where a side folds over itself
    inside a bend, the outline keeps everything it encloses.
    """
    crest = line.crest
    reach = line.foot_m / (frame.radius_km * 1000)
    # The left normal at each crest point, across its neighbours.
    ahead = np.concatenate([crest[1:], crest[-1:]])
    behind = np.concatenate([crest[:1], crest[:-1]])
    left = _unit(np.cross(behind, ahead))
    turns = np.linspace(0.0, np.pi, CAP_STEPS + 1)[1:-1, None]
    forward = _unit(cast(_F64, np.cross(left[-1], crest[-1])))
    backward = _unit(cast(_F64, np.cross(crest[0], left[0])))
    ring = np.vstack([
        np.cos(reach) * crest + np.sin(reach) * left,
        np.cos(reach) * crest[-1] + np.sin(reach) * (
            np.cos(turns) * left[-1] + np.sin(turns) * forward
        ),
        (np.cos(reach) * crest - np.sin(reach) * left)[::-1],
        np.cos(reach) * crest[0] + np.sin(reach) * (
            -np.cos(turns) * left[0] + np.sin(turns) * backward
        ),
    ])
    outline = shapely.make_valid(
        Polygon(_on_map(frame, _unit(ring), first[0])), method="structure",
        keep_collapsed=False,
    )
    parts = [g for g in getattr(outline, "geoms", (outline,)) if isinstance(g, Polygon)]
    return RangeShape(
        _on_map(frame, crest, first[0]),
        tuple(
            tuple((float(x), float(y)) for x, y in part.exterior.coords)
            for part in sorted(parts, key=lambda g: -g.area)
        ),
    )


@dataclass(frozen=True, slots=True)
class RangeLimit:
    """Why a build of the chosen size would carry a range, and the size that shapes it."""

    width_km: float
    needs_nodes: int

    @property
    def needs(self) -> str:
        """The size that shapes it, in words."""
        if self.needs_nodes > MAX_PLANET_NODES:
            return f"no build size shapes it ({node_words(MAX_PLANET_NODES)} nodes at most)"
        return f"needs {node_words(self.needs_nodes)} nodes"


@dataclass(frozen=True)
class RangeLimits:
    """The narrowest ranges a build size shapes, and each range's standing at that size.

    ``ranges`` maps each range's ID to its limit, None when the size shapes it.
    """

    nodes: int
    spacing_km: float  # between mesh points
    single_km: float  # a single ridge at least this wide is shaped
    composite_km: float  # a composite range (at least 300 km wide) at least this wide
    ranges: Mapping[str, RangeLimit | None]


def range_limits(lines: RangeLines, nodes: int) -> RangeLimits:
    """What a build of ``nodes`` nodes would shape of ``lines``."""
    if not 0 < nodes <= MAX_PLANET_NODES:
        raise ValueError(f"A build has 1-{MAX_PLANET_NODES:,} nodes.")
    spacing_km = math.sqrt(4 * math.pi * (lines.radius_m / 1e3) ** 2 / nodes)
    least_half_km = RESOLVED_SPACINGS * spacing_km
    return RangeLimits(
        nodes,
        spacing_km,
        2 * least_half_km,
        max(least_half_km / COMPOSITE_MAIN_SHARE, COMPOSITE_MIN_WIDTH_M / 1e3),
        {
            line.id: None if line.main_half_m / 1e3 >= least_half_km
            else RangeLimit(line.width_m / 1e3, line.needs_nodes(lines.radius_m))
            for line in lines.lines
        },
    )
