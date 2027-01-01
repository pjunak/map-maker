# ADR-0116: Shade the slopes level 1 resolves in full at every level

- Status: accepted (experimental product path)
- Date: 2026-11-09
- Refines [ADR-0105](0105-regional-levels-see-level-1-slopes.md) (slopes scaled to
  level 1).
- Decision 1 amended by [ADR-0120](0120-colour-nested-maps-by-the-same-terrain.md):
  only the hillshade sees the split gradient; colours, vegetation and waterfalls see
  the whole slope scaled.

## Context

Atlas colours, parchment vegetation, hillshade and waterfalls see a window's slopes
scaled to the level-1 mesh, multiplied by `(spacing / 5 km)^0.5` (ADR-0105): 0.45
for provinces and 0.2 for local windows. The factor was the steepening of slopes
per finer level, and it was applied to the whole gradient.

Finer levels steepen only finer relief. The relief level 1 resolves, such as a
mountain flank over kilometres, has the same slope at every level, and scaling it
flattened the flanks of finer maps. On Aethelara's steepest range (`planet-3200k-v31`,
`planet-blended-tiles-v23`; 129.966° W 1.862° S), with each level drawn at pixels a
third of its mesh spacing:

- scaled slopes had medians of 0.18, 0.15 and 0.14 at the region, province and
  local level, but the hillshade averaged 0.62, 0.78 and 0.86 of flat ground: the
  range's large flanks face away from the light, and only the region shaded them;
- in the atlas the province read 8.4 luminance levels brighter than the region and
  the local map 3.0 brighter than the province (10.6 and 5.3 at pixels an eighth of
  the spacing); at equal 39 m pixels the local map read 13 levels brighter;
- unshaded, the levels agreed within 2 levels.

## Decision

1. **Broad slopes in full.** The gradient of display relief smoothed by a Gaussian
   of 2.5 km, half the level-1 spacing, over the window's own disc counts in full.
   Only the rest of the gradient is scaled by the level's factor
   (`REGION_SLOPE_RESOLVED_M`, `window_shading`). Colours, hillshade and waterfalls
   all see the result.
2. **The factor stays.** Finer relief still steepens as `spacing^0.5`. Meshes coarser
   than level 1 scale their whole gradient, as before.
3. Tiles and exported relief do not change; only drawn images do.

## Alternatives considered

Measured as the atlas luminance difference between levels, in 2 km means over a
20 km disc, at the steepest range, the same belt at 132.564° W 4.253° S, a volcano at
117.091° W 22.238° N and the basin front at 56.869° E 30.703° N.

- **A lower exponent on the whole gradient** (0.3): it halved the steepest range's
  differences (province − region +4.1, local − province −0.7) and left it shading
  the flanks unevenly between levels; 0.15 overshot the local level to −6.5.
- **A lower exponent with broad slopes in full:** finer levels darkened, the local
  map by −4.0 (0.25) at the steepest range and −5.4 at the same belt.
- **Smoothing over 5 km:** about the same, slightly worse at both ranges.

## Consequences

| Atlas, pixels a third of the spacing: all land | Steepest range | Same belt | Volcano | Basin front |
|---|---:|---:|---:|---:|
| Local − province | +3.0 → −0.6 | −5.6 → −4.2 | −1.8 → −2.2 | +0.2 → +0.2 |
| Province − region | +8.4 → +0.8 | −1.2 → +1.4 | +3.3 → −1.9 | +2.5 → +2.5 |

- On the steepest range the hillshade now averages 0.62, 0.60 and 0.59 at the three
  levels. With the province at 117 m pixels and the local map at 39 m, as nested
  maps are drawn, the local map reads 2.0 levels brighter (6.0 before), 4.9 on the
  steepest ground (10.8).
- Province and local maps shade mountain flanks as regions do: darker where they
  face away from the light, brighter where they face it. Flat ground is unchanged.
- Still open ([report](../research/regional-maps/2026-11-09-nested-map-tone.md#what-remains)): the
  relief theme colours each level by its display relief's height, which differs
  between levels; the same belt's local map is greener-darker in colour; and where
  levels steepen less than the factor assumes, local maps shade their fine relief
  faintly.
