# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Level parents: a coarser regional level presented as the parent of finer detail.

Level-n tiles are enriched like level-1 tiles, but their parent is a patch mesh
at level n-1 spacing (ADR-0088). The patch carries:
- the blended level n-1 relief, with the valley courses that level's mesh
  resolves (``ReliefWarp``);
- planet forcing sampled smoothly onto the patch, as level 1 takes it, and
  climate and young landforms sampled onto it, with temperatures lapse-corrected
  to the patch relief;
- the planet's lakes and sediment basins, which every level refines itself;
- drainage routed on the patch, with planet rivers entering across its rim.

A patch depends only on the build, the cached coarser tiles and its own
location, so it can be rebuilt whenever it is needed.
"""

from __future__ import annotations

from dataclasses import replace
from functools import partial

import numpy as np
from numpy.typing import NDArray

from map_maker.terrain.pipeline.planet_coast import coastline, level_finest_m
from map_maker.terrain.pipeline.planet_evolution import route
from map_maker.terrain.pipeline.planet_kernels import accumulate
from map_maker.terrain.pipeline.planet_patch import world_patch
from map_maker.terrain.pipeline.planet_regional import (
    MIN_RUNOFF_WEIGHT,
    RegionalParent,
    entry_walls,
    parent_inflows,
)
from map_maker.terrain.pipeline.planet_tiles import ReliefWarp, TileGrid, TileSurface, blend

type F64 = NDArray[np.float64]

# A patch reaches this much beyond the area it serves, so that drainage near its
# rim is not cut off by the patch boundary.
LEVEL_PARENT_MARGIN = 1.25


def level_parent_radius(planet: RegionalParent, radius_m: float, spacing_km: float) -> float:
    """How far the level parent serving ``radius_m`` about its centre reaches.

    A planet river enters a patch at the patch node nearest its first planet
    node inside, up to the longest planet step (and a patch spacing) in from the
    rim. The patch reaches far enough for that node to lie outside the area
    served, so every inherited river crosses into that area instead of starting
    inside it. Small deep windows need this: 25 % of a 25 km local window is
    less than one 12 km step of a 3.2M-node planet.
    """
    step_m = float(planet.mesh.length_m.max())
    return max(LEVEL_PARENT_MARGIN * radius_m, radius_m + step_m + 2 * spacing_km * 1e3)


def level_parent(
    planet: RegionalParent,
    grid: TileGrid,
    tiles: dict[int, TileSurface],
    centre: tuple[float, float],
    radius_m: float,
    spacing_km: float,
    relief: ReliefWarp,
) -> RegionalParent:
    """A parent for detail within ``radius_m`` of ``centre``, built from coarser tiles.

    ``relief`` is where the coarser tiles' blend is sampled
    (``ReliefWarp.for_parent``). The patch holds the world-fixed nodes of the
    coarser level, so overlapping parents give tiles the same targets.
    """
    region = world_patch(
        centre[0], centre[1], level_parent_radius(planet, radius_m, spacing_km) / 1e3,
        spacing_km, planet.mesh.radius_m, planet.settings.seed,
    )
    mesh = region.mesh
    xyz = mesh.xyz
    land = coastline(planet.world).contains(
        xyz, level_finest_m(region.spacing_m), planet.settings.seed
    )
    surface = blend(grid, tiles, relief(xyz, planet.mesh.radius_m))
    relief_m = np.where(land, np.maximum(surface, 1.0), 0.0)

    def sample(values: F64 | None) -> F64 | None:
        return None if values is None else planet.sample(xyz, values)

    # The patch holds the coarser relief where the warps carry its nodes, so it
    # takes the planet's forcing there too, as its plain, channels, lakes and
    # basins are (``planet_points``). Fields that seed the finer level's relief
    # come smoothly from the planet, as level 1 takes them (``enrich``):
    # triangle-linear ones carried the planet's triangles down every level as
    # straight creases.
    planet_points = partial(relief.planet_points, radius_m=planet.mesh.radius_m)
    smoothly = planet.smooth_sampler(planet_points(xyz))
    runoff = (
        None if planet.runoff_weight is None
        else np.maximum(smoothly(planet.runoff_weight), MIN_RUNOFF_WEIGHT)
    )
    erodibility = smoothly(planet.erodibility)
    # Planet rivers enter as inflows; the boundary lets no water out where they
    # do, rivers the patch resolves (its spacing squared, 24 times, as tiles'
    # process areas are). They cross the rim where the coarser relief carries
    # them, which the warps have moved off their planet links.
    walls = entry_walls(planet, region, 24 * region.spacing_m**2, planet_points)
    outlet = ~land | (region.boundary & ~walls)
    # The patch routes drainage weighted by runoff, its own nodes and the planet's
    # rivers alike, and keeps the unweighted drainage beside it, as the planet.
    flow = route(mesh, relief_m, outlet, runoff, parent_inflows(planet, region, planet_points))
    inflow = parent_inflows(planet, region, planet_points, planet.area_m2)
    drainage = accumulate(
        flow.order, flow.receiver, outlet, np.where(outlet, 0.0, mesh.area_m2 + inflow)
    )
    # Maps draw rivers by the present climate's runoff, routed the same way.
    present = None
    present_m2 = None
    if planet.present_weight is not None:
        present = np.maximum(smoothly(planet.present_weight), 0.0)
        entering = parent_inflows(planet, region, planet_points, planet.present_area_m2())
        present_m2 = accumulate(
            flow.order, flow.receiver, outlet,
            np.where(outlet, 0.0, mesh.area_m2 * present + entering),
        )
    # A parent's temperatures hold at its own surface, so the planet's are
    # lapse-corrected to the coarser tiles' relief. Sampled unchanged, they made a
    # province 6.5 C too warm on level-1 mountains 1 km above the planet surface.
    temperatures = planet.temperatures_at(xyz, relief_m)
    patch = RegionalParent(
        world=planet.world,
        settings=planet.settings,
        mesh=mesh,
        land=land,
        surface_m=relief_m,
        steady_uplift=np.maximum(smoothly(planet.steady_uplift), 0.0),
        pulse_uplift=np.maximum(smoothly(planet.pulse_uplift), 0.0),
        erodibility=erodibility,
        runoff_weight=runoff,
        receiver=flow.receiver,
        area_m2=drainage,
        runoff_m2=flow.area_m2,
        temperature_c=None if temperatures is None else temperatures[0],
        precipitation_mm=sample(planet.precipitation_mm),
        warm_season_c=None if temperatures is None else temperatures[1],
        coast_m=sample(planet.coast_m),
        sea_floor_m=sample(planet.sea_floor_m),
        # Basins stay on the planet mesh, like lakes, so every level refines the
        # same margins instead of the coarser level's sampled contour.
        basin_depth_m=planet.basin_depth_m,
        volcanic_m=sample(planet.volcanic_m),
        volcanoes=planet.volcanoes,
        precip_warm_mm=sample(planet.precip_warm_mm),
        lake=planet.lake,
        lake_level_m=planet.lake_level_m,
        lake_endorheic=planet.lake_endorheic,
        flood_basalt=sample(planet.flood_basalt),
        wind_east=sample(planet.wind_east),
        wind_north=sample(planet.wind_north),
        wonder_m=sample(planet.wonder_m),
        wonders=planet.wonders,
        crater_floor_m=sample(planet.crater_floor_m),
        planet_mesh=planet.mesh if planet.planet_mesh is None else planet.planet_mesh,
        ice=planet.ice,
        ice_margin=planet.ice_margin_m,
        plain_m=planet.surface_m - planet.young_m() if planet.plain_m is None else planet.plain_m,
        river_receiver=np.where(planet.land, planet.receiver, -1),
        river_area_m2=planet.runoff_area_m2(),
        planet_points=planet_points,
        small_lake_density=planet.small_lake_density,
        mean_runoff_mm=planet.mean_runoff_mm,
        present_weight=present,
        present_m2=present_m2,
        # Drawn rivers stay on the planet mesh, as its river links do; each level
        # traces them where its relief carries its nodes (``region_courses``).
        courses=planet.courses,
    )
    # Coarser tiles leave out volcanoes and wonders, which windows redraw sharply
    # from the planet's lists. The patch carries them as young relief on top of
    # that surface, as the planet does, so its lake levels match its surface.
    return replace(patch, surface_m=relief_m + patch.young_m())
