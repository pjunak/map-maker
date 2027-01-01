# The planet scorecard, first package — 2026-11-25

Decision: [ADR-0180](../../adr/0180-accept-the-planet-against-an-earth-scorecard.md).
Classes: [accepted for now](../../strategy/accepted-for-now.md).

## Question

What does it take to accept the planet? Milestone M5 accepts both seeds against Earth,
so it needs one command that scores any build gate by gate, with Earth's figures and
thresholds fixed in one place. This first package builds that command with the rule, the
reference file, the report and the relief and sea gates, and scores the two v56 builds.

## The rule

- **Weighting and mask.** Every share, median and percentile is area-weighted on both
  sides, on land without ice sheets (Earth: Antarctica and Greenland out; planet: land
  with ice poleward of 55° out), heights at the surface. Earth's cached mesh is rebuilt
  with the planet's own `build_mesh` and goes through the same code as a build.
- **(a) Planet-wide.** Earth's figure is recomputed with each large region left out in
  turn: the continents with at least 10 million km² of ice-free land (Eurasia with New
  Guinea 55.0, Africa 29.2, North America 22.2, South America 17.4 million km²) for land
  gates, the oceans with at least 50 million km² (Atlantic with the Gulf of Mexico and the
  Caribbean 83.1, Indian 68.0, Pacific 176.0) for sea gates. Land and sea in no such
  region stay in every composite. The band runs from the lowest to the highest of these,
  widened at both ends by a tenth of the whole-Earth figure. Earth's whole figure lies
  inside its leave-one-out range for every gate, so including it changes no band.
- **(b) Per landmass, land gates only.** A landmass is connected land without ice sheets
  over the build's mesh edges, of at least 17.4 million km² (Earth's smallest large
  continent). Each must lie between the lowest and the highest of Earth's four
  continents, widened alike. The command lists every landmass and warns when one lies
  within 10 % of the cut-off.
- **Classes** as the owner chose them: a gate must pass; an item accepted for now may
  miss, but not cross its bound; an informational line never fails.
- **Bounds.** Today's worst value over both seeds made a tenth of Earth's value worse,
  rounded toward the stricter side to three significant figures; per landmass the same
  from the worst landmass. A lower bound below zero is no bound.
- **Mesh.** The command refuses (exit 2) a build whose mean node spacing is not within
  5 % of Earth's 11.90 km. The 3.2M builds have 11.89 km.
- **Exit status.** 0 when every scored gate passes and no bound is broken; 1 when one
  fails or crosses its bound; 2 for a missing input, a refused mesh, an inconsistent
  reference file, or caches whose Earth figures drift from the reference file by more
  than one part in 10,000.

## The gates

**Relief.** *Slope* is the steepest descent to any neighbour, sea neighbours at 0 m.
*Relief* is the highest minus the lowest ground within 50 km (four mesh hops), sea at
0 m. *Continuity* starts on rough ground (relief at least 500 m, strike coherence above
0.3; the strike from the gradient's structure tensor, ground smoothed over 25 km and the
tensor over 60 km) and steps 400 km along strike both ways; it is the area-weighted share
of steps that land on such ground again. With a continent left out, steps may not land
on it.

