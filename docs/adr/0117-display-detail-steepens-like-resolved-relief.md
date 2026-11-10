# ADR-0117: Shrink display detail as finer relief steepens

- Status: superseded by [ADR-0122](0122-display-detail-adds-earths-relief-below-each-mesh.md):
  detail adds Earth's relief below each level's mesh, which does not steepen as
  `spacing^-0.5` below the province.
- Date: 2026-11-09
- Supersedes the detail height law of
  [ADR-0088](0088-nested-regional-detail-levels.md) (display detail per level);
  follows [ADR-0105](0105-regional-levels-see-level-1-slopes.md) and
  [ADR-0116](0116-shade-level-one-slopes-in-full.md).
- Its fine-pixel darkening came from display valleys carved at the pixel size, not
  from detail octaves; [ADR-0118](0118-carve-display-valleys-at-their-level.md)
  removes it.

## Context

Display detail stands in for relief a level's mesh cannot resolve. Its wavelength
is six mesh spacings, and since 2026-10-11 its height has shrunk as `spacing^1.2`
(ADR-0088), chosen by eye while every level was still shaded unscaled. A week later
colour and hillshade began to see each level's slopes scaled to level 1 by
`spacing^0.5` (ADR-0105), on the assumption that finer levels show steeper slopes.

The two laws contradict each other. Detail slopes went as `spacing^1.2 / spacing =
spacing^0.2`, gentler with each finer level, and were then scaled down again. Below
the mesh spacing a map's texture is almost all display detail, so it fell about
threefold per level. On Aethelara (`planet-3200k-v31`, `v23` tiles), with each level
drawn at pixels a third of its spacing, the atlas luminance about its 3-pixel mean
had an rms of:

| Site | Region | Province | Local |
|---|---:|---:|---:|
| Steepest range (129.966° W 1.862° S) | 12.7 | 9.5 | 6.9 |
| Same belt (132.564° W 4.253° S) | 9.0 | 4.3 | 2.4 |
| Volcano (117.091° W 22.238° N) | 7.0 | 1.9 | 0.6 |

Local maps looked smooth beside their province: the volcano a blurred cone with a
white cap, the steepest range smeared.

## Decision

1. **Detail steepens as the slope factor assumes.** Detail height shrinks as
   `spacing^(1 - REGION_SLOPE_EXPONENT)`, now `spacing^0.5`, so its slopes steepen
   as `spacing^-0.5` and, scaled to level 1, every level shows the same texture.
   The exponent is derived from the slope exponent rather than set apart from it.
2. Level 1 is unchanged. A province's detail is 3.1 times as high as before and a
   local map's 9.5 times: 0.45 and 0.2 of level 1's, at a fifth and a twenty-fifth
   of its wavelength.
3. Tiles and exported relief do not change; only drawn images do.

## Alternatives considered

Measured with windows recomposed per candidate, so valley carving sees the new
detail (slope exponent : detail exponent).

- **0.4 : 0.6** (a self-affine relief with Hurst exponent 0.6): about as much
  texture, and it would also change ADR-0116's tone calibration.
- **0.3 : 0.7:** as much texture, but finer levels darker (the same belt's local
  map −4.7 against its province, −9.7 at finer pixels).
- **0.5 : 0.8:** a compromise that still lost a third of the texture per level at
  the volcano.

## Consequences

| Pixels a third of the spacing | Steepest range | Same belt | Volcano | Basin front |
|---|---:|---:|---:|---:|
| Texture, region / province / local | 12.7 / 12.7 / 12.0 | 9.0 / 7.5 / 6.5 | 7.0 / 5.7 / 5.4 | 2.6 / 1.4 / 1.2 |
| Atlas local − province (was) | +0.5 (−0.6) | −3.2 (−4.2) | −2.1 (−2.2) | +0.3 (+0.3) |
| Atlas province − region (was) | −2.2 (+0.8) | −1.8 (+1.4) | −3.2 (−1.9) | +2.5 (+2.6) |

- Local maps show ridges, gullies and eroded cones at their own scale, and nested
  maps carry the same texture. Provinces gain a deeper valley network, since valley
  carving cuts as deep as the detail is high. On the steepest range the province
  turns rockier and less snowy, closer to its region.
- Plains stay smooth: detail there keeps its lowest ruggedness.
- Display relief is rougher than the tiles: its 99th-percentile pixel slope on a local
  map rose from 0.4-1.5 to 1.6-2.4. Colour and hillshade see it scaled to level 1.
- A local map drawn with pixels an eighth of its spacing resolves more detail
  octaves and reads 4-6.5 luminance levels darker than its province (1-4 before).
