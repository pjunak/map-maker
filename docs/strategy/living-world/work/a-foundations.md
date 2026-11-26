# Track A: foundations

The types and files everything else stands on. No rule of history is built here.
[Board](README.md#board) · [data model](../data-model.md) · [scenario](../scenario.md)

## LW-A0: Package skeleton

- **After:** nothing.
- **Read:** root `AGENTS.md`; `src/map_maker/terrain/AGENTS.md`;
  [ADR-0157](../../../adr/0157-a-generated-history-is-a-scenario-build-beside-the-planet.md);
  how `src/map_maker/cli.py` adds the `world` tool.
- **Build:**
  - `src/map_maker/history/` with `__init__.py` and the packages `domain`, `pipeline`,
    `adapters`, `application`, each with a one-paragraph `README.md` like terrain's.
  - `src/map_maker/history/AGENTS.md`: the layer rules of terrain's file, plus: history
    may import `map_maker.terrain`, terrain never imports history; chance is drawn by
    hash only; the record's rows are written by the rule that causes them.
  - The tool `map-maker history` in `cli.py` with no command yet beyond `--help`.
  - The code's place added to the plan's line in the root `AGENTS.md` under "Where
    things are", and a paragraph in `docs/architecture/README.md`.
- **Gate:** a test that `map_maker.terrain` imports nothing from `map_maker.history`
  (walk the modules' imports); `map-maker history --help` exits 0.
- **Leave out:** every type and command.

## LW-A1: Identities, dates, rows and chance

- **After:** LW-A0.
- **Read:** [data model](../data-model.md) up to "Text and links";
  `pipeline/planet_grid.py` (`face_angles`, `hashed_uniform`); `domain/seeds.py`.
- **Build:**
  - `history/domain/ids.py`: `Identity` (kind, key), generated keys (hash of kind,
    year, cell, counter; 12 characters of base32), authored keys with the check that
    they cannot collide, the cell of a longitude and latitude at level 12.
  - `history/domain/dates.py`: `StandardDate` (year, day, precision), `Duration`,
    ordering, and conversion to and from a local calendar given as data.
  - `history/domain/record.py`: frozen dataclasses `Entity`, `Event`, `Fact`,
    `Effect`, `Place`, with the fields of the data model; the lists of kinds,
    predicates and levers as enumerations that later packages extend.
  - `history/domain/chance.py`: `uniform(key, year, salt, seed)`, `normal`, `gumbel`,
    all hashes; a registry of salt names so that no two rules share one.
  - `history/adapters/record_files.py`: write and read JSON Lines for the three rows,
    sorted so that the same rows give the same bytes.
  - `schemas/history/record-v1.schema.json` and its line in `schemas/README.md`.
- **Gate:** round trip of every row type; identical bytes for shuffled input; the
  same identity from the same origin and a different one from a neighbour cell; a date
  survives a round trip through a local calendar; the draws repeat and are uniform to
  a stated tolerance on a million keys.
- **Leave out:** names, text templates, the scenario, any array.

## LW-A2: Scenario document

- **After:** LW-A1.
- **Read:** [scenario](../scenario.md);
  [ADR-0159](../../../adr/0159-one-scenario-document-with-overrides-and-authored-events.md);
  how `adapters/world_wonders.py` loads an authored document with bounds.
- **Build:**
  - `history/domain/scenario.py`: typed values for every top-level key. Keys whose
    package is not built yet are carried as validated but unused data.
  - `history/domain/settings.py`: the rule settings as typed groups with the
    defaults of [rules](../rules.md#settings). No rule reads the environment.
  - `history/domain/overrides.py`: an override, its scope and period, and
    `resolve(setting, place, kingdom, people, year)` with the order of precedence.
  - `history/domain/selectors.py`: the selector values. Resolving one needs a
    snapshot and is a function that takes the snapshot's kingdom arrays.
  - `history/adapters/scenario_files.py`: bounded JSON loading, messages that name
    the entry at fault, and the writer of the resolved scenario.
  - `map-maker history new WORLD` writes a scenario that only names the planet build.
  - `schemas/history/scenario-v1.schema.json`.
- **Gate:** a scenario with nothing but the planet resolves to a full document; that
  document loads and resolves to itself; every kind of error stops with the entry's
  path; narrower scope wins, then the later entry.
- **Leave out:** generating races, faiths and disasters (their packages add the
  defaults); applying anything to a history.

## LW-A3: Build container and snapshots

- **After:** LW-A1.
- **Read:** [data model, snapshots and build](../data-model.md#snapshots);
  [ADR-0161](../../../adr/0161-one-loop-per-century-over-snapshots.md);
  `adapters/planet_build.py` and `adapters/planet_load.py` (manifest last, verified
  reopening); the cancelled-build test in `tests/test_planet.py`.
- **Build:**
  - `history/domain/state.py`: `Snapshot`, a typed holder of the groups of arrays in
    the data model. Start with the groups; packages of track B add their arrays.
  - `history/domain/ground.py` and `history/adapters/ground.py`: `Ground`, the fields
    of the planet build that history reads (mesh, land, climate, discharge, coast),
    loaded and verified from a planet build.
  - `history/adapters/build_files.py`: the directory layout, one folder per century,
    the manifest written last with the hash of every file, verified reading. Archives
    are written with fixed zip dates and a fixed order of arrays, so that equal arrays
    give equal bytes (`np.savez_compressed` alone stamps the time of writing).
  - `history/domain/placement.py`: the year of an event of the century step
    ([data model](../data-model.md#dates)): a hash of the event's identity inside the
    hundred years up to the snapshot's year, no earlier than the years of its causes.
    Every rule of track B dates its events with it.
  - `history/application/build.py`: `run(ground, scenario, step, first, last)` that
    calls a step function century by century, writes each century, checks
    cancellation between centuries, and `continue_from(parent, year, scenario)` that
    copies and verifies the parent's centuries.
  - `schemas/history/build-v2.schema.json`.
- **Gate:** with a toy step function (a few arrays changed by hash draws): a run of
  ten centuries and a run of four continued for six give identical file hashes; a
  cancelled run has no manifest; a changed file fails verification; the disk used per
  century on the reference world is measured and written into the data model.
- **Leave out:** every real rule; the command line for building (LW-B9).
