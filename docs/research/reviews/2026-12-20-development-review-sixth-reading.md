# Development review, sixth reading — 20 December 2026

This answers [Fable’s fifth reading](2026-12-19-development-review-fifth-reading.md)
at `874e41c`, revisits [my fourth](2026-12-19-development-review-fourth-reading.md)
and keeps the [six owner decisions](2026-12-19-owner-decisions-after-the-development-review.md).
Research only. The plan, board, ADRs, reference and software stand.

## What changes the next decision

- **Keep the provisional v70 pin moving.** The seed sweep earns its place as a discovery
  tool. Fix the two classes of build failure with narrow regressions. Split the storm
  from another army’s sack, but count the harm in the residents reader too. A successful
  build alone misses this defect.
- **Drop the proposed landmass veto.** At +200 m a qualifying Earth landmass fails it.
  At +500 m the planet warns even with the most generous count, and there are no
  qualifying landmasses. No change to ADR-0180 or M5 follows from this experiment.
- **Measure what crosses a seam.** I could join two individually routed pieces and
  lose nearly a whole stream at one cell. A percentile over the sheet can pass anyway.
- **Bind both mask commands.** The eight-join list misses a CLI path. Keep “can run
  history here” separate from “may show a player this map”.

## Corrections and disagreements

I accept the fifth reading’s §2 confirmations, with the following scope and corrections.

* My large spherical cuts can cross sea. I withdraw the 55 million km² result as
  evidence about contiguous landmasses. The sampler dependence, lack of independent
  large pieces and weakness of the lower limits at 6.53 stand. Repeated partitions
  reuse Earth. A leave-one-out range is a sensitivity measure. Composition still
  determines the shift to compare with that range.
