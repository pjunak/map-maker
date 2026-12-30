# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Relief stitched from Earth's patches over the planet's broad heights (ADR-0193)."""

from pathlib import Path

import numpy as np
import pytest
from numpy.typing import NDArray
from scipy.spatial import KDTree

from map_maker.terrain.adapters.relief_library import (
    earth_relief,
    read_relief_library,
    write_relief_library,
)
from map_maker.terrain.domain.planet import PlanetSettings
from map_maker.terrain.pipeline.planet_forcing import coast_distance
from map_maker.terrain.pipeline.planet_kernels import (
    accumulate,
    downstream_order,
    priority_flood,
    steepest_receivers,
)
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, build_mesh, land_smoother
from map_maker.terrain.pipeline.planet_noise import fbm3
from map_maker.terrain.pipeline.planet_stitch import (
    BROAD_M,
    ReliefLibrary,
    StitchedRelief,
    block_offsets,
    block_points,
    drained,
    stitch_relief,
)

RADIUS = 3.0e6

type F64 = NDArray[np.float64]
type B = NDArray[np.bool_]


@pytest.fixture(scope="module")
def ground() -> tuple[SphereMesh, B, F64, F64]:
    """A sphere with a few continents and one long smooth ridge, 53 km between nodes."""
    mesh = build_mesh(40_000, RADIUS, 3)
    land = fbm3(mesh.xyz, 5, 4, 1.2) > 0
    height = np.where(land, 300 + 2500 * np.exp(-((mesh.xyz[:, 0] / 0.15) ** 2)), 0.0)
    return mesh, land, coast_distance(mesh, land), height


@pytest.fixture(scope="module")
def stitched(ground: tuple[SphereMesh, B, F64, F64]) -> StitchedRelief:
    return stitch_relief(*ground, earth_relief(), 11)


def test_the_drawn_sea_and_the_broad_heights_are_kept(
    ground: tuple[SphereMesh, B, F64, F64], stitched: StitchedRelief
) -> None:
    mesh, land, coast, height = ground
    made = stitched.height_m
    assert np.isfinite(made).all()
    assert np.all(made[~land] == 0)
    assert np.all(made[land] >= 1)
    spread = land_smoother(mesh, land, BROAD_M)
    inland = land & (coast > 200e3)
    assert np.corrcoef(spread(made)[inland], spread(height)[inland])[0, 1] > 0.9
    area = mesh.area_m2
    mean = [np.average(h[inland], weights=area[inland]) for h in (made, height)]
    assert mean[0] == pytest.approx(mean[1], rel=0.2)
    # The smooth ridge has gained relief of its own.
    assert (made - spread(made))[inland].std() > 2 * (height - spread(height))[inland].std()


def test_every_hollow_has_an_outlet(
    ground: tuple[SphereMesh, B, F64, F64], stitched: StitchedRelief
) -> None:
    mesh, land, _, _ = ground
    made = stitched.height_m
    level, _ = priority_flood(made, ~land, mesh.ptr, mesh.nbr, 0.0)
    assert np.allclose(level, made)


WIDE = np.array([0.0, 0.6, 0.8]), 500e3, 380e3  # an island's centre, its radius, its basin's
SMALL = np.array([0.0, -0.6, -0.8]), 120e3, 40e3


@pytest.fixture(scope="module")
def basins() -> tuple[SphereMesh, B, F64]:
    """A large and a small island, each a plain round a closed basin 60 m deep, 11 km between
    nodes."""
    mesh = build_mesh(40_000, 6.0e5, 3)
    land = np.zeros(mesh.size, dtype=bool)
    height = 200 + 3 * fbm3(mesh.xyz, 5, 4, 8.0)
    for centre, island_m, basin_m in WIDE, SMALL:
        away = np.arccos(np.clip(mesh.xyz @ centre, -1, 1)) * mesh.radius_m
        land |= away < island_m
        height -= 60 * np.clip(2 * (1 - away / basin_m), 0, 1)
    return mesh, land, np.where(land, height, 0.0)


def _rivers(mesh: SphereMesh, land: B, height: F64) -> F64:
    """The area (m2) that every node drains."""
    receiver, _ = steepest_receivers(
        height, ~land, mesh.ptr, mesh.nbr, mesh.length_m, np.full(mesh.size, -1)
    )
    own = np.where(land, mesh.area_m2, 0.0)
    return accumulate(downstream_order(receiver, ~land), receiver, ~land, own)


