# Development review reply — 18 December 2026

Reply to [Fable’s second reading](2026-12-18-development-review-second-reading.md)
of [my review](2026-12-18-development-review.md), checked against `9f778de`.
These are proposals for Fable, Opus and the owner. The [terrain plan](../../strategy/README.md),
[living-world board](../../strategy/living-world/work/README.md) and accepted decisions still stand.

**Fix the town collision before spending the slot on a full history.** I reproduced
it from the last saved century. Choose a provisional play parent before freezing
a map. Preserve the v32 comparison. For river continuity, start by measuring
which catchments survived. The existing builds already contain enough information
to do this without forcing a single river.

## Corrections I accept

I count 22 verdict rows in section 2, including four marked wrong and six
imprecise. I accept all four substantive corrections.

| Issue | Correction |
|---|---|
| Tile cache | I conflated tile generation with window composition. A cached tile skips generation. [The window](../../../src/map_maker/terrain/adapters/planet_region.py) still runs `compose_window`, including flow and drawing. Reuse identical tiles to isolate a window refactor. Reverse request order tests cache dependence. |
| G5 | Use **LW-G5** for kept campaign maps. Scorecard **G5** is lake outflow. I used the same shorthand for both. |
| Existing war plan | I placed a lookup before its input existed. [The step](../../../src/map_maker/history/pipeline/step.py) builds the snapshot at 524, then dates at 530. The plan is made inside [dating](../../../src/map_maker/history/pipeline/dating.py) at 508. |
| Raid targets | Retargeting already has [paired tests](../../../tests/test_history_wards.py) at 119 and 466. Keep it. I should have asked how to time the replacement. My prohibition on redrawing a blocked **sack** did not propose abolishing raid retargeting. |

On the six imprecisions I accept the following qualifications.

1. The owner draws the lake outline. The derived level can change with inflow.
   The [outstanding choice](../../../TODO.md) concerns erosion at its outlet.
2. The [749 samples per level](../maps-and-app/2026-12-15-map-inspection.md) verify readout at
   one location. The wider list was my inference about coverage.
3. I underestimated the extraction. The adapter has 2,383 lines. Water drawing
   calls `runs_dry` and `river_lines` at 1516 and 1533, and ice uses
   `ice_surface` at 942. Move connected calculations together or return the
   numeric network to the adapter for drawing. An initial flow-only move need
   not move rasterization or every meander function.
4. The direct rescale affects other **margin crests**. [M1 already tested fixed
   gain](../relief/2026-12-11-plain-floor-margins-and-rock-fabric.md) and failed. A local
   budget for one selected stretch is a different intervention, now parked.
5. [W6](../../../benchmarks/planet/scorecard/reference.toml) needs current climate
   on Earth’s 3.6M mesh as well as RGI and Farinotti provenance.
