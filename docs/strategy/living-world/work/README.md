# Living world: work packages

Planned work in twelve tracks. Each package is small enough to be done alone and ends in
one local commit. Read the [plan](../README.md) first.

## How to take a package

1. Rework first: while a package of [track R](r-rework.md) is not done, pick only
   from it. Otherwise follow the [order of work](#order-of-work) and pick a package
   whose status is `ready` and whose "After" packages are `done`.
2. Read its section, the documents it names, and the root and nested `AGENTS.md`.
3. Build what it lists. Do not build what it leaves out; do not design past it.
4. Pass its gate and the repository's checks (`ruff`, `pyright` and the test tiers of
   the root [AGENTS.md](../../../../AGENTS.md): the fast tier and the package's own
   files with each package, the full suite once per batch).
5. In the same commit: set the status here, update the documents the package names,
   and follow the [plan's checklist](../README.md#keep-this-plan-current).

Statuses:

| Status | Meaning |
|---|---|
| `ready` | the specification is complete; implement it |
| `design first` | needs a short design or prototype pass that ends by completing its section here |
| `research first` | needs a research round with a dated report before a specification can be written |
| `blocked` | waits for work outside this plan, named in the row |
| `postponed` | not taken up until what its section names has happened |
| `folded into LW-X` | no package of its own: settled and built as part of the named package |
| `built; to verify` | committed by its worker; the orchestrator's checks are still open |
| `done; rework Rn` | done, with a change owed that the named package of [track R](r-rework.md) holds |
| `done` | merged, with its gate recorded |

## Board

| Package | Title | Status | After |
|---|---|---|---|
| [LW-R1](r-rework.md#lw-r1-facts-of-ended-kingdoms) | Facts of ended kingdoms | done | B10 |
| [LW-R2](r-rework.md#lw-r2-one-importance) | One importance | done | G1, C5, R3, R7 |
| [LW-R3](r-rework.md#lw-r3-pages-and-search-leftovers) | Pages and search, leftovers | done | C2, C3, C5 |
| [LW-R4](r-rework.md#lw-r4-the-step-leftovers) | The step, leftovers | done | B9c, E1 |
| [LW-R5](r-rework.md#lw-r5-fates-and-precedence) | Fates and precedence | done | E1, E2, R2, R3 |
| [LW-R6](r-rework.md#lw-r6-entries-that-start-inside-a-century) | Entries that start inside a century | done | R5 |
| [LW-R7](r-rework.md#lw-r7-the-player-version-on-the-map) | The player version on the map | done | G1, I3 |
| [LW-R8](r-rework.md#lw-r8-harm-checked-on-its-day) | Harm checked on its day | ready; commits 1, 3 and 4 of 8 built | R6 |
| [LW-R9](r-rework.md#lw-r9-the-player-export-against-a-twin-world) | The player export against a twin world | done | G1, R7 |
| [LW-R10](r-rework.md#lw-r10-figures-as-a-report) | Figures as a report | done | B0, B9c |
| [LW-R11](r-rework.md#lw-r11-each-value-of-a-century-is-set-once) | Each value of a century is set once | done | B9a |
| [LW-A0](a-foundations.md#lw-a0-package-skeleton) | Package skeleton | done | |
| [LW-A1](a-foundations.md#lw-a1-identities-dates-rows-and-chance) | Identities, dates, rows and chance | done | A0 |
| [LW-A2](a-foundations.md#lw-a2-scenario-document) | Scenario document | done | A1 |
| [LW-A3](a-foundations.md#lw-a3-build-container-and-snapshots) | Build container and snapshots | done | A1 |
| [LW-B0](b-history-engine.md#lw-b0-reference-harness) | Reference harness | done | |
| [LW-B1](b-history-engine.md#lw-b1-ground-capacity-and-people) | Ground, capacity and people | done | A3, B0 |
| [LW-B2](b-history-engine.md#lw-b2-kingdoms) | Kingdoms | done | A3, B0 |
| [LW-B3](b-history-engine.md#lw-b3-relations) | Relations | done | A3, B0 |
| [LW-B4](b-history-engine.md#lw-b4-towns-courts-and-houses) | Towns, courts and houses | done | A3, B0 |
| [LW-B5](b-history-engine.md#lw-b5-wars-raids-and-strongholds) | Wars, raids and strongholds | done; rework R8 | B3, B4, F0 |
| [LW-B6](b-history-engine.md#lw-b6-faith) | Faith | done | B3, F0 |
| [LW-B7](b-history-engine.md#lw-b7-unions-and-risings) | Unions and risings | done | B3, F0 |
| [LW-B8](b-history-engine.md#lw-b8-division-by-river-towns) | Division by river towns | done | B2, B4 |
| [LW-B9a](b-history-engine.md#lw-b9a-the-step-and-the-snapshot) | The step and the snapshot | done | B1 to B8 |
| [LW-B9b](b-history-engine.md#lw-b9b-dating-the-century) | Dating the century | done | B9a |
| [LW-B10](b-history-engine.md#lw-b10-facts-of-state) | Facts of state | done | B9b |
| [LW-B9c](b-history-engine.md#lw-b9c-the-command-the-reader-and-the-whole-history) | The command, the reader and the whole history | done | B9b, B10 |
| [LW-B11](b-history-engine.md#lw-b11-world-fullness) | World fullness | design first | B9c |
| [LW-B12](b-history-engine.md#lw-b12-the-potential-solve) | The potential solve | ready | B9c |
| [LW-C1](c-names-notes-search.md#lw-c1-names) | Names | done | A2 |
| [LW-C2](c-names-notes-search.md#lw-c2-notes-and-pages) | Notes and pages | done | A3, C1 |
| [LW-C3](c-names-notes-search.md#lw-c3-search) | Search | done | A3 |
| [LW-C4](c-names-notes-search.md#lw-c4-local-calendars) | Local calendars | done | A2 |
| [LW-C5](c-names-notes-search.md#lw-c5-pages-of-a-whole-history) | Pages of a whole history | done | C2, B9c |
| [LW-C6](c-names-notes-search.md#lw-c6-ages-and-festivals) | Ages and festivals | design first | C2, C4 |
| [LW-D1](d-persons.md#lw-d1-temperament-and-reigns) | Temperament and reigns | ready | B9c, D2 |
| [LW-D2](d-persons.md#lw-d2-residents-families-and-trades) | Residents, families and trades | done | A2, A3 |
| [LW-D3](d-persons.md#lw-d3-offices-and-notables) | Offices and notables | ready | D2, B9c |
| [LW-D4](d-persons.md#lw-d4-great-persons) | Great persons | postponed | D1, E1 |
| [LW-E1](e-authored-history.md#lw-e1-authored-events) | Authored events | done | B3, B7 |
| [LW-E2](e-authored-history.md#lw-e2-wards) | Wards | done; rework R8 | B5, E1 |
| [LW-E3](e-authored-history.md#lw-e3-disasters) | Disasters | design first | B1, R8 |
| [LW-E4](e-authored-history.md#lw-e4-authored-places) | Authored places | design first | E1 |
| [LW-F0](f-time.md#lw-f0-spans-of-wars) | Spans of wars | done | A3 |
| [LW-F1](f-time.md#lw-f1-refinement) | Refinement | ready | F0, B9c, D1, E1 |
| [LW-F2](f-time.md#lw-f2-the-present) | The present | folded into LW-G0 | |
| [LW-F3](f-time.md#lw-f3-continue-from-a-century) | Continue from a century | ready | B9c |
| [LW-G0](g-knowledge-and-play.md#lw-g0-campaign-date-and-forecast) | Campaign date and forecast | ready; commits 1 to 4 of 7 built | G1, C4 |
| [LW-G1](g-knowledge-and-play.md#lw-g1-knowledge-and-the-player-export) | Knowledge and the player export | done | B9c, C2, C3, C4, I3 |
| [LW-G2](g-knowledge-and-play.md#lw-g2-rumours-and-sources) | Rumours and sources | ready | G1 |
| [LW-G3](g-knowledge-and-play.md#lw-g3-campaign-reveal-and-freeze) | Campaign, reveal and freeze | design first | G0, E1; its second step D3, F3 |
| [LW-G4](g-knowledge-and-play.md#lw-g4-hooks-and-prophecies) | Hooks and prophecies | folded into LW-G6 and LW-G7 | |
| [LW-G5](g-knowledge-and-play.md#lw-g5-map-data-kept-with-a-campaign) | Map data kept with a campaign | ready | G3, I1 |
| [LW-G6](g-knowledge-and-play.md#lw-g6-local-events) | Local events | ready | G0 |
| [LW-G7](g-knowledge-and-play.md#lw-g7-legends) | Legends | design first | G2 |
| [LW-H0](h-races.md#lw-h0-several-races-in-one-history) | Several races in one history | done | |
| [LW-H1](h-races.md#lw-h1-traits-of-one-race) | Traits of one race | ready | B9c |
| [LW-H2](h-races.md#lw-h2-several-races) | Several races | ready | H0, H1, D1 |
| [LW-I1](i-map-content.md#lw-i1-land-cover) | Land cover | done | |
| [LW-I2](i-map-content.md#lw-i2-symbols-and-trees) | Symbols and trees | done | I1 |
| [LW-I3](i-map-content.md#lw-i3-overlays-labels-and-the-political-theme) | Overlays, labels and the political theme | done | A3, C1 |
| [LW-I4](i-map-content.md#lw-i4-land-use) | Land use | ready | I1, B4 |
| [LW-I5](i-map-content.md#lw-i5-villages-and-road-links) | Villages and road links | design first | B4 |
| [LW-I6](i-map-content.md#lw-i6-natural-features) | Natural features | done for every kind but rivers; rivers wait for river identity | I1 |
| [LW-I7](i-map-content.md#lw-i7-sites) | Sites | ready | B5 |
| [LW-I8](i-map-content.md#lw-i8-town-maps) | Town maps | design first | D3, I4, I5 |
| [LW-I9](i-map-content.md#lw-i9-fields-and-parcels) | Fields and parcels | postponed | I5 |
| [LW-I10](i-map-content.md#lw-i10-battle-maps) | Battle maps | postponed | I2 |
| [LW-I11](i-map-content.md#lw-i11-names-of-natural-features) | Names of natural features | ready | I6, C1, B9c, I3 |
| [LW-I12](i-map-content.md#lw-i12-conditions-of-a-place-by-season) | Conditions of a place by season | design first | |
| [LW-J1](j-world-extras.md#lw-j1-orders) | Orders | design first | B9c |
| [LW-J2](j-world-extras.md#lw-j2-deities) | Deities | ready | B6, E1 |
| [LW-J3](j-world-extras.md#lw-j3-monsters-and-danger) | Monsters and danger | design first | B9c |
| [LW-J4](j-world-extras.md#lw-j4-custom-fields) | Custom fields | ready | A2 |
| [LW-J5](j-world-extras.md#lw-j5-items) | Items | design first | D1 |
| [LW-J6](j-world-extras.md#lw-j6-resources) | Resources | postponed | |
| [LW-J7](j-world-extras.md#lw-j7-itineraries) | Itineraries | ready | B4 |
| [LW-J8](j-world-extras.md#lw-j8-heraldry) | Heraldry | postponed | C1 |
| [LW-J9](j-world-extras.md#lw-j9-languages) | Languages | postponed | C1 |
| [LW-J10](j-world-extras.md#lw-j10-moons) | Moons | folded into LW-C6 | |
| [LW-J11](j-world-extras.md#lw-j11-handouts) | Handouts | design first | G2 |
| [LW-J12](j-world-extras.md#lw-j12-exports-for-play) | Exports for play | design first | G1 |
| [LW-K1](k-shaping-tools.md#lw-k1-finder) | Finder | step 1, the tests on a town, ready (commit 1 of LW-G6); step 2 design first | C3 |
| [LW-K2](k-shaping-tools.md#lw-k2-what-changed) | What changed | done | B9c |
| [LW-K3](k-shaping-tools.md#lw-k3-keep-this) | Keep this | design first | E1, K2, R5 |
| [LW-K4](k-shaping-tools.md#lw-k4-draw-again) | Draw again | design first | F3 |
| [LW-K5](k-shaping-tools.md#lw-k5-dooms) | Dooms | design first | E2, E3, R5, R8 |
| [LW-K6](k-shaping-tools.md#lw-k6-situations) | Situations | design first | E3, E4, K5, R5 |
| [LW-K7](k-shaping-tools.md#lw-k7-tones) | Tones | design first | B11 |
| [LW-K8](k-shaping-tools.md#lw-k8-goals) | Goals | postponed | F3, K4, R5 |
| [LW-K9](k-shaping-tools.md#lw-k9-draft-builds) | Draft builds | postponed | |

## Order of work

Since 2026-12-03, after an [outside view](../../../research/2026-12-03-outside-view-on-the-living-world.md) of the plan. It puts play ahead of more
rules. Nothing the owner asked for is dropped by it.

1. **The rest of track R:** LW-R8 (harm checked on its day), on which disasters and
   dooms build.
2. **A rehearsal at the table,** at any time and with no package: the owner plays 45
   minutes on one town of the build that exists, picked without choosing, and writes
   down every question the build could not answer. That list reorders step 5.
3. **The first slice of play:** LW-G0 with the present of one place, then local events
   (LW-K1's tests with LW-G6; put here by the owner on 2026-12-30), then the first step
   of LW-G3 (the record of what was shown), then LW-G5.
4. **Speed,** beside step 3: LW-B12, measuring first. One century of an edit previewed
   in under a minute is what makes draw again, goals and edits in play practical.
5. **Then,** until the rehearsal's list says otherwise:
   - what a game master reads at the table: LW-D3 offices and notables, LW-G2 rumours
     and sources, LW-I7 sites, LW-J7 itineraries, LW-I12 conditions by season;
   - the first shaping tools: the rest of LW-K1 finder, LW-E4 places set by hand, LW-K2 what
     changed, LW-K3 keep this;
   - what changes the century step: LW-E3 disasters, then LW-K5 dooms; for persons
     LW-D3 first, then one dated causal path (a succession, a launch, the arrival at a
     warded town, with LW-F1), then LW-D1;
   - the rest as its "After" allows: LW-F3, LW-H1 and LW-H2, LW-I4, LW-I5, LW-G7,
     LW-C6, LW-I8, LW-I11, track J, LW-K4, LW-K6, LW-K7, LW-B11.
6. **Postponed,** each with what would take it up in its section: LW-D4 great persons,
   LW-K8 goals, LW-K9 draft builds, LW-I9 fields and parcels, LW-I10 battle maps,
   LW-J6 resources, LW-J8 heraldry, LW-J9 languages.

## What can run side by side

Packages in one row touch different files and need nothing from each other.

| Wave | Packages |
|---|---|
| first | R8 |
| 1 | A0 then A1 · I1 · B0 · H0 · E3 (research) · J6 (research) |
| 2 | A2 · A3 · I2 · C1 |
| 3 | B1 · B2 · B3 · B4 (each against the reference harness) · C2 · C3 · C4 · D2 · J4 |
| 4 | B5 · B6 · B7 · B8 · I3 |
| 5 | B9a, then B9b, then B10, then B9c (its command and reader beside B9b) |
| 6 | E1 · F3 · H1 · D1 · I4 · I5 · I7 · J7 · B11 (design) |
| 7 | E2 · D3 · D4 · F1 · G1 · H2 · I6 |
| 8 | G2 · I8 · the rest of track J |
| 9 | G3 · then G5 |
| beside 6 to 9 | K2 · B12 · the designs of G0, K1, C6 and I12 · then G6, G7 and K3 to K7 as their "After" allows |

The table says what may run together; the [order of work](#order-of-work) says what
is taken first.

B1 to B4 can run side by side because each is fed the prototype's saved state as its
input and compared with the prototype's output (LW-B0). They are joined in B9a.

## Done means

- The gate of the package is met and written into the commit message.
- `python -m ruff check .`, `python -m pyright` and the tests pass. No fingerprinted
  source is edited while pytest runs (root `AGENTS.md`, "No edits to running code").
- An algorithm identifier is bumped when outputs change.
- A package that bumps an algorithm identifier of history runs the
  [figures report](r-rework.md#lw-r10-figures-as-a-report) of its source against the
  commit before it. The commit message carries the report's tables, the figures the
  section said would move and which way, and a line on each other figure that shifted
  by more than two. The report fails nothing; the tests of the exact promises do.
- Documents changed in the same commit; nothing under `artifacts/` is committed.
- A local commit only. Nothing is pushed without the owner's word for that push.

## When several sessions work at once

Packages may be carried out by several sessions in the one checkout, with one
session that orchestrates: it hands out packages, verifies each result and keeps the
shared documents. The root [AGENTS.md](../../../../AGENTS.md) has the rules for that
("Heavy runs", "Sessions and context" and "Working with several agents"): the guard,
memory, staging in a shared checkout, testing a frozen copy, how many workers run at
once and when a worker ends. They replace steps 4 and 5 above. This track adds:

- **Shared documents.** Besides those the root file names, the orchestrator keeps this
  board and the kinds tables of the data model.
- **A frozen copy** is needed when another session works on `history/` or on the terrain
  layers: a history build fingerprints both.
- **Memory.** Read the available memory before a heavy run
  (`(Get-Counter '\Memory\Available MBytes').CounterSamples.CookedValue`). A run of up
  to 3 GB (a harness comparison, a test file, a type check) may start with 4,000 MB
  free; a prototype history, a planet build or the reference planet's mesh needs
  6,000. Under that, wait and try again.
- **One planet.** A gate compares histories of one planet build. The reference
  histories stay on the planet build they were made on, which history still reads
  (it takes any planet build of the current build format), so they are not made
  again when the relief or climate version changes. A package that needs the
  current planet says so.
- **Brief.** A package's brief is short and built around one outcome and the
  counterexample that must fail, with the gate and the files. A contract is better
  handed over as a failing test than as prose.
- **Review.** A package that changes a rule or a promise gets a review that tries to
  break it. Before reading the code the reviewer writes an input, what the record must
  then show, and a plausible wrong build. Then two to five mutants made by hand run
  against the package's tests: remove the protection, apply it to the neighbour,
  extend it by a year, write `honoured` while the harm goes through. A test that
  passes on a mutant is a finding.
- **Report** at the end: commit hashes, the gate's results with numbers, the lines
  for the shared documents, and anything in the specification that was unclear or
  wrong. A package is `done` when the orchestrator has verified it.

## Package sections

Every section has the same parts: **After** (what must be done), **Read**, **Build**,
**Gate**, **Leave out**. A `design first` or `research first` section says what the
pass must settle.
