# Generated history (experimental)

`map-maker history` generates the history of a world on a completed planet build:
peoples spreading over the land, towns, kingdoms, their relations and wars, raids,
unions, risings and faiths, century by century over three thousand years. Everything
it makes is a hypothesis: plausible, not real. A history is a build of its own beside
the planet build, which it never changes
([ADR-0157](adr/0157-a-generated-history-is-a-scenario-build-beside-the-planet.md)).
The [living-world plan](strategy/living-world/README.md) says what is built so far and
what comes next.

The planet build needs its climate (the default `--climate-passes 1` of
[`world planet`](world-planet.md#run-it-from-the-command-line)).

## Start a scenario

A scenario is one document with everything authored for a history: the planet build,
the seed, the years, settings and overrides, peoples, faiths, names and text
([scenario](strategy/living-world/scenario.md),
[schema](../schemas/history/scenario-v1.schema.json)). Start one that names only its
planet build; every other key is a default:

```powershell
map-maker history new my-planet
```

This writes `my-planet.scenario.json` beside the build (`--output` names another new
file). A relative planet path is read from the scenario's folder. A scenario that names
no race has one default people (every trait 1, the sound set `sounds-river`), so its
build is named and gets pages; add races to change it.
`map-maker history names my-planet.scenario.json` prints sample names of each people
and kind, to judge the sound sets.

## Build the history

```powershell
map-maker history build my-planet.scenario.json --output my-planet.history
map-maker history build my-planet.scenario.json --output my-planet-early.history --until 1000
```

The build runs from the scenario's first century (`span.first`, 100 by default) to
`--until`, a century of the span (by default its last, 3000). The output folder must
not exist. Progress is printed for each century. Ctrl-C stops the build; the folder
then has no `manifest.json`, so it is not a build and may be deleted. A failed build
has no manifest either.

The build writes `scenario.resolved.json`: the scenario with every default filled in,
its planet named from the build's folder, the faiths it plans when faiths are on and
the scenario lists none, and the tables of trades and notables in full. The build runs
what it reads back from that file, so building that file again gives the same files.

A build does not yet do everything a scenario can say. It refuses, naming the package
of the [plan](strategy/living-world/work/README.md#board) that adds it:

| In the scenario | Added by |
|---|---|
| traits other than 1 (in a race, a people or an override); a habitat | LW-H1 |
| more than one people; homelands set by hand | LW-H2 |
| `span.population`, `span.age` | LW-B11 |
| disasters set by hand (events of kind `flood`, `eruption`, `earthquake`, ...) | LW-E3 |
| a ward on a town set by hand | LW-E4 |
| campaigns, battles, sieges and reigns set by hand | LW-F1 |

An override of a setting the world reads once for a build is refused too: set it in
the scenario's settings instead. They include the `people` group and `FAITH`; the
list is `WORLD_SETTINGS` in
[`pipeline/world.py`](../src/map_maker/history/pipeline/world.py).

On a world of 3.2 million mesh nodes the build first prepares the world in about
20 seconds, then takes about a minute a century, so about half an hour for 3,000 years.
It holds up to about 6 GB; start it with 8 GB of memory free.

A build is a folder of centuries, each with the snapshot of the world at its end, the
rows of what happened in it and the fates of the scenario's entries in it; `manifest.json`
is written last with the hash of every file
([the build on disk](strategy/living-world/data-model.md#the-build-on-disk)). When the
scenario sets events or overrides, the build ends by printing what became of them (see
[what became of an entry](#what-became-of-an-entry)).

### Set events and overrides by hand

Points that must happen, and ages that differ, are set in the scenario's `events` and
`overrides` ([scenario: events](strategy/living-world/scenario.md#events)). An authored
event is imposed forward: the centuries before the one it starts in are built as without
it, and it acts in the centuries its years touch, as exactly as its rule allows (see
[when an entry acts](#when-an-entry-acts)). Its participants are named by identity
or by a selector, resolved against each century's kingdoms; an entry that cannot be
honoured then (nobody holds the place, a kingdom that does not exist, a client without an
overlord) stops the build with a message that names the entry and the reason. These work:

| Kind | Does |
|---|---|
| `union` | every kingdom with its heart in the circle of `where` is merged by arms into the one that holds its place, for the event's years; `outcome.merge` false makes them clients instead, `outcome.outlasts` false ends the union with its years |
| `client_rose`, `province_rose` | the client or province named, or every one with its heart in the area of `where`, rises; `outcome.winner` sets who wins, else the rule decides; `strength` `likely` with `odds`, or `never`, scales the chance instead |
| `court_converted` | the `court` takes the `faith` and keeps it for the event's years (see [when an entry acts](#when-an-entry-acts)) |
| `custom` | only its effects: `relation` (`hostile`, a war that also keeps the two out of one bloc; `allied`, `neutral`, `client`, `free`) between two kingdoms, `strength` of a kingdom, `belief` in an area or a kingdom, `people` killed and `harvest` lowered in an area, a ward (`protect`, `size_band`) on a town |

An override narrower than the world (a circle, a region, a people, a faith, a kingdom by
identity or by a selector found in the first century it holds) may set `DIVISION`
(`divided` or `united`, not for a kingdom) and the settings of risings (`RISE`, `REVOLT`
and their bands and causes), absorbing (`ANNEX`, `UNION_BREAKS`, ...) and yielding
(`YIELD`, ...); the list is `SCOPED_SETTINGS` in `pipeline/world.py`. Other settings,
towns and facts set by hand, and the levers no rule reads yet are refused by name.

Each authored event is a row of the record in the century of its start, with its own
date and years. The rows it causes (the wars of a union, the risings it forced) name it
and are dated in its years: no earlier than its start and no later than its end (an
instant: its start's year), unless something they follow (another cause, the beginning
of what they name) ends later. What became of it, with its fit, is its fate.

### When an entry acts

A century is stepped once and ends in a snapshot, the state on its last day. An entry
holds whole days: an event with `lasts` from the day it starts (day 1 of its year where
no day is given), an instant the one day it is dated to, or its whole year where no day is
given. It is exact where its rule has dates; an override's settings act on whole centuries,
and its fate says so ([what became of an entry](#what-became-of-an-entry)):

| Lever or kind | From its start to its end |
|---|---|
| `people`, `harvest`, `belief` | `people` in the decade that holds its first day, `harvest` by the share of each decade it holds; `belief` once, in the century of its start |
| `strength` | in every century its own `years` (else the event's) touch, by the share of the century they cover: a factor of 1.5 held for 40 years of a century counts 1.2 there. Whether a client that rises breaks free is decided by the strengths that hold on the first day of the year its rising is placed in, each with its whole factor: a blessing from 1240 leaves a rising of 1239 as it was and can turn one of 1240 |
| `relation`, `court_converted` with `lasts`, `size_band` | in the snapshot of every century whose last day it holds; in the century its years end in, the rules decide again and what they change starts no earlier than its end. One that lies inside one century leaves its snapshot alone: an overlord or a creed holds from its start to its end and what held before returns (the facts say so), any other relation is only its own event, and a band finds no size to hold (`not_reached`) |
| `union`, `client_rose`, `province_rose` | in every century its years touch; its wars and risings are dated in its years |
| a ward against `pestilence`, `drought`, `cold_spell` | turns away a pestilence that starts on a day it holds; takes the days it holds out of a drought or cold spell, also one under way at its start |
| a ward against `raid`, `sack`, `conquest`, `unrest` | turns away the harms that fall on a day it holds ([ward a town](#ward-a-town)) |
| an override | on the whole centuries whose last year lies in its years |

So start an override in the first year of a century and let it last whole centuries to have
exactly its years; everything else may start and end on any day.

### What became of an entry

Every century of a build holds `fates.jsonl`: one row for each event and override of the
scenario whose years touch the century
([ADR-0172](adr/0172-entries-have-an-order-and-report-their-fate.md)). A row says whether
the entry was `honoured`, `in_part`, `overridden` or `not_reached` there, why (its notes),
and for an event its fit: what the rules would have done and what was imposed, with a
score from 0 (imposed against the history) to 1 (it would have happened), worked out in
every century the event acts in. The build prints a summary, for example:

```text
Fates of 4 entries over 5 centuries (fates.jsonl in each century):
  honoured 2, in part 1, overridden 0, not reached 1; outside the built years 0
  in part      /events/0 event-the-long-war: honoured in 1 of 3 centuries; 1500: ... (not_held) (+1 more)
  not reached  /overrides/1: honoured in 0 of 5 centuries; 1500: No place or kingdom of its scope read ... (found_nothing)
```

An entry is named by its place in the resolved scenario (`/events/0`, `/overrides/1`,
`/events/2/lead_up/overrides/0`) and by its identity: an event's own, an override's made
from what it sets, where and when, so a continued build whose scenario moved or added
entries still finds the rows of the centuries it took from its parent. An entry whose
years lie only in those centuries was not built with them and is counted apart. The pages
say each authored event's fate under its title, and a whole pages run lists every entry,
century by century, in `fates.md`.

- **In part** names what did not hold: a relation the rules could not set (`not_held`),
  a kingdom of a union's circle left outside its realm (`missed`), a row it caused that
  starts after its years because something it follows ends later (`caused_late`), and an
  override's setting for the whole century its years cut, since the rules read their
  settings once a century (`whole_century`).
- **Overrides** keep their order: where both hold, the narrower scope wins, then the
  later entry. An override told that another won there notes it (`narrower_scope`,
  `later_entry`); one that won nowhere it was read is `overridden`; one whose scope no
  rule read is `not_reached`. An event wins over an override where it acts, and the
  override notes it (`against_setting`): a rising set by hand inside an override of
  `REVOLT` 0, for example.
- **Two events whose years meet and that set one thing apart stop the build**, naming
  both: a kingdom's overlord or rising, how two kingdoms stand, the realm of a province, a
  court's creed, a place's faith, a town's size. Of two whose years do not meet (one ends
  before the other begins, though both touch one century), the later one's setting is the
  one the century applies; where the two settings differ, the earlier says it gave way
  (`gave_way`), a union among them when a later rising takes one of its provinces. Where the scenario names the thing (by identity, or a
  province by the place it holds, or areas of belief that meet), the build is refused
  before it starts; else it stops in the century that shows it. Equal settings agree, and
  so do two size bands that meet. A rising whose outcome is drawn takes the one another
  entry sets: a province rising in a union's circle is put down (`outcome_set`).

### Ward a town

A ward spares a town listed harms and may hold its size in a band
([scenario: wards](strategy/living-world/scenario.md#wards)). It is a `custom` event with
the `protect` lever, the `size_band` lever or both, on a town named by the identity a
first build gave it (shown on its page); a town set by hand waits for LW-E4:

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
| `raid` | on the day a raid reaches it as its prize or takes its stronghold: the stronghold falls, the town is left alone and the raid goes on to the next prize ahead of it, or home |
| `sack` | on the day an army plunders it on its march or in land that changed hands |
| `conquest` | its sack when its kingdom is taken, partitioned, subjected or falls into chaos, on the day its siege ends (it surrenders); and, on the last day of a century, the storm of a conqueror who moves his court in (he moves in all the same). The kingdom still falls |
| `unrest` | plunder in unrest, in a year whose first day the ward holds |
| `pestilence`, `drought`, `cold_spell` | the deaths of a pestilence that starts on a day the ward holds, and the dearth of a drought or cold spell on the days it holds, in its market area: the places whose nearest town on foot it was at the century's start |
| `flood`, `eruption`, `earthquake`, `sea_wave` | nothing yet: no rule makes them (LW-E3) |

A size band scales the town's size (trade, court and garrison alike) into `least` to
`most` people in the snapshot of every century whose last day the ward holds (one that
lies inside one century: that century's). Its own calamity (a fire, a small river's
flood) is no listed harm, and nothing keeps its market from failing: a warded town that
is not there in a century of the ward (not founded yet, or deserted) stops the build.

A ward acts on its own days, whichever century they lie in: one from day 118 of 1411
leaves a sack of day 117 and turns away one of day 118. A harm known only to its year
(unrest, a sack of a war without a march) counts on that year's first day. The history
first draws the wars, raids and unrest as if there were no ward, and dates them; then each
harm is held against the wards of its day. So what stands before the ward's first day is
the same as without it. A war or raid that was turned away keeps its days, and a raid that
went on ends no earlier than its new sack: on a later day of the same raid, at a town it
had not passed yet, which a ward of that day can turn away as well. What one war does to
one town is one act (its plunder, its sack of the capital, its storm at the end of the
century): a ward against `conquest` alone leaves the plunder, and a storm belongs to an act
that already stands or was turned away.

The harms of a century that stand add up in a town's trade with less and less weight, in
the order of their days: the first plunder takes a share of it for good, the second half
of that share, the third a quarter. So a ward that turns the first away leaves the next to
count as the first. A sack of the capital alone is a blow the town regains and does not
count.

A pestilence has one day, its start. A drought bites until the ward's first day and again
after its last, by the share of its days in each decade that no ward holds. A town's
people and trade answer once, at the century's end, for all the harms that stand; and as
people are counted before the kingdoms of their century, a ward against a pestilence,
drought or cold spell can change borders dated before it in that century.

Each harm turned away is an event of kind `spared`, on the day of the harm: one per town
and cause (the raid, war or trouble that would have harmed it), caused by that and by the
wards that held that day, with a `protect` effect for each harm. A drought or cold spell
has one for a town, on the first day a ward held, however many wards and centuries it
meets. The ward's fit, in every century, says how many harms it turned away and, where
its band set the century's snapshot, what the band did.
Everything else in the history changes only as it follows from the town being spared: a
raider's other prize, the town's own size, the people its market area kept.

## Read a build

```powershell
map-maker history pages my-planet.history
map-maker history pages my-planet.history --near town-7k2m9qx4hd3f,50 --output around-home
map-maker history people my-planet.history town-7k2m9qx4hd3f 1450 --count 20
map-maker history find my-planet.history silver --kind town --near 61,27,300
```

- **`pages`** writes a wiki of the history for the game master: linked Markdown pages
  under `pages/` in the build, or in the folder `--output` names: a new or empty one,
  or one an earlier pages run wrote (it holds the file `.history-pages`); a folder of
  other files is refused, so pages never touch your own notes, and so is one inside a
  build or a campaign. A run writes again
  only the pages whose text changed and removes the pages of rows no longer in the
  build; `index.md` comes last, so pages without it are unfinished. `--only` (a kind,
  `event` for every event, or a row's identity; repeat it for more) and `--near
  LON,LAT,KM` or `--near ID,KM` (around a row's place) write a part without the
  indexes; with both, the rows of `--only` near the place. A page reads the same in a
  part as in a whole run, but links only to the pages there are. `--least-importance` leaves events less important than this
  (0 to 1) out of the timelines. An authored event's page says its fate, and
  `fates.md` lists the fate of every entry of the scenario.
- **`people`** lists the residents of a town in a year, with their families and
  trades; `--count` lists the first of them.
- **`find`** finds things, events and facts by words, kind (`--kind`), years
  (`--from`, `--until`), place (`--near lon,lat,km`) or link (`--linked`); `--at YEAR`
  lists the facts that held in that year instead. It writes the search index
  `index.sqlite` in the build the first time. A thing renamed in the history is found by
  its former names too.

Pages and the search index are views of the build and can always be written again. Both
call a thing by the name it bears at the build's last year. A name you set in the
scenario comes first; a name the history gives it (a `named` fact) holds from that year
on.

Long lists are cut so that a page stays short however long the history, by the
importance `know` reckons at the build's last year: a town by its people, a kingdom by
the people of its land, an event by its kind and the people it touched; a thing that
had ended by then counts as it was at its greatest. A row of a box
names the 20 greatest things (then those in the most events) and links to a list page of
them all. A timeline keeps 50 events: first those that begin or end the thing, then
those it led, then the others it took part in, then those that only changed something
about it, each the most important first; it counts the rest by century and links to a
list of the whole timeline. A line of a timeline tells five of the changes its event
made and counts the rest, and an event's page tells 50 of its effects and links to a
list of them all. Reckoning the importance reads the planet build and the knowledge
cache `knowledge.npz`, written into the build the first time as `know` writes it.

No page passes 1 MB. A longer index is a head page that links its parts, so a row is two
links from it: things by the first letter of their names (`_kind/town/b.md`), the
events of a kind by century (`_event/founded/1200.md`), a century by kind
(`_century/2700/sack.md`, `_century/2700/began-town.md`). An event's long list of
effects is split into numbered parts the same way.

The pages of a whole history of 3,000 years (150,000 things and 233,000 events) take
about 6 minutes on half the processor and up to 2.6 GB: 385,600 files and 580 MB, the
largest page of a thing 17 KB and of a list just under 1 MB. Writing them again when
nothing changed takes as long, since every page is made again to compare. A part reads
the whole record and reckons the importance first: about a minute and a half.

## Compare two builds

To see what an edit of a scenario did, build it again into a new folder and compare the
two builds of one planet:

```powershell
map-maker history diff before.history after.history
map-maker history diff before.history after.history --near town-7k2m9qx4hd3f,500 --from 1401 --until 1800 --output rows.jsonl
```

It prints the entries that differ between the two resolved scenarios; then, century by
century, the entities, events and facts that were added, removed or changed, by kind,
with the fields that differ; then their counts by distance: within 100 km, 100 to 500,
500 to 2,000 and further. Distances are from the places the differing entries name, or
from the place of `--near` (`lon,lat,km` or `ID,km`), which also leaves out every row
farther than that and every row without a place. A fact lies where its subject does.
Names are those of the second build, those of removed rows those of the first. Two
builds that do not differ print nothing.

- Entities and events are matched by identity; a fact by its subject, predicate, object
  or value, and whether it sets or ends it. A row is compared within its century, so one
  that moved to another century reads as removed there and added here.
- A century's snapshot and the fates of the scenario's entries are named when they
  differ, not compared.
- `--from` and `--until` keep the centuries that hold those years, whole. Centuries only
  one build has (one built with `--until`) are named and not compared.
- `--output` writes the differing rows to a new file as JSON Lines: `change`, `century`,
  `shape` (`entity`, `event`, `fact`), `kind`, `id` (for a fact `s`, `p`, `op` and `o` or
  `v`), `fields` and `km`.
- Only files whose hashes differ in the two manifests are compared. Naming the rows uses
  each build's search index, written first when it is missing; on a whole history that
  takes a while.

## Give the players what they know

The game master reads the whole build; the players get a separate **player version**
that holds only what the people of their home town know at a date
([ADR-0166](adr/0166-knowledge-is-derived-and-the-player-version-is-a-separate-export.md)).
What anyone knows is worked out when asked, never stored in the build.

```powershell
map-maker history know my-planet.history kingdom-2c9v5m1x8qpa --home town-7k2m9qx4hd3f --date 1450
map-maker history export my-planet.history --home town-7k2m9qx4hd3f --date 1450 --output party.player --secret 3f9a…
```

- **`know`** prints what the people of the homes know of one row: `unknown`, `rumour`,
  `known` or `detailed`, with each term of its score: its importance (from the people it
  concerns, at the date), the travel hours from the home over the roads and sea lanes of
  the time, its age in years, the bonds the home shares with it (kingdom, people, faith,
  an order) and its secrecy. The home town is always `detailed`; its people, its
  kingdom, the house that rules it and its capital are always at least `known`. An
  importance you give an authored row (above 0) replaces the reckoned one, and the
  scenario's `knowledge.rows` replaces both.
- **`export`** writes a new folder with every row the party knows, cut to its level: a
  rumour gives the century and a place to about 37 km and names one participant; known
  rows give the decade, the true place where it is a place the party knows (a town,
  village, stronghold, site or feature it knows; elsewhere the rumour's 37 km) and every
  participant, and the facts that hold;
  detailed rows give everything up to the date. Beside the rows are their names as the
  party's people says them, the local calendars, the political map and the land the
  party knows at the date, player pages and a search index. The lists of player pages
  are cut as the game master's are, but by what the export holds (a row's level, then a
  town's size band on its map), and they name and count only what the party knows.
  The owner's text reaches the players only from a scenario `text` row marked
  `"players": true`.
- **Nothing hidden shows.** The export takes the rows the party gets first and works
  out everything it shows from them alone, so a row the party does not get changes
  nothing in it, not even a count or an order. A fact it does not get ends none it does;
  a renaming inside history reaches the party from its date only when the party gets
  that renaming; a place found only through something hidden is not shown; a local
  calendar the party gets is shown as written, also where a month or an era bears the
  name of something hidden. The one exception is a formula name: a known town keeps the
  name the game master sees, also when a hidden older town is why it has that name.
- **Keys.** Every identity in the export is an opaque key, so a key tells nothing of a
  row's year or place. Without `--secret` the secret of the keys is kept with the build,
  in `player-secrets/party.player.secret`, drawn the first time and used again by every
  export of that folder name, so the same players keep the same keys; `--secret`
  (hexadecimal, at least 32 digits) overrides it. The hashes of the build and of its
  knowledge settings are kept there too, in `player-secrets/party.player.inputs.json`;
  the export's manifest holds neither.
- `--home` may be repeated for a party from several towns; `--people`, `--faith`,
  `--kingdom` and `--order` give the party's own in place of the homes'. The manifest
  names the party's people either way, and the map shows that people's names.
- **Leak check.** Before its manifest is written, every file of the export is read back
  by its type and the export is refused, naming the file and the row, if anything holds
  a true identity, the key or the name of a row the players do not get, the secret of
  its keys, or a row finer than its level allows, or a place exactly on something hidden;
  an event still under way shows no end; rows
  lie in the order of what they show. The check takes each row's level from the same
  reckoning that chose the rows, so it catches what the export shows beyond a level, not
  a level that is wrong. It is a net for a programming error, and it does not look for
  a hidden row's name that the export holds for another reason: a name or a word of a
  row the party gets, of the owner's text for players or of a calendar it gets (a guild
  called Tolls beside "the river tolls"), or a word of every export (a guild called
  Harvest, the name of an effect). When it refuses a name, it says which hidden row
  bears it and quotes the line. A folder without `manifest.json` is not an export.

How far news travels follows from the formula of
[LW-G1](strategy/living-world/work/g-knowledge-and-play.md#the-formula): with the
defaults, the people of a town of 6,000 know the villages of their own kingdom about
ten hours around, its towns some tens of hours away and great cities a few hundred
hours away, and hear rumours of more. What happened long ago fades unless it was great;
cults and divine wards stay hidden from all but their members. The numbers are the
scenario's `knowledge` key ([schema](../schemas/history/scenario-v1.schema.json)).

The players' maps show only the land they know: `--mask` takes a player export (or its
`map/known.npz`) and paints the rest with the unknown overlay, blank paper on the
parchment theme and flat grey on the others. The planet map shows the land within
50 km of the towns and strongholds the party knows and the land of the kingdoms it knows;
a regional map shows only the home's region (300 km around each home) and, in a campaign, the
land about each map the party saw and each place it stayed at. `history export` dated inside a century draws the
political map of the century before (its last snapshot): towns founded since are missing
from the map, though their rows are in the export. `campaign export` draws that of the
campaign's very day.

```powershell
map-maker world view my-planet --theme parchment --mask party.player --output party-map.png
map-maker world region my-planet --lon 58.4 --lat 25.0 --radius-km 250 --mask party.player --output party-region
```

The desktop app opens a player export as it opens a build
([see a build on the map](#see-a-build-on-the-map)).

Opening a build on a world of 3.2 million mesh nodes takes a few seconds; the first time
it writes `knowledge.npz` into the build, a cache like the search index. Then each
answer takes about a second and an export of a build up to 600 about 7 seconds, holding
about 1.2 GB. A whole history of 3,000 years takes about a minute to open, half a minute
for each answer and two minutes for an export, holding up to about 4 GB.

## Play a campaign

A campaign is a game you play on a history build. It has a folder of its own, which
keeps the build it is played on, today's date in the world and where the party is. As the
game goes on you move the date, and the campaign tells you what has happened in the
meantime and what is about to. The build is never changed, so several campaigns can be
played on one build.

```powershell
map-maker history campaign new my-planet.history --output saturday.campaign --date 1411/81 --place town-7k2m9qx4hd3f
map-maker history campaign advance saturday.campaign +21
map-maker history campaign place saturday.campaign town-2c9v5m1x8qpa
map-maker history campaign place saturday.campaign --lon 104.9 --lat 16.2
map-maker history campaign journal saturday.campaign
map-maker history campaign forecast saturday.campaign --until 1412/200 --km 500
map-maker history campaign forecast saturday.campaign --shift event-hbkspnpd2dpe +20
map-maker history campaign forecast saturday.campaign --cancel event-hbkspnpd2dpe
map-maker history campaign forecast saturday.campaign --restore event-hbkspnpd2dpe
```

- **`new`** begins a campaign. The date is a year and the day of that year, in the
  world's standard calendar; `--place` is the town the party is in. Look towns up with
  [`history find`](#read-a-build). A party in the wilds takes `--lon` and `--lat`
  instead, and then needs `--home`, the town it comes from. Otherwise the town of
  `--place` is its home too. `--home` may be repeated, and `--people`, `--faith`,
  `--kingdom` and `--order` say what sets the party apart from its homes, as for
  [the players' version](#give-the-players-what-they-know).
- **`place`** says where the party is now. It decides what the page below tells you. The
  campaign keeps where the party was before, from day to day. Give `place` on arrival, after
  the days of the journey, and with `--left 1411/93` the day the party set out; without it
  the party left on the day it arrived. A second `place` on the same day puts the first right.
- **`journal`** reads back what you have written down of your evenings; see
  [below](#write-down-what-you-told).
- **`advance`** moves the date forward, by days (`+21`) or to a date (`1411/102`), and
  tells you what has passed, the nearest to the party first: what began, what ended, and
  which towns belong to another kingdom since. One long step gives the same as several
  short ones. Time only moves forward. After a wrong step, set `present` in
  `campaign.json` back by hand and run `history pages`, which writes the page below anew too.
- **`forecast`** lists what is to come by date, a year ahead unless `--until` names
  another day, with how far from the party each event is. `--km` keeps to what happens
  near the party. It is for your eyes only. The last word of a line is the event's own
  name for the commands below.
- **`forecast --shift`, `--cancel` and `--restore`** change what is to come; see
  [below](#change-what-is-to-come).
- **`cards`** keeps the local events you use; see [below](#keep-the-events-you-use).
- **`history pages`, `history find` and `history know`** take the campaign's folder in place
  of the build; see [below](#look-things-up-in-a-campaign).
- **`now.md`** in the campaign's folder is the page of the world now, also for you alone.
  Every command that changes the campaign writes it again. It says:
  - what stands where the party is, who holds it and who rules there, on that very day;
  - what goes on in the town and within 30 km: up to four [local events](#local-events) in
    full, what else would fit there, and the nearest villages' troubles by a sentence;
  - what is under way, such as a war or a drought, and for how long already. A war or a
    raid is not called won or lost before it is over: when and how it ends stands under it,
    marked as secret;
  - what comes in the next 30 days, the next year and the next ten years, the nearest
    first, and after that the towns and strongholds that are only built, left or settled
    again. What belongs together stands together: a war with its sacks and with the towns
    it takes;
  - what no longer fits after your changes, when there is anything.

**Days.** The history gives most events only a year. The campaign gives each of them a day
in that year, always the same one, so that you can say whether it has happened; the
forecast marks such a day as `drawn`. An event never comes before what caused it. More
than ten years ahead the forecast says "about 1430" as the build does. When the date
passes such an event, its day is written into `forecast.jsonl` and stays.

**When to begin.** Take a day in the first twenty years of a century, such as 1401 to
1420. Some changes of the history have no date: the build knows only that they had
happened by the end of a century. A campaign lets them all happen on the century's last
day, so a game that begins early in a century does not meet that day for a long time.
The build should also run on for about a century after your first day: what lies ahead
is read from it. `new` tells you how many years are left. A campaign cannot begin in the
first century of a build.

**A build made again is another build.** A campaign keeps to the build it was begun on
and says so when it finds another in its place; there is no way yet to take a campaign
over.

### Look things up in a campaign

```powershell
map-maker history pages saturday.campaign --near town-7k2m9qx4hd3f,500
map-maker history find saturday.campaign mill --kind town
map-maker history find saturday.campaign --at 1411 --linked town-7k2m9qx4hd3f
map-maker history know saturday.campaign kingdom-2c9v5m1x8qpa
```

Pages, search and knowledge show the world as it is on the campaign's day, with your
changes. **Nothing ahead is in them,** so you can read a page out at the table. A town that is
founded next year has no page. What is under way does not say how long it will last, how it
ends or what it brings: every war is filed under conquests, whoever will win it, a war of
faith does not say who bows to whom, and a rising does not name the kingdom that may come of
it. What is felt already is told, such as the harvests of a drought. What is to come stands in
`forecast` and `now.md` alone.

- **`pages`** writes into `pages/` in the campaign's folder, and each page says the day it
  tells. Write them again when the date has moved: until then the names in `now.md` do not
  link to them. With `--only` or `--near` a run on a new day, or after a change of what is to
  come, removes all pages of the day before and writes those you asked for; what has no page
  is named without a link. What was over before the campaign began keeps the date of the build
  ("about 1290"). The list of the fates of your scenario's entries is not among them. Your own
  text of a thing waits until everything it names has begun and an end it tells has come, and
  a name you gave from a later year on is not found before that year.
- **`find`** keeps an index in the campaign's folder and writes it again when the date or the
  forecast has changed. `--at` lists what held at any time in a year up to today, each with
  its days: a town taken this spring stands there with both its lords.
- **`know`** takes the homes, the party and the date from the campaign, so give it neither
  `--home` nor `--date`. Where the party is now does not change what it knows. Nothing new
  reaches a home that nobody lives in any more. When the party has no other, `know` and the
  export below tell the world as it stood on the last day before the last home was left, and
  say so; name another town as `home` in `campaign.json` to go on. Of several homes, those
  that stand count.
- **`map-maker history campaign export saturday.campaign --output party.player`** writes what
  the party knows on the campaign's day as a player version, always under the same keys. It
  shows nothing you have changed ahead: with an event of next month put off, the files are
  the same. With it goes [what the party was told and saw](#what-the-players-get-of-it). The
  hashes of what it was made from stay in the campaign's folder, in `player-secrets/`.

`campaign.json`, `forecast.jsonl`, once you keep a local event `cards.jsonl`, and once the party
was told or saw something `shown.jsonl` hold the campaign
([schema](../schemas/history/campaign-v1.schema.json)). The first also holds the secret of the
players' keys, so keep the folder to yourself. Your [journal](#write-down-what-you-told) is a file
of its own, and `last.player/` is the [last version](#what-the-players-get-of-it) for the players.

### Change what is to come

The party burns a bridge and the war comes three weeks later; the prince lives, and it does
not come at all. Look the event up with `forecast`, take the word at the end of its line
that begins with `event-`, and give it to one of these:

- **`forecast --shift EVENT +20`** moves the event by twenty days. `-5` brings it five days
  forward, and `1411/118` puts it on that day. What belongs to it moves by as many days: the
  sacks of a war, the towns that change hands at its end, the house that follows one that
  falls. The forecast marks as `shifted` what stands on another day than in the history.
  Something you have moved on its own stays where you put it. An event you had cancelled
  happens again, on the day you give it; `+20` then counts from the day it would have had.
- **`forecast --cancel EVENT`** leaves it out, with all that belongs to it. Cancel the
  beginning of a kingdom, and that kingdom never comes, nor do the wars and raids it would
  have taken part in, unless you have given one of them a day of its own.
- **`forecast --restore EVENT`** takes your change back. The event is again where the history
  has it, and what belongs to it comes along: after a cancelled war also a sack of it that
  you had cancelled before. If the day the history gives it has passed by now, it cannot go
  back there; give it a new day with `--shift`.

Each of them tells you what moved or went with the event, and everything ahead that **does
not fit** any more: a court that goes home before the war is over, a town that rises because
of a raid that no longer happens, a court that moves into the only capital of another
kingdom. The campaign only tells you and puts nothing right: shift or cancel the other event
too, or leave it and find a reason. `advance` and `now.md` remind you until its day has
passed.

Only what is still to come can be changed. A war under way cannot be moved or called off,
and nothing can be moved to a day that has passed. If a part of something has happened
already, that part stays when you change the rest.

### Write down what you told

What you tell the party at the table is in no build. Write it into `journal.toml` in the
campaign's folder, by hand; no command changes the file. An entry is what was told on a day
([schema](../schemas/history/journal-v1.schema.json)):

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
words; it changes nothing in the world. An entry for a day still to come waits until you
`advance` to it, so you can write the evening down first.

`map-maker history campaign journal` lists the entries by day with what each name was taken
for, and where the party was. A name is looked up among those things bore on the entry's day,
then among the residents of the town the party was in and those it was told of before. Of two
towns of one name the nearer to the party is meant, and the list says how far away it is. If a town and a kingdom share a name,
write `"kingdom Wond"`. An event has no name: give the identity that `advance` and `find` print.
What it cannot place stands at the end, under "Not understood", with the reason; only that name
does nothing.

**What the party learned** is kept in the campaign, in `shown.jsonl`, as text with its day: an
account of each thing an entry is about, and one of each town the party has stayed in, with what
went on there meanwhile. The next command that reads the campaign's journal makes it, from the
world as it was on the entry's day: `campaign journal`, `place`, `advance` or `export`, `history
pages` or `history know`.

| Level | What the account tells |
|---|---|
| `rumour` | a thing's kind; of an event also one participant and its century |
| `known` | the opening of its page and the box; of an event when to the decade, where and who |
| `detailed` | also its past; of an event its days, its causes and what it did |

- An account holds nothing that came later, and nothing changes it: not the fall of the town, not
  a newer version of the tool. What the party hears later is another account beside it. When you
  take a name out of an entry or change it, its account goes. When you correct where the party was
  on the entry's day, the name is looked up again from there.
- It holds no secret. A cult seated in the town is left out, a trouble it is behind tells of "an
  order", and of an earthquake that a god sent only the kind and the day are told. When the entry
  itself names the secret, by its name or its identity, it is told.
- The words of a card are kept as well, so an entry keeps them when the card is offered again.

You find it again in three places. `now.md` recalls the last five entries with your notes. The page
of a thing in `pages/` ends with "Told to the players": each account with who told it, your words
and your note, as the journal stood when the page was written. And `history know` lists below its
figures when the party was told of the thing; of a resident, who has no figures, it says that alone.

### What the players get of it

`history campaign export` lays the accounts beside what the people of the party's homes know. They
change none of it: no page, name, border or list is another because of your journal, only the
parts below are added.

- **On the page of a thing** a section "What you have learned", the latest first: the day, who said
  it, your `words` and the account. A thing the homes have not heard of gets a page with that
  section alone.
- **`pages/journal.md`**, linked from the first page: your entries and the places the party has
  been to, by day, and a list of all it was told of. The stay that goes on is told as of the
  present.
- **On the map** each town with an account at `known` or above, by the name on its page, and its
  land for 50 km about; the land of each `map` you showed; and 10 km about each place the party
  stayed at. Borders stay those the homes know of.
- **In the search** a thing is found by what was told of it. `accounts.jsonl` holds the same for
  other programs ([schema](../schemas/history/player-v1.schema.json)).

**What the players had once, they keep.** The campaign holds the last version you made, in
`last.player/`. When the people at home come to know less of a thing, because the years pass, the
town they live in changes or the party moves its home, the next version adds what its page said, as
"as you knew it then", with the day; `pages/before.md` lists these things. Land that was known
stays on the map. What a version told of a stay is kept too when you correct the stay later. So
every `campaign export` counts as given to the players:

- With `--preview` it does not. The version is the same, but nothing in the campaign changes.
- It says what is new since the last version, by kind, and names the greatest of it.
- To take back a version you did not give out, put the folder of the one before in the place of
  `last.player/`. Without that folder the next version starts from what the homes know.
- When you put the present back by hand, a last version of a later day does not count; what it had
  kept from days before the present still does.
- While another program has a file of `last.player/` open, the export says that the version is
  finished but does not count as given. Close the program and export again.

Of an entry its `note` stays with you, and of a card all but its title and scene. The check before
the version is finished (["Leak check"](#give-the-players-what-they-know)) reads the accounts as
well. Your own `words` it lets through as you wrote them, also where they name a secret. It refuses
only what is no word at all: an identity of the build, or a token of the texts such as
`{town-7k2m9qx4hd3f}`. An export that is refused changes nothing in the campaign.

## Local events

The history tells of kingdoms. A village has a well that fails, a feud, a guest who counts the
gates. For such things there are **cards**: 66 come with the tool, and you can write your own. A
card says what must hold of a town, who has a part in it and what the party meets; the tool
works out where it fits on a day and fills in the names. The people in it are residents of the
town, the same ones `history people` lists, and the drought, the sack or the border it speaks of
are those of your history.

```text
map-maker history cards saturday.campaign
map-maker history cards aethelara.history --near town-08wgtaypm33x,30 --date 2901/111
map-maker history cards saturday.campaign --card card-failing-well
```

The first prints what goes on about the party on the campaign's present day, the second about
any town (or `LON,LAT`) of a build on any day. You read, from the top:

- the offers **in the town itself**, in full: a scene, who wants what of the party, what is
  behind it (**In truth**), what happens on which day **if nobody acts**, and then what the
  party may bring about and what follows from it;
- **Also fits here:** cards that would suit the town and are not offered now;
- what goes on **within 30 km**, by its first sentence;
- **Coming:** the next stops of what goes from town to town, such as an inquisition.

The third shows how one card fits the world: how many towns, and the twenty nearest that have it
now. All of it is for your eyes only, and nothing is written. A campaign's `now.md` tells the first
in short, without what may follow, and is written again on every new day and at every new place.

The same command gives the same text again, and an offer keeps its people and its words for as
long as it stands: until its last day, or until its town no longer fits. A town has a card at most
once in the card's `rest`, a year unless the card says otherwise, and the towns near it do not
have it at the same time.

Nothing that happens in a card changes the history yet. If the party does something that
matters there, [shift or cancel](#change-what-is-to-come) an event of the forecast.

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

The first lists the events about the party as `history cards` does, with the word `card-…` that
the others take, and then what you have kept. The others write `now.md` again. Each is about
the town the party is in, unless `--at` names another.

- **`--pin`** keeps an offer: its people, its words and its last day stay as they are, whatever
  becomes of the card or the date. It stands first on `now.md`, with its numbered ends; one in
  another town stands under "Pinned elsewhere". After its last day it says that it ran out and
  that nobody acted, until you play or drop it: that is when you tell what came of it. You may
  also pin a card of the list "Also fits here", which then stands from today for as long as
  such an offer lasts, or, with `--force`, one that does not fit.
- **`--pin ID --anywhere`** lets a card wait: it is pinned in the first town the party comes to
  that it fits. Until then `now.md` tells the nearest such town.
- **`--played`** keeps an event as played, with the number of the end that came about and a
  note, if you like. The card is not offered again anywhere for ten years. Give it once more to
  put the end or the note right.
- **`--dismiss`** leaves an offer out; with `--anywhere` the card is not offered in this
  campaign at all.
- **`--drop`** forgets what is kept of a card in a town, or with `--anywhere` of one that waits
  or is dismissed from the campaign.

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
| `who` | its people: `as`, the trades in the order you would like them, or `any`; `age`; `woman = true` or `false`; `kin = "other"`, of the family of another part, with `younger = true` its child's age; `not_kin = "other"`. `reeve`, `priest`, `warden`, `judge`, `captain` and `steward` are offices, which are the same person in every card of a town |
| `pick` | words of which one is drawn: `pick.sign = ["…", "…"]`, used as `{sign}` |
| `scene`, `asks` | what the party meets; who wants what of it |
| `truth` | one or more things that may be behind it; one is drawn |
| `delay` | what happens if nobody acts, with the day `{end}` in it |
| `ends` | what the party may bring about, and what follows. With `truth = 2` it shows only with the second truth |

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

## See a build on the map

In the desktop app, open the planet build the history was built on
(`map-maker terrain gui --planet FOLDER`, or **Open planet…**), choose the **Planet** maps
and press **History…** to open the history's folder, a campaign on it or a player export.
A history built on another planet build is refused. A planet generated in the app has no
build to compare, and a player export does not name its planet; there only the mesh is
checked (the same world, node count and seed), so relief of another version is not noticed.

- **Year:** the box beside the layers sets the year shown. A year is drawn from the
  century it falls in (401 to 500 show century 500): kingdoms, empires, leagues,
  faiths, roads, relations and town sizes are those at the century's end, while towns
  and strongholds appear from the year they were founded and the century's wars and
  raids up to the year.
- **Political:** a map of the planet's list while a history is open: kingdoms over
  quiet relief, neighbours in different colours. It shows in every projection and on
  regional maps.
- **Layers:** kingdoms, empires (a crown with its clients), leagues, faiths, land
  disposed to division, relations, roads, strongholds, towns, capitals, wars, raids and
  names, each switched on or off alone, above any map. Areas are filled into the map
  itself, so flat, globe and polar views and regional maps show them alike. Lesser
  roads and smaller towns show as you zoom in; capitals always show; names are placed
  by importance and never cover one another.
- **GeoJSON…** writes the layers shown, for the year, as one GeoJSON file.

A build does not store the ways of armies and raids, so wars and raids are marked
where they were decided. Names are the pages' names, looked up for the year.

**A campaign** shows its very day, with your changes (the year box holds that one year): who
holds the land, the towns and the strongholds, the capitals, the leagues and the clients,
and the wars and raids of the century up to that day. When a town falls, the land about it
passes on the same day: that which lies nearer to it than to any other town or stronghold on
the kingdom's land. The borders of the build's next century are not shown before their time, so
those a campaign reaches differ a little from them. People, faiths, roads and the sizes of
towns are those of the century before the campaign began; a town founded since is drawn as one
of the middling size. Relations and land disposed to division are not offered. After `advance` or
`forecast`, open the campaign again to see the change.

**A player export** shows only what it holds, at its date (the year box holds that one
year): the kingdoms and known towns of its political map, towns by their size band, the
capitals its facts hold, and the names it gives the party, under its opaque keys. It
holds no roads, faiths, empires, leagues, relations, wars or raids, so those layers are
not offered. The **Unknown land** layer blanks what the party does not know: blank paper
on the parchment theme, flat grey on the others, on the world map where the export's
known level is below 0 and on a regional map where it is below that map's level (region
1, province 2, local 3), in every projection and on regional drapes. Opening a build and
then its export shows the game master's map and the players' in turn.
