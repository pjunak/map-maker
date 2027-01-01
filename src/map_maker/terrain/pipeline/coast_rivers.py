# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""The rivers behind a proposed coast's inlets, as drawn rivers for the next build (ADR-0192).

A build on the new coast runs plates, uplift and erosion again, and by itself leaves a
quarter of the inlets without a river of half the size that made them. Held as drawn
rivers (ADR-0183), the finished planet's own main stems keep ending in their inlets.
"""

from collections.abc import Sequence

import numpy as np
import shapely
from scipy.spatial import KDTree
from shapely.geometry import Polygon
from shapely.ops import unary_union

from map_maker.terrain.domain.world_structures import MAX_RIVER_VERTICES, DrawnRiver
from map_maker.terrain.pipeline.coast_step import MIN_RIVER_M2, CoastInput
from map_maker.terrain.pipeline.control import CancellationToken, check_cancelled
from map_maker.terrain.pipeline.planet_courses import (
    CHECK_STEP_M,
    COURSE_APART_SPACINGS,
    COURSE_EXCEPT_SPACINGS,
    densify,
    vertex_units,
)
from map_maker.terrain.pipeline.planet_forcing import source_xy
from map_maker.terrain.pipeline.planet_mesh import F64, I64, B
from map_maker.terrain.pipeline.planet_sea_features import mesh_components
from map_maker.terrain.pipeline.world import WorldMap

STEM_SHARE = 0.1  # a stem is held from where it drains this share of what it does at its inlet
LEAST_NODES = int(COURSE_APART_SPACINGS) + 1  # on land: shorter courses are not held on the mesh


def inlet_mouths(data: CoastInput, land: B) -> I64:
    """For each inlet, the node where its largest river enters it, largest first."""
    receiver = np.maximum(data.receiver, 0)
    cut = data.land & ~land
    mouths = np.flatnonzero(
        land & data.land & (data.receiver >= 0) & cut[receiver] & (data.drainage_m2 >= MIN_RIVER_M2)
    )
    mouths = mouths[np.argsort(-data.drainage_m2[mouths], kind="stable")]
    inlet = mesh_components(data.mesh, cut)[receiver[mouths]]
    return np.asarray(mouths[np.sort(np.unique(inlet, return_index=True)[1])], dtype=np.int64)


def main_stems(data: CoastInput, land: B, drawn: Sequence[F64], most: int) -> list[I64]:
    """The main stem of each inlet's largest river: nodes from its source to its inlet.

    The last node is the inlet's. Inland a stem stops short of a larger one, and everywhere
    of the ``drawn`` lines (unit vectors), by the distance at which a mesh still tells two
    courses apart; one left too short to be held is skipped.
    """
    mesh, area = data.mesh, data.drainage_m2
    receiver = np.maximum(data.receiver, 0)
    donors = np.flatnonzero(
        land & data.land & (data.receiver >= 0) & land[receiver] & (area >= MIN_RIVER_M2)
    )
    donors = donors[np.argsort(area[donors], kind="stable")]
    above = np.full(mesh.size, -1, dtype=np.int64)
    above[receiver[donors]] = donors  # the largest donor is written last
    near = COURSE_APART_SPACINGS * mesh.spacing_m / mesh.radius_m
    inland = data.coast_km * 1e3 > COURSE_EXCEPT_SPACINGS * mesh.spacing_m
    authored = KDTree(np.concatenate(drawn)) if drawn else None
    stems: list[I64] = []
    for mouth in inlet_mouths(data, land):
        if len(stems) >= most:
            break
        nodes = [int(mouth)]
        least = max(MIN_RIVER_M2, STEM_SHARE * float(area[mouth]))
        while (up := int(above[nodes[-1]])) >= 0 and area[up] >= least:
            nodes.append(up)
        path = np.array(nodes, dtype=np.int64)
        close = np.zeros(len(path), dtype=bool)
        if authored is not None:
            close |= authored.query(mesh.xyz[path])[0] < near
        if stems:
            taken = KDTree(mesh.xyz[np.concatenate(stems)])
            close |= inland[path] & (taken.query(mesh.xyz[path])[0] < near)
        if close.any():
            path = path[: int(np.argmax(close))]
        if len(path) >= LEAST_NODES:
            stems.append(np.append(path[::-1], receiver[mouth]))
    return stems


def inlet_rivers(
    data: CoastInput,
    world: WorldMap,
    land: B,
    drawn: Sequence[DrawnRiver],
    most: int,
    token: CancellationToken | None = None,
) -> tuple[DrawnRiver, ...]:
    """Drawn rivers that hold the finished planet's rivers in the inlets of ``land``.

    ``world`` is the new coast as the planet sees it. A stem starts below any water of the
    drawing that its line crosses between two nodes, since a river runs on land to its mouth.
    ``drawn`` are the recipe's own rivers, which keep their place, names and identifiers.
    """
    mesh, frame = data.mesh, world.project.frame
    step = CHECK_STEP_M / mesh.radius_m
    shores = unary_union(
        [Polygon(c.exterior, c.holes) for view in world.land for c in view.components]
    )
    shapely.prepare(shores)
    authored = [densify(vertex_units(frame, r.vertices), step) for r in drawn]
    used = {r.id for r in drawn} | {r.name.casefold() for r in drawn}
    rivers: list[DrawnRiver] = []
    number = 0
    for stem in main_stems(data, land, authored, most):
        check_cancelled(token)
        x, y = source_xy(frame, mesh.xyz[stem[-MAX_RIVER_VERTICES:]])
        x = np.unwrap(x, period=frame.width)
        points = list(zip(x.tolist(), y.tolist(), strict=True))
        units = vertex_units(frame, points)
        # The same points along each leg as the build checks.
        legs = [densify(units[i : i + 2], step)[:-1] for i in range(len(units) - 1)]
        dry = [
            bool(np.all(shapely.contains_xy(shores, *source_xy(frame, leg)))) for leg in legs[:-1]
        ]
        first = max((i + 1 for i, on_land in enumerate(dry) if not on_land), default=0)
        points = points[first:]
        if len(points) <= LEAST_NODES:
            continue
        turns = np.floor((points[0][0] - frame.bounds[0]) / frame.width) * frame.width
        number += 1
        # Recipes are stored in the order of their identifiers: the largest first.
        while f"river-inlet-{number:03d}" in used or f"inlet river {number}" in used:
            number += 1
        rivers.append(
            DrawnRiver(
                f"river-inlet-{number:03d}",
                f"Inlet river {number}",
                tuple((px - float(turns), py) for px, py in points),
            )
        )
    return tuple(rivers)
