# AGENTS.md — Terrain

Rules for `src/map_maker/terrain/` and for the terrain tests, schemas (`/schemas/world/`),
examples, benchmarks and documentation. The root [`AGENTS.md`](../../../AGENTS.md) comes
first: commands, checks, heavy runs and the invariants shared with history.

## Product contract

- The tool turns authored geography into deterministic elevation and map products. It
  never invents or silently changes canonical geography; adopting an alternative is the
  user's decision.
- **Authoritative surface.** A planet build's node elevations on the sphere mesh, linear
  across each triangle (ADR-0085). Rasters, contours, hillshade, map themes, rivers and
  regional windows are derived from it, and each names its source build.
- **Build identity.** Authored inputs, settings, master seed, schema and algorithm
  versions, the mesh and the runtime together identify a build. The seed alone does not.

## Source layout

- **`domain/`** holds dependency-light types, settings, invariants and units.
- **`pipeline/`** holds named deterministic stages and Numba kernels.
- **`adapters/`** holds files, GIS, rendering and map themes: the theme registry in
  `map_views.py`, projections in `map_projection.py`, theme renderers in `map_*.py`.
- **`application/`** holds the use cases of the command line and the app: planet builds,
  regional windows, views and the editing of world inputs.
- **`window.py`, `*_ui.py`, `ui_*.py`, `world_view.py`, `map_canvas.py`, `map_probes.py`
  and `vertex_edit.py`** hold the Tkinter interface. It calls the application layer and
  never pipeline internals.
- **Public schemas** under `/schemas/world/` own serialized field names.

Two known exceptions wait for the plan's
[tidy step](../../../docs/strategy/README.md#next) and are not patterns to copy: map
probes reach below the application layer, and three renderers take `MapViewport` from
`viewport.py`.

## Identity, versions and caches

- **The source fingerprint** of a build covers the four layers and `viewport.py`
  (`TERRAIN_SOURCES` in `adapters/build_identity.py`, ADR-0187). A layer that imports a
  module from outside them fails `tests/test_build_identity.py`.
- **Bump the identifier that owns the output you changed,** in the same commit:

  | Changed output | Identifier |
  |---|---|
  | Planet relief | `PLANET_RELIEF_ALGORITHM` in `domain/planet.py` |
  | Climate | `PLANET_CLIMATE_ALGORITHM` in `domain/planet.py` |
  | Regional tiles and windows | `REGIONAL_ALGORITHM` in `domain/planet.py` |
  | Geographic context | `WORLD_CONTEXT_ALGORITHM` in `domain/world_context.py`, `CONNECTIVITY_ALGORITHM` in `pipeline/world_connectivity.py` |
  | Planet features | `ALGORITHM` in `domain/features.py` |
  | A file format | its `*_VERSION` in the adapter that writes it, with its schema |

- **Regional tiles are cached** by parent build, `REGIONAL_ALGORITHM`, level and
  settings, not by source (`TileStore`). A change in what a tile holds without a new
  identifier is served from the old tiles.
- **A kept ground** (`--reuse-ground`) is reused while the inputs, the settings and the
  modules in `GROUND_SOURCES` (`pipeline/planet_ground.py`) are unchanged (ADR-0188). Add
  a module to that list only when the ground needs it.

## Stage rules

- Every stochastic stage has a stable identifier and derives its own seed from it
  ([seeds](../../../docs/terrain-seeds.md)).
- Make units, nodata, boundary conditions and projection explicit.
- Never mutate a stage's inputs.

## Planning and testing

- **Planning.** Pick work from the [plan](../../../docs/strategy/README.md). Its
  [follow-up rule](../../../docs/strategy/README.md#follow-ups-and-large-checks) says
  which defects are fixed now and which get one line in
  [accepted for now](../../../docs/strategy/accepted-for-now.md).
- **Earlier work.** Before an investigation, search the
  [decision catalog](../../../docs/research/decision-catalog.md), the
  [method register](../../../docs/research/terrain-method-decisions.md) and the
  [research index](../../../docs/research/README.md); the root file says how.
- **Documents.** Update them as the plan's
  [checklist](../../../docs/strategy/README.md#keep-this-plan-current) says: some with
  each change, the rest once per batch.
- **Hard constraints.** Test them numerically, not only through images: finite values,
  land/sea masks, units, deterministic hashes, drainage where promised, and
  shared-coordinate agreement.
- **Fixtures.** Use small synthetic fixtures with known intent. Private world maps are
  not test data.
