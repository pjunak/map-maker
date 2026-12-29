"""A planet's ground: mesh -> forcing -> erosion -> climate coupling, before wonders.

The ground is what a planet build spends most of its time on, and what the finishing
pass (``planet.py``: wonders, lakes, ice, the sea floor) starts from (ADR-0097). It is
made here, apart from that pass, so that a ground kept between runs stays valid while
the finishing code changes (ADR-0188): ``GROUND_SOURCES`` lists every source that can
run while a ground is made, and this module must not import the finishing pass.
"""

from dataclasses import dataclass, replace
from functools import partial
from time import perf_counter

import numpy as np
from numpy.typing import NDArray
from scipy.spatial import KDTree  # pyright: ignore[reportMissingTypeStubs]

from map_maker.terrain.domain.planet import (
    PLANET_FORCING_STAGE_ID,
    PLANET_HIGHLANDS_STAGE_ID,
    PLANET_INITIAL_STAGE_ID,
    PLANET_MESH_STAGE_ID,
    PLANET_PLAINS_STAGE_ID,
    PLANET_SEA_FLOOR_STAGE_ID,
    PLANET_STITCH_STAGE_ID,
    PLANET_VOLCANISM_STAGE_ID,
    PlanetSettings,
)
from map_maker.terrain.domain.seeds import stage_seed
from map_maker.terrain.domain.world_geology import WorldGeologyRecipe
from map_maker.terrain.pipeline.control import (
    CancellationToken,
    ProgressCallback,
    cancellable_progress,
    check_cancelled,
)
from map_maker.terrain.pipeline.planet_climate import (
    Climate,
    downscale_climate,
    simulate_climate,
    snowline_m,
)
from map_maker.terrain.pipeline.planet_courses import (
    COURSE_APART_SPACINGS,
    DrawnCourse,
    PlacedCourses,
    carry_through_lakes,
    place_courses,
    resolve_courses,
)
from map_maker.terrain.pipeline.planet_drawn_lakes import (
    LakeOutlet,
    PlacedLakes,
    place_lakes,
    resolve_lakes,
)
from map_maker.terrain.pipeline.planet_evolution import (
    CalibratedRelief,
    RegionRecord,
    StepCallback,
    calibrated_relief,
)
from map_maker.terrain.pipeline.planet_forcing import (
    Forcing,
    GeologyRegions,
    coast_distance,
    delta_plains,
    fill_basins,
    geology_regions,
    land_on_mesh,
    settled_forcing,
)
from map_maker.terrain.pipeline.planet_ice import glacial_cover
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, build_mesh, sample_field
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
    resolve_ranges,
)
from map_maker.terrain.pipeline.planet_sea_areas import SeaAreas, sea_areas, sea_regions_on_mesh
from map_maker.terrain.pipeline.planet_stitch import ReliefLibrary, StitchRecord, stitch_relief
from map_maker.terrain.pipeline.planet_volcanism import (
    Volcanoes,
    place_volcanoes,
)
from map_maker.terrain.pipeline.world import WorldMap
from map_maker.terrain.pipeline.world_geology import resolve_seas

type F64 = NDArray[np.float64]
type B = NDArray[np.bool_]

# Share of a base planet's progress that making its ground takes.
GROUND_SHARE = 0.94
# Every package source that can run while a ground is made: this module and all it
# imports, directly or through others, with the domain types as a whole. A kept ground
# is valid while these are unchanged (ADR-0188). tests/test_build_identity.py fails when
# the list and the imports differ. Add a module only when the ground needs it: each
# entry is one more file whose edits make kept grounds unusable.
GROUND_SOURCES = (
    "__init__.py",
    "terrain/domain/",
    "terrain/pipeline/__init__.py",
    "terrain/pipeline/control.py",
    "terrain/pipeline/planet_circulation.py",
    "terrain/pipeline/planet_climate.py",
    "terrain/pipeline/planet_coast.py",
    "terrain/pipeline/planet_courses.py",
    "terrain/pipeline/planet_drawn_lakes.py",
    "terrain/pipeline/planet_evolution.py",
    "terrain/pipeline/planet_forcing.py",
    "terrain/pipeline/planet_ground.py",
    "terrain/pipeline/planet_highlands.py",
    "terrain/pipeline/planet_ice.py",
    "terrain/pipeline/planet_kernels.py",
    "terrain/pipeline/planet_koppen.py",
    "terrain/pipeline/planet_lakes.py",
    "terrain/pipeline/planet_mesh.py",
    "terrain/pipeline/planet_noise.py",
    "terrain/pipeline/planet_orographic.py",
    "terrain/pipeline/planet_poles.py",
    "terrain/pipeline/planet_ranges.py",
    "terrain/pipeline/planet_sea_areas.py",
    "terrain/pipeline/planet_stitch.py",
    "terrain/pipeline/planet_tectonics.py",
    "terrain/pipeline/planet_volcanism.py",
    "terrain/pipeline/wonder_geometry.py",
    "terrain/pipeline/world.py",
    "terrain/pipeline/world_geology.py",
)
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
    eroded_m: F64  # relief the climate was made on: from erosion, or stitched over it
    ground_m: F64  # with filled sediment basins where eroded, before volcanoes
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
    stitch: StitchRecord | None = None  # which patch of Earth lies where (stitched relief)


