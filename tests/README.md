# Tests

The suite checks observable domain, adapter, pipeline and build contracts with
small deterministic fixtures. [The repository instructions](../AGENTS.md) say which
tier a change needs.

## Tiers

- **Fast tier:** `python -m pytest -m "not slow"`, about 5 minutes. It leaves out the
  files that each take over 15 s (`SLOW_FILES` in `conftest.py`): the planet, sea-floor,
  regional and drawn-structure builds, the context loader, a history's campaigns,
  residents, player twins and figures, and six desktop-app files. Those hold almost nine
  tenths of the suite's time.
- **One area:** `python -m pytest -k NAME` with `planet`, `regional`, `history`,
  `world` or `ui`; add `-m "not slow"` or `-m slow` to narrow it.
- **Full suite:** `python -m pytest`, about 41 minutes; the guard needs `--timeout 75`.
- **Keeping the list:** `python -m pytest --durations=0` prints each test's time. Add a
  file when it passes 15 s; take it off when it no longer does.

Current coverage includes:

- plain head grades across the 300 km² floor and gentler gradients downstream,
  low-memory cancellation and explicit retry before exporting a planet in the app,
- coast strength, the islands' order, sizes and clear water, headlands and coves that close
  no strait, inlets' rivers that the next build holds, component switches, repeatability, rotated seam, ownership, authored
  conflicts, import, cancellation and build file verification (`test_coast_step.py`),
  stale previews and cancellation of pending canvas draws (`test_world_ui.py`);
- retained whole-world SVG identity, spherical frames/areas, seam/pole controls,
  explicit continent/island ownership, portable world schema/hash/atomic saves,
  safe export headers, Affinity metadata, SVG winding/self-crossings and exact
  conflict identities, source-scaled edge tolerance, same-owner union conservation,
  narrow foreign overlap bounds including cumulative area limits, seam/hole retention
  and deterministic preparation (`test_world*.py`);
- spherical cell/land/water area conservation across source units and resolution,
  periodic vector water topology, polar barriers, subcell islands/holes/straits,
  split-water support, context cancellation and deterministic read-only arrays;
  context schema/output hashes, source/runtime guards and last-published completion;
- geology recipes and their landform inputs, sea profiles, drawn ranges, rivers and
  lakes (`test_world_structures.py`), drawn rivers and lakes checked against the world
  with their limits by build size (a river ending in a lake the size skips is not
  enforced), and the report lines of drawn rivers and lakes
  (`test_world_rivers.py`), the sea-floor preview
  (`test_sea_floor_preview.py`), wonder documents and
  portable named stage seeds;