| ID | Gate | Class | Earth | Band (a) | Continents | Band (b) |
|---|---|---|---:|---|---|---|
| R1 | Median land height | gate | 379 m | 293–437 | 249–494 | 212–532 |
| R2 | Land above 1 km | gate | 19.9 % | 15.5–22.9 | 13.1–23.2 | 11.1–25.2 |
| R3a | Land above 1.5 km | gate | 9.5 % | 5.9–12.0 | 4.0–13.1 | 3.1–14.1 |
| R3b | Land above 2 km | gate | 5.7 % | 2.8–7.6 | 0.9–8.8 | 0.4–9.4 |
| R4 | Flat land (slope under 0.001) | gate | 26.0 % | 22.3–30.6 | 21.0–33.5 | 18.4–36.1 |
| R5 | Slope p90 | gate | 0.0224 | 0.0154–0.0274 | 0.0121–0.0278 | 0.0098–0.0300 |
| R6 | Steep ground: slope p90 at relief 1–2 km | accepted for now | 0.0448 | 0.0397–0.0499 | 0.0400–0.0462 | 0.0355–0.0507 |
| R7 | Rough land, relief at least 500 m | gate | 36.9 % | 25.4–44.3 | 24.1–47.9 | 20.4–51.6 |
| R8 | Rough land below 500 m | accepted for now | 11.0 % | 7.2–13.7 | 5.3–14.7 | 4.2–15.8 |
| R9 | Broad high ground: 1–2 km, relief under 1 km | gate | 8.0 % | 4.8–9.8 | 1.2–16.4 | 0.4–17.2 |
| R10 | Coastal belt: flat land 25–100 km inland | accepted for now | 22.0 % | 19.6–24.7 | 20.4–24.3 | 18.2–26.5 |
| R11 | Range continuity at 400 km | gate | 50.8 % | 42.0–57.5 | 38.8–54.2 | 33.7–59.2 |

