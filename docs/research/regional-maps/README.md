# Research: Regional maps and zoom

- [Regional levels read from Earth - 2026-12-29](2026-12-29-regional-levels-read-from-earth.md):
  the zoom of a stitched planet reads the same places on Earth finer: real ranges at 5 km and
  1 km, rivers that keep the planet's courses, in a quarter to a half of the time.
- [Regional window memory — 2026-12-03](2026-12-03-regional-window-memory.md) finds why a
  level-1 window on a 3.2M-node planet ran out of memory with two tile processes:
  assembling the mesh on load held 5 GiB of tables, and each tile process held its own
  copy of the planet. With the tables dropped as they are used and the planet mapped
  once for all tile processes, the same tiles build in 4.7 GiB; the memory check is
  refitted and a window left to choose takes the tile processes that fit.
- [Regional agreement on steep ground — 2026-12-03](2026-12-03-regional-agreement-on-steep-ground.md)
  asks whether overlapping province tiles draw different valleys on steep ground. They
  do, rarely at drawn-river size (1 of 22 streams at 200 km²), and their heights differ
  by 19–100 m RMS, parting in the first erosion runs from identical inputs; the
  planet's erosion terms and a changed start fit in the tiles do not help. Finished
  windows of the same ground agree within 0.3–1.1 m RMS with no visible blend band, so
  the tile rework is parked. One parent lake drawn in one window only is fixed by
  holding the parent's level within its outline (tiles v44); river heads and ponds that
  follow a window's routing reach are accepted for now.
- [Basin-front nesting — 2026-11-13](2026-11-13-basin-front-nesting.md) finds the
  basin front's local maps keep 0.64 of their province's rivers within a pixel
  (Earth's own DEMs 0.78–0.80), because its piedmonts are nearly level where Earth's
  fall 3–6 m per km; fans on the planet's 12 km plains helped little and were reverted.
- [Runoff-weighted inherited drainage — 2026-11-11](2026-11-11-runoff-weighted-inherited-drainage.md)
  compares Aethelara's runoff-weighted and unweighted river drainage and weights
  inherited rivers by runoff at every regional level (ADR-0130).
- [Relief about a mesh by erosion rate — 2026-11-11](2026-11-11-relief-by-erosion-rate.md)
  measures relief about regional meshes and slope growth in 2,215 basins dated by
  cosmogenic ¹⁰Be and lets display detail grow with the ground's erosion rate
  (ADR-0132).
- [Region relief about its mesh — 2026-11-11](2026-11-11-region-relief-about-its-mesh.md)
  finds why region maps of fast ranges carry less relief about their mesh than
  their provinces, tries noise and valley candidates and draws Earth alike: no
  change adopted.
- [Meander sinuosity — 2026-11-11](2026-11-11-meander-sinuosity.md) measures how
  sinuous eight of Earth's meandering channels are about their valley (ESA
  WorldCover) and fits regional bends' swings to them (ADR-0131).
- [Lattice blocks in display detail — 2026-11-11](2026-11-11-lattice-blocks-in-display-detail.md)
  traces faint square blocks on local maps to display detail's value noise on one
  lattice and replaces it with gradient noise, each octave on its own turned
  lattice.
- [Inherited rivers that drained back out — 2026-11-11](2026-11-11-inherited-rivers-that-drained-back-out.md)
  finds why a local map lost a 28,000 km² river its neighbour drew and closes a
  window's rim where an inherited river would leave beside its entry (ADR-0129).
