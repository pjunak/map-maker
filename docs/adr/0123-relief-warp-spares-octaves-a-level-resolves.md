# ADR-0123: The relief warp spares octaves a level's mesh resolves

- Status: accepted (experimental product path)
- Date: 2026-11-10
- Amends decision 2 of [ADR-0106](0106-wind-regional-valleys-below-the-tile-mesh.md)
  (every warp octave at 0.15 of its wavelength).
- Evidence: [relief warp octaves](../research/regional-maps/2026-11-10-relief-warp-octaves.md).

## Context

The relief warp (ADR-0106) samples each level's tile blend along an area-preserving
flow, so valleys wind below the mesh instead of running straight between nodes.
Octaves run from 10 km down, each moving points by 0.15 of its wavelength, and a
level takes those its coarser level cannot carry, down to its own spacing: a
province window adds 5, 2.5 and 1.25 km to its 1 km tiles; local tiles inherit 5 and
2.5 km through their parent, and a local window adds 1.25 km and finer.

The province tiles resolve 5 km octaves, so folding them did not bend straight
creases; it folded the tiles' own valleys into hooked, marbled forms. Drawn beside
the Annapurna, the steepest range's province and local maps showed those swirls,
and the most sinuous tenth of their river paths stood at 1.47 and 1.45 against
the Annapurna's 1.37 and 1.28. Region maps, whose 10 and 5 km octaves a 5 km mesh
does not resolve, showed none.

## Decision

1. **An octave bends by how little its level's mesh resolves it:** at full strength
   up to three spacings of the level it belongs to (`RELIEF_WARP_FULL_SPACINGS`),
   at none from six (`RELIEF_WARP_NONE_SPACINGS`), easing smoothly in between in the
   logarithm of wavelength (`warp_weight`). Level 1 keeps both its octaves; a
   province's 5 km octave bends at 0.17 of its strength, and a local level's
   1.25 km octave not at all.
2. Each octave keeps its place in the shared sequence, so nested levels still bend
   rivers alike where they share octaves, and level parents and windows weight an
   octave the same way.
3. **Identity.** Level parents sample the coarser relief through the warp, so
   level-2 and level-3 tiles change: the regional algorithm becomes
   `planet-blended-tiles-v24`.

## Alternatives considered

- **Full strength to two spacings, none from four:** it matched the Annapurna's
  river sinuosity on the steepest range, but straightened the same belt's local
  rivers below every Earth range measured (median 1.08 against 1.10–1.18).
- **Full to 2.5 spacings, none from five:** the same belt's local rivers at 1.08
  too.
- **Keeping every octave at full strength:** the marbling stays.

## Consequences

| River sinuosity, median / 90th percentile | Before | After | Earth |
|---|---|---|---|
| Steepest range, province (5 km paths) | 1.191 / 1.468 | 1.192 / 1.404 | 1.11–1.29 / 1.30–1.73 |
| Same belt, province | 1.129 / 1.346 | 1.125 / 1.336 | |
| Steepest range, local (1 km paths) | 1.196 / 1.452 | 1.205 / 1.405 | 1.10–1.18 / 1.24–1.46 |
| Same belt, local | 1.106 / 1.280 | 1.100 / 1.257 | |

- Province and local maps of the steepest range lose their marbling and show long
  ridges and valleys; the same belt's maps change little.
- Straight runs and river courses at level 1 are unchanged; at levels 2 and 3 the
  share of channel cells in straight runs moves by at most 0.011.
- Nested maps agree in tone about as before. On steep ground the steepest range's
  local map reads within 0.8 luminance levels of its province in the atlas (1.9
  before) and within 1.4 in the relief theme (0.8); the same belt's and the
  volcano's differences between levels move by at most 0.8; on all land the
  steepest range's province reads 3.4–3.9 levels darker than its region (3.0–3.5).
  Texture changes by at most 0.3.
- Cached level-2 and level-3 tiles are rebuilt on first use, and level-1 tiles under
  the new identity.
