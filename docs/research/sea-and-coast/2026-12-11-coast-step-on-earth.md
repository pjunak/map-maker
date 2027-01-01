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
adoption as a new source map ([ADR-0095](../../adr/0095-export-the-refined-coast-as-a-source-map.md)),
one full build, and zoomed maps that add finer detail by coast type (decision
[D29](../../decisions/sea-and-coast.md)'s deferred item).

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

## The gates of ADR-0192

The step as [ADR-0192](../../adr/0192-an-optional-coast-step-adds-inlets-and-islands-by-a-strength.md)
words it, for a local strength s = S · g · m:

- districts: the noise above plus 0.5 × (the former-ice share of the coast's 300 km cell
  less its mean), in the exponent;
- inlets: rivers of 1,500 km² or more, reach min(10 s × district, 150 s) km;
- islands: threshold 1.5 + 0.5 (1 − s), reach 100 √s km;
- existing detail: e is a cell's coast length over the length of its own 25 km line, and
  m = clip(1 − (e − 1) / 0.6, 0, 1); g = clip((1.64 − E) / 0.6, 0, 1) with E the same
  ratio for the world's whole coast.

**Three seeds, on the 25 km line** (each seed a build of its own and its own districts):

| Seed | Ratio | Bays | Outside | Shore p50 / p75 / p90 | Reach / width p50 / p90 | Bodies 150 / 500 / 2,000 / 10,000 | Cells p50 / p75 / p90 |
|---|---|---|---|---|---|---|---|
| Earth | 1.64 | 2.89 | 4.13 | 8 / 23 / 95 | 0.8 / 5.7 | 620 / 325 / 155 / 65 | 1.23 / 1.70 / 2.33 |
| 20261006 | 1.66 | 1.97 | 2.94 | 8 / 26 / 58 | 3.6 / 6.6 | 574 / 246 / 81 / 49 | 1.19 / 1.89 / 2.90 |
| 1337 | 1.62 | 1.92 | 2.64 | 8 / 25 / 56 | 3.4 / 6.4 | 574 / 231 / 79 / 48 | 1.23 / 1.87 / 2.78 |
| 4242 | 1.62 | 1.86 | 2.78 | 8 / 27 / 61 | 3.6 / 6.7 | 585 / 244 / 88 / 50 | 1.17 / 1.83 / 2.94 |

Inside the gate on every seed (ratio 1.5 to 1.8, bodies above 150 km² within a quarter of
620, bays and outside land under 1.5 times Earth's). Rows are without the whole-coast
factor g, which is close to 1 on the line: with it seed 20261006 gives 1.63 and 570 bodies. The
misses of the first trial stay: 79 to 88 bodies above 2,000 km² (Earth 155), a short far
tail and too intricate top cells.

**The strength's scale** (seed 20261006; the other seeds within 0.04 of the ratio):

| Strength | 0 | 0.25 | 0.5 | 0.75 | 1 |
|---|---|---|---|---|---|
| Ratio | 1.00 | 1.12 | 1.28 | 1.46 | 1.66 |
| Bodies above 150 km² | 55 | 160 | 272 | 390 | 574 |
| Mesh nodes changed | 0 | 3,023 | 5,973 | 9,264 | 13,063 |

At 0 no node changes. The first island law tried (threshold 1.5 + 2.5 (1 − s), reach
100 s km) gave 1.06, 1.16, 1.30, 1.60 and no islands below 0.5; the law above was picked
from six for the steadiest rise. At strength 1 inlets alone give 1.35 and islands alone
1.29.

**A coast that already has detail** (strength 1, measured against the 25 km line):

| Input | Before | Without the rule | Cell rule only | Cell and whole-coast rule |
|---|---|---|---|---|
| Earth's real coast (E 1.48, g 0.27) | 1.64 | 2.55 (+56 %) | 2.18 (+33 %) | 1.74 (+6 %) |
| Earth smoothed over 12.5 km (E 1.15, g 0.82) | 1.19 | 1.96 | | 1.67 |

The cell rule alone fails the gate (under a tenth on Earth's real coast): a quarter of
Earth's stretches are as smooth as a drawn line, and no local measure tells a coast drawn
smooth from one that is smooth. The whole-coast factor passes it, and brings the
half-detailed coast to Earth's figures: ratio 1.67, bays 3.08, outside 4.36, bodies
520 / 261 / 141 / 60. Its cost: a world with one detailed and one smooth continent gets
less on the smooth one than it would alone.

**The second build's rivers.** The land of seed 20261006 at strength 1, built again
(8.9 minutes, 5.7 GiB), against its 1,678 inlets:

| Inlets | Count | With a river of half the first build's at the head | With a river of 1,500 km² or more | Largest river in / first build's, p25 / p50 / p75 |
|---|---|---|---|---|
| all | 1,678 | 82 % | 79 % | 0.62 / 0.94 / 1.49 |
| 4 nodes or more | 376 | 87 % | 87 % | 0.71 / 1.30 / 2.71 |

Four inlets in five keep a river of the size that made them, and in 81 % it enters at the
head node itself. In the rest the second build's river reaches the sea elsewhere, since
its plates, uplift and erosion run again on the changed land.

Not run: whether the second build passes the relief gates the first passed.

## The step on Aethelara

2026-12-12. The same step on the drawn world's 3.2M-node build (relief v69, 12 km nodes,
6,000 km radius), with a warm season under 8 °C standing in for former ice, which a build
does not keep (9 % of coastal cells; on Earth's builds former ice marks 25 %).

- Aethelara's coast is 1.26 times its own 25 km line (stretches at p10 / p50 / p90: 0.99 /
  1.14 / 1.72), so the whole-coast factor is 0.63: the drawing already holds a third of
  Earth's detail at this scale.

| Strength | Coast length | Against its own 25 km line | Sea gained, km² | Land gained, km² | Bodies above 150 / 500 / 2,000 / 10,000 km² |
|---|---|---|---|---|---|
| as drawn | 432,900 km | 1.26 | | | 177 / 176 / 160 / 76 |
| 0.5 | +9 % | 1.42 | 83,000 | 292,000 | 268 / 194 / 164 / 78 |
| 1 | +20 % | 1.56 | 216,000 | 519,000 | 388 / 228 / 173 / 79 |

At strength 1 the inlets alone add 9 % and the islands alone 11 %. By eye
(`sheet-aethelara-world.png`, `sheet-aethelara.png` in the notes folder): at world scale
the continents are unchanged; in 1,800 km windows the inlets read as estuaries and most
of the coast is left alone. Two defects of the island source show, which Earth's smoothed
line could not show because it has no narrow waters and no small islands:

1. **Islands fill narrow waters.** In a gulf or strait under about 100 km wide both
   shores count as near, the new land joins them, and a drawn gulf is half closed
   (lat 42°, lon 149°; lat −45°, lon 71°).
2. **Rings about small islands.** The island noise is laid out along the nearest shore,
   so about a small island it runs in circles and draws an atoll-like ring (lat 36°,
   lon 48°).

Land gained is 2.4 times the sea gained, where Earth's ratio is 1.4, partly from the
same filling.

### The island source, fixed

Two changes to the islands (the inlets are as before):

- **The noise is laid out in space,** not along the nearest shore, with long waves
  weighted a little more (amplitude ∝ wavelength^0.3) to keep Earth's island count.
- **Narrow waters are held off.** The sea's share within 50 km (Gaussian) is compared
  with what an open straight coast gives at the same distance from the shore; eight times
  the shortfall is added to the threshold. The middle of a 100 km strait is 0.16 short
  and gets no islands; an open coast is not short at all.

| | Before the fix | After |
|---|---|---|
| Earth's 25 km line, three seeds: ratio | 1.62 to 1.66 | 1.59 to 1.64 |
| ... bodies above 150 km² (Earth 620) | 574 to 585 | 576 to 648 |
| ... above 500 / 2,000 km² (Earth 325 / 155) | 231–246 / 79–88 | 190–211 / 67–74 |
| ... land outside the line, km² per km (Earth 4.13) | 2.6 to 2.9 | 2.2 to 2.4 |
| Strength 0.25 / 0.5 / 0.75 / 1 (seed 20261006) | 1.12 / 1.28 / 1.46 / 1.66 | 1.11 / 1.28 / 1.45 / 1.64 |
| Earth's real coast at strength 1 | +6 % | +7 % |
| Earth smoothed over 12.5 km, after the step | 1.67 | 1.68 |
| Aethelara at strength 1: coast length | +20 % | +19 % |
| ... land gained, km² (sea gained 216,000) | 519,000 | 351,000 |
| ... bodies above 150 / 500 / 2,000 km² | 388 / 228 / 173 | 381 / 228 / 159 |

The gates on Earth's land still pass. On Aethelara the rings are gone, new islands come as
clusters off the open coast, and the gulfs of the first sheet are no longer among the
most changed windows; land gained fell by a third, to 1.6 times the sea gained (Earth
1.4). The price is fewer middle-sized islands on Earth's line (190 to 211 above 500 km²
against Earth's 325): space-laid noise makes smaller bodies than noise stretched along
the shore. Without the narrow-water rule the same noise gives 2.86 km² of outside land
per km; with it 2.39.

### Larger islands

Earth's islands against the 25 km line, by size, and the step's before this change
(strength 1, seed 20261006; bodies wholly outside the line):

| Size, km² | Earth: count | mean distance off the line, p25 / p50 / p75 km | Step: count | distance |
|---|---|---|---|---|
| 150–500 | 295 | 41 / 109 / 419 | 443 | 32 / 54 / 86 |
| 500–2,000 | 170 | 50 / 108 / 370 | 119 | 43 / 61 / 97 |
| 2,000–10,000 | 90 | 82 / 115 / 250 | 21 | 67 / 91 / 116 |

Earth's islands of every size lie twice as far out, with three in ten beyond 300 km (the
far ones are the volcanic and oceanic islands, which the planet makes elsewhere), and the
step made too many small ones and a quarter of the large ones. So the islands became two
populations:

- **Near shore:** as before, with the threshold at 1.9 (was 1.5), which thins the small
  ones.
- **Offshore:** a noise of 300, 150 and 75 km with long waves weighted (amplitude ∝
  wavelength^0.8), threshold 1.9, reach 300 km, the same district and narrow-water terms,
  and 30 km of water kept from drawn land so that it makes islands, not peninsulas or
  bridges between islands.

Tried and dropped: a 600 km wave in the offshore noise (15 new bodies above 10,000 km²
wholly outside the line where Earth has 2), and no water kept from drawn land (on
Aethelara new land joined the islands of an archipelago).

| Strength 1 | Earth | Seed 20261006 | 1337 | 4242 |
|---|---|---|---|---|
| Ratio | 1.64 | 1.65 | 1.61 | 1.58 |
| Bodies above 150 km² | 620 | 645 | 644 | 583 |
| ... 500 km² | 325 | 319 | 346 | 287 |
| ... 2,000 km² | 155 | 145 | 148 | 129 |
| ... 10,000 km² (the line has 49) | 65 | 67 | 57 | 57 |
| Land outside the line, km² per km | 4.13 | 3.06 | 2.67 | 2.43 |
| Bays, km² per km | 2.89 | 1.91 | 1.85 | 1.80 |
| Shore from the line p50 / p75 / p90, km | 8 / 23 / 95 | 8 / 32 / 74 | 8 / 30 / 71 | 8 / 30 / 70 |

By size on seed 20261006: 326 / 174 / 78 (Earth 295 / 170 / 90), at 48 / 73 / 88 km off
the line at the median (Earth 109 / 108 / 115): still nearer than Earth's. The strength's
scale is 1.12, 1.27, 1.45, 1.65. Earth's real coast gains 7 % and goes from 155 to 177
bodies above 2,000 km². Earth smoothed over 12.5 km comes to 1.69 with 552 / 333 / 204 /
70 bodies: a half-detailed coast ends with a third more large islands than Earth, since
the 12.5 km line already holds 127 of them.

On Aethelara at strength 1: coast +21 %, 442,000 km² of land gained (216,000 of sea),
bodies above 150 / 500 / 2,000 / 10,000 km² from 177 / 176 / 160 / 76 to 444 / 323 / 209 /
81. By eye the new large islands stand apart offshore as rounded bodies of 50 to 100 km
and none joins drawn land.

### Lower strength, or a smoother drawn coast

The owner found strength 1 possibly too much for Aethelara and asked whether the step
stacks on the detail already drawn. Two ways out were run on the same world (seed
20261006): the step at a lower strength on the coast as drawn, and the step on the drawn
coast smoothed first (the land share averaged over 25 km or 12.5 km and cut at a half,
bodies kept unless the smoothing removes them). Each smoothed coast went through the
product's planet build, so its inlets follow its own rivers.

| Case | Coast length / as drawn | Coast / its own 25 km line | Bodies above 150 / 500 / 2,000 / 10,000 km² |
|---|---|---|---|
| As drawn | 1.00 | 1.32 | 177 / 176 / 160 / 76 |
| Drawn, strength 0.25 | 1.03 | 1.36 | 242 / 207 / 165 / 77 |
| Drawn, strength 0.5 | 1.08 | 1.42 | 300 / 235 / 176 / 77 |
| Drawn, strength 0.75 | 1.14 | 1.49 | 369 / 275 / 189 / 78 |
| Drawn, strength 1 | 1.21 | 1.56 | 444 / 323 / 209 / 81 |
| Smoothed 25 km | 0.80 | 1.13 | 136 / 132 / 114 / 64 |
| Smoothed 25 km, strength 0.5 | 0.96 | 1.34 | 332 / 228 / 148 / 66 |
| Smoothed 25 km, strength 1 | 1.20 | 1.62 | 573 / 361 / 202 / 74 |
| Smoothed 12.5 km | 0.90 | 1.20 | 171 / 168 / 153 / 71 |
| Smoothed 12.5 km, strength 0.5 | 1.03 | 1.36 | 348 / 256 / 176 / 72 |
| Smoothed 12.5 km, strength 1 | 1.23 | 1.59 | 540 / 374 / 237 / 79 |

(The second column is over the whole coast; the step's own factor counts only cells with
100 km of line and reads 1.26 for the coast as drawn.)

Deductions:

- **Smoothing first does not give a better coast, it gives a different one.** At strength
  1 the smoothed 25 km coast ends at the same length as the drawn one (1.20 against 1.21)
  and near the same ratio. What differs is whose detail it is: smoothing removes 46 of
  the 160 drawn islands above 2,000 km² and a fifth of the coast's length (fjords, island
  chains, capes), and the step puts back generated detail in other places. Against the
  drawing the smoothed result moves 3.1 million km² of land or sea, the drawn one 0.66.
