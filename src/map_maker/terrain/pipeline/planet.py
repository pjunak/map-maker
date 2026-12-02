"""Whole-planet generation: mesh -> forcing -> erosion -> climate coupling -> wonders.

The world coastline is a hard boundary. Geology recipes are soft intent:
calibrated uplift targets shaped by erosion. Climate is provisional and only
weights erosion by relative runoff. Every random stream comes from a named stage
seed, so results do not depend on stage order.

Generation runs in two passes (ADR-0097). ``generate_base`` makes the planet
without wonders and keeps the ground before lakes; ``finish_planet`` adds wonders to
that ground and works out ice, lakes and the sea floor again, so changing wonders
never repeats the erosion.
"""

from collections.abc import Callable
from dataclasses import asdict, dataclass, replace
from functools import partial
from time import perf_counter

import numpy as np
from numpy.typing import NDArray
from scipy.spatial import KDTree  # pyright: ignore[reportMissingTypeStubs]

from map_maker.terrain.domain.planet import (
    PLANET_FORCING_STAGE_ID,
    PLANET_INITIAL_STAGE_ID,
    PLANET_MESH_STAGE_ID,
    PLANET_PLAINS_STAGE_ID,
    PLANET_VOLCANISM_STAGE_ID,
    PlanetSettings,
)
from map_maker.terrain.domain.seeds import stage_seed
from map_maker.terrain.domain.wonders import WonderSettings
from map_maker.terrain.domain.world_geology import WorldGeologyRecipe
from map_maker.terrain.domain.world_wonders import WorldWonders
from map_maker.terrain.pipeline.control import (
    CancellationToken,
    ProgressCallback,
    cancellable_progress,
    check_cancelled,
    progress_part,
)
from map_maker.terrain.pipeline.planet_aging import AgingSetup
from map_maker.terrain.pipeline.planet_climate import (
    Climate,
    downscale_climate,
    simulate_climate,
    snowline_m,
    with_islands,
)
from map_maker.terrain.pipeline.planet_courses import (
    COURSE_APART_SPACINGS,
    Courses,
    DrawnCourse,
    PlacedCourses,
    carry_through_lakes,
    course_report,
    place_courses,
    record_held,
    resolve_courses,
)
from map_maker.terrain.pipeline.planet_drawn_lakes import (
    LakeOutlet,
    PlacedLakes,
    cut_beds,
    lake_report,
    lowest_rims,
    place_lakes,
    resolve_lakes,
    rims,
)
from map_maker.terrain.pipeline.planet_eruptions import erupt
from map_maker.terrain.pipeline.planet_evolution import (
    LAND_FLOOR_M,
    CalibratedRelief,
    FlowState,
    RegionRecord,
    StepCallback,
    calibrated_relief,
)
from map_maker.terrain.pipeline.planet_forcing import (
    PLATEAU_PULSE_FRACTION,
    Forcing,
    GeologyRegions,
    coast_distance,
    delta_plains,
    fill_basins,
    geology_regions,
    land_on_mesh,
)
from map_maker.terrain.pipeline.planet_ice import IceSheets, glacial_cover, ice_sheets
from map_maker.terrain.pipeline.planet_kernels import accumulate
from map_maker.terrain.pipeline.planet_lakes import Lakes, balance_lakes, young_depressions
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, build_mesh, sample_field
from map_maker.terrain.pipeline.planet_metrics import relief_metrics
from map_maker.terrain.pipeline.planet_noise import fbm3
from map_maker.terrain.pipeline.planet_poles import planet_world
from map_maker.terrain.pipeline.planet_ranges import (
    RESOLVED_SPACINGS,
    PlacedRanges,
    RangeCalibration,
    RangeOutcome,
    corridor,
    initial_scales,
    place_ranges,
    range_report,
    resolve_ranges,
)
from map_maker.terrain.pipeline.planet_sea_areas import SeaAreas, sea_areas, sea_regions_on_mesh
from map_maker.terrain.pipeline.planet_sea_floor import MIN_DELTA_FLUX_M3_YR, authored_ocean_floor
from map_maker.terrain.pipeline.planet_volcanism import (
    TITAN,
    VOLCANO_WONDERS,
    WONDER,
    Volcanoes,
    edifice_height,
    emerge,
    join_volcanoes,
    place_volcanoes,
    placed_volcano,
    sea_floor_with_volcanoes,
    wonder_volcanoes,
)
from map_maker.terrain.pipeline.planet_waters import (
    FORK_SHARE,
    Forks,
    deserts,
    find_fork,
    split_river,
)
from map_maker.terrain.pipeline.planet_wonders import (
    PlacedWonder,
    Wonders,
    level_crater_floors,
    place_wonders,
    wonder_relief,
)
from map_maker.terrain.pipeline.wonder_geometry import footprint
from map_maker.terrain.pipeline.world import WorldMap
from map_maker.terrain.pipeline.world_geology import resolve_seas

type F64 = NDArray[np.float64]
type B = NDArray[np.bool_]

RUNOFF_WEIGHT_FLOOR = 0.05
# Erosion weights drainage by runoff relative to the land mean, raised to this
# power and normalised to a land mean of 1. At a given erosion rate Earth's channel
# steepness hardly follows runoff (2,180 basins dated by cosmogenic 10Be, GLO-90,
# CHELSA); weighted in full, ground dry in the first climate stood 930 m higher and
# climate passes did not settle.
RUNOFF_EROSION_EXPONENT = 0.25
CALIBRATION_NODES = 100_000
# Moisture transport varies over hundreds of kilometres and its explicit eddy
# diffusion costs grow faster than the node count, so it runs on at most this
# many nodes; local climate fields are recomputed on the full mesh.
CLIMATE_NODES = 200_000
COUPLING_NODES = 800_000
# Relief the land inherits before uplift and erosion begin, about 0-900 m.
INITIAL_RELIEF_M = 440.0
# Gentle rise of the inherited surface away from the coast (0.2 m/km).
INITIAL_COAST_SLOPE = 2e-4
# Share of the progress bar for the base planet when a wonder pass follows.
BASE_SHARE = 0.93


