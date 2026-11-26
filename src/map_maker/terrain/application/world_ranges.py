"""Drawn ranges for the editor (ADR-0185).

The editor checks a recipe's ranges against the world as a build does before any heavy
work, and works out, without building a mesh, which ranges a build of a given size
would carry instead of shaping, and the size that would shape them.
"""

import math
from collections.abc import Mapping
from dataclasses import dataclass

from map_maker.terrain.domain.planet import MAX_PLANET_NODES
from map_maker.terrain.domain.world_geology import WorldGeologyRecipe
from map_maker.terrain.pipeline.control import CancellationToken
from map_maker.terrain.pipeline.planet_ranges import (
    COMPOSITE_MAIN_SHARE,
    COMPOSITE_MIN_WIDTH_M,
    RESOLVED_SPACINGS,
    RangeLine,
    resolve_ranges,
)
from map_maker.terrain.pipeline.world import WorldMap


@dataclass(frozen=True)
class RangeLines:
    """A recipe's ranges as the world accepts them, in recipe order.

    Each line's ``crest`` is the wandered crest the build shapes (ADR-0185, revision
    2026-11-26), as points on the unit sphere through the drawn points: what an editor
    draws to show the range as the planet sees it.
    """

    lines: tuple[RangeLine, ...]
    radius_m: float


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
    radius_m = world.project.frame.radius_km * 1000
    if not recipe.ranges:
        return RangeLines((), radius_m)
    return RangeLines(resolve_ranges(world, recipe, seed, cancellation), radius_m)


@dataclass(frozen=True, slots=True)
class RangeLimit:
    """Why a build of the chosen size would carry a range, and the size that shapes it."""

    width_km: float
    needs_nodes: int

    @property
    def needs(self) -> str:
        """The size that shapes it, in words."""
        if self.needs_nodes > MAX_PLANET_NODES:
            return f"no build size shapes it ({MAX_PLANET_NODES:,} nodes at most)"
        return f"needs {self.needs_nodes:,} nodes"


@dataclass(frozen=True)
class RangeLimits:
    """The narrowest ranges a build size shapes, and each range's standing at that size.

    ``ranges`` maps each range's ID to its limit, None when the size shapes it.
    """

    nodes: int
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
        2 * least_half_km,
        max(least_half_km / COMPOSITE_MAIN_SHARE, COMPOSITE_MIN_WIDTH_M / 1e3),
        {
            line.id: None if line.main_half_m / 1e3 >= least_half_km
            else RangeLimit(line.width_m / 1e3, line.needs_nodes(lines.radius_m))
            for line in lines.lines
        },
    )
