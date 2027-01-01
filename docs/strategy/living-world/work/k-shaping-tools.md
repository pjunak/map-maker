# Track K: shaping tools

Tools for the game master to make a history to their liking: to see what is there and
what an edit did, and to say what is wanted
([ADR-0175](../../../adr/0175-tools-that-shape-a-history-write-the-scenario.md),
[ADR-0172](../../../adr/0172-entries-have-an-order-and-report-their-fate.md)).
Tools that see read builds only. Tools that say what is wanted write entries of the
scenario. Tools for a game in play are in [track G](g-knowledge-and-play.md). Persons
are [track D](d-persons.md), and a house that must last or end is LW-K5 below. What
makes a culture is a people of [track H](h-races.md) with its names, its calendar
(LW-C4) and its festivals (LW-C6). [Board](README.md#board)

## LW-K1: Finder

- **Status:** step 1, the module of tests on a town, is built (commit 1 of
  [LW-G6](g-knowledge-and-play.md#lw-g6-local-events)). The rest is design first. **After:**
  LW-C3; step 1 only LW-G0.
- **Read:** [data model, search](../data-model.md#search) and [levers](../data-model.md#levers);
  LW-C3; [scenario, selectors](../scenario.md#selectors); `application/reading.py`,
  `pipeline/graphs.py`.

The game master has an idea and looks for where it fits: "a middling river town that was
never sacked, on the border of two faiths". Search finds rows by words, kind, time, place and
link; this finds places by what they are.

### The tests

One module, `pipeline/places.py`, answers tests on **every standing town at one day at
once**. `Places` holds the arrays; `ask(places, tests, since)` gives which towns pass and,
for each, what the tests found (`{over}`, `{ruin}`, …). `since` is the day, one for each
town, from which spans of years are counted. A test is one function and one row of the table
`TESTS`: its name, the form of its argument, what it binds. Cards, and later `find`, know
tests by that table only.

A range is `[from, to)`, or `[from]` without an upper end. Distances are great circles in
km. `next`, `border` and `enemy` look at ever more of the nearest towns, up to 60 km; the
others at any distance. The 32 nearest towns alone would not do: they lie within 55 km of a
middling town and much closer in crowded land.

| Test | Argument | Holds where | Binds |
|---|---|---|---|
| **The town** | | | |
| `size` | people | its people by the snapshot before the campaign began, as on `now.md`; a town founded since as [LW-G0](g-knowledge-and-play.md#lw-g0-campaign-date-and-forecast) has it on the map: by the first snapshot up to the present, else as great as the middle one | |
| `age` | years | since it was founded | |
| `capital`, `stronghold`, `held` | true or false | it is a capital; fortified; in a kingdom | |
| `old_capital` | true | it was one and is no longer | `old_kingdom` |
| `roads` | number | links of the road net that meet there | |
| `next` | km | another town within that | |
| `ruin` | km | a deserted town within that | `ruin` |
| **Its kingdom** | | | |
| `taken` | years | it passed from one kingdom to another so long ago; not where it was founded or settled again | `former` |
| `client` | true or false | its kingdom has an overlord | `overlord` |
| `house`, `creed` | years | the present house rules, the court keeps its faith, for so long; there was another before | `old_house`; `old_faith` |
| `border` | km | a town of another kingdom within that | `over`, `neighbour` |
| `enemy` | km | the same, and the two kingdoms, or their overlords, are hostile | the same |
| **Its faith** | | | |
| `faith` | `court` `other` `old` `book` | its people keep the court's faith; another; the old ways; any faith with a founder | `court_faith` |
| `faith_border` | km | a town of another faith within that | `over_faith`, `other_faith` |
| `faith_grows` | factor | that other faith holds so many times the towns within 300 km it held a century ago | |
| `faith_share` | share | so much of the kingdom's people keep the court's faith | |
| **What happened** | | | |
| `event` | `{kinds, km, years}` | an event of these kinds so near and so long ago; the nearest | `event` |
| `under` | kinds | it lies in the circle of a drought or cold spell that goes on | `under` |
| **The land** | | | |
| `river`, `coast`, `lake`, `relief`, `volcano` | m³/s, km, true, m, km | river at the town; distance to the sea; a lake beside it; height between the lowest and the highest cell beside it; distance to an active volcano | |
| `warm`, `cold`, `rain`, `wet`, `rains` | °C, °C, mm, ratio, ratio | warmest and coldest season; rain of a year; rain over what could evaporate; rain of the wetter half year over the drier | |

A test on one more thing is a function of about five lines and a row here. Add one when a
card or a question needs it, not before.

**What answers them** and what it takes on the rehearsal build (3.2 million nodes):

| Source | Answers | Time, memory |
|---|---|---|
| the rows of all centuries, which `reading.read` holds already | `age`, `taken`, `old_capital`, `client`, `house`, `creed`, `event`, `under`, `ruin`, holders and capitals | none beyond a campaign's 16 s, 1.2 GiB |
| the snapshot before the campaign, for `faith_grows` the one before it | `size`, `stronghold`, `roads`, faiths, how kingdoms stand | under 1 s |
| the planet build, its fields at the towns' cells and the cells beside them | the land | 1.7 s, 1.1 GiB at its peak, freed before the tests |
| the state of all towns on a day, from the rows | | 0.6 s |
| the tests | those of 66 cards on 99,807 towns; more than half of it is `border` | 1.3 s |

So a snapshot test and a record test cost the same here, and neither the index nor a new
file in the build is needed. Two things to know when building it:

- a snapshot's `belief` is 0 for the old ways and otherwise the number of the faith plus
  one. Read as the number itself it gives a plausible and wrong map;
- `reading.read` leaves out the events of the centuries before the campaign's that do not
  last. `event` counts up to a hundred years back, so it needs those of the century before
  the present's as well.

**Joined:** a table of tests holds where all hold. `any = [{…}, {…}]`: where one of the
tables does; it binds what every one of them binds, from the first that holds. `not = {…}`:
where the table does not; it binds nothing. Any may lie inside another.

### Step 2: the finder

Still to be settled, on that module:

- the command: tests on the command line in the words of the table (`--where
  'size=1000..5000' --where river=50.. --not event=sack`), a saved question as a TOML table;
- tests over the whole history and not at a day: never sacked, how many kingdoms held it;
- tests on a kingdom, a faith and an event: how long it lasted, how large it grew;
- which of these the index answers, and the time of a question on the whole history;
- the output: names, places and the facts that matched, nearest first when a place is given.

## LW-K2: What changed

- **Status:** done. On the synthetic world a ward changes 19 event rows, on the reference
  world, built to 1000, 14: no entity and no fact in either. LW-E2 had counted 15, because
  a cold spell over a century's turn had two `spared` rows until LW-R8 gave it one. The
  comparison of the two reference builds takes 19 seconds and 0.67 GiB, the writing of
  their search indexes included.
- **After:** LW-B9c.
- **Read:** [data model](../data-model.md) (the record, the build on disk);
  `history/adapters/build_files.py`; the gate of [LW-E2](e-authored-history.md#lw-e2-wards).
- **Build:** `map-maker history diff A B [--near LON,LAT,KM | --near ID,KM]
  [--from YEAR] [--until YEAR] [--output FILE]`, with its use case in
  `history/application/` and its section of the guide.
  - A century whose files have the same hashes in both manifests is the same and is
    not read.
  - In the others, entities and events are matched by identity; a fact, which has
    none, by its subject, predicate and object or value. A row is `added`, `removed`
    or `changed`, with the fields that differ; another date or setting event of a fact
    is a change. A snapshot that differs is named, not compared value by value.
  - Printed: the entries that differ between the two resolved scenarios; then, per
    century and kind, the rows added, removed and changed; then the same by distance
    from the place given, or from the places of the differing entries: within 100 km,
    100 to 500, 500 to 2,000, further.
  - `--output` writes the differing rows as JSON Lines: the change, the century, the
    shape and identity of the row, the fields, the distance.
  - Names are shown through the names of build B, those of removed rows through A's.
- **Gate:**
  - a build against itself prints nothing and reads no row;
  - on the synthetic world, a build with a ward against one without: the rows of
    LW-E2's test and no other, counted in the commit message;
  - on the reference world, as a recorded run: LW-E2's warded build against its base
    gives 14 event rows, no entity and no fact; time and peak memory are in the commit
    message;
  - the same command twice gives the same bytes.
- **Leave out:** comparing pages; merging two builds; saying why a row changed.

## LW-K3: Keep this

- **Direction:** a kept thing is an authored event (LW-E1), not a mechanism of its own
  ([outside view](../../../research/living-world/2026-12-03-outside-view-on-the-living-world.md#shaping-tools-and-extras)).
- **Status:** design first. **After:** LW-E1, LW-K2, LW-R5.

"I like this war and this house; keep them whatever else I change." A generated event
is written into the scenario as an authored event, so a later build has it again. The
pass must settle:

- which kinds can be kept today, because a rule can impose them (LW-E1's built-in
  kinds, a relation between two kingdoms), and which are refused by name until a rule
  can;
- what is written: the participants by identity, the date, who won; and what is not
  (the rows the event caused, which follow again or not);
- how a kept event reads when the history before it changed and it no longer fits:
  its fate under [ADR-0172](../../../adr/0172-entries-have-an-order-and-report-their-fate.md);
- `map-maker history keep BUILD ID [ID ...] --scenario FILE`, and keeping every event
  of a kingdom, a house or a span of years.

## LW-K4: Draw again

- **Direction:** one stored number per stable address of a draw, a field of an entry;
  at most eight tries ([outside view](../../../research/living-world/2026-12-03-outside-view-on-the-living-world.md#shaping-tools-and-extras)).
- **Status:** design first. **After:** LW-F3.

"Give this succession another result." Every draw is a hash of an identity, a year and
a named salt (ADR-0161). The pass must settle:

- a redraw, the entry that changes one draw: how the owner names the draw (an event of
  a build, or a rule, a kingdom or town and a century), and what the scenario stores;
- that every other draw stays, and what still changes because it follows from the new
  result;
- how many tries a command makes and how it shows them (with LW-K2), from the century
  of the draw on (LW-F3);
- what cannot be drawn again: a row imposed by hand or by a campaign.

## LW-K5: Dooms

- **Status:** design first. **After:** LW-E2, LW-E3, LW-R5, LW-R8.
- **Direction:** "a ruin by 1800" is a dated transition, "in ruins from 1800 to 1850"
  a state; the design keeps them apart. Whether a doom is enforced softly with a
  backstop at the year's end, or wherever land changes hands, is open ([outside view](../../../research/living-world/2026-12-03-outside-view-on-the-living-world.md#shaping-tools-and-extras)).

The opposite of a ward: "this city is a ruin by 2400", "this house dies out", "this
kingdom never crosses the river". The pass must settle:

- dooms of a town: deserted by a date (and the site it leaves, LW-I7), held under a
  size, struck by a named disaster (LW-E3);
- dooms of a kingdom and a house: ended by a date, and how (taken, divided, without
  heirs); never larger than an area or a number of people;
- wards of a house and a kingdom, which LW-E2 left out: a bloodline that does not die
  out, a kingdom that is not taken;
- for each, the rule that honours it and the event it writes, as LW-E2 did for harms;
- a ward and a doom on one thing: a contradiction of one rank (ADR-0172).

## LW-K6: Situations

- **Status:** design first. **After:** LW-E3, LW-E4, LW-K5, LW-R5.

The game master thinks in situations: "a fallen empire with quarrelling heirs here
about 1800", "a dark lord rises in the east and is beaten", "a holy war", "a people on
the move". A situation is a named template that expands into entries (ADR-0175). The
pass must settle:

- the first situations, each with what it needs (a place, years, a size) and the
  entries it expands into;
- how the expansion picks its participants from the build before it (selectors), and
  what it does where the history gives it nothing to work with;
- how the resolved scenario shows the entries with the situation they came from, and
  how a single entry of the owner wins over one of them (ADR-0172);
- for each situation, a build of the reference world that shows it, and the
  [figures report](r-rework.md#lw-r10-figures-as-a-report) against the same seeds
  without it: the package writes both scenarios' seeded files with `report seeded`,
  builds them with `history build`, and `report compare` reads the builds.

## LW-K7: Tones

- **Direction:** a tone is data, a named preset of overrides with no rules of its own
  ([outside view](../../../research/living-world/2026-12-03-outside-view-on-the-living-world.md#shaping-tools-and-extras)).
- **Status:** design first. **After:** LW-B11.

A tone is a named set of overrides for the whole world: "points of light", "warring
states", "an old empire in decline". The pass must settle:

- the dials the owner turns (how violent, how divided, how devout, how often struck by
  disasters, how full) and the settings each moves;
- the first tones as sets of those dials;
- the figures a history of each tone gives on the reference world (kingdoms, wars and
  plunder a century, towns), printed with the tone: the
  [figures report](r-rework.md#lw-r10-figures-as-a-report) of the tone against no tone
  on the same seeds (both scenarios seeded by `report seeded`, built with `history
  build`, read by `report compare`);
- which tones leave the baseline fitted to Earth (ADR-0163) and say so.

## LW-K8: Goals

- **Status:** postponed until one century of an edit is previewed in minutes (LW-B12);
  design first when taken up. **After:** LW-F3, LW-K4, LW-R5.

"An empire holds the south when the campaign starts." A goal is a state wanted at a
date. The history is only imposed forward, so a goal is tried, not forced (ADR-0172).
The pass must settle:

- the goals that can be tested on a snapshot: a kingdom stands, an area is under one
  crown, a faith holds an area, a town has a size;
- how a goal is tried: redraws (LW-K4) from a century the owner names, a number of
  tries, each a continued build (LW-F3), and its cost in minutes;
- that the redraws of the try that is kept are written into the scenario, so the
  resolved scenario built again gives the same history;
- what is kept when no try reaches it: the nearest, with how far it was;
- its fate, `honoured` or `not_reached`.

## LW-K9: Draft builds

- **Status:** postponed: two outside reviewers would drop it and continue the real build
  from a checkpoint instead; whether it is wanted
  [awaits the owner](../README.md#what-is-not-decided). Research first when taken up.
  **After:** nothing.
- **Settle, in a dated report:** whether a history on a coarser mesh of the same
  planet (800,000 nodes for 3.2 million) is alike enough to try an entry on: the same
  kingdoms in the same lands, the same great wars; its time and memory; and what a
  draft must never be used for. Until then a draft is a build to an early year
  (`--until`) and a continued build (LW-F3).
