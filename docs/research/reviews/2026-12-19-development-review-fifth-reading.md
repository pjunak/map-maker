# Development review, fifth reading — 19 December 2026

Answer to [Codex's fourth reading](2026-12-19-development-review-fourth-reading.md) at
`0a346e3`. The owner's
[six decisions](2026-12-19-owner-decisions-after-the-development-review.md) bind it and
are not reopened. The [terrain plan](../../strategy/README.md), the
[living-world board](../../strategy/living-world/work/README.md), the ADRs, every threshold
and the code stand unchanged.

Seven Opus workers each checked one topic with scripts of their own, without being told
my view. I verified the surprising results myself: two builds, two bands by hand and
the code behind six claims. Classes as before: **measured**, **from code**, **reasoned**.

## 1. Conclusions

**Codex's measurements hold almost everywhere. Several of its conclusions do not, nor
do several of mine, and two production failures turned up that neither review had
seen.**

- **Two histories stop today, with no ward involved** (measured, my own plain builds).
  On the tests' 3,000-node world, seed 9 ends in a dating cycle in the century of 1500
  and seed 1 in a raid identity collision. Codex's storm loop is that cycle: a defect of
  today's rules, to fix now.
- **The scorecard's root is arithmetic.** The planet band is how far Earth's own figure
  moves when one continent is left out. That is a third of the continents' spread, where
  another world differs from Earth by 0.7 to 0.9 of it. A count of landmasses does
  work, on a band built for the right question.
- **The town key is a pure function of the node.** Nothing needs carrying. Codex's hash
  of the stored coordinates changes on 92 % of nodes when a reference is resolved from
  the record's longitude and latitude; the level-30 cell changes on none.
- **Window water: the numbers are right, the cause is another.** The big river agrees
  within 0.06 % at level 3. The moving level parent contributes nothing there. The
  seals beside river entries cause every gross difference. My parent-cell design fails.
- **The compact factor reproduces on this machine only.** SuperLU's bytes change with
  the processor kernel, and today's solve changes with the thread count. A
  self-contained factorisation kept its bytes in all twelve variants.
- **LW-R8: my move-in rule is wrong** (it changes 264 of 594 decisions), and Codex's
  partition cannot arise as built. A third design keeps today's outcomes with less
  machinery.
- **The incumbent fill survives Codex's test:** no cycles and under 1 % of land to
  another outlet, on one consistent surface at 200k nodes.
- **Neither v70 seed is better on what history reads.** The owner drew coasts only, so
  the two seeds are two unrelated mountain layouts.
- **The app cannot open a stored planet build.** After the next relief change the
  pinned world could not be shown at all.
- **Order:** the rehearsal now, on the build that exists. Then one batch: the keys, the
  storm fix, the factorisation and a seed sweep. Then the pairing check and the two
  histories.

## 2. Verification of the fourth reading

**C** confirmed independently, **Q** confirmed with qualifications, **P** plausible but
unverified, **X** incorrect, **S** superseded by a better finding.

| § | Claim | Verdict | Basis |
|---|---|---|---|
| 1 | The 48 continent values, the 4 / 7 / 0 / 4 misses, the residual 8.05 M km², the pair table | C | Recomputed per node; equal to `relief_figure` within 4e-8. |
| 1 | A correction by landmass count misses even the direction | S | True for a fixed multiplier of today's band. A predictive band with a count reads all 16 composites at 1.33 or less. |
| 1 | Scatter shrinks with area | Q | On disjoint land from 17.4 to 35 M km² by 1.5 to 3.0. The coastal belt and range continuity do not shrink. Earth cannot measure it above about 35. |
| 1 | The 55 M km² row | X as a landmass model | Those cuts cross oceans. Over land, 55 exists only in Afro-Eurasia, with a spread of 10 m in median height against about 63 m. |
| 1 | Continuity may land anywhere for a piece | X (inconsistent) | Composites restrict it (`earth.py:37-39`), cuts do not (`:51`): R11 reads 2.7 points high at the median, 11 at most. |
| 1 | No cut breaches 6.53 | C, and one-sided | 0 of 4,256 compact cuts (largest 6.00). Every lower limit is negative, so a landmass with no rough ground passes. |
| 2 | No rule puts two towns on one node | Q | Claims only grow (`markets.py:67-113`, `410-421`). No code states it. |
| 2 | A level-30 cell admits two points | C, irrelevant | 2.6e-7 expected pairs under 9 mm at 3.2M nodes. |
| 2 | Coordinate-hash keys unique; shared by v32 and v70 | C | 3,200,000 keys recomputed. |
| 2 | The key must be carried in the tables | S | A node-only key recomputes to the same value at every site. |
| 2 | Stronghold, house, event and raid defects | C | Lines as cited. Missed: spared-assault events (`wards.py:336`) and the tests that hold generated keys. |
| 3 | Fixture 1: one row cannot name two armies | Q | `plunder.py:204-252`. The realm is unreachable as built; a reachable one exists. |
| 3 | Fixture 2: no fixed point | C, superseded | The edge is a defect without wards: 45 edges in 39 centuries, one build stopped. |
| 3 | The counterfactual day 199536 | C | `spans.py:1215-1218`: the same sack key and plan in both arms. |
| 3 | Fixture 3: a ward from 520 erases a move of 511 | Q | A real violation (`courts.py:351-355`, `towns.py:510-517`); the subjection is supplied by hand. |
| 3 | The closing occupation avoids the cycle | Q | Only if every court move that reads end-of-century sizes is a closing act, the war-caused ones too. |
| 4 | Method: rank join, receivers, sample, gauges | C | Reimplemented; equal on every cell. |
| 4 | Levels 1 and 2: no receiver differs | Q | On the visible disc. Inside the reach 743 and 955 differ, near the rim. |
| 4 | Level 3: 674 / 657 / 557 receivers with equal routed heights | Q | From 2 to 4 flats a pair; filled levels differ by 0.33 m at most. |
| 4 | Discharge nearly the full flow apart at the 90th percentile | Q, misleading | The 179 gross cells are small inherited rivers. The trunk agrees within 0.06 %. |
| 4 | Cause: the moving parent and the window's crossings, walls and seals | S | Parent: 0 receivers, 0.04 %. Seals: 433 of 674 receivers and all 170 on rivers. |
| 4 | The docstring at `planet_region.py:854-862` claims too much | C | — |
| 5 | Both overlays check a sample of positions | C | `overlays.py:256-279`, `393-415`. |
| 5 | Digest the stored bytes of what the reader loads | Q | Ocean depths are stored and never read: sea-floor work would refuse every history. |
| 5 | Lean to seed 1337 for the smaller imbalance | S | "L1" is four drawn continents; each seed has one outlier. |
| 5 | Up to an hour a history | C for old code | 1,641 s in November, 1,361 s of it the potential. |
| 6 | The kernel alone cuts the head | C, and stronger | `planet_kernels.py:697-723`; the 1,100 m node is irrelevant. |
| 7 | Equal pre-fill ground follows from the order of stages | S | Byte-equal at 200k between `dfd8487^` and HEAD. |
| 7 | A downhill incumbent makes cycles | X as a test of the proposal | The cycles come from mixing the exported heights with the routing surface. |
| 8 | The all-node cross-tab | C | 676,026 / 31,468 / 29,551 / 12,054. |
| 8 | Chain contraction gives a readable report | X | 620,729 of 749,099 land nodes are break points. |
| 9 | 0.677 GiB, 0.14 s a century, symmetric, unit L, positive D | C | And D is at least 1 for every graph. |
| 9 | Identical bytes on repeats | Q | In one process on one kernel. Four kernels give four hashes. |
| 9 | 6.528 GiB peak | Q | Committed, of which about 2 GiB is touched. The guard counts committed memory. |
| 9 | Start instrumenting with slack to the cutoff at the node | X | The first flip is decided at the node's neighbour. |

## 3. Corrections

### To Codex

- **§1.** The cause is not composition or concentration; those say which gates miss.
  The cause is that a leave-one-out range is used as if it were a sampling error.
- **§2.** The exact-bits key cannot be recomputed from a record, and the carried column
  is state with nothing to carry.
- **§3.** With the fixture's own people the production lineage makes no partition:
  `lineage.link` returns `pred=[0,1]`, kingdom 1 goes on and kingdom 2 is taken. The
  shares .51 and .49 contradict the people (`lineage.py:188-195`, `231-244`).
- **§4.** The level parent is not a cause at level 3. "Differences approaching the full
  flow on shared rivers" describes brooks that entered through different crossings.
- **§5.** The seed table compares history's landmasses, not the owner's continents.
- **§7.** `ordered.py` tests a weaker mechanism than the one proposed.
- **§9.** A second runtime is not needed to see the bytes move: a second kernel on this
  machine suffices.

### To my own earlier readings

| Where | What I said | What holds |
|---|---|---|
| N1 | The key is computed once and carried | Recompute it; carry nothing. |
| N5, step 2 | Judge a move-in on sizes from before the century | Changes 264 of 594 decisions (164 lost, 63 new, 37 elsewhere), mostly through growth inside the century. Withdrawn. |
| N6 | Scale the band 1.1 to 1.3 times by landmass count | It scaled the wrong quantity. The band is no error of a mean. |
| N7 | A child process bounds the transient; 4.7 GiB; no tolerance; save the factor with a snapshot | The guard counts children; 5.27 GiB; 1e-12 remains; a refactor costs 2.8 s. |
| N8 | A keyed tie-break inside a small margin | Premature: margins are 1e-5 to 1e-3, the noise between exact solvers 6e-12. |
| N2 | Four arrays, written by terrain, checked by the overlays | Misses the radius, discharge, climate and an absent optional field; eight joins need it. |
| 3.4 | Held trunks capture land because the head is pulled down | The head explains the depth of the cuts. Most of the 10.5 % comes from holding the final course through all of erosion. |
| 3.4 | The v70 floor never binds at 200k | It binds at 4 nodes, up to 9.6 m; no receiver changes. |
| N4 | Receivers agree between windows | At 800k. At level 3 on v70 they differ in flats. |
| Decisions note | The far sea's area follows the drawn coast | Wrong for FS1: the generator misses it on Earth's own coastline. |
| §9 | The rehearsal after the parent study | The board allows it at any time on the build that exists. |
| Brief to my worker | The parent cell as the routing unit | Fails on realism ([4.4](#44-window-water)). |

## 4. The nine problems

### 4.1 The scorecard's root

**The band answers "how much does Earth's figure depend on one continent", and it is
used for "could this be another Earth".**

- **The arithmetic** (derived; checked by hand on two gates). For a share, leaving out
  continent *j* moves Earth's figure by `w_j (E − x_j) / (1 − w_j)`: a third of the
  continent's own departure when the four weigh alike. The jackknife multiplies
  leave-one-out departures by `n − 1` for this reason, and rule (a) does not.
- **By hand.** Land above 1 km: the continents read 23.2, 21.5, 21.9 and 13.1 %, a
  spread *s* of 4.6 points. The band's narrow side is 3.0 points from Earth: 0.66 *s*.
  Broad high ground: *s* is 6.3 points, the narrow side 1.8: 0.29 *s*.
- **What another world would do** (reasoned, normal model). A world of *k* Earth-like
  continents differs from Earth by `s √(1/k + 1/3.67)`: 0.71 *s* for four, 0.87 *s* for
  two. It passes a gate with probability 0.41 to 0.85 (four) or 0.35 to 0.76 (two).
- **The landmass rule** has the fault the third reading named, now measured on Earth:
  of 67 disjoint contiguous pieces of 17.4 M km², 41 miss it.
- **A count does work** (measured). Read
  `z = (x − E) / √(s² (1/k + 1/3.67) + (0.1 E)²)`, with *k* the Kish count of the
  world's pieces. All 16 two- and three-continent Earths, alone and with the residual
  land, read 1.33 or less. Today's band would need widening up to 2.7 times. Both v70
  builds read under 1.
- **What Earth can say about size.** Only Afro-Eurasia (79.3 M km² free of ice) and
  the Americas (38.2) reach landmass size. Disjoint pieces of 17.4 M km² scatter twice
  as widely as the four continents (218 m against 100 m in median height); pieces of 35
  scatter like them (83 m). So the continents behave like pieces of their own size.
  Which way a level moves with area depends on the sampler for five of the twelve
  measures.

**The simplest rule the evidence carries.**

1. **Planet reading:** the *z* above, a warning beyond 2, for any number of landmasses.
   One dominant landmass needs no special case: *k* falls to 1 and the band widens.
2. **Landmass reading:** print the position in Earth's range. Information only.
3. **Veto, if the owner wants one:** more extreme than any compact piece of Earth of
   17.4 to 20 M km², widened by a tenth of Earth: median height outside 131 to
   1,038 m, land above 1 km outside 1.7 to 52 %, rough land outside 6 to 71 %, flat
   land outside 13 to 39 %. It binds on both sides, where 6.53 lets a landmass with no
   rough ground pass. Both v70 seeds pass it.

**What this establishes:** Earth's level, a spread at about 31 M km² with three degrees
of freedom (so *s* is known within 0.57 to 3.7 times), and an envelope of real pieces.
**What it cannot:** any rejection rate, the spread above 40 M km², a generator's own
spread, or a reading of tectonic setting. **The owner's judgement:** whether a veto
exists, and whether a world that warns is wanted anyway.

**ADR-0180 and M5.** The reference file stays the formal certificate. It is a contract
that an Earth-like generator fails most of the time, so a pass shows fitting to these
bands as much as likeness to Earth. That is a finding for the ADR that replaces
decision 4 when geography resumes. Nothing changes now.

**Next, with no build:** raise Earth's sea by 100, 200 and 500 m, set the heights to the
new level and score each landmass that results (about a minute and 3.4 GiB a level).
These are real landmasses with coasts, so the coastal belt and continuity mean
something. If their spread disagrees with the pieces, the envelope is the wrong veto.

### 4.2 The town key

**Key = hash(town, the node's level-30 cell), computed where it is needed.**

- **Why not the stored coordinates** (measured on v70). Coordinates rebuilt from the
  record's longitude and latitude differ in bits on 2,935,761 of 3.2M nodes. The
  coordinate hash changes on each; the cell changes on none. The one-off rewrite and
  every reference resolved from a record need exactly that path.
- **Why not a row number.** An edit of the mesh generator with the same count keeps
  every key and moves its place. The rule against node numbers guards against this.
- **Stability** (measured). Regenerating the mesh now, with the processor's wide
  kernels off, and across the stored meshes of v8 to v68: no bit differs. Another numpy
  version or machine is untested. If a bit drifted, 1 node lies within 1e-16 rad of a
  cell boundary and 95 within 1e-14; the coordinate hash would change on every drifted
  node. One path only: longitude and latitude through `cell_of`.
- **Collisions.** 4.4e-6 over all nodes at 60 bits. Keep the loud check over live and
  deserted towns, and add the check that no new site lies on a deserted node.
- **Scope.** A key names a place. The same mesh gives the same keys, on v32 and v70
  alike, and that is right. A reference is bound to a world by the ground's digest
  ([4.5](#45-the-provisional-parent-and-the-grounds-identity)). A change of mesh
  orphans every reference; nothing is moved to the nearest node.
- **What the change moves** (from code). The rules draw by node, so sites, sizes,
  kingdoms and wars stay. Town names change (`names.py:56`), and so do residents,
  household counts, the days of sacks (`spans.py:1216`) and the players' opaque keys
  (`player.py:145`).

**In the same change:** strongholds keyed by node cell and build century, and looked up
by key (`overlays.py:756-764` keeps one a cell); the place of town events at level 30;
the town in the key of a spared assault; the raid key by attacker, defender and
crossing (the seed-1 failure); and, for decision 2, the ruling kingdom on "abandoned"
and "resettled" events and the cause of an abandonment where the rule knows it.
**Can wait:** houses and kingdoms (rare, loud, untouched by town keys).

**A rebuilt town's page today** has the three events at century precision, the
founding year, the peak and the sizes by century. It cannot show another people:
history refuses several peoples (`people.py:189-191`). That waits for several peoples
in one history.

**Done when:** the 800k replay 2000 → 2100 passes; every snapshot array but the key is
byte-identical to the build before the change; twins get distinct keys; removing one
leaves the other's; a town deserted, saved, resumed and resettled gives the rows of an
uninterrupted run; seeds 1 to 9 of the synthetic world build.

### 4.3 LW-R8

**The loop is real and reachable, and its edge is a bug.**

- **Reachability** (measured, real rules wrapped and unchanged, seeds 2 to 8 on the
  synthetic world to 1500). Nineteen partition heirs put a plunder chance on a town
  another heir took; 4 towns had one sack row for two armies; 57 move-in storms hit a
  town another war had sacked. The fixture's realm cannot arise, but people of 20,000
  and 9,000 for A and 6,000, 5,000 and 30,000 for B give a partition with shares .45
  and .55.
- **The edge** (measured). `plunder.storm` adds the taking war to another war's sack
  (`plunder.py:287-296`), and `_sacks_first` then makes the taking war wait
  (`dating.py:354-355`). There were 45 such edges in 39 centuries. Without them 44 wars
  move, by 15 years at the median and 76 at most. Seed 9 has two wars that wait for
  each other and does not build.
- **On Aethelara it is rare:** no sack with two causes among 6,283 in 68 centuries.
- **Court moves leak in both directions** (from code, counted). A move caused by a war
  is dated at the war's end, but it is decided on end-of-century sizes
  (`towns.py:514-517`). So later harm, or a ward that removes it, changes a move dated
  decades before. In three Aethelara histories 17 of 147, 20 of 154 and 50 of 416
  causeless moves precede a later sack of a seat or a conquest of the kingdom.

**The design I now defend** (the worker's, with one change of mine):

1. **Now, as a fix:** a storm writes its own row, keyed by the taking war and the
   town, and the sack branch of `_sacks_first` goes. Dates change; damage does not.
2. Plunder and a capital's sack by different armies get separate rows. Damage stays the
   one "sacked this century" that `plunder.damage` computes (`plunder.py:322-342`).
3. `capitals` and `move_in` stay as they are. **Every court move that reads
   end-of-century sizes is a closing act of the century,** and so is the storm of an
   occupation, checked against wards at the close.
4. Raids walk to the next untried prize with travel charged, as Codex designs.

**My change to step 3:** record a closing act at century precision with its war as the
cause ("in the 1500s, after the conquest"), not on an invented last day. Unrest and
high seats are recorded so already.

**What each design changes.**

| | N5 (third reading) | Codex (fourth) | This design |
|---|---|---|---|
| Sack records | One a war and town | One a town and century, with dated attempts beside it | One an act; damage once a town |
| Move-in decision | Sizes before the century: 264 of 594 change | As today | As today |
| Court move's date | War's end | Century's close | Century precision, caused by the war |
| New record kinds | None | Attempts, effect dates, a closing date | None |
| Decision 3 | Kept | Kept | Kept |
| Tests that change | Many | Several | `test_history_dating.py:525`, `test_history_wards.py:119-133` and `157-168`, `test_history_wars.py:402`, and any that date a caused move at the war's end |

**Is the closing act sound?** Yes: it removes the cycle without moving an outcome. It
does move something else. A ward that covers only the century's end blocks every
occupation storm of that century, and a conqueror's court arrives up to 99 years after
the war in any reader that needs a day. Both are the owner's to accept.

**Done when:** seed 9 builds; no war waits for another through a sack; no record is
dated before a cause; the three fixtures pass on the reachable partition; the turnover
figures move only in dates.

### 4.4 Window water

**One mechanism, the seals, makes the alarming figures. What remains is a boundary
that follows the camera.**

- **What decides a receiver** (measured, a replay of `window_flow` with switches). In
  the priority flood a cell under fill takes its flood parent. In every differing case
  the flat's fill level differs, because its spill lies on another section of the rim
  or on one a seal raised. The order of ties never decides: 0 cases in 18 comparisons.
- **The split at level 3, pair AB, visible disc:**

  | Variant | Receivers | On rivers | Rivers over 1 % apart | 90th percentile |
  |---|---:|---:|---:|---:|
  | Parent swapped, centre kept | 0 | 0 | 0 % | 0.04 % |
  | Rim only | 279 | 0 | local only | 5.4 % |
  | Rim, entry walls and inflow, no seals | 241 | 0 | 36 % | 1.9 % |
  | Today | 674 | 170 | 51 % | 96 % |

- **Genuine or correspondence?** Both, and neither is the trunk. Of 393 river cells
  over 1 % apart, 179 are gross and vanish without seals; 214 are 1 to 2 % from
  different entry sets (12 and 14 crossings) and catchments cut by the reach. Every
  level-3 river is inherited: the window covers about 120 km², less than the catchment
  behind its own river threshold. Cells whose upstream touches no rim, entry or
  differing receiver agree exactly: 177,671 cells, difference 0.
- **How far the rim reaches.** The farthest differing receiver lies 26 cells from the
  rim at level 1, 56 at level 2 and 190 to 275 at level 3, against a pad of 62 to 69.
  Flats carry a rim decision across a level-3 window.

**Three designs, judged.**

| Design | Result |
|---|---|
| **The parent cell as routing unit** (mine) | Prototyped at level 1. Receivers equal by construction, and it floods the land: 60 % of today's river cells remain, 6.2 % of land lies under more than 10 m of fill against 0.4 %. Today's level 1 disagrees with the planet node by node (−87 % to +34 %), so forcing the planet's attribution fails. **Rejected.** |
| **Fixed domains with parent budgets and single ports** (Codex) | Sound, and its port step meets what the prototype measured: in a tenth of parent cells the port lies 29 m or more above the cell's low point. **Keep as the last step, if needed.** |
| **World-fixed routing sheets** | Below. **Recommended.** |

**The design.** Per level, a world-fixed grid of sheets. A sheet is routed with a fixed
halo and its result is kept by address, like a tile. A window routes the sheets it
touches and crops; each cell takes its water from its own sheet. Four things must be
fixed with it:

1. **The routing grid by level.** Today the cell size follows the window's pixels
   (`planet_region.py:866`), so one level at two radii routes on two grids.
2. **Entry walls by sheet, and no seals** unless the test below needs them.
3. **The halo by level:** at least 60 cells at levels 1 and 2. Level 3 needs about 300
   (5.7 km), which leaves about 0.1 % of cells.
4. **The level parent addressed by sheet.** It already routes world-fixed nodes on kept
   tiles (`planet_levels.py:61-125`); only its circle follows the camera. Then every
   river the parent resolves enters with the parent's discharge.

Placement spread is then zero by construction, and the honest measure becomes the jump
across a sheet's edge. Today's pairs already estimate it: at a gap of 160 cells the
90th percentile is 2.2 % at levels 1 and 2. A 2 % jump is about 1 % of a drawn width.

**Acceptance, by kind.**

| Kind | Criterion |
|---|---|
| Elevation | Bit-equal at shared points across placement, radius, request order and cache state, lake floors included. |
| Topology | No receiver differs between windows of a level. At seams: no cycle, no dead end, no mismatch at levels 1 and 2, at most 0.5 % of seam cells at level 3. |
| Discharge | No placement spread. Seam jump on rivers the parent resolves: 90th percentile at most 2 %, median at most 0.5 %. |
| Parent and child | At each halo crossing the child's discharge is the parent's plus local runoff, the local part within 1 % of the parent's budget. The main stem within 5 % of the parent. The parent's arrays unchanged. |

**Experiments that could disprove it** (diagnostics; none changes `src/`):

1. Two adjacent level-3 sheets with halos of 62, 160 and 320 cells. If more than 1 % of
   seam cells still mismatch at 320, flats must be contracted across sheets.
2. Seals off on five more pairs at levels 1 and 2, the 28,000 km² river of the seal's
   own docstring among them. If a big river leaks out beside its entry, seals stay and
   become sheet-fixed.
3. One centre at two radii on one level.

**The lake floor.** Codex's stencil is sound. Its smallest form: a fixed lattice in the
site's own frame at the level's finest spacing, the same inclusion test on the ground
before basins, the minimum kept by site and level, overlaps joined by the existing
maximum. Refining towards minima is not needed: agreement needs a fixed point set, not
the true minimum.

**Limits.** One river reach on one planet, and no lake in any window.

### 4.5 The provisional parent and the ground's identity

**One digest, owned by history, over what history read.**

- **What each proposal lets through** (measured, mutations of v70 in memory). The four
  arrays of N2 accept a doubled discharge, rain cut by a tenth (capacity falls from
  1,577 to 1,555 million), another radius with equal arrays, and a missing basin
  field. Codex's stored bytes refuse all of these, and also a change of ocean depth
  alone, which history never reads (`capacity.py:152`, `relations.py:195`).
- **The contract.** `ground_sha256` over the radius and each field as history's reader
  returns it, ocean heights set to zero at the read, one tuple of fields serving the
  reader and the digest. It is stored in the history, the player export and the
  campaign. The planet's build hash stays as provenance.
- **Eight joins check it:** continuation, people, find, knowledge, both overlays,
  `world view --mask` and the reference report. Four of them pair by the build hash
  today and would refuse an identical planet rebuilt on a newer runtime. The mask
  checks an array's shape only (`cli.py:156-164`).
- **Twins and players.** Twins share the planet, so the export stays byte-equal with
  the digest in it. A masked planet later needs digests by block.
- **A gap neither review saw** (from code). The app shows a history only on a planet it
  has just generated (`world_view.py:1188-1190`). LW-G5 assumes the planet map comes
  from the build. While geography is paused the two are the same. After the first
  relief change a correct check refuses the regenerated planet. **Before geography
  resumes, the app must open a stored planet build.**

**The parent study.** Codex's protocol stands, with four amendments.

1. **Write the predicted shifts first.** Much is known without a history: v70 has
   7.9 % more capacity than v32, 34 % arid land against 27 %, a median height of 375 m
   against 724 m, two settled cores on the largest continent where v32 has one. One
   pair cannot tell a parent's effect from divergence; a prediction can.
2. **A control for determinism:** v70's centuries 100 to 300 twice, byte-equal.
3. **Compare node by node** on the shared mesh.
4. **Freeze after the keys and the factorisation.** The digest changes no output.

**The two seeds, for this owner** (measured; no build).

- The drawn map holds coastlines and nine named continents. Its elevation, river and
  settlement layers are empty. Heights of the two seeds correlate 0.20 on 0.25° cells:
  two unrelated mountain layouts.
- History's "first landmass" joins four drawn continents. The high one on the main
  seed is Tharkeniss Oul alone (609 m, 28 % above 1 km; 253 m on seed 1337). Seed 1337
  has its own: Valdruun Sel (792 m against 128 m).
- On what history reads the seeds differ by 5 % or less: capacity 1,577 and 1,627
  million, good land 62 and 65 %, arid 34 and 32 %.
- The difference for play: the largest continent has two settled cores on the main
  seed, the larger with 56 % of its good land, and three on seed 1337 (40 %).

**My recommendation:** the imbalance is no reason for either. Three technical points
favour the main seed: it shares its mesh with v32, so the study can compare node by
node; the window measurements were made on it; it passes the two margin depths seed
1337 misses. The rest is how the mountains look, which is the owner's. I do not pick.

**What the owner needs to see first:** the two relief pictures side by side; the two
diagnostic sheets under `parent/` (climate with rivers, and capacity); one or two
level-1 windows on a likely home region of each seed. And one question answered: are
the mountains to lie where the owner chooses? Then drawn ranges
([ADR-0185](../../adr/0185-drawn-ranges-replace-the-generated-uplift-under-them.md))
matter more than the seed.

### 4.6 Held courses

**The cut is the rule, not an accident of it.**

- **From code.** `hold_courses` puts every course node below its lowest off-course
  neighbour (`planet_kernels.py:708-713`); a free source starts with no bound above
  (`:699`). ADR-0183 holds a course as the lowest line of its valley, so a source is
  made a pit. Codex's 1,100 m node changes nothing: the result is the same at 90 m. A
  source whose steepest descent already follows the course is still cut, 100 → 79.5 m.
- **A second defect.** The docstring promises that no node falls below the level it
  drains to. Only the last node is floored: an interior node fell from 150 to 9.5 m
  with the last held at 50.5 m.
- **Is the synthetic graph a fair failure?** Yes. One application of the hold to a
  free build's own surface and trunks lowers 2,732 of 6,409 trunk nodes by more than
  1 m, 625 of 977 sources among them, by 361 m at the 99th percentile. On eroded
  ground 64 % of sources have a lower neighbour off the course.
- **A rule that keeps the purpose** (prototype). Never lower a free source; lower each
  next node just enough to be the steepest descent of the one before. On natural
  trunks 139 nodes move more than 1 m, 11 m at most. Through the whole erosion at 200k
  the source cut falls from 55 to 0.1 m at the median, and land to another outlet from
  10.5 to 8.8 %.
- **So the land is lost elsewhere.** Holding the final course through all of erosion
  moves most of that land, whatever the rule at the source.

**Limits.** Untested on courses drawn against the drainage, which is what ADR-0183 is
for, and on tiles. Placement checks geometry only (`planet_courses.py:567-624`), so
every drawn source is such a pit today; how deep on real drawn rivers is unmeasured.
**Next, when geography resumes:** ADR-0183's own synthetic courses under both rules.

### 4.7 The incumbent fill

**It works on one surface. Codex's test mixed two.**

- **Equal ground before the fill** (measured). HEAD and the commit before `dfd8487`,
  from frozen copies at 200k, give the same bytes entering `fill_basins`. On the 3.2M
  pair 96.8 % of the land nodes whose height differs lie in basins and 98.3 % within
  five links of one.
- **Why `ordered.py` found cycles.** It tests "downhill" on the exported heights, and
  2,838 of v70's own land edges do not descend there. The export is not the routing
  surface: lakes, pit fills, cones and ice differ.
- **The proposal itself** (measured at 200k, the fill replayed on the captured ground;
  receivers strictly descending on the new routed surface; no cycle; heights equal by
  construction). Land to another outlet:

  | Rule change | As coded | Ties only | Half the steepest slope | Any descent |
  |---|---:|---:|---:|---:|
  | Head slope 1.1 → 1.0e-3 | 0.898 % | 0.898 % | 0.157 % | 0.006 % |
  | A floor of 2.13 cells (the analogue of v70's change) | 3.657 % | 3.657 % | 0.921 % | 0.326 % |

- Exact ties never occur. The figures the grade was meant to move are all read from
  heights, so they are untouched. The price: a kept river is not on the steepest
  edge, at 0.8 to 0.9 of its slope at the median.

**What it is for.** A rule that acts after erosion, on a pinned world: the build reads
its predecessor's receivers and keeps one that still descends with at least half the
steepest slope. It is no help against a change of erosion.

**Limits and next.** Ground routing only, with rule analogues at 200k. The real v69 →
v70 replay at 3.2M is one captured ground (about 10 minutes and 6 GiB) and the stages
after it. It waits for geography.

### 4.8 Reach comparison

**The cross-tab is right, and two things hide in it.**

- **A third of "changed outlet" is trivial** (measured). Of 5.785 % of land, 1.58
  points moved their mouth by one link and 0.42 are the same closed lake under another
  number. Lakes must be matched by footprint.
- **"Unchanged" hides flow.** Of the 150,632 unchanged nodes that drain 1,000 km² or
  more, 30,061 change area by over 10 % and 15,081 by over 50 %; 3,261 cross the
  25,000 km² display threshold. Rivers appear and vanish on the map inside the class
  the table calls unchanged.
- **Contraction barely contracts:** 83 % of land nodes are break points. Following each
  divergence to where it rejoins is cheap: 41,605 starts, 0.34 s, 78 % rejoin on land.

**Three jobs, three mechanisms.**

| Job | Mechanism |
|---|---|
| Detect change | Every edge classed, and beside it each node's change of drained area, its crossings of display thresholds, lake footprints by overlap and the distance a mouth moved. About a second at 3.2M. A display cutoff sorts the report and never decides. |
| Establish correspondence | Divergence walks and a many-to-many table of transferred area, on one mesh. Across meshes a scored candidate, never a fact. |
| Preserve identity | Do not change the drainage: the pinned world keeps its eroded ground, and later rules route with the incumbent. Then authored anchors (river, distance, bank). An ambiguous anchor is shown to the owner, never snapped. |

**Untested:** named rivers; v70 has none.

### 4.9 The solver

**Factor it ourselves: the bytes then depend on nothing but the code.**

- **The mathematics** (from code). The matrix is the identity plus a graph Laplacian
  with positive weights (`potential.py:58`, `95-99`): symmetric positive definite, every
  pivot at least 1, on any graph. No pivoting is needed. Components (21 at 800k, 28 at
  3.2M) are blocks; isolated nodes keep their density.
- **The wide residual** is larger by the growth of the matrix norm with the square of
  the range: (100/15)² = 44, observed 70 and 107. The error against SuperLU is 5e-15
  for both ranges.
- **Reproducibility** (measured, 800k, one process a variant).

  | Solver | Four processor kernels | One thread against all |
  |---|---|---|
  | Today's conjugate gradients | 4 hashes | 2 hashes |
  | SuperLU factor and solve | 4 hashes | 1 |
  | Own LDLᵀ in Numba | 1, also under 4 compiler targets | 1 |

  So today's builds are not invariant to the thread count, and Codex's "identical bytes
  on repeats" holds in one process.
- **The own factorisation** (`solver/ldl.py`, about 150 lines: nested dissection by
  level sets, then an up-looking factor). At 3.2M: ordering 44 s once a build, 2.8 s a
  range to factor, 0.17 s a century for both solves, 0.85 GiB kept, peak 3.27 GiB
  committed against SuperLU's 6.53. SuperLU and it give identical digests in 19 of 19
  centuries at 800k.
- **The first flip** (measured replay, 800k, century 1400). Both solvers pick the same
  149 seats. The node's potential is far above the density cutoff and no rival owner
  is near. The node is labelled because its neighbour is popped inside the reach limit
  of 840 h: at 839.989 h with today's solve, 840.003 h exactly. `least_cost` labels
  any node relaxed from a popped one (`graphs.py:81-88`), though this node's own cost
  is 87 h past the limit.
- **Margins** under an exact solve: none of the reach, owner or density margins is
  under 1e-4 but one, against 6e-12 of noise between two exact solvers. A keyed
  tie-break has nothing to decide. Count margins as a diagnostic.
- **A range override** costs a numeric refactor (2.8 s); the plain graph is built once
  and cannot change between centuries (`world.py:228`, `step.py:482-485`).

**Integration.** A factor kept on the world: the structure once from the plain graph,
the numbers by range value. `kingdoms-potential@1` becomes `@2`. **Done when:** small
graphs with components and isolated nodes equal a dense solve; every pivot is at least
1; a full 800k history is byte-equal over two runs and under another kernel and
compiler target; the stage takes under 0.3 s a century at 3.2M; the committed
increment stays under 1 GiB.

**Not settled:** a second machine, and whether the guard's eight processors change the
thread count of today's solve. The own factorisation makes both moot.

## 5. Answers to the six questions

1. **Can a closing occupation reach an earlier rule through another reader?** Yes:
   the faith's high seat. The occupation's scar lowers the town's size
   (`towns.py:538-541`), sizes go to `faith_land` (`step.py:918-921`) and to
   `high_seats` (`faith.py:636`), which writes a fact at century precision. It reads as
   holding all century. The court's town also sets the garrison (`towns.py:542-544`).
   Roads and unions are not reached. The rule for years inside a century must say
   which holder a reader gets before the close.
2. **Can the lineage give A a non-capital share and B both towns?** Not with the
   fixture's people: no partition forms ([3](#3-corrections)). With 20,000 and 9,000
   people for A and 6,000, 5,000 and 30,000 for B it does. The oscillation with a ward
   was not rerun on that realm; the cycle without a ward is measured on seed 9.
3. **Can the regional parent give a stable crossing and budget without the finer
   level?** At planet scale yes, today. At levels 2 and 3 not as built, and by a small
   change: address the level parent by sheet. Only the parent level's tiles over the
   sheet and its halo are made.
4. **Do contiguous, disjoint regions break the area result?** No for the spread, which
   shrinks 1.5 to 3.0 times from 17.4 to 35 M km². Yes for the levels: only rough
   land (up), rough lowland (up) and the coastal belt (down) keep their direction in
   all three samplers. Above 35 M km² Earth has too few pieces to say.
5. **What is the first unequal spill at level 3?** A flat's fill level, set by where
   its flood leaves across the rim. The wall alone reproduces 279 of the 674 receiver
   changes and none on a river; the seals add the rest.
6. **What decided the first flip?** The reach limit at the node's neighbour, by
   0.011 h. A range override refactors in seconds; an isolated component is its own
   block and an isolated node keeps its density.

## 6. The designs side by side

| Topic | Codex, fourth reading | Fable, third reading | Defended now | Why |
|---|---|---|---|---|
| Town key | Hash of stored coordinates, carried | Level-30 cell, carried | Level-30 cell, recomputed | Survives the record's longitude and latitude; no state. |
| LW-R8 | Attempts, one economic sack, closing occupation | Sacks by war and town, earlier sizes | Rows by act, damage once, closing acts at century precision | Today's outcomes; no new record kind. |
| Scorecard | Read in context; 6.53 as a flag | Three questions; a count multiplier | Predictive *z* with a count; an envelope as the optional veto | Passes every composite Earth; binds on both sides. |
| Window water | Fixed domains, parent budgets, ports | Three exact tests; parent cell (brief) | Sheets, no seals, parent addressed by sheet | Zero spread by construction; a forced port lies 29 m or more above its cell's low point in a tenth of cells. |
| Solver | SuperLU's factor copied out | The same | Own LDLᵀ | The only one whose bytes survive another kernel. |
| Ground identity | Stored bytes of history's inputs | Four arrays | What the reader returns, at eight joins | Refuses each wrong pairing, accepts sea-floor work. |
| Incumbent | Parked | Proposed | Works at 200k; waits for geography | No cycles on one surface. |
| Reach report | Edge classes and chains | Reach classes at a threshold | Edge classes and area transfer | Chains do not compress; areas move inside "unchanged". |

## 7. New proposals

Each: the problem, the mechanism, why it could do better, cost, risk, the smallest
test that could refute it, and my recommendation.

### N10. A seed sweep on the synthetic world

- **Problem.** Rule failures stop a history after an hour at 3.2M nodes. Three such
  failures are now known: town twins, the dating cycle, the raid collision.
- **Mechanism.** A slow-tier test builds the tests' 3,000-node world to 1500 for seeds
  1 to 9 and asserts completion. Eight seconds for two seeds today.
- **Why better.** It found two production failures that 68 centuries of Aethelara did
  not. A coarse world has short paths and close neighbours, which is where identity
  and ordering rules break.
- **Cost.** One test; no new code.
- **Risk.** It finds failures that never occur on a fine world, and they get fixed
  first. That is cheap, and an exception that stops a build is never acceptable.
- **Refute it:** if seeds 1 to 30 show nothing beyond the two known failures.
- **Recommendation: adopt, first.**

### N11. The rehearsal now, on a pilot province

- **Problem.** Two reviews have ordered four batches before the owner has played one
  minute. The board places the rehearsal "at any time and with no package".
- **Mechanism.** The owner picks one region of about 300 km on the existing reference
  history and plays 45 minutes on one town. The same region then becomes the fixture
  for every track: its windows for the water tests, its towns for the key rewrite, its
  revealed cells for LW-G5, its page for a rebuilt town.
- **Why better.** One place ties geography, history and play together, and the
  owner's list of unanswered questions orders the work by use.
- **Cost.** The owner's hour. No slot.
- **Risk.** One region overfits. Keep the planet-wide gates.
- **Refute it:** if the list contains nothing that reorders board step 5.
- **Recommendation: adopt.** This is the proposal I rate highest for the owner.

### N12. A world at a glance, and mountains by hand

- **Problem.** The choice of a parent is made from one relief picture a seed, and the
  seed decides where every mountain lies.
- **Mechanism.** One command that writes, for a planet build, a sheet with relief,
  climate with rivers, history's capacity and a table by drawn continent. The scripts
  exist (`parent/render.py`, `measure.py`). It serves the seed choice now and "draw
  again" (LW-K4) later. Beside it, the owner decides before the first real campaign
  whether to draw the ranges.
- **Why better.** The owner judges the world by its look, and the table names the
  continents the owner named.
- **Cost.** Small for the sheet. Drawn ranges mean a new planet build and a new world.
- **Risk.** The sheet becomes a second scorecard. Keep it to readings.
- **Refute it:** if the owner chooses as easily from the two pictures alone.
- **Recommendation: adopt the sheet; the ranges are the owner's call.**

### N13. Closing acts at century precision

- **Problem.** A decision made on end-of-century sizes carries a day inside the
  century, so later events and wards can change the past.
- **Mechanism.** Such a decision is recorded "in this century, after its cause".
- **Why better.** The record says what the rules know, and no last day is invented.
- **Cost.** The readers that sort by day need a rule for such rows.
- **Risk.** Pages read vaguer; the present of a place inside a century needs the
  convention of answer 1.
- **Refute it:** one reader that needs a day and cannot take the convention.
- **Recommendation: adopt with the R8 design, if the owner accepts it.**

### N14. Sheets, and the seam as the measure

As [4.4](#44-window-water). **Risk:** a seam seen inside one window, where today's
dependence is hidden. **Recommendation: run the three diagnostics now; build when
regional work resumes.**

### N15. The predictive reading and the piece envelope

As [4.1](#41-the-scorecards-root). **Risk:** *s* rests on four values; the envelope
depends on the shape of the pieces. **Refute it** with the flooded Earths and with
elongated pieces. **Recommendation: investigate with no build; decide in the ADR.**

### N16. The receiver rule and incumbent routing

As [4.6](#46-held-courses) and [4.7](#47-the-incumbent-fill). **Recommendation: park
until geography resumes.**

**Withdrawn:** the parent cell as routing unit, the move-in on earlier sizes, the
count multiplier on today's band, the keyed tie-break, the carried key.

## 8. Revised order

**After the factorisation a 3.2M history is cheap.** In November it took 1,641 s, 1,361
of them in the potential. So the order follows review effort, not the slot. That
estimate is checked by the determinism control before anything depends on it.

| Step | Work | Needs | Cost | Done when | Stop or reconsider if |
|---|---|---|---|---|---|
| 0 | **Rehearsal** on the existing build (N11). The owner looks at both seeds. | — | The owner's hour | A list of unanswered questions | — |
| 1a | **Seed sweep** (N10) | — | One test | Seeds 1 to 9 fail where known | — |
| 1b | **Keys:** town, stronghold, town events, spared assault, raid; kingdom and cause on desertion events | — | One change, many tests | [4.2](#42-the-town-key) | A snapshot array other than the key differs |
| 1c | **The storm's own row** and no wait edge | — | Small; two tests change | Seed 9 builds | A date moves in a history without a merged sack |
| 1d | **Own LDLᵀ** | — | About 150 lines | [4.9](#49-the-solver) | The ordering cannot be brought under a few seconds or kept |
| — | Full suite; the 800k history to 3000 | 1a–1d | One slot | Completes | Any exception |
| 2a | **Ground digest** at eight joins | — | One change, eleven tests | A v32 history is refused on v70 | — |
| 2b | **The app opens a stored planet build** | — | Unsized | A pinned planet shows with its history | — |
| 2c | **Parent study:** predictions written; control; v32 and v70 main | 1b–1d | Three short slots | Each land-driven figure moves as predicted | A turnover figure moves against prediction: two more seeds |
| 2d | The owner chooses the seed; provisional pin | 2a, 2c | — | Recorded | Seed 1337: its own run first |
| 3 | **Causality:** the convention for years inside a century; the rest of LW-R8; dated town control | 1c | Design, then one batch | [4.3](#43-lw-r8) | The owner declines closing acts |
| 4 | **Play:** LW-G0, the first step of LW-G3, LW-G5 | 2d, 3 | Board | Board | The rehearsal's list says otherwise |
| G | **When geography resumes:** the flooded Earths, the scorecard ADR, sheets, the lake floor, the receiver rule, the incumbent, the change report | 2b | — | Each section's criteria | — |

**Against Codex's four batches.**

- **Do the keys, the digest and the solver belong together?** The keys and the solver,
  yes: histories change once. The digest changes no output and blocks nothing in the
  study; it belongs before the pin. The storm fix belongs in the first batch, because
  a dating cycle would stop the study as surely as a twin.
- **Can the calendar convention and the rest of LW-R8 wait until after the pin?** Yes.
  The study's v70 build serves as LW-R8's "before", so no history is built twice.
- **What would invalidate the comparison:** a twin, a dating cycle or a raid collision
  (each stops a build); a fingerprint change between the two runs; nondeterminism; a
  comparison with November's figures, which come from other code.
- **What forces a rebuild of the references:** every bump of a history identifier. With
  the solver in, that is minutes.
- **Removed or postponed:** the carried key column, attempt records, a factor cache on
  disk, chain contraction, a general lineage tool, any masked planet.
- **The slot:** the sweep (seconds) before the 800k history, that before any 3.2M
  run, the control (3 minutes) before the pair. One worker with long runs at a time.

## 9. The standing questions

1. **Sea misses.**
   - *Technical.* The shelf's share (S1) is the drawn map's: on Earth's coastline the
     generator gives 6.5 to 8.3 % over eight floors, inside the band. The far sea at
     200 to 3,000 m (FS1) is the generator's: 5.85 to 7.31 % on those floors, under the
     band on each
     ([accepted for now, 3.8](../../strategy/accepted-for-now.md#38-the-far-sea-at-2003000-m)).
     Codex is right. The two margin depths miss on seed 1337 only, by 13 and 21 m.
   - *Recommendation.* Adoption carries S1 as a reading of the drawn world, and FS1 as
     a known generator defect. The main seed carries nothing else.
2. **A drawn lake's level.** ADR-0184 decides it: the level is the spill, not
   authored; a lake the climate does not fill is partly dry and reported; "always
   full" is a flag. I agree with Codex's addition: an inflow that cannot descend into
   the lake is reported, never solved by moving the outline. Nothing is asked of the
   owner unless an authored level is wanted.
3. **What a rebuild may change once seen.**
   - *Technical.* Nothing seen, and Codex's finer rule is right: unseen content may
     change only where the seen content is proven identical. In practice a campaign
     keeps its history build and its planet build. Two consequences are new. The
     players' opaque keys change with the town key, so the key change must come before
     any book is handed out. And the app must open the stored planet.
   - *The owner's preference:* whether a deliberate correction with its own date is
     wanted as a tool.
4. **The closing occupation.** Sound, at century precision. The owner's part: is "the
   court sat there by the end of the century" acceptable, where today's record names
   the day the war ended?
5. **A veto for an extreme landmass.** None as a gate. If one is wanted, the envelope
   of Earth's pieces. What counts as absurd is a preference.

## 10. Settled

- The town key is the node's level-30 cell, with no year and no counter, recomputed.
- The storm's wait edge is a defect and goes first.
- A move-in is judged as today, on the century's own sizes.
- The pair table, the 4 / 7 / 0 / 4 misses and the residual land.
- Heights of two windows are equal at shared points, the lake floor apart.
- The level parent does not cause the level-3 differences.
- The ground before the fill is equal for v69 and v70 at 200k.
- The head cut is in the kernel.
- The all-node cross-tab.
- The matrix is positive definite with pivots of at least 1; both exact solvers agree.
- The first flip is a reach limit, not a contest of owners.
- Both overlays must check the ground, and N2's four arrays are too few.
- FS1 is the generator's.
- The rehearsal needs no pin.

## 11. Still disputed

| Dispute | What would settle it |
|---|---|
| Predictive band or "read in context" for the planet | The flooded Earths: do their landmasses fall inside *z* of 2 and the envelope? |
| Sheets without ports, or fixed domains with them | Two adjacent level-3 sheets at three halos. |
| Seals: drop or fix by sheet | Seals off on five pairs with a big river near its entry. |
| A court move at century precision or on the century's last day | One reader that needs a day. |
| Own factorisation or SuperLU's | The owner's answer on reproducibility across machines. |
| Does the ward oscillation survive on a reachable realm | Fixture 2 rebuilt on the substitute people. |
| The incumbent at 3.2M | One captured ground and its fill; waits for geography. |
| Which seed | The owner, with the pictures. |

## 12. Questions for Codex

1. **Break the predictive band.** Find a composite of Earth's land that reads beyond 2,
   or an invented landmass set that reads under 2 and is plainly not Earth-like.
2. **Run the flooded Earths.** They need no generator. Does the envelope hold?
3. **Rebuild fixtures 1 and 2 on the reachable partition** through `lineage.link`. Does
   the ward oscillation remain once the storm has its own row?
4. **Which reader needs a day for a court move?** Trace LW-G0's present of a place and
   the pages.
5. **Review `solver/ldl.py`.** Is there a simpler ordering that keeps the fill near
   44 million and runs in seconds?
6. **Seals.** Reproduce the case in `sealed_entries`' docstring with seals off. Does the
   tributary reappear on a level-1 window?
7. **The reach limit.** `least_cost` labels a node whose own cost is past the limit.
   Rule or accident? What moves if the cut is on the node's own cost?
8. **Is anything in history's ground reader left out of the digest by setting ocean
   heights to zero?** Coast distance and the sea's climate fields are the candidates.
9. **Pure function or carried key:** name one path where recomputing gives another
   value than the town was founded with.
10. **Your order:** what in step 1 would you move after the pin, and why?

## 13. For the owner

1. **Play the rehearsal now** on the existing history: 45 minutes, one town, a list of
   what the build could not answer. Recommended.
2. **May the storm fix go ahead before LW-R8's design is complete?** It changes two
   tested behaviours and makes a failing seed build. Recommended.
3. **May a court's move after a conquest be recorded "in that century, after the war"**
   and not on the day the war ended? Recommended; it is what the rules know.
4. **Must a build give the same bytes on another machine, or only on this one?** The
   first costs about 150 lines of our own factorisation and is my recommendation; CI
   and every library update are "another machine".
5. **Which seed?** Look at the pictures below. I see no measured reason for either
   beyond three small technical points for the main seed. If the mountains should lie
   where you choose, say so before the first real campaign.
6. **Do you want a veto for an extreme landmass at all?** I recommend none.

Pictures: `artifacts/aethelara/planet-3200k-v70/relief.png` and
`planet-3200k-v70-s1337/relief.png`; under
`artifacts/research-notes/review-fifth-2026-12-19/parent/`, `seeds-koppen-rivers.png`
and `seeds-capacity.png`.

## Reproduce

Scripts, logs and a report for each topic are under
`artifacts/research-notes/review-fifth-2026-12-19/` (ignored by Git); `NOTES.md` there
is a digest of every figure. Each command runs as
`python tools/heavy.py --timeout MIN --memory GiB -- python <script>`.

| Topic | Folder | Largest run |
|---|---|---|
| Two failing seeds, and the bands by hand | `verify/` (`plain.py`) | 0.66 GiB, 8 s |
| Scorecard | `scorecard/` (`pairs.py`, `partition.py`, `scan.py`, `final.py`) | 3.35 GiB, under a minute |
| Town key | `identity/` (`e1_keys.py`, `e2_close_pairs.py`) | 2.2 GiB, seconds |
| LW-R8 | `r8/` (`incidence.py`, `incidence2.py`, `reach.py`, `scan.py`) | 0.7 GiB |
| Window water | `water/` (`replay.py`, `analyse.py`, `proto.py`) | 3.16 GiB, 1.5 minutes a pair |
| Parent and digest | `parent/` (`measure.py`, `digest.py`, `render.py`) | 3.6 GiB, under a minute |
| Drainage | `drainage/` (`capture.py`, `fillvar.py`, `hold.py`, `pair.py`) | 1.9 GiB; 200k builds 86 s |
| Solver | `solver/` (`replay.py`, `blas.py`, `ldl.py`, `cutoffs.py`) | 3.27 GiB |

**Not run:** any history at 3.2M nodes, any planet build above 200k, the Earth-land
ensemble, the 3.2M fill replay, the sheet experiments, a second machine. No file under
`src/`, `tests/`, `benchmarks/`, the plan, the board or an ADR was changed.
