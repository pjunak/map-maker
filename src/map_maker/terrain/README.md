# Terrain tool

The terrain tool turns a drawn world (an SVG coastline, continents and optional
geology) into a reproducible whole planet: relief, climate, rivers, land cover,
regional detail and map views. Editing changes the inputs for the next build;
completed builds are read-only results.

## Run the app

```powershell
.\.venv\Scripts\map-maker.exe terrain gui
.\.venv\Scripts\map-maker.exe terrain gui --world examples/world/four-shores.world.json
```

The window holds the **World** workspace. It retains complete SVG source maps,
continental ownership and an explicit spherical geographic frame; read the
[world guide](../../../docs/terrain-worlds.md). Its guided steps run down the left
(Source map, Planet, Geology, Generate, Wonders, Explore; see
[the steps](../../../docs/terrain-worlds.md#the-steps)) beside one map view that
shows source, context and planet maps in any projection, with drill-down to regional
detail ([planet guide](../../../docs/world-planet.md)). Long jobs show progress and
**Cancel** in the status bar. The optional **Geology** step edits the
[province/default recipe](../../../docs/world-geology.md) in place, with its own
recipe saves and source/context backgrounds; the planet uses it as it stands. The
optional **Wonders** step places [wonders](../../../docs/wonders.md) by hand in their
own file and applies them to a generated planet without eroding it again. A history
build of the planet shown can be opened over the map
([history guide](../../../docs/world-history.md)).

**More tools** follow the steps. **Geographic context** generates spherical coverage,
connected water and resolution support, shared-edge openings, separate water-piece
links, shore distance and exposure, with verified saved-context inspection; see
[geographic context](../../../docs/world-context.md). **Improve coast…** above the map proposes
inlets, headlands, coves and islands from a completed build
([planet guide](../../../docs/world-planet.md#improve-a-planets-coast)).

| Action | Control |
|---|---|
| Open a world / Save / Save As | **Ctrl+O** / **Ctrl+S** / **Ctrl+Shift+S** (the Geology and Wonders steps save their own files) |
| The open step's main action | **Ctrl+Enter** |
| Undo / redo continent assignments, or the Geology or Wonders step's edits | **Ctrl+Z** / **Ctrl+Y** or **Ctrl+Shift+Z**, outside text fields |
| Fit the map | **F**, outside text fields |
| Leave region picking | **Esc** |

A **\*** in the title marks unsaved work. Opening another world and closing the
window offer Save / Discard / Cancel for the world, its geology recipe and its
wonders. While a job runs, the window stays open until the job finishes.

Every build derives named stage seeds from its master seed; see the
[seed contract](../../../docs/terrain-seeds.md). Only current file formats are
supported ([schema index](../../../schemas/README.md)).

## Code layout

| Path | Responsibility |
|---|---|
| `domain/` | Dependency-light values and invariants: world, planet and regional settings, geology, wonders, context, seeds |
| `pipeline/` | Deterministic stages and Numba kernels: sphere mesh, forcing, erosion, stitched relief, climate, ice, lakes, sea floor, regional tiles, coast step, features, context |
| `adapters/` | Files and rendering: world and planet builds, regional windows, map themes (`map_views.py`), projections (`map_projection.py`), navigation (`viewport.py`), globe models |
| `application/` | Use cases for the CLI and the app: open a world, check its drawn structures, build a planet or region (after the memory check of `build_memory.py`), improve a coast, render views, find features, inspect maps (`map_probes.py`) |
| `window.py` | The app window: the World workspace, its shortcuts and close guard |
| `world_ui.py`, `world_view.py`, `planet_ui.py`, `world_*_ui.py`, `coast_ui.py` | The World workspace, its map view, steps and editors, and the Improve coast window |
| `map_canvas.py` | Flat and globe map canvases and input handling |
| `vertex_edit.py`, `vertex_handles_ui.py` | Moving, adding and deleting the vertices of drawn outlines and lines: the geometry, and its handles on a flat map |
| `ui_components.py`, `ui_jobs.py`, `ui_style.py` | Shared widgets, background jobs and styles |

Interfaces call the application layer, which depends on the pipeline, which
depends on the domain; see the [architecture](../../../docs/architecture/README.md).
The [plan](../../../docs/strategy/README.md) owns the order of work
and the [backlog](../../../TODO.md) the open items.
