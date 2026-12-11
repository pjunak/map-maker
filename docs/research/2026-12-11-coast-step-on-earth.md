# A coast step, tried on Earth

2026-12-11. Question: the owner proposes a step that improves the drawn coast and adds
islands, with a strength setting, guided by the continental analysis, climate and ice.
Before anything is built: on Earth's own coast, smoothed to a drawing's precision, what
does the real coast hold that the smoothed one lacks, can a cheap coarse build (a "scout")
say where, and which source can give the shapes: flooding a scout's relief, flooding the
full build's relief, or generated shapes? Nothing in the product changes here.

The design this tests came from a consultation with Gemini 4 Neon
(`artifacts/research-notes/geography-2026-12-10/consultation/answers/k1-neon.md`, checked
in `k1-claims-check.md` beside it): scout, coast plan by coast type, strength setting,
adoption as a new source map ([ADR-0095](../adr/0095-export-the-refined-coast-as-a-source-map.md)),
one full build, and zoomed maps that add finer detail by coast type (decision
[D29](decision-catalog.md)'s deferred item).

## What follows from it

1. **A scout is good for fields, useless for shapes.** A 225,000-node build (48 km nodes,
   two minutes) gives the full build's coastal fields per 300 km of coast (former ice
   0.99, coastal height 0.88, leading margin 0.89 correlation), and its former ice follows
   Earth's cold coasts (0.94). Flooding its relief lengthens the coast by 1–5 %.
2. **Flooding the full build's relief makes inlets, but only drowns.** It reaches Earth's
   coast length when it floods five to eight times the area of Earth's bays, and it makes
   about 200 islands where Earth has 620. Earth's coast against its smoothed line is
   two-sided: the land outside the line (islands, peninsulas) is larger than the bays.
3. **Generated shapes reach Earth's length and island counts, but are blobs.** With one
   strength everywhere they move three times Earth's area and spread the detail evenly.
   A strength that varies by district (lognormal) comes close on length, island counts and
   patchiness, and still moves twice Earth's area: Earth's inlets and island chains are
   thinner and longer than noise makes them.
4. **Coast type says little about where, at this scale.** Coastal height, warm-month
   temperature, shelf and latitude together explain 8 % of where Earth's coast is
   intricate on the 12 km mesh. Cold coasts are more intricate (median 1.6–1.7 times the
   smoothed line) than warm ones (1.1–1.3), and warm high coasts are the smoothest (1.09),
   but the spread inside every class is as wide as the difference between classes.
   Most of it is where archipelagos and drowned mountain belts happen to be: the Aegean,
   southern Chile and British Columbia are three times their smoothed line.
5. **Earth's detail is concentrated.** Half of the 300 km stretches gain under 23 %; a
   tenth more than double. Half of the real shore lies within 8 km of the smoothed line
   and a tenth beyond 95 km.

6. **Two directed sources together come close** (second trial, below): the sea let in
   along the full build's own rivers, and islands as a population of their own, both
   stronger in the same districts. Coast length 1.69 times the smoothed line (Earth
   1.64), half the shore within 8 km of it (Earth 8 km), 668 land bodies above 150 km²
   (Earth 620), inlets long and thin.

So the step needs the full build's rivers for its inlets, a separate island population,
and strength that sits in a few districts with most of the coast left nearly alone.
Where the districts are is mostly a choice (the author's, or a seeded draw with cold
coasts favoured), not something the fields decide. Because the inlets need the full
build, the order is: full build, coast step, adoption as a new source map, second full
build. A scout can still preview the districts, the former ice and the big rivers.

## Earth's coast against itself, smoothed

Earth's land on its 3.6M-node mesh (11.9 km nodes), smoothed over 12.5, 25 and 50 km,
cut at one half, land and enclosed sea under π(2σ)² dropped. Coast length is the sum of
the dual edges between land and sea.

| Smoothed over | Real / smoothed length | Poleward of 50° | Bays, km² per km of line | Land outside the line | Real shore from the line, km (p50 / p75 / p90) |
|---|---|---|---|---|---|
| 12.5 km | 1.38 | 1.46 | 1.11 | 1.62 | 6.8 / 10.3 / 34 |
| 25 km | 1.64 | 1.84 | 2.89 | 4.13 | 8.0 / 22.6 / 95 |
| 50 km | 1.96 | 2.30 | 5.65 | 8.72 | 17 / 54 / 233 |

