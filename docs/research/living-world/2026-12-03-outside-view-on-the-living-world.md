# Outside view on the living world and on the way it is built

2026-12-03. Question: is the generated history built the right way, what should be built
next or left out, and does the way of working suit one owner with worker sessions? Two
models of other providers were asked: first with the goals alone, then eight broad topics
with the design described, then eleven specific issues, the same prompt to each and one
topic per chat. A literature and prior-art search ran beside them. Nothing here was built
or measured; every gain below is an estimate, and each statement about our code or plan
was checked at the lines it names.

The plan follows this report since 2026-12-03: see the
[order of work](../../strategy/living-world/work/README.md#order-of-work).

## 1. Answer in brief

- **Keep the engine, though neither model would have built it this way.** Asked with the
  goals alone, both simulated on a few thousand districts and by years or days, not on
  the planet's mesh by centuries; both also chose what we have: draws keyed by hash,
  snapshots with a rerun from a year, entries that hold or report a named conflict, and
  residents made on demand. Neither showed that the mesh or the century is what would
  make a history read badly, the time lies in one solve (below), and leaving either
  would contradict ADR-0160 and ADR-0161 and reopen the fitting of fifteen stages.
- **What dominates the board is not what they would build first.** Neither model's first
  list holds the world extras or most of the shaping tools; both put the game master's
  present (a town, a handout, the date) and the readable page ahead of more simulation.
- **Play before building more.** Both put a session at the table on the build that
  exists ahead of every open package, and a thin play slice (the date, the present of one
  place, the record of what was shown) ahead of more rules.
- **Four debts in what is built**, each found by both models and confirmed in the code:
  harm against a ward is decided for whole centuries, so a protected town's sack is
  moved rather than refused; two overrides of equal scope are decided by their place in
  the file; no test compares the player export of two worlds that differ in a hidden
  fact; and the figures gate, with three references, fails a sound history by chance.
- **One place holds the time.** The potential solve is reported as about 85 % of a
  build; it assembles its matrix and preconditioner on every call and starts from zero.
- **The way of working needs smaller changes than the plan:** tests that read the record,
  a review that tries to break the package, shorter briefs.

## 2. Method

| Model | Setting | Sent |
|---|---|---|
| Gemini 4 Neon, in a browser | highest thinking level, set before each prompt | 19 prompts, 2 follow-ups |
| GPT-6.2 Astra, through a command line | highest reasoning effort, web search on, an empty folder | 19 prompts, 1 follow-up |

- Every prompt began from the goals in neutral words; from the second round on also from
  a description of the design. No name, repository, world name, image or file was sent,
  and neither model read the repository.
- A follow-up gave one model the other's argument without saying whose it was.
- Claims and citations of the models count here only where the source was found.
- **Not done:** a read-only review of the repository by one model. The owner allowed it;
  the consulting session's permission check refused the run and it was not worked
  around. The questions it should answer are in [section 7](#7-questions-for-a-read-of-the-repository).

## 3. Broad topics

### Architecture

- Both: declare what each stage of the century step reads and writes, and test it.
- One model proposed a graph of catchments in place of the mesh and a core that steps by
  decades. Rejected for now: large, against accepted decisions, and the cost lies
  elsewhere ([speed](#speed)).
- Adopted: explicit reads and writes per stage (LW-R11); "one dated causal path" (a
  succession, a launch, the arrival at a warded town) as the shape of the work on
  persons and refinement.

### Authored control

- Our check: `history/domain/overrides.py` ranks two overrides by scope kind, then by a
  circle's radius, then by the entry's place in the list. Circles are ranked by radius,
  not by containment, so a small circle at the edge of a large one wins where they
  overlap. Claims in time (LW-R5) do not depend on order; overrides do.
- Proposed by both: a tie of equal scope is a reported conflict; an interval sweep finds
  the ties; the test builds the same entries in six orders and compares the builds. One
  `apply()` that returns the value and writes the fate at once would remove the second
  path behind most of LW-R5's review findings.
- This contradicts ADR-0172 ("the later entry in the file wins"), so it waits for the
  owner ([section 6](#6-for-the-owner)).
- Rejected: snapping every entry to whole centuries (it would undo LW-R6 and the owner's
  dated events); flattening the order of scopes, which the owner set.

### Judging plausibility

- With three references a value has two degrees of freedom: P(|T| > t) = 1 − t/√(t² + 2),
  9.55 % beyond three errors and 18.4 % beyond two. A gate over many figures therefore
  fails sound histories by chance.
- Adopted (LW-R10): the figures become a report of differences between the old and the
  new source on the same seeds; exact promises (wards, fates, identities, repeated
  builds) stay failures. Two measures join: the years between sacks of one town (the
  same share of sacked towns can hide 95 % never sacked or 52 %), and the share of dated
  rows by `year mod 100`, which shows the century's tick.
- Earth's figures on the sizes and lifetimes of states and on reigns (Taagepera,
  Arbesman, Kokkonen and Sundell) remain a reading list, not a gate.

### What to build next and what to leave out

- Both top tens hold offices and notables, sites, rumours and sources, reveal and
  freeze, itineraries and conditions by season; both keep the campaign date thin.
- They differed on the order; given the other's argument, the model that had put
  continuing after an edit first withdrew it. Adopted: a session on the existing build,
  then the present of one place with the campaign date, then reveal and freeze.
- Both would drop battle maps, town maps, items, heraldry, moons, languages, resources,
  fields and parcels and draft builds; one would also postpone disasters and places set
  by hand. The owner asked for disasters, places set by hand, dooms and the shaping tools
  in their own words, so those stay and only move behind the play slice. Draft builds
  and fields and parcels wait for the owner; the other extras are postponed or joined to
  a package that exists.

### Knowledge and the player version

- The export already selects and cuts, and already uses opaque keys drawn from a secret.
  Its tests scan for named leaks; none compares two worlds.
- Adopted (LW-R9): two builds that differ only in a hidden fact give byte-identical
  player exports (pages, map data, search index). This catches leaks by count, order,
  centroid or index statistics, which a scan for strings cannot.
- For reveal and freeze both arrived at one shape: the unit of knowledge is the account
  received (exact wording, speaker, campaign date); a rebuild of a world in play is
  checked against that log, contradictions are reported, and the game master waives one
  or keeps the old build. It refines ADR-0167, which rejected "regenerate and pin what
  was shown"; the verifier reports and pins nothing. It waits for the owner.

### Persons

- Our identity of a person (town, birth year, rank) already is the stable ordinal one
  model asked for; the other misread it.
- Adopted: offices first, then one town and court followed across a century's boundary
  with a dated death, then temperament. Great persons as a process are postponed.

### Time

- Adopted for the campaign date: 21 days in one jump equal three jumps of seven; moving a
  surrender keeps the siege, the delivery and the handout; crossing a century keeps the
  council. Two or three fronts beside the generated future for the shaping tools.
- Rejected for now: a stepper by years.

### Process

- Adopted: a table rehearsal of 45 minutes on one town picked without choosing; a brief
  written around one outcome and the counterexample that must fail; a log of stage times,
  solver iterations and peak memory per build.
- Already the rule since 2026-12-01: the fast tier and the package's files per package,
  the full suite once per batch.
- To try: a reviewer of another model family for risky packages. It needs the owner's
  word each time, because that model then reads the repository.
- Left for later: one page per subsystem that holds its present rules and changes in
  place, with the work files keeping only what is still to build.

## 4. Specific issues

### Entries inside a century

- LW-R6 as built turns raids, sacks, conquest and unrest away for the whole century a
  ward's years cut, turns a drought away whole when it starts in the ward's years, shows
  a state that lies inside one century in that century's snapshot after its end
  (`outlived`), and averages a strength by its share of the century. Both models singled
  out each of these.
- Adopted (LW-R8): a rule proposes a sack with a stable identity and a date drawn without
  looking at wards; on that date it reads the town, its ruler and the wards that hold,
  and only then writes plunder and losses. Otherwise a ward pushes every sack into its
  first free year. Sacks and their plunder first, then raids and conquest. `outlived`
  goes; a ward against a drought or a cold spell acts on the days it covers.
- Tests to take over: a toy century of days 0 to 99 with the snapshot on day 99 and a
  ward of the one day 99, which fires once, also through a restart; "a blessing in 1240
  does not change the battle of 1239".
- To try: the strength in force on the day of a dated battle in place of the century's
  share, which "can reverse who wins". Rejected: a geometric mean of strengths.

### Tests that accept a wrong build

- Adopted as rules of the history package: a test reads the record, not the report about
  it; no assertion that accepts two outcomes, no expectation worked out by the code under
  test, no wall-clock assertion, and a branch that ran proves nothing; every ward or
  promise has a counterfactual pair.
- Adopted for review: two to five mutants made by hand (remove the protection, apply it
  to the neighbour, extend it by a year, write `honoured` while the harm goes through).
- Rejected: quotas of coverage or of mutation score.

### Known gaps

- Both proposed to hold kingdoms' seats in place between centuries. Our research measured
  the opposite: 97 % of people keep their kingdom under a 3 % change without memory,
  77 % with elder seats. So first a measurement on saved inputs
  ([section 5](#5-measurements-still-to-make)).
- Both: unrest and a town's fortune should carry a named, dated cause from the record
  with a small residual. Not planned: the owner's rule of 2026-11-18 is that a known gap
  is fitted further only when it shows on the map.
- Rejected for now: a political sub-step inside the century.

### Play packages that need a design

- The present (LW-F2) joins the campaign date and forecast (LW-G0), with the siege test
  as its gate: move a siege by 20 days, advance 10, ask who holds the town; the forecast,
  the town's page and the game master's map agree.
- Local events (LW-G6) are storylets: named preconditions, text slots, an optional
  effect, a preview that writes nothing, and only an explicit accept writes. Hooks
  (LW-G4) become such cards: a petitioner, a request, a cost of delay.
- Legends (LW-G7) are a kind of telling of rumours and sources (LW-G2) with access per
  source; a prophecy hides its date or its place. One model would not generate prophecy
  at all; to try as a telling whose words are frozen when heard.
- Conditions by season (LW-I12) are one pure function of the monthly climate and the
  latitude.
- Festivals stay, as the owner asked, small and with ages in one step (LW-C6). Stored
  with a keeper or drawn when a page is drawn: open.

### Shaping tools and extras

- The finder (LW-K1) first, with one set of predicates for the command line, saved
  queries and cards; places set by hand (LW-E4) among the first three.
- Keep this (LW-K3) is an authored event; draw again (LW-K4) one stored number per
  stable address of a draw, at most eight tries; tones (LW-K7) are presets of overrides.
- Dooms (LW-K5): "a ruin by 1800" is a dated transition, "in ruins from 1800 to 1850" a
  state. Enforced softly with a backstop, or wherever land changes hands: open.
- Goals (LW-K8) are postponed until one century can be tried in minutes. Both would drop
  draft builds on a coarser mesh (LW-K9) and continue the real build from a checkpoint
  instead; postponed until the owner says.
- Orders, monsters and items are facts and sites written after the century step; they
  feed nothing back into it. Moons join the calendars; exports for play join the player
  export.

### Disasters

- Kept: the schedule as a file edited by identity. Changed before LW-E3 is built:
  durations in a few classes; one owner per consequence (deaths from hunger only from
  the food supply); a sea wave only from its earthquake; diagnostics in place of gates on
  death totals. First fixture: a late eruption destroys a named town, spares a warded
  neighbour and resumes from the snapshot.

### Villages and map units

- LW-I5's gate compares overlapping and nested windows, not two builds whose people
  differ, and a generated identity carries its founding year, so an edit that moves the
  year makes a new village.
- Adopted, within ADR-0170: the planet fixes candidate sites per world-fixed cell,
  history decides which are occupied, and the year leaves the key. Two more gates: a
  valley's people changed by 10 % keep the identities of occupied sites; an estuary on a
  seam between cube faces is the same in shifted windows.

### Speed

- `history/pipeline/potential.py` assembles the matrix and its Jacobi preconditioner on
  every call and starts the solve from zero, though the matrix depends only on the graph
  and the range.
- Adopted (LW-B12), in this order: measure one saved century; keep the assembled matrices
  (outputs unchanged); then, by the numbers, a warm start from the last century's field
  (outputs change) and multigrid (`pyamg`, MIT, a new dependency).
- Rejected: a direct factorisation (memory, a copyleft dependency), builds limited to a
  region, a coarser mesh.
- Product goal: one century of an edit previewed at full resolution in under a minute.

### The machine's resets

- For the owner, not the plan: read the bug-check code and the hardware error events;
  look for an active undervolt or boost preset; inspect the processor's power cable with
  the machine off. Every test at full load can reset the machine, so none is an agent's
  to run. The guard stays.

## 5. Measurements still to make

- Seat placement under small edits: on the three seeds, replay placement with 1 % more
  or fewer people at ten towns each, half near a tie; measure how far seats move and the
  share of people who keep their kingdom. Hold seats in place only if one edit moves a
  seat more than three seat spacings and the change beats the measured 97 %.
- Solver iterations per range, early, late and after a shock, and the real gain of
  multigrid (LW-B12).
- How many villages a world holds, which decides whether they are stored or made on
  demand (LW-I5).

## 6. For the owner

- A tie of two overrides of equal scope: a reported conflict, or the later entry as
  ADR-0172 has it?
- A rebuild of a world in play checked against the record of what was shown, with
  waivers: an acceptable refinement of ADR-0167?
- Are fields and parcels (LW-I9) and draft builds (LW-K9) wanted? Is generated prophecy?
- Festivals stored with a keeper, or drawn when a page is drawn?
- The first checks on the machine's resets.

## 7. Questions for a read of the repository

1. Does any stage read the entry list again, or a state written later in the century
   step?
2. Which tests pass on a wrong build? Run the mutants above against the ward, fate and
   override tests.
3. Which generated identities carry a year an edit can move (villages, persons, sites),
   and which pages would then change key?
4. Does any rule decide an event dated early in a century from the state at the
   century's end?
5. Does the player export leak by count, order or index statistics?
