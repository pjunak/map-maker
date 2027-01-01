# ADR-0168: Land cover is a derived layer of continuous fields

- Status: accepted (implemented: `pipeline/planet_cover.py`, package LW-I1)
- Date: 2026-11-18
- Evidence: [land cover and tree instances](../research/living-world/2026-11-10-land-cover-and-tree-instances.md),
  [synthesis](../research/living-world/2026-11-10-vegetation-and-civilization-synthesis.md) (proposal B).
- Plan: [track I](../strategy/living-world/work/i-map-content.md), package LW-I1.

## Context

Vegetation exists only as display code (`vegetation()` in `adapters/planet_natural.py`).
It is not a function of the world: river wetness is a blur of pixels and slope comes
from display relief, so borders move with the pixel size. The prototype built cover
from the planet's saved climate fields; within a level its borders repeat exactly, and
between levels they are redrawn within about a mesh spacing.

## Decision

1. Land cover is a pipeline stage of `map_maker.terrain`: a pure function of world
   position that gives continuous fields (tree cover, grass, bare ground, wetland).
2. Classes are derived from the fields and are never an input.
3. The atlas colours, the map symbols and the instances (ADR-0169) read this layer;
   the display-only vegetation and the unused `biome` field are removed.
4. Each level decides its own cover from its own relief.
5. A history build adds clearance for fields and pasture once (ADR-0157); nothing
   feeds back into climate or erosion.

## Alternatives considered

- **Classes first:** borders between classes cannot thin a forest at its edge.
- **One cover for all levels:** finer relief would be ignored where it matters
  (wetlands, valley floors).

## Consequences

- Nested maps must keep their tone (ADR-0120); that is the gate.
- Wetlands need finer relief than the planet mesh and stay coarse on the planet.
- Cover uses annual climate and has no soil.

## Implementation references

- `land_cover` in `pipeline/planet_cover.py` gives the fields and `cover_classes` the
  21 classes of the report; the atlas, parchment and land-cover themes read them.
- Rivers that run all year water dry ground across their belt, about a meander
  wavelength (53 m per sqrt(m³/s)), drawn into each map at its width on the ground
  and mixed into each pixel at its share, instead of a blur of the drawn rivers,
  whose width followed the map's size.
- Plant cover thins towards the polar deserts by the warmest month, as in the
  Circumpolar Arctic Vegetation Map's subzones; `dry` keeps the ground bare for want
  of water apart, for desert colours and dune symbols.
- Terrain position keeps ADR-0120's means beyond the window, so overlapping windows
  agree to within a few thousandths of cover, not exactly.
