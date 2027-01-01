# Development review, fourth reading — 19 December 2026

The [six decisions](2026-12-19-owner-decisions-after-the-development-review.md)
stand. This answers the [third reading](2026-12-18-development-review-third-reading.md)
at `e80258e`. It changes no rule, threshold, plan, board entry or ADR.

**Build the node key, the parent check and the compact solver together. Then run the
two histories.** I would offer the owner seed 1337 first for a world with more even
continental elevations, and the main seed for a conspicuously high large
continent. The histories must still be compared before the provisional pin.

## What I verified and what changed my mind

- I withdraw the cohort counter and the frozen schedule in my
  [reply](2026-12-18-development-review-reply.md). Removing a neighbour can reassign a
  counter. A raid needs new travel time. The three days spent at a final assault
  remove one timing dependency, but the storm loop survives them.
- Fable is right about the five failing Earth pairs, the ownership of a merged sack,
  the missing height check in both overlays and the head cut. I reproduced the
  grouped 5.785% outlet change on the main seed. I would drop the proposed correction
  by continent count, and I would not infer the feasibility of an incumbent fill
  from equal erosion inputs.
- The 800k window result does not generalize. On v70 **even identical routed
  elevations can give different receivers**. Conversely a main channel can agree
  closely while nearby smaller rivers disagree by almost their full flow.
- The compact solver is ready for an integration experiment. Fable's saved 3.2M
  timing measured one range with both triangles. I measured both ranges together
  with one triangle each. Neither measurement is a full history build.

## 1. Why Earth fails its own scorecard

### What the bands measure

I used the 3.6M Earth relief cache without generating terrain. I ran
[`load_earth`](../../../benchmarks/planet/scorecard/earth.py),
[`continents`](../../../benchmarks/planet/scorecard/regions.py) and
[`relief_figure`](../../../benchmarks/planet/scorecard/relief.py) on the same fields.
The only acceleration reused the same spatial tree for the same mesh. All 48
continent values reproduced the archived figures exactly. For composites I restricted
both origins and destinations of continuity steps to the retained regions, as in
Earth's omission test. For individual pieces a step could land anywhere, as for a
landmass. The cuts neither create coastlines nor rerun erosion.

Holding one continent out of the landmass comparison gives **4, 7, 0, 4** misses
among the nine gates for Eurasia, Africa, North America and South America. The
range of three observations routinely drops an extreme. Here several measures
also describe the same terrain. One high region moves three nested height shares.
The counts cannot be interpreted as independent tests.

Earth has 131.81 million km² of ice-free land in this cache. The four boxes cover
123.75 million. **The other 8.05 million stay in every leave-one-out reference.**
Their median height is 246 m, only 0.87% exceeds 1 km and 0.20% is broad high
ground. Restoring that same area to each pair gives a useful controlled comparison.
E, A, N and S denote the four regions in the order above. Dashes mean no gate missed.

| Pair | Million km² before restoration | Misses on pair alone | Misses with other land restored |
|---|---:|---|---|
| EA | 84.12 | R9 | — |
| EN | 77.16 | R3a, R3b, R7 | — |
| ES | 72.39 | R3a, R3b | R3b |
| AN | 51.36 | R1, R3b, R9 | R3b, R9 |
| AS | 46.60 | R3a, R4, R9 | R3a, R4, R5, R7 |
| NS | 39.63 | — | R2, R9 |

All four official omissions pass by construction. Omitting the residual as well
makes two of the four triples fail (ENS on R3b and ANS on R9). The smallest pair
passes alone. EN's share above 2 km drops from 7.62% to 6.90% across an upper
bound of 7.57947%. This is ordinary dilution. For a share, adding area B changes
the result by B's fraction of combined area times the difference in shares.
Medians, conditional slopes and continuity have different denominators or ordering.
A common multiplier based on two versus four large continents misses even the
direction of these changes.

### Equal areas and different places

I drew 32 centres by ice-free area without replacement (seed 20261219), then took
the closest ice-free nodes by spherical distance up to each requested area. The
last cell is whole. These are nested geographic samples, sometimes across water.
They describe spatial variation within one Earth. They are poor substitutes for
independently formed continents.

| Million km² | Median elevation range, m | Cuts missing any regional gate / 32 | Largest absolute N6 score among gates | Effective coverage |
|---:|---:|---:|---:|---:|
| 17.4 | 163–962 | 22 | 5.71 | 6.88 |
| 20 | 177–826 | 18 | 4.82 | 6.04 |
| 35 | 289–557 | 11 | 2.30 | 3.41 |
| 55 | 271–523 | 3 | 2.06 | 2.09 |

For node area w and multiplicity c across the 32 cuts, effective coverage is
`32 Σ(w c) / Σ(w c²)`. This gives 32 for disjoint cuts and one for identical
cuts. It estimates independent support for area means under uncorrelated cell
noise. Spatial dependence and nonlinear statistics prevent interpreting it as
degrees of freedom. N6 uses the departure from the four-region mean divided by
`sqrt(sample variance + (0.1 × Earth)²)`. No random cut breached 6.53. A separate
deliberate cut at 90° E, 33° N, 17.4 million km² gives a 985 m median and 49.46%
above 1 km (R2 score 5.90). Absence of a breach cannot validate a tail probability.

The next table gives the across-centre standard deviation at the smallest and
largest areas, the median paired change as a cut grows from 17.4 to 55 million
km², and Spearman correlation with area-weighted mean absolute latitude at two
fixed areas. Units are metres for R1, slope ratios for R5 and R6 and percentage
points elsewhere. The correlations are descriptive.

| Measure | SD small | SD large | Change | ρ at 20 | ρ at 55 |
|---|---:|---:|---:|---:|---:|
| R1 median | 179.75 | 62.65 | −10.36 | −.16 | −.54 |
| R2 >1 km | 10.79 | 4.38 | +.38 | .02 | .09 |
| R3a >1.5 km | 7.05 | 3.19 | +.47 | .33 | .38 |
| R3b >2 km | 5.65 | 2.67 | +.90 | .19 | .38 |
| R4 flat | 5.10 | 2.25 | −2.24 | −.47 | −.67 |
| R5 slope p90 | .0071 | .0039 | +.0006 | .27 | .64 |
| R6 steep | .0027 | .0010 | −.0007 | .36 | .63 |
| R7 rough | 11.46 | 6.82 | +.95 | .39 | .62 |
| R8 low rough | 4.79 | 2.18 | +.47 | .33 | .49 |
| R9 broad high | 7.30 | 2.39 | +1.32 | −.06 | −.65 |
| R10 flat coast | 3.97 | 1.11 | −.35 | .09 | .40 |
| R11 continuity | 10.47 | 4.19 | +.94 | .39 | .56 |

