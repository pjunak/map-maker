# Track F: time

Finer time, the present, and changing history from a point
([ADR-0160](../../../adr/0160-centuries-decades-refined-time-and-one-standard-calendar.md),
[ADR-0161](../../../adr/0161-one-loop-per-century-over-snapshots.md)).
[Board](README.md#board)

## LW-F1: Refinement

- **Checked 2027-01-01:** right. The plans are in `Work.plans`, and `spans.plan` already takes an
  authored battle or siege that no caller gives it. To add: `refine` after the last dating in
  `step.py` with its line in `WRITERS`; children are parts of their war (`part_of`), so a
  campaign's shift moves them without more work.
- **After:** LW-D1 (`reigns.ruler_at`, `attach_rulers`).
- **Read:** [the plan of a war](../rules.md#the-plan-of-a-war) and `pipeline/spans.py`;
  [data model](../data-model.md) (the record, kinds); "In the record" of
  [LW-D1](d-persons.md#in-the-record); [scenario: events](../scenario.md#events); the
  prototype in `artifacts/research-notes/living-world-refinement/` (untracked).

The rules have dated every war, its results and its sacks from its plan. A stage
`refine` at the end of each century step, before `attach_rulers`, writes the child
events inside each war's span, its battlefield sites and the authored battles and
sieges. It re-dates nothing, reads the plans the rules made in the step and the
century's rows, and writes no state. It runs at build time because the plans and ways
exist only in the step; the rows are few (184 a century on the reference history, 338
after the year 2000).

### The rows

- **`campaign`,** one per campaign of the plan: start and `lasts` from the plan;
  `where`: `at` the attacker's capital for the first, else the place it sets out from;
  `who`: the attacker (`attacker`), the defender (`defender`), the target (`target`);
  `part_of` the war. A war without an act and a raid have none.
- **`battle`,** one per battle of the plan: `where` its place with `at` its battlefield
  site; `who`: the attacker, the defender and, when the defender is a kingdom with a
  house that day, its ruler (`defender_ruler`, from `reigns.ruler_at`); `part_of` its
  campaign (a raid's: the raid); `outcome` `{"winner": "attacker" | "defender", "how":
  "won"}`. `attach_rulers` then adds the attacker's ruler as `ruler`: the rulers command.
- **`siege`,** one per siege of the plan: `where` `at` the stronghold or town; `who`:
  the attacker, the defender, the place (`target`) and the defender's ruler as for a
  battle; `outcome` with `how` `stormed`, `surrendered`, `taken` or `held`.
- **Storm:** a `siege` of one day, `how` `stormed`, for each sack row the war's rule
  dated as a town on the way: it starts the day before the sack, at that town, and
  belongs to the campaign holding that day. The army is not held up by it.
- Identities: `ids.child_key`. A child has no `effects` and no `caused_by`
  (`part_of` links it); levers stay with the war and its results. Importance and
  secrecy are written as 0; the knowledge tables give them.
- **Battlefield site:** an entity `site` with `sub_kind` `battlefield`, born at the
  first battle of the war at its place, identity `ids.generated("site", year, cell,
  counter)` (the counter in the order of the battles' identities when two sites begin
  in one cell in one year), `attrs`: `ground` (`landing`, `pass`, `crossing`, `border`,
  `field`, `authored`) and `battle` (that first battle). A war that fights twice at one
  place uses one site.
- **Authored battle or siege:** the stage writes its row: the scenario's event with
  `origin` `authored`, its sides in the war's roles, `part_of` the campaign that holds
  it, or null when it stands alone; a battle gets a battlefield site like a generated
  one. Its levers act as those of any authored event.

```json
{"id": "event-4q2m8c0vh7tz", "kind": "battle",
 "start": {"year": 1954, "day": 85, "precision": "day"}, "lasts": {"days": 1},
 "where": {"lon": 80.8, "lat": 11.025, "cell": "12/…", "at": "site-k3v9m1x0r6cw"},
 "who": [{"id": "kingdom-…", "role": "attacker"}, {"id": "kingdom-…", "role": "defender"},
         {"id": "person-…", "role": "defender_ruler"}, {"id": "person-…", "role": "ruler"}],
 "caused_by": [], "part_of": "event-…", "effects": [],
 "outcome": {"winner": "attacker", "how": "won"},
 "origin": "generated", "importance": 0, "secrecy": 0}
```

### On demand

- `reign` rows: `refine.reigns_of(kingdom, start, end)` makes one per reign of LW-D1's
  `reigns.of_house` that meets the period: key `child_key("reign", ruler, cell, 0)` with
  the ruler's identity as parent and the cell of the capital; start and end at precision
  `day`; `where` `at` the town whose `capital_of` fact holds the kingdom at the reign's
  start; `who`: the ruler (`ruler`), the kingdom (`kingdom`), the house (`house`);
  `origin` `derived`. A freeze stores one as any row.
- `refine.army_at(war, date)`: the army's place on a date, from the war's children: an
  act's place while it lasts; between two acts along the great circle by time; the last
  place between campaigns; none before the start or after the end.
- `map-maker history refine BUILD --where LON,LAT,KM --from DATE --until DATE
  [--campaign DIR] [--output FILE]` writes JSON Lines, sorted by start: every event
  whose place, or for a war any child's place, lies in the circle and whose span meets
  the period, with its children; and the `reign` rows of every kingdom that held land in
  the circle in the period. With `--campaign` stored rows win (LW-G3). DATE is `YEAR` or
  `YEAR/DAY`. Nothing is written into the build.

### Settings

`REFINE` (true) in the group `refine`; false leaves out the stage.

### Build

- `history/domain/record.py`: `Event.outcome` exists as a free mapping for authored events;
  `winner` and `how` of a battle or siege in `schemas/history/record-v1.schema.json`.
- `history/pipeline/refine.py`: `child_rows(war, plan, sacks)`, `storms(...)`,
  `battlefields(rows)`, `authored_rows(...)`, `refine_century(rows, wars, plans, before,
  after, scenario) -> rows` (the stage); `reigns_of(...)`, `army_at(...)`.
- `pipeline/step.py`: the stage before `attach_rulers`, left out when `REFINE` is false.
- `history/application/refine.py` and the command `map-maker history refine`.
- `tests/test_history_refine.py`.

### Gate

- **Synthetic,** on the fixtures of `tests/test_history_spans.py`: one campaign row per
  campaign and one battle or siege row per act, at the plan's days; one storm per sack of a
  town on the way, the day before it; one site per place per war; the identities of
  `child_key`; an authored battle with `part_of` its campaign, or null when it stands alone.
- **The reference world, as a recorded run** (both worlds, with the counts in the
  commit message):
  - built with `REFINE` true and false, every snapshot file and every row other than
    children, sites and authored battles and sieges is identical; the number of `sack`
    rows is the same;
  - every child lies in its war's span and every generated battle and siege within
    `FORT_WAY_KM` of its way; the last battle or siege of every war is won by its winner;
    a yielding has no child; a raid that ended at a stronghold that held ends with that
    siege; every row starts no earlier than each of its causes, and no earlier than the
    end of a cause that is a war;
  - two builds, and a build continued from 1500, give identical files; `refine` gives
    the same bytes twice and the same rows for a war whatever circle and period selected
    it.
- **Figures** against the prototype (first world, 200 to 3000):

  | Figure | Earth | Prototype | Band |
  |---|---:|---:|---:|
  | Wars with 2+ battles and sieges: battles (mean; median; 9 in 10 at most) | 2.16; 2; 4 | 1.76; 2; 3 | 1.5 to 2.3; 2 |
  | The same: sieges, storms included | 1.24; 1; 3 | 1.00; 1; 2 | 0.8 to 1.4; 1 |
  | Sieges of strongholds and targets, days (quartiles) | 16, 47, 127 | 16, 50, 165 | within a third of 16, 47, 129 |
  | Wars that fight, in one season; two; three, % | | 88.9; 9.9; 1.2 | 80 to 93 for one |
  | Wars shortened to end in their century, % | | 0.3 | under 1 |
  | Raids with a siege, %; raid days (quartiles) | | 68.5; 17, 24, 32 | |
  | Rows a century: campaigns, battles, sieges, sites | | 38.3, 45.1, 58.9, 41.8 | |

  Earth's column is the Wikidata table of wars of one to three years with two or more
  battles and sieges (165 wars, 800 to 1650); the generated wars are selected the same
  way. 16, 47 and 129 are the quartiles of the siege setting. The prototype rebuilt
  march ways from the towns, so the port's counts may differ; its per-war figures must
  fall in the band.

### Leave out

A map of a battle (LW-I10); names of battles beyond C1's patterns; anything that
changes a date.

## LW-F3: Continue from a century

- **Checked 2027-01-01:** right. `continue_from` in `application/build.py` copies and verifies the
  centuries and is tested; missing are the command, the comparison of the two scenarios and the
  report of what an edit changes. Continuing from a campaign's present is LW-G3, step 2.
  To add to the gate: nothing compares the parent's algorithms with the tool's today, so a
  parent made by an older rule is continued without a word; it must be refused or named.
- **After:** nothing open.
- **Read:** [data model, the build on disk](../data-model.md#the-build-on-disk).
- **Build:** `map-maker history continue BUILD --scenario FILE [--from YEAR]
  --output DIR`: compares the build's resolved scenario with the new one, finds the
  earliest year an entry changes, starts from the snapshot before it, and names the
  parent in the manifest. `--from` may only move the start earlier. It prints the
  summary of fates as `history build` does; the fates of the centuries taken
  from the parent are found by the entries' identities.
- **Gate:** an unchanged scenario gives a build with identical hashes; an event
  added in 1840 leaves every file up to 1800 identical; the report of the reference
  world says how many people keep their kingdom a century and five centuries after
  an edit, near it and far from it.
- **Leave out:** merging two edited builds.