def generate_ground(
    world: WorldMap,
    settings: PlanetSettings,
    geology: WorldGeologyRecipe | None = None,
    progress: ProgressCallback | None = None,
    *,
    cancellation: CancellationToken | None = None,
    library: ReliefLibrary | None = None,
) -> PlanetGround:
    """A planet's ground: mesh, forcing, erosion, climate and the ordinary volcanoes.

    Progress runs from 0 to ``GROUND_SHARE``; the finishing pass takes the rest.
    ``library`` is what stitched relief is made from; eroded relief needs none.
    """
    if settings.relief == "stitched" and library is None:
        raise ValueError("Stitched relief needs the library of Earth's relief.")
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
            PLANET_HIGHLANDS_STAGE_ID,
            PLANET_INITIAL_STAGE_ID,
            PLANET_VOLCANISM_STAGE_ID,
            PLANET_PLAINS_STAGE_ID,
            PLANET_SEA_FLOOR_STAGE_ID,
            *((PLANET_STITCH_STAGE_ID,) if settings.relief == "stitched" else ()),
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
    relief_m: F64 | None = None
    stitch: StitchRecord | None = None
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
            seed=seeds[PLANET_FORCING_STAGE_ID],
            highland_seed=seeds[PLANET_HIGHLANDS_STAGE_ID], erodibility=settings.erodibility,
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
        relief_m = result.run.elevation
        if final and settings.relief == "stitched":
            assert library is not None
            say(start + relief_share / phases, "Stitching Earth's relief over the broad heights")
            basins = settled_forcing(result.forcing, relief_m).basin_depth_m
            plains = relief_m if basins is None else fill_basins(  # asks for smooth patches
                mesh, water, relief_m, basins, seeds[PLANET_PLAINS_STAGE_ID],
                delta_plains(mesh, water, relief_m),
            )
            stitched = stitch_relief(
                mesh, land, coast, plains, library, seeds[PLANET_STITCH_STAGE_ID],
                lambda done, total: check_cancelled(cancellation),
            )
            relief_m = np.where(land, stitched.height_m, relief_m)
            stitch = stitched.record
        if passes == 0:
            break
        say(start + relief_share / phases, "Simulating climate")
        climate = simulate(inputs, np.where(inputs.land, relief_m, 0.0))
        if final:
            break
        mean_runoff = land_mean(climate.runoff_mm, inputs.mesh.area_m2, inputs.land)
        # Relative runoff weights drainage area, weakly; a floor keeps rare floods in deserts.
        relative = np.maximum(climate.runoff_mm / max(mean_runoff, 1e-9), RUNOFF_WEIGHT_FLOOR)
        weight = relative**RUNOFF_EROSION_EXPONENT
        runoff_field = (
            inputs.mesh, weight / land_mean(weight, inputs.mesh.area_m2, inputs.land)
        )
    assert result is not None and relief_m is not None
    say(GROUND_SHARE, "Filling lakes")
    evolved = relief_m
    forcing = settled_forcing(result.forcing, result.run.elevation)
    if forcing.basin_depth_m is not None:
        # Delta plains are held as sediment basins at every level, like the others.
        delta = delta_plains(mesh, water, evolved)
        if settings.relief == "eroded":  # Earth's patches bring their own plains
            evolved = fill_basins(
                mesh, water, evolved, forcing.basin_depth_m, seeds[PLANET_PLAINS_STAGE_ID],
                delta,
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
            fine, climate_inputs, evolved, relief_m, climate, settings, cancellation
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
    return PlanetGround(
        world, settings, geology, mesh, land, coast, forcing, regions, calibration,
        climate, runoff, relief_m, evolved, volcanoes, seeds, glaciated, seas,
        drawn, fine.courses,
        tuple(m.courses for m in (coarse, coupling) if m is not None and m.courses is not None),
        fine.lakes, outlets, ranges, stitch,
    )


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
