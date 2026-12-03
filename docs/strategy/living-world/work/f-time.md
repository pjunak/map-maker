# Track F: time

Finer time, the present, and changing history from a point
([ADR-0160](../../../adr/0160-centuries-decades-refined-time-and-one-standard-calendar.md),
[ADR-0161](../../../adr/0161-one-loop-per-century-over-snapshots.md)).
[Board](README.md#board)

## LW-F0: Spans of wars

- **After:** LW-A3. LW-B9b's dating stage calls it for the wars LW-B5 to LW-B7 write.
- **Read:** [ADR-0160](../../../adr/0160-centuries-decades-refined-time-and-one-standard-calendar.md),
  [ADR-0161](../../../adr/0161-one-loop-per-century-over-snapshots.md);
  [data model](../data-model.md) (identities, dates, the record); LW-A3's
  `domain/placement.py`; [rules](../rules.md) (wars, raids, strongholds); the reports
  [costly wars](../../../research/2026-11-11-costly-wars.md),
  [raids and strongholds](../../../research/2026-11-11-raids-and-strongholds.md),
  [sited strongholds](../../../research/2026-11-12-sited-strongholds.md),
  [divides that are passes](../../../research/2026-11-12-divides-that-are-passes.md),
  [kingdoms that yield](../../../research/2026-11-18-kingdoms-that-yield.md).
  Prototype: `artifacts/research-notes/living-world-refinement/` (untracked;
  `spans_proto.py`, its `README.md`).

A pure function gives a war its **plan**: the acts on its way (battles, sieges), their
days, its campaigns by season, and so its **span**, the day it starts and the day it
ends. The dating stage of the century step (LW-B9b) calls it for every war a rule wrote,
dates the war with the span, and dates the war's results and sacks from the plan; facts
and the `born` years of entities a result creates follow from those dates. The snapshot
keeps the years the house rule drew; the record dates a house's events from them, no
earlier than their causes (LW-B9).
No generated row is dated again afterwards. LW-F1 adds the child events inside the
span.

### A war

`War`, what the calling rule knows when it writes the war:

- `parent`: the war row's identity (an event's identity holds no year, so it is known
  before the date); `kind`, one of the table below;
- `attacker`, `defender`: kingdoms; for a province the defender is its seat town;
  `winner`: `attacker` or `defender`, as the rule decided;
- `placed`: the year from `placement.place(parent, S, seed, causes)`, given the **end**
  dates of the war's causes; `after`: the latest end of its causes (in a build continued
  with a campaign, also the day after the present); `depth`: the number of wars of the
  century in its chain of causes; `S`: the snapshot's year;
- `way`: a march's towns from the attacker's capital to the target, as LW-B5 finds them;
  a raid's mesh path as LW-B5 keeps it;
- `land`: the defender's nodes: its land in the snapshot before the century; for a
  province, the nodes of the rising (LW-B7); for a kingdom born in the century, its land
  in this century's kingdoms;
