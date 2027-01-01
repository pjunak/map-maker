# Architecture overview

Map Maker is a local Python application with a desktop app and a command line. It
has two paths: the **planet path** (`src/map_maker/terrain/`) turns a drawn world
into a whole planet and its maps, and the **history path** (`src/map_maker/history/`)
generates a history on a finished planet build. A future service could wrap the
same application operations; hosting is not planned.

## Layers

Both packages have the same four layers:

```text
interfaces: cli.py (map-maker terrain | world | history), terrain/window.py + *_ui.py
   -> application/   use cases: open a world, build a planet or region, render views,
                     build, page, search and export a history
   -> pipeline/      named deterministic stages and Numba kernels
   -> domain/        dependency-light values, settings and invariants
adapters/            files, GIS, rendering and map themes; called by application
```

Interfaces call the application layer, which depends on the pipeline, which
depends on the domain. Adapters own files, GeoTIFF, images and map themes; domain
code imports no adapters or UI frameworks. There is no plugin system, task queue,
database or web framework. History may import terrain; terrain never imports
history, and a test walks terrain's imports to keep it so. The desktop app reaches
history only through an `OverlayOpener` the command line hands it
(`history/application/overlays.py`).

## Planet path

The optional [coast step](../adr/0192-an-optional-coast-step-adds-inlets-and-islands-by-a-strength.md)
branches off a completed build. `application/coast.py` verifies the build through the
adapters, asks `pipeline/coast_step.py` for the land mask (islands are made in
`pipeline/coast_islands.py`, headlands and coves in `pipeline/coast_spurs.py`, and the inlets' rivers for the next
build in `pipeline/coast_rivers.py`) and measures the SVG after
import on that same mesh. Only an explicit save writes the new world and its geology.

```text
<name>.world.json  (+ .geology.json recipe, + .wonders.json document)
   application/world.py, adapters/world_svg.py: retained SVG source, continents,
      full-sphere frame (ADR-0070 to ADR-0072)
   -> application/planet.py (after application/build_memory.py has checked that the
      machine has the memory the build needs) -> pipeline/planet_ground.py: sphere mesh, plates and forcing
      (planet_tectonics, planet_forcing with the collision highlands of planet_highlands), authored sea areas (planet_sea_areas), drawn river courses (planet_courses: checked against the world, snapped to each mesh, leaving a lake from the last node beside it, and held by the one erosion hook in planet_evolution, whose routing drains a tile's lake into the stretch leaving it), drawn lakes (planet_drawn_lakes: checked against the world, an uplift-free outline on every mesh that a river through it, or a river ending in it carried on by a route the planet picks (planet_courses.carry_through_lakes), crosses as one held line, a bed cut below the lowest rim before balance_lakes, which holds always-full lakes full; another river ending in a lake a course leaves is held only above it (planet_courses `Courses.held_above` → `CoursePaths.levels` in `hold_courses`), and what the finished ground held of it is recorded (`record_held` → `Courses.held_length`, saved as `course_held_nodes`) for maps, tiles, windows and the report), drawn ranges (planet_ranges: checked against the world, their crests wandered between the drawn points once for every mesh, placed on every mesh, a belt replacing generated uplift inside its foot with a ragged edge, crests calibrated per stretch in calibrated_relief and by extra resumed runs on the final mesh), uplift and stream-power erosion
      (planet_evolution, planet_kernels), or Earth's patches from adapters/relief_library.py
      over its broad heights (planet_stitch, opt-in), climate coupling (planet_climate,
      planet_circulation) and the ordinary volcanoes make the ground; pipeline/planet.py
      finishes it into the base planet with lakes, ice and the sea floor
      (planet_sea_floor, composing the margins and coastal trench of planet_sea_margins,
      planet_sea_features and the plate-frame texture of
      planet_sea_fabric, each enclosed basin drawn shallow or left deep by planet_sea_basins, island arcs laid by planet_sea_arcs, continental fragments laid by planet_sea_fragments, and the hotspot tracks laid last on the finished floor by planet_sea_tracks), and a separate pass adds wonders and works those out again
      (ADR-0097). The ground can be kept between builds (ADR-0188)
   -> PlanetResult: node elevation on the sphere mesh is authoritative (ADR-0085)
   -> adapters/planet_build.py: planet.npz, GeoTIFF, rivers, lakes, previews and the
      manifest, written last
   -> map views: adapters/map_views.py registers the themes; planet_maps.py draws
      each on the world frame with map_*.py; map_projection.py shows any theme as a
      flat world, globe or polar view (ADR-0087), drawn by pipeline/sphere_views.py;
      globe_model.py and globe_spin.py write globe models and turning globes
   -> regional detail: application/planet_region.py builds fixed blended tiles
      (pipeline/planet_regional.py, planet_tiles.py) on world-fixed nodes
      (planet_patch.py) from the verified build, in tile processes that map one
      copy of the parent planet (adapters/shared_pickle.py), composes them into windows
      (adapters/planet_region.py, ADR-0086) whose waters are worked out on
      world-fixed cells (planet_grid.py, ADR-0112); each level is enriched from
      the one above (planet_levels.py, ADR-0088), or, at levels 1 and 2 of a stitched planet,
      read from Earth where its patches came from (planet_stitch_levels.py with the raster of
      adapters/earth_ground.py, ADR-0194); drawn river courses are traced over
      each tile and window (planet_courses.course_sequences) and held by the same
      erosion hook as the planet (ADR-0183)
   -> features: application/features.py names seas, ranges, peaks, lakes and other
      natural features beside a build (pipeline/planet_features.py,
      feature_extents.py)
```

