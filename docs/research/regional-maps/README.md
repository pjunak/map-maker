# Research: Regional maps and zoom

Dated reports, newest first. What holds now is in [the decisions](../../decisions/regional-maps.md).
Reports are evidence of their day: their figures belong to the planet and tile versions they name.

- [Regional levels read from Earth - 2026-12-29](2026-12-29-regional-levels-read-from-earth.md):
  on a stitched planet, levels 1 and 2 read the same places on Earth finer. At level 1 rivers follow
  89-100 % of the planet's (47-100 % when eroded), and a window takes 19-35 s instead of 89-149 s.
- [Regional agreement on steep ground - 2026-12-03](2026-12-03-regional-agreement-on-steep-ground.md):
  overlapping province tiles differ by 19-100 m RMS, yet finished windows agree within 0.3-1.1 m.
  The tile rework was parked. Holding a lake's level inside its outline cut lake drawn in one window
  only from 2.51 to 0.84 %.
- [Regional window memory - 2026-12-03](2026-12-03-regional-window-memory.md): a level-1 window on a
  3.2M-node planet fits in 4.75 GiB with two tile processes, since mesh tables are dropped as they
  are used and the processes share one copy of the planet.
- [Basin-front nesting - 2026-11-13](2026-11-13-basin-front-nesting.md): local maps keep 0.64 of
  their province's rivers at the basin front (Earth 0.78-0.80), because its plains are nearly level.
  **Replaced in part:** the fan trial reverted here was redone and adopted in
  [piedmont fans](../relief/2026-11-13-piedmont-fans.md), which raised it to 0.71.