@dataclass(frozen=True, slots=True)
class _MeshInputs:
    mesh: SphereMesh
    land: B
    coast_m: F64
    regions: GeologyRegions | None
    initial: F64
    courses: PlacedCourses | None  # the drawn rivers on this mesh
    lakes: PlacedLakes | None  # the drawn lakes on this mesh (ADR-0184)
    ranges: PlacedRanges | None = None  # the drawn ranges on this mesh (ADR-0185)

    def skip(self) -> B | None:
        """The drawn-lake nodes this mesh holds; None for none."""
        return None if self.lakes is None or not self.lakes.mask.any() else self.lakes.mask

    def unmeasured(self) -> B | None:
        """Nodes left out of the ranges' crests: drawn river corridors and lakes."""
        held = (
            None if self.courses is None
            else self.courses.courses.held(self.mesh.size, self.skip())
        )
        out = None if held is None else corridor(self.mesh, held.on_course)
        skip = self.skip()
        if skip is not None:
            out = skip if out is None else out | skip
        return out


@dataclass(frozen=True, slots=True)
class PlanetResult:
    world: WorldMap
    settings: PlanetSettings
    geology: WorldGeologyRecipe | None
    mesh: SphereMesh
    land: B
    coast_m: F64
    elevation_m: F64  # land relief; water nodes hold display bathymetry
    flow: FlowState
    forcing: Forcing
    regions: GeologyRegions | None
    calibration: tuple[tuple[RegionRecord, ...], ...]
    climate: Climate | None
    runoff_weight: F64 | None
    lakes: Lakes  # lake state and the final routing on the water surface
    volcanoes: Volcanoes
    volcanic_m: F64  # edifice height each node gained from volcanoes (display/regional)
    islands: B  # water nodes standing above sea level as volcanic islands (opt-in)
    wonders: Wonders  # random or hand-placed wonders
    wonder_m: F64  # height change each node took from the wonders' relief (display)
    crater_floor_m: F64  # height change from levelling crater floors, below their relief
    ice: IceSheets  # ice sheets on land (ADR-0093); none without climate
    stage_seeds: dict[str, int]
    metrics: dict[str, object]
    wonder_settings: WonderSettings  # random wonders and the default wonder age
    placed: WorldWonders | None  # the hand-placed wonders, as authored
    courses: Courses | None  # the drawn rivers on the mesh, authored (ADR-0183)

    def mean_runoff_mm(self) -> float | None:
        """The land's mean runoff in the climate (mm/yr), None without a climate."""
        if self.climate is None:
            return None
        return land_mean(self.climate.runoff_mm, self.mesh.area_m2, self.land)


def land_mean(values: F64, area_m2: F64, land: B) -> float:
    """The area-weighted mean of ``values`` over ``land``."""
    return float(np.average(values[land], weights=area_m2[land]))


@dataclass(frozen=True, slots=True)
class PlanetGround:
    """The planet before wonders: what the wonder pass starts from (ADR-0097)."""

    world: WorldMap  # as the planet sees it: polar land in true distance
    settings: PlanetSettings
    geology: WorldGeologyRecipe | None
    mesh: SphereMesh
    land: B
    coast_m: F64
    forcing: Forcing
    regions: GeologyRegions | None
    calibration: tuple[tuple[RegionRecord, ...], ...]
    climate: Climate | None  # before volcanic islands
    runoff: F64 | None  # relative runoff that weighted erosion
    eroded_m: F64  # relief straight from erosion
    ground_m: F64  # relief with filled sediment basins, before volcanoes
    volcanoes: Volcanoes  # the ordinary volcanoes; wonder volcanoes join them later
    stage_seeds: dict[str, int]
    glaciated: F64 | None  # cover (0..1) of the ice sheets of a colder age; None without climate
    seas: SeaAreas | None  # authored sea profiles on the mesh; None when all are automatic
    drawn: tuple[DrawnCourse, ...] = ()  # the recipe's rivers, trunks first (ADR-0183)
    courses: PlacedCourses | None = None  # the drawn rivers on the mesh
    coarse_courses: tuple[PlacedCourses, ...] = ()  # and on the coarser meshes eroded first
    lakes: PlacedLakes | None = None  # the recipe's drawn lakes on the mesh (ADR-0184)
    outlets: tuple[LakeOutlet, ...] = ()  # courses the planet picked for lakes rivers end in
    ranges: RangeOutcome | None = None  # what the build did with the drawn ranges (ADR-0185)


@dataclass(frozen=True, slots=True)
class PlanetBase:
    """A planet without wonders and the ground the wonder pass adds them to."""

    ground: PlanetGround
    planet: PlanetResult


def lonlat(xyz: F64) -> list[float]:
    """Longitude and latitude (degrees) of a unit vector, for the manifest."""
    return [
        round(float(np.degrees(np.arctan2(xyz[1], xyz[0]))), 3),
        round(float(np.degrees(np.arcsin(np.clip(xyz[2], -1, 1)))), 3),
    ]

