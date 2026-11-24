# Terrain pipeline

This package holds the deterministic stages of the planet path, using typed inputs
and effective configuration. Stochastic stages use named deterministic seeds.

The whole-planet path lives in `planet*.py`:
- `planet.py` orchestrates it;
- `planet_mesh.py` builds the mesh;
- `planet_tectonics.py` and `planet_forcing.py` set uplift and the ocean floor;
- `planet_evolution.py` erodes, with Numba kernels in `planet_kernels.py`;
- `planet_climate.py` and `planet_koppen.py` model climate, and `planet_cover.py`
  derives land cover from it at any world position (ADR-0168);
- `planet_instances.py` places trees and map symbols at world-fixed points of
  nested cells (ADR-0169);
- `planet_volcanism.py` and `planet_wonders.py` add young landforms; wonders are a
  separate pass on the base planet (`finish_planet`, ADR-0097), and
  `planet_suggestions.py` suggests sites for them (ADR-0099);
- `planet_regional.py` and `planet_tiles.py` provide regional detail;
- `sphere_views.py` holds the display kernels that draw globe, polar and flat
  views of world-frame images (ADR-0101), with regional images draped over
  them (ADR-0103).

See the [planet guide](../../../../docs/world-planet.md) and ADR-0085/0086.

`planet_features.py` and `feature_extents.py` find a build's named natural features.
`world_context.py`, `world_connectivity.py`, `world_exposure.py` and
`world_gateways.py` measure geographic context on a latitude-longitude grid, and
`world_bathymetry.py` builds ocean-depth hypotheses. `control.py` holds the
cancellation token every long stage checks.

The independent `world.py` source-inspection stage validates typed world ownership,
periodic geometry and overlaps, then measures sampled land on the declared sphere.
It generates no terrain or climate. File decoding, saving and source rendering
remain in adapters. See the [world guide](../../../../docs/terrain-worlds.md).

Stages must not depend on implicit process state such as the current directory,
wall-clock time, ambient random generators, or undeclared environment settings.
