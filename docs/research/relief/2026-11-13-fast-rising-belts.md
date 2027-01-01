# Fast-rising belts — 2026-11-13

Catalog entry: D11 in the [decision catalog](../../decisions/relief.md).
Follows [hypsometry](2026-11-12-hypsometry.md#what-remains).
Decision: [ADR-0141](../../adr/0141-steep-channels-erode-faster-than-slope.md).

## Question

Aethelara's channels rising at 1–3 mm/yr were twice as steep as Earth's, and 1,585 of
the 3.2M build's 12 km cells stood above 6 km where Earth has 24. How steep are
Earth's mountains and how high do they reach at the planet's scales, and what makes
Aethelara's differ?

## Earth

**Channel steepness by erosion rate.** In 2,215 basins of 20–5,000 km² dated by
cosmogenic 10Be (OCTOPUS v.2), with k_sn at θ = 0.45 from Copernicus GLO-90
([relief by erosion rate](../regional-maps/2026-11-11-relief-by-erosion-rate.md)), the median k_sn is
48, 86, 112, 168, 181 and 219 m^0.9 at erosion rates below 0.03, 0.03–0.1, 0.1–0.3,
0.3–1, 1–3 and over 3 mm/yr. Steepness grows slowly with rate. Erosion E = K k_sn^n
fitted on the logarithms gives n = 1.1 by least squares of E on k_sn and 3.3 the
other way round (r = 0.58), 1.9 by reduced major axis; within studies of five or more
basins spanning half a decade of rates, 0.65, 4.3 and 1.7 (1,855 basins). With noise in both, the
slope exponent is about 2, as Harel et al. (2016) found on a global 10Be compilation.

**Peaks and the snowline.** ETOPO 2022 on the planet's own meshes
([hypsometry](2026-11-12-hypsometry.md)), Antarctica and Greenland left out, against
the planet's own snowline function (warm-season freezing level plus 300 m) run on
Earth's land:

| Cells | Land more than 1 / 1.5 / 2 km above the snowline | Highest above it | Steepest slope to a neighbour above 2 km, median / p90 |
|---|---|---:|---|
| 48 km | 0.012 / 0.000 / 0.000 % | 1.26 km | 0.011 / 0.034 |
| 12 km | 0.038 / 0.002 / 0.0001 % | 2.2 km | 0.026 / 0.078 |

Earth's ranges stop about 1.5 km above the snowline, as the glacial buzzsaw has it
(Egholm et al. 2009); no 12 km cell stands above 6.4 km. Its glaciers outside the two
ice sheets cover about 706,000 km² and average about 220 m thick (Farinotti et al.
2019).

## Aethelara before

The 3.2M v36 build, mountain ice at its surface and polar ice sheets left out: land
more than 1, 1.5 and 2 km above the snowline 0.378, 0.254 and 0.146 %, up to 4.4 km
above it; the steepest slope to a neighbour above 2 km had a median of 0.047 and a 90th
percentile of 0.100; k_sn by uplift rate 16, 51, 127, 227 and 358 (below 0.03 to
1–3 mm/yr). Bedrock alone stood more than 1.5 km above the snowline on 0.075 % of the
land. Ice on ranges covered 0.66 % of the land and averaged 709 m thick.

With n = 1 a steady channel's steepness grows in proportion to the uplift it keeps up
with, so fast belts rose steep and high, and slowly eroding ground stayed gentle.

## Laws tried

On the 200,000-node planet with its climate pass (Earth at 48 km for the slope
measures):

| Law | Above 1 km | k_sn, 0.03–0.1 / 0.1–0.3 / 0.3–1 / 1–3 mm/yr | Bedrock over 1 / 1.5 km above the snowline | Steepest slope above 2 km, median |
|---|---:|---|---|---:|
| Earth | 17.8 % | 86 / 112 / 168 / 181 | 0.012 / 0.000 % | 0.011 |
| n = 1 (v36) | 17.8 % | 58 / 142 / 251 / 398 | 0.139 / 0.062 % | 0.031 |
| n = 2, S_ref 0.005 | 41.3 % | 71 / 116 / 154 / 217 | 0.016 / 0.003 % | 0.008 |
| S (1 + S / 0.01) | 10.8 % | 46 / 95 / 142 / 234 | 0.004 / 0.003 % | 0.021 |
| Adopted, refitted | 16.3 % | 54 / 105 / 156 / 243 | 0.008 / 0.003 % | 0.019 |

k_sn on the planet is measured along each node's receiver edge over its length on a
12 km mesh (`river_length_scale`), channels draining 1,000–100,000 km² and ice-free;
land above 1 km leaves all ice out. For n = 2 erosion is K (A + A0)^m S (S / S_ref).

- **Slope exponent 2** brought every channel's steepness to Earth's, but gentle ground
  hardly erodes: refitted with shield, swell and middle uplift, inherited relief and
  the reference slope, land 700–1,500 km from the coast still stood at a median 1,060 m
  against Earth's 481 m (best of 16 evaluations, error 0.95).
- **Linear on gentle ground, quadratic on steep ground**, K (A + A0)^m S (1 + S / S_c),
  keeps the interiors the hypsometry fit made and erodes steep channels as the square
  of slope. Since it erodes at least as fast as n = 1, the planet stood lower until
  refitted.

## Fit

Nelder–Mead over shield and swell uplift, inherited relief, erodibility and S_c on the
200,000-node planet with its climate pass, against Earth's land without its ice
sheets, the Tibetan Plateau and the Altiplano at 48 km (70.8 / 38.3 / 17.8 / 6.9 /
3.0 % above 0.2 / 0.5 / 1 / 1.5 / 2 km; Aethelara has no plateau of their size), the
coast-band medians, k_sn in the four faster bins and bedrock more than 1 km above the
snowline. The best fits (error 0.29–0.30) lay at shield ×1.06–1.22, swell ×1.1–1.4,
erodibility ×0.84–0.88, inherited relief ×1.05–1.18 and S_c 0.009–0.011.

## Mesh

Slopes between nodes depend on the spacing, so a fixed S_c eroded finer meshes harder:
without a climate pass the mean height fell from 554 m at 200,000 nodes to 535 at
800,000 and 496 at 3.2M. Between 12 and 48 km the steepest slopes on high ground fall
as spacing^-0.62 on Earth and spacing^-0.23 on the planet. S_c is set on a 12 km mesh
and scaled as spacing^-0.4, held at its 48 km value on coarser meshes like the river
length: means are then 555, 559 and 542 m at 200,000, 800,000 and 3.2M nodes, and the
200,000-node planet's S_c stays 0.010.

## Adopted

Erosion is K (A + A0)^m S (1 + S / S_c), S_c = 0.0174 on a 12 km mesh and
0.0174 × (spacing / 12 km)^-0.4 on coarser ones (0.010 at 48 km). Erodibility 2.9e-6,
shield uplift 17 m/Myr, swell uplift 43 m/Myr and inherited relief 440 m
(`sphere-mesh-stream-power-v37`). Regional tiles keep linear erosion: they are fitted
to the planet's heights.

## Effects

The 3.2M build, mountain ice at its surface, polar ice sheets left out:

| | Earth (12 km) | v36 | v37 |
|---|---:|---:|---:|
| Land more than 1 / 1.5 / 2 km above the snowline | 0.038 / 0.002 / 0.0001 % | 0.378 / 0.254 / 0.146 % | 0.096 / 0.054 / 0.012 % |
| Bedrock more than 1 / 1.5 km above it | | 0.191 / 0.075 % | 0.022 / 0.006 % |
| Steepest slope above 2 km, median / p90 | 0.026 / 0.078 | 0.047 / 0.100 | 0.028 / 0.052 |
| k_sn, 0.1–0.3 / 0.3–1 / 1–3 mm/yr | 112 / 168 / 181 | 127 / 227 / 358 | 107 / 163 / 249 |
| 12 km cells above 6 / 7 km | 24 / 0 | 1,585 / 264 | 4 / 0 |
| Highest point (bedrock) | | 7,872 m | 6,135 m |
| Land above 1 / 2 km | 17.8 / 3.2 % (no plateaus) | 16.3 / 3.7 % | 15.8 / 2.2 % |
| Median height | 379 m (all) | 360 m | 399 m |

- **Coast bands:** medians 129 / 430 / 423 / 650 m within 100, at 100–300, 300–700 and
  700–1,500 km, against Earth's 150 / 379 / 444 / 491 m.
- **Climate:** land runoff 264 → 245 mm, ice 3.5 → 2.7 % of land, Köppen A / B / C /
  D / E 23 / 31 / 21 / 16 / 8 → 25 / 28 / 23 / 17 / 7 %.
- **Rivers and lakes:** Hack exponent 0.538 → 0.528; lakes 498 → 519, 70 of them
  endorheic, covering 1.3 % of land.
- **Mountain ice** covers 0.17 % of land instead of 0.66 %, still 801 m thick on
  average.

**Ranges against Earth's**, 12 km cells within 150 km (maximum / 95th percentile / mean):

| Range | Uplift | v36 | v37 | Earth at the same scale |
|---|---:|---|---|---|
| Range A (equatorial) | 3.1 mm/yr | 7,046 / 6,398 / 2,104 m | 3,988 / 3,111 / 1,191 m | Andes at Chimborazo 4,189 / 3,884 / 1,661 m |
| Basin-front range | 2.7 mm/yr | 5,959 / 5,275 / 2,785 m | 3,586 / 3,085 / 2,080 m | Andes at Aconcagua 4,939 / 4,261 / 2,198 m |
| Alps-like massif (hard rock) | 0.9 mm/yr | 7,857 / 7,009 / 5,862 m | 6,019 / 5,631 / 4,499 m | Himalaya at Everest 6,442 / 5,614 / 3,652 m |

Land rising faster than 2 mm/yr stands at a median 2,769 m (5,768 m before), its 90th
percentile at 4,040 m (7,129 m). The hard-rock massif stays high and broad.

Regional windows at the six sites of the [river-runoff report](../maps-and-app/2026-11-11-rivers-by-runoff.md)
(region 600 km, province 150 km and local map 30 km across 900 pixels; v36 against v37):

- **Look.** Range A's province map draws a lower, greener chain with snow only on its
  crest, where v36 drew a broad snowfield; the basin-front range and the Alps-like
  massif carry less snow.
- **River ink** per 1,000 land pixels (region / province / local): range A 29 / 37 / 36
  → 26 / 32 / 32, the basin front 18 / 21 / 8 → 16 / 21 / 19, the temperate lowland
  25 / 18 / 11 → 24 / 20 / 19, the Alps-like range 21 / 20 / 14 → 22 / 25 / 19.
- **Overlap.** Shifted twins draw river ink in the same places, 0.966–1.000 within a
  pixel (0.957–1.000), and solid ink agrees at 0.88–1.000 (0.64–1.000).
- **Nesting** is 0.71–0.92, except on the basin front, where the local map takes 0.55 of
  the province's ink inside its disc (0.73).

## What remains

- **Mountain ice is too thick.** Ice on ranges averages 801 m, about three and a half
  times Earth's glaciers, and lifts land more than 1 km above the snowline from 0.022 %
  (bedrock) to 0.096 %, against Earth's 0.038 %.
- **The fastest belts** stay a third steeper than Earth's (k_sn 249 against 181).
- **Slowly eroding ground is gentler than Earth's** (k_sn 20 and 53 against 48 and 86
  below 0.1 mm/yr), though Earth's slow 10Be basins are sampled where there is relief.
