# Terrain pipeline

This package holds the deterministic stages of the planet path, using typed inputs
and effective configuration. Stochastic stages use named deterministic seeds.

The whole-planet path lives in `planet*.py`:
- `planet.py` orchestrates it;
- `planet_mesh.py` builds the mesh;
- `planet_ground.py` makes the ground, the state after erosion and climate that a build can
  keep (ADR-0188);
- `planet_tectonics.py`, `planet_forcing.py` and `planet_highlands.py` set plates and uplift;
- `planet_ranges.py`, `planet_courses.py` and `planet_drawn_lakes.py` build the recipe's drawn
  ranges, rivers and lakes (ADR-0183 to ADR-0185);
- `planet_evolution.py` erodes, with Numba kernels in `planet_kernels.py`;
- `planet_stitch.py` lays patches of Earth's land over the broad heights (ADR-0193), and
  `planet_stitch_levels.py` reads Earth for that planet's regional tiles (ADR-0194);
- `planet_climate.py`, `planet_circulation.py`, `planet_orographic.py` and `planet_koppen.py`
  model climate, `planet_ice.py` ice sheets, and `planet_cover.py` derives land cover at any
  world position (ADR-0168);
- `planet_lakes.py` fills lakes, `planet_small_lakes.py` those below the mesh, and
  `planet_waters.py` and `planet_grid.py` work out the waters of regional maps;
- `planet_sea_floor.py` makes the ocean floor from the other `planet_sea_*.py` modules (ADR-0189);
- `planet_instances.py` places trees and map symbols at world-fixed points of
  nested cells (ADR-0169);
- `planet_volcanism.py` and `planet_wonders.py` add young landforms; wonders are a
  separate pass on the base planet (`finish_planet`, ADR-0097), and
  `planet_suggestions.py` suggests sites for them (ADR-0099);
- `planet_regional.py`, `planet_tiles.py`, `planet_patch.py` and `planet_levels.py` make regional
  tiles and their nested levels, and `planet_coast.py` the coast below the drawing's precision;
- `sphere_views.py` holds the display kernels that draw globe, polar and flat
  views of world-frame images (ADR-0101), with regional images draped over
  them (ADR-0103).

See the [planet guide](../../../../docs/world-planet.md) and ADR-0085/0086.

`coast_step.py`, `coast_spurs.py`, `coast_islands.py` and `coast_rivers.py` propose a more
detailed coast for a completed build (ADR-0192).
`planet_features.py` and `feature_extents.py` find a build's natural features.
`world_context.py`, `world_connectivity.py`, `world_exposure.py` and
`world_gateways.py` measure geographic context on a latitude-longitude grid.
`control.py` holds the cancellation token every long stage checks.

The independent `world.py` source-inspection stage validates typed world ownership,
periodic geometry and overlaps, then measures sampled land on the declared sphere.
It generates no terrain or climate. File decoding, saving and source rendering
remain in adapters. See the [world guide](../../../../docs/terrain-worlds.md).

Stages must not depend on implicit process state such as the current directory,
wall-clock time, ambient random generators, or undeclared environment settings.