- [Earth's slopes and rock at every regional level - 2026-11-11](2026-11-11-earth-slopes-and-rock-at-every-level.md):
  drawn alike, slopes are 0.80-1.14 of Earth's fast ranges at every level. Above the treeline rock
  follows slope (ADR-0133).
- [Inherited rivers that drained back out - 2026-11-11](2026-11-11-inherited-rivers-that-drained-back-out.md):
  3 of 25 big rivers left a window beside their entry; the rim there is now closed (ADR-0129).
- [Lattice blocks in display detail - 2026-11-11](2026-11-11-lattice-blocks-in-display-detail.md):
  square blocks about 10 km wide came from value noise on one lattice; gradient noise, each octave
  on its own turned lattice, draws none.
- [Meander sinuosity - 2026-11-11](2026-11-11-meander-sinuosity.md): eight Earth reaches run 1.52
  times their valley; drawn rivers ran 1.27 and now run 1.52 (ADR-0131).
- [Region relief about its mesh - 2026-11-11](2026-11-11-region-relief-about-its-mesh.md): region
  maps of fast ranges carry 0.5-0.6 of Earth's relief about 5 km. Steepening them alone read up to
  8.6 luminance levels darker than their provinces, so nothing was changed.
- [Relief about a mesh by erosion rate - 2026-11-11](2026-11-11-relief-by-erosion-rate.md): in 2,215
  dated basins relief grows with the erosion rate at every spacing; display detail follows it
  (ADR-0132).
- [Runoff-weighted inherited drainage - 2026-11-11](2026-11-11-runoff-weighted-inherited-drainage.md):
  Aethelara's rivers over 10,000 km² gather a median 0.26 of the water their area suggests, so every
  level weights them by runoff (ADR-0130).
- [Lakes below the planet mesh - 2026-11-10](2026-11-10-lakes-below-the-planet-mesh.md): the number
  of small lakes is fitted to HydroLAKES by summer warmth, relief and wetness, and they are drawn at
  world-fixed sites (ADR-0126).
- [Meanders that agree between overlapping windows - 2026-11-10](2026-11-10-meanders-that-agree-between-overlapping-windows.md):
  bends fixed every half wavelength, and drainage counted once, raise agreement within a pixel from
  0.911 to 0.991 for maps 12 km apart (ADR-0128).
- [Oxbow lakes beside meandering rivers - 2026-11-10](2026-11-10-oxbow-lakes-beside-meandering-rivers.md):
  ten Earth rivers hold a median 0.22 oxbows per wavelength of channel; maps draw 0.2 (ADR-0127).
- [Relief warp octaves - 2026-11-10](2026-11-10-relief-warp-octaves.md): the warp folded valleys that
  a level resolves into swirls. Sparing those octaves brought the sinuosity of the steepest range's
  windiest province rivers from 1.47 to 1.40, the Annapurna's being 1.37 (ADR-0123).
- [Tile calibration miss - 2026-11-10](2026-11-10-tile-calibration-miss.md): overlapping tiles
  disagree by what each still misses of its parent, not for want of an exchange. Closing it took
  them from 47.6 to 28.5 m at the basin front, and local maps to within 9 m RMS of their province
  (221 m before) (ADR-0124).
- [Province slopes against Earth - 2026-11-09](2026-11-09-province-slopes-against-earth.md): Earth's
  slopes stop steepening below the province, and display detail now adds the relief Earth has about
  each mesh (ADR-0122). **Its finding of three quarters of Earth's slopes** holds only at an eighth
  of the spacing; at the app's pixels see
  [Earth's slopes](2026-11-11-earth-slopes-and-rock-at-every-level.md).
- [Tone of nested maps on steep ground - 2026-11-09](2026-11-09-nested-map-tone.md): local maps read
  brighter because slope scaling flattened flanks that every level resolves. Six fixes brought
  nested maps within 1-3 luminance levels (ADR-0116 to ADR-0121). **Replaced:** its rule for detail
  height (ADR-0117) gave way to ADR-0122.
- [Regional calibration in threshold terrain - 2026-11-08](2026-11-08-threshold-tile-calibration.md):
  tiles swung because each run drew its drainage anew. Resuming later runs brought the local map
  from 225 to 125 m above its province (ADR-0115); the closure of 2026-11-10 removed most of the
  rest.
- [Fine-level drainage against reference terrain - 2026-10-29](2026-10-29-fine-level-drainage-against-reference-terrain.md):
  drainage networks have Earth's shape. Hillslopes of at most 35° bring the steepest local map from
  a median 48.7° to 36.6°, the Annapurna at 33.9° (ADR-0114). Its open calibration was solved on
  2026-11-08.
- [Display valleys on world cells, and shared tile corrections - 2026-10-27](2026-10-27-display-valleys-on-cells.md):
  valleys carved on routing cells branch without grid grooves. Sharing corrections between tiles, or
  a wider halo, did not make them agree (T24). **Replaced:** its conclusion that only a joint solve
  would help; each tile closes its own miss (ADR-0124).
- [Plain edges and lake shores between levels - 2026-10-27](2026-10-27-fronts-and-shores-between-levels.md):
  taking basins, lakes and forcing where the warp carries them moves shores 487 m between region and
  province instead of 724 m, and 100 m instead of 187 m to the local map.
- [A routing grid on the sphere - 2026-10-26](2026-10-26-sphere-routing-grid.md): waters are worked
  out on jittered, triangulated cells of a cubed sphere. Paths follow the slope within 2.3° and
  overlapping windows draw the same rivers, for 2-4 s more a map (ADR-0112).
- [Regional tiles on world-fixed nodes - 2026-10-26](2026-10-26-world-fixed-tile-nodes.md): tiles that
  share their nodes lie 7.8 m apart at level 1 instead of 47.6 m (ADR-0113). **Replaced:** the next
  step it names, a shared correction, by ADR-0124.
- [Nested regional levels - 2026-10-19](2026-10-19-nested-regional-levels.md): collects the faults
  that made nested maps disagree (rivers lost at rims, plains eroded, overshooting samples, hollows
  of the blend) and their fixes. Most of its open items were closed in the reports above.
- [Regional lake shores - 2026-10-12](2026-10-12-regional-lake-shores.md): lakes fill the regional
  relief inside refined outlines; straight runs on the worst shore fell from 55.5 to 6.5 % of it
  (ADR-0092).
- [Straight display lines - 2026-10-12](2026-10-12-straight-display-lines.md): straight hillshade
  lines came from carving across filled hollows, facets from linear samples and straight rivers from
  valleys between nodes. The relief warp cut straight runs from 0.156 to 0.058 (ADR-0106).
- [Regional enrichment and blended tiles - 2026-10-06](2026-10-06-regional-enrichment-tiles.md):
  windows eroded separately differ by 238 m RMS, so fixed tiles are blended (ADR-0086).
  **Replaced:** each tile's own lattice of nodes, by world-fixed ones.