def river_sediment(
    mesh: SphereMesh, land: B, flow: FlowState, forcing: Forcing
) -> tuple[NDArray[np.int64], F64]:
    """River mouths and the sediment flux (m^3/yr) each delivers.

    Near steady state, erosion balances uplift, so a river's sediment flux is the
    uplift volume rate of its catchment (Qs = sum U * area).
    """
    uplift = (forcing.steady_uplift + PLATEAU_PULSE_FRACTION * forcing.pulse_uplift) * mesh.area_m2
    flux = accumulate(flow.order, flow.receiver, ~land, np.where(land, uplift, 0.0))
    receiver = flow.receiver
    mouth = land & (receiver >= 0) & ~land[np.maximum(receiver, 0)]
    mouth &= flux >= MIN_DELTA_FLUX_M3_YR
    nodes = np.flatnonzero(mouth)
    return np.asarray(receiver[nodes], dtype=np.int64), flux[nodes]


def generate_base(
    world: WorldMap,
    settings: PlanetSettings,
    geology: WorldGeologyRecipe | None = None,
    progress: ProgressCallback | None = None,
    *,
    cancellation: CancellationToken | None = None,
) -> PlanetBase:
    """The planet without wonders: erosion, climate, volcanoes, ice, lakes and sea floor."""
    report = cancellable_progress(progress, cancellation)

    def say(fraction: float, message: str) -> None:
        if report is not None:
            report(min(max(fraction, 0.0), 1.0), message)

    check_cancelled(cancellation)
    # The planet sees the drawn land with true-distance polar coasts and covered poles.
    world = planet_world(world, settings.seed)
    # Sea parts are checked against the world's water before any heavy work.
    sea_regions = (
        resolve_seas(world, geology, cancellation)
        if geology is not None
        and (not geology.sea.automatic or any(p.sea is not None for p in geology.provinces))
        else None
    )
    # Drawn lakes (ADR-0184) and rivers (ADR-0183) too.
    shapes = (
        resolve_lakes(world, geology, cancellation)
        if geology is not None and geology.lakes else ()
    )
    drawn = (
        resolve_courses(world, geology, cancellation)
        if geology is not None and geology.rivers else ()
    )
    # And drawn ranges (ADR-0185).
    lines = (
        resolve_ranges(world, geology, settings.seed, cancellation)
        if geology is not None and geology.ranges else ()
    )
    seeds = {
        stage: stage_seed(settings.seed, stage)
        for stage in (
            PLANET_MESH_STAGE_ID,
            PLANET_FORCING_STAGE_ID,
            PLANET_INITIAL_STAGE_ID,
            PLANET_VOLCANISM_STAGE_ID,
            PLANET_PLAINS_STAGE_ID,
        )
    }
    radius_m = world.project.frame.radius_km * 1000

    def sample(nodes: int, built: tuple[bool, ...] | None = None) -> _MeshInputs:
        """A mesh's inputs; ``built`` says which drawn lakes the final mesh holds
        (None: this is the final mesh)."""
        mesh = build_mesh(nodes, radius_m, seeds[PLANET_MESH_STAGE_ID])
        land = land_on_mesh(world, mesh)
        if not land.any() or land.all():
            raise ValueError("The world needs both land and water for planet relief.")
        regions = None if geology is None else geology_regions(world, geology, mesh, land)
        rng = np.random.default_rng(seeds[PLANET_INITIAL_STAGE_ID])
        coast = coast_distance(mesh, land)
        # An inherited, multi-scale land surface: slowly eroding shields keep its
        # drainage, so a smooth dome would leave straight radial rivers.
        texture = fbm3(mesh.xyz, seeds[PLANET_INITIAL_STAGE_ID], 7, 4.0, 0.6)
        inherited = INITIAL_RELIEF_M * (1 + texture)
        initial = (
            1 + 5 * rng.random(mesh.size) + INITIAL_COAST_SLOPE * coast
            + np.where(land, inherited, 0.0)
        )
        lakes = (
            place_lakes(shapes, mesh, land, world.project.frame, built) if shapes else None
        )
        ranges = place_ranges(lines, mesh, land) if lines else None
        return _MeshInputs(mesh, land, coast, regions, initial, None, lakes, ranges)

    say(0.0, f"Building a {settings.nodes:,}-node sphere mesh")
    fine = sample(settings.nodes)
    built = None if fine.lakes is None else fine.lakes.held
    mesh, land, coast, regions = fine.mesh, fine.land, fine.coast_m, fine.regions
    water = ~land
    seas = (
        sea_areas(mesh, sea_regions_on_mesh(world.project.frame, sea_regions, mesh, land),
                  sea_regions)
        if sea_regions is not None and not all(r.profile.automatic for r in sea_regions)
        else None
    )
    calibrating = (
        regions is not None and any(regions.intents) and settings.calibration_iterations > 0
    )
    provinces = calibrating
    # Drawn ranges the calibration mesh shapes are calibrated on it too, with provinces.
    least = RESOLVED_SPACINGS * float(np.sqrt(4 * np.pi * radius_m**2 / CALIBRATION_NODES))
    calibrating = calibrating or (
        settings.calibration_iterations > 0 and any(r.main_half_m >= least for r in lines)
    )
    # Relief statistics converge with mesh density, so region uplift can be calibrated
    # on a coarser mesh and applied once at full resolution.
    coarse = (
        sample(CALIBRATION_NODES, built)
        if calibrating and settings.nodes > CALIBRATION_NODES else None
    )
    # Climate coupling passes only feed runoff to the next pass, so they run on at
    # most COUPLING_NODES; only the final relief uses the full mesh.
    passes = settings.climate_passes
    coupling = (
        sample(COUPLING_NODES, built) if passes > 0 and settings.nodes > COUPLING_NODES else None
    )
    climate_inputs = (
        sample(CLIMATE_NODES) if passes > 0 and settings.nodes > CLIMATE_NODES else None
    )
    # Rivers ending in a drawn lake are carried on across it, by a route the final mesh
    # picks where no drawn river leaves the lake, kept apart from other rivers by the
    # coarsest eroded mesh holding the lake; then every eroded mesh places the courses.
    outlets: tuple[LakeOutlet, ...] = ()
    if drawn and fine.lakes is not None:
        eroded = [m for m in (fine, coarse, coupling) if m is not None and m.lakes is not None]
        drawn, outlets = carry_through_lakes(drawn, mesh, land, fine.lakes, [
            COURSE_APART_SPACINGS * max(
                m.mesh.spacing_m for m in eroded if m.lakes is not None and m.lakes.held[k]
            ) if fine.lakes.held[k] else 0.0
            for k in range(len(fine.lakes.shapes))
        ])
    if drawn:
        fine, coarse, coupling = (
            None if m is None
            else replace(m, courses=place_courses(drawn, m.mesh, m.land, m.coast_m, m.lakes))
            for m in (fine, coarse, coupling)
        )
        assert fine is not None

    def on_mesh(target: _MeshInputs, field: tuple[SphereMesh, F64] | None) -> F64 | None:
        """A node field carried over to another mesh (triangle-linear interpolation)."""
        if field is None:
            return None
        source, values = field
        return values if source is target.mesh else sample_field(source, target.mesh.xyz, values)

    def simulate(inputs: _MeshInputs, elevation: F64) -> Climate:
        if climate_inputs is None:
            return simulate_climate(
                inputs.mesh, elevation, inputs.land, inputs.coast_m, settings.climate,
                cancellation=cancellation,
            )
        target, coarse_mesh = inputs.mesh, climate_inputs.mesh
        nearest = np.asarray(
            KDTree(coarse_mesh.xyz).query(target.xyz, workers=-1)[1],  # pyright: ignore[reportUnknownMemberType, reportUnknownArgumentType]
            dtype=np.int64,
        )
        # Area-weighted mean of the land relief around each coarse node.
        weight = target.area_m2 * inputs.land
        total = np.bincount(nearest, weight * elevation, coarse_mesh.size)
        share = np.bincount(nearest, weight, coarse_mesh.size)
        coarse_elevation = np.where(climate_inputs.land, total / np.maximum(share, 1e-9), 0.0)
        transport = simulate_climate(
            coarse_mesh, coarse_elevation, climate_inputs.land, climate_inputs.coast_m,
            settings.climate, cancellation=cancellation,
        )
        return downscale_climate(
            coarse_mesh, transport, target, elevation, inputs.land, inputs.coast_m,
            settings.climate,
        )

    check_cancelled(cancellation)
    phases = passes + 1
    relief_share, climate_share = (0.9, 0.0) if passes == 0 else (0.7, 0.2)
    climate: Climate | None = None
    runoff_field: tuple[SphereMesh, F64] | None = None
    scale: F64 | None = None
    calibration: tuple[tuple[RegionRecord, ...], ...] = ()
    result = None
    runoff: F64 | None = None
    range_scale = initial_scales(lines)
    range_seconds = 0.0

    def relief(
        inputs: _MeshInputs,
        iterations: int,
        runoff: F64 | None,
        scale: F64 | None,
        on_step: StepCallback | None,
        range_runs: int = 0,
    ) -> CalibratedRelief:
        return calibrated_relief(
            inputs.mesh, inputs.land, inputs.coast_m, inputs.regions, inputs.initial,
            seed=seeds[PLANET_FORCING_STAGE_ID], erodibility=settings.erodibility,
            steps=settings.steps, step_yr=settings.step_kyr * 1e3,
            area_exponent=settings.area_exponent,
            process_area_m2=settings.process_area_km2 * 1e6, iterations=iterations,
            runoff=runoff, scale=scale,
            snowline_m=snowline_m(inputs.mesh, inputs.land, inputs.coast_m, settings.climate),
            courses=(
                None if inputs.courses is None
                else inputs.courses.courses.held(inputs.mesh.size, inputs.skip())
            ),
            uplift_keep=None if inputs.lakes is None else inputs.lakes.uplift_keep,
            unmeasured=inputs.skip(),
            ranges=(
                None if inputs.ranges is None
                else RangeCalibration(inputs.ranges, [s.copy() for s in range_scale])
            ),
            range_unmeasured=None if inputs.ranges is None else inputs.unmeasured(),
            range_runs=range_runs,
            cancellation=cancellation, on_step=on_step,
        )

    for phase in range(phases):
        start = 0.05 + (relief_share + climate_share) * phase / phases
        label = "" if phases == 1 else f" ({phase + 1}/{phases})"
        final = phase == phases - 1
        inputs = fine if final or coupling is None else coupling
        runoff = on_mesh(inputs, runoff_field)

        def on_step(done: int, total: int, start: float = start, label: str = label) -> None:
            if done % 10 == 0 or done == total:
                say(
                    start + relief_share / phases * done / total,
                    f"Eroding relief{label}: step {done:,} of {total:,}",
                )

        runs = settings.range_calibration_runs if final else 0
        if coarse is not None:
            started = perf_counter()
            tuned = relief(
                coarse, settings.calibration_iterations, on_mesh(coarse, runoff_field), scale,
                None,
            )
            scale = tuned.scale
            if tuned.ranges is not None:
                range_scale = tuned.ranges.scale
                if not provinces:  # the calibration mesh ran only for the ranges
                    range_seconds += perf_counter() - started
            say(start + relief_share / phases * 0.3, f"Calibrated geology targets{label}")

            def fine_step(done: int, total: int, on: StepCallback = on_step) -> None:
                on(round(0.3 * total + 0.7 * done), total)

            result = relief(inputs, 0, runoff, scale, fine_step, runs)
            calibration = (*tuned.iterations[:-1], *result.iterations)
        else:
            # Without a calibration mesh, a mesh finer than one calibrates ranges only by
            # the final phase's extra runs: one is made whenever provinces need it, so
            # here only ranges the calibration mesh would not shape could ask for runs.
            iterations = (
                settings.calibration_iterations
                if inputs.mesh.size <= CALIBRATION_NODES else 0
            )
            result = relief(inputs, iterations, runoff, scale, on_step, runs)
            scale = result.scale
            calibration = result.iterations
        if result.ranges is not None:
            range_scale = result.ranges.scale
            range_seconds += result.ranges.seconds
        if passes == 0:
            break
        say(start + relief_share / phases, "Simulating climate")
        climate = simulate(inputs, np.where(inputs.land, result.run.elevation, 0.0))
        if final:
            break
        mean_runoff = land_mean(climate.runoff_mm, inputs.mesh.area_m2, inputs.land)
        # Relative runoff weights drainage area, weakly; a floor keeps rare floods in deserts.
        relative = np.maximum(climate.runoff_mm / max(mean_runoff, 1e-9), RUNOFF_WEIGHT_FLOOR)
        weight = relative**RUNOFF_EROSION_EXPONENT
        runoff_field = (
            inputs.mesh, weight / land_mean(weight, inputs.mesh.area_m2, inputs.land)
        )
    assert result is not None
    say(0.94, "Filling lakes")
    evolved = result.run.elevation
    forcing = result.forcing
    if forcing.basin_depth_m is not None:
        # Delta plains are held as sediment basins at every level, like the others.
        delta = delta_plains(mesh, water, evolved)
        evolved = fill_basins(
            mesh, water, evolved, forcing.basin_depth_m, seeds[PLANET_PLAINS_STAGE_ID], delta
        )
        forcing = replace(forcing, basin_depth_m=np.maximum(forcing.basin_depth_m, delta))
    plates = result.forcing.tectonics
    # Ordinary volcanoes are young: they stand on the eroded relief. Wonder
    # volcanoes join them in the wonder pass.
    volcanoes = (
        Volcanoes.empty()
        if plates is None
        else place_volcanoes(
            mesh, land, coast, plates, seeds[PLANET_VOLCANISM_STAGE_ID], evolved,
            settings.volcanic_islands,
        )
    )
    glaciated = (
        None if climate is None
        else _glaciated(
            fine, climate_inputs, evolved, result.run.elevation, climate, settings, cancellation
        )
    )
    ranges = None
    if fine.ranges is not None:
        assert result.ranges is not None
        ranges = RangeOutcome(
            fine.ranges,
            tuple(m.ranges for m in (coarse, coupling) if m is not None and m.ranges is not None),
            tuple(result.ranges.unreachable), result.ranges.updates, range_seconds,
        )
    ground = PlanetGround(
        world, settings, geology, mesh, land, coast, forcing, regions, calibration,
        climate, runoff, result.run.elevation, evolved, volcanoes, seeds, glaciated, seas,
        drawn, fine.courses,
        tuple(m.courses for m in (coarse, coupling) if m is not None and m.courses is not None),
        fine.lakes, outlets, ranges,
    )

    def tail(fraction: float, message: str) -> None:
        say(0.94 + 0.06 * fraction, message)

    return PlanetBase(ground, _complete(ground, WonderSettings(), None, tail, cancellation))