By region, against the 25 km line: British Columbia and Alaska 2.99, the Aegean 2.99,
southern Chile 2.79, Norway 1.76, the US Atlantic plain 1.66, Finland and Sweden 1.37,
Ganges to Irrawaddy 1.36, Western Australia 1.32, West Africa 1.25, Galicia and Brittany
1.10. Real land bodies above 150 / 500 / 2,000 / 10,000 km²: 620 / 325 / 155 / 65; the
25 km line keeps 57 / 57 / 56 / 49. Per 300 km cell (883 cells with 100 km of line) the
ratio is 0.99 / 1.07 / 1.23 / 1.70 / 2.33 at p10 / p25 / p50 / p75 / p90.

The mesh sees only what is wider than about 12 km. Fjords and rias of 2–5 km are below
it and belong to the zoomed maps.

## The scout

The product's planet (committed code, relief v68, `generate_base` unchanged) on the 25 km
line as its land, at 225k, 800k, 1.6M and 3.6M nodes (2, 3, 4 and 8 minutes; 2.8 to
5.7 GiB).

- Per cell, 225k against 3.6M: former ice 0.993, coastal land height 0.881, leading-margin
  weight 0.888.
- Former ice against Earth's cold (14 °C less the warm month, clipped): 0.94. Cells with
  former ice over half: 27 %; Earth cells with a warm month under 8 °C: 24 %.
- Generated coastal height against Earth's, per cell: 0.04, as expected from plates of the
  generator's own. Its spread is Earth's up to the median (263 m against 213 m) and lower
  at the top (p90 511 m against 667 m).

## Flooding generated relief

Land below a rise, within a band of the line and joined to the sea through such land,
becomes sea. Ratios are coast length against the 25 km line (Earth: 1.64, with 2.89 km²
of bays per km).

| Relief from | 100 km band, 60 m: ratio | bays km²/km | Flooding Earth's bay area: ratio |
|---|---|---|---|
| 225k scout (48 km) | 1.05 | 13.8 | 1.01 |
| 800k (25 km) | 1.15 | 13.8 | 1.04 |
| 1.6M (18 km) | 1.21 | 13.9 | 1.05 |
| full 3.6M (12 km) | 1.59 | 15.8 | 1.20 |

The full build at a 100 km band and 120 m reaches 1.68 with 23.5 km² of bays per km,
inlets as long for their width as Earth's (reach over mean width 2.0 at the median; Earth
0.8, p90 5.7) and 226 / 106 / 62 / 48 land bodies. Flooding makes no land outside the line.

## Generated shapes

Land where the signed distance to the line plus A·N is positive, N five octaves of value
noise from 400 to 25 km.

| Strength | Ratio | Bays | Outside | Shore from line p50 / p75 / p90 | Bodies 150 / 500 / 2,000 / 10,000 | Cells p10 / p50 / p90 |
|---|---|---|---|---|---|---|
| Earth | 1.64 | 2.89 | 4.13 | 8 / 23 / 95 | 620 / 325 / 155 / 65 | 0.99 / 1.23 / 2.33 |
| 20 km everywhere | 1.28 | 5.76 | 6.24 | 15 / 24 / 34 | 165 / 73 / 56 / 50 | 0.95 / 1.25 / 1.62 |
| 35 km everywhere | 1.69 | 9.87 | 10.8 | 22 / 39 / 56 | 485 / 171 / 72 / 58 | 1.04 / 1.60 / 2.46 |
| by Earth's height and cold | 1.41 | 7.20 | 7.94 | 18 / 30 / 43 | 268 / 100 / 56 / 49 | 0.97 / 1.35 / 1.91 |
| by the 225k scout's height and ice | 1.41 | 7.16 | 7.80 | 18 / 29 / 42 | 264 / 97 / 58 / 52 | 0.98 / 1.35 / 1.91 |
| 10 km × exp(1.5 D), D by district | 1.61 | 6.41 | 8.46 | 15 / 50 / 142 | 490 / 215 / 107 / 71 | 0.98 / 1.09 / 2.56 |
| 6 km × exp(1.5 D) | 1.36 | 4.15 | 5.30 | 8 / 26 / 83 | 334 / 161 / 96 / 66 | 0.98 / 1.04 / 1.93 |

The rule "by height and cold" is the least-squares fit on Earth's cells without the ice
sheets' shores (R² 0.07); it hardly differs from one strength everywhere, and none of
these rows places detail where Earth has it (correlation per cell under 0.07).

`artifacts/research-notes/coast-step/sheet-g25.png` shows six regions by source. Earth's
British Columbia, Chile and Aegean are thin channels and chains of islands; the flood is
a ragged fringe and the noise is rounded bays.

## Directed sources

All strengths vary by district as above (× exp(1.5 D), capped at 150 km). Sources:

- **River inlets.** Land on a river of the full build (drainage of 1,500 km² or more)
  within the strength's distance of its mouth, along the river, becomes sea.
