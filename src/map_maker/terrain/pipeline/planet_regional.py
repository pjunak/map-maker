# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Parent-conditioned regional enrichment of a planet on a fine local mesh (M6).

A circular region is regenerated with finer, physically eroded detail:

* **Mesh.** A jittered triangular lattice in a local azimuthal-equidistant plane,
  plus an even outer ring, mapped to the sphere. Planet kernels run unchanged.
* **Land** is the refined coast (ADR-0090) with detail down to twice the spacing.
* **Boundary.** Ring land nodes are fixed at the parent surface. Parent rivers
  that cross into the region enter as drainage-area sources.
* **Forcing.** Parent uplift, erodibility and runoff are interpolated, with finer
  rock texture and a smaller process area, so smaller valleys resolve. Sediment
  basins keep their plain, which erosion cannot lower below the parent's; their
  margins are refined down to the spacing.
* **Consistency.** An uplift correction makes the regional relief, smoothed over
  the parent spacing, match the parent surface smoothed alike (ADR-0108). It is
  fitted to the height each node's uplift builds above where it drains, starting
  from the steady state of the starting surface (ADR-0109). What the last run
  still misses is closed by moving ground over the width a correction is fitted
  on (ADR-0124).
"""

from collections.abc import Callable
from dataclasses import dataclass, replace
from functools import cached_property, partial
from math import log, sqrt

import numpy as np
from numpy.typing import NDArray
from scipy.interpolate import CloughTocher2DInterpolator
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import Delaunay, KDTree

from map_maker.terrain.domain.planet import PLANET_FORCING_STAGE_ID, PlanetSettings
from map_maker.terrain.domain.seeds import stage_seed
from map_maker.terrain.pipeline.control import CancellationToken, check_cancelled
from map_maker.terrain.pipeline.planet import PlanetResult
from map_maker.terrain.pipeline.planet_coast import (
    coastline,
    displace,
    level_finest_m,
    noise_octaves,
)
from map_maker.terrain.pipeline.planet_courses import Courses, course_sequences
from map_maker.terrain.pipeline.planet_evolution import (
    COURSE_STEP_M,
    FILL_EPS_M,
    LAND_FLOOR_M,
    CoursePaths,
    EvolutionRun,
    FlowState,
    course_exits,
    evolve,
    pulse_start,
    route,
)
from map_maker.terrain.pipeline.planet_forcing import Forcing
from map_maker.terrain.pipeline.planet_grid import cell_marks
from map_maker.terrain.pipeline.planet_ice import (
    IceSheets,
    ice_sheet_nodes,
    margin_distance,
    sample_ice,
)
from map_maker.terrain.pipeline.planet_kernels import (
    accumulate,
    downstream_order,
    downstream_sum,
    limit_slopes,
    priority_breach,
)
from map_maker.terrain.pipeline.planet_lakes import refined_lake_cover
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, land_smoother, sample_field
from map_maker.terrain.pipeline.planet_noise import fbm3
from map_maker.terrain.pipeline.planet_patch import (
    LATTICE_CELL,
    Region,
    forward_aeqd,
    inverse_aeqd,
)
from map_maker.terrain.pipeline.planet_small_lakes import small_lake_density
from map_maker.terrain.pipeline.planet_stitch import StitchRecord
from map_maker.terrain.pipeline.planet_volcanism import Volcanoes
from map_maker.terrain.pipeline.planet_wonders import Wonders
from map_maker.terrain.pipeline.world import WorldMap

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]
type B = NDArray[np.bool_]

FINE_TEXTURE = 0.5
BASIN_FULL_M = 200.0  # basin depth at which a node counts as fully depositional
# Basin margins are refined below the planet mesh spacing like lake shores
# (ADR-0092), with noise octaves from BASIN_TOP_SPACINGS planet spacings down to
# a level's finest scale. They wander further than shores: sediment runs up the
# valleys of a range front and spurs reach out into the plain, kilometres at the
# scale of the range's valleys. With BASIN_AMPLITUDE_SPACINGS at the top, every
# octave from one spacing down is as steep as the coast's, so fronts look alike
# at every level.
BASIN_MARGIN_STAGE = "planet.basin-margin"
BASIN_TOP_SPACINGS = 4.0
BASIN_AMPLITUDE_SPACINGS = 0.5
LAKE_CORE_COVER = 0.5  # parent lake cover above which regional ground is lake water
# Rock texture at every level: its wavelength follows the mesh spacing (40 km at
# 5 km). A fixed wavelength left fine tiles uniform, so water cut straight,
# parallel gullies down every slope instead of branching networks.
FINE_TEXTURE_SPACINGS = 8.0
MIN_RUNOFF_WEIGHT = 0.05
# Hillslopes steeper than about 35 degrees fail: landslides hold steep ranges'
# slopes near that threshold however fast they rise (Burbank et al. 1996,
# Montgomery and Brandon 2002). Stream power alone has no such limit: a local map
# of a 6 km range stood at a median 49 degrees, the Annapurna range at 34.
THRESHOLD_SLOPE = float(np.tan(np.radians(35.0)))
# Bankfull channel depth 0.27 Q^0.39 m for discharge Q in m^3/s (Moody and
# Troutman 2002), with Q from CHANNEL_RUNOFF_M_YR of runoff over the drainage area.
CHANNEL_DEPTH_COEFFICIENT = 0.27
CHANNEL_DEPTH_EXPONENT = 0.39
CHANNEL_RUNOFF_M_YR = 0.3
# Uplift calibration (ADR-0109). A correction is fitted over CALIBRATION_VALLEYS
# valley spacings, the square root of the process area, and never less than half
# the parent spacing: fitted finer, it chased divides that jump between valleys
# from one erosion run to the next. Ground standing less than CALIBRATION_RELIEF_M
# above where it drains barely answers its uplift, so the fit holds back there.
CALIBRATION_VALLEYS = 2.0
CALIBRATION_RELIEF_M = 50.0
CALIBRATION_STEP = 3.0  # largest change of the correction in one iteration (factor)
CORRECTION_RANGE = (0.02, 10.0)
# Uplift at a node lifts all ground upstream of it. Where the last prediction of
# the smoothed relief held to within TRUSTED_MISS of its change, the fit counts
# that lift along the drainage; from DISTRUSTED_MISS on, divides moved more than
# the drainage model knows, and the fit stays local.
TRUSTED_MISS = 0.2
DISTRUSTED_MISS = 0.7
COUPLING_PASSES = 2
# The first FULL_CALIBRATION_RUNS runs erode the whole history: the first
# correction is fitted to the starting surface's drainage and can stand
# kilometres off, and a network kept after one update kept what overlapping
# tiles' first corrections disagreed on. Each later run reruns the last
# RESUMED_SHARE of the history from the surface the run before had where its
# plateau pulse began, moved by what the new correction builds along that run's
# drainage, so it keeps the drainage network and settles only what the model
# missed (ADR-0115).
FULL_CALIBRATION_RUNS = 3
RESUMED_SHARE = 1 / 3
# The last run still misses its parent by what its drainage network made of the
# last correction, differently in each tile, so overlapping tiles and nested
# levels disagree by that miss. Ground where uplift built relief moves by it,
# over the width a correction is fitted on, in CLOSURE_PASSES passes; finer, the
# move erased the tile's own valleys for its parent's (ADR-0124).
CLOSURE_PASSES = 4


@dataclass(frozen=True)
class RegionalParent:
    """The parent fields that regional enrichment needs (in memory or from a build)."""

    world: WorldMap
    settings: PlanetSettings
    mesh: SphereMesh
    land: B
    surface_m: F64  # dry ground and lake surfaces on land; 0 at sea
    steady_uplift: F64
    pulse_uplift: F64
    erodibility: F64
    runoff_weight: F64 | None
    receiver: I64
    area_m2: F64
    temperature_c: F64 | None = None  # at surface_m without young landforms
    precipitation_mm: F64 | None = None
    warm_season_c: F64 | None = None
    coast_m: F64 | None = None
    sea_floor_m: F64 | None = None  # display bathymetry on water nodes; 0 on land
    basin_depth_m: F64 | None = None  # sediment-filled flexural basins, on the lake mesh
    volcanic_m: F64 | None = None  # edifice height the mesh carries from volcanoes
    volcanoes: Volcanoes | None = None
    precip_warm_mm: F64 | None = None  # warm-half-year precipitation rate
    lake: I64 | None = None  # lake id per node of the lake mesh, -1 if none
    lake_level_m: F64 | None = None  # surface per lake id
    lake_endorheic: B | None = None  # closed lake per lake id
    flood_basalt: F64 | None = None  # 0..1 trap cover
    wind_east: F64 | None = None  # annual mean surface wind (m/s)
    wind_north: F64 | None = None
    wonder_m: F64 | None = None  # height change the mesh carries from craters and chasms
    wonders: Wonders | None = None
    crater_floor_m: F64 | None = None  # crater floors levelled below their relief
    planet_mesh: SphereMesh | None = None  # the mesh lakes, basins and ice are on, if not `mesh`
    ice: IceSheets | None = None  # on the planet mesh
    ice_margin: F64 | None = None  # signed margin distance on the planet mesh; computed if None
    plain_m: F64 | None = None  # planet surface without young landforms, on the planet mesh
    # Every level cuts its channels along the planet's river links, at points of
    # its own relief carried into the planet's by ``planet_points``. A level
    # parent keeps the planet's links (receivers, -1 off land, and runoff-weighted
    # drainage on the planet mesh); all three are None for the planet itself.
    river_receiver: I64 | None = None
    river_area_m2: F64 | None = None
    planet_points: Callable[[F64], F64] | None = None
    # Lakes of 0.1-1 km² per km² below the planet mesh, on the planet mesh
    # (``planet_small_lakes``); every level samples it in place.
    small_lake_density: F64 | None = None
    # ``area_m2`` counts each node's own area once. This weights it by the
    # runoff where it fell (``runoff_area_m2``); None: worked out when needed.
    runoff_m2: F64 | None = None
    # The land's mean runoff in the planet's climate (mm/yr), None without a climate.
    mean_runoff_mm: float | None = None
    # That climate's runoff over its mean: the planet's present climate, which its
    # maps colour, where ``runoff_weight`` is the one it eroded under. Maps draw
    # rivers by the water it gathers (``present_area_m2``) times the mean.
    present_weight: F64 | None = None
    # Drainage weighted by ``present_weight``, as ``runoff_m2``; None: worked out
    # when needed.
    present_m2: F64 | None = None
    # The build's drawn rivers on the planet mesh (ADR-0183; ``planet_mesh`` for a
    # level parent); None without any. Every level holds them where they cross its
    # tiles (``region_courses``).
    courses: Courses | None = None
    # Stitched relief (ADR-0193): which patch of Earth lies where on the planet mesh.
    # Regional levels read the same ground finer (``stitched_region``).
    stitch: StitchRecord | None = None

    def runoff_area_m2(self) -> F64:
        """Drainage area weighted by the runoff where it fell (``runoff_weight``).

        Tiles erode by drainage that weights their own nodes by runoff, so the
        rivers they inherit come in weighted alike; windows draw rivers as wide
        as this discharge. The planet's is accumulated along its receivers from
        what each node adds to ``area_m2`` times its weight; unweighted without
        a climate.
        """
        if self.runoff_m2 is not None:
            return self.runoff_m2
        return self._accumulated_runoff_m2

    def present_area_m2(self) -> F64:
        """Drainage area weighted by the present climate's runoff (``present_weight``).

        Maps draw rivers by the water this gathers; tiles erode by
        ``runoff_area_m2``. Unweighted without a climate.
        """
        if self.present_m2 is not None:
            return self.present_m2
        return self._accumulated_present_m2

    @cached_property
    def _accumulated_runoff_m2(self) -> F64:
        return self._accumulated(self.runoff_weight)

    @cached_property
    def _accumulated_present_m2(self) -> F64:
        return self._accumulated(self.present_weight)

    def _accumulated(self, weight: F64 | None) -> F64:
        """What each node adds to ``area_m2`` times ``weight``, accumulated along receivers."""
        if weight is None:
            return self.area_m2
        land = self.land
        receiver = np.where(land, self.receiver, -1)
        drains = np.flatnonzero(land & (receiver >= 0))
        drains = drains[land[receiver[drains]]]
        own = self.area_m2.copy()
        np.subtract.at(own, receiver[drains], self.area_m2[drains])
        water = ~land
        source = np.where(water, 0.0, own * weight)
        return accumulate(downstream_order(receiver, water), receiver, water, source)

    def on_planet(self, xyz: F64) -> F64:
        """Where unit vectors ``xyz`` of this parent's relief lie in the planet's relief.

        A level parent's relief is the coarser level's, sampled through the
        relief warps (``planet_points``); the planet's own relief is in place.
        """
        return xyz if self.planet_points is None else self.planet_points(xyz)

    def small_lakes_at(self, xyz: F64) -> F64:
        """Lakes of 0.1-1 km² per km² at unit vectors (0 without a climate)."""
        if self.small_lake_density is None:
            return np.zeros(len(xyz))
        mesh = self.mesh if self.planet_mesh is None else self.planet_mesh
        return np.maximum(sample_field(mesh, xyz, self.small_lake_density), 0.0)

    def young_m(self) -> F64:
        """Height that volcanoes and wonders added on land after erosion and climate."""
        young = np.zeros(self.mesh.size)
        for added in (self.volcanic_m, self.wonder_m, self.crater_floor_m):
            if added is not None:
                young = young + added
        return np.where(self.land, young, 0.0)

    def temperatures_at(self, xyz: F64, height_m: F64) -> tuple[F64, F64] | None:
        """Annual and warm-season temperature (C) at unit vectors ``xyz`` and ``height_m``.

        The parent's temperatures hold at its surface without young landforms
        (volcanoes and wonders form after the climate is simulated), so they are
        lapse-corrected from there. None without a climate.
        """
        if self.temperature_c is None:
            return None
        lift_km = (height_m - self.sample(xyz, self.surface_m - self.young_m())) / 1000
        cooling = self.settings.climate.lapse_c_per_km * lift_km
        warm = self.temperature_c if self.warm_season_c is None else self.warm_season_c
        return self.sample(xyz, self.temperature_c) - cooling, self.sample(xyz, warm) - cooling

    @classmethod
    def from_result(cls, result: PlanetResult) -> RegionalParent:
        climate = result.climate
        mean = result.mean_runoff_mm()
        return cls(
            result.world, result.settings, result.mesh, result.land,
            np.where(
                result.land,
                result.lakes.surface_m,
                np.where(result.islands, result.elevation_m, 0.0),
            ),
            result.forcing.steady_uplift, result.forcing.pulse_uplift, result.forcing.erodibility,
            result.runoff_weight, result.flow.receiver, result.flow.area_m2,
            None if climate is None else climate.temperature_c,
            None if climate is None else climate.precipitation_mm,
            None if climate is None else climate.warm_c,
            result.coast_m,
            np.where(result.land, 0.0, result.elevation_m),
            result.forcing.basin_depth_m,
            result.volcanic_m,
            result.volcanoes,
            None if climate is None else climate.precip_warm_mm,
            result.lakes.lake,
            result.lakes.level_m,
            result.lakes.endorheic,
            result.forcing.flood_basalt,
            None if climate is None else climate.wind_east,
            None if climate is None else climate.wind_north,
            result.wonder_m,
            result.wonders,
            result.crater_floor_m,
            ice=result.ice if climate is not None else None,
            small_lake_density=(
                None
                if climate is None
                else small_lake_density(
                    result.mesh, result.land, result.elevation_m, climate.warm_c,
                    climate.precipitation_mm, climate.pet_mm, result.ice.thickness_m,
                    stage_seed(result.settings.seed, PLANET_FORCING_STAGE_ID),
                )
            ),
            mean_runoff_mm=mean,
            present_weight=(
                None
                if climate is None or mean is None
                else np.maximum(climate.runoff_mm, 0.0) / max(mean, 1e-9)
            ),
            courses=result.courses,
            stitch=result.stitch,
        )

    @classmethod
    def tiles_from(cls, result: PlanetResult) -> RegionalParent:
        """The parent that regional tiles are enriched from: ``result`` without ice.

        Tiles come from the planet without wonders (ADR-0097), so ``result`` is the
        base planet; tiles never use ice, which would only cost its margins.
        """
        return replace(cls.from_result(result), ice=None)

    def lakes_at(self, xyz: F64, detail_m: float) -> tuple[F64, F64, B]:
        """Lake cover (0..1), the nearest lake's level and whether it is closed.

        The cover is linear inside each lake-mesh triangle, so its contours are
        straight; it is sampled at points displaced by noise down to ``detail_m``,
        which refines lake outlines below the mesh spacing as coasts are. Every
        level samples the planet's lakes, so finer levels only add detail, where
        its relief holds them (``on_planet``): sampled in place, a level parent's
        lakes lay off the coarser relief's lake basins by the warps' displacement.
        """
        if self.lake is None or self.lake_level_m is None or not np.any(self.lake >= 0):
            n = len(xyz)
            return np.zeros(n), np.full(n, -np.inf), np.zeros(n, dtype=bool)
        cover, ids = self.lake_ids_at(xyz, detail_m)
        closed = (
            np.zeros(len(xyz), dtype=bool)
            if self.lake_endorheic is None
            else self.lake_endorheic[ids].astype(bool)
        )
        return cover, self.lake_level_m[ids].astype(np.float64), closed

    def lake_ids_at(self, xyz: F64, detail_m: float) -> tuple[F64, I64]:
        """Lake cover (0..1) and the nearest lake's id at unit vectors, as ``lakes_at``.

        The parent must hold at least one lake node.
        """
        assert self.lake is not None
        mesh = self.mesh if self.planet_mesh is None else self.planet_mesh
        return refined_lake_cover(
            mesh, self.lake, self.settings.seed, self.on_planet(xyz), detail_m
        )

    def lake_outlets(self) -> tuple[I64, I64]:
        """Per lake id, the planet node where its water leaves it and the node it goes to
        (-1 for a closed lake), on the planet mesh (``river_links``).

        Of a lake's nodes that drain out of it, the one gathering most water.
        """
        assert self.lake is not None
        _, receiver, area, _ = self.river_links()
        lake = self.lake
        count = int(lake.max()) + 1
        leaving = np.flatnonzero((lake >= 0) & (receiver >= 0))
        leaving = leaving[lake[receiver[leaving]] != lake[leaving]]
        outlet = np.full(count, -1, dtype=np.int64)
        if not len(leaving):
            return outlet, outlet.copy()
        # Per lake, its leaving node with the most water last.
        leaving = leaving[np.lexsort((area[leaving], lake[leaving]))]
        last = leaving[np.r_[lake[leaving][1:] != lake[leaving][:-1], True]]
        outlet[lake[last]] = last
        if self.lake_endorheic is not None:
            outlet[self.lake_endorheic.astype(bool)] = -1
        return outlet, np.where(outlet >= 0, receiver[np.maximum(outlet, 0)], -1)

    @cached_property
    def ice_margin_m(self) -> F64 | None:
        """Signed distance (m) to the ice-sheet margin on the planet mesh, positive on ice."""
        if self.ice is None:
            return None
        if self.ice_margin is not None:
            return self.ice_margin
        # Only the planet's own parent holds ice on its mesh; level parents carry
        # the planet's margin.
        assert self.planet_mesh is None
        bed = np.where(self.land, self.surface_m, 0.0)
        return margin_distance(self.mesh, ice_sheet_nodes(self.mesh, self.ice.thickness_m, bed))

    def ice_at(self, xyz: F64, detail_m: float) -> tuple[F64, F64, F64] | None:
        """Ice margin distance, thickness and mass balance with margins refined to ``detail_m``.

        Like lakes, ice stays on the planet mesh, so every level refines the same
        margins. None where the planet has no ice sheets.
        """
        margin = self.ice_margin_m
        if self.ice is None or margin is None or not np.any(self.ice.thickness_m > 0):
            return None
        mesh = self.mesh if self.planet_mesh is None else self.planet_mesh
        return sample_ice(mesh, self.ice, margin, xyz, detail_m, self.settings.seed)

    def basin_at(self, xyz: F64, detail_m: float) -> F64 | None:
        """Sediment-basin depth (m) at unit vectors ``xyz``, its margin refined to ``detail_m``.

        Like lakes, basins stay on the planet mesh. Depth is sampled smoothly at
        points displaced by noise down to ``detail_m``, so a plain meets the
        mountains along a dissected front, with re-entrants up the valleys and
        spurs out into the plain, instead of along a contour that is straight
        within each planet triangle. Every level samples the same octaves down
        to its own detail, so finer levels only add detail, where its relief
        holds the basin (``on_planet``): sampled in place, a finer level's plain
        met the mountains off the coarser level's front by the warps'
        displacement. None without basins.
        """
        if self.basin_depth_m is None:
            return None
        mesh = self.mesh if self.planet_mesh is None else self.planet_mesh
        spacing = mesh.spacing_m
        moved = displace(
            self.on_planet(xyz), mesh.radius_m,
            noise_octaves(
                BASIN_TOP_SPACINGS * spacing, BASIN_AMPLITUDE_SPACINGS * spacing, detail_m
            ),
            stage_seed(self.settings.seed, BASIN_MARGIN_STAGE),
        )
        return np.maximum(smooth_sampler(mesh, moved)(self.basin_depth_m), 0.0)

    def plain_at(self, xyz: F64) -> F64 | None:
        """The planet's surface without young landforms at unit vectors ``xyz``.

        Basins hold the planet's plain at every level. A level parent's own
        surface is the coarser level's relief, so the plain stays on the planet
        mesh. It is sampled where ``planet_points`` carries ``xyz``, as channels
        are cut, so its lows keep their place beside the channels. Sampled in
        place, they moved against the channels by the warps' displacement, and a
        province window's river ran back out beside where it came in. None for
        the planet itself, whose surface it is.
        """
        if self.plain_m is None:
            return None
        assert self.planet_mesh is not None
        return np.maximum(smooth_sampler(self.planet_mesh, self.on_planet(xyz))(self.plain_m), 0.0)

    def river_links(self) -> tuple[SphereMesh, I64, F64, F64]:
        """The planet's mesh, river receivers (-1 off land), runoff-weighted drainage and plain."""
        if self.river_receiver is None or self.river_area_m2 is None:
            return (
                self.mesh, np.where(self.land, self.receiver, -1), self.runoff_area_m2(),
                self.surface_m - self.young_m(),
            )
        assert self.planet_mesh is not None and self.plain_m is not None
        return self.planet_mesh, self.river_receiver, self.river_area_m2, self.plain_m

    def sample(self, xyz: F64, values: F64) -> F64:
        """Triangle-linear interpolation of a parent node field at unit vectors."""
        return sample_field(self.mesh, xyz, values)

    def smooth_sampler(self, xyz: F64) -> Callable[[F64], F64]:
        """Smooth (C1) interpolation of parent node fields at unit vectors ``xyz``."""
        return smooth_sampler(self.mesh, xyz)


