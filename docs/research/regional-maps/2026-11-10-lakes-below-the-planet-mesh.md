# Lakes below the planet mesh — 2026-11-10

Decision: [ADR-0126](../../adr/0126-lakes-below-the-planet-mesh.md).
Catalog entry: D30 in the [decision catalog](../../decisions/regional-maps.md).
Follows the plan's "regional lakes below the planet mesh" item.

## Question

The planet makes lakes of at least two mesh nodes, a few hundred square
kilometres on Aethelara's 3.2 million-node mesh, and its tiles drain fully, so
regional maps drew no lake smaller than that except in craters, chasms, calderas
and behind volcanic dams. Where, how many and how large should lakes below the
planet mesh be, and how can every level draw the same ones?

## Method

- **Earth's lakes.** HydroLAKES 1.0 points (Messager et al. 2016; 1.43 million
  lakes of at least 0.1 km²; natural lakes and regulated natural lakes, not
  reservoirs), counted on half-degree cells in decades of area.
- **Earth's climate and relief.** WorldClim 2.1 at 10′: warmest-quarter
  temperature (bio10), annual temperature and precipitation; P/PET with the
  planet's own Hargreaves PET; 2.5′ elevation, whose standard deviation within a
  cell is its relief.
- **Fit.** Poisson regression of each decade's counts with land area as exposure:
  a piecewise-linear curve of warmest-quarter temperature (knots 2-30 °C), plus
  log relief and log P/PET (capped at 1.5).
- **Aethelara.** `planet-3200k-v33`; region, province and local windows drawn
  with tiles from the build's cache; lakes counted as components of lake pixels
  by decade, against the counts the density predicts over the window's land.

## Earth's small lakes

Lakes of 0.1-1 km² per 1,000 km² (mean over cells) and land under lakes below
100 km²:

| Humid lowlands (relief < 100 m, P/PET > 0.5), warmest quarter | Lakes | Area |
|---|---:|---:|
| below 5 °C | 61 | 4.5 % |
| 5-11 °C | 85-89 | 6.4-6.7 % |
| 11-14 °C | 52 | 4.2 % |
| 14-17 °C | 22 | 2.3 % |
| 17-20 °C | 8.8 | 1.0 % |
| 20-23 °C | 5.6 | 0.6 % |
| above 23 °C | 2-3 | 0.2-0.4 % |

- **Relief.** In humid land with 8-17 °C summers, from 54 lakes per 1,000 km²
  where relief is below 25 m to 2.7 at 400-800 m: twenty times fewer.
- **Dryness.** Lowlands with P/PET below 0.1 hold 0.13 per 1,000 km²; above 1.5,
  53.
- **Places.** Finland 19 per 1,000 km² and 4.9 % of land under small lakes, the
  Quebec-Ontario shield 71 and 5.7 %, the Canadian Shield north 173 and 11.7 %,
  West Siberia 44 and 5.1 %, Poland's young moraines 16 and 1.5 %, France 3.5
  and 0.1 %, the Alps 1.7, the Amazon lowland 6.1, the Sahara none.
- **Sizes.** 1.24 million lakes of 0.1-1 km², 165,000 of 1-10 and 13,000 of
  10-100: each decade 7.5, then 12 times fewer. Mean depth 3.2, 4.1 and 6.4 m;
  shore development 1.5, 1.9 and 3.0.
- **Patchiness.** Where the fit predicts at least five lakes, the observed count
  scatters about it with a log spread of 1.8; the typical cell holds a quarter
  of the mean. Lake districts are patches of glacial and thermokarst history the
  climate alone does not tell.

## The fit

Lakes of 0.1-1 km² per 1,000 km² at relief 50 m and P/PET 1:

| Warmest quarter | 2 °C | 8 | 11 | 14 | 17 | 20 | 23 | 26 | 30 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Lakes | 3.6 | 46 | 29 | 16 | 5.9 | 5.1 | 2.9 | 1.2 | 2.3 |

- Relief exponent −0.66, P/PET exponent 1.06; observed over predicted by relief
  bins 0.45-1.39, by P/PET bins 0.83-1.44.
