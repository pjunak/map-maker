# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Reopen a completed planet build as a verified parent for regional detail.

A build gives two parents (ADR-0097): the planet as built, which regional windows
draw, and the planet without wonders, which regional tiles are enriched from.
"""

import itertools
import json
from collections.abc import Mapping
from dataclasses import dataclass, replace
from hashlib import sha256
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

from map_maker.terrain.adapters.build_identity import canonical_json, file_sha256
from map_maker.terrain.adapters.map_views import THEMES, theme_file
from map_maker.terrain.adapters.planet_build import (
    AGING_KINDS,
    PLANET_BUILD_SCHEMA,
    PLANET_BUILD_VERSION,
)
from map_maker.terrain.adapters.world_geology import read_geology
from map_maker.terrain.adapters.world_project import read_world_project
from map_maker.terrain.adapters.world_wonders import read_wonders
from map_maker.terrain.domain.planet import (
    PLANET_FORCING_STAGE_ID,
    PLANET_RELIEF_ALGORITHM,
    PlanetClimateSettings,
    PlanetSettings,
)
from map_maker.terrain.domain.seeds import stage_seed
from map_maker.terrain.domain.wonders import WonderSettings
from map_maker.terrain.pipeline.planet import PlanetResult
from map_maker.terrain.pipeline.planet_aging import AgedPatch, Aging
from map_maker.terrain.pipeline.planet_climate import Climate
from map_maker.terrain.pipeline.planet_courses import Courses
from map_maker.terrain.pipeline.planet_eruptions import Eruptions
from map_maker.terrain.pipeline.planet_evolution import FlowState, RegionRecord
from map_maker.terrain.pipeline.planet_forcing import Forcing
from map_maker.terrain.pipeline.planet_ground import land_mean
from map_maker.terrain.pipeline.planet_ice import IceSheets
from map_maker.terrain.pipeline.planet_kernels import downstream_order
from map_maker.terrain.pipeline.planet_lakes import Lakes
from map_maker.terrain.pipeline.planet_mesh import mesh_from_triangles
from map_maker.terrain.pipeline.planet_poles import planet_world
from map_maker.terrain.pipeline.planet_regional import RegionalParent
from map_maker.terrain.pipeline.planet_scarps import Cliffs, Tepuis
from map_maker.terrain.pipeline.planet_small_lakes import small_lake_density
from map_maker.terrain.pipeline.planet_stitch import StitchRecord
from map_maker.terrain.pipeline.planet_tectonics import plate_tectonics
from map_maker.terrain.pipeline.planet_volcanism import Volcanoes
from map_maker.terrain.pipeline.planet_waters import Forks, Oases
from map_maker.terrain.pipeline.planet_wonders import Chasms, Craters, Wonders
from map_maker.terrain.pipeline.world import prepare_world_map

type F64 = NDArray[np.float64]

MAX_MANIFEST_BYTES = 8 * 1024 * 1024


@dataclass(frozen=True)
class LoadedPlanet:
    path: Path
    build_sha256: str
    parent: RegionalParent  # the planet as built, with its wonders
    tiles: RegionalParent  # the planet without wonders, for regional tiles
    base_sha256: str  # identity of the planet without wonders; tiles are cached under it


def verified_build(path: Path, files: tuple[str, ...]) -> tuple[Path, dict[str, Any]]:
    """The build folder and its manifest, after checking the build hash and ``files``."""
    manifest_path = path / "manifest.json" if path.is_dir() else path
    folder = manifest_path.parent
    if not manifest_path.is_file():
        raise ValueError(f"{path} is not a completed planet build: it has no manifest.json.")
    raw = manifest_path.read_bytes()
    if len(raw) > MAX_MANIFEST_BYTES:
        raise ValueError("Planet manifest is too large.")
    manifest = json.loads(raw)
    if (
        manifest.get("schema") != PLANET_BUILD_SCHEMA
        or manifest.get("version") != PLANET_BUILD_VERSION
    ):
        raise ValueError("Not a current planet build; generate the planet again.")
    claimed = manifest.pop("build_sha256", None)
    if sha256(canonical_json(manifest)).hexdigest() != claimed:
        raise ValueError("Planet manifest does not match its build hash.")
    manifest["build_sha256"] = claimed
    for name in files:
        record = manifest["outputs"].get(name)
        if record is None:
            raise ValueError(f"This planet build has no {name}.")
        if file_sha256(folder / name) != record["sha256"]:
            raise ValueError(f"Planet build file {name} is missing or changed.")
    return folder, manifest


def paths_from_archive(
    data: Mapping[str, NDArray[Any]], name: str
) -> tuple[tuple[F64, ...], tuple[F64, ...]]:
    """Paths and their per-vertex profiles, split at the archived offsets."""
    spans = tuple(itertools.pairwise(data[f"{name}_offsets"].tolist()))
    return (
        tuple(data[f"{name}_xyz"][a:b].astype(np.float64) for a, b in spans),
        tuple(data[f"{name}_profile"][a:b].astype(np.float64) for a, b in spans),
    )


def courses_from_archive(data: Mapping[str, NDArray[Any]]) -> Courses | None:
    """The build's drawn rivers (ADR-0183); None for a build without any."""
    if "course_id" not in data:
        return None
    nodes = data["course_nodes"].astype(np.int64)
    return Courses(
        tuple(str(v) for v in data["course_id"]),
        tuple(str(v) for v in data["course_name"]),
        tuple(nodes[a:b] for a, b in itertools.pairwise(data["course_offsets"].tolist())),
        tuple(bool(v) for v in data["course_enforced"]),
        tuple(int(v) for v in data["course_drawn_nodes"]),
        held_length=(
            tuple(int(v) for v in data["course_held_nodes"])
            if "course_held_nodes" in data else ()
        ),
    )


