# Map Maker development review and proposed next steps

Draft for review against `addc271`, 18 December 2026. The [terrain plan](../../strategy/README.md)
and [living-world board](../../strategy/living-world/work/README.md) still own the order of work.
The sequencing changes below are proposals. No acceptance threshold changes here.

## What should the owner be able to do next?

Pick a town beside a river. Follow the river from the globe to the local map, pan
across a tile boundary and come back tomorrow. The town should still sit on the
same bank. Move a siege forward in the campaign calendar. The map and town page
should agree on who controls the crossing. Players should only learn what their
characters could have heard, and an account they already received should survive
the next session.

That gives two useful deliveries. **Prove that a place survives zoom** on the
current planet. **Make one town playable** on a pinned history. Neither needs
another generation of planetary relief to begin. The two meet when a campaign
first keeps a revealed map. Do the overlap checks before committing to what it keeps.

## What exists and where the evidence stops

| Area | Usable today | Remaining risk |
|---|---|---|
| Authored world | SVG, size, geology, sea profiles, drawn rivers, lakes and ranges. An optional coast proposal exports a separate source. | A drawn line can survive on the planet and lose its intended height on a tile. The [strict expected failure](../../../tests/test_planet_rivers.py) covers entry into a low reach. A second inflow can also lower an authored lake by wearing its outlet. |
| Planet | [Relief v70, climate v14, regional v45](../../../src/map_maker/terrain/domain/planet.py). A sphere mesh drives erosion, water, climate, ice, land cover and views. Kept ground can shorten compatible rebuilds. | Plausibility varies by landmass. Climate remains provisional. Rebuilding with a new algorithm can alter drainage and the geography a history relies on. |
| Exploration | Flat, globe and polar views, cursor sampling, cached regional, province and local detail. [Three levels](../maps-and-app/2026-12-15-map-inspection.md) each matched 749 of 749 readouts at one plain. | This verifies projection and sampling there. It leaves steep local overlaps, river widths, drainage across the routing boundary and parent agreement open. Switching builds in one view is still open. |
| History | A scenario produces century snapshots and an entity, event and fact record. Names, residents, search, pages, overlays, authored events, wards and filtered exports exist. | A short ward can suppress a raid earlier in its century. A player export is a view at a date. The campaign clock, editable forecast and durable record of what was shown remain planned. |

The [architecture](../../architecture/README.md) already has the right boundaries for
this. Keep authored inputs authoritative, completed builds immutable and history
downstream of terrain. Preserve the local CLI and desktop use cases. A campaign
owns edits to the forecast. Rebuilding a view must never edit the record.

There is a practical reason to pin both builds. In the [v70 comparison](../relief/2026-12-15-plains.md),
6.89% and 7.47% of land drained to a different terminal node than in v69, even
though the vertices and land masks matched. For 1.90% and 1.35% of land the
outlet moved over 100 km. A seed alone cannot identify the world being played.

## Independent check of the baseline

I rescored the two existing 3.2 million node v70 builds. All 26 computed Earth
references reproduced. The command returned **1** on the measured results.

| Seed | Required passes out of 21 measured | Failed on the largest landmass only | Failed at sea |
|---|---:|---|---|
| 20261006 | 15 | R1, R2, R5, R7 | S1, FS1 |
| 1337 | 17 | None | S1, FS1, FS4, FS5 |

The other five measured entries per seed were three within their accepted bounds
(R6, R8, R10) and two informational. **19 of 45 entries remain unscored**, including
12 required checks, five accepted for now and two blocked. All seven regional
entries are among the 19. A successful partial run could not establish M5.

On 20261006, the global median height is 371 m, inside 293–437 m. The largest
landmass has a median of 638 m against an upper bound of 532 m. It has 32.01% of
land above 1 km against a ceiling of 25.16%. Slope p90 and rough land exceed
their local ceilings by much less. Lowering the entire planet to address these
four misses would also affect the second landmass, already at 11.29% above
1 km against a floor of 11.09%. **Compare the two landmasses before changing
uplift.** Separate area in each forcing class from height within that class.
Reweight each landmass to the other's class shares as a diagnostic only, reporting
unmatched classes separately. This distinguishes a different mix of mountains
and plains from overly tall mountains under comparable forcing.

### Three decisions the documents currently leave ambiguous

