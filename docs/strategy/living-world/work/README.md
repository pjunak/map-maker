# Living world: work packages

The one place for the state of every package. A package is small enough to be done alone.
Its number is `LW-` and the letter and number below. Read the [plan](../README.md) first.

## How to take a package

1. Follow the [order of work](#order-of-work); take one whose "After" packages are built.
2. Read its section and the documents it names. Every section has **After**, **Read**,
   **Build**, **Gate** and **Leave out**, and a line that says when it was last held against
   the code. A `design first` section says what the design must settle instead.
3. Build what it lists, nothing it leaves out.
4. Meet the [end conditions](#done-means).

| Status | Meaning |
|---|---|
| `ready` | the specification is complete; build it |
| `design first` | a short design or prototype pass completes the section, then it is `ready` |
| `blocked` | waits for work outside this plan, named in the row |
| `postponed` | not taken up until what the row or its section names has happened |

## Board

Open packages, in the order of the next section. Size is a judgement: small is one
session, large is several or carries a design of its own. **Touches** names modules of
`src/map_maker/history/` unless it says terrain: two packages can run side by side when they
share none. `step` (`pipeline/step.py`) is shared by all that change the century, so only one
of those runs at a time.

| Package | Status | After | What the owner gets | Size | Touches |
|---|---|---|---|---|---|
| [D3](d-persons.md#lw-d3-offices-and-notables) Offices and notables | design first |  | Who holds office in a town on a day, with terms, families and notables, on its page | large | new `pipeline/offices.py`; `application/people.py`, `pages`, `card_words`, `campaign` |
| [I7](i-map-content.md#lw-i7-sites) Sites | ready | battlefields: F1 | Ruins, tombs and shrines as things with a page; strongholds and ports at their place on local maps | large | new history stage; `step`, `pages`; terrain windows (read) |
| [G2](g-knowledge-and-play.md#lw-g2-rumours-and-sources) Rumours and sources | ready |  | What can be heard in a tavern or read in a library, and rumours that are a little wrong | large | new `sources`, `tellings`, `learn`; `domain/knowledge`, `player`, `player_export` |
| [J7](j-world-extras.md#lw-j7-itineraries) Itineraries | ready |  | Days of travel between two places and what lies on the way | medium | new command; `travel`, `graphs`, `campaign` (read) |
| [I12](i-map-content.md#lw-i12-conditions-of-a-place-by-season) Conditions of a place by season | design first |  | What the season is like at a place on a day: frost, snow, rains, daylight | small | new terrain function and command; `application/pages`, `places` |
| [G5](g-knowledge-and-play.md#lw-g5-map-data-kept-with-a-campaign) Map data kept with a campaign | ready |  | The maps the players saw stay as they were when the map algorithms change | large | terrain `planet_region`, `planet_grid`, `planet_ui`, new `frozen_terrain`; `cli`; `campaign` |
| [B12](b-history-engine.md#lw-b12-the-potential-solve) The potential solve | ready |  | A whole history in minutes instead of half an hour, and the same bytes on every run | medium | `potential`, `step`, new `sparse_ldl` |
| [F3](f-time.md#lw-f3-continue-from-a-century) Continue from a century | ready |  | An edit late in a history without building the centuries before it again | medium | `application/build`, `adapters/build_files`, `cli` |
| [K1](k-shaping-tools.md#lw-k1-finder) Finder | design first |  | Finding the town that fits an idea ("river town, never sacked, between two faiths") | medium | `places`, `index`, `find` |
| [E4](e-authored-history.md#lw-e4-authored-places) Authored places | design first |  | Towns, strongholds and empty land where the owner wants them | large | `towns`, `markets`, `state_facts`, `authored`, `scenario_files`; snapshot columns |
| [K3](k-shaping-tools.md#lw-k3-keep-this) Keep this | design first |  | A generated event kept whatever else is changed | medium | new command; `scenario_files`, `authored` |
| [E3](e-authored-history.md#lw-e3-disasters) Disasters | design first |  | Earthquakes, eruptions, floods and sea waves that harm towns on a day | large | new `hazards`, `disasters`; `troubles`, `plunder`, `harm`, `step` |
| [K5](k-shaping-tools.md#lw-k5-dooms) Dooms | design first | E3 | Setting that a town, house or kingdom ends by a date, or does not | large | `wards`, `authored`, `harm`, `houses`, `fates` |
| [D1](d-persons.md#lw-d1-temperament-and-reigns) Temperament and reigns | ready |  | Named rulers with reigns, and houses with a temper that changes what they do | large | new `temperament`, `reigns`; `raids`, `marches`, `risings`, `unions`, `faith`, `houses`, `step` |
| [F1](f-time.md#lw-f1-refinement) Refinement | ready | D1 | Battles, sieges and campaigns of every war with day and place | large | new `refine`; `spans`, `step`, `record`, `cli` |
| [H1](h-races.md#lw-h1-traits-of-one-race) Traits of one race | ready |  | A people whose character and habitat differ from the default | medium | new `races`, `traits`; `world`, `capacity`, `travel`, `houses` |
| [H2](h-races.md#lw-h2-several-races) Several races | ready | H1, D1 | Several peoples in one history, mixing, displaced, allied against an aggressor | large | new `peoples`; nearly every rule and `step` |
| [G3](g-knowledge-and-play.md#lw-g3-a-rebuild-of-a-world-in-play) A rebuild of a world in play | design first | F3, D3 | What the party does changes the world from that day on | large | `campaign`, `forecast`, `step`, `authored`, `application/build`, `cli` |
| [I5](i-map-content.md#lw-i5-villages-and-road-links) Villages and road links | design first |  | Villages and the roads between them on province maps | large | terrain regional adapters; `overlays`; new `village` rows |
| [I4](i-map-content.md#lw-i4-land-use) Land use | ready |  | Fields and pasture round towns on the map | medium | terrain `planet_cover`, `map_cover`; a file history hands over |
| [I11](i-map-content.md#lw-i11-names-of-natural-features) Names of natural features | ready |  | Mountains, seas and forests with names given by the peoples that settled them | large | new `features`, `carry_features`; `names`, `overlays`, `scenario_files`, `step` |
| [I6](i-map-content.md#lw-i6-rivers-as-features) Rivers as features | blocked | river identity in terrain | Rivers that are things with a name | medium | terrain `planet_features`, `planet_waters`, regional levels |
| [I8](i-map-content.md#lw-i8-town-maps) Town maps | design first | D3, I5 | A map of a town with its offices and quarters | large | terrain local level; `pages` |
| [G7](g-knowledge-and-play.md#lw-g7-legends) Legends | design first | G2 | What people believe against what is true; prophecies | medium | `tellings`, `scenario_files`, `pages` |
| [C6](c-names-notes-search.md#lw-c6-ages-and-festivals) Ages and festivals | design first |  | Ages of the world, local festivals, moons | medium | `calendars`, `event_days`, `application/pages` |
| [J2](j-world-extras.md#lw-j2-deities) Deities | ready |  | Gods with domains, generated or set | small | `faith`, `scenario_files`, `pages` |
| [J4](j-world-extras.md#lw-j4-custom-fields) Custom fields | ready |  | A number painted over the world that overrides can read | medium | `overrides`, `world`, `overlays` |
| [J1](j-world-extras.md#lw-j1-orders) Orders | design first |  | Guilds, knightly orders, cults | medium | new module after the step; `pages` |
| [J3](j-world-extras.md#lw-j3-monsters-and-danger) Monsters and danger | design first |  | Monsters, lairs and how dangerous a land is | medium | new module after the step; `cards` |
| [J5](j-world-extras.md#lw-j5-items) Items | design first | D1 | Famous things and who has them | medium | new module after the step; `pages` |
| [J11](j-world-extras.md#lw-j11-handouts) Handouts | design first | G2 | Maps and chronicles to hand out, wrong where their maker was | medium | `player_export`, terrain parchment theme |
| [J12](j-world-extras.md#lw-j12-exports-for-play) Exports for play | design first |  | Player pages and maps as files for the campaign site and the table | medium | `player_export` |
| [B11](b-history-engine.md#lw-b11-world-fullness) World fullness | design first |  | A fuller or emptier world | medium | `people`, `application/build` |
| [K4](k-shaping-tools.md#lw-k4-draw-again) Draw again | design first | F3 | Another result for one event, the rest unchanged | medium | `domain/chance`, `scenario_files`, every draw |
| [K6](k-shaping-tools.md#lw-k6-situations) Situations | design first | E3, E4, K5 | "A fallen empire with quarrelling heirs here" as one entry | large | `scenario_files`, `authored`, `fates` |
| [K7](k-shaping-tools.md#lw-k7-tones) Tones | design first | B11 | "Warring states" as one setting for the whole world | small | `scenario_files`, `settings` |
| [D4](d-persons.md#lw-d4-great-persons) Great persons | postponed | D1 | Conquerors and prophets | medium | `authored`, `levers`, `record`; until offices and reigns are read in play |
| [K8](k-shaping-tools.md#lw-k8-goals) Goals | postponed | F3, K4 | A state wanted at a date, tried several times | large | until a century of an edit is previewed in minutes (B12) |
| [I9](i-map-content.md#lw-i9-fields-and-parcels) Fields and parcels | postponed | I5 | Single fields round villages | medium | whether wanted: the owner |
| [K9](k-shaping-tools.md#lw-k9-draft-builds) Draft builds | postponed |  | A quick rough history to try an entry on | large | research first; whether wanted: the owner |
| [I10](i-map-content.md#lw-i10-battle-maps) Battle maps | postponed |  | A battle map of any spot | large | until a campaign asks for one |
| [J6](j-world-extras.md#lw-j6-resources) Resources | postponed |  | Ores, salt and timber where geology puts them | large | research first |
| [J8](j-world-extras.md#lw-j8-heraldry) Heraldry | postponed |  | Coats of arms | medium |  |
| [J9](j-world-extras.md#lw-j9-languages) Languages | postponed |  | Languages and who understands whom | large | research first; may be too much for the table |

## Order of work

Play comes before more rules
([outside view](../../../research/living-world/2026-12-03-outside-view-on-the-living-world.md)).

1. **A rehearsal at the table,** at any time and with no package. It is prepared and needs the
   owner: 45 minutes of play on Derirwick, a town picked without choosing, writing down every
   question the build could not answer. That list reorders all that follows. The campaign is
   `artifacts/aethelara/derirwick.campaign`, its history and pages are in
   `artifacts/research-notes/review-seventh-2026-12-20/rehearsal/`.
2. **The next slice of play:** G5.
3. **Speed,** beside it: B12. One century of an edit previewed in under a
   minute makes draw again, goals and edits in play practical.
4. **What a game master reads at the table:** D3, G2, I7, J7, I12.
5. **The first shaping tools:** K1, E4, K3.
6. **What changes the century step:** E3, then K5; for persons, after D3, one dated causal
   path (a succession, a launch, the arrival at a warded town) with F1, then D1.
7. **The rest** as its "After" allows: F3, H1 and H2, G3, I4, I5, G7, C6, I8, I11, track J,
   K4, K6, K7, B11.
8. **Postponed,** each until what its row or section names.

F1 as specified needs the rulers of D1, and G3 needs F3 and D3: take those first.

**Before a campaign is called a real one,** two decisions of the owner have to be built,
because each changes every history
([what identifies a thing](../../../research/reviews/2026-12-21-outcome-of-the-development-review.md#what-identifies-a-thing),
[how far a kingdom rules](../../../research/reviews/2026-12-21-outcome-of-the-development-review.md#how-far-a-kingdom-rules)). They have
no package yet and stand in the [TODO](../../../../TODO.md): a town keyed by the
level-30 cell of its node, without a year, which G3 needs too, and a kingdom that rules no place beyond its limit.

## Done means

- The gate is met and its numbers are in the commit message; the checks of the root
  [AGENTS.md](../../../../AGENTS.md) pass.
- An algorithm identifier is bumped when outputs change. A package that bumps one runs the
  [figures report](../../../../benchmarks/history_reference/README.md#the-figures-report)
  against the commit before it. The message carries its tables, the figures the section said
  would move and which way, and a line on each other figure that shifted by more than two.
  The report fails nothing; the tests of the exact promises do.
- In the same commit the row moves from the board to the list below, the section is removed,
  and what lasts of it stands in the [data model](../data-model.md), the
  [rules](../rules.md), the [scenario](../scenario.md) or the
  [guide](../../../world-history.md). Follow the
  [checklist of the main plan](../../README.md#keep-this-plan-current).

## When several sessions work at once

The root [AGENTS.md](../../../../AGENTS.md) has the rules. This track adds:

- **Shared documents.** The orchestrator also keeps this board and the kinds tables of the
  data model.
- **A frozen copy** is needed when another session works on `history/` or on the terrain
  layers: a history build fingerprints both.
- **Memory.** A harness comparison or a test file needs 4,000 MB free, a whole history or
  the reference planet's mesh 8,000.
- **One planet.** A gate compares histories of one planet build. The reference histories
  stay on the build they were made on; a package that needs the current planet says so.
- **Brief.** One outcome, the counterexample that must fail, the gate and the files. A
  contract is better handed over as a failing test than as prose.
- **Review.** A change of a rule or a promise gets a review that tries to break it: an input
  and what the record must then show, written before reading the code; then two to five
  mutants made by hand (remove the protection, apply it to the neighbour, extend it by a
  year). A test that passes on a mutant is a finding.

## Built

| Package | Title | What it gave | Contract |
|---|---|---|---|
| A0 to A3 | Foundations | identities, dates, rows, chance; the scenario; the build folder | [data model](../data-model.md), [scenario](../scenario.md) |
| B0, R10 | Reference harness, figures report | a ported rule against the prototype; a rule before and after a change | [harness](../../../../benchmarks/history_reference/README.md) |
| B1 to B8 | The rules of a century | people, kingdoms, relations, towns, wars, faith, unions, division | [rules](../rules.md#one-century-in-order) |
| B9a to B9c, R4, R11 | The step, the dating, `history build` | a whole history in half an hour; each value of a century set once | [rules](../rules.md#one-century-in-order), [dates](../data-model.md#dates) |
| B10, R1 | Facts of state | who holds what, ended with the thing | [kinds](../data-model.md#kinds) |
| C1 to C5, R3 | Names, pages, search, calendars | a history that reads like linked notes | [names](../data-model.md#names), [text](../data-model.md#text-and-links), [search](../data-model.md#search) |
| D2 | Residents | everybody in a town on a date, with family and trade | [rules](../rules.md#residents) |
| E1, R5, R6 | Authored events, overrides, fates | points that must happen, and what became of them | [scenario](../scenario.md#events) |
| E2, R8 | Wards | a town spared listed harms, each judged on its day | [scenario](../scenario.md#wards) |
| F0 | Spans of wars | the days of every war, its battles and sieges | [rules](../rules.md#the-plan-of-a-war) |
| G0, with F2 | Campaign and forecast | the day of play and what is to come, which can be changed | [rules](../rules.md#the-day-of-a-campaign), [campaign](../data-model.md#campaign) |
| G1, R2, R7, R9 | Knowledge and the player version | only what the party may know, in files and on the map | [rules](../rules.md#knowledge), [files](../data-model.md#the-player-version) |
| G3, step 1 | What was shown | a journal, and accounts that never change | [campaign](../data-model.md#campaign) |
| G6, with the hooks of G4 | Local events | 66 cards offered where they fit, and your own | [guide](../../../world-history.md#local-events) |
| H0 | Several races, on the prototype | the formulas of H1 and H2 | [report](../../../research/living-world/2026-11-19-several-races-in-one-history.md) |
| I1, I2 | Land cover, symbols and trees | cover that keeps its tone when zoomed; trees that stay in place | [ADR-0168](../../../adr/0168-land-cover-is-a-derived-layer-of-continuous-fields.md), [ADR-0169](../../../adr/0169-instances-stand-on-nested-world-fixed-cells.md) |
| I3 | Overlays and the political theme | a history seen on every map | [ADR-0171](../../../adr/0171-overlays-labels-and-history-themes-above-the-map-themes.md) |
| I6 but rivers | Natural features | seas, ranges, forests with a fixed identity | [data model](../data-model.md#natural-features) |
| K1, the tests | Tests on a town | what the finder will ask with | [guide](../../../world-history.md#the-tests) |
| K2 | What changed | two builds compared row by row | [guide](../../../world-history.md#compare-two-builds) |

Folded into others: F2 into G0; the hooks of G4 into G6 and its prophecies into G7; J10
(moons) into C6.