def stitch_from_archive(data: Mapping[str, NDArray[Any]]) -> StitchRecord | None:
    """Which patch of Earth lies where; None for a build of eroded relief."""
    if "stitch_centre" not in data:
        return None
    return StitchRecord(
        data["stitch_centre"].astype(np.float64).reshape(-1, 3),
        data["stitch_patch"].astype(np.int64), data["stitch_position"].astype(np.int64),
        data["stitch_block"].astype(np.int16), data["stitch_share"].astype(np.float32),
        data["stitch_base_m"].astype(np.float64),
    )


def wonders_from_archive(data: Mapping[str, NDArray[Any]]) -> Wonders:
    """The build's wonders."""
    chasm_paths, chasm_depths = paths_from_archive(data, "chasm")
    cliff_paths, cliff_troughs = paths_from_archive(data, "cliff")
    return Wonders(
        Craters(
            data["crater_xyz"].astype(np.float64).reshape(-1, 3),
            data["crater_radius_m"].astype(np.float64),
            data["crater_depth_m"].astype(np.float64),
        ),
        Chasms(chasm_paths, data["chasm_width_m"].astype(np.float64), chasm_depths),
        Cliffs(cliff_paths, data["cliff_height_m"].astype(np.float64), cliff_troughs),
        Tepuis(
            data["tepui_xyz"].astype(np.float64).reshape(-1, 3),
            data["tepui_radius_m"].astype(np.float64),
            data["tepui_height_m"].astype(np.float64),
            data["tepui_aspect"].astype(np.float64),
            data["tepui_azimuth"].astype(np.float64),
        ),
        Eruptions(
            paths_from_archive(data, "lava")[0],
            data["lava_width_m"].astype(np.float64),
            data["lava_fresh"].astype(np.float64),
            data["vent_xyz"].astype(np.float64).reshape(-1, 3),
            data["vent_radius_m"].astype(np.float64),
            data["plume_azimuth"].astype(np.float64),
            data["plume_length_m"].astype(np.float64),
        ),
        Oases(
            data["oasis_xyz"].astype(np.float64).reshape(-1, 3),
            data["oasis_radius_m"].astype(np.float64),
        ),
        Forks(
            data["fork_split_xyz"].astype(np.float64).reshape(-1, 3),
            data["fork_branch_xyz"].astype(np.float64).reshape(-1, 3),
            data["fork_discharge_m3_s"].astype(np.float64),
            data["fork_area_m2"].astype(np.float64),
        ),
        Aging(tuple(
            AgedPatch(
                xyz, relief, float(spacing), float(age),
                centre.astype(np.float64), float(reach), AGING_KINDS[int(kind)],
                tuple(int(m) for m in data["aging_members"][a:b]),
            )
            for xyz, relief, spacing, age, centre, reach, kind, (a, b) in zip(
                *paths_from_archive(data, "aging"), data["aging_spacing_m"],
                data["aging_age_myr"], data["aging_centre"].reshape(-1, 3),
                data["aging_reach_m"], data["aging_kind"],
                itertools.pairwise(data["aging_member_offsets"].tolist()),
                strict=True,
            )
        )),
    )


