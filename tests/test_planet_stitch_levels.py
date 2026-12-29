# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Regional levels of a stitched planet read the planet's own ground of Earth (ADR-0194)."""


from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest
from numpy.typing import NDArray
from scipy.spatial import KDTree

from benchmarks.planet.synthetic_world import WorldSpec, build_world
from map_maker.terrain.application import planet_region
from map_maker.terrain.application.world import open_world
from map_maker.terrain.domain.planet import PlanetSettings, RegionalSettings
from map_maker.terrain.domain.wonders import WonderSettings
from map_maker.terrain.pipeline.planet import PlanetResult, finish_planet, generate_base
from map_maker.terrain.pipeline.planet_evolution import route
from map_maker.terrain.pipeline.planet_kernels import priority_flood
from map_maker.terrain.pipeline.planet_patch import inverse_aeqd, world_patch
from map_maker.terrain.pipeline.planet_regional import (
    RegionalParent,
    TileGround,
    entry_walls,
    parent_inflows,
)
from map_maker.terrain.pipeline.planet_stitch import (
    COARSE,
    COAST_KM,
    HALF,
    HEIGHT_M,
    ROUGH_HEIGHT_M,
    ReliefLibrary,
    StitchRecord,
    block_points,
    cell_offsets,
    patch_relief,
)
from map_maker.terrain.pipeline.planet_stitch_levels import (
    EARTH_RADIUS_M,
    EarthRelief,
    earth_points,
    planet_rivers,
    stitched_region,
    stitched_surface,
)
from map_maker.terrain.pipeline.planet_tiles import TileGrid, TileSurface, generate_tile

RADIUS = 3.0e6
CELL = 10e3

type F64 = NDArray[np.float64]


class Hills:
    """An Earth of smooth hills, no two places alike, and small ones that only levels see."""

    def __init__(self) -> None:
        rng = np.random.default_rng(4)
        self.waves = rng.normal(size=(24, 3))
        self.waves *= 2 * np.pi * EARTH_RADIUS_M / (
            np.geomspace(2000e3, 900e3, 24) * np.linalg.norm(self.waves, axis=1)
        )[:, None]
        self.phase = rng.uniform(0, 2 * np.pi, 24)

    def relief(self, points: F64, spacing_m: float) -> F64:
        broad = 60 * np.cos(points @ self.waves.T + self.phase).sum(axis=1)
        if spacing_m >= CELL:
            return broad
        return broad + 10 * np.cos(25 * points @ self.waves.T + self.phase).sum(axis=1)


def _library(earth: Hills, patches: int) -> ReliefLibrary:
    rng = np.random.default_rng(8)
    place = rng.normal(size=(patches, 3))
    place /= np.linalg.norm(place, axis=1, keepdims=True)
    turn = rng.uniform(0, 2 * np.pi, patches)
    mirror = np.where(rng.random(patches) < 0.5, -1.0, 1.0)
    x, y = cell_offsets()
    detail = np.stack([
        earth.relief(
            block_points(
                place[i], np.cos(turn[i]) * mirror[i] * x - np.sin(turn[i]) * y,
                np.sin(turn[i]) * mirror[i] * x + np.cos(turn[i]) * y, EARTH_RADIUS_M,
            ).reshape(-1, 3), CELL,
        ).reshape(x.shape)
        for i in range(patches)
    ])
    coarse = detail[:, COARSE, COARSE].shape
    return ReliefLibrary(
        detail_m=detail.astype(np.float32), base_m=np.full(coarse, 600, dtype=np.float32),
        rough_m=np.full(patches, 300, dtype=np.float32), place=place, turn=turn, mirror=mirror,
        fall=np.ones((len(COAST_KM) - 1, len(HEIGHT_M) - 1)),
        roughness=np.full(len(ROUGH_HEIGHT_M) - 1, 300.0),
    )