def base_from_ground(
    ground: PlanetGround,
    progress: ProgressCallback | None = None,
    *,
    cancellation: CancellationToken | None = None,
) -> PlanetBase:
    """The planet without wonders from a ground made earlier: no erosion, no climate."""
    report = cancellable_progress(progress, cancellation)

    def say(fraction: float, message: str) -> None:
        if report is not None:
            report(min(max(fraction, 0.0), 1.0), message)

    say(0.0, "Starting from the kept ground")
    return PlanetBase(ground, _complete(ground, WonderSettings(), None, say, cancellation))


def _glaciated(
    fine: _MeshInputs,
    coarse: _MeshInputs | None,
    ground_m: F64,
    eroded_m: F64,
    climate: Climate,
    settings: PlanetSettings,
    cancellation: CancellationToken | None,
) -> F64:
    """Cover (0..1) of the ice sheets of a colder age on the land of ``fine``.

    The ice grows on the climate's coarse mesh where there is one: a 200,000-node
    mesh gives the lowland ice of a 3.2M one (overlap over union 0.85) in a tenth
    of the time.
    """
    land = fine.land
    surface = np.where(land, eroded_m, 0.0)
    lapse = settings.climate.lapse_c_per_km
    check = partial(check_cancelled, cancellation)
    if coarse is None:
        return glacial_cover(
            fine.mesh, land, ground_m, surface, climate.warm_c, climate.precipitation_mm,
            lapse, settings.seed, check,
        )
    mesh = coarse.mesh
    nearest = np.asarray(
        KDTree(mesh.xyz).query(fine.mesh.xyz, workers=-1)[1],  # pyright: ignore[reportUnknownMemberType, reportUnknownArgumentType]
        dtype=np.int64,
    )
    weight = fine.mesh.area_m2 * land
    share = np.bincount(nearest, weight, mesh.size)

    def carried(values: F64) -> F64:
        """The mean over the fine land round each coarse node, or the field at the node."""
        mean = np.bincount(nearest, weight * values, mesh.size) / np.maximum(share, 1e-9)
        return np.where(share > 0, mean, sample_field(fine.mesh, mesh.xyz, values))

    cover = glacial_cover(
        mesh, coarse.land, carried(ground_m), carried(surface), carried(climate.warm_c),
        carried(climate.precipitation_mm), lapse, settings.seed, check,
    )
    return np.where(land, sample_field(mesh, fine.mesh.xyz, cover), 0.0)


