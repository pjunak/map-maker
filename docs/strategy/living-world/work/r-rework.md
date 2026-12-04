# Track R: rework

Debts in what is built, and what the decisions on the game master's tools
([ADR-0172](../../../adr/0172-entries-have-an-order-and-report-their-fate.md) to
[ADR-0175](../../../adr/0175-tools-that-shape-a-history-write-the-scenario.md)) ask of
it. **Rework comes first:** while a package of this track is not done, no package of
another track is started. LW-R8 to LW-R11 come from an
[outside view](../../../research/2026-12-03-outside-view-on-the-living-world.md) of 2026-12-03.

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

- **Status:** design first. **After:** LW-R6. Reworks LW-B5 and LW-E2.
- **Read:** [LW-R6](#lw-r6-entries-that-start-inside-a-century), its rows on `protect`
  and "Where exactness ends"; the [outside view](../../../research/2026-12-03-outside-view-on-the-living-world.md#entries-inside-a-century); the
  rules of sack, plunder, raid and conquest in `history/pipeline/`.
- **Why:** against raids, sacks, conquest and unrest a ward acts on whole centuries,
  and against a lean spell by the spell's start. A town protected in some years of a
  century is then protected in all of it, or a sack is moved out of the ward's years.
  A game master who protects a city asks for neither.
- **Settle:**
  - a rule proposes a sack with a stable identity and a date drawn without looking at
    wards. On that date it reads the town, its ruler and the wards that hold, and only
    then writes plunder and losses, or the turning away. Sacks and their plunder
    first, then raids and conquest; whether unrest, which has no date, stays on whole
    centuries;
  - a ward against a drought or a cold spell acts on the days it covers: a spell under
    way stops harming on the ward's first day and harms again after its last;
  - `outlived` goes: a state that lies inside one century is written with its
    interval, and the snapshot stays the century's last day;
  - "through a day" ends before the next day begins, everywhere;
  - whether a dated battle takes the strength in force on its day in place of the
    century's share;
  - a ward matches a trouble by its exact start; LW-R6 reads the year its row
    carries;
  - which cases stay on whole centuries, with their notes, and which `ALGORITHM`
    constants change.
- **Gate, at least:**
  - a toy century of days 0 to 99 with the snapshot on day 99 and a ward of the one
    day 99: it turns one sack away, once, also when the century is stepped again from
    the snapshot before;
  - a blessing of 1240 does not change the battle of 1239;
  - a sack drawn outside a ward's years keeps its date with and without the ward, and
    one drawn inside them is turned away, not moved: the same build without the ward
    shows it;
  - LW-R6's gates still hold.
- **Leave out:** a step by years; a network of dated dependencies over the century; a
  geometric mean of strengths.

It ends by completing this section and setting the status to `ready`.

## LW-R9: The player export against a twin world

- **After:** LW-G1, LW-R7. Reworks LW-G1.
- **Read:** `history/pipeline/player.py`, `tests/test_history_player_export.py`; the
  [outside view](../../../research/2026-12-03-outside-view-on-the-living-world.md#knowledge-and-the-player-version).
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

- **Status:** design first. **After:** LW-B0, LW-B9c. Reworks LW-B0.
- **Read:** `benchmarks/history_reference/figures.py`; the
  [outside view](../../../research/2026-12-03-outside-view-on-the-living-world.md#judging-plausibility).
- **Why:** three references leave a value two degrees of freedom, so for any one
  figure 9.55 % of sound histories lie beyond three errors and 18.4 % beyond two. A
  gate over many figures fails by chance, and it cannot tell a change from the spread
  of seeds.
- **Settle:**
  - the figures as a report that fails nothing: the old and the new source built on
    the same seeds, and the difference per figure;
  - what stays a failure: exact promises (wards, fates, identities, a repeated build);
  - two more measures: the years between sacks of one town, and the share of dated
    rows by `year mod 100`;
  - whether all thirty century ends are read in place of the last eleven (`WINDOW`);
  - what a package that changes a rule then has to show, and the words of "Done means"
    and of the packages' gates that name the figures.
- **Gate:** a source compared with itself differs by nothing; the report of the three
  reference histories is reproduced.
- **Leave out:** Earth's distributions as gates.

It ends by completing this section and setting the status to `ready`.

## LW-R11: Each value of a century is set once

- **Status:** ready. **After:** LW-B9a. Reworks LW-B9a.
- **Read:** `history/pipeline/step.py` (`century`, `_kingdoms`, `_middle`, `_end`,
  `_empty`, `_fates`, `_others`, `causes`, `_Edits`, `_state_facts`, `Work`, `_Clock`);
  in `authored.py` `Century` (`of`, `resolve`, `against`, `province_steer`,
  `claim_relations`, `client_steer`, `kingdom_local`, `row`, `settle`, `bounds`,
  `Claims`); `tests/test_history_step.py`, `tests/test_history_authored.py`
  (`AUTHORED`), `tests/test_history_wards.py` (`ALL`);
  `benchmarks/history_reference/century.py`; the
  [outside view](../../../research/2026-12-03-outside-view-on-the-living-world.md#architecture).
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
  Two kinds of member keep a default:
  - the gathering members (`claims`, `fits`, `resolved`, `applied`, `beliefs`,
    `acted`, `union_realms`, `province_risers`, `provinces`, `clients`,
    `realms_given`): empty containers that blocks add keys to, each key by one block
    (the table below);
  - `kingdoms`, `None` until `resolve` writes it once: on the path without kingdoms it
    is never written, and `row` and `bounds` read `None` there.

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
