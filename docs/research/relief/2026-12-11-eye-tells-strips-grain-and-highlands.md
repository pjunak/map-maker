# What gives the generated relief away: strips, grain and the collision highlands

2026-12-11. Question: the owner judges the planet by how Earth-like its relief looks. In a
blind quiz, what tells the generated relief from Earth's, can those tells be measured, which
parts of the generator make them, and what does relief v69 (the collision highlands,
[ADR-0191](../../adr/0191-collision-highlands-rise-behind-long-collisions.md)) change? This
report gathers the geography track's research of 2026-12-10 and 2026-12-11. Its notes,
tables and scripts lie in the ignored folder
`artifacts/research-notes/geography-2026-12-10/` (the file names below are there).

Every generated figure stands beside Earth's. "Measured" means read from a run's table;
"inferred" marks a reading that no run isolates.

## What this shows

1. **The owner told all 24 quiz patches apart** (12 Earth, 12 generated, 24 of 24 right).
   The tells sort by scale. At 4,000 km every generated patch was given away by **long thin
   ridges in otherwise flat land**. At 1,500 km every generated patch was given away by **a
   repeating pattern** of valleys.
2. **Each tell has a measure that agrees with the eye.** Thin high ground (km of regions
   above 1.5 km with length over width above 15, per 10 M km² of land) is 476 on Earth and
   1,969 to 3,510 on the generated surfaces, four to seven times as much. Grain (the
   direction coherence of valleys and ridges in 200 km cells) is 0.327 on Earth and 0.217
   to 0.229 on every generated surface. Grain splits 23 of the 24 quiz patches, thin high
   ground 11 of the 12 large ones.
3. **The strips come from two forcing terms**, margin ranges (30 to 80 % of the thin
   length) and active belts (20 to 64 %). Rift flanks give 0 to 7 %; old belts, plateaus,
   swells and cratons give none. Margin strips stand on shield rock (mean range-rock weight
   0.10 to 0.16), so they are hard crests that erosion leaves narrow.
4. **Earth keeps its high ground out of strips in three ways:** old ranges are low (the
   Urals and Appalachians are never thin above 1 km), long high ranges are joined to a broad
   body (the Himalaya to Tibet, the Rockies to the Cordillera), and narrow high ranges are
   short (the Alps, Caucasus and Zagros are thin only at a length over width of 10). Its one
   long thin high range is the Andes, 247 km wide. Generated strips are 70 to 136 km wide.
   Hence the rule for the strips: **height needs width.**
5. **The grain is real and missing from the generator.** Isotropic random fields give 0.135
   at the generator's texture length and 0.15 to 0.17 at Earth's, so the generator's 0.22
   is not a sampling floor. Earth's figure is not its source grid. The generator's valleys
   run down the regional slope (mean angle 36.5 to 41.5 deg), Earth's run across or regardless
   of it (49 deg). The missing ingredient is rock fabric, not tilt.
6. **A 225,000-node mesh cannot read the strips:** Earth's thin length is 443 there, the
   generated grounds 226 to 2,268, and the order of grounds reverses against 3.6M. Strip
   trials must be scored at 3.6M. The forcing alone finds about half of the strips with few
   false ones (precision 0.78 to 1.00, recall 0.35 to 0.50): a pre-screen, not a score.
7. **No measure of the "veins" passed.** Valley spacing is not more regular than Earth's
   (66 to 67 km against 69, variation 0.25 against 0.26). The best candidate, how closely
   the fine relief follows drainage area, separates whole surfaces but makes 3 errors on
   the 1,500 km quiz patches.
8. **The plain grading writes the platform basins' short texture at 3.6M**, not erosion: it
   takes their texture length from 3.01 to 2.15 mesh edges (Earth 3.34). A floor of 400 km²
   on the drainage area in that grading brings it to 3.71, with flat land 27.3 % (Earth 26.0)
   and graded land moved 12 m on average.
9. **Highland height is set by the lift rate, not by its target.** Under 0.4 mm/yr of lift
   highland cores settle at 1.9 to 3.2 km against targets up to 4.6 km. One of Earth's land
   grounds (1337+3) falls short of the high-ground gates for three reasons: its one mature
   highland lies under the generator's own ice at 66.5° N, its swell stands lower on the
   fine mesh, and its seed draws little highland (1.81 % of land, second lowest of 28).
