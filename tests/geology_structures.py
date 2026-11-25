"""A version 3 geology recipe holding every kind it can carry, on the four-shores example."""

from dataclasses import replace
from pathlib import Path

from map_maker.terrain.application.world_geology import open_geology
from map_maker.terrain.domain.sea_floor import SeaProfile
from map_maker.terrain.domain.world_geology import WorldGeologyRecipe
from map_maker.terrain.domain.world_structures import DrawnLake, DrawnRange, DrawnRiver

EXAMPLES = Path(__file__).parents[1] / "examples/world"
WORLD = EXAMPLES / "four-shores.world.json"
RECIPE = EXAMPLES / "four-shores.geology.json"

ASHPEAKS = DrawnRange(
    "range-ashpeaks", "Ashpeaks", ((150.0, 80.0), (160.0, 82.0), (170.0, 85.0)),
    (3000.0, 4200.0, None), 250.0, "right",
)
# Brook ends on Silverrun's middle point; Silverrun ends at sea.
BROOK = DrawnRiver("river-brook", "Brook", ((165.0, 110.0), (160.0, 103.0), (160.0, 95.0)))
SILVERRUN = DrawnRiver(
    "river-silverrun", "Silverrun", ((150.0, 90.0), (160.0, 95.0), (170.0, 100.0))
)
MIRRORMERE = DrawnLake(
    "lake-mirrormere", "Mirrormere", ((175.0, 90.0), (178.0, 90.0), (178.0, 93.0), (175.0, 93.0)),
    always_full=True,
)


def example_recipe() -> WorldGeologyRecipe:
    return open_geology(RECIPE).coverage.recipe


def full_recipe() -> WorldGeologyRecipe:
    """Every kind filled in, each list in ID order as the writer stores it."""
    recipe = example_recipe()
    first, *others = sorted(recipe.provinces, key=lambda p: p.id)
    return replace(
        recipe,
        sea=SeaProfile("deep-basin", 5200.0, None, None, 150.0, 300.0),
        provinces=(replace(first, sea=SeaProfile("shelf-sea", 80.0, 50.0)), *others),
        ranges=(ASHPEAKS,),
        rivers=(BROOK, SILVERRUN),
        lakes=(MIRRORMERE,),
    )