- `strongholds`: those standing in the snapshot before the century (the war rules run
  before the century's strongholds are sited), each with identity and node;
- `target`: a town (identity, node); `takes_target`; `stormed`: the rule sacks the
  target;
- for a raid: the stronghold it met (identity, node, held or not) and its prizes, in the
  order of the way;
- `authored`: the authored battle or siege the war holds (below), or none.

And from the ground: the march graph (links and hours of march, sailable water
included), LW-B5's barrier arrays (the hours a link adds and its kind), discharge and
node positions.

| Parent row | Prototype march kind | Target | Winner | Results |
|---|---|---|---|---|
| `conquest`, kingdom taken | 0 | its capital | attacker | the loser's `kingdom_ended`; the taker's `court_moved` into a town it took |
| `conquest`, land taken | 2 | the last town on the way that went to the taker | attacker | |
| `conquest`, a partition's share by force, one per taker | 1 | the capital for the taker whose share holds it, else as land taken | attacker | the loser's `partitioned` and `kingdom_ended` |
| `war_of_faith` | 3 | the court's capital | attacker | `became_client` |
| `union`, a war of unification | 4 | the capital | attacker | the loser's `kingdom_ended` |
| `province_rose` | 5 put down, 6 broke away | the province's seat | 5 attacker, 6 defender | 6: the new kingdom's `kingdom_began` |
| `client_rose` | 7 put down, 8 broke free | the client's court | 7 attacker, 8 defender | 8: `left_overlord` |
| `yielded` | 9 | the capital | attacker, without a fight | `kingdom_ended` or `became_client` |
| `raid`, `raid_turned_back` | raids | its stronghold, then its prizes | as the raid ended | |

- Between two towns of a march the way is the cheapest path on the march graph; a node
  off land makes its steps sea steps. A war without a way goes straight from capital to
  target.
- Plans are made war by war. Two wars may besiege one stronghold at the same time; each
  has its own siege.

### Where the fighting is

Candidates lie on the way where it crosses `land`: those of 1 to 4 before the field
battle's node (7), the others before the target. In the order of the way (at one node:
battle, then siege):

1. **Landing:** a sea step whose next node is in `land`: a battle at that node, with the
   chance `P_BARRIER`.
2. **Pass:** a run of barrier links of kind divide (`PASS_H` applied): a battle at the
   middle of its strongest link, with `P_BARRIER`.
3. **Crossing:** a run of barrier links of kind river whose discharge reaches
   `CROSSING_Q`: a battle at the middle of its strongest link, with `P_BARRIER`.
4. **Border:** when no battle of 1 to 3 was drawn, the first node in `land`: a battle
   with `P_BORDER`.
5. **Stronghold:** when the attacker wins, the first `MAX_SIEGES` strongholds in `land`
   within `FORT_WAY_KM` of the way, in the order of the way, each placed at its nearest
   node of the way: a siege.
6. **Field:** the last node of the way at least `FIELD_KM` before the target, or the
   target's node when there is none: the decisive battle, with `P_FIELD` when the war
   takes a capital or puts down a rising, always for land taken and when the defender
   wins.
7. **Target:** when the war takes the target or subjects its court (march kinds 0, 1, 3,
   4): a siege, `how` `stormed` when `stormed`, else `surrendered`. A seat put down
   submits without a siege; land taken ends with the field battle; a yielding is a march
   that ends on arrival.

On the reference history 68 % of battles are field battles, 21 % at the border, 8 % at
a landing, 2 % at a crossing and 0.5 % at a pass: ways avoid barriers. Raids meet their
strongholds behind passes more often, as LW-B5 sites them.

A **raid** has one siege, at the stronghold it met, held or taken as the raid ended,
and then its prizes; a prize in front of a stronghold that held is taken before the
siege, at the siege's node at the latest (the raid rule measures its prizes from where
the raid enters the land). A raid fights no battle.

### Outcomes

- The last battle or siege of a war goes to its winner.
- In a war the attacker wins, each earlier battle is the defender's with the chance
  `P_HOLD_BARRIER` (landing, pass, crossing) or `P_HOLD_FIELD` (border, field); the
  first `MAX_SETBACKS` such draws in the order of the way are kept, later ones give the
  battle to the attacker. A battle the defender won is a **setback**: the campaign ends
  with it, and the next campaign's first act is the same battle fought again, won by the
  attacker.
- In a war the defender wins, earlier battles are the attacker's, and the war ends with
  its field battle: no siege of a stronghold or of the target.
- Sieges are their attacker's, except a raid's that held and an authored one.
- A yielding, and a rising put down without a field battle, have no act.

### Time

- **Days.** `T = year × D + day − 1`, `D` the scenario's `days_per_year`; the date of
  `T` is the year ⌊T / D⌋ and the day `T mod D + 1`. Every length is whole days, at
  least 1, and every end is exclusive: `end = start + days`, `lasts = end − start`.
