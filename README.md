# Map Maker

Map Maker is a local-first set of worldbuilding and tabletop tools. Its terrain
tool turns a world you have drawn (an SVG coastline plus optional geology) into
deterministic, plausible relief, climate and maps. It runs in Python on your
computer; any future web interface would call the same engine.

Everything here is experimental early-development software. Old saves and
obsolete features are not supported.

## What it does

- **Whole-planet maps:** `map-maker world planet`. Your coastline is kept, except that
  polar coasts are smoothed in true distance and a pole your land touches is covered.
  The planet's relief comes from plate-driven uplift and river erosion on a sphere
  mesh. That includes mountain belts, rifts, volcanoes, an ocean floor with
  ridges and trenches, lakes and rivers. A provisional climate adds winds,
  rainfall, land cover and Köppen zones. Opt-in extras add volcanic islands and
  fantastical *wonders*. See the [planet guide](docs/world-planet.md).
- **Map views:** `map-maker world view` and the app's World map view. Any map theme
  (natural atlas, relief, topographic, parchment, climate, plates, sea-floor age,
  drainage basins, geology) can be shown as a flat world, a globe you turn and zoom,
  or a polar view, and saved as a 3D globe model (`.glb`) for other 3D tools or as
  a spinning globe (animated WebP) for web pages and chats.
- **Regional detail:** `map-maker world region` and **Zoom to region / province / local** in
  the app.
  About 5 km detail for part of the planet, from cached tiles that agree
  wherever they overlap.
- **World authoring:** World workspace in the app. Numbered steps take an SVG world
  from import and continents through planet size, optional geology and generation
  to exploring the planet; a further tool generates geographic context
  ([world guide](docs/terrain-worlds.md)).
  [Improve coast](docs/world-planet.md#improve-a-planets-coast) or `map-maker world coast`
  previews inlets and islands from a completed planet and saves a separate SVG.
  `map-maker world refine-coast` exports the
  coast as zoomed maps draw it as a new SVG source map.
- **Generated history:** `map-maker history build` and the app's history overlays.
  Peoples, kingdoms, towns and persons over centuries on a planet build, read as
  pages, searched, drawn on the map and exported in a player version
  ([living-world plan](docs/strategy/living-world/README.md)).

## Quick start

You need CPython 3.14 with Tk (included in the official Windows installer) and
Git.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\map-maker.exe terrain gui --world examples/world/four-shores.world.json
```

The same planet from the command line:

```powershell
map-maker world planet examples/world/four-shores.world.json --output artifacts/four-shores
map-maker world view artifacts/four-shores --theme atlas --projection globe --lat 20 --output globe.png
map-maker world region artifacts/four-shores --lon 10 --lat 5 --radius-km 400 --output artifacts/region
```

Run the checks with `python -m pytest`, `python -m ruff check .` and
`python -m pyright`. CI runs them on Windows with Python 3.14, with only the fast tests
(`-m "not slow"`).

A Git worktree can reuse the main checkout's `.venv`, whose editable install
points at the main checkout's `src`. The test suite puts its own checkout's `src`
first, including for the subprocesses it starts. Pyright needs the interpreter
named explicitly, for example `python -m pyright --pythonpath <main>\.venv\Scripts\python.exe`.
Outside pytest, `map-maker` and `python -m benchmarks.*` still import the main
checkout's package unless `PYTHONPATH` names the worktree's `src`.

## Documentation

- [Documentation index](docs/README.md): guides, architecture, decisions and
  research.
- [Current status](docs/research/status.md) and the
  [implementation plan](docs/strategy/README.md).
- [Terrain tool guide](src/map_maker/terrain/README.md): the desktop app and the
  terrain code.
- [Schemas](schemas/README.md), [ADRs](docs/adr/README.md),
  [backlog](TODO.md) and [dependencies and licenses](docs/DEPENDENCIES.md).

## Repository layout

| Path | Responsibility |
|---|---|
| `src/map_maker/terrain/` | Domain, pipeline, adapters, application layer and desktop UI |
| `src/map_maker/history/` | Generated history of a world on a planet build: rules, record, pages, overlays and the player export |
| `schemas/` | Versioned public input and manifest schemas |
| `examples/` | Small public example projects |
| `tests/` | Unit, contract, integration and deterministic regression tests |
| `benchmarks/` | Development-only experiments, synthetic worlds and probes |
| `tools/` | Development helpers: the guard that runs one heavy command at a time |
| `docs/` | Guides, architecture, ADRs, strategy and dated research |

## Design principles

- Local use is complete use; hosting would be an additional interface.
- Authored geography is never silently changed. You edit inputs and regenerate;
  completed maps are read-only references.
- Numeric terrain is authoritative. Images and map themes are derived from it.
- Reproduction needs matching inputs, algorithm versions, runtime and named stage
  seeds, not the seed alone.
- Zoomed detail must agree with its parent and its neighbours
  ([ADR-0048](docs/adr/0048-keep-zoom-driven-detail-generation.md)).
- The scientific language stays honest about what the model does and does not
  show.

## Licensing

No distribution license is declared yet; one must be chosen before a public
release. Dependency licenses are recorded in the
[dependency register](docs/DEPENDENCIES.md).
