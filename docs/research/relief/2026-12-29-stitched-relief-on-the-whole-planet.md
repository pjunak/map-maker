# Relief stitched from Earth on the whole planet - 2026-12-29

## What came out

1. **It works on the whole drawn planet.** Patches of Earth's land over relief v70's broad
   heights take the comb-like spurs away everywhere, keep the drawn coast, ranges and
   highlands, and take 26 seconds on 3.2M nodes after the erosion.
2. **No land gate is lost, on two seeds generated at full size.** The first seed goes from 6
   failed gates to 5 and the second stays at 4. The high eastern continent of the first seed
   (R1, R2) and the sea floor (S1, FS1, FS4, FS5) failed before, but for one: on the first seed
   the depth 25 to 50 km past the shelf edge (FS5) is now 8 m over its limit, because the rivers
   [reach the sea elsewhere](#the-full-build).
3. **Hollows had to be drained.** Earth's land on this mesh is full of them, and as they were
   they put lakes on 6.2 % of the land. Drained by valleys, lakes cover 0.85 %, against
   0.65 % on the eroded planet.
4. **A blind reviewer still tells it from Earth, but with much less certainty.** See
   [the quiz](#the-blind-quiz).
5. **Adopted as an opt-in setting** (`--relief stitched`,
   [ADR-0193](../../adr/0193-relief-may-be-stitched-from-earths-patches.md)). It becomes the only
   relief when the regional levels follow it.

## Method

Both worlds are split alike into broad heights (graph diffusion over land, `BROAD_M` 200 km)
and detail. The detail comes from Earth; how a patch is chosen and joined is in
`pipeline/planet_stitch.py`. Four things had to be found by measuring:

- **Coasts.** The mean height near the sea is a fraction of the broad height: on Earth 0.24 to
  0.45 within 12 km of the sea and 0.66 to 0.99 at 25 to 40 km, by height.
  The table by distance and height is read from Earth and used for both worlds.
- **Roughness.** Relief v70 is rougher than Earth at the same broad height (factor 0.67 to
  1.0 in most height classes, 1.2 in one). Patches are asked for Earth's roughness at that
  height, times how the place differs from its own class.
- **Softening.** Reading Earth's heights between its nodes takes a quarter of the steepest
  slopes (edge slope p95 25.1 to 19.0 per mille). Sharpening each node by 0.55 of its height
  above its neighbours gives them back.
- **Drainage.** Every hollow gets an outlet, cut through its lowest rim. Cut alone, the
  outlets show as trenches one node wide across uplands. Half filling them instead broadens
  high ground (R9 10.3 %) and breaks up ranges (R11 41.7 %); holding valley sides to 10 or
  20 per mille wears down ranges far from any cut. Lowering the ground beside a cut by half as
  much every 12 km gives valleys and leaves the rest alone.

## Figures

On each world's own mesh, land without ice sheets, without volcanoes. Grain is the direction
coherence of T2; hollows are what a flood from the sea fills. "Before draining" compares two
library sizes.

| | Earth | Relief v70 | 4,000 patches, before draining | 1,500 patches, before draining | Final, as generated |
|---|---:|---:|---:|---:|---:|
| Grain, all land | 0.327 | 0.242 | 0.277 | 0.285 | 0.285 |
| Grain, land over 1,000 m | 0.361 | 0.216 | 0.309 | 0.284 | 0.299 |
| Height spread | 841 m | 711 m | 668 m | 670 m | 664 m |
| Edge slope p95, per mille | 25.9 | 29.6 | 20.8 | 20.5 | 22.8 |
| Land in hollows over 5 m | 11.6 % | 0.5 % | 14.0 % | 13.2 % | 0.4 % |

The library of 1,500 patches is as good as the larger one at 4.6 MB instead of 12.2 MB, so it
is the one in the package. The first seed's 1,717 blocks use 649 of its patches.

Scorecard of the final version beside v70, both generated at 3.2M nodes with volcanoes:

| Gate | Earth | v70 | v70, seed 1337 | Stitched | Stitched, seed 1337 |
|---|---:|---:|---:|---:|---:|
| R1 median land height, m | 379 | 371, fails | 379 | 389, fails | 396 |
| R2 land above 1 km, % | 19.9 | 20.3, fails | 17.8 | 20.5, fails | 17.5 |
| R3b land above 2 km, % | 5.7 | 5.6 | 6.0 | 4.6 | 5.1 |
| R4 flat land, % | 26.0 | 25.8 | 25.4 | 23.9 | 23.9 |
| R5 slope p90 | 0.0224 | 0.0258, fails | 0.0269 | 0.0201 | 0.0194 |
| R7 rough land, % | 36.9 | 41.6, fails | 43.3 | 39.0 | 37.8 |
| R8 rough land below 500 m, % | 11.0 | 14.1 | 14.9 | 10.6 | 11.1 |
| R9 broad high ground, % | 8.0 | 7.8 | 4.8 | 8.5 | 6.1 |
| R10 coastal belt, % | 22.1 | 19.4 | 17.0 | 27.8 | 25.7 |
| R11 range continuity, % | 50.8 | 42.7 | 43.2 | 44.5 | 43.0 |
| FS5 depth 25 to 50 km past the shelf edge, m | 1,532 | 1,706 | 1,724, fails | 1,716, fails | 1,735, fails |

S1 and FS1 fail in all four columns and FS4 on seed 1337 in both, within 0.05 percentage points
and 2 m of each other.

R1, R2, R5 and R7 fail on the first seed for its largest continent; stitched, its second
continent misses R2 too, by a hair (11.06 %, at least 11.09 %). R10 is accepted for
now within its bound; stitching moves it from below Earth's figure to above it.

Water on 400,000-node builds of the same world, from the same rain (800 mm mean):

| | Eroded | Stitched, not drained | Stitched, final |
|---|---:|---:|---:|
| Lakes | 75 | 875 | 130 |
| Lakes without outflow | 12 | 297 | 34 |
| Lake share of land | 0.65 % | 6.24 % | 0.85 % |
| Largest river, m3/s | 21,190 | 15,536 | 23,937 |

## The blind quiz

Twelve pictures of Earth and twelve of the planet, drawn alike as in the
[owner's quiz](2026-12-11-eye-tells-strips-grain-and-highlands.md#1-the-blind-quiz). The
reviewers were language models that saw only the pictures; each set had a fresh one. They had
the project's notes in their context, so they knew what kind of tells to expect.

| Set | Pictures | Right | Earth taken for generated | Generated taken for Earth |
|---|---|---:|---:|---:|
| Relief v68, for comparison | 1,500 and 4,000 km | 24 of 24 | 0 | 0 |
| Stitched, with volcanoes | 1,500 and 4,000 km | 24 of 24 | 0 | 0 |
| Stitched, without volcanoes | 1,500 and 4,000 km | 22 of 24 | 2 | 0 |
| Stitched, without volcanoes, inland | 1,000 and 1,400 km | 17 of 24 | 7 | 0 |

The owner also had 24 of 24 on relief v68. In the inland set, where no coastline names the
place, the reviewer called 19 of 24 pictures generated: it found every planet picture and also
doubted most of Earth's. So the stitched land has tells left, and its texture is not a sure
one any more. The tells named most often:

1. Volcanoes as round dots on plains, in the set that had them.
2. Coasts with even scallops that ignore the relief, which is the drawn coast.
3. Neighbouring ground that differs in sharpness or direction, and ranges that end abruptly.
4. Valleys that start and stop, with no network from upland to sea.

The quizzes used the surface before hollows were drained, so the fourth tell has not been
judged again.

## The full build

`world planet --nodes 3200000 --volcanic-islands --relief stitched --maps relief` took 9.2
minutes and 6.7 GiB. Lakes cover 0.68 % of its land (0.87 % on the v70 build) and its largest
river carries 29,351 m3/s (21,704).

That build failed six gates. Flat land (R4, 21.9 %, at least 22.3 %) had a fault behind it: the
stage came before the filling of sediment basins, so it asked for rough patches on plains.
Basins are now filled first, and both seeds, generated again from the drawing without their
maps, have 23.9 %. The 400,000-node builds of the water table are from before this change.

**The sea floor changes a little with the rivers.** Its depth near the coast depends on the
relief in one place only: the sediment of big rivers widens the shelf at their mouths. On
stitched relief the rivers reach the sea elsewhere, so 3 to 6 % of the sea floor within 100 km
of the coast moves by more than 50 m, and FS5, which v70 passed by 2 m on the first seed, misses
by 8 m (1,716 m, at most 1,708 m). Seed 1337 failed it on v70 too.

**Seamounts are redrawn when a shelf changes.** On seed 1337 also 7.5 % of the floor more than
400 km from the coast differs by over 50 m. The number of random draws in `seamounts`
(`planet_sea_fabric.py`) depends on the area beyond the shelves, so one wider delta can move
every seamount on the planet. Relief v70 has this too; it is in the [TODO](../../../TODO.md).

## With Earth's volcanoes and wider valleys (2026-12-30, relief v73)

Both seeds were generated again after volcanoes took Earth's sizes
([ADR-0196](../../adr/0196-ordinary-volcanoes-have-earths-sizes-and-stand-in-rough-country.md)),
valleys grew with their rivers
([ADR-0195](../../adr/0195-valleys-of-stitched-relief-grow-with-their-rivers.md)) and seamounts
stayed put when a shelf changes. No gate changes its verdict: 17 pass and 5 fail on the first
seed (R1 and R2 on one landmass, S1, FS1, FS5), 18 and 4 on seed 1337 (S1, FS1, FS4, FS5).

| | Earth | First seed | Seed 1337 |
|---|---:|---:|---:|
| Flat land (R4) | 26.0 % | 23.9 to 25.6 % | 23.9 to 25.3 % |
| Slope p90 (R5) | 0.0224 | 0.0201 to 0.0187 | 0.0194 to 0.0181 |
| Rough land (R7) | 36.9 % | 39.0 to 35.8 % | 37.8 to 35.0 % |
| Flat coastal belt (R10) | 22.1 % | 27.8 to 29.6 % | 25.7 to 27.4 % |
| Depth 25 to 50 km past the shelf (FS5) | 1,532 m | 1,716 to 1,722 m | 1,735 to 1,728 m |

The full build with climate and the relief map took 9 minutes and 6.9 GiB. Lakes cover 0.54 % of
its land. Two level-1 windows on great rivers (130 E 5 S and 77 E 9 N) show open valleys, one
unbroken course each and no slot.

## Limits

- Landforms the geology makes at under about 200 km and Earth's patches do not know about are
  lost: rift valleys, foreland basins along belts.
- The coast is the drawn one; reviewers name its even scallops as a tell. The optional coast
  step (ADR-0192) works on a completed build.
- Ordinary volcanoes are cones added afterwards, 613 on land. They were the strongest tell
  until relief v71.
- Regional maps of a stitched planet build, and follow its heights and rivers in the two
  level-1 windows tried (a plain and a range, 400,000 nodes). The detail they add still comes
  from erosion.
- Earth's patches hold the surface of their glaciers, and the build adds its own mountain ice
  on top.
- One drawn world. The reviewers are not the owner.

## Obtain the figures again

The scripts and results lie in the ignored `artifacts/research-notes/stitched-planet/`:
`fields.py` (both worlds split alike), `sharp.py` (softening), `stitch.py` (the first version,
16,000 patches), `trial.py` (the product stage on stored heights), `drainage.py`, `valley.py`
and `widen.py` (ways to drain), `water.py` (lakes and rivers of builds), `judge.py` (figures, globes,
windows), `pseudo.py` (a surface as a build, for the scorecard), `quiz`, `quiz2`, `quiz3` (the
sets, with their answers in `patches.csv`). Each takes one to two minutes under 3.5 GiB through
`tools/heavy.py`; `run12.sh` makes the figures on stored heights and the water table in seven. `run15.sh`
generates and scores both seeds at full size (31 minutes, 5.3 GiB), `run16.sh` measures their
figures, and `seafloor.py` and `farfloor.py` compare their sea floors with v70's. The library is made by `benchmarks/planet/relief_library.py` from Earth's
relief on a 3.6M-node mesh (ETOPO 2022, as the [hypsometry report](2026-11-12-hypsometry.md)
describes).