def smooth_sampler(mesh: SphereMesh, xyz: F64) -> Callable[[F64], F64]:
    """Smooth (C1) interpolation of ``mesh`` node fields at unit vectors ``xyz``.

    Clough-Tocher cubics in a local azimuthal plane equal a field at mesh nodes
    but have no creases along mesh triangle edges, which regional relief seeded
    from triangle-linear fields keeps as straight lines. Each sample stays
    within the values at the corners of its triangle, as a linear one does. The
    plane and its triangulation are built once for every field sampled. Points
    outside the nodes' hull fall back to triangle-linear interpolation.
    """
    centre = xyz.mean(axis=0)
    centre /= np.linalg.norm(centre)
    reach = float(np.arccos(np.clip(xyz @ centre, -1, 1)).max())
    reach += 4 * mesh.spacing_m / mesh.radius_m
    near = np.flatnonzero(mesh.xyz @ centre >= np.cos(min(reach, np.pi)))
    if len(near) < 4:
        return partial(sample_field, mesh, xyz)
    lon = float(np.degrees(np.arctan2(centre[1], centre[0])))
    lat = float(np.degrees(np.arcsin(np.clip(centre[2], -1, 1))))
    # SciPy estimates the cubics' gradients to an absolute tolerance, so fields
    # are interpolated at unit scale on a plane measured in mesh spacings. In
    # metres, uplift (metres a year) kept almost no gradient, and its cubics
    # were worse than linear interpolation.
    unit_m = mesh.spacing_m
    triangulation = Delaunay(forward_aeqd(mesh.xyz[near], lon, lat, mesh.radius_m) / unit_m)
    plane = forward_aeqd(xyz, lon, lat, mesh.radius_m) / unit_m
    # Cubics overshoot at steep steps. Across a mountain front on Aethelara they
    # fell up to 1,100 m below the lowest corner of their triangle; tile rings
    # held there at sea level drained a 160,000 km2 river to them.
    corners = triangulation.simplices[np.maximum(triangulation.find_simplex(plane), 0)]

    def sample(values: F64) -> F64:
        local = values[near]
        low, span = float(local.min()), float(np.ptp(local)) or 1.0
        unit = CloughTocher2DInterpolator(triangulation, (local - low) / span)(plane)
        cubic = low + span * np.asarray(unit)
        at = local[corners]
        cubic = np.clip(cubic, at.min(axis=1), at.max(axis=1))
        outside = ~np.isfinite(cubic)
        if outside.any():
            cubic[outside] = sample_field(mesh, xyz[outside], values)
        return cubic

    return sample


