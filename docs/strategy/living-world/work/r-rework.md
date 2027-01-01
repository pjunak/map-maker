# Track R: rework

Debts in what is built, and what the decisions on the game master's tools
([ADR-0172](../../../adr/0172-entries-have-an-order-and-report-their-fate.md) to
[ADR-0175](../../../adr/0175-tools-that-shape-a-history-write-the-scenario.md)) ask of
it. **Rework comes first:** while a package of this track is not done, no package of
another track is started. LW-R8 to LW-R11 come from an
[outside view](../../../research/living-world/2026-12-03-outside-view-on-the-living-world.md) of 2026-12-03.

A package here names the packages it reworks. Their rows on the board say `done;
rework Rn` and their sections begin with a Rework line; both are removed when the
package here is done. Each package also corrects the
[history guide](../../../world-history.md) where it says otherwise.
[Board](README.md#board)

## LW-R1: Facts of ended kingdoms

- **Status:** done (2026-11-23, commit 3908b5f; the gate's numbers are in its message).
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

- **Status:** done (2026-11-25, commit b7d9631; the gate's numbers are in its message).
- **As built:**
  - the refusal is `domain/record.py::refuse_own_importance`; the step calls it
    where it gathers a century's rows, in a full century and in one without
    kingdoms;
  - the readers test (`tests/test_history_importance.py`) also allows
    `domain/record.py` and `domain/scenario.py`, which check their own field, does
    not count a call of `Knowledge.importance`, and fails on a stale entry of its
    list;
  - `ENDS` and `AGAIN` (`resettled`) are defined in `domain/record.py`;
  - marker ranks: conquest and war of faith 0.6, yielded 0.5, a rising 0.4; sack
    0.3, raid 0.2, turned back 0.1;
  - the level that changed in the gate is the planned faith's founding event
    (detailed before, known after, from one home of three); the faith's own level
    is unchanged;
  - of the events at or above a bound, a timeline can hold those that touch a
    thing (509, 392 and 211 of 526, 409 and 226); the others are droughts and cold
    spells;
  - `strongholds` and `wards` are bumped with the rest: the strongholds' rows sit
    among the raids', and the reference build has no ward to confirm on;
  - the export is `history-knowledge-v2`, the index `INDEX_VERSION` 3.
- **After:** LW-G1, LW-C5, LW-R3, LW-R7 (both change files named here).
  Reworks the rules that write a fixed importance (LW-B4, LW-B5, LW-B6, LW-E2) and its
  readers (LW-C3, LW-C5, LW-G1, LW-I3).
- **Found:** the rules write a fixed importance per kind (a town 0.3, a house 0.5, a
  court's move 0.6, a conquest 0.6, a faith's founding 0.9, a sparing 0.3; unions and
  risings write 0). On the reference build to 600, 19,194 of 19,477 generated rows
  carry one; no fact does. The knowledge tables hold the real one: pages, `know` and
  the player export read it through `Knowledge.importance`, while the search index
  stores the record's and the map ranks war and raid markers by it. At a bound of 0.2
  the formula keeps 526 events and the record's value 9,695. The planned faith is
  written as an authored row with 0.9, so the formula keeps the rule's placeholder.
- **Read:** [LW-G1](g-knowledge-and-play.md#lw-g1-knowledge-and-the-player-export),
  "Importance and secrecy" and "As built";
  [LW-C5](c-names-notes-search.md#lw-c5-pages-of-a-whole-history), "As built";
  [data model, the record](../data-model.md#the-record) and
  [search](../data-model.md#search); `history/pipeline/knowledge.py`
  (`Knowledge.importance`, `Importance`), `domain/knowledge.py` (`settled`),
  `application/pages.py`, `adapters/index.py`, `adapters/overlays.py` (`_events`,
  `WAR_STYLE`, `RAID_STYLE`), and the rules named below.
- **Decided:**
  - a generated row writes importance 0, which means none of its own; the tables give
    it at a date. Writing the tables' value at build time was rejected: it changes
    with the date and with the scenario's `knowledge` settings;
  - an authored or stored row's own importance is the owner's: above 0 it replaces the
    tables', 0 means not set; `knowledge.rows` wins over both. A rule writing a row for
    a thing of the scenario writes that entry's importance (none for a faith: 0);
  - `Knowledge.importance(date)` is the one function; no code reads a row's
    `.importance` but its precedence (`settled`);
  - the search index stores no importance (no query reads it; the finder, LW-K1, will
    decide what it needs), and the map opens no knowledge: its markers take a fixed
    rank per kind.
- **Build:**
  - The rules write 0 and lose their constants: `pipeline/town_records.py`
    (`TOWN_IMPORTANCE`, `HOUSE_IMPORTANCE`, `COURT_IMPORTANCE`; `entity` and `event`
    lose their `importance` parameter), `towns.py`, `houses.py`, `courts.py`,
    `marches.py`, `plunder.py`, `raids.py`, `strongholds.py`, `faith.py` (the planned
    faith too), `wards.py`, and the named zeros of `unions.py`, `risings.py` and
    `authored.py` (the wars of unification). Where `pipeline/step.py` gathers a
    century's rows it refuses a generated row whose importance is not 0.
  - `domain/knowledge.py`: `settled` keeps its behaviour; its docstring says a
    generated row writes 0 and takes the tables', an authored or stored row keeps its
    own above 0.
  - `pipeline/knowledge.py`: `Importance.values() -> Mapping[Identity, float]`
    (`ranked` of every entity and scenario row, the value of every event);
    `application/pages.py` reads it instead of building the mapping.
  - `adapters/index.py`: the `importance` columns of `entity` and `event` are dropped,
    from the build's index and the player export's alike, and `INDEX_VERSION` is
    raised.
  - `adapters/overlays.py`: `WAR_STYLE` and `RAID_STYLE` give each kind a fixed rank
    (a conquest above a yielding above a rising; a sack above a raid above one turned
    back), and `_events` ranks markers by it.
  - Identifiers: bump the algorithm of every stage whose rows carried a constant:
    `town-sites`, `towns-courts`, `houses`, `faith-court`, `raids`, `strongholds`,
    `wars`, `plunder`, `wards` (confirm each against `work.rows`; a stage whose rows did
    not change keeps its identifier), and the player export's `history-knowledge-v1`.
  - `schemas/history/record-v1.schema.json`: the description of `importance`.
  - From LW-R7's review: the party's own people is common knowledge (at least
    `known`), as the home's kingdom, ruler and capital are. The refusal in
    `export_player` stays as a guard that no people of the scenario reaches; a test
    covers the thresholds under which the people fell below rumour.
  - One definition of the events that end their first participant (`kingdom_ended`,
    `house_fell`, `abandoned`, `died_out`) in `domain/record.py`, read by
    `pipeline/state_facts.py`, `pipeline/pages.py`, `pipeline/knowledge.py` and
    `adapters/player_export.py`, which each hold a copy.
- **Gate:**
  - synthetic: a town's importance follows its people across two snapshots on its
    pages and in `know`; an authored event with importance 0.7 is 0.7 in pages, `know`
    and the export, with 0 it takes the tables', and `knowledge.rows` wins over both;
    the step refuses a generated row with an importance; the index has no `importance`
    column;
  - a test that walks `src/map_maker/history` and finds every read of `.importance` in
    files that do not serialize rows (`adapters/record_files.py`,
    `adapters/scenario_files.py`), copy the owner's value onto its row
    (`pipeline/authored.py`) or take the precedence (`pipeline/knowledge.py`), or read
    the formula's own values (`domain/knowledge.py`, `application/knowledge.py`,
    `pipeline/player.py`): none is allowed, so a new reader of the record's own value
    fails;
  - the reference centuries 100 to 600 built before and after, in one session through
    `tools/heavy.py`, recorded: every `state.npz`, `roads.npz` and `facts.jsonl`
    byte-identical; the entity and event files equal once the old files' generated rows
    and the planned faith have importance 0; the count of changed rows per kind in the
    commit message; the build times within a tenth; `know` and the player export from
    three homes give every row the same level but the planned faith's; the manifests
    differ only in hashes and the bumped identifiers; for bounds 0.2, 0.3 and 0.5 the
    pages at 600 keep in timelines exactly the events whose `values()` are at or above
    the bound (526, 409 and 226 on the build before).
- **Leave out:** what the finder (LW-K1) stores or filters by importance; secrecy,
  which the rules already write as 0 and the index keeps as each row's own; the
  importance of troubles whose effects name a place without an extent (the tables give
  them 0: LW-G1, As built).

## LW-R3: Pages and search, leftovers

- **Status:** done (2026-11-23, commit 325fbe6; the gate's numbers are in its message).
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

- **Status:** done (2026-11-23, commits e8d3e6e and c4a327a). The shortened wars are a
  consequence of the entries, written into LW-F0's section; no rule changed.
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

- **Status:** done (2026-11-26, commits 54217bd, 5a9b040 and 38fef94; the gate's numbers
  are in the first message, the fixes after its two reviews in the others).
- **As built:**
  - two entries whose years do not meet inside one century do not contradict: the
    later one's value is applied and the earlier is `in_part` there with `gave_way`,
    naming it. Claims are held pair by pair, so the order of entries does not
    matter, and what a century applies (a court's creed, the relations pinned, a
    town's band, a rising) is read from the claims that hold. A union that merges
    gives way on a province's realm to a later rising, which is not `missed`;
  - a town's band is the common part of the bands whose years meet; its size at the
    century's end outside it is `not_held`;
  - a belief acts once, at its start, so two beliefs contradict only on one date;
    of two on different dates in one century the earlier notes `gave_way`. Belief
    areas that meet are refused once the mesh is made and before the first century
    (`check_areas`);
  - an override has an identity made from what it sets, where and when
    (`override-…`), by which a continued build finds the fates of the centuries it
    took from its parent. An entry whose years lie only in those centuries is
    counted apart in the summary, as are rows of entries the scenario no longer
    holds; one added with years partly in them shows its later centuries only;
  - an entry that did not act in a century has no fit there;
  - `history continue` is no command: the summary prints after `history build`;
  - `fates.md` is written by a whole pages run only; a part writes the fate line
    without a link. An entry the scenario no longer holds has an anchor of its own;
  - unrest and a sack without a war have no dated cause: a ward that cuts the
    century names them with the century;
  - an override read only where an event forced what it governs is `in_part`
    (`against_setting`);
  - the pages' words on fates are in `adapters/fates_pages.py`, outside the modules
    whose words an export's leak check allows;
  - the build format is version 2 (`build-v2.schema.json`), `authored@3`, `fates@3`;
    the first gate build ran 100 to 1400.
- **After:** LW-R2, LW-R3 (it changes the pages). Reworks LW-E1 and LW-E2.
- **Read:** [ADR-0172](../../../adr/0172-entries-have-an-order-and-report-their-fate.md);
  [LW-E1](e-authored-history.md#lw-e1-authored-events) and
  [LW-E2](e-authored-history.md#lw-e2-wards), "As built";
  [data model, the build on disk](../data-model.md#the-build-on-disk);
  `history/pipeline/authored.py` (`check`, `Century`, the steers, the fit), `levers.py`,
  `wards.py`, `risings.py` (`Steer`), `relations.py` (how forced relations are applied),
  `domain/overrides.py` (`Resolver`), `pipeline/world.py` (`settings_at`), `step.py`,
  `adapters/build_files.py`, `application/build.py`.
- **Found:** an authored event has a fit note and nothing else says what became of an
  entry. A ward's fit covers only its first century. Five things are dropped silently:
  - of two forced relations on one pair of kingdoms, the later in the step's list wins
    (relation effects, then unions of clients, then the outcomes of risings);
  - `allied` or `neutral` set between two kingdoms the rules put in one bloc is not
    applied: the relations rule sets a stance only between two crowns;
  - two risings set on one kingdom overwrite each other (`forced[y]`, `odds[y]` in the
    steers of `authored.py`), and a `never` loses to a `must` in `risings.py`;
  - a `strength` whose own `years` run past its entry's centuries, or on an instant,
    stops with the entry: `strengths` reads active entries only;
  - a rising set for an area acts on nothing when no client in it has an overlord, and
    its winner is not `client`.
- **Order:** after LW-R2 and LW-R3 (it changes the pages). LW-R6 comes after it,
  writing its notes into these fates.

### The file of fates

`fates.jsonl` in every century folder, beside `events.jsonl`, listed among the century's
files in the manifest and hashed like them; empty in a century no entry acts in. One
row per entry and century the entry acts in, in the canonical form of the record's
files, sorted by `entry.in`, then `entry.at`. The file is per century, not per build,
because a continued build copies its parent's centuries and a century's files are
compared byte for byte. A build without it is not read: there is no reader of the old
format.

```json
{"entry": {"in": "scenario", "at": "/events/3", "id": "event-the-quiet-ward", "kind": "custom"},
 "rank": "scenario", "from": null, "century": 900, "share": 0.51,
 "fate": "in_part", "fit": {"score": 0.5, "text": "..."},
 "notes": [{"code": "whole_century", "part": 0,
            "text": "A raid that set out on day 120 of 812 was turned away from it; the ward begins in 850.",
            "by": null, "where": "town-g104rprpjz48", "when": {"year": 812, "day": 120, "precision": "day"}}]}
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
  won or decided, written like `entry` with its `rank`), `where` (an identity or a
  position) and `when` (a date).
- Codes that make a century `in_part`: `whole_century`, `not_held`, `missed`,
  `cut_short`, `narrower_scope`, `later_entry`, `against_setting`, `gave_way` (to a
  later entry whose years do not meet its own). Codes an `honoured`
  century may carry: `outcome_set`, `harm_without_rule` (a listed harm no rule makes
  yet: `flood`, `eruption`, `earthquake`, `sea_wave`). With `not_reached`:
  `found_nothing`. Reserved for LW-R6: `outlived`, `caused_late`, `under_way`. Reserved
  for a campaign: `to_settle` (a contradiction after its present, ADR-0172 item 8).

### What each fate means

Each part is checked on the century's outcome:

| Entry or lever | `honoured` in a century when | `in_part` when | `not_reached` when | Fit of the century |
|---|---|---|---|---|
| `union` | every settled kingdom with its heart in the circle ends the century in the unifier's realm (`merge` false: as its client) | some do not, each named (`missed`) | — | `merge`: the share of the circle's people that the rules' own merge, run once more without the union, gave the unifier's realm. `merge` false: the share in kingdoms that the relations without forcing (`natural`) made the unifier's clients, with the unifier's own |
| `client_rose`, `province_rose`, `must` | the kingdom it names, or every one in its area that could rise, rose with the outcome set or drawn; for a client rising won by the client, also when it held the area's kingdoms without an overlord free | — | its area held none that could rise and, for a client rising won by the client, none without an overlord (`found_nothing`) | the rule's chance of each rising, as now |
| `client_rose`, `province_rose`, `likely` or `never` | its factor scaled the chance of each kingdom it names or of its area | — | its area held none that could rise (`found_nothing`) | the rule's chance of each rising |
| `court_converted` | the court's creed at the century's end is the faith | — | — | 1 where the court's own choice was the faith, else as now |
| `relation` | the pair stands at the century's end as set | it does not (`not_held`: `allied` inside one bloc) | — | 1 where the rules had it without the entry, else 0, as now |
| `belief` (its first century) | always | — | — | as now |
| `strength` | its factor counted in the century | in the entry's last century, when its own `years` run past the entry's centuries (`cut_short`, naming the years left out) | — | 1 |
| `people`, `harvest` | always | — | — | 1 |
| `protect` | every listed harm the rules brought on the town was turned away, and none whose cause starts outside the ward's years | it turned one away from outside its years (`whole_century`) | — | with `size_band`: `1 / (1 + harms turned away + sizes the band moved)` in that century |
| `size_band` | the town's size at the century's end lies in the band, and the ward holds the century's last day | it does not hold that day (`whole_century`) | — | the ward's, above |
| a setting of an override | it gave the value wherever the rules read the setting in its scope, and in its own years only | another override or an event won in part of its scope, or the century reached outside its years (`whole_century`) | no place or kingdom of its scope was read (`found_nothing`) | none |

- **Folds.** In a century an entry folds its parts (effects; a built-in kind's outcome;
  an override's settings): all `honoured`, all `overridden` or all `not_reached` give
  that fate, anything else `in_part`. In the build it folds its centuries: `overridden`
  or `not_reached` if so in every century, `honoured` if every century is `honoured` or
  `not_reached`, else `in_part`. Its fit in the build is the mean of its centuries'
  fits weighted by `share` (an instant: its one century).
- **Whole centuries.** A rule that decides once a century acts on all of it. Where an
  entry's years start or end inside a century, `whole_century` names what it did there
  outside them, or left undone inside them:
  - a ward: each harm turned away whose cause starts outside its years, with the cause
    and its date (a pestilence, drought or cold spell by its start; a raid, a war or a
    conquest by its dated row). Unrest and a sack without a war have no cause to date:
    turned away in such a century, they are named with the century. The band, where the
    ward does not hold the century's last day;
  - a strength: the years of the century it counted outside its own;
  - a relation or a court with `lasts`: the snapshot of the century of its end, after
    its end; a rising in a later century: each row it caused dated after its end;
  - an override, by the rule it has (it sets the centuries whose last year lies in its
    years): the years it set outside its own, and its own years left unset.

  A union is exact (its wars and its break are dated in its years), and so are `people`,
  `harvest` and `belief`. LW-R6 makes strength, states, troubles and caused rows exact.
- **The fit leaves the record.** An authored row no longer carries `fit`, and a
  scenario's event no longer takes one. The fit is worked out in every century an
  entry acts in; today `Century._fit` keeps only the first.

### Precedence

- **Ranks today** are the scenario's entries and the rules. An entry wins over the
  rules, and its fit says how far the rules supported it. No entry is `overridden` by
  a rank yet; an override can be, by another override.
- **Two overrides.** Where a rule reads a setting per place or kingdom (a kingdom's
  heart, a node for `DIVISION`), the narrower scope wins, then the later entry, as now:
  a world-wide override loses there to any narrower one that holds. A setting a rule
  reads for the whole world is decided among world-wide overrides, the later winning.
  Every override that holds where a setting is read and loses gets `narrower_scope` or
  `later_entry`, naming the winner. One that wins nowhere it is read in a century is
  `overridden` there, naming the winner it lost to most often.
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
  | a kingdom's rising | `client_rose`, `province_rose` (each kingdom it names or finds) | `must` with its outcome (`client`, `overlord`, `province`, `crown` or drawn), `likely` with its odds, `never` |
  | a kingdom's overlord | `relation` `client` (its target) and `free`; `client_rose` `must` with a set winner (each that rises; won by the client, also each kingdom of its area without an overlord); `union` with `merge` false (each kingdom of the circle) | the overlord, or none |
  | the stance of two kingdoms | `relation` `hostile`, `allied`, `neutral`; `relation` `client` and a union of clients | the relation, or `bloc` |
  | the realm of a settled kingdom | `union` (each with its heart in the circle); `province_rose` `must` with a set winner (each that rises) | the unifier, or the province itself |
  | a court's creed | `court_converted` | the faith |
  | a place's faith, in the century of its start | `belief` | the faith |
  | a town's size | `size_band` | the band; two bands that meet agree, and the town keeps both |

  - **A drawn outcome** claims no overlord and no realm. Where another entry claims the
    overlord or the realm of a kingdom that rises with a drawn outcome, that claim sets
    the outcome, so a union with a `must` rising in its circle does not stop the build:
    the province is put down. The rising is `honoured` with `outcome_set`, naming the
    entry that set it.
  - **By the document** (`check_scenario`, before the build): both name the thing by
    identity or by the same position (`holds`), or for `belief` by circles, cells or
    regions that meet, and their years meet. The build is refused, naming both
    entries, the thing and the years. Bands that do not meet move here from
    `Wards.of`.
  - **In a century**, once selectors are resolved and risers found: the build stops,
    naming both entries, the thing (the kingdom, pair, court, place or town) and the
    century. This replaces the order of the forced relations and the overwriting in
    the steers.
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
  notes on honoured entries: harm_without_rule 1
```

- One line per entry that is not `honoured`: its fold, its first note, `(+n more)`.
  Per code, the count of notes on honoured entries. Entries of the scenario whose
  years lie wholly outside the built centuries are counted as outside the built years.
  The counts add up to the scenario's entries.
- An authored event's page says under its lead "Fate: honoured in all 5 centuries it
  acted in; fit 0.42." or "Fate: in part, honoured in 1 of 3 centuries: <first note>.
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
  - `domain/fates.py` (new): `Rank`, `Fate`, `EntryRef`, `Note`, `FateRow`; the fit
    note moves here from `domain/record.py` as `FitNote` (`spans.py` has its own `Fit`);
    `fold_parts`, `fold_centuries` (fate and weighted fit).
  - `pipeline/fates.py` (new; stage `history.fates`, `fates@1`, recorded in every
    century): `Ledger`, one per century, holding the acting entries with their shares,
    each part's fate and notes and the overrides' decisions; `rows()`, written after
    dating, since `whole_century` names dated causes.
  - `domain/overrides.py`: `Resolver.decide` gives the value with the winning override
    and those that held there and lost. `pipeline/world.py`: the world-wide overrides'
    winners per setting in a century, beside `settings_at`. `authored.Overrides.local`
    and `divided` hand their decisions to the ledger.
  - `pipeline/authored.py`: `check` refuses contradictions by the document;
    `Century.claim(thing, value, entry)` stops on one in a century, called where
    relation, union and outcome pins, the steers' `forced` and `odds`, creeds, beliefs
    and bands are made; a drawn outcome takes a set claim's value; `settle` checks the
    outcomes at the century's end by the table; fits in every century (`fit_union`
    from the merge without the union, or from `natural` for a union of clients);
    `against_setting` from the forced decisions; `cut_short` from `strengths`;
    `event_row` without `fit`.
  - `pipeline/wards.py`: `Wards.of` no longer checks bands; the ward's parts and its fit
    per century; `whole_century` from the harms turned away and their causes;
    `harm_without_rule`.
  - `pipeline/step.py`: the ledger in `Work`; the merge run without the union where a
    union acts (it takes under 0.1 s); `Work.century()` adds the fates; a century
    without kingdoms writes the fates of its people and harvest entries.
  - `domain/state.py`: `Century.fates`. `adapters/build_files.py`: `FATES` among
    `CENTURY_FILES`. `adapters/record_files.py`: writing and reading fate rows. The
    authored row loses `fit`, and so does the event in `domain/scenario.py` and
    `adapters/scenario_files.py`.
  - `application/fates.py` (new): `summary(build)`; `cli.py` prints it after
    `history build` and `history continue`.
  - `pipeline/pages.py`, `application/pages.py`: the fate line and `fates.md`. The player
    export (`pipeline/player.py`, `adapters/player_export.py`) leaves fates out.
  - Schemas: `schemas/history/fates-v1.schema.json` (a row); the build schema lists
    `fates.jsonl` among a century's files; the record and scenario schemas lose `fit`;
    versions as [`schemas/README.md`](../../../../schemas/README.md) says. `authored@2`.
  - Documents: the guide (fates, the summary, `fates.md`, what stops a build), the
    scenario document (fate instead of fit, precedence, contradictions, a drawn outcome)
    and the data model (the build on disk, the authored event, the fate row).
    [ADR-0172](../../../adr/0172-entries-have-an-order-and-report-their-fate.md) needs a
    dated refinement: `not_reached` also for an entry that found nothing to act on; an
    event wins over an override where it acts, and the override says so; a drawn
    outcome takes the value another entry sets.
- **Gate:**
  - tests on the synthetic world: every row of the table of fates and the folds; two
    overrides of one scope (the earlier `overridden` where they meet); a circle inside
    a world-wide override (the world one `in_part` with `narrower_scope`, the circle
    `honoured`); a circle with no kingdom (`not_reached`); an override cutting a
    century (`whole_century` naming the years); a client set to rise inside an override
    of `REVOLT` 0 (the override `in_part`, naming the event); `allied` between kingdoms
    the rules put in one bloc (`in_part`, `not_held`); an area client rising won by the
    client with no client in its area (`honoured`, its kingdoms held free) and with
    the overlord as winner (`not_reached`); a strength whose `years` outlast its entry,
    and one on an instant (`cut_short`); a ward from the middle of a century with a raid
    before its start (`whole_century`, naming the raid and its date); every row of the
    claims table refused before the build when named by identity, and stopping the
    build in the century when selectors find one kingdom (the message names both
    entries, the thing and the century), `never` against `must` among them; a `must`
    rising with a drawn outcome in a union's circle (put down, `outcome_set`); the fit
    of a union of clients; a round trip of a fates file; the summary; the page line and
    `fates.md`; no fates in a player export;
  - builds made afresh, since a build without fates files is not read: each before this
    package and after it, one after the other in one session through `tools/heavy.py`:
    - the reference world 100 to 600 with no entries: every fates file empty, every
      other century file byte-identical before and after;
    - the reference world built to 1400 and continued to 1900 with LW-E1's gate
      entries (three overrides from 1410; events from 1410, 1450, 1520 and 1630) and a
      ward from 1401 on a town that stands from 1400 to 1900 and is harmed then without
      it. The entries are added through `continue_from` with the edited scenario, as
      LW-E1's gate script does; `continue_history` takes the parent's own. Report each
      entry's fate and fit per century and in the build, with its notes; the ward's fit
      over five centuries beside its first century's; the summary as printed, whose
      counts equal the scenario's entries. Every century file is byte-identical before
      and after but the authored rows (no `fit`) and the fates;
    - time per century after within a tenth of before.
- **Leave out:** acting on an entry's exact years (LW-R6, where the rules have
  dates); the ranks not built yet, whose rows fit the file; a command that
  prints the fates again (the pages hold them); fates in the search index.

## LW-R6: Entries that start inside a century

- **Status:** done (2026-12-04, commits 4f84ad2 and d2a52d8; the gate's numbers are in
  the first message, the fixes after its review in the second).
  [LW-R8](#lw-r8-harm-checked-on-its-day) changes what it does against harm (the rows
  on `protect` below) and removes `outlived`.
- **As built:**
  - an entry forces the snapshot where it holds a century's last day, or where it
    lies inside the century (`outlived`): `Entry.forces`, `holds_last_day`,
    `ends_in`, `latest`, `strength_years` and `reaches` in `pipeline/authored.py`;
  - `Century.bounds` hands dating the latest year of a caused row and the earliest
    year of the pair's `became_client` and `left_overlord` and of the court's
    `court_converted` (`Undated.latest` and `earliest`, `placement.place(latest=)`,
    `War.setting_out`);
  - a ward matches a trouble by the year its row carries, and an instant ward holds
    its year. A lean spell it turned away brings it into later centuries (a fates
    row with share 0 and `whole_century`): by its own years, also while a strength
    of its entry still acts, and only where the spell reaches its town's market
    area;
  - a fate says a town lay in its band only where the band set the snapshot;
  - `gave_way` for relations, courts and bands arises only between entries that
    force one snapshot; risings, unions and beliefs are as LW-R5 left them;
  - identifiers `authored@5`, `wards@4`, `dating@5`, `fates@4`; `spans@1` is
    unchanged.
- **After:** LW-R5. Reworks LW-E1 and LW-E2.
- **Read:** [LW-R5](#lw-r5-fates-and-precedence); `history/pipeline/authored.py`
  (`Entry.active`, `strengths`, the pins, `creeds`), `wards.py` (`spare_troubles`,
  `unreached`, the band), `troubles.py` (`Trouble`), `dating.py`,
  `domain/placement.py`, `spans.py` (`plan`), `step.py`.
- **Found:** an authored event and a ward act in every century their years touch. A
  ward from 800 spares its town from 701; a strength set from 850 holds from 801. The
  guide tells the owner to start an entry in the first year of a century. Besides:
  - a rising that lasts into a century acts there with rows dated anywhere in it, also
    after its end; a relation or a court held for some years is forced in the
    snapshot of the century of its end, after its end;
  - overrides set the centuries whose last year lies in their years
    (`Override.active`), so an override from 1200 until 1500 sets 1101 to 1400. That
    stays; LW-R5's `whole_century` names the years.
- **Order:** after LW-R5, whose fates carry this package's notes.

### What it changes

An entry holds at `t` when `start ≤ t < end`, an instant at its start; `share` is the
part of a century it holds; a snapshot is the state on a century's last day. An entry
is exact where its rule has dates; elsewhere it acts on the whole century and its fate
says so (LW-R5's `whole_century`).

| Lever or kind | From its start and to its end |
|---|---|
| `people`, `harvest`, `belief` | as now: the decade of its start; the share of each decade; once in the century of its start |
| `strength` | in every century its own `years` touch (the entry is resolved there too, as an entry acting on kingdoms), as `1 + (factor − 1) × share`, the share of the century those years cover, as `harvest` counts a decade. `cut_short` goes |
| `relation`; `court_converted` with `lasts`; `size_band` | forced in the snapshot of every century whose last day the entry holds. In a century its years touch whose last day it does not hold, it is not forced, the rows that change what it held are dated after its end (below), and it is `honoured` there. One with a duration that holds no century's last day forces the snapshot of the one century it lies in, `in_part` with `outlived`. An instant `court_converted` acts in the century of its start |
| `union` | as now: pinned in every century its years touch, merged in the century of its start, its wars dated in its years, broken at its end when `outlasts` is false |
| `client_rose`, `province_rose` | as now in every century its years touch; its rows are dated in its years (below) |
| `protect` against `pestilence` | turned away when the pestilence starts in the ward's years; `unreached` likewise |
| `protect` against `drought`, `cold_spell` | one that starts in the ward's years is turned away whole, also past the ward's end (`whole_century`, naming those years); one under way at the ward's start is not turned away (`in_part`, `under_way`) |
| `protect` against `raid`, `sack`, `conquest`, `unrest` | as now, on whole centuries (LW-R5's `whole_century`) |
| a setting of an override | as now (LW-R5's `whole_century`) |

- **Dating.** A row an entry causes starts no earlier than the entry's start, as now,
  and no later than its end (an instant: its start). Where its other causes end later
  they win, and the entry is `in_part` in that century with `caused_late`, naming the
  row. In the century in which a `relation` or a `court_converted` with `lasts` ends, a
  row the rules write that changes what it held starts no earlier than its end: the
  pair's `became_client` and `left_overlord`, the court's `court_converted`.
  `placement.place` takes a latest year, `spans.plan` a latest setting out, and both an
  earliest date.
- **Repeats and continues.** All of it runs inside `century()`: a century stepped alone
  from the snapshot before gives the build's century, and a continued build the same
  files.

### Where exactness ends

| Case | What the entry does | Fate and note |
|---|---|---|
| raids, sacks, conquest and unrest against a ward in a century its years cut | turned away in the whole century | `in_part`, `whole_century`, naming each turned away from outside its years (unrest, and a sack without a war, by the century alone) |
| a lean spell under way at a ward's start | not turned away | `in_part`, `under_way` |
| a lean spell that starts in a ward's years (an instant ward: in its year) and outlasts it | turned away whole; in later centuries the ward acts only against that spell, and only where the spell reaches its town's market area | `in_part`, `whole_century` |
| an override whose years cut a century | sets the whole centuries whose last year lies in its years | `in_part`, `whole_century`, naming the years set outside its own and its own left unset |
| a state with a duration inside one century | the snapshot at the century's end shows it, after its end | `in_part`, `outlived` |
| a row it caused whose other causes end after the entry | dated after its end | `in_part`, `caused_late` |
| people killed | in the decade of its start | none (the people step's decade) |

The guide's advice becomes: an entry is exact where its rule has dates; a ward against
raids, sacks, conquest or unrest and an override act on whole centuries, so start them
in a century's first year and let them last whole centuries to have exactly their
years; the fate says where they did not.

### Building the timing

- **Build:**
  - `pipeline/authored.py`: `Entry.share(year)` (over an effect's own years too) and
    `Entry.holds_last_day(year)`; an entry is resolved in every century its or its
    effects' years touch; relation pins, creeds and bands by the snapshot rule, with
    `outlived`; `strengths` by share; the latest start of the rows an entry causes, and
    the earliest at a held entry's end, handed to dating.
  - `pipeline/wards.py`: a ward's end; `spare_troubles` and `unreached` by the troubles'
    start dates; `under_way`; the band by the snapshot rule.
  - `pipeline/dating.py`, `domain/placement.py`, `pipeline/spans.py`: the latest and the
    earliest start above.
  - `pipeline/fates.py`: `outlived`, `caused_late`, `under_way`; `cut_short` and the
    notes this package makes exact go.
  - Bump `authored`, `wards`, `dating` and `fates`.
  - Documents: the guide's advice above; the scenario document says the table for
    events and wards.
- **Gate:**
  - tests on the synthetic world, each with a start and an end inside a century: every
    row of the table; a strength whose `years` outlast its entry, and one on an
    instant, by share; a relation forced on the centuries' last days, `honoured` in the
    century of its end with its `left_overlord` dated after its end, and `outlived`
    inside one century; a court and a band alike; a pestilence before a ward's start
    kills in the town's market area and one after does not; a drought under way at its
    start is not turned away (`under_way`) and one starting inside is; rows caused
    inside an entry's years, and `caused_late`;
  - a century with a ward and a strength cut by it, stepped alone from the snapshot
    before: byte-identical to the build's century;
  - LW-R5's gate scenario with every entry moved to start in a century's first year and
    to last whole centuries, continued from LW-R5's build to 1400 before this package
    and after it: every century file byte-identical, fates included;
  - LW-R5's gate continuation again, before and after this package, one after the other
    in one session through `tools/heavy.py`. Report per entry what moved (snapshots and
    rows, with their distance from the entry) and its fate's notes; time per century
    within a tenth.
- **Leave out:** finding the date of a raid, sack, conquest or unrest before it is
  decided, and settings as a century's mean: both were weighed and set aside (the
  first needed the century stepped twice and stayed inexact; a mean turns an override
  to 0, which forbids, into a fraction of the default). A state that changes inside a
  century, and settings read more than once a century, are refined time (LW-F1).
  Disasters (LW-E3) date their own events and follow the troubles' rule.

## LW-R7: The player version on the map

- **Status:** done (2026-11-23, commits ed268bb and c7efff0). An export always names the
  people its names are read by. Exports hold no roads, faiths, empires, leagues,
  relations, wars or raids, so the player map shows none.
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

## LW-R8: Harm checked on its day

- **Status:** done (2026-12-30; the gate's numbers are in the messages of its commits).
  Two small gaps of commit 3 stay: a drought that reaches a warded town's market area only
  in a later century, because the area moved, is turned away without a `spared` row; and a
  ward's fit says it "turned them away" also for a drought it only shortened.
  **After:** LW-R6. Reworks LW-B5 and LW-E2.
- **Decided** by the owner on 2026-12-30, all as this section has them: a ward that covers
  only a century's end turns the conqueror's storm away, and he still moves in; a
  stronghold falls or holds as drawn and only the warded town is spared; a raid turned away
  goes on to the next town ahead of it, or home; an alliance, a rivalry or a size band
  inside one century shows only as its own event; repeated harm weakens a town more, each
  time by less, with the figures the owner saw before commit 8 landed.
- **Commit 8 on whole histories** (2026-12-31, the figures report on three seeds of the
  reference world to 3000): every figure stays within 1.1 errors. A town has two or more
  lasting losses in a century about 110 times in 3,000 years, one about 5,900 times. By
  itself the rule takes 0.1 to 0.3 % of the people in towns. The small losses can also
  send a court to another town, and then the histories part: on two of the three seeds,
  from 1800 and 2100 on, 10 and 11 % of the towns have another kingdom in 3000 and the ten
  largest hold 15 % more and 11 % fewer people. On the third seed no kingdom changes.
- **Read:** [LW-R6](#lw-r6-entries-that-start-inside-a-century), "What it changes" and
  "Where exactness ends"; the owner's decisions of
  [2026-12-19](../../../research/reviews/2026-12-19-owner-decisions-after-the-development-review.md)
  (3) and
  [2026-12-20](../../../research/reviews/2026-12-20-owner-decisions-after-the-seventh-reading.md)
  (4 and 6); section 5 of the
  [eleventh reading](../../../research/reviews/2026-12-21-development-review-eleventh-reading.md)
  ("A3"). In `history/pipeline/`: `step.py` (`_middle`, `_end`, `_spared_rows`,
  `_ward_fates`), `wards.py`, `plunder.py`, `raids.py` (`_march`, `_rows`),
  `marches.py` (`_sacks`), `towns.py` (`grow_towns`), `courts.py` (`move_in`,
  `court_moves`), `dating.py`, `spans.py` (`_raid`, `_time_raid`, `sack_dates`),
  `authored.py` (`Entry`), `people.py`, `levers.py`.
- **Why:** against raids, sacks, conquest and unrest a ward acts on whole centuries,
  and against a lean spell by the spell's start. A town protected in some years of a
  century is protected in all of it, and a raid it turns away goes to another town
  even when it came long before the ward. A game master who protects a city asks for
  neither. Disasters (LW-E3) and dooms (LW-K5) need the same check.
- **Found:**
  - every ward decision is made before any row has a date: `dating.date` runs last;
  - no war's or raid's plan reads what it did to a town, so all of them can be dated
    before harm is dealt. A century still steps once;
  - no draw of the rules of harm reads a ward. Only the masks after the draws do;
  - an `unrest` does have a date: a year drawn by the hash of its row;
  - a town has one `sack` row a century, laid to one cause. Of two raids that take
    it the second leaves no trace, so a ward could not judge them apart;
  - real wars end at least ten days before their century does (`ROOM_DAYS`), so the
    toy century of the gate is a fixture made by hand;
  - a trouble's own time runs one year behind the calendar of entries (its year Y is
    the span from Y − 1 to Y), and `levers.py` moves a cut of people or harvest by the
    same year: a cut late in a century's last year kills in the next century.

### The day of a harm

The century is worked out in this order. Only steps 2 to 4 are new; what comes before
the wars is as now, except the troubles.

1. **As drawn.** Wars, raids, plunder and unrest run without reading a ward. Each harm
   is written as its row, undated: a proposal.
2. **First dating.** `dating.date` runs over the rows the century has so far: those of
   the stages before, the founded towns, the troubles, the authored rows, the wars, the
   raids and the proposals. It uses today's code, seeds and salts.
3. **The judge** (`pipeline/harm.py`, new) takes the proposals by day, then identity. A
   proposal whose day a ward of its town against its harm holds becomes a `spared` row;
   any other stays as it is, with its date.
4. **The loss** of each town is charged to the harms that stand, in the order of their
   days (below).
5. **Growth** reads the harms that stand. The conqueror's move and the storm that
   comes with it are acts of the century's last day and are judged against the wards
   that hold that day.
6. Roads, unions after the century and faith in the land, as now.
7. **Last dating.** The rows of step 2 keep their dates; the rows added since get
   theirs. Then facts and fates, as now.

A ward holds the days `first ≤ day < after`, whole day numbers. A harm known only to
its year (unrest; a sack of a war without a march) counts on that year's first day.

| Harm | Today | After |
|---|---|---|
| `conquest`: the sack of a capital | not dealt in the whole century (`marches._sacks`) | dealt or turned away on the day the siege of the target ends |
| `sack`: an army on its march | the same (`plunder.plunder`) | on the day the army sacks the town: the day after it arrives, or the day its sack is drawn |
| `raid` | the town is no prize in the whole century, its stronghold holds, and the raid takes its next prize from the start (`raids._march`) | on the day the raid reaches the town or its stronghold falls; the raid then goes on (below) |
| `unrest` | not dealt in the whole century | by the year its row already draws |
| `conquest`: a conqueror moves his court in and storms the town | the storm is not dealt in the whole century (`grow_towns`) | on the century's last day. He moves in either way |

- **One row for each cause and town.** Every sack is keyed by its kind, its cause and
  its town (`act_identity` in `domain/ids.py`): each raid that took the town, the army
  whose march plundered it, the war that sacked it as a capital. A war's march, its
  sack of the capital and its later storm of one town are one act. The judge weighs its
  harms one by one: a ward against `conquest` alone leaves the plunder of the march.
- **The days are spent.** A war or a raid that was turned away keeps its dates and its
  end, the three days of a sack included (owner, 2026-12-19). In its plan the act is no
  longer `sacked`: the target surrendered, the stronghold was taken.
- **A ward names a town, not a stronghold.** A stronghold falls or holds as drawn, and
  only its town is spared. The town's ruler is not read: no loss depends on it.
- **A raid goes on to its next prize** (owner, 2026-12-19). `raids.py` hands on the
  whole road of the raid and, after the prizes it took, the towns it would have taken
  next, by the same scores. A raid turned away takes the first of them that it reaches
  on that day or later, that it has not visited and whose sack ends before the latest
  end of a war of the century (`spans.latest_end`). That visit is judged on its own day,
  and so on; with none left it goes home. A town it has passed is not visited, since its
  sack would come before the refusal. The visit adds a sack row, and the raid ends no
  earlier than it. What an owner's entry says the raid caused stays after it: a town whose
  sack would end later is not visited.
- **A storm** adds a sack of its own only when the same war has no act at the town yet,
  dealt or turned away: a war whose act a ward turned away does not storm the town later,
  also when the ward has ended. A town founded in the century has no rows; its harm is
  judged on the last day, with the storms.
- **What the state at the century's end decides is dated there:** a storm that adds a
  sack, a court that moves to a larger town or with a conqueror (both through
  `Undated.fixed`), and a fact no event sets, such as a new high seat (the last branch
  of `_fact_date`). Each takes the century's last year, at precision `century`, or a
  later end of its war in that year. Today a hash places them anywhere in the century,
  so a ward of its last years could change a row dated before it. A court that moves
  with a new house keeps the date of the house.
- **The `spared` row** is one per cause and town, keyed by both. It carries the date the
  harm had, names the harms, the attacker, the cause and the wards that held that day.

### Why a ward moves nothing else

| Draw | Hash of | Seed and salt |
|---|---|---|
| an army plunders a town | town's place, century | `history.plunder`, `.draw` |
| unrest | town's place, century | `history.plunder`, `.unrest`; its year: its row, `history.placement` |
| a raid: how many, how many towns, goes, holds | the two courts, or the stronghold's place | `history.raids`, `.count`, `.takes`, `.goes`, `.holds` |
| the lot of a prize | town's place, century | `history.raids`, `.prize` |
| the days of a war or raid | the war's row and its acts | `history.wars` or `history.raids`, the `refine.*` salts |
| the day of a sack no act places | the sack's row | the war's seed, `refine.day` |
| how much a plunder takes | town's place, century | `history.towns-courts`, `history.towns.scar` |

No key holds a ward or an outcome. A ward therefore removes a harm, adds a `spared`
row, and changes only what follows from the town's loss: later sacks of a raid it sent
on, the sizes at the century's end and the centuries after.

### A town's loss

- One severity is drawn for a town and century, as now: the share `s` of
  `towns.scar_shock`.
- The harms that stand are counted by day, then identity: plunder on a march, by a
  raid, in a storm, and unrest. The sack of a capital alone does not count; it keeps
  its own passing loss.
- The first takes `s`, the second `s / 2`, the third `s / 4` (owner, 2026-12-20: scars
  stack with less and less weight). Each row carries its own share.
- Growth takes the sum of `−log1p(−share)` as the town's shock. Residents already
  multiply the rows: two scars of 40 % keep 0.8 × 0.9 = 72 % of them.
- Until the last commit the whole `s` goes on the earliest harm by arms and on an
  unrest, as today's numbers have it.

### Lean spells

A ward against a drought or a cold spell takes the days it covers out of the spell, in
its town's market area: in each decade of the people step the spell's cut counts by the
share of its own days in that decade that no ward covers. The share is taken of the
spell's own days, not of the whole decade: where a spell begins or lifts inside a decade,
a ward over all its days there leaves no bite, and a ward beside them softens nothing. A
spell under way stops on the ward's first day and bites again after its last. Wards that
overlap are merged first. There is one `spared` row for a spell and town, on the first
day covered, in the century that holds that day. A pestilence is turned away when its
first day lies in the ward's days. The row of a trouble carries its day: day number
`ceil(start × D) − 1 + D`, `D` the days of a year; how long it lasts stays in years.

`Ward.lingering`, `wards.UnderWay` and the note `under_way` go.

### Days everywhere

An entry's start and end, a ward's and an effect's own years become whole day numbers,
the end being the first day no longer held: "through" a day ends before the next
begins. An instant dated to a day holds that day; dated to a year, that year. Fractions
of a year stay only in `share` and in the decades of the people step, both worked out
from day numbers. `levers.py` puts a cut in the decade that holds its day by the
calendar of entries.

### A state inside one century

`outlived` goes, and the snapshot is always the state of the century's last day. An
entry whose years lie inside one century sets nothing at the end of it:

| Lever | What the record says |
|---|---|
| `relation` with an overlord; `court_converted` with `lasts` | the entry's row with its start and length, a fact (`overlord`, `creed`) from its start, and the fact of who or what held before, or its end, from the day it is over |
| any other `relation` | the entry's row |
| `size_band` | the entry's row; sizes exist only at the century's end, so the fate is `not_reached` (`found_nothing`) |

The first two rows are `honoured`. Rules' rows that change the same relation or creed
in that century start after the entry's end (`Entry.ends_in` covers this case too).

### The strength of a day

Strength decides one dated fight only: whether a client that rises breaks free. Its
outcome is decided by the strengths in force on the first day of the year in which the
rising is placed.

- The risings rule draws that year (`placement.place`, the row's identity, the seed of
  `history.wars`) and hands it to dating (`Undated.placed`), which draws again only
  when something the rising follows ends later.
- Where strengths change inside the century, `settle_clients` runs once for each
  different set of strengths, and each rising takes its outcome from the run of its
  year. The outcomes are then pinned as `outcome_pins` pins those set by hand, and the
  final relations are worked out with the century's share, as now.
- Everything else that reads strength keeps the share: the relations of the snapshot,
  and through them who raids whom.

### What stays on whole centuries

| Case | Why | Fate and note |
|---|---|---|
| a setting of an override | rules read their settings once a century | `in_part`, `whole_century`, as now |
| strength in the relations of the snapshot; who raids whom | relations are one state a century | none, as now |
| kingdoms, borders and the people they are drawn from | the people step ends before the kingdoms; a ward against a trouble can still change rows of its century dated before it | none; the guide says so. Settled with continuing a build from the present |
| a town's size, its court, its trade | they answer once, at the century's end | none |
| a harm known only to its year | no day is drawn | none; the guide says it counts on the year's first day |
| the strength of a rising that its kingdoms' beginnings push to a later year | the outcome is needed before the war can be planned | none |

The code `whole_century` stays for overrides only. A ward is `honoured` in every
century its years touch. `_ward_fates` and `_protect_part` go.

### The toy century by hand

Days 0 to 99, the snapshot on day 99, a town T with a severity of 0.4, two raids: R1
reaches T on day 40 and R2 on day 99. The ward W of the one day 99 holds `99 ≤ day <
100`.

| | Without W | With W |
|---|---|---|
| proposals | R1 on 40, R2 on 99 | the same, since no draw reads W |
| judged | both stand | 40 < 99: stands. 99: turned away |
| rows | sack by R1 on 40, sack by R2 on 99 | sack by R1 on 40, the same row; `spared` on 99, caused by R2 and W |
| loss | 0.4 and 0.2; residents keep 0.72, the shock is 0.734 | 0.4; residents keep 0.8, the shock is 0.511 |
| snapshot of day 99 | both | R1 only |

- **Stepped again** from the snapshot before: the draws hash the same places, century,
  salts and seeds, W is read from the scenario, and the snapshot carries nothing about
  a ward. So the bytes are the same, with one `spared` row.
- **The century after** starts on day 100, which W does not hold: nothing is turned
  away a second time.
- **A ward of day 98,** or of days 41 to 98, changes nothing.
- **A ward of day 40** turns R1 away. R2 keeps day 99 and is now the first harm: 0.4.

### Building it

- **Build,** in this order, each commit green alone. "Next" is the number after the one
  the checkout holds then: the reviews of December planned numbers of their own.

| | Commit | Next number of | Lines, tests |
|---|---|---|---|
| 1 | whole days for entries, wards and cuts; the day of a trouble | authored, wards, history-troubles, history-people | 120, 80 |
| 2 | a state inside a century written with its interval; `outlived` goes | authored, fates | 110, 90 |
| 3 | lean spells by the days a ward covers; `under_way` goes | wards, history-people, fates, step | 90, 90 |
| 4 | a sack row for each cause and town; the loss on the earliest harm by arms, as the eleventh reading specifies | plunder | 70, 110 |
| 5 | two datings; what the century's end decides is dated there | dating, plunder, towns-courts, step | 120, 100 |
| 6 | the judge; masks and `_ward_fates` go; raids go on | wards, plunder, raids, wars, towns-courts, fates, step | 220, 200 |
| 7 | the strength of a rising's year | authored, risings, dating | 80, 70 |
| 8 | scars with less and less weight | plunder, towns-courts | 40, 50 |

  About 850 lines written and 300 removed in 17 files of `history/`, and 800 of tests.
  `spans@1` stays: it gains the days of the towns ahead of a raid, which no row shows
  without a ward.
- **With the code:**
  - `causes` becomes a function that returns its rows and is called at both datings;
    a member of the step is still written once (LW-R11), so the first result stays a
    local value and `WRITERS` in `tests/test_history_step_order.py` follows;
  - `_sacks_first` in `dating.py` went with commit 5: a sack in a war's draft is always at
    a town that stood when the century began, so the war's plan alone dates it;
  - the harness `benchmarks/history_reference` follows `Struck` and `Harm`.
- **Documents,** with the commit they belong to: the guide's table of when an entry
  acts and its part on warding a town (`docs/world-history.md`); the table in
  `scenario.md`; the codes, `sack` and `spared` in `data-model.md`;
  `schemas/history/fates-v1.schema.json`; a dated section in ADR-0162 and one in
  ADR-0172.
- **Tests:** `tests/test_history_harm_days.py`, new, holds the gate's tests. The tests
  in `test_history_wards.py`, `test_history_inside.py`, `test_history_wars.py`,
  `test_history_dating.py` and `test_history_pages.py` that state the behaviour of whole
  centuries are rewritten, not kept beside the new ones.
- **Gate:**
  - the toy century above as a fixture (its losses from commit 8 on; before it the whole
    0.4 on the first sack), every line of its table and of the list below
    it;
  - on the synthetic world, for one real sack of each kind (conquest, march, raid): a
    ward of the one day it falls on turns it away and leaves one `spared` row with that
    day; a ward of the day before and one of the day after leave every row byte-equal
    but the ward's own. For an unrest the same with years;
  - a ward of the century's last day turns away a storm, once; a ward that ends the day
    before does not;
  - in each of these pairs every event and fact dated before the ward's first day is
    byte-equal, but for the length of a raid the ward sent on;
  - a raid turned away goes on to the town its scores name next, on that day or later;
    two refusals in a row; none ahead; a stronghold falls and its town is spared;
  - two wars at one town and a ward on the day of one: the other's sack stands;
  - a blessing from 1240 leaves the rising of 1239, its war and its outcome byte-equal,
    and can turn one placed in 1240 or later;
  - a drought under way at a ward's start bites until that day and again after the
    ward's last, by the people of the market area; a spell and a ward over a century's
    turn leave one `spared` row;
  - an overlord and a creed inside one century: their facts start and end on the
    entry's days, the snapshot shows what held before, the fate is `honoured`;
  - a cut of people on the last day of a century kills in that century;
  - a century with a one-day ward on a real sack, stepped alone from the snapshot
    before: byte-identical;
  - without wards, 60 seeds to 1500 (`run.py` and `compare.py` in
    `artifacts/research-notes/review-eleventh-2026-12-21/a3`, up to commit 7): every
    snapshot byte-equal to the commit before, and the rows too but for those the commit
    names (1: the days of troubles and what follows them; 4: the sacks; 5: storms,
    court moves and facts at the century's end; 7: risings without a march). **Stop**
    and report if a snapshot differs;
  - commit 8 changes histories: report for three seeds the people in towns and the
    ten largest towns by century, before and after, and how many towns have two, three
    and more harms a century;
  - LW-R6's gates still hold, but for the rows of its two tables this section changes;
  - `ruff`, `pyright`, the fast tier and the files named under Tests.
- **Leave out:** a step by years; a network of dated dependencies over the century; a
  geometric mean of strengths; a day for unrest; a raid's way back; the ruler of a town
  on the day of a harm; the rules for continuing a build from the present (R1 to R7 of
  the eleventh reading), which belong to the package that does so.

## LW-R9: The player export against a twin world

- **Status:** done (2026-12-05, commits 9bbc0c2, 6dc4775 and 1691a94; the gate's
  numbers are in their messages, the fixes after its reviews in the later two).
- **As built:**
  - the export takes the rows the party gets first and works out everything it
    shows from them alone: a row the party does not get changes nothing in it. A
    fact it does not get ends none it does, and a renaming reaches the party only
    when the party gets it;
  - one exception: a known entity keeps the formula name the game master's record
    gives it, also when a hidden entity is why it has that name. Such a pair is
    not a twin, and the pairs' own check refuses it;
  - a place is exact only in the cell of a placed thing the party knows;
  - the manifest holds no hash of the build or of its knowledge settings; both are
    kept beside the secret in `player-secrets/`;
  - the leak scan is a net for a programming error: it does not look for a hidden
    name that the export holds for another reason, takes those reasons from the
    export's inputs and never from what it wrote, and a refusal names the hidden
    row and quotes the line;
  - `tests/test_history_player_twin.py` holds the pairs, built from a written
    history. Each is first checked to differ only in what the party does not get
    (rows, snapshot members, scenario rows and names), then the two exports must be
    the same bytes, manifest included. Six mutants made by hand each fail a pair;
  - `history-knowledge-v4`.
- **After:** LW-G1, LW-R7. Reworks LW-G1.
- **Read:** `history/pipeline/player.py`, `tests/test_history_player_export.py`; the
  [outside view](../../../research/living-world/2026-12-03-outside-view-on-the-living-world.md#knowledge-and-the-player-version).
- **Why:** the export's tests look for named strings. A leak by a count, an order, a
  centroid or a statistic of the search index holds no such string.
- **Build:** tests on the synthetic world with pairs of builds that differ only in
  something the observer cannot know and whose consequences the observer cannot know
  either, one pair for each kind of row the export can withhold. The two player
  exports are byte-identical: pages, map data and the search index. Where a pair shows
  a leak, the export is corrected and its `ALGORITHM` bumped.
- **Gate:** the pairs pass; one mutant made by hand that leaks a count fails them; the
  export's other tests still pass.
- **Leave out:** beliefs of groups; distortion of accounts.

## LW-R10: Figures as a report

- **Status:** done (2026-12-05, commit c544343; the gate's numbers are in its
  message). **After:** LW-B0, LW-B9c. Reworked LW-B0.
- **As built,** where it departs from the text below:
  - `sources` starts its builds through `tools/heavy.py` and is itself started
    without it. It holds `artifacts/history-figures/sources.lock` for its run; a
    second run there is refused, naming the holder;
  - it refuses at its start: an output whose `report.md` or `report.json` exists;
    `--files` or `--remove` when neither side is `.`; a path with a drive, a root
    or `..`, or one that lies outside the copy; a `DIR/old` or `DIR/new` without
    the marker `.report-copy` it writes into each copy; and an `again/` folder
    that a failed repeat marked (`.failed-repeat`), until it is moved or deleted;
  - a kept build is reused only when its manifest's `runtime`, the source
    fingerprint and `map_maker_version` aside, is what a build made now writes.
    The Files table has a column Runtime: `same`, or the keys that differ;
  - a folder without a manifest is removed and built again when its newest file
    is older than ten minutes; a younger one stops the command, since a build
    may still be writing it. A build's measure is removed with it. Measures and
    `last-report.json` are written whole;
  - the removal at the end waits for a report of status 0, and
    `last-report.json` must name two fingerprints of 64 hex digits, or nothing
    is removed. The last line names every other folder left in the builds;
  - the Scenario column compares the resolved scenarios without the planet's
    path, which a build writes from its own folder. In `sources` a pair of one
    fingerprint whose resolved scenarios differ is a failed repeat too; in
    `compare` it stays `differs`;
  - a build's time limit is two minutes a century and two more; a build the
    guard gave up on (status 75) or timed out ends the command with status 1 and
    keeps what was built; under 8,000 MB available the command refuses and does
    not wait;
  - the measures of the record read the rows through `read_rows`; `measure`
    holds the manifest's `runtime`, and `MEASURE_FORMAT` is 2; `compare` pairs by
    order and refuses one folder on both sides;
  - `figures.leagues` gives no share for a century without people.
- **Read:** `benchmarks/history_reference/figures.py`, `product_history.py`,
  `history_view.py` and the harness's `README.md`;
  `tests/test_history_reference_figures.py`; `history/adapters/build_files.py`
  (`read_build`, `read_century`, the manifest's `files` and `runtime`);
  `history/application/build.py` (`HISTORY_SOURCES`);
  `terrain/adapters/build_identity.py` (`source_sha256`);
  [rules, figures to keep](../rules.md#figures-to-keep); the
  [outside view](../../../research/living-world/2026-12-03-outside-view-on-the-living-world.md#judging-plausibility);
  root `AGENTS.md`, "Heavy runs" and "Sessions and context".
- **Found:**
  - `figures.py` fails a history (status 1) when a value lies beyond three errors of the
    references' mean, or cannot be measured. The error is `s · √(1 + 1/3)`. For the
    three values of the end (kingdoms, leagues and their share) `s` is the spread of
    the three references alone, with two degrees of freedom: a sound value lies beyond
    three errors 9.55 % of the time. For the others `s` is the larger of the spread and
    the bootstrap error over the window; where the bootstrap sets it and is right,
    0.27 %. Four more values have `s` equal to their spread. A sound history then fails
    somewhere between about 29 % (three values) and 52 % (seven) of the time, with the
    values taken as independent. The research report's 5 % assumed every error known.
  - It cannot tell a change from seeds. A and A2 of LW-B9c, one source on two seeds,
    lie 1.8 errors apart on towns plundered under a large state (−0.3 and −2.1), and
    A2 has two values beyond two errors.
  - Measured on the three reference histories (2026-12-04): `figures.py` gives every
    value of `FIGURES.reference` to three decimals. Reading all thirty ends in place
    of the last eleven moves the means by at most 1.6 errors (towns under a large state,
    68 against 70 %) and changes the spread of the three by a factor of 0.26 to 1.86,
    with no gain that shows.
  - The world keeps changing to 3000. Read at 1500, the last eleven ends give 150
    kingdoms against 470 at 3000, 32 raids a century against 113, 2.5 risings of
    provinces against 7.8, and no court that changes faith and no frontier of faith
    (0 %). At 2000: 220 kingdoms, 59 raids, 2 % near a frontier. On a shorter span the
    seeds also scatter more: at 1000 the spread of the three references is 1.5 to 6.7
    times the error at 3000 for 10 of 20 values, at 1500 up to 4.1 times.
  - The builds of LW-B9c can no longer be read: the reader refuses a build of another
    `BUILD_VERSION`. Old builds go stale when the build files change.
  - A build's manifest holds the sha256 of every file of every century and the source
    fingerprint of the run (`runtime.package_source_sha256`, over the terrain layers
    and `history/`). Two builds therefore show where they part and whether one source
    made them. No tool compares two builds.
  - No tool reads the sacks of one town or the dates of rows; `HistoryView` holds
    neither. A generated sack has exactly one participant of role `town`
    (`pipeline/plunder.py`); an authored one may name its town as `target`
    (`domain/text.py`). Generated rows are dated to the day by dating, to the year by
    the troubles, and otherwise keep the century's first year at precision `century`:
    122 of the 2,751 sacks of A's last 1,000 years. The reference scenario has 360
    days a year.
  - Terrain files are often changed in the checkout by other sessions, so a copy of the
    working tree is no fixed source.
- **Order:** any time; it changes no rule and no file a build fingerprints.

### What it changes

The figures stop being a gate. A change of a rule is read in a report: the reference
scenario built on the same seeds at the source before the change and at the change,
and per figure the difference. The report fails nothing. What fails is an exact
promise: a test, and a pair of builds of one source that differ.

### What is built

| Item | Value |
|---|---|
| Scenario | the reference scenario of LW-B9c, `artifacts/research-notes/living-world-port/b9c/reference.scenario.json` (`REFERENCE_SCENARIO`; `--scenario` gives another). Every build reads the planet build it names |
| Seeds | three: the scenario's seed and the next two (20261118, 20261119, 20261120); `--seeds` gives another count |
| Span | the whole history, 100 to 3000: about 27 minutes and 5.6 GiB a build |
| Sources | each a commit: old, the one before the change; new, the change. `.` stands for HEAD with the files named by `--files` copied over it from the checkout (the package's own changed and new files, as the frozen-copy recipe of the root `AGENTS.md` does) and the files named by `--remove` deleted (those the package deletes) |
| Reuse | the old side's builds are taken from the last report when they have the old source's fingerprint, the same scenario file and the same span; so a package usually builds three histories, about 80 minutes of guarded runs. When both sides have one fingerprint nothing is reused: the new side is built again in a folder of its own |
| Order | one build at a time through `tools/heavy.py` with `--timeout` two minutes per century (60 for a whole history); 8,000 MB available before the command starts |

A shorter span does not serve for the package's report. Its last 1,000 years are
another world: a third of the kingdoms and raids, no change of faith to measure, and
too few sacks of one town. Its seeds scatter more than the errors of `FIGURES` say,
so its shift cannot be read. Builds to 1000 take 27 % of the time and still show
nothing of the late rules. `--until` stays as an option for a first look while a rule
is tuned, with no rule for reading it.

### The command

~~~text
python -m benchmarks.history_reference.report sources OLD NEW --output DIR
       [--files PATH...] [--remove PATH...] [--scenario FILE] [--seeds 3]
       [--until YEAR]
python -m benchmarks.history_reference.report seeded SCENARIO [--seeds 3]
python -m benchmarks.history_reference.report measure BUILD --output FILE.json
python -m benchmarks.history_reference.report compare --old X... --new X... --output FILE.md
~~~

- **`sources`** refuses at its start, before any build, an output whose `report.md`
  exists. It copies each source into `DIR/old` and `DIR/new` by `git archive COMMIT
  src benchmarks`, and for `.` copies the `--files` over the copy of HEAD and deletes
  the `--remove` paths from it. Copies are made again on every run, also a resumed
  one (seconds).
- **Seeded scenarios** are written once to
  `artifacts/history-figures/scenarios/<scenario>/seed-N.scenario.json`, `<scenario>`
  the first 12 hex digits of the sha256 of the scenario file given: the scenario's
  JSON with `seed` set and `planet` made relative to that folder, and nothing else
  changed. Both sides, and a later report in another `DIR`, read these same files:
  each source reads them with its own reader, both read one planet build, and the
  resolved scenarios of a pair have one sha256 unless a source resolves otherwise.
  `seeded` writes them for any scenario and prints their paths, for a package that
  builds two scenarios at one source and reads them with `compare` (LW-K6, LW-K7).
- **Builds** are kept under `artifacts/history-figures/builds/<fingerprint>/<span>/`,
  `<fingerprint>` the first 12 hex digits of the source's, `<span>` the first and last
  year and `<scenario>`; each seed in `seed-N`, its measure beside it in
  `seed-N.json`. When both sides have one fingerprint, the new side is built into
  `again/seed-N` under the same folder, so the pair is two runs and never one build
  read twice. A build is made by `tools/heavy.py
  --timeout T -- python -m map_maker history build FILE --output OUT --until YEAR` with
  `PYTHONPATH` the copy's `src` as a `C:/...` path, then measured by `measure` with the
  copy's own harness (`PYTHONPATH` the copy and its `src`). A build with a manifest is
  kept, so a stopped run goes on; its measure is kept with it when the measure names
  the copy's harness (`harness_sha256` below), and is made again otherwise (seconds).
  A folder without a manifest, left by a stopped or timed-out build, is removed and
  the build made again (`history build` refuses an existing output).
- **Removal.** `artifacts/history-figures/last-report.json` names the two
  fingerprints of the report written last. When a report is written, `sources`
  removes the builds of those two that are not its own sides, the `again/` builds
  when its sides have one fingerprint, and then names its own two there; nothing
  else is removed. A report run again against the same commit before thus reuses
  its old side, and the new side waits for the next package as its old side.
  Folders that a stopped report or another session left are not touched: the
  command's last line names them with their size, and the whole folder may be
  deleted by hand at any time.
- **Why each source measures its own builds.** The reader refuses a build of another
  `BUILD_VERSION` (the builds of LW-B9c can no longer be read). A package that changes
  the build files would otherwise leave its old builds unreadable.
- **`measure`** writes one build's values to a new JSON file: `format` (an integer,
  `MEASURE_FORMAT` in `report.py`, raised when its keys change, as a package that
  changes `figures.py` does), `harness_sha256` (the sha256 over the `*.py` files of
  the `benchmarks/history_reference/` that measured it: the build's fingerprint does
  not cover the harness), the figures by key, the two measures of the record, and
  from the manifest its seed, `planet_sha256`, `scenario_sha256`,
  `runtime.package_source_sha256`, every century's year, the sha256 of each file and
  the algorithm identifiers. It reads one century at a time.
- **Its source check.** Each copy's fingerprint is `source_sha256(copy/src/map_maker,
  HISTORY_SOURCES)`. Every build must carry its copy's fingerprint in
  `runtime.package_source_sha256`; one that does not ran another source (the editable
  checkout instead of the copy) and fails the command.
- **`compare`** takes measure files, or builds, which it measures with the harness it
  runs in (for builds of one source, as LW-K6 and LW-K7 compare scenarios). It pairs
  them by order. A pair must have one seed, one planet and the same century years;
  otherwise it is refused, naming both. Values are paired by key; a key on one side
  only is `n/a` on the other, and two formats are named in the report's head. It
  writes `FILE.md` and `FILE.json`, both new.
- **Status:** 0 with the report written. 1 when a pair is refused, a build ran another
  source, or a pair of one fingerprint and one resolved scenario has a file whose
  sha256 differs: that is a repeat that failed, and the report names the first century
  and file.
- **Time and memory:** `measure` reads one century at a time. The probe read the rows
  of a whole build in 2 seconds and a reference history's figures in 3, under 1 GiB;
  a product build's figures add the planet's positions, under 3 GiB.

### The report

`report.md` has two tables, one line on dated rows, and the commands that made it
(sources with their commit and fingerprint, scenario, seeds, span, measure formats).

**Files**, one row per pair:

| Column | What it holds |
|---|---|
| Seed | the pair's seed |
| Old; new source | the first 12 hex digits of each fingerprint |
| Scenario | `same` when the resolved scenarios have one sha256, else `differs` |
| First century that differs | the first century with a file whose sha256 differs, and the file; `none` |
| Algorithms | every algorithm identifier that differs between the two manifests, as `history.plunder: plunder@2 → plunder@3` |

**Figures**, one row per figure, values of several kinds joined by `; ` as
`figures.py` prints them:

| Column | What it holds |
|---|---|
| Figure | the label (`FIGURES`, then the measures below) |
| Earth | Earth's value, where `FIGURES` has one |
| References | the references' mean ± error, as `figures.py` prints them |
| Old | the mean over the seeds of the old builds' values |
| New | the same of the new builds |
| New − old | the mean over the seeds of each pair's difference |
| By seed | each pair's difference, in the order of the seeds |
| Shift | New − old in errors of a difference: `(new − old) / (s · √(2/3))`, `s` the figure's `spread`. Blank for the measures of the record, which have none, and for every value when the span is not 100 to 3000: the constants are of that span |

A value that cannot be measured is `n/a`, and so is every column it enters. Were old
and new two unrelated histories of one process, a shift would lie beyond two for about
one value in twenty. A pair shares its seed and its first centuries, so the error is
too large where the two part late: a shift is understated, never overstated.

**Dated rows**, one line: the busiest year of the century and its share of the dated
rows, old and new, mean over the seeds. `report.json` holds every value of every
build, each pair's file comparison and the hundred shares of dated rows per build.

### The years read

The figures read, as now, the last eleven ends of centuries of the span (`WINDOW`):
the last 1,000 years. The two measures of the record read the rows of the same years:
the events of the century files whose end lies after the first end in the window, up
to the last (2001 to 3000 for the whole history).

All thirty ends are not read. On the three references they move no mean by more than
1.6 errors and narrow the spread of the three for some values and widen it for
others, so the gain does not show. They mix in a world still filling: in the first
1,000 years there is no faith to change and a third of the kingdoms, while Earth's
figures and the constants in `FIGURES` are of a full world and of eleven ends.
Changing the window would also change every constant, and the reproduction of the
references with it.

### Two measures of the record

Both read `events.jsonl` of each century file through `read_century`, and nothing
else. Only rows of origin `generated` count: an authored row is the owner's, and its
date and town are what the owner wrote.

- **Sacks of one town.** A sack is a generated event of kind `sack` whose `start` has
  precision `year` or `day`; a sack at precision `century` carries the century's first
  year, which would invent gaps, and is left out. Its town is its one participant of
  role `town` (a generated sack with none or two is an error). A town's sacks in the
  years read are ordered by `start` (year, then day). A gap is the difference of the
  `start` years of two successive sacks of one town, in whole years; a town's first
  sack in the years read has none, also when it was sacked before them. Values:
  - **Sacks**, the number of these rows;
  - **Towns sacked once, %** of the towns sacked at least once;
  - **Years between sacks of one town**, the 10th, 50th and 90th percentile of the
    gaps (linear interpolation, `numpy.percentile`); `n/a` under 20 gaps;
  - **Sacks within a century of the town's last, %** of the gaps: a gap under 100
    years.
- **Dated rows by year of the century.** A dated row is a generated event whose
  `start` has precision `year` or `day`. Its year of the century is `year mod 100`,
  read with 0 as 100: 1 is a century's first year, 100 its last, the snapshot's.
  Values:
  - **Dated rows in a century's first year; last year; busiest year, %** of the dated
    rows: the shares at 1, at 100 and the largest of the hundred (its year in the
    JSON). A flat spread gives 1 %;
  - **Rows at the precision of a century, %** of the generated events in the years
    read.

On A and A2 of LW-B9c (one source, two seeds; 2001 to 3000), read from their rows:

| Measure | A | A2 |
|---|---:|---:|
| Sacks | 2,629 | 2,220 |
| Towns sacked once, % | 93.8 | 94.0 |
| Years between sacks of one town (10th; 50th; 90th) | 49; 185; 567 | 69; 175; 470 |
| Gaps; within a century, % | 178; 27.0 | 145; 20.7 |
| Dated rows in the first year; last year; busiest year, % | 0.9; 6.7; 6.7 | 0.5; 6.5; 6.5 |
| Dated rows in years 91 to 100, % | 24.7 | 25.4 |
| Rows at the precision of a century, % | 96.0 | 96.5 |

To 1500 (501 to 1500) the same sacks give 20 and 16 gaps, so A2's percentiles are
`n/a` there.

The busiest year is the last, the snapshot's, at six to seven times a flat share, and
the last ten years hold a quarter of the dated rows: the century's tick shows.

### What stays a failure

| Promise | Checked by |
|---|---|
| A ward turns its harm away; the same build without it shows the harm | `test_history_wards.py`, `test_history_inside.py` (pairs on the synthetic world) |
| Every entry has a fate in every century it acts in, with its notes | `test_history_fates.py` |
| An identity depends on what began, where and when, never on the order of a run | `test_history_domain.py` (the same origin, the same identity), `test_history_dating.py` (`test_the_same_rows_give_the_same_dates_in_any_order`), `test_history_kingdoms.py` and `test_history_relations.py` (identities kept) |
| A repeated build gives the same files; a continued build equals one that ran through | `test_history_step.py` (`test_a_repeat_gives_the_same_bytes`, `test_a_run_stopped_and_continued_equals_one_that_ran_through`), `test_history_build.py` (the resolved file, continued builds), `test_history_wards.py` (`test_a_build_with_a_ward_is_repeated_byte_for_byte`), `test_history_inside.py` (a century stepped alone) |
| Each value of a century is set once | `test_history_step_order.py` |
| The player export shows nothing the party does not know | `test_history_player_twin.py`, `test_history_player_export.py` |
| The same on the reference world: a repeat gives the same files | missing as a check (recorded runs only): `compare` fails a pair of one source and one scenario whose files differ |
| A build is of the source it names | missing: `sources` fails a build whose fingerprint is not its copy's |

No check is added for a ward, a fate or an identity on the reference world: the pairs
on the synthetic world hold them exactly, and the report would see them only as noise.

### What a package that changes a rule shows

A package that bumps an algorithm identifier of history:

1. names in its section, before its run, the figures it expects to move and which way;
2. runs `report sources` of the commit before it against its own source, the whole
   history on three seeds, and keeps `report.md` and `report.json` under
   `artifacts/research-notes/<package>/`;
3. puts the Files and Figures tables in its commit message, or in its dated research
   report with a link from the message. For each expected figure it says whether it
   moved as expected. For each other figure with a shift beyond two it gives one line:
   the cause, or "seeds" when its differences by seed do not share one sign;
4. passes the tests of the exact promises above.

Nothing else fails by number. The orchestrator reads the report in its review; a figure
that moves the wrong way is a finding, as a test that passes on a mutant is. A package
that bumps no identifier of history needs no report. The changed words of "Done means"
and of the gates that named the figures are in the plan's README, LW-B0, LW-B9c, LW-B11,
LW-D1, LW-H2, LW-K6 and LW-K7.

### Building the report

- **Build:**
  - `benchmarks/history_reference/rows.py`: `Sacks` and `Dated` (frozen dataclasses of
    the values above, `Dated.shares` the hundred shares), `sacks(build, first, last)`
    and `dated(build, first, last)`, `first` and `last` ends of centuries, reading one
    century at a time through `read_century`.
  - `benchmarks/history_reference/report.py`: `sources`, `measure` and `compare` as
    above; `copy_source(commit, files, removed, folder) -> str` (the copy's
    fingerprint), `harness_sha256(folder) -> str`,
    `seeded(scenario, seed, folder) -> Path`, `measure(build) -> dict` (the figures,
    `Sacks`, `Dated` and the manifest's fields), `pair(old, new) -> Pair` (the Files
    row), `write(pairs, path)`; `REFERENCE_SCENARIO`, `MEASURE_FORMAT`, `BUILDS`,
    `SCENARIOS`, `LAST_REPORT`.
    Builds run as child processes through `tools/heavy.py`; the command itself holds
    one measure at a time.
  - `benchmarks/history_reference/figures.py`: no status. `FAIL`, `MARK`,
    `Figure.kept`, `OUT` and the verdict lines go; `main` prints every value with its
    distance in errors, `(+0.4)`, and `n/a` for a value it cannot measure, and returns
    0. The JSON loses `passes` and `kept`. The module docstring says the figures are
    for reading and that `report.py` compares sources. The docstring of `Figure` is
    corrected: "for the means of the last centuries, the standard deviation alone"
    fits the kingdoms and leagues of the end, not the risings of provinces, whose
    spreads (0.893 and 0.626) are their bootstrap errors.
  - `tests/test_history_reference_figures.py`: the test of the status becomes one that
    a value beyond three errors prints its distance and returns 0;
    `test_the_references_lie_within_their_own_errors` keeps its distance under two; the
    build test expects 0 and `n/a`.
  - `tests/test_history_reference_report.py` (new), on the synthetic world and on
    builds written by hand (`BuildWriter`, as the figures test does).
  - Documents: the lines in the wording list
    (`artifacts/research-notes/living-world-r10/lw-r10-wording.md`: rules, the
    harness's README, the plan's README and board, LW-B0, LW-B9c, LW-B11, LW-D1,
    LW-H2, LW-K6, LW-K7, `history/AGENTS.md`, `tests/README.md`).
- **Gate:**
  - tests: two builds of the synthetic world, one source, scenario and seed, to 400:
    every difference 0 or `n/a` on both sides, first century that differs `none`,
    status 0. Two builds written by hand with one runtime, seed and resolved scenario
    and one event changed in their second century: status 1, naming that century and
    `events.jsonl`. A pair of two seeds, and a pair of two spans, is refused. Two
    measure files of two formats pair their common keys and name both formats. On a
    build written by hand with a town sacked in 1210, 1230 and 1390 and another in
    1250, all at precision `day`, one sack at precision `century` and one authored
    sack: the sacks give 4, towns sacked once 50 %, gaps 20 and 160 (percentiles `n/a`
    under 20 gaps; 21 gaps give theirs) and 50 % within a century. Dated rows in known
    years give their shares, a year 1300 counted as 100 and a year 1201 as 1, and
    neither a row at precision `century` nor an authored row is counted. A build of
    another source than its copy fails `sources` (the check run on a hand-made
    manifest). With a stand-in for `history build`: a folder without a manifest is
    removed and built again; two sides of one fingerprint are built into two folders
    (`seed-N` and `again/seed-N`); a kept measure of another harness is made again; a
    report written after another removes that report's sides that are not its own,
    keeps an old side both share, and removes no other folder; `seeded` writes the
    same bytes as `sources` does; a path given
    to `--remove` is absent from the copy. `figures.main` on a value beyond three
    errors returns 0;
  - the report of the three reference histories is reproduced: `figures.py` on
    `out-rN/t/towns-siterefN-quick-100` for N = 1, 2, 3
    (`artifacts/research-notes/living-world-refs/`, 6 seconds a run) gives every value
    of `FIGURES.reference` to its three decimals, each within two errors of the mean;
  - a source compared with itself differs by nothing: `report sources HEAD HEAD` on
    this package's commit (the commit before has no `measure`), three seeds `--until
    1000` (six builds, the new side in `again/`, about 45 minutes). Status 0, one
    fingerprint, every file of
    every pair identical, every difference 0 or `n/a` on both sides (at 1000 both
    values of faith are 0 and the third cost of a plunder cannot be measured for two
    of three seeds), every shift blank. The time and peak memory of a build and of a
    measure go in the commit message.
- **Leave out:** Earth's distributions as gates (the sizes and lifetimes of states,
  reigns): they stay a reading list. New reference histories, and a bootstrap of
  errors in the harness: the report compares sources, not a history with a fixed
  past. A test of significance over the report, and a span or seed count chosen per
  figure. Prototype histories in the report: they have no record. Authored rows in
  the two measures.

## LW-R11: Each value of a century is set once

- **Status:** done (2026-12-05, commits 877a496 and 71a624e; the gate's numbers are
  in their messages, the fixes after its review in the second).
- **As built,** where it departs from the text below:
  - `write_once` and `StepError` live in `pipeline/authored.py`, which the step
    imports; `radius_km` stayed a property that reads `overrides_before`, and of the
    plan's methods only `against` takes its overrides as a parameter;
  - no member has a default but the plan's gathering members (`GATHERING`, pinned
    by a test); `kingdoms` is written `None` where the path without kingdoms is
    chosen;
  - a dict stored as a member outside `GATHERING` is stored as a read-only copy, a
    list as a tuple, a set as a frozenset; nested containers are not converted;
  - with faiths off the faith members are written by the block before the faith
    stage that does not run, and `empty` where the path is chosen. `WRITERS` holds
    the path with kingdoms and faiths; `NO_FAITH` and `EMPTY_PATH` allow the other
    block only on their own path;
  - the recorder sees every change in place of a gathering container and refuses
    one changed through another name.
- **After:** LW-B9a. Reworks LW-B9a.
- **Read:** `history/pipeline/step.py` (`century`, `_kingdoms`, `_middle`, `_end`,
  `_empty`, `_fates`, `_others`, `causes`, `_Edits`, `_state_facts`, `Work`, `_Clock`);
  in `authored.py` `Century` (`of`, `resolve`, `against`, `province_steer`,
  `claim_relations`, `client_steer`, `kingdom_local`, `row`, `settle`, `bounds`,
  `Claims`); `tests/test_history_step.py`, `tests/test_history_authored.py`
  (`AUTHORED`), `tests/test_history_wards.py` (`ALL`);
  `benchmarks/history_reference/century.py`; the
  [outside view](../../../research/living-world/2026-12-03-outside-view-on-the-living-world.md#architecture).
- **Why:** a stage that reads what a later stage of the same century writes, or reads
  the entry list a second time, gives a build that depends on an order nobody stated.
  A stage of the step is not handed its inputs: it reads members of `Work` and of the
  plan (`authored.Century`), often through locals bound earlier, so a list of declared
  reads cannot be checked. An order dependence needs a value that changes after
  someone read it, or a read before the value exists. Both can be refused.
- **Found:** a block is the part of `century()` between two calls of the clock, named
  by its stage and its place (`history.relations` runs three times). On the synthetic
  world, 100 to 400, with `AUTHORED`, with `AUTHORED` and a ward of all harms, with
  faiths off, and on the path without kingdoms:
  - **written twice:**
    - `plan.overrides`: made with the kingdom scopes carried from the century before,
      replaced in `resolve` (the first `history.relations`) with this century's. Before
      `resolve` only division and `province_steer` read it, and neither reads kingdom
      scopes: a kingdom-scoped `DIVISION` is refused when the scenario loads
      (`world.py`), `Overrides.divided` skips kingdom scopes, and `province_steer` and
      its `against` pass no kingdom. The two values act alike; two names keep the read
      honest;
    - `plan.towns`: by `history.town-sites` and again by `resolve`, the same mapping;
    - `plan.kingdoms`, `plan.union_clients`: once each, over a default;
    - `work.court_record`: twice in the first `history.faith-court`
      (`_converted_by_hand`);
    - `work.spared`: a list from the people stage, extended by `history.towns-courts`;
    - `work.union_clients`: the same list as `plan.union_clients`;
    - `work.sites` and `work.town_ids`: reset by `_empty` on the path without kingdoms;
    - `work.rows`: gathered by the stages, every key rewritten by `_Edits.apply` in
      `history.step`, then replaced whole by `history.dating`;
  - **read before it is written** (its default): `work.pins` and `work.unified` with no
    entries; `work.court` in `_end` with faiths off; `work.bond` in the first century
    when `LOYAL` is off (written only with kingdoms before or `loyal`); `work.fates` in
    `Work.century()` without a ledger; `work.settled` on the path without town sites;
    `work.empty` in `_fates`;
  - **keys written by another block:** `rows["history.town-sites"]` by
    `history.towns-courts`; `rows["history.wars"]` by the second `history.plunder`;
  - **changed in place:** no array of a member, at two levels deep, after it was set
    (all four runs pass with them read-only). The plan's gathering members change in
    place: `claims`, `fits`, `resolved`, `applied`, `beliefs`, `union_realms`,
    `province_risers`, `provinces`, `clients`, `realms_given`, `acted`, and the
    ledger's notes (also through `overrides.decisions`); `found_scopes` in `resolve`;
  - **the entry list read twice:** `authored.entries` in `century()` and in
    `Century.of`. `world.acting` and `world.schedule` are read in several blocks; the
    world keeps the schedules, so the reads agree;
  - no block reads a member a later block writes, besides the cases above.

### What it changes

- **Set once.** Every member of `Work` is written once in a century and has no
  default: until it is written it does not exist, and a read raises `AttributeError`.
  Binding it to a local is such a read. `Work.__setattr__` refuses a second write with
  `StepError("work.power is written twice: ...")`. A top-level array is made read-only
  when it is written. The step enforces this in every build: a dictionary lookup per
  write, about 150 a century.
- **The plan** refuses a second write of a member after it is made, as `Work` does.
  Only the gathering members keep a default (`claims`, `fits`, `resolved`,
  `applied`, `beliefs`, `acted`, `union_realms`, `province_risers`, `provinces`,
  `clients`, `realms_given`): empty containers that blocks add keys to, each key by
  one block (the table below). `kingdoms` has none: `resolve` writes it, and where
  the path without kingdoms is chosen it is written `None` once, which `row` and
  `bounds` read there.

  `towns`, `overrides`, `found_scopes` and `union_clients` have no default.
- **A block that runs writes every member it owns,** empty where it has nothing:
  `pins=()`, `unified={}`, `authored_rows={}`, `authored_causes={}`, `steer=None`,
  `bond=None` when there were no kingdoms before and `loyal` is off, `fates=()`
  without a ledger. With faiths off the faith blocks write their members once as
  `None` or `()` where they would run: `court`, `court_record`, `holy_record` and
  `land` `None`, `holy` `()`. On the path without kingdoms the blocks that do not run
  write nothing, and nothing reads their members.
- **Two values, two names:**
  - the plan keeps `overrides_before` (made by `of`) and `overrides` (written by
    `resolve`); division, `province_steer` and its `against` calls read
    `overrides_before`, everything after `resolve` reads `overrides`. `against` and
    `local` take the `Overrides` they use as a parameter. `radius_km` is a member of
    its own, made with the plan;
  - the plan keeps `carried_scopes` (made by `of`) and `found_scopes` (written once by
    `resolve`: the carried and the newly found);
  - `resolve` no longer writes `towns`; `history.town-sites` does, once;
  - `work.spared_troubles` (made with `Work`, a tuple) and `work.spared` (written by
    `history.towns-courts`: the troubles', wars', raids', plunder's and towns', in that
    order);
  - `work.court_record` is worked out in a local and written once;
  - `work.union_clients` goes: its readers read `plan.union_clients`, a tuple;
  - `_empty` writes neither `sites` nor `town_ids`; `century()` writes `work.empty`
    once, where it chooses the path, and tests `len(sites.node)` before
    `work.settled`;
  - `work.rows` is gathered by the stages; `history.step` writes `work.linked` (the
    rows with their causes, `_Edits.apply`'s result, a new dict) and
    `history.dating` writes `work.dated`. On the path without kingdoms `_empty` writes
    `dated` (its rows need no dating) and no `rows` or `linked`. `Work.events()` and
    `Work.century()` read `dated`, so `_fates` (`plan.after_dating`) reads `dated` on
    both paths.
- **The entry list is read once:** `Century.of` takes the tuple `century()` read.
- **Outputs do not change:** every value is the one read today; the order of `spared`
  and of the keys of `rows` stays. `step.ALGORITHM` stays.

### Who writes what

`Work` and the plan, by block, on the path with kingdoms. Keys of a gathering
container are written by one block each; that block may add to a key's list.

| Block | Writes |
|---|---|
| `Work(...)`, plan `of` | `year`, `settings`, `previous`, `people`, `plan`, `ward`, `ledger`, `under_way`, `spared_troubles`; plan `scenario`, `year`, `active`, `reaching`, `lingering`, `ledger`, `radius_km`, `overrides_before`, `carried_scopes` |
| choice of path | `empty` |
| `history.town-sites` | `sites`, `town_ids`, `old`; plan `towns` |
| `history.division` | `rivers`, `divided` |
| `history.kingdoms.potential` | `potentials` |
| `history.kingdoms` | `ruled`, `settled` |
| `history.unions` (1) | `pins`, `steer`, `merger`; plan `union_realms`, `province_risers`, `provinces`, `realms_given`, claims `rising/province`, `realm` |
| `history.kingdoms.falls` | `fallen` |
| `history.kingdoms.lineage` | `link`, `kingdoms`, `ids`, `ever`, `realm`, rows `history.kingdoms.lineage` |
| `history.relations` (1) | `borders`, `power`, `plain`, `authored_rows`, `unified`; plan `kingdoms`, `overrides`, `found_scopes`, `resolved`, fits of unions |
| `history.faith-court` (1) | `court`, `court_record`; plan `beliefs`, applied and fits of courts, claims `creed` |
| `history.houses` | `ruling`, rows `history.houses` |
| `history.risings` (1) | `provinces`, `bond`, `risen`; plan `union_clients`, `clients`, claims `rising/client`, `overlord`, `stance`, relations |
| `history.relations` (2) | `clients`; plan applied and fits of relations and risings |
| `history.risings` (2) | `client_rows`, `authored_causes`, rows `history.risings` |
| `history.relations` (3) | `relations`, rows `history.relations` |
| `history.house-seat` | `seat`, `unified_clients` (`_union_clients_taken` runs before the clock names the next block) |
| `history.faith-court` (2) | `holy`, `holy_record`, rows `history.faith-court` |
| `history.wars` | `others`, `wars` |
| `history.raids` | `cap_town`, `worth`, `raided`, rows `history.raids` |
| `history.plunder` (1) | `shock`, `harm` |
| `history.towns-courts` | `grown`, `spared`, rows `history.town-sites` and `history.towns-courts`; claims `size` |
| `history.plunder` (2) | `plundered`, `drafts`, rows `history.wars` and `history.plunder` |
| `history.roads` | `roads` |
| `history.unions` (2) | `after`, rows `history.unions`; `fixed` made, with the keys of unions set by hand that break |
| `history.faith-land` | `land`, rows `history.faith-land` |
| `history.troubles` | rows `history.troubles` |
| `history.step` | rows `history.wards`, `history.authored`; keys of `fixed` from the causes and the wards; `results`, `same_date`, `linked`, `columns`, `snapshot`; fits of wards |
| `history.state-facts` | `linked["history.state-facts"]` |
| `history.dating` | `dated`, `plans` |
| `history.fates` | `fates`; reads the ledger, which every block may note in |

`fixed` gathers from two blocks, as `rows` does from many: each key by one of them.
On the path without kingdoms `_empty`, in `history.troubles`, writes `dated`,
`columns`, `snapshot` and `fates`.

### Building the set-once step

- **Build:**
  - `pipeline/step.py`: `StepError`; `Work` with `field(init=False)` members and
    `__setattr__` refusing a second write and making a top-level array read-only;
    the renames, the single writes and the empty values above; `causes(work, linked)`
    and `_state_facts` read the `linked` they are handed, `plan.bounds` the events of
    `linked`; `events(rows)` for a dict handed in, `Work.events()` for `dated`;
    `_empty` writes `dated`.
  - `pipeline/authored.py`: `Century.of(..., found)`; `__setattr__` as for `Work`;
    defaults only for the members named above; `overrides_before`, `carried_scopes`,
    `radius_km`; `against` and `local` callers pass their `Overrides`; `resolve`
    writes `overrides` and `found_scopes` once and not `towns`; `union_clients` a
    tuple.
  - Readers outside the step: `benchmarks/history_reference/century.py` reads
    `work.dated` for `work.rows` (line 340); its reads of `court`, `court_record`,
    `holy` and `land` and their `is not None` checks stay, as does the `work.court is
    None` of `tests/test_history_step.py` with faiths off. `tests/test_history_step.py`
    (the causes test) and `tests/test_history_importance.py` read `work.dated` or
    `work.linked` where they read `work.rows`.
  - Documents: the module docstring of `step.py` says the rule; LW-B9a's section links
    here.
- **Gate:**
  - `tests/test_history_step_order.py` on the synthetic world, each case passing with
    the checks below:
    - `AUTHORED`, 100 to 400;
    - `AUTHORED` with a ward of `ALL` on a town of the century of 200, from 230 for 150
      years, 100 to 400;
    - faiths off, 100 to 300; and `LOYAL` off, the century of 100;
    - the century of 300 without kingdoms (`Given(people=0, low=0)` from the plain
      build's 200);
    - the famine of `AUTHORED` alone, the century of 600 without kingdoms from that
      build's 500: `plan.row`, `settle` and `after_dating` run without a resolved
      century.
  - The checks:
    - the step's own (no second write, no read before a write);
    - a test-only `Recording(Work)` and `RecordingPlan(Century)`, patched in with
      `_Clock.__call__`, that note the block of each write and of each key written to
      `rows`, `linked`, `fixed`, `results`, `same_date`, `authored_rows`,
      `authored_causes`, `unified` and the plan's gathering members, and make the
      arrays of every member read-only two levels deep;
    - every write and every key by the block of `WRITERS`, a table in the test file
      (the table above); the ledger's rows read only in `history.fates` or `_empty`;
    - each century's rows, facts, entities and snapshot byte-identical to the same
      build without the recorder; `authored.entries` called once a century.
  - Counterexamples, each patched in for one century of `AUTHORED`:
    - `_others` reads `work.grown`: `AttributeError` in `history.wars`;
    - `_fit_unions` writes `work.power = work.power`: `StepError` naming `power`, in
      the first `history.relations`;
    - `kingdoms.settle` changes the `divided` it is handed: `ValueError` (read-only);
    - `_others` writes `work.authored_rows[...]`: the recorder fails, naming
      `authored_rows`, the key and `history.wars`.
  - `tests/test_history_step.py`, `tests/test_history_authored.py` and the other
    `test_history*.py` files pass; `ruff` and `pyright` are clean; the full suite runs
    once in the batch.
- **Leave out:** a change of the stages' order; declared reads; a graph or a scheduler
  of stages; freezing nested values in a build; the world's schedule cache, which
  changes no value.
