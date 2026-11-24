# Ordered terrain implementation plan

Updated 2026-11-24. **Active milestone: M6, nested deterministic regional and local
maps.** Map views run alongside it. The plan is world-first: one whole-planet
relief, made by uplift and erosion on a sphere mesh, feeds climate, map views and
regional zoom ([decision D00a](../research/decision-catalog.md)).

Keep one active milestone and at most one experiment needed to choose its next
step. This file owns execution order. [TODO](../../TODO.md) keeps the feature
backlog, and [status](../research/status.md) records what works now.

At the owner's request a **living-world track** runs beside the active milestone:
land cover, a generated history from authored peoples, persons, notes and tools
for tabletop play. Its research (2026-11-10 to 2026-11-18) is complete, its
decisions are accepted as ADR-0157 to ADR-0175, and its foundations, every rule of
a century of history, names and pages, land cover and instances are built. It has
its own [plan](living-world/README.md) with work packages that may run beside
terrain work; the limit of one experiment applies to terrain.

## Milestones

| Milestone | State | Deliverable | Completion evidence |
|---|---|---|---|
| **M1** | implemented, experimental | Context-bound local rough terrain: one landmass, AEQD (ADR-0084). | [Evidence](../research/2026-09-28-context-bound-rough-terrain.md). |
| **M2** | implemented, experimental | **Whole-planet relief** (ADR-0085), with geology recipes as uplift and erodibility. Includes plates, volcanism, sediment basins and ocean floor. `map-maker world planet` exports a GeoTIFF, a mesh archive, rivers and lakes. | Coast invariant, descending receivers, isotropic flow, mesh-converged statistics, deterministic repeats. See the [planet guide](../world-planet.md). |
| **M3** | implemented, experimental | **Provisional climate:** seasonal temperature, winds from land–sea pressure contrasts with rain where air rises and where it flows poleward in the subtropics (ADR-0176 to ADR-0178), moisture with orographic lift and, below the moisture mesh, linear-theory orographic rain (ADR-0125), runoff, land cover (ADR-0168) and Köppen; ice sheets from mass balance and shallow-ice flow (ADR-0093). | Controlled windward/leeward and coastal/interior responses; closed water budget ([report](../research/2026-10-08-continentality-and-koppen.md)). |
| **M4** | partly implemented | **Coupled, inspectable workflow:** runoff-weighted erosion and lakes (done); a World-tab stage with cancel and stale state (done); a single map view with background jobs and drill-down through every level (ADR-0089); guided steps with geology edited in place and following world edits (ADR-0096, done); wonders regenerated without eroding again (ADR-0097, done); switching between two builds in one view (open). | A user can run, inspect, change an input and regenerate, and sees nonconvergence. |
| **M5** | queued | **Accepted planet parent:** a scorecard of Earth-reference gates with thresholds in `benchmarks/planet`, both seeds accepted against it, and an adoption ADR. | Every gate is met on both seeds or recorded as an accepted limit; the scorecard reruns from the repository. |
| **M6** | **ACTIVE** | **Regional and local zoom.** Region (5 km), province (1 km) and local (200 m) maps from fixed blended tiles on the sphere's own nodes, each level enriched from the one above (ADR-0086, ADR-0088); waters worked out on world-fixed cells, so overlapping and nested maps draw the same rivers, lakes and meanders (ADR-0112, ADR-0126 to ADR-0131); tiles and levels agree in height, tone and colour (ADR-0105 to ADR-0109, ADR-0113 to ADR-0124); Earth's relief, slopes, rock and rivers by the water they gather at every level (ADR-0132 to ADR-0137). Open: two fixes on held basin plains, confluences near routing rims and window acceptance by the scorecard (see Next). | Overlapping and nested requests agree; inherited flow is conserved; revisits do not age terrain again (ADR-0048). |
| **Views** | implemented, experimental | **Map themes and projections** (ADR-0087): an interactive globe (zoom, grab-to-turn, ADR-0101) that shows opened regional maps when zoomed in, down to their own resolution (ADR-0103, ADR-0104), glTF globe models with opened regional maps (ADR-0102, ADR-0111), spinning globes as animated WebP (ADR-0110) and polar views; atlas, land cover, relief, climate, topographic, parchment, plates, sea-floor age, basins and geology themes. History overlays (kingdoms, towns, roads, strongholds, faiths, names) are drawn above any theme for a chosen year of a history build, with a political theme (ADR-0171, LW-I3 of the [living-world plan](living-world/README.md)). | Themes are registered once; projections are deterministic and verified against the build. |
| **M7** | deferred | Water and materials, plus selected landforms (discharge widths, lake storage, glacial, karst), when integrated results show a need. | A control and a conservation ledger for each mechanism. |
| **M8** | deferred | Accepted ecology and stronger planetary models. | Traceable classifications and uncertainty. |

## Next

In order. Open details are in [TODO](../../TODO.md), what already works is in
[status](../research/status.md), and each step's reasons are in its ADR and dated
report; the history of finished steps is in Git.

1. **Uncommitted rift work.** The working tree holds an unfinished change from
   2026-11-18: rift flanks that are broad and floors that step from side to side
   (`rift_profile` in `planet_forcing.py`, a test in `test_planet.py`, and untracked
   drafts of ADR-0156 and its report). A copy is in `artifacts/wip/`. Finish it as
   relief algorithm `sphere-mesh-stream-power-v56` (the drafts still name v53) and
   measure it on both seeds' 3.2M builds, or drop it. It answers the M2 item on rift
   shoulders.
