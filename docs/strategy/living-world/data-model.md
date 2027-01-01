# Living world: data model

The shapes history reads and writes: identities, dates, rows, names, snapshots, files. The
code is `src/map_maker/history/`, and the public schemas under
[`schemas/history/`](../../../schemas/README.md) own the field names. What an open package
adds is marked **planned** with its number. The formats may change until the owner says
that a campaign is a real one; from then on its files and those of the build it plays on
stay readable ([ADR-0167](../../adr/0167-a-campaign-freezes-what-was-shown.md)). The
[plan](README.md#words) explains the terms.

## Four layers of data

| Layer | Written by | Changes | Holds |
|---|---|---|---|
| Planet build | `map-maker world planet` | never | relief, climate, rivers, lakes, and beside it its [natural features](#natural-features) |
| Scenario | the owner | by editing | races, faiths, settings, overrides, authored events and entities, names, text |
| History build | `map-maker history build` | never; a new build is a new directory | snapshots per century and the record |
| Campaign | the owner, through commands and by hand | during play | the present, the edits of the forecast, cards, the journal of what was told, what the players' version held |

A build reads the layers above it. A campaign names the build it plays on. Rows in the
campaign win over the scenario's, which win over generated ones with the same
identity.

## Identities

An identity is `kind-key`, lower case, for example `town-7k2m9qx4hd3f`.

- **Generated key:** 12 characters of Crockford's base32 in lower case (digits and
  letters without `i`, `l`, `o`, `u`; 60 bits) of a hash of the kind, the year the thing
  began, the world-fixed cell where it began and a counter. The counter is 0 and rises
  only when two things of one kind begin in one cell in one year.
- **Decided, not built:** a town's key becomes a hash of its mesh node's level-30 cell, with
  no year and no counter; a stronghold's the same with the century it was built. Today two
  towns founded in one century in one level-12 cell stop the build. Every town key changes
  once ([review](../../research/reviews/2026-12-21-outcome-of-the-development-review.md#what-identifies-a-thing)).
- **Authored key:** a name chosen by the owner, for example `town-silverford`. An
  authored key must contain a letter outside base32's alphabet or differ in length, so
  the two cannot collide; the scenario loader checks it.
- **Persons:** hash of the town, the year of birth and the rank; a ruler: of the
  house and the number of the reign; a family: of the town, the people, the line and
  its number ([persons](#persons)).
- **Events:** hash of the kind, the century (its snapshot's year), the place and the
  first participant. Two kinds differ, because one place and participant can have
  several in a century:
  - a **raid** is the way it was sent: hash of the century, the raider and the two
    level-30 cells of the link it crossed between the two kingdoms. How it ended is
    no part of it, so a raid a ward turned back keeps its identity;
  - a **sack** is what its cause did to the town: hash of the kind, the war or raid and
    the town, with no date, order or cell. Only a sack nobody is known to have done has
    the key of the other events.
- **Features:** a hash of the family, the year 0, the level-12 cell of the feature's
  anchor (its most stable point) and a counter ordered by depth in the hierarchy of
  features, then by a hash of the anchor's position. Features come from the planet
  build alone, so no scenario or history changes an identity.
- **Child events:** a campaign, battle or siege of a war (`ids.child_key`): a hash of the
  event kind, the war's identity, the level-12 cell of the child's place and a counter
  that rises only for an earlier child of the same kind and war in the same cell, in the
  order of the war's plan. It holds no date. The plan's draws use these keys today; the
  rows are planned (LW-F1).
- **Tellings** (planned, LW-G2): `telling-<key>`, a hash of the row, the town and the
  source. A telling is an identity kind, not an entity kind.
- **Rows of the scenario** that are not entities have identities too: `calendar-…`,
  `office-…`, `field-…`, `sounds-…`.
- An identity never contains a name, a mesh node number or a position in a file.
- A thing that arises again in the same year and cell after a regeneration has the
  same identity, so names, notes and reveals stay with it.

The world-fixed cell is a cell of the equiangular cubed sphere used by
`pipeline/planet_grid.py`, written `level/face/i/j`, with `2^level` cells along each
face edge. Identities use level 12 (2.3 km at a face's centre on a planet of 6,000 km
radius), finer than the planet mesh.

## Dates

A standard date is a year and, where known, a day of the year
([ADR-0160](../../adr/0160-centuries-decades-refined-time-and-one-standard-calendar.md)).

```json
{"year": 1340, "day": 187, "precision": "day"}
```

- `year` counts from the start of the history; `day` runs from 1 to `days_per_year`.
- `precision` is `century`, `decade`, `year` or `day`.
- A rule writes its rows undated: an event names its century (the snapshot's year)
  and its causes. A step dates the century's rows in causal order
  and copies the dates to the facts the events set and to the `born` of the entities
  they begin: once when the wars and raids are drawn, so that each harm to a town has its
  day, and once at the end, where the rows of the first dating keep their dates. Events
  of a schedule (troubles, disasters) and authored events with a date are dated when
  written.
- An event of the century step has precision `century`. Its year is still a single
  year: drawn inside the hundred years up to its snapshot's year by a hash of the
  event's identity, and no earlier than the years in which its causes end. The
  precision says the year is a placement, not a record. The rule of risings draws the year
  of a client's rising itself, by the same hash with the seed of the wars and within the
  years of an entry that makes it rise, because the strengths of that year decide it; the
  rising is placed anew only when something it follows ends later, and keeps its outcome.
- A pestilence, a drought or a cold spell is dated to the day its schedule starts it on,
  by the same calendar as every other row. How long a spell lasts is in whole years.
- A war (an event whose rule sends an army) and the rows it decides are dated by the
  [war's plan](rules.md#the-plan-of-a-war), at precision `day`: the war starts when its
  first campaign sets out, no earlier than the end of its causes, and ends with its last act
  inside its century; its results are dated at its end, its sacks at their acts. A harm a
  ward turned away (`spared`) has the date it had; a raid sent on to another town ends no
  earlier than its sack there.
- What the state at the century's end decides takes the century's last year, or a later
  end of its war in that year: a conqueror's storm that adds a sack, a court that moves to
  a larger town or with him, a high seat no founding set. A court that moves with a new
  house does so in the year the house began.
- Years a rule draws (a house's, the founding of a planned faith) are clamped into
  their century and kept, giving way only to a later end of a cause. A new kingdom
  and its first house begin on one date.
- No event is dated before the beginning of an entity it names, unless the event
  caused that beginning.
- An event that sets a fact on an entity begun in the century follows its beginning,
  and a fact is never earlier than its object's beginning when the object began in
  the century.
- A fact without an event takes the date of a fact of the same subject and predicate
  that has one (the earliest), else the later birth of its subject or object in the century, else
  the century's last year; it is never earlier than its subject's birth.
- An authored event keeps its date and duration and acts from its start: the rows it
  causes are dated no earlier than its start, also when its years run past them.
- An event ends at its start plus `lasts`; the end is the first day after it.
- No generated row is dated again once the step has dated it. Refinement (LW-F1) adds
  child events inside a war's span.
- A campaign's forecast may give an event after its present a day or another date;
  the build is unchanged (ADR-0173). A fact that names no event and no birth holds, in a
  campaign, after the last day of its century.
- A duration is `{"years": 3}` or `{"days": 12}`; an instant event has none.
- Local calendars are worked out from the standard date for display only and are
  never written into a row.

## Places

```json
{"lon": 58.384, "lat": 24.983, "cell": "12/2/609/3353", "at": "town-7k2m9qx4hd3f"}
```

- `lon`, `lat` in degrees on the planet's sphere; `cell` as above.
- `at` names an entity when the place is that entity's place; then the other fields
  may be left out.
- A feature's extent is a list of cells kept beside the planet build; its
  row's `where` is its anchor.
- An extent is a circle (`km`), a list of cells, or a named region entity. Borders are
  never stored as lines: the land of a kingdom is an array in the snapshot.

## The record

Three kinds of row
([ADR-0158](../../adr/0158-history-is-a-record-of-entities-events-and-facts.md)).
Every row has `origin` (`generated`, `authored`, `derived`, `stored`), `importance`
(0 to 1) and `secrecy` (0 to 1). A generated or derived row writes 0, none of its own:
the [knowledge tables](rules.md#knowledge) give both at a date, and the importance changes with the
date (`Knowledge.importance`, the one function every reader takes it from). An
authored or stored row's own value is the owner's: above 0 it replaces the tables', 0
means not set; the scenario's `knowledge.rows` wins over both. A fact's importance is
not used; its own secrecy applies after the level of its subject and object.

**Entity:** something with an identity. Its row is written once, in the century it
begins. What changes about it later is a fact.

```json
{"id": "town-7k2m9qx4hd3f", "kind": "town", "born": {"year": 412, "precision": "century"},
 "where": {"lon": 58.384, "lat": 24.983, "cell": "12/2/609/3353"},
 "origin": "generated", "importance": 0, "secrecy": 0,
 "attrs": {"site": "river crossing"}, "tags": ["port"]}
```

**Event:** something that happens.

```json
{"id": "event-b81t0c5rwe2k", "kind": "sack",
 "start": {"year": 1340, "precision": "century"}, "lasts": {"days": 3},
 "where": {"at": "town-7k2m9qx4hd3f"},
 "who": [{"id": "kingdom-2c9v5m1x8qpa", "role": "attacker"},
         {"id": "town-7k2m9qx4hd3f", "role": "target"}],
 "caused_by": ["event-4hz0n7d2v9sm"], "part_of": null,
 "effects": [{"lever": "town_damage", "target": "town-7k2m9qx4hd3f", "share": 0.4}],
 "origin": "generated", "importance": 0, "secrecy": 0}
```

- `who` lists participants with roles; `caused_by` lists events; `part_of` names the
  event this one refines.
- `effects` lists what the event did, each through one [lever](#levers).
- `outcome` (optional): what an authored event forces (`winner`, `merge`, `outlasts`);
  planned for battles and sieges: `{"winner": role, "how": word}` (LW-F1).
- An authored event also has `strength` ([scenario](scenario.md#events)). What became
  of it, with its fit, is its fate (below), not part of the row.

**Fact:** a statement that holds for a time. Facts are written as changes, so no
earlier century is rewritten when a fact ends.

```json
{"op": "set", "s": "town-7k2m9qx4hd3f", "p": "belongs_to", "o": "kingdom-2c9v5m1x8qpa",
 "at": {"year": 1300, "precision": "century"}, "by": "event-4hz0n7d2v9sm",
 "origin": "generated", "importance": 0, "secrecy": 0}
{"op": "end", "s": "town-7k2m9qx4hd3f", "p": "capital_of", "o": "kingdom-9r3k6t0w4hbe",
 "at": {"year": 1340, "precision": "century"}, "by": "event-b81t0c5rwe2k",
 "origin": "generated", "importance": 0, "secrecy": 0}
```

- `s` subject, `p` predicate, `o` object (an identity) or `v` (a value).
- A predicate is **single** (a new `set` ends the one before: `belongs_to`,
  `ruled_by`, `creed`, `overlord`) or **many** (`member_of`, `holds`, `stays_in`).
- A **fact of state** (`belongs_to`, `capital_of`, `overlord`, `member_of`,
  `ruled_by`, `creed`, `high_seat_of`, `holds`, `stays_in`) holds of a thing while it
  lasts: it ends with its subject or object, on the date of the event that ended the
  thing and by it. `state` and `named` tell what stays after an end.
- `by` names the event that caused the change.
- Numbers that change every century (people, size) are arrays in the snapshot, not
  facts.

## Kinds

Lists that grow by addition. The package that introduces a kind adds it here and to the
schema. A sub-kind is the entity's attribute `sub_kind`, a string. Where the last column
is empty a build writes the kind today; else it names the planned package. The schemas
already know the planned kinds, except those marked *not in the schema*; a build refuses them
when they are set by hand.

| Entity kind | Examples of sub-kind | Planned |
|---|---|---|
| `race`, `people` | | one people today; several: LW-H2 |
| `kingdom`, `league`, `house` | empire is a kingdom with clients | |
| `town` | city, port, capital (as facts) | set by hand: LW-E4 |
| `stronghold` | divide, landing, open town | |
| `faith` | schism | |
| `deity` | set by hand | generated: LW-J2 |
| `region` | authored area | |
| `site` | ruin, battlefield, tomb, shrine, crater, lair, buried town | LW-I7, LW-F1, LW-E3 |
| `village` | | LW-I5 |
| `feature` | by family, the attribute `family` ([natural features](#natural-features)) | LW-I11 |
| `person`, `family` | ruler, office holder, notable, resident | LW-D1, LW-D3; residents have no rows |
| `order` | guild, knightly order, cult | LW-J1 |
| `item`, `creature`, `field` | | LW-J5, LW-J3, LW-J4 |

| Event kind | From the rule | Planned |
|---|---|---|
| `founded`, `abandoned`, `resettled` | towns and strongholds | |
| `kingdom_began`, `kingdom_ended`, `fell_into_chaos`, `partitioned` | kingdoms | |
| `became_client`, `left_overlord`, `league_formed` | relations | |
| `house_began`, `house_fell`, `court_moved` | houses and courts | |
| `conquest`, `yielded`, `raid`, `raid_turned_back`, `unrest` | wars | |
| `sack` (one for each war or raid that plundered the town, took it as a prize, stormed it or sacked it as a capital; what one war does to a town is one act) | wars | |
| `faith_founded`, `schism`, `court_converted`, `war_of_faith` | faith | |
| `union`, `union_broke`, `absorbed`, `province_rose`, `client_rose` | unions | |
| `pestilence`, `drought`, `cold_spell` | troubles | |
| `spared` (one a century for a town and cause, on the date of the harm turned away; one in all for a town and a lean spell, on the first day a ward held) | wards | |
| `custom` | authored | |
| `flood`, `eruption`, `earthquake`, `sea_wave` | disasters | LW-E3 |
| `campaign`, `battle`, `siege`, `reign` | refinement | LW-F1 |
| `died_out` | races | LW-H2 |
| `coalition_formed`, `coalition_ended` (*not in the schema*) | races | LW-H2 |

Four kinds end their first participant (`ENDS` in `domain/record.py`): `kingdom_ended`,
`house_fell`, `abandoned`, `died_out`.

| Predicate | Single | Meaning | Planned |
|---|---|---|---|
| `belongs_to` | yes | town or stronghold to kingdom | |
| `capital_of` | no | town to kingdom | |
| `overlord` | yes | kingdom to its overlord | |
| `member_of` | no | kingdom to league, person to family or order | persons: track D, LW-J1 |
| `ruled_by` | yes | kingdom to house | |
| `creed` | yes | kingdom to faith | |
| `high_seat_of` | no | town to faith | |
| `state` | yes | value: a town `standing` or `deserted`, a stronghold `standing` or `ruin`; each change is a set | |
| `named` | no | a renaming inside history ([names](#names)) | read today; no rule writes it |
| `holds` | no | person to an office in a town, or to a kingdom for its throne | LW-D1, LW-D3 |
| `stays_in` | no | person to town | LW-D3 |
| `source` (*not in the schema*) | no | value `{kind, level, subjects}`: a source of knowledge at a town | LW-G2 |
| `named_by` (*not in the schema*) | yes | feature to the people that named it when it was first settled; never ended | LW-I11 |
| `called_by` (*not in the schema*) | no | feature to another people that has its own name for it; never ended | LW-I11 |

**Who holds what** is written by `pipeline/state_facts.py` as changes from the snapshot
before to the one after; replaying the facts gives every snapshot.

| Predicate | Set | Ended |
|---|---|---|
| `belongs_to` | when the kingdom of its place is another, or it is new | when its place falls to nobody, or it is abandoned |
| `capital_of` | when a kingdom's court town is not the one it had | when the court leaves it, or the kingdom ends |
| `ruled_by` | at every `house_began` | when the kingdom ends |
| `state` | at `founded`, `resettled` | by a set of `deserted` or `ruin` at `abandoned` |

- `by` is the event that explains the change: the founding, the move of the court, the war
  or rising that took the old kingdom or its land, else the old kingdom's end, else the
  new kingdom's beginning, else none.
- When a thing ends, every open fact of state that names it ends on that date and by that
  event.
- **Accepted:** two changes that one century made apart can overlap in the record (a town
  the capital of one kingdom until 396 and of another from 390). Each century's end is
  right; a campaign lets [the later change win](rules.md#the-day-of-a-campaign).

## Levers

What an event may change
([ADR-0162](../../adr/0162-events-act-through-shared-levers.md)). Each effect is one
row in `effects` with `lever`, a target (an entity or a place with an extent) and the
lever's numbers. A **custom event** of the scenario may use those marked in the last
column; the others are refused by name, with the reason (`REFUSED` in
`pipeline/levers.py`).

| Lever | Numbers | Acts on | By hand |
|---|---|---|---|
| `people` | share killed or moved, to where; a pestilence names each town it reached with the share it killed there | people per place, in the decade | yes, to kill; moving people is refused |
| `harvest` | factor, years | what the land can carry | yes, a factor up to 1 |
| `town_damage` | share, lasting | a town's size: lasting, half at once and the rest later (plunder); or a blow regained within the town's lag (a capital's sack, a disaster). Of a town's sacks and unrest in a century, by date, then identity, the first takes the share drawn for the town and century, each later one half of what the one before took; a sack of the capital alone takes none. The town's trade follows the sum of `-log(1 - share)` | no (LW-E3) |
| `site` | found, destroy, abandon | an entity's `state` | no (LW-E4) |
| `route` | closed, years | travel cost of links | no; no rule reads it |
| `rule` | land or kingdom, to whom | the kingdom of places | no; set a `union` |
| `relation` | hostile (set by hand: a war, never in one bloc), allied, neutral, client, free (no overlord) | two kingdoms, for a period | yes |
| `belief` | faith, share | belief per place | yes |
| `shares` | people, share | peoples per place | no (LW-H2) |
| `strength` | factor, years | what a kingdom counts for | yes |
| `protect` | list of harms | a ward on a town named by identity: the rules that harm a town leave it alone | yes |
| `size_band` | least, most | the size of a town named by identity, scaled into the band | yes |
| `knowledge` | secrecy (0 to 1) | the target row's secrecy from the event's date on | no; the formula reads it, no rule writes it |

## Names

Names are looked up, never stored in text
([ADR-0165](../../adr/0165-names-are-looked-up-by-identity.md)).

```json
{"id": "town-7k2m9qx4hd3f", "name": "Silverford", "by": "people-lowlanders",
 "from": null, "until": null, "origin": "authored"}
```

- With no row, the name is `generate(identity, sound set of the naming people, kind)`:
  drawn by hash under the stage `history.names`. The kind, or a finer key such as a
  feature's sub-kind, picks the ending (`"{name}ford"`, `"House {name}"`).
- Two things of one kind named by one people share no generated name within 1,500 km:
  the later one (by the year it began, then identity) draws again, so a later thing
  never renames an earlier one.
- A person's name is its given name and the name of its family.
- `by` says whose name it is; an entity may have one row per people. `null` is every
  people's name.
- `from` and `until` are set only for a renaming inside history: years [from, until).
- A name made from other names is a pattern, for example `"House of {town-...}"`.
  Names never refer to each other in a circle.
- Lookup for a reader's people in a year: the owner's row by that people, the owner's
  row for every people, then the name of the people whose name is shown (the reader's
  when it has its own name inside history, else the namer's): the owner's row by it,
  its row inside history, a row inside history for every people, the formula.

## Text and links

- Notes are built from templates per kind of event and entity, per predicate of a fact
  and per lever of an effect (`history/domain/text.py`). Stored text holds tokens:
  `{id}` gives the name with a link, `{id:plain}` the name alone, and `{date:NAME}` a
  date of the row in words: `start` and `end` of an event, `born` and `ended` of an
  entity, `at` of a fact. A template's slots are roles and named values; of the first
  tier of templates whose slots a row fills, one is chosen by a hash of the row's
  identity, so pages of one kind do not read alike.
- A date is shown as the year and day with its precision in words: `on day 187 of
  1340`, `in 1340`, `in the 1340s, about 1343`, `in the 14th century, about 1340`.
  On a page about a thing every date is followed in brackets by the date in the local
  calendar of the thing: its kingdom's (itself, the kingdom it belongs to, the
  kingdom a house rules or whose throne a person holds, the kingdom of the town a
  person stays in), else its people's (the people that named it), else none. An event
  uses the calendar of its first participant, else of the thing at its place, else of
  the town it is told by. Text and boxes: `on day 187 of 1340 (Seventh, 47 Long Days
  929 AR, Midsummer)`; lists: `1340, day 187 (47 Long Days 929 AR, Midsummer)`; a
  date without a day shows its local years only: `in 1340 (928/929 AR)`. Front matter,
  indexes, rows, snapshots and the search index keep standard dates.
- Text written by the owner is a row in the scenario, `{"id": ..., "text": ...}`, and
  uses the same tokens. It replaces the generated text of that row wherever it is
  shown. A token that names nothing in the record or the scenario stops the pages.
- `map-maker history pages BUILD` writes the game master's pages under `pages/` in the
  build: one per entity and event at `pages/<kind>/<key>.md` with front matter
  (identity, kind, name or title, dates, century), an index per kind of entity
  (`_kind/<kind>.md`), per kind of event (`_event/<kind>.md`) and per century
  (`_century/<year>.md`), and `index.md`. A link is a relative path to another page.
  Pages are derived and written in place, a file only when its text changed;
  `--only` and `--near` write a part, each page as in a whole run but with links only to
  the pages there are. A folder of pages is known by its file `.history-pages`: a run into
  any other folder that holds files is refused. The file names the build the pages are of,
  or the state of a campaign; a part of another state removes the pages there first.
- Lists on a page are bounded: a row of a box names the 20 greatest things, a
  timeline the 50 most important events, an event's page 50 effects, and whatever is
  cut is on a list page under `_list/`. The cut goes by the importance of the
  knowledge formula at the page's date; in the player export by what the export
  holds (a row's level, then a town's size band on its map).
- An entity's page holds an opening sentence and a sentence per fact that holds at the
  page's date (the build's last year), a box of those facts, and a timeline of the
  events it takes part in at or above an importance, each with what it changed about
  the entity. An event's page holds its sentence, participants, causes, effects and
  the facts it changed in words, what it led to and its parts. A place that names no
  entity is told by the nearest town within 100 km.

## Knowledge

Worked out, not stored
([ADR-0166](../../adr/0166-knowledge-is-derived-and-the-player-version-is-a-separate-export.md));
the formula is in the [rules](rules.md#knowledge).

- Input: a row's importance and secrecy; the observer's place, people, faith, kingdom and
  date; a source (`common` today; taverns, libraries, courts and temples are planned,
  LW-G2).
- Output: `unknown`, `rumour`, `known` or `detailed`. Planned for a rumour: the telling,
  fixed by the row, the town and the source (LW-G2).
- The scenario's `knowledge.rows` sets the importance and secrecy of any row, for every
  date.
- What the party was told, saw or was given in an export stays in its version as an
  account: a text with its day, beside what the formula gives ([campaign](#campaign)).

## Persons

By formula ([ADR-0164](../../adr/0164-persons-are-functions-of-place-and-time.md),
[rules](rules.md#residents)).

- `person(town, birth year, rank)` gives identity, people, sex, family, trade,
  lifespan and traits. The list of a town at a date is every person alive and still
  in the town whose position is under the births a year that keep the town's size.
- A fact may name a person who has no entity row: the person is worked out from the
  identity.
- Six offices (reeve, priest, warden, judge, captain, steward) are filled for the cards of
  local events (`OFFICES` in `domain/cards.py`): one resident of a town, the same in every
  card. They are in no row.
- **Planned:** a ruler is a person whose `holds` fact names the throne of a kingdom, and
  reigns follow each other inside a house (LW-D1); an office holder has a `holds` fact, a
  notable a `stays_in` fact with a reason (LW-D3); a person becomes a stored row, with
  `origin: "stored"`, when edited or when shown, and then wins over the formula (LW-D3,
  LW-G3).

## Snapshots

The state at the end of a century
([ADR-0161](../../adr/0161-one-loop-per-century-over-snapshots.md)): everything the
next step reads. Arrays, in `state.npz` and
`roads.npz`.

A snapshot is a year and tables by name. A table has named columns that share their first
axis; a column is boolean, an integer or a float of a stated width. A rule declares its
columns beside the rule (`Column(...)`). **Carried** is what the next century reads; the
rest is for pages, maps and persons. A value a later century uses and the snapshot lacks is
a defect.

| Table | One row per | Carried | Not carried |
|---|---|---|---|
| `place` | mesh node | `people`, `people_peak`, `divided` (land disposed to division by its river towns, before overrides), `kingdom`, `ever_ruled`, `belief` | `people_low` (the fewest of the century) |
| `kingdom` | kingdom | `heart`, `identity`, `power`, `lord`, `crown`, `code` (kingdom × kingdom), `creed`, `house`, `house_heart`, `house_since`, `house_falls`, `house_number`, `capital`, `held`, `league` | `empire`, `moved_in` |
| `league` | league | `first`, `key` | |
| `town` | town | `node`, `founded`, `size`, `peak`, `trade`, `court`, `served`, `standing`, `fortune`, `scar`, `scar_due`, `got` (trade at orders 2 to 4) | `identity`, `level`, `seat`, `kingdom`, `flags`, `plundered`, `why`, `fort`, `gate`, `held` |
| `deserted` | deserted site | `node`, `founded`, `peak`, in the order they were left | |
| `stronghold` | stronghold | `node`, `kind`, `hours`, `built`, `used` | |
| `faith` | faith of the scenario | `holy`, `parent` | |
| `faith_seat`, `faith_high` | seat, high seat | `node`, `faith`, `since` | |
| `union` | union | `place`, `since`, `kingdom`; unions set by hand are rows too | |
| `union_land` | kingdom brought into a union | `union`, `kingdom`, `absorbed` (the century; 0 for the union's own) | |
| `authored_scope` | override whose scope is a kingdom a selector found | `override`, `kingdom` | |
| `road` | freight link of class 2 and more | | `a`, `b`, `hours`, `class`, `kind`, `first` (its first row of `road_node`) |
| `road_node` | mesh node of a road | | `node` |

- Identities are stored as key numbers (the 60 bits of a generated key), so a thing with an
  authored identity has no place in these tables yet (LW-E4 must settle that for towns).
- `belief` and `creed` hold 0 for the old ways, else the number of the faith plus one.
- Not stored, because each century works them out again: the bond of a client, the
  potentials, the hours of rule with the frontiers of faith, the lineage, the town of a
  court before it is chosen, the schedule of troubles and the ground.
- Planned with several peoples (LW-H2): the land share per people, the first split, the
  potentials of the difference, the ruling people, the record of takings by force, the
  aggressor and coalition flags, and a town's people by people.

A step reads its state as the snapshot stores it: every century starts from the stored
values in the stored types, also in a run that never stops. Only then does a build
continued from a century equal one that ran through.

## The build on disk

```text
<name>.history/
  manifest.json            written last
  scenario.resolved.json   the scenario with every default filled in
  centuries/
    0100/
      state.npz  roads.npz
      entities.jsonl  events.jsonl  facts.jsonl
      fates.jsonl          the fate of every entry whose years touch the century
    0200/ ...
  imposed.jsonl            planned (LW-G3, step 2): rows a campaign imposed on a continued build
  index.sqlite             search index; a cache, not hashed
  knowledge.npz            weights of the knowledge formula; a cache, not hashed
  pages/                   Markdown; derived
```

The manifest holds: the schema and version; the planet build's hash; the scenario's hash;
the master seed; per century the algorithm identifiers and the hash of every file; the
parent build and the last year taken from it, for a continued build; the runtime. A century
records the algorithms of the stages that ran in it, so a scenario without faiths or wards
names none for them. A directory without a manifest is not a build.

A list page under `_list/` is named `<kind>/<key>-<predicate>.md`, `<kind>/<key>-timeline.md`
or `event/<key>-effects.md`.

`fates.jsonl` holds one row per entry of the scenario (event, ward, override) that acts in
the century: whose years touch it, or an event a `strength` effect's own years bring into
it. Rows are sorted by document and pointer, the file empty when no entry acts
([ADR-0172](../../adr/0172-entries-have-an-order-and-report-their-fate.md);
`schemas/history/fates-v1.schema.json`):

```json
{"entry": {"in": "scenario", "at": "/events/3", "id": "event-the-long-war", "kind": "custom"},
 "rank": "scenario", "from": null, "century": 900, "share": 0.51,
 "fate": "in_part", "fit": {"score": 0.5, "text": "..."},
 "notes": [{"code": "caused_late", "part": null, "text": "...", "by": null,
            "where": "event-g104rprpjz48", "when": {"year": 862, "day": 120, "precision": "day"}}]}
```

- `entry`: the document (`scenario`, the build's resolved scenario; later `campaign`), a
  JSON pointer into it (`/events/3`, `/overrides/0`, `/events/2/lead_up/overrides/1`),
  its identity (an event's own; an override's, `override-<key>`, made from what it sets,
  where and when, so a continued build finds the rows of a moved entry) and its kind (an
  event's kind, or `override`).
- `rank`: `campaign`, `scenario`, `situation`, `tone`, `goal` or `card`; `scenario`
  until the other ranks are built. `from`: the situation or tone that expanded into it.
- `share`: the part of the century its years cover (an instant: 0); `fate`: `honoured`,
  `in_part`, `overridden` or `not_reached`; `fit`: an event's fit that century (null for
  an override).
- `notes`: a code, the part (an effect's index, an override's setting, or null), words,
  `by` (the entry that won or decided, with its rank), `where` (an identity or a
  position) and `when`. `whole_century` (overrides only), `not_held`, `missed`, `narrower_scope`,
  `later_entry`, `against_setting`, `gave_way` and `caused_late` (a row it caused starts
  after its years) make a part `in_part`; `outcome_set` and `harm_without_rule` leave it
  `honoured`; `found_nothing` makes it `not_reached`; `to_settle` is reserved for a campaign.
- An entry's fate in a build folds its centuries: `overridden` or `not_reached` if so in
  every century, `honoured` if every century is honoured or not reached, else `in_part`;
  its fit is the mean of its centuries' fits weighted by `share`.

On the reference world a century takes about 2 MB at first and 43 MB by the year 3000,
and a history of 3,000 years 0.65 GB, half of it snapshots. A continued build
(`continue_from` in `application/build.py`) copies its parent's centuries; the command for
it is planned (LW-F3).

## Campaign

```text
<name>.campaign/
  campaign.json     the build, the first and the present date, the homes, the party and its
                    place, where it has been, the secret of the opaque keys, a shared
                    folder of cards
  forecast.jsonl    the dates the campaign holds in place of the build's: events shifted or
                    cancelled, and the days of those that have passed
  now.md, pages/, index.sqlite    caches of the build, the first day, the present and the
                    forecast, for the game master, in no hash; now.md also of the party's
                    place, the cards and cards.jsonl
  player-secrets/   what the keys of an export stand for, and the hashes it was made from;
                    the player version names no campaign
  cards/            the owner's cards of local events, written by hand
  cards.jsonl       local events pinned, dismissed or played: {card, state, at} and, of an
                    offer in a town, {town, ends, about, who, words}, {end, note} once it
                    was played
  journal.toml      what the party was told and did, by day, written by hand
  shown.jsonl       the accounts of entries and stays: {account, here, id, name, text}
  last.player/      the last version given to the players, without its search index
  tiles/            planned (LW-G5): map data of the areas shown, on world-fixed cells
```

- `campaign.json`, `forecast.jsonl`, `cards.jsonl` and `shown.jsonl` are the campaign and are
  replaced together ([schema](../../../schemas/history/campaign-v1.schema.json)); `journal.toml`
  is the owner's ([schema](../../../schemas/history/journal-v1.schema.json)) and no command
  writes it.
- **An account** is keyed by what was written: the day, the name and the level of an entry;
  the town and the days of a stay; the day and the id of a card. It is made once, from the
  world of its day, by the next command that reads the journal. `here` is where the party
  was when the name was looked up: the account is made again when that is corrected, and
  dropped when its entry or stay is gone.
- **`last.player/`** is replaced whole, and read only where its files are those its
  manifest names. What it told and the formula now gives lower or not at all becomes an
  account of the source `version`, with the date of that version.
- Entries that act on the world come with the rebuild of a world in play (LW-G3, step 2).

## The player version

```text
<name>.player/
  manifest.json        written last
  calendars.json       the standard year and the local calendars of exported peoples and kingdoms
  centuries/<year>/    entities.jsonl  events.jsonl  facts.jsonl, filed by the date shown
  names.jsonl          the names of exported rows the observer knows
  accounts.jsonl       of a campaign: what the party was told and saw, and what earlier versions told
  present/state.npz    the political map at the date, cut to the known land
  map/known.npz        the known land, by cell and by area; terrain reads it without history
  pages/               player pages
  index.sqlite         search index; a cache, not in the manifest
```

- Every identity is an opaque key: an HMAC of the true one under a secret that stays with
  the build or the campaign, never inside
  ([schema](../../../schemas/history/player-v1.schema.json)).
- **Filter first, derive after.** Everything shown is worked out from the exported rows
  alone, so a row the party does not get changes nothing, not even a count or an order
  (`tests/test_history_player_twin.py` holds pairs of builds to that). One exception on
  purpose: a known thing keeps its formula name, also when a hidden older thing is why it
  has that name.
- The manifest holds no hash of the build or its settings; those stay in `player-secrets/`.
- No snapshots, and no roads, faiths, empires, leagues, relations, wars or raids for the
  map.

| Of a row | rumour | known | detailed |
|---|---|---|---|
| kind, name by the observer's people | yes | yes | yes, with every people's name and renames |
| `sub_kind`, tags | no | yes | yes |
| place | the centre of its level-8 cell, about 37 km | exact only in the cell of a placed thing the party knows, else as a rumour | the same |
| dates | the century | the decade; past 100 years the century | as written |
| participants | the greatest exported one | every exported one, with roles | the same |
| causes, `part_of`, an event's length | no | no | the exported ones; yes |
| effects | no | levers and targets, no numbers | in full |
| facts of an entity | none | those that hold | all up to the date |
| the owner's text | no | if marked for players | if marked for players |

An event still under way shows no end. A fact is exported only when its subject and its
object are. Other attributes are for the game master.

## Natural features

`<build>.features/` beside the planet build, made by `map-maker world features` from the
planet build alone ([guide](../../world-planet.md#natural-features)): `features.npz` and a
manifest. The limits are constants of `terrain/domain/features.py`, versioned by
`planet-features-v1`; no scenario setting changes them. A feature becomes a row of the
record with names and labels in LW-I11; rivers wait for
[river identity](work/i-map-content.md#lw-i6-rivers-as-features).

| Family | Found as | Anchor, which fixes the identity |
|---|---|---|
| `sea` | water whose neck is at most half as wide as itself, from 20,000 km²; an ocean has its centre 1,000 km from land | the point farthest from land |
| `bay`, `strait` | thin parts of the sea that touch one thick part, or two; the neck of every kept sea | the head; the neck |
| `island`, `archipelago` | components of land, a continent from 5 million km²; three or more that lie closer to each other than to other land | the least position hash well inside |
| `peninsula`, `isthmus` | thin parts of the land that touch one thick part, or two | the tip; the neck |
| `range` | mountain ground round a summit of 500 m prominence and 5,000 km²; a system 1,500 m and 100,000 km² | the summit |
| `peak`, `pass` | summits of 300 m prominence and volcanoes; the lowest saddle between two valleys | the summit; the saddle |
| `landform` | hills, plateaus, plains and basins from relief and height, from 50,000 km²; they tile the land | the least position hash well inside |
| `forest`, `desert`, `ice` | regions of the cover, from 10,000 km² | the same |
| `lake` | the build's lakes, salt when closed | the same |

- A feature also has a parent (the smallest feature of certain families that holds its
  anchor), a label point, a spine, a size and its extent as ranges of cells.
- **Stability,** measured: 1 m of height noise keeps every identity; two relief versions
  of one planet kept 99 % (lakes 82 %). `match_features` pairs the areas of two builds.
- **Label rule for LW-I11:** a feature four times as long as wide is named along its spine, other
  areas at the label point. A label shows where the spine, twice the depth, or √size of a
  point spans 60 pixels.
- **Accepted:** embayments wider than 800 km stay part of their ocean; ranges and peaks
  differ between meshes, because each mesh erodes its own relief.

## Search

`index.sqlite` lies in the build folder and is built from the JSON Lines files, read one
century at a time, and the resolved scenario. It is a cache: the manifest does not name it;
its `meta` table records the build's hash, the planet's radius and the year of its names,
and `map-maker history find` writes it again when it is missing or was made from another
build. A campaign folder has an index of its own, up to the campaign's present.

| Table | Columns |
|---|---|
| `entity` | id, kind, born, ended (each a year, day and precision), lon, lat (a thing placed at another takes its position), at, secrecy, century |
| `event` | id, kind, start, end (the first day after it), last (the last year it lasts into), lon, lat, at, secrecy, century |
| `link` | from id, role, to id: participants by role, `caused_by`, `part_of`, `at`, the targets of effects by lever and identities among their numbers, identities among attributes; a fact's subject to its object by predicate, and the event that changed it to both |
| `fact` | s, the kind of s, p, o or v, since, until (empty while it holds), set by, ended by: one row per span in which it held |
| `text` | id, name (the game master's at the build's last year; an event's title), body (the kinds' words, the names it names, its place, other name rows, the owner's text), with a full-text index |

It answers: by words (each the start of a word in a name or body); by kind; by time (rows
that last into a span of years); near a place (great-circle distance on the planet's
radius); everything linked to an identity, either way; what held at any time in a year.

## How the model grows

- A new kind, predicate or lever is added to the tables above and to the schema; no
  existing row changes.
- A new layer (heraldry, items, festivals) writes rows that point at existing
  identities. It can be added to a finished build.
- A change to an existing field is a format change: free until the owner calls a campaign
  real, additive only after that.
