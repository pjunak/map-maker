# Relief warp octaves the tiles resolve — 2026-11-10

Decision: [ADR-0123](../../adr/0123-relief-warp-spares-octaves-a-level-resolves.md).
Catalog entry: D25 in the [decision catalog](../../decisions/regional-maps.md).

## Question

Drawn beside the Annapurna, province and local maps of Aethelara's steepest range
showed marbled, hooked forms instead of long ridges and valleys. Where do they come
from?

## Method

Aethelara (`planet-3200k-v31`) at the steepest range (129.966° W 1.862° S) and the
same belt (132.564° W 4.253° S): province windows of 60 km at 117 m pixels and local
windows of 20 km at 39 m, measured on their tile relief (`elevation_m`), beside
Copernicus DEM windows of the same size (Annapurna, Taiwan's Central Range, Zagros,
northern Apennines, Nevada; sources as in the
[province slopes report](2026-11-09-province-slopes-against-earth.md)).

- **River sinuosity:** for channels draining at least 10 km² (province) or 1 km²
  (local), routed by steepest descent between pixels, the path length over the
  chord of 5 km (province) or 1 km (local) of path; median and 90th percentile.
- **Straight runs:** the share of channel cells in runs of ten or more identical
  steps, the measure of [ADR-0106](../../adr/0106-wind-regional-valleys-below-the-tile-mesh.md).
- **Orientation coherence:** the median coherence of the gradient's structure
  tensor over 1.5 km (province) or 300 m (local); 1 is one direction.

## The warp folds what the tiles resolve

Sampled without the relief warp (ADR-0106), the steepest range's province tiles
show long valleys and ridges in steady directions, faceted by the 1 km mesh. Sampled
through it, the same tiles turn into marbled swirls. The warp bends every octave
by 0.15 of its wavelength, and a province window adds octaves of 5, 2.5 and 1.25 km.
These are valleys the 1 km tiles already carry; at a strain near 1 the
area-preserving flow folds them into hooks. Region maps add only 10 and 5 km
octaves to a 5 km mesh, which resolves neither, and show no swirls.

The hooks show in the tail of river sinuosity. On the steepest range the most
sinuous tenth of 5 km province paths stood at 1.47 and of 1 km local paths at 1.45,
against the Annapurna's 1.37 and 1.28.

## Candidates

Each octave's strength eases from full at a number of its level's spacings to none
at twice that number, smoothly in the logarithm of wavelength. Level-2 and level-3
tiles were regenerated for each, since level parents sample the coarser relief
through the warp.

| River sinuosity, median / 90th percentile | Steepest range province | Same belt province | Steepest range local | Same belt local |
|---|---|---|---|---|
| HEAD (all octaves full) | 1.191 / 1.468 | 1.129 / 1.346 | 1.196 / 1.452 | 1.106 / 1.280 |
| Full to 3 spacings, none from 6 | 1.192 / 1.404 | 1.125 / 1.336 | 1.205 / 1.405 | 1.100 / 1.257 |
| Full to 2.5, none from 5 | 1.190 / 1.421 | 1.127 / 1.352 | 1.183 / 1.372 | 1.082 / 1.237 |
| Full to 2, none from 4 | 1.181 / 1.377 | 1.112 / 1.316 | 1.168 / 1.322 | 1.080 / 1.185 |
| Earth, five ranges | 1.11–1.29 / 1.30–1.73 | | 1.10–1.18 / 1.24–1.46 | |

The Annapurna stands at 1.169 / 1.369 (province) and 1.112 / 1.281 (local).

- Every taper removed the marbling from the drawn maps of the steepest range; its
  local maps show long ridges and valleys.
- Stronger tapers matched the Annapurna's sinuosity on the steepest range, but
  straightened the same belt's local rivers below every Earth range (1.08 against
  1.10–1.18). That belt's rivers sat at Earth's straight end even with all octaves.
- With full strength to three spacings and none from six, both sites stay within
  Earth's range, and the steepest range's most sinuous local paths fall from 1.45
  to 1.41.
- Straight runs and coherence barely move (province 0.209 → 0.211 and 0.363 →
  0.364 of channel cells; local 0.149 → 0.138 and 0.301 → 0.306). Generated relief
  holds more straight runs than Earth's (0.03–0.27 and 0.04–0.18) under every
  setting.

Measures of contour curvature and orientation coherence did not separate the
swirls: the warp's turns add the direction variety Earth's relief has (coherence
0.21–0.40 on Earth's province windows, 0.37–0.46 generated).

## Disposition

Adopted as ADR-0123, with the octaves at full strength up to three spacings of
their level and none from six. Scripts and images are kept locally in
`artifacts/research-notes/province-slopes/` (`warp_eval.py`, `warp_metrics.py`),
not tracked in the repository.