def volcanoes_from_archive(data: Mapping[str, NDArray[Any]]) -> Volcanoes:
    """The build's volcanoes."""
    return Volcanoes(
        data["volcano_xyz"].astype(np.float64),
        data["volcano_height_m"].astype(np.float64),
        data["volcano_radius_m"].astype(np.float64),
        data["volcano_kind"].astype(np.int64),
        data["volcano_setting"].astype(np.int64),
        data["volcano_active"].astype(bool),
        data["volcano_age_myr"].astype(np.float64),
        data["volcano_caldera_radius_m"].astype(np.float64),
        data["volcano_caldera_depth_m"].astype(np.float64),
        data["volcano_summit_m"].astype(np.float64),
        data["volcano_emergent"].astype(bool),
    )


def _settings(manifest: Mapping[str, Any]) -> PlanetSettings:
    document = dict(manifest["settings"])
    climate = PlanetClimateSettings(**document.pop("climate"))
    return PlanetSettings(**document, climate=climate)


def _without_wonders(
    parent: RegionalParent, data: Mapping[str, NDArray[Any]]
) -> RegionalParent:
    """The parent tiles are enriched from: ``parent`` without ice and wonders."""
    tiles = replace(parent, ice=None)
    if "base_water_surface_m" not in data:
        return tiles
    # The planet has wonders: tiles come from the fields it had without them.
    return replace(
        tiles,
        surface_m=np.where(
            parent.land | data["base_volcanic_island"].astype(bool),
            data["base_water_surface_m"].astype(np.float64),
            0.0,
        ),
        receiver=data["base_receiver"].astype(np.int64),
        area_m2=data["base_contributing_area_m2"].astype(np.float64),
        lake=data["base_lake"].astype(np.int64),
        lake_level_m=data["base_lake_level_m"].astype(np.float64),
        lake_endorheic=data["base_lake_endorheic"].astype(bool),
        volcanic_m=data["base_volcanic_m"].astype(np.float64),
        wonder_m=None,
        wonders=None,
        crater_floor_m=None,
    )


