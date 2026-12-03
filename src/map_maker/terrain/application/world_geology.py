"""Validate, inspect and save authored geology without mutating a world or build."""

from dataclasses import dataclass, replace
from pathlib import Path
from time import perf_counter

import numpy as np
from numpy.typing import NDArray
from shapely.geometry import Point

from map_maker.terrain.adapters.planet_render import FrameRaster, land_mask
from map_maker.terrain.adapters.world_geology import read_geology, world_fingerprint, write_geology
from map_maker.terrain.adapters.world_svg import parse_world_svg
from map_maker.terrain.domain.geometry import Point2D
from map_maker.terrain.domain.planet import (
    PLANET_FORCING_STAGE_ID,
    PLANET_MESH_STAGE_ID,
    PLANET_SEA_FLOOR_STAGE_ID,
)
from map_maker.terrain.domain.seeds import stage_seed, validate_master_seed
from map_maker.terrain.domain.world import WorldFrame
from map_maker.terrain.domain.world_geology import WorldGeologyRecipe
from map_maker.terrain.pipeline.control import CancellationToken, check_cancelled
from map_maker.terrain.pipeline.planet_forcing import coast_distance, land_on_mesh
from map_maker.terrain.pipeline.planet_mesh import build_mesh
from map_maker.terrain.pipeline.planet_poles import planet_world
from map_maker.terrain.pipeline.planet_sea_areas import sea_areas, sea_regions_on_mesh
from map_maker.terrain.pipeline.planet_sea_floor import SeaTarget, authored_ocean_floor
from map_maker.terrain.pipeline.world import WorldMap, prepare_world_map
from map_maker.terrain.pipeline.world_geology import (
    OCEAN_DEFAULT_ID,
    GeologyCoverage,
    SeaRegion,
    resolve_geology,
    resolve_seas,
)

# The sea-floor preview's mesh and map width: answers in a few seconds on the
# development machine (docs/world-geology.md, "Seas").
SEA_PREVIEW_NODES = 200_000
SEA_PREVIEW_WIDTH = 1024


@dataclass(frozen=True, slots=True)
class GeologyFile:
    coverage: GeologyCoverage
    path: Path
    sha256: str


def open_geology(
    path: Path,
    world: WorldMap | None = None,
    cancellation: CancellationToken | None = None,
) -> GeologyFile:
    recipe, digest = read_geology(path)
    check_cancelled(cancellation)
    if world is None:
        world = prepare_world_map(recipe.world)
    return GeologyFile(resolve_for_world(recipe, world, cancellation), path, digest)


def resolve_for_world(
    recipe: WorldGeologyRecipe, world: WorldMap, cancellation: CancellationToken | None = None,
) -> GeologyCoverage:
    """Resolve a recipe on the prepared world it was made for."""
    if world_fingerprint(world.project) != world_fingerprint(recipe.world):
        raise ValueError(
            "Recipe uses a different world source, frame or ownership; open its world."
        )
    return resolve_geology(world, replace(recipe, world=world.project), cancellation)


def sea_coverage(
    world: WorldMap, recipe: WorldGeologyRecipe, cancellation: CancellationToken | None = None,
) -> tuple[SeaRegion, ...]:
    """The water each province's sea part governs after priority, the ocean default last.

    Raises the build's refusals (a sea part over no water or too little of it, equal
    priorities sharing water). Without sea parts the ocean default governs all water
    and nothing is resolved: the result is empty.
    """
    if not any(p.sea is not None for p in recipe.provinces):
        return ()
    return resolve_seas(world, recipe, cancellation)


def sea_part_at(
    regions: tuple[SeaRegion, ...], frame: WorldFrame, point: Point2D
) -> SeaRegion | None:
    """The sea part whose resolved water holds ``point``; None: the ocean default's water."""
    x0 = frame.bounds[0]
    position = Point(x0 + (point[0] - x0) % frame.width, point[1])
    return next(
        (r for r in regions if r.id != OCEAN_DEFAULT_ID and r.geometry.covers(position)), None
    )


def save_geology(
    coverage: GeologyCoverage,
    path: Path,
    expected_hash: str | None = None,
) -> GeologyFile:
    recipe = coverage.recipe
    if parse_world_svg(recipe.world.source.svg, recipe.world.source.name) != recipe.world.source:
        raise ValueError("Geology source snapshot and retained geometry disagree; import again.")
    verified = resolve_geology(prepare_world_map(recipe.world), recipe)
    return GeologyFile(verified, path, write_geology(recipe, path, expected_hash))


@dataclass(frozen=True, slots=True)
class SeaFloorPreview:
    """The sea floor alone on a coarse mesh: no erosion, rivers or climate.

    ``depth_m`` is a world-frame raster (rows x columns, north row first) of metres
    below sea level, NaN on land. Without rivers there are no delta shelves. ``targets``
    are the authored areas' floor targets against the measured medians on this mesh.
    """

    recipe: WorldGeologyRecipe
    seed: int
    nodes: int
    depth_m: NDArray[np.float64]
    targets: tuple[SeaTarget, ...]
    seconds: float


def preview_sea_floor(
    world: WorldMap,
    recipe: WorldGeologyRecipe,
    seed: int,
    *,
    nodes: int = SEA_PREVIEW_NODES,
    width: int = SEA_PREVIEW_WIDTH,
    cancellation: CancellationToken | None = None,
) -> SeaFloorPreview:
    """Run only the planet's sea-floor stage for ``recipe`` on a ``nodes``-node mesh.

    The world, mesh, coast and plates are those a planet with master ``seed`` and this
    mesh size sees; the sea parts are resolved and refused as a build does.
    """
    started = perf_counter()
    validate_master_seed(seed)
    if recipe.world != world.project:
        raise ValueError("Geology recipe belongs to a different world source, frame or ownership.")
    check_cancelled(cancellation)
    planet = planet_world(world, seed)
    regions = resolve_seas(planet, recipe, cancellation)
    frame = planet.project.frame
    mesh = build_mesh(nodes, frame.radius_km * 1000, stage_seed(seed, PLANET_MESH_STAGE_ID))
    check_cancelled(cancellation)
    land = land_on_mesh(planet, mesh)
    if not land.any() or land.all():
        raise ValueError("The world needs both land and water for a sea floor.")
    coast = coast_distance(mesh, land)
    check_cancelled(cancellation)
    seas = (
        None if all(r.profile.automatic for r in regions)
        else sea_areas(mesh, sea_regions_on_mesh(frame, regions, mesh, land), regions)
    )
    check_cancelled(cancellation)
    floor, targets = authored_ocean_floor(
        mesh, coast, ~land, stage_seed(seed, PLANET_FORCING_STAGE_ID),
        stage_seed(seed, PLANET_SEA_FLOOR_STAGE_ID), seas=seas,
    )
    check_cancelled(cancellation)
    raster = FrameRaster.build(mesh, frame, width)
    depth = np.maximum(-raster.interpolate(mesh, floor), 0.0)
    depth[land_mask(planet, raster)] = np.nan
    return SeaFloorPreview(recipe, seed, nodes, depth, targets, perf_counter() - started)
