# Relief stitched from Earth on the whole planet - 2026-12-29

## What came out

1. **It works on the whole drawn planet.** Patches of Earth's land over relief v70's broad
   heights take the comb-like spurs away everywhere, keep the drawn coast, ranges and
   highlands, and take 26 seconds on 3.2M nodes after the erosion.
2. **No land gate is lost, measured on stored heights.** On the scorecard the first seed goes from 6 failed gates to 4 and
   the second stays at 4. What still fails failed before: the high eastern continent of the
   first seed (R1, R2) and the sea floor (S1, FS1, FS4, FS5), which stitching does not touch.
3. **Hollows had to be drained.** Earth's land on this mesh is full of them, and as they were
   they put lakes on 6.2 % of the land. Drained by valleys, lakes cover 0.85 %, against
   0.65 % on the eroded planet.
4. **A blind reviewer still tells it from Earth, but with much less certainty.** See
   [the quiz](#the-blind-quiz).
5. **Adopted as an opt-in setting** (`--relief stitched`,
   [ADR-0193](../adr/0193-relief-may-be-stitched-from-earths-patches.md)). It becomes the only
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

| | Earth | Relief v70 | 4,000 patches, before draining | 1,500 patches, before draining | Final |
|---|---:|---:|---:|---:|---:|
| Grain, all land | 0.327 | 0.242 | 0.277 | 0.285 | 0.280 |
| Grain, land over 1,000 m | 0.361 | 0.216 | 0.309 | 0.284 | 0.291 |
| Height spread | 841 m | 711 m | 668 m | 670 m | 660 m |
| Edge slope p95, per mille | 25.9 | 29.6 | 20.8 | 20.5 | 21.8 |
| Land in hollows over 5 m | 11.6 % | 0.5 % | 14.0 % | 13.2 % | 0.0 % |

The library of 1,500 patches is as good as the larger one at 4.6 MB instead of 12.2 MB, so it
is the one in the package. The first seed's 1,717 blocks use 649 of its patches.

Scorecard of the final version beside v70, on 3.2M nodes with volcanoes. The stitched stage
ran on the heights of the stored v70 builds:

| Gate | Earth | v70 | v70, seed 1337 | Stitched | Stitched, seed 1337 |
|---|---:|---:|---:|---:|---:|
| R1 median land height, m | 379 | 371, fails | 379 | 388, fails | 394 |
| R2 land above 1 km, % | 19.9 | 20.3, fails | 17.8 | 20.7, fails | 17.6 |
| R3b land above 2 km, % | 5.7 | 5.6 | 6.0 | 4.5 | 4.9 |
| R4 flat land, % | 26.0 | 25.8 | 25.4 | 24.5 | 23.9 |
| R5 slope p90 | 0.0224 | 0.0258, fails | 0.0269 | 0.0192 | 0.0191 |
| R7 rough land, % | 36.9 | 41.6, fails | 43.3 | 38.1 | 37.8 |
| R8 rough land below 500 m, % | 11.0 | 14.1 | 14.9 | 10.5 | 10.9 |
| R9 broad high ground, % | 8.0 | 7.8 | 4.8 | 9.0 | 6.5 |
| R10 coastal belt, % | 22.1 | 19.4 | 17.0 | 28.5 | 25.9 |
| R11 range continuity, % | 50.8 | 42.7 | 43.2 | 43.3 | 43.8 |

R1, R2, R5 and R7 fail on the first seed only for its largest continent. R10 is accepted for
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

It failed six gates instead of the four above: R4 flat land (21.9 %, at least 22.3 %) and FS5
(1,718 m, at most 1,708 m) came on top. The stored heights of the trials have their sediment
basins filled, and the stage in the build came before that filling, so it asked for rough
patches on plains. Basins are now filled first. **A build with this change has not been scored
at 3.2M nodes yet**; the scorecard above is the stage on stored v70 heights, whose basins are
filled. The 400,000-node builds of the water table are from before the change too.

## Limits

- Landforms the geology makes at under about 200 km and Earth's patches do not know about are
  lost: rift valleys, foreland basins along belts.
- The coast is the drawn one; reviewers name its even scallops as a tell. The optional coast
  step (ADR-0192) works on a completed build.
- Ordinary volcanoes are cones added afterwards, 613 on land. They were the strongest tell.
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
`tools/heavy.py`; `run12.sh` makes every figure of the final version in seven. The library is made by `benchmarks/planet/relief_library.py` from Earth's
relief on a 3.6M-node mesh (ETOPO 2022, as the [hypsometry report](2026-11-12-hypsometry.md)
describes).
