# pyright: reportUnknownMemberType=false
"""Read the ground of a history from a completed planet build.

The planet manifest's own hash and the hash of ``planet.npz`` are checked first
(``planet_load.verified_build``), then every field history reads is taken in the type
the planet build stores it in. A planet build without climate gives no ground.
``read_land`` reads what a reader asks of the land at a few nodes, without the mesh.
"""

from pathlib import Path
from typing import Any

import numpy as np
from numpy.lib.npyio import NpzFile
from numpy.typing import NDArray
from scipy.spatial import KDTree  # pyright: ignore[reportMissingTypeStubs]

from map_maker.history.domain.ground import DTYPES, Climate, Ground, GroundMesh, Land, Water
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


def read_land(path: Path, nodes: NDArray[np.int64]) -> Land:
    """The land of the planet build at ``path`` at mesh nodes, a value for each. One field
    is held at a time, and the cells beside a node are those it shares a triangle with."""
    folder, manifest = verified_build(path, ("planet.npz",))
    radius_km = float(manifest["world_frame"]["radius_km"])
    with np.load(folder / "planet.npz", allow_pickle=False) as data:
        xyz: NDArray[np.float64] = data["xyz"].astype(np.float64)
        here = xyz[nodes]
        wanted, row = np.unique(nodes, return_inverse=True)
        slot = np.full(len(xyz), -1, dtype=np.int64)
        del xyz
        slot[wanted] = np.arange(len(wanted))
        triangles: NDArray[Any] = data["triangles"]
        triangles = triangles[(slot[triangles] >= 0).any(axis=1)]
        pairs = np.concatenate([triangles[:, [a, b]] for a in range(3) for b in range(3)])
        pairs = pairs[slot[pairs[:, 0]] >= 0]  # each node is beside itself
        of, beside = slot[pairs[:, 0]], pairs[:, 1]

        def field(name: str) -> NDArray[Any]:
            if name not in data.files:
                raise ValueError(f"The planet build has no field {name}.")
            return data[name]

        def at(name: str) -> NDArray[np.float64]:
            return field(name)[nodes].astype(np.float64)

        height = field("elevation_m")[beside].astype(np.float64)
        high, low = np.full(len(wanted), -np.inf), np.full(len(wanted), np.inf)
        np.maximum.at(high, of, height)
        np.minimum.at(low, of, height)
        lake = np.zeros(len(wanted), dtype=bool)
        np.logical_or.at(lake, of, field("lake")[beside] >= 0)
        coast = at("coast_distance_m") / 1000
        volcano = np.full(len(nodes), np.inf)
        if "volcano_xyz" in data.files:
            active = data["volcano_xyz"][data["volcano_active"]]
            if len(active) and len(nodes):
                tree: Any = KDTree(active)
                volcano = 2 * radius_km * np.arcsin(tree.query(here)[0] / 2)
        rain = at("precipitation_mm")
        return Land(
            river_m3_s=at("discharge_m3_s"),
            coast_km=np.where(coast < 0, np.inf, coast),  # negative: no sea is reached
            lake=lake[row], relief_m=(high - low)[row], volcano_km=volcano,
            warm_c=at("warm_season_c"), cold_c=at("cold_season_c"), rain_mm=rain,
            rain_warm_mm=at("precipitation_warm_half_mm"),
            rain_cold_mm=at("precipitation_cold_half_mm"),
            wet=rain / np.maximum(at("potential_evapotranspiration_mm"), 1.0),
        )
