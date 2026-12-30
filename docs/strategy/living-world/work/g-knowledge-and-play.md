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
campaign's party values, when set, replace those of every home (LW-G3).

**Secrecy.**

- The penalty is 12·S points: 6·S for an insider (a source of LW-G2 that holds the
  secret), none for members of an order the row names.
- For any other observer, S of 0.5 or more caps the level at rumour, and 0.8 or more
  makes the row unknown.
- S = 1 is unknown to every observer; only a reveal shows it (LW-G3).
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
  find a row's year and place. A campaign holds the secret (LW-G3); an export without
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
  (300 km) around each home. With a campaign this area is revealed when the campaign
  is made, so its map data is kept (LW-G3); without one it is written as an area.
- Finer regional detail is known only in revealed areas.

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
    no campaign. LW-G3 adds `campaign export`.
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
- **Leave out:** tellings and sources (LW-G2); campaigns and reveals (LW-G3); persons by
  formula (they enter when revealed); languages.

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

- **Status:** ready; commits 1 to 4 of [Building it](#building-it) are built, next is
  commit 5 (`pages`, `find` and `know` read a campaign). It also lists a kingdom left
  without a capital as something that does not fit: 18 of 78 cancelled court moves of the
  small world leave one so, because another court takes its town later. **After:** LW-G1, LW-C4. Takes in the present ([LW-F2](f-time.md#lw-f2-the-present)).
- **Read:** [ADR-0173](../../../adr/0173-a-campaign-keeps-the-date-and-a-forecast.md);
  [data model](../data-model.md) (dates, campaign); decision 6 of
  [2026-12-20](../../../research/2026-12-20-owner-decisions-after-the-seventh-reading.md);
  "C2" in section 6 of the
  [eleventh reading](../../../research/2026-12-21-development-review-eleventh-reading.md).
  In `history/`: `domain/knowledge.py` (`after`, `holds_at`, `event_end`, `shown_date`),
  `pipeline/dating.py` (`BEGINS`, `names`), `pipeline/pages.py` (`CenturyRows`, `Book`),
  `application/pages.py`, `find.py`, `knowledge.py` and `overlays.py`,
  `adapters/overlays.py`, `pipeline/player.py` (`player_map`).
- **Why:** the date tracker of a game. The present moves by days, weeks or months,
  rarely by years; what is to come can be shifted; the party has a place. It needs no
  reveal, freeze or log.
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
and names `campaign export`, because from LW-G3 on an export is recorded in the campaign.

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

A wrong `advance` is put right by hand in `present` of `campaign.json`, until LW-G3
freezes rows. The lines it wrote may stay: they hold the days the rule gives anyway.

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
- **Land.** A node whose holder differs between two snapshots changes once in that
  century, on the first of these that exists:
  1. the date on which a town or stronghold passed between the same two holders;
  2. the beginning of the new holder, if it began in that century;
  3. the end of the old holder, if it ended in it;
  4. the century's last day.

  With that event cancelled the change never comes. A node holds what the last of its
  passed changes gave it. The node of a standing town or stronghold takes the holder its
  facts give. Without this last line the map would differ from the facts for under 1 % of
  towns, nearly all of them founded in the century on land that was nobody's.
- **Kingdoms:** the base's rows, so their indexes stay, and those begun since, from the
  first snapshot that holds them. `capital`, `lord`, `league`, `creed` and `house` come
  from the facts that hold; `crown` follows `lord` to its head; `league` lists the
  leagues with members.
- **Towns:** those that stand, with the size of the base, or for a new town of the first
  snapshot that holds it.
- **Everything else** (faiths of the land, roads, strongholds' kinds) is the base's.

This reads two snapshots to draw a map. It writes no row from them, so the rule that
rows are never read off maps holds.

### How each reader takes a campaign

`application/reading.py` opens a build or a campaign as one `Reading`: the build, the
scenario, the centuries' rows, the folder for `pages/` and `index.sqlite`, the last year,
and a key for caches.

| Reader | With a campaign |
|---|---|
| `history pages` | into the campaign's `pages/`; names and importance at the present. Nothing ahead, also for the game master, so a page can be read out |
| `history find` | the campaign's own `index.sqlite`, written when its key changed: the hash of the build's hash, `began`, `present` and `forecast.jsonl`. So moving the party costs nothing |
| `find --at YEAR` | the facts that held at any time in the year up to the present, each with its days; a later year is refused |
| `history know` | homes, party and date from the campaign |
| `campaign export` | the same; the political map is the present's, so towns founded since the snapshot are on it. The manifest gets no hash of the campaign, which would change with an edit the players must not notice: `campaign_sha256` goes from `player-v1`. The hashes go to `player-secrets/`, in the campaign |
| the app | `CampaignOverlays`, a `HistoryOverlays` whose century is the present's: the year box holds that one year, the caption the day. Relations and divided land are judgements of a century's end and are not offered |

**The party's place changes only what the game master is shown:** the order by distance
and `now.md`. What the party knows comes from its homes (LW-G1). What it learns on the
way comes from tellings and reveals (LW-G2, LW-G3).

**The shown century (C2)** is mended here, because the player export at the present needs
it. `shown_date` files a rumour of 2612 under 2600, which the words read as the 26th
century. It gives 2601 instead, the century's first year; `date_allowed` takes that
year; `date_words` leaves "about" out for it: "in the 27th century".

### The page of the world now

`now.md` names things by their names and gives no identity: `forecast` prints those. From
commit 5 on a name links to its page where the campaign's `pages/` holds one. Names, size
and local date below are invented; the days are of real rows.

```markdown
# Ansel: 1332, day 102 (12 Haymonth 88)

## Here
Ansel, a town of about 4,100, held by the kingdom of Jor. Its house: Verran. Its faith: …

## Under way
- Raid of Fen on Fydwa: day 7 of 47; 15,089 km.

## To come (secret)
**In the next 30 days**
- day 118 (shifted): War of Harn on Jor, until day 151; here.
  - day 132: sack of Ansel
  - day 151: Harn's court moves to Ansel

**In the next year** …
**In the next ten years** …

## Does not fit
…
```

- **Here:** the town's size, holder, overlord, house, faith and local date. At a position:
  the nearest standing town, its distance and holder.
- **Under way:** events that span the present, nearest first, with the day they are at.
- **To come:** three spans, each nearest first, fifteen entries at most, then how many
  more and the command that lists them. An event stands with what moves with it as one
  entry, whose distance is the nearest of its places: a war is decided elsewhere, but the
  town it takes is here. Towns founded, abandoned or settled again come after everything
  else: they are most of a century's events and the least to a party.
- **How it ends:** an event that lasts is titled without its outcome until it is over ("War
  of A on B"). The page gives the outcome as a line marked secret, on its last day;
  `forecast` shows it in the column of the kind only.
- The page is worked out from the campaign and the build alone. What the last `advance`
  passed is printed, not written here.
- Left out until built, without a heading: conditions of the season (LW-I12), festivals
  (LW-C6), cards (LW-G6), offices (LW-D3), the acts of a war (LW-F1).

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
- **Left to LW-G3:** reveals, freezing, the log, what an export gave, `use`, `check`,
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

- **Status:** design first: a pass that writes out the first step from the text below.
- **Two steps:**
  1. **The record of what was shown,** after LW-G0 and LW-E1: `reveal`, `freeze`,
     `campaign export` recording what it gave, `log`, `check` against the campaign's own
     build. Its unit is the account received: its exact wording, its speaker, the
     campaign date. Tellings join it once LW-G2 is built; it does not wait for them.
  2. **A rebuild of a world in play,** after LW-F3, LW-D3 and the rules R1 to R7 of the
     [eleventh reading](../../../research/2026-12-21-development-review-eleventh-reading.md):
     `use`, imposed rows, `continue --campaign`. Whether it is a check against the record
     with waivers [awaits the owner](../README.md#what-is-not-decided). Until then no
     build is continued from a campaign's present.
- **After:** LW-G0, LW-E1; step 2 also LW-F3, LW-D3.
- **Read:** [ADR-0167](../../../adr/0167-a-campaign-freezes-what-was-shown.md),
  [ADR-0165](../../../adr/0165-names-are-looked-up-by-identity.md);
  [data model](../data-model.md) (dates, campaign, persons, names); the sections of
  LW-A3, LW-C2, LW-D2, LW-D3, LW-E1 and LW-F3; LW-G1 and LW-G2 above.

The principle: **nothing dated at or before the present changes.** What was shown is
stored; what the party did is logged; a continued build imposes both and adds rows only
after the present.

### What LW-G0 changes here

The text below was written before LW-G0 was designed. Where they differ LW-G0 holds, and the
pass works these points in.

**The campaign folder.** LW-G0 owns `campaign.json`, `forecast.jsonl`, `now.md` and the
caches. The listing becomes:

```text
<name>.campaign/
  campaign.json     LW-G0
  forecast.jsonl    LW-G0: the dates the campaign holds in place of the build's
  now.md, pages/, index.sqlite, player-secrets/    LW-G0; in no hash
  revealed.jsonl
  frozen.jsonl
  log.jsonl
  tiles/            map data of revealed areas (LW-G5)
```

The JSON example goes; in its place:

```markdown
`campaign.json` is LW-G0's. Step 2 adds `builds`, written by the first `use`: every
earlier build with its hash and the present when it was left. `began` stays the first
present. A `calendar` for the table is added when the owner asks for one.
```

**The campaign's hash** becomes:

```markdown
- **The campaign's hash** is the SHA-256 of the hashes of `campaign.json`,
  `forecast.jsonl`, `revealed.jsonl`, `frozen.jsonl` and `log.jsonl`, in that order; a
  file that is not there counts as an empty one. It is written into a continued build
  and into the campaign's `player-secrets/`, never into a player export: it would change
  with an edit of the future, which players must not notice.
```

**Commands:**

- the line of `new` goes (LW-G0: `--date`, not `--present`; `--place`). Step 1 adds to it
  that `new` reveals the homes' region;
- the line of `advance` goes (LW-G0). Step 1 adds to its report the rows that entered the
  party's common knowledge, and to its writing the line below;
- `campaign export` exists; step 1 adds that what it gave is recorded;
- "`--date` defaults to the present" stays; a date after the present is refused.

**What `advance` stores of an event it passed:**

```markdown
- LW-G0 writes a line in `forecast.jsonl` for a passed event that the build gave no day.
  Step 1 freezes nothing more by itself: with the build pinned by its hash, build,
  `began` and `forecast.jsonl` give every passed row again. Step 2 stores, before `use`,
  every event dated from `began` to the present as the campaign has it (its date there,
  its participants begun by then), with its facts and the things it begins. A cancelled
  event is not stored, and its identity goes on the list of rows the new build must not
  hold.
```

**Stored wins,** a sentence before rule 1:

```markdown
The order is: a stored row, then the forecast's date, then the scenario, then the build.
A stored row carries the date it had in the forecast when it was stored. All of it is
applied where LW-G0 applies the forecast (`pipeline/forecast.py`), so readers see one set
of rows.
```

**Imposed rows** (step 2), the first sentence becomes:

```markdown
- **Imposed rows:** every row dated after S and at or before P **as the campaign has it**:
  with the forecast's date, without the cancelled, and with the names of things not yet
  begun taken out; the campaign's stored rows dated there; and the log's events.
```

and a rule 5 is added to what this asks of the step:

```markdown
5. An edit of the forecast after P is not imposed. The step does not read it; it is
   applied to the new build's rows again if the event is still there.
```

A cancelled event at or before P must not come back: a row the step generates with its
identity is dropped, as rule 2 drops a second copy.

**`check`** lists also:

```markdown
- the lines of `forecast.jsonl` whose event the build no longer has. They stay in the
  file and do nothing; `forecast --restore` removes one;
- the contradictions of the forecast (LW-G0).
```

**Build:** `history/domain/campaign.py`, `history/adapters/campaign_files.py`,
`history/application/campaign.py` and `schemas/history/campaign-v1.schema.json` exist and
are extended. Stored wins go into `pipeline/forecast.py`, not into each reader.

**Gate,** added:

```markdown
  - step 1: an event passed by `advance`, shown and frozen reads the same after a change
    of `event-days`;
  - step 2: a build continued from a campaign with one event shifted and passed and one
    cancelled holds the first at its new date and not the second; an edit of an event the
    new build lacks is listed by `check` and harms no reader.
```

The gate line "the campaign's file hashes are unchanged by … `history export` …" says
`pages`, `find` and `know` instead: `history export` refuses a campaign.

**Leave out,** added: a session log of moved dates; the edits are the state, not a
history of themselves.

### The campaign folder

```text
<name>.campaign/
  campaign.json
  revealed.jsonl
  frozen.jsonl
  log.jsonl
  tiles/          map data of revealed areas (LW-G5)
```

Only the `campaign` commands write it; every other command opens it for reading.

```json
{"schema": "history-campaign-v1",
 "build": "../aethelara.history", "build_sha256": "…",
 "builds": [{"build": "../aethelara.history", "sha256": "…", "since": {"year": 2950, "day": 121, "precision": "day"}}],
 "present": {"year": 2950, "day": 121, "precision": "day"},
 "home": ["town-7k2m9qx4hd3f"],
 "party": {"people": null, "faith": null, "kingdom": null, "orders": []},
 "calendar": "calendar-of-the-rivers",
 "secret": "…"}
```

- `build` is relative to the folder, `build_sha256` the hash of its manifest; `builds`
  lists every build played on, newest last, with the present when it was taken up.
- `party` values, when set, replace those of every home (LW-G1's bonds).
- `calendar` is the local calendar the table reads (null: standard dates). Every stored
  date is standard.
- `secret`: 64 hexadecimal characters for the player export's opaque keys, drawn at
  random by `new` or given with `--secret`.
- **The campaign's hash** is the SHA-256 of the hashes of `campaign.json`,
  `revealed.jsonl`, `frozen.jsonl` and `log.jsonl`, in that order; `tiles/` is not in
  it.

`revealed.jsonl`, one line per reveal; `via` says what revealed it (a telling, `export`,
`new`), absent for the game master's own reveals:

```json
{"id": "town-7k2m9qx4hd3f", "level": "known", "date": {"year": 2950, "day": 121, "precision": "day"}}
{"id": "kingdom-2c9v5m1x8qpa", "level": "rumour", "date": {"year": 2950, "day": 121, "precision": "day"}, "via": "telling-3f9a0c2k7m1q"}
{"area": {"lon": 58.38, "lat": 24.98, "km": 12}, "map": 3, "date": {"year": 2950, "day": 122, "precision": "day"}}
```

`map` is terrain's map level: 1 region, 2 province, 3 local.

`frozen.jsonl`, one stored row per line, `row` naming its shape (`entity`, `event`,
`fact`, `name`, `detail` or `telling`):

```json
{"frozen": {"year": 2950, "day": 121, "precision": "day"}, "row": "detail",
 "value": {"id": "town-7k2m9qx4hd3f", "date": {"year": 2950, "day": 121, "precision": "day"},
           "snapshot": 2900, "size": 8123, "band": 2, "level": 2,
           "kingdom": "kingdom-2c9v5m1x8qpa", "state": "standing", "flags": ["port"]}}
```

- A `detail` holds the values of a town's page box at the freeze date (`date`), taken
  from the snapshot at or before it (`snapshot`).
- Entities, events and facts are stored as the build has them, in full, with
  `origin: "stored"`; the export cuts them.

`log.jsonl` holds the party's acts as authored events in the scenario's event shape,
with `strength: "must"` and the identities `event-log0001`, `event-log0002`, and so on
(authored keys, so they cannot collide with generated ones).

### Commands

```text
map-maker history campaign new BUILD --home TOWN [--home TOWN] --present DATE --output DIR [--secret HEX]
map-maker history campaign reveal DIR ID [--level known] [--heard-at TOWN --source S] [--date DATE]
map-maker history campaign reveal DIR --area LON,LAT,KM --map 1|2|3 [--date DATE]
map-maker history campaign freeze DIR ID [--heard-at TOWN --source S] [--date DATE]
map-maker history campaign log DIR EVENT.json
map-maker history campaign advance DIR DATE
map-maker history campaign export DIR --output OUT
map-maker history campaign use DIR BUILD
map-maker history campaign check DIR
```

DATE is `YEAR` or `YEAR/DAY` in the standard calendar; `--date` defaults to the present.
ID may be a true identity or an opaque key of the player export.

- `new` refuses an existing folder and a home that does not stand at the present. It
  reveals the home's region (`--area` of radius `home_km` at map level 1 around each
  home, `via: "new"`).
- `reveal ID` freezes the row as `freeze` does and appends a revealed line, at `known`
  unless `--level` says otherwise. With `--heard-at` and `--source` it reveals what that
  source gives: the telling at rumour, with each row the telling shows by name at
  rumour (`via`), or the row at its level there. Levels only rise: a reveal at or below
  the stored level appends nothing.
- `reveal --area` appends an area line; LW-G5 keeps its map data. A region area is at
  most 1,200 km in radius, a province area 300 km, a local area 60 km.
- `freeze ID` stores without revealing:
  - the rows of its page at the date (LW-C2): its row, its facts up to the date, the
    events the page lists, and a name row per people for every identity the page names;
  - for a town also its detail and the office holders and notables of LW-D3 at the date,
    with their facts and names;
  - for a person its row with what the formula gives (people, family, trade, birth,
    death, rank, traits), its facts and names;
  - for a telling (named with `--heard-at` and `--source`) the telling.

  A row already stored is not stored again: the first copy wins. A later freeze of the
  same identity adds what is dated after its last freeze.
- `log` checks the event as the scenario loader does and gives it the next identity.
  Its start defaults to the present and lies from the present at the last `use` (or at
  `new`) to the present. Its effects reach only rows after the present.
- `advance` moves the present forward, never past the build's last year. It prints the
  rows that entered the party's common knowledge between the two dates, and warns when
  log events are not yet in the build.
- `export` writes the player export of LW-G1 for the homes and party at the present,
  with the campaign's secret. Every row it gives that is not yet revealed at that level
  is recorded: a revealed line with `via: "export"`, and the row, its names and its
  telling stored. A later change of settings or build therefore takes nothing back.
- `use` points the campaign at a build continued from its build with this campaign
  (below), adds it to `builds`, and runs `check`.
- `check` lists the build's rows that stored wins leaves out (rule 2 below), revealed
  identities the build lacks (kept from the store), log events not in the build, and
  rows dated at or before the present that differ from the store.

### Stored wins

The campaign wins over the scenario, which wins over the build and the formulas.

1. **Rows with an identity** (entities, events, persons, tellings): a stored row
   replaces the build's row of that identity everywhere it is read with the campaign:
   pages, exports, lists, overlays. A stored row the build lacks is added.
2. **A frozen identity's history:** up to its last freeze, its facts and the events its
   page lists are the stored ones only. A build row in that span that would change them
   (a fact about it, or an event naming it that its page would list) and is not stored
   is left out wherever the campaign is read, and `check` lists it.
3. **Residents:** a town's list at a date is the formula's list with each stored person
   in place of its formula twin, plus the stored persons whose `stays_in` covers the
   date, even when the town has shrunk below their position.
4. **Offices:** a stored `holds` fact wins for its span. Formula tenures overlapping it
   end at its start and resume at its end with the formula's next holder.
5. **Names:** stored name, then the scenario's, then a renaming inside history, then
   the formula. A sound set changed later renames nothing stored.
6. **Tellings:** a stored telling of a row, town and source is given instead of a new
   one, whatever the settings.
7. **Town details:** a page's box of current values at a date up to the last freeze
   reads the stored detail at or before that date.
8. **Knowledge:** a revealed row is at least at its revealed level for the party,
   whatever the formula gives; the export cuts its stored copy to the higher of the
   revealed level and the formula's.

### Continuing with a campaign

`map-maker history continue BUILD --scenario FILE --campaign DIR --output NEW` (LW-F3's
command with a new option). Let S be the last snapshot at or before the present P, and
S′ the next.

- The build continues from S: centuries up to S are copied as data.
- A change of the scenario that takes effect before S is refused. A setting changed for
  the rest of the history is written as an override from the present. A change
  dated from S to P acts only after P, because everything up to P is imposed.
- **Imposed rows:** every row of BUILD dated after S and at or before P, frozen or not;
  the campaign's stored rows dated there (a stored copy replaces BUILD's); and the log's
  events. They are written to `imposed.jsonl` in NEW, hashed in its manifest beside the
  parent and the campaign's hash, and keep their own identities.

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

Then `campaign use DIR NEW`.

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

- **Build:**
  - `history/domain/campaign.py`: the campaign, reveal lines, stored rows, details, the
    campaign's hash and the precedence of stored wins.
  - `history/adapters/campaign_files.py`: reading and appending the files, sorted keys.
  - `history/application/campaign.py` and the commands above.
  - Stored wins in names (LW-C1), pages (LW-C2), residents (LW-D2), offices (LW-D3),
    tellings and `learn --campaign` (LW-G2), and the export (LW-G1).
  - `continue --campaign` (LW-F3), the imposed rows in the step (LW-B9's loop and
    LW-E1's forcing) and P as a lower bound of LW-A3's placement.
  - `schemas/history/campaign-v1.schema.json`; `imposed.jsonl` in
    `schemas/history/build-v2.schema.json`.
- **Gate:**
  - a frozen person is the same after the trades table, lifespans and knowledge
    settings change, and stays in its town's list after the town shrinks below its
    position;
  - continuing with the campaign and an empty log and the same scenario gives the
    parent's hashes;
  - after logging an event at a present inside a century and continuing: every row of
    the parent dated at or before the present is in the child unchanged, the child has
    no other row dated at or before the present but the log's, and every row it adds is
    dated after the present;
  - a scenario change taking effect before S is refused;
  - a revealed town's page, for the game master and in the export, is byte-identical
    after that continue and `use` when the log event does not name the town; when it
    does, the page gains that event's line and nothing else;
  - `campaign export` twice gives the same files, and after a change of the knowledge
    settings gives every row it gave before, at no lower level;
  - the campaign's file hashes are unchanged by `history build`, `continue`,
    `history export`, `learn` and `pages`;
  - a reveal at a lower level changes nothing; a revealed telling and the rows it shows
    by name are in the export; a revealed row the continued build no longer has is
    still in it;
  - the same commands on the same build, with `--secret`, give byte-identical campaign
    files.
- **Leave out:** the map data (LW-G5); editing stored rows by command; several parties;
  merging campaigns; amending the root `AGENTS.md` for formats, which happens with the
  first real freeze.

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
  blocks, leaving cells already kept as they are; `campaign reveal --area` and
  `campaign new` call it with the campaign's `tiles/`; `world region --frozen DIR`;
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

- **Direction:** a card is a storylet: named preconditions, text slots, an optional
  effect, a preview that writes nothing, and only an explicit accept writes. Takes in
  hooks (LW-G4): a hook has a petitioner, a request and a cost of delay
  ([outside view](../../../research/2026-12-03-outside-view-on-the-living-world.md#play-packages-that-need-a-design)).
- **Status:** design first, next after LW-G0 and LW-R8 (owner, 2026-12-30): around a quiet
  town nearly everything on the page of the world now lies 1,000 km away or more, because
  the history records only large events. **After:** LW-G0, LW-K1.
- **Read:** [ADR-0174](../../../adr/0174-local-events-are-cards-offered-where-they-fit.md);
  [LW-K1](k-shaping-tools.md#lw-k1-finder), whose tests a card uses;
  [scenario, selectors](../scenario.md#selectors) and [events](../scenario.md#events).

A library of small events that grows: an inquisition going round a kingdom whose one
lawful faith has a neighbour of another, growing faith; a fair; a feud. Most are
offered from the circumstances of a place; others are written by hand and used
wherever they fit. The game master sees what fits while planning, near any position,
and again when the party arrives. The pass must settle:

- the card file and its schema: identity, tests, text with slots, optional effects in
  the shape of an authored event;
- where cards live: those that come with the tool, and the owner's files beside the
  scenario;
- the offers, which write nothing: `map-maker history cards BUILD --near LON,LAT,KM
  --date DATE`, and `--card ID` for everywhere one card fits; with a campaign, the
  offers at the party's place; how many are offered and in what order, the same for
  the same place, date and cards;
- `campaign cards DIR`, to pin an offer to a place and date, dismiss it or mark it
  played, kept in `cards.jsonl`; a played card as an entry of the log once LW-G3 is
  built, whose effects act in a build continued from the present;
- the first twenty cards, the owner's inquisition among them, each shown on the
  reference world where it fits.

## LW-G7: Legends

- **Direction:** a legend is a kind of telling of LW-G2 with access set per source;
  the truth waits at a deeper source. Takes in prophecies (LW-G4), to try as a
  telling whose words are frozen when heard and that hides its date or its place;
  whether prophecy is generated at all
  [awaits the owner](../README.md#what-is-not-decided)
  ([outside view](../../../research/2026-12-03-outside-view-on-the-living-world.md#play-packages-that-need-a-design)).
- **Status:** design first. **After:** LW-G2.
- **Settle:** an account set by hand that differs from the truth: "everyone believes a
  dragon destroyed the city; in truth it was a pestilence". How the owner writes it on
  an event; which tellings of LW-G2 give the legend and from what level the truth;
  that the game master's pages show both and the player export only what a level
  gives.
