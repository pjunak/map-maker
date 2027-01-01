# Living world: the scenario document

The scenario is the one authored input of a history build
([ADR-0159](../../adr/0159-one-scenario-document-with-overrides-and-authored-events.md)).
Row shapes are in the [data model](data-model.md); the
[history guide](../../world-history.md#shape-the-history) shows how to use it. This page is
the exact contract. A build reads and checks the whole document. What no rule applies yet it
refuses by name, and two keys it reads and ignores; those parts are marked **planned** with their
[package](work/README.md#board).

| State | Parts |
|---|---|
| Applied | `seed`, `calendar`, `settings`, `overrides`, `faiths`, `trades`, `notables`, `events` of the kinds [below](#events) with wards, `entities` of the kinds region and deity, `names`, `text`, `sounds`, `knowledge` |
| Read, changes nothing yet | `offices` (LW-D3), `fields` (LW-J4), deities but as the cause of an event (LW-J2) |
| Refused | `span.population` and `span.age` (LW-B11), `facts`, other `entities` (LW-E4), traits other than 1 and habitats (LW-H1), more than one people and homelands (LW-H2), disasters (LW-E3), battles, sieges, campaigns and reigns (LW-F1) |

## What it is

One JSON file, `<name>.scenario.json`, beside the world it belongs to.

- Every key may be left out; a default is generated from the seed and the planet.
- A build writes `scenario.resolved.json` with every default filled in: the generated
  races, faiths, tables and settings. To change a generated thing, copy the
  resolved file over the scenario and edit it.
- A resolved scenario built again gives the same history. That is a test.
- An entry that cannot be honoured stops the build with a message naming it.

## Top level

| Key | Holds |
|---|---|
| `schema`, `planet`, `seed` | format version, path of the planet build, master seed |
| `span` | first and last year, the world's target population and age |
| `calendar` | the standard year and the local calendars |
| `settings` | rule settings that differ from the defaults ([rules](rules.md#settings)) |
| `overrides` | settings and traits for a scope and a period |
| `races` | races and, inside each, its peoples: traits, habitat, homelands, sound sets |
| `faiths`, `deities` | faiths with their numbers; deities with domains |
| `offices`, `trades`, `notables` | tables for persons |
| `events` | authored events and wards; planned: disasters, great persons |
| `entities`, `facts` | places, persons, items and regions set by hand; facts about them or about generated things |
| `names`, `text` | names and notes that replace generated ones |
| `sounds` | sound sets of the peoples' names |
| `fields` | custom fields painted or generated |
| `knowledge` | numbers, tables and sources of the knowledge formula; importance and secrecy of rows ([rules](rules.md#knowledge)) |

## Calendar

```json
{"days_per_year": 360,
 "local": [{"id": "calendar-of-the-rivers",
            "used_by": ["people-lowlanders", "kingdom-2c9v5m1x8qpa"],
            "epoch_year": 412, "new_year_day": 81, "era": "AR",
            "months": [{"name": "Thaw", "days": 30}, {"name": "Midwinter", "days": 1}],
            "week": ["First", "Second"],
            "festivals": [{"name": "Lantern Night", "month": 1, "day": 1}]}]}
```

The record, the scenario and every tool use the standard date. A local calendar only
changes how a date is shown (the months above are cut short).

- `used_by` lists peoples of the scenario and kingdoms by identity, generated ones as
  the pages name them. A people or a kingdom uses one calendar at most.
- Year 1 begins on day `new_year_day` of the standard year `epoch_year`; earlier years
  are 0 and less. `era`, when given, is shown after the year: `3 Thaw 929 AR`.
- Months may be uneven and of any number, but they fill one standard year: a local
  calendar whose months do not add up to `days_per_year` is rejected. A month of one
  day is a day between months and is shown by its name alone.
- The week begins on the first day of year 1 and runs on across years. A festival falls
  on a fixed day of a month every year.

A page shows each date in the calendar of its thing beside the standard date: the
calendar of its kingdom, else of its people, else none
([data model](data-model.md#text-and-links)).

## Settings and overrides

`settings` changes a rule for the whole history. Settings lie in groups (`people`,
`troubles`, `kingdoms`, `division`, `relations`, `towns`, `wars`, `raids`, `unions`,
`faith`, `persons`); an override names a setting alone. An override changes a
setting or a trait for a scope and a period:

```json
{"set": {"aggression": 2.0, "REVOLT": 0.6},
 "scope": {"circle": {"lon": 70, "lat": 10, "km": 900}},
 "from": 1200, "until": 1500, "note": "an age of strife"}
```

- `scope` is `world`, a `circle`, a `region` entity, a `people`, a `faith`, or a
  kingdom by identity or found by a selector. A selector scope is resolved in the first
  century the override holds, against that century's kingdoms, and the kingdom it found
  is kept (by identity) for the rest of its period.
- Where two overrides meet, the narrower scope wins (world, faith, people, kingdom,
  region, circle; of two circles the smaller), then the later entry.
- An override of a rate to 0 forbids; there is no other way to say "never".
- A world-wide override reaches every rule. A narrower one reaches the rules that read a
  setting per place or per kingdom, and may set only those (`SCOPED_SETTINGS` in
  `pipeline/world.py`; others are refused by name):
  - per place: `DIVISION`, the land disposed to division: `rivers` (as its river towns
    make it, the default), `divided` or `united`. It is applied to the century's land
    after the river towns and never carried; it cannot hold for a kingdom, since land is
    disposed before the century's kingdoms are settled;
  - per kingdom, at its heart (a province by its place and faith only, having no
    identity): the risings of provinces (`RISE`, `RISE_WINS`, `RISE_KM`) and of clients
    (`REVOLT`, `REVOLT_KM`, `REVOLT_FAITH`, `REVOLT_FREE`), absorbing (`ANNEX`, `ANNEX_P`,
    `ANNEX_KM`, `ANNEX_FREE`) and the break of a union (`UNION_BREAKS`, by its kingdom),
    yielding (`YIELD`, `YIELD_FREE`, `YIELD_FAITH`, by the kingdom taken).
- Overrides in an event's `lead_up` are overrides like these, after the scenario's own.

## Selectors

An authored entry names its participants by identity or by a selector, because nobody
knows before the build which kingdom holds a place in the year 1800.

| Selector | Means |
|---|---|
| `{"holds": place}` | the kingdom that holds the place at the entry's date |
| `{"crown_over": place}` | the head of that kingdom's bloc (its overlord, or itself) |
| `{"strongest_neighbour_of": selector}` | the neighbour with the most people |
| `{"capital_of": selector}`, `{"house_of": selector}` | its capital, its ruling house |
| `{"nearest": kind, "to": place}` | the nearest entity of a kind |
| `{"role": name}` | a participant of the same event |

A selector that finds nothing stops the build. Selectors are resolved against the
kingdoms of the century the event acts in, as they are settled and merged, before faith,
houses and relations; the house, capital and creed they read are those the kingdom had at
the century's start. An event that lasts several centuries is resolved anew in each: a
war set between the holders of two places is a war between whoever holds them then. An
identity of a kingdom is one a build gave it.

## Races and peoples

```json
{"id": "race-stonefolk", "habitat": {"summer_c": [4, 16], "moisture": [0.3, 1.5],
   "ground": {"mountain": 0.5, "forest": 1.5, "marsh": 3.0}, "strict": true},
 "traits": {"aggression": 0.6, "loyalty": 1.4, "separatism": 1.8, "unity": 0.5,
            "economy": 1.2, "seafaring": 0.0, "lifespan": 2.5, "fertility": 0.5,
            "zeal": 0.8, "openness": 0.4},
 "peoples": [{"id": "people-deep-clans", "homelands": [{"lon": 31, "lat": 44}],
              "sounds": "sounds-stone"}]}
```

A trait multiplies settings of the rules; 1.0 is the fitted behaviour
([ADR-0163](../../adr/0163-races-are-multipliers-on-the-fitted-rules.md)). **Planned:** a
build refuses a trait other than 1, a habitat, homelands and a second people;
[LW-H1](work/h-races.md) has the exact setting and exponent of each trait, and LW-H2 puts
several peoples in one history.

| Trait | Scales |
|---|---|
| `aggression` | odds of a raid, who counts as a rival, how much strength a conquest needs |
| `loyalty` | risings of clients, unrest, how long an overlord keeps a client |
| `separatism` | risings of provinces, distance between capitals, land disposed to division, leagues |
| `unity` | reach of rule, reach of a crown, absorbing clients, how long unions hold |
| `economy` | harvest (what the land carries) |
| `seafaring` | hours of rule over sea and landings (0: no crossing) |
| `lifespan`, `fertility` | length of reigns and houses; growth and recovery of people |
| `zeal` | conversion, missions, wars of faith |
| `openness` | mixing with neighbours, displacement at conquest |
| habitat | where the people can live and how hard each kind of ground is to cross |

A people's `sounds` names a sound set of the top-level `sounds`. The six defaults
(`sounds-river`, `-stone`, `-sun`, `-leaf`, `-isle`, `-ash`) are always there; a listed
set with a default's identity takes its place. A people that names none gets a set
drawn by hash for it, `sounds-people-<key>`, which the resolved scenario lists:

```json
{"id": "sounds-marsh", "onsets": ["b", "m", "w", "w"], "vowels": ["a", "e"],
 "codas": ["sh", "n"], "patterns": ["OV", "OVC"], "length": [1, 2],
 "endings": {"town": ["{name}", "{name}fen"], "house": ["House {name}"]}}
```

An entry listed twice is drawn twice as often. A syllable is `V`, `OV`, `VC` or `OVC`
(onset, vowel, coda); a stem has `length` syllables, one fewer before a suffix. Endings
are kept per kind of entity, or per finer key such as a feature's sub-kind; a kind
without endings takes the bare stem. `map-maker history names SCENARIO --sample 40`
prints sample names per people and kind.

A people may override any value of its race. A matrix `relations` between peoples
sets their default stance (hostile to allied).

Traits are positive; where a mean or a power reads one it is clipped to 0.01 to 100.
The first people of a scenario is the reference people: its habitat shapes what the
land carries and the hours of travel, and every other people is expressed against it. A
scenario that names no race has the default one, `race-default` with one people,
`people-default`: every trait 1, no habitat, no homelands, the sound set `sounds-river`. So
every scenario has a people to name its history, and the resolved scenario lists it.

## Faiths and deities

A faith keeps the numbers of the prototype's faith document: founding year and place,
`zeal`, `mission_h`, `convert`, `parent` for a schism, `holy` land
([faith and division](../../research/living-world/2026-11-13-faith-and-division.md)). It gains
`clergy` (none, or titles by rank) and `deities`. The prototype's `self_rule` flag is
gone: land disposed to division comes from river towns.

A scenario that lists no faith (with `FAITH` on) gets the planned faiths of the
`faith` settings, written into the resolved scenario. A faith whose `place` is null is
founded in a great town the history chooses, far from other faiths; `"parent": "auto"`
makes a schism of the faith held at its place when it is founded. The place a faith
was founded at is in its entity in the record: copy it into the scenario to keep it.

## Offices, trades and notables

`trades` and `notables` shape the [residents](rules.md#residents). `offices` is **planned**
(LW-D3): read and checked, and no rule uses it.

```json
{"id": "office-master-of-coin", "title": {"default": "Master of Coin"},
 "when": {"any": ["capital", {"size_at_least": 20000}]}, "count": 1,
 "succession": "appointed", "years": [5, 25]}
```

- `when` combines conditions: `capital`, `port`, `stronghold`, `self_rule`,
  `size_at_least`, `faith_has_clergy`, `kingdom_has_courts`.
- `trades` gives, per kind and size of town, holders per thousand people; the first
  by rank is the one a page names.
- `notables` gives noble households by size and kind of town. A person set by hand in
  `entities` needs no office.

## Events

An authored event is an [event row](data-model.md#the-record) with three more fields:

- `strength`: `must` (default), `likely` with `odds` (a multiplier on the rule's
  chance), or `never` (the chance 0). Only a rising (`client_rose`, `province_rose`) may
  be `likely` or `never`; for the rest an override of the rule's rate does it.
- `cause`: `{"kind": "divine", "by": deity}`, `natural`, `unexplained`, or
  `caused_by` with events (which, if authored, start no later).
- `lead_up`: overrides and events that prepare it: the overrides hold as any other, the
  events are its causes.

An authored event is imposed forward: the centuries before the one it starts in are
built as without it. It acts in the centuries its years touch (an instant in the century
of its start), as exactly as its rule allows (below), keeps its own date and duration,
and is written once, in the century of its start, as a row of origin `authored` with
`strength`, `cause` and `outcome`. The rows it causes name it in `caused_by` and are
dated in its years: no earlier than its start and no later than its end (an instant: its
start's year); where something they follow (another cause, the beginning of what they
name) ends later, that wins and its fate says so (`caused_late`). An entry that cannot be
honoured in a century (nobody holds the union's place, a kingdom that does not exist
then, a client without an overlord to rise against, a selector that finds nothing) stops
the build with a message that names the entry and the reason.

What became of every entry (events, wards, overrides) is its fate, in every century its
years touch ([ADR-0172](../../adr/0172-entries-have-an-order-and-report-their-fate.md);
the file in the [data model](data-model.md#the-build-on-disk)): `honoured`, `in_part`,
`overridden` or `not_reached`, with notes that say why. An event's fate carries its fit:
what the rules would have done and what was imposed, in words and a number from 0
(imposed against the history) to 1 (it would have happened), worked out in every century
it acts in. A union: the share of its circle's people the rules' own merge, run without
the unions set by hand, gave the unifier (a union of clients: the share the relations
without forcing made the unifier's or its clients); a relation: whether the rules had it;
a rising: the rule's chance, or 0 where strength alone would have decided otherwise; a
court converted or belief: the share of its people that held the faith; a ward: 1 / (1 +
the harms it turned away + the sizes its band moved, where the band set the century's
snapshot); an event that acts only through
`people`, `harvest` or `strength`: 1, nothing in the history stood against it.

Precedence: an entry wins over the rules. Of two overrides that hold
at one place, the narrower scope wins, then the later entry, and the one that lost says
so. An event wins over an override where it acts, the narrowest scope there is, and the
override says so. Two events whose years meet contradict when they set one thing apart in
one century (of two whose years do not meet, the later one's setting is applied and,
where the settings differ, the earlier says it gave way): a kingdom's overlord or rising,
how two kingdoms stand, the realm of a settled kingdom, a court's creed, a place's faith in
the century of a belief's start, a town's size band (two bands that meet agree). The build
is refused before it starts where the scenario names the thing (by identity, a province by
the position it holds, areas of belief that meet), else it stops in the century that shows
it, naming both. A rising whose outcome is drawn sets none: where another entry sets the
overlord or the realm of its kingdom, that decides the outcome.

When an entry acts. An entry holds the days `first ≤ day <
after`, whole day numbers: one with `lasts` from the day it starts, an instant its day, or
its whole year where no day is given; an effect's own `years` make whole days from the
entry's first. A century's snapshot is the state on its last day. An entry is exact where
its rule has dates; a setting of an override acts on whole centuries, and its fate says so
(`whole_century`):

| Lever or kind | From its start to its end |
|---|---|
| `people`, `harvest`, `belief` | `people` in the decade that holds its first day; `harvest` by the share of each decade it holds; `belief` once, in the century of its start. A century's decades are its years 1 to 10, 11 to 20 and so on |
| `strength` | in every century its own `years` (else the event's) touch, the event resolved there too, as `1 + (factor − 1) × share`, the share of the century those years cover: so in the relations of the snapshot, and through them in who raids whom. The outcome of a client's rising takes the whole factors that hold on the first day of the year the rising is placed in |
| `relation`; `court_converted` with `lasts`; `size_band` | forced in the snapshot of every century whose last day it holds. In a century its years touch whose last day it does not hold it is not forced and is `honoured`; in the one they end in, a row the rules write that changes what it held starts no earlier than its end (the pair's `became_client` and `left_overlord`, the court's `court_converted`). One with a duration that lies inside one century forces no snapshot: a relation `client` or `free` and a court are written as facts (`overlord`, `creed`) from the entry's start, and from the day it is over as who or what held before, or an end; any other relation is the entry's row alone; the rules' rows that change that overlord or creed in the century start after it (all `honoured`); a `size_band` finds no size to hold (`not_reached`, `found_nothing`). An instant `court_converted` acts in the century of its start |
| `union` | pinned in every century its years touch, merged in the century of its start, its wars dated in its years, broken at its end when `outlasts` is false |
| `client_rose`, `province_rose` | in every century its years touch; its rows dated in its years |
| `protect` against `pestilence` | turned away when the pestilence starts on a day the ward holds, and the town is not named as reached |
| `protect` against `drought`, `cold_spell` | the days the ward holds are taken out of the spell: in each decade it counts by the share of its days there that no ward holds, so one under way stops on the ward's first day and bites again after its last. One `spared` row for a spell and town, on the first day held |
| `protect` against `raid`, `sack`, `conquest`, `unrest` | the harm is turned away when its day is one the ward holds: the day a raid reaches the town or takes its stronghold, the day an army plunders it, the day the siege of the target ends, the century's last day for a conqueror's storm, and the first day of its year for a harm known only to its year (unrest, a sack of a war without a march) |
| a setting of an override | on the centuries whose last year lies in its years (`whole_century`, naming the years set outside its own and its own left unset) |

An override is exact when it starts in a century's first year and lasts whole centuries.
Every century is stepped alone from the snapshot before it, so a continued build makes the
same files.

An event of a built-in kind runs that rule with its participants and outcome forced.
These kinds are built:

| Kind | Participants and place | Outcome |
|---|---|---|
| `union` | `where`: the place (a position or a town) and the circle (`km`); the unifier is the kingdom that holds the place | every kingdom with its heart in the circle is merged into the unifier's by arms, a war of unification (a `conquest` caused by the union) for each kingdom of the century before it takes; no province rises by distance while it is set. `merge` false: the kingdoms of the circle become its clients instead. `outlasts` false: it breaks up in the century its years end (the `union_broke` at their end); else it lasts while its house stands |
| `client_rose` | `client` (a selector or identity), or every client with its heart in the area of `where` | `winner`: `client` (it goes free; in an area, kingdoms without an overlord are given none) or `overlord` (it stays a client); none: the strengths of its year decide |
| `province_rose` | `province` named by `{"holds": position}` (a province has no identity), or every province with its heart in the area of `where` | `winner`: `province` or `crown`; none: the rule's chance |
| `court_converted` | `court` (a kingdom) and `faith` (of the scenario) | the court takes the faith, and keeps it through the event's years; the rule writes no conversion of its own |

The other kinds are refused by name: disasters (LW-E3), `spared` (set a ward), campaigns,
battles, sieges and reigns (LW-F1), `faith_founded` and `schism` (set the faith's founding
in `faiths`); the rest (`conquest`, `raid`, ...) take a custom event with levers. An
event of kind `custom` does only what its `effects` list, through the levers a rule reads
(`relation`, `strength`, `belief`, `people`, `harvest`; [data model](data-model.md#levers)).
A relation's other kingdom is named in `with` by a role of the event or an identity; a
relation `free` names none and gives its target no overlord. A `hostile` relation set by
hand is a war: the two are also kept out of one bloc (the one under an overlord leaves it),
which the rules' own enmities are not.

## Wards

A ward is an event with the `protect` lever
([ADR-0162](../../adr/0162-events-act-through-shared-levers.md)). Harms that can be
listed: `raid`, `sack`, `conquest`, `unrest`, `pestilence`, `drought`, `cold_spell`,
`flood`, `eruption`, `earthquake`, `sea_wave`. A `size_band` keeps the town in a
range. Each harm turned away writes a `spared` event.

- Both levers act on a town named by the identity a build gave it; a town set by hand
  waits for LW-E4. A ward acts on the days it holds, as the table of [events](#events)
  says, and the town must stand in every century its years touch.
- The rules draw the century's wars, raids and unrest without reading a ward, and the
  first dating gives each harm its day; then the judge (`pipeline/harm.py`) holds each, in
  the order of their days, against the wards of its day. Nothing dated before a ward's
  first day changes but the length of a raid it sent on.
- What is turned away: a raid's prize or the town of the stronghold it took (`raid`; the
  stronghold falls), the plunder of an army on its march (`sack`), a capital's sack and a
  conqueror's storm when its kingdom falls (`conquest`; the kingdom still falls and the
  court still moves), plunder in unrest (`unrest`), a pestilence that starts on a day the
  ward holds and the days it holds of a drought or cold spell, in its market area at the
  century's start. No rule makes the other harms yet (LW-E3).
- The harms of one war at one town are one act, weighed harm by harm. A storm is judged
  with the act of its war where there is one: a war a ward turned away does not storm the
  town later, and a storm by a war that harmed the town on an open day stands.
- A raid turned away goes on to the first town, by the scores of its rule, that it has not
  passed or visited and whose sack ends by the latest end of a war of the century and
  before the start of an entry that names the raid as its cause; that visit is judged on
  its own day. With none left it goes home. It keeps its days.
- A size band scales the town's size into the band in the snapshot of every century
  whose last day the ward holds.
- A `spared` event is written per town and cause (the raid, war or trouble), on the day the
  harm had, caused by it and by the wards of that day, with a `protect` effect for each harm.

## Disasters

**Planned** (LW-E3). Today the troubles are drawn century by century and a build refuses the
disaster kinds.

The generated schedule appears in the resolved scenario as events of the disaster
kinds, each with `start`, `lasts`, `where` with an extent, and `severity`. Edit,
delete or add entries; `settings.troubles.SCHEDULE` false leaves only authored ones.

## Great persons

**Planned** (LW-D4); the schema has no such kind yet. Until then a custom event with
`strength` gives a kingdom its conqueror.

An event of kind `great_person` with a birth place, a lifetime, a `role`
(`conqueror`, `prophet`, `saint`, `reformer`, `tyrant`) and levers, for example
`strength` 2.0 for a conqueror's kingdom during the reign.

## Entities set by hand

A row in `entities` with an authored identity. A town set by hand is settled in its
year at its place and keeps its identity; a person set by hand is stored and wins over
the formula; a region is a named area for scopes and pages. A build takes regions and
deities today; a town, stronghold, site, village or person set by hand is refused by
name until LW-E4, LW-I7, LW-I5 or LW-D3 places it (a town's identity is stored in the
snapshot as a generated key). A generated entity is named by the identity a build gave it.
Facts set by hand (`facts`) are refused too: no rule reads them yet.

## Names and text

```json
{"names": [{"id": "town-7k2m9qx4hd3f", "name": "Silverford"}],
 "text":  [{"id": "event-b81t0c5rwe2k", "text": "{town-7k2m9qx4hd3f} burned for three days."}]}
```

A text row is for the game master unless it says `"players": true`. A rename changes
every page and label, because text holds identities. Names are read from the build, so a
new name needs a new build today ([TODO](../../../TODO.md), "Names and notes in a running
campaign")
([ADR-0165](../../adr/0165-names-are-looked-up-by-identity.md)).

## Custom fields

**Planned** (LW-J4): read and checked, and no rule reads one.

A field is a named number over the world: generated from the seed, or painted as
circles with a value. Habitats, disaster rates, site scores and overrides may read
it. What a field means (magic, blight, blessing) is the owner's.

## Entries of the shaping tools

Planned ([track K](work/k-shaping-tools.md),
[ADR-0175](../../adr/0175-tools-that-shape-a-history-write-the-scenario.md)). Each is an
entry of this document like any other, in the order of
[ADR-0172](../../adr/0172-entries-have-an-order-and-report-their-fate.md):

| Entry | How it is written | Package |
|---|---|---|
| a kept event | `history keep`, from a generated event | LW-K3 |
| a redraw | by the command that draws again, or by hand: one draw changed | LW-K4 |
| a doom; a ward of a house or a kingdom | by hand, like a ward | LW-K5 |
| a situation | by hand; it expands into entries | LW-K6 |
| a tone | by hand; a named set of overrides | LW-K7 |
| a goal | by hand; tried and reported | LW-K8 |
| a zone nobody settles, or left blank | by hand | LW-E4 |

## Worked examples

A war set by hand, a union for a span of years and a custom event with a duration; a
build takes all three today (the places are of the reference world):

```json
{"schema": "history-scenario-v1", "planet": "../aethelara/planet-3200k-v32", "seed": 20261118,
 "overrides": [
  {"set": {"DIVISION": "united"}, "scope": {"circle": {"lon": 40.0, "lat": 12.0, "km": 600}},
   "from": 1200, "note": "the plain stays one kingdom"}],
 "events": [
  {"id": "event-the-long-war", "kind": "custom", "start": {"year": 1410},
   "lasts": {"years": 250},
   "who": [{"role": "defender", "select": {"holds": {"lon": 61.2, "lat": 27.4}}},
           {"role": "attacker", "select": {"strongest_neighbour_of": {"role": "defender"}}}],
   "effects": [{"lever": "relation", "target": {"role": "attacker"},
                "relation": "hostile", "with": "defender"},
               {"lever": "strength", "target": {"role": "attacker"}, "factor": 1.3, "years": 50}]},
  {"id": "event-the-unification", "kind": "union", "start": {"year": 1520},
   "lasts": {"years": 200}, "where": {"lon": 58.38, "lat": 24.98, "km": 900},
   "outcome": {"outlasts": false}},
  {"id": "event-the-long-rains", "kind": "custom", "cause": {"kind": "natural"},
   "start": {"year": 1630, "day": 90}, "lasts": {"years": 4},
   "where": {"lon": 60.0, "lat": 26.5, "km": 400},
   "effects": [{"lever": "harvest", "target": {"lon": 60.0, "lat": 26.5, "km": 400},
                "factor": 0.5},
               {"lever": "people", "target": {"lon": 60.0, "lat": 26.5, "km": 250},
                "share": 0.05}]}]}
```

The war holds in every century from 1500 to 1700, between whoever holds the place then
and its strongest neighbour; the union merges the circle's kingdoms by arms in 1520 and
breaks up in 1720, the century after its years settled anew; the rains halve the harvest
for four years and kill a twentieth of the people near their centre in the 1630s.

The example of the plan, with parts that are not built yet (a town set by hand: LW-E4; a
battle: LW-F1; a flood: LW-E3); a city spared by a divine being, a battle that must happen,
years of flood, and a rename. The ward is built: on a generated town (named by its
identity) a build takes it as it stands:

```json
{"schema": "history-scenario-v1", "planet": "../aethelara/planet-3200k-v32", "seed": 20261118,
 "entities": [
  {"id": "deity-the-quiet-lady", "kind": "deity"},
  {"id": "town-silverford", "kind": "town", "born": {"year": 700},
   "where": {"lon": 58.38, "lat": 24.98}}],
 "events": [
  {"id": "event-the-quiet-ward", "kind": "custom",
   "start": {"year": 800}, "lasts": {"years": 2200}, "where": {"at": "town-silverford"},
   "cause": {"kind": "divine", "by": "deity-the-quiet-lady"},
   "effects": [
    {"lever": "protect", "target": "town-silverford",
     "harms": ["raid", "sack", "conquest", "unrest", "pestilence", "drought", "cold_spell", "flood"]},
    {"lever": "size_band", "target": "town-silverford", "least": 8000, "most": 20000}]},
  {"id": "event-battle-of-three-fords", "kind": "battle",
   "start": {"year": 1512, "day": 141, "precision": "day"}, "lasts": {"days": 2},
   "where": {"lon": 61.2, "lat": 27.4},
   "who": [{"select": {"holds": {"lon": 61.2, "lat": 27.4}}, "role": "defender"},
           {"select": {"strongest_neighbour_of": {"role": "defender"}}, "role": "attacker"}],
   "outcome": {"winner": "defender"},
   "effects": [{"lever": "strength", "target": {"role": "attacker"}, "factor": 0.6, "years": 50}]},
  {"id": "event-the-long-rains", "kind": "flood", "cause": {"kind": "natural"},
   "start": {"year": 1630}, "lasts": {"years": 4}, "severity": 1.5,
   "where": {"lon": 57.0, "lat": 23.0, "km": 400}}],
 "names": [{"id": "town-silverford", "name": "Silverford"}]}
```

## From the prototype's pins

| Prototype pin | Becomes | In a build |
|---|---|---|
| `region` (divided or united) | override of the disposition to division in a circle | `DIVISION` `divided` or `united` |
| `annex` | override of the absorbing settings in a circle | `ANNEX`, `ANNEX_P`, `ANNEX_KM`, `ANNEX_FREE` by the client's heart |
| `secede`, `revolt` with a chance | override of the rising's chance; chance 0 forbids | `RISE`, `RISE_KM`; `REVOLT`, `REVOLT_KM`, `REVOLT_FAITH`, `REVOLT_FREE` (all 0 holds the clients); a rising `likely` or `never` |
| `secede`, `revolt` with `wins` | event `province_rose` or `client_rose` with a forced outcome | `outcome.winner` |
| `yield` | override: a kingdom there yields, or never does | `YIELD` 0 with `YIELD_FREE` false: never; a small `YIELD` with `YIELD_FAITH` false: always |
| `union` | event `union` with `lasts`; `merge` and `lasts` as options | `outcome.merge`, `outcome.outlasts` (the prototype's `lasts`, renamed beside the event's own `lasts`) |
| `relation`, `crown` | event with the `relation` or `rule` lever between two selectors | the `relation` lever; `crown` is the relation `free`; the `rule` lever is refused (a union gives a kingdom to another) |
| `court` | event `court_converted` | yes |
| `people` | event with the `belief` lever | yes |
| `seat` | fact `high_seat_of`, set in `entities` | not yet: facts set by hand are refused |
