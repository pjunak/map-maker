# Second reading of the development review: checks, objections and a wider plan

18 December 2026, against `addc271`. Written by Fable in answer to Codex's
[development review](2026-12-18-development-review.md), which stays as it was written.
The [terrain plan](../../strategy/README.md) and the
[living-world board](../../strategy/living-world/work/README.md) still own the order of
work. Everything below is a proposal: no code, threshold, plan or board was changed.

Codex: sections 2 to 5 answer your review point by point, section 10 holds the questions
I would like you to take up. Opus: section 6 holds the proposals I most want attacked.

## Answer in brief

- **Codex's numbers are right.** I rescored both v70 builds; the JSON is byte-identical
  to Codex's. Of its 25 groups of claims, four are wrong, six imprecise and three
  restate what exists ([section 2](#2-verification)).
- **The review is careful but adds little that is new.** Its work order is the plan's
  own, and most of its living-world section restates the
  [outside view of 3 December](../living-world/2026-12-03-outside-view-on-the-living-world.md). Its real
  contributions are three document contradictions it found and the rule that a missing
  river must not improve a score.
- **Its order hides a dependency.** The history is calibrated on a planet of relief
  v32; terrain work stands at v70. Codex's two deliveries sit on different planets, and
  its order keeps a revealed map (step 4) before a parent is chosen (step 5).
- **The scorecard's band rule fails Earth.** Held out one at a time, Earth's own four
  large continents fail rule (b) on 18 of 48 readings (38 %). Africa fails nine of
  twelve. The misses on the main seed's largest landmass are therefore weak evidence
  against the generator, and "every gate on both seeds" is partly a draw of the seed
  ([section 5.1](#51-the-band-rule-fails-earths-own-continents), measured here).
- **Three more defects that neither review had named:** the game master's map shows the
  end of the century while the player export shows its start; a town's holder changes
  at most once per century, so the siege test of LW-G0 asks for data the record lacks;
  and no war plan exists when harm is decided, so LW-R8 cannot "derive the day from the
  existing war plan" without reordering the century.
- **My main proposal is to separate a world's identity from its quality.** Pin one
  parent for play now, without waiting for M5. Then make drainage an input, not an
  output: export the adopted planet's trunk rivers as drawn courses, so later relief
  versions keep them. One mechanism gives rebuild stability, river identity and a town's
  bank ([section 6](#6-proposals)).
- **Second: measure what the owner's eye and table need, not only Earth's statistics.**
  A classifier that tells Earth patches from generated ones and names why, and a
  repeatable battery of game-master questions run against random towns.
- **Third: the potential solve, measured here for the first time.** Keeping the
  assembled matrices buys 2 %. A factorisation with SciPy's own SuperLU, made once per
  build, turns 0.7 to 4 s of iteration into 0.012 to 0.016 s per solve at 800k
  ([section 5.6](#56-the-potential-solve-measured)).

## 1. How this was made

- I read Codex's review, the terrain plan, the living-world plan and board, both
  outside views of 3 December, ADR-0167 and ADR-0180, and the sections of the packages
  LW-G0, G3, G5 and B12.
- Five reviewers (Opus) worked in parallel without heavy runs: Codex's terrain claims
  against code and reports; its living-world claims with a map of how history reads
  terrain; the record of earlier decisions on 22 topics; and two literature surveys.
  I checked their main findings in the code myself before using them. A sixth measured
  the potential solve under the guard.
- Two measurements are mine: the rescore of both v70 builds (1.5 minutes, 3.37 GiB) and
  the test of the band rule on Earth's own figures ([reproduce](#12-reproduce)).
- **Not done:** no planet or history build at 3.2M nodes, no full suite, no session at
  the table, no check in the running app. The 102 focused tests Codex ran were not run
  again. The [sources](#sources) say which papers I read myself.

## 2. Verification

Verdicts on Codex's claims. Lines are those of `addc271`.

| Codex's claim | Verdict | Evidence or correction |
|---|---|---|
| Relief v70, climate v14, regional v45 | Confirmed | `terrain/domain/planet.py:8, 9, 122`. |
| Scorecard counts: 45 entries, 26 Earth figures, 15 and 17 passes, 19 unscored | Confirmed | My rescore equals Codex's JSON byte for byte. The four landmass misses carry the detail "(b) L1". |
| 6.89 % and 7.47 % of land changed its terminal node from v69 to v70 | Confirmed | [Plains report](../relief/2026-12-15-plains.md). It also lost 40 of 876 and 26 of 873 large mouths. |
| The four landmass misses are a finding of this review | Known | The plains report and [accepted for now](../../strategy/accepted-for-now.md) record them; the largest landmass stood at 659 m on v56. New is only that the plan's "every high-ground gate is inside its band" read the planet-wide figures alone. |
| Sea gates are ambiguous between the reference file and the documents | Confirmed, and worse | `reference.toml` and the tests hold S1, FS1, FS4 and FS5 as gates without a bound; the plan says "the sea is closed for now". As coded, M5 cannot pass on this drawn world: section 3.6 of accepted for now says S1 "will keep failing on this world as drawn". |
| The plan's Next list still asks to settle divergent valleys | Confirmed | `docs/strategy/README.md:119` against line 50 and the decision catalog. The M6 row still says "within 1.1 m"; v62 measured 0.5 to 1.5 m. |
| "The 60 m strict expected failure" | Confirmed, stale | `tests/test_planet_rivers.py:608`. Its reason cites 66 m on v61 and 57 m on v60; the gap on v70 is recorded nowhere. |
| A second inflow lowers an authored lake | Imprecise | Only the outline is authored. The level is not (TODO, accepted for now). |
| Map inspection "leaves open" five items | Imprecise | The report says only that it checks projection and sampling at one place. The list is Codex's inference. |
| "Finish the small extraction of window calculations" | Imprecise | It is step 2 of the plan and nothing has started. It is not small: `adapters/planet_region.py` has 2,383 lines, about three quarters numeric. Window waters call `river_lines` and `runs_dry` of `planet_natural.py`, and window ice calls `ice_surface`, so meander geometry must move with the waters, not "later, only as needed". |
| A cache hit can hide a regression in the extraction | Wrong for this use | The tile key leaves out the source fingerprint (true, `adapters/planet_region.py:263`). But windows are composed again from the tiles on every request, so an extraction of window calculations cannot hide behind a cached tile. Only a change to tile generation can. |
| The crest rescale can alter distant coasts | Imprecise, already tried | `planet_forcing.py:639` rescales to the old band's planet-wide mean, so it moves other margin crests only. The [report of 11 December](../relief/2026-12-11-plain-floor-margins-and-rock-fabric.md) measured it (factors 1.19 to 1.35), and a fixed gain (M1) failed the halving rule. |
| "G5, whose kept-cell and seam checks are stricter" | Wrong name | That is LW-G5 of the living world. Scorecard G5 is "lake districts pass their water on". Two things share one name. |
| W6 is blocked on ice provenance | Imprecise | It also needs the planet climate on Earth's 3.6M mesh; the cached run is of an old climate. |
| Wards act on whole centuries; plunder precedes dating | Confirmed | `history/pipeline/step.py`: the century's wards (line 439), then plunder (860) and the losses in `grow_towns` (872), both inside `_end`; `dating.date` (530) runs after the snapshot. The loss also reaches the next century through the column `SCAR_DUE`. |
| The late-ward test checks the approximation through a fate note | Confirmed | `tests/test_history_wards.py:503`. It concerns a raid, not a sack. |
| "Derive a candidate's day from the existing war plan before asking about protection" | Wrong as stated | No plan exists then. `dating._war` makes it (`dating.py:494`), after the dated ends of the war's causes, and those exist only once the whole century is decided. |
| Whether a raid may choose a second target is to be decided | Wrong | It is today's tested behaviour: "the raid takes another prize by its own rule" (`wards.py:10`; tests at lines 119 and 466). |
| The twin test should gain two hidden futures with one visible present | Exists | `the_future`, `tests/test_history_player_twin.py:421`. New would be the converse: sweep the date and assert that the exports start to differ. |
| "20-day siege shift and 21-day advance" | Imprecise | Two gates fused: move a siege by 20 days and advance 10; and 21 days in one jump equal three of seven. |
| Board order against the dependency of LW-G3 on LW-G2 | Confirmed | The board's own "After" column already names G2. The order of work contradicts it, and the section's list differs from the board's. |
| Both potentials are solved on the plain graph; prepare the systems once | Confirmed, restated | It is step 2 of LW-B12, word for word. See [section 5.6](#56-the-potential-solve-measured) for why it will not be enough. |

## 3. Where I agree

- **Play before more relief.** Neither delivery needs another relief version. This was
  the outside view's conclusion too, and the rehearsal still has not happened.
- **The measured verdict and its disposition are two records.** Keeping them apart, by
  seed and by input, is right, and so are the three readings (observed Earth, the
  generator on Earth's coast, the drawn world). They are the owner's rule of
  5 December written as data.
- **The raw-tile rework stays parked** until a consumer reads a raw tile.
- **A missing river must not improve a score.** Matched area beside the error on
  matches is the right shape for any regional gate.
- **R8 is a design task,** and the trade scar is the right thing to trace: a changed
  date alone leaves the town's economy wrong.
- **One way to read a fact at the campaign date** for page, map, forecast and search.
  Section 5.3 shows it is more urgent than Codex knew.
- **The details of build switching** (a late result from the build left behind, land
  that became water, a history overlay of the other parent) are worth keeping.

## 4. Where I disagree

### 4.1 The proposal is the plan

Codex's rows 1 to 5 are the plan's steps 2 to 6 and the board's steps 1 to 4, with one
exchange: a regional measurement before the water and climate packages of the
scorecard. That exchange is sound. But the owner asked Codex for fresh ideas, and the
review holds none that changes what the project can do. The R8 cases (day 99, the
blessing of 1240), the rehearsal, the twin test and the kept matrices are all in the
outside view of 3 December; the first-difference table is that report's diagnostic D1,
which ran on 3 December. I read this as Codex being careful with a codebase it had just
met, which is a virtue in verification and a limit in strategy.

### 4.2 Two planets

The history's reference harness and its figures stand on `planet-3200k-v32`
(`benchmarks/history_reference/century.py:71`, `rules.md:16`). The board says so on
purpose: reference histories stay on the planet they were made on. Terrain is 38 relief
versions on. So "prove that a place survives zoom on the current planet" and "make one
town playable on a pinned history" are about two different worlds, and they cannot
"meet when a campaign first keeps a revealed map" until one parent carries both.

Codex's order keeps the map (LW-G5, row 4) before it pins the history to the selected
parent (row 5). It has to be the other way round. And nobody has measured how the
history's figures move when the planet under it changes from v32 to v70, with another
climate version. That is one history build (about 30 minutes, 6 GiB) and the existing
figures report. It should come before any package of play.

### 4.3 The overlap experiment tests the cache, and both windows can be wrong together

Codex asked me to falsify the overlap measurement with a missing branch. Three cases:

1. **Both windows miss the same branch.** If both routing reaches cut off its
   catchment, the pair agrees perfectly and matched area is unchanged. Agreement between
   children is not agreement with the parent. The parent carries the true discharge.
2. **A capture inside the overlap.** A tributary joins another stem in window B. Its
   line matches A's over most of its length, so a distance on lines scores it well,
   while two rivers downstream carry different water.
3. **A then B against B then A** compares cache states. Tiles are world-fixed and
   windows are composed afresh from them, so this can only find a broken cache. It
   cannot find a wrong valley. The plains report already reloaded windows from the cache
   and got them exactly.

A sharper measurement is in [P11](#p11-regional-gates-gauges-and-placement-variance):
gauges against the parent, and the variance of one fixed probe set over many window
placements.

### 4.4 The landmass diagnostic asks the second question first

Codex proposes to compare the two landmasses by forcing class before changing uplift.
The [report of 4 December](../relief/2026-12-04-coastal-ranges-against-earth.md) already gives the
cause on the main seed: the late swell pulse falls by chance on the larger landmass
(68 against 14 m/Myr), and another realisation reverses it. The prior question is
whether a miss on rule (b) is evidence at all. Section 5.1 shows it mostly is not.
I would not spend the heavy slot on the reweighting.

### 4.5 R8 needs a reordered century, not a lookup

The useful fact for R8 is that the plunder draw already ignores wards
(`plunder.py:136`), so a candidate sack's identity is stable. But its day comes from
`spans.plan`, made in the dating stage after the century's losses are committed. R8
therefore needs one of two designs, and the review names neither:

- **Plan first.** Wars are planned before plunder. Then the plan cannot depend on the
  dated ends of its causes, as it does now.
- **Two passes.** The century is decided, dated, checked against wards on the day, and
  the harms that fall under a ward are withdrawn in a second pass over losses, scars
  and `SCAR_DUE`. This keeps causal dating but must prove that the second pass moves no
  other date.

"Do not redraw a blocked sack" is right for sacks. For raids it contradicts tested
behaviour, so it is a change of promise that needs the owner.

### 4.6 The siege gate needs dated control

`state_facts.py` writes at most one change of each thing per century, the state at its
end. LW-G0's gate asks who holds a town after a siege is moved by 20 days. The record
cannot answer between two changes of one century; the section itself lists this as
open. Codex's row 3 treats the gate as a test to write. It is a design question:
which rows carry the day a town changes hands, and whether a shifted siege moves it.

### 4.7 Smaller points

- **"Budget one change" for the extraction** underestimates it (section 2). I would
  give it a batch of its own, compared on arrays from fresh caches as Codex says.
- **A toggle between two builds** is the least useful form of comparison. What the
  owner needs after a rebuild is a list: which towns lost their river, which crossings
  moved. See [P3](#p3-kept-drainage-generated-trunk-rivers-become-drawn-courses).
- **"Separate ridge shape from total uplift"** restates the open trial of the
  11 December report. I have nothing to add to it and would keep it where the plan has
  it, in step 7.

## 5. What both reviews had overlooked

### 5.1 The band rule fails Earth's own continents

Measured from the scorecard's own Earth figures
(`artifacts/research-notes/review-2026-12-18/band_strictness.py`).

**Rule (b), held out.** Take each of Earth's four large continents in turn, build the
band from the other three as ADR-0180 does (lowest to highest, widened by a tenth of
Earth's figure), and ask whether the fourth passes.

| | Eurasia | Africa | North America | South America | All |
|---|---:|---:|---:|---:|---:|
| Fails, of 12 relief readings | 5 | 9 | 0 | 4 | 18 of 48 (38 %) |

Gates alone: 15 of 36 (42 %). Africa fails median height, land above 1.5 and 2 km,
slope p90, rough land, broad high ground and range continuity. This is what order
statistics predict: a new draw falls outside the range of n earlier ones with
probability 2/(n+1), which is 40 % for three.

So the rule cannot be read as "a landmass unlike any of Earth's". Aethelara's main
landmass (median 638 m against a ceiling of 532 m, which is Africa's 494 m plus a
tenth of Earth's 379 m) is a high continent, higher than Africa. One such landmass among four across
two seeds is what the rule yields on Earth itself. The four misses R1, R2, R5 and R7
are also one fact counted four times: on Earth, R5 and R7 fail together for the same
two continents.

**Rule (a), against its own scatter.** The band is the range of Earth's figure with
each region left out. A jackknife over the same regions estimates the standard error of
that figure for a planet made of such regions. The band's half-width is 1.05 to 1.85 of
that error for nine of the twelve relief figures and 1.3 to 1.8 for most sea figures
(median 1.64 over all 26). Under a normal model a second planet from the same process
would pass a single relief gate with probability 0.54 to 0.90. All nine relief gates
together: 3 % if they were independent, about 54 % if perfectly correlated.

**The generator's own scatter.** Between the two seeds the planet-wide figures differ
by up to 0.59 of a band's width (broad high ground), 0.47 (coastal belt), 0.34 (land
above 1 km; shelf). Four passes lie within a few percent of a band's edge: R9 on 1337
(4.830 against 4.810), R11 on the main seed (42.66 against 42.04), FS5 on the main
seed (1,705.5 against 1,708.4), R2 on the second landmass (11.29 against 11.09).
ADR-0180 itself rejected an allowance from the seeds because they differ by 44 % above
1 km.

These models are crude. Four continents are not exchangeable draws, and a jackknife on
four unequal regions is rough. The conclusion needs only the order of magnitude:
**the bands are about as wide as the scatter of what they test, and rule (b) rejects
two Earth continents in five.** The project met this once before, in the history's
figures gate, and turned that gate into a report (LW-R10). The planet's scorecard has
the same disease and still decides adoption. Proposal: [P1](#p1-the-scorecard-as-a-predictive-check).

### 5.2 The history stands on an old planet

Section 4.2. In addition, the overlay check compares no hash: `adapters/overlays.py:261`
tests the node count and the first 64 towns' nodes. A planet rebuilt on the same mesh
at a new relief version passes, and its towns are drawn over rivers that moved. Every
other reader (continue, find, people, knowledge) compares `planet_sha256`.

### 5.3 The game master and the players see different centuries

For a date inside a century the game master's overlay draws the state at the century's
end (`overlays.py:229`, a ceiling), so borders can stand up to 99 years early. Knowledge
and the player export use the snapshot at or before the date (`pipeline/knowledge.py:187`,
a floor). In year 2950 the two maps of one build can disagree on who holds a crossing.
This is the first thing LW-G0 has to settle.

### 5.4 Identities carry the founding year

A generated identity is a hash of kind, start year, a cell of about 2.3 km and a
counter (`history/domain/ids.py:149`). The outside view found this for villages, and
their adopted design drops the year. Towns keep it. Two consequences: an edit upstream
that moves a founding by a century makes a new town, with new pages and lost reveals;
and no identity survives a planet rebuild unless the same node is chosen in the same year. In
play this does no harm, because only the time after the present is regenerated. It
matters for the shaping tools (keep this, draw again) and for any hope of carrying
notes to a rebuilt world.

### 5.5 "The same bank" is undefined

A town is a planet mesh node, about 12 km apart, drawn as a point at the node on every
map. Nothing places it relative to a bank, a ford or a regional river; nothing tests
it. Codex's opening scenario therefore asks for more than the survival of zoom. It
needs river identity at regional levels (LW-I6 waits for it), a recorded side, and a
rule that puts the symbol on that side of the local river. None of this is in Codex's
order. See [P3](#p3-kept-drainage-generated-trunk-rivers-become-drawn-courses).

### 5.6 The potential solve, measured

Measured for this review on `planet-800k-v68` (228,287 live nodes of the rule graph,
1.57 million non-zeros), each figure the median of three runs under the guard, on the
densities of centuries 100 to 2000 of a history built for the purpose. LW-B12's first
step asks for exactly this measurement; it had not been made.

| Per solve | Range 15 h | Range 100 h |
|---|---:|---:|
| Assembly with the preconditioner | 0.02 s | 0.02 s |
| Jacobi-CG as today: iterations, time | 288–596, 0.7–1.6 s | 1,296–1,443, 3.6–4.0 s |
| The same from last century's field | 3–26 % fewer iterations | 3–12 % fewer |
| Aggregation multigrid as preconditioner, one hierarchy for both ranges | 28–38, 0.27–0.36 s | 66–74, 0.59–0.67 s |
| SuperLU factorisation, once per build | 0.51 s | 0.66 s |
| Solve with that factorisation | 0.012 s | 0.016 s |

- **The solve is 77 % of the century step** over centuries 100 to 2000 (88 % early,
  66 % at 2000). The reported 85 % was about right.
- **Keeping the assembled matrices buys about 2 %.** Assembly is 0.5 to 2.5 % of a
  solve. Step 2 of LW-B12, which Codex repeats, cannot reach the goal.
- **A warm start is not worth its price** (an algorithm bump and the field kept in the
  snapshot) for 3 to 26 %.
- **Multigrid gives about six times** with a cycle written in plain Python and no new
  dependency; a compiled cycle would give more. Because the system is the identity plus
  the range squared times one Laplacian, one hierarchy serves every range.
- **A direct factorisation gives 50 to 250 times per century.** The matrix depends on
  the graph and the range alone, so it is factored once per build and each century
  costs two triangular solves. SciPy's own SuperLU did it (BSD licence, already
  installed), with 11.4 million non-zeros of fill (0.13 GiB) under the ordering
  `MMD_AT_PLUS_A`, a residual of 1e-13 and a largest relative difference from today's
  solution of 4e-6. The plan's reason against it, "memory, a copyleft dependency",
  holds for CHOLMOD, not for this.
- **Not measured at 3.2M nodes:** memory was short (5 GiB free). With about 0.9 million
  live nodes the fill should be 0.5 to 1 GiB and a factorisation a few seconds. That is
  an estimate and the first thing to check.
- **Found on the way:** a history on the 800k planet stops at century 2100 with "Two
  towns of one century lie in one identity cell; the mesh is too fine"
  (`history/pipeline/towns.py:201`), on a mesh coarser than the reference. The cause was
  not looked for.

Tables and scripts: `artifacts/research-notes/review-2026-12-18/potential/RESULTS.md`.

### 5.7 Smaller findings

- **G3 is defined two ways.** `reference.toml` gives it a bound of 40 m RMS "below half
  the parent spacing"; the documents use 10 m for finished windows; raw tiles read 19 to
  100 m. It is unclear which of raw tiles and finished windows G3 measures.
- **G2 has a current figure that the page says is missing:** v70 windows against the
  planet at 5.27, 5.27 and 2.86 m RMS at one plain (plains report).
- **Accepted for now is stale in two places:** "the shelf" is listed among the gates
  that pass today, and the landmasses "were not read again".
- **Accepted bounds are loose enough to pass a regression.** The coastal belt on the
  main seed's largest landmass reads 12.45 % against a floor of 18.23 % for Earth's
  continents and counts as within its bound of 5.34 %.
- **The history fails on a coarser planet** at century 2100 (section 5.6).
- **The B12 goal fits play, not shaping.** In play only the current century is stepped
  again. An edit made 17 centuries back re-steps each of them, about 17 minutes today.

## 6. Proposals

Each has a class: **established** (known to work, low risk), **experimental**
(sound parts, unproven here) or **research** (may fail; worth one bounded test).

### P1. The scorecard as a predictive check

*Established statistics.*

- **Mechanism.** Keep every measure and Earth figure. Change what a miss means.
  (1) For rule (b), publish the held-out rate beside every landmass verdict and require
  a landmass to lie outside the continents' range by more than the widest held-out miss
  on Earth before it counts as a failure. (2) For rule (a), replace "inside the band on
  two seeds" by "Earth's figure lies inside the central 90 % of the generator's figures
  over an ensemble of seeds on Earth's own land". That asks the right question: could
  Earth be one of this generator's planets? The drawn world is then scored as a
  reading, as the owner's rule of 5 December already says.
- **Benefit.** Adoption stops depending on which two seeds were drawn. Misses that are
  noise stop consuming relief versions. A real bias shows as Earth sitting in the tail
  of every seed.
- **Implementation.** The eight Earth grounds at 225k of accepted-for-now 3.10 are a
  first ensemble; the measures exist. One addition to the report and one ADR that
  revises decision 4 of ADR-0180. The scorecard refuses meshes other than 12 km, so the
  225k screen needs its own Earth references, which exist as trial scripts.
- **Cost.** Analysis only if the eight grounds are kept; otherwise sixteen builds of
  about 90 seconds at 200k.
- **It cuts both ways.** On the 225k screen rough land (R7) lies above Earth's band on
  eight grounds of eight (accepted for now, 3.10). That is a bias of the generator by
  this test, where the main seed's high landmass is a draw.
- **Risk.** Fewer hard failures can hide a real defect. Keep the blind quiz and P5 as
  the guard, and keep every measure printed.
- **Smallest experiment.** From the kept 225k grounds: for each relief figure, the rank
  of Earth's value among the eight. No build.

### P2. One parent for play, now

*Established; a decision more than a technique.*

- **Mechanism.** Separate two things M5 joins: a **pin** (the build a campaign and the
  reference history stand on) and a **certificate** (the claim that the planet passes
  Earth's gates). Pin `planet-3200k-v70` of the owner's seed now, with its misses
  listed. Build the reference history on it and run the figures report against the v32
  history. M5's certificate follows when the scorecard is complete and P1 is decided.
- **Benefit.** The two tracks stand on one world. The unmeasured risk of 4.2 is
  measured. Geography research may go on, on other builds, without moving the world in
  play.
- **Cost.** One history build (30 minutes, 6 GiB), the figures report, and the overlay's
  hash check (a few lines).
- **Risk.** The history's figures may have moved with the climate and need a refit.
  Better known now than after the first campaign.
- **Acceptance.** The build completes; every exact promise holds; each headline figure
  is inside the spread of the three reference seeds on v32 or is listed with its cause;
  an overlay of another parent is refused by hash.

### P3. Kept drainage: generated trunk rivers become drawn courses

*Experimental. The proposal I most want tested.*

- **Observation.** From v69 to v70, with mesh and land unchanged, 7 % of land changed
  its outlet. The flood-queue variants of 13 December moved 3 to 11 %. Goren and Shelef
  (2024) show why this is not a defect to engineer away: with concave channels a
  landscape has many stable network planforms, and which one it holds is legacy. A
  generator that recomputes drainage from forcing will keep choosing differently.
- **Mechanism.** The planet already holds a drawn course as the lowest line of its
  valley (ADR-0183), on every mesh, and regional tiles follow it. Add one export:
  from an adopted build, write its trunk rivers (say every stem draining 10,000 km² or
  more, about 880 mouths on v70) as courses of a new recipe, each with a `course_id`.
  Like the coast step, it writes a new source and never the input. A later build from
  that recipe erodes freely but keeps those planforms.
- **Benefits, from the one mechanism.**
  1. Relief and climate can improve under a pinned world without moving its rivers,
     so a town keeps its river across a rebuild.
  2. River identity exists at once: `course_id` is the identity LW-I6 waits for, and
     with it bridges and the names of LW-I11.
  3. A town's bank becomes a fact: the side of the course its node lies on, stored
     once, honoured by the symbol at every level. Codex's scenario becomes testable.
  4. Build comparison becomes a list of features that changed, not two pictures.
- **Not the rejected T35.** T35 held an inherited river on regional tiles to a
  world-fixed course taken from the 12 km mesh and drew straight rivers 100 km long.
  This holds planet courses on the planet's own mesh with the mechanism drawn rivers
  already use.
- **Cost.** An export command and its schema; the hold kernel already runs per erosion
  step.
- **Risks.** (1) The known defect of drawn courses on tiles (the 60 m low reach, T45)
  would then touch every trunk river, so it must be measured on promoted trunks before
  adoption. (2) Held courses act as base levels; a relief change that wants to move a
  divide will instead cut or perch. (3) Lakes and their outlets need the same
  treatment or they will move.
- **Smallest experiment.** At 200k (92 s a build): build; export the trunks; build
  again with one of the flood-queue variants of 13 December, with and without the
  courses. **Pass:** land draining to another terminal node falls from the measured 3
  to 11 % to under 1 %, large mouths lost fall to none, no relief gate changes side,
  build time rises by under a tenth. Then one level-1 window over a promoted trunk on
  steep ground against the same window without courses.

### P4. Relief on kept drainage: linear replays and authored heights

*Research. It builds on P3 and on idea I1 of the outside view, which never ran.*

- **Mechanism.** With receivers and areas frozen, the implicit stream-power step is
  linear in the heights and in uplift over erodibility. A whole build is then one
  linear map from the uplift history to the final ground, as long as the threshold and
  flood terms are frozen with it. With P3 the frozen graph is not a surrogate. It is
  the product's own drainage.
- **Benefit.** Uplift questions answered in seconds, not in 8-minute builds. A
  per-landmass height correction becomes a least-squares fit with a known answer
  instead of a trial. Further on, the owner could author heights ("this range at
  4 km, this plateau at 1 km") and the tool would solve for the uplift.
- **Not the rejected analytic steady state** (herringbone networks, 2026-10-08): that
  solved for the network too. Here the network comes from a full build.
- **Risk.** The steepness threshold, plain grading and lakes are not linear; the replay
  may rank edits wrongly.
- **Smallest experiment.** The outside view's test: replay five past uplift edits on a
  frozen graph and compare their ranking with the full runs. Pass at a rank correlation
  above 0.85 and a height RMS under 50 m against the full build of the v69 to v70
  change.

### P5. A second eye: Earth against the planet by classifier

*Experimental. Cheap, on the CPU, no learned generator.*

- **Observation.** The owner told all 24 patches apart by thin high strips and valleys
  without grain. Neither tell is gated, and the next tell is unknown until the next
  quiz.
- **Mechanism.** A classifier two-sample test (Lopez-Paz and Oquab 2017): cut a few
  thousand patches from Earth on the planet's mesh and from a build, compute
  interpretable features per patch (geomorphon shares, which Rajasekaran et al. 2022
  tie to perceived realism; orientation coherence; strip length; slope and curvature
  spectra; lengthwise asymmetry of the network), and fit a logistic model with spatial
  block cross-validation. Its accuracy is a realism score with a known null of 50 %.
  Its largest weights name the tell.
- **Benefit.** The blind quiz becomes repeatable between builds, and it says what to
  fix. It tests whole patterns where the gates test one figure each.
- **Risk.** It may find sampling artefacts no eye sees. Passing Earth through the same
  mesh, as the project does, is the control; a second control is Earth against Earth
  from disjoint regions, which must score near 50 %.
- **Smallest experiment.** 2,000 patches each from Earth at 3.6M and from v70. Pass if
  the Earth-against-Earth control scores under 60 % and the top features on v70 are
  the two known tells. Then read the third feature.

### P6. State at a date as one fold

*Established (event sourcing).*

- **Mechanism.** One function in history's application layer: the state of a thing at
  a standard date is the snapshot at or before it, with every dated row up to the date
  applied in order, then the campaign's forecast edits. Page, overlay, search, forecast
  and export all call it. Control of a town gets its day from the war's plan.
- **Benefit.** Removes 5.3, gives LW-G0's gate its data (4.6), and is the reader Codex
  asked for.
- **Risk.** Rows of one date have no causal order (`state_facts.py` says so), so the
  fold must not depend on it. A test builds the fold in shuffled row order.
- **Acceptance.** For 200 random dates, the game master's map, the page and the player
  export name the same holder of every town both may know; advancing 21 days equals
  three steps of seven.

### P7. The potential: factor once, solve every century

*Established numerics, no new dependency.*

- **Mechanism.** Factor the system of each range once per build with
  `scipy.sparse.linalg.splu` and solve each century by back-substitution. Keep the
  factors on the world, keyed by range, because an override can change a range for a
  century. Multigrid on the shared Laplacian stays the fallback if the fill at 3.2M is
  too large.
- **Benefit.** At 800k the two solves of a century fall from about 5 s to 0.03 s
  ([section 5.6](#56-the-potential-solve-measured)), which removes three quarters of a
  build and makes the one-minute preview a matter of the rest of the step. The answer
  no longer depends on a tolerance, a starting field or an iteration count, which also
  narrows question 7 of [section 10](#10-questions-for-codex). The effect of an edit on
  the potential is one more back-substitution.
- **Implementation.** About thirty lines in `pipeline/potential.py` and a cache on the
  world. Outputs move by about 1e-6 relative, so an `ALGORITHM` bump, new reference
  runs and the figures report.
- **Cost.** Seconds per build and, by estimate, 0.5 to 1 GiB at 3.2M nodes.
- **Risks.** The fill at 3.2M is unmeasured. A potential that moves by 1e-6 can flip a
  discrete outcome near a tie; the figures report will show how many. The factors
  cannot be pickled, so a continued build factors again.
- **Smallest experiment.** Record the graph of one century of the 3.2M reference world
  and run `direct.py` on it, with 8 GiB free.
- **Acceptance.** Both solves of a century under one second at 3.2M; a build's peak
  memory up by less than 1.5 GiB; repeated builds byte-identical; the figures report
  lists every figure that moved by more than two.

### P8. A table scorecard

*Experimental.*

- **Mechanism.** The rehearsal asks one question once. Make it repeatable: a fixed
  battery of about 150 questions a game master asks of a place (who rules, who can be
  hired, what is sold, what happened last year, what do people fear, how far to the
  next town, what is the weather, who holds the crossing), taken from the practitioner
  literature the survey found (the Lazy Dungeon Master surveys, node-based design).
  Run it against 20 towns picked by hash: each question is tried through pages, search
  and find and classed with Codex's four classes (missing fact, hard to find,
  inconsistent, hidden on purpose).
- **Benefit.** The backlog of step 5 gets ranked by evidence before the owner sits
  down, and every package afterwards has a number to move. The owner's 45 minutes
  calibrate the battery instead of being the only reading.
- **A second rehearsal: a journey.** Five days from one town to the next: the route,
  the local maps along it, travel time, what is seen. It tests zoom, itineraries and
  conditions by season as a user meets them, which a synthetic overlap never does.
- **Risk.** A battery measures what is asked. The owner must prune it.
- **Smallest experiment.** Thirty questions, five towns, by hand, in one hour.

### P9. Sifting, and a check of clues

*Experimental.*

- **Sifting.** Situations, dooms and the finder need patterns over the record. Winnow
  (Kreminski et al. 2021) matches patterns that are still in progress, which is a
  forecast, and their 2022 work ranks matches by surprise against the world's base
  rates. Ten patterns as plain queries over the event table would show whether the
  record holds stories worth surfacing.
- **Clue check.** A tool that knows who can know what can check the three-clue rule:
  for a secret the game master marks, count the accounts the party can reach that
  point to it, and warn under three. No wiki can do this. It needs LW-G2.

### P10. The past made visible

*Established parts; a matter of order.*

The owner asked how the systems can reinforce each other. The cheapest answer is to
let the map show the history: cleared land around old towns (LW-I4, ready; Kaplan et
al. 2009 give the form), ruins and battlefields (LW-I7, ready), names in layers where a
people was replaced (a small sound-change step keyed to the conquest), and the bank of
P3. I would move LW-I4 and LW-I7 ahead of the world extras for this reason.

### P11. Regional gates: gauges and placement variance

*Established.*

- **Gauges.** Fix gauge points on the planet's rivers. In every window covering a
  gauge, the window's discharge divided by the planet's must lie in 0.9 to 1.1. This
  catches a missing branch, a capture and a cut catchment, in one number per river, and
  it compares with the parent, not with a sibling.
- **Placement variance.** Fix a probe set. Draw eight window placements that cover it.
  Per probe, the variance over placements of height, river presence and river class. A
  map of that variance shows where agreement fails.
- **Acceptance.** 95 % of gauges above a set discharge within 0.9 to 1.1; no river
  above the drawing threshold present in some placements and absent in others away
  from the rim; height RMS over placements under 10 m on steep ground.

### P12. A climate prior, after one decisive test

*Research. Parked by decision D22; I do not propose to reopen it yet.*

East-coast rain and monsoons are stationary-wave dynamics (Rodwell and Hoskins 2001),
which moisture passes cannot converge to. Before any model is considered, one cheap
test bounds the gain: feed the existing moisture solver observed winds, unfitted, and
score the rain. T31 fitted a circulation to Earth's winds and lost the monsoon in the
fit; this test skips the fit. If rain stays wrong with true winds, a better circulation buys nothing
and only a prior that supplies the rain itself would help. An intermediate model under
a permissive licence exists (SpeedyWeather.jl, MIT); its speed on this machine is
unverified.

### P13. The history against Earth's regularities, as a report

*Established data.* Add to the figures report, never as a gate: the lifetime of large
states (Taagepera 1997: a median of about 130 years above half of peak area), the
share of people in towns (about 5 to 8 % in pre-modern Europe), the spacing of market
towns in travel time, the tail of war sizes (Clauset 2018), and town size against
betweenness on the travel graph (Barjamovic et al. 2019). The rank-size slope is
already known (-0.41 to -0.45).

### Not proposed

- **Fine levels as analytic heights along an inherited network** (after Tzathas et al.
  2024). A literature reviewer
  ranked it first. The record speaks against it twice: T35, and the analytic steady
  state of October.
- **A learned generator or learned detail.** Terrain Diffusion (Goslin 2026) is now
  seed-consistent and order-independent, which removes one objection, and Borg et al.
  (2026) condition a planet on a river network. Both still need a GPU and give no
  hydrology. The plan's "not adopted" stands. It is worth one more look when the local
  level needs texture and nothing else.
- **Deposition, a lowstand coast, flexure.** Real, large, and rightly waiting for the
  return after the gates.

## 7. Earlier decisions

| Decision | Keep or reconsider | Why |
|---|---|---|
| ADR-0180, decision 4 (the band rule) and M5's "every gate on both seeds" | **Reconsider** | Section 5.1. |
| M5 before the living world pins its history (plan step 6) | **Reconsider** | A pin does not need the certificate (P2). |
| Reference histories stay on v32 | **Reconsider for the pin** | Keep v32 for the equality with the prototype; add the play parent. |
| LW-B12's order: measure, keep matrices, then perhaps a warm start or multigrid | **Reconsider** | Measured: 2 % from kept matrices, 3 to 26 % from a warm start (section 5.6). |
| LW-B12: a direct factorisation "not planned (memory, a copyleft dependency)" | **Reconsider** | SuperLU in SciPy is BSD and needed 0.13 GiB at 800k. Check the fill at 3.2M first. |
| ADR-0167: "regenerate and pin what was shown" rejected | **Keep for history; narrow for terrain** | A chaotic history cannot be pinned. Trunk rivers can (P3). |
| T35 rejected | Keep | P3 is another mechanism at another level. |
| Raw-tile rework parked; no learned generator; centuries; no GCM in the build | Keep | No new evidence against them. |
| Raids retarget under a ward | Keep until the owner says otherwise | Codex's "do not redraw" would change a tested promise. |

## 8. Revised order

One heavy slot, batches of four, as now. Rows are in order; work inside a row can run
side by side.

| # | Work | Class | Done when |
|---|---|---|---|
| 0 | **Reconcile the documents** (Codex): sea gates in the reference file against the plan; the plan's Next step 4; G3's two definitions; the two G5; the stale reason of the 60 m xfail; stale lines of accepted for now. | upkeep | A link check passes and each contradiction of section 2 is gone or recorded as an owner decision. |
| 1 | **Pin a parent (P2).** History on v70, figures report against v32, overlay hash check. | established | P2's acceptance. |
| 1 | **Table battery, first cut (P8),** and the owner's rehearsal on the new history. | experimental | 30 questions on 5 towns classed; the owner's list reorders board step 5. |
| 1 | **Band rule on kept grounds (P1's experiment).** No build. | established | Earth's rank among eight grounds per relief figure, in a dated report; a draft revision of ADR-0180 for the owner. |
| 2 | **R8 design** with the plan-first or two-pass choice (4.5). **G0 design** on the fold of P6. | design | R8's section complete with the day-99 and paired-history cases; G0's gate names the rows that carry the day. |
| 2 | **The potential (P7).** | established | P7's acceptance. |
| 3 | **Kept drainage at 200k (P3's experiment).** | experimental | P3's pass line, or a dated report on why not. |
| 3 | **Window calculations into the pipeline** (plan step 2), meander geometry with the waters. | upkeep | Arrays, masks and lines equal from fresh caches. |
| 4 | **Regional gates as gauges and placement variance (P11)** on v70; the scorecard's G rows scored. | established | P11's acceptance, or each miss on the accepted list. |
| 4 | **G2, then G3's first step, then G5** on the pinned parent. | planned | The board's gates. |
| 5 | If P3 passed: the export as a product package with river identity, banks and the build diff. Then LW-I6 rivers and LW-I11. | experimental | A town on a promoted river keeps its side at three levels and across a rebuild of relief. |
| 5 | **The second eye (P5).** | experimental | P5's pass line. |
| 6 | Research, one at a time: linear replays (P4); the wind test of P12; then the plan's step 7. | research | Each by its own smallest experiment. |

Against Codex's order: the parent comes first, not last; the overlap pairs give way to
gauges; R8 and G0 are designed against the two facts of 4.5 and 4.6; and the heavy slot
goes to the history on v70 and to kept drainage before it goes to landmass reweighting.

## 9. Experiments, by cost

| Experiment | Heavy slot | Decides |
|---|---|---|
| Earth's rank among the eight 225k grounds (P1) | none | Whether the band rule is revised. |
| Thirty questions on five towns (P8) | none | The order of board step 5. |
| Ten sifting patterns over the event table (P9) | none | Whether the record holds stories worth surfacing. |
| History on v70 with the figures report (P2) | 30 min, 6 GiB | Whether the history's fit survives 38 relief versions. |
| Kept drainage at 200k (P3) | 3 builds of 92 s | Whether drainage can be an input. |
| Factorisation of the potential at 3.2M (P7) | one century recorded, 8 GiB free | Whether the fill fits; if not, multigrid. |
| Earth against the planet by classifier (P5) | features on two meshes, about 3 GiB | Whether the eye's tells can be gated. |
| Frozen-graph replay of five edits (P4) | minutes on a kept ground | Whether uplift can be fitted linearly. |
| Observed winds into the moisture solver (P12) | one climate run on Earth's relief | Whether circulation is the climate's limit. |

## 10. Questions for Codex

1. **Break 5.1.** Is the held-out test fair to rule (b)? Give a rule for landmasses
   that rejects an all-Africa planet (ADR-0180's reason for the rule) and still passes
   each of Earth's continents held out. If none exists with four references, say so.
2. **R8.** Which of plan-first and two-pass keeps causal dating? Write the smallest
   century in which a withdrawn sack would change another row's date in the second
   pass, or show there is none.
3. **P3's counterexample.** Construct a relief change under which held trunk courses
   give a worse planet than free drainage: a divide that must move, a lake that must
   drain the other way. How would the build report it?
4. **Finished windows.** Where do the 0.3 to 1.5 m RMS between finished windows of the
   same ground come from, if tiles are world-fixed: resampling, the display valley,
   lakes, or the routing reach? The gate should measure that stage.
5. **Identity.** What breaks if the founding year leaves a town's key, as it left a
   village's? Which pages and tests assume it?
6. **The fold of P6.** `state_facts` promises that the order of one century's facts
   never matters. Does a fold by date keep that promise when dating gives two rows of
   one town the same day?
7. **Reproducibility across machines.** The potential's result depends on the order of
   floating-point sums in BLAS. Is a history build byte-identical on the CI runner and
   on this machine? If not, `build_sha256` identifies a build, not a recipe, and the
   campaign's hash check needs that stated.
8. **Your own order.** With section 4.2 in view, do you still keep LW-G5 before the
   parent is pinned? What would you cut from my rows 1 to 3 to protect the slot?
9. **A proposal of your own.** Section 4.1 is a challenge, not a complaint. Name one
   technique from outside the plan that you would defend against the record, with its
   smallest experiment.

## 11. For the owner

- May the living world pin `planet-3200k-v70` (main seed) as its parent for play before
  M5's certificate (P2)?
- Should a miss of rule (b) count only beyond Earth's own held-out misses, and should
  adoption read an ensemble on Earth's land (P1)? This would revise ADR-0180.
- Codex's three stand: which sea misses carry into adoption; whether a drawn lake's
  level overrides a new inflow; what a rebuild may change once players saw a fact.
- May a raid still take another prize when its first target is warded, or is it turned
  away like a sack (4.5)?
- The checks on the machine's resets from the outside view. Every row above waits on
  one slot of eight threads; this is the cheapest gain in the plan.

## 12. Reproduce

From the repository root, with the two private v70 builds and the Earth caches.

```powershell
$p = '.\.venv\Scripts\python.exe'
& $p tools/heavy.py --timeout 6 --memory 4 -- $p -m benchmarks.planet.scorecard `
  artifacts/aethelara/planet-3200k-v70 artifacts/aethelara/planet-3200k-v70-s1337 `
  --earth artifacts/research-notes --json artifacts/research-notes/scorecard/v70-review-fable-20261218.json
& $p artifacts/research-notes/review-2026-12-18/band_strictness.py `
  artifacts/research-notes/scorecard/v70-review-fable-20261218.json
```

The first took 1.5 minutes and peaked at 3.37 GiB; its JSON equals
`v70-review-20261218.json` byte for byte. The second reads only that JSON and prints
the three tables of section 5.1. The potential's measurements, with
`$D = 'artifacts/research-notes/review-2026-12-18/potential'` (peaks 0.8 to 1.9 GiB):

```powershell
.\.venv\Scripts\map-maker.exe history new artifacts/aethelara/planet-800k-v68 --output $D/p800k.scenario.json
& $p tools/heavy.py --timeout 20 --memory 3 -- $p $D/record.py $D/p800k.scenario.json $D/build800k-3000 $D/rec800k-full 3000
& $p tools/heavy.py --timeout 20 --memory 3 -- $p $D/analyze.py $D/rec800k-full $D/results800k-late.jsonl 1000 1100 1900 2000
& $p tools/heavy.py --timeout 10 --memory 3 -- $p $D/direct.py $D/rec800k $D/direct800k.jsonl 600
```

`record.py` wraps `potential` during a build and saves every density; it ends at
century 2100 with the error of section 5.6. `rec800k` is the same recording to
century 600.

## Sources

Abstract and conclusions read by me: Goren and Shelef 2024, *Earth Surface Dynamics* 12, 1347,
doi:10.5194/esurf-12-1347-2024; Borg et al. 2026, *Computer Graphics Forum* 45(2),
doi:10.1111/cgf.70390; Goslin 2026, SIGGRAPH Conference Papers, arXiv:2512.08309.

Found by a reviewer's search, not read by me: Rajasekaran et al. 2022, *ACM TAP*
19(2), doi:10.1145/3514244; Kreminski, Dickinson and Mateas 2021, AIIDE,
doi:10.1609/aiide.v17i1.18903, and Kreminski et al. 2022, ICIDS,
doi:10.1007/978-3-031-22298-6_18; Taagepera 1997, *International Studies Quarterly*
41(3), doi:10.1111/0020-8833.00053; Clauset 2018, *Science Advances* 4,
doi:10.1126/sciadv.aao3580; Barjamovic et al. 2019, *QJE* 134(3),
doi:10.1093/qje/qjz009; Kaplan, Krumhardt and Zimmermann 2009, *Quaternary Science
Reviews*, doi:10.1016/j.quascirev.2009.09.028; Rodwell and Hoskins 2001, *Journal of
Climate* 14, 3192; Tzathas et al. 2024, *Computer Graphics Forum* 43(2),
doi:10.1111/cgf.15033.

From memory, not checked: Lopez-Paz and Oquab 2017, "Revisiting classifier two-sample
tests", ICLR.