def read_planet_parent(path: Path) -> LoadedPlanet:
    """Verify the manifest and output hashes, then rebuild the parent fields."""
    folder, manifest = verified_build(path, ("input.world.json", "planet.npz"))
    claimed = manifest["build_sha256"]
    settings = _settings(manifest)
    world = planet_world(
        prepare_world_map(read_world_project(folder / "input.world.json")), settings.seed
    )
    radius_m = float(manifest["world_frame"]["radius_km"]) * 1000
    with np.load(folder / "planet.npz", allow_pickle=False) as data:
        mesh = mesh_from_triangles(
            data["xyz"].astype(np.float64), data["triangles"].astype(np.int64), radius_m
        )
        land = data["land"].astype(bool)
        mean_runoff = (
            land_mean(data["runoff_mm"].astype(np.float64), mesh.area_m2, land)
            if "runoff_mm" in data
            else None
        )
        parent = RegionalParent(
            world=world,
            settings=settings,
            mesh=mesh,
            land=land,
            surface_m=np.where(
                land | data["volcanic_island"].astype(bool),
                data["water_surface_m"].astype(np.float64),
                0.0,
            ),
            steady_uplift=data["steady_uplift_m_per_yr"].astype(np.float64),
            pulse_uplift=data["pulse_uplift_m_per_yr"].astype(np.float64),
            erodibility=data["erodibility"].astype(np.float64),
            runoff_weight=(
                data["runoff_weight"].astype(np.float64) if "runoff_weight" in data else None
            ),
            receiver=data["receiver"].astype(np.int64),
            area_m2=data["contributing_area_m2"].astype(np.float64),
            temperature_c=(
                data["temperature_c"].astype(np.float64) if "temperature_c" in data else None
            ),
            precipitation_mm=(
                data["precipitation_mm"].astype(np.float64) if "precipitation_mm" in data else None
            ),
            warm_season_c=(
                data["warm_season_c"].astype(np.float64) if "warm_season_c" in data else None
            ),
            coast_m=data["coast_distance_m"].astype(np.float64),
            sea_floor_m=np.where(land, 0.0, data["elevation_m"].astype(np.float64)),
            basin_depth_m=(
                data["basin_depth_m"].astype(np.float64) if "basin_depth_m" in data else None
            ),
            volcanic_m=data["volcanic_m"].astype(np.float64),
            wonder_m=data["wonder_m"].astype(np.float64),
            crater_floor_m=data["crater_floor_m"].astype(np.float64),
            ice=(
                IceSheets(
                    data["ice_m"].astype(np.float64), data["ice_balance_m"].astype(np.float64)
                )
                if "ice_m" in data
                else None
            ),
            wonders=wonders_from_archive(data),
            volcanoes=volcanoes_from_archive(data),
            lake=data["lake"].astype(np.int64),
            lake_level_m=data["lake_level_m"].astype(np.float64),
            lake_endorheic=data["lake_endorheic"].astype(bool),
            wind_east=(
                data["wind_east_m_s"].astype(np.float64) if "wind_east_m_s" in data else None
            ),
            wind_north=(
                data["wind_north_m_s"].astype(np.float64) if "wind_north_m_s" in data else None
            ),
            flood_basalt=(
                data["flood_basalt"].astype(np.float64) if "flood_basalt" in data else None
            ),
            precip_warm_mm=(
                data["precipitation_warm_half_mm"].astype(np.float64)
                if "precipitation_warm_half_mm" in data
                else None
            ),
            small_lake_density=(
                small_lake_density(
                    mesh, land, data["elevation_m"].astype(np.float64),
                    data["warm_season_c"].astype(np.float64),
                    data["precipitation_mm"].astype(np.float64),
                    data["potential_evapotranspiration_mm"].astype(np.float64),
                    data["ice_m"].astype(np.float64) if "ice_m" in data else None,
                    stage_seed(settings.seed, PLANET_FORCING_STAGE_ID),
                )
                if "warm_season_c" in data and "potential_evapotranspiration_mm" in data
                else None
            ),
            mean_runoff_mm=mean_runoff,
            present_weight=(
                None
                if mean_runoff is None
                else np.maximum(data["runoff_mm"].astype(np.float64), 0.0) / max(mean_runoff, 1e-9)
            ),
            courses=courses_from_archive(data),
            stitch=stitch_from_archive(data),
        )
        tiles = _without_wonders(parent, data)
    return LoadedPlanet(folder, str(claimed), parent, tiles, str(manifest["base_sha256"]))


@dataclass(frozen=True)
class StoredMaps:
    """The map pictures of a build, and what tells how much opening it takes."""

    nodes: int  # of the planet's mesh
    width: int  # of the pictures, in pixels
    files: dict[str, Path]  # by theme label


def stored_maps(path: Path) -> StoredMaps:
    """The verified map pictures of a build."""
    _, manifest = verified_build(path, ())
    names = {theme.label: theme_file(theme) for theme in THEMES
             if theme_file(theme) in manifest["outputs"]}
    folder, manifest = verified_build(path, tuple(names.values()))
    return StoredMaps(
        int(manifest["settings"]["nodes"]), int(manifest["raster"]["width"]),
        {label: folder / name for label, name in names.items()},
    )


@dataclass(frozen=True)
class OpenedPlanet:
    """A stored planet as a result that maps, readouts and regional windows can use.

    A build does not keep the ground its wonder pass starts from, so an opened planet
    cannot take other wonders. Plates are worked out again, and only for a build of the
    current relief (else None, and the maps that need them are not offered).
    """

    path: Path
    build_sha256: str
    base_sha256: str
    result: PlanetResult
    tiles: RegionalParent  # the planet without wonders, for regional tiles
    inputs: dict[str, str | None]
    runtime: dict[str, object]


