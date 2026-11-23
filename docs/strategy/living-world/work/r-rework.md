# Track R: rework

Debts in what is built, and what the decisions on the game master's tools
([ADR-0172](../../../adr/0172-entries-have-an-order-and-report-their-fate.md) to
[ADR-0175](../../../adr/0175-tools-that-shape-a-history-write-the-scenario.md)) ask of
it. **Rework comes first:** while a package of this track is not done, no package of
another track is started.

A package here names the packages it reworks. Their rows on the board say `done;
rework Rn` and their sections begin with a Rework line; both are removed when the
package here is done. Each package also corrects the
[history guide](../../../world-history.md) where it says otherwise.
[Board](README.md#board)

## LW-R1: Facts of ended kingdoms

- **After:** LW-B10. Reworks LW-B10.
- **Found:** on the whole history of the reference world a kingdom that ended about
  2461 is still overlord to 38 kingdoms and holds to its faith at 3000. Facts of state
  with an ended thing as subject or object stay open. The two seen are `overlord`,
  which the relations write (LW-B3), and `creed`, which the faith writes (LW-B6).
- **Read:** [LW-B10](b-history-engine.md#lw-b10-facts-of-state);
  [data model, kinds](../data-model.md#kinds); `history/pipeline/state_facts.py` and its
  check.
- **Build:** when an entity ends, every open fact of state that names it as subject or
  object ends on that date, by the event that ended it. Facts of origin (who founded,
  who built) stay. The fix is made once, where an entity's end is recorded, not in
  each rule. The check that replays the facts refuses an open fact of state on an
  ended thing. `state-facts` is bumped. The report lists, for the data model, which
  predicates are facts of state.
- **Gate:**
  - synthetic: a kingdom with a client, a faith and a capital ends; each fact ends at
    its end;
  - the whole history of the reference world, as a recorded run: open facts that name
    an ended thing, per predicate, before and after (after: none); the replay gives
    every snapshot; every snapshot file is byte-identical to the build before;
  - the page of the kingdom that showed it names no client and no faith after its end.
- **Leave out:** facts that overlap inside one century (a limit of LW-B10).

## LW-R2: One importance

- **Status:** design first. **After:** LW-G1, LW-C5. Reworks the rules that write a
  fixed importance (LW-B4, LW-B5, LW-B6, LW-E2) and its readers (LW-C3, LW-C5, LW-G1).
- **Found:** the rules write a fixed importance per kind (a town 0.3, a conquest 0.6, a
  faith's founding 0.9, a sparing 0.3; unions and risings write 0). The knowledge
  tables hold the real one. Pages read the tables'; the search index stores the
  record's; `--least-importance` compares the tables' value on pages and the record's
  in search.
- **Settle:**
  - whether a generated row carries an importance at all, and what an authored row's
    own importance means beside the tables';
  - one function that pages, search, `know`, the player export and
    `--least-importance` read;
  - what the index stores when importance depends on the date (a town by its people);
  - which identifiers are bumped, and that nothing but the importance of rows changes.

## LW-R3: Pages and search, leftovers

- **After:** LW-C2, LW-C3, LW-C5. Reworks them.
- **Read:** their sections; [data model, names](../data-model.md#names) and
  [text and links](../data-model.md#text-and-links); `history/pipeline/pages.py`,
  `adapters/pages.py`, `adapters/index.py`, `adapters/build_files.py`.
- **Build:**
  1. An ended thing is ranked in lists by its importance when it was greatest, not by
     its importance now, which is nothing: the great kingdoms of the past lead a list.
  2. The indexes by kind, by kind of event and by century are split so that no page
     passes 1 MB, under a head page that links the parts.
  3. A renaming inside history is followed: a `named` fact gives the name from its
     date on, in pages and in search, in the order of the data model's lookup.
  4. One reader of a century's rows without its snapshot, used by the index and the
     pages; one function for an event's end and one for its title, used by both.
- **Gate:**
  - a test for each of the four;
  - the pages of the whole history of the reference world, as a recorded run: time and
    peak memory within a tenth of 8.0 minutes and 2.7 GB; no broken link; the largest
    page, in the commit message;
  - `find` gives the same rows as before for the queries of LW-C3's gate, and finds a
    renamed thing by its old and its new name.
- **Leave out:** who gave a name, which the record does not hold.

## LW-R4: The step, leftovers

- **After:** LW-B9c, LW-E1. Reworks LW-B9a, LW-F0.
- **Read:** `history/pipeline/world.py` (`schedule`, `KEPT_SCHEDULES`);
  [LW-F0](f-time.md#lw-f0-spans-of-wars), "Time".
- **Build:**
  1. `World.schedule` forgets the schedule of the year it has just drawn once four
     later centuries are kept, and the next read fails. Fix: keep the schedule in use.
  2. Wars shortened to end in their century are 0.9 % on the whole history (24 of
     2,773) but 10 of 95 in the century to 1600 of the run with authored events of
     LW-E1's gate, against 2 without them. Find the cause. A defect is fixed, with the
     identifier bumped; a consequence of the entries is written into LW-F0's section.
- **Gate:**
  - a test that steps an early century after later ones in one world;
  - the century to 1600 of that run measured again, with the cause in the commit
    message;
  - where no rule changed, the reference centuries 100 to 600 are byte-identical to
    the build before.

## LW-R5: Fates and precedence

- **Status:** design first. **After:** LW-E1, LW-E2. Reworks them.
- **Read:** [ADR-0172](../../../adr/0172-entries-have-an-order-and-report-their-fate.md);
  [LW-E1](e-authored-history.md#lw-e1-authored-events) and
  [LW-E2](e-authored-history.md#lw-e2-wards), "As built";
  [data model, the build on disk](../data-model.md#the-build-on-disk);
  `history/pipeline/authored.py` (`check`, `Century`, the fit), `levers.py`, `wards.py`,
  `relations.py` (how forced relations are applied), `domain/overrides.py` (`Resolver`),
  `pipeline/world.py` (`settings_at`), `step.py`, `adapters/build_files.py`,
  `application/build.py`.
- **Found:** an authored event has a fit note and nothing else says what became of an
  entry. A ward's fit covers only its first century. Three things are dropped silently:
  - of two forced relations on one pair of kingdoms, the later in the step's list wins
    (relation effects, then unions of clients, then the outcomes of risings);
  - `allied` or `neutral` set between two kingdoms the rules put in one bloc is not
    applied: the relations rule sets a stance only between two crowns;
  - a rising set for an area acts on nothing when no client in it has an overlord.
- **Order:** two packages, this one first. [LW-R6](#lw-r6-entries-that-start-inside-a-century)
  writes its notes into these fates and needs nothing else from here; this package
  writes `whole_century` where LW-R6 will be exact. Both change `authored.py`,
  `wards.py` and `step.py`, so one is built after the other.

### The file of fates

`fates.jsonl` in every century folder, beside `events.jsonl`, listed among the century's
files in the manifest and hashed like them; empty in a century no entry acts in. One
row per entry and century its years touch, in the canonical form of the record's files,
sorted by `entry.in`, then `entry.at`. The file is per century, not per build, because a
continued build copies its parent's centuries and a century's files are compared byte
for byte.

```json
{"entry": {"in": "scenario", "at": "/events/3", "id": "event-the-quiet-ward", "kind": "custom"},
 "rank": "scenario", "from": null, "century": 900, "share": 1.0,
 "fate": "in_part", "fit": {"score": 0.25, "text": "..."},
 "notes": [{"code": "whole_century", "part": 0, "text": "...", "by": null,
            "where": "town-g104rprpjz48", "when": {"year": 900, "precision": "century"}}]}
```

- `entry`: the document (`scenario`, the build's resolved scenario), a JSON pointer into
  it (`/events/3`, `/overrides/0`, `/events/2/lead_up/overrides/1`), the identity if the
  entry has one, and its kind (the event's kind, or `override`).
- `rank`: `campaign`, `scenario`, `situation`, `tone`, `goal` or `card` (ADR-0172);
  `scenario` today. `from`: the situation or tone that expanded into this entry (null
  today).
- `share`: the part of the century the entry's years cover (an instant: 0).
- `fate`: `honoured`, `in_part`, `overridden` or `not_reached`, in that century.
- `fit`: that century's fit note (null for an override).
- `notes`: why the fate is what it is. Each has a code from a fixed list, the part it
  concerns (an effect's index, or an override's setting), words, `by` (the entry that
  won, written like `entry` with its `rank`), `where` (an identity or a position) and
  `when` (a date).
- Codes: `whole_century`, `not_held`, `missed`, `found_nothing`, `narrower_scope`,
  `later_entry`, `against_setting`, `harm_without_rule` (a listed harm no rule makes
  yet: `flood`, `eruption`, `earthquake`, `sea_wave`). Reserved for LW-R6:
  `century_mean`, `held_longest`, `outlived`, `let_through`, `caused_late`. Reserved for
  a campaign: `to_settle` (a contradiction after its present, ADR-0172 item 8).

### What each fate means

Each part is checked on the century's outcome:

| Entry or lever | `honoured` in a century when | `in_part` when | `not_reached` when | Fit of the century |
|---|---|---|---|---|
| `union` | every settled kingdom with its heart in the circle ends the century in the unifier's realm (`merge` false: as its client) | some do not, each named (`missed`) | — | the share of the circle's people that the rules' own merge, run once more without the union, gave the unifier's realm |
| `client_rose`, `province_rose` | the kingdom it names, or every one in its area that could rise, rose with the outcome set or drawn | — | its area held none that could rise (`found_nothing`) | the rule's chance of each rising, as now |
| `court_converted` | the court's creed at the century's end is the faith | — | — | 1 where the court's own choice was the faith, else as now |
| `relation` | the pair stands at the century's end as set | it does not (`not_held`: `allied` inside one bloc) | — | 1 where the rules had it without the entry, else 0, as now |
| `belief` (its first century) | always | — | — | as now |
| `strength`, `people`, `harvest` | always | — | — | 1 |
| `protect` | every listed harm the rules brought on the town was turned away | — (LW-R6 adds `let_through`) | — | with `size_band`: `1 / (1 + harms turned away + sizes the band moved)` in that century |
| `size_band` | the town's size at the century's end lies in the band | — | — | the ward's, above |
| a setting of an override | it gave the value wherever the rules read the setting in its scope | another override or an event won in part of its scope | no place or kingdom of its scope was read (`found_nothing`) | none |

- **Folds.** In a century an entry folds its parts (effects; a built-in kind's outcome;
  an override's settings): all `honoured`, all `overridden` or all `not_reached` give
  that fate, anything else `in_part`. In the build it folds its centuries: `overridden`
  or `not_reached` if so in every century, `honoured` if every century is `honoured` or
  `not_reached`, else `in_part`. Its fit in the build is the mean of its centuries'
  fits weighted by `share` (an instant: its one century).
- **Whole centuries.** An entry whose years start or end inside a century in which it
  acts on all of that century is `in_part` there with `whole_century`: a ward's harms
  and band, a strength, a relation or a court held in the century of its end, a
  rising in a later century, an override's settings. A union is exact (its wars and
  its break are dated in its years), and so are `people`, `harvest` and `belief`.
  LW-R6 replaces the note.
- **The fit leaves the record.** An authored row no longer carries `fit`, and a
  scenario's event no longer takes one. The fit is worked out in every century an
  entry acts in; today `Century._fit` keeps only the first.

### Precedence

- **Ranks today** are the scenario's entries and the rules. An entry wins over the
  rules, and its fit says how far the rules supported it. No entry is `overridden` by
  a rank yet; an override can be, by another override.
- **Two overrides.** Wherever a rule reads a setting (a kingdom's heart, a node for
  `DIVISION`, the world), the narrower scope wins, then the later entry, as now. Every
  override that holds there and loses gets `narrower_scope` or `later_entry`, naming
  the winner; a world-wide override loses only to a later world-wide one. An override
  that wins nowhere it is read in a century is `overridden` there, naming the winner
  it lost to most often.
- **An event and an override** never contradict: the event acts on the things it
  names, the narrowest scope there is. Where an event forced what a setting of an
  override governs, inside its scope, the override is `in_part` there with
  `against_setting`, naming the event, the kingdom and the century:

  | Event | Settings it takes from the rules |
  |---|---|
  | `client_rose` (`must`) | `REVOLT`, `REVOLT_KM`, `REVOLT_FAITH`, `REVOLT_FREE` at each client that rose |
  | `province_rose` (`must`) | `RISE`, `RISE_WINS`, `RISE_KM` at each province that rose |
  | `union` | `DIVISION` in its circle; `RISE`, `RISE_KM` at its provinces; `UNION_BREAKS` at its kingdom; with `merge` false `ANNEX`, `ANNEX_P`, `ANNEX_KM`, `ANNEX_FREE` at its clients |
  | `relation` `client` or `free` | `REVOLT`, `REVOLT_KM`, `REVOLT_FAITH`, `REVOLT_FREE`, `ANNEX`, `ANNEX_P`, `ANNEX_KM`, `ANNEX_FREE` at its target |

- **Two events** (a ward is an event) contradict when they claim one thing in one
  century with different values; equal values agree.

  | What is claimed | Claimed by | Value |
  |---|---|---|
  | a kingdom's overlord | `relation` `client` (its target) and `free`; `client_rose` (each that rises); `union` with `merge` false (each kingdom of the circle) | the overlord, none, or the rising's outcome (`client`, `overlord` or drawn) |
  | the stance of two kingdoms | `relation` `hostile`, `allied`, `neutral`; `relation` `client` and a union of clients | the relation, or `bloc` |
  | the realm of a settled kingdom | `union` (each with its heart in the circle); `province_rose` (each that rises) | the unifier, or the rising's outcome |
  | a court's creed | `court_converted` | the faith |
  | a place's faith, in the century of its start | `belief` | the faith |
  | a town's size | `size_band` | the band; two bands that meet agree, and the town keeps both |

  - **By the document** (`check_scenario`, before the build): both name the thing by
    identity or by the same position (`holds`), or for `belief` by circles, cells or
    regions that meet, and their years meet. The build is refused, naming both
    entries, the thing and the years. Bands that do not meet move here from
    `Wards.of`.
  - **In a century**, once selectors are resolved and risers found: the build stops,
    naming both entries, the thing (the kingdom, pair, court, place or town) and the
    century. This replaces the order of the forced relations.
  - A ward claims harms on its town. No built entry sets a harm on a town, so a ward
    contradicts nothing yet; a disaster set by hand (LW-E3) and a doom (LW-K5) will
    claim one. Two wards on one town agree, and their harms add up.
- An entry no rule can honour, with no rival, still stops the build (ADR-0159).

### The summary and the pages

`history build` and `history continue` print, after the manifest, from the fates of
every century of the build and its resolved scenario; for example:

```text
Fates of 4 entries over 5 centuries (fates.jsonl in each century):
  honoured 2, in part 1, overridden 0, not reached 1; outside the built years 0
  in part      /events/0 event-the-long-war: honoured in 1 of 3 centuries; 1500: its strength counted from 1401, though it starts in 1410 (whole_century) (+1 more)
  not reached  /overrides/1: no kingdom's heart lay in its circle, 1500 to 1900 (found_nothing)
  notes on honoured entries: against_setting 1
```

- One line per entry that is not `honoured`: its fold, its first note, `(+n more)`.
  Per code, the count of notes on honoured entries. Entries of the scenario whose
  years lie wholly outside the built centuries are counted as outside the built years.
- An authored event's page says under its lead "Fate: honoured in all 5 centuries it
  acted in; fit 0.42." or "Fate: in part, honoured in 4 of 5 centuries: <first note>.
  Fit 0.42.", linked to its section of a new page `fates.md`. That page, linked from
  the index, lists every entry in document order with its fate, fit and a table of its
  centuries (century, share, fate, fit, notes).
- The player export copies no fates file, and its pages show no fate.

### Ranks to come

They enter as rows of this file and change nothing in it:
- a campaign's entries (shown, frozen, logged, the edits of its forecast) with `in`
  `campaign` and a pointer into the campaign's files;
- a situation's or a tone's entries with `rank` `situation` or `tone` and `from`;
- a goal with `rank` `goal` in the century of its date, `honoured` or `not_reached`,
  its fit how near it came;
- a card offered or pinned with `rank` `card` (a card played belongs to the campaign).

An entry that gives way to a higher rank is `overridden` or `in_part`, with `by`
naming the winner and its rank, `where` and `when`.

### Building fates

- **Build:**
  - `domain/fates.py` (new): `Rank`, `Fate`, `EntryRef`, `Note`, `FateRow`; `Fit` moves
    here from `domain/record.py`; `fold_parts`, `fold_centuries` (fate and weighted fit).
  - `pipeline/fates.py` (new; stage `history.fates`, `fates@1`, recorded in every
    century): `Ledger`, one per century, holding the acting entries with their shares,
    each part's fate and notes and the overrides' decisions; `rows()`; `whole_century`
    from an entry's years.
  - `domain/overrides.py`: `Resolver.decide` gives the value with the winning override
    and those that held there and lost. `pipeline/world.py`: the world-wide overrides'
    winners per setting in a century, beside `settings_at`. `authored.Overrides.local`
    and `divided` hand their decisions to the ledger.
  - `pipeline/authored.py`: `check` refuses contradictions by the document;
    `Century.claim(thing, value, entry)` stops on one in a century, called where
    relation, union and outcome pins, creeds, beliefs and bands are made; `settle`
    checks the outcomes at the century's end by the table; fits in every century
    (`fit_union` from the merge without the union); `against_setting` from the forced
    decisions; `event_row` without `fit`.
  - `pipeline/wards.py`: `Wards.of` no longer checks bands; the ward's parts and its fit
    per century; `harm_without_rule`.
  - `pipeline/step.py`: the ledger in `Work`; the merge run without the union where a
    union acts (it takes under 0.1 s); `Work.century()` adds the fates; a century
    without kingdoms writes the fates of its people and harvest entries.
  - `domain/state.py`: `Century.fates`. `adapters/build_files.py`: `FATES` among
    `CENTURY_FILES`. `adapters/record_files.py`: writing and reading fate rows; the
    authored row loses `fit`, and so does an event in `adapters/scenario_files.py`.
  - `application/fates.py` (new): `summary(build)`; `cli.py` prints it after
    `history build` and `history continue`.
  - `pipeline/pages.py`, `application/pages.py`: the fate line and `fates.md`. The player
    export (`pipeline/player.py`, `adapters/player_export.py`) leaves fates out.
  - Schemas: `schemas/history/fates-v1.schema.json` (a row); the build schema lists
    `fates.jsonl` among a century's files; the record and scenario schemas lose `fit`;
    versions as [`schemas/README.md`](../../../../schemas/README.md) says. `authored@2`.
  - Documents: the guide (fates, the summary, `fates.md`, what stops a build), the
    scenario document (fate instead of fit, precedence, contradictions) and the data
    model (the build on disk, the authored event, the fate row).
- **Gate:**
  - tests on the synthetic world: every row of the table of fates and the folds; two
    overrides of one scope (the earlier `overridden` where they meet); a circle inside
    a world-wide override (the world one `in_part`, the circle `honoured`); a circle
    with no kingdom (`not_reached`); a client set to rise inside an override of
    `REVOLT` 0 (the override `in_part`, naming the event); `allied` between kingdoms the
    rules put in one bloc (`in_part`, `not_held`); an area rising with no client
    (`not_reached`); every row of the claims table refused before the build when
    named by identity, and stopping the build in the century when selectors find one
    kingdom (the message names both entries, the thing and the century); a round trip
    of a fates file; the summary; the page line and `fates.md`; no fates in a player
    export;
  - no entries: the synthetic world and the reference world 100 to 600, the latter as a
    recorded run: every fates file empty, every other century file byte-identical to
    the build before;
  - the reference world as a recorded run: whole history A continued from 1400 to 1900
    with LW-E1's gate entries (three overrides from 1410; events from 1410, 1450, 1520
    and 1630) and a ward from 1401 on a town of A that stands from 1400 to 1900 and is
    harmed then without it. Report each entry's fate and fit per century and in the
    build, with its notes; the ward's fit over five centuries beside its first
    century's; the summary as printed. Every century file is byte-identical to the
    build before but the authored rows (no `fit`) and the fates; time per century
    within 1 s of the build before.
- **Leave out:** when an entry acts inside a century (LW-R6); the ranks not built yet,
  whose rows fit the file; a command that prints the fates again (the pages hold
  them); fates in the search index.

## LW-R6: Entries that start inside a century

- **Status:** design first. **After:** LW-E1, LW-E2. Reworks them.
- **Read:** [LW-R5](#lw-r5-fates-and-precedence); `history/pipeline/authored.py`
  (`Entry.active`, `strengths`, the pins), `wards.py` (`spare_troubles`, `unreached`,
  the hooks), `troubles.py` (`Trouble`, `lean_now`), `domain/overrides.py`
  (`Override.active`, `Resolver`), `pipeline/world.py` (`settings_at`), `dating.py`,
  `domain/placement.py`, `spans.py` (`plan`), `step.py` (`century` and its `given`
  path).
- **Found:** an authored event and a ward act in every century their years touch. A
  ward from 800 spares its town from 701; a strength set from 850 holds from 801. The
  guide tells the owner to start an entry in the first year of a century. Besides:
  - overrides compare their years with a century's last year (`Override.active`), so
    an override from 1200 until 1500 sets the centuries 1101 to 1400;
  - a rising that lasts into a century acts there with rows dated anywhere in it,
    also after its end; a relation or a court held for some years is forced in the
    snapshot of the century of its end, after its end.
- **Order:** after LW-R5, whose fates carry this package's notes; this package
  removes `whole_century`.

### Time in a century

A century is the years `Y − 99` to `Y`; times are years with the day as a fraction
(`levers.years_of`). An entry holds at `t` when `start ≤ t < end`, an instant at its
start; `share` is the part of the century it holds. A snapshot is the state on the
century's last day.

| Lever or kind | Read | From its start and to its end |
|---|---|---|
| `people` | by the people step, by decades | as now: in the decade of its start |
| `harvest` | by the people step, by decades | as now: the share of each decade it covers |
| `belief` | by the faith step, once | as now: in the century of its start, before the courts choose |
| `strength` | by the relations, once a century | `1 + (factor − 1) × share` in every century its years touch, as `harvest` counts a decade |
| `relation`; `court_converted` with `lasts`; `size_band` | in the snapshot | forced in the snapshot of every century whose last day the entry holds; one with a duration that holds no century's last day forces the snapshot of the century it lies in, `in_part` with `outlived`. An instant `court_converted` acts in the century of its start |
| `union` | by the merge | as now: merged in the snapshot of the century of its start, its wars dated in its years, broken at its end when `outlasts` is false |
| `client_rose`, `province_rose` | by the risings, once a century | in every century its years touch, its rows dated in its years (below) |
| `protect` against `pestilence` | by the people step | turned away when the pestilence starts in the ward's years; `unreached` likewise |
| `protect` against `drought`, `cold_spell` | by the people step | a lean spell across the ward's start lifts in the town's market area from the start (those places get a copy of the spell that ends there); one across the ward's end sets in there again from the end (a copy that starts there); one inside the ward's years is turned away whole, as now |
| `protect` against `raid`, `sack`, `conquest`, `unrest` | by rules once a century, dated afterwards | two reckonings in a century the ward's years cut (below) |
| a setting of an override | by every rule, once a century | in each stretch of the century between overrides' years the winner is found as now; a number is the mean over the stretches weighted by years, and a word, flag, integer or band the value that holds longest, the later on a tie |

An override of `REVOLT` 0 from 1410 sets the century to 1500 to 0.09 times the default,
and the centuries from 1501 to 0. Entries that start in a century's first year and last
whole centuries act as they do today.

### Dating

- A row an entry causes starts no earlier than the entry's start, as now, and no later
  than its end (an instant: its start). Where its other causes end later, they win,
  and the entry is `in_part` in that century with `caused_late`, naming the row.
  `placement.place` takes a latest year and `spans.plan` a latest setting out.
- In the century in which a `relation` or a `court_converted` with `lasts` ends, a row
  the rules write that changes what it held starts no earlier than its end: the
  pair's `became_client` and `left_overlord`, the court's `court_converted`.

### Two reckonings

In a century that a ward's years cut (its start or end lies inside), when the ward
lists `raid`, `sack`, `conquest` or `unrest`:

1. The first reckoning steps the century with that ward's hooks in raids, marches,
   plunder and towns recording instead of turning away: every harm the ward would turn
   away, with the row the rule writes for it (the sack, the unrest, the taken
   stronghold, the storm) and its cause. Wards that cover the century act as usual,
   and troubles follow their dates.
2. After dating, a recorded harm whose row starts outside the ward's years is let
   through. When no recorded harm starts inside them, the first reckoning is the
   century.
3. Otherwise the second reckoning steps the century again from the same snapshot,
   reusing the first's people step (the whole `people.Century`, with what each trouble
   killed and the troubles turned away) and potentials, through the step's `given`
   path. Its hooks turn away every harm of that ward except those let through, known
   by town, harm and cause. It is the century.
4. A harm let through that the second reckoning dates inside the ward's years makes
   the ward `in_part` there with `let_through`, naming the harm and both dates. A
   harm that only the second reckoning meets is turned away.

- **Cost.** On whole history H of the reference world (3,000 years) these four harms
  fall in 3.6 % of the town-centuries of towns of 5,000 to 20,000 people (868 of
  23,919), 8.1 % of those above 20,000 (456 of 5,627) and 0.3 % of smaller ones; a
  town is harmed twice in one century in 8, 17 and 2 of those town-centuries. So at
  most that share of a ward's two cut centuries takes a second reckoning, about half
  of it when the harm must also fall in the ward's part. A second reckoning costs the
  century without its potentials: 5 to 17 s of a century of 51 to 69 s (potentials
  take 46 to 53 s in H's centuries 1000, 2000 and 3000). Copies of lean spells and
  stretches of settings cost nothing measurable.
- **Repeats and continues.** Both reckonings depend only on the snapshot before, the
  world, the scenario and the year. What is let through is worked out again each time
  and never stored, and only the century chosen is written. A continued build steps
  the same century from the same snapshot and chooses alike.

### Where exactness ends

| Case | What the entry does instead | Fate and note |
|---|---|---|
| a setting in a century its years cut | the century's mean, or the value held longest | `honoured`, `century_mean` or `held_longest` |
| a state with a duration inside one century | the snapshot at the century's end shows it, after its end | `in_part`, `outlived` |
| a harm let through that the second reckoning dates in its years | it stays | `in_part`, `let_through` |
| a row it caused whose other causes end after the entry | dated after its end | `in_part`, `caused_late` |
| a harm only the second reckoning meets | turned away, though it has no date of its own | none; counted in the ward's fit |
| people killed | in the decade of its start, the people step's step | none |

### Building the timing

- **Build:**
  - `pipeline/authored.py`: `Entry.share(year)` and `Entry.holds_last_day(year)`;
    relation pins, creeds and bands by the snapshot rule, with `outlived`; `strengths`
    by share; the latest start of the rows an entry causes, for dating.
  - `pipeline/wards.py`: a ward's end; `spare_troubles` and `unreached` by the
    troubles' dates, with copies of lean spells; the hooks in `raids.py`, `marches.py`,
    `plunder.py` and `towns.py` take a mode: record, or turn away all but a set let
    through.
  - `pipeline/step.py`: `Step.__call__` runs the reckonings; `century(..., reckoning=)`
    with the first reckoning's people and potentials given.
  - `pipeline/dating.py`, `domain/placement.py`, `pipeline/spans.py`: the latest start
    of rows an entry causes; the earliest start, at a held entry's end, of the rows
    that change what it held.
  - `domain/overrides.py`: `Override.share(year)`; `Resolver` resolves a setting over a
    century by stretches; `settings_at` in `pipeline/world.py` likewise for world-wide
    overrides.
  - `pipeline/fates.py`: the notes above; `whole_century` removed.
  - Bump the identifiers of the stages whose output changes: `authored`, `wards`,
    `dating`, and `step`, which resolves settings.
  - Documents: the guide drops "start it in the first year of a century" and gives
    this package's table in short; the scenario document says the same for events,
    wards and overrides.
- **Gate:**
  - tests on the synthetic world, each with a start and an end inside a century: every
    row of the table; a ward from the middle of a century: a pestilence before its
    start kills in the town's market area and one after does not, a drought across its
    start lifts there from it, a raid on the town before its start keeps its prize and
    one after takes the next; no second reckoning without a harm inside the ward's
    years, and one with it (counted); `let_through`, with a harm whose date the second
    reckoning moves; a strength by its share; a relation forced at the centuries' ends
    and `outlived` inside one; a court and a band alike; a number of an override as its
    century's mean and a word held longest; rows caused inside an entry's years and
    `caused_late`; a relation's `left_overlord` after its end;
  - a synthetic build with a ward that takes a second reckoning, built twice: the same
    bytes; continued from the century before its cut century: the same bytes;
  - LW-R5's gate scenario with every entry moved to start in a century's first year and
    to last whole centuries: every century file byte-identical to LW-R5's build of it;
  - the reference world as a recorded run: LW-R5's gate run again, its ward moved to
    start in the middle of a century in which its town is harmed before and after the
    start. Report, against LW-R5's run, what moved per entry (snapshots and rows, with
    their distance from the entry); the harms let through and turned away, with their
    dates; how many centuries took a second reckoning, and their seconds; the time of
    the other centuries within 1 s.
- **Leave out:** a state that changes inside a century, and settings read more than
  once a century (refined time, LW-F1); disasters (LW-E3), which date their own events
  and follow the troubles' rule.

## LW-R7: The player version on the map

- **After:** LW-G1, LW-I3. Reworks them.
- **Found:** LW-G1 specified two parts that were not built: the app's history overlays
  reading a player export (`present/state.npz`), and the export's mask of unknown land
  in the desktop app (the commands `world view --mask` and `world region --mask`
  exist). The overlays also still carry a stand-in people for a scenario without one,
  which cannot occur since every scenario has a default people; the guide describes
  both.
- **Read:** [LW-G1](g-knowledge-and-play.md#lw-g1-knowledge-and-the-player-export), "The
  player export" and "Unknown land";
  [LW-I3](i-map-content.md#lw-i3-overlays-labels-and-the-political-theme);
  `history/adapters/overlays.py`; the terrain `AGENTS.md`.
- **Build:** the World tab opens a player export as it opens a history build: its
  overlays read the export's present state and names, and the map is drawn with the
  export's mask. The stand-in people is removed and the guide says one thing.
- **Gate:** tests of the overlays on an export of the synthetic world: nothing shown
  that the export does not hold; the view inspected in the running app with a build
  and with its export, side by side.
- **Leave out:** revealing by hand (LW-G3); map data kept with a campaign (LW-G5).