Area reduces scatter everywhere, by different factors. Location still matters.
Two 20-million-km² cuts at mean absolute latitudes 43.31° and 43.55° put 32.05%
and 19.62% above 1 km. I chose that pair after looking for a large contrast.
Attributing the residual to tectonics would require a setting variable we did
not measure. The demonstrated causes are spatial concentration, composition and
applying a narrow set of omissions to a different sampling question.

### Rule I would defend (question 4)

Keep N6's three questions separate. For a drawn world, even a single continent,
print levels, denominators, raw Earth differences, the omission range, each large
landmass and comparable area cuts. Show how much land was excluded. Warn on misses.
Keep the proposed 6.53 flag as an extreme case for inspection only. Reserve vetoes
for demonstrable contradictions such as impossible nested shares, or an explicit
owner limit. Four boxes cannot calibrate a rejection rate. The reference file
remains binding for today's formal certificate.

For comparing versions, use common independent seeds on Earth's land, predeclare
the loss and unacceptable regressions, and show each paired result. Five wins out
of five give a one-sided sign probability of 1/32 only with a prespecified direction,
independent non-ties and no optional stopping. For assessing a generator, use ranks,
CRPS and joint distance with a spread report. With eight draws rank has only nine
positions. Spatial variation within Earth cannot by itself set a maximum variance
across generated planets. Keep the ensemble paused.

**Next test.** Repeat with disjoint regions grown over land adjacency and a shifted
set of centres. Retain the size comparison only if dispersion still contracts and
publish the exceptions. Require exact recovery of Earth, the four omissions and
the pair table before using any new report. No band change follows from this sample.

## 2. Carry the town's node (question 1)

**Break it first.** I found no rule requiring two towns on one node. The
[site selection](../../../src/map_maker/history/pipeline/towns.py) at lines 239–288
offers both live and deserted sites to the market rule, moves a returning site out
of the deserted set and emits a resettlement. The owner settled continuity even
across a change of people. The failure is in representations of a node.

- A row number survives neither a reorder nor a change of mesh. A level-30 cell
  also admits distinct points. Longitudes 10 and 10.0000000001 degrees at latitude
  10 give the same `30/0/656175559/657978034` in
  [ids.py](../../../src/map_maker/history/domain/ids.py). This is a constructed
  counterexample, well below observed spacings. Jitter provides no lower bound
  ([planet_mesh.py](../../../src/map_maker/terrain/pipeline/planet_mesh.py), 58–90).
- I tested the first 60 bits of SHA-256 over a dedicated `town-node@1` domain,
  a zero separator and the three stored little-endian float64 coordinates, signed
  zero normalized. Use the existing base32 representation. Read the stored vector
  directly, never a round trip through longitude or a display point. Reject
  nonfinite coordinates and duplicate keys for unequal sites. The short hash is
  still finite. Never resolve a collision by order.
- All 800,000 v68 nodes had distinct keys. Nodes 546383 and 547370 in
  `12/3/1808/1063` gave key numbers 234463196072497303 and 170409778493428970.
  All 3.2M were unique on each of v32, v70 and v70-s1337. The main pair shared
  every key, the alternate seed shared none. This is a key experiment. The
  production 2100 failure remains. Exact bits deliberately sacrifice continuity
  under remeshing or coordinate drift. Even a coincident point on an unrelated
  world must not import a note. Resolve references within the bound world.

**Carry once.** Create the number on first founding. Keep founding year as data.
Read the existing snapshot `town.identity` in `TownTable.of` and add a parallel
uint64 vector to `DesertedSites` and its columns. In `place_sites`, select by node
from the live and returning rows in the actual order of `kept`, then append new
keys. Do not zip independently sorted tables. Copy the original key, founding and
peak into and out of desertion. Validate unique and disjoint live/deserted sets
at snapshot boundaries. Let `Sites` supply identities to
[step.py](../../../src/map_maker/history/pipeline/step.py) at 465, damage, spared
assaults, growth and output. Remove the reconstructions at towns.py 255, 262,
521, 587 and 608. Resolve a court's old seat against the previous table and the
destination against current sites. The old seat may just have disappeared.
[people.py](../../../src/map_maker/history/application/people.py) already reads
identity at 77–83. Its check at 145 is for a planet used by a circle.

**Related defects and scope.**

| Consumer | Evidence | Proposed contract |
|---|---|---|
| Stronghold | [strongholds.py](../../../src/map_maker/history/pipeline/strongholds.py) 286–288 and 323–341 use build century and cell. [overlays.py](../../../src/map_maker/history/adapters/overlays.py) 756–761 overwrites by cell even across centuries. | Carry the construction's identity from node and original construction episode through raids, reuse and abandonment. Look up by identity. Test two neighbours and a later replacement at the same place. |
| House | [houses.py](../../../src/map_maker/history/pipeline/houses.py) 163–196 resets the counter per kingdom. | Include the founding kingdom and predecessor or initiating event in the origin, preserve a continuing house's stored key. Test two courts in one cell and two successions. Audit kingdom origin stability before relying on it across edits. |
| Events | [ids.py](../../../src/map_maker/history/domain/ids.py) 195–203 uses kind, century, cell and first participant. [raids.py](../../../src/map_maker/history/pipeline/raids.py) 567–581 walks the path to avoid reuse. | Use the actual cause and actors plus a stable distinguishing route or act where needed. Keep the true entry point. Fail indistinguishable duplicate causes explicitly. |
| Players | [player.py](../../../src/map_maker/history/pipeline/player.py) 283–302 removes known cells from the hidden set. | Keep level 12 for geographic precision. Authorize entities and facts by identity. Compare exports with and without a hidden neighbour. A shared cell alone does not demonstrate a disclosed name. |

