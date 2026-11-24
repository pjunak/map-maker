# Complete documentation file inventory

Updated 2026-11-24. Scope: every version-controlled Markdown document in Map Maker,
plus the vendored license notice. Generated builds, caches, dependency
documentation and private campaign files are excluded. Public JSON schemas and the
reference dependency lock are listed separately as supporting contracts.

**447 Markdown files + 1 legal notice = 448 documentation files.**
Each file appears once below, including this inventory. Document titles describe
their subject; the group description identifies their role and authority.

The [reading guide](README.md) is the entry point; this page is the complete list.

| Group | Files |
|---|---:|
| Project entry and guidance | 5 |
| Active plans and indexes | 30 |
| User guides and current contracts | 22 |
| Developer and reference guides | 14 |
| Architecture decision records | 178 |
| Dated research reports | 196 |
| Maintenance reports | 2 |
| Legal notice | 1 |
| **Total** | **448** |

## Project entry and guidance (5)

Contribution instructions and repository entry points; these are not terrain settings.

| File | Purpose or document title |
|---|---|
| [AGENTS.md](../AGENTS.md) | Repository contribution, scientific integrity, validation and Git instructions. |
| [README.md](../README.md) | Product status, installation, launch commands and repository layout. |
| [TODO.md](../TODO.md) | Complete grouped feature/research backlog, including R01-R49 and WC/LE checkpoints. |
| [src/map_maker/history/AGENTS.md](../src/map_maker/history/AGENTS.md) | History-specific contract, layers, import direction, chance by hash and testing instructions. |
| [src/map_maker/terrain/AGENTS.md](../src/map_maker/terrain/AGENTS.md) | Terrain-specific contracts and implementation/testing instructions. |

## Active plans and indexes (30)

Current direction and navigation. Plans mark unimplemented features explicitly; code, schemas, tests and accepted decisions own shipped behavior.

| File | Purpose or document title |
|---|---|
| [docs/DEPENDENCIES.md](DEPENDENCIES.md) | Adopted runtime assets/packages and isolated research dependencies; licenses. |
| [docs/FILE_INDEX.md](FILE_INDEX.md) | Exhaustive documentation inventory, including this file. |
| [docs/README.md](README.md) | Selective reading guide and document authority. |
| [docs/adr/README.md](adr/README.md) | Architecture-decision index and the append-only decision policy. |
| [docs/architecture/README.md](architecture/README.md) | Current runtime structure and explicitly planned world-stage ownership. |
| [docs/research/README.md](research/README.md) | Dated research index, separating source review from executed experiments. |
| [docs/research/decision-catalog.md](research/decision-catalog.md) | Searchable technology/math conclusions, used/deferred/rejected scope, evidence and revisit triggers. |
| [docs/research/terrain-method-decisions.md](research/terrain-method-decisions.md) | Living failed-method record, causes, retained work, alternatives and revisit gates. |
| [docs/research/status.md](research/status.md) | Current implemented, experimental and unimplemented research status. |
| [docs/strategy/README.md](strategy/README.md) | Sole M1-M8 implementation order, stage connections, completion checks and continuous-update rule. |
| [docs/strategy/terrain-quality.md](strategy/terrain-quality.md) | Detailed A-F quality and specialized-feature controls, subordinate to the main order. |
| [docs/strategy/landscape-evolution.md](strategy/landscape-evolution.md) | LE0-LE6 evolution, authoring, conservation and regional-history gates. |
| [docs/strategy/world-context.md](strategy/world-context.md) | WC0-WC6 full-world import, shared context, climate and regional-history plan. |
| [docs/strategy/living-world/README.md](strategy/living-world/README.md) | Living-world plan: purpose, principles, words, document map and open points. |
| [docs/strategy/living-world/data-model.md](strategy/living-world/data-model.md) | Planned data model: identities, dates, record rows, kinds, levers, snapshots, files on disk. |
| [docs/strategy/living-world/scenario.md](strategy/living-world/scenario.md) | Planned scenario document: what the owner sets, with a worked example and the mapping of prototype pins. |
| [docs/strategy/living-world/rules.md](strategy/living-world/rules.md) | Rules to port from the research prototype: order of a century, settings, traps and figures to keep. |
| [docs/strategy/living-world/work/README.md](strategy/living-world/work/README.md) | Work-package board, statuses, what can run side by side and what done means. |
| [docs/strategy/living-world/work/a-foundations.md](strategy/living-world/work/a-foundations.md) | Track A packages: package skeleton, identities and rows, scenario, build container. |
| [docs/strategy/living-world/work/b-history-engine.md](strategy/living-world/work/b-history-engine.md) | Track B packages: the reference harness and the port of each rule group. |
| [docs/strategy/living-world/work/c-names-notes-search.md](strategy/living-world/work/c-names-notes-search.md) | Track C packages: names, notes and pages, search, local calendars, ages and festivals. |
| [docs/strategy/living-world/work/d-persons.md](strategy/living-world/work/d-persons.md) | Track D packages: temperament and reigns, residents, offices and notables, great persons. |
| [docs/strategy/living-world/work/e-authored-history.md](strategy/living-world/work/e-authored-history.md) | Track E packages: authored events, wards, disasters. |
| [docs/strategy/living-world/work/f-time.md](strategy/living-world/work/f-time.md) | Track F packages: refinement, the present, continuing from a century. |
| [docs/strategy/living-world/work/g-knowledge-and-play.md](strategy/living-world/work/g-knowledge-and-play.md) | Track G packages: knowledge and the player export, the campaign's date and plan, rumours, campaign and freeze, hooks, local events, legends. |
| [docs/strategy/living-world/work/h-races.md](strategy/living-world/work/h-races.md) | Track H packages: the research round on several races, traits of one race, several races. |
| [docs/strategy/living-world/work/i-map-content.md](strategy/living-world/work/i-map-content.md) | Track I packages: land cover, trees, overlays, land use, villages, features, sites, town maps, conditions by season. |
| [docs/strategy/living-world/work/j-world-extras.md](strategy/living-world/work/j-world-extras.md) | Track J packages: orders, deities, monsters, fields, items, resources, itineraries and more. |
| [docs/strategy/living-world/work/k-shaping-tools.md](strategy/living-world/work/k-shaping-tools.md) | Track K packages: finder, what changed, keep, draw again, dooms, situations, tones, goals, draft builds. |
| [docs/strategy/living-world/work/r-rework.md](strategy/living-world/work/r-rework.md) | Track R packages: rework owed on what is built, done before any other package. |

## User guides and current contracts (22)

Current user workflows and numeric/file semantics, with future limits labelled in each guide.

| File | Purpose or document title |
|---|---|
| [docs/terrain-basins.md](terrain-basins.md) | Basin and spill review |
| [docs/terrain-builds.md](terrain-builds.md) | Build and inspect numeric terrain |
| [docs/terrain-coordinates.md](terrain-coordinates.md) | Terrain coordinate and grid contract |
| [docs/terrain-drainage.md](terrain-drainage.md) | Drainage density and network review |
| [docs/terrain-generation-control.md](terrain-generation-control.md) | Generation progress and cancellation |
| [docs/terrain-geotiff.md](terrain-geotiff.md) | Local-metric GeoTIFF export |
| [docs/terrain-parent-regions.md](terrain-parent-regions.md) | Generate a region from a verified parent |
| [docs/terrain-regional-memory.md](terrain-regional-memory.md) | Regional memory admission |
| [docs/terrain-regional-sampling.md](terrain-regional-sampling.md) | Sample a finer regional window |
| [docs/terrain-regions.md](terrain-regions.md) | Shape terrain with landform regions |
| [docs/terrain-structure-profiles.md](terrain-structure-profiles.md) | Edit line-owned crest, pass, spur and valley-floor controls before generation. |
| [docs/terrain-seeds.md](terrain-seeds.md) | Reproducible terrain seeds |
| [docs/terrain-water-budget.md](terrain-water-budget.md) | Forecast water-sampling demand |
| [docs/terrain-water.md](terrain-water.md) | Authored lakes and dry basins |
| [docs/terrain-worlds.md](terrain-worlds.md) | Import, map, validate and save retained world sources; geographic and workflow limits. |
| [docs/world-planet.md](world-planet.md) | Experimental whole-planet relief, climate and biomes: command, options, outputs, alignment with the SVG and limits. |
| [docs/world-history.md](world-history.md) | Experimental generated history on a planet build: starting a scenario, building it (what a build refuses, time and memory), reading a build with pages, residents and search, setting events by hand, and giving players what they know (`know`, `export`, masked maps). |
| [docs/wonders.md](wonders.md) | Wonder catalog: what each kind is, random placement, the Wonders step with per-wonder seeds and settings, suggested sites, and age. |
| [docs/world-bathymetry.md](world-bathymetry.md) | Explicit ocean selection, shelf/slope/basin hypotheses, numerical depth/error/support and portable input/result workflow. |
| [docs/world-context.md](world-context.md) | Generate spherical geography, inspect water/resolution support and export context products. |
| [docs/world-geology.md](world-geology.md) | Author continent defaults and independent province hypotheses; priority, time, coverage and portable recipe contracts. |
| [src/map_maker/terrain/README.md](../src/map_maker/terrain/README.md) | Current desktop authoring workflow, tools and shortcuts. |

## Developer and reference guides (14)

Subsystem, fixture, schema, test and benchmark guidance.

| File | Purpose or document title |
|---|---|
| [benchmarks/README.md](../benchmarks/README.md) | Public performance/quality probes, commands and measurement boundaries. |
| [benchmarks/evolution/README.md](../benchmarks/evolution/README.md) | Isolated evolution setup, runnable comparisons and current limits. |
| [benchmarks/history_reference/README.md](../benchmarks/history_reference/README.md) | Harness that holds a ported stage of the generated history against the research prototype: dumps, stage and whole-century comparison, figures to keep of prototype histories and product builds. |
| [benchmarks/planet/README.md](../benchmarks/planet/README.md) | Whole-planet sphere-mesh erosion harness, synthetic test worlds and metrics. |
| [examples/README.md](../examples/README.md) | Public example projects and their supported behaviors. |
| [schemas/README.md](../schemas/README.md) | Current world-source, geographic-context and local-terrain formats. |
| [src/map_maker/history/adapters/README.md](../src/map_maker/history/adapters/README.md) | History file boundaries: record rows, scenarios, builds and planet fields read. |
| [src/map_maker/history/application/README.md](../src/map_maker/history/application/README.md) | History use cases for the command line and the desktop app. |
| [src/map_maker/history/domain/README.md](../src/map_maker/history/domain/README.md) | Dependency-light history values: identities, dates, local calendars, rows, chance, snapshots, ground, placement, settings, overrides, selectors and the scenario. |
| [src/map_maker/history/pipeline/README.md](../src/map_maker/history/pipeline/README.md) | The rules of history as steps per century, with chance by hash. |
| [src/map_maker/terrain/adapters/README.md](../src/map_maker/terrain/adapters/README.md) | File-format/render/export adapter responsibilities. |
| [src/map_maker/terrain/domain/README.md](../src/map_maker/terrain/domain/README.md) | Dependency-light domain values and validation responsibilities. |
| [src/map_maker/terrain/pipeline/README.md](../src/map_maker/terrain/pipeline/README.md) | Numeric generation and inspection responsibilities. |
| [tests/README.md](../tests/README.md) | Test organization, commands and verification expectations. |

## Architecture decision records (178)

Accepted historical decisions. Preserve their original context; consult the current status and implementation for later changes. The ADR index is listed among active indexes.