def on_parent(
    region: Region, points: Callable[[F64], F64] | None, radius_m: float
) -> tuple[F64, F64]:
    """The region's nodes and centre where they lie among a parent's rivers.

    ``points`` carries points of the region's relief to the relief the rivers
    run on (None: where they are).
    """
    centre = inverse_aeqd(np.zeros(1), np.zeros(1), *region.centre, radius_m)
    if points is None:
        return region.mesh.xyz, centre[0]
    return points(region.mesh.xyz), points(centre)[0]


def parent_inflows(
    parent: RegionalParent,
    region: Region,
    points: Callable[[F64], F64] | None = None,
    area_m2: F64 | None = None,
) -> F64:
    """Parent rivers crossing into the region become drainage-area sources.

    Each brings ``area_m2`` (per parent node; the parent's runoff-weighted
    drainage when None). ``points`` is as in ``on_parent``.
    """
    pm = parent.mesh
    at, centre = on_parent(region, points, pm.radius_m)
    distance = pm.radius_m * np.arccos(np.clip(pm.xyz @ centre, -1, 1))
    outside = parent.land & (distance > region.radius_m) & (parent.receiver >= 0)
    receiver = parent.receiver[outside]
    sources = np.flatnonzero(outside)[distance[receiver] <= region.radius_m]
    inflow = np.zeros(region.mesh.size)
    if not len(sources):
        return inflow
    candidates = np.flatnonzero(~region.boundary)
    tree = KDTree(at[candidates])
    target = candidates[np.asarray(tree.query(pm.xyz[parent.receiver[sources]])[1])]
    area = parent.runoff_area_m2() if area_m2 is None else area_m2
    np.add.at(inflow, target, area[sources])
    return inflow