Beside it, one tool reads the same world without feeding the planet:
**geographic context** (`application/world_context.py`, `pipeline/world_context.py`,
`world_connectivity.py`, `world_exposure.py`, `world_gateways.py`; ADR-0073 to
ADR-0075, ADR-0078) measures coverage, connected water, shore distance and exposure
on a latitude-longitude grid.

Stages take typed values and named stage seeds
([seed contract](../terrain-seeds.md)). Display detail in images is derived and never
feeds back into relief, rivers or climate. Builds go to new directories, with the
manifest last.

## History path

```text
<name>.scenario.json  +  one completed planet build
   application/scenario.py: a scenario that names the build; every key has a default
   -> application/build.py: resolve the scenario, write it into the build, then
      adapters/ground.py reads the planet's mesh, land, climate and waters
   -> pipeline/world.py makes the world once; pipeline/step.py runs one century:
      capacity, travel and people; markets and town sites; division; kingdoms;
      relations; faith; houses; risings and unions; wars, raids and plunder, dated and
      judged against the wards of their days; towns' records; then state facts and the
      last dating (ADR-0161)
   -> adapters/build_files.py: one folder per century of record rows
      (record_files.py, JSON Lines, ADR-0158) and snapshots; the manifest last
   -> views of the record, rebuilt at will: pages (application/pages.py), the search
      index (index.py), map overlays for a year (overlays.py, drawn above any map
      theme, ADR-0171), and the player version for an observer
      (application/knowledge.py, adapters/player_export.py, ADR-0166)
```

A history build never changes its planet build and feeds nothing back into relief,
climate or rivers (ADR-0157). Every chance is a hash of an identity or place, the
year, a named salt and the stage seed, so the order of a run never matters. The
[history `AGENTS.md`](../../src/map_maker/history/AGENTS.md) holds its rules and the
[living-world plan](../strategy/living-world/README.md) its order of work.

## Desktop app

`map-maker terrain gui` opens `terrain/window.py`, which hosts the World workspace
(`world_ui.py`): guided steps (Source map, Planet, Geology, Generate, Wonders,
Explore) beside one map view (`world_view.py`, `map_canvas.py`), where outlines are edited through shared vertex handles (`vertex_edit.py`, `vertex_handles_ui.py`), sea profiles are edited with a shared form (`world_sea_ui.py`) and the sea floor is previewed through `application/world_geology.py`, drawn structures (ranges, rivers and lakes) are listed, drafted, picked and drawn through shared structure parts (`world_structures_ui.py`, with `world_range_ui.py`, `world_river_ui.py` and `world_lake_ui.py`) and checked through `application/world_ranges.py` (which also gives each range's wandered crest and foot on the source map) and `application/world_rivers.py`, which checks lakes first through `application/world_lakes.py`, build reports on drawn structures are read through `application/structure_report.py`, and the Geographic
context tool. Long jobs run on background workers (`ui_jobs.py`) with
progress and cancellation (`pipeline/control.py`); maps are drawn when first shown.

## Contracts

Public schemas own serialized field names ([schema index](../../schemas/README.md)).
A build is identified by its inputs, settings, master seed, schema and algorithm
versions, mesh and runtime fingerprint (`adapters/build_identity.py`), not by the
seed alone. The fingerprint hashes the sources that can run in the build: the four
terrain layers, and `history/` as well for a history build
([ADR-0187](../adr/0187-a-build-fingerprints-only-the-sources-that-can-run-in-it.md)).
A planet build asked to can keep its ground, the state after erosion and climate, in a
private cache and start a later build from it
([ADR-0188](../adr/0188-a-planet-build-can-start-from-a-kept-ground.md)). Only current formats load; there are no compatibility loaders
([ADR-0027](../adr/0027-develop-current-behavior-without-legacy-support.md)).
Decisions are recorded as [ADRs](../adr/README.md).
