# Regional levels of a stitched planet, read from Earth

Date: 2026-12-29. Decision: [ADR-0194](../adr/0194-regional-levels-of-a-stitched-planet-read-earth-finer.md).
Before it: [stitched relief on the whole planet](2026-12-29-stitched-relief-on-the-whole-planet.md).

## What was found

1. **The zoom can read Earth instead of eroding.** A stitched planet knows which place on
   Earth lies at each of its points. Reading those places at 5 km and 1 km gives ranges with
   branching valleys where the enriched levels gave smooth ground with cut edges, and local
   maps built on them inherit the ranges.
2. **Rivers keep the planet's courses better.** Read levels follow 81 to 93 % of the planet's small
   rivers and 85 to 100 % of the larger ones; enriched levels followed 38 to 93 % and
   14 to 100 % on the same planet.
3. **It is faster.** A window of 5 to 9 new tiles takes 15 to 23 s in one process, not 42 to
   91 s, and level 2 needs no level-1 tiles.
4. **The data are the price.** Lossless and limited to the ground the patches cover, Earth's
   relief at 30 arc seconds takes 205 MB.

## The patches and the finer ground are the same ground

The packaged library did not say how each patch was turned on Earth. The turns were
recovered by matching each patch against Earth's mesh (1,500 of 1,500 centres found), and the
tool now writes them. Run from Earth's mesh and ETOPO 2022, it gives the packaged library
again, byte for byte, in 1.4 minutes and 2.9 GiB.

Sixty patches, 1,500 points each, against the raster (median by thirds of roughness):

| Reading at | correlation | rms, smooth third | rms, middle | rms, rough third |
|---|---|---|---|---|
| 24 km | 0.98 | 12 m | 25 m | 112 m |
| 12 km | 0.99 | 7 m | 14 m | 62 m |
| 5 km | 0.98 | 10 m | 21 m | 97 m |
| 1 km | 0.96 | 15 m | 31 m | 144 m |

It agrees best at the patches' own 12 km. The spread of the ground itself is 53, 115
and 470 m in the three thirds, and the mean difference is below 1.3 m in all of them.

## Test planet

A synthetic world of 1,700 km radius with the full planet's 12 km mesh (256,000 nodes, a
build of 9 minutes and 1.6 GiB). Three places: a range, a dry plain with a lake and large
rivers, and a coast.

Share of the planet's river nodes with a river of at least half their drainage area within
0.75 of the planet's spacing, by the river's size in planet nodes of area (windows of 1,024 pixels):

| Level, place | 8–32 read | enriched | 32–128 read | enriched | over 128 read | enriched |
|---|---|---|---|---|---|---|
| 1, range | 0.92 | 0.58 | 0.93 | 0.58 | 0.97 | 0.68 |
| 1, plain | 0.93 | 0.57 | 1.00 | 0.86 | 0.98 | 0.99 |
| 1, coast | 0.87 | 0.67 | 0.85 | 0.79 | 0.89 | 0.88 |
| 2, range | 0.91 | 0.86 | 1.00 | 0.14 | – | – |
| 2, plain | 0.93 | 0.93 | 1.00 | 0.25 | 0.92 | 1.00 |
| 2, coast | 0.81 | 0.38 | 1.00 | 0.23 | – | – |

Level 2 windows hold few rivers (4 to 22 nodes in a class), so their shares are rough. At level 2
the beds that overlapping tiles cut agree exactly at the 13 larger river nodes of the coast window.

A window with coarser pixels routes on coarser cells and can lose a shallow bed on flat ground:
at 256 pixels the coast's large river left its valley, at 1,024 it kept it.

Heights keep: the 5th, 50th and 95th percentiles of the level-1 range are 55, 701 and 1,999 m
read, 71, 720 and 1,947 m enriched. At level 2 the range's are 849, 1,516 and
1,942 m read and 921, 1,546 and 1,806 m enriched: Earth's valleys are deeper and its crests
higher than the ones erosion makes in the same broad ground.

Level 3 is enriched as before and as slow (82 to 85 s for ten tiles), now from Earth's ranges.
