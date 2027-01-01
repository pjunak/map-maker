# AGENTS.md — History

Rules for `src/map_maker/history/`, its tests and the schemas under `/schemas/history/`.
The root [`AGENTS.md`](../../../AGENTS.md) comes first: commands, checks, heavy runs and
the invariants shared with terrain. Then read the
[living-world plan](../../../docs/strategy/living-world/README.md) and only the documents
a work package names.

## Product contract

- A scenario and one planet build give a **history build**: a derived build of its own,
  in a new directory, with its manifest written last. The planet build, the scenario,
  the master seed and the algorithm identifiers together identify it
  ([ADR-0157](../../../docs/adr/0157-a-generated-history-is-a-scenario-build-beside-the-planet.md)).
- History never changes the planet build and feeds nothing back into relief, climate or
  rivers. Everything it makes is a hypothesis: plausible, not real.
- The **record** of entities, events and facts is the source. Maps, pages and the search
  index are views of it and can always be rebuilt
  ([ADR-0158](../../../docs/adr/0158-history-is-a-record-of-entities-events-and-facts.md)).

## Source layout

- **`domain/`** holds dependency-light values and invariants: identities, dates, rows,
  chance, the scenario and snapshots.
- **`pipeline/`** holds the rules as named deterministic steps.
- **`adapters/`** holds files: record rows, scenarios, build directories and what history
  reads from a planet build.
- **`application/`** holds use cases for the command line and the desktop app.
- **Public schemas** under `/schemas/history/` own serialized field names.

## Rules

- **Direction.** History may import `map_maker.terrain`; terrain never imports history
  (`tests/test_history_package.py` walks terrain's imports). Map themes for history
  register in terrain's theme registry.
- **Chance by hash only.** Every draw is a hash of an identity or place, the year, a
  named salt and the stage seed. There is no running random generator, so the order of a
  run never matters. No two rules share a salt.
- **Rows by their cause.** The rule that makes something happen writes its rows then,
  with the cause. Rows are never read back off maps by comparing centuries.
- **The past is never rewritten.** The root file's rule on authored inputs holds here,
  and a build never rewrites an earlier century.
- **Identities.** A thing's identity depends on what it is and where and when it began,
  never on the order of a run, a name, a mesh node number or a position in a file.
- **What players were given stays.** A campaign's `shown.jsonl` and `last.player/` hold the
  names and texts its players have had. The first change of the rule in `pipeline/names.py`
  after a real campaign has begun brings with it that those names win over the formula's.
- **Versions.** Each rule has its own `ALGORITHM` constant in its module: bump the one
  whose rows change. The files have `BUILD_VERSION`, `INDEX_VERSION` and `CACHE_VERSION`
  in the adapters.

## Runs

- A whole history of 3,000 years takes about half an hour, a minute a century, which is
  the guard's default limit: give it `--timeout 60`, or build fewer centuries with
  `--until YEAR`. The pages of a whole history take about 6 minutes and 2.6 GB
  ([history guide](../../../docs/world-history.md)).
- A history run fingerprints the terrain layers as well as `history/`
  (`HISTORY_SOURCES` in `application/build.py`), so an edit to either while it runs
  fails it.
- [`benchmarks/history_reference`](../../../benchmarks/history_reference/README.md) holds
  a ported rule against the research prototype, which is untracked scratch code on the
  owner's machine.

## Planning and testing

- Pick work from the [board](../../../docs/strategy/living-world/work/README.md#board).
  Build what a package lists and nothing it leaves out, and update the documents it
  names in the same commit.
- Test numerically: repeat runs with identical hashes, round trips of every format,
  invariants of rows and dates. Use small synthetic fixtures; private world maps are not
  test data.
- A test reads the record a build wrote, not the report about it. No assertion accepts
  two outcomes, no expectation is worked out by the code under test, nothing is
  asserted about the clock, and a branch that ran proves nothing. A ward or a promise
  is tested as a pair: the same build without it shows the harm.
- A change of a rule is judged by the figures report of its source against the commit
  before it (`python -m benchmarks.history_reference.report sources`). The figures fail
  nothing; the tests of the exact promises do.
