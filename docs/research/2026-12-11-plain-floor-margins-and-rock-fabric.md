# After relief v69: the plain-grading floor, the margins and a rock fabric

2026-12-11. Question: after relief v69 (the collision highlands,
[ADR-0191](../adr/0191-collision-highlands-rise-behind-long-collisions.md)), the
[previous report](2026-12-11-eye-tells-strips-grain-and-highlands.md#planned-order-of-work)
planned three steps for the tells of the owner's blind quiz: a floor in the plain grading,
the thin high strips by "height needs width", and a rock fabric for the missing grain. Which
floor, which change to the strips and which fabric pass on Earth's own land, and what follows?
This report gathers the geography track's research of the afternoon of 2026-12-11: five
packages (T6 to T10) and one consultation of two outside models (C4). No product change was
made; HEAD stays relief v69.

The notes, tables and scripts lie in the ignored folder
`artifacts/research-notes/geography-2026-12-10/` (file names below are there; they are not in
Git). The measures (R1 to R11, thin high ground "L2b", grain, texture length, fine share) and
the grounds (E1: the generator run with Earth's land as its input on Earth's own mesh, named by
forcing seed and realisation, 20261006+1 and 1337+3; the drawn world: the owner's Aethelara at
3.2M nodes) are defined in the previous report's [Terms](2026-12-11-eye-tells-strips-grain-and-highlands.md#terms).
Every generated figure stands beside Earth's. "Measured" means read from a run's table;
"inferred" marks a reading that no run isolates. Generated relief is plausible, never real.

## Summary of deductions and decisions

1. **A floor of 300 km² on the drainage area in the plain grading passes on both Earth
   grounds at 3.6M**, the only one of seven floors that does: the platform's texture length
   goes from 2.21 to 3.28 and from 2.14 to 3.22 mesh edges (Earth 3.34 and 3.41). The cause is
   the mesh: node areas run from about 2 to 386 km², a third of graded nodes drain only
   themselves, and their head grade copied their own cell's size. **Decided as the next product
   change, relief v70; not yet made.**
2. **Two scoring conventions give different verdicts near a band's edge.** The v69 gate
   counts no land under the generator's own ice; Earth's convention counts it, and there ground
   20261006+1 has slope p90 (R5) over its ceiling. Verdicts within a point of a floor (R11, R3a)
   can turn with the convention.
3. **The consultation (C4) proposed one static law:** width from the collision budget, height
   allowed by width, with the floored closing rate kept only for a low rough range. A claims
   check found the main proposals feasible and corrected six points (Gemini 38 of 52 claims
   right, 3 wrong; GPT 22 of 24, none wrong).
4. **Margin crests are now the main source of the strips** (49 to 80 % of the thin length);
   collision highlands make 8 to 39 %, almost all at low or mid budget. On Earth every high
   region above 1.5 km and at least 1,500 km long is at least 242 km wide; v69's narrowest long
   ones are 48 to 78 km.
5. **No margin change passes alone.** Lowering the crest to 0.55 removes 94 and 75 % of the
   margins' strips but loses range continuity (R11) and land above 1.5 and 2 km on ground
   1337+3: the margins are the most continuous rough ground of the generated relief and a large
   share of its high land. Lowering sinks strips; it does not widen them.
6. **The plate model has no subduction margins:** no ground of 32 has a run of 2,000 km where
   the land meets an oceanic convergent boundary. By the land plate's seaward motion long
   candidate stretches are plentiful, and one cordillera 350 km wide could give back 68 to 88 %
   of the high land the lowered margins lose.
7. **A scalar rock fabric fails by about tenfold** on R11's hit share and the grain, and does
   not rescue the lowered margins. The relief does not take the rock's pattern.

**Decided:** relief v70 (the floor), waiting on the owner's word to start. No margin change and
no fabric change on their own. The strips package becomes a two-class margin (a low rough coast
range and at most one broad cordillera chosen by plate motion), then the highland-and-belt step,
then one product package that supersedes decisions 4 and 5 of
[ADR-0190](../adr/0190-margin-ranges-stand-as-one-crest-and-belts-hold-their-height.md).
The order of the open work is at the end.

## 1. The plain-grading floor (T6)

`T6-plain-grading-floor.md`. Earth's land at 3.6M nodes with relief v69, both grounds, each
surface kept before and after the plain grading; a floor was tested by moving the saved final
surface by the change of the grading's output (the method of T4b), not by rebuilding the
ground. Pass rule fixed before the runs (`BRIEF-T6.md`): on both grounds the platform cells'
median texture length within 0.25 edges of Earth's on the same cells, their fine share within
0.03, the flat share of all land inside its band and no farther from Earth than the product's,
no other land class moved by more than 0.05 edges; the smallest floor that passes.

| Floor | Platform texture length, 20261006+1 / 1337+3 (Earth 3.344 / 3.405) | Platform fine share (Earth 0.192) | Verdict |
|---|---|---|---|
| none (product) | 2.206 / 2.143 | 0.293 / 0.296 | fails |
| 100 to 200 km² | 2.33 to 2.84 / 2.27 to 2.80 | | 0.6 to 1.0 edges short |
| 250 km² | 3.096 / 3.013 | 0.209 / 0.212 | fails on 1337+3 (0.39 short) |
| **300 km²** | **3.283 / 3.222** | **0.197 / 0.200** | **passes on both** |
| 400 km² | 3.703 / 3.630 | 0.178 / 0.179 | overshoots on 20261006+1; moves the shield 0.057 on 1337+3 |

- Other land classes move by 0.043 edges at most under 300 km². The texture length rises by
  about 0.5 edges per 100 km² of floor from 100 to 300 km² (measured).
- **Cause (measured):** on Earth's 3.6M mesh one node covers 2.3 to 386 km² (median 140), on
  the drawn world's 3.2M meshes 1.4 to 386 km². 32.9 and 32.7 % of graded nodes drain under
  150 km², that is only themselves, so their head grade, `PLAIN_HEAD_SLOPE` x (area /
  150 km²)^-0.6, follows the size of their own cell: a 50 km² cell falls at 2.1e-3, a 250 km²
  cell at 8.3e-4. The grade copied the mesh's cell-size noise into the plains. A floor of
  300 km², about twice the median cell, removes the copy.
- **Which part writes it** (ground 20261006+1): halving the head slope gives 2.77 (the texture
  is shallower but kept); an area exponent of 0.3 below 400 km² gives 2.94 and of 0 there (the
  400 km² floor) 3.70, so the steepness contrast among the smallest drainage areas writes the
  texture; the `PLAIN_SPREAD` noise turned off gives 2.12, so it does not write it (it holds the
  flat share).
- **What else moves:** graded land falls by 8.3 and 8.2 m on average (p95 29.1 and 28.5 m).
  Of the river mouths draining at least 10,000 km², 96.8 and 96.2 % stay at the same node; 32
  and 30 find their nearest partner of like area more than 25 km away, which are captures, not
  shifted mouths. The grain rises from 0.229 to 0.242 and 0.228 to 0.241 on all cells (Earth
  0.326 on these cells) and from 0.235 to 0.297 and 0.225 to 0.280 on platform cells (Earth
  0.316 and 0.317): the floor gives the platform most of Earth's grain back, the whole land
  stays far short. The gates are in section 2.
- **The quiz's 1,500 km tells lie mostly off the graded plains.** Graded plain covers 0.6,
  0.8, 1.7, 9.9, 55.6 and 57.8 % of the land of the six generated patches. The four upland and
  mountain patches stand on swell and shield, whose eroded texture length is 2.95 to 2.98 edges
  against Earth's 3.37 to 3.44. So the floor can change two patches; the tell in the other four
  is erosion's own short texture.
- **Not measured:** rebuilt grounds (volcanoes, ice, lakes and the sea floor were not redone)
  and the drawn world, whose mesh has the same cell-size spread, so the same floor should act
  alike (inferred). Both are in the product change's gate.

**Decision.** `plain_grade` in `terrain/pipeline/planet_forcing.py` takes the drainage area no
smaller than 300 km² in its head grade: relief v70, briefed in `BRIEF-G4a.md`. Its gate: the
plain's pins in `tests/test_planet.py` (the report finds their asserts hold, with margins of 1.8
or more), the river, regional and drawn-lake test files with slow tests, and on both v70 builds
of the drawn world flat land (R4), rough land (R7), the coastal belt (R10), the platform's
texture and the grain, and the two lowland quiz patches.