1. **Sea exceptions.** The [reference file](../../../benchmarks/planet/scorecard/reference.toml)
   and [tests](../../../tests/test_planet_scorecard.py) still require S1, FS1, FS4 and
   FS5. [Accepted for now](../../strategy/accepted-for-now.md) explains why work stopped.
   The distinction matters. On Earth's own coastline the shelf share S1 passed in
   the [earlier experiment](../sea-and-coast/2026-12-05-sea-depth-refit-and-relief-v68-builds.md),
   while FS1 remained low. Keep the measured verdict and record the disposition
   separately for each seed and input. Only an explicit adoption decision can
   settle which misses carry forward. Preserve the [scorecard exit rules](../../adr/0180-accept-the-planet-against-an-earth-scorecard.md).
2. **Raw tiles and finished maps.** The terrain plan's “Next” list still calls for
   settling divergent valleys. Its own earlier section and the [decision catalog](../../decisions/README.md)
   park the general rework. Raw tiles differed by 19–100 m RMS on steep v56
   sites. Finished province windows differed by 0.3–1.1 m there and 0.5–1.5 m
   on the [v62 pairs](../relief/2026-12-04-relief-v62-at-3.2m-nodes.md). The [child
   parent builder](../../../src/map_maker/terrain/pipeline/planet_levels.py) samples a
   blend. Retain the G3 raw measurements and their explicit exception. Reopen
   the solver if finished windows fail or a consumer starts using a single raw tile.
3. **Campaign sequencing.** The board places the first reveal before rumours in
   its priorities, while [LW-G3](../../strategy/living-world/work/g-knowledge-and-play.md)
   requires LW-G2 to identify the account a party actually heard. Move G2 ahead of
   the first G3 implementation. Confirm which G3 step unlocks G5. The second
   step also depends on offices, continuation and the owner's rebuild decision.

## Proposed work order

Keep M6 active, one terrain experiment at a time and the existing four-change
batch limit. Start with the two items in the first row. The columns show
independent design work. They share one guarded run slot.

| Order | Terrain and maps | Living world | Evidence to advance |
|---|---|---|---|
| 1 | Reproduce an authored low reach and a steep overlap on the current parent. Specify what a user sees when either fails. | Finish **LW-R8 design**. The owner can also rehearse one randomly chosen town for 45 minutes on the existing build. | Reproducible cases with coordinates, units and parent identity. An agreed timing table for R8. Record unanswered table questions separately. |
| 2 | Finish the small extraction of window calculations, then put the overlap case under the scorecard. | Implement R8 in causal order once its design is ready. Track R precedes other history packages. | Same outputs through the extraction. An intentionally displaced river fails the new measurement. Paired protected and unprotected histories differ on the right day. |
| 3 | Complete regional checks and the reproducible Earth inputs. Investigate only failures that affect an invariant or an example or owner world. | **G0** for one town. Measure **B12** beside it when the run slot is free. | A local map remains consistent when revisited. A shifted siege agrees across the forecast, page and map. |
| 4 | Add M4 build switching. Finish water, climate and ice scoring for M5. | **G2 → G3 first step → G5** once dependencies are settled. Use rehearsal findings to rank the next content. | A comparison can explain a changed crossing. A revealed account and its map survive reopening. |
| 5 | Run the complete two-seed review, resolve outstanding exceptions and write the adoption ADR only when justified. | Pin the reference history to the selected parent. Address continuation and enforcement of past disclosures separately. | Every required row has a result or explicit disposition. No silent change to an existing campaign. |

This advances a small regional measurement ahead of the remaining global scorecard
packages. It answers a question needed by both tracks. It does not require resolving
every sea or climate discrepancy before exercising a local window.

## First terrain batch to review

Budget one change per item. If the extraction needs more than one change,
move the remaining work to the next batch. Use the [repository checks](../../../AGENTS.md)
for implementation, including the full suite and the large regional checks once
per batch. The current review covers the baseline only.

1. **Find the first disagreement.** Use a synthetic river entering a low valley
   and a second case where a tributary meets a main stem close to the window's
   routing boundary. Follow upstream height, mouth level, receiver, accumulated
   water and plotted width through the same cross-sections. Reuse
   [the river tests](../../../tests/test_planet_rivers.py) and the [regional
   tests](../../../tests/test_planet_regional.py). Keep the 60 m strict expected
   failure until the low entry, downstream slope and side spill are solved
   together. A range beside a plate belt and a closed lake on a volcano flank
   remain separate authored cases in the [backlog](../../../TODO.md).
2. **Isolate the calculations without changing results.** Move one connected
   group at a time from [window composition](../../../src/map_maker/terrain/adapters/planet_region.py)
   into the pipeline, starting with flow and its typed inputs. Leave tile storage,
   rendering and file operations in adapters. In later changes follow with relief and waters,
   then [meander geometry](../../../src/map_maker/terrain/adapters/planet_natural.py)
   only as needed. Compare arrays, masks and line geometry from fresh caches.
   A cache hit can hide a regression because tile keys omit the source fingerprint.
   Any intended numeric change needs its own regional version and evidence.
