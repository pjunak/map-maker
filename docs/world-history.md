# Generated history

`map-maker history` generates a history on a finished planet build: a people spreading over
the land, towns, kingdoms, their relations and wars, raids, unions, risings and faiths, century
by century over three thousand years. All of it is made up: plausible, not real.

There are three kinds of folder. None ever changes the history it was made from:

| Folder | Made by | Holds |
|---|---|---|
| history build, `my-planet.history` | `history build` | the whole history, for the game master |
| campaign, `saturday.campaign` | `history campaign new` | a game played on a build: today's date, the party, your changes and notes |
| player version, `party.player` | `history campaign export`, `history export` | only what the party knows |

Everything has an **identity** that never changes, such as `town-7k2m9qx4hd3f`. `history find`
prints it, and it stands at the top of a thing's page. Dates are of the world's standard
calendar, a year or a year and its day: `1411/81` is day 81 of 1411, and a year has 360 days
unless the scenario says otherwise.

What is planned next is on the [board](strategy/living-world/work/README.md#board); why things
are as they are is in [the decisions](decisions/living-world.md).

- [An evening at the table](#an-evening-at-the-table)
- [Start a scenario](#start-a-scenario), [build the history](#build-the-history),
  [read a build](#read-a-build), [shape the history](#shape-the-history),
  [compare two builds](#compare-two-builds), [see a build on the map](#see-a-build-on-the-map)
- [Play a campaign](#play-a-campaign), [local events](#local-events),
  [give the players what they know](#give-the-players-what-they-know)
- [Time and memory](#time-and-memory)

## An evening at the table

Once, when the campaign begins. Look up the town the party is in, then begin there:

```powershell
map-maker history find my-planet.history silver --kind town
map-maker history campaign new my-planet.history --output saturday.campaign --date 1411/81 --place town-7k2m9qx4hd3f
```

**Before the session.** On a large world a command takes from half a minute to two minutes
([figures](#time-and-memory)), so do this before anybody arrives:

```powershell
map-maker history pages saturday.campaign --near town-7k2m9qx4hd3f,100
map-maker history campaign forecast saturday.campaign --km 300
map-maker history campaign cards saturday.campaign --pin card-moved-stone
map-maker history find saturday.campaign mill
```

- `pages` writes the pages of everything within 100 km of the town.
- `forecast` lists what is to come near the party. Cancel or move what does not suit you
  ([how](#change-what-is-to-come)).
- `campaign cards --pin` keeps a local event you want to play; without `--pin` it lists them.
- The first `find` on a new day makes its index, which takes a minute. Later ones answer at once.

Then read `now.md` in the campaign's folder: where the party is, what goes on there and nearby,
what is under way and what is to come. It links to the pages you have just written. For a map,
open the campaign [in the app](#see-a-build-on-the-map).

**At the table.** Keep `now.md` and `pages/` open in any program that shows Markdown. Both are for
you alone. The pages hold nothing that is still to come, but they tell what only you know: what
is secret is not marked, and your notes stand there too.

```powershell
map-maker history find saturday.campaign mill --kind town
map-maker history know saturday.campaign kingdom-2c9v5m1x8qpa
```

`find` looks up what the players ask about. `know` says how much their home town knows of it; it
takes about 45 seconds.

**Afterwards.** Write what you told the players into `journal.toml` in the campaign's folder
([how](#write-down-what-you-told)). Then say what became of the local event, move the date,
then the party, and make the players' new version:

```powershell
map-maker history campaign cards saturday.campaign --played card-moved-stone --end 1 --note "the stone went back"
map-maker history campaign advance saturday.campaign +21
map-maker history campaign place saturday.campaign town-2c9v5m1x8qpa
map-maker history campaign journal saturday.campaign
map-maker history campaign export saturday.campaign --output party-2.player
```

Give the folder `party-2.player` to the players, never the campaign's.

## Start a scenario

The planet build needs its climate, which it has unless it was built with `--climate-passes 0`
([planet guide](world-planet.md#run-it-from-the-command-line)).

A scenario is one JSON document with everything you set for a history: the planet build, the
seed, the years, settings and overrides, peoples, faiths, events, names and texts
([what it can say](strategy/living-world/scenario.md),
[schema](../schemas/history/scenario-v1.schema.json)). Start one that names only its planet
build; every other key has a default:

```powershell
map-maker history new my-planet
map-maker history names my-planet.scenario.json
```

- **`new`** writes `my-planet.scenario.json` beside the build, or the new file that `--output`
  names. A relative planet path is read from the scenario's folder.
- **`names`** prints sample names of each people and kind, 40 unless `--sample` gives another
  number up to 1,000, so that you can judge the sound sets.

A scenario that names no race has one default people with the sound set `sounds-river`.

## Build the history

```powershell
map-maker history build my-planet.scenario.json --output my-planet.history
map-maker history build my-planet.scenario.json --output my-planet-early.history --until 1000
```

The build runs from the scenario's first century (`span.first`, 100 by default) to `--until`, a
century of the span (by default its last, 3000). The output folder must not exist. Ctrl-C stops
the build. A folder without `manifest.json` is not a build, so after a stop or a failure you can
delete it. A build cannot be continued later: to change something, build again into a new folder.

`scenario.resolved.json` in the build is the scenario with every default filled in, including
the faiths the build planned and the tables of trades and notables. Building that file again
gives the same history. To change a generated thing, copy that file and edit the copy.

Beside it the build holds a folder for each century: the state of the world at its end, what
happened in it, and what became of the scenario's entries in it
([the build on disk](strategy/living-world/data-model.md#the-build-on-disk)).

**What a build refuses.** The scenario can say more than a build can do. A build stops before it
starts and names what it does not do; the codes are packages of the
[board](strategy/living-world/work/README.md#board):

| In the scenario | Waits for, or use instead |
|---|---|
| traits other than 1 (of a race, a people or an override); a habitat | LW-H1 |
| more than one people; homelands set by hand; an event of kind `died_out` | LW-H2 |
| `span.population`, `span.age` | LW-B11 |
| an event of kind `flood`, `eruption`, `earthquake`, `pestilence`, `drought`, `cold_spell` or `sea_wave` | LW-E3; a `custom` event that kills people or lowers harvests works now |
| towns and other things set by hand in `entities`, except regions and deities; `facts` | LW-E4 |
| `campaign`, `battle`, `siege`, `reign` | LW-F1 |
| `knowledge.sources` | LW-G2 |
| `faith_founded`, `schism` | set the founding in the scenario's `faiths` |
| `spared` | written by a [ward](#ward-a-town) |
| any other kind of event not listed [below](#set-events-and-overrides-by-hand) | a `custom` event with effects; a war is the relation `hostile` |

The keys `offices` and `fields` are accepted, but nothing uses them.

## Read a build

```powershell
map-maker history pages my-planet.history
map-maker history pages my-planet.history --near town-7k2m9qx4hd3f,50 --output around-home
map-maker history find my-planet.history silver --kind town --near 61,27,300
map-maker history people my-planet.history town-7k2m9qx4hd3f 1450 --count 20
```

### Pages

`history pages` writes a wiki for the game master: linked Markdown pages under `pages/` in the
build, or in the folder that `--output` names.

| Option | Does |
|---|---|
| `--output DIR` | another folder: a new or empty one, or one an earlier run wrote (it holds the file `.history-pages`). Any other folder is refused, and so is one inside a build or a campaign, so your own notes are safe |
| `--only KIND` or `--only ID` | only the pages of a kind (`town`, `sack`, `event` for every event) or of one thing; repeat it for more |
| `--near LON,LAT,KM` or `--near ID,KM` | only what lies so near a place or a thing; with `--only`, only those of them |
| `--least-importance N` | leaves events below this importance (0 to 1) out of the timelines |

A run rewrites only pages whose text changed and removes pages of things no longer there.
`index.md` comes last, so pages without it are unfinished. A part (`--only`, `--near`) has no
index, and its pages link only to pages that exist. The page of an event you set tells what
became of it; `fates.md` of a whole run lists every entry of the scenario.

Long lists are cut by importance, so a page stays short however long the history:

- The importance is that of [`history know`](#give-the-players-what-they-know) at the build's
  last year: a town by its people, a kingdom by the people of its land, an event by its kind and
  the people it touched. What had ended by then counts as it was at its greatest.
- A row of a box names the 20 greatest things and links to a list of them all.
- A timeline keeps 50 events: those that begin or end the thing, then those it led, then the
  others it took part in, then those that only changed something about it. It counts the rest by
  century and links to the whole timeline. A line tells five of the changes an event made, and
  the event's own page tells 50 and links to the rest.
- No page passes 1 MB. A longer list is split by first letter (`_kind/town/b.md`), by century
  (`_event/founded/1200.md`) or by kind (`_century/2700/sack.md`).

Pages and search call a thing by the name it has at the build's last year. A name you set in the
scenario comes before one the history gives.

### Search

`history find` finds things, events and facts. It needs words or at least one option:

| Option | Keeps |
|---|---|
| words | names and texts that hold each word, as the start of a word. Former names count too |
| `--kind KIND` | an entity kind, an event kind, or `event` for every event |
| `--from YEAR`, `--until YEAR` | what lasts into the first year or later; what began by the second |
| `--near LON,LAT,KM` | what lies so near a position |
| `--linked ID` | what is linked to this thing, either way |
| `--at YEAR` | lists the facts that held in that year instead; not with `--from` or `--until` |

The first search writes an index, `index.sqlite`, into the build.

### Residents

`history people` lists the residents of a town in a year of the build, with sex, age, family and
trade; `--count` lists only the first. It takes a build, not a campaign, and gives identities,
not names. The people of [local events](#local-events) are the same ones, with names.

### Local events of any town

`history cards my-planet.history --near town-7k2m9qx4hd3f,30 --date 1411/81` tells what goes on
about a town on any day; see [local events](#local-events).

## Shape the history

A first build is generated from the seed and the land. To change it, edit the scenario and build
again: set events that must happen, override settings for a time and a place, spare a town from
harm. Then [compare the two builds](#compare-two-builds). Names and texts of your own go into the
scenario's [`names` and `text`](strategy/living-world/scenario.md#names-and-text); they too need
a new build.

An identity stays the same in a new build as long as the thing itself is made the same way, so
take identities from the first build's pages.

### Set events and overrides by hand

Events and overrides are lists in the scenario
([their form](strategy/living-world/scenario.md#events)). An event acts forward only: the
centuries before the one it starts in are built as without it. Things are named by identity or by
a selector such as the kingdom that holds a place, looked up in each century. An entry that
cannot be honoured stops the build with a message that names it and the reason: nobody holds the
place, the kingdom does not exist then, a client has no overlord.

| Kind of event | Does |
|---|---|
| `union` | merges by arms every kingdom with its heart in the circle of `where` into the one that holds its place, for the event's years. With `outcome.merge` false they become clients; with `outcome.outlasts` false the union ends with its years |
| `client_rose`, `province_rose` | the client or province named, or every one with its heart in the area of `where`, rises. `outcome.winner` sets who wins, otherwise the rule decides. `strength` `likely` with `odds`, or `never`, changes the chance instead |
| `court_converted` | the `court` takes the `faith` and keeps it for the event's years |
| `custom` | only its effects, from the list below |

| Effect of a custom event | Does |
|---|---|
| `relation` | sets how two kingdoms stand: `hostile` (a war, which also keeps the two out of one bloc), `allied`, `neutral`, `client` or `free` (no overlord) |
| `strength` | multiplies what a kingdom counts for, for some years |
| `belief` | gives a share of an area or a kingdom a faith |
| `people` | kills a share of the people of an area |
| `harvest` | lowers the harvest of an area for some years |
| `protect`, `size_band` | [wards a town](#ward-a-town) |

The effects `town_damage`, `site`, `route`, `rule`, `shares` and `knowledge`, and `people` moved
to another place, are refused: no rule reads them.

**Overrides.** One for the whole world may set any setting but those the world reads once: the
settings of the `people` group, `FAITH` and a few more (`WORLD_SETTINGS` in
[`pipeline/world.py`](../src/map_maker/history/pipeline/world.py)). Set those in the scenario's
`settings`. One for a circle, a region, a people, a faith or a kingdom may set:

- `DIVISION` (`divided` or `united`), not for a kingdom;
- the settings of risings (`RISE…`, `REVOLT…`), of absorbing (`ANNEX…`, `UNION_BREAKS`) and of
  yielding (`YIELD…`); the exact list is `SCOPED_SETTINGS` in the same file.

What each setting means, with its bounds and default, is in
[`domain/settings.py`](../src/map_maker/history/domain/settings.py); what the rules do is in
[the rules](strategy/living-world/rules.md).

### When an entry acts

The history is worked out a century at a time. An entry holds whole days: from the day it starts
(day 1 when only a year is given) for as long as it `lasts`; without `lasts` the one day it is
dated to, or that whole year. How exactly that is kept depends on the rule:

| Entry | Acts |
|---|---|
| `people` | in the decade that holds its first day |
| `harvest` | in each decade by the share of it that it covers |
| `belief` | once, in the century of its start |
| `strength` | in every century its years touch, by the share they cover: a factor of 1.5 for 40 years of a century counts 1.2 there. Whether a rising client breaks free is decided by the strengths of the first day of that year, each in full |
| `relation`, `size_band`, `court_converted` with `lasts` | at the end of every century whose last day it holds. In the century its years end in, the rules decide again. One that lies inside a single century leaves that century's end alone: an overlord or a creed then holds from its start to its end and what was before returns; any other relation is only its own event; a size band holds nothing (`not_reached`) |
| `union`, `client_rose`, `province_rose` | in every century its years touch, with its wars and risings dated in its years |
| a ward | on exactly the days it holds ([ward a town](#ward-a-town)) |
| an override | on the whole centuries whose last year lies in its years. Start it in the first year of a century and let it last whole centuries to get exactly its years |

An event you set is recorded with its own date. What it causes names it as the cause and is dated
in its years, unless something else it follows ends later.

### What became of an entry

Every century records, for each entry whose years touch it, whether it was `honoured`, `in_part`,
`overridden` or `not_reached`, and why
([ADR-0172](adr/0172-entries-have-an-order-and-report-their-fate.md)). For an event it also gives
a fit: what the rules would have done, what was imposed, and a score from 0 (against the history)
to 1 (it would have happened anyway). The build prints a summary at its end:

```text
Fates of 4 entries over 5 centuries (fates.jsonl in each century):
  honoured 2, in part 1, overridden 0, not reached 1; outside the built years 0
  in part      /events/0 event-the-long-war: honoured in 1 of 3 centuries; 1500: ... (not_held) (+1 more)
  not reached  /overrides/1: honoured in 0 of 5 centuries; 1500: No place or kingdom of its scope read ... (found_nothing)
```

An entry is named by its place in `scenario.resolved.json` (`/events/0`, `/overrides/1`).

| Note | Means |
|---|---|
| `not_held` | the rules could not set the relation |
| `missed` | a kingdom of a union's circle stayed outside its realm |
| `caused_late` | something it caused starts after its years |
| `whole_century` | an override's years cut a century; it held for the whole of it |
| `narrower_scope`, `later_entry` | another override won there |
| `against_setting` | an event won over this override |
| `outcome_set` | another entry decided how this rising ended |
| `gave_way` | a later entry of the same century set the same thing otherwise |
| `found_nothing` | no place or kingdom in its scope read it |
| `harm_without_rule` | a ward names a harm that no rule makes |

- **Between overrides** the narrower scope wins, then the later entry. An event wins over an
  override where it acts.
- **Two events that set one thing differently** in years that meet stop the build, naming both.
  A thing is a kingdom's overlord or rising, how two kingdoms stand, the realm of a province, a
  court's creed, a place's faith or a town's size. Where the scenario names the thing, the build
  stops before it starts; otherwise in the century that shows it. Equal settings agree, and so do
  size bands that overlap. If their years do not meet, the later event's setting is the one
  that the century ends with.

### Ward a town

A ward spares a town the harms you list and may hold its size in a band. It is a `custom` event
with the effect `protect`, `size_band` or both, on a town named by the identity a first build gave
it ([their form](strategy/living-world/scenario.md#wards)):

```json
{"id": "event-the-quiet-ward", "kind": "custom", "start": {"year": 701},
 "lasts": {"years": 2300}, "cause": {"kind": "divine", "by": "deity-the-quiet-lady"},
 "effects": [
  {"lever": "protect", "target": "town-7k2m9qx4hd3f",
   "harms": ["raid", "sack", "conquest", "unrest", "pestilence", "drought", "cold_spell"]},
  {"lever": "size_band", "target": "town-7k2m9qx4hd3f", "least": 8000, "most": 20000}]}
```

| Harm | The town is spared |
|---|---|
| `raid` | a raid that reaches it as its prize or takes its stronghold. The stronghold falls; the raid goes on to the next prize or home |
| `sack` | plunder by an army on its march, or in land that changed hands |
| `conquest` | its sack when its kingdom is taken, partitioned, subjected or falls into chaos, and the storm of a conqueror who moves his court in. The kingdom still falls, and he moves in all the same |
| `unrest` | plunder in unrest |
| `pestilence` | the deaths of one that starts on a day the ward holds, in the town and its market area: the places that have it as their nearest town on foot |
| `drought`, `cold_spell` | the dearth of the days the ward holds, in the town and its market area |
| `flood`, `eruption`, `earthquake`, `sea_wave` | nothing: no rule makes them (LW-E3) |

- **Days.** A ward from day 118 of 1411 leaves a sack of day 117 and turns away one of day 118. A
  harm known only to its year counts on that year's first day.
- **Before its first day** the history is the same as without it, with one exception: people are
  counted before the kingdoms of their century, so a ward against a pestilence, drought or cold
  spell can change borders dated earlier in that century.
- **What one war does to one town is one act.** A ward against `conquest` alone leaves the plunder
  of the same war.
- **Harms add up with less and less weight.** The first plunder of a century takes a share of a
  town's trade for good, the second half of that share, the third a quarter. A ward that turns the
  first away lets the next count as the first. A sack of the capital alone is a blow the town
  regains.
- **The band** scales the town to between `least` and `most` people at the end of every century
  whose last day the ward holds.
- **What a ward does not do.** It does not stop the town's own fire or small flood, nor its market
  from failing. A warded town that is not there in a century of the ward (not founded, or
  deserted) stops the build.
- **The record** has an event `spared` for each harm turned away, on its day, with its cause and
  the ward. The ward's fit says how many harms it turned away and what the band did.

### Compare two builds

```powershell
map-maker history diff before.history after.history
map-maker history diff before.history after.history --near town-7k2m9qx4hd3f,500 --from 1401 --until 1800 --output rows.jsonl
```

`history diff` shows what an edit did: the entries that differ between the two scenarios; then,
century by century, the things, events and facts added, removed or changed, by kind; then their
counts by distance from the places the differing entries name (within 100 km, to 500, to 2,000
and further). Two builds that do not differ print nothing. Both must be of one planet build.

| Option | Does |
|---|---|
| `--near LON,LAT,KM` or `--near ID,KM` | measures from this place and leaves out what lies farther or has no place |
| `--from YEAR`, `--until YEAR` | keep the centuries that hold those years, whole |
| `--output FILE` | writes the differing rows to a new file, one JSON object a line: `change`, `century`, `shape`, `kind`, `id` (for a fact `s`, `p`, `op` and `o` or `v`), `fields` and `km` |

- Things and events are matched by identity. A row that moved to another century reads as removed
  there and added here.
- The state at a century's end and the fates of entries are only named when they differ.
  Centuries that only one build has are named and not compared.
- The first run writes the search index of each build, which takes a while on a whole history.

## See a build on the map

In the desktop app open the planet build the history was made on
(`map-maker terrain gui --planet FOLDER`, or **Open planet…**), choose the **Planet** maps and
press **History…**. The folder may be a history build, a campaign or a player version. A build of
another planet is refused. A player version does not name its planet, and a planet generated in the
app has no build to compare; there only the mesh is checked (the same world, node count and seed).

- **Year:** the box beside the layers. Kingdoms, empires, leagues, faiths, roads, relations and
  town sizes are those at the end of the year's century (401 to 500 show 500). Towns, strongholds,
  wars and raids appear up to the year itself.
- **Political:** a map in the planet's list while a history is open: kingdoms over quiet relief,
  neighbours in different colours.
- **Layers:** kingdoms, empires (a crown with its clients), leagues, faiths, land disposed to
  division, relations, roads, strongholds, towns, capitals, wars, raids and names, each switched
  on or off over any map, in every projection and on regional maps. Lesser roads and smaller towns
  appear as you zoom in. Names are placed by importance and never cover one another. Wars and
  raids are marked where they were decided; their ways are not stored.
- **GeoJSON…** writes the layers shown, for the year, as one file.

**A campaign** shows its present day only, with your changes: who holds the land, the towns and
strongholds, capitals, leagues and clients, and the wars and raids of the century so far. When a
town falls, the land nearest to it passes with it, so the borders a campaign reaches differ a
little from those of the build's next century. People, faiths, roads and town sizes are those of
the century before the campaign began; a town founded since is drawn in the middle size. Relations
and land disposed to division are missing. Open the campaign again after a change.

**A player version** shows only what it holds, at its date: the kingdoms, towns by size, capitals
and names the party knows. It has no roads, faiths, empires, leagues, relations, wars or raids.
The layer **Unknown land** covers what the party does not know: blank paper on the parchment map,
flat grey on the others. Opening a build and then its player version shows both maps in turn.

## Play a campaign

A campaign is a game played on a history build. Its folder keeps today's date in the world, where
the party is, what you have changed and what the players were told. The build never changes, so
several campaigns can be played on one.

```powershell
map-maker history campaign new my-planet.history --output saturday.campaign --date 1411/81 --place town-7k2m9qx4hd3f
map-maker history campaign advance saturday.campaign +21
map-maker history campaign place saturday.campaign town-2c9v5m1x8qpa
map-maker history campaign place saturday.campaign --lon 104.9 --lat 16.2 --left 1411/93
map-maker history campaign forecast saturday.campaign --until 1412/200 --km 500
```

- **`new`** begins a campaign. The party is in the town of `--place`, which is its home too unless
  `--home` names another (repeat it for several homes). A party in the wilds takes `--lon` and
  `--lat` and then needs `--home`. `--people`, `--faith`, `--kingdom` and `--order` say what sets
  the party apart from its homes; `--secret` sets the secret of the players' keys.
- **`advance`** moves the date forward, by days (`+21`) or to a day (`1411/102`), and tells what
  has happened meanwhile, the nearest first: what began, what ended, which towns changed hands.
  One long step gives the same as several short ones.
- **`place`** says where the party is now. Give it on arrival, after the days of the journey;
  `--left` is the day it set out, otherwise it left on the day it arrived. A second `place` on
  the same day puts the first right.
- **`forecast`** lists what is to come by date, a year ahead unless `--until` names another day,
  with the distance from the party. `--km` keeps what is near. The word `event-…` at the end of a
  line is the event's name for [changing it](#change-what-is-to-come).
- **`cards`** keeps [local events](#keep-the-events-you-use); **`journal`** reads back
  [what you told](#write-down-what-you-told); **`export`** makes the
  [players' version](#from-a-campaign).

**When to begin.** Take a day in the first twenty years of a century, such as 1401 to 1420. Some
changes have no date: the build only knows that they had happened by the end of a century, and a
campaign lets them all happen on its last day. The build should also run on for about a century
after your first day, since what lies ahead is read from it; `new` says how many years are left.
A campaign cannot begin in the first century of a build.

**Time only moves forward.** After a wrong step, set `present` in `campaign.json` back by hand and
run `history pages` on the campaign, which also writes `now.md` anew.

**A campaign stays on its build.** If the build's folder holds another build, every command says
so. A campaign cannot be taken over to a rebuilt history, so keep the build as long as you play.

### The page of the present

Every command that changes the campaign writes `now.md` again. It is for you alone and says:

- what stands where the party is, who holds it and who rules there, on that very day;
- the last five entries of your journal, with your notes;
- the [local events](#local-events): up to four in the town in full, up to eight more that would
  fit, and up to six within 30 km by a sentence each;
- what is under way, such as a war or a drought, and since when. How it ends stands under it,
  marked as secret;
- what comes in the next 30 days, the next year and the next ten years, up to 15 entries each,
  the nearest first; a war stands with its sacks and the towns it takes;
- what no longer fits after your changes.

The history gives most events only a year. The campaign gives each a day in that year, always the
same one and never before what caused it; the forecast marks it as `drawn`. More than ten years
ahead it says "about 1430". Once the date has passed such an event, its day is kept.

### Look things up in a campaign

```powershell
map-maker history pages saturday.campaign --near town-7k2m9qx4hd3f,500
map-maker history find saturday.campaign mill --kind town
map-maker history find saturday.campaign --at 1411 --linked town-7k2m9qx4hd3f
map-maker history know saturday.campaign kingdom-2c9v5m1x8qpa
```

These take the campaign's folder in place of the build and show the world on the campaign's day,
with your changes. **Nothing ahead is in them,** so reading from a page gives away nothing of the
future. A town founded next year has no page. Every war is filed under conquests, whoever will
win it, and nothing under way says how long it will last or how it ends. What is felt already is
told, such as the harvests of a drought. What is to come stands only in `forecast` and `now.md`.

- **`pages`** writes into `pages/` in the campaign's folder, and each page says the day it tells.
  Write them again when the date has moved; until then `now.md` does not link to them. With
  `--only` or `--near`, a run on a new day or after a change of what is to come removes the pages
  of before and writes only those you asked for. Your own text of a thing waits until everything
  it names has begun and an end it tells has come.
- **`find`** keeps its index in the campaign's folder and writes it again when the date or the
  forecast has changed. `--at` takes a year up to today, and lists each fact with its days.
- **`know`** takes the homes, the party and the date from the campaign, so it refuses `--home` and
  `--date`. Below its figures it lists when the party was told of the thing.

If nobody lives in the party's only home any more, `know` and the players' version stay at the
last day before it was left, and say so. Name another town as `home` in `campaign.json` to go on.
Of several homes, those that stand count.

### Change what is to come

The party burns a bridge and the war comes three weeks later; the prince lives, and it does not
come at all. Look the event up with `forecast` and give its name to one of these:

```powershell
map-maker history campaign forecast saturday.campaign --shift event-hbkspnpd2dpe +20
map-maker history campaign forecast saturday.campaign --cancel event-hbkspnpd2dpe
map-maker history campaign forecast saturday.campaign --restore event-hbkspnpd2dpe
```

- **`--shift`** moves it by days (`+20`, `-5`) or to a day (`1411/118`), with what belongs to it:
  the sacks of a war, the towns that change hands at its end, the house that follows one that
  falls. What you have moved on its own stays where you put it. A cancelled event happens again
  on the day you give it.
- **`--cancel`** leaves it out, with all that belongs to it. Cancel the beginning of a kingdom and
  that kingdom never comes, nor its wars, unless you have given one a day of its own.
- **`--restore`** puts it back where the history has it, with what belongs to it. If that day has
  passed by now, use `--shift` instead.

Each tells what moved or went with the event, and what ahead **does not fit** any more: a court
that goes home before the war is over, a town that rises because of a raid that no longer happens.
The campaign puts nothing right: change the other event too, or find a reason. `advance` and
`now.md` remind you until its day has passed.

Only what is still to come can be changed. A war under way cannot be moved or called off, and
nothing can be moved to a day that has passed.

### Write down what you told

What you tell the party is in no build. Write it into `journal.toml` in the campaign's folder, by
hand; no command changes the file ([schema](../schemas/history/journal-v1.schema.json)):

```toml
[[entry]]
day = "1411/113"
about = "Fearbridge"
by = "a carter at the inn"
words = "Nobody has seen the lord of Fearbridge since the harvest."
note = "True: he is held in the mill."

[[entry]]
day = "1411/115"
about = ["Wond", "event-hbkspnpd2dpe"]
level = "detailed"
by = "the abbey's chronicle"

[[entry]]
day = "1411/118"
words = "We burned the mill at Fearbridge."
map = "local"
at = [58.38, 24.98]
```

| Key | What it says | Without it |
|---|---|---|
| `day` | the day it was told, never one before the campaign began | needed |
| `about` | what it tells of: a name or an identity, or a list of them | the words stand alone |
| `level` | how much the tool tells of it: `rumour`, `known` or `detailed` | `rumour` with words or a card, else `known` |
| `words` | what they were told, word for word | |
| `by` | who said it | |
| `card` | a [local event you keep](#keep-the-events-you-use), by its id, in the town the party was in that day: its title and scene are the words | |
| `map` | a map they were shown: `local`, `province` or `region`, about the position `at` (longitude and latitude) or about each thing of `about` | |
| `km` | how far the map reaches: at most 60, 300 and 1,200 | 10, 100 and 300 |
| `note` | what only you should know | |

An entry needs one of `about`, `words`, `card` and `map`. What the party did is an entry with
words; it changes nothing in the world. An entry for a day still to come waits until you `advance`
to it.

`map-maker history campaign journal saturday.campaign` lists the entries by day, with what each
name was taken for and where the party was. A name is looked up among those things bore on the
entry's day, then among the residents of the town the party was in and those it was told of
before. Of two towns of one name the nearer is meant, and the list says how far away it is. If a
town and a kingdom share a name, write `"kingdom Wond"`. An event has no name: give the identity
that `advance` and `find` print. What cannot be placed stands at the end under "Not understood",
with the reason.

**What the party learned** is kept in the campaign as accounts: text with its day, one for each
thing an entry is about and one for each town the party has stayed in, with what went on there
meanwhile. The next `campaign journal`, `place`, `advance`, `export`, `history pages` or `history
know` makes the missing ones, from the world as it was on the entry's day.

| Level | What the account tells |
|---|---|
| `rumour` | a thing's kind; of an event also one participant and its century |
| `known` | the opening of its page and the box; of an event when to the decade, where and who |
| `detailed` | also its past; of an event its days, its causes and what it did |

- An account holds nothing that came later and never changes: not when the town falls, not with a
  newer version of the tool. What the party hears later is another account beside it. It goes only
  when you take its name out of the entry or change it, and is made again when you correct where
  the party was that day.
- It holds no secret. A cult seated in the town is left out, and a trouble it is behind tells of
  "an order". If the entry itself names the secret, it is told.

You find the accounts in `now.md` (the last five entries), at the end of a thing's page under "Told
to the players", and in `history know`.

### The files of a campaign

| File | Holds |
|---|---|
| `campaign.json` | the build, the dates, the party and its places, and the secret of the players' keys |
| `forecast.jsonl` | the events you shifted or cancelled, and the days that were drawn |
| `cards.jsonl`, `cards/` | the local events you keep; cards of your own |
| `journal.toml`, `shown.jsonl` | your journal; the accounts made from it |
| `now.md`, `pages/`, `index.sqlite` | views, which can always be written again |
| `last.player/`, `player-secrets/` | the last version given to the players; what it was made from |

Keep the folder to yourself ([schema](../schemas/history/campaign-v1.schema.json)).

## Local events

The history tells of kingdoms. A village has a well that fails, a feud, a guest who counts the
gates. For such things there are **cards**: 66 come with the tool, and you can write your own. A
card says what must hold of a town, who has a part in it and what the party meets. The tool works
out where it fits on a day and fills in the names. The people are residents of the town, and the
drought, the sack or the border it speaks of are those of your history.

```text
map-maker history cards saturday.campaign
map-maker history cards my-planet.history --near town-08wgtaypm33x,30 --date 1411/81
map-maker history cards saturday.campaign --card card-failing-well
```

The first tells what goes on about the party today, the second about any town (or `LON,LAT,KM`) of
a build on any day. From the top:

- the offers **in the town itself**, in full: a scene, who wants what of the party, what is behind
  it (**In truth**), what happens on which day **if nobody acts**, and what the party may bring
  about;
- **Also fits here:** cards that would suit the town and are not offered now;
- what goes on **within 30 km**, by its first sentence;
- **Coming:** the next stops of what goes from town to town, such as an inquisition.

The third shows how one card fits the world: how many towns, and the twenty nearest that have it
now. All of it is for your eyes only, and nothing is written.

An offer keeps its people and its words until its last day, or until its town no longer fits. A
town has a card at most once in the card's `rest`, a year unless the card says otherwise, and the
towns near it do not have it at the same time. Nothing that happens in a card changes the history.
If the party does something that matters there,
[shift or cancel](#change-what-is-to-come) an event of the forecast.

### Keep the events you use

```text
map-maker history campaign cards saturday.campaign
map-maker history campaign cards saturday.campaign --pin card-moved-stone
map-maker history campaign cards saturday.campaign --pin card-late-pedlar --at town-2c9v5m1x8qpa
map-maker history campaign cards saturday.campaign --pin card-wreck --anywhere
map-maker history campaign cards saturday.campaign --played card-moved-stone --end 1 --note "the stone went back"
map-maker history campaign cards saturday.campaign --dismiss card-foundling
map-maker history campaign cards saturday.campaign --drop card-foundling
```

The first lists the events about the party, with the word `card-…` that the others take, and what
you have kept. Each of the others is about the town the party is in, unless `--at` names another.

| Option | Does |
|---|---|
| `--pin ID` | keeps an offer as it is, whatever becomes of the card or the date. It stands first on `now.md`, with its numbered ends. After its last day it says that nobody acted, until you play or drop it. It also takes a card of "Also fits here", which then stands from today, and with `--force` one that does not fit |
| `--pin ID --anywhere` | pins the card in the first town the party comes to that it fits; until then `now.md` tells the nearest such town |
| `--played ID` | keeps it as played, with the number of its end (`--end`) and a note (`--note`). The card is offered nowhere for ten years. Give it again to put the end or the note right |
| `--dismiss ID` | leaves an offer out; with `--anywhere` the card is not offered in this campaign at all |
| `--drop ID` | forgets what is kept of a card in a town; with `--anywhere`, of one that waits or is dismissed from the campaign |

The players' version tells of a card only where your [journal](#write-down-what-you-told) names it.

### Write a card

Cards are [TOML](https://toml.io) files, any number of cards in each. Put yours into a folder
`cards` in the campaign's folder. To share them between campaigns, name another folder in each
`campaign.json`, as a path from there: `"cards": "../my-cards"`. They are offered beside those
that come with the tool, which are in `src/map_maker/history/cards/` and are the best examples.
A card with the `id` of one of the tool's takes its place. With `off` at the top of a file you
switch cards off, by their `id` or by subject:

```text
off = ["card-late-pedlar", "uncanny"]
```

`history cards` takes any folder with `--cards DIR`, to try cards before you use them.

```toml
[[card]]
id = "card-water-held-back"
title = "The bank at {next}"
about = ["water", "neighbours"]
tests = {river = [0.05, 30], wet = [0, 0.7], next = 18}
who.miller = {as = ["miller", "farmer"], age = [30, 75]}
who.hot = {as = ["farmer", "blacksmith", "labourer"], age = [18, 35], not_kin = "miller"}
scene = "The stream at {town} has dropped by a hand's breadth a day. {next}, {next.km} km to the {next.way}, has thrown a bank of stakes and clay across it. {hot} is counting who owns a spade and who owns a spear."
asks = "{miller} wants someone to go to {next} and talk before {hot.first} goes there with twenty others."
truth = ["{next} asked first. {miller.first} kept the letter.", "The bank holds back something else."]
delay = "On {end} the bank is broken at night. The wave takes a child at the ford."
ends = [
    {when = "The water is shared by days", then = "both places name the party as witnesses"},
    {when = "The letter is found", then = "the mill gets a new miller", truth = 1},
]
```

| Field | What it says |
|---|---|
| `id`, `title` | `card-` and lower-case words, its own for every card; the heading |
| `about` | one to three of `water land weather season trade law faith family crime neighbours war custom uncanny`, the main one first. A page changes the subject before it repeats one |
| `tests` | what must hold of the town, all of it; [the tests](#the-tests) |
| `season` | neighbouring ones of `early summer`, `late summer`, `early autumn`, `late autumn`, `early winter`, `late winter`, `early spring`, `late spring`, an eighth of a year each, with midsummer between the first two; or `["rains"]` or `["dry"]`, a third of a year. Half a year later in the south |
| `on` | an event of the history brings it: `{kinds = ["sack"], km = [4, 90], days = [1, 150]}` to towns at that distance, from the first to the 150th day after it began. Negative days come before the event. In place of `km`, `of = "town"` is for the towns that changed hands by it and `of = "kingdom"` for those of the kingdoms in it |
| `stops` | it goes round so many towns of a kingdom, three or more, and stays `lasts` days in each. It comes from the court and goes back there, so a capital is no stop |
| `lasts` | days it stands, 90 unless given |
| `rest`, `apart` | a town has it again after so many years at the earliest, and no other town within so many km has it at the same time; 1 year and 20 km unless given. With `on`, each event is counted for itself. A card with `stops` needs `apart` of 40 km or more |
| `who` | its people: `as`, the trades in the order you would like them, or `any`; `age`, 18 to 90 unless given; `woman = true` or `false`; `kin = "other"`, of the family of another part, with `younger = true` its child's age; `not_kin = "other"`. `reeve`, `priest`, `warden`, `judge`, `captain` and `steward` are offices, which are the same person in every card of a town |
| `pick` | words of which one is drawn: `pick.sign = ["…", "…"]`, used as `{sign}` |
| `scene`, `asks` | what the party meets; who wants what of it |
| `truth` | one or more things that may be behind it; one is drawn |
| `delay` | what happens if nobody acts, with the day `{end}` in it |
| `ends` | what the party may bring about, and what follows. With `truth = 2` it shows only with the second truth. An end may also have `effects`, which are checked but not used |

A card has one of `season`, `on` and `stops`, or none. If no resident suits a part, the town does
not get the card.

**Names in the text.** `{town}`, `{faith}`, `{next}` (the nearest town) and `{end}` are always
there. `{kingdom}`, `{house}` and `{court}` (the capital) need a test that holds in kingdoms only,
such as `held = true`. A test gives the names in its row below, `on` gives `{event}`, and with
`of = "town"` also `{former}`; `stops` gives `{before}` and `{after}`, which are the
capital at either end.

- A town has `.km` and `.way`: `{next.km} km to the {next.way}`; a `{ruin}` also `.years`, how long
  it has been empty.
- `{event}` and `{under}` have `.town`, `.foe`, `.km`, `.year`, `.years` and `.days` ago; the
  days count on while an offer stands.
- A person has the full name at the first mention and the first name later. There are `.first`,
  `.family`, `.age`, `.trade`, `.child` (son or daughter), `.person` (man or woman), and `.they`,
  `.them`, `.their`, `.themself`, with a capital at the beginning of a sentence.

Reading a card checks it. A name that nothing gives, an unknown trade or test or a missing part
is refused, with the file, the card and the reason
([schema](../schemas/history/cards-v1.schema.json)), and until it is put right the campaign's
commands are refused too. Then `--card ID` tells you how many towns it fits: a card that fits
five towns of the world is hardly ever met, one that fits all of them is met everywhere.

### The tests

A range is `[from, to]`, the upper end not included, or `[from]` and up. Distances are in km.

| Test | Holds where | Gives |
|---|---|---|
| `size = [80, 3000]` | so many people live there | |
| `age = [0, 30]` | it was founded so many years ago | |
| `capital`, `stronghold`, `held` `= true` or `false` | it is a capital; it is fortified; it lies in a kingdom | |
| `old_capital = true` | it was a capital and is none now | `{old_kingdom}` |
| `roads = [3]` | so many roads meet there | |
| `next = 18` | another town lies so near, at most 60 km | |
| `ruin = 45` | a deserted town lies so near | `{ruin}` |
| `taken = [0, 30]` | it passed to another kingdom so many years ago | `{former}` |
| `client = true` or `false` | its kingdom has an overlord, or has none | `{overlord}` |
| `house = [0, 5]`, `creed = [0, 60]` | the ruling house, or the faith of the court, followed another so many years ago | `{old_house}`; `{old_faith}` |
| `border = 45`, `enemy = 60` | a town of another kingdom lies so near, at most 60 km; of a hostile one | `{over}`, `{neighbour}` |
| `faith = "court"`, `"other"`, `"old"`, `"book"` | its people keep the court's faith; another; the old ways; any faith with a founder | `{court_faith}`, not with the last two |
| `faith_border = 45` | a town of another faith lies so near | `{over_faith}`, `{other_faith}` |
| `faith_grows = [1.05]` | that other faith holds so many times the towns it held a century ago | |
| `faith_share = [0.85]` | such a share of the kingdom's people keeps the court's faith | |
| `event = {kinds = ["sack"], km = 5, years = [1, 45]}` | such an event happened so near and so long ago, in the last hundred years | `{event}` |
| `under = ["drought"]` | it lies in a long trouble that goes on | `{under}` |
| `river = [30]` | a river of so many cubic metres a second | |
| `coast = [0, 20]`, `volcano = [0, 90]` | the sea, or an active volcano, is so far | |
| `lake = true` | it lies on a lake | |
| `relief = [120]` | the land about it rises so many metres | |
| `warm = [18]`, `cold = [-60, -4]` | the mean of the warmest and of the coldest season, in °C | |
| `rain = [250]`, `wet = [0, 0.7]`, `rains = [3]` | rain of a year in mm; rain over what could evaporate; rain of the wetter half of the year over that of the drier | |

`any = [{border = 30}, {ruin = 20}]` holds where one of its tables does, and gives only the names
that all of them give. `not = {event = {…}}` holds where its table does not, and gives none.

## Give the players what they know

The players get a separate **player version**: a folder that holds only what the people of their
home town know at a date
([ADR-0166](adr/0166-knowledge-is-derived-and-the-player-version-is-a-separate-export.md)). It has
pages, a search index, the names as the party's people says them, the local calendars, a political
map and the land the party knows.

What anyone knows of a thing is one of four levels:

| Level | The players' version gives |
|---|---|
| `unknown` | nothing |
| `rumour` | the century, a place to about 37 km and one participant |
| `known` | the decade (the century, for what is more than a hundred years past), every participant, the facts that hold, and the true place where the party knows that place |
| `detailed` | everything up to the date |

The level follows from the thing's importance, the travel hours from the home over the roads and
sea lanes of the time, its age, the bonds the home shares with it (kingdom, people, faith, an
order) and its secrecy
([the formula](strategy/living-world/rules.md#knowledge)).
The home town is always `detailed`; its people, its kingdom, the ruling house and the capital are
at least `known`. With the defaults the people of a town of 6,000 know the villages of their own
kingdom about ten hours around, its towns some tens of hours away and great cities a few hundred
hours away. What happened long ago fades unless it was great. A cult is hidden from all but its
members, and of what a god did or nobody can explain, such as a divine ward, the party hears a
rumour at most. The scenario's `knowledge` key changes the numbers, and its `knowledge.rows` the
importance and secrecy of single things; an `importance` above 0 that you give an event of your
own counts too.

Your own texts reach the players only from a scenario `text` row marked `"players": true`.

### From a campaign

```powershell
map-maker history campaign export saturday.campaign --output party.player --preview
map-maker history campaign export saturday.campaign --output party-2.player
```

This gives what the party knows on the campaign's day, and what it was told and saw. It shows
nothing you have changed ahead: with an event of next month put off, the files are the same. The
journal adds these parts and changes no other:

- **On the page of a thing** a section "What you have learned": the day, who said it, your `words`
  and the account. A thing the homes have not heard of gets a page with that section alone.
- **`pages/journal.md`:** your entries and the places the party has been to, by day.
- **On the map** each town with an account at `known` or above and 50 km about it, the land of each
  `map` you showed, and 10 km about each place the party stayed at.
- **In the search** a thing is found by what was told of it. `accounts.jsonl` holds the same for
  other programs ([schema](../schemas/history/player-v1.schema.json)).

An entry's `note` stays with you, and of a card all but its title and scene.

**What the players had once, they keep.** The campaign holds the last version in `last.player/`.
When the people at home come to know less of a thing, the next version adds what its page said, as
"as you knew it then" with the day, and `pages/before.md` lists these things. Known land stays on
the map. So every export counts as given to the players:

- With `--preview` it does not: the version is the same, but the campaign does not change.
- The command says what is new since the last version, by kind.
- To take back a version you did not give out, put the folder of the one before in the place of
  `last.player/`. Without that folder the next version starts from what the homes know.
- After you have put the present back by hand, a last version of a later day does not count.
- If another program has a file of `last.player/` open, the export says that the version is
  finished but does not count as given. Close the program and export again.

### From a build

Without a campaign, give the homes and the date yourself:

```powershell
map-maker history know my-planet.history kingdom-2c9v5m1x8qpa --home town-7k2m9qx4hd3f --date 1450
map-maker history export my-planet.history --home town-7k2m9qx4hd3f --date 1450 --output party.player
```

- **`know`** prints the level of one thing with each term of its score.
- **`export`** writes the player version. Repeat `--home` for a party from several towns;
  `--people`, `--faith`, `--kingdom` and `--order` give the party's own in place of the homes'.
- Every identity in a player version is an opaque key that tells nothing of year or place. The
  secret of the keys is kept with the build in `player-secrets/`, by the name of the output
  folder, so the same players keep the same keys; `--secret` (at least 32 hexadecimal digits) sets
  it. A campaign has one secret for all its versions.
- An export dated inside a century draws the political map of the century before: towns founded
  since are missing from the map, not from the pages. A campaign draws the map of its very day.

### Maps for the players

```powershell
map-maker world view my-planet --theme parchment --mask party.player --output party-map.png
map-maker world region my-planet --lon 58.4 --lat 25.0 --radius-km 250 --mask party.player --output party-region
```

`--mask` takes a player version and covers the land the party does not know, with blank paper on
the parchment map and flat grey on the others. The planet map shows the land within 50 km of the
towns and strongholds the party knows and the land of the kingdoms it knows. A regional map shows
300 km around each home and, in a campaign, the land of the maps the party saw and of the places
it stayed at. The desktop app opens a player version as well
([see a build on the map](#see-a-build-on-the-map)).

### What guards the secrets

- **Nothing hidden shows.** The version is worked out from the things the party knows alone, so a
  hidden thing changes nothing in it, not even a count or an order. The one exception is a
  generated name: a known town keeps the name you see, also when a hidden older town is why it has
  that name.
- **A leak check** reads every file back before `manifest.json` is written. It refuses the version,
  naming the file and the row, when something holds a true identity, the key or the name of a
  hidden thing, the secret of the keys, a place exactly on something hidden, or more than a row's
  level allows. A folder without `manifest.json` is not a player version.
- **What the check lets through.** It is a net for programming errors. It does not find a level
  that was reckoned wrong, a hidden name that is also an ordinary word, or a secret in your own
  texts and journal `words`, which it passes as you wrote them. In those it refuses only an
  identity of the build or a token such as `{town-7k2m9qx4hd3f}`.

## Time and memory

On a world of 3.2 million mesh nodes with a history of 3,000 years (150,000 things, 233,000
events). None of these commands checks the free memory first.

| Command | Time | Memory |
|---|---|---|
| `history build` | 20 s, then about a minute a century: half an hour in all | about 6 GB; have 8 GB free |
| `history pages` of a whole build | 6 minutes, also when nothing changed; 385,600 files, 580 MB | 2.6 GB |
| `history pages --near` of a build | a minute and a half | |
| `history know` of a build | a minute to open, then half a minute | up to 4 GB |
| `history export` of a build | a minute to open, then two minutes | up to 4 GB |
| `history cards`, and every campaign command that writes `now.md` | 40 s | 2.2 GiB |
| `history pages --near` of a campaign | 50 s | 3.1 GiB |
| `history find` of a campaign | a minute the first time on a day, then 2 s | 2.2 GiB |
| `history know` of a campaign | 45 s | 3 GiB |
| `history campaign export` | two minutes | 3 GiB |
| a campaign on the map | 45 s to open | 2.7 GiB |

A history built only to 600 is much quicker: a second for `know`, 7 seconds for `export`, 1.2 GB.
The first `know`, `export` or `pages` writes a cache, `knowledge.npz`, into the build.