@pytest.mark.parametrize("position", range(8))
def test_a_level_reads_the_ground_the_planet_was_stitched_from(position: int) -> None:
    earth = Hills()
    library = _library(earth, 4)
    rng = np.random.default_rng(position)
    x, y = rng.uniform(-(HALF - 2) * CELL, (HALF - 2) * CELL, (2, 500))
    for patch in range(4):
        record = StitchRecord(
            np.array([[0.36, 0.48, 0.8]]), np.array([patch]), np.array([position]),
            np.zeros((1, 4), dtype=np.int16), np.ones((1, 4), dtype=np.float32), np.zeros(1),
        )
        points = block_points(record.centre[0], x, y, RADIUS)
        there = earth.relief(earth_points(record, library, 0, points, RADIUS), CELL)
        assert np.std(there) > 50
        assert np.allclose(patch_relief(library, patch, position, x, y, CELL), there, atol=2)


@pytest.fixture(scope="module")
def earth() -> EarthRelief:
    hills = Hills()
    return EarthRelief(_library(hills, 60), hills)


@pytest.fixture(scope="module")
def planet(tmp_path_factory: pytest.TempPathFactory, earth: EarthRelief) -> PlanetResult:
    # A small world, so that few nodes lie as close as a full planet's do.
    spec = WorldSpec(seed=7, columns=512, land_fraction=0.5, radius_km=1000)
    world = open_world(build_world(spec, tmp_path_factory.mktemp("w"), "w"))
    settings = PlanetSettings(
        nodes=60_000, duration_myr=1.0, step_kyr=250.0, climate_passes=0, relief="stitched"
    )
    base = generate_base(world, settings, library=earth.library)
    return finish_planet(base, WonderSettings(), None)


def _inland_node(planet: PlanetResult) -> int:
    return int(np.argmax(np.where(planet.land, planet.coast_m, -1)))


def _inland(planet: PlanetResult) -> tuple[float, float]:
    x, y, z = planet.mesh.xyz[_inland_node(planet)]
    return float(np.degrees(np.arctan2(y, x))), float(np.degrees(np.arcsin(z)))


def test_the_planets_heights_are_kept_at_its_nodes(
    planet: PlanetResult, earth: EarthRelief
) -> None:
    parent = RegionalParent.from_result(planet)
    centre = planet.mesh.xyz[_inland_node(planet)]
    nodes = np.flatnonzero(
        planet.land & (planet.mesh.xyz @ centre > np.cos(150e3 / planet.mesh.radius_m))
    )
    assert len(nodes) > 50
    made = stitched_surface(parent, planet.mesh.xyz[nodes], CELL, earth)
    assert np.allclose(made, (parent.surface_m - parent.young_m())[nodes], atol=5)


@pytest.fixture(scope="module")
def region(planet: PlanetResult, earth: EarthRelief) -> tuple[RegionalParent, TileGround]:
    parent = RegionalParent.from_result(planet)
    patch = world_patch(*_inland(planet), 200, 3, planet.mesh.radius_m, 1)
    return parent, stitched_region(parent, patch, earth)


def test_a_region_drains_and_keeps_the_sea(
    region: tuple[RegionalParent, TileGround],
) -> None:
    parent, made = region
    mesh, rim = made.region.mesh, made.region.boundary
    assert np.all(made.elevation_m[~made.land] == 0)
    assert np.all(made.elevation_m[made.land] > 0)
    cover, _, _ = parent.lakes_at(mesh.xyz, 6e3)
    held = ~made.land | rim | (cover > 0.5)
    sinks = np.where(rim, -1e4, made.elevation_m)  # water leaves the region at its rim
    level, _ = priority_flood(sinks, held, mesh.ptr, mesh.nbr, 0.0)
    assert np.allclose(level[~held], made.elevation_m[~held])
    # Finer ground of the same places: relief the planet's mesh has no nodes for.
    spread = made.elevation_m - parent.sample(mesh.xyz, parent.surface_m)
    assert 20 < spread[~held].std() < 200


