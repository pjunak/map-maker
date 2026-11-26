# Drawn ranges — 2026-11-26

Decision: [ADR-0185](../adr/0185-drawn-ranges-replace-the-generated-uplift-under-them.md).
Guide: [ranges in a geology recipe](../world-geology.md#ranges).

## Question

Geology recipe version 3 ([ADR-0181](../adr/0181-geology-recipe-version-3.md)) carries
ranges (a crest line, a crest height per vertex, a width and a foreland side), but the
planet refused them. The 2026-11-24/25 structures design chose the mechanism on scratch
code: a belt replacing the procedural uplift inside its foot, calibrated per stretch of
the crest in the province calibration's runs and in four extra runs on the final mesh.
This package builds it in the pipeline, trials the one part the design left untried (a
ragged foot edge), and checks the figures on the built code.

## What was built

- `pipeline/planet_ranges.py`: ranges checked against the world (`resolve_ranges`),
  placed on every mesh a build erodes (`place_ranges`), their uplift (`PlacedRanges.apply`),
  crests per stretch (`crests`), the stretch calibration (`RangeCalibration`) and the
  report (`range_report`).
- `calibrated_relief` takes the ranges: the same runs correct province intents and range
  stretches (the ranges' feet left out of the provinces' measures), then
  `range_runs` extra runs resume from the last full run's surface at 70 % of the history.
  Without ranges its path is unchanged.
- `generate_base` places the ranges on each mesh, makes the 100,000-node calibration mesh
  calibrate when it shapes a range (even without provinces), carries the stretch scales
  from phase to phase, and makes `range_calibration_runs` extra runs in the final phase.
- A planet setting `range_calibration_runs` (default 4, 0–10; `--range-runs`), in the
  planet-build schema.
- `metrics.structures.ranges` and a report line per range (command line, Generate step);
  `application/world_ranges.py` gives the editor the world check and size limits.
- The refusal of ranges (`NOT_BUILT_YET`, `refuse_unbuilt`) is removed with its tests.

## Where the code departs from the design

| Design | Built | Why |
|---|---|---|
| Median `m` over all the land beside the range | over the land beside it outside plate belts (uplift below a tenth of `BELT_UPLIFT`), falling back to all of it | design §7's stated fix: Beltside, beside a plate belt, kept the belt under its foot and stood 28 % high at 200,000 nodes (summit 2: 3,583 m for 2,800 m) |
| Ragged foot edge `foot × (1 + 0.35 noise)`, blend a full main half-width | edge `foot × (1 − 0.35 · clip(0.5 + 0.5 noise))`, blend 0.4 foot; the belt itself kept within its straight foot | the trial below |
| Crest within half a main half-width of the line | within max(that, one mesh spacing) | at 80,000 nodes a 100 km stretch of a range at the shaping limit held about two nodes in the strip and stretches went unmeasured |
| Crest needs two nodes | one | as above |
| Stage seed `planet.range.<id>` | `planet.range.` + first 16 hex digits of the ID's SHA-256 | stage names allow lowercase only and 128 characters; IDs allow capitals and 256 |
| Composite profile across the signed cross-track distance | across the distance to the polyline, signed by side | the cross-track distance runs on past an end vertex, so the main ridge ended in a wall at the round foot; the distance gives a rounded end |
| Foreland side | `left`/`right` place the frontal range and foothills; `none` mirrors them to both sides | the design names the side only; with the side's strength at 0 a composite would lose its flanks |
| Foreland basin (design version 2) | none | dropped with the blend moving inside the foot in version 3; it would lower land beyond the foot |
| Crossing rivers | stretches whose crest nodes are all drawn-river corridor or lake are reported as crossed and left out of the tolerance | otherwise a crossing reads as "too few nodes to measure" and the range is not honoured for the river |

Province measures leave out the feet as the mesh places them (widened where a range is
carried), not the drawn half-width only: a carried ridge's widened foot otherwise counted
as province.

## Measurements

Synthetic world (`WorldSpec` seed 7, 512 columns; radius 6,371 km), default settings
without climate (30 Myr, 300 steps, 3 calibration iterations, 4 extra runs). Ranges:
Spine (the design's 650 km composite, 1,800 km along lon 4.6°, crests 2,500 / 4,500 /
1,500 pass / 4,000 / 2,000 m, crossing the southern plate-belt arc near its south end);
Hillridge (the design's 150 km single ridge, 2,500 / 3,500 / 2,800 m, inside a hills
province of 740 m target); Beltside (a 260 km single ridge, 2,000 / 2,800 / 2,600 / 2,200
m, its foot edge about 100 km from the axis of the western continent's north-south plate
belt, crossed by a drawn river).

Crest misses after the final mesh's runs, measured on the finished ground (% of the drawn
height; summits and ends, pass in brackets; "nr" = stretches flagged not reachable):