Bounds: R6 at least 0.0296 planet-wide and 0.0291 per landmass (worst 0.03398 and
0.03357, main seed); R8 at most 17.9 % and 17.0 % (worst 16.80 %, seed 1337, and
15.92 %, its second landmass); R10 at least 10.4 % and 5.34 % (worst 12.55 %, seed 1337,
and 7.54 %, the main seed's largest landmass).

**Sea.** The sea is every node off land with a depth above 0 m. *Past the shelf edge* is
the great-circle distance to the nearest node that is land or sea shallower than 200 m;
the nearest node is found by straight-line distance on the unit sphere, which picks the
same node, and the chord is turned into the arc. The far sea lies at least 200 km past
the edge (Earth 71.8 % of its sea, Aethelara 76.1 %). Depth quantiles by distance band
count sea at least 200 m deep, so the shelf at distance 0 stays out. The FS gates are the
sea design's S1 to S9.

| ID | Gate | Class | Earth | Leave-one-out | Band (a) |
|---|---|---|---:|---|---|
| S1 | Shelf, 0–200 m | gate | 7.08 % | 6.89–9.04 | 6.18–9.75 |
| S2 | Sea 200–3,000 m, total | informational | 17.36 % | 17.15–20.87 | 15.41–22.61 |
| S3 | Sea 5–6 km, total | informational | 20.19 % | 15.67–21.38 | 13.65–23.40 |
| FS1 | Far sea at 200–3,000 m | gate | 8.53 % | 8.33–10.34 | 7.48–11.20 |
| FS2 | Far sea at 5–6 km | gate | 26.23 % | 21.85–27.70 | 19.23–30.32 |
| FS3 | Far sea at 4–5 km | gate | 39.38 % | 38.49–41.60 | 34.56–45.53 |
| FS4 | Median depth 0–25 km past the edge | gate | 471 m | 390–474 | 343–521 |
| FS5 | Median depth 25–50 km | gate | 1,532 m | 1,220–1,555 | 1,067–1,708 |
| FS6 | Median depth 50–75 km | gate | 2,419 m | 2,033–2,460 | 1,791–2,701 |
| FS7 | Median depth 100–150 km | gate | 3,459 m | 3,133–3,492 | 2,787–3,838 |
| FS8 | Median depth 300–500 km | gate | 4,336 m | 4,278–4,357 | 3,844–4,790 |
| FS9p10 | Depth p10 at 800–1,200 km | gate | 3,354 m | 3,219–3,405 | 2,884–3,741 |
| FS9p50 | Depth p50 at 800–1,200 km | gate | 4,619 m | 4,569–4,660 | 4,107–5,122 |
| FS9p90 | Depth p90 at 800–1,200 km | gate | 5,494 m | 5,369–5,540 | 4,819–6,090 |

These are the sea design's figures and bands unchanged: its distance definition is the
one implemented. The older [continental slope report](../sea-and-coast/2026-11-18-continental-slope-and-rise.md)
measured distance along the mesh from the edge between shallow and deep nodes, which put
Earth's median at 0–25 km at 542 m rather than 471 m.

**Not yet scored** (later work packages; listed by the command and never failing it):
water and Aethelara's climate W1–W5 (package 3), the climate on Earth's relief C1–C6
(package 4; C6 blocked on its data source), mountain ice W6 (package 5, blocked), the
regional gates G1–G7 (packages 6–8).

## Result on the v56 builds

Relief `sphere-mesh-stream-power-v56` (commit 8e012e8), climate `planet-climate-v14`,
3.2M nodes. Both seeds have two landmasses above the cut-off: 50.6 million km² centred
near 108° E 29° N and 28.8 million km² near 109° W 17° N. The third, near 57° S, has 10.7
(main) and 10.5 million km² (seed 1337), well under the cut-off. Values are planet-wide,
then the landmasses L1 / L2; a figure outside its band is in bold.

| ID | Main (20261006) | L1 / L2 | Result | Seed 1337 | L1 / L2 | Result |
|---|---:|---|---|---:|---|---|
| R1 | 392 m | **659** / 321 | fail (b) | 328 m | 325 / 416 | pass |
| R2 | 16.39 % | **28.26 / 6.30** | fail (b) | **10.49 %** | 11.49 / **9.97** | fail |
| R3a | **3.72 %** | 5.73 / **2.31** | fail | **3.96 %** | 5.17 / **2.80** | fail |
| R3b | **1.48 %** | 2.15 / 1.22 | fail (a) | **2.03 %** | 2.86 / 0.90 | fail (a) |
| R4 | 23.61 % | 19.06 / 28.27 | pass | 24.32 % | 23.50 / 24.05 | pass |
| R5 | 0.0211 | 0.0228 / 0.0181 | pass | 0.0216 | 0.0212 / 0.0203 | pass |
| R6 | **0.0340** | **0.0336 / 0.0348** | within bound | **0.0348** | **0.0352 / 0.0349** | within bound |
| R7 | 40.66 % | 49.14 / 31.48 | pass | 39.28 % | 35.28 / 40.16 | pass |
| R8 | **16.64 %** | 15.43 / 14.17 | within bound | **16.80 %** | 12.77 / **15.92** | within bound |
| R9 | **9.91 %** | **19.32** / 1.42 | fail | **3.37 %** | 3.22 / 3.66 | fail (a) |
| R10 | **12.62 %** | **7.54 / 16.64** | within bound | **12.55 %** | **12.65 / 12.53** | within bound |
| R11 | **36.36 %** | 41.03 / 35.65 | fail (a) | **38.13 %** | 42.13 / 39.58 | fail (a) |
| S1 | 7.52 % | | pass | 7.58 % | | pass |
| S2 | 13.23 % | | informational | 13.36 % | | informational |
| S3 | 24.33 % | | informational | 30.13 % | | informational |
| FS1 | **6.28 %** | | fail | **6.12 %** | | fail |
| FS2 | **31.05 %** | | fail | **38.05 %** | | fail |
| FS3 | 41.84 % | | pass | 36.90 % | | pass |
| FS4 | **638 m** | | fail | **599 m** | | fail |
| FS5 | **1,857 m** | | fail | 1,676 m | | pass |
| FS6 | **2,737 m** | | fail | 2,531 m | | pass |
| FS7 | 3,498 m | | pass | 3,427 m | | pass |
| FS8 | 4,250 m | | pass | 4,417 m | | pass |
| FS9 p10 / p50 / p90 | 3,545 / 4,754 / 5,401 m | | pass | 3,630 / 4,938 / 5,489 m | | pass |

- **Main seed:** 10 pass, 11 fail, 3 accepted for now within their bounds. **Seed 1337:**
  13 pass, 8 fail, 3 within bounds. Both exit with status 1; no bound is broken.
- **What fails.** High ground on both seeds: land above 1, 1.5 and 2 km, broad high
  ground and range continuity; the main seed gathers its high ground on its largest
  landmass (median 659 m, 28 % above 1 km, 19 % broad high ground) and leaves the other
  low, while seed 1337 is low everywhere. The far sea on both: too little at 200–3,000 m,
  too much at 5–6 km, and too deep just past the shelf edge; the main seed also at 25–75 km.
  The sea realism of plan step 1 is fitted to these gates.
- **Against the design's figures.** Every relief figure, Earth's and the builds', equals
  the reference logs (`v3_earth.log`, `v3_planet.log`, `strike_v2.log`) to their printed
  digits. The far-sea figures equal the sea design's (`age_free.log`). The shelf share is
  7.52 and 7.58 % against the design's 7.59 and 7.67 %: 1,614 and 2,249 of the builds' sea
  nodes stand above sea level (emergent volcanic islands outside the land mask), and the
  scorecard leaves sea at or above 0 m out on both sides, as Earth's cache always did. The
  total shares move by under 0.02 point for the same reason.
- **Changes from the design's verdicts,** all from the 17.4 million km² cut-off: the third
  landmasses no longer decide anything, so seed 1337's flat land (38.0 %) and the main
  seed's southern lakes and seed 1337's southern dry land (later packages) are no longer
  failures. Seed 1337's land above 1 km, 1.5 km and 2 km and steep ground lose the third
  landmass's misses but still fail or miss on the other two or planet-wide. No result
  changes otherwise.

## What remains

- Water and Aethelara's climate (W1–W5), with the rebuilds of the HydroRIVERS,
  HydroLAKES and WorldClim caches (package 3); the climate on Earth's relief (C1–C6) and
  the NCEP source (package 4); mountain ice (W6, package 5); the regional gates (G1–G7,
  packages 6–8).
- Moving Earth's caches to `artifacts/earth/`, with a command that checks and rebuilds
  them from ETOPO 2022 (package 2). Until then the command runs with
  `--earth artifacts/research-notes`.
- The sea design's extra cap on FS3, at most 2 points above the seed's v56 value, is a
  guard for the sea fit and is not part of the scorecard.
- Earth references exist on 12 km cells only; coarser builds are refused.

## Obtaining the results again

1. Earth's caches: `hypsometry/earth-3600000.npz` and
   `continental-slope/earth-sea-3600000.npz` under `artifacts/research-notes/` (both
   ignored; the reference file records how each was made from ETOPO 2022 and its SHA-256).
2. The builds: `map-maker world planet` at commit 8e012e8 on Aethelara with 3.2M nodes,
   seeds 20261006 and 1337 (`artifacts/aethelara/planet-3200k-v56-rift` and
   `planet-3200k-v56-rift-s1337`).
3. Run, about 1.5 minutes:

   ```powershell
   .\.venv\Scripts\python.exe tools/heavy.py --timeout 30 -- .\.venv\Scripts\python.exe -m benchmarks.planet.scorecard artifacts/aethelara/planet-3200k-v56-rift artifacts/aethelara/planet-3200k-v56-rift-s1337 --earth artifacts/research-notes --json artifacts/scorecard.json
   ```

The design, its three reviews and the reference scripts it was checked against
(`v3_figures.py`, `strike_v2.py`, `context_copy.py`, the sea design's `age_free.py`, with
their logs) are kept locally in `artifacts/research-notes/designs-2026-11-24/` and
`artifacts/research-notes/scorecard/`, not tracked in the repository. They were copied
there from the design session's scratch folder before this package, with the scratch
paths replaced by paths beside each script.