- **Seasons.** A war's hemisphere is its target's. Midsummer is the day
  `m = round(MIDSUMMER × D)` in the north and `m + ⌊D / 2⌋` in the south. The season of
  year `y` opens on the day `midsummer − round(SEASON_OPENS × D)` of `y` and closes at the
  start of the day `midsummer + round(SEASON_CLOSES × D)` (a day past `D` falls in the
  next year). With 360 days the north's season runs from day 79 to day 276 and the
  south's from day 259 to day 96 of the next year. "The first opening after T" is the
  first opening at or after `T`. A campaign sets out on an opening plus
  `⌊u × SET_OUT × D⌋` days (u: "refine.set_out", keyed by the campaign).
- **The first campaign** sets out on the opening of the season of `placed` plus its
  days, or at `after` if that is later. If that day lies outside a season, it sets out on
  the first opening after it plus its days, or at that day itself when that opening is
  at or after the latest end (below).
- **Marching.** A stretch between two stops takes `⌈sum of its step days⌉`; a land step
  takes its great-circle km over `ARMY_KM_DAY`, a sea step over `FLEET_KM_DAY`. The
  arrival at a node is the stretch's start plus `⌈step days so far⌉`. When the arrival at
  the next node would fall at or after the campaign's close (the close of the season
  holding its start, or of the next season for a campaign that starts between seasons),
  the campaign ends at the close and the next sets out from the node reached, on the
  first opening after the close plus its days.
- **Acts** start on arrival, or at the end of the act before at the same node.
  - A battle lasts 1 day, or with the chance `BATTLE_LONG` 2 or 3 (u: "refine.battle").
  - A siege of a stronghold or the target lasts
    `⌈clip(SIEGE_DAYS × exp(SIEGE_SPREAD × z), SIEGE_MIN, SIEGE_MAX)⌉` days, a raid's siege
    the same with `RAID_SIEGE_DAYS` and `RAID_SIEGE_SPREAD` (z: "refine.siege"). A siege
    runs through winter.
  - The sack of a stormed target starts at the siege's end and lasts `SACK_DAYS`.
- **After an act.** After a setback the campaign ends at the battle's end, and the next
  sets out from its place on the first opening after that end plus its days. After an
  act that ends after its campaign's season has closed, the campaign ends at the act's
  end (a siege that spans two seasons belongs to the campaign it began in); the next
  campaign starts at that end if it lies inside a season, else on the first opening after
  it plus its days. A campaign is opened only when an act follows.
- **The war's end** is the end of its last act, or of the sack of its target. A war with
  no act ends on its arrival at the target. A raid has no campaigns and is not stopped by
  a closing day; it ends at the end of its siege or of its last prize's sack, whichever
  is later (a prize is sacked on arrival for `SACK_DAYS`), and with neither, the day
  after it reaches `land` or the end of its way.
- **The latest end** of a war is the first day after its century less
  `ROOM_DAYS − depth` days. A chain of wars deeper than `ROOM_DAYS − 1` in one century
  stops the build with an error naming it.
- **Shortening,** when the end is later than the latest end, in this order: turn the
  last generated setback into the attacker's win and time again, until none is left;
  multiply every siege's days by 0.8 (rounded up, at least 1) and time again, until it
  fits or the factor falls below 0.05; set every march to 0 days and every act to 1 day;
  move the setting out earlier a day at a time, not before `after` and the century's
  first day; then stop the build with an error naming the war. The prototype needed the
  first two for 4 of 1,258 wars.
- **Wars caused in a century's last year** set out with less than a year left and are
  shortened; no rule is wrong. The reference scenario founds its faiths at multiples of
  100, so a faith founded in 1600 converts courts that year and its wars of faith must
  end in it: in the century to 1600 of LW-E1's gate run all 10 shortened wars of 95 were
  such wars, against 2 of 85 in build A, because the run set that faith's zeal to 4 and
  more courts were subjected (LW-R4).