**One-off rewrite.** Before switching, resolve every typed reference against its
original scenario and completed history, including deserted sites. Build an old ID
→ exact node → new ID table and follow dependent event, person, reveal, note,
ward, region and override references. Recompute dependent identities from their
causes. Compare the resolved target, location, episode and recipients in the new
build. A key-dependent draw can remove the expected target. Report missing or
ambiguous targets for review, never assign the nearest. Generate reviewed copies
of private inputs, keep originals and completed builds intact. Update tracked
examples, schemas and fixtures in the same change. The example
`town-g104rprpjz48` occurs in the data model and R8 work notes. It is not evidence
of an actual private ward to rewrite. No compatibility reader.

**Page and notes.** Show a single timeline with founding, last known occupants,
desertion, the empty interval and each rebuilding, with dates at recorded precision,
causes and people or polity only when supported. Show “rebuilder unknown” when
the record gives only a site. Never infer the builder from the next holder.
Keep authored notes intact, interleave generated dated entries and let a note
point to a particular episode. Redact each entry independently for players.

**Next test and acceptance.** Replay 2000 → 2100 with regenerated keys, then
remove one twin, shift the other's founding, desert, save, reload, resettle under
another people and move the court. Require one page, both episode events, only
the intended ward and notes, identical resumed and uninterrupted rows and no
player difference from a hidden twin. Rebuild any affected rule's identifier.

## 3. LW-R8 with the three days spent (questions 2 and 3)

### Three paired fixtures

These are synthetic rule chains from a supplied realm change through the dated
record. I supplied the partition and its previous ownership independently of
the helper that grows the starting town table. The cases establish a failure
at the war rule's input boundary. They do not measure how often a generated
lineage reaches it. They run the real marches, plunder, damage, growth, court, storm, draft
assignment, predecessor gathering and dating code. Inputs include controlled draws,
a 30-node line, the calm span settings from the dating tests and 360 days per year.
Absolute days below use `year × 360 + day − 1`. I used the unprotected assault
draft in both arms to reserve the three days. I evaluated ward coverage with
`Wards.towns_at` on proposed days. Today's whole-century step does not implement
this scheduler. The first two cases enumerate both possible outcomes, so a failed
fixed point cannot be hidden by choosing an iteration limit.

**1. One ward, two armies, one town.** In a partition A marches 5 → 13 → 19 and
B takes the capital 19 from 25. Seed 3, conquest ward from year 516 on 19.
A's plunder falls on day 185483 before the ward. B's assault falls on 212177
inside it and B ends on 212180 in both arms. With no ward the sole sack
`event-24r6x5fn5fjb` names B on 212177. With the ward it names A on 185483.
The two dates survived in the plans, but the row cannot report both.
[plunder.py](../../../src/map_maker/history/pipeline/plunder.py) 204–252 chooses
one blame, giving the capital sack priority.

**2. A storm that makes its own war wait.** Same partition, seed 1. This time A
plunders 13. B takes both 19 and 13, then moves into 13 (trade target 550 against
500 at home and 400 at 19). Only 13 has a conquest ward, starting in 555
(day 199800). B's capital assault on 19 still costs three days.

| Hypothesis about the storm at 13 | B waits for | B span | B's attempt at 13 | Ward on that day | Contradiction |
|---|---|---|---:|---|---|
| Happens | A, ending 214305 | 215358–215420 | 215376 | Yes | Must be blocked |
| Blocked | Nobody | 199518–199580 | 199536 | No | Must happen |

The second date is the counterfactual `sack_dates` for the same key and B plan.
The surviving A row is dated 214295. The move-in is **off B's path** and gets
`OTHER`, a day drawn within the plan, not the siege's end
([spans.py](../../../src/map_maker/history/pipeline/spans.py), 1196–1218).
[plunder.storm](../../../src/map_maker/history/pipeline/plunder.py) 266–319 gives
B the merged row. [dating.py](../../../src/map_maker/history/pipeline/dating.py)
344–355 adds A as B's predecessor. Fable's loop is real and can move a war by
decades. Keeping the three days alone cannot fix it.

**3. The rival centre.** Prior demand at nodes 5, 13 and 25 was 22,000, 16,000
and 9,000. Freight cost was 0.35 hours per link. The model gave seat 5 about
47,000 second-order demand. Raise only 13 to 35,200. A subjection by arms
targets 5 in year 529, day 166. A ward starts in 520.

| Arm | Plain trade target at 5 / 13 | Court record | Army ends |
|---|---|---|---:|
| Unprotected | 1,100 / 4,408 | Moves to 13 in **511**, no cause | 190608 |
| Protected | 3,748 / 1,760 | Stays at 5 | 190608 |

This uses a generated previous order table. Damage reduces the initial advantage
in [towns.py](../../../src/map_maker/history/pipeline/towns.py) 485–516, then
[markets.py](../../../src/map_maker/history/pipeline/markets.py) 572–613 reallocates
trade. The rival clears the threefold hurdle in only one arm.
[courts.py](../../../src/map_maker/history/pipeline/courts.py) 330–356 emits a
causeless move that the hash may place too early. Previous sizes would ignore
a real reversal here. More starkly, an old seat of 1,000 and a prize formerly
worth 600 but now worth 50 pass a stale half-size check even if a live rival
is worth 900. That last example is arithmetic, not an incidence estimate.

### A design that preserves both economic rules

Keep one economic sack per town per century and keep the comparison of current
plain trade targets. Separate **attempt dates** from the **settlement of loss**.

1. Plan wars from real causes only. Reserve the existing final assault interval
   before checking protection. Store the attempt separately from the success flag
   used for the siege account. Neither harm nor aggregation may add a predecessor.
   Keep the existing maximum march chance and single draw. Retain the winning
   army's provenance and a deterministic tie order. A second army does not get
   a second draw. Keep distinct capital, march and raid attempts with their own
   day, cause, target and ward kind.
2. On each proposed day read control and protection, including same-day priority.
   Preserve attempts as dated details on the war or turning-away record. The
   single economic row links to those details and attributes immediate damage
   once and lasting loss once. A later cause must never be attached to a row
   dated before it. Give the aggregate a closing date, with effects effective
   on their source days. Consumers such as `people._blow`, pages and the facts
   fold must read each effect once at its effective date. Do not let this summary
   enter `_sacks_first`. A stable attempt outside the ward keeps its date.