3. **Run one controlled overlap experiment.** Hold the parent, seed, settings,
   sample spacing and world coordinates fixed. Shift the window centre so a
   tributary's catchment crosses the routing boundary. Run A then B with an empty
   cache and B then A with another empty cache. Reopen both. Sample the common
   interior and the edge separately. Include the same overlap at local level
   over a steep province split in the batch check.
4. **Turn the result into a repeatable check.** Add the first G1/G2 measurements
   to the existing scorecard. Report matched area and missing branches alongside
   the error on matches. A missing river cannot improve the score by disappearing
   from the sample. Preserve G3 separately. Later batches cover held plains, lake
   outlets, colour slopes and province-to-local river nesting (G4–G7).

| First difference | Next action |
|---|---|
| A changes when request order changes | Check cache identity, mutable inputs and incomplete tile reuse. Determinism is broken. |
| Same centreline, different discharge or ink | Trace water entering at the rim. Run a wider routing reach only on that case as a control. Avoid doubling every window's cost. |
| Same water, different bends | Compare the segment endpoints and phase before drawing. Keep the existing confluence split. |
| Raw heights differ, finished maps and children agree | Record the diagnostic and stop. |
| Finished maps fail at a steep split | Compare the blended parent before erosion, the child surface and the display valley in order. Change only the first stage that diverges. |

