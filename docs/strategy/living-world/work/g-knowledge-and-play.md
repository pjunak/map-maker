# Track G: knowledge and play

What people know, what players get, and what stays once shown
([ADR-0166](../../../adr/0166-knowledge-is-derived-and-the-player-version-is-a-separate-export.md),
[ADR-0167](../../../adr/0167-a-campaign-freezes-what-was-shown.md)), the date and forecast
of a game in play ([ADR-0173](../../../adr/0173-a-campaign-keeps-the-date-and-a-forecast.md)) and
the local events offered to the game master
([ADR-0174](../../../adr/0174-local-events-are-cards-offered-where-they-fit.md)).
[Board](README.md#board)

## LW-G1: Knowledge and the player export

- **Status:** done (2026-11-20, commits 5b3b180 to 33e76e8 and 6a584d2; the gate's
  numbers are in the messages of 5b3b180, 49117b7, f065fbf and 6a584d2).
- **As built,** where it departs from the text below:
  - the export filters first and derives after, its manifest holds no hash of the
    build or of the knowledge settings, and its identifier is
    `history-knowledge-v4`
    ([LW-R9](r-rework.md#lw-r9-the-player-export-against-a-twin-world));
  - generated rows write 0 and take the tables' importance and secrecy (LW-R2);
  - the snapshot keeps only freight links of class 2 and more, so the network of hours
    adds a walk from every town to its nearest towns of the same landmass; one search
    runs per home;
  - an entity counted as it is now takes the kingdom and creed holding its place at
    the observer's date; a fact's level is the lower of its subject's and object's,
    and facts below known are not exported;
  - a key is never derived from anything an export holds: without `--secret` the
    command draws a secret and keeps it beside the export folder;
  - a known or detailed row's place is a coarse cell where it is the position of
    something hidden or rumoured; an event under way shows no end; rows are stored by
    shown date and opaque key; a participant that is not exported is told by its kind
    ("a kingdom"), never replaced by another;
  - the leak check takes its allowed levels from the assessment that chose the rows:
    it finds what the writer let through, not a wrong level;
  - the archives name their members `table.column` (`present/state.npz`:
    `place.kingdom`, `kingdom.id`, `town.id`, `town.node`, `town.band`;
    `map/known.npz`: `planet.known`, `area.*`);
  - the desktop app opens an export in place of a build (LW-R7): its overlays read
    `present/state.npz` and the names of the manifest's people, and unknown land is
    blank (the commands `world view --mask` and `world region --mask` draw the same
    mask).
- **After:** LW-B9, LW-C2, LW-C3, LW-C4, LW-I3.
- **Read:** [ADR-0166](../../../adr/0166-knowledge-is-derived-and-the-player-version-is-a-separate-export.md);
  [data model](../data-model.md) (the record, kinds, names, text, knowledge);
  [scenario](../scenario.md#top-level) (`knowledge`, `text`); the sections of LW-A3,
  LW-C2, LW-C3, LW-C4 and LW-I3; `pipeline/planet_grid.py`.

### The formula

What an observer knows of a row is worked out, never stored. An observer is one or
more home towns, a date, a people, a faith, a kingdom, a list of orders and a source.

```text
score = 12·I − log2(1 + h / 10) − log2(1 + a / 25) + bonds + source − 12·S
```

| Score | Level |
|---|---|
| under 0.5 | unknown |
| 0.5 to 2 | rumour |
| 2 to 6 | known |
| 6 and more | detailed |

A point is one doubling of reach: one more point carries a row twice as many hours
away, or keeps it twice as many years.

- **I**, importance from 0 to 1 ([tables](#importance-and-secrecy)).
- **h**, travel hours from the homes to the row's place (below).
- **a**, age in years at the date: an event since its end, 0 while under way; a fact
  since it ended, 0 while it holds; an entity as below.
- **bonds**: shared kingdom 1, people 1, faith 1, order 2; 2 at most.
- **source**: 0 for `common`; LW-G2 adds the other sources with their own bonus, hours
  scale, age scale and highest level.
- **S**, secrecy from 0 to 1, with the caps below.

Rules:

- A row dated after the observer's date is unknown: an event not begun, an entity not
  born, a fact not yet set.
- At one observer date, with the other inputs fixed, the score falls as h or a grows:
  bonds, sources and secrecy never depend on h or a, so a level never rises with
  distance or age alone. As the date advances a level may rise for other reasons: a
  `knowledge` effect, a new greatest weight.
- Bonds are worked out per home, and the level is the highest among the homes.
- **An entity counts twice:** as it is now (its weight at the snapshot at or before the
  date and age 0 while it stands; once ended, its weight at its end and the years
  since), and at its greatest weight up to the date (age since that snapshot). The
  higher level wins, so a fallen empire is remembered by its height. Kinds without a
  weight (sites, features, persons) count only as they are now.
- **No road, no news:** a place in a part of the road and sea network that holds no
  home is at most a rumour for `common` and `tavern`. On the reference history 19 of
  the 288 kingdoms on such landmasses reach rumour from the home below (their nearest
  towns lie 6,000 to 18,500 km away), none known; no town does.

**Hours.** One shortest-path search from the homes over the roads and sea lanes of the
snapshot at or before the date gives the hours of every town it reaches. A point p in a
part of the network that holds a home takes the least, over the 8 nearest towns of
that part, of the town's hours plus the great-circle distance to p at 5 km/h. A point
in any other part takes the great-circle distance from the nearest home at 2 km/h. The
part of a point is the part of its nearest town. The point of a row:

- an event: its point, the place of its `at` entity at its start, or the nearest point
  of its extent;
- a town, village, stronghold, site, feature, region, item, creature or field: its
  `where`, the nearest point of an extent;
- a kingdom: its nearest town at the date counted; a league: its members'; a house:
  its kingdoms'; a faith: the nearest town whose kingdom holds it as creed, else its
  high seat, else where it was founded; a deity: its faiths'; a race or people: the
  nearest town where it is the largest people; a person or family: their town; an
  order: its seat;
- a fact: its subject's.

**Bonds.** Each counts once:

- kingdom: the observer's kingdom at the date is named by the row (a participant, its
  subject or object, an effect's target, its `at`), or held the row's place at the
  row's date;
- people: the observer's people is named by the row, or was the largest people at the
  row's place at its date;
- faith: the observer's faith or one of its deities is named by the row, or was the
  creed of the kingdom holding the row's place at its date;
- order: one of the observer's orders is named by the row.

A home gives its own kingdom, largest people and its kingdom's creed at the date. The
campaign's party values, when set, replace those of every home (LW-G0).

**Secrecy.**

- The penalty is 12·S points: 6·S for an insider (a source of LW-G2 that holds the
  secret), none for members of an order the row names.
- For any other observer, S of 0.5 or more caps the level at rumour, and 0.8 or more
  makes the row unknown.
- S = 1 is unknown to every observer; only an entry of the journal shows it (LW-G3).
- An effect `{"lever": "knowledge", "target": ID, "secrecy": x}` sets the target's
  secrecy from the event's date on: a burned archive, a published secret. The latest
  such effect at or before the observer's date wins, over `knowledge.rows` too.

**Facts.** A fact's score is the lower of its subject's and its object's, less its own
secrecy's penalty; its own secrecy's caps then apply. A fact's own importance is not
used.

### Importance and secrecy

Importance from a number of people W:

```text
I(W) = clamp((log10 W − 2) / 6, 0, 1);  I(W) = 0 for W ≤ 0
```

100 people give 0, 1,000 give 0.17, 10,000 give 0.33, 100,000 give 0.5, a million 0.67,
ten million 0.83. On the reference history in 3000, 78 % of its 142,627 towns have
fewer than 500 people (up to 0.12), 1,160 have 10,000 or more, three a million
(0.67–0.71); its 553 kingdoms hold 0.3 to 24.5 million people (0.59–0.90).

- Every importance and secrecy is clamped to 0..1 after the tables' additions.
- A generated row writes 0 and takes the tables (LW-R2). An authored or stored row's
  own value above 0 replaces the tables', and 0 means not set; a row named in
  `knowledge.rows` takes that value over both.
- Weights are read from the snapshot at or before the date in question.
- A sub-kind is the entity's attribute `sub_kind`. A key of the tables is a kind, or a
  kind and sub-kind, which wins over the kind alone.
- A kind not in the tables takes I(W): for an event its W below; for an entity the
  people of the town it stands at (`where.at`), else 0. Kinds of packages not yet
  built (villages, features, sites, orders, items, persons) apply when they exist.

| Entity | Importance |
|---|---|
| town, village | I of its people |
| kingdom | I of the people of its land; +0.05 while it has clients |
| league | I of its members' people |
| house | I of the people of the kingdoms it rules |
| faith | I of its believers |
| deity | I of the believers of the faiths that hold it |
| race, people | I of its people |
| stronghold | I of its town's people; 0.2 with no town |
| site | ruin: its town's greatest; battlefield: its battle's − 0.1; tomb: its person's − 0.1; shrine 0.2; crater 0.3; lair 0.15; other sub-kinds 0.2 |
| feature | (log10 of its size S in km² − 2) / 5, with S as LW-I6 defines it for each family (an area; a peak's land above its saddle; a pass's smaller valley; a river's catchment) |
| region | 0.5 |
| person | ruler: the kingdom's − 0.1; office holder: the town's − 0.15; notable: the town's − 0.2; resident 0 |
| family | its most important person's |
| order | 0.3; sub-kind `knightly` 0.4 |
| item, creature, field | 0.3 |

An event's W is the people of the target of its first effect (a town's size, a
kingdom's land, the people inside an extent), else of its first participant, at the
snapshot at or before its start.

| Events | Importance |
|---|---|
| `founded`, `abandoned`, `resettled`, `kingdom_began`, `kingdom_ended`, `house_began`, `house_fell`, `faith_founded`, `schism`, `league_formed`, `union`, `union_broke`, `absorbed`, `died_out` | the entity it begins or ends (its first participant) at its greatest up to the date, − 0.1 |
| `conquest`, `yielded`, `partitioned`, `sack`, `war_of_faith`, `spared` | I(W) + 0.05 |
| `became_client`, `left_overlord`, `province_rose`, `client_rose`, `fell_into_chaos`, `raid`, `pestilence`, `drought`, `cold_spell`, `flood` | I(W) |
| `raid_turned_back`, `unrest`, `court_moved`, `court_converted` | I(W) − 0.05 |
| `eruption`, `earthquake`, `sea_wave` | I(W) + 0.1 |
| `campaign`; `battle`, `siege`; `reign` | the event it is `part_of`, − 0.1; − 0.15 (I(W) with no `part_of`); the kingdom's, − 0.1 |
| `custom` | 0.5 |

| Row | Secrecy |
|---|---|
| everything not listed | 0 |
| an order of sub-kind `cult`; a `member_of` fact naming one | 0.8 |
| an event whose cause is `divine` or `unexplained` | 0.5 |
| a site of sub-kind `lair` or `tomb` | 0.3 |
| an item | 0.5 |

### What each level shows

The cut of a row to its level; anything not listed is left out.

| Of a row | rumour | known | detailed |
|---|---|---|---|
| identity (opaque, below), kind | yes | yes | yes |
| name | the observer's people's | the observer's people's | every people's, with renames |
| `sub_kind`, tags | no | yes | yes |
| place | the centre of its cell of level 8 (about 37 km), as `lon`, `lat` and that `cell` only | true; `at` only when that entity is exported | true |
| dates | the year floored to its century, `century` | floored to its decade, `decade`; past 100 years to its century | as written |
| an event's length | no | no | yes |
| participants | the most important exported one | every exported one, with roles | the same |
| causes, `part_of` | no | no | the exported ones |
| effects | no | levers and exported targets, no numbers | in full |
| an entity's facts | none | those holding at the date | all up to the date, with `by` when that event is exported |
| other attributes | no | no | no |
| the owner's text | no | if marked for players | if marked for players |

- Flooring drops the day. A row is filed in the century folder of its shown date.
- A fact is exported only when its subject and its object are.
- Every identity in an exported row names an exported row. Any other reference is
  dropped: a participant keeps its role without an identity; a cause, a fact or an
  effect's target is left out.
- Attributes other than `sub_kind` and the owner's text are for the game master. A
  scenario `text` row with `"players": true` is shown to players (default false); its
  tokens of rows that are not exported are written as their kind's word ("a kingdom").

### Common knowledge of a home

The rows at rumour or above for the home's observer with the source `common`. Whatever
the formula gives, the home town and the facts holding about it at the date are
detailed, and the home's people, its kingdom, its ruling house and its capital are at
least known.

On the reference history, a town of 5,981 people in a kingdom of 2,336 towns that spans
181 hours, sharing kingdom and people with it, knows 101 towns (one in detail) and
hears rumours of 738:

| Towns by people | Own kingdom: rumour / known to | Foreign: rumour / known to |
|---|---|---|
| under 500 | 62 / 15 h | none |
| 500 to 2,000 | 119 / 38 h | none |
| 2,000 to 10,000 | 167 / 106 h | 88 h / none |
| 10,000 to 50,000 | all (98 h) | 235 h / none |
| 50,000 to 200,000 | all (62 h) | 562 / 198 h |
| 200,000 and more | all (55 h) | all 8 of its landmass / 6 of them, to 769 h |

Travel averages 8.5 km an hour over far towns, with sea lanes; the home's landmass
spans 1,031 hours.

### Settings

The scenario's `knowledge` key; every entry may be left out.

```json
{"knowledge": {
  "points_per_importance": 12, "hours_scale": 10, "age_scale_years": 25,
  "levels": {"rumour": 0.5, "known": 2, "detailed": 6},
  "bonds": {"kingdom": 1, "people": 1, "faith": 1, "order": 2, "most": 2},
  "secrecy": {"points": 12, "insider_points": 6, "rumour_from": 0.5, "unknown_from": 0.8},
  "walk_kmh": 5, "unjoined_kmh": 2, "nearest_towns": 8,
  "map": {"home_km": 300, "known_km": 50},
  "kinds": {"site": {"importance": 0.2}, "site/lair": {"importance": 0.15, "secrecy": 0.3},
            "event/raid": {"change": 0}},
  "rows": [{"id": "event-the-quiet-ward", "importance": 0.7, "secrecy": 0.9}],
  "sources": {}}}
```

`kinds` replaces entries of the tables: `importance` and `secrecy` of an entity's kind
or `kind/sub_kind`, and `change` (what is added to I(W)) and `secrecy` of an
`event/kind`. `rows` sets importance and secrecy of any row by identity. `sources`
belongs to LW-G2.

### The player export

```text
<name>.player/
  manifest.json        written last
  calendars.json       the standard year and the local calendars of exported peoples
  centuries/
    0100/ entities.jsonl  events.jsonl  facts.jsonl   exported rows, cut to their level
    ...
  names.jsonl          the names of exported rows the observer knows
  present/state.npz    the political map at the date, cut to what is known
  map/known.npz        known land
  pages/               player pages
  index.sqlite         search index; a cache, not in the manifest
```

- An exported row is the build's row, or the campaign's stored row, cut to its level,
  with `"level"`. LW-G2 replaces rumour rows by tellings.
- **Opaque identities.** Every identity in the export is `kind-<key>`, the key being 12
  Crockford base32 characters of an HMAC-SHA256 of the true identity under a secret.
  Generated keys hash kind, year and cell, so true keys would let a player with the code
  find a row's year and place. A campaign holds the secret (LW-G0); an export without
  one takes `--secret`, or for a preview the build manifest's hash. The game master's
  tools map keys back by hashing the identities they hold.
- `names.jsonl`: name rows of exported rows, the observer's people's at rumour and
  known, every people's and the renames at detailed.
- `present/state.npz`: `kingdom` per planet mesh node (an index into `kingdoms`, −1
  where the land is unknown or its kingdom is not exported); `kingdoms`; `towns`,
  `town_node` and `town_band` (0 under 500 people, 1 under 2,000, 2 under 10,000, 3
  under 50,000, 4 under 200,000, 5 more) for exported towns at known or above. The
  overlays of LW-I3 read it in place of a snapshot.
- `pages/`: LW-C2's writer over the exported rows and names, at
  `pages/<kind>/<opaque key>.md`.
- Archives are written with LW-A3's writer (fixed zip dates and order of arrays).
- The manifest holds: schema `history-player-v1`; the hash of the build's manifest; the
  observer (homes, date, people, faith, kingdom, orders, as opaque keys; the people is
  always named: the one asked for, else the home's); the hash of
  the resolved `knowledge` settings; the campaign's hash when one is given (LW-G3); the
  algorithm `history-knowledge-v2`; the hash of every file but `index.sqlite`. No times
  and no absolute paths, so the same inputs give the same bytes.

**Leak check,** run after `index.sqlite` is built and before the manifest is written.
Any failure stops the export without a manifest and names the file and the row.

- Every file is loaded by its type: JSON and JSON Lines parsed to every key and
  string, every array of every `.npz`, every text column of `index.sqlite`, Markdown as
  text. A file of any other type fails the check.
- Nothing may contain: the true identity of any row; the identity or opaque key of a
  hidden row (rows of the build, the resolved scenario and the campaign that are not
  exported, every row dated after the date included); any name of a hidden row as a
  whole word, ignoring case (every people's name, renames, formula names), unless an
  exported row bears it too; a name row of a hidden row; a `{token}` left in text.
- Every exported row obeys its cut: dates no finer than its level allows, rumour
  places at level-8 centres only, no fact dated after the date, no row past the secrecy
  caps unless revealed, no attribute but `sub_kind`, owner's text only from rows marked
  for players, every identity resolving inside the export.

### Unknown land

`map/known.npz` holds what the party may see of the map, by terrain's map levels
(0 planet, 1 region, 2 province, 3 local):

- `planet`: one byte per cell of the cubed sphere at level 10 (6 × 1,024 × 1,024 cells,
  about 9 km): 1 known on the planet map, 0 not;
- `areas`: rows of longitude, latitude, radius in km and map level (1 to 3).

The **known level** at a position is the highest of: 0 where its planet cell is 1, and
the level of every area whose disc holds it; −1 where neither applies. The planet map
draws where it is 0 or more; a regional window of level L draws where it is L or more.

- Planet cells are 1 within `known_km` (50 km) of every exported town, village,
  stronghold and site at known or above; over the land of every exported kingdom at
  known or above at the date; over the extent of every exported feature.
- The home's region is known from the start: an area of level 1 and radius `home_km`
  (300 km) around each home.
- Finer regional detail is known only in the areas a campaign has shown (LW-G3).

The terrain side reads the file without importing history:
`terrain/adapters/known_mask.py` loads a mask and gives the known level at positions.
An overlay `unknown` in LW-I3's registry paints its fill (blank paper on the parchment
theme, flat grey on the others) where a map may not draw. `map-maker world view` and
`map-maker world region` take `--mask FILE`.

- **Build:**
  - `history/domain/knowledge.py`: the levels; `KnowledgeSettings` from the `knowledge`
    key with the defaults above; the importance and secrecy tables; `score()` and
    `level()` as pure functions of importance, secrecy, hours, age, bonds and a
    source's terms; the cut of a row to a level; opaque keys.
  - `history/pipeline/knowledge.py`: an observer from homes and a date; hours over a
    snapshot's roads; weights per entity and century kept as `knowledge.npz` in the
    build (a cache like the search index: not in the manifest, rebuilt when missing);
    the levels of all rows at once; common knowledge of a home; the mask.
  - `history/adapters/player_export.py`: the layout above, the leak check, the
    manifest last.
  - `terrain/adapters/known_mask.py`, the `unknown` overlay and `--mask`.
  - `map-maker history export BUILD --home TOWN [--home TOWN] --date D --output DIR
    [--secret HEX] [--people ID] [--faith ID] [--kingdom ID] [--order ID]`; it writes
    no campaign: `campaign export` is LW-G0's.
  - `map-maker history know BUILD --home TOWN --date D ID` prints a row's level and
    each term of its score.
  - The `knowledge` key and the `players` field of `text` rows in
    `schemas/history/scenario-v1.schema.json`; `schemas/history/player-v1.schema.json`
    (the manifest and the rows cut to each level).
  - Algorithm identifier `history-knowledge-v2`.
- **Gate:**
  - the reference history exported from three homes passes the leak check, and the
    check catches each of: a hidden row's name planted in a page, in a JSON string, in
    an `.npz` string array and in the index; a true identity; an exact year in a known
    row; an `at` in a rumour row; a fact dated after the date;
  - `level()` never rises when only hours or age grows at one date, over hours 0 to
    10,000, ages 0 to 3,000, importance and secrecy 0 to 1 in steps of 0.05, every bond
    total and insider state;
  - two exports with the same inputs are byte-identical in every file the manifest
    lists; every identity in the export resolves inside it;
  - the worked cases give these levels at the source `common` with the defaults:

    | Case | I | h | a | Bonds, secrecy | Score | Level |
    |---|---|---|---|---|---|---|
    | a client's rising of 6.08 million people in 1200, seen in 3000 | 0.797 | 783 | 1,800 | none | −2.9 | unknown |
    | the kingdom such a rising made, standing, 9.41 million people | 0.829 | 696 | 0 | none | 3.8 | known |
    | the plunder of a town of 372 people in the same kingdom | 0.145 | 24 | 12 | 2 | 1.4 | rumour |
    | the same plunder 150 years later | 0.145 | 24 | 162 | 2 | −0.9 | unknown |
    | a cult seated nearby | 0.3 | 20 | 0 | S 0.8 | −7.6 | unknown |
    | the same cult to its members | 0.3 | 20 | 0 | order 2, S waived | 4.0 | known |
    | a secret pact of the home's kingdom | 0.75 | 0 | 5 | 2, S 0.5 | 4.7 | rumour (capped) |
    | a kingdom of 13.7 million on a landmass no road joins, 6,877 km | 0.856 | 3,439 | 0 | none | 1.8 | rumour |

  - from a town of about 6,000 people on the reference history, common knowledge holds
    50 to 300 towns at known and fewer than 2,000 at rumour; the counts by size and
    hours from three homes go into the commit message;
  - `world view` with a mask paints exactly where the known level is −1.
- **Leave out:** tellings and sources (LW-G2); what a campaign has shown (LW-G3); persons by
  formula (they enter when shown); languages.

## LW-G2: Rumours and sources

- **After:** LW-G1.
- **Read:** the LW-G1 section; `history/domain/chance.py`; `history/domain/ids.py`;
  [scenario](../scenario.md#top-level) (`facts`).

### Sources

A source is a place where the party can learn. It is the observer at that town and
date with the source's terms in the formula of LW-G1.

| Source | Where, worked out at the date | Rows it favours | Bonus | Hours scale | Age scale | Highest level | List |
|---|---|---|---|---|---|---|---|
| `common` | everywhere | none | 0 | 10 h | 25 y | detailed | |
| `tavern` | towns of 500 people or more | all | 1; 2 at a port or on a great road | 20 h | 5 y | known | 12, drawn |
| `library` | towns of 20,000 people or more: level 1; 100,000: 2; 500,000: 3; +1 at a capital, +1 at a high seat; 5 at most | its subjects' | its level | 40 h | 200 y | detailed | 30 |
| `court` | capitals | rows naming its kingdom, its overlord or its clients (insider) | 3 | 20 h | 50 y | detailed | 20 |
| | | other rows | 1 | 20 h | 50 y | | |
| `temple` | towns of 2,000 or more whose kingdom's creed has clergy: level 1; high seats: level 3 | rows naming its faith or its deities (insider) | 1 + its level | 20 h | 100 y | detailed | 15 |

Rows a library or temple does not favour count there as `common`. A great road is a
road of the highest class. Every library keeps `kingdoms` and `towns`; a high seat adds
`faith`; a capital adds `wars` and `persons`; each library adds `nature` or `lore` by
hash of its town. Sub-kinds are `attrs.sub_kind`.

| Subject | Rows |
|---|---|
| kingdoms | kingdom, league, house, race, people; `kingdom_began`, `kingdom_ended`, `fell_into_chaos`, `partitioned`, `became_client`, `left_overlord`, `league_formed`, `house_began`, `house_fell`, `court_moved`, `union`, `union_broke`, `absorbed`, `reign` |
| wars | stronghold, site `battlefield`; `conquest`, `yielded`, `sack`, `raid`, `raid_turned_back`, `unrest`, `province_rose`, `client_rose`, `campaign`, `battle`, `siege` |
| faith | faith, deity, site `shrine`; `faith_founded`, `schism`, `court_converted`, `war_of_faith` |
| towns | town, village; `founded`, `abandoned`, `resettled` |
| persons | person, family |
| nature | feature, site `crater`; `pestilence`, `drought`, `cold_spell`, `flood`, `eruption`, `earthquake`, `sea_wave`, `died_out` |
| lore | order, item, creature, field, region, other sites; `spared`, `custom` |

A source set by hand is an authored fact in the scenario's `facts`, with the new many
predicate `source` and a value such as
`{"kind": "library", "level": 4, "subjects": ["faith", "lore"]}`. It adds a source or
replaces the derived one of that kind; level 0 removes it.

### Tellings

A rumour is a telling: the row with one or two fields changed. A telling is fixed by
its row, town and source; the hearing date only decides whether it is heard at all.

- **Identity** `telling-<key>`: 12 Crockford base32 characters of a hash of the row's
  identity, the town's identity and the source's name. One source tells one story of a
  row whenever it is heard; another town tells another.
- **Draws:** `chance` with the telling's identity, year 0, the stage seed of the stage
  identifier `history.knowledge`, and the salts `telling.count`, `telling.field`,
  `telling.place`, `telling.date`, `telling.actor`, `telling.kind` and `telling.name`.
- **Haze:** z = (known − score) / (known − rumour), clamped to 0..1, with the level
  thresholds (1.5 apart by default) and the score at the source town for age 0 at the
  row's date (its weights, roads and bonds then). Distance and importance set the haze;
  age decides whether a row is heard and how coarsely its date is shown.
- **How many fields:** one, and a second when a draw falls below z.
- **Which fields:** drawn by weight without repeating; a field with nothing to change
  to is passed over. Candidates are all towns or entities standing at the row's date,
  whoever hears it.

  | Row | Field (weight) | Change |
  |---|---|---|
  | event, entity | place (3) | another town standing at the row's date within max(25 km, z × half the great-circle distance from the source town to the true place) of the true place, drawn by people |
  | event | date (3) | the year made earlier by 30·z·\|N\| years, N a normal draw, so never after the true year |
  | event | actor (2) | its first participant that is a kingdom, house, faith, people or person becomes one of the three entities of that kind standing at the row's date nearest to it |
  | event | kind (1) | another of its family: raid and sack; conquest, yielded and became_client; province_rose, client_rose and unrest; battle and siege; flood and sea_wave; pestilence and drought |
  | entity | name (1) | another people's name for it |

- **Shown:** a telling is cut to rumour like any row. A changed place is shown as the
  centre of that town's level-8 cell, never as the town. A changed actor the observer
  does not know is shown as its role only. The row is filed by its shown date.
- Shape, with `row` shortened here; it is the true row cut to rumour, with the changes
  made. Only the game master's side and the campaign keep `of`, `at`, `source` and
  `changed`:

  ```json
  {"id": "telling-3f9a0c2k7m1q", "of": "event-b81t0c5rwe2k", "at": "town-7k2m9qx4hd3f",
   "source": "tavern", "changed": ["place", "kind"],
   "row": {"id": "event-b81t0c5rwe2k", "kind": "raid",
           "where": {"lon": 58.6, "lat": 25.1, "cell": "8/2/38/209"}}}
  ```

- In the player export, a rumour row is the telling heard at the home with the source
  `common`: its `row`, with `"level": "rumour"`.

### What can be learned

`map-maker history learn BUILD --at TOWN --date D --source S [--limit N] [--json]`
lists entities and events:

- whose level at the source is rumour or above and higher than in common knowledge at
  that town (with LW-G3's `--campaign`, higher than what the party knows);
- at a tavern, the 12 with the largest score·ln 2 plus a Gumbel draw (salt
  `tavern.list`) keyed by the telling's identity and the year: the list holds for a year
  and changes the next; at other sources, the highest scores, ties by identity;
- each with its level, what the party hears (the telling, or the row cut to its
  level) and, for the game master, the true row beside it.

The worked cases of LW-G1 at sources, with the defaults:

| Case | Source | Score | Level |
|---|---|---|---|
| the rising of 1200, 783 h away | tavern | −3.3 | unknown |
| | library of level 3 keeping `wars` | 4.9 | known |
| | court of an unconcerned kingdom | 0.0 | unknown |
| the plunder 12 years ago, 24 h away | tavern | 1.8 | rumour |
| the same plunder 150 years later | library of level 3 keeping `wars` | 5.2 | known |
| the secret pact | the kingdom's own court (insider) | 10.9 | detailed |
| the cult | every source | under −3 | unknown |

With I = 0.797, the rising at a tavern is 9.57 − 5.33 − 8.50 + 1 = −3.26.

- **Build:**
  - `history/domain/sources.py`: source kinds and their terms as `knowledge.sources`
    settings with the defaults above; the subjects of kinds; the predicate `source` in
    `domain/record.py` and the record schema.
  - `history/pipeline/sources.py`: the sources of a town at a date.
  - `history/pipeline/tellings.py`: haze, fields and changes; telling identities, with
    `telling` as an identity kind that is not an entity kind and a key from a hash of
    parts in `domain/ids.py`.
  - `history/application/learn.py` and the `learn` command.
  - The export of LW-G1 writes tellings; `player-v1` gains the telling's row.
- **Gate:**
  - a tavern's list is the same on every call for one date, and over 20 towns differs
    in at least half of them a year later;
  - over 20 towns of the reference history with both, the median age and the median
    hours of a level-3 library's list exceed the tavern's;
  - every telling names its true row and changes one or two fields; the same row,
    town and source give the same telling at any hearing date; an export with tellings
    passes LW-G1's leak check;
  - the cases above give their levels.
- **Leave out:** who tells it (persons of track D can be attached later); handouts
  (LW-J11); several tellings of one row at one source.

## LW-G0: Campaign date and forecast

- **Status:** done (2026-12-30; the gate's numbers are in the messages of its commits).
  **After:** LW-G1, LW-C4. Takes in the present ([LW-F2](f-time.md#lw-f2-the-present)).
- **Read:** [ADR-0173](../../../adr/0173-a-campaign-keeps-the-date-and-a-forecast.md);
  [data model](../data-model.md) (dates, campaign); decision 6 of
  [2026-12-20](../../../research/reviews/2026-12-20-owner-decisions-after-the-seventh-reading.md);
  "C2" in section 6 of the
  [eleventh reading](../../../research/reviews/2026-12-21-development-review-eleventh-reading.md).
  In `history/`: `domain/knowledge.py` (`after`, `holds_at`, `event_end`, `shown_date`),
  `pipeline/dating.py` (`BEGINS`, `names`), `pipeline/pages.py` (`CenturyRows`, `Book`),
  `application/pages.py`, `find.py`, `knowledge.py` and `overlays.py`,
  `adapters/overlays.py`, `pipeline/player.py` (`player_map`).
- **Why:** the date tracker of a game. The present moves by days, weeks or months,
  rarely by years; what is to come can be shifted; the party has a place. It needs no
  record of what was shown.
- **Found,** on two stored builds (a world of 3,000 nodes to 1500; the last century of
  the rehearsal build, 3.2 million nodes):
  - most events have no day: 6,946 of 12,670 and 17,489 of 18,197. A tracker of days
    has to give one to nearly everything;
  - the maps contradict the record inside a century. For a town at a random date the
    game master's map, which draws the century's end, names another holder than the
    facts for 9 to 14 of 100 towns, and the player's map, which draws the snapshot
    before, for 7 to 9. The two disagree with each other as well;
  - every fact is dated at its event's start, at its event's end, at the birth of its
    subject or object, or names no event;
  - all towns that pass between the same two kingdoms in a century pass by one event on
    one date, or by none: no exception in 60 pairs of one century of the small world or
    in 479 of the large;
  - no campaign, battle or siege is a row yet (LW-F1). A town falls at the end of its
    war, so the tests move a war.

### One rule for every reader

**A campaign gives rows, and every reader takes those rows.** The build's rows get the
forecast's dates, lose what is cancelled and are cut at the present. Pages, search,
knowledge, export and maps read the result with the code they have. No reader looks at
an edit, so no two can differ. The order of the rows in the files must not matter.

What is ahead shows in two places only: `campaign forecast` and the page `now.md`.

### The folder

```text
<name>.campaign/
  campaign.json     the build, the present, the party
  forecast.jsonl    the dates the campaign holds in place of the build's
  now.md            the world now, for the game master
  pages/            caches, written when asked for; in no hash
  index.sqlite
  player-secrets/
```

`campaign.json`:

```json
{"schema": "history-campaign-v1",
 "build": "../vale.history", "build_sha256": "e1dbd39bcbcc…",
 "began": {"year": 1332, "day": 81, "precision": "day"},
 "present": {"year": 1332, "day": 102, "precision": "day"},
 "place": {"town": "town-qtm3216bh0g9"},
 "home": ["town-qtm3216bh0g9"],
 "party": {"people": null, "faith": null, "kingdom": null, "orders": []},
 "secret": "64 hexadecimal digits"}
```

- `build` is relative to the folder. `build_sha256` is `HistoryBuild.build_sha256`, not
  the hash of the manifest file.
- `began` is the first present and never changes. `place` is a town or
  `{"lon": 104.9, "lat": 16.2}`. `home` and `party` are what `history export` takes
  today. `secret` keeps the players' opaque keys the same in every export.

`forecast.jsonl`, one line per event, sorted by identity, keys sorted:

```json
{"cancelled": true, "event": "event-5apsrx8yfkps"}
{"event": "event-hbkspnpd2dpe", "start": {"day": 118, "precision": "day", "year": 1332}}
```

- A `start` after the present is the game master's shift. A `start` at or before the
  present has happened and cannot be edited. The file needs no other mark.
- `advance` writes a line for each event it passes to which the build gives no day, with
  the date the forecast had. What has happened thus keeps its day when the rule below
  changes.
- The same edits and the same present give the same bytes, whatever the steps.

### Commands

All under `map-maker history campaign`. Each command that changes the campaign writes
`now.md` again and prints its path.

| Command | What it does and prints |
|---|---|
| `new BUILD --output DIR --date YEAR/DAY (--place TOWN \| --lon LON --lat LAT) [--home TOWN]… [--people --faith --kingdom --order ID] [--secret HEX]` | Makes the folder, outside the build. `--home` defaults to the town of `--place`. Prints the place, who holds it, and how many years the build runs on; under a hundred it says so |
| `place DIR TOWN`, or `--lon LON --lat LAT` | Where the party is |
| `advance DIR YEAR/DAY`, or `+DAYS` | Moves the present forward; the report is below |
| `forecast DIR [--until YEAR/DAY] [--km KM]` | Events to come by date, a year ahead unless `--until` says otherwise: date, kind, title, distance from the party, identity; `shifted` or `drawn` beside the date |
| `forecast DIR --shift EVENT YEAR/DAY`, or `+DAYS`, `-DAYS` | Moves an event from its date in the forecast, or gives a cancelled one a day again, `+DAYS` counted from the day it would have. Prints old and new date, what moves with it, and the contradictions |
| `forecast DIR --cancel EVENT` | Leaves it out. Prints what goes with it and the contradictions |
| `forecast DIR --restore EVENT` | Removes its line |
| `export DIR --output OUT` | The player version at the present |

`history pages`, `find` and `know` take a campaign folder where they take a build. The
app opens one with **History…**. `history know` takes homes, party and date from the
campaign and refuses `--home` and `--date` beside it. `history export` refuses a campaign
and names `campaign export`, because from LW-G3 on a campaign keeps what an export gave.

Files are prepared first and then replaced in the order `forecast.jsonl`, `campaign.json`,
`now.md`. A write that fails, as when another program holds a file open, leaves the folder
as it was.

Errors, each one line and status 1, with nothing written:

- the folder exists or lies inside the build; the build's hash is not the campaign's ("begun on another build;
  begin a new campaign");
- a date without a day ("a campaign's date has a day: 1332/81"), or a bare number
  ("write +21 for days");
- a present in the build's first century (no snapshot lies before it) or after its last
  year, also when written by hand into `campaign.json`; an `advance` that goes back or past the last year (naming that year);
- a place or home that does not stand at the present; a position without `--home`;
- an edit of an event that is not in the build, that is at or before the present ("began
  on 1332, day 98; what has begun is no longer forecast"), or that is out because
  another is cancelled (naming that one); a shift to the present or earlier, or past the
  last year; a restore of an event without a line, or whose own day has passed (naming
  `--shift`).

A wrong `advance` is put right by hand in `present` of `campaign.json`. The lines it wrote may
stay: they hold the days the rule gives anyway.

### The day of an event without one

`event_days(rows, days_per_year, seed) -> Mapping[Identity, int]` in
`pipeline/event_days.py` takes one century's rows and gives a day to every event the
build gives none. It reads the build only: never the present, an edit or the clock. So
the day is the same whenever it is asked for, an edit never moves the day of another
event, and one long jump equals several short ones. LW-C6 calls it with the rows of any
century, so a festival falls on the day the campaign has.

In causal order, then by identity, for an event E of year Y:

1. **What belongs together stays together.** If in year Y a cause of E ends (a drought or
   cold spell counts from its start), or a thing E names as a participant begins, E takes
   the latest of those days. A house that falls and its successor, a kingdom and its
   first house, share a day, as the record gives them one date.
2. **Else a draw:** `1 + floor(u × last)`, with `u = uniform(E, Y, DAY, seed)`,
   `DAY = salt("history.event-days.day")` and the stage seed of `history.event-days`.
   `last` is the earliest day in Y of a dated event that E causes or that names a thing
   E begins, also through other events without a day; else the last day of the year.
   Where a dated event and rule 1 ask for different days, rule 1 wins.

One century is enough, because a war ends in its century. The prototype gives 17,489
days in 0.1 seconds. The only new inversions, 3 and 4, are risings that name the kingdom
they begin: rule 1 therefore leaves out a thing whose beginning follows from E.

**A fact** goes with its event: at its end where the build dates it at the end, else at
its start. A fact without an event goes with the birth it is dated at. Any other names
no cause and holds **after the last day of its century**, as the owner decided for the
closing state. An entity is born with the event that begins it.

**What is shown.** An event reads with its day from the day the campaign began to ten
years after the present. Outside that it keeps the build's words ("about 1290").

### What moves with an event

A shift by *n* days moves by *n*:

- its parts (`part_of`), whatever their date;
- the events it causes that lie from its start to its end, both included: sacks at their
  acts, and what is dated at its end;
- the events of the same day that name a thing it begins (a new kingdom's first house);
- the same for each of these, and the facts and births of all of them.

An event with a line of its own keeps that date. What the build dates later stays, and
is listed if it no longer fits.

**A war shifts by days like anything else,** not by whole years. The siege test needs 20
days, and a war fought out of season is the game master's choice.

**Cancelled** are the event and what would have moved with it, with their facts and the
things they begin; and, wherever it stands, every event and fact that names a thing that
now never begins. In the large build's last century that is 1 event for most, 6 for half
the beginnings of kingdoms, and 48 at most. A line at or before the present is never
taken out.

**Contradictions** are listed, never settled (ADR-0172), and only where the build had the
pair in order:

- an event starts before the end of one of its causes;
- an event names a cancelled event as its cause;
- an event names a thing before it begins or after it ended.

Each edit and each `advance` prints all that are still ahead.

### Which of two facts holds between two changes

**The change that begins later wins from its date on; the end of the other does nothing
more.** This settles the limit of [LW-B10](b-history-engine.md#lw-b10-facts-of-state). A
town that is the capital of one kingdom until 1396 and of another from 1390 is the
second's from 1390; the first has no capital until its own next change. A kingdom has one
capital too, so its new one ends the one before, also when an edit has taken out the move
between them. A faith may have many high seats. In the rows the campaign gives, the end of
the displaced `capital_of` or `high_seat_of` is on the date of the new one and by its
event. It concerns 81 of 640 capitals in the small world. On one day an `end` comes before
a `set`.

### The rows at the present

`pipeline/forecast.py` applies the edits first, then cuts:

- rows dated after the present go; the rest are grouped by the century of their date in
  the campaign;
- a participant, target or cause that has not begun or is cancelled is taken out of the
  row that names it. The build has such rows: a partition names a kingdom that begins
  years later (26 in the large build's last century), and `Book` refuses a name it does
  not hold.

`pipeline/present.py` gives a `Snapshot` at the present for the maps, in the tables they
read:

- **Base:** the snapshot before `began`. A century's snapshot holds after its last day.
- **Land.** In the land each kingdom held by the base, a node goes with the nearest town or
  stronghold that stands there now: when the town passes, so does the land about it, on that
  day. Land without any stays with its kingdom while that holds a town. The node of a
  standing town or stronghold takes the holder its facts give. The borders of the next
  snapshot are not looked at: they would show the wars still to come, on the players' map
  too. So the map of a century's last day is near the build's of that year, not equal to it.
- **Kingdoms:** the base's rows, so their indexes stay, and those begun since, from the
  first snapshot up to the present that holds them. `capital`, `lord`, `league`, `creed` and `house` come
  from the facts that hold; `crown` follows `lord` to its head; `league` lists the
  leagues with members.
- **Towns:** those that stand, with the size of the base, or for a new town of the first
  snapshot up to the present that holds it.
- **What no snapshot up to the present holds** is as great as the middle one of the base: the
  size and level of a town, the power of a kingdom. What it grows to by the century's end is
  ahead, and would show in the order of a list and in what the players know.
- **Everything else** (faiths of the land, roads, strongholds' kinds) is the base's.

It writes no row from a snapshot, so the rule that rows are never read off maps holds.

### What an event under way tells

An event's row is written once it is over. `so_far` in `pipeline/telling.py` gives it as it
can be told before that, and every reader takes it from there: pages, search, map, what the
party knows and the player version, `history export` of a build included.

- **Told:** its kind while it goes on (`OUTCOMES`: a war that is yielded is a conquest until
  then), place, start, causes, and who takes part from its start.
- **Kept back:** its length; its effects, which are its result: whom a war of faith makes a
  client, the end of a bond after a rising, the harm of a sack; and a participant whom only the
  end brings into it (`OUTCOME_ROLES`: the kingdom a province's rising ends in).
- **Told from the start:** the effects of what acts from its start (`acts_from_start`: a
  drought, a cold spell, what the owner has set), without a length that is not over.

What comes at the end as rows of its own, such as the towns that pass, is dated there and is
cut with the rest. The importance of an event under way is worked out from the row as it is
told, by its first participant.

### How each reader takes a campaign

`application/reading.py` opens a build or a campaign as one `Reading`: the build, the
scenario, the centuries' rows, the folder for `pages/` and `index.sqlite`, the last year,
and a key for caches.

| Reader | With a campaign |
|---|---|
| `history pages` | into the campaign's `pages/`; names and importance at the present. Nothing ahead, also for the game master, so a page can be read out. Each page names its day. `.history-pages` keeps the key the pages were written for: a run for a part under another key removes the old ones first |
| `history find` | the campaign's own `index.sqlite`, written when its key changed: the hash of the build's hash, `began`, `present` and `forecast.jsonl`. So moving the party costs nothing. It holds the owner's names that are given by the present |
| `find --at YEAR` | the facts that held at any time in the year up to the present, each with its days; a later year is refused |
| `history know` | homes, party and date from the campaign. The weights are the build's up to the snapshot before `began`, and at the present those of the state above. Homes that nobody lives in do not count; with no other, the present is the last day before the last was left, and the answer says so |
| `campaign export` | the same; the political map is the present's, so towns founded since the snapshot are on it. The manifest gets no hash of the campaign, which would change with an edit the players must not notice: `campaign_sha256` goes from `player-v1`. The hashes go to `player-secrets/`, in the campaign |
| the app | `CampaignOverlays`, a `HistoryOverlays` whose century is the present's: the year box holds that one year, the caption the day. Relations and divided land are judgements of a century's end and are not offered |

Pages and exports are refused inside a build or a campaign, but for the `pages/` of the one
they are of.

**The party's place changes only what the game master is shown:** the order by distance
and `now.md`. What the party knows comes from its homes (LW-G1). What it learns on the
way comes from its stays and the journal (LW-G3) and from tellings (LW-G2).

**The shown century (C2)** is mended here, because the player export at the present needs
it. `shown_date` files a rumour of 2612 under 2600, which the words read as the 26th
century. It gives 2601 instead, the century's first year; `date_allowed` takes that
year; `date_words` leaves "about" out for it: "in the 27th century".

### The page of the world now

`now.md` names things by their names and gives no identity: `forecast` prints those. From
commit 5 on a name links to its page where the campaign's `pages/` holds one written for its
key. Names, size
and local date below are invented; the days are of real rows.

```markdown
# Ansel: 1332, day 102 (12 Haymonth 88)

## Here
Ansel, a town of about 4,100, held by the kingdom of Jor. Its house: Verran. Its faith: …

## Local events (secret)
…

## Under way
- Raid of Fen on Fydwa: day 7; 15,089 km.
  - secret, 1333, day 12: Raid of Fen on Fydwa turned back

## To come (secret)
**In the next 30 days**
- day 118 (shifted): War of Harn on Jor, until day 151; here.
  - day 132: sack of Ansel
  - day 151: Harn's court moves to Ansel

**In the next year** …
**In the next ten years** …

## Does not fit (secret)
…
```

- **Here:** the town's size, holder, overlord, house, faith and local date. At a position:
  the nearest standing town, its distance and holder.
- **Local events:** what goes on in the town and within 30 km ([LW-G6](#the-page-and-the-commands)).
- **Under way:** events that span the present, nearest first, with the day they are at. The
  distance told is that of the event's own place.
- **To come:** three spans, each nearest first, fifteen entries at most, then how many
  more and the command that lists them. An event stands with what moves with it as one
  entry, whose distance is the nearest of its places: a war is decided elsewhere, but the
  town it takes is here. Towns founded, abandoned or settled again come after everything
  else: they are most of a century's events and the least to a party.
- **How it ends:** an event that lasts is titled without its outcome until it is over ("War
  of A on B"). The page gives its last day and the outcome in a line marked secret;
  `forecast` shows it in the column of the kind only.
- The page is worked out from the campaign, the build and the cards of local events. What the
  last `advance` passed is printed, not written here.
- Left out until built, without a heading: conditions of the season (LW-I12), festivals
  (LW-C6), offices (LW-D3), the acts of a war (LW-F1).

### Worked by hand

On real rows of the small world (`s9without.history`, 360 days a year). The war
`event-hbkspnpd2dpe` of kingdom `handj…` on `jw8z…` lasts from 1332/98 to 1332/131. It
causes the sack of `town-qtm3216bh0g9` on day 112 and a move of the attacker's court there
on day 131. Four facts change on day 131: the town and a stronghold pass, and the capital
ends in one town and is set in the other. The party is in the town.

**21 days in one jump and in three,** from 1332/81, without an edit:

| Jump | Passes |
|---|---|
| `+7`, to day 88 | 82 court moved (drawn), 784 km; 84 court moved (drawn), 1,294 km |
| `+7`, to day 95 | nothing |
| `+7`, to day 102 | 96 raid begins, until 143; 98 the war begins, here; 100 a house falls (drawn) and its successor begins (rule 1), 3,737 km |
| `+21`, to day 102 | the same six |

Both ways `forecast.jsonl` ends with the same four lines, those of the drawn days, and
`campaign.json` with the same present: equal bytes.

**The war moved by 20 days,** at 1332/81: `forecast DIR --shift event-hbkspnpd2dpe +20`.
It runs from 118 to 151, the sack is on 132, the court and the four facts on 151. No
contradiction.

| Present | The build | The campaign | Holder: build, campaign |
|---|---|---|---|
| day 102 | war under way, day 5 | war in 16 days | `jw8z…`, `jw8z…` |
| day 130 | under way | under way, day 13 | `jw8z…`, `jw8z…` |
| day 131 | over | under way | `handj…`, `jw8z…` |
| day 150 | over | under way | `handj…`, `jw8z…` |
| day 151 | over | over | `handj…`, `handj…` |

Cancelled instead, the town is still with `jw8z…` at the century's end.

What `advance +21` prints, without the edit (names and the last count invented):

```text
1332, day 81 to 1332, day 102 (21 days). The party is at Ansel.
Passed, nearest first:
  day 98   begins, until day 131   War of Harn on Jor         here       event-hbkspnpd2dpe
  day 82                           Jor's court moves          784 km     event-cccj3a597844
  …
Now within ten years: 5 more events (campaign forecast DIR --until 1342/102).
Does not fit: nothing.
```

An event is listed when it begins or ends in the span, and an ending says what it
changed. On one day a cause comes before what it causes.

### Building it

- **Build,** in this order, each commit green alone. From commit 3 on it serves at the
  table, and the package can pause after any.

| | Commit | Lines, tests |
|---|---|---|
| 1 | `pipeline/event_days.py`, `event-days@1` | 110, 130 |
| 2 | the folder, `new` and `place`; `now.md` with "Here": `domain/campaign.py`, `adapters/campaign_files.py`, `application/reading.py` and `campaign.py`, `pipeline/forecast.py` (dates and the cut), `pipeline/now.py`, `schemas/history/campaign-v1.schema.json` | 520, 220 |
| 3 | `advance`, the list of `forecast`, the rest of `now.md` | 230, 150 |
| 4 | `--shift`, `--cancel`, `--restore`; contradictions | 200, 200 |
| 5 | `pages`, `find` and `know` read a campaign | 140, 120 |
| 6 | `pipeline/present.py` and the app's map | 260, 180 |
| 7 | `campaign export`; the shown century, with the next `history-knowledge` number | 120, 130 |

  About 1,600 lines and 1,100 of tests. No row of a build changes.
- **Documents,** with their commits: `docs/world-history.md`, a part "Play a campaign", and
  its lines on the export's political map (7); `schemas/README.md` (2, 7); the data
  model's campaign section (2); the limit in LW-B10 (4); a dated section in ADR-0173 with
  three refinements: a day is fixed by the build and is written down when it passes, not
  ten years ahead; a change that names no event holds after its century's last day; the
  party's place does not change what it knows.
- **Tests:** `tests/history_campaign_world.py`, a fixture on top of
  `history_knowledge_world.py`: a war of six days that takes a town of A for B with a sack
  and a court's move, a house that falls and its successor without days, a kingdom with
  its first house, a change without an event, a town founded inside the century, a
  capital in two kingdoms at once, a partition that names a later kingdom.
  `test_history_event_days.py`, `test_history_campaign.py` (files, commands, errors),
  `test_history_forecast.py` (edits, cut, contradictions),
  `test_history_campaign_readers.py` (pages, search, knowledge, map, export). New cases in
  `test_history_player_twin.py`.
- **Gate:**
  - **the siege test:** with the war two days ahead, `--shift +20` and `advance +10`: in
    the build the town has fallen, in the campaign it has not. `forecast` says the war
    begins in 12 days; the town's page, the map at its node and `find --at` name the old
    holder. 18 days later the page and the map name the new one, `find --at` both with
    their days, and `forecast` no longer lists the war;
  - **21 days:** `+21` and three times `+7` give equal bytes of `campaign.json`,
    `forecast.jsonl`, `now.md` and `pages/`, with and without the edit;
  - **one state:** at 200 random dates, without edits, with one war shifted and with one
    cancelled, page, map and player export name the same holder of every town both may
    know; the same with the rows of every file shuffled;
  - days: rules 1 and 2 on hand-made rows; no event before the end of a cause or the
    beginning of a thing it names where the build had them in order; the same rows give
    the same days twice;
  - an event that spans the present is under way; a shifted one stands at its new date
    and a cancelled one nowhere; `--restore` gives back the bytes from before the edit;
  - a shift later than an effect, a cancelled cause and a kingdom begun after its raid
    are each listed once; a pair the build had out of order is not;
  - a cancelled kingdom takes the rows that name it, and pages, index and export are
    written without error;
  - a change without an event is unseen on the last day but one of its century and seen
    on its last;
  - a shift across a century's turn: page and map agree before, between and after;
  - **the players notice nothing ahead:** a campaign with an event of the future shifted
    exports the same bytes as one without; after the present passes the earlier of the
    two dates, the first difference is that event;
  - a rumour of 2612 exported to an observer of 2650 reads "in the 27th century"; an
    event of 2699 is absent;
  - every error above; the build's files have the same hashes after every command;
  - on the rehearsal build, under the guard: seconds and memory of `new`, `advance +21`,
    `pages --near`, `find` and opening the map, in the commit messages. `advance` over 30
    seconds or 3 GB is reported before going on;
  - commit 6: the app's map of a campaign before and after the town falls, looked at;
  - `ruff`, `pyright`, the fast tier and the files named under Tests.
- **Left to LW-G3:** the journal, what an export gave, `use`, `check`,
  the hash of the campaign, and continuing a build. The last waits for rules R1 to R7 of
  the eleventh reading: until then a campaign plays on the build it began with.
- **Left to LW-F2:** nothing. Its section stays folded into this one.
- **Leave out,** on purpose: a command for `now.md` (every change writes it); moving the
  end or the outcome of an event under way; an undo of `advance`; days in `find --at`;
  the calendar of the table as a setting (`now.md` shows that of the place); a mark for
  the party on the map; editing in the app; a check of the season of a shifted war;
  repairs of what no longer fits.

### For the owner

The owner decided the second on 2026-12-30, as recommended. The section assumes the
recommendation of the others.

1. **A war already under way** cannot be moved or called off: the package refuses what
   has begun. *Recommended:* so for the trial. If the first session asks for "the siege
   holds ten days longer", an `ends` beside `start` in the line is the next small change.
2. **The game master's pages stop at the present** too; the future stands in `forecast`
   and `now.md` only. *Decided:* so, and a page can be read out without care.
3. **Where a campaign begins in its century.** On a century's last day every change that
   names no event comes at once: about 6,900 in the large build's last. *Recommended:* begin in
   the first twenty years of a century, so play does not cross that day and about eighty
   years of forecast lie ahead.
4. **The first campaign is a trial** on the rehearsal build and is thrown away.
   *Recommended,* because a rebuilt world cannot take a campaign over before LW-G3's
   second step.

## LW-G3: Campaign, reveal and freeze

- **Status:** the first step done (2027-01-01; the gate's numbers are in the messages of its
  commits), the second design first.
- **Two steps:**
  1. **[What was shown](#step-1-what-was-shown):** the game master's journal of what the party
     was told, where it has been, and what the players' version gave, each kept as an account
     with its day. After LW-G0 and LW-E1. Tellings join it once LW-G2 is built; it does not
     wait for them.
  2. **[A rebuild of a world in play](#step-2-a-rebuild-of-a-world-in-play),** after LW-F3,
     LW-D3 and the rules R1 to R7 of the
     [eleventh reading](../../../research/reviews/2026-12-21-development-review-eleventh-reading.md).
     Whether it is a check against the record with waivers
     [awaits the owner](../README.md#what-is-not-decided). Until then no build is continued
     from a campaign's present.
- **Read:** [ADR-0167](../../../adr/0167-a-campaign-freezes-what-was-shown.md),
  [ADR-0165](../../../adr/0165-names-are-looked-up-by-identity.md);
  [data model](../data-model.md#campaign); LW-G0 and LW-G1 above, the
  [kept cards](#where-cards-live) of LW-G6; for step 2 also LW-A3, LW-D2, LW-D3, LW-E1 and
  LW-F3.

### Step 1: what was shown

What the players know today is worked out anew at every export, from their homes, the date and
the formula of LW-G1. So a thing the game master told them is in no file, and a thing the last
version gave can be gone from the next. This step keeps both, as **accounts**. An account is
what the party learned of one thing on one day, as text with its day and, where there is one,
its speaker. It is written once and then kept word for word.

What it promises:

1. **What the party was told or saw stays** in the players' version, as it was told, with its
   day. No later event, setting, home or version of the tool changes a word of it.
2. **It tells nothing that came later.** What has changed since shows only where the people of
   the homes would hear of it (LW-G1), or in a later account.
3. **What a version gave is not taken back.** A thing the next one would no longer give, or
   give at a lower level, keeps what the last one said of it, as an account.
4. **A name the players have had stays** ([how](#what-the-tool-keeps)).

**What it is for, measured** on the reference world (23,400 towns, twelve homes, a campaign
begun on day 81 of 1001). A home's people know of 500 to 2,500 things. By the formula alone the
players' version loses few of them while time passes: 2 in the first year, 4 in three and 12 in
ten (medians; 2.9 % at most). So in a game of a few years most of the step's worth is in what the
formula does not know of at all: what the game master tells and where the party goes. Next comes
the safety against other homes, other settings and a new version of the tool.

**Why beside the formula's version and not in it.** Raising the level of what was told, so that
the formula's rows, pages and map take it in, was tried on the written world of the tests. A
town told of on day 90 was then named by later events that until then had happened "at a town".
Its page had one holder in the text and another in the timeline, and its kingdom had two
capitals. Each needs a rule of its own, and a rule forgotten is a leak. Texts with a day do not
contradict what came later. They also need no copy of the build's rows, and they outlast the
build.

#### The journal

`journal.toml` in the campaign folder is written by the game master, as the cards are, and no
command changes it. An entry is what was told at the table on a day:

```toml
[[entry]]
day = "2901/113"
about = "Fearbridge"
by = "a carter at the inn"
words = "Nobody has seen the lord of Fearbridge since the harvest."
note = "True: he is held in the mill."

[[entry]]
day = "2901/115"
about = ["Wond", "event-hbkspnpd2dpe"]
level = "detailed"
by = "the abbey's chronicle"

[[entry]]
day = "2901/118"
words = "We burned the mill at Fearbridge."
map = "local"
at = [58.38, 24.98]
```

| Key | Holds | Without it |
|---|---|---|
| `day` | the day it was told | refused |
| `about` | what it tells of: one or a list, each a name or an identity, also one of the players' version | the entry stands in the journal alone |
| `level` | how much the tool tells of it: `rumour`, `known` or `detailed` | `rumour` with `words`, `known` without |
| `words` | what they were told, word for word | |
| `by` | who said it, in free words | |
| `card` | a card of `cards.jsonl`, by its id, as it is kept in the town the party was in that day: its title and scene are the words, where `words` gives no others | |
| `map` | a map they were shown: `local`, `province` or `region`, about `at` or, without it, each thing of `about` | no map |
| `km` | its radius, at most 60, 300 and 1,200 | 10, 100 and 300 |
| `note` | for the game master; no file of the players holds it | |

An entry needs one of `about`, `words`, `card` and `map`. What the party did is an entry with
words. It changes nothing in the world: an entry that acts comes with step 2.

- **An entry of a day still to come waits** until `advance` reaches it, so the evening can be
  written down first. One before the campaign began is refused: what the party knew before
  play is told on the first day.
- **The journal is the game master's.** An entry changed or taken out is changed or gone in the
  next version. The promises are about the tool.
- **A fault** in the file (no TOML, an unknown key, a day the year does not have) is refused
  with its entry's number and day by every command that reads it, as with cards. A name that
  fits nothing is no fault: the entry is listed under "Not understood", its words are given,
  and only that name of it does nothing.

**Which thing a name means.** The text of `about` is looked up as it stands, capitals aside,
among the names that things begun by the entry's day bore on that day, for the game master or
for the party's people; then among the residents of the town the party was in, the first 400
as for cards. If it is no name, its first word may be a kind: "kingdom Wond".

- Of several of one kind the nearest to where the party was that day is meant, and the distance
  is printed. In the rehearsal build no two towns within 1,000 km share a name, though 43 % of
  the 107,223 have a namesake within 3,000 km.
- Of several kinds (941 of 58,622 names), or without a place to be near by, none is taken until
  the entry gives the kind or the identity.
- An event has a title and no name, so it is given by its identity. `advance`, `find` and the
  head of its page say it.
- What a name was found to mean is kept with the account and with where the party was, so a later
  move of the party does not turn it to another thing. Another day or another word in the entry
  looks again, and so does a correction of where the party was that day: on the day of arrival
  `advance` comes before `place`.
- A resident an entry told of is found again by name or identity from any town and after his
  death, as the residents of the first 400 are only those of the town the party is in.

#### Where the party was

`campaign.json` gets two optional keys that `place` writes: `since`, the day the party came to
its present `place`, and `been`, the places before it: `[{"place": …, "since": …, "until": …}]`.
Without them the party has stood at `place` since the campaign began; one that has moved before
this step gets its earlier places by hand.

`place` is given on arrival, after the days of the journey have passed, and takes `--left
YEAR/DAY`, the day the party set out. The days between belong to no stay. Without `--left` the
last stay ends on the present day; the command prints it from day to day and names the option. A
second `place` on one day corrects the first: the place left at once does not count, and the
command says so.

A stay in a town makes one account: of the town at `known` as it stood on the last day of the
stay, and below it, by day, the events that began, ended or went on there in that time. An event
is there when it is placed at the town or names it among its participants. A stay also shows a
local map of 10 km. One at a position shows the map alone.

#### What an account says

| Level | Of a town, a kingdom, a house, a resident | Of an event |
|---|---|---|
| `rumour` | its name and kind | its kind, one participant, its century |
| `known` | its page as the players' version of that day would have it, if they had known the thing: the opening sentences and the box | the same: when to the decade, where, who |
| `detailed` | also its past, and the events its page lists on that day | also its days, its causes and what it did |

- **It is worked out from the world of its day** and nothing later: the campaign's rows cut at
  that day (`forecast.cut`), each event as far as it had come (`so_far`), names as they were.
  Whatever a fact or an event of that day names is named, but secrets. Then the
  [cuts of LW-G1](#what-each-level-shows) and the page writer make the text, as they do for the
  whole version. Beside the rows that touch the thing the writer gets the towns that stood within
  100 km, by which it tells a place without a town, and the towns' size bands, by which it orders
  and cuts its lists. The owner's text for players is told as in LW-G1.
- **It tells no secret.** Secret is what has a secrecy of 0.5 or more on that day, by LW-G1's
  tables, settings and `knowledge` effects. A fact that is secret, or that names a secret thing,
  is left out. In an event a secret thing stands as its kind, "an order", as it does in the
  version now. An event kept at rumour (0.5 to 0.8), such as an earthquake that a god sent, is
  told by its kind and day alone; one that is hidden is not told. An entry that names a secret
  thing or event itself is the game master's word, and tells it. A secret fact can only be told
  in words.
- **Of a resident** it gives name, age, trade, family and town. Residents are worked out by
  formula and are in no other file, so the account is what keeps them. What a campaign moves or
  cancels changes nobody who lives before the day it changes: the town's size follows the build's
  events up to there, and the difference fades until the next snapshot. Two builds that differ
  later can list other residents, as the sizes at their snapshots differ. That a resident once
  shown keeps its place in the town's list when the formula changes, and has a page of its own
  for the game master, is LW-D3's.
- **The text is kept as Markdown** with links to the opaque pages of the version. Where it is
  written out, a link without a page becomes plain words.

#### The players' version

The formula's version is made as today, from the formula alone: **no row, name, page, border or
list of it changes because something was told.** The accounts are laid beside it:

- **On the page of a thing** a section "What you have learned", the latest first: day, speaker,
  words, and the account. A thing the formula does not give has a page with its kind, the name
  its latest account has, and this section only.
- **`pages/journal.md`:** the entries and stays by day, and all things they gave accounts of. What
  only an earlier version told, which can be thousands of things after a change of the home, is
  listed in `pages/before.md`.
- **`accounts.jsonl`:** the same for other programs: `{id, kind, name, day, source, level, by,
  words, text}`, of a stay also `since` and of a town `band`, with opaque identities; `source` is `entry`, `stay` or `version`.
- **On the map** a town with an account at `known` or above is a point, called as its page is: by
  the formula where that gives the town, else by the latest account. Its size band is that of the
  snapshots before that day; a town that none of them holds is taken as a middling one, as on the
  map of the campaign. The known land is the formula's, today's and that of the last version, with
  50 km about each such place, the maps shown and 10 km about each place the party stayed at,
  which go to `area` with their level. What is known only from accounts stands in an array of its own, so that it goes when its
  entry does. Borders and their colours are the formula's alone.
- **In the search** a thing with accounts is found by its name, with their texts.

**What the last version gave.** `campaign export` keeps the version it wrote as `last.player/` in
the campaign, without the search index: about 15 MB for the rehearsal build. The next export reads
from it which rows it held at which level. For each that the formula now gives lower or not at
all, the text of its old page, without the section on accounts, becomes an account of the source
`version`, with the date of that version. An account of the source `version` that the last version
held stays until the formula gives the thing at that level again. An account of a stay that it held
stays as well when the stay is corrected and the campaign has none of that stay any more. What a
version says of a thing that it knows as well as before follows the present, as today.

- **After the present was put back by hand** a last version of a later day no longer counts, but
  its accounts of days up to the present do. Its land does not, as it is not kept by day; the 50 km
  about a town with an account are there all the same.
- **An export that was not given out** is undone by putting the folder of the version before it in
  the place of `last.player/`. Every file is read only when it is the one the manifest names, so a
  mixture of two versions is refused.
- **It is replaced whole:** the copy is finished beside it, the one before is set aside, the copy
  takes its place, and only then the one before goes. A run that is ended at any step leaves a whole
  one, which the next command finds. When the place cannot be changed, as while another program has
  a file of it open, the one before stays and the export says that it was not counted as given.
- **It is kept last,** with `shown.jsonl`, after the version has passed the leak check. A refused
  export and a preview change nothing in the campaign.

**When nobody is left in any home** the formula's part stands still at the last day somebody was
(LW-G0). Accounts of later days are added all the same.

**The leak check** learns three things: an identity with an account is one of the version's; an
account's text, words and speaker are given as they are, like the owner's text for players, so the
names in them are not looked for elsewhere either; and an account may tell what is hidden from the
formula's part. `note`, and of a card its truth, its delay, its ends and its notes, never reach
the code that writes the version.

#### What the tool keeps

`shown.jsonl` is written by the tool alone, sorted, as one of the files that are replaced
together:

```json
{"account": {"day": "2901/113", "about": "Fearbridge", "level": "rumour"}, "here": "town-…", "id": "town-…", "name": "Fearbridge", "text": "…"}
{"account": {"place": "town-…", "since": "2901/81", "until": "2901/113"}, "id": "town-…", "name": "Derirwick", "text": "…", "band": 0}
{"account": {"day": "2901/118", "card": "the-moved-stone"}, "title": "The moved stone", "text": "…"}
```

- **An account** for each thing of each entry and for each stay, keyed by what is written there.
  It is made by the first command after the entry and then only read. The stay that goes on has
  none yet: an export tells it as of the present, and it is kept once the party has left. A key
  that no entry or stay has any more is dropped with its account.
- **`here`** is where the party was when the name was looked up: a town's identity or
  `[longitude, latitude]`. An account whose `here` is no longer so is made again.
- **The words of a card** are kept in the same way, so a card dropped and offered again later
  does not change them.
- **An account of a day after the present,** when that was put back by hand, is dropped and made
  again when the day comes.

`place`, `advance`, `journal`, `export`, `history pages` and `history know` read the journal and
make the accounts that are missing, so they are made close to the evening and not only at the next export. An account of an
earlier day is made from the world of that day all the same. The caches of a campaign do not
count the journal: a new entry does not make the search index anew, which takes a minute on the
rehearsal build.

**Names** need nothing yet. The build is pinned and holds the sound sets, so a formula's name
changes only when the rule in `pipeline/names.py` does. The accounts and `last.player/` hold
every name the players have had. The first change of that rule after a real campaign has begun
brings with it that those names win over the formula's, for the players and the game master
alike; `src/map_maker/history/AGENTS.md` gets this as a rule.

#### Commands

| Command | What it does and prints |
|---|---|
| `campaign journal DIR` | Every entry by day: what each name was taken for, with kind, distance and identity, and its account; the stays; entries that wait; "Not understood" with the reason |
| `campaign export DIR --output OUT [--preview]` | As now, with the accounts. Prints how many things of each kind are new to the players since the last version, the ten of most importance by name, and how many it kept from the last. `--preview` writes the version and leaves `last.player/` alone, for a look before giving it out |
| `campaign place DIR … [--left YEAR/DAY]` | As now; the place left goes to `been`, and the stay there gets its account |
| `campaign advance DIR …` | As now; also the entries it has reached |
| `history know DIR ROW` | As now, and below the formula's terms the accounts there are of the row |

There is no `reveal`, `freeze` or `log`: an entry is all three. For the game master `now.md`
gets the last five entries with their notes, and a page the section "Told to the players" with
accounts and notes, as they were when it was written.

#### Worked by hand

On the written world of the tests. The party's home is the island city Thaw, 11,665 km from the
town of Mill, which its people do not know. Mill belongs to Asterland, whose court sits there. In
a war from day 98 to 104 Mill passes to Brann, and Brann's court moves there. An entry of day 90
is about Mill, without words. The version is of day 210. The texts are those the page writer
gives:

| On Mill's page | |
|---|---|
| day 90 | "Founded in the 30s, about 30, Mill is a town. It is held by Asterland. The court of Asterland sits here. It still stands." |
| the same in a twin world where the war is cancelled | equal in every byte |
| with a second entry of day 110, above it | "… It is held by Brann. The court of Brann sits here. It still stands." |

The formula tells at Thaw that Brann moved its court "in the 2nd century", but not where to. The
page of that event goes on saying no more, whatever the journal holds about Mill. An entry of day
99 about the war reads "War broke out between Brann and Asterland", until "still under way", also
after its end. The war's page says above it what Thaw knows today: "Asterland fell to Brann".

#### Building it

- **Code:**
  - `history/domain/journal.py`: entries, stays, accounts and what each checks of itself.
  - `history/adapters/journal_files.py`: `journal.toml` read and checked, beside
    `card_files.py`; `campaign_files.py`: `been` and `shown.jsonl`, through `_replace`.
  - `history/pipeline/accounts.py`: which thing a name means; the text of a thing on a day, from
    the rows that touch it, by the cuts and the page writer there are.
  - `adapters/player_export.py` and `adapters/pages.py`: accounts on pages, `journal.md`,
    `accounts.jsonl`, the leak check. `pipeline/player.py`: points and land of what was shown;
    `adapters/overlays.py`: their names, from `accounts.jsonl`, since `names.jsonl` stays the
    formula's.
  - `history/application/campaign.py`, `knowledge.py` and the commands; the schemas
    `campaign-v1` and `player-v1`.
- **Commits,** each with its tests and schema:
  1. the journal and the stays: files, names found, `campaign journal`;
  2. accounts;
  3. the players' version with them, the map and the search;
  4. the last version as a floor, `--preview`, what is new;
  5. the game master's pages, `now.md`, `know`; the guides, the plan and a run on the rehearsal
     build.
- **Tests:** `test_history_journal.py`, `test_history_accounts.py`, `test_history_learned.py` and
  `test_history_last_version.py` (new), and cases in `test_history_campaign_readers.py`.
- **Gate:**
  - **Nothing later shows.** An account is equal in every byte in twin worlds that differ only
    after its day: its town falls, is renamed, is deserted, loses the court; its war ends; a
    kingdom it will name begins. The same for a stay and its last day.
  - **The formula's part is untouched.** With and without a journal of twenty entries the
    version's `centuries/`, `names.jsonl` and `calendars.json` and the borders in
    `present/state.npz` are equal in every byte, and its pages but for the new section.
  - **Nothing goes.** After an export: other homes, another party, other settings of LW-G1,
    fifty years more. Every thing and event of the last version is in the next at its level or
    has its text as an account; a second such change keeps the first text and day. With another
    sentence template in a test no word of an account changes.
  - **No secret comes along:** a secret cult seated in the visited town, a feud there that names
    it, a plot, a secret membership and the god behind an earthquake are absent at every level;
    a plot that an entry names is there. No
    note, truth, delay or end of a card is in any file of the version, searched for by its text.
  - three steps of seven days and one of 21, the entries between them, give the same files;
    exporting twice gives the same version;
  - a name of two things takes the nearest and keeps it when the party moves; two kinds are
    refused until one is written; a renamed town is found by the name of the entry's day;
  - with nobody left in any home, an entry of a later day is in the version;
  - a shown town is drawn on the app's map with its name; land shown by an entry goes with it;
  - the present put back over a version and a stay loses no account of an earlier day and keeps
    none of a later one;
  - `--preview` leaves every file of the campaign as it was; a campaign of LW-G0 opens without
    the new files;
  - the files of the build are unchanged by every command; every fault above is one line;
  - on the rehearsal build, under the guard, in the commit messages: with no account to make,
    `advance +21` and `campaign export` at most a quarter above their times before the step
    (38 s since LW-G6, and 76 s); with
    ten entries of five days to make, `campaign journal` within 60 s; all within 3.5 GiB; the
    ten accounts and their pages read by a person;
  - `ruff`, `pyright`, the fast tier and the files named under Tests.
- **Left to step 2:** entries that act on the world, `use`, `check`. **To LW-G2:** tellings with
  an error in them, which become accounts; an entry can already hold one in words. **To LW-G5:**
  the map data of the areas shown, which `been` and the journal name. **To LW-D3:** shown
  residents in the lists of their towns, offices.
- **Leave out:** several parties, or players who know different things; the way between two
  places; borders as of an earlier day; editing the journal by command or in the app; keeping
  how a rumour the players still have was worded before.

#### For the owner

Decided on 2026-12-31: each as recommended.

1. **A file or commands?** You write what you told into `journal.toml`, as you do with your
   cards. The other way is a command per entry, with identities or quoted sentences on the
   command line. *Recommended:* the file. It can be written during the evening, read back and
   corrected.
2. **What was told stands still, with its day.** The page of Fearbridge says "Day 113, a carter at
   the inn: …" and stays so when the town falls. What they hear later stands above it.
   *Recommended:* so.
3. **A visit tells by itself.** Every town the party stays in gets an account of what it is and
   what went on there in those days, without secrets. *Recommended:* so; only what is special
   needs an entry.
4. **What an export gave is not taken back** by a change of the tool or of the homes, so an export
   is no longer a harmless look: `--preview` is for that. One made by mistake is undone by copying
   the version before it over `last.player/`. *Recommended:* so. What you take out of the
   journal is gone from the next version.
5. **What the party does changes nothing yet.** A burned mill stands in the journal; the world
   goes on as built until step 2. *Recommended:* so.
6. **From the first real game on** the files of a campaign and of the build it plays on must
   stay readable by every later version of the tool, which today changes its formats freely.
   *Recommended:* this begins when you say that a campaign is the real one, not with a trial.

### Step 2: a rebuild of a world in play

Design first. What is written here was laid down on 2026-11-19 and holds but where step 1
changed it; the pass that designs the step works it out against the rules of the eleventh
reading. The principle: **nothing dated at or before the present changes.** The past is copied,
the acts of the party are imposed, and only rows after the present are new. The accounts of step 1
are texts of the campaign: the players' version needs nothing of the old build for them.

**What it adds to the campaign:**

- entries of the journal that act: an `event` in the scenario's shape, `strength = "must"`,
  with effects that reach only rows after the present, and the effects of a played card's end;
- `campaign use DIR BUILD`: points the campaign at another build of the same planet and keeps the
  earlier one in `builds` with its hash and the present when it was left;
- `campaign check DIR BUILD`: works every account and every thing of `last.player/` out twice with
  the tool of that day, on the campaign's build and on the other, and lists those that differ,
  beside the text the players have. A change of the tool's wording alone is not listed. Also lines
  of `forecast.jsonl` whose event the build no longer has (they stay and do nothing), acts not yet
  in the build, and the contradictions of the forecast. It serves both ways the owner may decide:
  a continued build, where the list must be empty, and a build made anew, where each line is
  mended or waived.

**The campaign's hash** is the SHA-256 of the hashes of `campaign.json`, `forecast.jsonl`,
`journal.toml` and `shown.jsonl`, in that order; a file that is not there counts as an empty one.
It is written into a continued build and into the campaign's `player-secrets/`, never into a
player export: it would change with an edit of the future, which players must not notice.

**Left for the pass to decide:** whether residents and offices that were shown (LW-D3) are copied
into the campaign as rows with `origin: "stored"`. If so, a copied row replaces the formula's of
that identity everywhere, and a copied `holds` fact wins for its span: formula tenures that
overlap it end at its start and resume at its end with the formula's next holder.

**Continuing with a campaign:** `map-maker history continue BUILD --scenario FILE
--campaign DIR --output NEW`, LW-F3's command with a new option. Let S be the last snapshot at
or before the present P, and S′ the next.

- The build continues from S: centuries up to S are copied as data.
- A change of the scenario that takes effect before S is refused. A setting changed for
  the rest of the history is written as an override from the present. A change
  dated from S to P acts only after P, because everything up to P is imposed.
- **Imposed rows:** every row dated after S and at or before P **as the campaign has it**:
  with the forecast's date, without the cancelled, and with the names of things not yet
  begun taken out; and the entries that act. They are written to `imposed.jsonl` in NEW,
  hashed in its manifest beside the parent and the campaign's hash, and keep their own
  identities.

What this asks of the step of the century from S to S′:

1. Each rule first applies the imposed rows of its kinds through their levers, as LW-E1
   applies authored events with a forced outcome, keyed by their own identities.
2. A row a rule generates with the identity of an imposed row is that imposed row,
   never a second one.
3. Every row the step adds is dated after P: the placement of LW-A3 takes P as a lower
   bound, and a new event whose drawn year falls at or before P is drawn again by hash
   inside the years after P. An event whose drawn year is already after P keeps it.
4. The snapshot at S′ is worked out as usual. Values at dates from S to P read the
   snapshot at or before the date, which is S, so they do not change.
5. An edit of the forecast after P is not imposed. The step does not read it; it is
   applied to the new build's rows again if the event is still there.

A cancelled event at or before P must not come back: a row the step generates with its
identity is dropped, as rule 2 drops a second copy.

Then `campaign use DIR NEW`.

**Gate:**

- continuing with the campaign, without acts and with the same scenario, gives the parent's
  hashes;
- after an act at a present inside a century and continuing: every row of the parent dated at
  or before the present is in the child unchanged, the child has no other row dated there but
  the acts, and every row it adds is dated after the present;
- a scenario change taking effect before S is refused;
- after that continue and `use`, `check` lists no account, and the players' version differs only
  by what the act itself adds;
- a build continued from a campaign with one event shifted and passed and one cancelled holds
  the first at its new date and not the second; an edit of an event the new build lacks is
  listed by `check` and harms no reader;
- the campaign's files are unchanged by `history build` and `continue`.

**Leave out:** the map data (LW-G5); several parties; merging campaigns.

### Map data kept with a campaign

The contract with the terrain track for ADR-0167's decision 6; LW-G5 builds it.

- **What is kept:** for an area revealed at map level L, the composed map of every
  level from 1 to L over the area's disc: the fields a theme draws, on world-fixed cells
  of the cubed sphere, never tiles or window pixels.

  | Map level | Mesh spacing | Cell level | Cell (6,000 km planet) | Largest area radius |
  |---|---|---|---|---|
  | 1 region | 5 km | 12 | 2.3 km | 1,200 km |
  | 2 province | 1 km | 15 | 288 m | 300 km |
  | 3 local | 200 m | 17 | 72 m | 60 km |

- **Fields of a cell, 20 bytes before compression:**

  | Field | Type |
  |---|---|
  | elevation with display valleys | float32, m |
  | display valley depth | float16, m |
  | land share | uint8, /255 |
  | water class: none, lake, salt lake, playa, ice | uint8 |
  | volcanic cover, basalt cover | uint8 each, /255 |
  | annual mean temperature | float16, °C |
  | annual precipitation | uint16, mm |
  | rock uplift rate | uint16, µm a year |
  | tree, grass, bare and wetland cover (LW-I1) | uint8 each, /255 |
  | ice surface, in blocks that hold ice | float32, m |

  Rivers are kept as lines on the sphere (unit vectors, float32) with discharge, main
  stem and whether they run dry.
- **Form:** blocks of 256 × 256 cells, `tiles/<level>/<face>/<bi>-<bj>.npz`, each with a
  mask of the cells inside revealed areas; `tiles/index.json` with the planet build's
  hashes, the regional algorithm and level settings at freeze time, and the blocks.
  Where reveals overlap, the first kept cell wins.
- **How a map reads it:** a regional window takes the kept fields of its level's cells
  instead of composing them. Tiles are made only for pixels outside kept cells, and the
  seam is feathered over three cells. Inside, rivers are the kept lines; outside, the
  window's own, cut at the edge. A change of the regional algorithm or the tile
  settings therefore changes nothing in a revealed area. Display shading finer than a
  cell is drawn anew. The planet map comes from the planet build, which never changes.
- **Size,** at an estimated 10 bytes a cell after compression (LW-G5 measures it):

  | Revealed area | Cells | Compressed |
  |---|---|---|
  | a town's surroundings, 10 km, local | 76,000 | about 1 MB |
  | the home's region, 300 km, region | 63,000 | about 0.6 MB |
  | a province map, 100 km | 454,000 | about 4.5 MB |
  | a region map, 600 km | 252,000 | about 2.5 MB |
  | a region map at the cap, 1,200 km | 1,010,000 | about 10 MB |

  Fifty towns, twenty provinces and five 600 km regions take about 150 MB.
- **Terrain modules that change:** `terrain/adapters/frozen_terrain.py` (new: blocks,
  writing, reading, sampling); `terrain/pipeline/planet_grid.py` (a position's cell and
  block at a level); `terrain/application/planet_region.py` (`region_window` and
  `build_region` take kept data); `terrain/adapters/planet_region.py` (`compose_window`
  pastes kept fields and lines); `terrain/planet_ui.py` (the zoom reads a campaign's
  map data); `cli.py` (`world region --frozen DIR`, DIR being the campaign folder).

## LW-G4: Hooks and prophecies

- **Status:** folded: hooks into [LW-G6](#lw-g6-local-events), prophecies into
  [LW-G7](#lw-g7-legends). What this section asks is settled in their design passes.
- **Settle:** hooks as cards that come with the tool (LW-G6), from what is open at
  the present: a disputed throne, a client about to rise, a town on a raid's way,
  heirs of a fallen house, refugees; ranked by nearness to the party. A prophecy as
  the telling of an event of the forecast (ADR-0173) or of a future authored event.
- **Gate of the build:** every hook names the rows it comes from; a prophecy never
  shows the true date and place together.
- **Leave out:** plots written as stories.

## LW-G5: Map data kept with a campaign

- **After:** LW-G3, LW-I1.
- **Read:** [the contract](#map-data-kept-with-a-campaign);
  [ADR-0086](../../../adr/0086-regional-planet-detail-from-blended-tiles.md),
  [ADR-0088](../../../adr/0088-nested-regional-detail-levels.md),
  [ADR-0112](../../../adr/0112-regional-waters-on-sphere-cells.md),
  [ADR-0113](../../../adr/0113-regional-tiles-on-world-fixed-nodes.md); the terrain
  `AGENTS.md`; `application/planet_region.py`, `adapters/planet_region.py`
  (`RegionWindow`, `compose_window`, `TileStore`), `pipeline/planet_grid.py`,
  `pipeline/planet_cover.py`.
- **Build:** the terrain modules of the contract; a freezer in terrain's application
  layer that composes the windows of an area level by level, at about one pixel per
  cell, and writes their fields, quantised as in the contract, and river lines into
  blocks, leaving cells already kept as they are; a command of its own calls it with the
  campaign's `tiles/` for the maps its journal and its stays show and the homes' region;
  `world region --frozen DIR`;
  the World tab's zoom with a campaign's map data; the planet guide.
- **Gate:**
  - with the regional algorithm identifier changed in a test, a window over a revealed
    area gives the kept fields at cell centres and the kept river lines exactly;
  - with unchanged algorithms, a window half over a revealed area matches a fresh one
    at cell centres away from the seam: elevation within 0.5 m RMS, and drawn at a
    pixel of at least a cell, 99 % of river pixels within 1.5 pixels;
  - a window wholly inside a revealed area makes no tile;
  - a second reveal over a kept area, after an algorithm change, leaves the kept cells
    unchanged;
  - blocks of another planet build are refused;
  - the size of a local, a province and a region reveal on Aethelara is measured and
    written into the data model;
  - the zoom with a campaign is inspected in the running app.
- **Leave out:** the planet map, which never changes; display shading finer than a
  cell; battle maps (LW-I10).

## LW-G6: Local events

- **Status:** done (2026-12-30; the gate's numbers are in the messages of its commits).
  **After:** LW-G0, and the [module of tests](k-shaping-tools.md#lw-k1-finder), which is
  commit 1. Takes in hooks (LW-G4).
- **Read:** [ADR-0174](../../../adr/0174-local-events-are-cards-offered-where-they-fit.md);
  LW-G0 above. In `history/`: `application/reading.py`, `pipeline/now.py`,
  `adapters/campaign_files.py`, `domain/chance.py`, `pipeline/residents.py` and
  `trades.py`. The first library and the prototype: `artifacts/research-notes/living-world-g6/`.
- **Why:** the history records large events only. Around a quiet town nearly everything on
  the page of the world now lies 1,000 km away or more. A table needs a person at the door
  who wants something by a certain day.
- **Found,** on the rehearsal build v70 (3.2 million nodes) at 2901, day 111:
  - 99,807 towns stand and half have fewer than 334 people; the next town is 13 km away. So
    most towns are villages, and "the next village" is a real town. No villages are made up;
  - circumstances differ enough to ask for: another kingdom's town lies within 40 km of 26
    of 100 towns, another faith's of 4.5; 5 passed to another kingdom within five years;
    2 keep another faith than their court; 30 lie in a long drought or cold spell;
  - the tests of 66 cards on all towns take 1.3 s, and all offers of the world on a day 5 s.
    One page needs only the towns near it (2.4 s, the same offers), and later the finder all.
    So offers are worked out when asked for and nothing is stored;
  - the first rule tried drew towns that are neighbours *at one moment* apart. Within 30 km the
    same card then came four times a year in four towns. Kept apart over the whole `rest`, it
    comes about twice.

### A card

A card is a table in a TOML file, one file a subject. TOML and not JSON, because a card is
prose written by hand: comments, no commas between fields, Python reads it. The tool never
writes one.

```toml
[[card]]
id = "card-water-held-back"
title = "Upstream"
about = ["water", "neighbours"]
tests = {river = [0.05, 30], wet = [0, 0.7], next = 18}
who.miller = {as = ["miller", "farmer"], age = [30, 75]}
who.hot = {as = ["farmer", "blacksmith", "labourer"], age = [18, 35], not_kin = "miller"}
scene = "The stream at {town} has dropped by a hand's breadth a day. {next}, {next.km} km to the {next.way}, has thrown a bank of stakes and clay across it. {hot} is counting who owns a spade and who owns a spear."
asks = "{miller} wants someone to go to {next} and talk before {hot.first} goes there with twenty others."
truth = ["{next} asked first. The letter reached {town} and {miller.first} kept it to {miller.themself}.", "…"]
delay = "On {end} the bank is broken at night. The wave takes a child at the ford."
ends = [
    {when = "The water is shared by days", then = "both places name the party as witnesses"},
    {when = "The letter is found", then = "the mill gets a new miller", truth = 1},
]
```

| Field | Meaning |
|---|---|
| `id`, `title` | `card-` and words; the heading |
| `about` | one to three of `water land weather season trade law faith family crime neighbours war custom uncanny`; the first is its subject |
| `tests` | the [tests](k-shaping-tools.md#the-tests) that must all hold; `any = [{…}, …]` and `not = {…}` join others |
| `on` | an event of the record brings it: `{kinds, km = [0, 80], days = [3, 90]}`: to towns at that distance, from the third to the ninetieth day after its first day; negative days come before it. `of = "town"` instead of `km`: the towns that passed to another kingdom by it; `of = "kingdom"`: the towns of the kingdoms it names |
| `season` | neighbouring eighths of a year, 45 days each, from `early summer`, which ends at midsummer, to `late spring`; or `rains` or `dry`, 120 days round the middle of the wetter or drier half. South of the equator half a year later |
| `lasts` | days an offer stands; 90 unless given |
| `rest`, `apart` | for so many years no second town within so many km has it, nor the same one again; 1 year, 20 km |
| `stops` | it goes round this many towns, `lasts` days in each |
| `who` | its persons, below |
| `pick` | words of which one is drawn |
| `scene`, `asks` | what the party meets; who wants what of it |
| `truth` | what is behind it, one of several, for the game master |
| `delay` | what happens if nobody acts, with `{end}` in it |
| `ends` | what the party may bring about and what follows. With `truth = 2` it belongs to the second truth and shows with it only |

An end may have `effects`, in the shape of an authored event's (ADR-0162; `belief`,
`harvest`, `people`, `relation`, `strength`). A card names no target: it is the town, or a
circle of `km` round it.

**There is no weight.** How many towns a card fits is its rarity, and the rare one is shown
first.

**Slots.** Always there: `{town} {faith} {next} {end}`; `{kingdom} {house} {court}` with a test
that holds in a kingdom only (eight towns of a thousand lie in none). A test
binds what it found (`border`: `{over}`, `{neighbour}`), an event `{event}`, a round
`{before}` and `{after}`: the capital before the first and after the last stop. A town has
`.km` and `.way`, an event or a trouble `.years .year .km .town`. A person has `.first
.family .age .trade .child .person`, `.they .them .their .themself`, and these with a
capital. A person's first mention gives the full name, with the office if it has one, later
ones the first name. "a" becomes "an" before a name that asks for it.

**Reading a card checks it.** Refused, with file, card and reason: an unknown field, test,
kind or trade; a slot that nothing binds in every branch of `any`; `delay` without `{end}`;
an end for a truth that is not there; two cards of one source with one `id`.

### Persons

`who.miller = {as = […], age = [30, 75]}` takes a resident of the town (LW-D2) of the first
trade in the list that somebody has; `any` is every trade. `woman = true`, `kin = "other"`,
`younger = true` (a child's age below that kin) and `not_kin = "other"` narrow it. The draw
is a hash of person, card, part and turn. If a part finds nobody, the card is not offered.

**Offices** (`reeve priest warden judge captain steward`) have no holders before LW-D3. Until
then a resident who was 30 to 67 when the term of eight years began, no servant, drawn by a
hash of town, office and term. The offices of a card are filled first and take no notice of
`not_kin`; the other parts keep clear of them. So the reeve is the same person in every card
of a town. LW-D3 replaces this one function.

### When and where a card is offered

An offer is worked out from place, day and cards. All draws are `chance` draws of the stage
`history.cards` with salts `cards.phase`, `cards.rest`, `cards.start`, `cards.priority`,
`cards.pick`, `cards.who` and `cards.office`, keyed by town and card.

1. **Turns.** Each card cuts time into turns of `lasts` days, `turn = floor((day + phase) /
   lasts)` with a phase of the card's own. An offer stands for one turn, so it has a first and
   a last day, `{end}`. With `season` there is one turn a year, begun on a day drawn for the
   town inside the season.
2. **Fit.** What a town *is* (its holder, its faith, a border) is asked at the present, so a
   real event changes the offers the same day. What *counts time* (years since, ages) is
   asked at the turn's first day, so nothing flickers. Seldom an offer ends early because a
   neighbour with a higher draw begins to fit (none of 79,324 from one day to the next on the
   rehearsal build).
3. **One town in `rest` years and `apart` km.** `R = ceil(rest / lasts)` turns, both in days,
   make a cycle. Of the towns that fit, a town has the card in a cycle if none within `apart`
   km has a higher draw; the draw is `gumbel + 0.5 ln(people)` for town, card and cycle. It has
   it in one turn of the cycle, always the same, drawn once for town and card. So it comes back
   to a town after `rest` years at the earliest, and no town within `apart` has it in the same
   cycle; in the next cycle, which may begin a day later, another may.

**After an event** (`on`) the event takes the place of the turn: it is offered on the days
the card names, in the towns that rules 2 and 3 leave. In a campaign the events are those of its
forecast, so buyers of oats come ninety days before an army that the game master has
shifted. Where two events bring one card to a town, the later one does. Each event is counted
for itself, so two of them may bring one card to two towns within `apart`.

**A round** (`stops`) begins once in `rest` years, with a phase for each kingdom, in a town that
rule 3 leaves among those of the kingdom. Each next stop is the nearest town of the same kingdom that fits
and was not visited, at least 20 km on and within half of `apart` of the first. With fewer
than three stops there is no round. The stops still to come within 30 km stand on the page
with their day: the game master sees the inquisition three towns off.

**Order.** First what a campaign has pinned, then cards of an event, then rounds, then by
rarity; a subject comes a second time only after every other has come once. Ties go by
`id`.

**A card of the owner's that waits for the party** needs no rule of its own: it is pinned
without a place, below.

### The page and the commands

`now.md` gets a heading after "Here", and with LW-G0's rule names nothing by identity:

```markdown
## Local events (secret)

### The inquiry comes to Fearbridge
*faith, law; until day 135, stop 4 of 8*

Gerria knows one lawful faith, Rogeand, and Thogern is gaining ground beyond Tholdale, 13 km to
the north. So the inquiry goes round the towns: three questioners, a notary and a cage on a cart.
It came from Omham, sits in Fearbridge until day 135 and goes on to Marstead. …

Erwyn Branson has been named, for a book in the wrong hand. She asks the party to take something
to Marstead before the cart gets there: a list of people who must not be at home. The priest Ath
Angaley, who has to sit beside the questioners, asks for nothing and leaves a door open.

- **In truth:** Steash Sirley named Erwyn to settle a private debt, and has been regretting it
  since the cage arrived.
- **If nobody acts:** Sentence is read on day 135. Erwyn goes into the cage, …

…
**Also fits here:** One roof, two altars; Light coin; The toll at the bridge; …

**Within 30 km**
- **Thawick**, 14 km to the south: *Forty buckets a day.* The bucket now strikes stone where it
  used to strike water.

**Coming**
- day 135, **Marstead**, 20 km to the south-west: *The inquiry comes to Marstead.*
- day 165, **Thawick**, 14 km to the south: *The inquiry comes to Thawick.*
```

That is v70 at 2901, day 111, shortened. Up to four offers here in full, without their ends.
Then one line with up to eight more cards that fit here and are not offered, the rarest first:
the game master who wants more pins one. Then up to six offers within 30 km by their first
sentence, no card twice, and how many more; and the next stops of a round.

What is pinned in the town stands first, with its ends, and counts among the four. What is pinned
in other towns has a list of its own, "Pinned elsewhere", nearest first and however far, by its
first sentence and its last day. A card that waits has a line under "Waiting for a place", with
the nearest town it fits. A card with a season, an event or stops has its own time, so for it no
town is named. The names in a card's text are plain words; those of the towns in
the lists link to their pages like the other names of `now.md`. In the wilds, or where nobody
lives any more, no town has anything of its own.

| Command | What it does |
|---|---|
| `history cards SOURCE [--near TOWN,KM \| --near LON,LAT,KM] [--date YEAR/DAY]` | The offers near a place, in the page's order, with `id` and ends. `SOURCE` is a build or a campaign; a campaign gives date, place and 30 km |
| `history cards SOURCE --card ID` | How many towns it fits, and the twenty nearest that have it now, the first in full: how one looks at a new card |
| `campaign cards DIR` | The offers at the party's place and what `cards.jsonl` holds, with `id` |
| `campaign cards DIR --pin ID [--at TOWN]` | Keeps an offer, its words and its days. A card that fits and is not offered can be pinned as well: it stands from today for its `lasts` days. `--force` for one that does not fit, or whose season or round it is not; a card of an event needs its event |
| `campaign cards DIR --pin ID --anywhere` | Waits: pinned in the first town the party reaches where it is offered or fits, at once if it is there already. Each command that changes the campaign looks, since an event may make it fit |
| `campaign cards DIR --dismiss ID [--at TOWN \| --anywhere]` | Not this offer; or not this card in this campaign |
| `campaign cards DIR --played ID [--at TOWN] [--end N] [--note TEXT]` | Keeps it with its outcome: `N` is the number the page gives the end. The card is not offered again in this campaign for ten years. Given again, it puts the end or the note right; what is not given stays |
| `campaign cards DIR --drop ID [--at TOWN \| --anywhere]` | Removes the line |

`--at` is the party's place unless given. A card stands at most once in a town at a time, so
card and town name an offer, and there is one line for each: what was played in a town is pinned
there again only once its line is dropped. `history cards` takes `--cards DIR`, a folder of the
owner's cards in place of the campaign's, to try them. The campaign's own commands do not: the
page of the world now follows from the campaign alone.

A pinned offer stays after its last day, marked "ran out on day 148: nobody acted", until it
is played or dropped: the cost of delay is something the game master then tells.

`cards.jsonl`, one line for each, sorted by day, card and town:

```json
{"about": ["land", "family"], "at": {"day": 111, "precision": "day", "year": 2901}, "card": "card-moved-stone", "end": 1, "ends": {"day": 148, "precision": "day", "year": 2901}, "note": "the stone went back", "state": "played", "town": "town-08wgtaypm33x", "who": {"old": "person-…"}, "words": {"scene": "…"}}
```

`at` is the day it was pinned, dismissed or played, `ends` the offer's last day. `words` holds
the filled text with the ends of its truth, so an edited card, a new version of the tool or a
moved date never changes what was told. A line without `town` is of the card itself: pinned, it
waits; dismissed, it is offered nowhere. The file is there once something is kept
([schema](../../../../schemas/history/campaign-v1.schema.json)). An end's `effects` do nothing and
are not kept: the second step of LW-G3, which makes them act, decides what of them a played
card holds.

**The players' export** reads neither cards nor `cards.jsonl`.

### Where cards live

- The tool's: `src/map_maker/history/cards/*.toml`. The folder is in no fingerprint, so a new
  card makes no build stale.
- The owner's: a folder `cards/` in the campaign, or the one `campaign.json` names in `cards`
  (relative to the campaign, written by hand), so that several campaigns share one. A card with
  the `id` of one of the tool's replaces it. `off = ["card-…"]` at the top of a file switches
  cards off, `off = ["uncanny"]` every card that names the subject in `about`, the owner's too;
  a name that is neither is refused. A file that is wrong refuses every command that writes the
  page.
- The schema `schemas/history/cards-v1.schema.json` checks a parsed file.

### The first library

66 cards, in the notes folder's `cards/`. Each has a scene, one or two persons who want
something, three explanations of which one is drawn, a cost of delay with a date, and three
to five ends. 46 stand by circumstance, 10 in a season, 6 after an event, 4 go round.

| File | Cards |
|---|---|
| `faith` | the inquisition; a shrine shared by two faiths; a preacher at an old stone; a tithe for another god; an image that sweats; a priest who will not leave after the court's conversion |
| `family-and-crime` | a feud and its price; a wedding without a bride; a lost heir who returns; a foundling; fires every ninth night; coffins full of sand; a guest who was in two places |
| `land-and-water` | a moved boundary stone; a failing well; calves gone from the hill; a wood nobody cuts; a slide on the road; water held back upstream; two ferries; a bank in high water; a body in the reeds; a wreck; a bell under water; three locks on a granary; a vote on leaving |
| `neighbours-and-war` | cattle over the border; the night road of the smugglers; a guest who counts wells; the overlord's counters; oath day; taxes paid twice; a burnt street; carts from a sacked town; strangers who buy oats; unpaid soldiers; a new house's coat of arms; a palace without a court; forty petitioners; the last chimney of a deserted town; the first plots |
| `season-and-custom` | no hands for the harvest; snowed in with a body; rains that do not come; a grass fire; a beggar king; two villages walk one boundary; the harvest guest |
| `trade-and-law` | the peace of a fair; light coin; a masterpiece refused; a late pedlar; a miller's thumb; a judge on the road; sanctuary; a missing charter; a garrison without pay; a false toll; a dry quarter |
| `uncanny` | lights in a ruin; a dream that children share; a mountain that smokes; the dead man at supper |
| `lighter` | players who need a king; a barrel race; a gift to be delivered |

### Worked by hand

On the rehearsal build, with 77 as the stage's seed. A day is the number `year × 360 + day − 1`.
Derirwick has 157 people; 22 of the 66 cards fit it.

**Nine calves** on 2901, day 111 (day 1,044,470): `lasts` 40, `rest` one year, so `R = 9`; the
card's phase is 12.

- `turn = floor((1,044,470 + 12) / 40) = 26,112`, the fourth (3) of its cycle 2,901. Derirwick's own
  turn is 3, so this is it: from day 109 to day 149.
- The test `relief = [120]` leaves no other town within 20 km. Nobody has a higher draw.
- On day 112 all figures are the same, and so is the page. On day 149 the offer is gone.

**The other fits** on the same day:

| Card | Its turn of the cycle | Draw, and the best within `apart` | So |
|---|---|---|---|
| A feud | days 139 to 229 | 4.11; Guturton, 16 km: 2.96 | offered from day 139 |
| Two ferries | days 8 to 98 | 2.49; none | was offered, comes again in a year |
| The moved stone | days 193 to 238 | 1.78; Guturton: 1.89 | goes to Guturton this year, in a turn of Guturton's own |
| Lights in a ruin | days 267 to 357 | 1.77; Ronwell, 22 km: 8.11 | goes to Ronwell |

**Derirwick over a year:** day 111 the calves; day 141 the calves, a body in the reeds and a
feud between the Limosons and the Losts, one of whom is the herder of the calves; day 201 the
feud and a false toll; day 291 an heir who returns.

**A real event:** Gerbridge (307 people) passes from Binria to Finria by a conquest on 2930, day
77. From day 79 to day 227 it has its oath day, with Wirn Relgorn, a resident of 52, who will not
kneel. "Paid twice", on the taxes Binria took in advance, fits it as well from then on.

### Building it

- **Build,** in this order, each commit green alone. From commit 4 on it serves for planning,
  from commit 5 on at the table.

| | Commit | Lines, tests |
|---|---|---|
| 1 | `pipeline/places.py`: `Places`, `TESTS`, `ask` ([LW-K1](k-shaping-tools.md#the-tests)); an adapter that reads the planet's fields at the towns' cells; `Reading.recent`, the events of the hundred years before the present | 340, 240 |
| 2 | `domain/cards.py` (a card, its check), `adapters/card_files.py`, `schemas/history/cards-v1.schema.json`, and the library: the files of `cards/` in the notes folder as they are | 230, 150; 66 cards |
| 3 | `pipeline/offers.py`: turns, rest, fit, apart, events, rounds, order | 240, 220 |
| 4 | `pipeline/card_words.py`: persons, offices, slots; `application/cards.py` and `history cards` | 260, 180 |
| 5 | the heading of `now.md` | 70, 60 |
| 6 | `campaign cards` and `cards.jsonl`; the owner's folder and `off` | 230, 200 |

  About 1,400 lines and 1,050 of tests. No row of a build changes and no algorithm number.
  `history cards` on a build makes a campaign in memory, with the date as its beginning and
  its present, and goes the same way.
- **Documents,** with their commits: `docs/world-history.md`, a part "Local events" with "Write
  a card" (4, 6); `schemas/README.md` (2, 6); the data model's line on `cards.jsonl` (6);
  the dated section in ADR-0174; the page of `now.md` in LW-G0 (5).
- **Tests:** `test_history_places.py`, `test_history_cards.py` (files, check, every card of the
  library), `test_history_offers.py`, `test_history_card_words.py` and
  `test_history_campaign_cards.py`, which also compares the players' export, on the world of
  `history_campaign_world.py` with many villages more (`history_cards_world.py`).
- **Gate:**
  - each test of the table on hand-made places, true and false, and against a slow
    town-by-town answer on the small world; `any` and `not`; what each binds;
  - every card of the library passes the check, and each reason for a refusal is seen once;
  - on the small world every text of the library is filled wherever its card is offered,
    without a slot left over;
  - **a day later:** from one day to the next only offers go whose last day has passed; and
    in a town that falls to another kingdom, the same day, those whose tests no longer hold;
  - no two towns within `apart` km have one card in one turn, and no town has it twice
    within its `rest`, over ten years of the small world;
  - a round visits its towns in order, one at a time, in one kingdom, and `{after}` of one stop
    is the next;
  - an `on` card with negative days follows an event of the forecast that is shifted, and goes
    when it is cancelled;
  - the same command twice gives the same bytes, also with the card files read in another
    order;
  - pin, dismiss, play and drop: the page and `cards.jsonl` after each; a pinned offer has the
    same words after its card was edited; one pinned `--anywhere` comes up in the first town
    that fits; a refused command writes nothing;
  - **the players notice nothing:** the export has the same bytes with and without cards and
    `cards.jsonl`;
  - on the rehearsal build, under the guard, at 2901/111 and the 12 months after, for 300 towns
    drawn at random, in the commit message of 4 (the prototype's figures in brackets):

    | | Asked | Prototype |
    |---|---|---|
    | towns with an offer of their own on a day | 45 % or more | 51 % |
    | with one or more, and three or more, within 30 km | 98 and 90 % | 99 and 94 % |
    | offers within 30 km at one time, mean | 5 to 9 | 6.7 |
    | different cards within 30 km in a year | 18 or more | 22 |
    | how often one of them comes there in the year | 2.5 times or less | 2.1 |
    | the same card again in one town within its `rest` | never | never |
    | the most common card, and subject, of all offers | 12 and 35 % at most | 9 and 28 % |
    | offers given up because a part finds nobody | 8 % or less | 5 % |
    | the same bytes twice | yes | yes |
    | time and memory for a day | 10 s, 2 GiB | 5 s, 1.4 GiB |
  - the pages of the four towns of `pages/` read by a person, beside the prototype's;
  - `ruff`, `pyright`, the fast tier and the files named under Tests.
- **Left to LW-G3:** the journal, and effects that act. **To LW-D3:** who holds an office. **To
  LW-C6, LW-I12, LW-G2:** cards that ask for a festival, a condition of the season or a
  rumour: a test each, when they are built.
- **Leave out,** on purpose: a weight by hand; villages and guilds made up for a card; chains
  of cards (the game master plays the next one); a branching text; offers stored in the
  build; editing cards in the app; a card written by a language model at the table; texts in
  a second language.

### For the owner

The section assumes the recommendations.

1. **Cards are TOML files,** the only ones in the project beside `pyproject.toml`; the scenario
   stays JSON. *Recommended,* because you write cards by hand and they are nearly all prose.
   JSON would need every quotation mark escaped and allows no comments.
2. **How much is going on.** On a given day half of the towns have something of their own, a
   village of 160 people less often than a city, and six or seven things go on within 30 km.
   *Recommended:* so for the first sessions. If the world feels too busy, raise the default of
   `apart` from 20 to 30 km: that about halves both.
3. **The uncanny.** 11 of the 66 cards are uncanny or touch on it, and some others have one
   explanation of three that does. *Recommended:* leave them on. `off = ["uncanny"]` in a file of
   yours switches the 11 off, not the explanations.
4. **Real residents are the thieves and the victims.** The miller of a card is the miller on
   the town's page. Two cards may then say things about one person that do not go together.
   *Recommended:* accept it. Names invented for each card would have no family and be gone
   when the party asks for them again.
5. **A played card changes nothing in the world yet.** Outcomes and notes are kept; a famine
   that a card brings acts only after the second step of LW-G3. *Recommended:* so; the game
   master shifts or cancels an event of the forecast where it matters.

## LW-G7: Legends

- **Direction:** a legend is a kind of telling of LW-G2 with access set per source;
  the truth waits at a deeper source. Takes in prophecies (LW-G4), to try as a
  telling whose words are frozen when heard and that hides its date or its place;
  whether prophecy is generated at all
  [awaits the owner](../README.md#what-is-not-decided)
  ([outside view](../../../research/living-world/2026-12-03-outside-view-on-the-living-world.md#play-packages-that-need-a-design)).
- **Status:** design first. **After:** LW-G2.
- **Settle:** an account set by hand that differs from the truth: "everyone believes a
  dragon destroyed the city; in truth it was a pestilence". How the owner writes it on
  an event; which tellings of LW-G2 give the legend and from what level the truth;
  that the game master's pages show both and the player export only what a level
  gives.
