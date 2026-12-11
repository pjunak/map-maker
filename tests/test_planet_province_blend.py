# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""An authored province changes the planet forcing only across its own transition."""

from dataclasses import replace

import numpy as np
import pytest
from scipy.spatial import KDTree

from benchmarks.planet.synthetic_world import WorldSpec, build_world
from map_maker.terrain.application.world import open_world
from map_maker.terrain.domain.landforms import LandformSettings
from map_maker.terrain.domain.planet import (
    PLANET_FORCING_STAGE_ID,
    PLANET_HIGHLANDS_STAGE_ID,
    PLANET_MESH_STAGE_ID,
    PlanetSettings,
)
from map_maker.terrain.domain.seeds import stage_seed
from map_maker.terrain.domain.world_geology import (
    GeologyProfile,
    GeologyProvince,
    blank_geology,
)
from map_maker.terrain.pipeline.planet_forcing import (
    Forcing,
    build_forcing,
    coast_distance,
    geology_regions,
    land_on_mesh,
)
from map_maker.terrain.pipeline.planet_mesh import build_mesh
from map_maker.terrain.pipeline.planet_poles import planet_world
from map_maker.terrain.pipeline.world import WorldMap

SETTINGS = PlanetSettings(nodes=80_000, duration_myr=6.0, step_kyr=250.0, climate_passes=0)
CENTRE = (14.015, -48.092)  # inside the western interior of the seed-7 synthetic world
TRANSITION_KM = 400.0


@pytest.fixture(scope="module")
def world(tmp_path_factory: pytest.TempPathFactory) -> WorldMap:
    folder = tmp_path_factory.mktemp("w")
    return planet_world(open_world(build_world(WorldSpec(seed=7, columns=512), folder, "w")),
                        SETTINGS.seed)


@pytest.mark.parametrize("nodes", [20_000, 80_000])
def test_a_province_changes_the_forcing_only_across_its_transition(
    world: WorldMap, nodes: int
) -> None:
    frame = world.project.frame
    corners = [(CENTRE[0] + dx, CENTRE[1] + dy) for dx, dy in ((-7, -5), (7, -5), (7, 5), (-7, 5))]
    province = GeologyProvince(
        "province-hills", "Hills", tuple(frame.lonlat_to_source(c) for c in corners), 10,
        GeologyProfile("stable-interior",
                       landform=LandformSettings("hills", 1000.0, 1000.0, TRANSITION_KM)),
    )
    recipe = replace(blank_geology(world.project), provinces=(province,))
    mesh = build_mesh(
        nodes, frame.radius_km * 1000, stage_seed(SETTINGS.seed, PLANET_MESH_STAGE_ID)
    )
    land = land_on_mesh(world, mesh)
    coast = coast_distance(mesh, land)
    regions = geology_regions(world, recipe, mesh, land)
    k = regions.names.index("Hills")
    intent = regions.intents[k]
    # The continents' defaults are left to the procedural forcing.
    assert intent is not None and sum(i is not None for i in regions.intents) == 1

    def forcing(with_province: bool) -> Forcing:
        return build_forcing(
            mesh, land, coast, regions if with_province else None, np.ones(len(regions.intents)),
            stage_seed(SETTINGS.seed, PLANET_FORCING_STAGE_ID), SETTINGS.erodibility,
            SETTINGS.duration_myr * 1e6,
            highland_seed=stage_seed(SETTINGS.seed, PLANET_HIGHLANDS_STAGE_ID),
        )

    authored, plain = forcing(True), forcing(False)
    inside = regions.region == k
    outside = land & ~inside
    assert inside.sum() > 20
    # Straight-line distance never exceeds the graph distance through land, so nodes this
    # far from the edge lie beyond the half of the transition on their side.
    radius = frame.radius_km * 1000
    xyz = mesh.xyz * radius
    away = KDTree(xyz[inside]).query(xyz)[0]
    into = KDTree(xyz[outside]).query(xyz)[0]
    half = TRANSITION_KM * 1e3 / 2
    beyond = outside & (away > half + mesh.spacing_m)
    deep = inside & (into > half + mesh.spacing_m)
    assert beyond.sum() > 0.5 * land.sum() and deep.any()

    for field in ("steady_uplift", "pulse_uplift", "erodibility"):
        a, p = getattr(authored, field), getattr(plain, field)
        np.testing.assert_allclose(a[beyond], p[beyond], rtol=1e-12, atol=0, err_msg=field)
    # Deep inside the authored erodibility holds, and the hills' uplift is not the
    # procedural one.
    factor = authored.erodibility / plain.erodibility
    np.testing.assert_allclose(factor[deep], intent.erodibility, rtol=1e-12)
    assert not np.allclose(authored.steady_uplift[deep], plain.steady_uplift[deep])
    # Across the transition the authored share rises with the distance into the province.
    share = (factor - 1) / (intent.erodibility - 1)
    near = land & ~beyond & ~deep
    assert np.all((share[near] > -1e-9) & (share[near] < 1 + 1e-9))
    signed = np.where(inside, into, -away)[near]
    bins = np.digitize(signed, np.arange(-half, half + 1, 50e3))
    means = [share[near][bins == b].mean() for b in np.unique(bins)]
    assert np.all(np.diff(means) >= -1e-9)
