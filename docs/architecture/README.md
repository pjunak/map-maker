# Architecture overview

Map Maker is a local Python application with a desktop app and a command line. It has two paths.
The **planet path** (`src/map_maker/terrain/`) turns a drawn world into a planet and its maps. The
**history path** (`src/map_maker/history/`) generates a history on a finished planet build and
plays campaigns on it. A hosted service could wrap the same operations; none is planned.

## Layers

Both packages have the same four layers:

```text
interfaces: cli.py (map-maker terrain | world | history), terrain/window.py + *_ui.py
   -> application/   use cases: open a world, build a planet or region, render views,
                     build, page, search and export a history, run a campaign
   -> pipeline/      named deterministic stages and Numba kernels
   -> domain/        dependency-light values, settings and invariants
adapters/            files, GIS, rendering and map themes; called by application
```

- Interfaces call the application layer, which depends on the pipeline, which depends on the
  domain. Pipeline and domain import no adapter, and domain code no UI framework. What a stage needs
  from a file, such as the library of Earth's patches, is handed to it.
- History may import terrain; terrain never imports history, and a test checks it. The app reaches
  history only through an `OverlayOpener` that the command line hands it
  (`history/application/overlays.py`).
- There is no plugin system, task queue, database or web framework.

## Planet path

The modules below are in `src/map_maker/terrain/`. Each step gives its result to the next.

1. **Source** (`application/world.py`, `adapters/world_svg.py`, `world_project.py`). The
   `.world.json` holds the SVG, the continents and the frame (ADR-0070 to ADR-0072). A geology
   recipe (`world_geology.py`) and a wonder document (`world_wonders.py`) belong to one world.
2. **Checks** (`application/planet.py`, `build_memory.py`). The inputs, the drawn structures and the
   free memory are checked before heavy work.
3. **Ground** (`pipeline/planet_ground.py`), which a build can keep for the next one (ADR-0188,
   `adapters/planet_ground.py`):
   - the sphere mesh (`planet_mesh.py`), plates (`planet_tectonics.py`), uplift and rock
     (`planet_forcing.py`, `planet_highlands.py`);
   - drawn ranges, rivers and lakes (`planet_ranges.py`, `planet_courses.py`,
     `planet_drawn_lakes.py`);
   - erosion (`planet_evolution.py`, kernels in `planet_kernels.py`) coupled with climate
     (`planet_climate.py`, `planet_circulation.py`, `planet_orographic.py`);
   - optionally Earth's patches over the broad heights (`planet_stitch.py`, read by
     `adapters/relief_library.py`);
   - the ordinary volcanoes (`planet_volcanism.py`).
4. **Base planet** (`pipeline/planet.py`). Ice (`planet_ice.py`), lakes (`planet_lakes.py`) and
   the sea floor: `planet_sea_floor.py` composes margins, features, the texture in the plates'
   frame, basins, arcs, fragments and tracks (`planet_sea_*.py`) and the recipe's areas
   (`planet_sea_areas.py`).
5. **Wonders** are a pass on the base planet and work out ice, lakes, rivers and sea floor again
   (`planet_wonders.py`, `planet_scarps.py`, `planet_eruptions.py`, `planet_aging.py`; ADR-0097).
6. **Build** (`adapters/planet_build.py`). The result's heights on the mesh are authoritative
   (ADR-0085). The folder holds `planet.npz`, a GeoTIFF, rivers, lakes, volcanoes and images, and
   the manifest last.

What reads a finished build:

- **Map views.** `adapters/map_views.py` registers the themes and `planet_maps.py` draws them on the
  world frame. `map_projection.py` shows any theme flat, as a globe or from a pole (ADR-0087) with
  the kernels of `pipeline/sphere_views.py`. `globe_model.py` and `globe_spin.py` write models and
  spins.
- **Regional maps** (`application/planet_region.py`, ADR-0086). Fixed blended tiles on
  world-fixed nodes (`pipeline/planet_regional.py`, `planet_tiles.py`, `planet_patch.py`) are
  built in processes that share one copy of the planet (`adapters/shared_pickle.py`). Each level
  is enriched from the one above (`planet_levels.py`, ADR-0088), or read from Earth on levels 1
  and 2 of a stitched planet (`planet_stitch_levels.py`, `adapters/earth_ground.py`, ADR-0194).
  `adapters/planet_region.py` composes windows, whose waters are worked out on world-fixed cells
  (`planet_grid.py`, `planet_waters.py`, ADR-0112). Drawn rivers are held by the same erosion
  hook as on the planet.
