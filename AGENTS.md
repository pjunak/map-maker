# AGENTS.md — Map Maker

Map Maker turns a drawn world into a reproducible planet with climate, rivers, regional
detail and map views (`src/map_maker/terrain/`), and generates a history on that planet
(`src/map_maker/history/`). It is a local desktop and command-line application in early
development, built and used by its owner alone.

This file holds what every change needs. Two nested files add the rules of their package.
Tools do not always load them, so read the one you need when the work starts:

| When you change | Read as well |
|---|---|
| Terrain code, or its tests, schemas, examples, benchmarks or documentation | [`src/map_maker/terrain/AGENTS.md`](src/map_maker/terrain/AGENTS.md) |
| History code, its tests or its schemas | [`src/map_maker/history/AGENTS.md`](src/map_maker/history/AGENTS.md) |

## Commands

The environment is `.venv` in the repository root (Python 3.14; the [README](README.md)
says how to make it). A shell that an agent starts has not activated it, and the `python`
on its path is another installation without the project's packages. So below, `python`
stands for `.venv/Scripts/python.exe` and `map-maker` for `.venv/Scripts/map-maker.exe`.

~~~text
python -m ruff check .
python -m pyright
python tools/heavy.py -- python -m pytest -m "not slow"   # fast tier, about 5 minutes
python tools/heavy.py -- python -m pytest tests/test_NAME.py
python tools/heavy.py -- python -m pytest -k regional     # one area by file name:
                                                          # planet, regional, history, world, ui
python tools/heavy.py --timeout 75 -- python -m pytest    # full suite, 41 to 47 minutes

# Builds and the app go through the guard as well (see Heavy runs):
map-maker terrain gui                                     # desktop app
map-maker world planet | region | view                    # planet build, regional detail, views
map-maker world planet ... --maps relief --reuse-ground   # for iteration: one picture, and erosion
                                                          # only when its inputs or code changed
map-maker world refine-coast                              # the refined coast as a new SVG source map
map-maker history build SCENARIO --output DIR             # the history of a planet build
~~~

## What a change needs

- **Python or public-schema changes:** `ruff`, `pyright`, the fast tier and the test files
  that cover the changed code, slow ones included.
- **A batch** is at most four changes. The full suite runs once per batch, and always
  before a pause, a hand-over or a push.
- **Visible UI work:** the changed flow inspected in the running app. An agent without a
  screen can build `AppWindow` (`terrain/window.py`) in a script, call its workspace as
  the user would and save the frames it draws.
- **Numeric algorithms:** reproducibility, invariant or benchmark evidence, never fragile
  timing assertions.
- **Documentation-only changes:** a diff review, a link check and verification of every
  changed claim.
