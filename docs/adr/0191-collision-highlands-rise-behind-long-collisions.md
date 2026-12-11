# ADR-0191: Collision highlands rise behind long collisions

- Status: accepted (experimental product path)
- Date: 2026-12-10
- Refines the procedural forcing of
  [ADR-0085](0085-generate-planet-relief-on-a-sphere-mesh.md) and the plateau term of
  [ADR-0144](0144-swells-and-plateaus-rise-late-shields-slowly.md) (its revision of this date
  holds the swell's share of land, changed in the same step). Relief algorithm
  `sphere-mesh-stream-power-v69`.
- Evidence: the geography track's notes of 2026-12-10
  (`artifacts/research-notes/geography-2026-12-10/`, not tracked): `A4-budget-and-measures.md`
  (Earth's high-ground budget), `P1-pedestal.md` (what holds a pedestal), `T1-provinces.md`
  with `t1-tables.md` and `t1-fine.md` (the trial), `T5-why-1337-3.md` (why one fine ground
  fell short), `G2-review.md` (the review), `g2-tables.md`, `g2b-tables.md` and `g2c-tables.md`
  (this change on Earth's land and the drawn world).

## Context

Scored on Earth's own land and mesh, the generator made half of Earth's high ground: 4.4 %
of land above 1.5 km against Earth's 9.5, 2.0 % above 2 km against 5.7 (3.6M nodes,
planet's own ice convention). Earth's surplus lies in its broad convergent provinces
(Tibet and the Pamirs, the Iranian and Anatolian plateaus, the Altiplano): high ground a few
hundred to a thousand kilometres wide behind long collision belts. The generator had a
plateau term behind great ranges, but it was narrow (39–237 km flat, 98–590 km at half
height), gated by noise and faded within 400 km of a coast: above half its height on 0.4 %
of land. The broad high interior measure M6 (land above 1.5 km at least 75 km inside such
ground) stood at 0.4–0.6 % on Earth's land at 3.6M, Earth 4.6.

The erosion keeps no inherited pedestal. Relief given at the start, uplift held steady at
tens of metres per Myr, or a floor under the eroding surface, each wore down or stood
flat; only uplift of hundreds of metres per Myr capped by height held a broad pedestal
(`P1-pedestal.md`).

## Decision

1. **Where.** A collision highland stands behind a stretch of active convergent plate
   boundary (the belts close faster than 4 mm/yr at both ends of a crossing edge) between
   one pair of plates, on land, with at least 60 % land among each plate's nodes within
   300 km. The stretch's length is measured along its own mesh edges (the longest path of
   their minimum spanning tree, between samples 150 km apart); the highland's weight rises
   smoothly from nothing at 1,000 km to full at 1,400 km, so a stretch near the limit gives
   nearly the same highland on every mesh. It lies on the overriding plate, as Tibet, Iran
   and the Altiplano do. Only where that plate's land within 2,500 km over land (of the
   land whose nearest boundary is the stretch's) is under a quarter of the down-going
   plate's does the down-going plate carry it, and then it begins behind the foreland
   basin, which stays.
2. **How big.** The closing rate before the belts' floor, smoothed along the stretch
   (500 km at half height, `planet_tectonics.gaussian_along`), times a maturity of
   10–50 Myr drawn per plate pair, gives a shortening budget B. The highland reaches
   clip(B / 2.2, 250, 1,100 km) behind the belt's foot, varied by up to a quarter along
   strike (so about 190 to 1,400 km), tapers over 150 km at its inner edge and ends, fades
   over 150 km past the line where another boundary becomes the nearer one, and fades
   within 80 km of a coast. Its target height is 2.0 km + 2.6 km × smoothstep(B, 400,
   1,800 km): 2 km for short budgets, Tibet's 4.6 km above 1,800 km.
3. **How it holds.** Each erosion step adds 0.4 mm/yr times the highland's weight, falling
   linearly to nothing over the last 500 m under the target height, and never more in a
   step than carries the surface to it (`planet_highlands.held_lift`). A node with part of
   the weight (the highland's tapers, or what authored inputs leave of it) aims at that
   part of the target height above sea level, so a partial weight lowers the height
   reached, not only the speed. Under a highland the flexural (foreland and intermontane)
   and platform basins are multiplied by one minus its weight; rift floors stay. Along a
   stretch that carries a highland the plateau term gives way on both plates; it covers
   only belts that carry none.
4. **In the code.** `pipeline/planet_highlands.py` places the highlands inside the
   procedural forcing, which each mesh works out once for all its calibration and range
   runs; `Forcing.highland_lift` and `highland_height_m` carry them to
   `evolve`, which adds the capped lift beside the compiled `erosion_step`: the kernel adds
   uplift to the height the step starts from, so the cap computed there gives the same
   numbers, and the kernel and its callers stay as they were. After the ground's last run,
   the lift its final surface receives joins the steady uplift (`settled_forcing`), so
   regional tiles, the uplift map and the deltas' sediment read the uplift the surface
   holds.
5. **Seeds.** Maturities and the width's variation come from the stage seed
   `planet.collision-highlands`, so the other random streams do not move with them.
6. **Authored inputs win.** The lift is procedural uplift: an authored region takes the
   same share of it as of the rest (`build_forcing`), a drawn range removes it where it
   replaces the generated uplift (`PlacedRanges.apply`), and a drawn lake scales it with
   the rest (`uplift_keep`). The basins a highland switches off are procedural ones only;
   no authored input makes one, so there is nothing for them to yield to.
7. The relief algorithm becomes `sphere-mesh-stream-power-v69`.

## Alternatives considered

- **The side with more land** (the first form of this change): the highland took the plate
  whose land reached farther behind the stretch. Over 28 forcing seeds on Earth's 225k land
  that was the down-going plate for 113 of 215 highlands, half the core area, and there
  the highland erased the foreland basin while the plateau survived on the other side.
  With the overriding plate preferred unless its land is under a quarter of the other's,
  the down-going share of the highlands' weight fell to a median of 3 % (at a half: 14 %)
  and the median core area from 5.33 to 4.95 % of land (every node of weight 0.99 or
  more; counting only pieces of at least 0.1 M km² on scored land, as the gate's tables
  do, the rule gives 3.33 %, and 3.83 % at a half).
- **A hard minimum length** (1,200 km): a stretch measured 1,239 km at 225k and 1,179 km at
  3.6M on one ground, so a mature highland stood on one mesh and not on the other.
- **The stretch's domain cut sharp**: where another boundary was nearer, the weight fell
  from full to nothing within one mesh edge on 5.0 % of the cores' rim edges (eight 225k
  grounds); with the fade past that line, 0.6 %.
- **Inherited relief** (1,500 m, or 3,500 m, added to the initial surface over 300–800 km):
  1–11 % of it was left after 30 Myr, half gone by about 5 Myr, worn down as a whole.
- **Slow steady uplift** at a swell's rate (50 m/Myr): the excess levelled off at 230–430 m,
  15–28 % of the uplift delivered, and fell to 2 % within 15 Myr once it stopped.
- **The linear cap** (lift × (1 − h / H)): weaker near the target, so highlands stood lower;
  with the swell at 21 % of land, M6's median over the eight realisations was 2.49 % with
  5 inside its band, against 2.97 % and 6 with the sharp cap.
- **An inner floor** (a deposit floor at 0.75 H on the highland's dry core): the cores'
  share with relief under 1 km in 50 km windows rose from 26 % to at most 31 %; no gain.
- **Chaining a stretch by distance** (links up to 1.6 mesh spacings): 7.6 % of mesh edges
  are longer, so a stretch could fall apart into fragments on a fine mesh and miss the
  minimum length there; at 3.6M four highlands stood where 225k had five. Along its own
  mesh edges the same stretches qualify on both meshes.

## Consequences

- **Earth's land at 225k**, eight realisations (forcing and highland seeds 20261006 and
  1337, each plus 0-3), planet's own ice convention, M6 without own ice. Medians (min-max)
  [inside of 8] beside the control (the generator before v69):

  | Gate | Band | v69 | Control |
  |---|---|---|---|
  | R1 | 304-445 | 392 (371-418) [8] | 377 (310-409) [8] |
  | R2 | 15.6-22.9 | 18.1 (17.2-22.0) [8] | 16.5 (10.1-18.8) [5] |
  | R3a | 5.74-11.8 | 8.51 (7.59-13.1) [7] | 5.54 (4.39-8.05) [3] |
  | R3b | 2.72-7.39 | 5.06 (3.65-8.93) [7] | 2.33 (1.93-3.98) [2] |
  | R4 | 33.2-45.3 | 40.0 (38.7-41.0) [8] | 41.8 (39.8-46.4) [7] |
  | R5 | 0.00708-0.0114 | 0.0117 (0.0101-0.0137) [2] | 0.00999 (0.00899-0.0109) [8] |
  | R6 | 0.0228-0.0288 | 0.0233 (0.0222-0.0240) [6] | 0.0231 (0.0222-0.0242) [5] |
  | R7 | 16.1-27.7 | 32.5 (29.2-36.7) [0] | 28.5 (23.6-31.7) [3] |
  | R8 | 3.51-6.52 | 9.35 (7.86-10.1) [0] | 9.23 (7.63-10.1) [0] |
  | R9 | 8.34-14.3 | 8.24 (7.40-10.1) [3] | 9.67 (4.20-11.4) [5] |
  | R10 | 23.4-29.4 | 31.3 (23.5-34.4) [2] | 31.6 (23.4-38.6) [1] |
  | R11 | 36.2-48.7 | 44.9 (43.2-49.1) [7] | 41.2 (39.4-43.9) [8] |
  | M6 | 2.26-6.35 | 3.84 (2.19-7.80) [6] | 0.98 (0.57-2.83) [1] |

  Worse than the control: **R5** (median above its band, inside on 2 of 8 against 8),
  **R7** (on none against 3) and **R9** (median 8.24 under its floor 8.34, inside on 3
  against 5), and R11 by one ground. R9 falls because the highland is put on
  the overriding plate, which has the smaller highlands; with the down-going plate allowed
  as before, R9 on two grounds was 8.96 and 8.38 against 8.21 and 7.49. One realisation
  overshoots (20261006+2: R3a 13.1, R3b 8.93, M6 7.80), as in the trial.
- **Earth's land at 3.6M**, the two grounds the trial was scored on, beside the control:

  | Gate | Band | 20261006+1 v69 | control | 1337+3 v69 | control |
  |---|---|---|---|---|---|
  | R1 | 293-437 | 364 | 343 | 360 | 292 |
  | R2 | 15.5-22.9 | 18.9 | 15.2 | 14.2 | 9.41 |
  | R3a | 5.95-12.0 | 8.74 | 4.49 | 6.71 | 4.13 |
  | R3b | 2.83-7.58 | 5.29 | 1.94 | 3.92 | 2.15 |
  | R4 | 22.3-30.6 | 24.2 | 25.6 | 25.0 | 27.3 |
  | R5 | 0.0154-0.0274 | 0.0271 | 0.0211 | 0.0246 | 0.0207 |
  | R6 | 0.0397-0.0499 | 0.0374 | 0.0351 | 0.0351 | 0.0348 |
  | R7 | 25.4-44.3 | 41.1 | 36.7 | 39.9 | 34.8 |
  | R8 | 7.18-13.7 | 14.3 | 14.4 | 16.0 | 15.8 |
  | R9 | 4.81-9.83 | 6.88 | 7.95 | 4.29 | 2.53 |
  | R10 | 19.6-24.7 | 17.4 | 17.9 | 15.7 | 17.7 |
  | R11 | 42.0-57.5 | 44.5 | 42.1 | 43.0 | 41.7 |
  | M6 | 2.22-6.21 | 3.66 | - | 2.23 | - |

  On 20261006+1, R2, R3a and R3b enter their bands and R9 stays inside but falls by 1.07;
  on 1337+3, R1, R3a, R3b and R11 enter theirs, M6 stands just inside (2.23), and R2 and
  R9 rise but stay under. R5
  and R7 stay inside on both, R5 near its ceiling (0.0271 against 0.0274), so their misses
  at 225k belong to the coarse mesh. R10 falls on 1337+3 (17.7 to 15.7, both outside).
  Each ground took about 9 minutes and 6.4 GiB.
- **The drawn world at 3.2M** (Aethelara, seeds 20261006 and 1337, beside v68): every gate
  v68 passes stays inside its band on both seeds. R3a, R3b and M6 enter their bands on
  both (R3a 5.33 to 9.31 and 4.76 to 9.51; M6, 1.5 km and 75 km inland, 0.45 to 3.23 % and
  0.79 to 4.18 %), R2 and R9 on 1337 (11.5 to 17.8, 3.40 to 4.85), R11 on 20261006 (41.5
  to 42.6). R9 falls on 20261006 (9.79 to 7.81, inside) and R10 on 1337 (16.6 to 15.4,
  both outside); R5 rises toward its ceiling (0.0258 and 0.0269 against 0.0274). The
  highland cores cover 4.67 and 4.45 % of land, eight and five of them; the largest
  (1.64 and 2.34 Mkm²) have bed heights of 2.95 and 3.02 km against targets of 3.9 and
  4.4 km. One core of 1.15 Mkm² at 65° S lies 89 % under the build's own ice (bed 1.86 km);
  every other is free of it. The world has no drawn ranges, lakes or regions, so none
  stands under an authored input. A build took 8.3 and 8.1 minutes and 6.8 GiB, against
  v68's 8.1 and 7.9 minutes and 6.7 GiB.
- **A regional window** of level 1 (300 km) centred 334 km inside the largest ice-free
  core (seed 1337) has a bias of −1.1 m and an RMS of 249 m against its parent. The same
  window on v68 gives −0.9 m and 49 m; the parent's 50 km relief there is 1,355 m against
  288 m, so the RMS follows the ground's relief (0.18 and 0.17 of it), not the highland.
- **Thin high ground on the drawn world** (T2's measures, a report and no gate): the
  length of thin regions above 1.5 km (elongation over 15) falls from 3,510 and 2,933 km
  per 10 M km² of land with v68 to 2,000 and 2,226 (Earth 476); above 1 km (elongation over
  10) from 3,939 and 3,560 to 3,734 and 2,891 (Earth 1,865). Of v69's thin length above
  1.5 km, 499 and 635 km lie inside highland footprints (weight over 0.5). The grain's
  coherence is unchanged (0.227 and 0.224 against 0.229 and 0.224; Earth 0.327).
- **The sea floor depends on the land.** The sea code is unchanged, yet the small
  synthetic build's sea floor moved (with the first version of this change: 7,025 of 8,384
  sea nodes, median 412 m): the new land
  sends more river sediment through more mouths (442 against 427 before v69). Fed v68's
  sediment, the floor is v68's. Removing a single mouth moves the floor up to 2.1 km as
  far as 900 km out, so the far-field response to sediment deserves its own look. On the
  drawn world every sea-floor gate keeps its side of its band on both seeds: the gates move
  by at most 7 m on 20261006, and on 1337 the deep-sea quantiles fall by 43 to 65 m (FS9)
  and FS8 rises by 13 m.
- **Regional tests keep their parent.** The 20k parent of the regional tests pins the
  forcing its scenarios were measured on; it now pins no collision highlands as well,
  because two hand-placed scenarios lie where highlands rise. A tile inside a highland
  is tested on the same parent with its highlands: the held lift reaches the tile through
  the settled forcing, and the tile's mean height stays within 0.7 m of the parent's
  1,797 m.

## Open points

- **The lift's rate sets a highland's height, not its target.** At 0.4 mm/yr erosion
  balances the lift at 1.9 to 3.2 km on mature cores (T5); the cap binds only on low
  targets. A lift in proportion to the target is the remedy T5 names; it is not tried.
- **A highland under the ground's own ice** counts in no gate: on Earth's ground 1337+3
  a mature core (target 4.6 km) lies at 62.7° N, 98.8 % under the generator's own ice at
  3.6M, and on the drawn world (seed 20261006) a core of 1.15 Mkm² at 65° S lies 89 %
  under it; glaciers take most of such a core's erosion (T5). The ice and the snowline
  on Earth's land are known misses of their own ([TODO](../../TODO.md)).
- **The sea floor follows the land's sediment** (see Consequences): how far a river
  mouth's sediment reaches across the sea floor is not checked against Earth.
- **A ring seam, unlikely.** A boundary ring wholly on land would be cut where its
  spanning tree breaks it, and its ends would taper there. Around a closed boundary
  between two rigid plates the closing rate sums to zero, so such a ring is not
  convergent all round and no stretch should close on itself (G2c review); not tested.
- **A highland with almost no closing.** A stretch qualifies on the belts' floored
  closing rate, while its size comes from the unfloored rate and its weight does not
  depend on the budget (`planet_highlands.py`), so a long, nearly strike-slip boundary
  gets a full-weight highland 190 to 310 km wide with a target of 2 km; many cores have
  exactly that target. A small budget should give a low, rough range instead. First
  count the highlands with a budget under 400 km (28 seeds, the drawn world); with the
  strips work.
- **A target step where footprints overlap.** Each node takes the target of the stretch
  with the larger weight, so the target can jump by up to (4.6 − 2.0) km × 0.5 across
  one edge near a triple junction. Remedy: the weight-averaged target.
- **The settled uplift for long steps.** `settled_forcing` (`planet_forcing.py`) leaves
  out the step clamp of `evolve`, so for steps above 1,250 kyr the saved uplift exceeds
  what the surface received. Remedy: pass the step length through.
- **Smoothing by chord.** The closing rate is smoothed by straight-line distance along the
  stretch, so the two arms of a sharply bent stretch share their rates.

- **Cut highlands, not flat plateaus.** High-target highlands stop 1–2.5 km under their
  target with deep valleys: at 3.6M almost none of a high core has relief under 1 km in
  50 km windows, and the cores stand 150–590 m lower than at 225k. Whether Earth's own
  plateaus are flatter at that scale was not measured.
- **No arc highlands.** An Altiplano behind an ocean–continent margin needs a long leading
  coast; no seed tried has one of Andes length, so none is placed.
- **One swell share.** 0.27 is fitted on eight realisations of Earth's land
  ([ADR-0144](0144-swells-and-plateaus-rise-late-shields-slowly.md), revision of 2026-12-10).
- **No authored highland.** A drawn region with a target height, or a switch, would need a
  geology profile field read by `build_forcing` in place of the generated footprint.

## How to regather the data

In `artifacts/research-notes/geography-2026-12-10/` (scripts kept there, data beside them;
Earth's meshes from `artifacts/research-notes/hypsometry/earth-N.npz`):

~~~text
P=.venv/Scripts/python.exe; S=artifacts/research-notes/geography-2026-12-10
$P tools/heavy.py --timeout 40 -- $P $S/g2b_earth.py batch 225000     # eight grounds, ~13 min
$P tools/heavy.py --timeout 45 -- $P $S/g2b_earth.py batch 3600000    # two grounds, 6.4 GiB, ~18 min
$P $S/g2b_earth.py analyse                                            # g2b-tables.md
$P tools/heavy.py --timeout 15 -- $P $S/g2c_screen.py OUT.jsonl       # side rule 0.25 vs 0.5, 1 min
# drawn world, per seed (and -s1337 / --seed 1337), recording the highlands:
$P tools/heavy.py --timeout 25 -- $P $S/g2_drawn.py artifacts/aethelara/planet-3200k-v69 -- \
  world planet artifacts/aethelara/planet-3200k-v62/input.world.json \
  --output artifacts/aethelara/planet-3200k-v69 --seed 20261006 --nodes 3200000 \
  --volcanic-islands --maps relief
$P tools/heavy.py --timeout 30 -- bash $S/g2c_analyse.sh              # gates, M6, cores, maps
$P tools/heavy.py --timeout 15 -- $P $S/g2b_window.py BUILD BUILD-highlands.npz OUT.json 2
~~~

The scripts run a frozen copy of the product (`G2B_FROZEN`, or `PYTHONPATH` on its `src`);
the trial's harness is `t1_run.py` with `t1-change.patch`.
