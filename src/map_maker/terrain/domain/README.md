# Terrain domain

This package owns dependency-light terrain concepts and invariants:

- `world.py`: retained source and assignment types, and a full-sphere frame with
  explicit radius, source conversions and great-circle distances;
- `geometry.py`: points and connected land polygons;
- `planet.py`: whole-planet and regional settings and stage identifiers;
- `world_geology.py` and `landforms.py`: geology recipes and explicit landform
  controls with their presets;
- `sea_floor.py` and `world_structures.py`: the recipe's sea profiles and its drawn
  ranges, river courses and lakes, with their limits and frame checks (ADR-0181);
- `wonders.py` and `world_wonders.py`: the wonder catalog and hand-placed wonders;
- `features.py`: natural-feature families and the finder's limits;
- `world_context.py` and `world_bathymetry.py`: the context grid and ocean-margin
  hypotheses;
- `seeds.py`: the named-stage seed policy ([seed contract](../../../../docs/terrain-seeds.md)).

Domain code must not read files, call external tools, render images, or depend on
CLI and web frameworks.
