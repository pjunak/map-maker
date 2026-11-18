# AGENTS.md — History

These rules govern `src/map_maker/history/`, its tests and the schemas under
`/schemas/history/`. Read the root `AGENTS.md` first, then the
[living-world plan](../../../docs/strategy/living-world/README.md) and only the
documents a work package names.

## Product contract

- A scenario and one planet build give a **history build**: a derived build of its
  own, in a new directory, with its manifest written last. The planet build, the
  scenario, the master seed and the algorithm identifiers together identify it
  ([ADR-0157](../../../docs/adr/0157-a-generated-history-is-a-scenario-build-beside-the-planet.md)).
- History never changes the planet build and feeds nothing back into relief,
  climate or rivers. Everything it makes is a hypothesis: plausible, not real.
- The **record** of entities, events and facts is the source. Maps, pages and the
  search index are views of it and can always be rebuilt
  ([ADR-0158](../../../docs/adr/0158-history-is-a-record-of-entities-events-and-facts.md)).

## Source layout

- **`domain/`** holds dependency-light values and invariants: identities, dates,
  rows, chance, the scenario and snapshots.
- **`pipeline/`** holds the rules as named deterministic steps.
- **`adapters/`** holds files: record rows, scenarios, build directories and what
  history reads from a planet build.
- **`application/`** holds use cases for the CLI and the desktop app.
- **Public schemas** under `/schemas/history/` own serialized field names.

Interfaces call the application layer, which depends on the pipeline, which
depends on the domain. Adapters own files and rendering. Domain code must not
import adapters or UI frameworks. Steps take typed values, not loose dictionaries
or global settings.

## Rules

- **Direction.** History may import `map_maker.terrain`; terrain never imports
  history. A test walks terrain's imports. Map themes for history register in
  terrain's existing theme registry.
- **Chance by hash only.** Every draw is a hash of an identity or place, the year,
  a named salt and the stage seed. No running random generator, so the order of a
  run never matters. No two rules share a salt.
- **Rows by their cause.** The rule that makes something happen writes its rows
  then, with the cause. Rows are never read back off maps by comparing centuries.
- **Never overwrite.** Inputs and authored files are never changed. A build goes to
  a new directory, a failed run never looks complete, and earlier centuries are
  never rewritten.
- **Identities.** A thing's identity depends on what it is and where and when it
  began, never on the order of a run, a name, a mesh node number or a position in
  a file.
- **Versions.** Bump the owning algorithm identifier whenever outputs change.

## Planning and testing

- Pick work from the [board](../../../docs/strategy/living-world/work/README.md#board).
  Build what a package lists and nothing it leaves out, and update the documents it
  names in the same commit.
- Test numerically: repeat runs with identical hashes, round trips of every format,
  invariants of rows and dates. Use small synthetic fixtures; private world maps are
  not test data.