- **Draws** use `chance.uniform` and `chance.normal` with the key of the child identity
  of the candidate or act (below), the year `S`, and the stage seed of the rule that
  writes the war. Salts: "refine.fight" (candidates 1 to 4), "refine.field" (6),
  "refine.hold" (a setback), "refine.battle", "refine.siege", "refine.set_out" (keyed by
  the campaign's identity), "refine.day" (keyed by the sack row's identity). Adding an
  authored act moves no draw of another act.

### Child identities

`ids.child_key(kind, parent, cell, counter)`: the SHA-256 of
`b"map-maker.history-child@1\x00"` followed by `f"{kind}\x00{parent}\x00{cell}\x00{counter}"`
in ASCII, its first 60 bits written as 12 characters of base32, as `generated_key`
does. `kind` is the event kind of the child (`campaign`, `battle`, `siege`); the
identity's kind is `event`. `parent` is the war's identity in full (`event-…`).
`cell` is the level-12 cell of the child's place: where a campaign sets out, the node
of a battle at a landing, the border or the field, the middle of the strongest link of
a pass or a crossing, the town or stronghold of a siege. `counter` is 0 and rises by one
for each earlier child of the same kind and parent in the same cell, in the order of the
plan (the way, then time): the battle fought again after a setback is 1. Authored acts
keep their own identities and are not counted. The key holds no date.

### Authored battles and sieges

An authored `battle` or `siege` with a date is known before the build; LW-E1 resolves
its sides and its place. The rule that writes a war places the span around it:

