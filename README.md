# Map Maker

Map Maker is a local-first set of worldbuilding and tabletop tools. It turns a world you have
drawn (an SVG coastline plus optional geology) into plausible, reproducible relief, climate and
maps, and can generate a history on that planet. It runs in Python on your computer.

Everything here is experimental early-development software. Old saves and
obsolete features are not supported.

## What it does

- **World authoring.** The app's numbered steps lead from an SVG through continents, planet size,
  optional geology and generation to exploring the planet. Mountain ranges, rivers, lakes and seas
  can be drawn by hand ([world guide](docs/terrain-worlds.md),
  [geology guide](docs/world-geology.md)).
- **Whole planets** (`map-maker world planet`). Your coastline is kept, except that polar coasts
  are smoothed and a pole your land touches is covered. Relief comes from uplift and river erosion,
  or keeps only its broad heights and takes its shapes from patches of Earth's land. Ocean floor,
  climate, ice, lakes, rivers and land cover follow ([planet guide](docs/world-planet.md)).
  Fantastical [wonders](docs/wonders.md) are optional.
- **Map views** (`map-maker world view`, `globe`, `spin`). Thirteen themes as a flat world, a globe
  you turn and zoom or a polar view, also saved as 3D globe models and animated globes.
- **Regional detail** (`map-maker world region`). Maps with 5 km, 1 km and 200 m detail from cached
  tiles; overlapping maps show the same ground.
- **Coast tools.** [Improve coast](docs/world-planet.md#improve-a-planets-coast)
  (`map-maker world coast`) proposes inlets, headlands and islands for a smooth drawn coast;
  `map-maker world refine-coast` exports the coast that zoomed maps draw. Both write a new SVG.
- **Generated history** (`map-maker history`). Peoples, kingdoms, towns and persons over centuries,
  read as pages, searched and drawn on the map. Campaigns keep the day of play, a forecast and a
  journal, and the players get a version with only what they know
  ([history guide](docs/world-history.md)).

What works how well is in the [current status](docs/status.md).

## Quick start

You need CPython 3.14 with Tk (included in the official Windows installer) and
Git.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\map-maker.exe terrain gui --world examples/world/four-shores.world.json
```

The same planet from the command line (`map-maker --help` lists every command):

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
- [Current status](docs/status.md) and the
  [plan](docs/strategy/README.md).
- [Terrain tool guide](src/map_maker/terrain/README.md): the desktop app and the
  terrain code.
- [Schemas](schemas/README.md), [ADRs](docs/adr/README.md),
  [backlog](TODO.md) and [dependencies and licenses](docs/DEPENDENCIES.md).

## Repository layout

| Path | Responsibility |
|---|---|
| `src/map_maker/terrain/` | Domain, pipeline, adapters, application layer and desktop UI |
| `src/map_maker/history/` | Generated history on a planet build: rules, record, pages, overlays, campaigns and the players' version |
| `schemas/` | Versioned public input and manifest schemas |
| `examples/` | Small public example projects |
| `tests/` | Unit, contract, integration and deterministic regression tests |
| `benchmarks/` | Development-only measurements: the planet scorecard, synthetic worlds and reference harnesses |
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