| Build | Spine (composite 650 km) | Hillridge (150 km) | Beltside (260 km) | Build time, without → with ranges |
|---|---|---|---|---|
| 200k (50.5 km), straight edge | 2.7 % rms; +3, +3, (+7), 0, 0 | carried (needs 210,000 nodes): +83, +25, +64 | 12.9 % rms; −11, −8, crossed, −3; 2 nr | 25 s → 32 s (10 s of range runs) |
| 200k, edge moved outward | 2.8 % rms; +2, +3, (+7), +1, 0 | carried | 8.7 % rms; −11, −4, crossed, −3; 1 nr | 25 s → 37 s (11 s) |
| 800k (25.2 km), straight edge | 1.9 % rms; +1, +1, (−2), +6, +1 | 4.6 % rms; −1, +1, 0 | 11.9 % rms; −11, −3, −1, −2; 2 nr | 61 s → 104 s (46 s) |
| 800k, edge moved outward | 2.0 % rms; +1, +1, (−3), +6, +1 | 4.7 % rms; −1, +1, 0 | 7.3 % rms; −11, −7, −1, −2; 1 nr | 61 s → 105 s (47 s) |
| 800k, inward edge, basins to the edge | 2.2 % rms; 0, +1, (−2), +6, 0; 1 nr | 4.7 % rms; −1, +1, 0 | 13.5 % rms; −8, −2, −1, −2; 1 nr | 61 s → 111 s (47 s) |
| **800k, final code** (inward edge, basins over the whole foot) | **2.2 % rms; 0, +1, (−2), +6, 0**; 1 nr | **4.7 % rms; −1, +1, 0** | **13.5 % rms; −8, −2, −1, −2**; 1 nr | **61 s → 121 s (51 s; machine shared)** |

(200k with the design's literal both-ways edge and before the plate-belt median fix:
Beltside 14.8 % rms, summit 2 +28 %; that run is what led to the median fix.)

- **Spine**, the wide composite, meets the design's figures on the built code: 2 % rms,
  summits and ends within 1–3 % except summit 4 at +6 % at 800k (just outside ±5 %, so the
  report marks it not honoured there), the pass within 2–7 %.
- **Hillridge** (150 km, 6 spacings at 800k) comes within 1 % at every vertex at 800k. At
  200k it is 2.97 spacings wide, just under the shaping limit: carried, uncalibrated, and
  stands 25–83 % high; the report says so and names 210,000 nodes.
- **Beltside** is the hard case: a 260 km ridge beside a plate belt and crossed by a drawn
  river near its middle. Its stretches calibrate noisily (a 100 km stretch's crest
  strip holds 5–20 nodes at these sizes and neighbouring stretches' scales differ by up to
  three times), its first end stays 8–11 % low and one or two stretches next to the
  river's gorge stop growing and are flagged not reachable (stands at 1,330–1,690 m for
  2,720 m). The stretches the river covers are reported as crossed. It is not honoured,
  and the report says why. Its rms moves 7–14 % between variants that change nothing
  near its crest, which measures the calibration's noise there rather than the edge.