## 2. Two scoring conventions

The scorecard's gates leave out land under ice. On Earth's land the generator grows its own
ice where Earth has none (Fennoscandia, round Hudson Bay), so there are two ways to score a
generated ground: **Earth's convention** scores Earth's ice-free land as it is, ice domes of
the generator included; **the planet's own ice convention** also leaves out the land under the
generator's own ice. The v69 gate (ADR-0191) and the pass rules of T8 and T9 use the planet's
own convention; T6's gate table (`t6_table.py gates`) used Earth's. Both are in
`t6-effects-3600000-*-300.json`.

| Ground 20261006+1 | Earth's convention, product / 300 km² | Own-ice convention, product / 300 km² | Band |
|---|---|---|---|
| R4 flat land, % | 21.92 (out) / 24.08 | 24.29 / 26.70 | 22.28 to 30.61 |
| R5 slope p90 | 0.0299 (out) / 0.0299 (out) | 0.0273 (T8's control) | to 0.0274 |
| R7 rough land, % | 44.281 / 44.331 (out) | 41.11 / 41.15 | to 44.28 |
| R10 coastal belt, % | 16.53 (out) / 18.53 (out) | 17.43 / 19.50 (out) | from 19.56 |

On ground 1337+3, own-ice convention: R4 25.03 to 27.42, R10 15.71 to 17.10, R7 40.12 to 40.13.
In the gate's convention **the floor changes no gate's side.** In Earth's convention, R5 is
over its ceiling on 20261006+1 with or without the floor, and R7 stands on its ceiling (the
floor adds 0.05 points and puts it just outside).

- **To record:** steep slopes on Earth's land under the generator's own ice put R5 over its
  ceiling when that land is counted. This belongs to the ice item of ADR-0191's open points
  (highlands and steep ground under the generator's ice count in no gate).
- The verdicts of T8 and T9 sit within a point of R11's floor on 1337+3 and turn with the
  convention: in Earth's convention the margin crest at 0.75 (M3a) would keep R11 (42.78) and
  R3a (6.54), and the crest at 0.55 (M3b) would lose R11 (41.75); fabric with M3b gives R11
  42.21 and R3a 6.15 there.
- T6's own-ice rows agree with the v69 gate's rows to 1 to 4 % (R2 19.29 against 18.9, R9
  7.18 against 6.88 on 20261006+1): the two were scored by different scripts; the difference
  was not chased.

## 3. The consultation on "height needs width" (C4)

`consultation/C4-digest.md`; answers `consultation/answers/c4-neon.md` (Gemini 4 Neon) and
`c4-terra.md` (GPT-5.6 Terra); the claims check `consultation/c4-claims-check.md`. The cited
literature was not checked.

**What both said:**
- One static law from the shortening budget (closing rate times age): width from the budget,
  the height a system may hold from its width. The floored closing rate (25 % of plate speed)
  stays only for a low rough envelope, which is what R11 counts; height uses the unfloored,
  smoothed rate.
- No emergent widening rule now: in v69 erosion balances the lift under the target (cores at
  1.9 to 3.2 km), so "widen once the crest reaches its cap" would never fire, and a rule that
  reads heights during erosion depends on the mesh.
- Fix the low-budget collision highlands first (a ramp on the budget, 350 to 900 km by one,
  400 to 800 km by the other, with weight-averaged targets); put margin crests on range rock; at
  most one Andes-class margin, chosen by a score and allowed to be absent; count the remaining
  strips by source before any build; add the thin length at 1.0 km and a measure by prominence.

**One model only:** Gemini named the low-budget highlands as ribbons (N1), belt rock that
follows belt uplift so a lowered belt hardens (N2), the margin crest rescaled to the old band's
volume (N3), trunk valleys too steep for R6 (slope falling as A^-0.55 against Earth's A^-0.75),
and gentle plateau interiors on Earth. GPT said `margin_leading` measures the land plate's
seaward motion, not subduction, proposed a height cap of 1.35 km + 3.25 km x smoothstep(width,
200, 650 km), advised against paying high ground back through swells, and to stop near a thin
length of 900 with a remade quiz rather than tune to Earth's 476.

**What the claims check corrected** (Gemini 52 claims: 38 right, 11 partly, 3 wrong; GPT 24
claims: 22 right, 2 partly, 0 wrong):
- A lift scaled by the target cannot be separated from the target inside `held_lift`, which
  sets the target as height x clip(lift / `HIGHLAND_LIFT`, 0, 1). It needs a field of its own
  through `evolve` and `settled_forcing`, plus the authored-region scaling and `uplift_keep`;
  Gemini's "no change to `evolve`" was wrong, and the previous report had set the remedy aside.
- A belt's support cannot simply come from `collision_highlands`: only boundaries with land on
  both sides and about 1,000 km of length form stretches, so short and one-sided belts would get
  none. The budget has to be computed where belts are built.
- GPT's belt cap carried "as the highland's" is right but needs the same plumbing (authored
  scaling, `uplift_keep`, the drawn-range step, `settled_forcing`).
- Gemini's noise frequency 5.5 "matching" the margin band and the trenches: both use 6.0.
- "Six to eight long margins on Aethelara and Earth" are the two drawn seeds (8 and 6), none
  Andes-class.
- "Every low-target highland erodes into a ribbon": two of the four such cores on the main seed
  were named (T7 then measured it).

**Rulings taken into T7 and T8:** the census first; a fixed gain in place of the volume
rescaling in any margin trial; the margin crest first on the band's rock weight, full range
rock as the second variant; the one Andes-class margin last and only after counting candidates;
the pivot rule from Gemini's R6 point, "if R11 cannot hold while the strips fall, rock fabric
goes first".

## 4. What the remaining strips are (T7)

`T7-strip-census.md`, tables `t7-tables.md`; forcing and census on the drawn world's v69 builds
(3.2M), Earth's land with v69 (3.6M) and 28 forcing seeds on Earth's 225k land (forcing only).
Thin high ground (L2b: km of regions above 1.5 km, length over width above 15, per 10 M km² of
land) by the forcing term with the largest summed uplift:

| Source | drawn v69 | drawn v69-s1337 | E1 20261006+1 | E1 1337+3 |
|---|---:|---:|---:|---:|
| margin ranges | 988 (49 %) | 1,216 (55 %) | 1,187 (57 %) | 1,725 (80 %) |
| collision highlands (budget < 400 / 400 to 900 / > 900 km) | 306 / 331 / 60 | 864 / 0 / 0 | 279 / 216 / 0 | 164 / 0 / 0 |
| active belts outside a highland | 68 | 53 | 242 | 210 |
| rift flanks | 153 | 93 | 101 | 0 |
| minor belts and the rest | 93 | 0 | 59 | 58 |
| **total** (Earth 476) | **1,999** | **2,226** | **2,084** | **2,158** |

- **The low-budget highlands are ribbons (N1, measured):** five on the drawn world, 2,579 to
  3,373 km long and 130 to 209 km wide, from budgets of 93 to 597 km on the 250 km minimum width.
  But at the same places v68 (no highlands) already had belt strips 44 to 93 km wide: fading the
  highland alone brings those back, so the belt under a small budget must be held low as well.
- **Cost of fading:** over 28 seeds the low class (budget under 400 km) holds 4 % of all core
  area, low and mid together 16.5 %; on the drawn main seed the mid class is 1.76 of 3.90 M km²,
  so a full fade to 900 km would take its core from 3.83 to 1.72 % of land.
- **Low budgets are modest rates and short ages, not strike-slip:** only 2 of 258 stretches on
  28 seeds qualify through the floored rate alone. Review finding 4 of v69 (a stretch with
  almost no closing gets a full highland) is rare, and its cure is the ramp on the budget, not
  the unfloored rate.
- **Earth's width rule in numbers:** above 1.5 km every region at least 1,500 km long is at
  least 242 km wide (the Sierra Madre and Mexican Plateau 242 km, the Andes 247, the Zagros 258);
  above 2 km the narrowest is the Andes at 217 km. v69's narrowest long regions are 48 to 78 km.
  **Earth's plateau interiors are gentle:** 32.5 % of their area lies under 1 km of 50 km relief
  (median relief 1.2 km), against 0.0 to 3.1 % in v69's mature cores (2.0 to 2.4 km).
- **N2 and N3 hold (forcing only):** belt rock is 0.578 range rock on belt axes on every
  surface, so halving the belts lowers the proxy height by only 16 to 17 % (up to 23 % on weak
  belts). The margin crest is rescaled to the old band's land integral (factors 1.19 to 1.35 on
  the four surfaces, 0.86 to 1.25 over 28 seeds), so zeroing half the crests doubles the rest;
  49 to 57 % of the crest's uplift stands on rock with an `active` weight under 0.3.

**Measures that failed:**
- **Prominence strips** (ridges standing 500 m above the land smoothed over 250 km, length over
  width above 15) are stable on Earth (1,655 to 1,770 at 200 to 300 km) but split only 9 or 10 of
  the 12 large quiz patches (rule: 11). Kept as a reported figure. L2b itself splits 10 at the
  medians' midpoint and 11 with its best threshold. The rails at 1.0 km persist: 825 on Earth
  against 1,713 to 2,571 on v69.
- **The refitted forcing proxy** (fitted to the areas above 1.0, 1.5 and 2.0 km, with a highland
  term) gets the area above 1.5 km right but not where the strips are: recall 0.15 to 0.62,
  precision 0.0 to 0.91 on the drawn builds. On v69 it is neither a score nor a pre-screen.

**Decisions.** The strips work starts with the margins, the largest source. The highland rule
and the belt rule go together as the second step: a ramp on the budget from about 400 km, a
minimum width so a core above 1.5 km is at least 250 km wide, and the belt under a small budget
held low and rough with its rock taken from its shape. The panel is L2b at 1.5 km and the thin
length at 1.0 km; prominence is reported. Gentle interiors of highlands are a package of their
own after the strips (candidates: basins inside mature cores that drain inward and fill, less
incision in the core); it is the likely cure for R5 and R7 near their ceilings.

## 5. Margin crests lowered or re-rocked (T8)

`T8-margin-trials.md`, tables `t8-tables.md`, records `t8-measure-*.json` and `t8-r11-*.json`.
Trials in scratch copies of v69 (`t8_variant.py`) on both Earth grounds at 3.6M. Variants: M1,
a fixed gain of 1.0 in place of the rescaling; M2a and M2b, the crest also on half or full range
rock; M3a and M3b, M2b with the crest's gain at 0.75 and 0.55. Pass rule (`BRIEF-T8.md`): on
both grounds the margins' L2b at least halved, the thin length at 1.0 km not higher, no gate
lost that v69 passes (own-ice convention).

**900k reads neither strips nor gates:** L2b falls 45 and 50 % against 3.6M, and the gates move
(R4 32.7 against 24.3, R5 0.018 against 0.027 on 20261006+1). Strip trials decide at 3.6M (about 8 minutes and 6 GiB a ground).

| Variant | Margins' L2b, 20261006+1 | Margins' L2b, 1337+3 | Gates lost |
|---|---|---|---|
| M1, gain 1.0 | not run | 1,725 to 1,483 | none; fails the halving |
| M2b, full range rock | 1,187 to 766 | 1,725 to 934 | R3a and R11 on 1337+3 |
| M3a, gain 0.75 | not run | 1,725 to 547 | R3a, R3b, R11 on 1337+3 |
| **M3b, gain 0.55** | **1,187 to 70 (-94 %)** | **1,725 to 429 (-75 %)** | none on 20261006+1 (R11 42.32); on 1337+3 R11 39.09 (floor 42.04), R3a 4.73 (5.95), R3b 2.72 (2.83) |

M2a was not run at 3.6M: it carries half of M2b's rock change, and M2b already fell short of the
halving on both grounds (inferred). **No variant passes.**

- **Why: the margins are the most continuous rough ground of the relief and a large part of its
  high land.** R11 on 1337+3 split by the crest's footprint: the margins score 10.29 points at a
  hit share of 50.8 % (Earth in the same zone 48.4 %), the rest 32.66 points at 40.9 % (Earth
  elsewhere 51.0 %). Of the 3.86 points M3b loses, 3.15 are the margins. Land above 1.5 km falls
  from 9.38 to 7.74 % and from 6.91 to 4.94 % under M3b (Earth 9.7 %).
- **Lowering sinks strips, it does not widen them:** margin strips keep a median width of 28 to
  58 km through every variant; a strip ends when its crest drops under 1.5 km. Total L2b under M3b
  is 1,330 and 1,132; 522 of the first is a broad chain (Iran to Central Asia, 413 km wide) that
  the elongation cut counts as thin once the crest no longer joins it.
- **The leading coast** with a crest above 1.5 km: 47 % in v69, 13 and 15 % under M3b, Earth 7.5
  and 12 % on the same coast samples. The first crest moves inland, away from Earth's (225 to 288
  and 312 km). The margins stay rough: 95.7 to 98.0 % of the crest axis keeps at least 500 m of
  relief under M3b.
