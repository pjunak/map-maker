"""Drawn rivers for the editor and the build report (ADR-0183).

The editor checks a recipe's rivers against the world as a build does before any
heavy work, and estimates, without building a mesh, which rivers a build of a given
size would not enforce and why. The report lines are what a build recorded.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from math import pi, sqrt
from typing import cast

import numpy as np
from numpy.typing import NDArray

from map_maker.terrain.domain.planet import MAX_PLANET_NODES
from map_maker.terrain.domain.world_geology import WorldGeologyRecipe
from map_maker.terrain.pipeline.control import CancellationToken
from map_maker.terrain.pipeline.planet_courses import (
    COURSE_APART_SPACINGS,
    COURSE_EXCEPT_SPACINGS,
    DrawnCourse,
    course_limits,
    line_coast_m,
    node_words,
    resolve_courses,
)
from map_maker.terrain.pipeline.world import WorldMap


@dataclass(frozen=True)
class RiverCourses:
    """A recipe's rivers as the world accepts them, ready to measure against build sizes.

    ``ends_on`` maps each river's ID to the river it ends on, or None for the sea.
    """

    ends_on: Mapping[str, str | None]
    drawn: tuple[DrawnCourse, ...]
    coast_m: tuple[NDArray[np.float64], ...]
    radius_m: float

    @classmethod
    def none(cls, world: WorldMap) -> RiverCourses:
        """No rivers: what a recipe without them has."""
        return cls({}, (), (), world.project.frame.radius_km * 1000)


def check_rivers(
    world: WorldMap,
    recipe: WorldGeologyRecipe,
    cancellation: CancellationToken | None = None,
) -> RiverCourses:
    """The recipe's rivers checked against ``world`` as a build checks them.

    Raises the build's refusal (``ValueError`` naming the river): a source at sea, a
    course crossing the sea, a mouth reaching neither the sea nor another river,
    crossings and loops.
    """
    if not recipe.rivers:
        return RiverCourses.none(world)
    drawn = resolve_courses(world, recipe, cancellation)
    return RiverCourses(
        {c.id: None if c.outlet < 0 else drawn[c.outlet].id for c in drawn},
        drawn,
        tuple(line_coast_m(world, drawn)),
        world.project.frame.radius_km * 1000,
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

    ``rivers`` maps each river's ID to its limit, None when the size enforces it.
    These are estimates from the drawn lines: the build measures them on its mesh,
    which can differ a little near the coast.
    """

    nodes: int
    spacing_km: float
    apart_km: float  # courses must lie at least this far apart and be this long
    except_km: float  # except this close to a confluence or the coast
    rivers: Mapping[str, RiverLimit | None]


def river_limits(courses: RiverCourses, nodes: int) -> RiverLimits:
    """What a build of ``nodes`` nodes would enforce of ``courses``."""
    if not 0 < nodes <= MAX_PLANET_NODES:
        raise ValueError(f"A build has 1-{MAX_PLANET_NODES:,} nodes.")
    spacing_m = sqrt(4 * pi * courses.radius_m**2 / nodes)
    limits = (
        course_limits(courses.drawn, courses.coast_m, spacing_m, courses.radius_m)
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
    )


@dataclass(frozen=True, slots=True)
class RiverReportLine:
    """One drawn river in a build's report: the line printed, and a warning if any."""

    name: str
    message: str
    warning: str | None


def river_warning(river: Mapping[str, object]) -> str:
    """The build's warning for a drawn river it did not honour (ADR-0183)."""
    return f"WARNING: drawn river {river['name']} is not honoured: {river['not_honoured_because']}."


def river_report(metrics: Mapping[str, object]) -> tuple[RiverReportLine, ...]:
    """The drawn rivers' report lines a build recorded in its metrics; () without rivers."""
    structures = metrics.get("structures")
    if not isinstance(structures, dict):
        return ()
    rivers = cast(dict[str, object], structures).get("rivers")
    if not isinstance(rivers, list):
        return ()
    lines: list[RiverReportLine] = []
    for river in cast(list[object], rivers):
        if not isinstance(river, dict):
            raise ValueError("A build's river report entry must be an object.")
        entry = cast(dict[str, object], river)
        lines.append(RiverReportLine(
            str(entry["name"]), str(entry["message"]),
            None if entry["honoured"] else river_warning(entry),
        ))
    return tuple(lines)