3. For raids, [raids.py](../../../src/map_maker/history/pipeline/raids.py) 486–505
   already ranks by log value plus keyed Gumbel. Retain that ranking. On a
   refusal, consume the visit, route to the next feasible untried prize, charge
   travel and check again on arrival. Respect the remaining span and stop on
   exhaustion. Only the unfinished raid itinerary can change. Replace a global
   top-k mask with this bounded walk. Test two consecutive refusals.
4. Calculate plain targets once from realized harms as now. Choose capitals and
   move-ins with today's size rule. Date size-driven moves at the close, after
   all inputs. A new court's occupation of a captured town is a closing act
   attributed to the taking, **never an extra assault backdated into the war**.
   Check its conquest ward then. It can add the existing lasting scar once,
   downstream of plain targets (towns.py 518–541). If the assault already supplied
   that loss, charge nothing twice. A held final assault cannot be replayed as
   the same attack under another name. Finish growth and snapshot once.

This changes the timing and representation of an occupation. It avoids N5's
additional economic sacks and stale trade test, at the cost of teaching readers
about effect dates. If the owner requires the move-in itself inside the war, use
a trade calculation frozen at the taking with only earlier harms. That costs a
trade solve per distinct decision date and needs explicit same-day sequencing.
I would cut that alternative. The closing design requires no yearly simulation.