1. A war holds it when the war is of its century, its attacker and defender are its two
   sides in either order (matched by entity; the row takes the war's roles), and its way
   passes within `AUTHORED_KM` of its place; of several, the one with the nearest way,
   then the lower identity.
2. It is an act fixed at its date, at the way's node nearest its place; a generated
   battle within `MERGE_KM` of it on the way is left out. Date, place, length and
   outcome are the owner's; `how` is `won` for a battle and `taken` or `held` for a
   siege when only the winner is given.
3. The first campaign sets out on the latest opening (plus its days) from which the
   army, timed as above, reaches the act by its date. An army that comes early waits
   there; when a closing day falls while it waits, the campaign ends at the close and
   the next starts from that place on the next opening plus its days, or on the act's
   date if that comes first. The war's start is that setting out, which may lie in
   another year than `placed`, but not before `after`.
4. If its winner is the war's, it is one of the war's acts. If not, it is a setback that
   the shortening may not remove: the war's winner fights at the same place in the next
   campaign, and the rest follows.
5. It stands alone, and the war is planned without it, when no war holds it, when no
   opening in its century from `after` on lets the army arrive in time, or when the war
   cannot end by its latest end. The entry's fate then says which (LW-R5).

### Dating the war's rows

What the dating stage (LW-B9b) does with the plan of each war LW-B5 to LW-B7 wrote:

- **The war:** its start is the plan's start (precision `day`), `lasts` the plan's days.
- **Results** (the table above): at the war's end, precision `day`, naming the war in
  `caused_by`. A result that several wars decided (the takers of a partition, two wars
  on one town) takes the last of their ends. Facts of a result are `at` that date, an
  entity it creates is born then, and a house that ends with its kingdom ends then. The
  snapshot keeps the years the house rule drew.
- **Sacks:**
  - a town on the way that the rule plundered, reached before the war's last act starts,
    in a war with a battle or a siege: from the day after the army reaches it
    (`plan.arrival(node) + 1`), for `SACK_DAYS` or until the war's end if that is sooner;
  - the stormed target, and a stronghold's town taken by a raid: at the siege's end, for
    `SACK_DAYS`; a raid's prize: on arrival, for `SACK_DAYS`;
  - any other sack the rule wrote for the war (plunder off the way, a town reached after
    the last act started, every sack of a war without a battle or siege): on a day drawn
    in `[start, end − 1]` (u: "refine.day"), for `SACK_DAYS` or until the end.
- **Other rows** that a war or its results cause are placed by `placement.place` given
  the end dates of their causes.

**Causes precede effects.** The dating stage spans wars in causal order. A war's placed year
is no earlier than the year its causes end, its first campaign sets out no earlier than
`after`, and its latest end leaves a day for each war that may follow it in the chain:
every war starts no earlier than the end of its causes and ends in its century.

**With a campaign (LW-G3).** Imposed rows are never touched. The plan of a war is made
as usual; the first act it adds after the present starts at the later of the day after
the present and its timed date, and the acts after it are timed from there.

### Settings

In the group `refine` of `domain/settings.py`. `FORT_WAY_KM` and `PASS_H` are the
raids' (LW-B5).

| Setting | Default | Where it comes from |
|---|---:|---|
| `ARMY_KM_DAY` | 20 | Engels (1978): Alexander's army averaged 19.5 km a day over long marches, rest days included |
| `FLEET_KM_DAY` | 80 | declared: sailing fleets with landings and stops |
| `MIDSUMMER` | 0.47 | Earth's northern midsummer, day 172 of 365 |
| `SEASON_OPENS`, `SEASON_CLOSES` | 0.25, 0.30 | declared: armies took the field in spring and went into winter quarters in autumn (late March to early October in the north) |
| `SET_OUT` | 0.08 | declared: setting out within a month of the opening |
| `CROSSING_Q` | 300 m³/s | declared: a river an army cannot simply wade; it adds about 1.6 hours to a crossing in the travel rule |
| `P_BARRIER`, `P_BORDER`, `P_FIELD` | 0.5, 0.4, 0.6 | chosen so that wars with two or more battles and sieges have Earth's medians (LW-F1's gate) |
| `MAX_SIEGES` | 2 | as above |
| `P_HOLD_BARRIER`, `P_HOLD_FIELD`, `MAX_SETBACKS` | 0.4, 0.3, 2 | declared: the side that chose to fight usually won; ground helps the defender |
| `SIEGE_DAYS`, `SIEGE_SPREAD` | 47, 1.5 | Wikidata: 1,162 sieges of 800 to 1650 with a start and an end to the day: quartiles 16, 47 and 127 days, one in ten under 5 and one in ten over 306 |
| `RAID_SIEGE_DAYS`, `RAID_SIEGE_SPREAD` | 7, 0.8 | declared: the short end of the same table (a quarter last 16 days or less) |
| `SIEGE_MIN`, `SIEGE_MAX` | 3, 730 | declared |
| `BATTLE_LONG` | 0.1 | Wikidata: 3,166 of 3,531 battles of 800 to 1650 with a date have a single day |
| `SACK_DAYS` | 3 | declared: the traditional three days of a sack |
| `FIELD_KM` | 10 | declared: a battle on open ground before the walls |
| `AUTHORED_KM`, `MERGE_KM` | 300, 50 | declared |
| `ROOM_DAYS` | 10 | declared: room in a century's last days for wars caused by wars |

Earth's figures were read with the prototype's `earth_wars.py` from a Wikidata query
of items that are a battle (Q178561) or a siege (Q188055), with their dates and the war
they are part of.

### Build

- `history/domain/ids.py`: `child_key(kind, parent, cell, counter)` and `child(...)`.
- `history/pipeline/spans.py`: `War`, `Act`, `Campaign`, `Plan` (start, end, acts,
  campaigns, `arrival(node)`); `plan(war, ground, settings, seed) -> Plan`;
  `sack_dates(plan, sack, kind, seed)`; `latest_end(S, depth, settings)`.
- The settings above in `domain/settings.py` and their salts in the registry.
- `tests/test_history_spans.py`.

### Gate

Synthetic fixtures with their days worked out by hand in the test:

- a two-node way: a land step of 40 km, the field battle at the target's node, the
  target's siege and sack; the war's end is the sack's end;
