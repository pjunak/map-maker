"""The Geology step's sea-floor preview and sea coverage use cases."""

from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from map_maker.terrain.application.world import open_world
from map_maker.terrain.application.world_geology import (
    preview_sea_floor,
    sea_coverage,
    sea_part_at,
)
from map_maker.terrain.domain.sea_floor import SeaProfile
from map_maker.terrain.domain.world_geology import (
    GeologyProfile,
    GeologyProvince,
    WorldGeologyRecipe,
)
from map_maker.terrain.pipeline.control import CancellationToken, GenerationCancelled
from map_maker.terrain.pipeline.world import WorldMap

EXAMPLES = Path(__file__).parents[1] / "examples/world"
NODES = 20_000
SEED = 20261006
SHALLOW = SeaProfile("shelf-sea", 60.0)
AUTOMATIC = SeaProfile()


@pytest.fixture(scope="module")
def world() -> WorldMap:
    return open_world(EXAMPLES / "four-shores.world.json")


def _shelf(sea: SeaProfile | None = SHALLOW) -> GeologyProvince:
    return GeologyProvince(
        "province-eastern-shelf", "Eastern Shelf",
        ((285.0, 55.0), (340.0, 55.0), (340.0, 110.0), (285.0, 110.0)), 30, GeologyProfile(), sea,
    )


def _recipe(
    world: WorldMap, *provinces: GeologyProvince, sea: SeaProfile = AUTOMATIC
) -> WorldGeologyRecipe:
    from geology_structures import example_recipe

    recipe = example_recipe()
    assert recipe.world == world.project
    return replace(recipe, provinces=(*recipe.provinces, *provinces), sea=sea)


def test_sea_coverage_resolves_only_when_a_province_claims_water(world: WorldMap) -> None:
    assert sea_coverage(world, _recipe(world, sea=SeaProfile("deep-basin"))) == ()
    regions = sea_coverage(world, _recipe(world, _shelf()))
    assert [r.id for r in regions] == ["province-eastern-shelf", "ocean"]
    frame = world.project.frame
    assert sea_part_at(regions, frame, (320.0, 80.0)) is regions[0]
    # The same water drawn one world width east is the same place.
    assert sea_part_at(regions, frame, (320.0 + frame.width, 80.0)) is regions[0]
    assert sea_part_at(regions, frame, (300.0, 30.0)) is None  # the ocean default's
    with pytest.raises(ValueError, match="covers no water"):
        sea_coverage(world, _recipe(world, replace(
            _shelf(SeaProfile()), vertices=((200.0, 70.0), (230.0, 70.0), (230.0, 100.0),
                                            (200.0, 100.0)),
        )))


def test_the_preview_meets_each_target_on_a_world_raster(world: WorldMap) -> None:
    recipe = _recipe(world, _shelf(), sea=SeaProfile("deep-basin"))
    preview = preview_sea_floor(world, recipe, SEED, nodes=NODES, width=256)
    assert preview.recipe == recipe and preview.nodes == NODES and preview.seed == SEED
    assert preview.depth_m.shape == (128, 256)
    land = np.isnan(preview.depth_m)
    assert 0.1 < land.mean() < 0.5
    water = preview.depth_m[~land]
    assert np.all(np.isfinite(water)) and water.min() >= 0
    rows = {t.id: t for t in preview.targets}
    shelf, ocean = rows["province-eastern-shelf"], rows["ocean"]
    assert shelf.target_m == 60 and shelf.within_tolerance
    assert ocean.target_m == 5000 and ocean.within_tolerance
    # The shelf sea is shallow on the raster, the deep basin deep.
    frame = world.project.frame
    rows_n, columns = preview.depth_m.shape

    def at(x: float, y: float) -> float:
        row = int((y - frame.bounds[1]) / frame.height * rows_n)
        return float(preview.depth_m[row, int((x - frame.bounds[0]) / frame.width * columns)])

    assert at(315.0, 85.0) < 200 < 3000 < at(100.0, 165.0)
    again = preview_sea_floor(world, recipe, SEED, nodes=NODES, width=256)
    assert np.array_equal(again.depth_m, preview.depth_m, equal_nan=True)


def test_an_automatic_recipe_previews_the_procedural_floor_with_no_targets(
    world: WorldMap,
) -> None:
    preview = preview_sea_floor(world, _recipe(world), SEED, nodes=NODES, width=128)
    assert preview.targets == ()
    other = preview_sea_floor(world, _recipe(world), SEED + 1, nodes=NODES, width=128)
    assert not np.array_equal(other.depth_m, preview.depth_m, equal_nan=True)


def test_the_preview_refuses_what_a_build_refuses_and_stops_when_cancelled(
    world: WorldMap,
) -> None:
    inland = replace(_shelf(SeaProfile()), vertices=(
        (200.0, 70.0), (230.0, 70.0), (230.0, 100.0), (200.0, 100.0)))
    with pytest.raises(ValueError, match=r"^Eastern Shelf: the sea part covers no water"):
        preview_sea_floor(world, _recipe(world, inland), SEED, nodes=NODES)
    with pytest.raises(ValueError, match="Seed"):
        preview_sea_floor(world, _recipe(world), -1, nodes=NODES)
    token = CancellationToken()
    token.cancel()
    with pytest.raises(GenerationCancelled):
        preview_sea_floor(world, _recipe(world, _shelf()), SEED, nodes=NODES, cancellation=token)