def lake_groups(mesh: SphereMesh, lakes: B, level: F64) -> I64:
    """Each lake's nodes as one group: connected ``lakes`` nodes at one ``level`` (-1 elsewhere).

    Refined lake cover can join the nodes of neighbouring lakes at different
    levels; each keeps its own outlet.
    """
    owner = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    joined = lakes[owner] & lakes[mesh.nbr] & (level[owner] == level[mesh.nbr])
    graph = coo_matrix(
        (np.ones(int(joined.sum())), (owner[joined], mesh.nbr[joined])), (mesh.size, mesh.size)
    )
    _, group = connected_components(graph, directed=False)
    return np.where(lakes, group, -1)


def lake_exits(
    parent: RegionalParent, region: Region, group: I64, ids: I64, channels: B
) -> I64 | None:
    """Per lake ``group`` (``lake_groups``), the node beside it where the planet's water
    leaves that lake (-1 for none); None without one.

    ``ids`` holds each node's planet lake (``lake_ids_at``) and ``channels`` the nodes the
    planet's rivers are cut along. A tile holds a lake at its level while the ground about
    it erodes, and left to its lowest exit a lake drained where the tile's relief happened
    to lie lowest: on Aethelara a lake on a held plain left 227 km from the planet's
    outlet, into a valley it cut 240 m below itself, and its river reached another lake
    than the planet's. The exit is the node beside the group nearest the planet's outflow
    link, on the river's channel where one passes; none where that lies over half a
    planet spacing off, as when the outlet is beyond the tile.
    """
    if parent.lake is None or not np.any(group >= 0):
        return None
    pm = parent.mesh if parent.planet_mesh is None else parent.planet_mesh
    outlet, receiver = parent.lake_outlets()
    at, _ = on_parent(region, parent.planet_points, pm.radius_m)
    mesh = region.mesh
    # Each group's planet lake: the one most of its nodes lie in.
    members = np.flatnonzero(group >= 0)
    pairs, counts = np.unique(
        np.stack([group[members], ids[members]]), axis=1, return_counts=True
    )
    pairs = pairs[:, np.lexsort((-counts, pairs[0]))]
    first = np.r_[True, pairs[0][1:] != pairs[0][:-1]]
    lake_of = np.full(int(group.max()) + 1, -1, dtype=np.int64)
    lake_of[pairs[0][first]] = pairs[1][first]
    # Nodes beside each group, with the planet lake's outflow link.
    owner = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    edge = (group[owner] >= 0) & (group[mesh.nbr] != group[owner])
    side_group, side = group[owner[edge]], mesh.nbr[edge]
    lake = lake_of[side_group]
    keep = outlet[lake] >= 0
    side_group, side, lake = side_group[keep], side[keep], lake[keep]
    exits = np.full(len(lake_of), -1, dtype=np.int64)
    if not len(side):
        return None
    # Distance to the link, a great-circle arc from the outlet to its receiver.
    a, b = pm.xyz[outlet[lake]], pm.xyz[receiver[lake]]
    off = np.full(len(side), np.inf)
    for t in np.linspace(0.0, 1.0, 33):
        point = a + t * (b - a)
        point /= np.linalg.norm(point, axis=1, keepdims=True)
        off = np.minimum(off, np.linalg.norm(at[side] - point, axis=1))
    off *= pm.radius_m
    near = off <= pm.spacing_m / 2
    side_group, side, off = side_group[near], side[near], off[near]
    # Per group, a node on a channel first, then the nearest the link.
    order = np.lexsort((side, off, ~channels[side], side_group))
    side_group, side = side_group[order], side[order]
    first = np.r_[True, side_group[1:] != side_group[:-1]] if len(side) else np.zeros(0, bool)
    exits[side_group[first]] = side[first]
    return exits if np.any(exits >= 0) else None


def outflow_ceiling(
    mesh: SphereMesh, fixed: B, group: I64, ground: F64, exits: I64, drop_m: F64
) -> F64 | None:
    """The height (inf elsewhere) the land along each lake's named outflow stays at or
    below: from ``exits[g]`` (-1: none) beside lake ``group`` g down to another fixed
    node, starting ``drop_m[g]`` below the lake nodes beside it, which ``route`` compares it
    with (``single_outlets``). None without a named exit.

    ``ground`` holds the tile's starting surface with the planet's channels cut, fixed
    nodes at their level. A tile's starting ground at an exit is sampled from the
    planet's triangle about it, and where a hillside corner weighs in it stood 58 m
    above the lake while the planet's channel bed lay below it; uplift kept it there,
    and the lake drained by a lower exit 17-34 km off. The outflow is that ground with
    the exit lowered and every sill below it breached (``priority_breach``), followed by
    steepest descent: along the planet's channel where it falls, on to the fixed node it
    reaches.
    """
    named = np.flatnonzero(exits >= 0)
    if not len(named):
        return None
    ceiling = np.full(mesh.size, np.inf)
    for g in named.tolist():
        own = group == g
        h = np.where(own, np.inf, ground)
        exit_ = int(exits[g])
        around = mesh.nbr[mesh.ptr[exit_]:mesh.ptr[exit_ + 1]]
        h[exit_] = min(h[exit_], float(ground[around[own[around]]].min() - drop_m[g]))
        h = priority_breach(h, fixed & ~own, mesh.ptr, mesh.nbr, FILL_EPS_M)
        node = exit_
        while not fixed[node]:
            ceiling[node] = min(ceiling[node], h[node])
            around = mesh.nbr[mesh.ptr[node]:mesh.ptr[node + 1]]
            lowest = int(around[np.argmin(h[around])])
            if h[lowest] >= h[node]:
                break
            node = lowest
    return ceiling


def plain_ceiling(
    mesh: SphereMesh, fixed: B, held: F64, plain: B, group: I64, exits: I64 | None
) -> F64 | None:
    """The height (inf elsewhere) a held basin ``plain`` and the land its water crosses
    on to a fixed node stay at or below: ``held``, the planet's plain drained to the
    outlets with the channels cut (fixed nodes at their level), as ``route`` fills it.
    None without a plain.

    Sediment holds a full basin's plain at the planet's, but a tile's own ground across
    the plain's way out rose with uplift on the basin's margin during the erosion run,
    and the plain ponded and filled behind it, up to 36 m above the planet's on
    Aethelara. Each node of the descent from the plain on ``held`` stands below the node
    above it, so ground held at or below it fills nowhere on the plain above ``held``.
    Drainage crosses lakes (``group``) by their ``exits`` as the tile's does.
    """
    if not plain.any():
        return None
    flow = route(mesh, held, fixed, plain.astype(np.float64), None, group, exits)
    return np.where((flow.area_m2 > 0) & ~fixed, flow.filled, np.inf)