- a landing: a sea step of 160 km into `land`, a battle at the landfall node;
- a setback: the next campaign sets out from the battle's place on the next opening
  and fights it again, with counter 1;
- a siege that spans two seasons: one campaign that ends with it, the next starting at
  its end when that lies in a season and on the next opening when not;
- a war placed in its century's last year: shortened in the stated order, ending by its
  latest end;
- a yielding: no act, the war ends on arrival;
- a raid that held, with a prize before its stronghold: the prize sacked on arrival,
  the raid ending with the siege; a raid turned back with no stronghold and no prize,
  ending the day after it reaches `land`;
- a partition's two takers: the loser's `kingdom_ended` at the later of their ends;
- a war caused by a war: it sets out no earlier than its cause's end, and a chain of
  `ROOM_DAYS` wars stops with an error;
- an authored battle on the way, one before `placed`, one won against the war's winner,
  and one that leaves the century: placed, moved, a setback, alone;
- a continued build: the first act after the present starts the day after it.

On every fixture and on 1,000 random wars on a small synthetic graph: every act lies in
the span, the span in its century and after `after`; the last battle or siege is won by
the winner; campaigns do not overlap and each holds its acts; the same war gives the same
plan twice and whatever other wars are planned; an authored act changes no other act's
draw.

### Leave out

Simulating at a finer step; armies' sizes and losses; battles at sea; field battles of
raids; children rows (LW-F1).

## LW-F1: Refinement