- **Lower strength keeps the drawing and scales evenly.** Each quarter of strength adds 3
  to 6 % of coast; nothing drawn is lost at any strength (the step only adds inlets and
  islands). Large islands rise from 160 to 165 / 176 / 189 / 209.
- **The stacking is in the islands.** A smoother input gets more small islands (573
  against 444 above 150 km²) because the existing-detail rule lets more through, which is
  as intended. Large islands stack on the half-smoothed coast (237 above 2,000 km²), as on
  Earth smoothed over 12.5 km.
- By eye (`sheet-aethelara-compare.png`): the smoothed columns lose the drawn fjord
  coasts and the fingers of the drawn archipelagos, and the step's replacement is more
  uniform: clusters of small islands and short branching inlets.

So for a world drawn with detail the lower strength is the better of the two, and the
step should not smooth its input. What remained of the stacking was the count of large
islands, which the existing-detail rule did not see (next section).

### Each source by its own measure

The existing-detail rule measured coast length only, so islands already in the input
were not counted: Aethelara has 160 bodies above 2,000 km² as drawn and the step added
49. Now each source has its own whole-coast factor (the 300 km stretch's factor stays
shared):

- inlets: coast length against the input's own 25 km line, as before;
- near-shore islands: the input's islands of 150 to 2,000 km² per 1,000 km of that line;
- offshore islands: its islands of 2,000 to 50,000 km² per 1,000 km of that line.

