# Living world: the scenario document

Planned. The scenario is the one authored input of a history build
([ADR-0159](../../adr/0159-one-scenario-document-with-overrides-and-authored-events.md)).
Row shapes are in the [data model](data-model.md).

## What it is

One JSON file, `<name>.scenario.json`, beside the world it belongs to.

- Every key may be left out; a default is generated from the seed and the planet.
- A build writes `scenario.resolved.json` with every default filled in: the generated
  races, faiths, disasters and settings. To change a generated thing, copy the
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
| `events` | authored events, wards, disasters, great persons |
| `entities`, `facts` | places, persons, items and regions set by hand; facts about them or about generated things |
| `names`, `text` | names and notes that replace generated ones |
| `sounds` | sound sets of the peoples' names |
| `fields` | custom fields painted or generated |
| `knowledge` | numbers, tables and sources of the knowledge formula; importance and secrecy of rows (shape in LW-G1) |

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
  kingdom found by a selector.
- Where two overrides meet, the narrower scope wins (world, faith, people, kingdom,
  region, circle; of two circles the smaller), then the later entry.
- An override of a rate to 0 forbids; there is no other way to say "never".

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

A selector that finds nothing stops the build.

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
([ADR-0163](../../adr/0163-races-are-multipliers-on-the-fitted-rules.md)). Package
LW-H1 fixes the exact settings per trait from this table.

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
land carries and the hours of travel, and every other people is expressed against it
(LW-H2). A scenario that names no race has the default one, `race-default` with one
people, `people-default`: every trait 1, no habitat, no homelands, the sound set
`sounds-river`. So every scenario has a people to name its history, and the resolved
scenario lists it.

## Faiths and deities

A faith keeps the numbers of the prototype's faith document: founding year and place,
`zeal`, `mission_h`, `convert`, `parent` for a schism, `holy` land
([faith and division](../../research/2026-11-13-faith-and-division.md)). It gains
`clergy` (none, or titles by rank) and `deities`. The prototype's `self_rule` flag is
gone: land disposed to division comes from river towns.

A scenario that lists no faith (with `FAITH` on) gets the planned faiths of the
`faith` settings, written into the resolved scenario. A faith whose `place` is null is
founded in a great town the history chooses, far from other faiths; `"parent": "auto"`
makes a schism of the faith held at its place when it is founded. The place a faith
was founded at is in its entity in the record: copy it into the scenario to keep it.

## Offices, trades and notables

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

- `strength`: `must` (default) or `likely` with `odds` (a multiplier on the rule's
  chance in the scope and period).
- `cause`: `{"kind": "divine", "by": deity}`, `natural`, `unexplained`, or
  `caused_by` with events.
- `lead_up`: overrides and events that prepare it.

After a build the event carries `fit`: what the rule would have needed and what was
there, in words and a number from 0 (imposed against the history) to 1 (it would
have happened).

An event of a built-in kind (`union`, `conquest`, `faith_founded`, `client_rose`, ...)
runs that rule with its participants and outcome forced. An event of kind `custom`
does only what its `effects` list.

## Wards

A ward is an event with the `protect` lever
([ADR-0162](../../adr/0162-events-act-through-shared-levers.md)). Harms that can be
listed: `raid`, `sack`, `conquest`, `unrest`, `pestilence`, `drought`, `cold_spell`,
`flood`, `eruption`, `earthquake`, `sea_wave`. A `size_band` keeps the town in a
range. Each harm turned away writes a `spared` event.

## Disasters

The generated schedule appears in the resolved scenario as events of the disaster
kinds, each with `start`, `lasts`, `where` with an extent, and `severity`. Edit,
delete or add entries; `settings.troubles.SCHEDULE` false leaves only authored ones.

## Great persons

An event of kind `great_person` with a birth place, a lifetime, a `role`
(`conqueror`, `prophet`, `saint`, `reformer`, `tyrant`) and levers, for example
`strength` 2.0 for a conqueror's kingdom during the reign.

## Entities set by hand

A row in `entities` with an authored identity. A town set by hand is settled in its
year at its place and keeps its identity; a person set by hand is stored and wins over
the formula; a region is a named area for scopes and pages.

## Names and text

```json
{"names": [{"id": "town-7k2m9qx4hd3f", "name": "Silverford"}],
 "text":  [{"id": "event-b81t0c5rwe2k", "text": "{town-7k2m9qx4hd3f} burned for three days."}]}
```

A text row is for the game master unless it says `"players": true`. A rename changes
every page and label; no build is needed
([ADR-0165](../../adr/0165-names-are-looked-up-by-identity.md)).

## Custom fields

A field is a named number over the world: generated from the seed, or painted as
circles with a value. Habitats, disaster rates, site scores and overrides may read
it. What a field means (magic, blight, blessing) is the owner's.

## Worked example

A city spared by a divine being, a battle that must happen, years of flood, and a
rename:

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

| Prototype pin | Becomes |
|---|---|
| `region` (divided or united) | override of the disposition to division in a circle |
| `annex` | override of the absorbing settings in a circle |
| `secede`, `revolt` with a chance | override of the rising's chance; chance 0 forbids |
| `secede`, `revolt` with `wins` | event `province_rose` or `client_rose` with a forced outcome |
| `yield` | override: a kingdom there yields, or never does |
| `union` | event `union` with `lasts`; `merge` and `lasts` as options |
| `relation`, `crown` | event with the `relation` or `rule` lever between two selectors |
| `court` | event `court_converted` |
| `people` | event with the `belief` lever |
| `seat` | fact `high_seat_of`, set in `entities` |