- whole-planet builds: mesh, forcing, erosion kernels, climate, ice, lakes, coasts,
  poles, volcanoes and wonders, deterministic repeats and manifest schemas, and a
  build that writes only the maps asked for as the same planet (`test_planet*.py`); regional tiles and windows, nested levels and overlap agreement
  (`test_planet_regional.py`), among them window river lines that do not depend on which branch of a confluence continues and the choice of a main stem's donor, and tiles that drain an open lake by the planet's outlet down its river and keep a held basin plain at the planet's; drawn rivers on the planet and on its regional tiles,
  levels and windows, including a tributary, a lake on a course, a walk across holes
  between a graph's nodes, a low reach held near the planet's height, a tile course
  beside ground that drains elsewhere, a window's carve no steeper than the planet's,
  saved builds and
  tiles and windows pinned unchanged without rivers, a plain planet whose drainage leaves each
  drawn course at once and never meets it again (the premise of the followed-course test),
  and one expected failure, `xfail(strict=True)`, that fails the suite the day it passes: a
  tile's course entering a low reach within 60 m of the planet's, accepted for now and
  reopened by reworking the window's inner course and mouth level
  ([accepted for now](../docs/strategy/accepted-for-now.md#5-authored-geography-limits-accepted-by-design))
  (`test_planet_rivers.py`); drawn
  lakes always full at two sizes or filled by their climate, skipped below the build
  size, left out of province calibration, with rivers into and through them, on a long
  river across four-shores without flooding, one or two rivers ending in a lake that
  drains by a course the planet picks (the route's rule on a bare mesh: to the sea,
  off other lakes, onto a river, or none; and a tile over the outlet), a course leaving
  a lake from the last node beside it on a bare mesh, an outlet leaving a lake of the
  least size clear of the river it carries on (or none reported), a second river
  into a lake held only above it (the lake keeps its level, the river is reported and
  drawn only where held), a
  tile's floor about a lake a course meets, reported not honoured when they
  flood or have no bed, refused against the world, on tiles that hold the river up to
  the lake and drain it into the river leaving it at three sites and on four-shores'
  Glassmere (through and ending in it), on windows (their lake water up a drawn river
  and walls round a lake a river leaves, on window cells), and in the command line's
  report
  (`test_planet_drawn_lakes.py`); drawn ranges at 80,000 and 20,000 nodes: a composite
  and a single ridge shaped and calibrated to their drawn crests, one inside a
  province whose target is met with the ranges' feet left out, one beside a plate belt
  that it replaces, one across a plate belt that stands at its drawn height because the
  belt's soft rock gives way under it, one crossed by a drawn river (a gorge, reported as crossed), a lake
  in a range's foot, uplift beyond the feet unchanged, carried below the size that
  shapes them (one test for shaping and widening), the crest wandering between its
  drawn points (held exactly, bounded, straight on short legs, the same on every mesh),
  the stop rule, determinism, the
  report lines, refusals against the world and the editor's size limits
  (`test_planet_ranges.py`); an authored province changing the forcing only across
  its own transition, at two mesh sizes (`test_planet_province_blend.py`); the margin
  crest and the plate belts' height: one crest on a leading coast at the rule's distance
  and half-widths and none on a trailing one, the crest at its share of a narrow strip,
  the margins holding the uplift of the band they replaced, the crest leaving the rock of
  the margin it stands in, belts following a closing rate smoothed along the boundary
  and floored, and the raw closing rate and leading edge unchanged
  (`test_planet_margin_crest.py`); collision highlands: one behind a long collision on the
  overriding plate, on the down-going plate only beyond its foreland basin, higher and
  wider for a faster collision, fading at the coast, none with sea on one side or under
  the length ramp, the same on two mesh sizes and for the same seed, the swell on the same
  share of every land, a highland under its target and above the ground without it, the
  lift stopping at the target however long the step, the plateau and basins lifted out
  but not rift floors, and authored regions and drawn lakes taking their share of the
  lift (`test_planet_highlands.py`); the sea
  floor's depth for age, its long wave centred in each age band and skewed shallow, seas behind narrow openings and back-arc basins lifted about their own medians, and the floor's invariants (`test_planet_sea_realism.py`); ridge-born ocean plateaus: halves born at the ridge on either side of its axis, the same provinces for the same seed and others for another, all but at most one shared between meshes, none in a sea area that keeps no structure or in a world without a ridge, flanks no steeper than the floor allows, a half fading out towards the other side of its pair at a seam and at the axis, and a conjugate mirrored where its flow line crosses an oblique axis (`test_planet_sea_plateaus.py`); island arcs: a frontal arc standing behind its trench and only where the trench stands, a remnant arc past a back-arc basin's far edge and nowhere without one, making no land and never deepening, lifting nothing above 300 m depth and nothing shallower than 200 m on the finished floor of a small planet, the same arcs for the same seed and alike on two meshes, scaled by the share of structure an authored area keeps, and neighbouring nodes on an arc differing by less than the port's step bound (`test_planet_sea_arcs.py`); continental fragments: standing off a passive coast of a large land part, off any land, on its flank, on younger floor and short of the axis, making no land and never deepening, lifting nothing above 300 m depth and nothing shallower than 200 m on the finished floor of a small planet, long along the isochron with the fabric replaced under a full weight and a top that is no level floor, the same fragments for the same seed and at least three quarters shared between meshes, and count and area following Earth's share (`test_planet_sea_fragments.py`); hotspot tracks: a sea plume's track riding its plate and ending before land and younger floor, a continuous ridge on young floor and a lower ridge with edifices on old, a tectonic plume's track carrying a ridge and the volcanism stage's chain, nothing shallower than the cap on the finished floor, no land and deepening only by a moat, the same tracks for the same seed and all but a few shared between meshes, and a head plateau at the old end of about its share of tracks (`test_planet_sea_tracks.py`); the deep floor's texture in the plate frame: fracture zones on small circles with the age step of their offsets, fabric stronger on slow ridges, continuous traces at their spacing, a rift valley on slow axes and a high on fast ones, seamount counts and heights, plains on old passive floor, both flanks of a ridge sharing one pair and lying either side of its axis, a fracture zone continuing across the ridge, and every segment having zero-age floor on one side of its boundary only (`test_planet_sea_fabric.py`); the continental margins: land parts with their own areas, shelf, slope and rise by coast type and land-part size varying continuously between neighbouring sea nodes, a narrow margin without a rise off a small island, the coastal trench only on the side the land moves to, the same margins for the same seeds and others for another, the passive margin everywhere without land, slopes and rises that start gently and steepen as Earth's do, no cliff where the trench's inner wall meets the margin and the wall meeting the margin at the axis however near the shelf edge it lies, no step in the trench where the nearest land changes (plate moving towards, away and along, at two mesh sizes) and none at its reach off a wide shelf, the larger lands' floors joining the floor that stands at the edge of where they are recomputed, and an island on a continent's wide shelf sitting on the shelf, where the shallowest floor stands, with no deep-sea relief drawn on that shelf (`test_planet_sea_margins.py`), passive slopes that spread along the coast and median depths past the shelf edge within Earth's passive quartiles (`test_planet.py`), and an authored slope length that moves the rise's start (`test_planet_sea_control.py`); enclosed sea basins drawn shallow one by one: enclosed seas found as basins and the open ocean not, a drawn basin following Earth's shallow-basin depth with an undrawn one and land unchanged node for node, the open side falling to the floor outside without a step above the bound, an undrawn basin beside a drawn one changing only within the open side, a draw keyed by each basin's place at Earth's frequency by latitude and independent of basin order and labels, and an authored sea area (deep basin, marginal basin or shelf sea) keeping its basin from being drawn (`test_planet_sea_basins.py`); natural features, map themes, projections, globe
  models, overlays and the known-land mask. Map inspection covers nested regions,
  the date line, polar orientation, fading edges and globe foreshortening
  (`test_map_views.py`, `test_planet_ui.py`);
- the generated history: identities and rows, scenario, every rule group, dating,
  pages, search, knowledge and the player export; a campaign, whose pages, search, map and
  player version agree and tell nothing after its present (`test_history_campaign*.py`); its
  journal, what the names in it mean and where the party was (`test_history_journal.py`), and
  the accounts of it, equal in worlds that differ only later and without the secrets written into
  them (`test_history_accounts.py`), and their place in the player version, beside what the homes
  know, on pages, map and in the search (`test_history_learned.py`), and that no later version
  takes back what an earlier one told (`test_history_last_version.py`);
  the tests of a town against a slow answer, the cards of local events, their turns and
  words (`test_history_places.py`, `test_history_card*.py`, `test_history_offers.py`);
  the figures, their report and the
  measures of sacks and dated rows on hand-made histories
  (`test_history*.py`); the player export against twin worlds, two builds that differ
  only in what the party does not get and give the same export bytes, one pair for each
  kind of withheld row, each first checked to be twins, and pairs whose difference
  reaches something the party knows refused by that check
  (`test_history_player_twin.py`); the century step's order: each value written once,
  by the block its table names, and a read before the write, a second write and a
  change of a stored array refused (`test_history_step_order.py`); a raid's identity
  under the opposite order of the century's raids, and two seeds that once stopped
  (`test_history_raid_identity.py`);
- relief stitched from Earth's patches: the drawn sea and the broad heights kept, every
  hollow drained, another seed another planet, the library read back as written
  (`test_planet_stitch.py`), and a stitched build made, named and opened (`test_planet.py`);
- its regional levels, on a small world stitched from an invented Earth: the same ground at
  every spacing, the planet's heights at its nodes, rivers in their valleys, lakes left only
  by their rivers, tiles and levels that agree (`test_planet_stitch_levels.py`), and the
  raster of Earth's relief across tile edges, coarser spacings and the date line
  (`test_earth_ground.py`);
- a planet's kept ground: a second run starts from it and gives the same planet, other
  inputs or settings erode again, a damaged ground is reported and remade, and the
  store keeps the newest three (`test_planet_ground.py`);
- the scope of a build's source fingerprint: files outside it leave the hash alone,
  files inside change it, code under a scope imports nothing outside it, and the
  ground's listed sources are exactly what its module imports
  (`test_build_identity.py`);
- tile processes and memory: a job read by several processes as read-only views of
  one file, tiles from two processes equal to one process's, and a window left to
  choose taking the tile processes that fit (`test_shared_pickle.py`,
  `test_planet_regional.py`, `test_build_memory.py`);
- a stored planet build opened again: its fields, maps and regional parents as generated,
  its pictures shown instead of drawn, what it refuses, new names giving the planet of the
  renamed world, and in the app the question before a generated planet is lost and a
  history of another build refused (`test_planet_open.py`);
- the heavy-run guard's memory ceiling and time limit: a command that asks for more
  memory fails and is reported, one within it or without a ceiling runs, and a command
  past its minutes is ended (`test_heavy_guard.py`); and
- the desktop app through a real Tk root (`test_world_ui.py`, `test_planet_ui.py`,
  `test_world_geology_ui.py`, `test_world_ranges_ui.py`, `test_world_rivers_ui.py`,
  `test_world_lakes_ui.py`, `test_world_wonders_ui.py`, `test_overlay_ui.py`): steps,
  document guards, shortcuts, close and cleanup; drawn ranges, rivers and lakes
  drafted, edited, refused and marked by build size, a range's crest following the
  seed, a range across the map's left/right edge, structure names kept clear of each
  other, and a held-down range's warning in the Generate step. They skip where no display is available and do not
  replace visual inspection.

Prefer numeric invariants over large binary golden files. The
[benchmark harnesses](../benchmarks/README.md) measure time and memory separately from
correctness tests; do not add fragile machine-dependent timing assertions to the
correctness suite.