- **Province with a range inside (joint calibration).** The hills province (target 740 m)
  measured 881 → 792 → 757 m on the 100k calibration mesh over the joint loop's first
  three runs (+2 % after the second correction) at 200k; on the final mesh 815 m (200k)
  and 852 m (800k), against 781 m and 812 m for the same province without ranges. Provinces
  are calibrated on the 100k mesh only, as before; the ranges add 4–5 points to that
  mesh's miss on the final mesh. In the 80,000-node test (no separate calibration mesh)
  the province meets its target within 5 % with the feet left out.
- **Build time.** The four resumed runs cost about 12 s each at 800k; with provinces present the calibration mesh ran anyway, so the ranges added the
  resumed runs only: +47 s on 61 s, +77 % (no climate, so the relative cost is higher than
  the design's +42 % with climate).
- **Non-descending receivers:** 0 in every build.

## The foot edge

The design's open problem: with a straight replacement edge at the foot, a plate belt
the range crosses, and the plains beside it, end in straight lines along the foot. The
design proposed a ragged edge (`foot × (1 + 0.35 noise)` with the composite's own front
noise) and a blend over a full main half-width. Four edges were tried, each against the
build without ranges (heights in bands of the foot, interior 10–90 % of each range,
other ranges' feet left out; 800,000 nodes, no climate):

| Edge | Spine, 1.0–1.25 / 1.25–1.5 feet | Beltside, 1.0–1.25 / 1.25–1.5 feet | Beltside, 0.5–1.0 foot |
|---|---|---|---|
| straight (design v3, trialled) | −24 m / −26 m | +276 m / +215 m | +311 m |
| outward only, 1–1.35 feet, blend 0.4 foot | −42 m / −18 m | **−145 m** / +46 m | −35 m |
| inward only, 0.65–1 foot, blend 0.4 foot; basins to the edge | −7 m / −12 m | +279 m / +243 m | +415 m |
| **inward only, basins over the whole foot and the mirrored edge (adopted)** | **0 m / −7 m** | **+290 m / +245 m** | +410 m |

- **The design's both-ways edge** failed before any build: on a single ridge (foot = one
  half-width) a negative noise put the blend's inner end at the crest line, and the test
  of a range beside a plate belt found the belt's uplift left under the ridge.
- **Outward only** made the straight line ragged but, beyond the foot, the cap removed
  part of the parallel plate belt beside Beltside and dug a trough 145 m below the build
  without the range: the moat of design version 2 (104–200 m), which must not come back.
- **Inward only** keeps all of the change inside the foot: beyond it the uplift is
  identical to the build without the range (tested exactly), the heights there are
  within 0–12 m beside Spine (0–7 m with basins removed over the whole foot) and above the build without ranges beside Beltside. The
  crossing plate belt now fades out along a line wandering between 0.65 and 1 foot, and
  the basins beside it end along the same line mirrored outside the foot.
- **Basins.** With basins removed only to the inward edge, Aethelara's 300 km composite
  kept up to 313 m of basin depth under its flank at 800k (the design had found 697 m
  with an earlier blend and wanted none). Basins are therefore removed over the whole
  foot and out to the edge mirrored beyond it (1–1.35 feet), blending back over 0.4
  foot: 0 m of basin under every foot in the final builds; removing a basin raises land,
  so this digs nothing.
- **On the map** (relief theme, 800k): with the straight edge the plate belt stops in a
  line at the Spine's foot, with a low gap and a small lake between its end and the
  range; with the adopted edge it runs on into the range's flank and merges with it.
  The images (relief and geology globe views of each range and a zoom on the Spine's
  south foot, for the build without ranges and each edge, and a level-1 window) are not
  kept in Git; `w10_images.sh` and `w10_images_final.sh` redraw them. The synthetic
  builds have no climate, so no atlas.
- The noise varies over hundreds of kilometres (frequency 30 cycles per radius, 3
  octaves), so at a zoom of a few hundred kilometres the edge reads as a wavy line, not a
  spur-and-embayment front.

## Regional maps

A level-1 window (5 km, the level's settings, 300 km radius) enriched from a 200,000-node
parent (no climate), over Spine's main summit, over Beltside where the river crosses it,
and over the same two places on the build without ranges (where a plate belt runs
beside Beltside's line):

| Window | rms against the parent at parent scale, first → last | mean bias | crest p90 within 40 km of the line, window / parent | highest point, window / parent |
|---|---|---|---|---|
| Spine summit | 436 → 17.8 m | 0.0 m | 4,572 / 4,107 m (+11 %) | 5,293 / 4,628 m |
| Beltside crossing | 277 → 23.3 m | +1.9 m | 3,226 / 2,861 m (+13 %) | 4,570 / 3,535 m |
| Spine site, no range | 79 → 7.2 m | 0.0 m | 1,853 / 1,831 m | 2,922 / 2,528 m |
| plate belt, no range | 76 → 13.2 m | 0.0 m | 574 / 611 m | 3,646 / 3,479 m |

- The windows over ranges agree with their parent as the others do: tiles take the
  planet's uplift (the range included) and their calibration brings them within 18–23 m
  rms of the parent at parent scale with no bias; the rms is larger in proportion to the
  relief.
- At their own 5 km scale the crest stands 11–13 % above the parent's crest sampled
  there: the finer mesh resolves sharper peaks, as the planet's own finer meshes do (the
  reason ranges are calibrated on the final mesh). A window's peaks over a plate belt
  stand 5 % above the parent's, over a drawn range 14–29 %.
- No tile change is made in this package: agreement at parent scale holds, and holding
  regional crests to the drawn heights would need a crest term in the tiles' own
  calibration, which no design covers yet.

## Aethelara

The design's test (aeth_range.py's line: 1,200 km through the interior, 300 km wide,
composite, 3,000 / 4,200 / 1,800 pass / 3,600 m, 15 stretches) on Aethelara with the
v56 3.2M build's settings (seed 20261006, one climate pass, 30 Myr, 3 calibration
iterations), nodes overridden, built by the committed code. The range is not shaped on
the 100k calibration mesh (main half-width 60 km against 95 km), so with no province the
build makes no calibration mesh and calibrates the range only in the four resumed final
runs.