Use the [existing bounds](../../strategy/accepted-for-now.md#agreement-of-regional-maps)
with their original sampling conventions. Finished steep overlaps require less
than 10 m RMS. River lines and ink have different tolerances. Test the scorer
against identical inputs, a known displacement and a deleted tributary. Avoid
using the same interpolation routine to create both the expected and measured
positions. Reuse these pairs later for G5, whose kept-cell and seam checks are
stricter and have their own units.

## First living-world decisions

**R8 is a design task first.** [Wards](../../../src/map_maker/history/pipeline/wards.py)
apply to several harms for the whole century. [Plunder](../../../src/map_maker/history/pipeline/plunder.py)
already affects losses before [dating](../../../src/map_maker/history/pipeline/dating.py)
finishes assigning dates. A change to the final event date alone would leave
the town's economy wrong. The [late-ward test](../../../tests/test_history_wards.py)
even verifies the present approximation through a fate note.

Start with one war, one sack and one town. Derive a candidate's identity and day
from the existing war plan before asking about protection. Reuse that same day
when writing the row. At that day resolve who controls the town and which wards
apply. Commit either the harm and its effects or a single spared result. Do
not redraw a blocked sack. Keep candidates local to the rule. A second event
store or a yearly simulation would complicate replay.

| Case to settle in [R8](../../strategy/living-world/work/r-rework.md#lw-r8-harm-checked-on-its-day) | Required observation in saved rows and state |
|---|---|
| Ward on the last day only | Day 98 unaffected, day 99 protected once, identical after restart from the previous snapshot. |
| Same war without protection | Same proposed date and target. The unprotected town incurs the actual loss. With protection neither the immediate loss nor its later trade scar survives. |
| Blessing starts in 1240 | The battle of 1239 is unchanged. Check whether the solver has already used a century-averaged strength. |
| A spell spans a short ward | Damage stops and resumes at the two boundaries. A state that ends before the snapshot is still readable for its interval. |
| Raid chooses a second target | Decide explicitly whether retargeting is allowed on the original day. Check the first town's fate, the second town's losses and the cause links together. |

Use half-open intervals internally, converting an inclusive last day once.
Settle undated unrest, date precision and the affected algorithm identifiers
before marking R8 ready. Follow the [history checks](../../../src/map_maker/history/AGENTS.md)
including comparison of affected figures with the preceding commit.

**First playable town.** In G0, give the page, map, forecast and search one
application-level way to read a fact at the campaign date. Overlay the edits on
the immutable record and expose contradictory causes to the game master. Test
the [20-day siege shift and 21-day advance](../../strategy/living-world/work/g-knowledge-and-play.md#lw-g0-campaign-date-and-forecast)
across a save and reopen. A player query must still pass through the knowledge
filter. Extend the [twin-world export test](../../../tests/test_history_player_twin.py)
with two different hidden futures and the same visible present. Their player
exports should match until a difference becomes knowable.

For the rehearsal, record each unanswered question as **missing fact**, **hard
to find**, **inconsistent**, or **intentionally hidden**. If the record already
answers “who runs the crossing?” improve retrieval first. If it has no office
holder, promote D3. Treat intentional secrecy as a success when the game master
can see the answer and explain the omission.

**Speed.** [The century step](../../../src/map_maker/history/pipeline/step.py)
passes the plain travel graph into [both potential solves](../../../src/map_maker/history/pipeline/potential.py)
before applying faith-related travel costs for settlement. Measure setup and
iteration time separately early, late and after a shock. If setup is material,
prepare the two sparse systems once per build for that graph and the two ranges.
Recompute the density input each century. Keep the current solve order and
starting point. Require byte-identical results and report peak memory. If
iterations dominate, stop and bring the profile back before changing the solver.
The [B12 goal](../../strategy/living-world/work/b-history-engine.md#lw-b12-the-potential-solve)
is a full-resolution edit preview under a minute in nine cases out of ten.

## Ideas for the next design review

**Compare two builds at one physical location.** In M4 keep the same geographic
centre, scale, projection and theme while swapping the active build. Show two
elevations and the downstream destination at the cursor. If the meshes differ,
sample each by coordinates. Report land becoming water explicitly. Clear or
refuse a history overlay tied to the other parent. Begin with a toggle so two
full planet meshes need not stay resident. Check fast repeated swaps, cancellation
and a late result from the previously selected build in the running app.

**Separate ridge shape from total uplift.** For the [margin consultation](../relief/2026-12-11-plain-floor-margins-and-rock-fabric.md#what-is-open-in-order),
the current [crest calculation](../../../src/map_maker/terrain/pipeline/planet_forcing.py)
rescales crest uplift across all land. A change to one cordillera could therefore
alter distant coasts if passed through the same normalization. In scratch work,
compare the existing low-margin control with one broad, tapered, plate-motion
selected stretch. Hold the low component fixed outside the selected stretch.
Report integrated uplift inside and outside separately. Compare cross-sections
at fixed distances along the coast, measuring both the width above 1.5 km and
local relief. A ridge can leave the thin-strip count simply by sinking.

Keep the planned 3.6M two-ground criteria, including halving margin strip length,
no increase at 1 km, retention of passing gates and recovery of R3a and R3b on
1337 + 3. Keep R11 binding pending an owner decision. Test the blind map patches
again before adoption. Leave scalar rock banding, wholesale changes to plates
and a new flood queue parked. This trial waits for the terrain experiment slot.

**Make the scorecard portable.** Rebuild the relief and sea caches from the
recorded public input, using the existing drift check. Keep **observed Earth**,
**generated terrain on Earth's coastline** and **generated Aethelara** as three
separate readings. The first calibrates the test, the second isolates generator
behaviour and the third measures usefulness on the owner's drawing. Record the
ice mask, mesh and forcing offset with each reading. Add water and climate
measures without guessing the NCEP source for C6 or the missing ice provenance
for W6. Keep these blocked until reproducible.

## Review requests

- **Fable** — independently check the v70 counts, try to falsify the overlap
  measurement with a missing branch, and trace a protected sack through both
  trade loss and dating. Identify any acceptance rule the proposal would weaken.
- **Opus** — challenge the local uplift budget, the ordering of government
  changes and harms on the same day, and the minimum G3 data G5 actually needs.
- **Codex** — reconcile objections against code or a small counterexample.
  Keep accepted changes in the owning plan and board once agreed.
- **Owner decisions when needed** — which sea misses can carry into adoption,
  whether a drawn lake's level overrides erosion from a new inflow, and what a
  future rebuild may change once players have seen a fact. None blocks the
  initial measurements or R8 design.

## Reproduce the review

From the repository root in PowerShell, with the two existing private builds and
the local Earth caches. The default `artifacts/earth` directory was absent here.
The scorecard took about 1.6 minutes and peaked at 3.37 GiB under the guard.

```powershell
$p = '.\.venv\Scripts\python.exe'
& $p tools/heavy.py --timeout 5 --memory 4 -- $p -m benchmarks.planet.scorecard `
  artifacts/aethelara/planet-3200k-v70 artifacts/aethelara/planet-3200k-v70-s1337 `
  --earth artifacts/research-notes --json artifacts/research-notes/scorecard/v70-review-20261218.json
& $p tools/heavy.py --timeout 5 -- $p -m pytest -q tests/test_planet_scorecard.py `
  tests/test_history_wards.py tests/test_history_player_twin.py
```

All 102 focused tests passed together in 79 seconds with a peak of 1.34 GiB.
The first sandbox run failed opening the exported SQLite index in its default
temporary path. The 60 player twin cases passed outside the sandbox. For the
successful combined run inside it, `TMP` and `TEMP` pointed to a fresh, shorter
directory under `artifacts/research-notes/scorecard` for that process only.
The precise path constraint remains unconfirmed. This review did not regenerate
planets, run the full suite, inspect the desktop live or play a tabletop session.