2. **Retire the local composed generator.** The planet path uses none of its
   numerics. Record the decision as an ADR, then remove the generator, its editor,
   parent regions, the world-to-terrain handoff and the landscape-evolution
   reference with their tests, benchmarks, documents and backlog. The shared parts
   move out first: the helpers every build uses (`canonical_json`, `file_sha256`,
   `runtime_identity` in `adapters/build.py`), the geometry and landform types of
   `domain/models.py`, and the app window in `ui.py`, which hosts the World tab too.
   Geographic context stays: the Geology step shows it. Before a part is removed,
   what it let the user do is carried into the planet path, improved, or recorded
   as not wanted.
3. **Sea floor.** The ocean-floor tool goes, and the planet's own sea floor takes
   over what it was for: authored control, as the land has through its geology
   recipe, and depths closer to Earth's (too little sea 200–3,000 m deep, too much
   at 5–6 km, no plateaus or marginal basins yet). Design first, as an ADR.
4. **Tidy the planet path.** Window relief and waters move from
   `adapters/planet_region.py`, and meander geometry from
   `adapters/planet_natural.py`, into the pipeline, so the M6 fixes are tested
   without drawing. Map probes go through the application layer and `MapViewport`
   leaves the interface. Rewrite the [architecture page](../architecture/README.md)
   for the planet and history paths; shorten [status](../research/status.md), and
   the update checklist and file inventory together with the living-world track.
5. **Scorecard.** `benchmarks/planet` gains one command that scores a build, and a
   regional window, against Earth with a threshold for each gate. The existing
   measurements are the candidates; each becomes a gate or a recorded limit. Its
   first run brings the figures up to date: the chained scorecards were last run on
   relief v52, and the regional measures on planets of v31 to v47.
6. **M6 regional and local zoom** (active), judged by the scorecard.
   - Fix level-1 tiles that pond 0.5–0.8 % of a held basin plain up to 72 m above the
     planet's.
   - Fix lake districts on held plains, where level-1 rivers run to other lakes than
     the planet's.
   - Fix confluences that overlapping windows draw up to 310 m apart near a routing
     rim; settle the valleys that overlapping province tiles draw differently.
   - Then accept parent/child and neighbouring windows.
7. **M4 workflow:** switch between two builds in one view, the last M4 item.
8. **M5 adoption.** Both seeds accepted against the scorecard, and an adoption ADR.
   From then on relief and climate versions change in announced batches, because
   the living-world track pins its reference history to one planet build.
9. **Realism research, only where a gate fails**, one experiment at a time:
   - climate: great rivers under the new rain, then dry-land drawing; subtropical
     west coasts get five to seven times Earth's rain; mid-latitude rain shadows are
     weaker than Earth's; the winter high sits too far north
     ([east coasts](../research/2026-11-23-east-coasts-and-the-monsoon.md#what-remains));
   - relief: ranges run on less far and high ground is less broad than Earth's; the
     main seed has few minor belts; the coastal belt 25–100 km inland is half as
     often flat as Earth's.
10. **Wonders:** more kinds and settings where wanted ([wonder guide](../wonders.md)).
11. **Living world**, beside the terrain work: land cover, a generated history with
   its notes, overlays above the themes and tools for tabletop play
   ([plan](living-world/README.md), ADR-0157 to ADR-0175). Its order and status are
   on its [board](living-world/work/README.md#board).

## Integration and adoption checks

| Always required, including experiments | Required before default adoption or stronger claims |
|---|---|
| Source geography and authored-input roles preserved. Explicit units, coordinates, dependencies and deterministic seeds. | Reference-world realism metrics and authoring coverage; accepted relief/river correspondence. |
| Finite numeric state, valid masks, declared corrections, cancellation, and honest incomplete results. | Calibrated physical assumptions, conservation evidence and parent consistency. |
| Supported inputs enforced, failures told apart from unsupported cases, and experimental status kept on save and reopen. | A reviewed adoption decision on the integrated application, not only a benchmark. |

## Deliberately deferred

Each waits for its trigger, not for a milestone.

| Deferred | Taken up when |
|---|---|
| A native core | A build must ship without Numba, or a profile shows more than a constant factor to gain. The hot loops are already compiled ([build speed](../research/2026-10-19-planet-build-speed.md)). |
| A project licence and a licence review | Before any distribution. |
| Monthly climate outputs, an energy-balance check, basins below sea level, ice shelves and sea ice | A map or the living world needs them. |
| Sediment deposition with flexure; shear in the closing rate at plate boundaries | A gate of the scorecard fails on them. |
| GIS and mesh exports, authored passes and breaklines | Wanted for use. |
| GPU work, noise-certification bounds, speculative tuning | Not planned. |

## Keep this plan current

In the same commit as any substantive implementation or experiment, update:

1. This page's date, milestone states and **Next** list.
2. Affected [TODO](../../TODO.md) items and [status](../research/status.md).
3. The affected [decision](../research/decision-catalog.md). Failed methods go to
   the [method register](../research/terrain-method-decisions.md).
4. A dated report for new measurements, and an ADR when architecture changes. Git
   keeps the results, how they were obtained, the reasoning and the steps to obtain
   them again. Reference data, builds, images and trial scripts stay in ignored
   `artifacts/`; only code that scores a gate belongs in `benchmarks/planet`.
5. Links and the [file inventory](../FILE_INDEX.md) when files are added or removed.