- The larger decades fit alike (relief −0.75 and −0.67), with weaker P/PET
  exponents (0.72, 0.32): closed lakes of dry basins are larger. One density
  with fixed decade shares keeps the rule simple.
- Applied to Aethelara (relief over about 30 km on the 12 km mesh), the fit
  gives 3.95 lakes of 0.1-1 km² per 1,000 km² of land, 45 % of Earth's 8.8:
  fewer of its lowlands are cool, flat and wet. The densest land lies in the
  southern continent's lowlands at 60-65° S and the north-eastern continents' far
  north, up to 400 per 1,000 km² within districts; 60 % of land holds fewer than
  one, 4 % more than 20.

## Drawing them

Sites fixed to the world are dug as basins into each window's relief and its
water balance fills them (ADR-0126). Province windows of 40 km radius drawn on
the same cached tiles:

| Basins | Drawn over intended area (median), by decade 0.1 / 1 / 10 km² | Drawn over expected count |
|---|---|---|
| Fixed depth, 6-13 m | 0.40 / 0 / 0 | 0.41 |
| Carved to the footprint's lowest ground | 0.78 / 0.67 / 0.25 | 0.75 |

- With fixed depths, the ground across a larger lake fell more than its basin
  was deep; at the region level a 1-10 km² lake filled 15 % of its area and
  none of 10-100 km² held water.
- Carved, lakes fill most of their footprint; merging and coasts take the rest
  of the count.

Adopted, on `planet-3200k-v33` (lakes per decade drawn / expected from the
density over the window's land; land under small lakes):

| Window | Density, per 1,000 km² | Drawn / expected | Area | Fill, median |
|---|---:|---:|---:|---:|
| Lake district 80.7° E 61.4° N, region (150 km) | 124 | 191 / 316 | 4.3 % | 0.61-0.71 |
| The same, province (40 km) | 200 | 180 / 290 | 9.5 % | 0.49-0.78 |
| The same, local map (10 km) | 279 | 320 / 520 | 10.2 % | 0.60-0.79 |
| Southern district 64.8° E 62.1° S, province | 78 | 142 / 193 | 4.7 % | 0.43-0.82 |
| Temperate lowland 27.1° E 41.8° S, province | 2.1 | 18 / 12 | 0.43 % | 1.0 |
| Dry interior 135.1° E 10.9° S, province | 1.9 | 2 / 11 | 0.01 % (playas 0.11 %) | |
| Cold mountains 137.6° E 51.3° N, province | 1.9 | 9 / 11 | 0.06 % | 0.66 |
| Steepest range 130.0° W 1.9° S, province (60 km) | 0.01 | 0 / 0 | | |

- The lake district covers 4-10 % of its land with small lakes, as Earth's
  shield and thermokarst districts do (4.9-11.7 %); a temperate lowland 0.4 %
  (Earth's humid lowlands at 17-20 °C, 1.0 %); tropical mountains none.
- In dry climates the basins hold playas: hollows now gather the Budyko runoff of
  their climate, not an assumed 0.3 m a year, which had made them overflow.
- Every level draws the same lakes: overlapping windows agree on more than 98 %
  of shared lake cells (test), and nested maps hold the coarser map's sites.
- Composed on cached tiles, a region and a local window took 9.1 and 13.0 s with
  small lakes and 10.6 and 13.6 s without.
- Larger basins carved into sloping ground keep a dry bank inside their
  footprint, which hillshade shows as a light rim on some local-map lakes.

## Disposition

Adopted as ADR-0126 (`planet-blended-tiles-v26`). Scripts are kept locally in
`artifacts/research-notes/regional-lakes/` (`hydrolakes_npz.py`,
`earth_lakes.py`, `earth_fit2.py`, `planet_density.py`, `measure_lakes.py`), not
tracked in the repository; the HydroLAKES and WorldClim downloads were deleted
after the fit.

## References

- Messager, M. L. et al. (2016). Estimating the volume and age of water stored in
  global lakes using a geo-statistical approach. *Nature Communications* 7,
  13603 (HydroLAKES).
- Fick, S. E. and Hijmans, R. J. (2017). WorldClim 2: new 1-km spatial resolution
  climate surfaces for global land areas. *International Journal of
  Climatology* 37, 4302-4315.
