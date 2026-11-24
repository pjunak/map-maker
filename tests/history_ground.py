"""A small synthetic world shared by the tests of history: 3,000 nodes of a sphere
with one large continent, warm in the middle and dry in the west; and a planet build
written from a ground, as history reads it."""

from hashlib import sha256
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain.ground import Climate, Ground, GroundMesh, Water
from map_maker.terrain.adapters.build_identity import canonical_json, file_sha256
from map_maker.terrain.adapters.planet_build import PLANET_BUILD_SCHEMA, PLANET_BUILD_VERSION
from map_maker.terrain.pipeline.planet_mesh import build_mesh

RADIUS_M = 6_000_000.0


def synthetic_ground(nodes: int = 3000) -> Ground:
    """A world with one large continent, warm in the middle, dry in the west."""
    mesh = build_mesh(nodes, RADIUS_M, seed=5)
    x, y, z = mesh.xyz.T
    land = z > -0.3
    temperature = 25 - 30 * z**2
    rain = 300 + 1200 * (0.5 + 0.5 * x)

    def f32(values: NDArray[Any]) -> NDArray[np.float32]:
        return np.asarray(values, dtype=np.float32)

    return Ground(
        planet_sha256="b" * 64,
        mesh=GroundMesh(RADIUS_M, mesh.xyz, mesh.triangles, mesh.ptr, mesh.nbr, mesh.length_m,
                        mesh.area_m2),
        land=land,
        elevation_m=f32(np.where(land, 300 * (1 + y), -2000)),
        coast_distance_m=f32(np.abs(z + 0.3) * RADIUS_M),
        water=Water(np.full(nodes, -1, np.int32), np.full(nodes, -1, np.int32),
                    np.zeros(0, dtype=bool), f32(np.zeros(nodes))),
        climate=Climate(f32(temperature), f32(temperature + 8), f32(rain), f32(rain),
                        f32(np.full(nodes, 900.0)), np.full(nodes, 3, np.int8),
                        f32(np.where(z > 0.95, 100.0, 0.0))),
        basin_depth_m=None,
        flood_basalt=None,
    )


def write_planet(folder: Path, ground: Ground, *, climate: bool = True) -> Path:
    """A planet build in the new folder ``folder`` with the fields history reads of
    ``ground``; its build hash is that of its own manifest."""
    folder.mkdir()
    mesh = ground.mesh
    arrays: dict[str, NDArray[Any]] = {
        "xyz": mesh.xyz.astype("<f8"),
        "triangles": mesh.triangles.astype("<i4"),
        "land": ground.land,
        "elevation_m": ground.elevation_m,
        "coast_distance_m": ground.coast_distance_m,
        "receiver": ground.water.receiver,
        "lake": ground.water.lake,
        "lake_endorheic": ground.water.lake_endorheic,
        "discharge_m3_s": ground.water.discharge_m3_s,
        "contributing_area_m2": np.ones(mesh.size),
    }
    if climate:
        arrays |= {name: getattr(ground.climate, name) for name in (
            "temperature_c", "warm_season_c", "precipitation_mm", "precipitation_warm_half_mm",
            "potential_evapotranspiration_mm", "koppen", "ice_m",
        )}
    with (folder / "planet.npz").open("xb") as stream:
        np.savez_compressed(stream, allow_pickle=False, **arrays)
    manifest: dict[str, object] = {
        "schema": PLANET_BUILD_SCHEMA,
        "version": PLANET_BUILD_VERSION,
        "world_frame": {"radius_km": mesh.radius_m / 1000},
        "outputs": {"planet.npz": {"sha256": file_sha256(folder / "planet.npz")}},
    }
    manifest["build_sha256"] = sha256(canonical_json(manifest)).hexdigest()
    (folder / "manifest.json").write_bytes(canonical_json(manifest))
    return folder