Each island factor is 1 at the density of Earth's 25 km line (0 small, 0.074 large) and 0
at Earth's own (1.19 small, 0.32 large), linear between (`island-refs.json`, from
`k9_gates.py refs`; `COAST_PER_SOURCE=0` restores the single factor).

| Input, at strength 1 | Factors: inlets / near-shore / offshore | Before the change | Now |
|---|---|---|---|
| Earth's 25 km line, three seeds: ratio | 1 / 1 / 1 | 1.58 to 1.65 | 1.60 to 1.67 |
| ... bodies above 150 km² (Earth 620) | | 583 to 645 | 608 to 670 |
| ... above 2,000 km² (Earth 155) | | 129 to 148 | 133 to 151 |
| Earth's real coast: length | 0.27 / 0 / 0 | +7 % | +3 % |
| ... bodies above 150 / 500 / 2,000 / 10,000 km² | | 752 / 396 / 177 / 66 | 620 / 325 / 155 / 65 (unchanged) |
| Earth smoothed over 12.5 km: ratio | 0.82 / 1.00 / 0.26 | 1.69 | 1.62 |
| ... bodies (Earth 620 / 325 / 155 / 65) | | 552 / 333 / 204 / 70 | 504 / 227 / 151 / 66 |
| Aethelara: coast length | 0.63 / 0.96 / 0 | +21 % | +16 % |
| ... bodies (as drawn 177 / 176 / 160 / 76) | | 444 / 323 / 209 / 81 | 359 / 222 / 162 / 79 |
| ... land gained, km² | | 442,000 | 238,000 |

