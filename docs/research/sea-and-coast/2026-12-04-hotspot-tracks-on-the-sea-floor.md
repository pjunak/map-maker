# Hotspot tracks with head plateaus on the sea floor

2026-12-04. Question: can the sea floor carry the tracks of hotspots, as a plate leaves
them where it moved over a fixed plume (an aseismic ridge, a chain of edifices, a swell, a
moat, a head plateau), at Earth's shape, without shoaling the sea past the shelf? They are
the second province of package 3 of the sea-floor port
([ADR-0189](../../adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md); see the plan's
[missing mechanisms](../../strategy/README.md#now-the-gates-missing-mechanisms)), after the
[ridge-born plateaus](2026-12-04-ridge-born-plateaus.md) and the ridge frame's
[fix](2026-12-04-one-ridge-pair-for-both-flanks.md).

Built in the product as relief `sphere-mesh-stream-power-v65`
(`pipeline/planet_sea_tracks.py`, called from `pipeline/planet_sea_floor.py`). Measured on
one private drawn world: the kept 3.2M ground of relief v62, with the floor recombined
before the volcanism stage, so before is v64 (the commit before the change) and after is
the tree. The recombined floor is the floor before volcanism; it is not a build of v65,
and no 3.2M build of v63, v64 or v65 exists yet. No images are kept in Git. The scripts,
logs and the working note are in the ignored folder
`artifacts/research-notes/sea-port-2026-12-03/` (`S` below). Gates are the scorecard's: S1
the shelf share (band 6.18 to 9.75 % of the sea), FS1 the far sea at 200 to 3,000 m (7.48
to 11.20 %), FS2 the far sea at 5 to 6 km (19.23 to 30.32 %). The step bound of the port is
412 m/km. Earth's figures are as the
[prototype](2026-12-03-sea-floor-in-the-plate-frame.md) measured them.

## Outcome

1. **Tracks are in, as the floor's last step.** A track is a load on the finished floor,
   after the fabric, the basins and the shallow basins. What it lifts stays 300 m deep (a
   smooth cap), so the area the tracks make shallower than 200 m is zero by construction:
   0 on every one of 20 sea seeds.
2. **FS2 is inside its band.** FS2 falls from 30.544 to 27.717 % (band 19.23 to 30.32), on
   the own seed and on all 20 sea seeds (27.73 / 28.33 / 28.81 %, minimum / median /
   maximum). FS1 rises from 3.723 to 4.630 %, still under its band (7.48): the remaining
   provinces of package 3 carry the rest. S1 does not move (5.794 %).
3. **The shape is fitted to Earth.** Ridge crest 1.43 km and a sea plume's chain crest
   1.81 km, the chain 60.1 km wide at half crest (Earth 48 to 60 km). The moat (0.162 km)
   and the chain's crest (a little under Emperor's 1.9 km) are left a little outside
   Earth's single figures.
4. **Depth by age is nearer Earth's in the median, farther in one tail.** The worst
   median miss falls from 308 to 195 m; the 10th percentile at 90 to 100 Myr is now 569 m
   shallower than Earth's (441 before).
5. **No step over the bound.** The tracks' own change is at most 157.2 m/km (edifice
   flanks apart) on the own seed and 276.0 over the seeds; the bound of 412 m/km holds.
