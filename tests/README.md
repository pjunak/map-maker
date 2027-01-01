# Tests

The suite checks what the domain, the adapters, the pipeline and whole builds promise, on small
fixtures that always give the same result. [The repository instructions](../AGENTS.md) say which
tests a change needs. The tables below say which files cover an area; the docstring of a file says
what it checks.

## Tiers

| Tier | Command | Time |
|---|---|---|
| Fast | `python -m pytest -m "not slow"` | about 5 minutes |
| One file | `python -m pytest tests/test_NAME.py` | |
| One area by file name | `python -m pytest -k NAME`, with `planet`, `regional`, `history`, `world` or `ui`; narrow it with `-m "not slow"` or `-m slow` | |
| Full | `python -m pytest` | about 41 minutes; give the guard `--timeout 75` |

Start all of them through [the guard](../AGENTS.md#heavy-runs). CI runs the fast tier on Windows.

**Slow files** take more than 15 seconds each and together most of the suite's time. They are
marked *slow* below and listed in `SLOW_FILES` of `conftest.py`; a few single tests in other files
carry the mark `slow` themselves. `python -m pytest --durations=0` prints each test's time: add a
file when it passes 15 seconds and take it off when it no longer does. The fast tier leaves these
files out, so run the slow files of the area you change.

## Relief

| File | Covers |
|---|---|
| `test_planet.py` *slow* | whole-planet builds: mesh, plates, erosion, volcanoes, wonders, climate, lakes, files and maps |
| `test_planet_highlands.py` *slow* | collision highlands and the swell's share of the land |
| `test_planet_margin_crest.py` | the crest of an active margin; belts that follow the closing rate |
| `test_planet_poles.py` | polar land |
| `test_planet_stitch.py` *slow* | relief stitched from Earth's patches |
| `test_planet_scorecard.py` | the scorecard of a planet scores what it says |

## Sea and coast

| File | Covers |
|---|---|
| `test_planet_sea_realism.py` | the sea floor's depth for age, its long wave, seas behind narrow openings |
| `test_planet_sea_margins.py` *slow* | shelf, slope and rise by coast type and size of the land; the trench |
| `test_planet_sea_basins.py` | enclosed basins drawn shallow |
| `test_planet_sea_fabric.py` | fracture zones, fabric, ridge axes and seamounts |
| `test_planet_sea_arcs.py`, `test_planet_sea_plateaus.py` | island arcs; ocean plateaus |
| `test_planet_sea_fragments.py`, `test_planet_sea_tracks.py` *slow* | continental fragments; hotspot tracks |
| `test_planet_sea_control.py`, `test_sea_floor_preview.py` *slow* | sea profiles set by hand; their preview in the Geology step |
| `test_coast_step.py` | the coast step: proposal, islands, headlands, inlets and the new map |
| `test_world_refined_svg.py` | the refined coast as a source map |
| `test_planet_coast.py` | coast detail on regional maps |

## Climate and water

| File | Covers |
|---|---|
| `test_planet.py` *slow* | climate, ice and lakes of a whole planet |
| `test_planet_ice.py` | ice sheets |
| `test_planet_orographic.py` | rain on slopes below the moisture mesh |
| `test_planet_small_lakes.py`, `test_planet_oxbows.py` | small lakes and oxbows on regional maps |

## Regional maps

| File | Covers |
|---|---|
| `test_planet_regional.py` *slow* | tiles, windows and levels: agreement with the planet, overlap, rivers, cache |
| `test_planet_stitch_levels.py` *slow* | the levels of a stitched planet |
| `test_earth_ground.py` | reading the raster of Earth's relief |
| `test_planet_interpolation_benchmark.py` | the benchmark of curved interpolation scores what it says |

A change of relief or rivers also shows in `test_planet_rivers.py` and
`test_planet_drawn_lakes.py` ([authoring](#authoring)), which build regional tiles.

## Maps and app

| File | Covers |
|---|---|
| `test_map_views.py`, `test_map_canvas.py`, `test_terrain_viewport.py` | themes, projections, zoom and hover positions |
| `test_map_overlays.py`, `test_overlay_views.py`, `test_overlay_ui.py` | layers above a map, the political map, and both in the app |
| `test_known_mask.py` | the land a party knows, and `--mask` |
| `test_globe_model.py`, `test_globe_spin.py` | globe models and spinning globes |
| `test_ui_jobs.py` | background jobs of the app |
| `test_world_ui.py` | the World step: editing, guards, stale previews |
| `test_planet_ui.py` *slow* | generating a planet in the app, its maps, regional detail and export |
| `test_planet_open.py` *slow* | a stored planet build opened again |

Tests of the app use a real window and skip where there is no display. They do not replace looking
at the app.

## Authoring

What is drawn or set by hand for a planet.

| File | Covers |
|---|---|
| `test_world.py`, `test_world_preparation.py` | world projects, the import of an SVG, ownership of shapes, areas |
| `test_world_connectivity.py`, `test_world_exposure.py` | pieces of water, straits and holes; exposure to the sea |
| `test_world_context.py` | the context of a world |
| `test_world_context_load.py` *slow* | reading a stored context, and what is refused |
| `test_world_geology.py`, `test_world_landforms.py`, `test_world_structures.py` | geology recipes: provinces, landforms, sea areas, ranges, rivers, lakes |
| `test_world_rivers.py` | drawn rivers against the world, limits by build size, report lines |
| `test_world_wonders.py` | wonders placed by hand |
| `test_vertex_edit.py` | editing the points of a shape |
| `test_world_geology_ui.py`, `test_world_ranges_ui.py`, `test_world_rivers_ui.py`, `test_world_lakes_ui.py`, `test_world_wonders_ui.py` *slow* | the same in the app |
| `test_planet_province_blend.py` | a province changes the planet only across its transition |
| `test_planet_ranges.py` *slow* | drawn ranges on the planet |
| `test_planet_rivers.py` *slow* | drawn rivers on the planet and its regional maps |
| `test_planet_drawn_lakes.py` *slow* | drawn lakes, with rivers into and through them |

`test_planet_rivers.py` holds the suite's one expected failure, `xfail(strict=True)`: a tile's
course that enters a low reach within 60 m of the planet's. The suite fails on the day it passes
([accepted for now](../docs/decisions/authoring.md#accepted-for-now)).

## Living world

All names begin with `test_history_` unless given in full.

| Part | Files |
|---|---|
| Rows and files | `domain`, `record_files`, `state`, `build`, `scenario` |
| The rules of a century | `people`, `kingdoms`, `division`, `relations`, `towns`, `wars`, `unions`, `faith`, `spans` |
| The step that joins them | `step`, `step_order`, `dating`, `state_facts`, `raid_identity` |
| What you set by hand | `authored`, `levers`, `inside`, `harm_days` *slow*, `wards`, `fates` |
| Residents | `trades`, `residents` *slow* |
| Reading a build | `names`, `calendars`, `importance`, `pages`, `find`, `diff`, `overlays` |
| Knowledge and player version | `knowledge`, `player_export`, `player_twin` *slow*, `test_player_overlays.py` |
| A campaign | `campaign` *slow*, `campaign_readers` *slow*, `event_days`, `forecast`, `journal`, `accounts`, `learned`, `last_version` |
| Local events | `places`, `cards`, `card_words`, `offers`, `campaign_cards` *slow* |
| The [reference harness](../benchmarks/history_reference/README.md) | `reference_compare`, `reference_figures`, `reference_report` *slow* |
| Map content | `test_planet_cover.py`, `test_planet_instances.py`, `test_planet_features.py` |

- `test_history_player_twin.py` guards the secrets: two builds that differ only in what the party
  does not get must give the same player version, byte for byte.
- `test_history_cards.py` reads the example card and the table of tests in the
  [history guide](../docs/world-history.md#write-a-card).

## Engineering

| File | Covers |
|---|---|
| `test_cli.py` | the command line |
| `test_build_identity.py` | what a build's fingerprint of the sources covers |
| `test_build_memory.py`, `test_shared_pickle.py` | the memory a build needs; sharing it between processes |
| `test_planet_ground.py` *slow* | reusing a planet's eroded ground |
| `test_pipeline_control.py` | cancelling a long operation |
| `test_terrain_seeds.py` | named stage seeds |
| `test_heavy_guard.py` | the guard of heavy runs (Windows only) |
| `test_history_package.py`, `test_checkout_imports.py` | which package may import which; tests run this checkout's code |

## Shared worlds

| Module | Gives |
|---|---|
| `geology_structures.py` | a geology recipe with every kind it can hold |
| `history_ground.py` | a small continent of 3,000 nodes to build a history on |
| `history_knowledge_world.py` | a small written history with a party's home |
| `history_campaign_world.py` | the same, with a year ahead to play |
| `history_cards_world.py` | the same, with 120 villages close together |

## Writing a test

- Check what a user or another module can observe. Prefer a number that must hold over a large
  stored result.
- Do not test time. The [benchmarks](../benchmarks/README.md) measure time and memory.
- Do not edit the sources while tests run ([why](../AGENTS.md#heavy-runs)).
