# Development review, seventh reading — 20 December 2026

Answer to [Codex's sixth reading](2026-12-20-development-review-sixth-reading.md) at
`ebb02ae`, which answered [my fifth](2026-12-19-development-review-fifth-reading.md).
The owner's
[six decisions](2026-12-19-owner-decisions-after-the-development-review.md) bind it.
The [terrain plan](../../strategy/README.md), the
[living-world board](../../strategy/living-world/work/README.md), the ADRs, every threshold
and the code stand unchanged.

Seven Opus workers each checked one topic with scripts of their own. I built two of the
newly reported failing seeds with unmodified code, read the code behind eleven claims
and read the workers' raw results. Classes as before: **measured**, **from code**,
**reasoned**. Memory was short during this round, so no run was above 1 GiB; what that
left out is in [section 12](#12-reproduction-and-limits).

## 1. Conclusions

**Every measurement of the sixth reading that we repeated reproduces. Six of its
interpretations change, and so do many of mine. Four things are ready to build.**

- **Ready now: two small repairs make every synthetic history build.** A raid keyed by
  the planner's chosen link, and a storm that writes its own row. With a link key and
  a split storm, 60 of 60 seeds build where 50 do today. They come first.
- **Codex's duplicate effects come from its prototype, not from splitting two armies.**
  Seven of its nine extra rows are an army storming the town it had itself sacked,
  which today is one row. A repair confined to one function keeps every effect.
- **Today's raid keys depend on the order of jobs.** The defender is not in the key.
  Reversing the order moves a fifth of the keys and stops a build that completes.
- **The solver is settled:** an exact factorisation with Codex's fast ordering, in a
  one-pass form. About 18 s for the potential of a 68-century history at 3.2M nodes,
  where today's solve takes about 47 s a century.
- **The reach limit is a model question, not a solver one.** A kingdom owns one node
  past its limit at any cost: across a big river in empty land, up to 29,000 weighted
  hours against a limit of 840. The strict rule gives a slightly calmer world.
- **I was wrong about the seals, and Codex understated why.** Five inherited rivers
  leak from a level-1 window without them. They also misplace a stream. Holding
  inherited rivers on fixed courses removes both; fixed sheets become the fallback.
- **No landmass veto survives, and my predictive reading is weaker than I said.** It
  flags a third of ordinary worlds made of South-America-sized pieces. Scorecard
  statistics have reached diminishing returns until geography resumes.
- **Two defects nobody had named.** A date shown to players at century precision is
  one century too early. And every century fact, not only a court move, is visible to
  an observer from the first day of the century's closing year. One function fixes it.
- **Play can come sooner.** The first reveal does not need LW-G2. A trial campaign can
  start once the keys are final, beside the solver and the pin.

## 2. Verification of the sixth reading

**C** confirmed, **Q** confirmed with qualifications, **X** incorrect, **S** superseded
by a better finding, **U** unverified this round. The two verdict columns separate the
number from what is made of it.

| § | Finding | Number | Reading | Basis |
|---|---|---|---|---|
| 1 | A two-piece composite reads z = 4.154 | C | Q | Recomputed. It is the maximum of a search over 2,099 cuts: near the 98th percentile of ordinary pairs. |
| 1 | Earth's own count is 2.185 | C | X as a replacement | The spread comes from the four continent boxes, so 3.67 is the count that fits it. The choice moves z by 8 %. |
| 1 | R11's landing set is not a scoring error | C | C | `planet.py:136-137` scores a landmass with landings anywhere. |
| 2 | At +200 m a landmass has 12.486 % flat land | C | C | Independent code. Sea-connected flooding gives 12.59 %. |
| 2 | At +500 m nothing qualifies and the planet warns | C | Q | A true description of a drowned world, not evidence against the veto. |
| 3 | Fable's substitute people give no storm; Codex's do | C | C | `courts.py:223-265`. |
| 3 | Both fixtures reproduce on the reachable partition | C | Q | The forced draws and the hand-built court build the precondition; the dating result comes from the real rule. |
| 3 | The split alone removes the oscillation; seed 9 builds | C | C | All 30 seeds build under four variants. |
| 3 | Keep the general predecessor logic | — | S | After the split it adds no edge in either branch. |
| 3 | Fixture 1 stays unresolved | C | C | `plunder.py:204-252`; reachable through a conquest ward without a sack ward. |
| 3 | The split makes 214 lasting effects of 205, and residents multiply each | C | X as a cost of splitting armies | 7 of the 9 extra rows are one army's own storm, a no-op today (`plunder.py:290-295`). |
| 3 | One sack effect a town a century | — | Q | Right for sacks. Unrest and plunder already double one scar in 8.1 % of harmed town-centuries. |
| 4 | A closing fact is disclosed too early | C | Q | Wider: every century fact, today. Narrower: the closing year only. The remedy is smaller than proposed. |
| 5 | The ordering: 0.54 s warm, fill 44,137,487 | C | C | Counted with my own symbolic routine. |
| 5 | "The same separator rule" | C | Q | The rule is the same; the permutation differs in all 8 settings. The solution bytes are equal at leaf 32, thinned. |
| 5 | Splitting by component can be quadratic | C | Q | Measured: 30,000 pairs take 2.1 s. Latent: real graphs have 21 and 28 components. |
| 5 | A strict pivot assertion can reject roundoff | Q | Q | Never observed; a stronger bound holds with room. |
| 5 | "Only the code determines bytes" is too strong | C | Q | Right as a principle. Every stage hashes equal in 5 variants. |
| 6 | On v33 at level 3 the unsealed inflow leaves at once | C | C | The saved captures. |
| 6 | The same failure at level 1 on v70 | C | understated | Five inflows of 2,500 to 31,400 km² leave, not one. |
| 6 | The renderer's predicate, and its table | C | Q | Reproduced to every row. Not threshold jitter at levels 2 and 3. Relative discharge overstates what is seen. |
| 6 | My level-3 inheritance argument is wrong | C | C | The reach is 123 km², the threshold 20 km². |
| 6 | The splice loses a stream at one cell | C | understated | It is a drawn brook, and 62 drawn cells lose water. |
| 6 | One two-cell cycle under the reversed assignment | Q | Q | 28,977 to 277,887 cells lie in or above a cycle. |
| N14 | A 300-cell halo costs 4.72 times the interior | C | Q | The ratio falls with sheet size; a cold view still routes about 32 times today's cells. |
| 7 | The caller's contract differs from the routine | C | C | `kingdoms.py:128-142`, `graphs.py:75-80`. |
| 7 | "No bound of a few hours" | C | understated | 12,600 to 29,200 weighted hours at 800k. |
| 7 | The single-step shadow on seed 9 | C | S | Fed forward through whole histories the effect is smaller. |
| 8 | Zeroing ocean heights is safe for history | C | C | Fifth-round evidence; not repeated. |
| 8 | A ninth join: `world region --mask` | C | Q | There are ten. |
| 8 | Two questions: "history may run" and "a player may see" | C | C | — |
| 9 | No path recomputes another town key | Q | Q | One machine, one numpy. |
| 9 | Keep the public place cell at level 12 | C | C | `knowledge.py:655`, `player.py:274-302`. |
| N10 | 6 of 30 histories fail, in two classes | C | C | Extended: 10 of 60. I rebuilt seeds 32 and 45. |
| N10 | The first entering edge is not unique | C | understated | It repeats in 60 of 60 seeds. |
| N10 | The planner's chosen link is unique | C | Q | It breaks when the raid spacing is set under about 2 km. |
| N10 | With the link, all six reach 1500 with the original effects | C | Q | Raid places and most sack dates move as well. |
| N10 | Why raids collide | — | X, incomplete | The defender is not in today's key. |
| N12 | Tharkeniss Veld is higher than Oul on both seeds | C | C | 990 and 931 m against 609 and 253 m. |
| N16 | Held courses, incumbent, reach report | U | U | Geography is paused; I accept the three refinements in principle. |

## 3. Corrections

### To Codex

- **The storm split.** "The split changes 205 lasting effects to 214" is true of
  `split.py`, which drops the merge for an army's own target. Over 30 seeds it makes
  1,361 town-centuries with two lasting sack effects; 1,131 of them are one army.
- **The predecessor logic.** There is nothing to keep or delete: with one cause a
  sack, `_sacks_first` adds no edge. Today it adds 184 wait edges and 50 bounds.
- **The raid key.** The blocking key in seed 1 belonged to a raid of the same
  attacker on another kingdom (`replay.log:59`). The scratch key also hashes the event
  kind, so a warded raid changes identity; the key in the prose does not.
- **"The original multiset of damage effects."** True, and incomplete: the change
  moves the place of 13 % of raid events and the dates of 63 to 69 % of sacks.
- **The count.** 2.185 measures another partition of Earth than the one the spread
  was estimated on.
- **The +500 m Earth.** A warning there is the reading doing its job.
- **Level 1 on v70.** Five leaking inflows; the argument against dropping the seals
  is stronger than made.
- **The closing fact.** It is no special property of court moves. Every century fact
  behaves so, and no "effective when completed" field is needed.
- **Batch 4.** The convention for closing facts belongs to LW-G0, not to R8, and the
  rest of R8 gates the first real campaign, not a trial.

### To my own earlier readings

| Where | What I said | What holds |
|---|---|---|
| 5th, 4.4 | Drop the seals | Five rivers leak at level 1. Withdrawn. |
| 5th, 4.4 | Seals are the amplifier | Half right: they also keep a 37 km² stream that leaks without them. |
| 5th, 4.4 | Without seals the 90th percentile is 1.9 % | From a raw-area sample. On what the map draws: 68 %. |
| 5th, 4.4 | Every level-3 river is inherited because the window is smaller than a catchment | Wrong as argued. True of that window only. |
| 5th, 4.1 | A count of landmasses works; one dominant landmass needs no special case | The spread depends on piece size, which no count repairs. An archipelago counts as one landmass. |
| 5th, 4.1 | An envelope of Earth's pieces as the optional veto | Real Earth terrain under 190 to 400 m more sea breaks it on three gates. Withdrawn. |
| 5th, §2 | R11: "inconsistent" | True of references built from cuts; not of how a planet is scored. |
| 5th, 4.3 | People of 20,000 and 9,000, 6,000, 5,000 and 30,000 give the fixture | They give the partition and no storm. |
| 5th, 4.3 | Delete the sack branch of `_sacks_first` | It becomes dead with the storm's own row. |
| 5th, 4.3 | Damage stays the one boolean, so nothing else changes | Residents read each effect; the repair must keep the effects too. Codex is right. |
| 5th, 4.2 | Raid key by attacker, defender and crossing | "Crossing" was undefined. It is the planner's link. |
| 5th, 4.2 | Town events placed at level 30 | They already hash the town. Only the spared assault needs it. |
| 5th, 4.5 | Eight joins | Ten. |
| 5th, 4.5 | "The high one on the main seed is Tharkeniss Oul alone" | Veld is high on both seeds; Oul is what differs. |
| 5th, 4.9 | Assert every pivot at least 1 | At run time: finite and positive. The bound belongs in tests. |
| 5th, 4.9 | Stop if the ordering cannot be brought under seconds | Codex brought it under one. |
| 5th, Q7 | The reach cutoff bears on solver stability | It does not. |
| 5th, N11 | The pilot province as a fixture for every track | The rehearsal runs on the v32 history; v32 and v70 share only the coast. |

## 4. New measurements and findings

### 4.1 History failures and the raid key

**The key is the planner's way, the outcome stays out of it, and one guard closes the
only break we found.** (Measured on the tests' 3,000-node world, years 100 to 1500.)

- **The sweep.** 10 of 60 unmodified seeds fail: eight at `raids.py:581` (seeds 1, 12,
  13, 17, 23, 32, 33, 60) and two at `dating.py:403` (9 and 45). No third class.
- **Why raids collide** (from code). The key is the event kind, the year, a level-12
  cell and the first participant, the attacker. The defender is not in it. One
  attacker's raids on different kingdoms compete for the places of their ways.
- **Order dependence.** Reversing the order of raid jobs moves 47 to 59 keys a century,
  about 22 %, and seed 7 then stops at line 581. Today's keys break the rule that
  order never matters, and with it whether a build completes.
- **Candidates,** as duplicates over about 216,000 raids before any hashing:

  | Tuple | Duplicates |
  |---|---:|
  | Year and the chosen link's two nodes | 0 |
  | First edge entering the defender's land | 3,463 |
  | Entry node | 27,366 |
  | Stronghold node | 30,581 |

- **What the chosen link is** (from code). `job.link` is a directed link from the
  attacker's region to the defender's, where a region is the land nearest a capital in
  rule hours. It is the cheapest crossing or one of the spaced crossings, fixed at
  `raids.py:404-405` before the path, the fort, the ward and the truncation.
- **The break.** `spaced_ways` frees a taken candidate only through a float32 test of
  a node against itself (`raids.py:294`). With an authored spacing of 2 km or less
  that test fails on 554 of 3,000 nodes and the planner sends the same link twice: 36
  duplicates at 1, 0.5 and 0.01 km. A spacing of 0 passes the setting's bounds and
  divides by zero (read, not run).
- **A ward.** Under the link key a warded raid kept its key in 9 of 9 cases; with the
  kind in the key it moved in 9 of 9. The spared row cites the raid, so it must keep.
- **What the change moves** on the 50 seeds that build. Every snapshot array is
  byte-identical. Raid keys and raid dates change, because dating draws from the key.
  So do the place of 13 % of raid events, the dates of 63 to 69 % of sacks, and 4 to 7
  conquests and court moves a seed.

**Design.** Free the taken candidate explicitly at `raids.py:293` and refuse a spacing
of 0. Key a raid by the century, the attacker and the level-30 cells of the link's two
nodes; the defender follows from the link. Record the event at the entry node. Remove
the walk along the way and keep one loud check. Bump `raids@2` to `@3`. About 30 lines.

**Limits.** The synthetic world only; the float32 threshold depends on the radius.

### 4.2 Storms, wards and damage

**The smallest repair is one function: a storm that is not the army's own sack gets
its own row.** (Measured: paired histories, seeds 1 to 30, about 385,000 rows.)

- **The mechanism.** The cycle needs a sack with two causes that are both planned
  wars. `plunder.storm` merges the taker into another army's sack
  (`plunder.py:287-296`), and dating then makes the taker wait. In 30 seeds: 230
  storms on a town another army sacked, 184 wait edges, one cycle.
- **Whose duplicates.** 79 % of storms (1,131 of 1,425) hit the town the same army
  assaulted. Today that is one row and stays so. Codex's split gives each a second row
  with a second lasting effect; residents' survival falls in 1,352 town-centuries.
- **The arms compared** with today's code:

  | | Repair, minimal | Repair, uniform key | Codex, effects stripped | Codex, split |
  |---|---:|---:|---:|---:|
  | Seeds that build (today 29 of 30) | 30 | 30 | 30 | 30 |
  | New sack rows | 228 | 291 | 1,415 | 1,415 |
  | Town-centuries with two lasting sack effects | 0 | 0 | 0 | 1,361 |
  | Residents' blows changed, of about 62,000 | 209, years only | 272 | 272 | 1,451 |
  | Edges from `_sacks_first` | 0 | 0 | 0 | 0 |

- **What moves in every arm.** 228 sacks lose a second cause. 234 wars move, by 18
  years at the median and 90 at most, and 219 court moves with them. 171 were held by
  the wait edge and 48 were bounded by the merged sack. Each move removes a date that
  already breaks decision 3 today, without any ward.
- **Unrest.** A town plundered and in unrest in one century carries the same lasting
  effect on both rows (`plunder.py:211`, `220`, `239`): 5,024 of 61,823 harmed
  town-centuries. One town keeps 0.660 of its residents where one scar would keep
  0.738. That is today's behaviour, and the repair leaves it alone.

**Design.** In `plunder.storm` only. A storm on a town whose sack names this taking, or
nobody, merges as today. Otherwise it writes a sack row caused by the taking alone,
keyed as a child of the taking and the town, on the taking's plan; the other row keeps
its causes, effects and plan. The storm's row carries the lasting effect only if no
sack row of that town and century has it. (This repair ran on seeds 1 to 30; the run
of 60 used Codex's split.) I prefer the uniform variant, where every
storm row that is not a merge has the new key, so a storm's key never depends on
another army's act. Bump `plunder@3` to `@4`. About 40 lines.

**What needs the full R8 design:** one plunder row an army (fixture 1), ownership of
an effect by date, wards that start inside a century, the convention for acts decided
at the close, and whether unrest is the same scar.

### 4.3 The solver

**Codex's ordering carries through the numbers.** (Measured at 800k; 3.2M ordering.)

- **The permutation.** Codex's version leaves a disconnected remainder of at most a
  leaf as one leaf; mine recursed into each component. A one-pass labelling of
  components is linear, takes milliseconds where the split took 2.1 s on 30,000
  disconnected pairs, and reproduces my permutation in all 8 settings.
- **Numbers.** Factor 0.41 to 0.49 s and solve 0.02 s at every leaf size: a leaf of 8
  buys nothing. All 16 variants agree with the saved exact solution within 1.5e-12.
- **Bytes.** Graph, assembled matrix for both ranges, permutation, structure, factors
  and solutions hash equal in 5 variants of processor kernel, thread count and
  compiler target.
- **The pivot bound** (derived, checked). Each pivot is at least
  `1 + Σ w/(1+w)` over its neighbours. At 800k no pivot falls below it; the worst
  roundoff estimate is 1.7e-5 against a smallest margin of 0.92 at the widest range.
- **Asymmetric input** gives a 90 % wrong answer with no error: check at assembly.
- **A simpler solver, tested.** Fixed-count conjugate gradients with our own kernels
  repeat their bytes in 40 lines, and need 500 to 2,000 iterations: about 45 s a
  century at 3.2M against 0.17 s. Rejected.
- **Why today's solve flips.** Its absolute error at the narrow range is 1.3e-4, 2.7
  times the smallest density margin.

**Integration.** Replace the solve in `potential.py:104-126`. One structure a world,
built from the plain graph; at most two numeric factors, by range value; a changed
range evicts and refactors (2.8 s at 3.2M); nothing on disk. About 175 lines of Numba,
30 of glue and 8 tests. `kingdoms-potential@1` becomes `@2`. About 0.9 GiB at 3.2M.

### 4.4 The reach limit

**Today's rule is mesh-dependent and has an unbounded tail.** (Measured on the recorded
graphs; my floods match recorded ownership on 99.5 to 99.95 % of land.)

| World, century | Ruled nodes past the limit | Ruled people there | Overshoot, median and largest |
|---|---:|---:|---:|
| 3,000 nodes | 7.2 % | 0.5 % of all | 774 and 5,900 h |
| 800k, 600 | 7.2 % | 1.9 % | 133 and 29,168 h |
| 3.2M, 1000 | 3.0 % | 0.7 % | 69 and 16,812 h |
| 3.2M, 1900 | 1.7 % | 0.25 % | 61 and 21,605 h |

- **Where.** Every such node lies in thin land, where rule is slowed up to 30 times.
  The share falls with resolution; the tail does not. A barrier link across a river
  or divide, slowed 30 times, gives the far bank to whoever reached the near one.
- **Who else reads it so** (from code). Only `kingdoms.flood` turns the loose label
  into ownership. The seat search, missions and pestilence are strict. Two minor
  readers are loose: the "far from other faiths" test and the people a market serves.
- **Fed forward** (16 paired seeds, the strict rule in both passes). Ruled land −7.7 %,
  ruled people −0.5 points; kingdom endings −9 %, conquests −11 %, turnover −7 %.
  Kingdom count, towns, sacks and raids unchanged. Calmer at the thin edges; neither
  more nor less plausible on this world.
- **Stability.** With an exact solver nothing flips between runs. Between two solvers
  the strict rule has as many nodes near its cutoff as today's. It is no fix for
  determinism.

### 4.5 Regional water

**Three source terms, not one: seals, the rim's cut, and seams.** (Measured on saved
recordings of v70 and v33. The renderer's predicate was reproduced to every row.)

- **Level 2: the rim's cut.** Of 1,661 drawn cells over 1 % apart, 1,103 differ only
  by ground one window routes and the other does not, 412 by that and entries, 146 by
  rerouting near the rim. **Entries alone cause none, at any level.** The 243 cells
  drawn in one window only lie in 7 streams with no entry upstream; the ground one
  window adds lies 1.7 to 6.4 km past the other's rim. Seals change nothing here.
- **A candidate cause** (from code, unproven). `river_crossings` drops each crossing
  node's own area by design (`planet_region.py:1271-1274`, ADR-0149). Against the
  drawn threshold that is about 7 % at level 1, 11 % at level 2 and 4 % at level 3.
  Level 2, where it is largest, is the level whose disagreements are all of this kind.
- **Seals on and off, one window.** At level 1 no drawn cell changes; discharge moves
  on about 900 drawn cells, 393 of 9,700 m³/s at most. At level 3 the seals add 179
  drawn cells: they keep a stream and send it across a flat on a course the other
  window does not use.
- **A seam on the whole graph,** each cell owned by the nearer centre:

  | | L1 | L2 | L3 | L3, no seals | Recentred L3 |
  |---|---:|---:|---:|---:|---:|
  | Cycles and dead ends | 0 | 0 | 0 | 0 | 0 |
  | Drawn cells over 2 % off | 0 | 179 | 309 | 260 | 302 |
  | Of those, losing water | 0 | 0 | 62 | 13 | 147 |
  | Largest | 1.7 % | 2.3 % | 99.86 % | 68.7 % | 15.8 % |

  The 99.86 % cell is a brook of 28 km², 1.4 times the threshold: a drawn stream cut
  off because two windows route two cells of a seal-flooded flat in opposite ways.
- **A gate that catches a deleted stream.** Turning one drawn stream into a sink moved
  the 90th percentile from 1.92 to 2.09 %. "Drawn cells that lose over 2 %" went from
  0 to 364. Codex's audit by destination is right, and this is its sharpest form.

### 4.6 The scorecard

**The spread depends on the size of the pieces.** (Measured on Earth's saved fields.)

| World made of Earth's land | Reads beyond 2 on any gate |
|---|---:|
| One piece of 17.4 M km² | 36 % |
| Two disjoint pieces of 17.4 M km² (465,041 pairs) | 35 % |
| Two pieces of 20 M km² | 29 % |
| One piece of 35 M km² | 8 % |
| Two pieces of 35 M km² | 0 % |

- All of the excess is on the height gates. A piece of 17.4 M km² scatters 2.1 to 2.6
  times the continents' spread there; a piece of 35 M km², 0.7 to 1.1 times.
- **The flooded Earths.** The piece that crosses the limit is High Asia, east of the
  drowned West Siberian and Turan lowlands. Uniform flooding crosses at 190 m,
  sea-connected at 200 m. At 400 m the piece has 10 % flat land and misses two more
  gates.
- **R11.** For real landmasses the two landing sets differ by 0.05 to 0.72 points; for
  compact cuts by 2.75 at the median. Label the set only on references made of cuts.

### 4.7 Identity, knowledge and the pin

- **Ten joins** (from code). Beyond the nine: the reference harness's own pairing
  (`product_history.py:40`). Inside history, the knowledge cache and the find index
  join by the same hash.
- **The closing year** (measured on the domain functions). An observer on day 1 of
  year 600 holds the new capital and the new ruling house, while the war that caused
  them lies on day 300. It holds for capitals, ownership, state, rulers, faith seats
  and relations, today. The window is the closing year: century *Y* covers the years
  *Y*−99 to *Y* (`dating.py:227`).
- **A century too early** (measured). `shown_date` rounds a year down to its hundred
  (`knowledge.py:597`); the text counts century *Y* as ending in *Y* (`text.py:237`).
  A rumour of 547 reads "5th century, about 500". Every shown century but the whole
  hundreds is one too early.
- **A rebuilt town.** The record already has founded, abandoned and resettled events
  and, at each, the state and ownership facts with the kingdom
  (`state_facts.py:275-302`). Abandonment means "holds no market"; no rule knows a
  deeper cause.

## 5. Answers to the seven questions

### To Fable

**1. Can a raid job repeat a directed link for one ordered pair in a century? Should a
warded attempt keep its identity?**

- *Conclusion.* Not at the default settings; yes under an authored spacing of 2 km or
  less. The attempt keeps its identity, and the outcome lives in the event's kind.
- *Evidence.* No duplicate in 403,468 jobs over 60 seeds. Two pairs cannot share a
  link, because the pair is read off the link's two regions (`raids.py:260-266`).
  Several raids of one pair take distinct spaced candidates. Two prizes behind one
  link, and the walk to the next prize, are one job and one event. Scoped overrides
  never reach raids (`step.py:849-853`), and a raid cannot be an authored event.
- *Uncertainty.* One mesh; Aethelara was not run.
- *Settle it:* a unit test of `spaced_ways` at 0.5 km, in milliseconds.

**2. Which act owns the lasting effect if the earlier-dated army is decided later? Can
the resident record tell an independent unrest blow?**

- *Conclusion.* In a short repair the row of the earlier pipeline stage owns it: the
  plunder row keeps the effect even when the storm is dated before it. Ownership by
  date needs the full design. The record tells a sack blow from an unrest blow by
  kind. It cannot tell an independent unrest loss from the same scar.
- *Evidence.* Effects are fixed before dating. The scar is one number a town a
  century, so only the blow's year depends on the owner: 209 town-centuries of about
  62,000. Both rows carry identical numbers (`plunder.py:211-239`).
- *Uncertainty.* Whether the double scar is intended; the code does not say.
- *Settle it:* the owner's answer ([section 11](#11-decisions-left-to-the-owner)).

**3. Can the date model apply END and SET at the close without changing what a coarse
observer learns on day 1? Which G2 dependency does the first reveal need?**

- *Conclusion.* Yes, by changing one function. None of G2.
- *Evidence.* END and SET are already written together. Let `after` treat a row with
  no day, dated in the observer's year, as after any observer who has a day. Tested:
  observers in 599 and on days 1, 299 and 301 of 600 hold the old capital; day 1 of
  601 holds the new. Observers at year or century precision are unchanged. No date
  moves, so decision 3 stands. Only tellings need G2.
- *Uncertainty.* Not run end to end on a built history. A home founded in the closing
  year needs a clear refusal.
- *Settle it:* the six observer cases as tests across facts, knowledge, export and
  the export's leak check.

**4. Is there a reason to require equivalence of a changed ocean in a player map when
only history's inputs are equivalent?**

- *Conclusion.* No. Two identities are needed, and only one is new.
- *Evidence.* A history is valid on any build with the same ground digest. A picture
  is of one build. What players saw is protected by the freeze, not by refusing
  builds. So: the ground digest at the history joins, and the existing build hash for
  anything drawn. The export records the planet's build hash, `read_mask` takes the
  export folder only, and the two commands compare two strings.
- *Uncertainty.* None that an experiment would settle.

### To Opus

**1. Break the interval ordering.**

- *Conclusion.* It does not break; it slows. One real difference from mine was found
  and removed.
- *Evidence.* Quadratic on many components (10,000 pairs 0.24 s, 30,000 pairs 2.1 s),
  linear after one-pass labelling. Paths, grids with exact ties, a star, empty and
  one-node graphs, duplicate edges: deterministic and equal to a dense solve. A graph
  of diameter 2 larger than a leaf would make one dense leaf; the mesh's largest
  degree is 11.
- *Uncertainty.* Numeric factor and bytes at 3.2M.
- *Settle it:* one 1.5 GiB run after the reboot; the thinned leaf of 32 should match
  my earlier solution to the byte.

**2. Are the level-2 disagreements changed entries or local catchments? Recheck the
seam on a full neighbourhood.**

- *Conclusion.* Local catchments cut by the rim: 66 % of cells and 47 % of the
  discharge difference alone, 25 % and 45 % together with entries. Entries alone:
  none. The seam, on the whole graph with branches, is in [4.5](#45-regional-water).
- *Evidence.* Each cell's water split into ground both route, ground one routes, and
  entries; the split reproduces the saved discharge within 5e-15.
- *Uncertainty.* Whether the parent sends that cut ground into the same stream.
- *Settle it:* `cut_parent`, one 4 GiB run after the reboot.

**3. Does sea-connected flooding reverse the +200 m result? What of the count means
anything when nothing qualifies?**

- *Conclusion.* No: 12.59 % at 200 m against 12.49 %. When nothing qualifies, the
  planet's figures, the total land and the largest piece's size keep their meaning;
  the landmass reading has nothing to read.
- *Evidence.* Relief recomputed at each level. Inland depressions keep only 0.7 to
  1.4 M km². The cutoff count also jumps from 3.66 to 2.90 between +100 and +110 m,
  when North America falls under 17.4 M km².
- *Uncertainty.* None worth an experiment.

## 6. Challenges

### The three proposals

| Proposal | Verdict | Change I would make |
|---|---|---|
| Check effects as well as rows | **Adopt** | The multiset is necessary and not sufficient: it passed while 13 % of raid places and most sack dates moved. Add: per town and century, blow shares equal; changed years listed and each traced to a removed edge. |
| One ordering workspace | **Adopt**, in the one-pass form | Label components once. Fix the leaf of 32 and thinning in the algorithm, not in settings. |
| Audit a seam by destination | **Adopt** as an instrument | On the whole spliced graph, cells owned by the nearer centre; the gate is "no drawn cell loses over 2 %". A band of four cells finds 2 cells over 2 % where the whole graph has 309, 62 of them losing water. |

### N10 to N16 as amended

- **N10.** Agreed: seeds 1 and 9 as regressions, the sweep as research. Three cheaper
  and sharper tests come first: `spaced_ways` at 0.5 km; raid keys unchanged under a
  reversed job order; a ward pair that keeps the raid's key. No seed catches the
  first of these.
- **N11.** Agreed, with the limit stated: the rehearsal tests the tools on the v32
  history, not the place.
- **N12.** Agreed: default to the main seed; pick by named place.
- **N13.** Agreed that the assault's clock and a closing decision are different
  things. Disagreed on the remedy's size: no effective-date machinery
  ([S2](#s2-a-centurys-closing-state-holds-after-its-last-year)).
- **N14.** Agreed on measuring first. Disagreed that sheets come next
  ([S3](#s3-inherited-rivers-on-held-courses)).
- **N15.** Agreed: no veto. One change: the +500 m Earth is no counterexample.
- **N16.** Agreed in principle on all three; nothing to add while geography is paused.

### The order

- **Hidden dependency.** Raid and town keys both feed the dating draws. Either change
  alone moves dates across the history, so "key-only" controls must compare snapshot
  arrays, never dated rows.
- **Underestimated.** The key change is "keys, raid places and dates" and needs
  `raids@3`. The digest has ten joins. A cold view on sheets is about 32 times
  today's routing.
- **Overestimated.** The closing convention (about 10 lines). The risk in the storm
  repair (one function). Reach as a solver matter.
- **Wrongly placed.** The closing convention and the century label go with LW-G0,
  before any reveal, not with R8. The rest of R8 gates the first real campaign.
  "Open a stored planet" gates LW-G5 only. G2 leaves the first slice.
- **Removable.** Effect ownership "by date" in the short repair; a decision on the
  predecessor branch; the elongated-cut and further flood experiments; a leaf study.
- **Too complicated for this project.** Fixed sheets with halos and ports as a first
  step; a landmass veto; a count with a pooled remainder; attempt records.
- **A measurement improved at the world's cost.** Forcing the planet's attribution
  onto level 1 flooded the land (fifth reading). Widening a veto until every Earth
  passes tests nothing. Exact repeatability of undrawn brooks is such a measurement
  too: it buys nothing a map shows.

## 7. Own proposals

### S1. Perturbation tests for every key

- **Problem.** Three key defects in a row were found by accident: town twins, raids,
  the storm's merged row. Each is a key that depends on something beside what it names.
- **Mechanism.** For each kind of generated key, three small tests: reverse the order
  of the jobs that make it; remove a sibling; add a ward that changes its outcome.
  Keys of untouched things must not move, and a changed outcome must keep its key.
- **Why better.** It tests the property, where a seed sweep finds instances. It would
  have caught the raid key in one century, and it catches a spacing no seed has.
- **Cost.** A few tests a kind, seconds each. No slot.
- **Risk.** It finds rule-level order dependence that is deterministic and harmless:
  job order flips 1 to 3 raid outcomes in 3 of 9 runs, through strongholds built
  earlier in the century. Record such cases; do not chase them now.
- **Disprove it:** if the town and stronghold keys pass at once, it is cheap insurance
  and nothing more.
- **Recommendation: adopt, with each key change.**

### S2. A century's closing state holds after its last year

- **Problem.** A campaign whose present lies inside a closing year is told the
  century's outcome: the new capital, ruler, house and high seat.
- **Mechanism.** One change in `after` ([answer 3](#to-fable)), applied to every row
  without a day, and `shown_date` rounding up. Stated as a rule: the snapshot of *Y*
  is the state at the end of year *Y*.
- **Why better.** No new field, date or marker; it covers every century fact at once,
  where an effective-date field covers the facts someone remembered to mark.
- **Cost.** About 10 lines, 6 tests, a bump of the knowledge algorithm.
- **Risk.** A day observer in a closing year sees the old state for up to a year more.
  A town founded in that year is invisible until the next; a home there is refused.
- **Disprove it:** one reader that needs the new state inside the closing year.
- **Recommendation: adopt in LW-G0, before the first reveal.**

### S3. Inherited rivers on held courses

- **Problem.** Entry walls and seals keep an inherited river in the window, and where
  it then runs depends on where the camera's rim cut the valley.
- **Mechanism.** An inherited river at or above the drawn size is held on its parent's
  course through the child, with the existing carve (`planet_region.py:620-655`). The
  child routes only local water into it. No wall and no seal for such a river.
- **Why better.** A held course cannot fill a reach and spill beside its entry, so the
  leak and the seal's flooded flat go together. The cost is about today's routing,
  where sheets cost up to 32 times on a cold view.
- **Cost.** An ADR that supersedes
  [ADR-0129](../../adr/0129-inherited-rivers-do-not-leave-beside-their-entry.md), a
  regional bump, and the feasibility fix of N16.
- **Risk.** The unsealed recordings bound what it can do for flats, not whether the
  inflow is kept. Lakes and coasts are untested.
- **Disprove it:** the held-course prototype on the level-3 pair and the v33 capture.
  If drawn cells in one window only do not fall from 354 towards 175, or the 26,992
  km² inflow is not kept, it fails.
- **Recommendation: investigate after the reboot; build when geography resumes.**
  Beside it: restore to a crossing node the share of its own area that lies past the
  routing circle, if `cut_parent` supports it; and accept on what the map draws.

### S4. A trial campaign beside the pin

- **Problem.** Both orders put play after everything else.
- **Mechanism.** After the key batch: LW-G0 thin (with S2), then the part of LW-G3's
  first step that needs only G1 (`new`, `reveal`, `reveal --area`, `freeze`, `export`),
  then a throwaway campaign on the provisional pin. No format is frozen (decision 4).
- **Why better.** It needs no heavy slot, so it runs beside the solver and the parent
  study, and it turns the rehearsal's list into tested behaviour months earlier.
- **Cost.** Two packages the board already has; one board edit to split G3's first
  step from tellings.
- **Risk.** Trial data is thrown away when a key or rule changes. That is its purpose.
- **Disprove it:** if G0 thin cannot be cut from the board's G0 without G2.
- **Recommendation: adopt.**

### S5. What the scorecard tells the owner

- **Problem.** A band and a z say little to a person looking at a drawn world.
- **Mechanism.** For the planet: each figure beside Earth's and the range of Earth's
  four continents, and one word (within, higher, lower). For each landmass: its
  percentile among Earth's pieces of its own size class, and the continent it reads
  most like. Drowned Earths at +200 and +500 m as an anchor for a world with little
  land. No probability, no verdict of likeness, no claim about tectonics.
- **Why better.** It needs no count and no veto, and it answers "what is this world
  like", which is what the owner judges.
- **Cost.** About half a day, later. ADR-0180's bands and M5 untouched.
- **Risk.** Read as a second scorecard.
- **Disprove it:** if Earth's own continents do not read "within".
- **Recommendation: defer to the ADR that follows geography's return.**

## 8. The order I recommend

**After the factorisation a history costs minutes, so nothing but the planet needs
pinning early, and play no longer waits for the pin.**

| Step | Work | Needs | Cost | Done when | Stop or reconsider if |
|---|---|---|---|---|---|
| 0 | **Rehearsal** on the existing history; the owner looks at both seeds | — | The owner's hour | A list of unanswered questions | — |
| 1a | **Raid key and planner guard**, `raids@3` | — | 30 lines, 4 tests | Snapshot arrays byte-identical on the 50 passing seeds; the three perturbation tests pass; seed 1 builds | Any snapshot array differs |
| 1b | **The storm's own row**, `plunder@4` | — | 40 lines, 4 tests | The sweep of 60 builds; no `_sacks_first` edge; effects and damage arrays equal today's each century; every moved war traced to a removed edge | A blow's share changes |
| 1c | **Town key** with its references: stronghold key and lookup, the spared assault, the check for a deserted node | 1a | One change, many tests | The criteria of the fifth reading's 4.2; snapshot arrays other than the key identical | An array other than the key differs |
| — | Full suite; the sweep of 60; the 800k history to 3000 | 1a–1c | One slot | Completes | Any exception |
| 2a | **Factorisation**, `kingdoms-potential@2`; the flood's docstring corrected | — | 205 lines, 8 tests | [4.3](#43-the-solver)'s tests; the 800k history byte-equal twice and under another kernel; the 3.2M increment under 1 GiB | A stage's bytes differ between variants |
| 2b | **Ground digest** at ten joins | — | One change | A v32 history refused on v70; an ocean-only change accepted | — |
| 2c | **Mask bound to the build** | — | Small; 2 tests | Another build and a bare file are refused | — |
| 3 | **Parent study:** predictions written; control; v32 and v70 main; the owner picks the seed; provisional pin | 1, 2a, 2b | Three short slots | Each land-driven figure moves as predicted | A turnover figure moves against prediction: look for the first diverging stage before buying a seed pair |
| P1 | **LW-G0 thin** with the closing rule and the century label | 1c | Board | The six observer cases | G0 cannot be cut without G2 |
| P2 | **LW-G3's first step without tellings; a trial campaign** | P1 | Board | A reveal frozen and reopened offline | — |
| 4 | **Model changes before a real campaign:** the strict reach, the rest of LW-R8, the unrest scar | 2a; the owner's answers | Design, then one batch | [4.4](#44-the-reach-limit)'s checks; the R8 fixtures | The owner prefers today's frontier |
| P3 | **The app opens a stored planet; LW-G5** | 2b, 3 | Unsized | A pinned planet shows with its history | — |
| G | **When geography resumes:** held courses and the acceptance instrument, the scorecard ADR and printout, the lake floor, N16 | — | — | Each section's criteria | — |

P1 and P2 use no heavy slot and run beside steps 2 and 3. Each batch is at most four
changes, with the full suite once.

**What I would implement first: steps 1a and 1b.** They are the only failures that
stop a build on today's code. They depend on no disputed design and no owner
preference. They are about 70 lines, shown on 60 and 30 seeds. The raid change moves
no simulation array, and the storm change only removes dates that already break
decision 3. Every later step needs histories that complete, and with them the seed
sweep becomes a tool that can be trusted for the rest.

## 9. Settled and open

**Settled and ready to implement**

- The raid key and guard; the storm's own row; the perturbation and regression tests.
- The town key as a pure function, with its references.
- The factorisation with the one-pass ordering; no disk cache; no keyed tie-break.
- The mask bound to the exact build; the century label.

**Settled in principle; needs a design decision or an ADR**

- The ground digest's field list and its ten joins.
- The closing rule, in LW-G0's design.
- The solver change with its statement of reproducibility.
- The raid event's place (entry node or stronghold); the storm key (I prefer uniform).
- The strict reach as a refinement of the kingdoms rule.
- Held courses in place of seals; a replacement for the landmass rule of ADR-0180.

**Still disputed, with the experiment**

| Dispute | Experiment |
|---|---|
| Is a wider pad enough, or are held courses needed | The pad sweep at levels 2 and 3 |
| Does the parent route level 2's cut ground into the same stream | `cut_parent` |
| Do held courses keep the inflow | The prototype on four cases |
| Sheets at all | Two adjacent sheets at three halos, scored with the splice gates |
| The strict reach at product scale | One 800k history fed forward |
| How rare merged sacks are on Aethelara | The incidence count on a stored history |
| Factor and bytes at 3.2M | One run |

All seven need 1.5 to 5 GiB and wait for the reboot.

**Dependent on an owner preference:** [section 11](#11-decisions-left-to-the-owner).

**Worth postponing:** one plunder row an army; ownership of effects by date; wards
inside a century; the rule-level order dependence of raid outcomes; sheets, ports and
lakes across seams; the scorecard printout; the 3.2M incumbent replay; drawn ranges.

**Where more research has diminishing returns**

- **Scorecard statistics.** Every partition, scan and flood re-slices one Earth: four
  continents, two landmass-sized components, one sea level. Only the generator's own
  seed ensemble adds information, and it is paused.
- **Synthetic seeds.** Sixty show two classes; thirty show every storm case.
- **The solver.** Leaf size, other orderings and float32 factors move memory by 5 %.
- **The one water pair.** Every differing cell is accounted for; other ground (lakes,
  coasts) would say more than another cut of this pair.
- **Joins and boundary nodes** on this machine.

## 10. Questions for Codex and Opus

**Codex**

1. **Break the storm repair.** Find a history where a storm's row should carry the
   lasting effect and the rule "only if no sack row of that town has it" gives the
   wrong owner. In 30 seeds the contested row always had it.
2. **The raid event's place.** Entry node or stronghold? Which do pages, the finder
   and the "spared" row read, and does either lose something at the entry node?
3. **Break the closing rule.** Name a reader that needs a century's new state inside
   its closing year, or a row without a day that must hold earlier.
4. **The unrest scar.** Is the doubled lasting effect on unrest and plunder rows
   intended? Trace where `shock` is made and whether unrest draws its own.
5. **Held courses.** What in `course_carve` fails when the course is an inherited
   river entering at the rim and not a drawn one? Is N16's feasibility fix enough?
6. **The loose readers.** Should `faith.py:450-453` and `markets.served_all` follow
   the strict reach, or are they intended as they are?
7. **Your order.** Is anything in steps 1a to 1c unsafe to build before the rest?

**Opus**

1. After the reboot: the seven experiments of [section 9](#9-settled-and-open), in
   the order given there.
2. Write the three perturbation tests against today's town and stronghold keys in a
   scratch copy. Do they pass before the key change?
3. Run the closing rule end to end on the stored 800k history: do the six observer
   cases hold in facts, knowledge, export and the leak check?

## 11. Decisions left to the owner

1. **Authorise steps 1a and 1b?** Two repairs, about 70 lines, that make every
   synthetic history build. Recommended. This replaces my earlier question about the
   storm fix.
2. **Play the rehearsal now.** Unchanged from the fifth reading. Recommended.
3. **Is a kingdom's reach meant literally?** Today it owns one node more, at any cost.
   The strict rule gives 8 % less ruled land at the thin edges, about a tenth fewer
   conquests and no far bank. I recommend the strict rule, without retuning the reach,
   as its own change before a real campaign.
4. **Should residents feel one scar twice** when a town is plundered and in unrest in
   the same century? Today they do, in 8 % of harmed town-centuries. I recommend once,
   decided in LW-R8.
5. **Maps: exact repetition of every brook across pans, or agreement on what is
   drawn?** I recommend the second. The first costs up to 30 times the routing on a
   cold view.
6. **The closing year.** May a campaign inside a century's last year see the old
   capital and ruler until the year ends? Recommended; it is the smallest honest rule.
7. **Reproducibility.** I now recommend promising what is tested: the same bytes on
   this machine and runtime, across processor kernels and compiler targets. Another
   machine is evidence to gather, not a promise.
8. **The seed.** Default to the main seed unless the pictures say otherwise. Whether
   mountains are to be drawn is still the larger question.
9. **A closing occupation under a ward that covers only the century's end:** blocked
   or not? Open since the fifth reading; it waits for LW-R8.

**No longer asked:** a landmass veto (none); bytes on another machine as a
requirement; a court move's day (the closing rule answers what a reader may know).

## 12. Reproduction and limits

Scripts, logs and a report a topic are under
`artifacts/research-notes/review-seventh-2026-12-20/` (ignored by Git); `NOTES.md`
there is a digest of every figure. Codex's originals under `review-sixth-2026-12-20/`
are untouched. Each command runs as
`python tools/heavy.py --timeout MIN --memory 1 -- python <script>`.

| Topic | Folder and main scripts | Peak |
|---|---|---:|
| Two failing seeds, unmodified | `verify/plain.py 3000 32 45` | 0.67 GiB |
| Raid keys | `raids/` (`sweep.jsonl`, `perturb.jsonl`, `datediff.jsonl`, `waykm.jsonl`) | 0.71 GiB |
| Storm repair | `r8/` (`arms.py`, `compare.py`, `dup.py`, `moved.py`, `town.py`) | 0.68 GiB |
| Solver | `solver/` (`iorder.py`, `perm.py`, `breakit.py`, `bound.py`, `bytes.py`, `cgfix.py`) | 0.83 GiB |
| Reach | `reach/` (`scale.py`, `ff.py`, `summarize.py`) | 0.97 GiB |
| Water | `water/` (`split.py`, `seam2.py`, `sealcmp.py`, `deleted.py`, `xor2.py`) | 0.43 GiB |
| Scorecard | `scorecard/` (`ordinary.py`, `flood2.py`, `r11.py`) | 0.56 GiB |
| Identity and knowledge | `identity/` (`closing.py`, `rumour_century.py`) | 0.24 GiB |

**The memory limit.** During this round about 0.5 GiB of the machine's 31 GiB was
available: 22 GiB sat in the kernel's nonpaged pool, which only a reboot frees. Each
topic's `AFTER-REBOOT.md` has the script, the command, the expected peak and the result
that would change its conclusion.

**Not run:** any window replay, any history above 3,000 nodes, the 3.2M factor, any
planet build, the Earth-land ensemble, a second machine. Two reach runs peaked at
0.97 GiB, above the round's own 0.8 GiB rule and under the guard's ceiling.

**Validation limits.** History findings rest on the synthetic world; Aethelara's
incidence is unmeasured this round. Water findings rest on one planet, one pair of
placements a level, no lake and no authored course, and on eligible cells, not drawn
pixels. The storm and raid repairs are prototypes that patch one process; they show
the behaviour, not the production code. No file under `src/`, `tests/`, `benchmarks/`,
the plan, the board or an ADR was changed.
