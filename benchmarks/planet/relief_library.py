# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Make the library of Earth's relief that planets are stitched from (ADR-0193).

    python tools/heavy.py -- python -m benchmarks.planet.relief_library EARTH HEIGHTS OUTPUT

Writes the patches and the same ground at regional spacings (``earth_ground``) into the
folder ``OUTPUT``. ``HEIGHTS`` is ETOPO 2022 at 30 arc seconds. ``EARTH`` holds Earth's
land on a planet mesh (``xyz``, ``elevation_m``, ``land``, ``coast_distance_m``, ``ice``),
sampled from ETOPO 2022 as the hypsometry report describes. Patches lie on land free of ice
sheets. Rare ground (high, or rough for its height) is drawn more often than its area, so
that a small library still offers a choice there. Takes 1.5 minutes and 3 GiB.
"""

import argparse
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from numpy.typing import NDArray
from scipy.spatial import KDTree

from benchmarks.planet.earth_ground import base_grid, write_ground
from map_maker.terrain.adapters.build_identity import file_sha256
from map_maker.terrain.adapters.relief_library import GROUND, LIBRARY, write_relief_library
from map_maker.terrain.pipeline.planet_mesh import (
    SphereMesh,
    build_mesh,
    land_smoother,
    sample_field,
)
from map_maker.terrain.pipeline.planet_stitch import (
    BLOCK,
    BROAD_M,
    COARSE,
    COAST_KM,
    HEIGHT_M,
    ROUGH_HEIGHT_M,
    ReliefLibrary,
    block_points,
    cell_offsets,
    coastal_fall,
    median_roughness,
)

type F64 = NDArray[np.float64]
type B = NDArray[np.bool_]

EARTH_RADIUS_M = 6371e3
PATCHES = 1500
SEED = 20261229
# Reading heights between Earth's nodes takes a quarter of their steepest slopes; this much
# of each node's height above its neighbours gives them back.
SHARPENING = 0.55


def fall_table(height: F64, broad: F64, coast_m: F64, area: F64, use: B) -> F64:
    """Mean height over broad height by coast distance and broad height."""
    table = np.ones((len(COAST_KM) - 1, len(HEIGHT_M) - 1))
    row = np.digitize(coast_m / 1e3, COAST_KM) - 1
    column = np.digitize(broad, HEIGHT_M) - 1
    for i in range(table.shape[0]):
        for j in range(table.shape[1]):
            here = use & (row == i) & (column == j)
            if here.sum() > 200:
                table[i, j] = (height * area)[here].sum() / (broad * area)[here].sum()
    return table


def sharpened(mesh: SphereMesh, values: F64) -> F64:
    count = np.diff(mesh.ptr)
    source = np.repeat(np.arange(mesh.size), count)
    around = np.bincount(source, values[mesh.nbr], mesh.size) / count
    return values + SHARPENING * (values - around)


def chosen_centres(
    broad: F64, rough: F64, use: B, count: int, rng: np.random.Generator
) -> NDArray[np.int64]:
    """Land nodes, each kind of ground drawn by the square root of its area."""
    nodes = np.flatnonzero(use)
    kind = (
        np.digitize(broad[nodes], [100, 200, 400, 700, 1100, 1700, 2600, 3800]) * 10
        + np.digitize(rough[nodes], [30, 60, 100, 160, 250, 400, 600, 800])
    )
    share = 1 / np.sqrt(np.bincount(kind)[kind])
    return rng.choice(nodes, count, replace=False, p=share / share.sum())


@dataclass(frozen=True)
class Earth:
    """Earth's land on a planet mesh, and the base its patches are measured from."""

    mesh: SphereMesh
    land: B
    use: B  # land free of ice sheets
    height_m: F64
    broad_m: F64
    rough_m: F64
    fall: F64
    base_m: F64


def read_earth(path: Path) -> Earth:
    with np.load(path) as z:
        nodes = z["xyz"].astype(np.float64)
        land = z["land"].astype(bool)
        height = np.where(land, np.maximum(z["elevation_m"].astype(np.float64), 0), 0.0)
        coast = z["coast_distance_m"].astype(np.float64)
        use = land & ~(z["ice"] > 0)
    mesh = build_mesh(len(nodes), EARTH_RADIUS_M, 1)
    if not np.allclose(mesh.xyz, nodes, atol=1e-6):
        raise SystemExit("Earth's nodes are not the mesh this tool expects.")
    spread = land_smoother(mesh, land, BROAD_M)
    broad = np.where(land, spread(height), 0.0)
    rough = np.sqrt(np.maximum(spread(np.where(land, height - broad, 0.0) ** 2), 0.0))
    fall = fall_table(height, broad, coast, mesh.area_m2, use)
    base = np.where(land, broad * coastal_fall(fall, broad, coast), 0.0)
    return Earth(mesh, land, use, height, broad, rough, fall, base)


def make_library(earth: Earth, patches: int) -> ReliefLibrary:
    mesh, land, use, broad, rough = earth.mesh, earth.land, earth.use, earth.broad_m, earth.rough_m
    detail = sharpened(mesh, np.where(land, earth.height_m - earth.base_m, 0.0))
    rng = np.random.default_rng(SEED)
    centres = chosen_centres(broad, rough, use, 3 * patches, rng)
    turns = rng.uniform(0, 2 * np.pi, len(centres))
    mirrored = np.where(rng.random(len(centres)) < 0.5, -1.0, 1.0)
    x, y = cell_offsets()
    points = np.stack([
        block_points(
            mesh.xyz[node], np.cos(turn) * side * x - np.sin(turn) * y,
            np.sin(turn) * side * x + np.cos(turn) * y, EARTH_RADIUS_M,
        )
        for node, turn, side in zip(centres, turns, mirrored, strict=True)
    ])
    few = points[:, 2::5, 2::5]
    near = np.asarray(KDTree(mesh.xyz).query(few.reshape(-1, 3), workers=-1)[1])
    near = near.reshape(len(centres), -1)
    good = np.flatnonzero((land[near].mean(axis=1) > 0.9) & ~(land & ~use)[near].any(axis=1))
    good = good[:patches]
    points = points[good].reshape(-1, 3)

    def read(values: F64) -> NDArray[np.float32]:
        return sample_field(mesh, points, values).reshape(-1, BLOCK, BLOCK).astype(np.float32)

    return ReliefLibrary(
        detail_m=read(detail), base_m=read(earth.base_m)[:, COARSE, COARSE],
        rough_m=(np.sqrt(np.maximum(read(rough), 0)).mean(axis=(1, 2)) ** 2).astype(np.float32),
        place=mesh.xyz[centres[good]], turn=turns[good], mirror=mirrored[good], fall=earth.fall,
        roughness=np.maximum(median_roughness(broad[use], rough[use]), 1.0),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Make the library of Earth's relief.")
    parser.add_argument("earth", type=Path)
    parser.add_argument("heights", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--patches", type=int, default=PATCHES)
    arguments = parser.parse_args()
    earth = read_earth(arguments.earth)
    library = make_library(earth, arguments.patches)
    write_relief_library(arguments.output / LIBRARY.name, library)
    write_ground(
        arguments.heights, arguments.output / GROUND.name, library,
        base_grid(earth.mesh, earth.base_m), file_sha256(arguments.output / LIBRARY.name),
    )
    print(f"{len(library.place):,} patches, {arguments.output.stat().st_size / 1e6:.1f} MB")
    print("fall", library.fall.round(2).tolist())
    print("roughness for", ROUGH_HEIGHT_M.tolist(), library.roughness.round(0).tolist())


if __name__ == "__main__":
    main()