def channel_depth_m(area_m2: F64) -> F64:
    """Bankfull depth of the channel of a river draining ``area_m2`` (runoff-weighted)."""
    discharge = area_m2 * CHANNEL_RUNOFF_M_YR / 3.156e7
    return CHANNEL_DEPTH_COEFFICIENT * discharge**CHANNEL_DEPTH_EXPONENT


@dataclass(frozen=True)
class Channels:
    """Planet river channels traced over a region mesh (``parent_channels``)."""

    depth_m: F64  # bankfull depth, 0 off channels
    bed_m: F64  # the planet river's profile along its link less that depth; inf off channels

    def cut(self, surface_m: F64) -> F64:
        """``surface_m`` with the channels cut in: their depth below it, never above their bed."""
        return np.minimum(surface_m - self.depth_m, self.bed_m)

    def only(self, keep: B) -> Channels:
        """The channels at ``keep`` nodes alone."""
        return Channels(np.where(keep, self.depth_m, 0.0), np.where(keep, self.bed_m, np.inf))


def parent_channels(
    parent: RegionalParent, region: Region, process_area_m2: float
) -> Channels:
    """The planet rivers' channels at each region node.

    Each planet river link draining at least the process area is traced over the
    region mesh, a neighbour at a time along its line, and its bankfull depth is
    cut along that connected path: through gaps between nodes merely near a
    link, water left the channel sideways on a flat plain. Stepping to whichever
    neighbour lay nearest the receiver drifted off the line by about an eighth
    of the link's length, differently on each lattice. Channels a
    fraction of their depth deep, as much as a narrow channel lowers a coarse
    cell on average, were lost among the plain's centimetre differences once
    the next level resampled them. The boundary is cut only where a river
    leaves; cut where it enters too, a channel on a flat plain drained back out
    there.

    Every level traces the planet's links, at its nodes carried into the
    planet's relief (``RegionalParent.planet_points``), so its channels lie in
    the coarser level's, which were cut along the same links. Traced along a
    level parent's own drainage, they followed that parent's routing of the
    coarser relief, which depends on its lattice: on a held flat plain two
    overlapping province tiles cut a 160,000 km2 river up to 8 km apart, and
    their blend lost it.

    A channel's bed falls along its link from the planet's height at one node to
    the next, less its depth, so it descends as the planet's river does. Sampled
    smoothly between nodes, the planet's surface rises across a link that runs
    through a gap between hills, 30 m above both its ends on Aethelara; a
    province tile, whose ring lay lower beside the river's entry, filled
    2,400 km2 of plain upstream to drain it out there.
    """
    pm, receiver, area, height = parent.river_links()
    mesh = region.mesh
    at, centre = on_parent(region, parent.planet_points, pm.radius_m)
    reach = (region.radius_m + 2 * pm.spacing_m) / pm.radius_m
    rivers = np.flatnonzero(
        (receiver >= 0) & (area >= process_area_m2)
        & (pm.xyz @ centre >= np.cos(min(reach, np.pi)))
    )
    depth = np.zeros(mesh.size)
    bed = np.full(mesh.size, np.inf)
    if not len(rivers):
        return Channels(depth, bed)
    # A link from beyond the region is traced from where it crosses in; one that
    # never does is left out. Traced from the region node nearest its upstream
    # end, it had run along the ring.
    lon0 = float(np.degrees(np.arctan2(centre[1], centre[0])))
    lat0 = float(np.degrees(np.arcsin(np.clip(centre[2], -1, 1))))
    start = forward_aeqd(pm.xyz[rivers], lon0, lat0, pm.radius_m)
    link = forward_aeqd(pm.xyz[receiver[rivers]], lon0, lat0, pm.radius_m) - start
    a = np.maximum(np.einsum("ij,ij->i", link, link), 1e-9)
    b = np.einsum("ij,ij->i", start, link)
    c = np.einsum("ij,ij->i", start, start) - region.radius_m**2
    t = (-b - np.sqrt(np.maximum(b**2 - a * c, 0.0))) / a
    inside = c <= 0
    crossing = ~inside & (b**2 >= a * c) & (t >= 0) & (t <= 1)
    keep = inside | crossing
    rivers, start, link, t, inside = rivers[keep], start[keep], link[keep], t[keep], inside[keep]
    if not len(rivers):
        return Channels(depth, bed)
    entry = start + np.where(inside, 0.0, t)[:, None] * link
    receivers = receiver[rivers]
    tree = KDTree(at)
    starts = np.asarray(
        tree.query(inverse_aeqd(entry[:, 0], entry[:, 1], lon0, lat0, pm.radius_m), workers=-1)[1]
    )
    ends = np.asarray(tree.query(pm.xyz[receivers], workers=-1)[1])
    leaves = pm.xyz[receivers] @ centre < np.cos(region.radius_m / pm.radius_m)
    cuts = channel_depth_m(area[rivers])
    heading = pm.xyz[receivers] - pm.xyz[rivers]
    across = np.cross(pm.xyz[rivers], pm.xyz[receivers])
    across /= np.maximum(np.linalg.norm(across, axis=1, keepdims=True), 1e-300)
    for k, (node, end, leaving, cut) in enumerate(zip(starts, ends, leaves, cuts, strict=True)):
        goal, ahead, line = at[end], heading[k], across[k]
        origin, length2 = pm.xyz[rivers[k]], float(ahead @ ahead)
        top, fall = height[rivers[k]], height[receivers[k]] - height[rivers[k]]
        first, closing = node, False
        while True:
            if not region.boundary[node] or (leaving and node != first):
                depth[node] = max(depth[node], cut)
                along = min(max(float((at[node] - origin) @ ahead) / length2, 0.0), 1.0)
                bed[node] = min(bed[node], top + along * fall - cut)
            if node == end:
                break
            around = mesh.nbr[mesh.ptr[node] : mesh.ptr[node + 1]]
            forward = around[at[around] @ ahead > at[node] @ ahead]
            closing = closing or not len(forward) or at[node] @ ahead >= goal @ ahead
            if not closing:
                # Of the neighbours further along the link, the nearest its line.
                node = forward[np.argmin(np.abs(at[forward] @ line))]
                continue
            step = around[np.argmax(at[around] @ goal)]
            if at[step] @ goal <= at[node] @ goal:
                break  # no neighbour nearer: the receiver lies beyond the mesh
            node = step
    return Channels(depth, bed)


def region_courses(parent: RegionalParent, region: Region, fixed: B) -> CoursePaths | None:
    """The parent's drawn rivers where they cross ``region``, cut at its ``fixed`` nodes.

    Like channels, every level traces the planet's own course lines, at its nodes
    carried into the planet's relief (``planet_points``), so a finer level's
    course lies in the coarser level's. None without drawn rivers in the region.

    Each node is held lower than the one before by COURSE_STEP_M scaled by the
    region's spacing over the planet's, the fall the planet holds the course to over
    the same distance: COURSE_STEP_M per node would make a course on a 5 km tile fall
    at least 0.1 m/km, more than lowland reaches fall, and lay it at the land floor.
    """
    if parent.courses is None:
        return None
    planet = parent.mesh if parent.planet_mesh is None else parent.planet_mesh
    at, _ = on_parent(region, parent.planet_points, planet.radius_m)
    mesh = region.mesh
    paths = course_sequences(
        parent.courses, planet, mesh.ptr, mesh.nbr, at, region.spacing_m, fixed
    )
    if paths is None:
        return None
    # A stretch leaving a lake (a head inside the region) stays below it to drain it;
    # one entering by the rim may stand above the rim node.
    inside = (paths.heads >= 0) & ~region.boundary[np.maximum(paths.heads, 0)]
    return replace(
        paths, step_m=COURSE_STEP_M * region.spacing_m / planet.spacing_m, bounded=~inside
    )