- The thin length at 1.0 km never rose. The drawn world's forcing answers as Earth's land does
  (crest-axis uplift over erodibility x 0.25 under M3b on both seeds).
- "Leading" is the land plate's seaward motion: the control's margin strips include Hudson Bay,
  the Sea of Okhotsk and a ring round Western Australia's passive coast (458 of 1,725 on 1337+3).

**Decisions.** No margin change as a product step of its own. M3b (gain 0.55 in place of the
rescaling, the crest in the rock's `active` term) is kept as the low end of the margin rule; it
reverses decisions 4 and 5 of ADR-0190, so it needs a superseding ADR when made. The pivot rule
fired: rock fabric was tried next (section 7). The high land the margins lose is to be paid back
with width at the margin: at most one broad cordillera on the leading stretch with the best
score, counted first (section 6).

## 6. Where a broad cordillera could stand (T10)

`T10-margin-census.md`, tables `t10-tables.md`, records `t10-screen.jsonl` (28 plate draws on
Earth's 225k land), `t10-ground-*.json` (two Earth grounds at 3.6M, two drawn seeds at 3.2M) and
`t10-earth.json`. Forcing only.

- **No subduction margins.** With "an oceanic convergent boundary of the land plate within
  250 km seaward" no ground of 32 has a run of 2,000 km; the longest run per ground is 450 / 662 /
  1,063 km (p10 / 50 / 90, at most 1,441 km). 6.6 % of leading-coast nodes pass, and the median
  long stretch lies 1,502 km from such a boundary. The cause is the model's design, checked in
  the code: `_plates` draws plates without regard to the land, and an active margin is defined as
  a coast whose plate drives the land seaward. A boundary test cannot select margins.
- **By motion, candidates are plentiful.** Best leading stretch per ground 2,971 / 3,940 /
  5,564 km (p10 / 50 / 90), 4,138 and 4,238 km on the drawn seeds; stretches of at least 3,000 km
  are missing on 4 of 28 grounds, of 4,000 km on 15. Without a boundary condition the best
  stretches are mostly passive coasts of Earth's land (Western Australia, the Siberian Arctic,
  Guiana to Brazil); 5 of 28 lie on Earth's active margins.
- **What a cordillera holds.** A body 250 / 350 / 450 km wide from 60 km inland on the best
  stretch is 0.69 / 0.96 / 1.21 % of scored land (median of 28); at 350 km 1.14 and 1.71 % on the
  Earth grounds, 1.32 and 0.79 % on the drawn seeds. M3b removes 1.67 and 1.95 points of land
  above 1.5 km, so a 350 km body wholly above 1.5 km gives back 68 and 88 % of it; the real Andes
  fill 80 % of such a body. Room behind the coast does not limit it (median 2,955 km), and no long
  stretch has a collision highland nearby: a cordillera would be a high region of its own.
- **Earth:** land above 1.5 km is 9.48 % of scored land; the Andes hold 11.5 % of it and the
  North American cordillera 18.7 %; above 2 km 16.0 and 12.4 % of 5.67 %. Earth's trench coasts
  have one Andes-class margin; the others are mostly low.
- **The coast share cannot reach Earth's with M3b plus a cordillera** (arithmetic): M3b alone
  leaves 13.1 and 15.0 % of the leading coast above 1.5 km (Earth 7.5 to 12 %), a cordillera adds
  5 to 10 points. The gate marks 31 % of the coast as leading.
- **Selectors:** length times mean seaward rate (km x mm/yr / 1,000) above 60 picks a stretch on
  every ground, above 300 on 8 of 28. Scores that need a boundary pick short runs or nothing.
- **Reuse (a reading of the code, not a trial):** the highland's weight and target output,
  `held_lift`, `_chain`, `gaussian_along`, the length ramp, tapers, width and height from a
  budget and the coast fade carry over. A cordillera needs its own stretch finding along the
  coast, distance behind the smoothed coast, a fade where room is short, a budget without a plate
  pair, the one-per-planet choice, and the margin crest giving way inside the body.

**Decisions.** The subduction test is dropped (the worker had preferred a boundary-tested score;
it finds nothing on the drawn world). The cordillera's selector is by motion, length times
seaward rate, with a threshold that makes it rare; its budget cannot use an age. Plates that know
the continents would change the tectonic model itself: not now, a question for the next
consultation. With a cordillera the default margin must stand lower than M3b, or Earth's coast
share is given up as an aim; so the low margin's roughness, not its height, is the thing to keep.

## 7. A rock fabric (T9)

`T9-rock-fabric.md`, tables `t9-tables.md`, records `t9-grain-*.json`, `t9-measure-*.json`,
`t9-diag-f2-1337-3.json`, sheet `t9-sheet.png`. A scalar erodibility fabric (bands 60 to 150 km
along a strike field from the belts and a province potential, replacing part of the isotropic
lithology's variance) in scratch copies of v69 (`t9_variant.py`). Pass rule (`BRIEF-T9.md`): on
both grounds R11's hit share outside the margins' footprint up at least 4 points and the grain up
at least 0.03, no gate lost, L2b and the thin length at 1.0 km up at most 5 %; the pair with M3b
keeps R11 at 42.04 or above. Four 3.6M grounds were run.

| Variant | Ground | Hit share outside margins (change) | Grain (change) | Angle to the regional slope |
|---|---|---|---|---|
| Earth | | 52.1 / 51.0 % | 0.327 | 49.0° |
| F2, bands at +/- 30 % | 20261006+1 | 44.5 % (+0.1) | 0.223 (+0.003) | 36.9 to 37.5° |
| F2 | 1337+3 | 41.1 % (+0.1) | 0.222 (+0.004) | 38.4 to 38.9° |
| F3, twice F2's log contrast | 1337+3 only | 41.8 % (+0.9) | 0.236 (+0.017) | 38.4 to 40.5° |

- **It fails by about tenfold.** F1 (stronger bands on belts only) moved nothing at 900k. No
  gate was lost and R6 does not rise (0.0354, 0.0353, 0.0348; floor 0.0397). The response grows
  with the square of the contrast; reaching +0.03 of grain would take a log spread near 0.49,
  five times the whole isotropic lithology's variance (an extrapolation, not a run).
- **With M3b the fabric pays back 0.5 of the 3.9 points of R11** (39.09 to 39.59 on 1337+3,
  floor 42.04). The pair fails.
- **The relief does not take the rock's pattern** (measured on F2, 1337+3): the bands' own
  coherence is 0.746, the height change's 0.247; the fabric explains 0.5 % of the variance of the
  100 km relief residual (correlation of the height change with weak rock 0.23). Heights move by
  about 100 m, not along the bands. The worker's reading, not tested: steepest descent lays the
  valleys down the regional slope, and a scalar erodibility changes how steep a channel is, not
  where it runs; turning channels needs capture, so contrasts of several times; and a quarter of
  the land is graded flat, where erodibility does nothing.
- The fabric also breaks the margins' continuity (hit share inside their footprint 50.8 to 48.5
  to 46.1 % on 1337+3).
- 900k screens the hit share (within 1.6 points of 3.6M) but not the grain (+0.114 and +0.125).
- **Not run:** weak lineaments (`f2l`, prepared in `t9_variant.py`; its run waited an hour for
  memory and gave up), F3 and the pair on 20261006+1.

**Decisions.** No fabric change: scalar banding of erodibility at these contrasts is a failed
method for the grain and for R11. The pivot rule's premise is gone; the strips package cannot
wait on a fabric. What is left for the grain: structure in the uplift (parallel ridges and troughs
made by the forcing, as the belts' en-echelon ranges are) or contrasts of several times on narrow
lineaments, and a check of the measure with valleys under 50 km removed; these go to the next
consultation. R11 on 1337+3 must be held by the shape of the low margin and of the belts
(continuous, low, rough) and the high land by width. That ground is 0.9 points above the floor in
v69, so the package may need the owner's ruling on that one gate on that one ground.

## What failed

- Floors of 100 to 250 km² and of 400 km² and more in the plain grading (short or overshooting;
  section 1).
- Every margin change alone: a fixed gain, the crest on range rock, the crest lowered to 0.75 or
  0.55 ([register T49](terrain-method-decisions.md#t49---lower-or-re-rock-the-margin-crest-alone)).
- A scalar rock fabric at +/- 30 % and at twice that log contrast, alone and with M3b
  ([register T50](terrain-method-decisions.md#t50---a-scalar-rock-fabric-for-the-grain-and-range-continuity)).
- A subduction test to select margins: the plate model has none
  ([register T51](terrain-method-decisions.md#t51---select-margins-by-a-subduction-test)).
- A 900k mesh as a trial mesh for strips and gates
  ([register T52](terrain-method-decisions.md#t52---a-900k-mesh-as-a-trial-mesh-for-strips-and-gates)).
- Prominence strips as a companion measure, and the refitted forcing proxy as a score or
  pre-screen ([register T53](terrain-method-decisions.md#t53---prominence-strips-and-the-refitted-forcing-proxy)).

## What is decided

- **Relief v70:** the plain-grading floor of 300 km² (`BRIEF-G4a.md`). It waits on the owner's
  word to start a worker session.
- No margin change and no fabric change as product steps of their own. M3b is the low end of the
  margin rule, to be made inside the strips package with a superseding ADR for decisions 4 and 5
  of ADR-0190.
- The strips package: a two-class margin (a low rough coast range and at most one broad
  cordillera of 250 to 450 km on the best stretch by length times seaward rate, allowed to be
  absent), then the highland-and-belt step (a ramp on the budget from about 400 km, a wider
  minimum, the belt under a small budget low and rough), then one product package with its ADR.
- The measure panel for strips: L2b at 1.5 km and the thin length at 1.0 km, scored at 3.6M;
  prominence strips reported.
- Gentle interiors of highlands are a package of their own after the strips.

## What is open, in order

1. **C5, one consultation** of both models on the margin and grain system with T8, T9 and T10 in
   hand: a low coast range that keeps continuous rough ground without height; the one broad
   cordillera chosen by plate motion; whether plates should know the continents; where the grain
   can come from now that a scalar fabric failed; whether R11's floor on one ground should bind.
2. **T11, a trial of the two-class margin** in scratch copies at 3.6M: the low range (M3b or
   lower, wider, more ridges) and one cordillera on the best stretch; T8's pass rule plus land
   above 1.5 and 2 km back in band on 1337+3.
3. **The highland-and-belt step**, then the strips' **product package** with its ADR.
4. Later packages as before: gentle interiors of highlands, the swell's fall on the fine mesh,
   sediment's reach on the sea floor, ice over highlands, and the quiz remade from new builds as
   the acceptance test by eye.

## Open with the owner

- Whether to start relief v70 (the plain-grading floor).
- Whether the generator places Andes- or Tibet-class provinces by default. The track proceeds
  with: seeded, at most one broad cordillera, may be absent.
- Whether R11's floor binds on ground 1337+3 alone, if the strips package cannot hold it there.
- Inherited: the drawn lake level against inflow, and which gates apply to the drawn world.

## How to regather the data

Everything is in ignored `artifacts/research-notes/geography-2026-12-10/`; each package report
there ends with its exact commands and its memory and time per run, and `RESUME.md` holds the
decisions by section. Scripts that touch the generator run on a frozen `git archive` of the
commit named in their report (relief v69), with `PYTHONPATH` on its `src` as a `C:/` path;
`t8_variant.py` and `t9_variant.py` patch a scratch copy into each variant. Every run goes
through `tools/heavy.py`:

~~~text
P=.venv/Scripts/python.exe; S=artifacts/research-notes/geography-2026-12-10
$P tools/heavy.py --timeout 20 --memory 8 -- $P $S/t6_plains.py run 20261006 1   # 8.4 min, 5.9 GiB
$P tools/heavy.py -- $P $S/t6_plains.py forcing|analyse|effects 20261006 1 [300] # 1-2 min each
$P tools/heavy.py -- $P $S/t6_quiz.py v68|v68-s1337                              # 0.9 min, 3.9 GiB
$P $S/t6_table.py; $P $S/t6_table.py gates                                       # T6's tables
$P tools/heavy.py -- $P $S/t7_forcing.py screen $S/t7-screen.jsonl               # 2.5 min, 1.5 GiB
sh $S/t7_queue.sh; $P tools/heavy.py -- $P $S/t7_proxy.py; $P $S/t7_analyse.py   # census, proxy
$P $S/t8_variant.py <scratch>/repo-t8-V V                                        # V: ctl m1 m2a m2b m3a m3b
sh $S/t8_queue.sh all:m3b:3600000:1337:3 ...                                     # 10 min, < 6 GiB each
$P tools/heavy.py -- $P $S/t8_r11.py 1337 3 ctl m1 m2b m3a m3b; $P $S/t8_analyse.py
$P tools/heavy.py -- $P $S/t10_census.py screen | ground NAME | earth            # 1-2 min, < 4.4 GiB
$P $S/t10_analyse.py
$P $S/t9_variant.py <scratch>/repo-t9-V V                                        # V: ctl f1 f2 f3 f2m3b f2l
sh $S/t9_queue.sh all:f2:3600000:1337:3 ...                                      # 11 min, 6.0 GiB each
$P tools/heavy.py -- $P $S/t9_diag.py f2 1337 3; $P $S/t9_analyse.py
cd $S/consultation                                                               # then:
bash run_consult.sh agy c4-neon gemini-4-neon-xhigh c4-prompt-agy.md
CODEX_MODEL=gpt-5.6-terra bash run_consult.sh codex c4-terra xhigh c4-prompt.md
~~~

Earth's relief on Earth's 3.6M mesh is `artifacts/research-notes/hypsometry/earth-3600000.npz`
(ETOPO 2022, see the [hypsometry report](2026-11-12-hypsometry.md)); the E1 grounds' saved
surfaces are T6's `t6-plains-3600000-*.npz`, and T8's and T9's controls are their `ctl` runs.