**Next test and acceptance.** Run the three cases through the proposed record
reader, plus the [LW-R8 gates](../../strategy/living-world/work/r-rework.md#lw-r8-harm-checked-on-its-day).
Require the same war dates, no predecessor from a loss, no earlier court change,
the day-99 ward exactly once, and identical replay. Check the duration of a
crossing lean spell separately. Hold unrest at century precision where it has
no date. Compare unwarded before/after builds on one parent and seed for unique
plundered towns, sizes, court losses, union breaks, faith changes, sacked-once
share and recovery after one to three centuries. Explain every changed economic
case before adoption. I measured the fixtures, not a population turnover series.

## 4. Window water (question 5)

### Twelve windows on v70

I loaded the main 3.2M parent once per script. I selected a steep inland river
segment with large discharge, from node 1768072 to 1769669, elevations 408 to
389 m over 20.77 km. A is centred at 147.381041° E, 6.074762° S. In A's local
equidistant plane B is shifted by (0.25, 0.07) radii and C by (−0.07, −0.24).
Radii are 300, 25 and 5 km, each 512 pixels square. One tile worker, shared
scratch cache. Cell sizes are 1,217.67, 90.51 and 19.03 m. All pairs compare
the visible discs, excluding the routing halo.

**Heights.** Capture each call's actual context in
[compose_window](../../../src/map_maker/terrain/adapters/planet_region.py) 383–408.
First reproduce the stored window exactly. Evaluate the first recipe at the
second's unit vectors. Bare heights and heights with floors recomputed on the
same pixel set were exactly equal in every comparison. The stronger check holds
each site's finite minimum from its own original disc during evaluation
([planet_small_lakes.py](../../../src/map_maker/terrain/pipeline/planet_small_lakes.py),
225–229). Where no native sample supplied a floor, the harness leaves the
evaluation minimum in place. The counts below are detected differences, not
a bound for unsampled basins. Each height pair had 147,991–173,218 common points.

**Water.** Join by world rank, verify identical xyz and convert receiver indices
back to ranks including the outlet sentinel. Compare discharge in m³/s, not a
pixel colour. River sample follows the third reading, positive routed land and
area above 2,000, 200 or 20 km² respectively in either window. For nonnegative
quantities the relative difference uses the larger value as denominator.

| Level and pair | Own-floor differences / max m | Different receivers / shared | Different river receivers / rivers | Area median Δ % | Q >1% apart, % | Q median / p90 Δ % |
|---|---:|---:|---:|---:|---:|---:|
| 1 AB | 2 / 6.221 | 0 / 160103 | 0 / 2796 | 0 | 27.8 | 0 / 2.48 |
| 1 AC | 1 / 6.252 | 0 / 162094 | 0 / 2813 | 0 | 19.3 | 0 / 3.33 |
| 1 BC | 1 / .032 | 0 / 137950 | 0 / 2227 | 0 | 25.4 | 0 / 5.24 |
| 2 AB | 0 | 0 / 201907 | 0 / 1607 | 1.33 | 48.2 | .43 / 4.95 |
| 2 AC | 0 | 0 / 203457 | 0 / 1703 | .98 | 81.0 | 1.39 / 20.43 |
| 2 BC | 0 | 0 / 173781 | 0 / 1478 | 2.03 | 97.6 | 2.07 / 24.96 |
| 3 AB | 57 / .01194 | 674 / 182763 | 170 / 777 | 1.75 | 50.6 | 1.68 / 95.73 |
| 3 AC | 58 / .00111 | 657 / 184110 | 7 / 940 | 4.02 | 78.5 | 4.04 / 97.35 |
| 3 BC | 57 / .01084 | 557 / 157279 | 0 / 651 | 5.85 | 76.8 | 5.83 / 94.91 |

The routed z values agreed exactly at every shared cell. Recentring level 3 on
level 2's fifth A gauge gave three more pairs with **zero** height differences
and **345, 401 and 464** receiver changes respectively, none on the selected
river cells. The first two contexts had zero small-lake sites. A site-floor
repair cannot by itself remove this failure. The claim in
`planet_region.py:854–862` about same-size cells is too strong.

**Gauges.** Ten evenly spaced transverse sections cover ±44% of the shorter of
edge length and radius. Search 0.60 radii either side for the strongest forward
crossing in A. Freeze the ten distinct source ranks and read those same ranks
in B and C. Repeat the search independently to check channel association.
The planet stores node Q, not a sub-edge gauge. I used upstream Q 4,598.39
constant along that edge and report downstream Q 4,691.80 as context.
These are ten related readings on one river, not ten independent basins.

| Level | Median fixed Q in A / B / C, m³/s | Departure from upstream planet Q | Largest placement span / maximum Q at a gauge |
|---|---|---|---:|
| 1 | 4403.2 / 4482.1 / 4404.7 | −4.25 / −2.53 / −4.21% | 1.76% |
| 2 | 4662.1 / 4653.9 / 4727.8 | +1.39 / +1.21 / +2.82% | 1.57% |
| 3 original | .327 / .338 / .314 | Wrong branch, no valid trunk comparison | 17.65% |
| 3 recentered | 4709.45 / 4711.48 / 4710.93 | +2.42 / +2.46 / +2.45% | about .05% |

At level 3 the straight planet line missed the trunk inside the search strip
even though the discs contained flows above 4,710. I retained that failed match.
I repeated A/B/C at 147.384774° E, 6.045140° S using the level-2 fourth-to-sixth
gauge direction. Each of the 30 trunk readings then lay between 4709.3 and
4711.6 m³/s. This is a plausible spatial match. Only a source contribution
trace could certify it. The parent comparison includes local supply, intervening
tributaries and discretization. It is not a measurement of lost volume alone.

### Make the routing boundary independent of the camera

The [level parent](../../../src/map_maker/terrain/pipeline/planet_levels.py) 103–125
already reroutes a patch with incoming planet rivers. Then `window_flow`
(1092–1155) changes crossings, walls and seals with the viewing circle. Even a
perfectly matched interior slope can inherit a different upstream area or spill
path. This identifies two mechanisms. Their individual contributions to the
counts remain unmeasured.

**Design.** Take flux from the level above and route within fixed child domains.
A wider camera-relative circle merely relocates the error.

1. Key each domain by parent identity, regional version, detail level, world grid
   resolution and fixed spatial address. Fix the routing resolution separately
   from rendering. Give every child cell a unique owner and evaluate neighbours
   in a halo. Request all intersecting domains, then crop. A halo supplies local
   elevations. It cannot certify the spill of an arbitrary closed depression.
2. Start with one parent catchment segment between two junctions. Partition the
   parent's supply into incoming directed edges and local contributing area.
   Map an edge to a single ordered child crossing, shared by producer and
   consumer. Use actual parent runoff-weighted flux and physical area separately.
   Subdivide local supply by overlap and local runoff, normalized to that parent's
   local budget. Never add upstream area again for cells represented by an entry.
   Account for branches, lake losses, closed sinks and storage explicitly.
3. Solve inside a fixed drainage unit with declared exits. If a spill or a
   returning path spans units, resolve the connected depression with its
   neighbours or contract it into one unit before accumulation. A shared
   boundary table must give one direction and one flux per crossing. Require an
   acyclic dependency order after lake contraction. Report infeasible ports
   rather than cutting a compulsory gorge. Leave the parent unchanged.
4. For a small lake use a deterministic site-oriented stencil in physical metres
   covering its warped footprint, including its centre and refining towards
   candidate minima. Evaluate the pre-basin field on complete tile support at
   fixed resolution with the actual inclusion predicate. Cache the minimum by
   site, parent, level and field settings. Include all intersecting sites,
   including those centred outside the window. Combine overlapping digs by the
   existing maximum. No recursive evaluation of neighbouring dug floors.

**Smallest experiment and acceptance.** Replay AB with a fixed parent patch and
moving reach, then a fixed reach with moving parent, then both fixed. Compare
inflows, filled elevations, spill exits and first differing receiver. Add one
closed depression crossing a domain boundary and a partly clipped lake. Require
exact heights, receiver ranks and Q under changes of placement, request order
and cache state on the same grid and runtime. For level 2 I propose zero
placement spread and conservation to numerical roundoff at matched control edges
after local inputs and losses. Use 5% as an investigation flag for a spatially
matched main-stem median against the planet, never a universal cell tolerance.
A missing or switched branch fails correspondence separately. Measure retained
domain size and latency before extending this to a world. No regional fix ran.

## 5. Provisional play parent

The [scorecard](../../../benchmarks/planet/scorecard/reference.toml) values below
come from the archived v70 run. L1 and L2 here denote the two large landmasses,
in scorecard order. Climate shares and exported river counts come from each
planet manifest.

| Reading | 20261006 | 1337 |
|---|---:|---:|
| Planet median, m | 371 | 379 |
| L1 / L2 median, m | **638 / 301** | **383 / 473** |
| L1 / L2 above 1 km, % | 32.0 / 11.3 | 20.5 / 16.3 |
| L1 / L2 rough, % | 51.9 / 31.4 | 41.4 / 43.6 |
| L1 / L2 broad high, % | 14.78 / 1.56 | 6.18 / 5.84 |
| Planet continuity at 400 km, % | 42.66 | 43.16 |
| Arid climate group B, % | 33.87 | 32.01 |
| Exported river features | 1289 | 1352 |
| Shelf / far sea 200–3000 m, % | 5.92 / 6.41 | 4.71 / 6.09 |
| FS4 / FS5 median depth, m | 511 / 1706 | 535 / 1724 |

**Choice.** Main gives a high, rough first continent and a much lower second.
Its 638 m median is 144 m above the highest of the four references (Africa,
494 m), yet falls within the observed 20-million-km² Earth cut range. Those
cuts illustrate concentration of relief, not a validation of that continent.
1337 gives more comparable continents and a higher second one. The table cannot
show local variety or ease of travel. River export cutoffs differ in discharge
(211.87 and 207.79 m³/s), and the mesh changes. Feature counts cannot establish
a better river network. I lean to 1337 for the smaller imbalance unless the
high continental interior is wanted. Show the same coast, major routes and two
settlement areas on the existing maps before deciding. Never transfer town
anchors between seeds by row number.

### Ground pairing and study protocol

The GM and player overlays at `adapters/overlays.py:256–279,393–415` check a sample
of positions. N2's four arrays detect a height change, but a different discharge
or climate can leave all four equal. [History's ground reader](../../../src/map_maker/history/adapters/ground.py)
52–70 also reads radius, coast, water, climate and optional basin and basalt data.
Use a versioned digest of exactly those inputs including presence, names, ordered
shape, dtype and canonical stored bytes. Compute from the verified serialized
arrays, not pre-export float64 heights. Include the frame, preserve the original
build hash as provenance, and let the history reader derive this digest for the
existing parents without editing either planet. Check both overlays and export.
A public planet digest is appropriate only while twins share that public planet.
A masked map needs a digest of its visible content. Test a one-height mutation,
a water-only mutation, an absent optional field and equal data with new runtime
metadata. Do not weaken the ordinary [same-planet comparison](../../../benchmarks/history_reference/report.py)
at 352–371.

1. Freeze one code fingerprint after the key, digest and solver. Preserve v32 as
   prototype reference. Verify inputs, mesh, scenario including rewritten targets,
   settings, rule identifiers and runtime. Use history seed 20261118, centuries
   100–3000, two fresh directories. Change only the parent binding from v32 to
   main-seed v70. Use identical scenario content, no unresolved references.
2. Run serially. Verify completed manifests, first and last snapshots, identity
   uniqueness, record references, finite outputs and continued-build equivalence.
   Save separate summaries and compare them as a parent study. One success alone
   is a smoke test. One pair is a conditional contrast, not seed variance or a
   pure relief effect. Climate, rivers and downstream choices can all move.
3. Report by century and in aggregate. For kingdoms, wars, raids, leagues and
   sacks include population, capacity, eligible towns, coasts, provinces and
   exposed border pairs. Compare per-exposure rates, plus plunder recovery,
   court loss, broken unions, faith change and repeat sacks. Stratify by state
   size and frontier exposure. Show numerator, denominator and unmatched cohorts.
   A changed hazard can reflect a changed mix of towns. Trace the first divergent
   driver before blaming calibration.
4. Accept for provisional use only after both finish, every invariant holds and
   material shifts have an explanation or a recorded owner decision. If choosing
   1337, run that parent with the same seed and code too, on a scenario with
   explicitly resolved sites, before relying on its history. Label it a separate
   mesh comparison. Extend to 20261119 and 20261120 on both main parents if the
   decision depends on a fragile contrast. No M5 certificate or format freeze.

**Cost.** Two full guarded histories are the minimum. Budget the first at up to
an hour and re-estimate the second from its timings. Check available memory against
the integrated peak first. The solver timing below cannot price the rest of the
pipeline. No study histories were generated this round.

## 6. The held course cuts its own head (question 6)

The effect is in [hold_courses](../../../src/map_maker/terrain/pipeline/planet_kernels.py)
at 696–723. At a free head the initial upper bound is infinite. Its lowest
eligible off-course neighbour can set the bound. There is no length argument.
I extended the earlier graph by a neighbour across the divide with an alternative
drain 0.2 m below that neighbour. The original course is 100 → 1100 → 20 m,
with another bank at 120 m beside the head. No lake constraint.

| Added neighbour, m | New head, m | Next course node, m |
|---:|---:|---:|
| 130 | 100 | 99.5 |
| 80 | 79.5 | 79 |
| 25 | 24.5 | 24 |

For equal edge lengths the 80 m neighbour now sees a 0.5 m drop to the course
against 0.2 m towards its old drain. Capture is possible even before another
erosion step. Resolution changes how often and how far, not whether the kernel
does this. I accept Fable's 200k intervention as a stress test. Its direct path
injection bypassed placement checks, so 521 m at p99 is no forecast for every
drawn river.

**Next test.** On an existing voluntarily descending line compare free, held and
one protected divide. Record head cut, first captured neighbour, area transferred
and lake and exit feasibility. Keep the drawn course explicit. Report required
excavation and conflicts before adopting it. A feasible unmodified line should
remain unchanged in the control. Reject blanket preservation if any unrelated
basin is silently reassigned.

## 7. A downhill incumbent can create a cycle (question 7)

**Erosion.** For equal upstream computations v69 and v70 must produce the same
pre-fill field. In [planet_ground.py](../../../src/map_maker/terrain/pipeline/planet_ground.py)
426–496 every climate pass reads `result.run.elevation` before the single
`fill_basins` call. Commit `dfd8487` changes the plain grade below 300 km² in
[planet_forcing.py](../../../src/map_maker/terrain/pipeline/planet_forcing.py)
1078–1089. It enters the flood at 1134, after erosion. Both archived pairs have
equal authored inputs, settings, stage seeds, xyz, triangles, land, erodibility,
steady and pulse uplift, runoff weights and basin depth arrays. The runtime
records differ in source identity. The completed archives omit `eroded_m`.
I can establish the dependency order, not a byte comparison of those historical
intermediates. The filled surface cannot be uniquely inverted.

**A cheaper attempt to falsify the proposed mechanism.** On each fixed mesh I
reused the third reading's node areas and closed-lake grouping. For changed
receivers with dry source and two dry land successors, try the old edge if both
descend in v70's serialized elevation. Then require in addition that the old
edge points forward in one upstream-first topological order of the v70 forest.
This is a sufficient cycle guard and rejects some legal edges. These are
counterfactual receiver arrays in memory, not new reliefs or a replay of the fill.

| Quantity | Main | 1337 |
|---|---:|---:|
| Changed receiver nodes | 41,605 | 43,174 |
| Dry candidates / both downhill | 39,896 / 35,596 | 41,912 / 37,131 |
| Nodes reaching cycles on unrestricted substitution | **408** | **1,026** |
| Old edges kept with order check | 23,498 | 24,550 |
| Land changing grouped outlet, baseline → ordered | 5.785 → 5.313% | 5.585 → 5.212% |
| Newly wrong / recovered nodes against old terminal, ordered | 177 / 3,742 | 145 / 2,923 |
| Ordered, old slope >90% of new slope, outlet change | 5.675% | 5.498% |

The existing graph follows a **filled routing surface**, with special treatment
of depressions ([planet_evolution.py](../../../src/map_maker/terrain/pipeline/planet_evolution.py),
165–207). Mixing downhill edges on exported terrain with that graph removes
the common descent guarantee. The median old/new slope ratio among downhill
candidates is .782 and .776. Many old routes have a real gradient disadvantage.
Expect trouble where small non-delta tributaries reach competing saddles on the
plain, especially when a shallower head grade changes the preferred spill.
Keeping an old feasible exit there can defeat the change the grade was meant
to make. A changed downstream path also moves whole subtrees at once.

**Next test.** If geography resumes, capture each version's pre-fill array
independently and compare their hashes and first differing node. If equal,
run the two grade functions on those same bytes. Compare the
new flood with and without preferring the incumbent among equal feasible spill
costs, enforcing descent on that same surface. Group closed lakes and report
both restored and newly displaced area. Require no cycles, unchanged plain
figures and Fable's proposed <1% change before pursuing it. The ordered proxy
misses that target by a wide margin. I would park it.

## 8. Reach comparison without a size cutoff (question 9)

Threshold-free **change detection** is possible on a shared mesh. Persistence
of a named river is a different decision. Use all land nodes and every directed
edge. Keep an explicit terminal for each mouth and group each closed lake before
comparing outlets. For lakes whose footprint changes, compare footprints and
list their splits or mergers instead of equating numerical lake IDs.

On the main pair my all-node cross-tab has 676,026 unchanged local edges with
unchanged grouped outlet, 31,468 unchanged edges whose outlet changed farther
downstream, 29,551 changed edges with the same outlet and 12,054 changing both.
These four disjoint classes sum to 749,099. They avoid labelling every upstream
cell a local reroute. At sea this uses the last land node as terminal, so a change
only to the offshore successor needs a separate mouth-direction flag.

Contract maximal common directed chains between a junction in **either** graph,
a changed edge, an endpoint or an authored anchor. For a divergence follow
each branch to first reconvergence, an exit or another changed junction. Attach
old/new direct contributing areas, shared nodes, source transfers and line
distance. List divergent patches linked by shared endpoints and retain the
many-to-many transfer table for captures. A switch of dominant tributary alone
is a separate ranking change. Use area to sort the report, never to decide
whether an edge exists. A zero-overlap shift stays unresolved unless a shared
anchor supports it. No silent snapping across meshes.

**Next test.** One linear forest pass plus a sparse transfer table. Run the
equal-area tributary swap, neighbouring capture, split, merger and mouth shift
from the third reading, adding an unchanged graph and a tributary exactly at a
former display cutoff. Require complete edge accounting, source-area conservation,
no false local change below a capture, and identical classes at every display
cutoff. The cross-tab is measured. Chain contraction and anchor resolution are
designs.

## 9. Solver and decision margins (question 8)

The distinction in N7 matters. In the archived `potential/compact.py` lines
100–117 the solver keeps L **and** U. Its symmetry check at 154 is guarded by
fewer than 500,000 live rows. The saved 3.2M solves report 15 hours only.
I used the recorded v32 graph and both density vectors, assembled both ranges
and retained both compact factors in one process. Each system had 902,612 live
rows, zero asymmetric entries, equal row and column permutations, unit L
diagonal and positive D. I copied CSC L, diagonal of U and one permutation,
released SuperLU, then solved via L, D and L transpose. Seven timed repetitions
after warm-up agreed byte for byte within each case.

| Century | Range, hours | Median seconds | Relative residual ‖Ax−b‖₂ / ‖b‖₂ | Max absolute difference / max absolute SuperLU result |
|---|---:|---:|---:|---:|
| 1000 | 15 | .0707 | 2.35e−13 | 3.54e−15 |
| 1000 | 100 | .0733 | 1.64e−11 | 5.55e−15 |
| 1900 | 15 | .0702 | 3.76e−13 | 3.32e−15 |
| 1900 | 100 | .0718 | 4.04e−11 | 3.74e−15 |

Factor plus copy took 3.03 and 2.91 s. Arrays total 0.677 GiB. Committed
memory went from 0.877 to 1.614 GiB after both copies, **6.528 GiB peak**,
2.424 GiB peak working set. The sums of solve medians were .144 and .142 s.
This supports F1. N7's residual does not cover the wide solve. “Direct” still
has floating-point error. Key by the actual plain graph, ordering, weights,
range and numeric implementation, not range alone across worlds. Retain the
current treatment of isolated nodes. Start with build-local reuse and bounded
replacement on range overrides. No on-disk factor cache yet.

**Instrument in consequence order.**

1. [Kingdom flood](../../../src/map_maker/history/pipeline/kingdoms.py) 125–141.
   Record slack to the path-cost cutoff, the first two distinct owners' arrival
   gap, and separately near potential minus `least`. The latter alone misses a
   reach failure. At the default 0.5 cutoff, the live rows within absolute
   1e−9 / 1e−6 / 1e−4 numbered 0 / 0 / 18 and 0 / 0 / 15 in the two recordings.
   No threshold classifications changed against SuperLU.
2. Seat selection and recentering (113–120, 147–164, 191–199). Record the
   contested candidate's score difference, spacing slack and capacity margin.
   The 482 close pairs in Fable's 800k check are adjacent in **sorted score**
   (`potential/margins.py:73–84`). They may be on different continents.
3. [Border classification](../../../src/map_maker/history/pipeline/relations.py)
   225–236. Count thin-border crossings that would actually change the answer
   after the sea, divide and river alternatives. Then instrument the 3× seat
   and 0.5× move-in tests in the court fixtures.

Collect counts, units, minimum signed slack and a few witness IDs per decision
type. Skip full per-node logs. A keyed winner inside an epsilon **changes the
rule**, including for unequal values. Even exact ties change output if the old
priority differed. Version those decisions separately. Pairwise approximate
equality is nontransitive.

**Next test.** Replay the recorded 1400 divergence at node 283642 from the
800k study with competing path costs logged. Demand an explanation of the first
changed winner, identical output with diagnostics disabled or enabled, and
repeated fresh factorization and restart checks. Compare one integrated 3.2M
history against its memory budget. A second runtime is still needed for a
cross-machine claim.

## Three standing questions

1. **Sea misses.** Carry S1, FS1 and, on 1337, FS4 and FS5 visibly with a
   provisional play pin. Keep the current formal result. I dispute explaining
   FS1 away with the drawn coast. The [December sea study](../sea-and-coast/2026-12-05-sea-depth-refit-and-relief-v68-builds.md)
   reports 5.85–7.31% on eight Earth-coast floors, all below 7.48%. Treat drawn
   shelf area as context. Keep FS1 as a generator problem alongside FS4 and FS5
   on Earth land. Next separate submerged continental ground from age-bearing
   ocean and compare their contributions. Require an explicit accepted exception
   or compliant evidence before claiming certification.
2. **Drawn lake level.** Preserve the authored outline and the final lowest
   eligible rim as spill datum. Incoming rivers change the water budget and
   outlet cut within that constraint. Distinguish the full-pool boundary from
   a climate-limited waterline. Retain the explicit always-full option and its
   warning in [ADR-0184](../../adr/0184-drawn-lakes-are-cut-below-their-lowest-rim.md).
   Test a dry basin, a through river and a high inflow that cannot descend into
   the lake. Report an infeasible grade rather than moving the outline or silently
   lowering the rim. This is separate from the procedural small-lake floor.
3. **Seen facts and maps.** Freeze delivered facts, geometry, labels and dates
   for the campaign. Keep the exact parent and revealed map data. Permit a
   rebuild of derived views when the previously delivered content is identical.
   Hidden futures can change only behind an unchanged witnessed past. Otherwise
   offer a new world or a deliberate owner correction with its effective date.
   A later reveal must still join the old visible boundary. Test by changing a
   hidden tributary, regenerating an adjacent view and comparing the player's
   earlier export, after removing irrelevant packaging differences.

## Batches and dependencies (question 10)

Nothing requires a full history before the compact factor experiment. C1 is a
dependency of the study, not of the algebra. Do not share one algorithm bump
between unrelated rules. Keep one heavy worker and at most four changes per
batch. The following order is a proposal for the [plan](../../strategy/README.md)
and [board](../../strategy/living-world/work/README.md), neither of which changes here.

| Batch | Work in order | Exit |
|---|---|---|
| 1. Foundations | C1 carried site keys and reference rewrite, C2 digest, F1 build-local solver. Capture related identity failures in fixtures. | Twin/restart and overlay mutation cases pass. Both ranges repeat on the integrated graph, added retained arrays under 1 GiB, summed warm medians below the proposed 0.25 s target, peak measured with the world loaded. Fix any identity blocker before using the pair. |
| 2. Parent | Freeze batch 1. Run F3 main pair, inspect differences and show both v70 seeds. Add the alternate arm if selected. | Completed comparable records, named explanations for shifts, owner selects provisional parent. Preserve the old reference. |
| 3. Causality | C3 common calendar and first snapshot rule, R8 attempt schedule, loss and court fold, then F4 dated control. | Before the first snapshot return only attested information. Same holder for shared knowledge on boundary dates and 200 sampled dates. Three fixtures and R8 gates pass. A 21-day advance equals three of seven, cancelled transfers vanish and shuffled independent rows agree. |
| 4. Play | Rehearse two towns and a road, then knowledge and reveal work in board dependency order. Keep maps with the campaign when LW-G3 and LW-I1 permit LW-G5. | Owner can answer the rehearsal questions and old reveals survive reopening. Hidden twins reveal nothing extra. |

Cut C3 and F2 from the pre-study work. F5 has its diagnostics here. Defer general
lineage tooling, a disk cache for factors, the full figures refresh and any
unrelated key redesign until a failing case needs them. A provisional parent
allows rehearsal. Recheck the campaign baseline after history rules change.
Regional fixes and the Earth-land ensemble stay paused. No new relief version.

## Answers and handoff

| Third-reading question | Answer |
|---|---|
| 1. Break the node key | §2. Exact stored node within a bound world, with collision checks. Rebuilding continues the town. |
| 2. Can the loop oscillate? | §3. Yes. Under the two hypotheses B attempts on 215376 or 199536, opposite sides of day 199800. |
| 3. Rival court | §3. A ward of 520 erases a move dated 511. Use current trade at close. |
| 4. Two or one landmass | §1. Read the world in context at any count. Do not scale one global veto. |
| 5. Parent or wider routing | §4. Parent budgets on fixed domains. Zero placement spread, check conserved edges separately from spatial matches. |
| 6. Head cut | §6. The kernel alone suffices. |
| 7. Incumbent | §7. Equivalent upstream path, historical arrays unavailable. Downhill substitution can create cycles. |
| 8. Margins | §9. Start at the flood front. Epsilon changes semantics. |
| 9. Matching | §8. All-edge change classes first, names only with evidence. |
| 10. What precedes F1? | One batch with C1 and C2, no prior history sweep. |

**For Fable**

- Can an occupation decided at close affect an earlier rule through a consumer
  other than the sack, court and people readers? Trace the first one.
- Can a partition in the production lineage give A a non-capital share and B
  both towns as in the fixture? If it imposes a stronger constraint, give the
  line and a reachable substitute.
- Can the existing regional parent expose a stable crossing and local runoff
  budget without materializing the whole finer level?

**For Opus**

- Try to break the area result with contiguous, non-overlapping land regions.
  Which measures retain the same direction after the centres move?
- In the level-3 AB case, find the first unequal spill decision with equal
  routed z. Can the wall alone reproduce it?
- On the first recorded solver flip, which competing path or cutoff actually
  determined the change? Try a range override and an isolated component.

**For the owner** the open choices are the v70 seed after the comparison, whether
to accept a closing occupation instead of a move-in during the war, what counts
as an absurd landmass if a manual veto is wanted, and the three proposals above.
The six decisions are not reopened.

## Reproduction and limits

Local scripts and data are under
`artifacts/research-notes/review-fourth-2026-12-19/`. The third reading's
`catchments/run_pair.py` and `potential/solve3200.py` supply the grouping and
matrix assembly. The scorecard archive is
`artifacts/research-notes/scorecard/v70-review-20261218.json`. Ignored data
and scratch programs are not in the commit. The tests used saved inputs and
the project virtual environment. No product file was edited.

From the repository root set `$p = '.\.venv\Scripts\python.exe'` and
`$r = 'artifacts/research-notes/review-fourth-2026-12-19'`. Check free memory
before each command and run one at a time. The table gives measured peaks where
available and conservative replay budgets. `batch.py` logs each script separately.
Inspect those logs for exceptions even on a successful wrapper exit.

| Command after `& $p tools/heavy.py` | Evidence | Memory |
|---|---|---|
| `--timeout 8 --memory 5 -- $p "$r/earth.py"` | cuts.jsonl and centres.npy | 3.36 GiB peak |
| `--timeout 22 --memory 9 -- $p "$r/water.py"` | w10 through w32 arrays and pair JSON | 3.37 GiB peak |
| `--timeout 4 --memory 7 -- $p "$r/trunk.py"` | recentered level 3 in trunk/ | 3.32 GiB peak |
| `--timeout 4 --memory 3 -- $p "$r/batch.py" stats gauges effective key ordered` | Earth, water, node keys, course and outlet checks | Allow 2 GiB |
| `--timeout 2 --memory 2 -- $p "$r/batch.py" attempt court` | partition and natural rival pairs, using helpers in r8.py | .54 GiB peak |
| `--timeout 3 --memory 9 -- $p "$r/batch.py" ld` | both compact factors and cutoff witnesses | 6.53 GiB peak |

The initial substitution script stopped on a cycle. `ordered.py` reports the
affected nodes and continues with acyclic variants. The first court search
injected a prior order. The reported case replaces it with generated trade.
The pre-fill replay, integrated solver, revised scheduler and any production
acceptance decisions remain separate from these diagnostics.
