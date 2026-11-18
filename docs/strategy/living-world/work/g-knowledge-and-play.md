# Track G: knowledge and play

What people know, what players get, and what stays once shown
([ADR-0166](../../../adr/0166-knowledge-is-derived-and-the-player-version-is-a-separate-export.md),
[ADR-0167](../../../adr/0167-a-campaign-freezes-what-was-shown.md)).
[Board](README.md#board)

## LW-G1: Knowledge and the player export

- **After:** LW-B9, LW-C2, LW-C3, LW-I3.
- **Read:** [ADR-0166](../../../adr/0166-knowledge-is-derived-and-the-player-version-is-a-separate-export.md);
  [data model](../data-model.md) (the record, names, knowledge);
  [scenario](../scenario.md#top-level) (`knowledge`); the sections of LW-C2, LW-C3 and
  LW-I3; `pipeline/planet_grid.py`.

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
- **h**, travel hours from the nearest home to the row's place, over the roads of the
  snapshot at or before the date.
- **a**, age in years at the date: an event since its end, 0 while under way; a fact
  since it ended, 0 while it holds; an entity as below.
- **bonds**: shared kingdom 1, people 1, faith 1, order 2; 2 at most.
- **source**: 0 for `common`; LW-G2 adds the other sources with their own bonus, hours
  scale, age scale and highest level.
- **S**, secrecy from 0 to 1, with the caps below.

Rules:

- A row dated after the observer's date is unknown: an event not begun, an entity not
  born, a fact not yet set.
- With the other inputs fixed, the score falls as h or a grows. Bonds, sources and
  secrecy never depend on h or a, so a level never rises with distance or age alone.
- Several homes: the highest level among them.
- **An entity counts twice:** as it is now (its weight at the snapshot at or before the
  date and age 0 while it stands; once ended, its weight at its end and the years
  since), and at its greatest weight up to the date (age since that snapshot). The
  higher level wins, so a fallen empire is remembered by its height. Kinds without a
  weight (sites, features, persons) count only as they are now.

**Hours to a row's place.** One shortest-path search from the homes over the roads of
the snapshot gives the hours of every town. Another point takes its nearest town's
hours plus the great-circle distance at 5 km/h. A place no road joins to a home takes
the great-circle distance at 2 km/h. The place of a row:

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

A home gives its kingdom, its largest people and its kingdom's creed at the date; the
campaign's party values replace them (LW-G3).

**Secrecy.**

- The penalty is 12·S points: 6·S for an insider (a source of LW-G2 that holds the
  secret), none for members of an order the row names.
- For any other observer, S of 0.5 or more caps the level at rumour, and 0.8 or more
  makes the row unknown.
- S = 1 is unknown to every observer; only a reveal shows it (LW-G3).
- A fact's secrecy is the greatest of its own, its subject's and its object's.
- An effect `{"lever": "knowledge", "target": ID, "secrecy": x}` sets the target's
  secrecy from the event's date on: a burned archive, a published secret. The latest
  such effect at or before the observer's date wins.

### Importance and secrecy

Importance from a number of people W:

```text
I(W) = clamp((log10 W − 2) / 6, 0, 1)
```

100 people give 0, 1,000 give 0.17, 10,000 give 0.33, 100,000 give 0.5, a million 0.67,
ten million 0.83. On the reference history in 3000, 78 % of its 142,627 towns have
fewer than 500 people (up to 0.12), 1,160 have 10,000 or more, three a million
(0.67–0.71); its 553 kingdoms hold 0.3 to 24.5 million people (0.59–0.90).

A generated row takes the greater of its written value and these tables, so the rules
of track B may write 0. An authored or stored row, or one named in `knowledge.rows`,
keeps its value as set. Weights are read from the snapshot at or before the date in
question.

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
| site | ruin: its town's greatest; battlefield: its battle's − 0.1; tomb: its person's − 0.1; shrine 0.2; crater 0.3; lair 0.15 |
| feature | (log10 of its area in km² − 2) / 5, a river by its catchment; a pass 0.25 |
| region | 0.5 |
| person | ruler: the kingdom's − 0.1; office holder: the town's − 0.15; notable: the town's − 0.2; resident 0 |
| family | its most important person's |
| order | 0.3; a knightly order 0.4 |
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
| `campaign`; `battle`, `siege`; `reign` | the event it is `part_of`, − 0.1; − 0.15; the kingdom's, − 0.1 |
| `custom` | 0.5 |

A fact's own importance is not used: a fact is shown at the lower level of its subject
and object.

| Row | Secrecy |
|---|---|
| everything not listed | 0 |
| an order of sub-kind `cult` | 0.8 |
| an event whose cause is `divine` or `unexplained` | 0.5 |
| a site of sub-kind `lair` or `tomb` | 0.3 |
| an item | 0.5 |

### What each level shows

| Of a row | rumour | known | detailed |
|---|---|---|---|
| identity, kind | yes | yes | yes |
| name | the observer's people's | the observer's people's | every people's, with renames |
| sub-kind and tags | no | yes | yes |
| place | the centre of its cell of level 8 (about 37 km) | true | true |
| dates | the year to the century | to the decade; to the century past 100 years | as written |
| an event's length | no | no | yes |
| participants | the most important exported one | every exported one, with roles | the same |
| causes, `part_of` | no | no | the exported ones |
| effects | no | levers and exported targets, no numbers | in full |
| an entity's facts | none | those holding at the date | all up to the date, with `by` when that event is exported |
| attributes, the owner's text | no | no | yes |

- A fact is exported only when its subject and its object are, at the lower of their
  levels.
- Every identity in an exported row names an exported row. Any other reference is
  dropped: a participant keeps its role without an identity; a cause, a fact or an
  effect's target is left out.

### Common knowledge of a home

The rows at rumour or above for the home's observer with the source `common`. Whatever
the formula gives, the home town and the facts holding about it at the date are
detailed, and the home's kingdom, its ruling house and its capital are at least known.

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

Nothing on the other landmasses, which no road joins, is known. Travel averages
8.5 km an hour over far towns, with sea links; the home's landmass spans 1,031 hours.

### Settings

The scenario's `knowledge` key; every entry may be left out.

```json
{"knowledge": {
  "points_per_importance": 12, "hours_scale": 10, "age_scale_years": 25,
  "levels": {"rumour": 0.5, "known": 2, "detailed": 6},
  "bonds": {"kingdom": 1, "people": 1, "faith": 1, "order": 2, "most": 2},
  "secrecy": {"points": 12, "insider_points": 6, "rumour_from": 0.5, "unknown_from": 0.8},
  "walk_kmh": 5, "unlinked_kmh": 2,
  "map": {"home_km": 300, "known_km": 50},
  "kinds": {"site/lair": {"importance": 0.15, "secrecy": 0.3}, "event/raid": {"change": 0}},
  "rows": [{"id": "event-the-quiet-ward", "importance": 0.7, "secrecy": 0.9}],
  "sources": {}}}
```

`kinds` replaces entries of the tables: `importance` and `secrecy` of an entity's
`kind/sub-kind`, and `change` (what is added to I(W)) and `secrecy` of an `event/kind`.
`rows` sets importance and secrecy of any row by identity. `sources` belongs to LW-G2.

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

- An exported row is the build's row, or the scenario's or campaign's stored row, cut
  to its level, with `"level"`. LW-G2 replaces rumour rows by tellings.
- `names.jsonl`: name rows of exported rows, the observer's people's at rumour and
  known, every people's and the renames at detailed.
- `present/state.npz`: `kingdom` per planet mesh node (an index into `kingdoms`, −1
  where the land is unknown or its kingdom is not exported); `kingdoms` (identities);
  `towns`, `town_node` and `town_band` (0 under 500 people, 1 under 2,000, 2 under
  10,000, 3 under 50,000, 4 under 200,000, 5 more) for exported towns at known or
  above. The overlays of LW-I3 read it in place of a snapshot.
- `pages/`: LW-C2's writer over the exported rows and names. A token of a row that is
  not exported is written as its kind's word ("a kingdom").
- The manifest holds: schema `history-player-v1`; the hash of the build's manifest; the
  observer (homes, date, people, faith, kingdom, orders); the hash of the resolved
  `knowledge` settings; the campaign's hash when one is given (LW-G3); the algorithm
  `history-knowledge-v1`; the hash of every file but `index.sqlite`. No times and no
  absolute paths, so the same inputs give the same bytes.
- **Leak check,** run before the manifest is written. Hidden rows are those of the
  build, the resolved scenario and the campaign that are not exported, including every
  row dated after the date. Every file of the export is searched as text, ignoring
  case, for each hidden row's identity and for each of its names as a whole word: every
  people's name, renames and formula names. A name an exported row also bears is
  skipped. Any hit stops the export without a manifest and names the file and the row.

### Unknown land

`map/known.npz` holds the finest map level the party may see:

- `planet`: one byte per cell of the cubed sphere at level 10 (6 × 1,024 × 1,024 cells,
  about 9 km): 0 unknown, 1 the planet map;
- `areas`: rows of longitude, latitude, radius in km and level (2 region, 3 province,
  4 local) for areas revealed in the campaign (LW-G3).

Planet cells are known within `home_km` (300 km) of a home; within `known_km` (50 km)
of every exported town, village, stronghold and site at known or above; over the land
of every exported kingdom at known or above at the date; and over the extent of every
exported feature. Regional detail is known only in revealed areas.

The terrain side reads the file without importing history:
`terrain/adapters/known_mask.py` loads a mask and samples it at positions. An overlay
`unknown` in LW-I3's registry paints its fill (blank paper on the parchment theme, flat
grey on the others) where the planet value is 0, and on a regional window of level L
where the sample is below L + 1. `map-maker world view` and `map-maker world region`
take `--mask FILE`.

- **Build:**
  - `history/domain/knowledge.py`: the levels; `KnowledgeSettings` from the `knowledge`
    key with the defaults above; the importance and secrecy tables; `score()` and
    `level()` as pure functions of importance, secrecy, hours, age, bonds and a
    source's terms; the cut of a row to a level and the coarsening of its dates.
  - `history/pipeline/knowledge.py`: an observer from homes and a date; hours over a
    snapshot's roads; weights per entity and century kept as `knowledge.npz` in the
    build (a cache like the search index: not in the manifest, rebuilt when missing);
    the levels of all rows at once; common knowledge of a home; the mask.
  - `history/adapters/player_export.py`: the layout above, the leak check, the
    manifest last.
  - `terrain/adapters/known_mask.py`, the `unknown` overlay and `--mask`.
  - `map-maker history export BUILD --home TOWN [--home TOWN] --date D --output DIR
    [--people ID] [--faith ID] [--kingdom ID] [--order ID]`; LW-G3 adds `--campaign`.
  - `map-maker history know BUILD --home TOWN --date D ID` prints a row's level and
    each term of its score.
  - The `knowledge` key in `schemas/history/scenario-v1.schema.json`;
    `schemas/history/player-v1.schema.json` (the manifest and the rows cut to each
    level).
  - Algorithm identifier `history-knowledge-v1`.
- **Gate:**
  - the reference history exported from three homes passes the leak check, and the
    check finds a hidden row's name planted in a page;
  - `level()` never rises when only hours or age grows, over hours 0 to 10,000, ages
    0 to 3,000, importance and secrecy 0 to 1 in steps of 0.05, every bond total and
    insider state;
  - two exports with the same inputs are byte-identical in every file the manifest
    lists; nothing dated after the date is exported; every identity in the export
    resolves inside it;
  - the worked cases give these levels at the source `common` with the defaults:

    | Case | I | h | a | Bonds, secrecy | Score | Level |
    |---|---|---|---|---|---|---|
    | a client's rising of 6.1 million people in 1200, seen in 3000 | 0.80 | 783 | 1,800 | none | −2.9 | unknown |
    | the kingdom such a rising made, standing, 9.4 million people | 0.83 | 696 | 0 | none | 3.8 | known |
    | the plunder of a town of 372 people in the same kingdom | 0.145 | 24 | 12 | 2 | 1.4 | rumour |
    | the same plunder 150 years later | 0.145 | 24 | 162 | 2 | −0.9 | unknown |
    | a cult seated nearby | 0.3 | 20 | 0 | S 0.8 | −7.6 | unknown |
    | the same cult to its members | 0.3 | 20 | 0 | order 2, S waived | 4.0 | known |
    | a secret pact of the home's kingdom | 0.75 | 0 | 5 | 2, S 0.5 | 4.7 | rumour (capped) |

  - from a town of about 6,000 people on the reference history, common knowledge holds
    50 to 300 towns at known and fewer than 2,000 at rumour; the counts by size and
    hours from three homes go into the commit message;
  - `world view` with a mask paints exactly the cells whose sample is 0.
- **Leave out:** tellings and sources (LW-G2); campaigns and reveals (LW-G3); persons by
  formula (they enter when revealed); languages.

## LW-G2: Rumours and sources

- **After:** LW-G1.
- **Read:** the LW-G1 section; `history/domain/chance.py`; `history/domain/ids.py`.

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
hash of its town.

| Subject | Rows |
|---|---|
| kingdoms | kingdom, league, house, race, people; `kingdom_began`, `kingdom_ended`, `fell_into_chaos`, `partitioned`, `became_client`, `left_overlord`, `league_formed`, `house_began`, `house_fell`, `court_moved`, `union`, `union_broke`, `absorbed`, `reign` |
| wars | stronghold, battlefield; `conquest`, `yielded`, `sack`, `raid`, `raid_turned_back`, `unrest`, `province_rose`, `client_rose`, `campaign`, `battle`, `siege` |
| faith | faith, deity, shrine; `faith_founded`, `schism`, `court_converted`, `war_of_faith` |
| towns | town, village; `founded`, `abandoned`, `resettled` |
| persons | person, family |
| nature | feature, crater; `pestilence`, `drought`, `cold_spell`, `flood`, `eruption`, `earthquake`, `sea_wave`, `died_out` |
| lore | order, item, creature, field, region; ruin, tomb, lair; `spared`, `custom` |

A source set by hand is a fact with the new many predicate `source`, set in the
scenario's `entities`, with a value such as
`{"kind": "library", "level": 4, "subjects": ["faith", "lore"]}`. It adds a source or
replaces the derived one of that kind; level 0 removes it.

### Tellings

A rumour is a telling: the row with one or two fields changed.

- **Identity** `telling-<key>`: 12 Crockford base32 characters of a hash of the row's
  identity, the town's identity and the source's name. One source tells one story of a
  row whenever it is heard; another town tells another.
- **Draws:** `chance` with the telling's identity, year 0 and the salts
  `telling.count`, `telling.field`, `telling.place`, `telling.date`, `telling.actor`,
  `telling.size`, `telling.kind` and `telling.name`.
- **Haze:** z = (known − score) / (known − rumour) with the level thresholds, 1.5 apart
  by default: 0 at the edge of known, 1 at the edge of unknown. Distance and age lower
  the score, so they raise the haze.
- **How many fields:** one, and a second when a draw falls below z.
- **Which fields:** drawn by weight without repeating; a field with nothing to change
  to is passed over.

  | Row | Field (weight) | Change |
  |---|---|---|
  | event, entity | place (3) | another exported town within max(25 km, z × half the great-circle distance from the source to the true place) of the true place, drawn by people |
  | event | date (3) | the year moved by z × (2 + age / 4) × a normal draw, never past the date; shown to the century |
  | event | actor (2) | its first participant that is a kingdom, house, faith, people or person becomes one of the three exported entities of that kind nearest to it |
  | event | size (2) | the effects' numbers × exp(0.7·z·N + 0.3·z), so rumours swell |
  | event | kind (1) | another of its family: raid and sack; conquest, yielded and became_client; province_rose, client_rose and unrest; battle and siege; flood and sea_wave; pestilence and drought |
  | entity | size (2) | its size band one up (a draw below 0.6) or one down |
  | entity | name (1) | another people's name for it |

- A telling names only rows the observer knows at rumour or above, so it leaks
  nothing.
- Shape, with `row` shortened here; it is the true row cut to rumour, with the changes
  made:

  ```json
  {"id": "telling-3f9a0c2k7m1q", "of": "event-b81t0c5rwe2k", "at": "town-7k2m9qx4hd3f",
   "source": "tavern", "changed": ["place", "size"],
   "row": {"id": "event-b81t0c5rwe2k", "kind": "sack", "where": {"at": "town-9h4d2k7m1xqa"}}}
  ```

- In the player export, a rumour row is the telling heard at the home with the source
  `common`: its `row`, with `"level": "rumour"` and `"telling"`.

### What can be learned

`map-maker history learn BUILD --at TOWN --date D --source S [--limit N] [--json]`
lists entities and events:

- whose level at the source is rumour or above and higher than in common knowledge at
  that town (with LW-G3's `--campaign`, higher than what the party knows);
- at a tavern, the 12 with the largest score·ln 2 plus a Gumbel draw (salt
  `tavern.list`) keyed by the telling's identity and the year: the list holds for a year
  and changes the next; at
  other sources, the highest scores, ties by identity;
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

- **Build:**
  - `history/domain/sources.py`: source kinds and their terms as `knowledge.sources`
    settings with the defaults above; the subjects of kinds; the predicate `source` in
    `domain/record.py` and the record schema.
  - `history/pipeline/sources.py`: the sources of a town at a date.
  - `history/pipeline/tellings.py`: haze, fields and changes; telling identities, with
    `telling` as an identity kind that is not an entity kind and a key from a hash of
    parts in `domain/ids.py`.
  - `history/application/learn.py` and the `learn` command.
  - The export of LW-G1 writes tellings; `player-v1` gains the telling.
- **Gate:**
  - a tavern's list is the same on every call for one date, and over 20 towns differs
    in at least half of them a year later;
  - over 20 towns of the reference history with both, the median age and the median
    hours of a level-3 library's list exceed the tavern's;
  - every telling names its true row, changes one or two fields, names only rows the
    observer knows and dates nothing after the date; the same row, town and source give
    the same telling;
  - the cases above give their levels.
- **Leave out:** who tells it (persons of track D can be attached later); handouts
  (LW-J11); several tellings of one row at one source.

## LW-G3: Campaign, reveal and freeze

- **After:** LW-G1, LW-G2, LW-D3, LW-F3.
- **Read:** [ADR-0167](../../../adr/0167-a-campaign-freezes-what-was-shown.md),
  [ADR-0165](../../../adr/0165-names-are-looked-up-by-identity.md);
  [data model](../data-model.md) (campaign, persons, names); the sections of LW-C2,
  LW-D2, LW-D3 and LW-F3; LW-G1 and LW-G2 above.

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
 "builds": [{"build": "../aethelara.history", "sha256": "…", "since": {"year": 2950, "precision": "year"}}],
 "present": {"year": 2950, "day": 121, "precision": "day"},
 "home": ["town-7k2m9qx4hd3f"],
 "party": {"people": null, "faith": null, "kingdom": null, "orders": []},
 "calendar": "calendar-of-the-rivers"}
```

- `build` is relative to the folder, `build_sha256` the hash of its manifest; `builds`
  lists every build played on, newest last.
- `party` values left null are the first home's at the present.
- `calendar` is the local calendar the table reads (null: standard dates). Every stored
  date is standard.

`revealed.jsonl`, one line per reveal:

```json
{"id": "town-7k2m9qx4hd3f", "level": "known", "date": {"year": 2950, "day": 121, "precision": "day"}}
{"id": "kingdom-2c9v5m1x8qpa", "level": "rumour", "date": {"year": 2950, "day": 121, "precision": "day"}, "via": "telling-3f9a0c2k7m1q"}
{"area": {"lon": 58.38, "lat": 24.98, "km": 12}, "map": "local", "date": {"year": 2950, "day": 122, "precision": "day"}}
```

`frozen.jsonl`, one stored row per line, `row` naming its shape (`entity`, `event`,
`fact`, `name`, `detail` or `telling`):

```json
{"frozen": {"year": 2950, "day": 121, "precision": "day"}, "row": "detail",
 "value": {"id": "town-7k2m9qx4hd3f", "date": {"year": 2950, "precision": "year"},
           "size": 8123, "band": 2, "level": 2, "kingdom": "kingdom-2c9v5m1x8qpa",
           "state": "standing", "flags": ["port"]}}
```

A `detail` is the values of a town's page box at the date, from the snapshot at or
before it. A stored entity, event or fact has `origin: "stored"`.

`log.jsonl` holds authored events in the scenario's event shape with
`strength: "must"` and the identities `event-log0001`, `event-log0002`, and so on
(authored keys, so they cannot collide with generated ones).

### Commands

```text
map-maker history campaign new BUILD --home TOWN --present DATE --output DIR
map-maker history campaign reveal DIR ID [--level known] [--heard-at TOWN --source S] [--date DATE]
map-maker history campaign reveal DIR --area LON,LAT,KM --map region|province|local [--date DATE]
map-maker history campaign freeze DIR ID [--heard-at TOWN --source S] [--date DATE]
map-maker history campaign log DIR EVENT.json
map-maker history campaign advance DIR DATE
map-maker history campaign use DIR BUILD
map-maker history campaign check DIR
```

DATE is `YEAR` or `YEAR/DAY` in the standard calendar; `--date` defaults to the present.

- `new` refuses an existing folder and a home that does not stand at the present.
- `reveal ID` freezes the row as `freeze` does and appends a revealed line. With
  `--heard-at` and `--source` it reveals what that source gives: the telling at rumour,
  with each row the telling names at rumour (`via`), or the row at its level there.
  Levels only rise: a reveal at or below the stored level appends nothing.
- `reveal --area` appends an area line; LW-G5 stores its map data.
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
  Its start defaults to the present and must lie from the last snapshot at or before the
  present to the present.
- `advance` moves the present forward, never past the build's last year. It prints the
  rows that entered the party's common knowledge between the two dates, and warns when
  log events are not yet in the build.
- `use` points the campaign at a build continued from its build (LW-F3's manifest names
  it as the parent, from a year at or before the present), adds it to `builds`, and runs
  `check`.
- `check` lists the build's rows that stored wins leaves out (rule 2 below), revealed
  identities the build lacks (kept from the store), and log events not in the build.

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
   date, even when the town has shrunk below their rank.
4. **Offices:** a stored `holds` fact wins for its span. Formula tenures overlapping it
   end at its start and resume at its end with the formula's next holder.
5. **Names:** stored name, then the scenario's, then a renaming inside history, then
   the formula. A sound set changed later renames nothing stored.
6. **Tellings:** a stored telling of a row, town and source is given instead of a new
   one, whatever the settings.
7. **Town details:** a page's box of current values at a date up to the last freeze
   reads the stored detail at or before that date.
8. **Knowledge:** a revealed row is at least at its revealed level for the party,
   whatever the formula gives, and the export writes it from its stored copy.

### The log in a continued build

`map-maker history continue BUILD --scenario FILE --campaign DIR --output NEW` (LW-F3's
command with a new option):

- the scenario is FILE with the log's events and every stored event dated after the
  last snapshot at or before the present added as authored events with
  `strength: "must"`;
- the build continues from that snapshot, so earlier centuries are copied as data and
  what was shown since the snapshot happens again;
- the new manifest records the campaign's hash beside the parent.

An event that cannot be honoured stops the build, as any authored entry does. Then
`campaign use DIR NEW`.

### Map data kept with a campaign

The contract with the terrain track for ADR-0167's decision 6; LW-G5 builds it.

- **What is kept:** for an area revealed at map level L, the composed map of every
  level from region to L over the area's disc: the fields a theme draws, on
  world-fixed cells of the cubed sphere, never tiles or window pixels.

  | Map level | Mesh spacing | Cell level | Cell (6,000 km planet) |
  |---|---|---|---|
  | region | 5 km | 12 | 2.3 km |
  | province | 1 km | 15 | 288 m |
  | local | 200 m | 17 | 72 m |

  Each cell holds the elevation with display valleys and their depth, the land share,
  the water class (lake, salt lake, playa, ice), the ice surface, volcanic and basalt
  cover, annual temperature and precipitation, the uplift rate, and the four cover
  fields of LW-I1. Rivers are kept as lines on the sphere with discharge, main stem and
  whether they run dry.
- **Form:** blocks of 256 × 256 cells, `tiles/<level>/<face>/<bi>-<bj>.npz`, each with a
  mask of the cells inside revealed areas; `tiles/index.json` with the planet build's
  hashes, the regional algorithm and level settings at freeze time, and the blocks.
- **How a map reads it:** a regional window takes the kept fields of its level's cells
  instead of composing them. Tiles are made only for pixels outside kept cells, and the
  seam is feathered over three cells. Inside, rivers are the kept lines; outside, the
  window's own, cut at the edge. A change of the regional algorithm or the tile
  settings therefore changes nothing in a revealed area. Display shading finer than a
  cell is drawn anew. The planet map comes from the planet build, which never changes.
- **Size,** at an estimated 10 bytes a cell compressed: a town's surroundings of 10 km
  at local level about 1 MB, a province map of 100 km radius 4 to 5 MB, a region map of
  600 km about 2.5 MB. Fifty towns, twenty provinces and five regions take about
  150 MB.
- **Terrain modules that change:** `terrain/adapters/frozen_terrain.py` (new: blocks,
  writing, reading, sampling); `terrain/pipeline/planet_grid.py` (a position's cell and
  block at a level); `terrain/application/planet_region.py` (`region_window` and
  `build_region` take kept data); `terrain/adapters/planet_region.py` (`compose_window`
  pastes kept fields and lines); `terrain/planet_ui.py` (the zoom reads a campaign's
  map data); `cli.py` (`world region --frozen DIR`).

- **Build:**
  - `history/domain/campaign.py`: the campaign, reveal lines, stored rows, details and
    the precedence of stored wins.
  - `history/adapters/campaign_files.py`: reading and appending the files, sorted
    keys, a refusal to write from anything but the commands.
  - `history/application/campaign.py` and the commands above.
  - Stored wins in names (LW-C1), pages (LW-C2), residents (LW-D2), offices (LW-D3),
    tellings and `learn --campaign` (LW-G2), `export --campaign` (LW-G1), and
    `continue --campaign` (LW-F3).
  - `schemas/history/campaign-v1.schema.json`.
- **Gate:**
  - a frozen person is the same after the trades table, lifespans and knowledge
    settings change, and stays in its town's list after the town shrinks below its
    rank;
  - a revealed town's page, for the game master and in the player export, is
    byte-identical after logging an event at the present, continuing with the campaign
    and `use`;
  - the campaign's file hashes are unchanged by `history build`, `continue`, `export`,
    `learn` and `pages`;
  - a reveal at a lower level changes nothing; a revealed telling and the rows it names
    are in the export; a revealed row the continued build no longer has is still in it;
  - the same commands on the same build give byte-identical campaign files.
- **Leave out:** the map data (LW-G5); editing stored rows by command; several parties;
  merging campaigns; amending the root `AGENTS.md` for formats, which happens with the
  first real freeze.

## LW-G4: Hooks and prophecies

- **After:** LW-F2, LW-G2.
- **Build:** hooks from what is open at the present (a disputed throne, a client
  about to rise, a town on a raid's way, heirs of a fallen house, refugees), ranked by
  nearness to the party; a prophecy as the telling of a future authored event.
- **Gate:** every hook names the rows it comes from; a prophecy never shows the true
  date and place together.
- **Leave out:** plots written as stories.

## LW-G5: Map data kept with a campaign

- **After:** LW-G3, LW-I1.
- **Read:** [the contract](#map-data-kept-with-a-campaign);
  [ADR-0086](../../../adr/0086-regional-planet-detail-from-blended-tiles.md),
  [ADR-0088](../../../adr/0088-nested-regional-detail-levels.md),
  [ADR-0112](../../../adr/0112-regional-waters-on-sphere-cells.md),
  [ADR-0113](../../../adr/0113-regional-tiles-on-world-fixed-nodes.md); the terrain
  `AGENTS.md`; `application/planet_region.py`, `adapters/planet_region.py`
  (`RegionWindow`, `compose_window`, `TileStore`), `pipeline/planet_grid.py`.
- **Build:** the terrain modules of the contract; a freezer in terrain's application
  layer that composes the windows of an area level by level, at about one pixel per
  cell, and writes their fields and river lines into blocks; `campaign reveal --area`
  calls it with the campaign's `tiles/`; `world region --frozen DIR`; the World tab's
  zoom with a campaign's map data; the planet guide.
- **Gate:**
  - with the regional algorithm identifier changed in a test, a window over a revealed
    area gives the kept fields and river lines exactly;
  - with unchanged algorithms, a window half over a revealed area matches a fresh one:
    elevation within 0.5 m RMS away from the seam, 99 % of river pixels within 1.5
    pixels;
  - a window wholly inside a revealed area makes no tile;
  - blocks of another planet build are refused;
  - the size of a local, a province and a region reveal on Aethelara is measured and
    written into the data model;
  - the zoom with a campaign is inspected in the running app.
- **Leave out:** the planet map, which never changes; display shading finer than a
  cell; battle maps (LW-I10).