def has_wonders(settings: WonderSettings, wonders: WorldWonders | None) -> bool:
    """Whether a wonder pass would add anything."""
    return bool(settings.random) or (wonders is not None and bool(wonders.wonders))


def finish_planet(
    base: PlanetBase,
    wonder_settings: WonderSettings | None = None,
    wonders: WorldWonders | None = None,
    progress: ProgressCallback | None = None,
    *,
    cancellation: CancellationToken | None = None,
) -> PlanetResult:
    """``base`` with wonders added; without wonders it is the base planet itself.

    Wonders are placed on the base ground, then ice, lakes, splitting rivers and
    the sea floor are worked out again; erosion and climate are not repeated.
    """
    wonder_settings = wonder_settings or WonderSettings()
    check_cancelled(cancellation)
    if not has_wonders(wonder_settings, wonders):
        return replace(base.planet, wonder_settings=wonder_settings, placed=wonders)
    report = cancellable_progress(progress, cancellation)

    def say(fraction: float, message: str) -> None:
        if report is not None:
            report(min(max(fraction, 0.0), 1.0), message)

    return _complete(base.ground, wonder_settings, wonders, say, cancellation)


def generate_planet(
    world: WorldMap,
    settings: PlanetSettings,
    geology: WorldGeologyRecipe | None = None,
    progress: ProgressCallback | None = None,
    *,
    wonder_settings: WonderSettings | None = None,
    wonders: WorldWonders | None = None,
    cancellation: CancellationToken | None = None,
) -> PlanetResult:
    """A planet with its wonders: ``finish_planet`` of ``generate_base``."""
    wonder_settings = wonder_settings or WonderSettings()
    share = BASE_SHARE if has_wonders(wonder_settings, wonders) else 1.0
    base = generate_base(
        world, settings, geology, progress_part(progress, 0.0, share), cancellation=cancellation
    )
    return finish_planet(
        base, wonder_settings, wonders, progress_part(progress, share, 1.0),
        cancellation=cancellation,
    )


