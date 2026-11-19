# Track F: time

Finer time, the present, and changing history from a point
([ADR-0160](../../../adr/0160-centuries-decades-refined-time-and-one-standard-calendar.md),
[ADR-0161](../../../adr/0161-one-loop-per-century-over-snapshots.md)).
[Board](README.md#board)

## LW-F1: Refinement

- **After:** LW-B9 (the step and the war rules), LW-D1 (`reigns.ruler_at`,
  `attach_rulers`), LW-E1 (authored events with their sides resolved).
- **Read:** [ADR-0160](../../../adr/0160-centuries-decades-refined-time-and-one-standard-calendar.md),
  [ADR-0161](../../../adr/0161-one-loop-per-century-over-snapshots.md),
  [ADR-0162](../../../adr/0162-events-act-through-shared-levers.md);
  [data model](../data-model.md) (identities, dates, the record, kinds);
  [rules](../rules.md) (order of a century, wars, raids, strongholds); LW-B5 and LW-B7;
  "In the record" of [LW-D1](d-persons.md#in-the-record);
  [scenario: events](../scenario.md#events); the reports
  [costly wars](../../../research/2026-11-11-costly-wars.md),
  [raids and strongholds](../../../research/2026-11-11-raids-and-strongholds.md),
  [sited strongholds](../../../research/2026-11-12-sited-strongholds.md),
  [divides that are passes](../../../research/2026-11-12-divides-that-are-passes.md),
  [kingdoms that yield](../../../research/2026-11-18-kingdoms-that-yield.md).
  Prototype: `artifacts/research-notes/living-world-refinement/` (untracked;
  `refine_proto.py`, its `README.md`).

### What is written when

- **At build time, in the step.** A stage `refine` runs after stage 14 of the
  [order of a century](../rules.md#one-century-in-order) and before `attach_rulers`
  (LW-D1). For every war of the century it writes the child events (`campaign`,
  `battle`, `siege`), the battlefield sites, and the dates of the war's own rows. It
  reads the century's rows, both snapshots and the ground; it writes no state.
- **On demand.** `reign` events, the place of an army on a date, and the chronicle
  of a place and period (`map-maker history refine`). Nothing is written into a build.
- **Why at build time.** The rows a war's rule writes (the sacks on its way, the end
  of the loser) must fall inside its campaign, and only the step can date them before
  rulers are attached and the century is written. The rows are few: on the reference
  history 188 a century on average and 344 a century after the year 2000, about 5,500
  in all (the disasters schedule has 22,677). Pages, search, knowledge and exports
  then read one record.

### Wars and their ways

A war is a row whose rule sent an army. The rules that send armies (LW-B5, LW-B6,
LW-B7) hand the step one `War` per army:
the parent row, its attacker and defender (the defender is a kingdom, or the seat
town of a province), the winner, the target town, whether the war takes the target,
and the way.

| Parent row | Prototype march kind | Target | Winner | Result rows |
|---|---|---|---|---|
| `conquest`, kingdom taken | 0 | its capital | attacker | the loser's `kingdom_ended`; the taker's `court_moved` into a town it took |
| `conquest`, land taken | 2 | the last town on the way that went to the taker | attacker | |
| `partitioned`, one war per taker by force | 1 | the capital for the taker whose share holds it, else as land taken | attacker | the loser's `kingdom_ended` |
| `war_of_faith` | 3 | the court's capital | attacker | `became_client` |
| `union`, a war of unification | 4 | the capital | attacker | the loser's `kingdom_ended` |
| `province_rose` | 5 put down, 6 broke away | the province's seat | 5 attacker, 6 defender | 6: the new kingdom's `kingdom_began` |
| `client_rose` | 7 put down, 8 broke free | the client's court | 7 attacker, 8 defender | 8: `left_overlord` |
| `yielded` | 9 | the capital | attacker, without a fight | `kingdom_ended` or `became_client` |
| `raid`, `raid_turned_back` | raids | its stronghold, then its prizes | as the raid ended | |

- A march's way is its towns from the attacker's capital to the target, as B5 finds
  it. Between two towns of the way the refinement takes the cheapest path on the
  ground's march graph (the links and hours of march that raids use, sailable water
  included); a node off land makes its steps sea steps. A raid's way is the mesh path
  B5 keeps. A war without a way goes straight from capital to target.
- A result row is the row of that kind in the century naming the loser (the client,
  the province) that the war decided. A rule that already names the war in its
  `caused_by` gives it directly; else the refinement adds the war to its `caused_by`.

### Where the fighting is

Candidates lie on the way inside the land the defender held in the snapshot before
the century; those of 1 to 4 before the field battle's node (7), the others before the
target. In the order of the way (at one node: battle, then siege, then sack):

1. **Landing:** a sea step whose next node is the defender's land: a battle at that
   node, with the chance `P_BARRIER`.
2. **Pass:** a run of barrier links of kind divide (B5's barriers, `PASS_H` applied):
   a battle at the middle of its strongest link, with `P_BARRIER`.
3. **Crossing:** a run of barrier links of kind river whose discharge reaches
   `CROSSING_Q`: a battle at the middle of its strongest link, with `P_BARRIER`.
4. **Border:** when no battle of 1 to 3 was drawn, the first node of the defender's
   land: a battle with `P_BORDER`.
5. **Stronghold:** each stronghold standing in the century's snapshot on the
   defender's land within `FORT_WAY_KM` of the way, the first `MAX_SIEGES` of them, when
   the attacker wins the war: a siege.
6. **Town:** a town on the way that the war's rule plundered: a storm (a short siege),
   then its sack.
7. **Field:** the last node of the way at least `FIELD_KM` before the target: the
   decisive battle, with `P_FIELD` when the war takes a capital or puts down a rising,
   always for land taken and when the defender wins.
8. **Target:** a capital the war takes or a court it subjects (march kinds 0, 1, 3, 4):
   a siege that ends stormed when the war's rule sacked it (a `sack` row of the target
   caused by the war), else surrendered. A seat put down submits without a siege; land
   taken ends with the field battle; a yielding is a march that ends on arrival.

Battles at passes and crossings are rare because ways avoid barriers: of the battles
in the prototype 68 % are field battles, 21 % at the border, 8 % at a landing, 2 % at a
crossing and 0.5 % at a pass. Raids meet their strongholds behind passes more often,
as B5 sites them.

A **raid** has one siege, at the stronghold B5 says it met, held or fallen as the raid
ended. A fallen stronghold's town is sacked at the siege's end; then each prize is
sacked where the raid reaches it. A prize in front of a stronghold that held is taken
before the siege; nothing comes after a siege that held. A raid fights no battle.

### Outcomes that add up

- The last battle or siege of a war goes to its winner.
- In a war the attacker wins, each earlier battle is the defender's with the chance
  `P_HOLD_BARRIER` (landing, pass, crossing) or `P_HOLD_FIELD` (border, field), at most
  `MAX_SETBACKS` times a war. A battle the defender won is a **setback**: the campaign
  ends that day, the next campaign sets out from the battle's place, and its first act
  is a battle at the same place that the attacker wins.
- Sieges are their attacker's, except a raid's siege that held and an authored one.
- A war the defender wins ends with its field battle: nothing follows it, and the war
  has no siege of a stronghold or of the target.
- A yielding has no battle and no siege; a rising put down without a field battle
  submits when the army arrives.

### Time

- **Real time** `t = year + (day − 1) / D`, `D` the scenario's `days_per_year`; the
  date of `t` is the year ⌊t⌋ and the day `1 + ⌊(t − ⌊t⌋) × D⌋`.
- **Seasons.** A war's hemisphere is that of its target. Midsummer is the day
  `m = round(MIDSUMMER × D)` in the north and `m + ⌊D / 2⌋` in the south. The season of
  year `y` opens on the day `midsummer − round(SEASON_OPENS × D)` of `y` and closes on
  `midsummer + round(SEASON_CLOSES × D)` (a day past `D` falls in the next year). With
  360 days the north's season runs from day 79 to day 277, the south's from day 259 to
  day 97 of the next year.
- **Setting out.** The first campaign sets out at the opening of the season of the
  war's year `Y` plus `u × SET_OUT × D` days (u: "refine.set_out", keyed by the war and
  the campaign's number); a later campaign at the next opening plus the same.
- **Marching.** A land step takes its great-circle km over `ARMY_KM_DAY`, a sea step
  over `FLEET_KM_DAY`. An army marches only in season: reaching the closing day on the
  march ends the campaign there, and the next sets out from that node.
- **Acts.** An act starts on arrival; the next step starts when it ends.
  - A battle lasts 1 day, or with the chance `BATTLE_LONG` 2 or 3 (u: "refine.battle").
  - A siege of a stronghold or a target lasts
    `clip(SIEGE_DAYS × exp(SIEGE_SPREAD × z), SIEGE_MIN, SIEGE_MAX)` days; a storm and a
    raid's siege the same with `STORM_DAYS` and `STORM_SPREAD` (z: "refine.siege").
    A siege goes on through winter.
  - An act that ends after the closing day ends its campaign, and the next sets out
    from its place at the next opening.
  - A sack starts the day after its siege ends (on arrival for a raid's prize) and
    lasts `SACK_DAYS`.
- **The century's end.** The last act must end by the last day of the snapshot's
  year. If it does not: turn the last setback into the attacker's win and time again,
  until no setback is left; then multiply every siege's days by 0.8 and time again,
  until it ends in time or the factor falls below 0.05; then scale every time after
  the setting out by the factor that ends the war on the last day. The prototype
  needed the first two for 2 of 1,258 wars and never the third.
- **Draws.** A draw that chooses a candidate is keyed by the war's identity and the
  candidate's cell (salt "refine.fight" for 1 to 4, "refine.field" for 7,
  "refine.hold" for a setback); a draw of an act by the act's identity. Adding an
  authored act therefore moves no draw of another act.

### Dates of the war's own rows

- **The war:** its year is kept; its start gets the first campaign's day (precision
  `day`) and `lasts` the days to the end of its last act. A war with no act lasts its
  march to the target.
- **Members** (rows the war's rule wrote for acts on its way): a sack of a town stormed
  on the way, of a stronghold's town that fell to a raid, of a raid's prize, of the
  target stormed: dated at their act, precision `day`, `lasts` `SACK_DAYS`. A plunder
  in land that changed hands but off the way gets a day between the war's start and
  end (u: "refine.day").
- **Results** (the table above): the war's last day, precision `day`.
- **Placed again:** then every other row of the century that starts before the end of
  a war, member or result in its `caused_by` is placed again with LW-A3's
  `placement.place`, given the end dates of its causes, in the order of causes, so that
  a row placed again moves its own effects.
- A `sack` of no war gets a day by hash (u: "refine.day") and lasts `SACK_DAYS`.

### The rows

- **Identities.** A child event's key is made as `ids.generated_key` makes one, from
  the kind, the parent's identity, the level-12 cell of the child's place and a counter
  that rises only when two children of one kind of one parent share a cell (the battle
  fought again after a setback is 1). The key does not depend on the date, so a change
  of timing keeps every identity.
- **`campaign`:** start at its setting out, `lasts` to its end (the end of its last act,
  its closing day, or a setback's day); `where`: `at` the attacker's capital for the
  first, else the place it set out from; `who`: the attacker (`attacker`), the defender
  (`defender`), the target town (`target`); `part_of` the war. A war gets one campaign
  per season with an act; a war without an act and a raid get none (a raid is one
  season; its siege is `part_of` the raid).
- **`battle`:** `where` the battle's place with `at` its battlefield site; `who`: the
  attacker, the defender and, when the defender is a kingdom with a house that day,
  its ruler (`defender_ruler`, from `reigns.ruler_at`); `part_of` its campaign;
  `outcome` `{"winner": "attacker" | "defender", "how": "won"}`. `attach_rulers` then
  adds the attacker's ruler as `ruler`: the rulers command.
- **`siege`:** `where` `at` the stronghold or town; `who`: attacker, defender, the
  place (`target`) and the defender's ruler as for a battle; `outcome` with `how`
  `stormed`, `surrendered` or `held`.
- A child has no `effects` and no `caused_by` (`part_of` links it); levers stay with
  the war and its members. Importance and secrecy are written as 0; LW-G1's tables give
  them.
- **Battlefield site:** an entity `site` with `sub_kind` `battlefield`, born at the
  battle's start at its place, identity `ids.generated("site", year, cell, counter)`
  (counter in the order of the battles' identities when two sites begin in one cell in
  one year), `attrs`: `ground` (`landing`, `pass`, `crossing`, `border`, `field`,
  `authored`) and `battle` (the first battle there). A war that fights twice at one
  place uses one site.

```json
{"id": "event-4q2m8c0vh7tz", "kind": "battle",
 "start": {"year": 2090, "day": 262, "precision": "day"}, "lasts": {"days": 1},
 "where": {"lon": -91.035, "lat": -20.622, "cell": "12/…", "at": "site-k3v9m1x0r6cw"},
 "who": [{"id": "kingdom-…", "role": "attacker"}, {"id": "kingdom-…", "role": "defender"},
         {"id": "person-…", "role": "defender_ruler"}, {"id": "person-…", "role": "ruler"}],
 "caused_by": [], "part_of": "event-…", "effects": [],
 "outcome": {"winner": "attacker", "how": "won"},
 "origin": "generated", "importance": 0, "secrecy": 0}
```

### Authored battles and sieges

An authored `battle` or `siege` has no rule of the step; LW-E1 resolves its sides and
applies its effects through levers like a custom event's. The refinement places it:

1. Its wars are those of its century whose attacker and defender are its two sides,
   either way round, and whose way passes within `AUTHORED_KM` of its place; the one
   with the nearest way holds it (ties: the lower identity).
2. In that war it is an act fixed at its date, at the way's node nearest its place; a
   generated battle within `MERGE_KM` of it on the way is dropped. Its date, place,
   duration and outcome are the owner's. The army reaches it on its date: let O be the
   last season opening (with its setting-out days) at or before the date; the army sets
   out at O when, timed from O, it arrives in time, and then waits there, in season or
   not; else it sets out earlier by the days it lacks. The war takes the year of that
   setting out, unless one of the war's causes is later.
3. If its winner is the war's, it is one of the war's acts. If not, it is a setback:
   the war's winner fights at the same place the next season and the rest follows.
4. It stands alone (`part_of` null) when no war holds it, when a cause of the war is
   later than it, or when the war cannot end in time after it. E1's `fit` then says
   which.
5. A battle gets its battlefield site like a generated one; a siege names its town or
   stronghold.

The prototype placed one in its example war in 2090, won by the defender: the war kept
its year, the battle became a setback, and the war still ended in 2091; and one in
2085, before the drawn year 2089: the war started in 2085 and ended that autumn.

In a build continued with a campaign (LW-G3), an imposed child is an act fixed as an
authored one is, kept with its identity, and every child the stage adds starts after
the present.

### On demand

- `reign` rows: `refine.reigns_of(kingdom, start, end)` makes one per reign of LW-D1's
  `reigns.of_house` that meets the period: key made as a child's, with the ruler as
  parent and the cell of the capital;
  start and end at precision `day`; `where` `at` the kingdom's capital at the start;
  `who`: the ruler (`ruler`), the kingdom (`kingdom`), the house (`house`); `origin`
  `derived`. A freeze stores one as any row.
- `refine.army_at(war, date)`: the army's place on a date: an act's place while it
  lasts; between two acts along the great circle by time; the last place while it
  winters; none before the setting out or after the end.
- `map-maker history refine BUILD --where LON,LAT,KM --from DATE --until DATE
  [--campaign DIR] [--output FILE]` writes JSON Lines, sorted by start: every event
  whose place, or for a war any child's place, lies in the circle and whose span meets
  the period, with its children; and the `reign` rows of every kingdom that held land in
  the circle in the period. With `--campaign` stored rows win (LW-G3). DATE is `YEAR` or
  `YEAR/DAY`.

### Settings

In the group `refine` of `domain/settings.py`. `FORT_WAY_KM` and `PASS_H` are the
raids' (LW-B5).

| Setting | Default | Where it comes from |
|---|---:|---|
| `REFINE` | true | false leaves out the stage; for the gate |
| `ARMY_KM_DAY` | 20 | Engels (1978): Alexander's army averaged 19.5 km a day over long marches, rest days included |
| `FLEET_KM_DAY` | 80 | declared: sailing fleets with landings and stops |
| `MIDSUMMER` | 0.47 | Earth's northern midsummer, day 172 of 365 |
| `SEASON_OPENS`, `SEASON_CLOSES` | 0.25, 0.30 | declared: armies took the field in spring and went into winter quarters in autumn (late March to early October in the north) |
| `SET_OUT` | 0.08 | declared: setting out within a month of the opening |
| `CROSSING_Q` | 300 m³/s | declared: a river an army cannot simply wade; such a river adds about 1.6 hours to a crossing in the travel rule |
| `P_BARRIER`, `P_BORDER`, `P_FIELD` | 0.5, 0.4, 0.6 | chosen so that wars with two or more battles and sieges have Earth's medians (below) |
| `MAX_SIEGES` | 2 | as above |
| `P_HOLD_BARRIER`, `P_HOLD_FIELD`, `MAX_SETBACKS` | 0.4, 0.3, 2 | declared: the side that chose to fight usually won; ground helps the defender |
| `SIEGE_DAYS`, `SIEGE_SPREAD` | 47, 1.5 | Wikidata: 1,162 sieges of 800 to 1650 with a start and an end to the day: quartiles 16, 47 and 127 days, one in ten under 5 and one in ten over 306 |
| `STORM_DAYS`, `STORM_SPREAD` | 7, 0.8 | declared: the short end of the same table (a quarter last 16 days or less) |
| `SIEGE_MIN`, `SIEGE_MAX` | 3, 730 | declared |
| `BATTLE_LONG` | 0.1 | Wikidata: 3,166 of 3,531 battles of 800 to 1650 with a date have a single day |
| `SACK_DAYS` | 3 | declared: the traditional three days of a sack |
| `FIELD_KM` | 10 | declared: a battle on open ground before the walls |
| `AUTHORED_KM`, `MERGE_KM` | 300, 50 | declared |

Earth's figures were read with `earth_wars.py` in the prototype from a Wikidata query
of items that are a battle (Q178561) or a siege (Q188055) with their dates and the war
they are part of.

### Build

- `history/domain/ids.py`: `child_key(kind, parent, cell, counter)` and `child(...)`.
- `history/domain/record.py`: `Outcome(winner, how)` and the optional `Event.outcome`;
  `schemas/history/record-v1.schema.json` with it.
- `history/pipeline/refine.py`:
  - `War` (the fields above); `way_nodes(war, ground)`; `candidates(war, before,
    after, ground, settings)`; `outcomes(acts, war, settings, seed)`;
    `timing(acts, war, ground, settings, seed, last_year)`; `child_rows(war, acts,
    campaigns)`; `battlefields(rows)`; `date_family(rows, wars)`;
    `place_again(rows)`; `authored(acts, war, event)`;
  - `refine_century(rows, wars, before, after, ground, scenario, seed) -> rows`, the
    stage;
  - `reigns_of(...)`, `army_at(...)`.
- Every rule that sends an army (`pipeline/marches.py`, `raids.py`, `risings.py`,
  `faith.py`) hands it to the step as a `War`. `pipeline/step.py`: the stage before
  `attach_rulers`, left out when `REFINE` is false.
- `history/application/refine.py` and the command `map-maker history refine`.
- The settings above in `domain/settings.py` and their salts in the registry.
- `tests/test_history_refine.py`.

### Gate

- **No snapshot changes:** the reference world built with `REFINE` true and false has
  identical snapshot files. The records differ only by child rows, battlefield sites,
  the start and `lasts` of wars and their members and results, rows placed again, and
  the rulers on those rows.
- **Inside the parent:** on the whole reference history every child starts no earlier
  than its war and ends by the last day of the war's snapshot year; every generated
  battle and siege lies within `FORT_WAY_KM` of the war's way; the war's `lasts` covers
  its children; a war's campaigns do not overlap.
- **The same events:** two builds give identical files; a build continued from 1500
  equals one run through; `refine` gives the same bytes twice and the same rows for a
  war whatever circle and period selected it; adding an authored battle to a war keeps
  the identities and draws of its other acts.
- **Causes precede effects:** every row starts no earlier than each of its causes, and
  no earlier than the end of a cause that is a war.
- **Outcomes add up,** on every war of the reference history: the last battle or siege
  is won by the war's winner; a yielding has no battle or siege; a raid that ended at a
  stronghold that held ends with that siege, held; every member is dated at its act and
  every result on the war's last day.
- **Authored,** on a small world and on the reference world: a battle on a war's way
  is its child at its date; one in another year than the war's moves the war; one
  against the war's winner is a setback followed by the winner's battle; one with no
  war, or no time left, stands alone with `fit` saying why.
- **Figures,** both worlds, against the prototype on the first world (200 to 3000):

  | Figure | Earth | Prototype | Band |
  |---|---:|---:|---:|
  | Wars with 2+ battles and sieges: battles (mean; median; 9 in 10 at most) | 2.16; 2; 4 | 1.79; 2; 3 | 1.5 to 2.3; 2 |
  | The same: sieges | 1.24; 1; 3 | 1.02; 1; 2 | 0.8 to 1.4; 1 |
  | Sieges of strongholds and targets, days (quartiles) | 16, 47, 127 | 17, 46, 114 | within a fifth |
  | Wars that fight, in one season; two; three, % | | 87.0; 12.0; 1.1 | 80 to 92 for one |
  | Wars cut to end in their century, % | | 0.2 | under 1 |
  | Raids with a siege, % | | 68.5 | |
  | Child rows and sites a century (campaigns, battles, sieges, sites) | | 39.5, 45.7, 60.4, 42.0 | |

  Earth's column is the Wikidata table of wars of one to three years with two or more
  battles and sieges (165 wars, 800 to 1650); the generated wars are selected the same
  way. The prototype rebuilt march ways from the towns, so the port's counts may differ;
  its per-war figures must fall in the band.

### Leave out

Simulating at a finer step; armies' sizes and losses (deaths in war stay at zero,
ADR-0162); battles at sea; field battles of raids; a map of a battle (LW-I10); names of
battles beyond C1's patterns.

## LW-F2: The present

- **After:** LW-F1, LW-G3.
- **Build:** for a campaign's present date: events under way, with how far along
  they are; the state of every kingdom, town and office at that date; the forecast
  (events of the build after the present) marked as secret to players; a page "the
  world now" for the game master.
- **Gate:** an event that spans the present is listed as under way; nothing after
  the present appears in the player export.
- **Leave out:** new events invented for the present (hooks are LW-G4).

## LW-F3: Continue from a century

- **After:** LW-B9.
- **Read:** [data model, the build on disk](../data-model.md#the-build-on-disk).
- **Build:** `map-maker history continue BUILD --scenario FILE [--from YEAR]
  --output DIR`: compares the build's resolved scenario with the new one, finds the
  earliest year an entry changes, starts from the snapshot before it, and names the
  parent in the manifest. `--from` may only move the start earlier.
- **Gate:** an unchanged scenario gives a build with identical hashes; an event
  added in 1840 leaves every file up to 1800 identical; the report of the reference
  world says how many people keep their kingdom a century and five centuries after
  an edit, near it and far from it.
- **Leave out:** merging two edited builds.
