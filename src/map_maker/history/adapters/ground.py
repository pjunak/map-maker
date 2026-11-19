# pyright: reportUnknownMemberType=false
"""Read the ground of a history from a completed planet build.

The planet manifest's own hash and the hash of ``planet.npz`` are checked first
(``planet_load.verified_build``), then every field history reads is taken in the type
the planet build stores it in. A planet build without climate gives no ground.
"""

from pathlib import Path
from typing import Any

import numpy as np
from numpy.lib.npyio import NpzFile
from numpy.typing import NDArray

from map_maker.history.domain.ground import DTYPES, Climate, Ground, GroundMesh, Water
from map_maker.terrain.adapters.planet_load import verified_build
from map_maker.terrain.pipeline.planet_mesh import mesh_from_triangles

CLIMATE_FIELDS = (
    "temperature_c", "warm_season_c", "precipitation_mm", "precipitation_warm_half_mm",
    "potential_evapotranspiration_mm", "koppen", "ice_m",
)


def _field(data: NpzFile, name: str) -> NDArray[Any]:
    if name not in data.files:
        raise ValueError(f"The planet build has no field {name}.")
    array: NDArray[Any] = data[name]
    if array.dtype != DTYPES[name]:
        raise ValueError(
            f"Planet field {name} is stored as {array.dtype}, not {DTYPES[name]}; "
            "history reads the current planet build format."
        )
    return array


def _optional(data: NpzFile, name: str) -> NDArray[Any] | None:
    return _field(data, name) if name in data.files else None


def read_ground(path: Path) -> Ground:
    """The ground of the planet build at ``path`` (its folder or its manifest)."""
    folder, manifest = verified_build(path, ("planet.npz",))
    radius_m = float(manifest["world_frame"]["radius_km"]) * 1000
    with np.load(folder / "planet.npz", allow_pickle=False) as data:
        missing = [name for name in CLIMATE_FIELDS if name not in data.files]
        if missing:
            raise ValueError(
                f"The planet build has no climate ({', '.join(missing)}); build the planet "
                "with climate first."
            )
        mesh = mesh_from_triangles(
            data["xyz"].astype(np.float64), data["triangles"].astype(np.int64), radius_m
        )
        return Ground(
            planet_sha256=str(manifest["build_sha256"]),
            mesh=GroundMesh(
                radius_m, mesh.xyz, mesh.triangles.astype(np.int64), mesh.ptr.astype(np.int64),
                mesh.nbr.astype(np.int64), mesh.length_m, mesh.area_m2,
            ),
            land=_field(data, "land"),
            elevation_m=_field(data, "elevation_m"),
            coast_distance_m=_field(data, "coast_distance_m"),
            water=Water(
                _field(data, "receiver"), _field(data, "lake"), _field(data, "lake_endorheic"),
                _field(data, "discharge_m3_s"),
            ),
            climate=Climate(*(_field(data, name) for name in CLIMATE_FIELDS)),
            basin_depth_m=_optional(data, "basin_depth_m"),
            flood_basalt=_optional(data, "flood_basalt"),
        )