def _complete(
    ground: PlanetGround,
    wonder_settings: WonderSettings,
    placed: WorldWonders | None,
    say: Callable[[float, str], None],
    cancellation: CancellationToken | None,
) -> PlanetResult:
    """The planet from its ground: wonders if any, then ice, lakes and the sea floor."""
    world, settings, seeds = ground.world, ground.settings, ground.stage_seeds
    mesh, land, coast = ground.mesh, ground.land, ground.coast_m
    water = ~land
    climate, runoff, forcing = ground.climate, ground.runoff, ground.forcing
    plates = forcing.tectonics
    frame = world.project.frame
    items = () if placed is None else placed.wonders
    kinds = wonder_settings.random

    def unit(position: tuple[float, float]) -> F64:
        lon, lat = np.radians(frame.source_to_lonlat(position))
        return np.array([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])

    if kinds or items:
        aging = wonder_settings.age_myr > 0 or any(w.age_myr for w in items)
        say(0.05, "Placing wonders" + (" and aging them" if aging else ""))
    # Hand-placed wonders replace random ones of their kind.
    by_hand = {w.kind for w in items}
    parts = [
        ground.volcanoes,
        wonder_volcanoes(
            mesh, land, coast, seeds[PLANET_VOLCANISM_STAGE_ID],
            tuple(k for k in VOLCANO_WONDERS if k in kinds and k not in by_hand),
        ),
    ]
    for kind in VOLCANO_WONDERS:
        for wonder in (w for w in items if w.kind == kind):
            site = unit(wonder.position)
            if not land[int(np.argmax(mesh.xyz @ site))]:
                raise ValueError(f"{wonder.name} lies at sea; place it on land.")
            parts.append(placed_volcano(
                kind, site, wonder.effective_size_km * 500.0, wonder.seed,
                wonder.option("height_m"),
            ))
    volcanoes = join_volcanoes(parts)
    # Volcanoes are young: their edifices stand on the eroded relief. The mesh
    # carries cones widened to its resolution; images redraw them sharply.
    cones = edifice_height(mesh.xyz, mesh.radius_m, volcanoes, 1.5 * mesh.spacing_m)
    evolved = np.where(land, ground.ground_m + cones, ground.ground_m)
    # Wonders are young too; lakes may then fill them.
    giants = volcanoes.subset(volcanoes.setting >= TITAN)
    wonders = place_wonders(
        mesh, land, coast, evolved, kinds,
        tuple(
            PlacedWonder(
                w.kind, unit(w.position), None if w.end is None else unit(w.end),
                w.effective_size_km * 1e3, w.name, w.seed, w.age_myr, dict(w.options),
            )
            for w in items if w.kind not in VOLCANO_WONDERS
        ),
        footprint(mesh, giants.xyz, 2.0 * giants.radius_m), seeds[PLANET_VOLCANISM_STAGE_ID],
        None if climate is None
        else deserts(land, climate.precipitation_mm, climate.pet_mm, climate.temperature_c),
        AgingSetup(
            wonder_settings.age_myr,
            partial(sample_field, mesh, values=evolved),
            partial(sample_field, mesh, values=forcing.erodibility),
            None if runoff is None else partial(sample_field, mesh, values=runoff),
            settings.area_exponent,
            stage_seed(settings.seed, "planet.aging"),
            cancellation,
        ),
    )
    # The giant active volcano erupts: lava flows and ash downwind of its vent.
    fire = giants.subset((giants.setting == WONDER) & giants.active)
    if len(fire):
        vents = np.array([int(np.argmax(mesh.xyz @ vent)) for vent in fire.xyz])
        if climate is not None:
            east, north = climate.wind_east[vents], climate.wind_north[vents]
        else:
            # Trade winds blow from the east in the tropics, westerlies beyond.
            east = np.where(np.abs(fire.xyz[:, 2]) < 0.5, -1.0, 1.0)
            north = np.zeros(len(fire))
        wonders = replace(wonders, eruptions=erupt(
            fire.xyz, fire.radius_m, east, north, mesh.radius_m,
            np.random.default_rng([seeds[PLANET_VOLCANISM_STAGE_ID], 7373]),
        ))
    craters, chasms = wonders.craters, wonders.chasms
    wonder_m = np.zeros(mesh.size)
    crater_floor = np.zeros(mesh.size)
    if len(wonders):
        wonder_m = np.where(land, wonder_relief(mesh.xyz, mesh.radius_m, wonders), 0.0)
        levelled = level_crater_floors(mesh, evolved, craters)
        crater_floor = np.where(land, levelled - evolved, 0.0)
        evolved = np.where(land, np.maximum(levelled + wonder_m, 1.0), evolved)
    # Drawn rivers cut through basins, cones and wonders on the final ground, so they
    # also hold after the wonder pass. Drawn lakes' beds are cut below their lowest
    # rims, and a river through a lake starts again below that rim, at its outlet
    # (ADR-0184). Young depressions keep off both.
    drawn_lakes = ground.lakes
    skip = None if drawn_lakes is None or not drawn_lakes.mask.any() else drawn_lakes.mask
    rim_m = np.full(0 if drawn_lakes is None else len(drawn_lakes.shapes), np.nan)
    courses = None if ground.courses is None else ground.courses.courses
    held = None if courses is None else courses.held(mesh.size, skip, cut=True)
    if drawn_lakes is None or skip is None:
        if held is not None:
            evolved = held.hold(mesh, evolved, water)
    else:
        through = None if courses is None else courses.held(mesh.size, skip)
        if through is not None:
            # One descending line through each lake first, as during erosion, so the
            # lowest rim is taken where the river leaves the lake, below its reach above.
            evolved = through.hold(mesh, evolved, water)
        rim_m = lowest_rims(mesh, drawn_lakes, evolved, land)
        evolved = cut_beds(drawn_lakes, evolved, rim_m, LAND_FLOOR_M)
        if held is not None:
            # The rule reads each lake at its rim: a stretch from it starts below that.
            level = rim_m[np.maximum(drawn_lakes.lake, 0)]
            at_rim = skip & np.isfinite(level)
            given = np.where(at_rim, level, evolved)
            lifted = held.hold(mesh, given, water)
            evolved = np.where(skip, evolved, lifted)
            # What the hold kept of each river into a lake: maps, tiles and the report
            # draw only that part.
            assert courses is not None
            courses = record_held(courses, held, given, lifted)
    ice = IceSheets.none(mesh.size)
    if climate is not None:
        say(0.2, "Growing ice sheets")
        ice = ice_sheets(
            mesh, land, evolved, np.where(land, ground.eroded_m, 0.0), climate.warm_c,
            climate.precipitation_mm, settings.climate.lapse_c_per_km, settings.seed,
            partial(check_cancelled, cancellation),
        )
    depressions = young_depressions(
        mesh, land, coast, ground.regions, ground.glaciated,
        None if climate is None else climate.precipitation_mm / np.maximum(climate.pet_mm, 1.0),
        ice.thickness_m, evolved, seeds[PLANET_FORCING_STAGE_ID],
    )
    if held is not None:
        near = held.on_course.copy()
        src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
        near[src[held.on_course[mesh.nbr]]] = True
        depressions = np.where(near, 0.0, depressions)
    if skip is not None:
        depressions = np.where(skip | rims(mesh, skip), 0.0, depressions)
    # Land stays at least 1 m above sea level (no below-sea-level basins yet).
    lakes = balance_lakes(
        mesh, land, np.where(land, np.maximum(evolved - depressions, 1.0), 0.0),
        None if climate is None else climate.runoff_mm,
        None if climate is None else climate.pet_mm,
        None if drawn_lakes is None or skip is None
        else skip & np.isin(
            drawn_lakes.lake,
            [k for k, shape in enumerate(drawn_lakes.shapes) if shape.always_full],
        ),
    )
    # A splitting river divides on a low divide once the rivers are known. A
    # hand-placed one searches near its place with its own random stream.
    sites: list[tuple[str, F64 | None, np.random.Generator, float | None]] = [
        (w.name, unit(w.position), np.random.default_rng([w.seed, 9595]), w.option("share_pct"))
        for w in items if w.kind == "fork"
    ] or (
        [("", None, np.random.default_rng([seeds[PLANET_VOLCANISM_STAGE_ID], 9595]), None)]
        if "fork" in kinds else []
    )
    for name, near, fork_rng, share_pct in sites:
        found = find_fork(mesh, land, coast, evolved, lakes, fork_rng, near)
        if found is None:
            if near is not None:
                raise ValueError(
                    f"{name}: no large river near it crosses a low divide; place it on a "
                    "large river where another basin is close."
                )
            break
        share = float(fork_rng.uniform(*FORK_SHARE))
        if share_pct is not None:
            share = share_pct / 100
        lakes, fork = split_river(mesh, lakes, *found, share)
        wonders = replace(wonders, forks=Forks(
            np.vstack([wonders.forks.split_xyz, fork.split_xyz]),
            np.vstack([wonders.forks.branch_xyz, fork.branch_xyz]),
            np.concatenate([wonders.forks.discharge_m3_s, fork.discharge_m3_s]),
            np.concatenate([wonders.forks.area_m2, fork.area_m2]),
        ))
    say(0.6, "Measuring relief")
    bathymetry, sea_targets = authored_ocean_floor(
        mesh, coast, water, seeds[PLANET_FORCING_STAGE_ID],
        river_sediment(mesh, land, lakes.flow, forcing),
        plates, ground.seas,
    )
    # Volcanoes at sea stop below the surface unless volcanic islands are enabled;
    # then young ones rise from the sea floor to their planned summits.
    if settings.volcanic_islands:
        volcanoes = emerge(volcanoes, mesh, water, bathymetry)
    seamounts = sea_floor_with_volcanoes(
        mesh.xyz, mesh.radius_m, volcanoes, bathymetry, 1.5 * mesh.spacing_m
    )
    volcanic = np.where(water, seamounts - bathymetry, cones)
    bathymetry = seamounts
    islands = water & (seamounts > 0)
    if climate is not None:
        climate = with_islands(
            climate, mesh, land, islands, np.where(water, seamounts, 0.0), coast,
            settings.climate,
        )
    elevation = np.where(water, bathymetry, lakes.ground_m)
    metrics = relief_metrics(mesh, lakes.surface_m, water | (lakes.lake >= 0), lakes.flow)
    metrics["pole_cover"] = [a.message for a in world.adjustments if a.kind == "pole_cover"]
    if ground.seas is not None:
        # Each authored sea area's floor target against the composed floor (ADR-0182).
        metrics["sea_regions"] = [asdict(target) for target in sea_targets]
    metrics["craters"] = [
        {
            "lat": round(float(np.degrees(np.arcsin(xyz[2]))), 3),
            "lon": round(float(np.degrees(np.arctan2(xyz[1], xyz[0]))), 3),
            "diameter_km": round(2 * float(radius) / 1e3, 1),
            "depth_m": round(float(depth)),
        }
        for xyz, radius, depth in zip(craters.xyz, craters.radius_m, craters.depth_m, strict=True)
    ]
    metrics["chasms"] = [
        {
            "from_lonlat": lonlat(path[0]),
            "to_lonlat": lonlat(path[-1]),
            "length_km": round(
                float(np.arccos(np.clip(path[0] @ path[-1], -1, 1))) * mesh.radius_m / 1e3, 1
            ),
            "width_km": round(float(width) / 1e3, 1),
            "depth_m": round(float(depth.max())),
            "mean_depth_m": round(float(depth.mean())),
        }
        for path, width, depth in zip(chasms.paths, chasms.width_m, chasms.depth_m, strict=True)
    ]
    metrics["cliffs"] = [
        {
            "from_lonlat": lonlat(path[0]),
            "to_lonlat": lonlat(path[-1]),
            "length_km": round(
                float(np.arccos(np.clip(path[0] @ path[-1], -1, 1))) * mesh.radius_m / 1e3, 1
            ),
            "height_m": round(float(height)),
        }
        for path, height in zip(wonders.cliffs.paths, wonders.cliffs.height_m, strict=True)
    ]
    metrics["tepuis"] = [
        {
            "lat": round(float(np.degrees(np.arcsin(xyz[2]))), 3),
            "lon": round(float(np.degrees(np.arctan2(xyz[1], xyz[0]))), 3),
            "diameter_km": round(2 * float(radius) / 1e3, 1),
            "height_m": round(float(height)),
        }
        for xyz, radius, height in zip(
            wonders.tepuis.xyz, wonders.tepuis.radius_m, wonders.tepuis.height_m, strict=True
        )
    ]
    structures: dict[str, object] = {}
    if ground.courses is not None:
        # What each drawn river did, on the finished planet's own routing (ADR-0183).
        structures["rivers"] = course_report(
            ground.drawn,
            ground.courses if courses is None else replace(ground.courses, courses=courses),
            ground.coarse_courses, mesh, land, lakes.ground_m,
            lakes.flow, lakes.discharge_m3_s, drawn_lakes,
        )
    if drawn_lakes is not None:
        # What each drawn lake became (ADR-0184).
        held_by = {} if courses is None else dict(zip(courses.names, courses.enforced, strict=True))
        structures["lakes"] = lake_report(
            drawn_lakes, mesh, lakes, rim_m, LAND_FLOOR_M,
            tuple(replace(o, held=held_by.get(o.river, False)) for o in ground.outlets),
        )
    if ground.ranges is not None:
        # What each drawn range became (ADR-0185): its crest on the finished ground, left
        # out along drawn rivers and lakes as during its calibration.
        unmeasured = None if held is None else corridor(mesh, held.on_course)
        if skip is not None:
            unmeasured = skip if unmeasured is None else unmeasured | skip
        structures["ranges"] = range_report(
            ground.ranges, mesh, land, lakes.ground_m, unmeasured, lakes.flow.area_m2
        )
    if structures:
        metrics["structures"] = structures
    metrics["lakes"] = {
        "count": len(lakes.level_m),
        "endorheic": int(lakes.endorheic.sum()),
        "area_share_of_land": float(lakes.area_m2.sum() / mesh.area_m2[land].sum()),
    }
    check_cancelled(cancellation)
    say(1.0, "Planet relief ready")
    return PlanetResult(
        world, settings, ground.geology, mesh, land, coast, elevation, lakes.flow, forcing,
        ground.regions, ground.calibration, climate, runoff, lakes, volcanoes, volcanic,
        islands, wonders, wonder_m, crater_floor, ice, seeds, metrics, wonder_settings, placed,
        courses,
    )

