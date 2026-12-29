# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Relief stitched from Earth's patches over the planet's broad heights (ADR-0193)."""

from pathlib import Path

import numpy as np
import pytest
from numpy.typing import NDArray

from map_maker.terrain.adapters.relief_library import (
    earth_relief,
    read_relief_library,
    write_relief_library,
)
from map_maker.terrain.domain.planet import PlanetSettings
from map_maker.terrain.pipeline.planet_forcing import coast_distance
from map_maker.terrain.pipeline.planet_kernels import priority_flood
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, build_mesh, land_smoother
from map_maker.terrain.pipeline.planet_noise import fbm3
from map_maker.terrain.pipeline.planet_stitch import (
    BROAD_M,
    ReliefLibrary,
    StitchedRelief,
    block_offsets,
    block_points,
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
    assert np.all(made[land] > 0)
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
