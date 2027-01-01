# The fern-like relief comes from the long erosion - 2026-12-29

The owner told every generated patch from Earth in the blind quiz: thin high ridges and
valleys that branch like ferns, without a grain. Trials since then changed uplift, rock and
margins. This experiment asks whether any such input can give the grain, or whether the
erosion history itself takes it away.

**Deduction.** The 300 steps (30 Myr) of stream-power erosion erase the structure they
start from, whatever it is, Earth's own relief included. Better uplift, rock or starting
surfaces are therefore not a way to Earth's look while the relief is the outcome of that
history. Relief with structure has to come from another source, and at most a few steps
of erosion may follow it to connect the rivers.

## Starting surfaces

A sphere of 1,500 km radius with the product's node spacing (200,000 nodes), one synthetic
coast and one rock field, eroded with the product's kernels and settings. Grain is the
coherence of the structure tensor in 200 km cells: 0.327 on Earth's quiz patches and about
0.22 on generated planets.

| Start | Grain at the start | After 300 steps |
|---|---:|---:|
| Noise and a ramp to the coast (as the product) | 0.149 | 0.179 |
| Noise without the ramp | 0.148 | 0.188 |
| Oriented ridges and the ramp | 0.553 | 0.183 |
| Oriented ridges without the ramp | 0.552 | 0.187 |
| Earth's relief, Africa | 0.314 | 0.208 |
| Earth's relief, North America | 0.306 | 0.174 |
| Africa with the uplift that would hold its relief | 0.314 | 0.192 |
| North America with the uplift that would hold its relief | 0.306 | 0.186 |

In the last two rows the uplift was worked out from the relief itself, and the relief still
moved by 402 m and 423 m (root mean square).

## How much erosion real relief survives

Earth's relief entered the history only for its last steps:

| Steps left | 1 | 5 | 15 | 40 | 100 |
|---|---:|---:|---:|---:|---:|
| Africa | 0.329 | 0.308 | 0.306 | 0.271 | 0.226 |
| North America | 0.308 | 0.295 | 0.262 | 0.223 | 0.195 |

Five steps keep the grain and move the relief by 68 m.

## A first trial: relief stitched from Earth

A window of 3,000 km on the drawn world (relief v70, 68°E 21°N) kept only its heights
smoothed over 130 km. Blocks of 480 km, at 10 km a pixel, were then filled from 5,000
ice-free patches of Earth's land in eight orientations: for each block the patch whose own
smoothed heights fit best and whose detail agrees with its neighbours, joined along the
seam of least difference. Detail fades within 80 km of the drawn coast. It takes half a
minute and 1 GiB.

By eye, the comb-like spurs along the main range are gone; there are ranges side by side,
high plateaus between them, foothills and quiet plains. The height spread stays (1,112 m
and 1,124 m). Hollows without an outlet are as common as on Earth at this resolution:

| Window | Land filled by over 5 m | By over 100 m | Mean fill |
|---|---:|---:|---:|
| Relief v70 | 3.9 % | 0.7 % | 2.2 m |
| Stitched | 13.4 % | 5.7 % | 17.4 m |
| Eight windows of Earth | 7.2 to 16.0 % | 0.6 to 7.3 % | 3.1 to 20.7 m |

Not settled by this trial:

- The grain computed on these flat windows does not tell the three apart (0.399, 0.405, and
  0.40 to 0.52 on Earth), so the eye is the only judge so far, and it was one window.
- A few seams show in the plains, and the relief keeps v70's broad belt layout.
- Rivers, climate, the sphere's seams and the zoom, whose finer levels start from uplift
  and erosion, were not touched.
- Patches are real places. At 480 km, turned and blended, they are hard to recognise, but
  a famous range could be.

## Limits

One coast, one rock field and one erosion law; the small sphere is not a planet build, and
its grain is not a scorecard figure. The test says that the tested inputs cannot carry
structure through the history. It does not say which other source gives a good planet.

## What follows

1. **Relief stitched from Earth's patches** on the whole sphere: patches chosen by setting
   (margin, collision belt, shield, basin) as well as height, at most five erosion steps to
   connect the rivers, and the regional levels fed from the same source. It needs no
   download and no graphics card, so it comes first.
2. **A learned terrain generator** conditioned on the planet's coarse height and climate.
   Terrain Diffusion ([paper](https://arxiv.org/abs/2512.08309),
   [code](https://github.com/xandergos/terrain-diffusion); MIT) makes 90 m relief from
   23 km rasters and gives the same result for the same seed. It holds neither the drawn
   coast nor connected rivers by itself. It needs a separate Python environment and about
   1.1 GB of weights. Tried later the same day
   ([report](2026-12-29-terrain-diffusion-trial.md)).

Either is judged with Earth's own coarse fields as input and on the drawn world, by the
blind quiz.

## Obtain the figures again

The scripts `start_screen.py`, `decay.py`, `draw.py`, `quilt.py` and `drain.py` lie with their results in the
ignored `artifacts/research-notes/relief-rethink-2026-12-29/`. Each runs in about a minute
under 1 GiB: `python tools/heavy.py --timeout 10 -- python <script>`. They need the planet
kernels and Earth's relief on a planet mesh (ETOPO 2022, as the
[hypsometry report](2026-11-12-hypsometry.md) describes).