def test_lakes_leave_only_by_their_rivers(region: tuple[RegionalParent, TileGround]) -> None:
    parent, made = region
    mesh = made.region.mesh
    cover, level, closed = parent.lakes_at(mesh.xyz, 6e3)
    lake = made.land & (cover > 0.5)
    level = level - parent.sample(mesh.xyz, parent.young_m())
    assert lake.sum() > 100
    assert np.allclose(made.elevation_m[lake], level[lake])
    source = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    shore = lake[source] & ~lake[mesh.nbr] & made.land[mesh.nbr] & ~made.region.boundary[mesh.nbr]
    below = made.elevation_m[mesh.nbr] < made.elevation_m[source]
    assert not np.any(below & shore & closed[source])
    # Open lakes have ways out, a few nodes of their long shores.
    out = np.unique(mesh.nbr[below & shore])
    assert 0 < len(out) < 0.1 * len(np.unique(mesh.nbr[shore]))


def test_the_planets_rivers_keep_their_valleys(
    region: tuple[RegionalParent, TileGround],
) -> None:
    parent, made = region
    mesh, rim, planet = made.region.mesh, made.region.boundary, parent.mesh
    cover, _, closed = parent.lakes_at(mesh.xyz, 6e3)
    walls = entry_walls(parent, made.region, 2e8)
    outlet = ~made.land | (rim & ~walls) | ((cover > 0.5) & closed)
    flow = route(mesh, made.elevation_m, outlet, None, parent_inflows(parent, made.region))
    centre = inverse_aeqd(np.zeros(1), np.zeros(1), *made.region.centre, planet.radius_m)[0]
    near = planet.xyz @ centre > np.cos(120e3 / planet.radius_m)
    assert parent.lake is not None
    rivers = np.flatnonzero(near & planet_rivers(parent) & (parent.lake < 0))
    assert len(rivers) > 30
    around = KDTree(mesh.xyz).query_ball_point(
        planet.xyz[rivers], 1.25 * planet.spacing_m / planet.radius_m
    )
    water = np.array([flow.area_m2[nodes].max() for nodes in around])
    assert np.mean(water > 0.5 * parent.area_m2[rivers]) > 0.9


LEVELS = (
    RegionalSettings(spacing_km=5, process_area_km2=600, tile_km=160, halo_km=40),
    RegionalSettings(spacing_km=2, process_area_km2=96, tile_km=80, halo_km=20),
)


def test_neighbouring_tiles_agree_where_they_overlap(
    planet: PlanetResult, earth: EarthRelief
) -> None:
    parent = RegionalParent.from_result(planet)
    grid = TileGrid.for_planet(planet.mesh.radius_m, LEVELS[0])
    one, two = grid.tiles_near(_inland(planet), 60e3)[:2]
    middle = grid.centres[one] + grid.centres[two]
    middle /= np.linalg.norm(middle)
    points = planet.mesh.xyz[planet.land & (planet.mesh.xyz @ middle > np.cos(60e3 / 1e6))]
    heights = [
        TileSurface.from_result(
            generate_tile(parent, grid, tile, LEVELS[0], earth=earth)
        ).sample(points)
        for tile in (one, two)
    ]
    assert len(points) > 30
    apart = np.abs(heights[0] - heights[1])
    assert np.median(apart) < 1
    assert np.percentile(apart, 90) < 20


def test_levels_show_the_same_ground_finer(
    planet: PlanetResult, earth: EarthRelief, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(planet_region, "earth_levels", lambda: earth)
    parent = RegionalParent.from_result(planet)
    region, province = (
        planet_region.region_window(
            parent, "planet", tmp_path, _inland(planet), 50, level=level, levels=LEVELS,
            pixels=64, workers=1,
        ).window
        for level in (1, 2)
    )
    both = region.land & province.land & ~region.lakes & ~province.lakes
    a, b = region.elevation_m[both], province.elevation_m[both]
    assert np.corrcoef(a, b)[0, 1] > 0.95
    assert abs(np.mean(a - b)) < 10


def test_a_stitched_planet_without_its_patches_has_no_regional_detail(
    planet: PlanetResult, tmp_path: Path
) -> None:
    parent = replace(RegionalParent.from_result(planet), stitch=None)
    with pytest.raises(ValueError, match="generate the planet again"):
        planet_region.region_window(
            parent, "planet", tmp_path, _inland(planet), 50, levels=LEVELS, pixels=64, workers=1
        )