10. **Relief v69 passes every high-ground gate on both seeds of the drawn world at 3.2M**
    (v68 failed four and five of them), and on Earth's land at 3.6M on one ground of two. It
    removes a quarter to two fifths of the thin length (3,510 to 2,000 and 2,933 to 2,226;
    Earth 476) and leaves the grain as it was (0.227 and 0.224; Earth 0.327).

The order of work that follows is at the end: the plain grading floor, then the strips
(height needs width), then rock fabric for the grain, judged by a remade quiz.

## Terms

Scorecard gates are defined in `benchmarks/planet/scorecard/reference.toml`, Earth's figure
and band from Earth's land on its own mesh. The other measures are the track's.

| Name here | What it measures | Source |
|---|---|---|
| R1 | median land height | scorecard |
| R2, R3a, R3b | share of land above 1, 1.5 and 2 km | scorecard |
| R4 | flat land (steepest descent below the flat slope) | scorecard |
| R5 | slope, 90th percentile | scorecard |
| R6 | slope p90 where the local relief is 1 to 2 km (steep ground) | scorecard |
| R7, R8 | rough land (relief at least 500 m); rough land below 500 m | scorecard |
| R9 | broad high ground: land at 1 to 2 km with relief under 1 km | scorecard |
| R10 | flat land 25 to 100 km inland (coastal belt) | scorecard |
| R11 | range continuity: rough ground with coherent strike, stepped 400 km along strike | scorecard |
| M6 | broad high interior: land more than 75 km inside ground whose 50 km-smoothed height exceeds 1.5 km, % of land | `A4-budget-and-measures.md` |
| thin high ground (T2's L2b) | km of connected regions above 1.5 km, at least 10,000 km², with length over width above 15, per 10 M km² of scored land | `T2-eye-tells.md` |
| grain (T2's "R4 coherence", not the scorecard's R4) | per 200 km cell, coherence of the gradient directions of the relief under a 100 km smooth (structure tensor; 0 all directions, 1 parallel ridges); median over cells | `T2-eye-tells.md` |
| texture length (T2's R2) | correlation length of that relief between mesh neighbours, in mesh edges | `T2-eye-tells.md` |
| fine share (T2's R1) | share of the sub-100 km relief at two to four node wavelengths | `T2-eye-tells.md` |

Grounds: **E1** is the generator run with Earth's land as its input on Earth's own mesh
(225,000 nodes, about 48 km; 3,600,000 nodes, 11.9 km), named by master seed and
realisation (20261006+1, 1337+3); Earth is ETOPO 2022 on the same meshes. **T1** grounds
are E1 with a trial of collision highlands (V2S27; V2S27L with the stretches chained along
mesh edges). The **drawn world** is the owner's Aethelara at 3.2M nodes, builds
`planet-3200k-v68` and `-s1337` (and `-v69`).

## 1. The blind quiz

24 patches, 12 at 1,500 km and 12 at 4,000 km across, each generated patch matched to an
Earth patch by land share, height and relief, turned and mirrored at random
(`quiz/README.md`). Earth from its 3.6M mesh, generated from the two v68 builds at 3.2M. The
owner answered on 2026-12-10 (`quiz/RESULT-owner.md`): 24 of 24 right, 16 certain, 7 fairly
sure, 1 guess; three recognised.

| Tell (the owner's words) | Generated patches with it | By size |
|---|---|---|
| "long thin ridges", "in otherwise flat terrain" | 7 of 12 | all six at 4,000 km, one at 1,500 km |
| "repeating patterns", "follows some generating algorithm" | 8 of 12 | all six at 1,500 km, two at 4,000 km |
| "weird lone mountains" | 2 of 12 | |

What read as real on Earth: high mountains gathered beside flat land, coast and surface
together, complexity, no repeating pattern and no long ridge. The owner was certain on
every generated 4,000 km patch and on three of six at 1,500 km, so the ridge tell is the
stronger one.

## 2. Measures that agree with the eye

Five texture measures and three for high ground were tried (thin length per land area was
added after the first tables, when the share of high land in thin regions proved to be
carried by Tibet's area); a measure counts when every generated surface lies outside Earth's band (Earth's figure with each large
continent left out, widened by a tenth), no one of twelve province boxes closes the gap, and
the verdict holds with its free parameter changed by a third (`T2-eye-tells.md`).

Grain, median over 200 km cells (Earth's band in brackets):

| Cells | Earth | v68 | v68-s1337 | E1 20261006+1 | E1 1337+3 | T1 20261006+1 | T1 1337+3 |
|---|---|---:|---:|---:|---:|---:|---:|
| all | 0.327 (0.290-0.367) | 0.229 | 0.224 | 0.224 | 0.221 | 0.223 | 0.219 |
| lowland | 0.307 (0.262-0.352) | 0.211 | 0.201 | 0.215 | 0.212 | 0.213 | 0.214 |
| upland | 0.315 (0.280-0.352) | 0.241 | 0.234 | 0.221 | 0.226 | 0.229 | 0.219 |
| mountain | 0.361 (0.313-0.408) | 0.238 | 0.239 | 0.234 | 0.228 | 0.227 | 0.223 |

Thin high ground, km per 10 M km² (above 1.5 km, length over width above 15):

| | Earth (band) | v68 | v68-s1337 | E1 20261006+1 | E1 1337+3 | T1 20261006+1 | T1 1337+3 |
|---|---|---:|---:|---:|---:|---:|---:|
| thin length | 476 (-48 to 864) | 3,510 | 2,933 | 3,019 | 1,969 | 3,022 | 2,276 |

Quiz split (measured): grain splits all 12 patches at 4,000 km (Earth 0.303 to 0.358,
generated 0.202 to 0.242) and 11 of 12 at 1,500 km (Earth 0.247 to 0.388, generated 0.167 to
0.263; the miss is p19). Thin high ground splits 11 of 12 at 4,000 km: Earth is 0 on five
patches and 5,170 on the Andes patch, generated 1,308 to 7,128.

- Grain is a figure of the population: single cells overlap widely (quartiles Earth 0.21 /
  0.33 / 0.46, v68 0.14 / 0.23 / 0.34), so about 50 cells, a 1,500 km patch, is the smallest
  area it reads reliably.
- On E1's grounds every forcing term gives the generator's grain (0.165 to 0.238), Earth's
  relief on the same cells 0.27 to 0.35. Since E1 is Earth's land, the land's shape is not
  the cause.
- Weaker or wrong-signed: the fine share and the texture length separate only lowland
  (texture length Earth 3.7 edges, generated 2.3 to 2.7: a valley every two or three nodes);
  the evenness of dissection has the opposite sign to the guess (generated cells vary more,
  0.28 to 0.32, against Earth's 0.245).
- "In flat land" and "gathered" did not pass: the land 50 to 150 km beside ground above
  1.5 km stands at 612 m on Earth and 392 to 546 m generated, inside the band; the share of a
  4,000 km window's land above 1 km in its largest region (Earth 0.80, generated 0.39 to
  0.66) misses 3 of 12 quiz patches.
- T1's collision highlands added high ground (above 1.5 km 6.0 to 8.3 and 5.4 to 7.4 M km²)
  without fewer strips and left the grain as it was.

## 3. What two outside models proposed

Gemini 4 Neon and GPT-5.6 Terra were asked about the two tells with T2's results
(`consultation/C3-digest.md`; answers in `consultation/answers/c3-neon.md` and
`c3-terra.md`). Both kept the order: highlands, then strips, then texture. Their claims, and
what the code or a later run showed:

| Claim | Who | Checked by | Verdict |
|---|---|---|---|
| R11 counts rough ground with coherent strike, not height, so continuity of relief and of height are separate | both | `reference.toml` R11 | true |
| The generator's grain of 0.22 is the sampling floor of isotropic gradients | Gemini | T3, synthetic fields on Earth's mesh | false: the floor is 0.135 at the generator's texture length |
| Rift flanks, outside the range rock, make a large share of the strips | Gemini | T3, strips by forcing term | false: 0 to 7 % |
| Margin crests stand inland of the band that marks range rock, on shield erodibility | Gemini | code, then T3 | true (code); margin strips average 0.10 to 0.16 range-rock weight |
| Belt closing rate floored at 25 % of plate speed | Gemini | code | true |
| The plain grading writes a two-node washboard on the platform | Gemini | T4, T4b | false at 225k (cannot act); true at 3.6M |
| A forcing-only screen, proxy height c (U/K)^p plus pulse, can find the strips | Gemini | T4 | half: precision 0.78 to 1.00, recall 0.35 to 0.50 |
| The eye sees evenly spaced veins | both | T4 | not measurable: spacing as regular as Earth's |
| Grain comes from rock fabric first, tilt second; never a cosine across a continent | both | T3, direction to slope | consistent: the generator already has tilt and lacks fabric |
| Margins should need an oceanward boundary with real convergence; old sutures need an age | Terra | code (`OROGEN_DECAY_MYR` only in authored geology) | true as stated; not built |

The literature they cite for why Earth has no thin high strips was not checked: a belt's
height grows with its width until about 5 km (critical taper), high narrow ranges are short
because their indenters are, long narrow ones are old and low.

## 4. What makes the strips

Thin length above 1.5 km by the forcing term with the largest summed uplift over each
strip (coast + interior; coast: half the strip within 300 km of the sea), from
`T3-strips-and-grain.md`:

| Term | v68 | v68-s1337 | E1 20261006+1 | E1 1337+3 | mean range-rock weight |
|---|---|---|---|---|---|
| active belts | 0 + 2,240 | 53 + 1,277 | 368 + 947 | 122 + 266 | 0.25-0.39 |
| margin ranges | 802 + 256 | 967 + 249 | 1,181 + 179 | 1,107 + 474 | 0.10-0.16 |
| rift flanks | 0 + 156 | 0 + 89 | 0 + 207 | 0 | 0.00-0.01 |
| minor belts, swell, hills | 55 | 299 | 136 | 0 | |
| old belts, plateau, craton | 0 | 0 | 0 | 0 | |
| total | 3,509 | 2,933 | 3,018 | 1,969 | |

Earth: 476, all of it the Andes (6,276 km long, 247 km wide, median 3,404 m). On E1 the
margin strips follow coasts, not plate boundaries (median 610 to 920 km from a boundary),
and include coasts with no subduction (Hudson Bay, West Africa): "leading" is the land
plate's seaward motion.

By height the generator's curve has a different shape from Earth's (thin length, length
over width above 15):

| Threshold | 0.5 km | 1.0 km | 1.5 km | 2.0 km | 3.0 km |
|---|---:|---:|---:|---:|---:|
| Earth | 907 | 825 | 476 | 543 | 282 |
| generated, seven surfaces | 677-3,750 | 1,768-3,046 | 1,969-3,509 | 1,301-2,450 | 254-987 |

Earth's thin length is highest on low ground and falls; the generator's peaks at 1.25 to
1.5 km, where it puts its crests. Raising the land within 150 km on a strip's larger side
above the threshold ends 54 to 94 % of the generated thin length (Earth's 0 %); the land
50 to 150 km beside generated strips stands at 440 to 640 m against Earth's 296 m. So the
strips are not in flatter land than Earth's: they are narrower, rims with nothing behind
them (measured; the shoulder is a geometric bound, not an eroded result).

## 5. The grain

Synthetic fields on Earth's mesh and cells (`T3-strips-and-grain.md`):

| Field | Grain | Texture length, edges |
|---|---:|---:|
| isotropic, 3 / 4 / 6 / 16 smoothing steps | 0.135 / 0.148 / 0.167 / 0.237 | 2.5 / 3.3 / 4.7 / 10.1 |
| stretched 2:1 along a smooth direction field, 4 steps | 0.314 | 2.9 |
| stretched 3:1, 4 steps | 0.394 | 2.6 |
| parallel ridges (60 km) | 0.944 | 1.7 |
| Earth | 0.327 | 3.7 |
| generated surfaces | 0.217-0.229 | 2.3-2.7 |

Mixed with aligned ridges, Earth's figure matches about 25 % of the relief variance aligned
and the generator's about 14 %. Earth's strike directions are uniform (7.8 to 8.6 % per
15-degree bin; grid index -0.004 against a sampling spread of 0.012) and its grain falls
toward the poles, the opposite of a latitude-longitude artefact.

Angle between a cell's strike and its regional slope (cells sloping at least 0.3 m/km;
uniform directions give 45 deg and a third in each band):

| Surface | Mean | within 30 deg | beyond 60 deg |
|---|---:|---:|---:|
| Earth, all cells | 49.0 | 30 % | 41 % |
| Earth, mountain cells | 53.6 | 25 % | 49 % |
| Earth, lowland / upland | 46.9 / 45.5 | 32 / 35 % | 38 / 35 % |
| generated, every surface and class | 36.5-41.5 | 43-50 % | 24-27 % (v68, E1, V2S27L) |

The generator's only grain is drainage running down the tilt. Earth's runs along its ranges
and, in its lowlands, regardless of slope (folds, faults, old structure). More tilt would not
supply it (inferred from the table).

## 6. Plains, veins and a screen for strips

**225k cannot read the strips** (`T4-veins-plains-screen.md`; thin length, km per 10 M km²):

| Ground | 1.0 km, ratio 10: 225k / 3.6M | 1.5 km, ratio 15: 225k / 3.6M |
|---|---|---|
| Earth | 1,844 / 1,865 | 443 / 476 |
| E1 20261006+1 | 2,586 / 5,203 | 386 / 3,018 |
| E1 1337+3 | 1,343 / 3,236 | 910 / 1,969 |
| T1 20261006+1 | 2,335 / 4,381 | 343 / 3,021 |
| V2S27L 20261006+1 | 2,051 / 3,760 | 401 / 2,570 |

On the coarse mesh the strips merge into broader bodies (7.9 against 6.0 M km² above 1.5 km
on 20261006+1). At 1.0 km the order holds but Earth lies inside the 225k range.

**The forcing as a pre-screen.** A proxy height P = c (U/K)^p + d U_pulse, fitted on E1
20261006+1 at 3.6M (c 29,535, p 0.52, d 5.6e6 yr; rms 311 m, r 0.80), tested on 1337+3
(rms 310 m, r 0.79), finds 0.47 and 0.46 of the ground's thin length. Precision 0.94 to 1.00
and 0.78 to 1.00, recall 0.35 to 0.50 (belts 0.35 to 0.38, margins 0.48 to 0.50; rift, minor
and hill strips never). It says in seconds which belts and margins become strips, before a
nine-minute 3.6M run; it misses what erosion narrows.

**The veins: no measure passed** (whole surfaces against Earth's band; quiz errors at
1,500 km):

| Measure | Earth (band) | Generated | Quiz errors | Verdict |
|---|---|---|---|---|
| fine relief against log drainage area, correlation per cell | -0.499 (-0.557 to -0.442) | -0.574 to -0.597 | 3 (p19 on Earth's side) | candidate on surfaces, fails the quiz |
| valley spacing, median per cell | 69.2 km | 66.2-67.1 km | | inside the band |
| spacing's coefficient of variation | 0.258 | 0.246-0.251 | | inside the band |
| valley length per area | 17.3 km per 1,000 km² | 19.3-19.9 | 0 at an 11 km smooth, 3 at 23 km | not stable |
| deep fine valleys (fine residual under -1.5 rms) | 0 per cell | 0 per cell | 2-4 | ill-posed as fixed |

**The plain grading at 3.6M** (`T4b-plains-fine.md`; E1 20261006+1, per-cell medians):

| Surface | Platform texture length | Shield | Platform fine share | Flat land % | Graded land moved, mean / p95 m |
|---|---:|---:|---:|---:|---|
| Earth | 3.34 | 3.49 | 0.192 | 26.02 (22.28-30.61) | |
| eroded, before the fill | 3.01 | 3.17 | 0.213 | | |
| product fill (F0) | 2.15 | 3.14 | 0.295 | 23.93 | 0 / 0 |
| F1 head slope halved | 2.68 | 3.18 | 0.243 | 28.79 | 22.9 / 80.8 |
| **F2 drainage area floored at 400 km²** | **3.71** | 3.19 | **0.176** | **27.26** | **12.4 / 40.9** |
| F3 grade smoothed over 3 hops | 5.96 | 3.19 | 0.111 | 23.54 | 118.7 / 480.5 |
| F4 one slope everywhere | 4.29 | 3.21 | 0.155 | 32.43 (outside) | 45.4 / 170.3 |

The area-dependent head grade is the cause; at 225k a node drains 2,266 km² and the grade
sits at its floor, which is why the 225k run showed nothing. F2 overshoots the shield by
0.5 edges, F1 falls 0.5 short; a floor between 141 and 400 km² was not run.

## 7. How the highland rule was found, and why one ground falls short

Earth's surplus of high ground lies in broad convergent provinces behind long collisions
(`A4-budget-and-measures.md`), and only uplift of hundreds of metres per Myr capped by height
held a broad pedestal against the erosion (`P1-pedestal.md`; both summarised in ADR-0191).
T1 tried such provinces with the swell's land share fixed by a quantile
(`T1-provinces.md`, `t1-tables.md`). Medians over eight E1 grounds at 225k, grounds inside
Earth's band in brackets:

| | Earth (band) | Control | V2S27 (provinces, swell 27 %) |
|---|---|---|---|
| R2 above 1 km, % | 19.8 (15.6-22.9) | 16.5 [5] | 19.3 [8] |
| R3a above 1.5 km, % | 9.26 (5.74-11.8) | 5.54 [3] | 8.52 [7] |
| R9 broad high ground, % | 11.7 (8.34-14.3) | 9.67 [5] | 8.71 [6] |
| M6 broad interior, % | 4.73 (2.26-6.35) | 0.98 [1] | 3.27 [6] |

Fixing the swell's share shrank the spread of R2 over the eight grounds from 8.75 to 3.22
points (with the share held at 21 %). At 3.6M the first trial failed because a stretch was chained by distance and fell
apart on the fine mesh; chained along mesh edges (V2S27L) the same seven stretches qualified
on both meshes and 20261006+1 passed every high-ground gate (`t1-fine.md`). The second fine
ground, 1337+3, did not (R2 13.1, R3a 5.69, R9 4.34, M6 1.35). T5 found why
(`T5-why-1337-3.md`; measured unless marked):

- **Lift rate, not target, sets the height.** Every core reaches a steady state by 10 of
  30 Myr: 0.40 mm/yr of lift against erosion of 41 to 50 m per 100 kyr step, at 1.9 to
  3.2 km. On 4.6 km targets the cap never binds on 1337+3.
- **Own ice.** Its mature highland (plates [8, 13], 66.5° N, 1.13 M km² core) lies 78 % (225k)
  and 84 % (3.6M) under the generator's own ice; its bed stands at 2.1 km. Every gate leaves
  that ice out. With its bed raised to the target and its ice removed, M6 reaches 2.27 (band
  from 2.22) but R2 (13.92 against 15.5) and R9 (4.30 against 4.81) stay out.
- **The swell on the fine mesh.** From 225k to 3.6M the swell land falls 98 m on 1337+3
  (Africa 173 m, South America 143 m) against 31 m on 20261006+1; its share above 1 km 40.1
  to 30.9 % against 47.1 to 44.9 %. The process is not settled.
- **The lottery.** Over 28 forcing seeds highland core area is 0.80 to 10.25 % of land
  (median 3.44); 1337+3 has 1.81, the second lowest. M6 follows core area (r 0.81), not the
  number of highlands (r 0.48). "Longest stretch always mature" lifts the minimum to 1.44 %.

A lift scaled by the target (U0 x max(H, 2 km) / 2 km) was stated as the remedy but not run,
and was set aside: the grounds rich in highlands already overshoot.

## 8. Relief v69's gate

The product change and its own figures are in
[ADR-0191](../../adr/0191-collision-highlands-rise-behind-long-collisions.md), with the swell's
land share in the [ADR-0144 revision](../../adr/0144-swells-and-plateaus-rise-late-shields-slowly.md#revision-2026-12-10).
Briefly, from `g2b-tables.md` and `g2c-tables.md` (`*` outside Earth's band):

| | R2 | R3a | R3b | R9 | R11 | M6 |
|---|---|---|---|---|---|---|
| Earth at 3.6M (band) | 19.9 (15.5-22.9) | 9.48 (5.95-12.0) | 5.67 (2.83-7.58) | 7.99 (4.81-9.83) | 50.8 (42.0-57.5) | 4.64 (2.22-6.21) |
| E1 20261006+1, control / v69 | 15.2* / 18.9 | 4.49* / 8.74 | 1.94* / 5.29 | 7.95 / 6.88 | 42.1 / 44.5 | - / 3.66 |
| E1 1337+3, control / v69 | 9.41* / 14.2* | 4.13* / 6.71 | 2.15* / 3.92 | 2.53* / 4.29* | 41.7* / 43.0 | - / 2.23 |
| drawn world, v68 / v69 | 17.87 / 20.33 | 5.33* / 9.31 | 2.56* / 5.59 | 9.79 / 7.81 | 41.5* / 42.6 | 0.45* / 3.23 |
| drawn world s1337, v68 / v69 | 11.45* / 17.83 | 4.76* / 9.51 | 2.42* / 5.95 | 3.40* / 4.85 | 42.1 / 43.1 | 0.79* / 4.18 |

- At 225k, over eight E1 grounds, v69's medians are R2 18.1, R3a 8.51, R3b 5.06, R9 8.24
  (floor 8.34), M6 3.84; slope p90 (R5) is inside on 2 of 8 grounds and rough land (R7) on
  none. At 3.6M and on the drawn world both are inside, near their ceilings (R5 0.0269
  against 0.0274, R7 43.3 against 44.3 on s1337).
- R6, R8 and R10 stay outside as on v68 (drawn world R6 0.0386 and 0.0380, Earth 0.0448;
  R8 14.09 and 14.92, Earth 11.0; R10 17.07 and 15.37, Earth 22.0). The sea-floor gates keep
  their side of their bands.
- Highland cores cover 4.67 and 4.45 % of the drawn land; beds 1.9 to 3.0 km. One core on
  seed 20261006 lies at 65° S, 89 % under own ice, and counts in no gate.
- A level-1 regional window inside the largest ice-free highland (seed 1337) has bias
  -1.1 m and RMS 249 m against its parent where v68 at the same centre had 49 m; the parent's
  50 km relief is 1,355 m against 288 m, so RMS over relief is 0.18 against 0.17.
- Thin high ground: 3,510 to 2,000 and 2,933 to 2,226 (Earth 476); about a quarter of what
  is left (499 and 635) lies inside highland footprints. Grain 0.229 to 0.227 and 0.224 to
  0.224 (Earth 0.327).
- **The highland's side.** A forcing-only screen over 28 seeds (`g2c-tables.md`) compared
  the down-going plate taking the highland when the overriding plate's land is under a
  quarter of the other's (the product) or under a half: at one half the core area is 0.59 /
  3.83 / 9.28 % of land (minimum / median / maximum) against 0.59 / 3.33 / 9.00, and the
  down-going plate's share of highland weight rises from a median of 0.03 to 0.14, with 4
  seeds over one half. A quarter stays.

## What failed

- No measure of the veins passed the rule and the quiz (section 6); the remade quiz stays
  the acceptance test for texture.
- An eroded 225k ground is no screen for strips: it reverses the order of grounds.
- The forcing proxy is no score: it finds half of the strips and none from rifts, minor
  belts or hills.
- The rings beside high ground and the gathering of high ground in a window did not pass.
- T1's provinces did not reduce the strips; v69 removes a quarter to two fifths of them.

## Planned order of work

1. **The plain grading floor:** a floor on the drainage area in the head grade (F2 at
   400 km², or a value between 141 and 400 km² that gives the platform the shield's texture
   length), checked on both 3.6M E1 grounds and against the river, regional and drawn-lake
   tests (graded land moves up to 41 m at p95, so rivers move).
2. **The strips, "height needs width":** each stretch of belt or margin gets a collision
   budget (closing rate times maturity). A high budget gives a broad body with the range on
   its rim (v69's highlands, extended to one-sided and margin settings); a low budget gives a
   low, rough range under about 1.5 km. Margin ranges stand on the active (range) rock they
   are built for. Scored at 3.6M with the forcing proxy as a pre-screen.
3. **Rock fabric for the grain:** a scalar erodibility fabric along a strike field that
   varies by province, aperiodic and stretched, with sparse weak lineaments; not a change to
   flow routing.
4. **The acceptance test by eye:** the quiz remade from new builds and a new seed
   (`quiz/v1_patches.py`, `quiz/build_quiz.py`); the first aim is that some generated patches
   pass at each size.

## Open questions

- Why the swell stands lower on the 3.6M mesh on 1337+3 (needs a 3.6M run's runoff).
- Ice over high-latitude highlands: several highland cores in this report (66.5° N, 65° S,
  78° S) lie mostly under the generator's own ice and count in no gate; the snowline for erosion was not checked.
- Which part of the head grade writes the platform texture (head slope, area exponent,
  grade noise were not varied separately); one ground only.
- Whether the "repeating pattern" the eye sees is more than missing grain: p19 has higher
  grain (0.263) than two Earth patches and was still called.
- Regularity of ribs off crests (needs a crest axis); per-strip rings beside high ground.
- The proxy fitted to areas above 1.0, 1.5 and 2.0 km instead of heights (inferred to
  correct its undershoot, 3.6 against 6.0 M km² above 1.5 km).

## How to regather the data

Everything is in ignored `artifacts/research-notes/geography-2026-12-10/`; each report there
ends with its exact commands (`T2-eye-tells.md`, `T3-strips-and-grain.md`,
`T4-veins-plains-screen.md`, `T4b-plains-fine.md`, `T5-why-1337-3.md`, `T1-provinces.md`,
`E1-report.md`) and `RESUME.md` indexes the decisions by section. Earth's relief on both
meshes is `artifacts/research-notes/hypsometry/earth-225000.npz` and `earth-3600000.npz`
(ETOPO 2022 60″, see the [hypsometry report](2026-11-12-hypsometry.md)). Scripts that touch
the generator run on a frozen `git archive` of the commit named in their report, with
`PYTHONPATH` on its `src` as a `C:/` path. Every run goes through `tools/heavy.py`:

~~~text
P=.venv/Scripts/python.exe; S=artifacts/research-notes/geography-2026-12-10
$P tools/heavy.py -- $P $S/e1_earth_land.py earth 3600000   # Earth on the mesh     0.6 min, 3.5 GiB
sh $S/run_225k.sh; sh $S/run_36m.sh            # E1 grounds: 12.8 min, 1.2 GiB each at 225k;
                                               # 8.5 min, 6.0 GiB each at 3.6M
$P tools/heavy.py -- $P $S/quiz/v1_patches.py select   # then render; then build_quiz.py
$P tools/heavy.py -- $P $S/t2_measure.py NAME  # grain, thin ground  25-55 s, 2.9-3.3 GiB
$P $S/t2_analyse.py                            # t2-tables.md, seconds
$P tools/heavy.py -- $P $S/t3_surface.py NAME  # strips, angles      15-37 s, 2.6-2.9 GiB
$P tools/heavy.py -- $P $S/t3_synth.py         # synthetic fields    70 s, 4.2 GiB
$P tools/heavy.py -- $P $S/t3_forcing.py e1 20261006 1   # strips by term  75 s, 4.3 GiB
$P $S/t3_analyse.py                            # t3-tables.md
$P tools/heavy.py -- $P $S/t4_screen.py l2b225|proxy     # 225k strips, proxy  3-40 s
$P tools/heavy.py -- $P $S/t4_veins.py NAME    # vein measures       30-50 s, 3.6 GiB
$P tools/heavy.py -- $P $S/t4_plains.py run|forcing|analyse 3600000 20261006 1
                                               # plain grading       8.5 min, 5.9 GiB; then 1.3 + 1.2 min
$P $S/t4b_table.py                             # T4b's tables
$P tools/heavy.py -- $P $S/t5_screen.py run 14 # highland lottery, 28 seeds  3.9 min, 0.9 GiB
$P tools/heavy.py -- $P $S/g2b_earth.py batch 3600000   # v69 on Earth's land  ~18 min, 6.4 GiB
$P $S/g2b_earth.py analyse                     # g2b-tables.md
$P tools/heavy.py -- $P $S/g2c_screen.py OUT.jsonl       # the side rule, 1 min
~~~

The v69 builds of the drawn world and their commands are in ADR-0191's "How to regather the
data". NAME is one of `earth`, `v68`, `v68-s1337`, `e1-20261006-1`, `e1-1337-3`,
`t1-20261006-1`, `t1-1337-3`. The outside models' prompts and a wrapper to ask them again are
in `consultation/` (`c3-prompt.md`, `run_consult.sh`).