- **After:** LW-F0, LW-B9, LW-D1 (`reigns.ruler_at`, `attach_rulers`), LW-E1.
- **Read:** LW-F0 above; [data model](../data-model.md) (the record, kinds);
  "In the record" of [LW-D1](d-persons.md#in-the-record);
  [scenario: events](../scenario.md#events); the prototype of LW-F0.

The rules have dated every war, its results and its sacks from its LW-F0 plan. A stage
`refine` at the end of each century step, before `attach_rulers`, writes the child
events inside each war's span, its battlefield sites and the authored battles and
sieges. It re-dates nothing, reads the plans the rules made in the step and the
century's rows, and writes no state. It runs at build time because the plans and ways
exist only in the step; the rows are few (184 a century on the reference history, 338
after the year 2000).

### The rows

- **`campaign`,** one per campaign of the plan: start and `lasts` from the plan;
  `where`: `at` the attacker's capital for the first, else the place it sets out from;
  `who`: the attacker (`attacker`), the defender (`defender`), the target (`target`);
  `part_of` the war. A war without an act and a raid have none.
- **`battle`,** one per battle of the plan: `where` its place with `at` its battlefield
  site; `who`: the attacker, the defender and, when the defender is a kingdom with a
  house that day, its ruler (`defender_ruler`, from `reigns.ruler_at`); `part_of` its
  campaign (a raid's: the raid); `outcome` `{"winner": "attacker" | "defender", "how":
  "won"}`. `attach_rulers` then adds the attacker's ruler as `ruler`: the rulers command.
- **`siege`,** one per siege of the plan: `where` `at` the stronghold or town; `who`:
  the attacker, the defender, the place (`target`) and the defender's ruler as for a
  battle; `outcome` with `how` `stormed`, `surrendered`, `taken` or `held`.
- **Storm:** a `siege` of one day, `how` `stormed`, for each sack row the war's rule
  dated as a town on the way: it starts the day before the sack, at that town, and
  belongs to the campaign holding that day. The army is not held up by it.
- Identities: LW-F0's `child_key`. A child has no `effects` and no `caused_by`
  (`part_of` links it); levers stay with the war and its results. Importance and
  secrecy are written as 0; LW-G1's tables give them.
- **Battlefield site:** an entity `site` with `sub_kind` `battlefield`, born at the
  first battle of the war at its place, identity `ids.generated("site", year, cell,
  counter)` (the counter in the order of the battles' identities when two sites begin
  in one cell in one year), `attrs`: `ground` (`landing`, `pass`, `crossing`, `border`,
  `field`, `authored`) and `battle` (that first battle). A war that fights twice at one
  place uses one site.
- **Authored battle or siege:** the stage writes its row: the scenario's event with
  `origin` `authored`, its sides in the war's roles, `part_of` the campaign that holds
  it, or null when it stands alone; a battle gets a battlefield site like a generated
  one. Its levers are LW-E1's.

```json
{"id": "event-4q2m8c0vh7tz", "kind": "battle",
 "start": {"year": 1954, "day": 85, "precision": "day"}, "lasts": {"days": 1},
 "where": {"lon": 80.8, "lat": 11.025, "cell": "12/…", "at": "site-k3v9m1x0r6cw"},
 "who": [{"id": "kingdom-…", "role": "attacker"}, {"id": "kingdom-…", "role": "defender"},
         {"id": "person-…", "role": "defender_ruler"}, {"id": "person-…", "role": "ruler"}],
 "caused_by": [], "part_of": "event-…", "effects": [],
 "outcome": {"winner": "attacker", "how": "won"},
 "origin": "generated", "importance": 0, "secrecy": 0}
```

### On demand

- `reign` rows: `refine.reigns_of(kingdom, start, end)` makes one per reign of LW-D1's
  `reigns.of_house` that meets the period: key `child_key("reign", ruler, cell, 0)` with
  the ruler's identity as parent and the cell of the capital; start and end at precision
  `day`; `where` `at` the town whose `capital_of` fact holds the kingdom at the reign's
  start; `who`: the ruler (`ruler`), the kingdom (`kingdom`), the house (`house`);
  `origin` `derived`. A freeze stores one as any row.
- `refine.army_at(war, date)`: the army's place on a date, from the war's children: an
  act's place while it lasts; between two acts along the great circle by time; the last
  place between campaigns; none before the start or after the end.
- `map-maker history refine BUILD --where LON,LAT,KM --from DATE --until DATE
  [--campaign DIR] [--output FILE]` writes JSON Lines, sorted by start: every event
  whose place, or for a war any child's place, lies in the circle and whose span meets
  the period, with its children; and the `reign` rows of every kingdom that held land in
  the circle in the period. With `--campaign` stored rows win (LW-G3). DATE is `YEAR` or
  `YEAR/DAY`. Nothing is written into the build.

### Settings

`REFINE` (true) in the group `refine`; false leaves out the stage.

### Build

- `history/domain/record.py`: `Outcome(winner, how)` and the optional `Event.outcome`;
  `schemas/history/record-v1.schema.json` with it.
- `history/pipeline/refine.py`: `child_rows(war, plan, sacks)`, `storms(...)`,
  `battlefields(rows)`, `authored_rows(...)`, `refine_century(rows, wars, plans, before,
  after, scenario) -> rows` (the stage); `reigns_of(...)`, `army_at(...)`.
- `pipeline/step.py`: the stage before `attach_rulers`, left out when `REFINE` is false.
- `history/application/refine.py` and the command `map-maker history refine`.
- `tests/test_history_refine.py`.

### Gate

- **Synthetic,** on LW-F0's fixtures: one campaign row per campaign and one battle or
  siege row per act, at the plan's days; one storm per sack of a town on the way, the
  day before it; one site per place per war; the identities of `child_key`; an authored
  battle with `part_of` its campaign, or null when it stands alone.
- **The reference world, as a recorded run** (both worlds, with the counts in the
  commit message):
  - built with `REFINE` true and false, every snapshot file and every row other than
    children, sites and authored battles and sieges is identical; the number of `sack`
    rows is the same;
  - every child lies in its war's span and every generated battle and siege within
    `FORT_WAY_KM` of its way; the last battle or siege of every war is won by its winner;
    a yielding has no child; a raid that ended at a stronghold that held ends with that
    siege; every row starts no earlier than each of its causes, and no earlier than the
    end of a cause that is a war;
  - two builds, and a build continued from 1500, give identical files; `refine` gives
    the same bytes twice and the same rows for a war whatever circle and period selected
    it.
- **Figures** against the prototype (first world, 200 to 3000):

  | Figure | Earth | Prototype | Band |
  |---|---:|---:|---:|
  | Wars with 2+ battles and sieges: battles (mean; median; 9 in 10 at most) | 2.16; 2; 4 | 1.76; 2; 3 | 1.5 to 2.3; 2 |
  | The same: sieges, storms included | 1.24; 1; 3 | 1.00; 1; 2 | 0.8 to 1.4; 1 |
  | Sieges of strongholds and targets, days (quartiles) | 16, 47, 127 | 16, 50, 165 | within a third of 16, 47, 129 |
  | Wars that fight, in one season; two; three, % | | 88.9; 9.9; 1.2 | 80 to 93 for one |
  | Wars shortened to end in their century, % | | 0.3 | under 1 |
  | Raids with a siege, %; raid days (quartiles) | | 68.5; 17, 24, 32 | |
  | Rows a century: campaigns, battles, sieges, sites | | 38.3, 45.1, 58.9, 41.8 | |

  Earth's column is the Wikidata table of wars of one to three years with two or more
  battles and sieges (165 wars, 800 to 1650); the generated wars are selected the same
  way. 16, 47 and 129 are the quartiles of the siege setting. The prototype rebuilt
  march ways from the towns, so the port's counts may differ; its per-war figures must
  fall in the band.

### Leave out

A map of a battle (LW-I10); names of battles beyond C1's patterns; anything that
changes a date.

## LW-F2: The present

- **Status:** folded into [LW-G0](g-knowledge-and-play.md#lw-g0-campaign-date-and-forecast):
  what this section asks is settled in that package's design pass and built with
  it. Nothing is built from here.
- **Read:** [ADR-0173](../../../adr/0173-a-campaign-keeps-the-date-and-a-forecast.md);
  [LW-G0](g-knowledge-and-play.md#lw-g0-campaign-date-and-forecast).
- **Settle:** the page "the world now" that `campaign now DIR` writes for the game
  master, and what each part reads:
  - here: the party's place, who holds it, its faith, the conditions of the place
    for the season (LW-I12) and the festivals of the next thirty days (LW-C6);
  - under way: the events that span the present, nearest first, with how far along
    they are (a war by its acts once LW-F1 is built);
  - the state of every kingdom, town and office at the present, as pages;
  - the forecast (ADR-0173), nearest in time and place first, marked as secret to
    players, with the cards offered at the party's place (LW-G6);
  - the player export's political map at the present: today it is that of the last
    snapshot before it;
  - which parts are left out while their package is not built.
- **Gate of the build:** an event that spans the present is listed as under way; a
  shifted event is listed at its new date and a cancelled one not at all; nothing after
  the present appears in the player export.
- **Leave out:** new events invented for the present (cards are LW-G6, hooks LW-G4).

## LW-F3: Continue from a century

- **After:** LW-B9.
- **Read:** [data model, the build on disk](../data-model.md#the-build-on-disk).
- **Build:** `map-maker history continue BUILD --scenario FILE [--from YEAR]
  --output DIR`: compares the build's resolved scenario with the new one, finds the
  earliest year an entry changes, starts from the snapshot before it, and names the
  parent in the manifest. `--from` may only move the start earlier. It prints the
  summary of fates as `history build` does (LW-R5); the fates of the centuries taken
  from the parent are found by the entries' identities.
- **Gate:** an unchanged scenario gives a build with identical hashes; an event
  added in 1840 leaves every file up to 1800 identical; the report of the reference
  world says how many people keep their kingdom a century and five centuries after
  an edit, near it and far from it.
- **Leave out:** merging two edited builds.