Deductions:

- The stacking of large islands is gone on all three detailed inputs: Earth's real coast
  gains no island, the half-smoothed Earth ends at 151 large bodies against Earth's 155
  (was 204), and Aethelara at 162 against the 160 drawn.
- The line's figures rise a little (the island factors are exactly 1 there, where the
  length factor was just under it); the gates still pass on three seeds.
- On Aethelara the near-shore islands are no longer held back by the coast's length
  (factor 0.96 against 0.63), since the drawing has few small islands (17 against
  Earth's 465). At strength 0.5: coast +6 %, bodies 244 / 192 / 160 / 77.
- By eye (`sheet-aethelara.png`): the new land is small islands in clusters off the
  smoother stretches; the offshore blobs of the last sheet are gone.

### Strength above 1

The owner asked for more than Earth's detail for fantasy worlds: 1 Earth-like, 2 the
most. Trial law: up to 1 the strength fills what the input lacks (s = S·m, as before);
above 1 the excess is added on every coast, detailed or not (s = m + S − 1), so Earth's
own coast gains detail too. The inlet and island laws are unchanged and extrapolate.

| Strength | Earth's 25 km line: ratio (Earth 1.64) | ... bodies above 150 / 500 / 2,000 / 10,000 km² (Earth 620 / 325 / 155 / 65) | Aethelara: coast length | ... bodies (as drawn 177 / 176 / 160 / 76) | ... land gained, km² |
|---|---|---|---|---|---|
| 1 | 1.67 | 666 / 337 / 146 / 66 | +16 % | 359 / 222 / 162 / 79 | 238,000 |
| 1.25 | 1.93 | 910 / 466 / 215 / 71 | +32 % | 544 / 305 / 181 / 79 | 515,000 |
| 1.5 | 2.21 | 1,178 / 598 / 264 / 74 | +50 % | 742 / 389 / 218 / 81 | 910,000 |
| 2 | 2.90 | 1,821 / 955 / 414 / 112 | +93 % | 1,232 / 612 / 288 / 102 | 2,159,000 |

Deductions:

- The scale stays steady above 1: each quarter adds about as much as the one before,
  and at 2 the coast is 1.8 times as intricate as Earth's with three times its islands.
- By eye (`sheet-aethelara-above.png`): at 1.5 the result reads as an archipelago world
  and still holds together. At 2 the islands are fine but the inlets are not: they run
  up to 300 km inland as branching channels one or two nodes wide, the river network
  drawn in sea. Inlets above 1 need a wider mouth or a shorter reach.
- Land share rises from 23.4 to 23.7 % at 2: islands add more than inlets take.

#### Inlets above 1

Two changes, both only above strength 1 (`COAST_RCAP`, `COAST_WIDE`): an inlet reaches no
further than it would at strength 1.25, and it widens into a funnel: land within
40 km × (S − 1) × (1 − distance along the river / reach) of the drowned river becomes
sea, so the mouth is widest and the head a point. Tried on Aethelara at strength 2
(`sheet-aethelara-inlets.png`): no cap and no widening (channels), cap 1.5 with 40 km,
cap 1.25 with 40 km (kept), cap 1.25 with 70 km (bays eat the coast: land share 23.4 to
23.1 %).

| Strength | Earth's 25 km line: ratio (Earth 1.64) | ... bodies above 150 / 500 / 2,000 / 10,000 km² | ... inlet reach / width p50 / p90 | Aethelara: coast length | ... bodies | ... sea gained / land gained, km² |
|---|---|---|---|---|---|---|
| 1 | 1.67 | 666 / 337 / 146 / 66 | 3.6 / 6.6 | +16 % | 359 / 222 / 162 / 79 | 216,000 / 238,000 |
| 1.5 | 2.12 | 1,259 / 620 / 269 / 77 | 1.2 / 3.0 | +49 % | 770 / 394 / 219 / 81 | 915,000 / 910,000 |
| 2 | 2.56 | 2,027 / 1,054 / 461 / 136 | 0.5 / 1.1 | +82 % | 1,362 / 680 / 321 / 109 | 2,466,000 / 2,159,000 |

At 2 the inlets are bays about as wide as long (Earth's own are 0.8 / 5.7), the land
share stays at 23.3 % against 23.4 % drawn, and by eye the channels are gone: the
drowned rivers read as funnel bays with short branches at the head. The widening cuts
some headlands off as islands, which adds to the island counts. Strengths up to 1 are
unchanged (the 1 row equals the gates').

## What this does not settle

- The offshore islands are rounded blobs and lie nearer the coast than Earth's.
- The island classes of the existing-detail rule are whole-world counts: a world with
  one island-rich sea and one empty sea gets the same factor in both.
- The fifth of inlets without a river of their size in the second build, and the second
  build against the relief gates.
- The zoomed maps (features under 12 km: fjords, rias, skerries, barriers), where coast
  type is expected to matter most, were not measured: the cached Earth data ends at
  12 km. That needs a fine coastline (Natural Earth 1:10m or GSHHG).
- Former ice on Earth was taken from the warm month, not from ICE-6G.
- One smoothing (25 km) for the three-seed builds.

## Rerun

Scripts and results are in ignored `artifacts/research-notes/coast-step/` (`RESUME.md`
there lists them). Inputs: the Earth caches of `artifacts/research-notes/hypsometry`
(`earth-3600000.npz`, from ETOPO 2022 60″, see the
[hypsometry report](../relief/2026-11-12-hypsometry.md)), `mountain-ice`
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
k2_scout.py g25|real|g12.5 3600000 MASTER     # builds for the gates          8-9 min, 5.7 GiB
k9_gates.py scale MASTER [S,S]       # strengths on the 25 km line; writes step-g25-MASTER-land.npz   0.7 min, 2.8 GiB
k9_gates.py laws MASTER              # island laws below strength 1          1 min
k9_gates.py real [real|g12.5]        # a detailed input coast                0.8 min
k2_scout.py step-g25-MASTER 3600000 MASTER; k9_gates.py second MASTER   # the second build and its rivers
k10_aethelara.py BUILD_DIR           # the step on a drawn world's build, with sheets   0.4 min, 2.3 GiB
k11_earth_islands.py                 # Earth's and the step's islands by size and distance   0.6 min
k9_gates.py refs                     # Earth's island densities for the existing-detail rule   1 min
k13_above.py BUILD_DIR               # strengths 1 to 2 on a drawn world's build, with a sheet   1 min, 2.5 GiB
k12_smoothed.py build BUILD_DIR KM   # the planet on a drawn world's coast smoothed over KM   9 min, 5.4 GiB
k12_smoothed.py compare BUILD_DIR    # strengths on the drawn coast against the smoothed ones, with a sheet   1 min, 2.4 GiB
~~~