- **Basin-front nesting.** The local map on the basin front draws 0.55 of its
  province's rivers within a pixel (0.73 before).
- **No Tibet**, as before.

Scripts are kept locally in `artifacts/research-notes/hypsometry/` (`peaks.py`,
`slope_n.py`, `fit4.py`, `fit5.py`, `fit6.py`, with `variants.py` and `earth_hyps.py`
from the hypsometry report), not tracked in the repository.

## References

- Egholm, D. L., Nielsen, S. B., Pedersen, V. K. and Lesemann, J.-E. (2009). Glacial
  effects limiting mountain height. Nature 460, 884–887.
- Farinotti, D. and others (2019). A consensus estimate for the ice thickness
  distribution of all glaciers on Earth. Nature Geoscience 12, 168–173.
- Harel, M.-A., Mudd, S. M. and Attal, M. (2016). Global analysis of the stream power
  law parameters based on worldwide 10Be denudation rates. Geomorphology 268, 184–196.
- Codilean, A. T. and Munack, H. OCTOPUS v.2, CRN Denudation Global collection.
  University of Wollongong, doi:10.25900/g76f-0h45.
- NOAA National Centers for Environmental Information (2022). ETOPO 2022 15 Arc-Second
  Global Relief Model. doi:10.25921/fd45-gt74.