def below_lakes(courses: CoursePaths, group: I64, level: F64) -> CoursePaths:
    """``courses`` with each stretch that leaves a lake starting below its lowest node.

    ``group`` numbers each lake's nodes (-1 elsewhere) and ``level`` holds them. A
    stretch starts below the lake node it enters by; a tile holds a parent lake uneven
    by the young landforms sampled there, so that node may stand above the lake's
    lowest and the stretch start above the lake's water. The lake's lowest node, ties
    to the lower index, stands in for it, so the lake drains at the course's outlet.
    """
    heads = courses.heads.copy()
    leaving = np.flatnonzero(heads >= 0)
    leaving = leaving[group[heads[leaving]] >= 0]
    if not len(leaving):
        return courses
    nodes = np.flatnonzero(group >= 0)
    order = nodes[np.lexsort((nodes, level[nodes]))]
    groups, first = np.unique(group[order], return_index=True)
    lowest = np.full(int(group.max()) + 1, -1, dtype=np.int64)
    lowest[groups] = order[first]
    heads[leaving] = lowest[group[heads[leaving]]]
    return replace(courses, heads=heads)


def lake_floors(
    mesh: SphereMesh, land: B, lake: B, cover: F64, level: F64, courses: CoursePaths
) -> F64 | None:
    """A floor (-inf elsewhere) at each lake a stretch of ``courses`` enters or leaves:
    the lake's lowest node's ``level``, on the land off the courses that the parent's
    lake ``cover`` reaches (inside the planet's triangles at the lake), joined to it.

    A tile holds a parent lake as fixed water at its level, and the ground beside it
    erodes freely. At 50,000 nodes with Ironflow ending in Glassmere the tile cut the
    lake's outlet 120 m below the lake and a channel along the shore to it, and the river
    ran down that channel past the lake. On the planet that ground stands no lower than
    the lake's lowest rim. None where no stretch meets a lake.
    """
    ends = np.r_[courses.heads, courses.exits]
    ends = ends[ends >= 0]
    touched = ends[lake[ends]]
    if not len(touched):
        return None
    band = (land & (cover > 0) & ~courses.on_course) | lake
    owner = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    joined = band[owner] & band[mesh.nbr]
    graph = coo_matrix(
        (np.ones(int(joined.sum())), (owner[joined], mesh.nbr[joined])), (mesh.size, mesh.size)
    )
    _, part = connected_components(graph, directed=False)
    out = np.full(mesh.size, -np.inf)
    for p in np.unique(part[touched]).tolist():
        here = band & (part == p)
        out[here & ~lake] = float(level[here & lake].min())
    return out


def entry_walls(
    parent: RegionalParent,
    region: Region,
    process_area_m2: float,
    points: Callable[[F64], F64] | None = None,
) -> B:
    """Boundary nodes near where parent rivers flow in, which let no water out.

    Beyond the boundary there lies such a river's valley upstream. On a held
    flat basin plain a boundary node there was as low as the river's way on,
    and a province parent drained a 160,000 km2 river straight back out beside
    where it entered. As on window rims, boundary nodes near where a river
    draining at least the process area crosses in, and nearer there than to
    where any leaves, are walls: within the longest parent step, since a river
    enters at its first parent node inside, up to a step in. ``points`` is as
    in ``on_parent``.
    """
    pm = parent.mesh
    at, centre = on_parent(region, points, pm.radius_m)
    lon0 = float(np.degrees(np.arctan2(centre[1], centre[0])))
    lat0 = float(np.degrees(np.arcsin(np.clip(centre[2], -1, 1))))
    distance = pm.radius_m * np.arccos(np.clip(pm.xyz @ centre, -1, 1))
    step_m = float(pm.length_m.max())
    rivers = np.flatnonzero(
        parent.land & (parent.receiver >= 0) & (parent.runoff_area_m2() >= process_area_m2)
        & (distance < region.radius_m + step_m)
    )
    inside = distance <= region.radius_m
    start = forward_aeqd(pm.xyz[rivers], lon0, lat0, pm.radius_m)
    step = forward_aeqd(pm.xyz[parent.receiver[rivers]], lon0, lat0, pm.radius_m) - start
    # Where each step meets the circle |start + t step| = radius.
    a = np.maximum(np.einsum("ij,ij->i", step, step), 1e-9)
    b = np.einsum("ij,ij->i", start, step)
    c = np.einsum("ij,ij->i", start, start) - region.radius_m**2
    root = np.sqrt(np.maximum(b**2 - a * c, 0.0))
    entering = ~inside[rivers] & inside[parent.receiver[rivers]]
    leaving = inside[rivers] & ~inside[parent.receiver[rivers]]
    walls = np.zeros(region.mesh.size, dtype=bool)
    if not entering.any():
        return walls
    entries = start + ((-b - root) / a)[:, None] * step
    exits = start + ((-b + root) / a)[:, None] * step
    boundary = np.flatnonzero(region.boundary)
    rim = forward_aeqd(at[boundary], lon0, lat0, pm.radius_m)
    near_entry = np.asarray(KDTree(entries[entering]).query(rim)[0])
    near_exit = (
        np.asarray(KDTree(exits[leaving]).query(rim)[0])
        if leaving.any() else np.full(len(boundary), np.inf)
    )
    walls[boundary] = (near_entry <= step_m) & (near_entry < near_exit)
    return walls


def uplift_steps(
    flow: FlowState,
    steady: F64,
    pulse: F64,
    *,
    erodibility: F64,
    interior: B,
    area_exponent: float,
    process_area_m2: float,
    steps: int,
    step_yr: float,
) -> F64:
    """Each interior node's height above its receiver that its uplift builds.

    Implicit stream power (n = 1) settles a node U dx / (K (A + A0)^m) above its
    receiver within its response time dx / (K (A + A0)^m). Nodes slower than the
    run, or than the final pulse for pulse uplift, stand proportionally lower.
    """
    rate = erodibility * (flow.area_m2 + process_area_m2) ** area_exponent
    drains = interior & (flow.receiver >= 0) & (rate > 0)
    response = np.divide(flow.distance_m, rate, out=np.zeros(rate.size), where=drains)
    lag = np.maximum(response, 1e-9)
    # As ``evolve`` times it, the pulse adds to the last steps.
    pulse_yr = (steps - pulse_start(steps)) * step_yr
    height = response * (
        steady * -np.expm1(-steps * step_yr / lag) + pulse * -np.expm1(-pulse_yr / lag)
    )
    return np.where(drains, height, 0.0)


@dataclass(frozen=True)
class UpliftCalibration:
    """Fits a tile's uplift correction to the parent smoothed alike (ADR-0109).

    Eroded to steady state, a node stands the sum of the heights its uplift and
    that of the nodes below it build down its drainage path, from where the path
    ends or a deposit holds it. A relative change of the correction raises it by
    that built height, so the change is fitted by least squares weighted by the
    height: ground that uplift has raised far decides. Where the drainage model
    is trusted, the fit also counts the lift from corrections downstream.
    """

    interior: B
    level: F64  # heights where drainage paths end (fixed nodes)
    floor: F64  # deposits erosion holds land at, -inf where none
    wanted: F64  # the parent surface smoothed over the parent spacing
    smooth: Callable[[F64], F64]  # over land, across the parent spacing
    fit: Callable[[F64], F64]  # over land, across the width a correction is fitted on

    def settled(self, flow: FlowState, steps: F64) -> F64:
        """The steady surface that node ``steps`` above their receivers build.

        Paths end at fixed nodes, also those that drainage crosses (open lakes).
        """
        values = np.where(self.interior, steps, self.level)
        ends = np.where(self.interior, flow.receiver, -1)
        return downstream_sum(flow.order, ends, values, self.floor)

    def built(self, flow: FlowState, steps: F64) -> F64:
        """Smoothed height that ``steps`` build above path ends and deposits."""
        bare = self.settled(flow, np.zeros_like(steps))
        return np.where(self.interior, self.smooth(self.settled(flow, steps) - bare), 0.0)

    def rise(self, flow: FlowState, steps: F64, change: F64) -> F64:
        """Smoothed rise of the steady surface when ``steps`` grow by ``change``."""
        grown = self.settled(flow, steps * (1 + change)) - self.settled(flow, steps)
        return np.where(self.interior, self.smooth(grown), 0.0)

    def trust(self, change: F64, predicted: F64) -> F64:
        """1 where the smoothed relief changed as ``predicted``, 0 where it missed widely."""
        miss = np.where(self.interior, change - predicted, 0.0)
        seen = np.where(self.interior, change, 0.0)
        relative = np.sqrt(self.fit(miss**2) / (self.fit(seen**2) + 1.0e2))
        span = DISTRUSTED_MISS - TRUSTED_MISS
        return np.where(self.interior, np.clip((DISTRUSTED_MISS - relative) / span, 0, 1), 0.0)

    def factor(self, error: F64, flow: FlowState, steps: F64, trust: F64 | None) -> F64:
        """Multiplier of the correction that removes ``error`` (wanted minus relief).

        ``steps`` are what the current correction builds above each receiver.
        """
        built = self.built(flow, steps)
        error = np.where(self.interior, error, 0.0)
        scale = self.fit(built**2) + CALIBRATION_RELIEF_M**2
        change = self.fit(built * error) / scale
        if trust is not None:
            for _ in range(COUPLING_PASSES):
                # The fit takes each node to rise with its own correction alone;
                # the drainage adds the lift from corrections below it.
                lift = trust * (self.rise(flow, steps, change) - built * change)
                change = self.fit(built * (error - lift)) / scale
        return np.exp(np.clip(change, -log(CALIBRATION_STEP), log(CALIBRATION_STEP)))

    def closure(self, elevation: F64, land: B, share: F64) -> F64:
        """The change of height that removes ``share`` of what ``elevation`` misses.

        The miss is the relief smoothed over the parent spacing less the wanted
        surface, taken over the width a correction is fitted on.
        """
        delta = np.zeros(elevation.size)
        for _ in range(CLOSURE_PASSES):
            miss = self.smooth(np.where(land, elevation + delta, 0.0)) - self.wanted
            delta = np.where(
                self.interior,
                delta - share * self.fit(np.where(self.interior, miss, 0.0)),
                0.0,
            )
        return delta