- [Earth's slopes and rock at every regional level — 2026-11-11](2026-11-11-earth-slopes-and-rock-at-every-level.md)
  draws seven of Earth's ranges alike at the app's pixel sizes: Aethelara's slopes
  and light match theirs, and rock follows slope above the treeline (ADR-0133).
- [2026-11-10-tile-calibration-miss](2026-11-10-tile-calibration-miss.md): TODO: not in the old index.
- [2026-11-10-relief-warp-octaves](2026-11-10-relief-warp-octaves.md): TODO: not in the old index.
- [Oxbow lakes beside meandering rivers — 2026-11-10](2026-11-10-oxbow-lakes-beside-meandering-rivers.md)
  measures oxbows along ten of Earth's meandering rivers (ESA WorldCover) and
  draws them beside regional maps' meanders from each bend's identity (ADR-0127).
- [Meanders that agree between overlapping windows — 2026-11-10](2026-11-10-meanders-that-agree-between-overlapping-windows.md)
  finds why overlapping maps wound one river differently, measures how much
  Earth's bends vary in length (ESA WorldCover), and fixes bends every half
  wavelength (ADR-0128).
- [Lakes below the planet mesh — 2026-11-10](2026-11-10-lakes-below-the-planet-mesh.md)
  fits Earth's small-lake density (HydroLAKES) to summer warmth, relief and
  wetness and draws such lakes on regional maps at world-fixed sites (ADR-0126).
- [2026-11-09-province-slopes-against-earth](2026-11-09-province-slopes-against-earth.md): TODO: not in the old index.
- [Tone of nested maps on steep ground — 2026-11-09](2026-11-09-nested-map-tone.md)
  finds that local maps of steep ranges read brighter because the slope scaling
  flattened the mountain flanks every level resolves, and looked smooth because
  display detail eased with finer levels; both fixed, nested maps match in tone
  and texture.
- [Regional calibration in threshold terrain — 2026-11-08](2026-11-08-threshold-tile-calibration.md)
  finds that tiles on threshold slopes swung between calibration runs because each
  run rebuilt its drainage network; resuming later runs on the network of the run
  before lets them keep their parent's height.
- [Fine-level drainage against reference terrain — 2026-10-29](2026-10-29-fine-level-drainage-against-reference-terrain.md)
  measures province and local maps against Copernicus DEM ranges: networks are
  shaped like Earth's, but the steepest local map stood at a median 48.7° where the
  Annapurna stands at 33.9°. Threshold hillslopes bring it to 36.6°.
- [Plain edges and lake shores between levels — 2026-10-27](2026-10-27-fronts-and-shores-between-levels.md)
  samples the planet's basins, lakes and forcing where the relief warps carry each
  level's points: lake shores on Aethelara move 487 m between region and province
  maps instead of 724 m, and 100 m instead of 187 m to the local map.
- [Display valleys on world cells, and shared tile corrections — 2026-10-27](2026-10-27-display-valleys-on-cells.md)
  carves the maps' shading valleys on the routing cells, which removes straight
  grid grooves from zoomed maps, and finds that sharing uplift corrections or a
  larger halo does not make overlapping tiles agree.
- [Regional tiles on world-fixed nodes — 2026-10-26](2026-10-26-world-fixed-tile-nodes.md)
  builds every tile of a level on the cubed sphere's nodes, so overlapping tiles
  erode the same nodes from the same ground. Their spread falls about sixfold at
  level 1, plains and river channels coincide, and what remains is each tile's own
  uplift correction.
- [2026-10-26-sphere-routing-grid](2026-10-26-sphere-routing-grid.md): TODO: not in the old index.
- [Nested regional levels — 2026-10-19](2026-10-19-nested-regional-levels.md) gathers the
  2026-10-18/19 work that made region, province and local maps agree: rivers lost at
  window rims, dissected basin fronts, meanders, overshooting cubics, tone and temperature
  across levels, held basin plains, calibration, blend hollows and one river course, with
  the follow-ups left open.
- [Straight display lines — 2026-10-12](2026-10-12-straight-display-lines.md) traces straight
  hillshade lines on regional plains to display carving across filled depressions and to
  stepped ridged detail; depressions now drain along their thalweg and the detail is continuous.
  Its 2026-10-18 section traces straight level-1 rivers to straight valleys between tile
  nodes and winds them by sampling the relief along an area-preserving flow (ADR-0106).
- [Regional lake shores — 2026-10-12](2026-10-12-regional-lake-shores.md) draws regional
  lakes as water filling the regional relief, holds crater lakes in the tiles' own frame
  and refines lake outlines below the parent spacing, so shores lose the parent mesh's
  straight edges. Open lakes drain their window basin, so no playa ring lines their
  shores.
- [Regional enrichment and blended tiles — 2026-10-06](2026-10-06-regional-enrichment-tiles.md)
  regenerates planet regions at 5 km with parent-calibrated uplift. Overlapping windows
  disagree (238 m RMS), so fixed blended tiles give window-independent detail.
