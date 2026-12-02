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
from map_maker.terrain.adapters.planet_build import (
    AGING_KINDS,
    PLANET_BUILD_SCHEMA,
    PLANET_BUILD_VERSION,
)
from map_maker.terrain.adapters.world_project import read_world_project
from map_maker.terrain.domain.planet import (
    PLANET_FORCING_STAGE_ID,
    PlanetClimateSettings,
    PlanetSettings,
)
from map_maker.terrain.domain.seeds import stage_seed
from map_maker.terrain.pipeline.planet_aging import AgedPatch, Aging
from map_maker.terrain.pipeline.planet_courses import Courses
from map_maker.terrain.pipeline.planet_eruptions import Eruptions
from map_maker.terrain.pipeline.planet_ground import land_mean
from map_maker.terrain.pipeline.planet_ice import IceSheets
from map_maker.terrain.pipeline.planet_mesh import mesh_from_triangles
from map_maker.terrain.pipeline.planet_poles import planet_world
from map_maker.terrain.pipeline.planet_regional import RegionalParent
from map_maker.terrain.pipeline.planet_scarps import Cliffs, Tepuis
from map_maker.terrain.pipeline.planet_small_lakes import small_lake_density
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


def read_planet_parent(path: Path) -> LoadedPlanet:
    """Verify the manifest and output hashes, then rebuild the parent fields."""
    folder, manifest = verified_build(path, ("input.world.json", "planet.npz"))
    claimed = manifest["build_sha256"]
    settings_doc = dict(manifest["settings"])
    climate = PlanetClimateSettings(**settings_doc.pop("climate"))
    settings = PlanetSettings(**settings_doc, climate=climate)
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
        chasm_paths, chasm_depths = paths_from_archive(data, "chasm")
        cliff_paths, cliff_troughs = paths_from_archive(data, "cliff")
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
            wonders=Wonders(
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
            ),
            volcanoes=Volcanoes(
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
            ),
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
        )
        tiles = replace(parent, ice=None)
        if "base_water_surface_m" in data:
            # The planet has wonders: tiles come from the fields it had without them.
            tiles = replace(
                tiles,
                surface_m=np.where(
                    land | data["base_volcanic_island"].astype(bool),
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
    return LoadedPlanet(folder, str(claimed), parent, tiles, str(manifest["base_sha256"]))
