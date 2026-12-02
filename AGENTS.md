# AGENTS.md — Map Maker

Read this file before changing anything in this repository.
[`src/map_maker/terrain/AGENTS.md`](src/map_maker/terrain/AGENTS.md) adds the terrain
rules. It also governs terrain tests, schemas, examples, benchmarks and
documentation outside its own directory, so read it for any terrain change.

## Commands

Use the active Python 3.14 environment from the repository root. Install the
development extras as described in [README](README.md) when they are missing or
stale.

~~~text
python -m pytest                  # full suite, about 13 minutes
python -m pytest -m "not slow"    # fast tier, about 3 minutes: all but the slow files
python -m pytest -k regional      # one area by file name: planet, regional, history, world, ui
python -m ruff check .
python -m pyright
map-maker terrain gui         # desktop app
map-maker world planet | region | view   # planet build, regional detail, projected views
map-maker world planet ... --maps relief --reuse-ground   # for iteration: one picture, and
                                         # erosion only when inputs or the ground's code changed
map-maker world refine-coast             # the refined coast as a new SVG source map
~~~

- **Python or public-schema changes** need `ruff`, `pyright`, the fast tier and the test
  files that cover the changed code, slow ones included. The full suite runs once per
  batch of at most four changes, and always before a pause, a hand-over or a push.
- **Visible UI work** needs the changed flow inspected in the running app.
- **Numeric algorithms** need reproducibility, invariant or benchmark evidence, never
  fragile timing assertions.
- **Documentation-only changes** need a diff review, a link check and verification
  of every changed claim.
- **Long experiments:** ask before ones expected to take more than about two
  minutes, unless the user has authorized long experiments. The test tiers above are
  the documented gate.
- **One heavy run at a time:** the development machine resets when every core is
  loaded for minutes. Start every build, test run, app run and sweep through
  `python tools/heavy.py -- <command>`: it waits until no other heavy run is going,
  keeps the command on half the processor and ends it after `--timeout` minutes (30
  unless you give another figure). Give a run about twice the time you expect it to
  take: a run that outgrows its limit holds the one place for everybody. The guard
  also caps the command's memory at 70 % of the machine's (`--memory` GiB), so a runaway
  run fails instead of stalling the machine.
  `ruff` and `pyright` need no guard. A 3.2M-node planet build needs about 8.5 GiB with
  every map and 6.5 GiB with `--maps relief`; when other programs hold most of the
  memory it stalls paging. A level-1 window on that planet needs about 4 GiB, and each
  tile process 1.4 GiB while it works. Planet and region
  builds check free memory before they start and refuse when it is short;
  `--allow-low-memory` overrides (see the [planet guide](docs/world-planet.md)). A
  window left to choose its tile processes takes as many as fit. A script that builds
  several windows of one planet loads it once (`read_planet_parent`, then
  `region_window` and `export_region`): on Aethelara each `world region` spends 20
  seconds working out the world map.
- **No edits to running code:** while pytest or a build runs, also in the background,
  do not change the `.py` files it fingerprints: the four terrain layers (`domain`,
  `pipeline`, `adapters`, `application`) for every run, `history/` as well when
  history tests or builds run, and `benchmarks/` for benchmark comparisons. A build
  compares the fingerprint at its start and finish and rejects completion when it
  differs, so tests fail with "changed during". The desktop app's modules and
  `cli.py` are in no fingerprint
  ([ADR-0187](docs/adr/0187-a-build-fingerprints-only-the-sources-that-can-run-in-it.md)).

## Working with several agents

The one place for heavy runs sets the pace, so more workers add waiting, not speed.

- **One worker with heavy runs at a time.** A second worker gets only work that needs
  no guarded run longer than a test file.
- **Wait for the notice.** A worker starts a long run in the background and ends its
  turn; the run's end wakes it. It never waits in a `sleep` or `until` loop.
- **One worker per package,** started fresh from a written brief and ended when it
  hands back. State is carried in a resume note, not in a long-lived worker.
- **Fixes and tuning that need large builds** are done directly by one session.
- **The full suite is the orchestrator's,** once per batch. Workers run the fast tier
  and the files of their package.

## Where things are

- [Documentation index](docs/README.md).
- [Planet guide](docs/world-planet.md): `world planet`, `region` and `view`,
  outputs and limits.
- [Living plan](docs/strategy/README.md): execution order and the same-commit
  update checklist.
- [Living-world plan](docs/strategy/living-world/README.md): generated history,
  persons, notes and play; pick work from its board. History code lives in
  `src/map_maker/history/`, whose [`AGENTS.md`](src/map_maker/history/AGENTS.md)
  adds its rules.
- [Decision catalog](docs/research/decision-catalog.md).
- [Schema index](schemas/README.md).
- [ADRs](docs/adr/README.md). Current product path:
  - ADR-0085: planet relief on a sphere mesh;
  - ADR-0086: regional tiles;
  - ADR-0087: map themes and projections.
- Code lives in `src/map_maker/terrain/`:
  - `domain/`, `pipeline/`, `adapters/` and `application/`;
  - the desktop UI in `window.py` and `*_ui.py`;
  - the map theme registry in `adapters/map_views.py`.

## Invariants

- **Local-first.** Every tool works without a hosted service. A future web app may
  reuse the application interfaces, but must not become the only way to use a tool.
- **Dependency direction.** Interfaces depend on the application layer, which
  depends on the pipeline, which depends on the domain. Adapters own files, GIS,
  rendering and external processes. Numba kernels belong to the pipeline
  (ADR-0085). Add no plugin system, task queue, database or web framework without a
  concrete need.
- **Authored inputs are authoritative.**
  - Outputs never overwrite an input project.
  - Builds go to new directories, and the manifest is written last.
  - A failed run never looks complete.
  - The editor changes inputs only; completed maps are read-only references.
- **Reproducibility** follows the [build schemas](schemas/README.md):
  - stage seeds are derived from stable stage identifiers, so reordering stages
    does not perturb other random streams;
  - bump the owning algorithm identifier whenever outputs change.
- **Scientific integrity.**
  - Use explicit units, and metric projections for distances.
  - Distinguish constraints, hypotheses and derived layers.
  - Call generated terrain plausible, not real.
- **Zoom.** Zoom-driven enrichment (ADR-0048) is planned generation, not DEM editing.
- **Early development.**
  - No compatibility modes, old-format loaders or migrations.
  - Remove obsolete code, settings, schemas, examples and tests when replacing
    behaviour.
  - Update examples and the guides of changed behaviour in the same commit; the
    plan's [checklist](docs/strategy/README.md#keep-this-plan-current) says which
    documents wait for the batch.
- **Dependencies.** Prefer mature libraries. Add a dependency only for an immediate
  use. Record version, license and distribution impact before adding a restrictive,
  copyleft or source-available one.
- **Decisions.** Record architectural decisions as ADRs under `docs/adr/`, and
  supersede them rather than rewriting them.

## Delivery and Git

- **Delivery.** This is a local application: CI validates and keeps test reports,
  and nothing is deployed.
- **Committing.** Commit validated, logical changes locally. Never push, publish
  or deploy without explicit authorization.
- **Never commit** generated builds (`artifacts/`), private maps, credentials or
  local tool state. Preserve unrelated work in the tree.