- **Coast step** (`application/coast.py`, ADR-0192). Proposes inlets (`pipeline/coast_step.py`),
  headlands and coves (`coast_spurs.py`) and islands (`coast_islands.py`), and the inlets' rivers
  for the next build (`coast_rivers.py`). `adapters/coast_step.py` writes the new SVG, world and
  geology.
- **Natural features** (`application/features.py`, `pipeline/planet_features.py`,
  `feature_extents.py`).

**Geographic context** (`application/world_context.py`, `pipeline/world_context.py`,
`world_connectivity.py`, `world_exposure.py`, `world_gateways.py`; ADR-0073 to ADR-0075, ADR-0078)
reads the same world and feeds nothing into the planet.

Stages take typed values and named seeds ([seed contract](../terrain-seeds.md)). Display detail in
images never feeds back into relief, rivers or climate.

## History path

The modules below are in `src/map_maker/history/`.

```text
<name>.scenario.json  +  one completed planet build
   application/scenario.py: a scenario that names the build; every key has a default
   -> application/build.py: resolves the scenario and writes it into the build;
      adapters/ground.py reads the planet's mesh, land, climate and waters
   -> pipeline/world.py makes the world once; pipeline/step.py runs one century (ADR-0161)
   -> adapters/build_files.py: one folder per century with record rows
      (record_files.py, JSON Lines, ADR-0158) and a snapshot; the manifest last
```

What reads a finished history, and can be made again at will:

- **Pages, search and comparison:** `application/pages.py`, `find.py`, `diff.py` and
  `adapters/index.py`.
- **Map overlays for a year:** `application/overlays.py`, drawn above any map theme (ADR-0171).
- **The players' version:** `application/knowledge.py`, `adapters/player_export.py` (ADR-0166).
- **A campaign:** `application/campaign.py` (the day, the place, the forecast), `cards.py` (local
  events) and `journal.py` (what was told). It has a folder of its own and never changes the build.

A history never changes its planet build (ADR-0157). Every chance is a hash of an identity or place,
the year, a named salt and the stage seed, so the order of work never matters. Its rules are in the
[history `AGENTS.md`](../../src/map_maker/history/AGENTS.md), its plan in the
[living-world plan](../strategy/living-world/README.md).

## Desktop app

`map-maker terrain gui` opens `terrain/window.py` with the World workspace:

| Modules | Part |
|---|---|
| `world_ui.py` | The steps Source map, Planet, Geology, Generate, Wonders and Explore, and Geographic context |
| `world_view.py`, `map_canvas.py` | The one map view: flat, globe and polar, regional zoom, history layers |
| `planet_ui.py` | The Generate and Explore steps |
| `world_geology_ui.py`, `world_landform_ui.py`, `world_sea_ui.py` | The geology editor and its forms |
| `world_structures_ui.py`, `world_range_ui.py`, `world_river_ui.py`, `world_lake_ui.py` | Drawn structures |
| `vertex_edit.py`, `vertex_handles_ui.py` | Moving, adding and deleting points |
| `world_wonders_ui.py`, `coast_ui.py` | Wonders; the Improve coast window |
| `ui_jobs.py`, `ui_components.py`, `ui_style.py` | Background jobs, shared widgets, styles |

Checks in the editor are those of a build (`application/world_ranges.py`, `world_rivers.py`,
`world_lakes.py`), and `structure_report.py` words the report. Long jobs run on background
workers with progress and cancellation (`pipeline/control.py`). Maps are drawn when first shown.

## Contracts

- **Formats.** Public [schemas](../../schemas/README.md) own field names. Only current formats load
  ([ADR-0027](../adr/0027-develop-current-behavior-without-legacy-support.md)).
- **Builds** go to new folders and write their manifest last.
- **Identity.** A build is identified by its inputs, settings, seed, schema and algorithm versions,
  mesh and runtime (`adapters/build_identity.py`), not by the seed alone. The fingerprint hashes the
  sources that can run in it: the four terrain layers, and `history/` for a history
  ([ADR-0187](../adr/0187-a-build-fingerprints-only-the-sources-that-can-run-in-it.md)).
- **Decisions** are [ADRs](../adr/README.md), grouped by area in the
  [decision pages](../decisions/README.md).