| Build | Crest | Build time without → with |
|---|---|---|
| 800k (23.8 km) | 1.6 % rms; ends +2 % and 0 %, summit 0 %, pass +1 %; basin under the belt 0 m; 0 non-descending receivers | 163 s → 213 s; the resumed runs 43 s (+25 % of the build without them; +31 % wall clock, machine shared) |
| 3.2M | **not run**: the build's memory check refused it (10.6 GiB needed, 6.4 GiB available, another program holding the rest) | not run |

- The design measured 2.1 % rms, summits within 0.1 % and the pass +5 % at 800k (+42 %
  build time, including 13 s on the calibration mesh that the committed code no longer
  spends on a range it does not shape). The built code meets the same tolerance there.
- **A defect found here and fixed.** The first 800k run of the built code calibrated the
  range in the provinces' loop on the 800k mesh itself in both climate phases (no
  calibration mesh is made without provinces), which cost 169 s instead of 43 s for the
  same accuracy (1.0 % rms). A mesh finer than the calibration mesh is now never
  calibrated in that loop (design §2.2).
- The 3.2M figures (2.2 % rms, summits within 0.1 %, pass +7 %, +64 % build time) stay
  the design's, from its scratch code; they were not reproduced on the built code.

## Bit-identity without ranges

- `calibrated_relief` without ranges runs the same path as before (no snapshot, same
  province loop); `generate_base` adds ranges only where a recipe has them; a recipe with
  provinces and no ranges calibrates exactly as before.
- The pinned digests were run unchanged in the full suite on the final code:
  `SEA_FLOOR_SHA256` and `LANDFORM_EXAMPLE_SHA256` (`test_planet.py`; the landform example
  has province targets and no ranges), and the tile and window digests of
  `test_planet_regional.py`, `test_planet_rivers.py` and `test_planet_drawn_lakes.py`.
  Full suite on the final code: 1,595 passed (13 min 31 s); the new range tests add 40 s.
