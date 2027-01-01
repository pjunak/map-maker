# One ridge pair for both flanks of a ridge

2026-12-04. Question: can the sea floor's ridge frame give the two flanks of one spreading
ridge one pair number, one pole and one set of transform segments, so that fracture zones
continue across the axis, every segment has zero-age floor on one side of its boundary
only, and the plateaus' conjugates have a second flank to stand on? The defect was found
on the way in the [ridge-born plateaus](2026-12-04-ridge-born-plateaus.md#the-frame-defect)
and recorded there and in
[ADR-0189](../../adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md) as the next open
item of package 3 of the sea-floor port (see the plan's
[missing mechanisms](../../strategy/README.md#now-the-gates-missing-mechanisms)).

Built in the product as relief `sphere-mesh-stream-power-v64`: one changed condition in
`plate_sea_floor_age_myr` (`pipeline/planet_sea_floor.py`). Measured on one private drawn
world: the kept 3.2M ground of relief v62, with the floor recombined before the volcanism
stage, so before is v63 (the commit before the change) and after is the tree. The
recombined floor is the floor before volcanism; it is not a build of v64, and no 3.2M build
of v64 exists yet. No images are kept in Git. The scripts, logs and the working note are in
the ignored folder `artifacts/research-notes/sea-port-2026-12-03/` (`S` below). Gates are
the scorecard's: S1 the shelf share (band 6.18–9.75 % of the sea), FS1 the far sea at
200–3,000 m (7.48–11.20 %), FS2 the far sea at 5–6 km (19.23–30.32 %). The step bound of
the port is 412 m/km.

## Outcome

1. **The frame is fixed.** The ridge's nodes are the opening-boundary nodes on one plate of
   each boundary, the lower-numbered one. Both flanks of a ridge share one pair number,
   one pole and one set of segments. On the measured world, ridge-boundary edges with one
   pair number across them rise from 0.6 to 99.6 %, and ridge length with two flanks wider
   than 500 km from 1.9 to 47.4 % (200 km: 3.4 to 80.9 %).
2. **Fracture zones continue across the axis and every segment has an axis.** On a small
   test planet the same segment across ridge edges rises from 3–8 % to 97–99 %, and the
   30 to 40 % of the ridge's pair-and-segment groups that had no zero-age floor are gone
   (the few left are slivers at triple junctions).
3. **Conjugates act.** Over 20 sea seeds, kept conjugates rise from 0 to 10, in 7 of the
   20 seeds. The world's own seed keeps none, before or after.
4. **No gate changes side.** FS1 rises from 3.604 to 3.723 %; the far sea from 275.34 to
   276.78 M km².
5. **Depth by age is the one reading that got worse.** One band's median is now outside
   the tolerance of 300 m, and the 10th percentile at 90 to 100 Myr is 441 m shallower
   than Earth's. The depth law was fitted on the defective frame's ages; its refit belongs
   to package 4 and is not done here.
6. **The whole floor's steepest step rises** from 617 to 882 m/km, at one axial nodal deep
   on an axis that now exists. It joins the open item on plate-frame edges over the bound.

## The defect and what it did

`plate_sea_floor_age_myr` took the ridge's nodes with `across_m >= 0`. That also passes the
other plate's boundary nodes, whose distance is −0.0 (`planet_tectonics.py` gives
`-distance` on the plate that is not the foreland, and −0.0 passes `>= 0`). Before, on the
measured world: 12,204 ridge nodes, 31 of 32 opening boundaries with ridge nodes on both
plates, the pair number (`near * 64 + far`) reversed across 99.0 % of ridge-boundary edges
and the same across 0.6 %.

What that did, verified on a small test planet (40,000 nodes, its own plates; `S/f1_bite.log`,
`S/f1_proto.log`):

- **Opposite poles, independent noise.** The reversed pair number gave the two flanks
  opposite poles and independent noise streams, so segments and offsets were drawn
  separately on each flank, and fracture zones did not continue across the axis. The same
  segment across ridge edges was 3 to 8 % before and is 97 to 99 % after.
- **A positive side on both flanks.** Both flanks had a positive side, so the age was
  |distance − offset| on both. A positive offset put zero age on two lines, one on each
  plate, and a negative offset left no zero age at all: 30 to 40 % of the ridge's
  pair-and-segment groups had none.

## The fix

The ridge's nodes are the opening-boundary nodes with `plates.plate < plates.across_plate`:
one plate of each boundary, chosen by the plates' identity, the lower-numbered one. The
ridge plate's flank is the positive side and every other node is the negative side. The
tectonics is unchanged.

Identity is used and not the sign of the distance, because the sign of −0.0 is no choice:
both plates' boundary nodes sit at a distance of zero, and a test on the distance cannot
tell them apart. An ordering of the two plates can, and the same ordering gives the pair
one number from either flank (the unordered pair number, with the side by plate, was the
measured alternative in the plateau report: 46.6 % of ridge length with two wide flanks).

## Tests

Three new tests in `tests/test_planet_sea_fabric.py`, on the ridge frame of a 40,000-node
planet's own plates (`plates_frame()`: radius 2,000 km, two polar caps of land, seed 3):

- both flanks of a ridge share its pair and lie on either side of its axis;
- a fracture zone continues across the ridge along its flow line;
- every segment has floor of zero age on one side of its boundary only.

Each fails on the old line (frozen copy of the commit before, `S/f1_bite.log`: same pair
0.0, same segment 0.076, zero age present 0.71) and passes on the tree.

In `tests/test_planet.py` two digests are re-pinned with their reasons (the sea-floor
build: 8 provinces, 9 halves with one conjugate, 141 sea nodes lifted; the landform
example: 2 provinces, 2 halves, no conjugate, 888 nodes), and the last comparison of
`test_continental_slopes_differ_along_the_coast_and_rise_to_the_plates_floor` is restated.
Past 1,000 km on that small planet lie the ridges and their youngest floor (floor younger
than 20 Myr is 25 % of the sea past 1,000 km against 21.6 % in the 500 to 1,000 km band,
measured by `S/f1_slopes.py`), so the band's median no longer rises there; the test now
asks that the floor older than 20 Myr past 1,000 km is deeper than the band before.

## Evidence on the kept 3.2M ground

Recombined floor, before (v63, from a frozen copy of the commit before) and after (the
tree), on the world's own seed unless a line says seeds.

**The frame** (`S/f1-flank-{before,after}.jsonl`):

| measure | before | after |
|---|---|---|
| ridge nodes | 12,204 | 6,715 |
| boundaries with ridge nodes on both plates | 31 | 0 |
| ridge-boundary edges with one pair number across (%) | 0.6 | 99.6 |
| ridge-boundary edges with the reversed number across (%) | 99.0 | 0.0 |
| ridge-boundary edges with side +1 at both ends (%) | 99.4 | 0.2 |
| ridge length with two flanks wider than 500 km (%) | 1.9 | 47.4 |
| ridge length with two flanks wider than 200 km (%) | 3.4 | 80.9 |
| narrower flank, median (km) | 0 | 473 |
| narrower flank, 90th percentile (km) | 86 | 1,425 |
| sea more than 80 km from land with side + (%) | 87.8 | 39.9 |
| sea more than 80 km from land with across < 0 (%) | 13.5 | 60.3 |

The sea's side is now negative over most of the sea: only the ridge plate's flank is
positive.

**Gates and the depth at the margin** (`S/f1_tables-{before,after}.log`; sides unchanged,
S1 and FS1 to FS3 are percentages of the sea, FS4 to FS9 depths in metres):

| gate | band | before | after |
|---|---|---|---|
| S1 | 6.177–9.747 | 5.796 | 5.794 |
| FS1 | 7.479–11.2 | 3.604 | 3.723 |
| FS2 | 19.23–30.32 | 30.47 | 30.54 |
| FS3 | 34.56–45.53 | 40.69 | 40.31 |
| FS4 | 343.3–521 | 462.1 | 459.2 |
| FS5 | 1067–1708 | 1460 | 1440 |
| FS6 | 1791–2701 | 2423 | 2390 |
| FS7 | 2787–3838 | 3456 | 3433 |
| FS8 | 3844–4790 | 4246 | 4223 |
| FS9 p10 | 2884–3741 | 3693 | 3668 |
| FS9 p50 | 4107–5122 | 4802 | 4794 |
| FS9 p90 | 4819–6090 | 5679 | 5653 |

The far sea is 275.34 before and 276.78 M km² after.

**Depth by age** (far sea; difference of the floor's depth from Earth's by age band):
the medians stay within the tolerance of 300 m in every band but one. Worst misses:

| measure | before | after |
|---|---|---|
| band 120–140 Myr, median (m deeper than Earth) | 241 | 308 |
| band 90–100 Myr, 10th percentile (m shallower than Earth) | 283 | 441 |
| band 100–120 Myr, 90th percentile (m deeper) | 308 | 334 |
| worst miss, p10 / p50 / p90 (m) | 283 / 241 / 308 | 441 / 308 / 334 |

Every other band's median is 85 to 214 m deeper than Earth's (before 115 to 229). The
tables are `S/f1_tables-before.log` and `S/f1_tables-after.log`, section "Depth by age".
The depth law was fitted on the defective frame's ages; that the corrected ages move floor
between its bands is inferred. The refit is package 4's. Not tuned here.

**Fabric** (far sea, over 800 km from the coast; a script of this change's own,
`S/f1_fabric.py`, so figures compare before with after and are not on the scale of the
fabric's earlier checks). Nothing is notably worse:

| measure | before | after |
|---|---|---|
| band rms by age, 0–5 / 5–10 / 10–20 Myr (m) | 286 / 187 / 170 | 267 / 193 / 178 |
| band rms by age, 20–40 / 40–80 / 80–120 / 120–200 Myr (m) | 185 / 189 / 186 / 213 | 200 / 184 / 175 / 173 |
| rms under 20 Myr by full rate, 0–40 / 40–55 / 55–70 / 70–85 / 85+ mm/yr (m) | 266 / 226 / 175 / 169 / 175 | 259 / 219 / 155 / 165 / 188 |
| axial relief (axis less 3–6 Myr), slow / mid / fast (m) | 1,440 / 170 / −145 | 1,481 / 169 / −155 |
| seamounts over 1 km per million km² | 10.78 | 10.61 |
| trace spacing, p25 / p50 / p75 (km) | 55 / 64 / 65 | 57 / 64 / 65 |
| pairs on the far sea | 60 | 30 |
| floor younger than 1 Myr on the far sea (M km²) | 2.54 | 2.36 |

**Plateaus** over 20 sea seeds (`S/f1-run-{before,after}.json`):

| measure | before | after |
|---|---|---|
| provinces, min / median / max | 7 / 7 / 8 | 7 / 7 / 8 |
| halves, min / median / max | 7 / 7 / 8 | 7 / 7 / 10 |
| conjugates kept | 0 | 10, in 7 of 20 seeds |
| area raised by more than 100 m, median (M km²) | 4.23 | 4.94 |
| largest step at a changed node (m/km; bound 412) | 401 | 308 |
| radius (km; Earth 428) | 437 | 458 |
| top (m; Earth 2,900) | 2,734 | 2,763 |
| rise (m; Earth 2,400) | 2,473 | 2,433 |
| flank (km; Earth 91) | 87 | 83 |
| solidity (Earth 0.54) | 0.73 | 0.72 |
| top relief (m; Earth 1,600) | 1,270 | 1,205 |

The world's own seed keeps no conjugate in either, with 7 provinces and 7 halves in both.
The shape numbers are pooled over the 20 seeds. Why the other mirrors are not kept (the
draws of the 70 % that try one, counted by reason):

| reason (as `S/f1-run-*.json` names it) | before | after |
|---|---|---|
| walk reaches another pair | 74 | 55 |
| coast | 2 | 11 |
| seam | 11 | 10 |
| kept | 0 | 10 |
| land | 2 | 7 |
| mirror in another pair | 7 | 6 |

Most draws still fail because the walk reaches another pair (measured). That the pair
still changes where a boundary's ridge ends is inferred, not examined.

**The whole floor's steepest step** (`S/f1_steps.log`, `S/f1_stepsrc.log`, the kept
floors before and after, sea edges 7,322,025):

| measure | before | after |
|---|---|---|
| largest gradient (m/km) | 617 | 882 |
| edges over 412 m/km | 5 | 4 |
| floor without the plate-frame relief: largest gradient (m/km) | 354 | 355 |
| floor without the plate-frame relief: edges over 412 m/km | 0 | 0 |

The 882 m/km is one axial nodal deep: the floor there is 0.2 Myr old and 2,915 m below the
floor without plate-frame relief, on an edge of 2.1 km. The slow-ridge valley, the segment
end, the trace and a fracture-zone trough add up on an axis that now exists. The other
three edges over the bound are seamount flanks, as before. A deep of that size is judged
plausible beside Earth's nodal deeps at slow ridges; that is a judgement, not a
measurement here.

**Time** (`S/f1_time-*.log`, the second of two runs): `ocean_floor` at 3.2M nodes
47.11 → 46.98 s (the plateaus 1.12 → 1.14 s); at 200k nodes 6.97 → 6.92 s.

**Checks.** The covering files (slow ones included) pass 324 tests with one expected
failure after the re-pins and the restated slopes test (321 passed in the run, the three
changed tests passed alone afterwards). The fast tier passes 1,331. `ruff` and `pyright`
are clean.

## The boundary without a ridge

One of the 32 opening boundaries has no ridge now: its qualifying nodes all lie on the
higher-numbered plate. It is two nodes (about 24 km) at the edge of the opening threshold
(median convergence −0.0053 against the threshold of −0.005), at 126.8° W, 41.6° S. Taking
the plate with more qualifying nodes per boundary would keep 6,827 ridge nodes against
6,715 (`S/f1r-census.json`, `S/f1r_census.py`). Kept as it is: the rule by identity is the
simpler one, and the two nodes' floor takes its age from the neighbouring ridge.

## Not determined and open

- **Depth by age.** The medians at 120 to 140 Myr (308 m deeper than Earth's) and the 10th
  percentile at 90 to 100 Myr (441 m shallower) are accepted for now; the refit of the
  depth law on the corrected frame is package 4's.
- **The nodal deep's step.** The 882 m/km joins the open item on plate-frame edges over
  the step bound; not fixed here.
- **Why most conjugates still fail.** Measured: of the draws that try a mirror over 20
  seeds, 55 end with the walk in another pair. Not examined why.
- **The rest of package 3:** hotspot tracks with head plateaus, continental fragments and
  arcs; the rule's effect on a 3.2M build of v64 (the evidence is recombined).

## Reproduce

From the repository root; `P` is `.venv/Scripts/python.exe`, `S` is
`artifacts/research-notes/sea-port-2026-12-03`, the planet's ground is
`artifacts/aethelara/planet-3200k-v62`, and every run goes through the guard
(`P tools/heavy.py --timeout T --memory M -- P script ...`). The before is a frozen copy of
the commit before the change (`git archive HEAD | tar -x -C <scratch>/repo`, with
`PYTHONPATH` as a `C:/` path to its `src`).

~~~text
# Everything on the 3.2M ground, before and after, one step at a time (floors, tables,
# steps, evidence, flank, time) or all; each run 0.1 to 3.4 minutes, 0.9 to 4.2 GiB
bash $S/f1_run.sh all
$P $S/f1_flank.py before|after                 # the frame's flanks, 0.4 min, 3.2 GiB
$P $S/f1_fabric.py before|after                # the fabric, far sea, 0.4 min, 3.2 GiB
$P $S/f1_evidence.py run artifacts/aethelara/planet-3200k-v62 before|after   # 3.4 min, 4.2 GiB
$P $S/f1_evidence.py time artifacts/aethelara/planet-3200k-v62               # the stage's time
$P $S/p2d_steps.py ...                          # steps (inside f1_run.sh), 0.2 min, 2.1 GiB
$P $S/f1_stepsrc.py                             # what the steepest steps are, 0.1 min, 2.1 GiB
$P $S/f1r_census.py                             # the boundary without a ridge, 20 s, 3.2 GiB
$P $S/f1_slopes.py                              # the small planet's slopes by band
$P $S/f1_proto.py                               # old and new rule on four small worlds
~~~

The covering files (`tests/test_planet.py`, the `test_planet_sea_*.py` files, rivers,
regional, drawn lakes and ranges) take about 12 minutes and 2.8 GiB with the slow tests;
the fast tier takes 4.7 minutes and 2.07 GiB. The sheets that show the ridge and a
conjugate are private to the machine and are not part of the results.
