"""Drawn lakes for the editor (ADR-0184).

The editor checks a recipe's lakes against the world as a build does before any heavy
work, and estimates, without building a mesh, which lakes a build of a given size
would skip and the size that would hold them.
"""

import math
from collections.abc import Mapping
from dataclasses import dataclass

from map_maker.terrain.domain.planet import MAX_PLANET_NODES
from map_maker.terrain.domain.world_geology import WorldGeologyRecipe
from map_maker.terrain.pipeline.control import CancellationToken
from map_maker.terrain.pipeline.planet_drawn_lakes import (
    MIN_LAKE_NODES,
    LakeShape,
    node_words,
    resolve_lakes,
)
from map_maker.terrain.pipeline.world import WorldMap


@dataclass(frozen=True)
class LakeOutlines:
    """A recipe's lakes as the world accepts them, in recipe order, with their areas."""

    shapes: tuple[LakeShape, ...]
    radius_m: float


def check_lakes(
    world: WorldMap,
    recipe: WorldGeologyRecipe,
    cancellation: CancellationToken | None = None,
) -> LakeOutlines:
    """The recipe's lakes checked against ``world`` as a build checks them.

    Raises the build's refusal (``ValueError`` naming the lake): an outline that
    crosses itself or leaves the land, and lakes that overlap.
    """
    radius_m = world.project.frame.radius_km * 1000
    if not recipe.lakes:
        return LakeOutlines((), radius_m)
    return LakeOutlines(resolve_lakes(world, recipe, cancellation), radius_m)


@dataclass(frozen=True, slots=True)
class LakeLimit:
    """Why a build of the chosen size would skip a lake, and the size that would hold it."""

    area_km2: float
    needs_nodes: int

    @property
    def needs(self) -> str:
        """The size that holds it, in words."""
        if self.needs_nodes > MAX_PLANET_NODES:
            return f"no build size holds it ({node_words(MAX_PLANET_NODES)} nodes at most)"
        return f"needs {node_words(self.needs_nodes)} nodes"


@dataclass(frozen=True)
class LakeLimits:
    """The smallest lake a build size holds, and each lake's standing at that size.

    ``lakes`` maps each lake's ID to its limit, None when the size holds it. These
    are estimates from the outline's area: a build counts the nodes inside on its
    mesh, which can differ by a node or two.
    """

    nodes: int
    least_km2: float  # a lake needs about this much area: MIN_LAKE_NODES mesh nodes
    lakes: Mapping[str, LakeLimit | None]


def lake_limits(outlines: LakeOutlines, nodes: int) -> LakeLimits:
    """What a build of ``nodes`` nodes would hold of ``outlines``."""
    if not 0 < nodes <= MAX_PLANET_NODES:
        raise ValueError(f"A build has 1-{MAX_PLANET_NODES:,} nodes.")
    least = MIN_LAKE_NODES * 4 * math.pi * (outlines.radius_m / 1e3) ** 2 / nodes
    return LakeLimits(
        nodes,
        least,
        {
            s.id: None if s.area_km2 >= least
            else LakeLimit(s.area_km2, s.needs_nodes(outlines.radius_m))
            for s in outlines.shapes
        },
    )
