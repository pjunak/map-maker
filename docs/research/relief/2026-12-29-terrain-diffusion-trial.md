# Terrain Diffusion on the drawn world - 2026-12-29

The [first report of the day](2026-12-29-relief-look-comes-from-the-long-erosion.md) found
that relief needs another source than the long erosion, and tried relief stitched from
Earth's patches. This trial runs the learned generator Terrain Diffusion
([paper](https://arxiv.org/abs/2512.08309),
[code](https://github.com/xandergos/terrain-diffusion)) on the same window of 3,000 km
(relief v70, 68°E 21°N).

**Deduction.** The two sources are good at different scales. From broad heights alone the
generator draws crumpled ground without long ranges, on Earth's own window too, so it does
not replace the stitched relief on the world map. Given relief at 23 km it rebuilds the
finer relief well, down to 90 m. The best result is both: stitched ranges for the planet,
Terrain Diffusion under them for the zoom.

## Method

The 90 m model works in three stages: a map of 23 km cells from five rasters (height and
four of climate), heights at 720 m in two steps, and detail at 90 m. Four things were
needed beyond the authors' recipe:

- **Holding the map.** At every step of the 23 km stage the predicted heights take the
  drawn world's part broader than 130 km (Gaussian sigma) and the drawn side of the coast.
  Their own input, noisy heights, either copied the old relief or moved the coast (2 to 4 % of cells).
- **A climate without the old valleys.** Temperature follows height, so v70's climate
  brought its comb-like spurs back. It was smoothed over 130 km at sea level.
- **Pinning the coast at 720 m.** Between the two steps, heights more than 7 km from the
  drawn coast are put on their drawn side; nearer the coast the model is free.
- **Fitting the zoom.** In the last variant the 720 m heights also take the part of the
  stitched relief broader than 8 km.

## Figures

On 10 km cells of the window. Grain is the coherence of the structure tensor in 200 km
cells; hollows are land that must be filled by over 5 m before it drains.

| Relief | Land and sea differ | Grain | Height spread | Hollows |
|---|---:|---:|---:|---:|
| Relief v70 | - | 0.399 | 1,112 m | 3.9 % |
| Stitched | - | 0.405 | 1,124 m | 13.4 % |
| Diffusion from broad heights | 0.7 % | 0.276 | 1,046 m | 15.7 % |
| Diffusion from the stitched 23 km cells | 0.6 % | 0.310 | 1,107 m | 17.0 % |
| The same, fitted to the stitched relief | 0.5 % | 0.400 | 1,119 m | 15.0 % |
| Eight windows of Earth | - | 0.39 to 0.49 | 295 to 1,943 m | 7.2 to 16.0 % |

As before, grain on these flat windows does not tell v70 from Earth. It does show what the
diffusion loses against the relief it was given.

The control is a window of Earth about the Zagros and the Caucasus:

| Relief | Grain | Height spread | Spread at 0-20, 20-40, 40-80, 80-160 km | Hollows |
|---|---:|---:|---|---:|
| Real (ETOPO) | 0.462 | 641 m | 44, 50, 72, 99 m | 11.1 % |
| From its broad heights and coast | 0.367 | 608 m | 37, 40, 59, 84 m | 11.0 % |
| From its 23 km cells | 0.375 | 636 m | 47, 48, 70, 98 m | 12.6 % |

From broad heights the Caucasus and the ranges of Iran do not appear. From the 23 km cells
the picture is close to the real one, somewhat more crumpled on the plains.

The zoom agrees with the stitched map above it at r = 0.996 and 104 m (root mean square)
when it is fitted, and at 0.981 and 218 m when it is not. By eye the close-ups of 184 km at
90 m show ranges, valleys and basins of a natural kind.

## Cost

An RX 9070 XT on Windows with AMD's PyTorch (torch 2.15.0+rocm10.2.0) makes 110 tiles a
second at 32-bit precision: 5.2 minutes for the 720 m heights of the whole window, with 4 GiB
of memory on the card and as much outside it. The 23 km stage takes under a second. A
close-up of 184 km at 90 m takes 12 seconds with loading the model, once its 720 m heights
exist. The environment and the weights take 3.5 GB of disk.

## Not settled

- **Rivers.** In the close-up of the mountain front, averaged to 360 m, 12.7 % of the ground
  lies in hollows over 5 m deep and 5.8 % in hollows over 100 m. Valleys look connected but
  are dammed in places, so a step that connects them stays necessary.
- One window, one seed, and the eye as judge; no blind quiz yet. The product's own regional
  maps were not drawn beside the close-ups.
- The sphere: the model works on a plane, so neighbouring charts need a shared overlap.
- Flat ground shows a faint grid from the 720 m cells.
- **Terms.** The authors put code and weights under MIT. The training data include MERIT DEM
  and WorldClim, whose own terms restrict commercial use. That is no concern for a private
  world, and would be one if maps were sold.
- **Dependence.** It needs a graphics card and a second Python environment, so it can only
  be an optional source of zoom detail. Without it the present regional levels stay.

## What follows

1. The stitched relief on the whole sphere, as planned: it carries the look of the world map
   and needs neither the card nor the weights.
2. Then the regional levels from Terrain Diffusion, fitted to that relief and followed by
   a step that connects the rivers, compared with today's regional maps in one place.

## Obtain the figures again

Scripts, results and `RESUME.md` lie in the ignored
`artifacts/research-notes/relief-rethink-2026-12-29/`; code (commit `e8dcb4b`), weights and
environment in `artifacts/terrain-diffusion/`.

1. `cond.py`, `cond_stitched.py`: the input maps (seconds; the project's environment).
2. `diffuse.py coarse world`, then `diffuse.py latent WORLD KIND STRENGTH SEED` with
   `world held130 2.0 1`, `earth held130 2.0 1`, `stitched follow 0.1 1`,
   `earth follow 0.1 1` and `stitched fit 0.1 1` (5 minutes each; the other environment).
3. `diffuse.py detail RUN ROW COLUMN` for a close-up, `closeup.py` for its picture.
4. `compare.py`, `control.py`, `zoom_check.py`: the tables (seconds).

All go through `tools/heavy.py`. Installation: `uv` refuses the package `rocm-sdk-core`
because of a file name, and `pip` takes it. Other libraries go in after AMD's PyTorch, or
they bring a version without the card. Device 0 is the processor's own graphics, hence
`HIP_VISIBLE_DEVICES=1`.
