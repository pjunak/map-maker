# ADR-0170: Regional units have world-fixed identity and one deciding level

- Status: accepted (natural features are implemented, LW-I6; villages, sites and town
  maps are planned)
- Date: 2026-11-18
- Evidence: [regional units and local detail](../research/living-world/2026-11-10-regional-units-and-local-detail.md),
  [strongholds on local ground](../research/living-world/2026-11-12-strongholds-on-local-ground.md),
  [the shore of local maps](../research/living-world/2026-11-12-the-shore-of-local-maps.md),
  [synthesis](../research/living-world/2026-11-10-vegetation-and-civilization-synthesis.md) (proposal E).
- Plan: [track I](../strategy/living-world/work/i-map-content.md), packages LW-I5 to LW-I8.

## Context

Villages never fit the planet mesh: a 12 km cell holds several. Anything read from a
window's rasters moved between overlapping windows (a quarter of villages). Units
built from world-fixed cells, hashes and planet fields were identical in overlapping
and nested windows and held 94 to 97 % of the planet's people.

## Decision

1. A regional unit (a village, a road link, a parcel, a town footprint, a site on
   local ground) is built from the world: world-fixed cells, hashes of the cell and
   the seed, and fields of the planet and the history build. Never from a window.
2. Each kind of unit is decided at one level and only drawn at finer ones: villages
   and road links at the province level, parcels, footprints and keyed locations at
   the local level.
3. A site that depends on local ground (a stronghold, a port) is worked out once in a
   window fixed to the place, and stored.
4. Land and shore are read from the regional coast test (`Coastline.contains`), not
   from the mesh.
5. Bridges and riverside sites wait for rivers with an identity.

## Alternatives considered

- **Units per window:** not repeatable.
- **Everything on the planet mesh:** a mesh cell is larger than a village's land.

## Consequences

- The identity tests of the prototype (same ids in overlapping and nested windows)
  enter the test suite.
- Villages hold the people the planet gives their land, within a few per cent.
