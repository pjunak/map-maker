# Track G: knowledge and play

What the players may know, and a world in play. Built are the knowledge formula, the player
version, the campaign with its forecast, the local events and the record of what was told
([guide](../../../world-history.md#play-a-campaign), [rules](../rules.md#knowledge)).
[Board](README.md#board)

## LW-G2: Rumours and sources

- **Checked 2027-01-01:** right. Accounts came after it was written: a telling heard from a
  source must become an account when the party is told it (an entry of `journal.toml`), and the
  twin tests of the player version must hold for tellings. A source set by hand is a fact of
  the scenario, and a build refuses every such fact today: this package takes the predicate
  `source` out of that refusal.
- **After:** nothing open.
- **Read:** [knowledge](../rules.md#knowledge); `history/domain/chance.py`; `history/domain/ids.py`;
  [scenario](../scenario.md#top-level) (`facts`).

### Sources

A source is a place where the party can learn. It is the observer at that town and
date with the source's terms in the formula.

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
  that town (with a campaign, higher than what the party knows);
- at a tavern, the 12 with the largest score·ln 2 plus a Gumbel draw (salt
  `tavern.list`) keyed by the telling's identity and the year: the list holds for a year
  and changes the next; at other sources, the highest scores, ties by identity;
- each with its level, what the party hears (the telling, or the row cut to its
  level) and, for the game master, the true row beside it.

The worked cases at sources, with the defaults:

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
  - The player version writes tellings; `player-v1` gains the telling's row.
- **Gate:**
  - a tavern's list is the same on every call for one date, and over 20 towns differs
    in at least half of them a year later;
  - over 20 towns of the reference history with both, the median age and the median
    hours of a level-3 library's list exceed the tavern's;
  - every telling names its true row and changes one or two fields; the same row,
    town and source give the same telling at any hearing date; an export with tellings
    passes the leak check;
  - the cases above give their levels.
- **Leave out:** who tells it (persons of track D can be attached later); handouts
  (LW-J11); several tellings of one row at one source.

## LW-G3: A rebuild of a world in play

- **Status:** design first. The record of what was shown, the journal and its accounts, is
  built ([guide](../../../world-history.md#write-down-what-you-told),
  [data model](../data-model.md#campaign)). Until this step is built nothing the party does
  changes the world, and no build is continued from a campaign's present.
- **Checked 2027-01-01:** the principle and the gate hold. Whether a rebuild is a check
  against the record with waivers [awaits the owner](../README.md#what-is-not-decided).
- **After:** LW-F3, LW-D3.
- **Read:** [ADR-0167](../../../adr/0167-a-campaign-freezes-what-was-shown.md); the rules R1
  to R7 in the
  [outcome of the development review](../../../research/reviews/2026-12-21-outcome-of-the-development-review.md#when-harm-happens-and-what-a-later-change-may-touch);
  `application/journal.py`, `pipeline/accounts.py`, `pipeline/forecast.py`.

The pass that designs the step works the text below out against the rules R1 to R7. The
principle: **nothing dated at or before the present changes.** The past is copied,
the acts of the party are imposed, and only rows after the present are new. The accounts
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

1. Each rule first applies the imposed rows of its kinds through their levers, as
   authored events are applied with a forced outcome, keyed by their own identities.
2. A row a rule generates with the identity of an imposed row is that imposed row,
   never a second one.
3. Every row the step adds is dated after P: the placement (`domain/placement.py`) takes P
   as a lower bound, and a new event whose drawn year falls at or before P is drawn again by
   hash inside the years after P. An event whose drawn year is already after P keeps it.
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

## LW-G5: Map data kept with a campaign

- **Checked 2027-01-01:** right in what it keeps and where it enters (`region_window`,
  `compose_window`, `TileStore`). Written before the relief from Earth patches
  ([ADR-0193](../../../adr/0193-relief-may-be-stitched-from-earths-patches.md)): check that the fields below are all a theme draws
  there, and measure the size of a block again.
- **After:** nothing open.
- **Read:** [the contract](#what-is-kept-and-where-it-enters);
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

### What is kept, and where it enters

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
  | tree, grass, bare and wetland cover | uint8 each, /255 |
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

## LW-G7: Legends

- **Direction:** a legend is a kind of telling of LW-G2 with access set per source; the
  truth waits at a deeper source. It takes in prophecies, to try as a telling whose words
  are frozen when heard and that hides its date or its place; whether prophecy is generated
  at all [awaits the owner](../README.md#what-is-not-decided)
  ([outside view](../../../research/living-world/2026-12-03-outside-view-on-the-living-world.md#play-packages-that-need-a-design)).
- **Status:** design first. **After:** LW-G2.
- **Checked 2027-01-01:** right.
- **Settle:** an account set by hand that differs from the truth: "everyone believes a
  dragon destroyed the city; in truth it was a pestilence". How the owner writes it on
  an event; which tellings of LW-G2 give the legend and from what level the truth;
  that the game master's pages show both and the player export only what a level
  gives. A prophecy is the telling of an event of the
  forecast or of a future authored event, and never shows its true date and place together.