| File | Purpose or document title |
|---|---|
| [docs/adr/0001-python-3-14.md](adr/0001-python-3-14.md) | ADR-0001: Use Python 3.14 for the application and terrain engine |
| [docs/adr/0002-tk-svg-terrain-workbench.md](adr/0002-tk-svg-terrain-workbench.md) | ADR-0002: Build the first terrain workbench with Tk and SVG input |
| [docs/adr/0003-map-authored-constraints.md](adr/0003-map-authored-constraints.md) | ADR-0003: Author topography on the map and condition the base surface |
| [docs/adr/0004-soft-elevation-brush.md](adr/0004-soft-elevation-brush.md) | ADR-0004: Paint soft elevation guidance as vector strokes |
| [docs/adr/0005-relative-relief.md](adr/0005-relative-relief.md) | ADR-0005: Separate absolute elevation from relative relief |
| [docs/adr/0006-versioned-terrain-project.md](adr/0006-versioned-terrain-project.md) | ADR-0006: Persist authored terrain as versioned JSON with a verified SVG reference |
| [docs/adr/0007-shape-preserving-structure-profiles.md](adr/0007-shape-preserving-structure-profiles.md) | ADR-0007: Use shape-preserving longitudinal profiles for anchored structures |
| [docs/adr/0008-relative-structure-profile-anchors.md](adr/0008-relative-structure-profile-anchors.md) | ADR-0008: Interpret relative points as relative structure profile anchors |
| [docs/adr/0009-multipart-svg-land-geometry.md](adr/0009-multipart-svg-land-geometry.md) | ADR-0009: Dissolve multipart SVG land geometry before generation |
| [docs/adr/0010-use-oleron-land-colours-for-elevation.md](adr/0010-use-oleron-land-colours-for-elevation.md) | ADR-0010: Use Oleron's ordered land colours for elevation relief |
| [docs/adr/0011-separate-cartographic-and-scientific-relief-styles.md](adr/0011-separate-cartographic-and-scientific-relief-styles.md) | ADR-0011: Separate cartographic and scientific elevation styles |
| [docs/adr/0012-fix-cartographic-colour-scale-at-ten-kilometres.md](adr/0012-fix-cartographic-colour-scale-at-ten-kilometres.md) | ADR-0012: Fix the cartographic colour scale at ten kilometres |
| [docs/adr/0013-preserve-structure-width-at-junctions.md](adr/0013-preserve-structure-width-at-junctions.md) | ADR-0013: Preserve authored structure width at junctions |
| [docs/adr/0014-condition-valley-floors-downstream.md](adr/0014-condition-valley-floors-downstream.md) | ADR-0014: Condition valley floors from head to outlet |
| [docs/adr/0015-route-automatic-valleys-on-canonical-grid.md](adr/0015-route-automatic-valleys-on-canonical-grid.md) | ADR-0015: Route automatic valleys on a canonical hydrology grid |
| [docs/adr/0016-scale-generated-valley-width-downstream.md](adr/0016-scale-generated-valley-width-downstream.md) | ADR-0016: Scale generated valley width downstream |
| [docs/adr/0017-report-canonical-drainage-diagnostics.md](adr/0017-report-canonical-drainage-diagnostics.md) | ADR-0017: Report canonical drainage diagnostics without repairing the DEM |
| [docs/adr/0018-group-diagnostic-fill-regions-into-basin-candidates.md](adr/0018-group-diagnostic-fill-regions-into-basin-candidates.md) | ADR-0018: Group diagnostic fill regions into basin candidates |
| [docs/adr/0019-initiate-generated-channels-with-bounded-area-slope-thresholds.md](adr/0019-initiate-generated-channels-with-bounded-area-slope-thresholds.md) | ADR-0019: Initiate generated channels with bounded area-slope thresholds |
| [docs/adr/0020-condition-generated-channel-floors-downstream.md](adr/0020-condition-generated-channel-floors-downstream.md) | ADR-0020: Condition generated channel floors downstream |
| [docs/adr/0021-correct-broad-valleys-with-mfd-convergence.md](adr/0021-correct-broad-valleys-with-mfd-convergence.md) | ADR-0021: Correct broad valleys with MFD convergence |
| [docs/adr/0022-bound-extreme-generated-channel-steepening.md](adr/0022-bound-extreme-generated-channel-steepening.md) | ADR-0022: Bound extreme generated-channel steepening |
| [docs/adr/0023-derive-strahler-order-without-forcing-valley-width.md](adr/0023-derive-strahler-order-without-forcing-valley-width.md) | ADR-0023: Derive Strahler order without forcing valley width |
| [docs/adr/0024-publish-local-numeric-terrain-builds.md](adr/0024-publish-local-numeric-terrain-builds.md) | ADR-0024: Publish local numeric terrain builds before changing algorithms |
| [docs/adr/0025-centralize-local-frames-and-endpoint-grids.md](adr/0025-centralize-local-frames-and-endpoint-grids.md) | ADR-0025: Centralize local frames and endpoint grids |
| [docs/adr/0026-version-named-terrain-stage-seeds.md](adr/0026-version-named-terrain-stage-seeds.md) | ADR-0026: Version named terrain stage seeds |
| [docs/adr/0027-develop-current-behavior-without-legacy-support.md](adr/0027-develop-current-behavior-without-legacy-support.md) | ADR-0027: Develop current behavior without legacy support |
| [docs/adr/0028-export-local-metric-geotiff.md](adr/0028-export-local-metric-geotiff.md) | ADR-0028: Export local-metric GeoTIFF |
| [docs/adr/0029-route-drainage-over-authored-terrain.md](adr/0029-route-drainage-over-authored-terrain.md) | ADR-0029: Route drainage over authored terrain |
| [docs/adr/0030-author-regional-landforms.md](adr/0030-author-regional-landforms.md) | ADR-0030: Author regional landforms before constraints and drainage |
| [docs/adr/0031-bound-incision-by-regional-relief.md](adr/0031-bound-incision-by-regional-relief.md) | ADR-0031: Bound automatic incision by regional relief |
| [docs/adr/0032-classify-channel-conflicts.md](adr/0032-classify-channel-conflicts.md) | ADR-0032: Classify planned-channel conflicts without changing authored terrain |
| [docs/adr/0033-map-basin-spill-candidates.md](adr/0033-map-basin-spill-candidates.md) | ADR-0033: Map basin extents and conditioned spill candidates |
| [docs/adr/0034-author-lakes-and-dry-basins.md](adr/0034-author-lakes-and-dry-basins.md) | ADR-0034: Author lakes and dry-basin retention |
| [docs/adr/0035-retain-basin-flow-and-assess-outlets.md](adr/0035-retain-basin-flow-and-assess-outlets.md) | ADR-0035: Retain basin flow and assess downstream outlets |
| [docs/adr/0036-connect-lake-outflow-with-area-transfer.md](adr/0036-connect-lake-outflow-with-area-transfer.md) | ADR-0036: Connect lake outflow with conservative area transfer |
| [docs/adr/0037-expose-basin-catchment-outcomes.md](adr/0037-expose-basin-catchment-outcomes.md) | ADR-0037: Expose basin catchment outcomes and outlet-level evidence |
| [docs/adr/0038-route-basin-flats-with-integer-gradients.md](adr/0038-route-basin-flats-with-integer-gradients.md) | ADR-0038: Route basin flats with integer gradients |
| [docs/adr/0039-sample-shorelines-and-outlet-connections.md](adr/0039-sample-shorelines-and-outlet-connections.md) | ADR-0039: Sample shorelines and outlet connections |
| [docs/adr/0040-refine-water-profiles-around-authored-features.md](adr/0040-refine-water-profiles-around-authored-features.md) | ADR-0040: Refine water profiles around authored features |
| [docs/adr/0041-review-complete-downstream-outlet-profiles.md](adr/0041-review-complete-downstream-outlet-profiles.md) | ADR-0041: Review complete downstream outlet profiles |
| [docs/adr/0042-review-internal-water-links.md](adr/0042-review-internal-water-links.md) | ADR-0042: Review internal water links |
| [docs/adr/0043-review-dry-collection-paths.md](adr/0043-review-dry-collection-paths.md) | ADR-0043: Review dry collection paths |
| [docs/adr/0044-guide-water-profiles-through-regional-transitions.md](adr/0044-guide-water-profiles-through-regional-transitions.md) | ADR-0044: Guide water profiles through regional transitions |
| [docs/adr/0045-sample-procedural-detail-and-context-shoulders.md](adr/0045-sample-procedural-detail-and-context-shoulders.md) | ADR-0045: Sample procedural detail and context shoulders |
| [docs/adr/0046-forecast-water-sampling-budgets.md](adr/0046-forecast-water-sampling-budgets.md) | ADR-0046: Forecast water-sampling budgets |
| [docs/adr/0047-edit-generation-inputs-only.md](adr/0047-edit-generation-inputs-only.md) | ADR-0047: Edit generation inputs only |
| [docs/adr/0048-keep-zoom-driven-detail-generation.md](adr/0048-keep-zoom-driven-detail-generation.md) | ADR-0048: Keep zoom-driven detail generation in scope |
| [docs/adr/0049-navigate-and-save-authored-inputs.md](adr/0049-navigate-and-save-authored-inputs.md) | ADR-0049: Navigate and save authored terrain inputs |
| [docs/adr/0050-reconstruct-valleys-with-bounded-cubics.md](adr/0050-reconstruct-valleys-with-bounded-cubics.md) | ADR-0050: Reconstruct automatic valleys with bounded cubics |
| [docs/adr/0051-connect-diagonal-valley-shaping.md](adr/0051-connect-diagonal-valley-shaping.md) | ADR-0051: Connect diagonal valley shaping |
| [docs/adr/0052-fit-channel-cuts-to-sampled-terrain.md](adr/0052-fit-channel-cuts-to-sampled-terrain.md) | ADR-0052: Fit channel cuts to the sampled terrain |
| [docs/adr/0053-observe-mountain-crests-in-drainage.md](adr/0053-observe-mountain-crests-in-drainage.md) | ADR-0053: Observe mountain crests in the drainage graph |
| [docs/adr/0054-refine-observed-mountain-crests.md](adr/0054-refine-observed-mountain-crests.md) | ADR-0054: Refine observed mountain crests |
| [docs/adr/0055-prepare-attainable-channel-floor-profiles.md](adr/0055-prepare-attainable-channel-floor-profiles.md) | ADR-0055: Prepare attainable channel-floor profiles |
| [docs/adr/0056-condition-network-floors-in-both-directions.md](adr/0056-condition-network-floors-in-both-directions.md) | ADR-0056: Condition network floors in both directions |
| [docs/adr/0057-display-water-at-the-appropriate-scale.md](adr/0057-display-water-at-the-appropriate-scale.md) | ADR-0057: Display water at the appropriate scale |
| [docs/adr/0058-sample-bounded-regional-windows.md](adr/0058-sample-bounded-regional-windows.md) | ADR-0058: Sample bounded regional windows |
| [docs/adr/0059-preserve-noise-band-amplitudes.md](adr/0059-preserve-noise-band-amplitudes.md) | ADR-0059: Preserve noise-band amplitudes |
| [docs/adr/0060-interpolate-overlapping-height-points.md](adr/0060-interpolate-overlapping-height-points.md) | ADR-0060: Interpolate overlapping absolute height points |
| [docs/adr/0061-verify-parents-and-isolate-local-detail.md](adr/0061-verify-parents-and-isolate-local-detail.md) | ADR-0061: Verify saved parents and isolate experimental local detail |
| [docs/adr/0062-reuse-bounded-detail-cell-support.md](adr/0062-reuse-bounded-detail-cell-support.md) | ADR-0062: Reuse bounded detail-cell support |
| [docs/adr/0063-reuse-verified-parent-region-sessions.md](adr/0063-reuse-verified-parent-region-sessions.md) | ADR-0063: Reuse verified parent-region sessions |
| [docs/adr/0064-cancel-generation-at-safe-checkpoints.md](adr/0064-cancel-generation-at-safe-checkpoints.md) | ADR-0064: Cancel generation at safe checkpoints |
| [docs/adr/0065-admit-regional-memory-estimates.md](adr/0065-admit-regional-memory-estimates.md) | ADR-0065: Admit regional memory estimates before allocation |
| [docs/adr/0066-bound-terrain-rendering-scratch.md](adr/0066-bound-terrain-rendering-scratch.md) | ADR-0066: Bound terrain rendering scratch |
| [docs/adr/0067-own-preview-images-and-tile-water.md](adr/0067-own-preview-images-and-tile-water.md) | ADR-0067: Own preview images and tile water |
| [docs/adr/0068-share-terrain-detail-across-edges.md](adr/0068-share-terrain-detail-across-edges.md) | ADR-0068: Share terrain detail across parent-cell edges |
| [docs/adr/0069-connect-and-scale-drainage-review.md](adr/0069-connect-and-scale-drainage-review.md) | ADR-0069: Connect and scale drainage review |
| [docs/adr/0070-retain-world-source-and-workspaces.md](adr/0070-retain-world-source-and-workspaces.md) | Retain world sources in a dedicated workspace. |
| [docs/adr/0071-interpret-exported-svg-fills.md](adr/0071-interpret-exported-svg-fills.md) | Interpret exported SVG headers, labels and complex filled paths. |
| [docs/adr/0072-bound-world-source-imperfections.md](adr/0072-bound-world-source-imperfections.md) | Bound minor export imperfections in derived coverage and report adjustments. |
| [docs/adr/0073-generate-spherical-geographic-context.md](adr/0073-generate-spherical-geographic-context.md) | Generate spherical coverage and periodic vector-water topology with explicit support limits. |
| [docs/adr/0074-verify-context-and-measure-water-openings.md](adr/0074-verify-context-and-measure-water-openings.md) | Verified context reopening, physical shared-face widths and immutable source-save handling. |
| [docs/adr/0075-measure-spherical-geographic-exposure.md](adr/0075-measure-spherical-geographic-exposure.md) | Spherical shoreline sampling bounds, directional geographic exposure, support and the historical v3 product format. |
| [docs/adr/0076-author-world-geology-inputs.md](adr/0076-author-world-geology-inputs.md) | Separate retained-world geology recipes, priority coverage and independent time semantics. |
| [docs/adr/0077-generate-authored-ocean-depths.md](adr/0077-generate-authored-ocean-depths.md) | Separate authored bathymetry, conservative depth bounds, actual water-centre membership and immutable verified products. |
| [docs/adr/0078-retain-water-piece-connectivity.md](adr/0078-retain-water-piece-connectivity.md) | Separate water pieces, finite shared intervals, source verification and explicit unresolved transport support. |
| [docs/adr/0079-project-world-land-into-terrain.md](adr/0079-project-world-land-into-terrain.md) | Connected world land, metric projection, portable source and guarded terrain handoff. |
| [docs/adr/0080-transfer-geological-landform-guidance.md](adr/0080-transfer-geological-landform-guidance.md) | Explicit geological landforms, priority holes, portable provenance and current-format cutover. |
| [docs/adr/0081-blend-adjoining-landform-regions.md](adr/0081-blend-adjoining-landform-regions.md) | Shared regional weighting, blank holes, established interiors and matching probe/cut support. |
| [docs/adr/0082-own-structure-profiles.md](adr/0082-own-structure-profiles.md) | Explicit line profile ownership, sampling support, editor and current-format contracts. |
| [docs/adr/0083-preserve-shared-ridge-crests.md](adr/0083-preserve-shared-ridge-crests.md) | Preserved ridge contacts, compatible heights, centreline ownership and remaining graph limits. |
| [docs/adr/0084-bind-geographic-context-to-rough-terrain.md](adr/0084-bind-geographic-context-to-rough-terrain.md) | Bounded immutable geographic context, conservative coastal-distance consumption and explicit unsupported M1 fields. |
| [docs/adr/0085-generate-planet-relief-on-a-sphere-mesh.md](adr/0085-generate-planet-relief-on-a-sphere-mesh.md) | Whole-planet relief by uplift/stream-power erosion on an irregular sphere mesh; node+TIN authority; Numba runtime. |
| [docs/adr/0086-regional-planet-detail-from-blended-tiles.md](adr/0086-regional-planet-detail-from-blended-tiles.md) | Window-independent regional detail from fixed blended tiles, tile cache, lapse-corrected biomes and limits; open lakes pass their rivers on (revision, `planet-blended-tiles-v34`). |
| [docs/adr/0087-map-themes-and-projections.md](adr/0087-map-themes-and-projections.md) | Map themes rendered once on the world frame; globe, polar and flat projections of any theme; `world view` and the app's map view. |
| [docs/adr/0088-nested-regional-detail-levels.md](adr/0088-nested-regional-detail-levels.md) | Nested regional detail levels (region 5 km, province 1 km, local 200 m), each enriched from a level parent built from the coarser level's tiles. |
| [docs/adr/0089-one-map-view-with-drill-down-levels.md](adr/0089-one-map-view-with-drill-down-levels.md) | One World map view: registry themes in any projection, drill-down levels with a breadcrumb, background jobs and shared UI styles. |
| [docs/adr/0090-regional-coast-detail-below-drawing-precision.md](adr/0090-regional-coast-detail-below-drawing-precision.md) | Regional levels use the drawn coast smoothed at its precision plus nested fractal detail; the planet keeps the exact coast. |
| [docs/adr/0091-age-wonders-on-their-own-patches.md](adr/0091-age-wonders-on-their-own-patches.md) | Each aged wonder is eroded on its own patch with the planet's stream-power model; maps draw the aged relief in place of the fresh shape. |
| [docs/adr/0092-regional-lakes-fill-the-regional-relief.md](adr/0092-regional-lakes-fill-the-regional-relief.md) | Regional lakes fill the window relief from the parent lake's core, closed lakes are sinks, tiles hold lakes without young relief, and lake outlines get nested detail. |
| [docs/adr/0093-ice-sheets-from-mass-balance-and-shallow-ice-flow.md](adr/0093-ice-sheets-from-mass-balance-and-shallow-ice-flow.md) | Ice sheets grow from snowfall against melt by shallow-ice flow with height, albedo and regional-climate feedbacks; large sheets are drawn with their own surface inside refined margins. |
| [docs/adr/0094-planet-polar-land-in-true-distance.md](adr/0094-planet-polar-land-in-true-distance.md) | The planet works land poleward of 55° in true distance (opening and closing) and covers a pole that drawn land touches, with a natural cap outline. |
| [docs/adr/0095-export-the-refined-coast-as-a-source-map.md](adr/0095-export-the-refined-coast-as-a-source-map.md) | `world refine-coast` traces the coast as zoomed maps draw it into a new SVG source map, with ownership by territory and a declared coast detail for the round trip. |
| [docs/adr/0096-guided-world-steps.md](adr/0096-guided-world-steps.md) | The World workspace guides creation through five numbered steps with explained defaults; geology is a step in the main window, generation uses its recipe, and the recipe follows world edits. |
| [docs/adr/0097-wonders-as-a-layer-on-a-base-planet.md](adr/0097-wonders-as-a-layer-on-a-base-planet.md) | Wonders are a pass on a base planet without them: their own settings and `.wonders.json` document, a seed per placed wonder, base and planet identities, and regional tiles cached under the base. |
| [docs/adr/0098-wonder-settings-from-the-catalog.md](adr/0098-wonder-settings-from-the-catalog.md) | Each wonder kind's settings are declared once in the catalog, from which validation, the document and the form follow; blank is automatic, and wonders are placed on the planet's maps. |
| [docs/adr/0099-suggest-wonder-sites-to-keep.md](adr/0099-suggest-wonder-sites-to-keep.md) | The random placers draw candidate sites per kind, scored by stated hypotheses about the planet there; the best few are suggested to keep or reject, and random placement stays. |
| [docs/adr/0100-smooth-polar-land-east-west.md](adr/0100-smooth-polar-land-east-west.md) | Polar land is smoothed along latitude circles, by a true width growing from 0 at 55° to 4 drawing units at the pole, so shapes drawn on the flat map do not become radial fingers. |
| [docs/adr/0101-interactive-globe-views.md](adr/0101-interactive-globe-views.md) | Globe and polar views drawn by compiled per-pixel kernels from a latitude-prefiltered, mip-mapped world-frame image; zoom to 16x, north-up dragging that keeps the grabbed ground under the cursor, analytic hover and overlays. |
| [docs/adr/0102-globe-models-in-gltf.md](adr/0102-globe-models-in-gltf.md) | Planet maps saved as glTF binary (`.glb`) desk globes: the map unchanged on a 60° N-60° S band, azimuthal polar cap images so viewers draw no polar streaks, `world globe` and the app's Explore step. |
| [docs/adr/0103-regional-detail-on-the-globe.md](adr/0103-regional-detail-on-the-globe.md) | Opened regional maps draped over globe and polar views where pixels are finer than a world texel: azimuthal equidistant sampling with their own mip levels, a 4% smoothstep seam, the deepest level on top. |
| [docs/adr/0104-zoom-the-globe-into-regional-maps.md](adr/0104-zoom-the-globe-into-regional-maps.md) | The globe zooms past 16x towards ground inside an opened regional map, until the finest one there shows a texel per screen pixel; zooming out and turning are unrestricted; `world view` stays at 16x. |
| [docs/adr/0105-regional-levels-see-level-1-slopes.md](adr/0105-regional-levels-see-level-1-slopes.md) | Every regional level is coloured and shaded by its slopes scaled to the level-1 mesh, and terrain position reads only the window's own ground, so nested windows agree in tone. |
| [docs/adr/0106-wind-regional-valleys-below-the-tile-mesh.md](adr/0106-wind-regional-valleys-below-the-tile-mesh.md) | Windows and level parents sample the tile blend along an area-preserving curl-noise flow, one octave sequence shared by all levels, so valleys and rivers wind below the tile mesh instead of running straight between its nodes (`planet-blended-tiles-v12`). |
| [docs/adr/0107-regional-temperatures-follow-height-above-the-planet.md](adr/0107-regional-temperatures-follow-height-above-the-planet.md) | Every regional level is as warm as the planet at its height, and colour lapse-corrects display relief only about its own mean over a mesh spacing. |
| [docs/adr/0108-calibrate-regional-relief-against-the-parent-smoothed-alike.md](adr/0108-calibrate-regional-relief-against-the-parent-smoothed-alike.md) | Regional tiles are calibrated against the parent surface smoothed as they are, so every level keeps the height of the level above at that level's spacing instead of exaggerating its mountains (`planet-blended-tiles-v14`). |
| [docs/adr/0109-fit-regional-uplift-corrections-along-the-drainage.md](adr/0109-fit-regional-uplift-corrections-along-the-drainage.md) | Regional uplift corrections are fitted to the relief uplift builds along the drainage, from the steady state of the starting surface, so mountain tiles converge (`planet-blended-tiles-v16`). |
| [docs/adr/0110-spinning-globes-as-animated-webp.md](adr/0110-spinning-globes-as-animated-webp.md) | A globe or polar view turning once eastward, saved as a looping animated WebP (120 frames, 6 s, 720 px by default) by `world spin` and the Explore step. |
| [docs/adr/0111-regional-maps-in-globe-models.md](adr/0111-regional-maps-in-globe-models.md) | Globe models saved from the app carry the opened regional maps as opaque polar-grid surfaces lifted 0.2 mm per level, their rim fade drawn in against what lies below. |
| [docs/adr/0112-regional-waters-on-sphere-cells.md](adr/0112-regional-waters-on-sphere-cells.md) | Regional windows work out rivers, lakes and ponds on jittered, triangulated cells of a cubed sphere and draw them into their pixels, with main stems and meander bends fixed to the place, so windows sharing a cell size draw the same waters. |
| [docs/adr/0113-regional-tiles-on-world-fixed-nodes.md](adr/0113-regional-tiles-on-world-fixed-nodes.md) | Regional tiles and level parents are built on the cubed sphere's world-fixed nodes at each level's spacing, with texture and roughness seeded per level, so overlapping tiles erode the same nodes from the same ground (`planet-blended-tiles-v20`). |
| [docs/adr/0114-regional-hillslopes-at-a-threshold-slope.md](adr/0114-regional-hillslopes-at-a-threshold-slope.md) | Regional land is lowered after every erosion step to no more than 35° between nodes, as landslides hold Earth's fast-rising ranges, so local maps of the steepest ranges stand at Earth's threshold slopes (`planet-blended-tiles-v22`). |
| [docs/adr/0115-resume-regional-calibration-on-the-last-drainage.md](adr/0115-resume-regional-calibration-on-the-last-drainage.md) | Regional calibration erodes the whole history three times, then reruns its last third from the run before on that run's drainage network, so tiles in threshold terrain settle on their parent; five updates for the cost of three (`planet-blended-tiles-v23`). |
| [docs/adr/0116-shade-level-one-slopes-in-full.md](adr/0116-shade-level-one-slopes-in-full.md) | Colours and hillshade count the slope of relief smoothed over 2.5 km in full at every level and scale only finer slopes to level 1, so nested maps on mountain flanks agree in tone. |
| [docs/adr/0117-display-detail-steepens-like-resolved-relief.md](adr/0117-display-detail-steepens-like-resolved-relief.md) | Superseded by ADR-0122: display detail height shrank as spacing^0.5, the counterpart of the slope factor, so every regional level showed the same texture. |
| [docs/adr/0118-carve-display-valleys-at-their-level.md](adr/0118-carve-display-valleys-at-their-level.md) | Display valleys are carved on cells a third of the mesh spacing and widened over 1.3 of them, so a regional map keeps its tone at any pixel size instead of darkening as finer pixels drew denser, narrower gorges. |
| [docs/adr/0119-tint-display-relief-at-the-tiles-height.md](adr/0119-tint-display-relief-at-the-tiles-height.md) | Regional tints, contours, parchment and high-altitude rock see the tiles' height plus display detail about its own mean, not display relief that valley carving lowers by up to 1.4 km, so nested maps tint the same ground alike. |
| [docs/adr/0120-colour-nested-maps-by-the-same-terrain.md](adr/0120-colour-nested-maps-by-the-same-terrain.md) | Regional terrain position takes its 3 and 15 km means over the window's disc, moved as the planet's surface beyond it moves them, and colours see the whole slope scaled to level 1, so nested maps colour the same ground alike. |
| [docs/adr/0121-carve-display-valleys-on-level-cells-at-any-pixels.md](adr/0121-carve-display-valleys-on-level-cells-at-any-pixels.md) | Maps drawn coarser than a third of their spacing carve display valleys on the level's cells too, each pixel taking the mean of the cells in it, so zoomed-out provinces and local maps keep their tone within 0.9 luminance levels. |
| [docs/adr/0122-display-detail-adds-earths-relief-below-each-mesh.md](adr/0122-display-detail-adds-earths-relief-below-each-mesh.md) | Display detail adds the relief Earth has about each level's mesh spacing and every coarser one, where the window's relief lacks it, and the slope factor follows Earth's slope growth between levels, so region maps draw finer ridges and local maps of steep ranges are no longer twice as rough as Earth. |
| [docs/adr/0123-relief-warp-spares-octaves-a-level-resolves.md](adr/0123-relief-warp-spares-octaves-a-level-resolves.md) | The relief warp bends octaves fully only up to three spacings of their level and not from six, so province and local maps keep the valleys their tiles resolve instead of folding them into marbled swirls (`planet-blended-tiles-v24`). |
| [docs/adr/0124-close-each-tiles-calibration-miss.md](adr/0124-close-each-tiles-calibration-miss.md) | After its last calibration run each regional tile moves its ground by what it still misses of its parent, over two valley spacings where uplift built relief, so overlapping tiles and nested maps agree in height without exchanging values (`planet-blended-tiles-v25`); held basin plains do not move (revision, `planet-blended-tiles-v33`). |
| [docs/adr/0125-orographic-rain-below-the-moisture-mesh.md](adr/0125-orographic-rain-below-the-moisture-mesh.md) | When the planet downscales moisture to its relief mesh, each half-year's precipitation takes the Smith-Barstad linear theory's windward and leeward contrast under that season's wind belts, kept to the moisture mesh's mean over its spacing; every regional level inherits it. |
| [docs/adr/0126-lakes-below-the-planet-mesh.md](adr/0126-lakes-below-the-planet-mesh.md) | Regional maps draw lakes below the planet mesh: an Earth-fitted density at world-fixed sites, dug as basins carved to their footprint's lowest ground and filled by the window's water balance; hollows gather Budyko runoff. |
| [docs/adr/0127-oxbow-lakes-beside-meandering-rivers.md](adr/0127-oxbow-lakes-beside-meandering-rivers.md) | Regional maps draw oxbow lakes beside meandering rivers: each bend, fixed to the place, holds one with Earth's chance per wavelength of channel, a loop of the sine-generated curve placed in the meander belt; dry climates leave them as scars (`planet-blended-tiles-v27`). |
| [docs/adr/0128-meanders-that-agree-between-overlapping-windows.md](adr/0128-meanders-that-agree-between-overlapping-windows.md) | Overlapping regional maps draw a river's meanders and oxbows alike: windows take a level parent's drainage counted once per node, bends are fixed every half wavelength with their rate eased through those landmarks, and bend lengths vary as Earth's do (`planet-blended-tiles-v28`). |
| [docs/adr/0129-inherited-rivers-do-not-leave-beside-their-entry.md](adr/0129-inherited-rivers-do-not-leave-beside-their-entry.md) | Where a window's inherited river would leave across its routing rim nearer to where parent rivers enter than to where they leave, the rim there is closed and the water routed again (`planet-blended-tiles-v29`). |
| [docs/adr/0130-weight-inherited-drainage-by-runoff.md](adr/0130-weight-inherited-drainage-by-runoff.md) | Tiles, level parents and windows weight inherited drainage by the runoff where it fell, as the planet eroded; windows draw each river with the runoff it gathers (`planet-blended-tiles-v30`). |
| [docs/adr/0131-meanders-as-sinuous-as-earths.md](adr/0131-meanders-as-sinuous-as-earths.md) | Regional bends swing 0.85-2.0 radians times a reach factor of 0.7-1.05, at most 1.95, so drawn meandering rivers run 1.5 times their valley as Earth's do (`planet-blended-tiles-v31`). |
| [docs/adr/0132-display-detail-grows-with-erosion-rate.md](adr/0132-display-detail-grows-with-erosion-rate.md) | Display detail adds Earth's relief about each band at the ground's erosion rate (the parent's uplift): more on fast ground, most about coarse bands; below a 1 km mesh slopes are taken to steepen less on fast ground. |
| [docs/adr/0133-rock-follows-slope-above-the-treeline.md](adr/0133-rock-follows-slope-above-the-treeline.md) | Above the treeline the atlas shows rock from gentle slopes on, as Earth's wet alpine ground does; below it only the steepest ground is bare, and height alone no longer draws rock. |
| [docs/adr/0134-maps-draw-rivers-by-the-water-they-gather.md](adr/0134-maps-draw-rivers-by-the-water-they-gather.md) | Regional maps draw rivers by the water they gather, as the planet's maps do: 2,000, 200 and 20 km² of land at the mean runoff on regions, provinces and local maps; the atlas hides streams under perennial snow. |
| [docs/adr/0135-intermittent-rivers-are-drawn-dashed.md](adr/0135-intermittent-rivers-are-drawn-dashed.md) | Rivers that run dry part of the year, where their basin runs off less than Earth's rivers of their size flow at all year (GIRES), are drawn dashed once they drain a level's threshold area; display valleys stay carved by drainage area. |
| [docs/adr/0136-world-maps-draw-intermittent-rivers.md](adr/0136-world-maps-draw-intermittent-rivers.md) | World maps draw rivers that run dry part of the year dashed once they drain the river threshold, as regional maps do; every level counts a river's water by the planet's mean runoff. |
| [docs/adr/0137-maps-draw-rivers-by-the-present-climate.md](adr/0137-maps-draw-rivers-by-the-present-climate.md) | Regional maps choose, size and call rivers dry by the present climate's runoff, which the maps colour, while tiles keep eroding by the runoff weights the planet eroded with. |
| [docs/adr/0138-erosion-weights-runoff-weakly.md](adr/0138-erosion-weights-runoff-weakly.md) | Erosion weights drainage by runoff raised to 0.25 and normalised, as Earth's channel steepness hardly follows runoff, so climate passes nearly settle; default erodibility 3.3e-6 keeps Earth's share of land above 2 km. |
| [docs/adr/0139-moist-air-flows-round-high-ground.md](adr/0139-moist-air-flows-round-high-ground.md) | Moist low-level air rises over high ground only about U/N (700 m) and flows round the rest, and boundary currents follow their stretch of coast, so the wettest ground lies on lower windward slopes as on Earth. |
| [docs/adr/0140-heights-follow-earths-land-without-ice-sheets.md](adr/0140-heights-follow-earths-land-without-ice-sheets.md) | Rivers erode each edge at its length on a 12 km mesh, so heights hold across meshes, and shields and swells rise slower, so land stands as high as Earth's without its ice sheets. |
| [docs/adr/0141-steep-channels-erode-faster-than-slope.md](adr/0141-steep-channels-erode-faster-than-slope.md) | Channels erode as K (A + A0)^m S (1 + S / S_c), linear on gentle ground and quadratic on steep, so fast-rising ranges stand about as steep as Earth's and stop near the snowline. |
| [docs/adr/0142-ice-melts-below-its-snowline-as-fast-as-earths-glaciers.md](adr/0142-ice-melts-below-its-snowline-as-fast-as-earths-glaciers.md) | Below the equilibrium line the ice's mass deficit is three times the Ohmura curve's, as steep as Earth's glaciers lose mass with descent, so mountain ice no longer spreads far below the snowline. |
| [docs/adr/0143-basin-plains-rise-in-fans-below-their-ranges.md](adr/0143-basin-plains-rise-in-fans-below-their-ranges.md) | Basin plains rise in alluvial fans below their ranges at Earth's median piedmont profile, and rivers cut through fans that would dam an outlet. |
| [docs/adr/0144-swells-and-plateaus-rise-late-shields-slowly.md](adr/0144-swells-and-plateaus-rise-late-shields-slowly.md) | Swells and plateaus rise mostly in the run's last fifth and shields slowly, fitted to Earth's share of nearly flat land at each height. |
| [docs/adr/0145-steep-channels-by-steepness-not-slope.md](adr/0145-steep-channels-by-steepness-not-slope.md) | Erosion turns quadratic above a channel steepness instead of a slope, with a 40 km² process area, so mountain headwaters stand as steep as Earth's on 12 km cells. |
| [docs/adr/0146-platforms-sag-into-broad-basins.md](adr/0146-platforms-sag-into-broad-basins.md) | Old platforms sag into broad sediment basins where the swell field is low, as half of Earth's flat land lies on thick sediment. |
| [docs/adr/0147-plains-rise-inland-and-ranges-cluster.md](adr/0147-plains-rise-inland-and-ranges-cluster.md) | Basin plains rise inland at Earth's flat-sediment heights and minor ranges, hill country and margins cover less land, fitted to Earth's relief by height. |
| [docs/adr/0148-plains-carry-shallow-valleys.md](adr/0148-plains-carry-shallow-valleys.md) | Basin plains are graded by the area each node drains, varying from plain to plain, so they carry shallow valleys as Earth's do. |
| [docs/adr/0149-inherited-rivers-bring-what-they-gathered-beyond-the-rim.md](adr/0149-inherited-rivers-bring-what-they-gathered-beyond-the-rim.md) | A parent river entering a regional window brings what it gathered beyond its last node outside, not that node's own ground, so overlapping windows rank a confluence's branches alike (`planet-blended-tiles-v32`). |
| [docs/adr/0150-rivers-build-delta-plains.md](adr/0150-rivers-build-delta-plains.md) | Low ground around big river mouths fills to delta plains graded from the sea, sized by drainage area as Earth's are. |
| [docs/adr/0151-flood-basalts-are-hard-rock-stripped-from-rising-ranges.md](adr/0151-flood-basalts-are-hard-rock-stripped-from-rising-ranges.md) | Flood basalts are hard rock without uplift of their own, stripped where ranges rise fast, so their provinces stand as Earth's do on shields. |
| [docs/adr/0152-ice-of-a-colder-age-scours-the-lake-basins.md](adr/0152-ice-of-a-colder-age-scours-the-lake-basins.md) | Lake basins are scoured only where the ice sheets of a colder age stood, as many as on the land Earth's ice left, and interior sags stay open only in dry climates. |
| [docs/adr/0153-continental-slopes-vary-and-rise-to-the-plates-floor.md](adr/0153-continental-slopes-vary-and-rise-to-the-plates-floor.md) | Past the shelf the sea floor falls to a foot over a length that varies along the coast and rises to the plate-age floor, fitted to Earth's depths. |
| [docs/adr/0154-old-and-minor-belts-follow-sutures-of-older-plates.md](adr/0154-old-and-minor-belts-follow-sutures-of-older-plates.md) | Old orogens and minor belts follow the sutures of older plates and terranes as open arcs, and nothing one-sided ends at a plate seam. |
| [docs/adr/0155-old-orogens-are-worn-low-and-broad.md](adr/0155-old-orogens-are-worn-low-and-broad.md) | Old orogens rise slowly over broad belts, as high and wide as Earth's; minor belts vary along strike; younger structures cut older ones. |
| [docs/adr/0156-rift-flanks-are-broad-and-the-floor-steps.md](adr/0156-rift-flanks-are-broad-and-the-floor-steps.md) | Rift flanks rise broadly and fall away over 70 km, the lower at half the rate; the floor lies against the master fault and steps from side to side. |
| [docs/adr/0157-a-generated-history-is-a-scenario-build-beside-the-planet.md](adr/0157-a-generated-history-is-a-scenario-build-beside-the-planet.md) | History is a derived build of its own from a scenario and one planet build, in a package `history` beside terrain. |
| [docs/adr/0158-history-is-a-record-of-entities-events-and-facts.md](adr/0158-history-is-a-record-of-entities-events-and-facts.md) | Rows with identities, written when they happen, stored as JSON Lines per century; search is a rebuildable index. |
| [docs/adr/0159-one-scenario-document-with-overrides-and-authored-events.md](adr/0159-one-scenario-document-with-overrides-and-authored-events.md) | One authored JSON document; overrides by scope and period; authored events imposed forward with a fit note. |
| [docs/adr/0160-centuries-decades-refined-time-and-one-standard-calendar.md](adr/0160-centuries-decades-refined-time-and-one-standard-calendar.md) | Century and decade steps, dated events refined on demand, and one standard calendar with local calendars as views. |
| [docs/adr/0161-one-loop-per-century-over-snapshots.md](adr/0161-one-loop-per-century-over-snapshots.md) | A century is one step over a snapshot; chance by hash; a build continues from any century into a new directory. |
| [docs/adr/0162-events-act-through-shared-levers.md](adr/0162-events-act-through-shared-levers.md) | A short list of levers for every event; a seeded, editable schedule of disasters; wards that record what they spare. |
| [docs/adr/0163-races-are-multipliers-on-the-fitted-rules.md](adr/0163-races-are-multipliers-on-the-fitted-rules.md) | Ten traits that scale fitted settings, peoples within races, shares per place; several races need a prototype round. |
| [docs/adr/0164-persons-are-functions-of-place-and-time.md](adr/0164-persons-are-functions-of-place-and-time.md) | House temperament, reigns, residents, families, offices, notables and great persons by formula; stored rows win. |
| [docs/adr/0165-names-are-looked-up-by-identity.md](adr/0165-names-are-looked-up-by-identity.md) | Text holds identities; names come from a formula, an override or a dated renaming; a rename needs no build. |
| [docs/adr/0166-knowledge-is-derived-and-the-player-version-is-a-separate-export.md](adr/0166-knowledge-is-derived-and-the-player-version-is-a-separate-export.md) | What an observer knows is a formula; rumours are distorted tellings; players get filtered files of their own. |
| [docs/adr/0167-a-campaign-freezes-what-was-shown.md](adr/0167-a-campaign-freezes-what-was-shown.md) | A campaign folder with reveals, frozen rows and a log; improvements come as added layers or apply from the present. |
| [docs/adr/0168-land-cover-is-a-derived-layer-of-continuous-fields.md](adr/0168-land-cover-is-a-derived-layer-of-continuous-fields.md) | Cover fields as a pure function of world position with classes on top; display vegetation reads it. |
| [docs/adr/0169-instances-stand-on-nested-world-fixed-cells.md](adr/0169-instances-stand-on-nested-world-fixed-cells.md) | Trees and symbols as hashed points on nested cells of the sphere; coarser sets are parts of finer ones. |
| [docs/adr/0170-regional-units-have-world-fixed-identity-and-one-deciding-level.md](adr/0170-regional-units-have-world-fixed-identity-and-one-deciding-level.md) | Villages, road links, parcels and sites are built from the world, decided at one level and drawn at finer ones. |
| [docs/adr/0171-overlays-labels-and-history-themes-above-the-map-themes.md](adr/0171-overlays-labels-and-history-themes-above-the-map-themes.md) | Lines, points, areas and labels as switchable overlays above any theme, read from a history build for a year. |
| [docs/adr/0172-entries-have-an-order-and-report-their-fate.md](adr/0172-entries-have-an-order-and-report-their-fate.md) | The campaign, single entries, situations, goals and cards in one order of precedence; every entry reports its fate. |
| [docs/adr/0173-a-campaign-keeps-the-date-and-a-forecast.md](adr/0173-a-campaign-keeps-the-date-and-a-forecast.md) | The present as a date with a day, the build's future as an editable forecast, days for placed events, conditions instead of weather. |
| [docs/adr/0174-local-events-are-cards-offered-where-they-fit.md](adr/0174-local-events-are-cards-offered-where-they-fit.md) | Local events as cards with tests, offered for a place and date, never written into the record. |
| [docs/adr/0175-tools-that-shape-a-history-write-the-scenario.md](adr/0175-tools-that-shape-a-history-write-the-scenario.md) | Tools that see read builds; tools that say what is wanted write scenario entries. |
| [docs/adr/0176-rain-follows-rising-air-under-pressure-winds.md](adr/0176-rain-follows-rising-air-under-pressure-winds.md) | Winds from sea-level pressure for each half-year; rain where air rises, heat lows rising only where the monsoon feeds them. |
| [docs/adr/0177-winter-highs-weaken-storms-without-stopping-them.md](adr/0177-winter-highs-weaken-storms-without-stopping-them.md) | High pressure weakens storm rain over 40 hPa instead of stopping it, so winters under continental highs keep their snow. |
| [docs/adr/0178-poleward-air-rises-and-the-rain-constants-are-refitted.md](adr/0178-poleward-air-rises-and-the-rain-constants-are-refitted.md) | Air flowing poleward in the subtropics rises and equatorward air sinks, and the rain constants are refitted, so subtropical east coasts get more of Earth's rain. |

## Dated research reports (196)

Primary-source reviews, experiments and implementation evidence at their recorded date/revision. A title or citation is not evidence that a tool was adopted. Current status is listed above.

| File | Purpose or document title |
|---|---|
| [docs/research/2026-11-23-east-coasts-and-the-monsoon.md](research/2026-11-23-east-coasts-and-the-monsoon.md) | The climate's subtropical winds fitted to NCEP/NCAR and the rain refitted, heat lows from the climate's and Earth's temperatures, rain under Earth's own pressure, and a second climate pass; not adopted. |
| [docs/research/2026-11-22-winter-snow-under-continental-highs.md](research/2026-11-22-winter-snow-under-continental-highs.md) | Earth's winter rain under its continental highs (WorldClim, NCEP/NCAR), the climate's winter pressure against Earth's, and trials of how highs act on storms (ADR-0177). |
| [docs/research/2026-11-21-rain-follows-rising-air.md](research/2026-11-21-rain-follows-rising-air.md) | The climate on Earth's relief with NCEP/NCAR winds and rising air, the planet's pressure as rising air, and the fit of winds from pressure and rain where air rises (ADR-0176). |
| [docs/research/2026-11-19-great-rivers.md](research/2026-11-19-great-rivers.md) | Earth's great rivers (HydroRIVERS) against Aethelara's by discharge, basin size and wetness, and what Earth-like rain would make of the same drainage. |
| [docs/research/2026-11-19-rain-inland-and-at-high-latitudes.md](research/2026-11-19-rain-inland-and-at-high-latitudes.md) | The planet's climate on Earth's own relief against WorldClim 2.1 by latitude, distance from the coast, season and region, and moisture-transport trials that mended one region and broke another. |
| [docs/research/2026-11-18-rift-flanks.md](research/2026-11-18-rift-flanks.md) | Sections across six of Earth's rifts (ETOPO 2022) against Aethelara's, trials of flank rate and width, and v55 against v56 on both seeds at 800,000 and 3.2M nodes (ADR-0156). |
| [docs/research/2026-11-18-old-ranges-low-and-broad.md](research/2026-11-18-old-ranges-low-and-broad.md) | Sections across Earth's old, minor and young ranges and rifts (ETOPO 2022) against Aethelara's belts, and trials of old-orogen height and width (ADR-0155). |
| [docs/research/2026-11-18-ranges-as-open-arcs.md](research/2026-11-18-ranges-as-open-arcs.md) | How far Earth's rough ground keeps its strike (ETOPO 2022) against Aethelara's coiling belts, and belts laid on sutures of older plates (ADR-0154). |
| [docs/research/2026-11-18-continental-slope-and-rise.md](research/2026-11-18-continental-slope-and-rise.md) | Earth's sea depths by distance past the shelf edge (ETOPO 2022) against Aethelara's wall, and slope and rise trials (ADR-0153). |
| [docs/research/2026-11-18-lakes-where-ice-stood.md](research/2026-11-18-lakes-where-ice-stood.md) | Earth's lakes of mesh size by former ice cover and wetness (HydroLAKES, ICE-6G_C), the cooling at which the planet's ice rules match the last glacial maximum, and scour and sag trials (ADR-0152). |
| [docs/research/2026-11-18-flood-basalt-provinces.md](research/2026-11-18-flood-basalt-provinces.md) | Heights of Earth's flood-basalt provinces against Aethelara's, their uplift by source, and uplift and stripping trials (ADR-0151). |
| [docs/research/2026-11-17-coastal-belt.md](research/2026-11-17-coastal-belt.md) | Earth's and Aethelara's land 25–100 km from the coast by sediment, uplift kind and local relief, and uplift and rock trials that gained little. |
| [docs/research/2026-11-17-coastal-plains.md](research/2026-11-17-coastal-plains.md) | Low coastal land at Earth's river mouths (HydroRIVERS) by drainage area and discharge, against Aethelara's, and delta-plain trials (ADR-0150). |
| [docs/research/2026-11-17-lowlands-outside-basins.md](research/2026-11-17-lowlands-outside-basins.md) | Earth's and Aethelara's lowlands outside sediment basins by distance from the coast, low coastal land, and uplift and rock trials that left them unchanged. |
| [docs/research/2026-11-17-lowland-plains.md](research/2026-11-17-lowland-plains.md) | Slopes of Earth's and Aethelara's plains on 12 km cells by drainage area and rainfall, plain-grading trials and the lowlands left outside basins (ADR-0148). |
| [docs/research/2026-11-16-mid-height-land.md](research/2026-11-16-mid-height-land.md) | Earth's and Aethelara's land by height and local relief, where basin plains and other land stand by coast distance, rate and coverage trials and fits (ADR-0147). |
| [docs/research/2026-11-16-gentle-ground.md](research/2026-11-16-gentle-ground.md) | Earth's nearly flat land by CRUST1.0 sediment thickness, coast distance and basin size, Aethelara's few basins, platform-basin trials and their effect on flat land and heights (ADR-0146). |
| [docs/research/2026-11-15-steep-ground.md](research/2026-11-15-steep-ground.md) | Earth's and Aethelara's steep ground on 12 km cells by height, local relief and drainage area, why a fixed process area and threshold slope kept Aethelara's gentle, trials, fits and the cost to flat land (ADR-0145). |
| [docs/research/2026-11-15-benches-shields-and-closed-lakes.md](research/2026-11-15-benches-shields-and-closed-lakes.md) | Flood-basalt benches that drew contour lines on a snowfield, the cliff round shield volcanoes and closed lakes drawn as salt pans; flat-lying benches, lava aprons and saline lakes. |
| [docs/research/2026-11-15-plateaus-on-hard-rock.md](research/2026-11-15-plateaus-on-hard-rock.md) | How raising plateaus late stood a 9,216 m massif on flood basalt on seed 1337, and both seeds after plateaus rise steadily again (revises ADR-0144). |
| [docs/research/2026-11-14-uniform-relief.md](research/2026-11-14-uniform-relief.md) | Earth's nearly flat land on the planet's meshes by height, distance from big rivers and rainfall, why Aethelara's steadily rising land had little, uplift trials and the fit of late swells and slow shields (ADR-0144). |
| [docs/research/2026-11-14-fastest-belts.md](research/2026-11-14-fastest-belts.md) | Earth's channel steepness at high erosion rates, pooled and within studies, a law steepening less on fast ground tried on Aethelara, and slopes on the map's 12 km cells against Earth's by height. |
| [docs/research/2026-11-13-piedmont-fans.md](research/2026-11-13-piedmont-fans.md) | Where piedmont fans belong, fan variants and how each met the plain's drainage, and the basin front's fall and nesting after fans against Earth's (ADR-0143). |
| [docs/research/2026-11-13-basin-front-nesting.md](research/2026-11-13-basin-front-nesting.md) | How well local maps keep their province's rivers on Aethelara's basin front and on Earth's DEMs routed alike, what does not explain the drop, piedmonts flatter than Earth's, and a reverted trial of fans on the planet's plains. |
| [docs/research/2026-11-13-mountain-ice.md](research/2026-11-13-mountain-ice.md) | Earth's glaciers on the planet's meshes (RGI 6.0, consensus volumes) by height above the snowline, their mass-balance gradients (WGMS), the planet's ice rules on Earth's relief and Aethelara's mountain ice before and after steeper ablation. |
| [docs/research/2026-11-13-fast-rising-belts.md](research/2026-11-13-fast-rising-belts.md) | Earth's slope exponent from 10Be-dated basins, its peaks against the snowline and its steepness on the planet's meshes, erosion laws tried on Aethelara, and the linear-plus-quadratic law fitted to Earth (ADR-0141). |
| [docs/research/2026-11-12-hypsometry.md](research/2026-11-12-hypsometry.md) | Earth's heights on the planet's own meshes (ETOPO 2022) with and without its ice sheets, Aethelara's by uplift setting, why coarser meshes stood lower, and stable-land uplift fitted to Earth (ADR-0140). |
| [docs/research/2026-11-12-orographic-hotspots.md](research/2026-11-12-orographic-hotspots.md) | Earth's wettest ground by scale and height (WorldClim, CHELSA) against Aethelara's, why its summits rained out whole columns, and blocking and coherent currents fitted to Earth (ADR-0139). |
| [docs/research/2026-11-12-climate-passes-that-settle.md](research/2026-11-12-climate-passes-that-settle.md) | Channel steepness against runoff at a given erosion rate in 2,180 dated basins (GLO-90, CHELSA), the planet's climate passes by coupling strength, and erodibility retuned to Earth's hypsometry (ADR-0138). |
| [docs/research/2026-11-12-rivers-and-the-climate-the-maps-show.md](research/2026-11-12-rivers-and-the-climate-the-maps-show.md) | How far climate passes move the relief and runoff (they do not converge), and river density against the runoff the maps show for rivers chosen by either climate and on Earth (HydroRIVERS) (ADR-0137). |
| [docs/research/2026-11-12-intermittent-rivers-on-the-world-maps.md](research/2026-11-12-intermittent-rivers-on-the-world-maps.md) | Aethelara's world-map rivers by discharge, area and dryness against Earth's (GIRES), drawn with intermittent rivers dashed, and regional rivers counted by the planet's mean runoff (ADR-0136). |
| [docs/research/2026-11-12-intermittent-rivers-and-valleys-by-climate.md](research/2026-11-12-intermittent-rivers-and-valleys-by-climate.md) | Relief at a given erosion rate against climate (2,215 dated basins, CHELSA), which rivers run dry part of the year by runoff and size (GIRES), and Aethelara's maps with intermittent rivers drawn dashed (ADR-0135). |
| [docs/research/2026-11-11-rivers-by-runoff.md](research/2026-11-11-rivers-by-runoff.md) | Earth's rivers chosen by drainage area against by discharge across climates (HydroRIVERS), Aethelara's rivers by both rules at eight sites and three levels, per-level thresholds, overlap agreement and nesting (ADR-0134). |
| [docs/research/2026-11-11-earth-slopes-and-rock-at-every-level.md](research/2026-11-11-earth-slopes-and-rock-at-every-level.md) | Seven of Earth's ranges drawn alike at the app's region, province and local pixel sizes (Copernicus DEM, ESA WorldCover, CHELSA warm season): slopes and light against Aethelara's, bare ground by drawn slope in forest belts and on alpine ground, and rock above the treeline (ADR-0133). |
| [docs/research/2026-11-11-lattice-blocks-in-display-detail.md](research/2026-11-11-lattice-blocks-in-display-detail.md) | Why local maps showed faint square blocks along north-south and east-west lines (display detail's value noise on one lattice), the noise candidates measured and the rotated gradient noise adopted, with its effect on regional relief and tone. |
| [docs/research/2026-11-11-region-relief-about-its-mesh.md](research/2026-11-11-region-relief-about-its-mesh.md) | Why region maps of fast ranges carry less relief about their 5 km mesh than their provinces (noise registers half; region valleys have no coarser band to cut), noise and valley candidates, and region and province drawn alike beside Earth. |
| [docs/research/2026-11-11-relief-by-erosion-rate.md](research/2026-11-11-relief-by-erosion-rate.md) | Relief about 200 m, 1 km and 5 km meshes and slope growth in 2,215 basins dated by cosmogenic 10Be (OCTOPUS, Copernicus DEM), a law by erosion rate and spacing, and its display detail on Aethelara. |
| [docs/research/2026-11-11-meander-sinuosity.md](research/2026-11-11-meander-sinuosity.md) | Channel and bend sinuosity of eight of Earth's meandering reaches (ESA WorldCover) against drawn meanders, the swings tried and Aethelara's rivers before and after. |
| [docs/research/2026-11-11-runoff-weighted-inherited-drainage.md](research/2026-11-11-runoff-weighted-inherited-drainage.md) | Aethelara's runoff-weighted against unweighted river drainage, and regional maps' relief and rivers before and after weighting inherited drainage at every level. |
| [docs/research/2026-11-11-inherited-rivers-that-drained-back-out.md](research/2026-11-11-inherited-rivers-that-drained-back-out.md) | Why a local map lost a 28,000 km² river its neighbour drew (a planet channel leaving across the rim beside the entry on a level plain), sealing the rim where inherited rivers leak, and how often windows leaked. |
| [docs/research/2026-10-08-continentality-and-koppen.md](research/2026-10-08-continentality-and-koppen.md) | Wind-driven continentality, seasonal rainfall, Köppen–Geiger classes, outputs and limits. |
| [docs/research/2026-10-26-sphere-routing-grid.md](research/2026-10-26-sphere-routing-grid.md) | A routing grid on the sphere for regional waters: candidate grids, cell geometry, cost, direction bias against pixels, window independence, and Aethelara checks. |
| [docs/research/2026-11-10-meanders-that-agree-between-overlapping-windows.md](research/2026-11-10-meanders-that-agree-between-overlapping-windows.md) | Why overlapping regional maps wound one river differently (level parents' runoff-weighted drainage, landmark spacing), Earth's bend-length variation along eight meandering rivers (ESA WorldCover), variants, and agreement on Aethelara pairs. |
| [docs/research/2026-11-10-oxbow-lakes-beside-meandering-rivers.md](research/2026-11-10-oxbow-lakes-beside-meandering-rivers.md) | Oxbow lakes along ten of Earth's meandering rivers (ESA WorldCover water): density per wavelength of channel, place, size, shape and climate; drawing them from regional meanders' bends, calibration and Aethelara windows. |
| [docs/research/2026-11-10-lakes-below-the-planet-mesh.md](research/2026-11-10-lakes-below-the-planet-mesh.md) | Earth's small-lake density (HydroLAKES, WorldClim) by summer warmth, relief and wetness, its fit, Aethelara's predicted lake districts, and drawing world-fixed lake basins on nested regional maps. |
| [docs/research/2026-11-10-orographic-rain-below-the-moisture-mesh.md](research/2026-11-10-orographic-rain-below-the-moisture-mesh.md) | Whether precipitation below the planet's moisture mesh follows relief (CHELSA and Copernicus at twelve Earth ranges against Aethelara), the linear theory of orographic precipitation fitted on Earth, its patches on the sphere, and Aethelara before and after. |
| [docs/research/2026-11-10-realms-first.md](research/2026-11-10-realms-first.md) | Whether generated towns fit the land and the realms; kingdoms placed before the towns from the population landscape, relations between them (clients, empires, rivals, allies), and what towns take from borders: trade, capitals, fortresses; stability, pins and limits. |
| [docs/research/2026-11-10-settlement-gazetteer.md](research/2026-11-10-settlement-gazetteer.md) | What is known about each generated town before its shape: sites, people, founding year, function, seat and realm as a gazetteer, from closed-form time, a market rule, trade and rule competitions and history; sensitivity, pins and limits. |
| [docs/research/2026-11-10-living-world-open-decisions.md](research/2026-11-10-living-world-open-decisions.md) | The four open decisions of the vegetation and civilization synthesis tried in their variants: tree edges between levels, world fullness, seafaring and state levels, with pros, cons, limits and recommended answers. |
| [docs/research/2026-11-10-vegetation-and-civilization-synthesis.md](research/2026-11-10-vegetation-and-civilization-synthesis.md) | Synthesis of the vegetation and civilization programme: results, rules, proposed architecture, peoples document fields, proposed ADRs 0123-0128 and slices. |
| [docs/research/2026-11-10-regional-units-and-local-detail.md](research/2026-11-10-regional-units-and-local-detail.md) | Third measurements of the programme: villages and roads from world-fixed cells in overlapping and nested windows, placement by window relief, rivers across pixel sizes, windows and levels, bridges, land use and a town footprint. |
| [docs/research/2026-11-10-civilization-on-the-planet-mesh.md](research/2026-11-10-civilization-on-the-planet-mesh.md) | Second measurements of the vegetation and civilization programme: carrying capacity, staged growth, towns, roads, states, pins, sample peoples and mesh dependence on the planet mesh. |
| [docs/research/2026-11-10-land-cover-and-tree-instances.md](research/2026-11-10-land-cover-and-tree-instances.md) | First measurements of the vegetation and civilization programme: land-cover fields and classes on the planet mesh, forest borders across pixel sizes, levels and windows, and repeatable tree instances on nested world-fixed cells. |
| [docs/research/2026-11-10-vegetation-and-civilization-survey.md](research/2026-11-10-vegetation-and-civilization-survey.md) | Survey of methods for land cover, tree placement without storage, settlements, routes, borders, land use and peoples as input; what is realistic; consequences for the design; the research programme. |
| [docs/research/2026-11-10-tile-calibration-miss.md](research/2026-11-10-tile-calibration-miss.md) | Why overlapping province tiles disagree (each tile's own miss of its parent, not a missing exchange), how far blends and nested maps stood from the planet and their province, and the closures tested. |
| [docs/research/2026-11-10-relief-warp-octaves.md](research/2026-11-10-relief-warp-octaves.md) | Why province and local maps of steep ranges looked marbled (the relief warp folding valleys their tiles resolve), river sinuosity and straight runs against five Copernicus ranges, and the warp tapers tested. |
| [docs/research/2026-11-11-sites-for-defence.md](research/2026-11-11-sites-for-defence.md) | Where real castles and towns stand against terrain (OpenStreetMap on Copernicus GLO-90); the ways an enemy takes to a kingdom's heart and the strongholds on them; the site of town and stronghold inside a mesh cell on local windows; stability, pins, limits. |
| [docs/research/2026-11-11-wars-and-unions.md](research/2026-11-11-wars-and-unions.md) | A chronicle of kingdoms and empires read off the maps of every century: following a kingdom by its land, the kinds of beginning and end, rates and lifetimes against Earth, repeatability, memory for seats and overlords, and whether wars decide anything. |
| [docs/research/2026-11-11-troubles-and-falls.md](research/2026-11-11-troubles-and-falls.md) | How Europe's towns grew and shrank by century (Buringh), people set back by a seeded schedule of pestilences and lean spells, kingdoms that fall into chaos and leave land to nobody, towns that feel a sack, a lost or won court and lawless land, repeatability, and every result drawn as its own layer. |
| [docs/research/2026-11-11-towns-that-recover.md](research/2026-11-11-towns-that-recover.md) | Europe's towns read against the growth of their time (few regained their place), people that regrow fast to their old numbers, a partly lasting fortune for every town, deserted sites that are resettled, falls judged at the century's worst moment, and repeatability of what happens to a town. |
| [docs/research/2026-11-11-former-capitals.md](research/2026-11-11-former-capitals.md) | What real capitals kept after losing their court (Bosker, Buringh and van Zanden's cities, 800 to 1800), the size and pace of a generated court fitted to it, a standing in trade that fades, and why courts still move too often. |
| [docs/research/2026-11-11-steadier-courts.md](research/2026-11-11-steadier-courts.md) | Why generated courts move, the lives of real states and how often a successor keeps the capital (Seshat), the capital measure corrected to the Earth table's cities, and a capital that stays while it lies in its kingdom. |
| [docs/research/2026-11-11-ruling-houses.md](research/2026-11-11-ruling-houses.md) | How real ruling houses end (Seshat: lives by age and size, what follows them), the generated history measured by the sovereign over a place, and a ruling house for every kingdom that falls of itself and may move the court. |
| [docs/research/2026-11-11-house-falls.md](research/2026-11-11-house-falls.md) | What the fall of a ruling house does: plunder against the court in real cities, an overlord who keeps his clients while his house stands, a kingdom made weak by the fall, and what each costs in repeatability. |
| [docs/research/2026-11-11-costly-wars.md](research/2026-11-11-costly-wars.md) | Where real plunder fell (by size of city, on the same cities again) and what it cost over three centuries; armies that march after a conquest, rivals that raid, and a lasting loss of trade for the plundered town. |
| [docs/research/2026-11-11-raids-and-strongholds.md](research/2026-11-11-raids-and-strongholds.md) | Real plunder against roads and ground; a raid with a route from capital to capital, strongholds that hold or fall, one prize a raid; and what strongholds buy against a twin history without them. |
| [docs/research/2026-11-12-sited-strongholds.md](research/2026-11-12-sited-strongholds.md) | Raids that march over the land; a stronghold behind the strongest barrier of the ground near the border (a divide, a landing) or in the first town; why a stronghold sited afresh does not stay and what makes it stay; plunder and the shield measured again. |
| [docs/research/2026-11-12-strongholds-on-local-ground.md](research/2026-11-12-strongholds-on-local-ground.md) | Real castles sorted by the relief around them; the ground the history's strongholds stand on; a stronghold placed from the ground alone, at the nearest water and on the height over it; whether the place holds under another way, in the other world and on another map. |
| [docs/research/2026-11-12-strongholds-at-the-shore.md](research/2026-11-12-strongholds-at-the-shore.md) | Real castles of the coast by their distance from the sea; the shore of local maps against the planet mesh's; a landing stronghold on a point of the shore and its port at a haven; whether the place holds on another map. |
| [docs/research/2026-11-12-the-shore-of-local-maps.md](research/2026-11-12-the-shore-of-local-maps.md) | Why local maps and the planet mesh draw the shore apart (the coast warp of ADR-0090); how far, and the places, ports and crossings it touches; the shore read by the coast test without a map; other warps compared. |
| [docs/research/2026-11-12-strongholds-below-the-pass.md](research/2026-11-12-strongholds-below-the-pass.md) | Where real castles stand against a pass (411 road passes of eight regions); a divide of the mesh on local ground: watershed, pass or gentle crossing; the valley point below the pass and the stronghold's site there; shifted maps, the other world and cost. |
| [docs/research/2026-11-12-divides-that-are-passes.md](research/2026-11-12-divides-that-are-passes.md) | The mesh's test of a pass (hours a divide's link adds); the history of both worlds with a divide a barrier only from 70 hours; the strongholds that stay behind a divide read on province maps; stricter thresholds; the stronghold's town against the valley point. |
| [docs/research/2026-11-13-capitals-and-plunder.md](research/2026-11-13-capitals-and-plunder.md) | How often real capitals were plundered (nine plunders of 210; Christian and Muslim lands; by size); why generated capitals are plundered (a raid's prize, the sack, a fallen stronghold); seven variants of the prize and of neighbours' raids; the chosen rule in both worlds. |
| [docs/research/2026-11-13-a-conqueror-moves-in.md](research/2026-11-13-a-conqueror-moves-in.md) | Real courts won and lost with plunder (48 and 43 cases); six variants of a conqueror who moves his court into the town he took; the chosen rule in both worlds; the owner's notes of 2026-11-13 measured: people and structures by what the land can carry, unity by region, pacts. |
| [docs/research/2026-11-13-small-states-and-pacts.md](research/2026-11-13-small-states-and-pacts.md) | How close real capitals stand and what goes with it; seats closer in full land, everywhere and only in regions disposed to division; pacts of one overlord's clients and of every cluster of small kingdoms; twelve histories; what the rules cost in raids, plunder and fallen kingdoms. |
| [docs/research/2026-11-13-raids-in-a-divided-world.md](research/2026-11-13-raids-in-a-divided-world.md) | Real plunder against the capitals and cities around; why division doubled the raids (rivals inside a league, raids counted by borders, every partition a war); four rules and twelve histories; the tuned history against Earth in both worlds. |
| [docs/research/2026-11-13-faith-and-division.md](research/2026-11-13-faith-and-division.md) | The frontier between two faiths, the lands of each and the seats of a faith in the real table; a prototype of faiths of people and courts; division by a faith of self-rule; the frontier and seats against Earth in both worlds; six hand edits of the document and how far they reach. |
| [docs/research/2026-11-13-frontiers-of-faith-and-authored-situations.md](research/2026-11-13-frontiers-of-faith-and-authored-situations.md) | Growth of real states century by century and two published paces of conversion; schisms and wars of faith in the generated defaults against Earth in both worlds; four situations set by hand (a faith set to rise, wars of unification, a pinned war, a faith that rises by conquest) and what followed. |
| [docs/research/2026-11-13-kingdoms-that-merge.md](research/2026-11-13-kingdoms-that-merge.md) | How long real states stayed large after a great expansion; unions that merge their kingdoms and last while their house stands, in both worlds; what follows for capitals and towns; six unions left to themselves; annexation in the generated history against Earth. |
| [docs/research/2026-11-14-annexation-with-a-reach.md](research/2026-11-14-annexation-with-a-reach.md) | Where real towns were plundered: under large states and far from a capital; raids counted by people, unrest far from the court and annexation within reach of the overlord's court, in both worlds, against Earth; annexation set by hand. |
| [docs/research/2026-11-18-provinces-that-break-away.md](research/2026-11-18-provinces-that-break-away.md) | How real states lost land, a part at a time or all at once; provinces of merged kingdoms that rise far from the court and break away or are put down, in both worlds, against Earth; risings set by hand; a correction to the annexation prototype. |
| [docs/research/2026-11-18-clients-that-rise.md](research/2026-11-18-clients-that-rise.md) | How real client states stood and how often a dependency that rose in arms won; clients that rise against their overlord with strength deciding, in both worlds, against Earth; the unrest they replace; risings set by hand. |
| [docs/research/2026-11-18-kingdoms-that-yield.md](research/2026-11-18-kingdoms-that-yield.md) | Where real towns outside large states were plundered; the capitals of small kingdoms as the prototype's surplus; kingdoms that yield to a far stronger crown without a sack, in both worlds, against Earth; yielding set by hand. |
| [docs/research/2026-11-18-self-rule-by-river-towns.md](research/2026-11-18-self-rule-by-river-towns.md) | Where real cities governed themselves; land disposed to division by its river towns instead of a faith, in both worlds, against Earth; what that does to the wars of faith and the states; lands set by hand. |
| [docs/research/2026-11-19-disasters-for-the-living-world.md](research/2026-11-19-disasters-for-the-living-world.md) | Earth's floods, eruptions, earthquakes and sea waves per century by size class, where the reference world places them, their lengths and effects through the levers, and a seeded schedule checked against Earth (LW-E3). |
| [docs/research/2026-11-19-several-races-in-one-history.md](research/2026-11-19-several-races-in-one-history.md) | Shares of several peoples per place, a ruling people per kingdom, each trait measured alone, a coalition against an aggressor and the end of a people, on the reference world (LW-H0). |
| [docs/research/2026-11-20-the-whole-history.md](research/2026-11-20-the-whole-history.md) | The first whole history of the reference world (LW-B9c): time and memory, the figures to keep against the reference histories and why five fall outside, repeat and continuation, dating and the facts of state, rows and disk, search and pages. |
| [docs/research/2026-11-09-province-slopes-against-earth.md](research/2026-11-09-province-slopes-against-earth.md) | Province, region and local maps drawn beside Copernicus ranges through the app's own shading: province tiles carry Earth's relief at their mesh, region and province maps three quarters of Earth's slopes, local maps of threshold ranges more; Earth's slope growth and relief about each mesh spacing, and display detail calibrated to them (ADR-0122). |
| [docs/research/2026-11-09-nested-map-tone.md](research/2026-11-09-nested-map-tone.md) | Why local maps of steep ranges read brighter (flattened broad flanks) and looked smooth (display detail easing with finer levels) beside their province, why finer pixels read darker (display valleys carved at the pixel size) why the relief theme tinted finer levels higher (display relief below the tiles) and why the atlas coloured them differently (terrain position over the window's disc alone, split slopes); tone and texture per level and pixel size at four Aethelara sites. |
| [docs/research/2026-11-08-threshold-tile-calibration.md](research/2026-11-08-threshold-tile-calibration.md) | Why regional tiles in threshold terrain swung between calibration runs (rebuilt drainage networks), variants tried, and resumed runs measured at three Aethelara sites and the basin front. |
| [docs/research/2026-10-29-fine-level-drainage-against-reference-terrain.md](research/2026-10-29-fine-level-drainage-against-reference-terrain.md) | Province and local slopes and drainage networks measured against Copernicus DEM ranges (Zagros, Apennines, Nevada, Annapurna), and the threshold hillslopes that bring the steepest local maps to Earth's slopes. |
| [docs/research/2026-10-27-fronts-and-shores-between-levels.md](research/2026-10-27-fronts-and-shores-between-levels.md) | Plain edges and lake shores between nested levels: basins, lakes and forcing sampled where the relief warps carry each level's points, with Aethelara measurements. |
| [docs/research/2026-10-27-display-valleys-on-cells.md](research/2026-10-27-display-valleys-on-cells.md) | Display valleys carved on the routing cells instead of window pixels (look, cost), and trials of shared uplift corrections and a larger halo for overlapping regional tiles (T24). |
| [docs/research/2026-10-26-world-fixed-tile-nodes.md](research/2026-10-26-world-fixed-tile-nodes.md) | Regional tiles on world-fixed nodes: node jitter and direction bias, overlapping tiles' spread, blend hollows, river agreement, calibration and courses on the synthetic planet and Aethelara, HEAD against the change, and what still differs. |
| [docs/research/2026-10-19-planet-build-speed.md](research/2026-10-19-planet-build-speed.md) | Planet build speed: stage times and peak memory at 200k, 800k and 3.2M nodes, where the time goes, estimates for finer meshes, what a Rust port would change and a server-hosting estimate. |
| [docs/research/2026-10-19-curved-interpolation.md](research/2026-10-19-curved-interpolation.md) | Straight against curved interpolation of planet relief: Clough-Tocher cubics and a planar twist rebuilding Earth (ETOPO 2022) and a synthetic build from coarse nodes; pass rules, results and the rejected trial (T22). |
| [docs/research/2026-10-19-nested-regional-levels.md](research/2026-10-19-nested-regional-levels.md) | Nested regional levels: rivers lost at window rims, dissected basin fronts, wide-river meanders, overshooting cubics, tone and temperature across levels, held basin plains, calibration, blend hollows and one river course, with figures and open follow-ups (2026-10-18/19). |
| [docs/research/2026-10-15-first-map-and-wonder-pass-speed.md](research/2026-10-15-first-map-and-wonder-pass-speed.md) | Drawing only the shown map after a run, and the wonder pass's explicit creep: profile, cause, implicit fix and timings. |
| [docs/research/2026-10-13-refined-world-map.md](research/2026-10-13-refined-world-map.md) | The planet's refined land exported as a source map: import, planet comparison with the original drawing, coast detail added twice, and the ice-sheet drawing fix it exposed. |
| [docs/research/2026-10-13-polar-land.md](research/2026-10-13-polar-land.md) | Polar land in true distance: the pole wedge and traced streaks, smoothing and cap trials, and Aethelara's covered south pole. |
| [docs/research/2026-10-13-ice-sheets.md](research/2026-10-13-ice-sheets.md) | Ice sheets: causes of the latitude-line ice edge, mass balance and shallow-ice trials, sheet versus glacier drawing, margins and Aethelara results. |
| [docs/research/2026-10-12-regional-lake-shores.md](research/2026-10-12-regional-lake-shores.md) | Straight regional lake shores: causes, the relief flood, crater lakes held in the tiles' frame, refined outlines, open-lake playa rings and Aethelara measurements. |
| [docs/research/2026-10-12-straight-display-lines.md](research/2026-10-12-straight-display-lines.md) | Straight lines in regional hillshade: display carving across filled depressions and stepped ridged detail; isolating experiment, fixes, tests and Aethelara before/after; faceted tile relief (2026-10-14); straight regional rivers along tile valleys and the relief flow (2026-10-18). |
| [docs/research/2026-10-11-regional-coast-detail.md](research/2026-10-11-regional-coast-detail.md) | Regional coast detail below the drawing's precision: method trials, chosen parameters and Aethelara before/after. |
| [docs/research/2026-10-08-volcanism.md](research/2026-10-08-volcanism.md) | Arc, hotspot, rift and intraplate volcanoes: placement, shapes, rendering, export and limits. |
| [docs/research/2026-10-08-plate-tectonics-and-sediment.md](research/2026-10-08-plate-tectonics-and-sediment.md) | Plate-driven collision belts, rifts, leading-edge margins and trenches; old orogens; results and limits. |
| [docs/research/2026-10-08-orogens-glaciers-and-speed.md](research/2026-10-08-orogens-glaciers-and-speed.md) | Methods survey; composite orogens, strike lithology, glacial buzzsaw, Horton gates, openness shading, speed-ups and rejected deposition trials. |
| [docs/research/2026-10-07-earth-scale-landforms.md](research/2026-10-07-earth-scale-landforms.md) | Earth reference sizes of ranges, valleys, rivers and fjords; measured mismatch; explicit-width belts, shield erodibility, inherited surface, coarse climate and coupling meshes. |
| [docs/research/2026-10-07-world-scale-detail.md](research/2026-10-07-world-scale-detail.md) | Multi-scale procedural forcing, physical moisture eddy diffusivity, world display valley carving, river widths and playa rules, with before/after metrics. |
| [docs/research/2026-10-07-natural-map-rendering.md](research/2026-10-07-natural-map-rendering.md) | Natural-colour atlas, varying shelves, display detail, regional valley carving and snowline, with slope measurements and the calibration-test regime fix. |
| [docs/research/2026-10-06-first-authored-world-planet.md](research/2026-10-06-first-authored-world-planet.md) | First run on a real authored world: timings, metrics, ice-sheet lake/river fix and authored-source findings. |
| [docs/research/2026-10-06-regional-enrichment-tiles.md](research/2026-10-06-regional-enrichment-tiles.md) | Parent-conditioned regional enrichment, secant calibration, rejected overlapping windows and window-independent blended tiles. |
| [docs/research/2026-10-06-planet-lakes-and-cratons.md](research/2026-10-06-planet-lakes-and-cratons.md) | Craton marginal-swell profile, uplift texture, young depressions and climate-balanced lakes with controls and limits. |
| [docs/research/2026-10-06-planet-climate-v0.md](research/2026-10-06-planet-climate-v0.md) | Planet climate v0 (temperature, winds, moisture, runoff, provisional biomes), erosion coupling, failed calibration steps and limits. |
| [docs/research/2026-10-06-whole-planet-erosion-relief.md](research/2026-10-06-whole-planet-erosion-relief.md) | Whole-planet uplift/erosion on an irregular sphere mesh: resolution sweep, isotropy, Hack exponent and limits. |
| [docs/research/2026-09-28-context-bound-rough-terrain.md](research/2026-09-28-context-bound-rough-terrain.md) | M1 context binding, continuous conservative shoreline support, paired public control and validation limits. |
| [docs/research/2026-09-27-shared-landform-blending.md](research/2026-09-27-shared-landform-blending.md) | Replacement of background seams, rejected enclave-leaking kernel, paired evidence and remaining slope limits. |
| [docs/research/2026-09-27-shared-ridge-crests.md](research/2026-09-27-shared-ridge-crests.md) | Paired crest-height and corner-gap improvements, failed assumptions and graph/process limits. |
| [docs/research/2026-09-27-line-owned-terrain-profiles.md](research/2026-09-27-line-owned-terrain-profiles.md) | Connected-range authoring slice, owned profile evidence and unresolved multi-line composition. |
| [docs/research/2026-09-27-geological-landform-guidance.md](research/2026-09-27-geological-landform-guidance.md) | Historical recipe-transfer evidence and polygon-boundary rims motivating ADR-0081. |
| [docs/research/2026-09-27-world-to-terrain-workflow.md](research/2026-09-27-world-to-terrain-workflow.md) | Working world-to-terrain handoff, real-map roundoff failure/fix, feature priorities and exploratory bank failures. |
| [docs/research/2026-09-27-prepared-feature-snapshots.md](research/2026-09-27-prepared-feature-snapshots.md) | Bounded feature snapshots, exact reopening/query/halo checks, failed raster control and remaining adoption gates. |
| [docs/research/2026-09-27-feature-preserving-terrain-delivery.md](research/2026-09-27-feature-preserving-terrain-delivery.md) | Short orientation/feasibility probes, rejected splines, exact trusted-field roundtrip and proposed feature-preserving delivery. |
| [docs/research/2026-09-27-cell-safe-terrain-delivery.md](research/2026-09-27-cell-safe-terrain-delivery.md) | Curvature-bounded capacities, cell-interior protection, matched raster gains, rejected shortcuts and remaining interpolation defects. |
| [docs/research/2026-09-26-valley-heads-and-mouths.md](research/2026-09-26-valley-heads-and-mouths.md) | Cap-aware heads, perpendicular mouths, matched dense bank checks, rejected tapers and remaining raster delivery failures. |
| [docs/research/2026-09-26-hard-target-valley-layout.md](research/2026-09-26-hard-target-valley-layout.md) | Automatic guide relocation, preserved hard targets, restored 250 m capture, remaining bank/coarse failures and rejected alternatives. |
| [docs/research/2026-09-26-connected-valley-patches.md](research/2026-09-26-connected-valley-patches.md) | Connected local valleys, fixed/fresh controls, coastal ablation, rejected raster delivery and hard-target follow-up. |
| [docs/research/2026-09-25-groundwater-and-terrain-architecture.md](research/2026-09-25-groundwater-and-terrain-architecture.md) | Primary-source groundwater/canyon review, local API availability, revised construction architecture and staged experiments. |
| [docs/research/2026-09-25-valley-bank-feasibility.md](research/2026-09-25-valley-bank-feasibility.md) | Physical bank support, local/joint conflict diagnostics, failed inward profiles/capture and the next river-aligned patch gate. |
| [docs/research/2026-09-25-constrained-network-surface.md](research/2026-09-25-constrained-network-surface.md) | Native-bounded terrain fit, preserved hard inputs and failed actual valley capture; next feasibility gates. |
| [docs/research/2026-09-25-physical-channel-paths.md](research/2026-09-25-physical-channel-paths.md) | Coupled path/ground prototype, full-cohort constraints and receiver/outlet sensitivity; next generation decision. |
| [docs/research/2026-09-25-water-piece-connectivity.md](research/2026-09-25-water-piece-connectivity.md) | Topology implementation, precision-limit support, synthetic/private validation and graph performance. |
| [docs/research/2026-09-24-world-context-enrichment.md](research/2026-09-24-world-context-enrichment.md) | World context before continental terrain: research and recommendation |
| [docs/research/2026-09-25-context-reopening-and-gateways.md](research/2026-09-25-context-reopening-and-gateways.md) | Saved-context and gateway implementation, analytic/UI checks and measured cost. |
| [docs/research/2026-09-25-authored-world-bathymetry.md](research/2026-09-25-authored-world-bathymetry.md) | Bathymetry implementation, analytic/file/editor controls, visible review and normal/maximum-grid measurements. |
| [docs/research/2026-09-25-authored-world-geology.md](research/2026-09-25-authored-world-geology.md) | Authored-geology implementation, numeric/file/editor controls and remaining physical-model limits. |
| [docs/research/2026-09-25-geographic-exposure.md](research/2026-09-25-geographic-exposure.md) | Exposure implementation, analytic controls, dependency adoption, UI inspection and measured resource limits. |
| [docs/research/2026-09-25-geographic-world-context.md](research/2026-09-25-geographic-world-context.md) | WC1 geographic implementation, UI/contract validation and bounded grid measurements. |
| [docs/research/2026-09-25-bounded-world-preparation.md](research/2026-09-25-bounded-world-preparation.md) | Bounded world preparation, source retention, overlap controls and UI/save evidence. |
| [docs/research/2026-09-25-world-import-corrections.md](research/2026-09-25-world-import-corrections.md) | SVG import corrections, regression evidence and source-quality limits. |
| [docs/research/2026-09-25-world-source-workspace.md](research/2026-09-25-world-source-workspace.md) | WC0 implementation, UI/contract validation and bounded world import/render timings. |
| [docs/research/2026-09-24-progress-and-generation-strategy.md](research/2026-09-24-progress-and-generation-strategy.md) | Progress and generation strategy reassessment — 2026-09-24 |
| [docs/research/2026-09-24-landscape-evolution-reference.md](research/2026-09-24-landscape-evolution-reference.md) | First executable landscape-evolution batch |
| [docs/research/2026-09-24-landscape-evolution-models.md](research/2026-09-24-landscape-evolution-models.md) | Landscape evolution: models, existing tools and selection |
| [docs/research/2026-09-24-frozen-channel-reconstruction.md](research/2026-09-24-frozen-channel-reconstruction.md) | Frozen terrain/channel reconstruction comparison |
| [docs/research/2026-09-24-connected-drainage-review.md](research/2026-09-24-connected-drainage-review.md) | Connected drainage review and authored density — 2026-09-24 |
| [docs/research/2026-09-23-verified-parent-detail.md](research/2026-09-23-verified-parent-detail.md) | Verified parent replay and experimental local detail |
| [docs/research/2026-09-23-shared-edge-detail.md](research/2026-09-23-shared-edge-detail.md) | Shared-edge terrain detail - 2026-09-23 |
| [docs/research/2026-09-23-regional-memory-admission.md](research/2026-09-23-regional-memory-admission.md) | Regional memory admission and bounded loading |
| [docs/research/2026-09-23-preview-image-ownership.md](research/2026-09-23-preview-image-ownership.md) | Preview image ownership and water composition - 2026-09-23 |
| [docs/research/2026-09-23-parent-region-sessions.md](research/2026-09-23-parent-region-sessions.md) | Verified parent-region sessions - 2026-09-23 |
| [docs/research/2026-09-23-parent-cell-preservation.md](research/2026-09-23-parent-cell-preservation.md) | Parent-cell preservation experiment - 2026-09-23 |
| [docs/research/2026-09-23-exact-height-points.md](research/2026-09-23-exact-height-points.md) | Exact overlapping height points - 2026-09-23 |
| [docs/research/2026-09-23-detail-cell-reuse.md](research/2026-09-23-detail-cell-reuse.md) | Bounded detail-cell reuse - 2026-09-23 |
| [docs/research/2026-09-23-bounded-terrain-rendering.md](research/2026-09-23-bounded-terrain-rendering.md) | Bounded terrain rendering - 2026-09-23 |
| [docs/research/2026-09-22-stable-detail-band-amplitudes.md](research/2026-09-22-stable-detail-band-amplitudes.md) | Stable detail-band amplitudes |
| [docs/research/2026-09-22-regional-field-sampling.md](research/2026-09-22-regional-field-sampling.md) | Bounded regional field sampling — 2026-09-22 |
| [docs/research/2026-09-17-water-display-scale.md](research/2026-09-17-water-display-scale.md) | Water display scale check — 2026-09-17 |
| [docs/research/2026-09-17-refined-mountain-crests.md](research/2026-09-17-refined-mountain-crests.md) | Refined mountain-crest observations |
| [docs/research/2026-09-17-network-floor-conditioning.md](research/2026-09-17-network-floor-conditioning.md) | Network-wide channel-floor conditioning |
| [docs/research/2026-09-17-drainage-routing-cost.md](research/2026-09-17-drainage-routing-cost.md) | Drainage routing cost and bounded regional working storage |
| [docs/research/2026-09-17-attainable-channel-floors.md](research/2026-09-17-attainable-channel-floors.md) | Attainable channel-floor profiles |
| [docs/research/2026-09-16-source-aware-channel-floors.md](research/2026-09-16-source-aware-channel-floors.md) | Source-aware channel floor reconstruction |
| [docs/research/2026-09-16-mountain-crest-routing.md](research/2026-09-16-mountain-crest-routing.md) | Mountain-crest observations for drainage routing |
| [docs/research/2026-09-16-connected-diagonal-valleys.md](research/2026-09-16-connected-diagonal-valleys.md) | Connected diagonal valleys - 2026-09-16 |
| [docs/research/2026-09-16-bounded-valley-reconstruction.md](research/2026-09-16-bounded-valley-reconstruction.md) | Bounded valley reconstruction - 2026-09-16 |
| [docs/research/2026-09-16-bounded-noise-refinement.md](research/2026-09-16-bounded-noise-refinement.md) | Bound-driven noise-profile refinement - 2026-09-16 |
| [docs/research/2026-09-14-noise-profile-bounds.md](research/2026-09-14-noise-profile-bounds.md) | Rounded profile bounds through grid strips - 2026-09-14 |
| [docs/research/2026-09-13-water-sampling-reuse.md](research/2026-09-13-water-sampling-reuse.md) | Exact water-sampling reuse - 2026-09-13 |
| [docs/research/2026-09-13-water-sampling-convergence.md](research/2026-09-13-water-sampling-convergence.md) | Water-profile convergence and regional guidance - 2026-09-13 |
| [docs/research/2026-09-13-water-guide-bounds.md](research/2026-09-13-water-guide-bounds.md) | Prepared bounds for water-sampling guides - 2026-09-13 |
| [docs/research/2026-09-13-water-budget-forecast.md](research/2026-09-13-water-budget-forecast.md) | Water-sampling budget forecast - 2026-09-13 |
| [docs/research/2026-09-13-noise-component-bounds.md](research/2026-09-13-noise-component-bounds.md) | Rounded bounds for the procedural-noise component - 2026-09-13 |
| [docs/research/2026-09-13-detail-and-context-sampling.md](research/2026-09-13-detail-and-context-sampling.md) | Procedural detail and context sampling - 2026-09-13 |
| [docs/research/2026-09-13-adaptive-water-profile-refinement.md](research/2026-09-13-adaptive-water-profile-refinement.md) | Adaptive water-profile refinement - 2026-09-13 |
| [docs/research/2026-09-11-internal-water-links.md](research/2026-09-11-internal-water-links.md) | Internal water links - 2026-09-11 |
| [docs/research/2026-09-11-finer-water-connections.md](research/2026-09-11-finer-water-connections.md) | Finer water connections: implementation and next steps |
| [docs/research/2026-09-11-feature-guided-water-sampling.md](research/2026-09-11-feature-guided-water-sampling.md) | Feature-guided water sampling - 2026-09-11 |
| [docs/research/2026-09-11-dry-collection-paths.md](research/2026-09-11-dry-collection-paths.md) | Dry collection paths: research and implementation rundown |
| [docs/research/2026-09-11-downstream-outlet-profiles.md](research/2026-09-11-downstream-outlet-profiles.md) | Complete downstream outlet profiles - 2026-09-11 |
| [docs/research/2026-09-11-connected-lake-outflow.md](research/2026-09-11-connected-lake-outflow.md) | Connected lake outflow: implementation and next steps |
| [docs/research/2026-09-11-basin-retention-and-outlets.md](research/2026-09-11-basin-retention-and-outlets.md) | Basin retention and downstream outlet assessment |
| [docs/research/2026-09-11-basin-flat-routing.md](research/2026-09-11-basin-flat-routing.md) | Basin flat routing: implementation and next steps |
| [docs/research/2026-09-11-basin-catchment-review.md](research/2026-09-11-basin-catchment-review.md) | Basin catchment review: implementation and next steps |
| [docs/research/2026-09-10-depressions-and-channel-conflicts.md](research/2026-09-10-depressions-and-channel-conflicts.md) | Depression handling and channel conflicts - 2026-09-10 |
| [docs/research/2026-09-10-basin-outlet-topology.md](research/2026-09-10-basin-outlet-topology.md) | Basin extent and outlet research, 2026-09-10 |
| [docs/research/2026-09-10-authored-water.md](research/2026-09-10-authored-water.md) | Authored water implementation and measurements, 2026-09-10 |
| [docs/research/2026-09-05-selective-terrain-sampling.md](research/2026-09-05-selective-terrain-sampling.md) | Selective terrain sampling — 2026-09-05 |
| [docs/research/2026-09-05-language-and-performance.md](research/2026-09-05-language-and-performance.md) | Language and performance — 2026-09-05 |
| [docs/research/2026-09-05-geological-structure-and-terrain-composition.md](research/2026-09-05-geological-structure-and-terrain-composition.md) | Geological structure and terrain composition — 2026-09-05 |
| [docs/research/2026-09-04-terrain-realism-and-landform-diversity.md](research/2026-09-04-terrain-realism-and-landform-diversity.md) | Terrain realism and landform diversity — 2026-09-04 |
| [docs/research/2026-09-04-terrain-prototype-contracts.md](research/2026-09-04-terrain-prototype-contracts.md) | Terrain prototype contracts — 2026-09-04 |
| [docs/research/2026-09-04-technology-and-world-systems.md](research/2026-09-04-technology-and-world-systems.md) | Technology and world-systems research — 2026-09-04 |
| [docs/research/2026-09-03-terrain-algorithm-options.md](research/2026-09-03-terrain-algorithm-options.md) | Terrain algorithm options — 2026-09-03 |
| [docs/research/2026-09-03-elevation-colour-ramp.md](research/2026-09-03-elevation-colour-ramp.md) | Elevation colour-ramp research — 2026-09-03 |
| [docs/research/2026-09-03-cartographic-relief-style.md](research/2026-09-03-cartographic-relief-style.md) | Cartographic relief style analysis — 2026-09-03 |

## Maintenance reports (2)

Historical documentation, structure and performance audit evidence.

| File | Purpose or document title |
|---|---|
| [docs/maintenance/2026-09-10-sanity-and-performance.md](maintenance/2026-09-10-sanity-and-performance.md) | Repository sanity and performance review - 2026-09-10 |
| [docs/maintenance/2026-09-13-documentation-and-research-status.md](maintenance/2026-09-13-documentation-and-research-status.md) | Documentation and research-status audit - 2026-09-13 |

## Legal notice (1)

Attribution/license documentation for a vendored asset.

| File | Purpose or document title |
|---|---|
| [docs/licenses/SCIENTIFIC_COLOUR_MAPS_LICENSE.txt](licenses/SCIENTIFIC_COLOUR_MAPS_LICENSE.txt) | Scientific Colour Maps attribution and redistribution license text. |

## Supporting machine-readable contracts (21)

These are operational specifications rather than prose documentation. They
are included for a complete route from plans to the current usable formats.

| File | Purpose |
|---|---|
| [schemas/terrain/build-v20.schema.json](../schemas/terrain/build-v20.schema.json) | Current numeric build manifest, optional experimental world-context report and runtime provenance. |
| [schemas/terrain/context-v1.schema.json](../schemas/terrain/context-v1.schema.json) | Immutable geographic sample binding, numeric identity and explicit consumed/retained/unsupported-field report. |
| [schemas/terrain/input-snapshot-v4.schema.json](../schemas/terrain/input-snapshot-v4.schema.json) | Portable effective input snapshot with optional immutable context for verified parent replay. |
| [schemas/terrain/parent-region-v1.schema.json](../schemas/terrain/parent-region-v1.schema.json) | Current parent sampling/experimental detail artifact contract. |
| [schemas/terrain/project-v9.schema.json](../schemas/terrain/project-v9.schema.json) | Current authored local terrain project format with optional bounded world context. |
| [schemas/terrain/regional-samples-v3.schema.json](../schemas/terrain/regional-samples-v3.schema.json) | Current bounded unchanged-field sampling artifact contract. |
| [schemas/world/bathymetry-inputs-v1.schema.json](../schemas/world/bathymetry-inputs-v1.schema.json) | Retained-world ocean selection and explicit physical shelf/slope/basin assumptions. |
| [schemas/world/planet-region-v1.schema.json](../schemas/world/planet-region-v1.schema.json) | Experimental regional detail window: parent identity, tiles, settings, local CRS and output hashes. |
| [schemas/world/planet-build-v2.schema.json](../schemas/world/planet-build-v2.schema.json) | Experimental planet build manifest: settings, wonder settings, stage seeds, inputs, mesh/raster mapping, calibration, metrics, output hashes and base and build identities. |
| [schemas/world/planet-features-v1.schema.json](../schemas/world/planet-features-v1.schema.json) | Planet features manifest (LW-I6): planet identity, algorithm, extent level, counts per family and the hash of `features.npz`, whose tables it describes. |
| [schemas/world/bathymetry-v1.schema.json](../schemas/world/bathymetry-v1.schema.json) | Completed depth/error arrays, verified geography dependency and source/runtime/product identity. |
| [schemas/world/context-v4.schema.json](../schemas/world/context-v4.schema.json) | Spherical context products, source/runtime identity, coverage/topology/support, shared-edge widths, water-piece incidence/unresolved support, shore distance, exposure and hashes. |
| [schemas/world/geology-v2.schema.json](../schemas/world/geology-v2.schema.json) | Authored continent profiles, explicit landform controls and priority polygons with retained world identity and a common present. |
| [schemas/world/terrain-source-v2.schema.json](../schemas/world/terrain-source-v2.schema.json) | Canonical prepared SVG metadata with retained world, projection, optional geological recipe and exact metric polygons. |
| [schemas/world/project-v1.schema.json](../schemas/world/project-v1.schema.json) | Portable retained world-source snapshot, explicit spherical frame/radius and semantic ownership. |
| [schemas/world/wonders-v2.schema.json](../schemas/world/wonders-v2.schema.json) | Hand-placed wonders with retained world identity: kind, position, seed, size, ends, age and the settings each fixes. |
| [schemas/history/record-v1.schema.json](../schemas/history/record-v1.schema.json) | One row of a history's record: an entity, event or fact with identities, standard dates, places and effects. |
| [schemas/history/build-v1.schema.json](../schemas/history/build-v1.schema.json) | The manifest of a history build: planet and scenario identity, seed, algorithm identifiers and file hashes per century, and the parent of a continued build. |
| [schemas/history/player-v1.schema.json](../schemas/history/player-v1.schema.json) | The player version of a history build for one observer: its manifest, the rows of its century files cut to their level under opaque keys, its name rows and its calendars. |
| [schemas/history/scenario-v1.schema.json](../schemas/history/scenario-v1.schema.json) | The scenario of a history build: settings, overrides, selectors, races, faiths, authored events, entities, facts, names and text, with every default. |
| [benchmarks/evolution/requirements-windows-py314.txt](../benchmarks/evolution/requirements-windows-py314.txt) | Hashed isolated Windows/Python 3.14 scientific reference environment. |

## Maintaining this inventory

When adding or removing documentation, compare this list with `git ls-files`
for Markdown files and `docs/licenses/*.txt`; include this file in the count.
Keep historical decisions/reports in their groups and update active status
instead of rewriting old evidence. Update schema rows only when the owning
implemented format changes. This inventory does not promote proposed world
products into public formats.