- **Documents that follow a change** are listed in the plan's
  [checklist](docs/strategy/README.md#keep-this-plan-current): some with each change, the
  rest once per batch.
- **Experiments** are welcome without asking first, however long: the owner has asked
  for long research. What they need is a bound: a time limit on the guard, a stated
  memory estimate and results saved as they come. Checks on 3.2M-node builds and on
  regional levels 2 and 3 run
  [once per batch](docs/strategy/README.md#follow-ups-and-large-checks).

## Heavy runs

The machine resets when every core is loaded for minutes, and stalls when its memory runs
out. One guard prevents both, and every session shares it.

- **Through the guard.** Start every build, test run, app run and sweep as
  `python tools/heavy.py [--timeout MINUTES] -- <command>`; `ruff` and `pyright` need
  none. It runs one command at a time on the whole machine, on 8 of the 16 logical
  processors and under a memory ceiling (70 % of the machine's; `--memory` GiB), and ends
  it after 30 minutes unless `--timeout` gives another figure.
- **About twice the expected time.** A run that outgrows its limit, or was given hours,
  holds the one place for everybody.
- **Wait for the end without polling.** Start a run of more than about two minutes in the
  background and end the turn where your tool wakes you at the run's end; otherwise wait
  in one blocking call. A `sleep` or `until` loop reads the whole context again at every
  look.
- **A busy machine is not worked around.** The guard waits while the owner or a run
  outside it loads the processor. Say that the run is queued; do not skip the guard or
  raise `--idle-load`. Status 75 means it gave up waiting.
- **End only your own run.** Other sessions' runs are Python too, so never end
  `python.exe` machine-wide. When you cannot end your run, give the owner the command and
  say when the guard will end it.
- **Memory.** Other programs often hold most of the machine's 31 GiB, so read what is
  available before a large run. A 3.2M-node planet build needs about 8.5 GiB (6.8 with
  `--maps relief`); a level-1 window on that planet about 4 GiB, and 1.4 GiB for each
  tile process ([figures by size](docs/world-planet.md#run-it-from-the-command-line)).
  Planet and region builds refuse to start when memory is short; `--allow-low-memory`
  overrides.
- **A script of your own** has no such check, so:
  - state its expected peak memory before the run, and keep per-item data in arrays, not
    in Python lists (a measuring script with lists of pixels took 38 GiB and froze the
    machine);
  - put the work under `if __name__ == "__main__":` when it can start processes, as
    building tiles does, or every process runs the script again;
  - write each result when it is finished, so a stopped run can go on;
  - load a planet once for several windows (`read_planet_parent`, then `region_window`
    and `export_region`): on Aethelara each `world region` call spends 20 seconds
    working out the world map;
  - keep it with its data under `artifacts/research-notes/<topic>/`, which Git ignores.
- **No edits to running code.** A build compares its source fingerprint at its start and
  finish and rejects completion when they differ, so tests fail with "changed during".
  While pytest or a build runs, also in the background, leave alone the `.py` files it
  fingerprints: the four terrain layers (`domain`, `pipeline`, `adapters`, `application`)
  for every run, `history/` as well when history tests or
  builds run, and `benchmarks/` for benchmark comparisons. The rest of the desktop app
  and `cli.py` are in no fingerprint
  ([ADR-0187](docs/adr/0187-a-build-fingerprints-only-the-sources-that-can-run-in-it.md)).

## Sessions and context

Other sessions often work in this checkout at the same time. A long context is compacted
(near 400,000 tokens with the owner's settings) or handed on to a fresh session.

- **Keep the context small.** Every call reads all of it again. Search the large
  documents instead of reading them ([Where things are](#where-things-are)), read the
  part of a file you need, and keep command output short.
- **What must last goes into a file when you learn it:** decisions and measurements into
  the change's ADR or dated report, open items into [TODO](TODO.md), and work in progress
  into a resume note under `artifacts/research-notes/`: what is done, what runs and where
  its output goes, what comes next, and the exact commands.
- **After a compaction** read the resume note and the nested `AGENTS.md` again, and look
  at `git status` and for runs still going before you continue. A summary keeps neither
  the rules nor the state of the machine reliably.
- **In the shared checkout** stage explicit files, and only your own hunks of a file that
  another session has changed too. Look at `git status` and the staged diff right before
  every commit. Never stash, reset or switch branches. Before you take the next
  algorithm identifier or ADR number, look in `git status` and `git diff` for one that
  another session has not committed yet.
- **While another session edits fingerprinted sources,** test a frozen copy:
  `git archive HEAD | tar -x -C <scratch>/repo`, copy your changed and new files over it,
  and run `ruff`, `pyright` and your tests there with the checkout's `.venv`. Outside
  pytest the copy also needs `PYTHONPATH=<scratch>/repo/src`, written as a `C:/...`
  path, and `pyright` needs `--pythonpath <checkout>/.venv/Scripts/python.exe`. That
  tests what you commit.

## Working with several agents

The one place for heavy runs sets the pace, so more workers add waiting, not speed.

- **One worker with heavy runs at a time.** A second worker gets only work that needs no
  guarded run longer than a test file. Fixes and tuning that need large builds are done
  directly by one session.
- **One fresh worker per package,** started from a written brief that names the files,
  the gate, and the time and memory its runs should take. It ends when it hands back.
- **A worker ends at about 300,000 tokens of context, whatever its model.** It finishes
  the step in hand, writes the resume note and hands back, and a fresh worker continues
  from the note. A longer context costs more on every later call and is compacted soon
  after.
- **Workers change the files of their package.** The documents every package touches
  belong to the orchestrator: `TODO.md`, the plan, the status page, the decision pages,
  the indexes and the `AGENTS.md` files. A worker's report gives its commit hashes, the
  gate's results in numbers, the lines those documents need, and whatever in the brief
  was unclear or wrong.
- **The full suite is the orchestrator's,** once per batch, on the tree that holds the
  packages it verifies. Workers run the fast tier and the files of their package.

## Where things are

Everything that is kept is sorted by the same areas: authoring, relief, sea and coast,
climate and water, regional maps, maps and app, living world, engineering.

Short enough to read whole:

- [Status](docs/status.md): what works now. [Plan](docs/strategy/README.md): what is open,
  the order of work, the rule for follow-ups and large checks, and the documents to update.
- [Living-world plan](docs/strategy/living-world/README.md) and its
  [board](docs/strategy/living-world/work/README.md#board): generated history, persons,
  notes and play.
- [Decisions](docs/decisions/README.md): one page per area with what was chosen, what
  failed and why, and what is accepted for now. Read the page of your area before an
  investigation.
- [Documentation index](docs/README.md), [architecture](docs/architecture/README.md),
  [schema index](schemas/README.md) and [tests guide](tests/README.md).

To search, not to read whole:

- [TODO](TODO.md), the backlog by area; [planet guide](docs/world-planet.md) and
  [history guide](docs/world-history.md): commands, outputs and limits.
- [Research](docs/research/README.md), the dated reports by area;
  [ADRs](docs/adr/README.md), by area, with the numbers that were superseded.
- What left the tree stays in Git. The reports and ADRs of the local generator retired
  in November 2026 are at `fb2f2b5`: `git show fb2f2b5:docs/adr/<name>`.
- `artifacts/` is outside Git: worlds, builds and the scripts of past experiments. Its
  `README.md` says what is there.

The product path is ADR-0085 (planet relief on a sphere mesh), ADR-0086 (regional tiles)
and ADR-0087 (map themes and projections). Code:

- `src/map_maker/terrain/`: the layers `domain/`, `pipeline/`, `adapters/` and
  `application/`; the desktop app in `window.py`, `*_ui.py` and `ui_*.py`; the map theme
  registry in `adapters/map_views.py`.
- `src/map_maker/history/`: the same four layers.
- `src/map_maker/cli.py`: every command. `tools/heavy.py`: the guard. `benchmarks/`:
  scoring and reference harnesses.

## Invariants

- **Local-first.** Every tool works without a hosted service. A future web app may
  reuse the application interfaces, but must not become the only way to use a tool.
- **Layers.** In both packages the command line and the desktop app call the application
  layer, which depends on the pipeline, which depends on the domain. Adapters own files,
  GIS, rendering and external processes. Domain code imports no adapter or UI framework.
  Numba kernels belong to the pipeline (ADR-0085). Stages take typed values, not loose
  dictionaries or global settings. History may import terrain; terrain never imports
  history. Add no plugin system, task queue, database or web framework without a
  concrete need.
- **Authored inputs are authoritative.** Outputs never overwrite an input project. A
  build goes to a new directory and writes its manifest last, so a failed run never
  looks complete. The editor changes inputs only; completed builds are read-only.
- **Reproducibility** follows the [build schemas](schemas/README.md). Stage seeds are
  derived from stable stage identifiers ([seeds](docs/terrain-seeds.md)), so reordering
  stages does not perturb other random streams. Bump the owning algorithm identifier in
  the commit that changes outputs; the nested files say which one.
- **Scientific integrity.** Use explicit units, and metric projections for distances.
  Distinguish constraints, hypotheses and derived layers. Call generated terrain and
  history plausible, not real.
- **Zoom generates, it does not edit.** A finer map is generated from the level above
  it and leaves that level unchanged; the same request gives the same map again
  (ADR-0048, ADR-0086).
- **Early development.** No compatibility modes, old-format loaders or migrations.
  Remove obsolete code, settings, schemas, examples and tests when replacing behaviour,
  and update the examples and the guide of the changed behaviour in the same commit.
- **Dependencies.** Prefer mature libraries. Add a dependency only for an immediate
  use. Record version, license and distribution impact before adding a restrictive,
  copyleft or source-available one.
- **Decisions.** Record architectural decisions as ADRs under `docs/adr/`. An accepted
  ADR is not rewritten: a changed decision is a new ADR, a refinement within a decision
  is a dated section added to it. An ADR that is wholly superseded leaves the tree; its
  number stays in the [index](docs/adr/README.md).

## Delivery and Git

- **Delivery.** This is a local application: CI runs `ruff`, `pyright` and the fast
  tier and keeps the test report, and nothing is deployed. The full suite runs only here.
- **Committing.** Commit validated, logical changes locally. Never push, publish or
  deploy without the owner's word for that action.
- **Never commit** generated builds (`artifacts/`), private maps, credentials or local
  tool state. Preserve unrelated work in the tree.