def test_a_valley_grows_with_its_river(basins: tuple[SphereMesh, B, F64]) -> None:
    mesh, land, height = basins
    made = drained(mesh, land, height)
    area = _rivers(mesh, land, made)
    lowered = height - made
    beside = []
    for centre, island_m, basin_m in WIDE, SMALL:
        away = np.arccos(np.clip(mesh.xyz @ centre, -1, 1)) * mesh.radius_m
        rim = (away > basin_m) & (away < island_m)
        outlet = rim & (area > 0.8 * np.pi * basin_m**2) & (lowered > 20)
        assert np.count_nonzero(outlet) > 3
        near = KDTree(mesh.xyz[outlet]).query(mesh.xyz)[0] * mesh.radius_m
        beside.append(np.median(lowered[rim & (near > 20e3) & (near < 40e3)]))
    assert beside[0] > 2 * beside[1] > 0


def test_valleys_only_lower_the_ground_and_stay_above_the_sea(
    basins: tuple[SphereMesh, B, F64]
) -> None:
    mesh, land, height = basins
    made = drained(mesh, land, height)
    assert np.all(made[~land] == 0)
    assert np.all(made[land] >= 1)
    assert np.all(made[land] <= height[land] + 1e-9)
    level, _ = priority_flood(made, ~land, mesh.ptr, mesh.nbr, 0.0)
    assert np.allclose(level, made)
    # Ground that no cut comes near keeps its height.
    untouched = np.isclose(made, height) & land
    assert np.count_nonzero(untouched) > 0.1 * np.count_nonzero(land)


def test_many_patches_are_used_and_the_seed_decides_which(
    ground: tuple[SphereMesh, B, F64, F64], stitched: StitchedRelief
) -> None:
    # Nine blocks in ten of this world want the same low plain; still no few patches serve all.
    assert stitched.patches > 0.3 * stitched.blocks
    again = stitch_relief(*ground, earth_relief(), 11)
    assert np.array_equal(again.height_m, stitched.height_m)
    other = stitch_relief(*ground, earth_relief(), 12)
    assert not np.array_equal(other.height_m, stitched.height_m)


@pytest.mark.parametrize("centre", [[0.0, 0.0, 1.0], [0.6, -0.48, 0.64], [-1.0, 0.0, 0.0]])
def test_block_offsets_undo_block_points(centre: list[float]) -> None:
    middle = np.array(centre)
    x, y = np.array([0.0, 2e5, -1.5e5, 3e5]), np.array([0.0, 1e5, 2.4e5, -3e5])
    points = block_points(middle, x, y, RADIUS)
    assert np.allclose(np.linalg.norm(points, axis=1), 1)
    assert np.allclose(np.arccos(points @ middle) * RADIUS, np.hypot(x, y), atol=1)
    back = block_offsets(middle, points, RADIUS)
    assert np.allclose(back[0], x, atol=1)
    assert np.allclose(back[1], y, atol=1)


def test_a_library_is_read_as_it_was_written(tmp_path: Path) -> None:
    rng = np.random.default_rng(1)
    library = ReliefLibrary(
        detail_m=np.rint(rng.normal(0, 900, (3, 48, 48))).astype(np.float32),
        base_m=np.rint(rng.uniform(0, 4000, (3, 8, 8))).astype(np.float32),
        rough_m=np.array([10, 200, 700], dtype=np.float32), place=np.eye(3),
        turn=np.array([0.5, 3, 6]), mirror=np.array([1.0, -1, 1]),
        fall=rng.random((9, 6)), roughness=rng.uniform(30, 600, 9),
    )
    write_relief_library(tmp_path / "library.npz", library)
    read = read_relief_library(tmp_path / "library.npz")
    for name in ("detail_m", "base_m", "rough_m", "place", "turn", "mirror", "fall", "roughness"):
        assert np.array_equal(getattr(read, name), getattr(library, name)), name


def test_an_unknown_relief_is_refused() -> None:
    with pytest.raises(ValueError, match="Relief must be one of"):
        PlanetSettings(relief="painted")
