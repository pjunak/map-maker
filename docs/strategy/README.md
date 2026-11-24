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
| **M4** | partly implemented | **Coupled, inspectable workflow:** runoff-weighted erosion and lakes (done); a World-tab stage with cancel and stale state (done); a single map view with background jobs and drill-down through every level (ADR-0089); guided steps with geology edited in place and following world edits (ADR-0096, done); wonders regenerated without eroding again (ADR-0097, done); compare and regenerate. | A user can run, inspect, change an input and regenerate, and sees nonconvergence. |
| **M5** | queued | **Accepted parent and native core:** reference-world realism gates, an adoption ADR, and a port of the stable kernels to a native core with differential tests. Decide what replaces the local composed generator. | Metric thresholds; Python/native agreement within tolerance; dependency audit. |
| **M6** | **ACTIVE** | **Regional and local zoom.** Region (5 km), province (1 km) and local (200 m) maps from fixed blended tiles on the sphere's own nodes, each level enriched from the one above (ADR-0086, ADR-0088); waters worked out on world-fixed cells, so overlapping and nested maps draw the same rivers, lakes and meanders (ADR-0112, ADR-0126 to ADR-0131); tiles and levels agree in height, tone and colour (ADR-0105 to ADR-0109, ADR-0113 to ADR-0124); Earth's relief, slopes, rock and rivers by the water they gather at every level (ADR-0132 to ADR-0137). Open: two fixes on held basin plains and window acceptance (see Next). | Overlapping and nested requests agree; inherited flow is conserved; revisits do not age terrain again (ADR-0048). |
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
2. **M6 regional and local zoom** (active).
   - Fix level-1 tiles that pond 0.5–0.8 % of a held basin plain up to 72 m above the
     planet's.
   - Fix lake districts on held plains, where level-1 rivers run to other lakes than
     the planet's.
   - Then accept parent/child and neighbouring windows. Research: the coastal belt
     25–100 km inland is half as often flat as Earth's.
3. **M4 workflow:** compare and regenerate in the World tab, the last M4 item.
4. **M5 adoption.** Reference-world quality gates (the T22 harness,
   `benchmarks/planet/interpolation.py`, already scores relief against ETOPO 2022)
   and an accepted planet parent; decide what replaces the local composed generator;
   then port the stable kernels to a native core. Review dependency licences and
   choose a project licence before any distribution.
5. **Realism research that feeds the gates**, one experiment at a time:
   - climate: great rivers under the new rain, then dry-land drawing; the winter high
     sits too far north; mid-latitude rain shadows are weaker than Earth's;
     subtropical west coasts get five to seven times Earth's rain
     ([east coasts](../research/2026-11-23-east-coasts-and-the-monsoon.md#what-remains));
   - relief: too little sea 200–3,000 m deep and too much at 5–6 km; ranges run on
     less far and high ground is less broad than Earth's; the main seed has few minor
     belts; the closing rate at plate boundaries picks up shear.
6. **Wonders:** more kinds and settings where wanted ([wonder guide](../wonders.md)).
7. **Living world**, beside the terrain work: land cover, a generated history with
   its notes, overlays above the themes and tools for tabletop play
   ([plan](living-world/README.md), ADR-0157 to ADR-0175). Its order and status are
   on its [board](living-world/work/README.md#board).

## Integration and adoption checks

| Always required, including experiments | Required before default adoption or stronger claims |
|---|---|
| Source geography and authored-input roles preserved. Explicit units, coordinates, dependencies and deterministic seeds. | Reference-world realism metrics and authoring coverage; accepted relief/river correspondence. |
| Finite numeric state, valid masks, declared corrections, cancellation, and honest incomplete results. | Calibrated physical assumptions, conservation evidence, parent consistency, and a license review. |
| Supported inputs enforced, failures told apart from unsupported cases, and experimental status kept on save and reopen. | A reviewed adoption decision on the integrated application, not only a benchmark. |

## Deliberately deferred

Further polish of the local composed generator, noise-certification bounds, GPU
work and speculative tuning. The native rewrite waits for M5, so it ports the
stable planet core rather than the local generator.

## Keep this plan current

In the same commit as any substantive implementation or experiment, update:

1. This page's date, milestone states and **Next** list.
2. Affected [TODO](../../TODO.md) items and [status](../research/status.md).
3. The affected [decision](../research/decision-catalog.md). Failed methods go to
   the [method register](../research/terrain-method-decisions.md).
4. A dated report for new measurements, and an ADR when architecture changes.
5. Links and the [file inventory](../FILE_INDEX.md) when files are added or removed.
