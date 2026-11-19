"""A small synthetic world shared by the tests of history: 3,000 nodes of a sphere
with one large continent, warm in the middle and dry in the west."""

from typing import Any

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain.ground import Climate, Ground, GroundMesh, Water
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