def read_planet_result(path: Path) -> OpenedPlanet:
    """Verify a build and rebuild its planet from the archived fields."""
    # A build lists the geology and wonders it was made with; they are checked too.
    _, listed = verified_build(path, ())
    optional = tuple(
        name for name in ("input.geology.json", "input.wonders.json") if name in listed["outputs"]
    )
    folder, manifest = verified_build(path, ("input.world.json", "planet.npz", *optional))
    settings = _settings(manifest)
    project = read_world_project(folder / "input.world.json")
    world = planet_world(prepare_world_map(project), settings.seed)
    radius_m = float(manifest["world_frame"]["radius_km"]) * 1000
    seeds = {str(name): int(seed) for name, seed in manifest["stage_seeds"].items()}
    with np.load(folder / "planet.npz", allow_pickle=False) as data:

        def field(name: str) -> F64:
            return data[name].astype(np.float64)

        def optional_field(name: str) -> F64 | None:
            return field(name) if name in data else None

        mesh = mesh_from_triangles(field("xyz"), data["triangles"].astype(np.int64), radius_m)
        land = data["land"].astype(bool)
        coast = field("coast_distance_m")
        coast = np.where(coast < 0, np.inf, coast)
        elevation = field("elevation_m")
        water_surface = field("water_surface_m")
        receiver = data["receiver"].astype(np.int64)
        drains = receiver >= 0  # sea nodes and closed lakes' sinks drain nowhere
        chord = np.linalg.norm(mesh.xyz - mesh.xyz[np.maximum(receiver, 0)], axis=1)
        flow = FlowState(
            np.where(land, water_surface, 0.0),
            receiver,
            np.where(drains, 2 * np.arcsin(np.minimum(chord / 2, 1.0)) * radius_m, 0.0),
            downstream_order(receiver, ~drains),
            field("contributing_area_m2"),
        )
        lake = data["lake"].astype(np.int64)
        levels = field("lake_level_m")
        wet = lake >= 0
        lakes = Lakes(
            lake, levels, data["lake_endorheic"].astype(bool),
            np.bincount(lake[wet], mesh.area_m2[wet], len(levels)),
            np.full(len(levels), np.nan),  # inflows are not archived
            np.where(land, elevation, 0.0), np.where(land, water_surface, 0.0), flow,
            field("discharge_m3_s"),
        )
        climate = None
        if "temperature_c" in data:
            unkept = np.zeros((2, 0))  # seasonal winds only shape the climate itself
            climate = Climate(
                field("temperature_c"), field("warm_season_c"), field("cold_season_c"),
                field("wind_east_m_s"), field("wind_north_m_s"), field("precipitation_mm"),
                field("potential_evapotranspiration_mm"), field("runoff_mm"),
                field("continentality"), field("precipitation_warm_half_mm"),
                field("precipitation_cold_half_mm"), data["koppen"], unkept, unkept,
            )
        current = manifest["algorithms"]["relief"] == PLANET_RELIEF_ALGORITHM
        forcing = Forcing(
            field("steady_uplift_m_per_yr"), field("pulse_uplift_m_per_yr"),
            field("erodibility"), land, optional_field("basin_depth_m"),
            plate_tectonics(mesh, land, coast, seeds[PLANET_FORCING_STAGE_ID])
            if current else None,
            optional_field("flood_basalt"),
        )
        wonder_settings = manifest["wonder_settings"]
        result = PlanetResult(
            world, settings,
            read_geology(folder / "input.geology.json")[0]
            if "input.geology.json" in optional else None,
            mesh, land, coast, elevation, flow, forcing, None,
            tuple(
                tuple(RegionRecord(**record) for record in iteration)
                for iteration in manifest["calibration"]
            ),
            climate, optional_field("runoff_weight"), lakes, volcanoes_from_archive(data),
            field("volcanic_m"), data["volcanic_island"].astype(bool),
            wonders_from_archive(data), field("wonder_m"), field("crater_floor_m"),
            IceSheets(field("ice_m"), field("ice_balance_m"))
            if "ice_m" in data else IceSheets.none(mesh.size),
            seeds, dict(manifest["metrics"]),
            WonderSettings(tuple(wonder_settings["random"]), wonder_settings["age_myr"]),
            read_wonders(folder / "input.wonders.json")[0]
            if "input.wonders.json" in optional else None,
            courses_from_archive(data), stitch_from_archive(data),
        )
        tiles = _without_wonders(RegionalParent.from_result(result), data)
    return OpenedPlanet(
        folder, str(manifest["build_sha256"]), str(manifest["base_sha256"]), result, tiles,
        dict(manifest["inputs"]), dict(manifest["runtime"]),
    )