@dataclass(frozen=True)
class TileGround:
    """A region's relief as tiles keep it, without young landforms."""

    region: Region
    land: B
    elevation_m: F64


@dataclass(frozen=True)
class RegionalResult(TileGround):
    run: EvolutionRun
    target_m: F64
    correction: F64
    history: tuple[dict[str, float], ...]


def enrich(
    parent: RegionalParent,
    region: Region,
    *,
    process_area_km2: float,
    iterations: int,
    seed: int,
    cancellation: CancellationToken | None = None,
) -> RegionalResult:
    if region.cell is None:
        raise ValueError("Regional detail is enriched on world-fixed nodes (world_patch).")
    mesh = region.mesh
    land = coastline(parent.world).contains(
        mesh.xyz, level_finest_m(region.spacing_m), parent.settings.seed
    )
    water = ~land
    # Volcanoes and craters are drawn on top of the regional relief, not eroded
    # from uplift (erosion would fill a crater).
    young = parent.young_m()
    # Fields that seed the relief are interpolated smoothly: triangle-linear ones
    # leave the parent's triangles as planar facets with straight creases.
    smoothly = parent.smooth_sampler(mesh.xyz)
    target = np.maximum(smoothly(parent.surface_m - young), 0.0)
    # Parent lakes are fixed water at their level: regional rivers end in closed
    # ones and cross open ones, out where they drain, as the planet's do. As
    # outlets, open lakes kept their rivers: a 1.5 million km² river crossing a
    # lake by a tile's rim began again below it with the tile's own 0.2 million.
    # The level is held on the same surface without young landforms: windows add
    # a crater back on top, so a crater lake held at its full level would end up
    # a crater's depth below its own surface.
    lake_cover, lake_level, closed = parent.lakes_at(
        mesh.xyz, level_finest_m(region.spacing_m)
    )
    lake = land & (lake_cover > LAKE_CORE_COVER)
    crossed = lake_groups(mesh, lake & ~closed, lake_level)
    fixed = water | (region.boundary & land) | lake
    # Breaches end only where water leaves, so open lakes keep a way out.
    outlet = fixed & (crossed < 0)
    # Planet rivers keep their bankfull channels below the parent surface, on beds
    # that fall as the planet's river does. On a held basin plain the channel is
    # all that tells a tile, and the level below, where a river runs: on the flat
    # plain, rivers that entered by the ring left again beside where they came
    # in, and finer levels lost them.
    channels = parent_channels(parent, region, process_area_km2 * 1e6).only(land & ~lake)
    level = np.where(
        water, 0.0,
        np.where(lake, lake_level - parent.sample(mesh.xyz, young), channels.cut(target)),
    )
    # Drawn rivers are held as on the planet, by the same rule after every step
    # (ADR-0183), on their stretches between the rim, the sea and lakes. A stretch
    # leaving a lake starts below the lowest node of that lake's water, which the
    # young landforms leave uneven, so the lake drains at the course's outlet.
    courses = region_courses(parent, region, fixed)
    if courses is not None:
        courses = below_lakes(courses, lake_groups(mesh, lake, lake_level), level)
    # Sampled between parent nodes, the parent surface has sills where a river
    # runs between two nodes and a higher third corner weighs in. Tiles start
    # from it with those sills breached, as the parent drains: behind a sill the
    # ground would first fill like a lake, and on a basin plain, which erodes at
    # 3 % of the rate, the fill would stay.
    drained = priority_breach(level, outlet, mesh.ptr, mesh.nbr, FILL_EPS_M)
    steady = np.maximum(smoothly(parent.steady_uplift), 0.0)
    pulse = np.maximum(smoothly(parent.pulse_uplift), 0.0)
    # Rock texture and starting roughness belong to the level (``seed``) and the
    # world-fixed nodes, not to the tile, so overlapping tiles start from the
    # same ground.
    texture_m = FINE_TEXTURE_SPACINGS * LATTICE_CELL * region.spacing_m
    erodibility = smoothly(parent.erodibility) * np.exp(
        FINE_TEXTURE * fbm3(mesh.xyz, seed + 31, 4, mesh.radius_m / texture_m)
    )
    basin_depth = parent.basin_at(mesh.xyz, level_finest_m(region.spacing_m))
    floor, rough, plain = None, 1.0, None
    if basin_depth is not None:
        # A river's floodplain is a deposit too: the refined margin's spurs stop
        # at the banks of a parent river crossing the planet's plain. Spurs that
        # rose across its channel turned the river aside differently in each
        # tile, and finer levels lost it.
        unrefined = parent.basin_at(mesh.xyz, np.inf)
        assert unrefined is not None
        basin_depth = np.where(
            channels.depth_m > 0, np.maximum(basin_depth, unrefined), basin_depth
        )
        # Sediment-filled basins are deposition zones: the parent plain is kept
        # (no uplift, almost no erosion) instead of being re-dissected into hills.
        basin = np.clip(basin_depth / BASIN_FULL_M, 0, 1)
        steady, pulse = steady * (1 - basin), pulse * (1 - basin)
        erodibility = erodibility * (1 - 0.97 * basin)
        # The planet fills its basins to their spill level after erosion, which
        # a tile cannot see: eroding the plain, big inherited rivers cut it down
        # to whichever ring node is lowest, differently in each tile. Sediment
        # holds it at the planet's plain instead, drained and with the channels
        # cut, less (1 - basin) * BASIN_FULL_M toward the margin, so rivers cross
        # it on the plain and fronts grade to it. Every level holds the planet's
        # plain rather than the level above, so a coarse level's broad channel
        # fills back up around a finer level's narrower one instead of the two
        # adding up. It starts without the random roughness that breaks ties
        # elsewhere: a plain eroding at 3 % of the rate keeps it, and each level
        # stacked its own few metres on the plain of the level above.
        planet_plain = parent.plain_at(mesh.xyz)
        held = drained if planet_plain is None else priority_breach(
            np.where(fixed, level, channels.cut(planet_plain)), outlet, mesh.ptr, mesh.nbr,
            FILL_EPS_M,
        )
        floor = np.where(basin_depth > 0, held - (1 - basin) * BASIN_FULL_M, -np.inf)
        rough = 1 - basin
        plain = (held, land & ~fixed & (basin >= 1))
    if courses is not None:
        # The ground about a lake a drawn river enters or leaves stands no lower than
        # the lake, as the planet's does about its lowest rim.
        shore = lake_floors(mesh, land, lake, lake_cover, level, courses)
        if shore is not None:
            floor = shore if floor is None else np.maximum(floor, shore)
    runoff = (
        None if parent.runoff_weight is None
        else np.maximum(smoothly(parent.runoff_weight), MIN_RUNOFF_WEIGHT)
    )
    # Parent drainage is weighted by the runoff upstream, where it fell, as the
    # region weights its own nodes; the region's runoff where a river enters
    # does not change it.
    inflow = parent_inflows(parent, region)
    settings = parent.settings
    initial = np.maximum(drained, 1.0) + 5 * rough * cell_marks(region.cell, seed)
    smoothing = parent.mesh.spacing_m
    process_area_m2 = process_area_km2 * 1e6
    interior = land & ~fixed
    smooth = land_smoother(mesh, land, smoothing)
    # The relief keeps the parent's height at the parent spacing, so both are
    # smoothed alike before they are compared. Matching the parent itself would
    # demand relief standing above it wherever smoothing lowers peaks.
    calibration = UpliftCalibration(
        interior, level, np.full(mesh.size, -np.inf) if floor is None else floor,
        smooth(np.where(land, target, 0.0)), smooth,
        land_smoother(
            mesh, land, max(smoothing / 2, CALIBRATION_VALLEYS * sqrt(process_area_m2))
        ),
    )
    steps_of = partial(
        uplift_steps, erodibility=erodibility, interior=interior,
        area_exponent=settings.area_exponent, process_area_m2=process_area_m2,
        steps=settings.steps, step_yr=settings.step_kyr * 1e3,
    )
    # The first correction fits the steady state that the starting surface's
    # drainage settles to, without an erosion run. Level parents carry the
    # planet's uplift, which builds finer levels two to three times too high.
    surface = np.where(fixed, level, np.maximum(initial, LAND_FLOOR_M))
    # Each open lake drains where a drawn river leaves it, else where the planet's does.
    outlets = None if not np.any(crossed >= 0) else lake_exits(
        parent, region, crossed,
        parent.lake_ids_at(mesh.xyz, level_finest_m(region.spacing_m))[1],
        channels.depth_m > 0,
    )
    exits = course_exits(courses, crossed, outlets)
    # Where it drains by the planet's outlet, the ground along that outflow stands below
    # the lake from the start and through the run, the closure and the slope limit: the
    # exit by the channel's bankfull depth, or the least the tile cuts off a channel.
    ceiling = None
    if outlets is not None and exits is not None:
        least = float(channel_depth_m(np.array([process_area_m2]))[0])
        drop = np.maximum(channels.depth_m[outlets.clip(0)], least)
        ceiling = outflow_ceiling(
            mesh, fixed, crossed, np.where(fixed, level, drained),
            np.where(exits == outlets, outlets, -1), drop,
        )
    # A held basin plain, and the land its water crosses on to a fixed node, stand no
    # higher than the planet's plain at the start, after every erosion step and after
    # the closure, breach and slope limit, so the plain drains where the planet's does.
    if plain is not None:
        # On the plain's way out, drawn rivers keep their courses and a lake drains by
        # its outflow, held below it, as during the run.
        ground = np.where(fixed, level, plain[0])
        if courses is not None:
            ground = courses.hold(mesh, ground, fixed)
        if ceiling is not None:
            ground = np.minimum(ground, ceiling)
        top = plain_ceiling(mesh, fixed, ground, plain[1], crossed, exits)
        if top is not None:
            ceiling = top if ceiling is None else np.minimum(ceiling, top)
    if ceiling is not None:
        initial = np.minimum(initial, ceiling)
        surface = np.minimum(surface, ceiling)
    start = route(mesh, surface, fixed, runoff, inflow, crossed, exits)
    first = steps_of(start, steady, pulse)
    correction = np.clip(
        calibration.factor(
            calibration.wanted - smooth(calibration.settled(start, first)), start, first, None
        ),
        *CORRECTION_RANGE,
    )
    reference = smooth(np.where(land, surface, 0.0))
    predicted = smooth(calibration.settled(start, first * correction)) - reference
    history: list[dict[str, float]] = []
    run: EvolutionRun | None = None
    # Later runs keep the drainage network of the run before (ADR-0115). Rerun
    # from the start, a network rebuilt after a changed correction moved valleys,
    # and with them the ridges standing at the threshold slope above them: a
    # summit tile's error swung by 250-600 m from run to run.
    pulse_step = min(pulse_start(settings.steps), settings.steps - 1)
    resume_step = min(
        settings.steps - max(1, round(settings.steps * RESUMED_SHARE)), pulse_step
    )
    resumed: F64 | None = None
    for iteration in range(iterations + 1):
        check_cancelled(cancellation)
        forcing = Forcing(steady * correction, pulse * correction, erodibility, water)
        ground = initial if iteration < FULL_CALIBRATION_RUNS or resumed is None else resumed
        whole = ground is initial
        run = evolve(
            mesh, fixed, forcing, ground,
            steps=settings.steps, step_yr=settings.step_kyr * 1e3,
            area_exponent=settings.area_exponent, process_area_m2=process_area_m2,
            runoff=runoff, fixed_level=level, inflow_m2=inflow, floor_m=floor,
            max_slope=THRESHOLD_SLOPE, first_step=0 if whole else resume_step,
            snapshot_step=pulse_step, crossed=crossed, courses=courses, outlets=outlets,
            ceiling_m=ceiling, cancellation=cancellation,
        )
        resumed = run.snapshot
        relief = smooth(np.where(land, run.elevation, 0.0))
        history.append(_calibration_record(iteration, run.elevation, relief, calibration))
        if iteration == iterations:
            break
        trust = calibration.trust(relief - reference, predicted)
        steps = steps_of(run.flow, steady * correction, pulse * correction)
        factor = calibration.factor(calibration.wanted - relief, run.flow, steps, trust)
        updated = np.clip(correction * factor, *CORRECTION_RANGE)
        predicted = calibration.rise(run.flow, steps, updated / correction - 1)
        if resumed is not None and iteration + 1 >= FULL_CALIBRATION_RUNS:
            # Resumed from the run's surface alone, later runs carried the old
            # correction wherever the drainage takes longer than the resumed
            # span to settle (T26).
            held = steps_of(run.flow, steady * correction, np.zeros_like(pulse))
            grown = held * (updated / correction)
            moved = calibration.settled(run.flow, grown) - calibration.settled(run.flow, held)
            resumed = np.where(interior, np.maximum(resumed + moved, LAND_FLOOR_M), resumed)
        reference, correction = relief, updated
    assert run is not None
    # Close the last run's miss where uplift built the relief (ADR-0124); rivers
    # cut through ground it raises across them instead of ponding behind it.
    # Sediment holds a basin's plain, where uplift builds only (1 - basin) of the
    # relief: the built height is smoothed across the parent spacing, and closing
    # a miss by it lifted a held plain beside hills 55 m above the planet's near a
    # tile's rim, where the tile's relief fell short.
    built = calibration.built(run.flow, steps_of(run.flow, steady * correction, pulse * correction))
    share = rough * built**2 / (built**2 + CALIBRATION_RELIEF_M**2)
    moved = run.elevation + calibration.closure(run.elevation, land, share)
    moved = np.where(interior, np.maximum(moved, LAND_FLOOR_M), run.elevation)
    deposit = np.zeros(0) if floor is None else np.ascontiguousarray(floor)
    if floor is not None:
        moved = np.maximum(moved, floor)
    moved = np.where(fixed, level, priority_breach(moved, outlet, mesh.ptr, mesh.nbr, FILL_EPS_M))
    moved = limit_slopes(
        moved, fixed, mesh.ptr, mesh.nbr, mesh.length_m, THRESHOLD_SLOPE, LAND_FLOOR_M, deposit
    )
    if courses is not None:
        # The closure, breach and slope limit moved the ground the courses lie in.
        moved = courses.hold(mesh, moved, fixed)
    if ceiling is not None:
        # Raised by the closure, an outflow stood 8 m above its lake, which drained by its
        # lowest exit after all, 342 km off; filling after the closure raised a held plain
        # 5 m.
        moved = np.minimum(moved, ceiling)
    state = route(mesh, moved, fixed, runoff, inflow, crossed, exits)
    run = EvolutionRun(state.filled, state, run.mean_change_m_per_yr, run.snapshot)
    relief = smooth(np.where(land, run.elevation, 0.0))
    history.append(_calibration_record(iterations + 1, run.elevation, relief, calibration))
    return RegionalResult(region, land, run.elevation, run, target, correction, tuple(history))


def _calibration_record(
    iteration: int, elevation: F64, relief: F64, calibration: UpliftCalibration
) -> dict[str, float]:
    """How far ``relief`` (smoothed over the parent spacing) stands from the wanted."""
    interior = calibration.interior
    error = (relief - calibration.wanted)[interior] if interior.any() else np.zeros(1)
    return {
        "iteration": float(iteration),
        "rms_vs_parent_m": float(np.sqrt(np.mean(error**2))),
        "mean_bias_m": float(np.mean(error)),
        "mean_m": float(np.mean(elevation[interior])) if interior.any() else 0.0,
    }