- No algorithm identifier moves (`sphere-mesh-stream-power-v56`,
  `planet-blended-tiles-v38`).
- The planet setting `range_calibration_runs` changes every build's identity
  (`base_sha256`, which hashes the settings) and the planet-build schema requires it, so
  builds saved before this change no longer validate against the schema; they still open
  (the loader fills the default).

## What remains

- **Ranges near the narrowest a build shapes** calibrate noisily: a 100 km stretch's
  crest strip holds a handful of nodes and neighbouring stretches' scales drift apart
  (Beltside 7–14 % rms between runs that change nothing near its crest). Ridges 3–4
  spacings wide are shaped but untried; Hillridge at 2.97 spacings (200k) was carried.
- **A stretch beside a drawn river's gorge** stops growing and is flagged not reachable
  (Beltside: 1,330 m for 2,720 m); the gorge's valley is wider than the corridor left
  out of the crest.
- **Composite summits at 800k** stand up to 6 % high after four runs (Spine summit 4),
  just outside ±5 %.
- **Regional crests** stand 11–13 % above the planet's at level 1 (tiles agree at parent
  scale); holding them would need a crest term in the tiles' calibration.
- **Not run:** Aethelara at 3.2M (memory check: 6.4 GiB free against 10.6 GiB needed);
  climate on the synthetic builds; levels 2–3 over a range; the atlas theme (the
  synthetic builds have no climate, so no atlas).
- **Not built:** a foreland basin beside a range; a notch for passes; the editor's range
  tool (a later package; `application/world_ranges.py` holds its check and limits).
- The province of the joint calibration still misses on the final mesh as provinces do
  without ranges (+10 % at 800k on this world), 4–5 points more with the ranges.

## Reproduce

From the repository root in Git Bash, with `S=artifacts/research-notes/designs-2026-11-24/structures`
(the scripts are in that ignored folder; builds go to `artifacts/w10/`):

```text
bash $S/w10_freeze.sh w10_wtE                 # a frozen copy of the working tree
bash $S/w10_run.sh w10_wtE 30 w10_build.py 200000 none 4 ragged       # 200k, no ranges
bash $S/w10_run.sh w10_wtE 30 w10_build.py 200000 ranges 4 straight   # straight edge (patched in)
bash $S/w10_run.sh w10_wtE 30 w10_build.py 200000 ranges 4 ragged     # the code's edge
bash $S/w10_run.sh w10_wtE 10 w10_bands.py 200000
bash $S/w10_run.sh w10_wtE 60 w10_publish.py 800000 none ragged 0
bash $S/w10_run.sh w10_wtE 60 w10_publish.py 800000 ranges straight 0
bash $S/w10_run.sh w10_wtE 60 w10_publish.py 800000 ranges final 0
bash $S/w10_run.sh w10_wtE 10 w10_bands.py 800000 _pub_c0
bash $S/w10_run.sh w10_wtE 40 w10_regional.py 200000 300
bash $S/w10_images_final.sh w10_wtE           # globe views and the level-1 window
bash $S/w10_run.sh w10_wtE 90 w10_aeth.py 800000 ranges    # and: 800000 none, 3200000 ranges|none
bash $S/w10_run.sh w10_wtE 20 w10_trace.py 200000 2        # every stretch update of Beltside
```

`w10_run.sh` runs a script from the frozen copy through `tools/heavy.py` and retries while
another heavy run holds the lock. `w10_common.py` holds the test recipe (the ranges,
province and river above); `w10_aeth.py` refuses with "NOT RUN" when the build's memory
check fails. The outward and the design's both-ways edges were trialled by changing
`replacement_edge` in a frozen copy (`1 + 0.35·clip(...)`, and `1 + 0.35·noise` with a
blend of one main half-width).