6. **Open:** one feature looks too smooth by eye (an on-ridge plume's bank at the cap),
   and the finished look of a tectonic track with the volcanism stage's volcanoes is not
   verified.

## The rule

Where a plate carried floor over a fixed plume it left a track (the module's docstring and
constants hold the numbers):

- an aseismic ridge on floor that was young when the plume built it;
- a lower and narrower ridge with a chain of edifices on floor that was old;
- a swell near the plume and a shallow moat beside the load;
- at 40 % of the old ends at sea, a head plateau, built as a ridge-born plateau's half.

Two kinds of plume. The tectonic plumes are the line the volcanism stage stands its chains
on and the land's flood basalts use; a tectonic track gets no sea-floor edifices, because
the volcanism stage's volcanoes stand on its ridge. Sea plumes are the sea floor's own: 14
over the 267.5 M km² of sea at least 400 km from land on the measured world, on-ridge with
chance 0.3 and else off-ridge. A sea plume's track is the small circle about its plate's
rotation pole through the plume.

A track ends at its life, at land, in sea within 150 km of land, on floor younger than the
track itself or (a sea plume's) on another plate. Each track has its own stream of the
`planet.sea-floor` stage seed and every value is drawn before the mesh is read; no stage
identifier is added. Without a ridge frame the floor counts as old: no on-ridge plume and
no head plateau.

## Why the tracks are last, and the authored order

Placed among the sea features, before the fabric, the tracks added 0.024 M km² shallower
than 200 m (166 nodes in 31 places, lifted 2.5 to 5 km): the fabric's hills and seamounts
were then drawn on top of floor the tracks had lifted to their cap (`S/p3jr_shallows.py`).
As the last step, the tracks lift floor that is finished and nothing is drawn on it
afterwards, so the cap holds on the finished floor.

With authored seas the order is the floor, the shallow basins, the tracks, then the
authored targets. An authored area scales the tracks by the share of structure it keeps,
and its targets are met after them, so met targets stay met; there the area's own targets
decide the depth, not the tracks' cap. A first covering run put the tracks after the
targets and four tests of `tests/test_planet_sea_control.py` failed: met targets moved by
up to 76 m against a tolerance of 1 m, and two offset floors differed by the cap.

## The fit against Earth

3.2M nodes, 21 sea seeds; profiles across each track every 100 km, relief above each
profile's base at 200 to 300 km; medians pooled over 20 seeds (`S/p3k-fit-1.json`,
`S/p3k-fit-2.json`).

| Measure | Earth (as the prototype measured it) | Before the fit | After |
|---|---|---|---|
| Ridge crest (young floor) | 1.4 to 3.2 km | 1.13 km | 1.43 km |
| Ridge full width at half crest | 108 to 456 km | 156 km | 153 km |
| Sea plumes' chain crest (old floor, edifices included) | 1.9 km (Emperor) to 4.6 km (Hawaii) | 1.15 km | 1.81 km |
| Sea plumes' chain width at half crest | 48 to 60 km | 98 km | 60.1 km |
| Moat beside chains older than 40 Myr | 0.13 km (Emperor) | 0.066 km | 0.162 km |
| Swell at 100 to 300 km within 10 Myr of the plume | 0.7 km (Hawaii) | 0.52 km | 0.55 km |
| Tracks longer than 1,500 km | about 12 | 10 (4 to 14) | unchanged |

Constants changed by the fit: `RIDGE_RELIEF_M` (1400, 2800) to (2000, 3600);
`CHAIN_RIDGE_SHARE` 0.35 to 0.6; `MAJOR_RIDGE_SHARE` 0.5 to 0.8; `CHAIN_WIDTH_SHARE` 0.85 to
0.4; `MOAT_SHARE` 0.06 to 0.1. Two rounds of six variants. Edifice density moved no median
(profiles 100 km apart mostly miss the narrow edifices). Not fitted: the swell (Hawaii's is
Earth's strongest, one figure) and the plume density (the long tracks' median lies inside
9 to 14). Tectonic chains measure 1.17 km and 63.7 km here, without edifices: the
volcanism stage stands those later. Earth's figures with one value (swell, moat) have no
range, so "outside" is a judgement there. Left as they are: the chain's crest 1.81 km and
the moat 0.162 km.

## Tests

Seven tests in `tests/test_planet_sea_tracks.py`:

- a sea plume's track rides its plate and ends before land and younger floor;
- young floor gets a continuous ridge, old floor a lower ridge with edifices (160k nodes);
- a tectonic plume's track carries a ridge and the volcanism stage's chain (160k nodes: a
  chain on old floor is as narrow as Earth's, and on 40k nodes, 106 km apart, 2 of 334
  samples' nearest nodes sat in the moat);
- tracks make no land, nothing shallower than the cap, and deepen only by a moat;
- on the finished floor of a small planet tracks make nothing shallower than their cap (24
  tracks, 14,245 nodes lifted, the shallowest 300.08 m);
- the same seed draws the same tracks, and two meshes share all but a few;
- a head plateau stands at the old end of about the stated share.

In `tests/test_planet.py` two digests are re-pinned with their reasons.

Checks: the four stage files pass 29; the covering files pass 331 with one expected
failure (12.2 minutes, 2.97 GiB); the fast tier passes 1,338 (5.1 minutes, 2.25 GiB);
`ruff` and `pyright` are clean; the full suite passes 1,757 with the one expected failure
(21.9 minutes, 6.84 GiB).

## Evidence on the kept 3.2M ground

Recombined floor before volcanism, before (v64) and after (the tree), on the world's own
seed unless a line says seeds (`S/p3k-run.json`, `S/p3k-tables.json`, `S/p3k_tables.log`).

**Gates** (S1 and FS1 to FS3 are percentages of the sea, FS4 to FS9 depths in metres):

| Gate | Band | v64 | v65 |
|---|---|---|---|
| S1 shelf share of sea | 6.18 to 9.75 % | 5.794 | 5.794 |
| FS1 far sea at 200 to 3,000 m | 7.48 to 11.20 % | 3.723 | 4.630 |
| FS2 far sea at 5 to 6 km | 19.23 to 30.32 % | 30.544 | 27.717 (now inside) |
| FS3 far sea at 4 to 5 km | 34.56 to 45.53 % | 40.31 | 40.66 |
| FS4 to FS8 | inside | 459 / 1,440 / 2,390 / 3,433 / 4,223 | 459 / 1,431 / 2,378 / 3,410 / 4,174 |
| FS9 p10 / p50 / p90 | inside | 3,668 / 4,794 / 5,653 | 3,595 / 4,711 / 5,627 |
| Far sea | - | 277.04 M km² | 277.04 M km² |

S3 (informational) falls from 24.99 to 22.70 %, now inside its band. Over the 20 sea seeds
(minimum / median / maximum): S1 5.792 / 5.794 / 5.794; FS1 4.428 / 4.723 / 5.048; FS2
27.73 / 28.33 / 28.81.

**Depth by age** (far sea): worst miss, p10 / p50 / p90, from 441 / 308 / 334 m to
569 / 195 / 324 m. The 10th percentile at 90 to 100 Myr is 569 m shallower than Earth's
(441 before; Earth 4,010 m). The median's worst miss is now 195 m (it was 308 m at 120 to
140 Myr, over the tolerance of 300 m). Most age bands come closer to Earth by 30 to 130 m.

**Areas** (own seed; 20 seeds minimum / median / maximum): raised by more than 100 m 40.52
M km² (34.77 / 40.86 / 47.68); deepened by more than 50 m 0.12 M km² (0.135 / 0.322 /
0.746); made shallower than 200 m 0 on every seed (shallowest lifted node 300.0 to
300.5 m).

**Tracks:**

| | Own seed | 20 seeds minimum / median / maximum |
|---|---|---|
| Tracks | 18 (4 tectonic, 2 on-ridge, 12 off-ridge) | 18 / 18 / 18 (tectonic 4; on-ridge 0 / 0 / 2; off-ridge 12 / 14 / 14) |
| Length p10 / p50 / p90 / max | 418 / 1,668 / 3,682 / 4,368 km | p50 888 / 1,749 / 2,760; max 3,732 / 3,936 / 4,740 km |
| Longer than 1,500 km | 11 | 4 / 10 / 14 |
| Head plateaus | 4 | 4 / 5 / 9 |
| Edifices | 327 | 178 / 429 / 728 |

Refused draws, own seed: near land 19, old floor for an on-ridge plume 4; over 20 seeds:
near land 5 / 14.5 / 28; old floor for on-ridge 2 / 6 / 12; young floor for off-ridge 0 /
1 / 4; short track 0 / 0 / 1. Of the 8 tectonic plumes 4 give a sea track (the others lie
under or next to land).

**Steps.** The tracks' own change (the floor with tracks less the floor without), edifice
flanks apart, is at most 157.2 m/km on the own seed (99th percentile 27.2) and 98.7 /
148.7 / 276.0 over the seeds: the bound of 412 m/km holds. Edifice flanks reach 167.4 m/km
(142.7 / 184.4 / 301.4). The node the tracks steepen most reaches 203.7 m/km on the own
seed and at most 358 over the seeds. The whole floor's largest step is 881.7 m/km before
and after, at the same axial deep (27.78° W, 6.4° S); on three seeds a track passes over
it and lifts it whole. The step of the finished floor at changed nodes cannot tell a
track's step from one that was there, so the tracks' own change is what is measured.

**Time**, `ocean_floor`: at 3.2M nodes 47.2 to 49.9 s (the tracks 3.0 s); at 200k nodes
6.65 to 6.94 s (the tracks 0.19 s).

## The look, by eye

A judgement, not a result: the sheets are private to the machine and no image is kept in
Git.

- At world scale the tracks are thin lines and faint swells.
- An off-ridge chain reads as a narrow continuous chain with flat banks where edifices
  reach the cap.
- A head plateau keeps the fabric's texture, as a ridge-born plateau does.
- An on-ridge plume builds a broad flat-topped bank at the cap, about 600 by 300 km, with
  the fabric smoothed under it: the one feature that looks too smooth.
- A tectonic track is a thin straight ridge on the floor before volcanism. The finished
  look, with the volcanism stage's volcanoes on it, is **not verified**: no planet build of
  v63, v64 or v65 exists, and the evidence floor is recombined before volcanism.

## Not determined and open

- **The on-ridge plume's bank.** Flat at the cap and too smooth by eye; not changed here.
- **A tectonic track's finished look** with the volcanism stage's volcanoes: to be looked
  at on the first 3.2M build of the new relief (package 4).
- **Depth by age.** The 10th percentile at 90 to 100 Myr (569 m shallower than Earth's) is
  accepted for now; the refit of the depth law is package 4's.
- **Coarse meshes.** A chain on old floor is narrower than the node spacing there: on 40k
  nodes, 106 km apart, 2 of 334 samples lay in the moat; on 160k nodes none missed. A
  limit of the mesh, stated in the [planet guide](../../world-planet.md), not a defect.
- **FS1** is still under its band (4.63 % against 7.48): continental fragments, then
  arcs, remain in package 3.
- **Not fitted:** the swell, the plume density (see the fit).

## Reproduce

From the repository root; `P` is `.venv/Scripts/python.exe`, `S` is
`artifacts/research-notes/sea-port-2026-12-03`, the planet's ground is
`artifacts/aethelara/planet-3200k-v62`, and every run goes through the guard
(`P tools/heavy.py --timeout T --memory M -- P script ...`). The before is a frozen copy of
the commit before the change (`git archive HEAD | tar -x -C <scratch>/repo`, with
`PYTHONPATH` as a `C:/` path to its `src`).

~~~text
# Each step on the 3.2M ground, about 4.2 GiB a run
bash $S/p3k_run.sh before                  # the frozen v64 floor, 1.2 min
bash $S/p3k_run.sh run                     # the tree, evidence over 20 seeds, 3.3 min
bash $S/p3k_run.sh fit VARIANTS OUT        # one fit round (six variants), 7.4 to 8.5 min
bash $S/p3k_run.sh tables                  # gates, depth by age, from both floors
bash $S/p3k_run.sh time                    # ocean_floor at 3.2M and 200k nodes
bash $S/p3k_run.sh sheets                  # the sheets (private to the machine)
$P $S/p3k_evidence.py ...                  # modes before / run / fit / time (inside p3k_run.sh)
$P $S/p3k_sheets.py ...                    # the sheets' script
$P $S/p3jr_shallows.py                     # the shallows of the first placement
~~~

The covering files (`tests/test_planet.py`, the `test_planet_sea_*.py` files, rivers,
regional, drawn lakes and ranges) take about 12 minutes and 3.0 GiB with the slow tests;
the fast tier takes 5.1 minutes and 2.25 GiB.