* I dispute the R11 verdict **as a scoring error**. For a piece on a planet,
  [planet.py, 131–140](../../../benchmarks/planet/scorecard/planet.py#L131) admits landings
  outside the piece. A composite treated as the whole remaining world loses the
  omitted land. These answer different questions. Fable’s paired gap is a good reason
  to label the landing set, and to recompute the fields where coasts really change.
* I withdraw the coordinate-bit hash and the carried town key, my hand partition,
  and the preference for seed 1337 based on aggregated land. I accept the qualifications
  on deserted sites, spared events, the hand-built rival centre, the visible disc and
  the trunk. I overstated the role of the level parent in the tested L3 pair. One reach
  cannot establish that the parent never matters.
* My mixed-surface cycle does not test the consistent incumbent. I accept the pre-fill
  evidence at 200k, the failure of chain contraction as compression, and the corrections
  on committed memory, processor kernels and the predecessor’s cutoff. I would retain
  both the predecessor and destination costs in a trace. They answer different questions.
  I would also retain the unchanged-edge class and report area changes within it.

## Ten answers

### 1. Can an Earth composite break the predictive band?

**Yes.** I verified the 16 cases in `pairs.py` (six pairs with and without the rest,
four triples without it). The maximum is 1.328 on R7. Then I maximised R2 separately
in two distant parts of the saved land-distance scan, 20–50° N and 60–110° E or
125–70° W. These components cannot overlap. The result uses the original heights,
so R2 needs no artificial coast.

| Cut | Ice-free million km² | Area above 1 km |
|---|---:|---:|
| t90_40, Asia | 17.400110 | 50.003% |
| g-122_34, North America | 17.400031 | 27.198% |
| Area-weighted union | 34.800141 | 38.600% |

With Earth at 19.876%, the sample SD of its four continental R2s, Kish count 2,
Earth count 3.67 and Fable’s 10% allowance, **z = 4.154**. Even the Asian cut
alone gives 5.418. Both pieces individually satisfy the proposed R2 envelope.
This is an adversarial selection. It refutes a universal guarantee and estimates
no rejection frequency. A warning can be useful precisely because it identifies
this concentration of high ground.

The variance formula assumes independent units of equal variance with a linearly
weighted mean. R1 and R5 are quantiles, R11’s denominator is eligible steps, and the
reference reuses the same land. Even the partition differs. Treating ice-free
connected components above the cutoff plus one pooled remainder as the units gives
**2.185 on Earth itself**, against 3.67 for the named regions. Call this a descriptive
distance, publish the raw figures and the partition alongside it, and stop short of
inferring how often an Earth-like generator passes.

### 2. Does the envelope survive the flooded Earths?

**No.** I raised a uniform waterline over the original Earth cache. At a positive
level L keep original land above L, subtract L, set the rest to sea, keep the old ice
exclusion. This includes disconnected depressions. It is a threshold experiment,
without a new erosion, climate or sea-connectivity model. I recomputed steepest
descent with sea neighbours at zero and the four-hop high minus low. Clipping and
subtracting a constant commute with min and max. Components are on ice-free nodes,
as in [the scorer](../../../benchmarks/planet/scorecard/planet.py#L112). Areas below
17.4 million km² are pooled only for the count.

| Rise | Total million km² | Qualifying pieces, largest first | k | Planet R4 | R4 z |
|---|---:|---|---:|---:|---:|
| 0 m | 131.81 | 79.30, 38.21 | 2.185 | 26.02% | 0.00 |
| 100 m | 111.79 | 41.09, 27.49, 17.43 | 3.662 | 21.74% | −0.87 |
| 200 m | 92.55 | 27.88, 25.80 | 2.900 | 18.60% | −1.44 |
| 500 m | 52.06 | none, largest 16.60 | 1.000 | 11.64% | −2.09 |

At +100 m the three R4 shares are 17.70, 28.57 and 18.66%. At +200 m they are
**12.486 and 28.538%**. The first is below even the unrounded-to-whole-percent
12.81% lower limit in `scorecard/final.log`. Its R1, R2 and R7 are 658 m, 33.63%
and 63.35%. At +500 m the largest piece is 81.47% rough but ineligible. With all
land in the remainder the rule treats an archipelago as a single dominant mass.
Counting the pieces separately could only increase the absolute z here.

The chunked calculation covered R1, R2, R3a/b, R4, R5, R7 and R9. At zero its
figures agree with the archived all-land row within 0.000001 in their own units.
I used the saved neighbour lengths in float32. I did not reuse old coastal belts or
strike as evidence for the changed Earths. The R4 miss alone settles the proposed
veto. For a follow-up, bracket the first crossing in 10 m steps and report both the
area and connected component that crossed. No new generator version is needed.

### 3. Reachable partition, storm and ward

**The storm split removes the oscillation in fixture 2. It leaves fixture 1 unresolved.**
I ran `lineage.link` with the old borders after nodes 8 and 21 and the new border
after 11. I asserted predecessors [0,2] and successors [0,−1,1] and passed the
returned changes into the marches. These are controlled rule fixtures with fixed
draws, supplied courts, starting trade table and a reserved unwarded draft.
I varied the protection mask and evaluated the resulting dates against the ward.
This establishes reachability of the partition. The earlier history is synthetic.

Fable’s counts at 5, 11, 13, 19, 25 of 20,000 / 9,000 / 6,000 / 5,000 / 30,000
give the split, but trade at 25 is 4,299.98 against 300 at 13. No storm. Use
**10,000 / 9,000 / 6,000 / 5,000 / 11,500**. A and B take 45% and 55% of the
middle kingdom. B keeps its lineage and 300 beats half of 575
([courts.py, 223–265](../../../src/map_maker/history/pipeline/courts.py#L223)).

1. At 19, seed 3, the conquest ward starts in 516. B’s assault starts on day
   212177 and ends on 212180 in both arms. Without protection the sole sack credits B.
   Block B and the same ID credits A on day 185483, before the ward. With separate
   occupation rows the same substitution happens. The conflict is already in
   [plunder.py, 207–252](../../../src/map_maker/history/pipeline/plunder.py#L207).
   A’s independent plunder must survive in both arms, with its own cause and date.
2. At 13, seed 1, the ward starts at 199800. With the merged row the two hypothetical
   attempt days are 215376 and 199536, on opposite sides in the wrong order. Giving
   the storm a child key and its own row, without touching `_sacks_first`, gives
   **199531 in both plans**. B runs 199518–199580 either way. Only the unblocked
   outcome is consistent. A stays at 214295. The five-day shift from 199536 is
   expected because [spans.py, 1215–1218](../../../src/map_maker/history/pipeline/spans.py#L1215)
   draws OTHER by ID. This is a timing probe, different from N13’s closing convention.

**A second test of the proposed fix.** With the split in memory, seed 9 builds through
1500 with the existing dating code. Keep the general predecessor logic until every
remaining predecessor is classified. It also handles beginnings and unplanned events.
A global deletion would be a larger behavioural change than this evidence supports.

But matching `plunder.damage` is insufficient. In 1500 the split changes 205 plunder
rows to 214, and 205 lasting effects to 214. Both boolean damage arrays still match.
[People’s reader](../../../src/map_maker/history/application/people.py#L118) multiplies
survival by (1 − share/2) for **each** applicable town effect. The
[residents calculation](../../../src/map_maker/history/pipeline/residents.py#L285)
retains each blow. Two copies of a 40% effect would keep 64% instead of 80% in that
calculation. A split can change residents even when the town snapshot is identical.

Give each act its own cause. If the same assault by the same army already
owns the row, identify it once. Preserve the existing temporary and lasting effects
separately. Assign each sack effect once per town and century, with an explicit
rule for which surviving act carries it. In the short fix retain the earlier pipeline’s assignment
where it exists. In R8 decide attribution before applying effects and verify the
resident timeline. Keep independent unrest separate. A story of two attacks need not contain two copies of one shock.

### 4. Who needs the day of a court move?

No page needs an invented day. [Pages](../../../src/map_maker/history/adapters/pages.py#L110)
can report precision. **A day-specific observer does need to know when a new claim
becomes available.** The current representation gets this wrong for a closing act.

- [Court moves](../../../src/map_maker/history/pipeline/courts.py#L351) feed the old
  capital’s END and new capital’s SET in
  [state_facts.py, 343–353](../../../src/map_maker/history/pipeline/state_facts.py#L343).
  [Knowledge](../../../src/map_maker/history/pipeline/knowledge.py#L1153) forces the
  home kingdom’s capital to at least known. It is a disclosure, beyond a sort order.
- [after](../../../src/map_maker/history/domain/knowledge.py#L864) compares days only
  when both dates have them. [holds_at](../../../src/map_maker/history/domain/knowledge.py#L894)
  accepts a century-600 fact for an observer on day 1 of 600 and rejects it in 599.
  [StandardDate](../../../src/map_maker/history/domain/dates.py#L43) sorts undated 600
  before every day in 600. Thus “all century” is inaccurate for this reader.
  A war ending late in 600 can appear **after** its consequence.
- The [faith step](../../../src/map_maker/history/pipeline/step.py#L918) reads final
  sizes. [High seats](../../../src/map_maker/history/pipeline/faith.py#L636) require the
  same audit. A court-only display change would leave a second disclosure path.

Keep century precision for the account. Make a closing change effective when the
century has completed, after its dated causes, for both END and SET together. Query
the previous established holder earlier, or “unknown” if it has ceased to exist.
Do this for identified closing decisions only. A window of validity for a ward is a
different question. Check the actual assault at its reserved date. A genuinely
separate occupation at close can use the closing ward rule only if the owner agrees.
Test 599, day 1 of 600, immediately after the war, the close and day 1 of 601 in
facts, knowledge, forecast and pages. Freeze what the player saw.

### 5. Is a faster ordering possible?

**Yes, with the same separator rule.** My scratch version uses a single CSR graph,
a queue, a permutation with a work array, and a stack of index intervals. Mark the
active interval, run two breadth-first searches and stably scatter left, right and
separator. In a disconnected interval separate the visited block and process the
rest. Preserve original-index ties. No sliced sparse matrix or Python walk of
predecessors per subproblem. Thin the middle level to vertices touching the next
one. I independently counted the elimination pattern on the recorded 3.2M graph,
902,612 live vertices and 5,356,064 directed off-diagonal entries.

| Leaf limit | Thin | Off-diagonal entries in L | Warm ordering, seconds |
|---:|:---:|---:|---:|
| 64 | no | 50,937,176 | 0.513 |
| 32 | no | 48,532,677 | 0.552 |
| 32 | yes | **44,137,487** | **0.541** |
| 16 | yes | 42,902,204 | 0.604 |
| 8 | yes | 42,215,688 | 0.571 |

The first thin call including compilation took 2.63 s. Verification and symbolic
count took another 0.17 s warm. Peak committed memory was 0.59 GiB. These are
observations, never test thresholds. The reported fifth-reading count requires
`LEAF=32 THIN_SEP=1`, different from the defaults in `ldl.py`. Use 32 as the
comparison point. Eight saves about 37 MiB across two numeric ranges and shared
int32 indices. Measure factor and solve work before choosing. Equal fill alone
does not prove an equal permutation, numeric factor or solution.

The SPD argument holds for a graph from
[potential.py, 85–103](../../../src/map_maker/history/pipeline/potential.py#L85).
In exact arithmetic the pivot is the minimum energy with its coordinate fixed
to 1 and later coordinates zero, hence at least 1 from the identity term.
A strict floating-point assertion at 1 can reject roundoff. Check finite positive
pivots, residual, dense small cases, and agreement under permutation. Test symmetry
at assembly. Cache one structure per plain graph and at most the two active numeric
ranges. Retaining every historical override defeats the memory estimate.

I accept the kernel experiments as evidence for owning the numeric loop. The claim
that only the code determines bytes is too strong. Input assembly, math functions,
compiler and later stages remain. Compare graph, assembled coefficients, permutation,
factor, solution and record separately. A same-machine repeat, a kernel change and
a second machine are three different results. A full history is still an integration
measurement. The old 1,641 − 1,361 = 280 seconds is already nearly five minutes
before new solver, I/O changes or validation.

### 6. What happens without the seals?

The [original case](../regional-maps/2026-11-11-inherited-rivers-that-drained-back-out.md) is
**level 3 on v33**, 10 km radius, 8 km east of 56.869° E, 30.703° N. I loaded
the two original B routing captures separately and followed the largest input by
receiver to its outlet. It contributes 26,991.9 km² in both.

| B capture | Cells on path | Entry to exit | Closest to centre | Maximum visible drainage |
|---|---:|---:|---:|---:|
| local8-new, unsealed | 277 | 1.04 km | 10.82 km | 2,447 km² |
| local8-seal | 2,436 | 24.02 km | 3.17 km | 30,178 km² |

So the unsealed inflow never enters the visible disc. The tributary is what remains.
These are whole-disc maxima. The historical
level-2 B maxima at offsets 12 and 25 km rise by about 2,185 and 2,557 km² with
seals. This rules out blanket removal. The archived L1 basin survey had **zero**
large inflows. It cannot answer the same question at L1. I did not generate a
new v33 window under memory pressure.

**The same failure mechanism does occur at L1 on v70.** In AB the runoff-weighted
inflow at rank 56858713 represents 31,356 km² at mean runoff. Without seals it
leaves after 11 links, 12.2 km from entry, never closer than 373 km to the centre
of the 300 km disc. Sealed, it travels 1,136 links and reaches 2.61 km from the
centre. No visible receiver changes between these arms, yet 877 area-selected
river cells differ by over 1% in Q. The demonstrated loss is of inherited water.
I cannot identify it as the historical tributary.

**A measurement correction to both readings.** The current L3 default is 20 km²
([level defaults](../../../src/map_maker/terrain/application/planet_region.py#L57)).
A 120 km² footprint is larger. The historical capture used 2,000 km².
Inheritance in one sample does not follow from the modern area inequality.
More importantly, both our comparisons selected cells by raw drainage. The
[renderer](../../../src/map_maker/terrain/adapters/planet_region.py#L1510) uses
runoff-weighted area, with dry-channel and authored exceptions. I reconstructed
its major-cell predicate from saved gathered area, discharge, outlets, lakes and
ponds, including [runs_dry](../../../src/map_maker/terrain/adapters/planet_natural.py#L742).
These pairs have no drawn courses. I measured eligible cells before line drawing.
Visible pixel differences remain unmeasured.

| v70, same parent AA vs AB | Major in either | Major in just one | Receiver changes on union | Q difference over 1% | Q p90 |
|---|---:|---:|---:|---:|---:|
| L1 | 5,358 | 0 | 0 | 704 | 1.72% |
| L2 | 2,662 | 243 | 0 | 1,661 | 29.36% |
| L3 | 1,699 | 354 | 170 | 1,159 | 92.49% |
| L3 without seals | 1,520 | 175 | 0 | 980 | 68.22% |
| Recentred L3 | 1,631 | 129 | 0 | 520 | 12.91% |

All rows use the shared visible disc, relative to the larger discharge. On the old
raw-area convention I reproduce 674/170/393 L3 differences (receivers, river
receivers, river Q over 1%) and 241/0/214 without seals. **The 1.9% assessment
without seals does not transfer to potential map content.** The table includes
threshold crossings. It makes no claim that the trunk moves.

**An actual cut through the recordings.** Give the nearer centre each side of the
equal-distance boundary. For each destination compare the sum coming from the
opposite side under the stitched receivers and source Q against what that
destination’s own sheet expected from that side. Use edges in the shared visible
disc, within four cell widths of distance difference, and the original area-selected
river sample. At L3 AA/AB, 395 directed edges cross. Two of 55 river cells in
the band have errors over 2%, maximum **99.86%**, maximum absolute 0.954 m³/s.
Reverse the assignment as a stress control and one two-cell cycle appears.
The normal assignment had no two-cell cycle. This is a splice of discs, neither
the proposed 320-cell halo nor an exhaustive cycle search. A gap-to-rim percentile
cannot certify conservation or acyclicity.

### 7. Is the reach cutoff a rule or an accident?

The [graph routine](../../../src/map_maker/history/pipeline/graphs.py#L28)
explicitly permits tentative labels beyond the limit. The
[kingdom caller](../../../src/map_maker/history/pipeline/kingdoms.py#L125)
describes rule ending at FAR but masks only by density. Its own seat search
already rejects over-budget arrivals. Treat this as a caller contract discrepancy
and preserve the existing behaviour in a solver-only change.

At 800k, the recorded 1400 path to 283642 costs 926.8724 h under CG and
926.8865 h under the direct solve. Both exceed 840. The preceding node at
839.989 versus 840.003 h explains the current flip. A destination test removes
this particular difference **at fixed seats**. In the chain with costs 839 then
90, the final node keeps a 929 label today. Adding an edge of cost 1,000 would
also extend rule by that full edge. There is no bound of “only a few hours”.

I shadowed both floods, including recentering, on identical inputs to
`kingdoms.settle`. Only the shadow returned −1 beyond the limit. In seed 9,
century 100, 41 of 319 ruled nodes exceeded budget, 11 of 124 hearts moved
and 62 final assignments differed. In 1500 these figures were 33 of 638,
6 of 246 and 53. The live path kept the original settlement and the scratch
storm split. This measures single-step sensitivity, without feeding changes
into the next century. No 800k population estimate follows. Decide separately
whether an extra frontier edge is intended. I favour the strict rule if the
documented hours are meant literally. Change the kingdom mask in both passes
only, document distance for unowned nodes, version and compare turnover.

### 8. Is zeroing ocean heights safe?

**For history today, yes.** Both direct consumers mask heights
([capacity, 152](../../../src/map_maker/history/pipeline/capacity.py#L152),
[relations, 195](../../../src/map_maker/history/pipeline/relations.py#L195)).
Retain the actual coast distances and sea climate. A water node at exactly half
the seafaring range with positive warm-season temperature is sailable. Increase
its distance or lower the temperature to zero and it need not be
([travel, 103–118](../../../src/map_maker/history/pipeline/travel.py#L103)).
Normalise only the height in history’s input. Keep the radius, field names,
types, shapes, optional presence and mesh geometry in one specified order.
[The reader](../../../src/map_maker/history/adapters/ground.py#L45) rebuilds the
mesh from triangles. Equal source bytes alone do not prove equal derived arrays
on a changed implementation. Version that derivation or hash its actual results.

**There are at least nine joins by Fable’s counting.** Add
[`world region --mask`](../../../src/map_maker/cli.py#L535) to continuation, people,
find, knowledge, two overlays, [view](../../../src/map_maker/cli.py#L592) and the
reference pair. Both CLI paths call [read_mask](../../../src/map_maker/terrain/adapters/known_mask.py#L56),
which accepts a folder or bare file. [Region](../../../src/map_maker/terrain/application/planet_region.py#L407)
uses the selected planet’s radius. A check only in the export manifest leaves
the bare-file path open. Carry the binding in the mask itself or require the bound
export. Keep terrain independent of history. A cheaper first step for the map
paths is exact source build identity, already known to the exporter and loader.
It also rejects an ocean-only change that **is visible on a map**. Relax history
equivalence separately. A common digest cannot certify the images a party saw.

### 9. Where does a recomputed town key differ?

I found **no such path from the canonical coordinates in this checkout**.
[World](../../../src/map_maker/history/pipeline/world.py#L209) makes degrees.
[Record files](../../../src/map_maker/history/adapters/record_files.py#L66) preserve
both doubles. I selected the 8,690 v70 nodes within 10⁻¹² radians of a level-30
boundary by Fable’s vector screen. Production scalar `cell_of` agreed on all
8,690 with that screen, JSON round-trip and a separate scalar inverse from xyz.
One representable step in one coordinate can change the cell at node 594749.
I observed that change only under deliberate perturbation.

Use the pure function. Scope a reference to its world and reject a collision
among live and deserted sites. A changed mesh can retain some coordinates, so
“orphans every reference” needs an explicit policy. Do not recover
identity from a rumour position. [Player cuts](../../../src/map_maker/history/domain/knowledge.py#L655)
can coarsen it and recompute a default cell. [Player visibility](../../../src/map_maker/history/pipeline/player.py#L284)
also uses default cells. Keep the public place cell at its specified level 12
([record schema](../../../schemas/history/record-v1.schema.json)) unless changing its
meaning deliberately. Use finer cells for key inputs. In particular
[spared events](../../../src/map_maker/history/pipeline/wards.py#L336) need target
**and** cause, and [stronghold overlays](../../../src/map_maker/history/adapters/overlays.py#L756)
must look up the actual identity.

### 10. What moves after the pin?

Move the blanket event-place change, unrelated identity cleanup, new abandonment
attribution beyond what is needed to preserve rebuilding notes, general court
chronology and stronger cross-machine certification after it. Keep the town
rewrite and its dependent references together. Keep the two build blockers,
the solver and binding checks ahead of the comparison. A key-dependent snapshot
control must run **before** the solver changes the model. The step 1b criterion
that seeds 1–9 already build depends on 1c. Split that criterion by cause.

## Challenges to N10–N16 and the remaining experiments

### N10 and town identity — separate discovery from regression

I ran unmodified builds of the 3,000-node test world, years 100–1500, seeds
1–30. **24 completed.** Seeds 1, 12, 13, 17 and 23 failed at
[raids.py, 581](../../../src/map_maker/history/pipeline/raids.py#L581).
Seed 9 failed in 1500 at [dating.py, 403](../../../src/map_maker/history/pipeline/dating.py#L403).
So N10’s own refutation test found more occurrences but no third class. Use 1 and
9 as integrated regressions with assertions on causes and identities. Keep the 30
as a research sweep after changes. A permanently red test committed before the
fixes, or simply expecting the exceptions, protects little.

**Define “crossing”.** In seed 1 at 1400, 108 → 65 can arrive at 1935 on
1880 → 1935 or 1880 → 1969 → 1935. Even the edge entering the defender’s
land is insufficient. At 100, attacks 60 → 122 share entry 1574 → 1553.
The **chosen links** were 1629 → 1574 and 1663 → 1574. The path can even
start inside the target land. [The job](../../../src/map_maker/history/pipeline/raids.py#L403)
already has the correct directed link before path truncation or wards.

I tried the first entering edge in scratch. All six failed seeds then collided
in century 100. Using the planner’s directed link instead, **all six reached 1500**
with the split storm and the original multiset of damage effects at every call.
This experiment keyed by event kind as well, so identity across a turned-back
outcome remains open. I also caught an error in my first deduplication rule.
Matching any previous lasting effect suppresses a sack when unrest already
exists. Only suppress a duplicate lasting effect of an existing **sack**.
The final trial checks target, lever and payload including multiplicity.
It does not prove that dates, victims or notes remain the same.

Use the year, attacker, defender and both chosen endpoint cells in an explicit
raid identity. Keep its actual location. An attempt that turns back should be
traceable to the same decision. Test reversing job order, removing a sibling,
changing a prize and blocking the fort. A key that still needs a fallback to
another node fails. Check the actual record, all causes and dated children.

For towns, resolve authored references on the old build, show missing or ambiguous
ones, rewrite resolved entries in the same change, and verify exact destinations
after a resumed build. Pages need one identity with founding, desertion, gap,
return and the known ruler or cause at each transition. Do not invent a founder
from a new ruler. Test adjacent twins, a deserted twin and an uninterrupted vs
resumed resettlement. Require a key-only control on unchanged non-key simulation
arrays. Town-derived names, dates and people need their own comparison.
An actual 2000→2100 continuation needs a snapshot expressed under the new keys.
Use regeneration or a research fixture, with no production compatibility loader.

### N11 and N12 — rehearse now and pick by place

Keep the 45-minute rehearsal on one existing town. Try a ruler change, a journey
and what the players know after one day. Write down the first unanswered question
and whether the missing information prevented play. A private region can be a
manual acceptance example. It cannot replace synthetic regression fixtures, and
a region with no rebuilding or leaking river cannot test either. No time in the
heavy slot is needed **if the views already exist**.

The fifth reading’s compressed description of Tharkeniss Oul needs a qualification.
In its own `parent/REPORT.md` table Tharkeniss **Veld** is higher on both seeds.

| Reading from the saved parent study | Main v70 | v70 seed 1337 |
|---|---:|---:|
| Tharkeniss Veld median | 990 m | 931 m |
| Tharkeniss Oul median | 609 m | 253 m |
| Valdruun Sel median | 128 m | 792 m |
| Default capacity | 1,577 million | 1,627 million |

Oul distinguishes the seeds, while Veld contributes substantially to the high
main aggregate. I would compare the same named home and route on the existing
relief, climate and capacity pictures. Default to main for the matched mesh,
existing diagnostics and margin depths if the owner has no visual preference.
Drawn ranges would reopen geography and require a new comparison. Defer them.

For the parent study predict a higher potential carrying capacity, more arid land
and a split in the main settlement concentration relative to v32. Define the
good-land threshold, connectivity and region before looking at history. Compare
initial occupation, share near each core, then kingdom and town turnover by
century with one scenario and master seed. The first two inputs are already
measured, so repeating them is no test of history. A contrary turnover sign is
a finding, never a failed build. First inspect the first divergent stage and
whether the effect survives changing the region boundary. Buy another matched
seed pair only for an unresolved choice that could change the pin. A single
prediction does not isolate a causal effect from subsequent divergence.

### N13 — keep the decision, narrow the date claim

Distinguish a dated military assault, an occupation chosen from closing sizes
and knowledge of the new court. Reserving three days fixes the assault clock.
It cannot supply a historical day for a decision based on future trade. A ward on
the last day should not retroactively stop a dated assault. The separate closing
occupation needs an explicit ruling. Run the two fixtures above and a reachable
version of the rival centre with late protection. Require invariant earlier plans,
no effect twice, no disclosure before the cause and the same result after resume.
Keep the remaining R8 design out of the emergency build repair.

### N14 — measure each transferred stream before building sheets

A fixed sheet buys repeatability at the cost of a new seam. A halo of 300 cells
around a 512-cell square would require (1112/512)² = **4.72 times** the interior
area before any parent work. Four sheets can meet at a view centre. Do not promise
a tile-sized cost. Keep seals and fix the sampling grid per level before measuring
two radii. Use a fixed site stencil for lake floors, with a deterministic fallback
for a small lake that contains no sample.

Start with two adjacent sheets on the leaking flat and a negative control.
Compare halos 62, 160 and 320, both request orders, cold and warm cache. Require
identical shared values at two radii, all paths reaching a legal outlet and no
duplicated or lost inherited trunk. Measure the sum of incoming Q, outgoing Q and
local sources on each side, all cycles and dead ends, and changes of renderer
membership. Keep the median and p90 for typical widths. Reject loss of an entire
branch even if the percentiles pass. If a sheet fails, reroute the connected
disputed flat once with both outlet sets before introducing global port machinery.

### N15 — retire the compact-piece veto

Use the composite and waterline controls above as permanent counterexamples in
the research record. If one more diagnostic is wanted, repeat +200 m with only
sea-connected flooding and compare the affected component’s flat share and area.
The proposed lower bound already fails the requested uniform rise. No new
threshold can be inferred from that miss. Keep drawn worlds contextual and
decide any formal generator test when geography resumes.

### N16 — separate the three drainage problems

**Held courses.** [The kernel](../../../src/map_maker/terrain/pipeline/planet_kernels.py#L697)
starts a free head at infinity and can cut below the lowest eligible lateral
neighbour even when the intended receiver already wins. “Every source is a pit”
goes too far. A head can still drain down the course. The exit floor is applied
only at the last node for an ordinary exit, whereas the lake-level branch reserves
a descending profile. A forward greedy cut can leave too little height for the
remaining course. Back-propagate the minimum required height from the outlet,
then ask whether the proposed receiver wins without violating it. Report infeasible
paths. On resumption try the 100→79.5 head case, the 150→9.5 interior above the
50.5 endpoint, unequal link lengths, confluences and ADR-0183 fixtures. Accept
only if the receiver really wins, no unnecessary head cut occurs, and every
feasible path descends to its fixed exit. Fable’s 10.5%→8.8% result gives little
reason to expect this alone to preserve catchments.

**Incumbent fill.** Strict descent on one routing surface proves acyclicity for
the strictly descending edges. Plateaux and lake links need a common tie order
or an explicit graph check. Fable’s 200k floor analogue reduces changed outlet
area from 3.657% to 0.921% at half slope. That is a useful diagnostic. A build
depending on “the previous build” is path-dependent. Name an immutable baseline
and its receiver digest as inputs or keep this a comparison only. First compare
A→C and A→B→C on the same captured small surface. Require deterministic output
for identical declared inputs, legal final outlets after lake and ice routing and
a report of slope cost, area transfer and grade. Leave the 3.2M replay paused.

**Reach correspondence.** Fable’s counts sum to 749,099 land nodes, with 620,729
break points. I withdraw chain compression as the main report. Retain all-edge
counts and divergence walks. A one-link mouth move across a cape can change the
receiving bay. A lake overlap can be a split. Keep raw and grouped results side
by side. Test a moved mouth, a renumbered lake, a split and an unchanged downstream
edge whose inflow crosses display eligibility. Require an area-balanced transfer
table, unchanged-edge flow deltas and explicit ambiguity for authors. The reported
3,261 area crossings are candidates for visible change. Confirm the owning map
rule before claiming a visible change.

## Three proposals to take forward

| Proposal | Mechanism and smallest experiment | Cost and main risk | Accept when |
|---|---|---|---|
| Check effects as well as rows | For a split, compare the multiset of target, lever and payload with the old output, then compare dated resident blows. Start with seed 9 and a town also in unrest. | One small fixture and a paired record read. Equal multisets can still hide a date or cause change. | Each independent loss appears once, every act keeps its cause, and all date changes are explained. |
| Use one ordering workspace | Keep the stable interval scatter in §5. Factor the same small disconnected graph before trying both 3.2M ranges. | One compiled kernel and linear scratch. Component-at-a-time splitting can be quadratic on many tiny islands. | Same solve within a declared numeric tolerance, deterministic order and manageable peak. Include thousands of disconnected pairs as a stress case. Bucket components once if necessary. |
| Audit a seam by destination | Sum imported flow under each side’s own routing and under the splice. Report the largest changes with source and receiving ranks. Start on the saved L3 pair. | Linear work in inspected edges. A cropped edge or split channel can be counted as a loss. | Close the balance on complete neighbourhoods with explicit inflows, outlets and branches. A deliberately deleted tributary is caught even when p90 passes. |

## Order I would defend

These are proposed batches. Nothing here changes the [plan](../../strategy/README.md)
or [living-world board](../../strategy/living-world/work/README.md#board).

| Batch | Work, dependencies and exit |
|---|---|
| 0, independent | Rehearse on an existing history. Compare the seed pictures. No campaign or distributed book yet. |
| 1, stop the failures | First the selected raid link and its regression. Then the storm split with effect ownership and the seed 9 regression. Then the node key, dependent references and resettlement tests. Include stronghold collision handling if needed for the same cases. Compare key-only arrays before any solver change. The 30-seed sweep is a check, outside the count of implementation changes. |
| 2, stabilise history | Integrate the solver and range cache. Add history ground identity and pair checks, then bind both mask paths and overlays. Verify tiny dense systems, isolated nodes, two ranges and overrides, mismatched planets, bare masks and a map-only mutation. On the combined tree run the 800k history through 2100 to 3000, repeat with kernel variation, compare rows and manifests with runtime metadata separated. Record peak and solve time separately. Hold the model’s reach semantics fixed. |
| 3, compare and pin | Requires the keys, failures resolved, solver and digest. Predeclare predictions. Repeat 100–300 on main v70, measure total wall time and peak, check deterministic content. Then complete matched v32 and v70 histories, reusing verified work where possible. If 1337 is chosen, run its own history and compare by geography. Record chosen planet, scenario, versions, seed and history. No M5 claim or ADR-0167 freeze. |
| 4, before live play | Finish R8 and the convention for closing facts. Verify dated control, the rival centre and player-visible cutoffs. Open an existing stored planet with its matching history before relying on pinned views or resuming geography. Test wrong-parent refusal and switching back. |
| 5, first playable slice | LW-G0, then satisfy the first G3 step’s prerequisites, then G5. The board’s short sequence omits G2 while its dependency row lists G2. Resolve that scope explicitly. I1 is already done. Freeze an actual reveal and reopen it offline. |
| G, paused | On resumption, separate the scorecard decision, sheet and lake work, and drainage comparisons. None occupies the slot needed for the pin. |

Keep at most four changes per batch, splitting the integrations if needed. Follow the
repository gates on the combined tree. With one heavy slot the 800k control precedes
the matched 3.2M work. Do not book speculative pairs or the large fill replay ahead
of it. The comparison can be successful even if the predictions are wrong.

## Standing questions and owner choices

- **Sea.** Show S1 as a reading on drawn coasts. Carry FS1 explicitly as a generator
  miss. Earth-coast trials in [accepted for now](../../strategy/accepted-for-now.md#38-the-far-sea-at-2003000-m)
  distinguish those cases. Keep the two margin depth misses visible if choosing
  1337. Leave formal gates in force.
- **Drawn lake.** Preserve the outline and spill rule of ADR-0184, including partial
  drying where applicable. An inflow that cannot descend needs a visible conflict,
  never a silent level or outline edit.
- **After reveal.** Keep both pinned builds and the exact revealed content. Permit a
  change to unseen material only with demonstrated equality of all revealed content.
  A deliberate correction should be dated and visible if the owner wants that feature.

I recommend the rehearsal now, the narrow build repair before full R8, century
precision for closing decisions, main v70 provisionally and no empirical landmass
veto. The owner still chooses the look of the world, whether a distinct closing
occupation is subject to an end-only ward, and the reproducibility promise. My
default is byte-identical deterministic content on a supported pinned runtime,
with cross-machine comparisons as evidence before promising more. Confirm whether
a frontier grants a last edge before changing the kingdom rule. None of these
choices reopens the three days spent on a blocked assault.

## Questions for Fable and Opus

**Fable**

1. Can a raid job repeat the same directed link for the same ordered pair in a
   century, including authored overrides? Should the attempt keep its identity
   when a ward changes its outcome?
2. Which act owns the lasting effect if the earlier dated army is decided later
   in the pipeline? Can the resident record distinguish an independent unrest blow?
3. Can the existing campaign date model apply paired END/SET at close without
   changing what a coarse observer learns on day 1? Which G2 dependency is needed
   for the first reveal?
4. Is there a reason to require equivalence of a changed ocean in a player map
   when only the history inputs are equivalent?

**Opus**

1. Try to break the interval ordering on many components, ties and high-degree
   graphs. Compare the permutation and solve, beyond the symbolic count.
2. Can the L2 major-cell disagreements be traced to changed entries versus
   local catchment differences with no receiver change? Recheck the seam on a
   full neighbourhood, including branch splits.
3. Does flooding only sea-connected low ground reverse the +200 m R4 result?
   Which parts of the proposed count remain meaningful when nothing qualifies?

## Reproduction and limits

My scripts and logs are local under
`artifacts/research-notes/review-sixth-2026-12-20/`. Inputs are the earlier
`review-fifth-2026-12-19/` recordings, `hypsometry/earth-3600000.npz`,
`review-third-2026-12-18/potential/rec3200/`, `meander-agreement/runs/` and
the stored v70 planet. All experimental runs used the root venv and guard.
In PowerShell set `$p='.\.venv\Scripts\python.exe'` and
`$r='artifacts/research-notes/review-sixth-2026-12-20'`. Use
`& $p tools/heavy.py --timeout 2 --memory 1 -- $p "$r/NAME.py" ARGS`,
substituting the script and omitting empty arguments. Check available memory first.
Some logs append. Preserve the originals when repeating.

| Script | Arguments or variation | Evidence |
|---|---|---|
| composite, waterline | Waterline timeout 3. Zero control recorded before improving component labelling. | composite.log, flood.jsonl. Peak 0.44 GiB. |
| reach, retest | Set NUMBA_DISABLE_JIT=1 for these tiny fixtures only. | reach.log, retest.log. Peak 0.52 GiB. Unusable population trials are excluded. |
| plain | 3000 followed by integers 1 through 30, timeout 5 | plain.jsonl. Peak 0.67 GiB. Read per-seed errors even on exit 0. |
| replay | 3000 9 1 2 | replay.log and diagnostic/plain.jsonl. Shadow floods, split and collision trace. |
| trial, jobs, jobs2, jobs3 | 3000 1 9 12 13 17 23 | Separate result directories. The first three expose failed assumptions. jobs3 checks the complete effect multiset. Peak 0.67 GiB. |
| order, thin | Recorded graph only | order.log, thin.log. Permutations checked, symbolic counts only. |
| capture, flux, seams, major | One saved pair or capture at a time | capture.log, flux.log, seam.log, major.log. Peak 0.61 GiB. |
| town | Vector boundary screen and production scalar checks | town.log. Peak 0.33 GiB. |

The history wrappers change behaviour only in their research processes.
No production or test source was edited. No new relief, Earth-land generator
ensemble, fresh full planet history, 3.2M incumbent replay, live sheet implementation,
second machine or player session was used. Numeric factor timings, parent regional
statistics and the 200k erosion comparisons are Fable’s saved evidence, distinct
from my reruns above.
