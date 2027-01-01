# Architecture decision records

An ADR keeps one significant decision with its context and its trade-offs. What was
concluded in an area, rejected trials included, is in the
[decision pages](../decisions/README.md); what was measured is in the
[research](../research/README.md).

- Use the next four-digit number (look in `git status` for one that another session has
  not committed yet) and the structure of an existing ADR: status, date, context,
  decision, consequences.
- An accepted ADR is not rewritten. A refinement within the decision is a dated section
  added to it. A changed decision is a new ADR that names what it supersedes.
- An ADR that is superseded as a whole leaves the tree: its number stays under
  [Superseded](#superseded), its text in Git. One that is superseded in part stays and
  says in its status which part.

## In force

### Source maps and authored geography

Conclusions: [authoring](../decisions/authoring.md).

- [0047](0047-edit-generation-inputs-only.md) Edit generation inputs only
- [0070](0070-retain-world-source-and-workspaces.md) Retain world sources in a dedicated workspace
- [0071](0071-interpret-exported-svg-fills.md) Interpret exported SVG labels and filled paths
- [0072](0072-bound-world-source-imperfections.md) Bound world-source imperfections in derived coverage
- [0073](0073-generate-spherical-geographic-context.md) Generate spherical geographic context from retained vectors
- [0074](0074-verify-context-and-measure-water-openings.md) Verify saved context and measure shared water openings
- [0075](0075-measure-spherical-geographic-exposure.md) Measure spherical geographic exposure
- [0076](0076-author-world-geology-inputs.md) Author world geology inputs independently of generated context
- [0078](0078-retain-water-piece-connectivity.md) Retain water-piece connectivity through coastal cells
- [0091](0091-age-wonders-on-their-own-patches.md) Age wonders by eroding each on its own patch
- [0095](0095-export-the-refined-coast-as-a-source-map.md) Export the refined coast as a source map
- [0096](0096-guided-world-steps.md) Guide world creation through numbered steps, with geology in the main window
- [0097](0097-wonders-as-a-layer-on-a-base-planet.md) Add wonders as a separate layer on a base planet
- [0098](0098-wonder-settings-from-the-catalog.md) Describe each wonder kind's settings once, in the catalog
- [0099](0099-suggest-wonder-sites-to-keep.md) Suggest plausible wonder sites for the user to keep or reject
- [0181](0181-geology-recipe-version-3.md) Geology recipe version 3 carries seas, ranges, rivers and lakes
- [0183](0183-drawn-river-courses-are-held-as-the-lowest-line-of-their-valley.md) Drawn river courses are held as the lowest line of their valley
- [0184](0184-drawn-lakes-are-cut-below-their-lowest-rim.md) Drawn lakes are cut below their lowest rim
- [0185](0185-drawn-ranges-replace-the-generated-uplift-under-them.md) Drawn ranges replace the generated uplift under them

### Land relief

Conclusions: [relief](../decisions/relief.md).

- [0085](0085-generate-planet-relief-on-a-sphere-mesh.md) Generate whole-planet relief by erosion on an irregular sphere mesh
- [0094](0094-planet-polar-land-in-true-distance.md) Work the planet's polar land in true distance and cover touched poles
- [0100](0100-smooth-polar-land-east-west.md) Smooth polar land east-west so drawn shapes do not become radial fingers
- [0138](0138-erosion-weights-runoff-weakly.md) Erosion weights runoff weakly
- [0140](0140-heights-follow-earths-land-without-ice-sheets.md) Heights follow Earth's land without its ice sheets
- [0141](0141-steep-channels-erode-faster-than-slope.md) Steep channels erode faster than in proportion to slope
- [0143](0143-basin-plains-rise-in-fans-below-their-ranges.md) Basin plains rise in fans below their ranges
- [0144](0144-swells-and-plateaus-rise-late-shields-slowly.md) Swells and plateaus rise late, shields slowly
- [0145](0145-steep-channels-by-steepness-not-slope.md) Steep channels by steepness, not slope
- [0146](0146-platforms-sag-into-broad-basins.md) Platforms sag into broad basins
- [0147](0147-plains-rise-inland-and-ranges-cluster.md) Plains rise inland and ranges cluster
- [0148](0148-plains-carry-shallow-valleys.md) Plains carry shallow valleys
- [0150](0150-rivers-build-delta-plains.md) Rivers build delta plains
- [0151](0151-flood-basalts-are-hard-rock-stripped-from-rising-ranges.md) Flood basalts are hard rock, stripped from rising ranges
- [0154](0154-old-and-minor-belts-follow-sutures-of-older-plates.md) Old and minor belts follow the sutures of older plates
- [0155](0155-old-orogens-are-worn-low-and-broad.md) Old orogens are worn low and broad
- [0156](0156-rift-flanks-are-broad-and-the-floor-steps.md) Rift flanks are broad and the floor steps
- [0180](0180-accept-the-planet-against-an-earth-scorecard.md) Accept the planet against an Earth scorecard
- [0190](0190-margin-ranges-stand-as-one-crest-and-belts-hold-their-height.md) Margin ranges stand as one crest and belts hold their height
- [0191](0191-collision-highlands-rise-behind-long-collisions.md) Collision highlands rise behind long collisions
- [0193](0193-relief-may-be-stitched-from-earths-patches.md) Relief may be stitched from patches of Earth's land
- [0195](0195-valleys-of-stitched-relief-grow-with-their-rivers.md) Valleys of stitched relief grow with their rivers
- [0196](0196-ordinary-volcanoes-have-earths-sizes-and-stand-in-rough-country.md) Ordinary volcanoes have Earth's sizes and stand in rough country

### Sea floor and coast

Conclusions: [sea-and-coast](../decisions/sea-and-coast.md).

- [0090](0090-regional-coast-detail-below-drawing-precision.md) Add coast detail below the drawing's precision at regional levels
- [0153](0153-continental-slopes-vary-and-rise-to-the-plates-floor.md) Continental slopes vary and rise to the plate's floor
- [0182](0182-the-sea-floor-takes-authored-profiles.md) The sea floor takes authored profiles
- [0186](0186-the-sea-floor-follows-earths-depth-by-age.md) The sea floor follows Earth's depth by age
- [0189](0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md) The deep sea floor is drawn in the plate frame
- [0192](0192-an-optional-coast-step-adds-inlets-and-islands-by-a-strength.md) An optional coast step adds inlets and islands by a strength

### Climate, ice and water

Conclusions: [climate-and-water](../decisions/climate-and-water.md).

- [0093](0093-ice-sheets-from-mass-balance-and-shallow-ice-flow.md) Grow ice sheets from mass balance by shallow-ice flow
- [0125](0125-orographic-rain-below-the-moisture-mesh.md) Rain on windward slopes below the moisture mesh
- [0139](0139-moist-air-flows-round-high-ground.md) Moist air flows round high ground
- [0142](0142-ice-melts-below-its-snowline-as-fast-as-earths-glaciers.md) Ice melts below its snowline as fast as Earth's glaciers
- [0152](0152-ice-of-a-colder-age-scours-the-lake-basins.md) Ice of a colder age scours the lake basins
- [0176](0176-rain-follows-rising-air-under-pressure-winds.md) Rain follows rising air under winds from pressure
- [0177](0177-winter-highs-weaken-storms-without-stopping-them.md) Winter highs weaken storms without stopping them
- [0178](0178-poleward-air-rises-and-the-rain-constants-are-refitted.md) Poleward air rises, and the rain constants are refitted

### Regional maps and zoom

Conclusions: [regional-maps](../decisions/regional-maps.md).

- [0048](0048-keep-zoom-driven-detail-generation.md) Keep zoom-driven detail generation in scope
- [0086](0086-regional-planet-detail-from-blended-tiles.md) Generate regional planet detail from blended fixed tiles
- [0088](0088-nested-regional-detail-levels.md) Nest regional detail levels, each enriched from the level above
- [0092](0092-regional-lakes-fill-the-regional-relief.md) Fill regional lakes on the regional relief, with refined outlines
- [0105](0105-regional-levels-see-level-1-slopes.md) Colour and shade every regional level by slopes scaled to level 1
- [0106](0106-wind-regional-valleys-below-the-tile-mesh.md) Wind regional valleys below the tile mesh along an area-preserving flow
- [0107](0107-regional-temperatures-follow-height-above-the-planet.md) Regional temperatures follow height above the planet surface
- [0108](0108-calibrate-regional-relief-against-the-parent-smoothed-alike.md) Calibrate regional relief against the parent smoothed alike
- [0109](0109-fit-regional-uplift-corrections-along-the-drainage.md) Fit regional uplift corrections to the relief uplift builds along the drainage
- [0112](0112-regional-waters-on-sphere-cells.md) Work out regional waters on cells fixed to the sphere
- [0113](0113-regional-tiles-on-world-fixed-nodes.md) Build regional tiles on world-fixed nodes
- [0114](0114-regional-hillslopes-at-a-threshold-slope.md) Hold regional hillslopes at a threshold slope
- [0115](0115-resume-regional-calibration-on-the-last-drainage.md) Resume regional calibration runs on the drainage network of the run before
- [0116](0116-shade-level-one-slopes-in-full.md) Shade the slopes level 1 resolves in full at every level
- [0117](0117-display-detail-steepens-like-resolved-relief.md) Shrink display detail as finer relief steepens
- [0118](0118-carve-display-valleys-at-their-level.md) Carve display valleys at their level's resolution
- [0119](0119-tint-display-relief-at-the-tiles-height.md) Tint and contour display relief at the tiles' height
- [0120](0120-colour-nested-maps-by-the-same-terrain.md) Colour nested maps by the same terrain position and slopes
- [0121](0121-carve-display-valleys-on-level-cells-at-any-pixels.md) Carve display valleys on the level's cells at any pixels
- [0122](0122-display-detail-adds-earths-relief-below-each-mesh.md) Display detail adds Earth's relief below each level's mesh
- [0123](0123-relief-warp-spares-octaves-a-level-resolves.md) The relief warp spares octaves a level's mesh resolves
- [0124](0124-close-each-tiles-calibration-miss.md) Close each tile's calibration miss over two valley spacings
- [0126](0126-lakes-below-the-planet-mesh.md) Lakes below the planet mesh on regional maps
- [0127](0127-oxbow-lakes-beside-meandering-rivers.md) Oxbow lakes beside meandering rivers
- [0128](0128-meanders-that-agree-between-overlapping-windows.md) Meanders that agree between overlapping windows
- [0129](0129-inherited-rivers-do-not-leave-beside-their-entry.md) Inherited rivers do not leave beside their entry
- [0130](0130-weight-inherited-drainage-by-runoff.md) Weight inherited drainage by runoff at every level
- [0131](0131-meanders-as-sinuous-as-earths.md) Meanders as sinuous as Earth's
- [0132](0132-display-detail-grows-with-erosion-rate.md) Display detail grows with erosion rate
- [0149](0149-inherited-rivers-bring-what-they-gathered-beyond-the-rim.md) Inherited rivers bring what they gathered beyond the rim
- [0194](0194-regional-levels-of-a-stitched-planet-read-earth-finer.md) Regional levels of a stitched planet read the same ground of Earth, finer

### Maps, globe and the app

Conclusions: [maps-and-app](../decisions/maps-and-app.md).

- [0087](0087-map-themes-and-projections.md) Render map themes on the world frame and project them as views
- [0089](0089-one-map-view-with-drill-down-levels.md) Show every world map in one view with drill-down levels
- [0101](0101-interactive-globe-views.md) Draw globe views with a compiled, mip-mapped sampler and turn them by grabbing the ground
- [0102](0102-globe-models-in-gltf.md) Save a planet map as a 3D globe model in glTF binary (.glb)
- [0103](0103-regional-detail-on-the-globe.md) Show opened regional maps on the globe where it is zoomed in on them
- [0104](0104-zoom-the-globe-into-regional-maps.md) Zoom the globe past 16x into opened regional maps, until their pixels fill the screen's
- [0110](0110-spinning-globes-as-animated-webp.md) Save a turning globe as an animated WebP image
- [0111](0111-regional-maps-in-globe-models.md) Carry opened regional maps into globe models as lifted, pre-faded surfaces
- [0133](0133-rock-follows-slope-above-the-treeline.md) Rock follows slope above the treeline
- [0134](0134-maps-draw-rivers-by-the-water-they-gather.md) Maps draw rivers by the water they gather
- [0135](0135-intermittent-rivers-are-drawn-dashed.md) Intermittent rivers are drawn dashed
- [0136](0136-world-maps-draw-intermittent-rivers.md) World maps draw intermittent rivers
- [0137](0137-maps-draw-rivers-by-the-present-climate.md) Maps draw rivers by the present climate
- [0171](0171-overlays-labels-and-history-themes-above-the-map-themes.md) Overlays, labels and history themes above the map themes

### Living world

Conclusions: [living-world](../decisions/living-world.md).

- [0157](0157-a-generated-history-is-a-scenario-build-beside-the-planet.md) A generated history is a scenario build beside the planet build
- [0158](0158-history-is-a-record-of-entities-events-and-facts.md) History is a record of entities, events and facts
- [0159](0159-one-scenario-document-with-overrides-and-authored-events.md) One scenario document with generated defaults, overrides and authored events
- [0160](0160-centuries-decades-refined-time-and-one-standard-calendar.md) Centuries for kingdoms, decades for people, finer time by refinement, one standard calendar
- [0161](0161-one-loop-per-century-over-snapshots.md) One loop per century over snapshots; a build continues from any of them
- [0162](0162-events-act-through-shared-levers.md) Every event acts through shared levers; disasters and wards are events
- [0163](0163-races-are-multipliers-on-the-fitted-rules.md) Races are multipliers on the fitted rules; each place holds shares of them
- [0164](0164-persons-are-functions-of-place-and-time.md) Persons are functions of place and time, stored once shown
- [0165](0165-names-are-looked-up-by-identity.md) Names are looked up by identity
- [0166](0166-knowledge-is-derived-and-the-player-version-is-a-separate-export.md) Knowledge is derived from the record; the player version is a separate export
- [0167](0167-a-campaign-freezes-what-was-shown.md) A campaign freezes what was shown; the past is data
- [0168](0168-land-cover-is-a-derived-layer-of-continuous-fields.md) Land cover is a derived layer of continuous fields
- [0169](0169-instances-stand-on-nested-world-fixed-cells.md) Instances stand on nested world-fixed cells
- [0170](0170-regional-units-have-world-fixed-identity-and-one-deciding-level.md) Regional units have world-fixed identity and one deciding level
- [0172](0172-entries-have-an-order-and-report-their-fate.md) Entries have an order of precedence and each reports its fate
- [0173](0173-a-campaign-keeps-the-date-and-a-forecast.md) A campaign keeps the date and a forecast of what is to come
- [0174](0174-local-events-are-cards-offered-where-they-fit.md) Local events are cards offered where they fit
- [0175](0175-tools-that-shape-a-history-write-the-scenario.md) Tools that shape a history write the scenario

### Technology, builds and speed

Conclusions: [engineering](../decisions/engineering.md).

- [0001](0001-python-3-14.md) Use Python 3.14 for the application and terrain engine
- [0026](0026-version-named-terrain-stage-seeds.md) Version named terrain stage seeds
- [0027](0027-develop-current-behavior-without-legacy-support.md) Develop current behavior without legacy support
- [0064](0064-cancel-generation-at-safe-checkpoints.md) Cancel generation at safe checkpoints
- [0179](0179-retire-the-local-composed-generator.md) Retire the local composed generator
- [0187](0187-a-build-fingerprints-only-the-sources-that-can-run-in-it.md) A build fingerprints only the sources that can run in it
- [0188](0188-a-planet-build-can-start-from-a-kept-ground.md) A planet build can start from a kept ground

## Superseded

Their files are gone from the tree. To read one:
`git show fb2f2b5:docs/adr/` lists the names, `git show fb2f2b5:docs/adr/<name>` prints it.

[ADR-0179](0179-retire-the-local-composed-generator.md) retired the local composed
generator and superseded all of these but 0077, which
[ADR-0182](0182-the-sea-floor-takes-authored-profiles.md) replaced.

- 0002 Build the first terrain workbench with Tk and SVG input
- 0003 Author topography on the map and condition the base surface
- 0004 Paint soft elevation guidance as vector strokes
- 0005 Separate absolute elevation from relative relief
- 0006 Persist authored terrain as versioned JSON with a verified SVG reference
- 0007 Use shape-preserving longitudinal profiles for anchored structures
- 0008 Interpret relative points as relative structure profile anchors
- 0009 Dissolve multipart SVG land geometry before generation
- 0010 Use Oleron's ordered land colours for elevation relief
- 0011 Separate cartographic and scientific elevation styles
- 0012 Fix the cartographic colour scale at ten kilometres
- 0013 Preserve authored structure width at junctions
- 0014 Condition valley floors from head to outlet
- 0015 Route automatic valleys on a canonical hydrology grid
- 0016 Scale generated valley width downstream
- 0017 Report canonical drainage diagnostics without repairing the DEM
- 0018 Group diagnostic fill regions into basin candidates
- 0019 Initiate generated channels with bounded area-slope thresholds
- 0020 Condition generated channel floors downstream
- 0021 Correct broad valleys with MFD convergence
- 0022 Bound extreme generated-channel steepening
- 0023 Derive Strahler order without forcing valley width
- 0024 Publish local numeric terrain builds before changing algorithms
- 0025 Centralize local frames and endpoint grids
- 0028 Export local-metric GeoTIFF
- 0029 Route drainage over authored terrain
- 0030 Author regional landforms before constraints and drainage
- 0031 Bound automatic incision by regional relief
- 0032 Classify planned-channel conflicts without changing authored terrain
- 0033 Map basin extents and conditioned spill candidates
- 0034 Author lakes and dry-basin retention
- 0035 Retain basin flow and assess downstream outlets
- 0036 Connect lake outflow with conservative area transfer
- 0037 Expose basin catchment outcomes and outlet-level evidence
- 0038 Route basin flats with integer gradients
- 0039 Sample shorelines and outlet connections
- 0040 Refine water profiles around authored features
- 0041 Review complete downstream outlet profiles
- 0042 Review internal water links
- 0043 Review dry collection paths
- 0044 Guide water profiles through regional transitions
- 0045 Sample procedural detail and context shoulders
- 0046 Forecast water-sampling budgets
- 0049 Navigate and save authored terrain inputs
- 0050 Reconstruct automatic valleys with bounded cubics
- 0051 Connect diagonal valley shaping
- 0052 Fit channel cuts to the sampled terrain
- 0053 Observe mountain crests in the drainage graph
- 0054 Refine observed mountain crests
- 0055 Prepare attainable channel-floor profiles
- 0056 Condition network floors in both directions
- 0057 Display water at the appropriate scale
- 0058 Sample bounded regional windows
- 0059 Preserve noise-band amplitudes
- 0060 Interpolate overlapping absolute height points
- 0061 Verify saved parents and isolate experimental local detail
- 0062 Reuse bounded detail-cell support
- 0063 Reuse verified parent-region sessions
- 0065 Admit regional memory estimates before allocation
- 0066 Bound terrain rendering scratch
- 0067 Own preview images and tile water
- 0068 Share terrain detail across parent-cell edges
- 0069 Connect and scale drainage review
- 0077 Generate authored ocean-depth hypotheses independently of land terrain
- 0079 Project connected world land into terrain projects
- 0080 Transfer explicit geological landform guidance
- 0081 Blend adjoining landform regions without background seams
- 0082 Own ridge and valley profiles on their source lines
- 0083 Preserve shared ridge crests and authored contacts
- 0084 Bind geographic context to bounded rough terrain