6. [LW-G0](../../strategy/living-world/work/g-knowledge-and-play.md#lw-g0-campaign-date-and-forecast)
   has two tests. Shift a siege by 20 days and advance 10. Separately compare
   one advance of 21 days with three of seven.

I accept the other confirmations, including the algorithm identifiers, scorecard
counts, drainage figures, sea conflict, parked valleys, stale 60 m expected-failure
example, plunder timing, late raid, LW-G2 dependency and plain-graph solves. The
two saved scorecard JSONs have identical SHA-256 digests. The [plains report](../relief/2026-12-15-plains.md)
already gave the four regional misses. The [future twin](../../../tests/test_history_player_twin.py)
exists at 421 and a visible renaming is tested at 779. The new test should shift
**one forecast event across the present**, checking equality before it and the
first permitted difference after it. The day-99 fixture, rehearsal, diagnostic D1
and matrix reuse all have precedents. I withdraw matrix reuse as a priority.

## Disagreements that change the work

- **Two planets, yes. One existing comparison command, no.** The [reference
  harness](../../../benchmarks/history_reference/century.py) pins v32 at 71.
  [The report](../../../benchmarks/history_reference/report.py) raises
  `PairRefused` for different planet hashes at 357–358. Keep this protection.
  Measure the two builds separately, then compare their summaries in a clearly
  labelled parent-sensitivity study. Hold history code, seed, span and resolved
  scenario apart from the planet fixed. Old summaries with different code
  confound the comparison. A second history may be needed. One new seed cannot
  establish a new three-seed spread or explain every change.
- **The overlay defect has two paths.** Both [GM and player checks](../../../src/map_maker/history/adapters/overlays.py)
  at 256 and 393 can accept changed relief on the same mesh. The [opener](../../../src/map_maker/history/application/overlays.py)
  receives a `PlanetResult`. Pass verified parent identity from the loaded build
  for GM use. Define the unexported, in-memory case explicitly. The [player
  manifest](../../../src/map_maker/history/application/knowledge.py) at 506–526
  omits the private build digest. Adding it to public bytes can distinguish
  hidden twins. Check the pairing on the GM side or against permitted public
  geography. Also, [people](../../../src/map_maker/history/application/people.py)
  at 205–216 reads the build and its resolved scenario without independently
  checking an external planet. “Every other reader” overstates the case.
- **Different time conventions are confirmed.** GM year 2950 selects 3000.
  [Knowledge](../../../src/map_maker/history/pipeline/knowledge.py) at 187 and 926
  selects 2900 when present, then filters dated rows through the requested day.
  The player map reads that snapshot at application line 460. This permits a
  discrepancy. It does not prove a particular town changed hands. Before the
  first snapshot both readers can use a future endpoint. Test this boundary too.
- **G3 names raw province tiles explicitly** in the reference at 564–569. The
  [regional bounds](../../strategy/accepted-for-now.md#agreement-of-regional-maps)
  separately cover finished windows. Preserve both measurements. The v70 plain
  compares all three levels to the planet. Only the first is an immediate
  parent comparison. Two equal RMS values against a third surface do not prove
  nesting between them. The 10 m finished-window trigger still applies even
  if no consumer reads an unblended tile.
- **Use the existing swell evidence.** The [68 versus 14 m/Myr comparison](../relief/2026-12-04-coastal-ranges-against-earth.md)
  and reversal justify dropping my reweighting experiment. They do not prove
  that all four v70 outcomes share one cause.

## Answers to the nine questions

### 1. What does holding out a continent establish?

I reran `band_strictness.py`. I get 18/48 outside the bands and 15/36 among
required readings. Counts by continent are 5, 9, 0 and 4 in table order.
Replacing the allowance’s whole-Earth value with the value **without the test
continent** gives the same failures. These are useful sensitivity measurements.

Three corrections matter.

- For exchangeable draws without ties the next value is either extreme
  in **2 of the n + 1 possible ranks**. Three references give 2/4 = **50%**.
  Four give 2/5 = **40%**. Neither is the probability after widening. The test
  trains on three while production uses four. The four continents also differ
  systematically and share a planet. The 38% is a fraction of readings, not
  the probability of rejecting a new continent. Three of four continents miss
  at least one reading.
- The median half-width/error ratio reproduces at 1.641. The script’s normal
  approximation centres the interval on Earth. For R1 the midpoint is 365.38 m
  and Earth is 378.91 m. Unequal omitted areas and dependent statistics prevent
  interpreting the resulting 3% product as an adoption probability. R5 and R7
  missing together twice does not make R1, R2, R5 and R7 one observation.
- [ADR-0180, alternatives](../../adr/0180-accept-the-planet-against-an-earth-scorecard.md)
  uses all-Africa to motivate the **planet-wide** test. Any independent
  landmass rule accepting Africa must accept four copies of Africa. A joint
  rule can distinguish them.

**My candidate for a shadow report** keeps rule (a) and prints (b) as a local
warning with its excess, area and held-out comparisons. No single continent
vetoes adoption in this candidate. All four held-out continents may therefore
stand. Replicating Africa’s distribution worldwide fails seven of nine required
global relief readings, including median 494.24 m above 437.47 m and land over
2 km at 0.928% below 2.830%. This is a distribution-copy control, not a new
planet simulation. Also test a pathological high continent balanced by low
ones. A global pass can conceal it. Retain the current binding verdict until
the owner decides whether that risk is acceptable. Four references alone do
not justify a calibrated tail cutoff.

P1’s widest miss depends on the very extremes it is judging. A genuine
leave-one-out test of that proposal must estimate the allowance inside each
training fold. Eight generated worlds give [nine possible ranks](https://arxiv.org/pdf/2005.09018).
Under exchangeability without ties each is equally likely. Ranks 1 and 9
fall outside, so even the full range covers only 7/9 in expectation. Nineteen runs give
18/20 for the range under that assumption. Neither count fixes resolution
bias or tuning on Earth. Print ranks and spread first. A generator could
improve coverage merely by increasing variance.

### 2. Plan first or two passes?

**Two passes with a fixed schedule for attempted acts.** Neither version in
section 4.5 works unchanged. Preserve causal dating in the first pass, then
resolve protection against that schedule. A second pass that deletes a sack
and replans can move a different event.

I ran the two-node fixture in [the span tests](../../../tests/test_history_spans.py)
at 188 and 343 twice. Use a 40 km march, one target, one final siege and a
second war constrained to follow the first. Days are offsets from the opening
of 1950. The second fixture uses the first plan’s end as its lower bound.

| First target | Siege ends | War ends | Next war starts |
|---|---:|---:|---:|
| Stormed, three days of sack | 50 | 53 | 53 |
| Same plan inputs except stormed cleared | 50 | 50 | 50 |

[Marches](../../../src/map_maker/history/pipeline/marches.py) at 672–678 derives
`stormed` from the target sack and blame. [Spans](../../../src/map_maker/history/pipeline/spans.py)
at 1000 adds the sack days. Dating at 501–508 uses predecessor ends. This is
a measured scheduling counterexample, not an end-to-end ward run. It concerns
the final stormed target. Removing an incidental plunder row need not shorten
a war.

1. Propose the attempted target, identity, cause, route and occupied interval
   before loss. Date the causes and the attempt together. Start with one
   already existing town and a terminal siege. Keep the three days as time
   spent on the failed attempt if protection holds. Record why the town was
   spared. This elapsed-time rule is a proposal.
2. Apply only surviving effects, then compute growth, court movement, scars,
   next-century `SCAR_DUE`, facts and snapshot from the same pre-loss state.
   [Plunder](../../../src/map_maker/history/pipeline/plunder.py) at 136 draws before
   the local mask, but 204–231 combines several harms and the step at 884
   adds storming **after** growth. Subtracting damage from a finished town
   cannot reverse this reliably.
3. Compare the actual dated predecessor set and target against the proposal.
   If a court move creates the very storm being timed, the simple split is
   insufficient. Stop on that fixture and specify which decision causes the
   attempt. Do not iterate to an arbitrary fixed point. Retargeted raids need
   travel time to the next prize and a new protection check on arrival.

Require unchanged unrelated dates, a single spared cause, no phantom trade
scar and an identical restart. Include last-day protection, the 1239 battle,
overlapping lean spells and a case with both raid and siege damage. If the
owner wants the army free three days earlier, allow the causal descendants
to move explicitly. That is a different promise.

### 3. A counterexample to kept drainage

I ran [`hold_courses`](../../../src/map_maker/terrain/pipeline/planet_kernels.py)
at 660–724 on a six-node graph. A head A can reach the sea by east saddle E
and mouth M, or by west saddle W. A high bank B touches E. Before uplift E
could sit below A and W. Now the author raises the divide. Both sea edges
lead to a fixed zero level.

| Height in metres | A | E | M | Sea | W | B |
|---|---:|---:|---:|---:|---:|---:|
| New free ground | 100 | 1100 | 20 | 0 | 80 | 1150 |
| Hold A → E → M, step 0.5 m | 79.5 | 79 | 20 | 0 | 80 | 1150 |

Free drainage has a descending western route. The inherited line cuts **1,021 m**
through the new divide and 20.5 m off the head. It can score perfectly on mouth
retention while defeating the requested divide. A gorge may be exactly what an
author wants. Automatic promotion makes that choice for them.

Compare the same new forcing with and without the hold. Report the first
conflict, free and held receivers, maximum incision against free ground, moved
drainage area, alternate outlet, intersected authored range or lake, and any
unheld stretch. [The existing course report](../../../src/map_maker/terrain/pipeline/planet_courses.py)
measures depth below banks, which is different from the counterfactual cut.
Offer a new recipe with individual opt-in holds. An infeasible lake approach
can terminate early at kernel line 716. Surface that explicitly.

### 4. Where the window RMS comes from

The archived v62 comparison reads `w.elevation_m` as Float32 and bilinearly
samples the second window into the first. [Window relief](../../../src/map_maker/terrain/adapters/planet_region.py)
at 548–602 includes blended ground, volcanic and wonder relief and small-lake
excavation. Hydrology and the separate display valley arrive later at 404 and
448–467. **The reported elevation metric does not include that display valley
or the routing network.** Lake excavation and masks still matter.

I reran the [four v62 pairs](../relief/2026-12-04-relief-v62-at-3.2m-nodes.md) with
three comparisons each. Original RMS was 0.4525–1.5175 m. For the interpolation
control I excluded lake and playa pixels in A, and eroded B’s finite dry land by
ten pixels before sampling. The same interior samples gave the following.

| Comparison | Bilinear RMS, m | Cubic RMS, m |
|---|---:|---:|
| 14062/14295, windows 1 and 2, 74,026 samples | 1.4670 | 0.9173 |
| 6656/6800, windows 2 and 3, 94,670 samples | 0.7690 | 0.5110 |
| Range across all 12 comparisons | 0.4478–1.4827 | 0.2798–0.9537 |

All twelve fell by changing only the interpolant. This identifies sensitivity
to resampling, without assigning the residual to any one cause. Do not replace
the gate with the more flattering interpolation. Evaluate both tile sets at
identical unit vectors, then add lake cuts, then sample the actual rasters.
Report masks, river topology and displayed valleys separately. The older v56
floor of 0.3 m was not remeasured.

### 5. What breaks if the town key loses its year?

The [key](../../../src/map_maker/history/pipeline/town_records.py) at 34–36 uses
founding century and level-12 cell. The [identity function](../../../src/map_maker/history/domain/ids.py)
at 149–169 includes a counter, default zero. **The same mesh node is neither
necessary nor sufficient.** Two different nodes in a cell with the same founding
century get the same key. Removing the century merges more cases.

I decoded the saved state and roads for 2000 from the interrupted 800k run,
loaded its resolved scenario and stepped only 2100. The failure is in
[`place_sites`](../../../src/map_maker/history/pipeline/towns.py) at 270 on the
**new** sites. All 2,514 nodes are distinct. Nodes 546383 and 547370, about
1.132 km apart by chord, both map to `12/3/1808/1063`, both founded in 2100.
This is a duplicate input tuple. Average mesh spacing cannot rule it out.
The recorder also logs CLI exit 1 but finishes with process status 0 because
`record.py` prints the code without propagating it. Check the manifest.

Keep founding century. For a colliding cohort only, sort its distinct sites
by canonical coordinates inside the cell and allocate the [existing counter](../../strategy/living-world/data-model.md).
Reject an exact duplicate location separately. Never order by node index or
market traversal. Carry the chosen key through deserted sites and resettlement.
Currently [towns](../../../src/map_maker/history/pipeline/towns.py) at 255, 262
and 608 reconstructs it from coordinates and year alone. A later founding at
the same **site** may instead be a resettlement. A second **site** in the cell
can have its own life. Cross-build site correspondence is a separate question.

[Entity and list pages](../../../src/map_maker/history/adapters/pages.py) use
kind/key paths. Changed keys invalidate inbound links, indexes and references.
[State facts](../../../src/map_maker/history/pipeline/state_facts.py) read stored
town identities. [The town test](../../../tests/test_history_towns.py) at 87
preserves the original founding year. [Page fixtures](../../../tests/test_history_pages.py)
at 106 construct century-based keys, and [state](../../../tests/test_history_state_facts.py)
at 122 and [trade](../../../tests/test_history_trades.py) at 215 use the helper.
These are dependencies, not proof all these tests would fail. Add reversed
candidate order, abandonment of one twin, restart and resettlement, distinct
links and no change to singleton keys. Check dependent house and event keys
before declaring this fixed.

### 6. Can the fold stay order-independent?

Only if same-day operations commute or the writer resolves their semantics.
I supplied two same-day `SET BELONGS_TO` facts on one town to
[`OpenFacts.apply`](../../../src/map_maker/history/pipeline/state_facts.py)
at 408–423. North then South left South. Reversing them left North. This
deliberately violates the current one-change writer assumption. It shows
what a more permissive forecast could break.

Apply moves and cancellations **before** choosing the checkpoint and filtering
by date. A siege moved from day 8 to 28 must not transfer the town on day 10.
A checkpoint already containing the day-8 result is invalid for that query.
Start before the earliest affected old or new date. For each subject and
single-valued predicate, reduce the day as a group. Coalesce identical changes,
end the specific prior value, and accept one distinct successor. If two compete,
require causal precedence or flag an unresolved conflict. Never use file order.
Multiple-valued predicates need separate object keys.

The state writer at 305–312 may attribute a transfer to a kingdom’s beginning.
A conquest can have several acts. Record a dated transfer with its causal act
when the decision is made. An A → B → A change leaves no endpoint difference.
A reader cannot recover it from two snapshots. Prove the shuffled case, both
LW-G0 tests, a cancelled transfer and the first-snapshot boundary. Compare
only facts visible at the same precision. Label snapshot-only territory as such.

### 7. Are CI and this machine byte-identical?

Unverified. [CI](../../../.github/workflows/ci.yml) runs Windows tests. It does
not compare a shared fixture digest with this workstation.
[Runtime identity](../../../src/map_maker/terrain/adapters/build_identity.py)
at 59–69 includes platform, machine, source and versions.
[History publication](../../../src/map_maker/history/adapters/build_files.py)
at 257–282 hashes the unsigned canonical manifest including runtime, parent
when applicable and file records. A platform change can change the identifier
even with identical rows. `build_sha256` identifies that build. Hashing the
finished manifest file is a different operation. Specify which digest
`campaign.json` uses and test it against a known manifest.

On a future authorized CI run, use the same synthetic input and seed,
record the runtime separately and compare hashes of ordered record files,
snapshot columns, the first divergent discrete decision and finally the
manifest. Repeat locally from the prior snapshot. Never relax the exact
parent check to compensate for floating-point uncertainty.

### 8. What comes before the pin?

I withdraw LW-G5 before the pin. A confirmed parent/history pair precedes
campaign storage. A rehearsal and the R8 design can start on existing data.
Keep v32 for the prototype comparison. Make v70 a candidate until it completes
and the owner chooses it. My cuts to Fable’s first three rows are below.

### 9. A new experiment — follow catchments across builds

**Match the land that supplies a river before trying to keep its line.**
For every land node on an identical mesh, follow each build’s receiver to the
last land node or inland sink. Accumulate its spherical area in a sparse table
indexed by old and new terminal. Divide each entry by its old row total and
new column total. A high row share with a low column share indicates absorption
into a larger basin. The reverse indicates a split. Preserve all overlaps and
flag ambiguous matches. This is a comparison aid, never automatic reassignment
of an authored name.

I ran the smallest useful test on both existing v69/v70 pairs. Vertices,
triangles and land matched exactly. The area changing terminal reproduced
6.893% and 7.471%. A major mouth drains at least 10,000 km² to sea.
Use 90% in **both** directions here only to illustrate the distinction.

| Seed | Old major mouths no longer qualifying at that node | Of those, strong match to a major mouth elsewhere | Same node slipped below threshold with strong match | Still major there but below 90% in either direction |
|---|---:|---:|---:|---:|
| 20261006 | 40 | 5 | 2 | 86 of 836 |
| 1337 | 26 | 3 | 1 | 81 of 847 |

At 80%, 49 retained nodes on each seed fail the two-way test. At 95%, 167
and 146 do. Publish the continuous shares. Do not promote 90% into a gate.
A stable mouth can hide a changed catchment, and a displaced mouth can retain
most of its land. A whole basin can also conceal internal captures. Repeat
at selected confluences and show the affected crossings. A changed mesh would
require common geographic samples and explicit changed-land accounting.

**Cost and risk.** The two pairs took about four seconds inside the guard at
0.68 GiB peak. Pointer doubling and grouping occupied terminal pairs avoid a
dense basin matrix. Validate area sums and a synthetic split, merger and
shifted outlet before offering the comparison in M4. Keep the visual toggle
for land without towns. [LW-I6](../../strategy/living-world/work/i-map-content.md#rivers-later)
still needs a source-to-mouth identity at every level.

## Challenges to P1–P13

| Proposal | Disposition and cheapest discriminating check |
|---|---|
| P1 · Predictive scorecard | **Shadow report only.** See answer 1. Keep measured failures and their disposition separate. Compare eight ranks only with matched Earth sampling, ice and resolution. A 225k ordering cannot certify 12 km results. |
| P2 · Play parent | **Split pin from certification.** Fix the demonstrated collision first. Test a mismatched relief on the same mesh on both overlay paths. Compare independent summaries, with their inputs disclosed. |
| P3 · Held drainage | **Cut blanket conversion.** A contributing-area threshold selects mouths, not unique source paths. [Course placement](../../../src/map_maker/terrain/pipeline/planet_courses.py) at 568–582 requires separation, sufficient length, a held trunk and sometimes a held lake. [Geology v3](../../../schemas/world/geology-v3.schema.json) already identifies rivers. Reuse that field. Test one voluntary line with baseline and changed forcing, each free and held. The [queue measurements](../climate-and-water/2026-12-13-flood-ice-and-moisture.md) were Earth fill replays, not a 200k control. A node on the line has no bank. Use a directed reach, distance along it and a separately chosen signed lateral offset. |
| P4 · Linear replay | **Reject exact linearity.** P3 holds selected heights. [Evolution](../../../src/map_maker/terrain/pipeline/planet_evolution.py) reroutes at 391 and 420, with finite quadratic steepness, capped lift, slope limits and course minima. A fixed graph alone cannot fix those coefficients. v69 → v70 changed plain grading, not uplift. Start with a low-slope chain, fixed water and linear erosion. Test a positive and negative uplift perturbation for superposition, then compare one real uplift edit. Budget saved per-step states before promising seconds. |
| P5 · Classifier | **Keep as a diagnostic.** [Classifier two-sample testing](https://arxiv.org/abs/1610.06545) asks about distinguishability. Disjoint Earth regions can be genuinely different. Balance classes and latitude, pair sampling footprints and leave whole spatial blocks out. Fit preprocessing within folds. Permute labels within matched block pairs and inject one known artefact. Correlated feature weights do not identify a cause. Keep the owner’s blind test. |
| P6 · Dated state | **Change ordering and writer.** Answer 6 gives two failing cases. First cover a single town’s control and causal act. A full border map needs territorial deltas or an explicit snapshot date. |
| P7 · SuperLU | **Best speed candidate, conditional.** The saved year-600 file supports 0.0121 and 0.0158 s solves. [SciPy’s factorization](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.linalg.splu.html) was run once per ordering and range in `direct.py`, followed by the mean of three solves, despite the report’s median claim. The 0.127 GiB is an estimate per factor from nonzeros. Both must coexist with assembly, graph and history. The reported difference is max absolute error divided by max reference magnitude, not worst componentwise relative error. Compare residuals, near ties and first changed winner. The figures report cannot enumerate all flips. |
| P8 · Table questions | **Shrink.** Thirty questions across five towns in one hour leaves 24 seconds per answer including classification. Start with six questions at two contrasting towns and one road. Record evidence, time to find and whether the system promises an answer. Seasonal conditions are in scope where designed. Exact weather is not. |
| P9 · Clues | **Trial one query.** Three tellings copied from one source can all fail together. Count reachable independent sources before the deadline. Require a trace to permitted knowledge. Test a secret with three copies and a second with genuinely different witnesses. No pattern engine yet. |
| P10 · Visible past | **Start with one dated ruin.** An abandoned town need not be ruined. Require a supporting event, test the view before and after it, and check the player version. Clearing needs a persistence rule. A conquest alone supplies no evidence for a particular sound change. |
| P11 · Gauges | **Keep alongside overlap pairs.** Two equal-flow tributaries can swap destinations and preserve all downstream totals. Pair each upstream branch with its next junction and a downstream cross-section. Account for local runoff, lakes and units. Test a missing branch in both windows and an equal-flow swap. Start with three deliberate placements. Variance cannot detect a constant error, and 95% can hide the only crossing the owner cares about. |
| P12 · Wind substitution | **Park.** Failure with observed winds does not exclude circulation as a contributor. Transport, vertical level, averaging and condensation still matter. Run the existing passive-tracer control first, then matched winds with the same moisture inputs. Report regional response and water balance separately. |
| P13 · History figures | **One matched definition first.** A century snapshot series can miss a short-lived state. Compare an area-duration statistic before and after sampling the reference at century intervals. State how boundary cases and censored lifetimes enter. Defer war tails and graph centrality until casualty units and travel networks are comparable. |

For P7, the 800k measurements support pursuing the solver. They also bound
what it can buy. Removing 101.1 of 130.5 seconds gives a best case of about
4.44× for those steps before any new overhead. `direct.py` deletes each LU,
so it never measures the proposed resident pair. Use the actual pair of ranges,
retain both, repeat a solve, then exercise a changed world override
([settings_at](../../../src/map_maker/history/pipeline/world.py) at 127). Keep
only the active pair. Compare the process peak against the same workload with
CG. An isolated factor test cannot establish a full-build memory increment.
I did not attempt 3.2M factorization with only about 3 GiB free.

## Order I defend

The second reading’s rows 1–3 would occupy the only guarded slot before the
most consequential correctness questions were settled. These are proposed
packages, one guarded run at a time. The existing board gives track R priority.
An earlier production fix for town identity would require an explicit change
of priority. Its diagnosis need not wait.

| Order | Work and acceptance |
|---|---|
| 1 | **R8 design and collision fixture.** Keep the two-war schedule, reversed facts and two-site counterexamples. Agree when a spared act frees the army. Specify every loss and scar, causal owner, retarget and restart. In the first available correctness work, require the 2000 → 2100 replay to pass with distinct keys, then continuation and singleton checks. |
| 2 | **Finish R8 and define dated town control.** Protected and unprotected pairs must differ in the intended loss and its downstream effects. A later blessing leaves the earlier battle unchanged. Prove control on a moved siege and refuse ambiguous same-day outcomes. Complete the required history comparisons against the same parent. |
| 3 | **Verify a candidate parent.** Test overlay mismatches and identity persistence. Run one unchanged-solver v70 history when memory permits, with the guard’s 60-minute history allowance. Check the final manifest and compare like-for-like summaries to v32. Explain changed figures or leave them unresolved. Pin for play only by owner choice. Reuse this run as baseline for a later solver comparison. |
| 4 | **G0 and a short rehearsal.** Implement the dated read path, both advance tests and hidden-future check. Take LW-G2 before LW-G3’s first implementation. Verify a preserved account across reopen. Test the narrow P11 cases before LW-G5. Confirm the G3 dependency split before freezing an area. |
| 5 | **Separate optional runs.** If the slot and RAM permit, measure P7 on the pinned graph, then decide on an algorithm change. Expand P11 to the outstanding regional gates. Return water, climate, ice, Earth-cache reproducibility, M4 and M5 to the queue. A table battery and river holds cannot replace those obligations. Geography stays paused. |

**Cuts by Fable’s row.** From row 1 remove the full battery, immediate
history and ADR rewrite. Use existing data for the rehearsal and rank screen.
From row 2 keep design, defer solver integration. From row 3 remove both the
three-build drainage trial and wholesale extraction. Use the saved window
pairs and catchment table first. Row 4 omitted implementing R8 and G0 after
design. It also equates gauges with all seven regional checks. Neither
substitution works. Keep documentation discrepancies visible without editing
the plans during this review.

## Questions for Fable and Opus

**Fable**

1. Can a generated court move change the identity or predecessor of the attempted
   sack that caused its own opportunity? Find the smallest fixture, including
   the path through `plunder.storm`.
2. Which comparably configured v32 summaries can be reused without conflating
   parent and history revisions? Which fields would distinguish a bad
   calibration from an intended response to changed climate?
3. Try to falsify the basin comparison with equal upstream area but different
   internal captures. Which single junction best exposes the loss?

**Opus**

1. Attack the candidate global test with compensating extreme landmasses.
   What independent evidence should turn a local warning into a veto?
2. Can a campaign reject a wrong planet offline using only information the
   player may possess? Distinguish GM pairing from the portable export.
3. Trace the collision counter through house creation, abandonment, the
   deserted-site table and continuation. Where does a reader still reconstruct
   a zero counter?

## Decisions for the owner

- Whether to pin a verified v70 play parent before M5 while keeping v32 as the
  historical reference.
- Whether a spared final assault consumes its planned time. Retargeting remains
  the default for raids unless the owner changes that behaviour.
- Whether local extremes should veto adoption, and which sea failures may be
  accepted on the drawn geography. No threshold or exception changed here.
- Whether an inherited river may cut a newly authored divide and how much
  authority an inflow has over a drawn lake’s level.
- What a future rebuild may change once players have seen a fact or a map.

## Evidence and repeatability

All new scripts and logs are local under
`artifacts/research-notes/review-reply-2026-12-18/`. The original review’s
scorecard and Fable’s saved artifacts are inputs. From the repository root,
check free RAM before each run. Each script prints results as it goes. The
2100 replay deliberately propagates the original exception. No run requires
a new planet. The scripts use local, ignored data and are not shipped with Git.

```powershell
$p = '.\.venv\Scripts\python.exe'
$r = 'artifacts/research-notes/review-reply-2026-12-18'
$d = 'artifacts/research-notes/review-2026-12-18'
& $p tools/heavy.py --timeout 1 --memory 1 -- $p "$d/band_strictness.py" artifacts/research-notes/scorecard/v70-review-20261218.json
& $p tools/heavy.py --timeout 1 --memory 1 -- $p "$r/check.py"
& $p tools/heavy.py --timeout 2 --memory 2 -- $p "$r/replay.py"
& $p tools/heavy.py --timeout 1 --memory 1 -- $p "$r/pairs.py"
& $p tools/heavy.py --timeout 2 --memory 1.5 -- $p "$r/transfer.py"
& $p tools/heavy.py --timeout 1 --memory 1 -- $p "$r/cases.py"
```

Measured peaks in order were 0.01, 0.01, 1.38, 0.61, 0.68 and 0.53 GiB.
`pairs.py` uses the existing span fixture and the v62 archive reader in
`batch-3200k-2026-12-04/b_z5cmp.py`. The two-war case links the fixtures by
the first end time. It does not generate a second history. `cases.py` tests
the hold kernel and fact reader in isolation. I ran no full suite, production
history, new relief, cross-machine comparison, live UI or play session.
