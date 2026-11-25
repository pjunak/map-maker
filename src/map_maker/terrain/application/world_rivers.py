"""Drawn rivers for the editor (ADR-0183), with the drawn lakes they end in or cross.

The editor checks a recipe's lakes and rivers against the world as a build does before
any heavy work, and estimates, without building a mesh, which rivers a build of a
given size would not enforce and why, and which lakes it would skip (ADR-0184). A
build's report lines are in ``structure_report``.
"""

from collections.abc import Mapping
from dataclasses import dataclass, replace
from math import pi, sqrt

import numpy as np
from numpy.typing import NDArray

from map_maker.terrain.application.world_lakes import (
    LakeLimits,
    LakeOutlines,
    check_lakes,
    lake_limits,
)
from map_maker.terrain.domain.planet import MAX_PLANET_NODES
from map_maker.terrain.domain.world_geology import WorldGeologyRecipe
from map_maker.terrain.pipeline.control import CancellationToken
from map_maker.terrain.pipeline.planet_courses import (
    COURSE_APART_SPACINGS,
    COURSE_EXCEPT_SPACINGS,
    DrawnCourse,
    course_limits,
    lake_not_built,
    line_coast_m,
    resolve_courses,
)
from map_maker.terrain.pipeline.planet_drawn_lakes import node_words
from map_maker.terrain.pipeline.world import WorldMap


@dataclass(frozen=True)
class RiverCourses:
    """A recipe's rivers and lakes as the world accepts them, ready to measure against
    build sizes.

    ``ends_on`` maps each river's ID to the river it ends on, or None for the sea or a
    lake; ``ends_in`` to the ID of the drawn lake it ends in, or None; ``through`` to
    the IDs of the drawn lakes it runs through.
    """

    ends_on: Mapping[str, str | None]
    drawn: tuple[DrawnCourse, ...]
    coast_m: tuple[NDArray[np.float64], ...]
    radius_m: float
    lakes: LakeOutlines
    ends_in: Mapping[str, str | None]
    through: Mapping[str, tuple[str, ...]]

    @classmethod
    def none(cls, world: WorldMap) -> RiverCourses:
        """No rivers and no lakes: what a recipe without them has."""
        radius_m = world.project.frame.radius_km * 1000
        return cls({}, (), (), radius_m, LakeOutlines((), radius_m), {}, {})


def check_rivers(
    world: WorldMap,
    recipe: WorldGeologyRecipe,
    cancellation: CancellationToken | None = None,
) -> RiverCourses:
    """The recipe's lakes, then its rivers, checked against ``world`` as a build checks
    them.

    Raises the build's refusal (``ValueError`` naming the lake or river): a lake off
    the land, crossing itself or overlapping another; a source at sea, a course
    crossing the sea, a mouth reaching neither the sea, a drawn lake nor another river,
    a lake entered or left more than once, crossings and loops.
    """
    lakes = check_lakes(world, recipe, cancellation)
    if not recipe.rivers:
        return replace(RiverCourses.none(world), lakes=lakes)
    drawn = resolve_courses(world, recipe, cancellation)
    ids = [lake.id for lake in recipe.lakes]
    return RiverCourses(
        {c.id: None if c.outlet < 0 else drawn[c.outlet].id for c in drawn},
        drawn,
        tuple(line_coast_m(world, drawn)),
        lakes.radius_m,
        lakes,
        {c.id: None if c.lake < 0 else ids[c.lake] for c in drawn},
        {c.id: tuple(ids[k] for k in c.crosses) for c in drawn},
    )


@dataclass(frozen=True, slots=True)
class RiverLimit:
    """Why a build of the chosen size would not enforce a river, and the size that would."""

    reason: str
    needs_nodes: int

    @property
    def needs(self) -> str:
        """The size that enforces it, in words."""
        if self.needs_nodes > MAX_PLANET_NODES:
            return f"no build size enforces it ({node_words(MAX_PLANET_NODES)} nodes at most)"
        return f"needs {node_words(self.needs_nodes)} nodes"


@dataclass(frozen=True)
class RiverLimits:
    """The spacing limits of drawn rivers at a build size, and each river's standing.

    ``rivers`` maps each river's ID to its limit, None when the size enforces it; a
    river ending in a lake the size skips is not enforced. These are estimates from the
    drawn lines: the build measures them on its mesh, which can differ a little near
    the coast. ``lakes`` gives the drawn lakes' standing at the same size.
    """

    nodes: int
    spacing_km: float
    apart_km: float  # courses must lie at least this far apart and be this long
    except_km: float  # except this close to a confluence or the coast
    rivers: Mapping[str, RiverLimit | None]
    lakes: LakeLimits


def river_limits(courses: RiverCourses, nodes: int) -> RiverLimits:
    """What a build of ``nodes`` nodes would enforce of ``courses`` and hold of their lakes."""
    if not 0 < nodes <= MAX_PLANET_NODES:
        raise ValueError(f"A build has 1-{MAX_PLANET_NODES:,} nodes.")
    spacing_m = sqrt(4 * pi * courses.radius_m**2 / nodes)
    lakes = lake_limits(courses.lakes, nodes)
    # A river ending in a lake the size skips is not enforced, as the build says it;
    # the lake's index is its place in the recipe.
    missing = {
        k: lake_not_built(shape.name, limit.needs_nodes)
        for k, shape in enumerate(courses.lakes.shapes)
        if (limit := lakes.lakes[shape.id]) is not None
    }
    limits = (
        course_limits(
            courses.drawn, courses.coast_m, spacing_m, courses.radius_m,
            lakes_missing=missing or None,
        )
        if courses.drawn else ()
    )
    return RiverLimits(
        nodes,
        spacing_m / 1e3,
        COURSE_APART_SPACINGS * spacing_m / 1e3,
        COURSE_EXCEPT_SPACINGS * spacing_m / 1e3,
        {
            c.id: None if limit is None else RiverLimit(limit.reason, limit.needs_nodes)
            for c, limit in zip(courses.drawn, limits, strict=True)
        },
        lakes,
    )