- **Channel network.** The line moves seaward by 0.4 of the strength, then thin channels
  along the zero lines of a noise are cut, deepest at the shore.
- **Fingers.** The noise of the earlier trial, stretched four times across the coast.
- **Islands.** Sea within 100 km of the line becomes land where a noise (300 to 25 km,
  stretched twice along the coast, amplitude ∝ wavelength^0.2), raised in the districts
  and lowered with distance from the line, passes a threshold.

| Source | Ratio | Bays | Outside | Shore from line p50 / p75 / p90 | Inlet reach / width p50 / p90 | Bodies 150 / 500 / 2,000 / 10,000 | Cells p10 / p50 / p90 |
|---|---|---|---|---|---|---|---|
| Earth | 1.64 | 2.89 | 4.13 | 8 / 23 / 95 | 0.8 / 5.7 | 620 / 325 / 155 / 65 | 0.99 / 1.23 / 2.33 |
| river inlets, 20 km | 1.54 | 3.05 | 0 | 8 / 30 / 66 | 3.8 / 6.9 | 63 / 57 / 55 / 49 | 1.00 / 1.19 / 2.71 |
| channel network, 20 km | 1.58 | 1.94 | 8.08 | 8 / 23 / 44 | 0.8 / 3.0 | 223 / 96 / 60 / 51 | 1.00 / 1.19 / 2.89 |
| fingers, 10 km | 1.79 | 5.84 | 6.83 | 15 / 36 / 82 | 0.9 / 4.0 | 317 / 210 / 124 / 55 | 1.00 / 1.31 / 3.17 |
| islands (threshold 1.5) | 1.36 | 0 | 3.66 | 7 / 9 / 43 | | 663 / 281 / 103 / 51 | 1.00 / 1.01 / 2.02 |
| river inlets 10 km + islands | 1.69 | 1.79 | 3.66 | 8 / 28 / 61 | 3.4 / 6.7 | 668 / 281 / 103 / 51 | 1.00 / 1.26 / 2.96 |

- River inlets give Earth's bay area for Earth's length: the first source that does not
  move too much land. Their inlets are, if anything, thinner than Earth's on this mesh
  (one node wide), where Earth's bays include broad ones.
- The channel network makes small islands only (60 above 2,000 km²; Earth 155) and most
  of its outside land is the strip the moved line adds.
- The combined row is short of Earth in large islands (103 above 2,000 km² against 155;
  the line alone has 56) and in the far tail of the shore (p90 61 km against 95), and its
  most intricate cells are more intricate than Earth's (p90 2.96 against 2.33).
- None of this places detail where Earth has it; only the statistics are compared.

`artifacts/research-notes/coast-step/sheet-directed-g25.png` shows the sources by region.

## What this does not settle

- The figures were tuned on one seed and one smoothing, by hand, in three runs. They show
  that the two sources can reach Earth's figures, not the values a product should use.
- The inlets follow rivers of a relief that the adopted coast will then change; the
  second build's rivers were not checked to drain into the inlets.
- The zoomed maps (features under 12 km: fjords, rias, skerries, barriers), where coast
  type is expected to matter most, were not measured: the cached Earth data ends at
  12 km. That needs a fine coastline (Natural Earth 1:10m or GSHHG).
- Former ice on Earth was taken from the warm month, not from ICE-6G.
- One master seed, one smoothing (25 km) for the builds.

## Rerun

Scripts and results are in ignored `artifacts/research-notes/coast-step/` (`RESUME.md`
there lists them). Inputs: the Earth caches of `artifacts/research-notes/hypsometry`
(`earth-3600000.npz`, from ETOPO 2022 60″, see the
[hypsometry report](2026-11-12-hypsometry.md)), `mountain-ice`
(`earth-climate-earth-3600000.npz`) and `continental-slope` (`earth-sea-3600000.npz`).
Every run goes through `tools/heavy.py`:

~~~text
k1_earth_coast.py                    # Earth against itself smoothed        0.6 min, 2.8 GiB
k2_scout.py g25 NODES                # a build on the 25 km line, with PYTHONPATH on a
                                     # frozen copy of commit 94b7bcd         2-8 min, 2.8-5.7 GiB
k3_flood.py g25 NODES                # flood and measure                     1.5 min
k4_predict.py g25                    # fields against Earth's intricacy      1.2 min
k5_shapes.py g25; k5b_districts.py g25   # generated shapes                  1.7 and 0.8 min
k6_sheet.py g25                      # the sheet                             0.4 min
k7_directed.py g25 20261006 [islands|tuned]   # directed sources             1.3 min each
k8_sheet.py g25                      # their sheet                           0.4 min
~~~
