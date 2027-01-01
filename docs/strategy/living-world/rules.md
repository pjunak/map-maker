# Living world: the rules

The rules of a century, where each comes from, the contracts of the rules built on them
(a war's plan, residents, knowledge, the day of a campaign), the prototype's reference
histories and the traps. The reports hold the reasoning and the Earth data; this page is
the index. [Plan](README.md) · [data model](data-model.md) · [board](work/README.md)

## One century, in order

`century()` in `src/map_maker/history/pipeline/step.py` runs the stages in the order of
the prototype's `run()`; its docstring says how they hand over. Each stage ends at a
boundary where the prototype can dump its arrays
([harness](../../../benchmarks/history_reference/README.md)).

| # | Stage | Does | Module in `pipeline/` | Prototype |
|---|---|---|---|---|
| 1 | People | people of the century and of the one before, read from the decade steps | `capacity`, `troubles`, `people` | `t0_people.py`, `troubles.py`, `settle.py` |
| 2 | Town sites | this century's market sites, with founding years, deserted sites and ruins carried over | `markets`, `towns` | `settle.py`, `t2_towns.py` |
| 3 | Division | land where river towns stood thick last century | `division` | `t2_towns.py` (`PRONE_BY`) |
| 4 | Kingdoms | the potential, seats, land, merged unions, falls into chaos, identity by land; plain relations once | `potential`, `kingdoms`, `unions`, `falls`, `lineage`, `relations` | `fall.py`, `p1_realms.py`, `realm.py`, `unions.py`, `chronicle.py` |
| 5 | Faith at court | new faiths, the creed of every court | `faith` | `faith.py` (`found`, `courts`) |
| 6 | Houses | the capital carried over; houses that fall and begin | `houses` | `t2_towns.py` |
| 7 | Relations | final clients, rivals, allies and leagues, with bonds, faith and strength; clients that rise | `relations`, `risings` | `polity.py`, `t2_towns.py` |
| 8 | House seat | a new house may move the court; courts subjected by arms | `houses` | `t2_towns.py` |
| 9 | Wars | conquests, kingdoms that yield, sacks, wars of faith and of unification, marches | `marches` | `t2_towns.py` |
| 10 | Raids | ways, strongholds kept and sited, prizes | `raids`, `strongholds` | `t2_towns.py` (`march_raids`), `defence.py` |
| 11 | Plunder | which towns are plundered and why, with unrest; the first dating, then each harm held against the wards of its day | `plunder`, `dating`, `harm` | `t2_towns.py` |
| 12 | Towns and courts | the order of towns, sizes, fortune, scars, capitals, the conqueror who moves in, roads | `towns`, `courts` | `polity.py` (`orders`, `capitals`), `t2_towns.py` |
| 13 | Unions after | unions break, clients absorbed, provinces rise | `unions`, `risings` | `unions.py` (`after`) |
| 14 | Faith in the land | belief spreads, high seats | `faith` | `faith.py` (`spread`, `high_seats`) |
| 15 | Close | the snapshot, the facts of state, the last dating, the fates of the entries | `step`, `state_facts`, `dating`, `fates` | `t2_towns.py` |

- **Each value of a century is set once.** A second write of a member stops the build, and
  a read before the write fails. `WRITERS` in `tests/test_history_step_order.py` says
  which block writes what; a new stage adds its line there.
- **Causes come first.** A row's date is no earlier than the end of its causes
  ([dates](data-model.md#dates)); the causes between the rows of different stages are
  added in one place, `causes` in `step.py`.

## Rule groups

| Group | Rule, in a line | Report |
|---|---|---|
| People | Logistic growth from homelands; land carries what its climate allows | [planet mesh](../../research/living-world/2026-11-10-civilization-on-the-planet-mesh.md), [open decisions](../../research/living-world/2026-11-10-living-world-open-decisions.md) |
| Troubles | A seeded schedule of pestilences, droughts and cold spells; people regrow at 2 % a year | [troubles and falls](../../research/living-world/2026-11-11-troubles-and-falls.md), [towns that recover](../../research/living-world/2026-11-11-towns-that-recover.md) |
| Kingdoms | Settled anew each century from that century's people; seats a reach apart on the best sites | [realms first](../../research/living-world/2026-11-10-realms-first.md) |
| Identity | A kingdom is followed by its land, not its seat | [wars and unions](../../research/living-world/2026-11-11-wars-and-unions.md) |
| Division | Capitals stand closer where river towns stand thick; such land stays divided | [small states and pacts](../../research/living-world/2026-11-13-small-states-and-pacts.md), [self-rule](../../research/living-world/2026-11-18-self-rule-by-river-towns.md) |
| Relations | Overlords with clients, rivals, allies; leagues of small neighbours that keep peace within | [realms first](../../research/living-world/2026-11-10-realms-first.md), [raids in a divided world](../../research/living-world/2026-11-13-raids-in-a-divided-world.md) |
| Towns | Markets in a trade hierarchy; a fortune of their own; deserted sites resettled first | [gazetteer](../../research/living-world/2026-11-10-settlement-gazetteer.md), [towns that recover](../../research/living-world/2026-11-11-towns-that-recover.md) |
| Courts | A court adds people slowly and leaves faster; a capital stays while in its kingdom | [former capitals](../../research/living-world/2026-11-11-former-capitals.md), [steadier courts](../../research/living-world/2026-11-11-steadier-courts.md) |
| Houses | A house lasts 170 years at the median; the next may move the court; an overlord keeps clients while his house stands | [ruling houses](../../research/living-world/2026-11-11-ruling-houses.md), [house falls](../../research/living-world/2026-11-11-house-falls.md) |
| Wars | An army marches capital to capital and plunders; a conqueror moves in; a kingdom yields to twice its people | [costly wars](../../research/living-world/2026-11-11-costly-wars.md), [a conqueror moves in](../../research/living-world/2026-11-13-a-conqueror-moves-in.md), [kingdoms that yield](../../research/living-world/2026-11-18-kingdoms-that-yield.md) |
| Raids | A raid follows a way, needs strength, takes one prize, seldom the capital | [raids and strongholds](../../research/living-world/2026-11-11-raids-and-strongholds.md), [capitals and plunder](../../research/living-world/2026-11-13-capitals-and-plunder.md) |
| Strongholds | Behind a barrier that is a pass, else the first town; kept until unused three centuries | [sited strongholds](../../research/living-world/2026-11-12-sited-strongholds.md), [divides that are passes](../../research/living-world/2026-11-12-divides-that-are-passes.md) |
| Faith | Faiths found, split, convert courts and land; rule across a frontier costs hours; wars of faith | [faith and division](../../research/living-world/2026-11-13-faith-and-division.md), [frontiers of faith](../../research/living-world/2026-11-13-frontiers-of-faith-and-authored-situations.md) |
| Unions | A unification merges kingdoms and breaks at the fall of its house; long-held clients within reach are absorbed | [kingdoms that merge](../../research/living-world/2026-11-13-kingdoms-that-merge.md), [annexation with a reach](../../research/living-world/2026-11-14-annexation-with-a-reach.md) |
| Risings | A far province may break away; a client may rise and strength decides | [provinces](../../research/living-world/2026-11-18-provinces-that-break-away.md), [clients](../../research/living-world/2026-11-18-clients-that-rise.md) |
| Sites on the ground | To the water and the height above it; at the shore with a port; in the valley below a pass | [local ground](../../research/living-world/2026-11-12-strongholds-on-local-ground.md), [shore](../../research/living-world/2026-11-12-strongholds-at-the-shore.md), [pass](../../research/living-world/2026-11-12-strongholds-below-the-pass.md) |

## Settings

`src/map_maker/history/domain/settings.py` holds every setting with its meaning, bounds and
default. The defaults are the prototype's own, with the recommended values below in their
place.

Where the recommended values (`reference-settings.env`), now the product's defaults, differ
from the prototype's:

| Group | Values |
|---|---|
| Strongholds, raids, plunder | `PASS_H=70` `PRIZE_CAPITAL=0.01` `MOVE_IN=0.5` `MOVE_SACK=1` `RAID_MATCH=1` `PART_FORCE=1` `RAID_PEOPLE=2100000` `RAID_NEUTRAL=0.9` `RAID_HOST=3000000` `RAID_DEEP=1` `UNREST=0.2` `UNREST_LORD=0` |
| Seats and leagues | `SEAT_U0=16` `SEAT_DENSE=2` `PACT=1` `PACT_ALL=1` `PACT_PEOPLE=1500000` |
| Faith | `FAITH=1` |
| Unions and risings | `ANNEX=2` `ANNEX_KM=500` `ANNEX_FREE=0` `RISE=0.3` `REVOLT=0.3` `REVOLT_FAITH=0.2` `REVOLT_CAPITAL=0` |
| Yielding | `YIELD=2` `YIELD_FAITH=1` `YIELD_FREE=1` |
| Division | `WATER_KEEP=1` `WATER_PEOPLE=80000` (the prototype needs `PRONE_BY=water` too) |

The prototype's constants are settings too. `FAITH_SELF_RULE` and `SEAT_PRONE` are not
ported: division comes from river towns.

## The plan of a war

`pipeline/spans.py` gives every war a plan: its battles and sieges, their days, its
campaigns by season, and so the day it starts and the day it ends. The dating stage
dates the war, its results and its sacks from the plan; the plans stay in `Work.plans`,
from which [LW-F1](work/f-time.md#lw-f1-refinement) will write child events. The settings
are the group `refine` of `domain/settings.py`.

| Parent row | Target | Winner | Results, dated at the war's end |
|---|---|---|---|
| `conquest`, kingdom taken | its capital | attacker | the loser's `kingdom_ended`; the taker's `court_moved` into a town it took |
| `conquest`, land taken | the last town on the way that went to the taker | attacker | |
| `conquest`, a partition's share by force, one per taker | the capital for the taker whose share holds it, else as land taken | attacker | the loser's `partitioned` and `kingdom_ended`, at the later end |
| `war_of_faith` | the court's capital | attacker | `became_client` |
| `union`, a war of unification | the capital | attacker | the loser's `kingdom_ended` |
| `province_rose` | the province's seat | attacker when put down, defender when it breaks away | the new kingdom's `kingdom_began` |
| `client_rose` | the client's court | attacker when put down, defender when it breaks free | `left_overlord` |
| `yielded` | the capital | attacker, without a fight | `kingdom_ended` or `became_client` |
| `raid`, `raid_turned_back` | its stronghold, then its prizes | as the raid ended | |

- **Where it is fought,** in the order of the way: a landing, a pass or a river crossing
  (a battle with the chance `P_BARRIER` each); the border when none of these was drawn
  (`P_BORDER`); the first `MAX_SIEGES` strongholds near the way when the attacker wins (a
  siege each); the field at least `FIELD_KM` before the target (`P_FIELD`, always when the
  defender wins); the siege of the target when it is taken or its court subjected. A raid
  has one siege and no battle; a yielding has neither.
- **Who wins.** The last battle or siege goes to the war's winner. In a war the attacker
  wins, an earlier battle may be a setback (at most `MAX_SETBACKS`): the campaign ends and
  the next one fights the same battle again.
- **Seasons.** Armies set out in spring and stop at the close of autumn in the
  hemisphere of the target; a siege runs through the winter. All lengths are whole days of
  at least 1, and every end is exclusive.
- **A war ends in its century.** When it does not fit it is shortened in this order:
  setbacks turned into wins, sieges cut by a fifth again and again, every march 0 days and
  every act 1 day, an earlier setting out; then the build stops and names the war. A
  faith founded in a century's last year makes its courts convert and its wars end in that
  year, so those are shortened: a consequence of the entry, not a defect.
- **Draws** are keyed by the child identity of an act
  ([identities](data-model.md#identities)), so an act added by hand moves no other.
- **Battles and sieges set by hand** are planned for (`Authored`, `AUTHORED_KM`,
  `MERGE_KM`) and not reachable yet: a build refuses the kinds until LW-F1. The war of the
  century whose way passes within 300 km of the place and whose sides match holds the act
  at its date; an act won against the war's winner is a setback; with no such war it stands
  alone and its fate says so.
- **Where the numbers come from.** Siege days: 1,162 sieges of 800 to 1650 in Wikidata
  (quartiles 16, 47 and 127 days). Battles of one day: 3,166 of 3,531. Army pace: Engels
  (1978), 19.5 km a day. The rest is declared.

## Residents

By formula and never stored
([ADR-0164](../../adr/0164-persons-are-functions-of-place-and-time.md)); in
`pipeline/residents.py`, `lifetable.py` and `trades.py`, whose docstrings give the
formulas.

- **Size by year.** Between two snapshots a town's size runs along the geometric path that
  meets both, less the share each event took in its year (half the share of a
  `town_damage`, the whole share of `people`). Before its founding and after its end it is
  0.
- **A person** is a town, a year of birth and a rank. As many are born each year as keep
  the size. Their places in the year's order never change while they stay, so a shorter
  list is part of a longer one and nobody removed comes back. An event removes people all
  over the order (`died` or `fled`), a shrinking town those at the end (`left`).
- **Line, family, trade.** At birth a person belongs to a line (a trade, the nobility,
  the common line) and to one family of it; as an adult it keeps the line's trade with the
  chance `TRADE_KEEP`. Trades per thousand people by size of town are the scenario's
  `trades`; the city column is the Paris tax roll of 1292, the rest is declared.
- **Whole years.** Residents go by years, not days: somebody may be named whose death
  falls earlier in the same year, and a town has nobody in the year it is given up.
- **Not modelled:** moves between towns; kinship beyond the family name.

## Knowledge

What an observer knows of a row, in `domain/knowledge.py` (numbers and tables) and
`pipeline/knowledge.py`
([ADR-0166](../../adr/0166-knowledge-is-derived-and-the-player-version-is-a-separate-export.md)).
An observer is one or more home towns, a date, a people, a faith, a kingdom, orders and a
source. The numbers are defaults of the scenario's `knowledge` key.

```text
score = 12·I − log2(1 + h / 10) − log2(1 + a / 25) + bonds + source − 12·S
```

Under 0.5 a row is `unknown`, to 2 a `rumour`, to 6 `known`, from 6 `detailed`. One point
carries a row twice as many hours away or keeps it twice as many years.

- **I, importance.** From people W: `I(W) = clamp((log10 W − 2) / 6, 0, 1)`; 1,000 people
  give 0.17, 100,000 give 0.5, ten million 0.83. An entity takes its people (a house those
  of its kingdoms, a faith its believers); an event the people of what it touched, with a
  constant by kind (`FIXED_IMPORTANCE`, `EVENT_RULES`, `SECRECY`). `custom` is 0.5. A
  trouble whose effect names a place without an extent gets 0. An entity counts twice, as it
  is and as it was at its greatest, and the higher level wins.
- **h, hours** over the roads and sea lanes of the snapshot at or before the date, then
  5 km/h from one of the 8 nearest towns; 2 km/h in a straight line to a landmass no road
  joins, where a row is a rumour at most.
- **a, years** since an event ended, a fact ended or a thing was gone; 0 while it lasts.
- **bonds:** shared kingdom, people or faith 1 each, a shared order 2; 2 in all at most,
  worked out for each home.
- **source:** 0 for `common`, the only source built; the others are
  [LW-G2](work/g-knowledge-and-play.md#lw-g2-rumours-and-sources).
- **S, secrecy:** from 0.5 a rumour at most, from 0.8 unknown, but for members of an order
  the row names. A cult has 0.8; an event with a divine or unexplained cause 0.5; an item
  0.5; a lair or tomb 0.3. The latest `knowledge` effect up to the date wins over all.
- **A fact** scores the lower of its subject and object, less its own secrecy.
- A row after the date is unknown. At one date a level never rises with distance or age
  alone.
- **Common knowledge of a home:** the town itself detailed; its people, kingdom, ruling
  house and capital at least known.

Worked cases at the source `common`, which the tests hold:

| Case | I | h | a | Bonds, secrecy | Score | Level |
|---|---|---|---|---|---|---|
| a client's rising of 6.08 million people in 1200, seen in 3000 | 0.797 | 783 | 1,800 | none | −2.9 | unknown |
| the kingdom it made, standing, 9.41 million people | 0.829 | 696 | 0 | none | 3.8 | known |
| the plunder of a town of 372 people in the same kingdom | 0.145 | 24 | 12 | 2 | 1.4 | rumour |
| a cult seated nearby | 0.3 | 20 | 0 | S 0.8 | −7.6 | unknown |
| a secret pact of the home's kingdom | 0.75 | 0 | 5 | 2, S 0.5 | 4.7 | rumour (capped) |

## The day of a campaign

What a campaign adds to a build it never changes
([ADR-0173](../../adr/0173-a-campaign-keeps-the-date-and-a-forecast.md)).

- **The day of an event without one** (`pipeline/event_days.py`) depends on the build
  alone, never on the present, an edit or the clock; so one long step equals several
  short ones. What belongs together shares a day; else the day is drawn in its year, no
  later than a dated event that follows from it. Use the same function wherever a day is
  shown (LW-C6).
- **A fact without an event or a birth** holds after the last day of its century.
- **What moves with a shifted event:** its parts, what it causes inside its span, what
  begins with it on the same day, and the same for each of these. An event with a line of
  its own keeps that date. What no longer fits is listed, never settled.
- **Cancelling** takes out the event, what would have moved with it, and every row that
  names a thing that now never begins. A line at or before the present is never taken out.
- **Two changes one century made apart** can overlap in the record (a town the capital of
  one kingdom until 396 and of another from 390). The record keeps both; in the rows a
  campaign gives, the change that begins later wins from its date on. On one day an `end`
  comes before a `set`.
- **The map of the present** (`pipeline/present.py`) is the snapshot before the campaign's
  first day with the facts that hold today: land goes with the nearest town that stands.
  The next snapshot is never looked at, because it would show the wars to come. What no
  snapshot up to the present holds is as great as the middle one.
- **An account** of what the party learned is worked out from the world of its day and
  never changes: no later event, home or version of the tool alters a word. It tells
  nothing with a secrecy of 0.5 or more unless the entry names it.

## Chance

Every draw is a hash of an identity or place, the year, a named salt and the stage seed
(`domain/chance.py`). The registry there names every salt; no two rules share one. The
schedule of troubles is drawn century by century the same way and kept with the century.

## The reference

The rules were ported from a research prototype: scratch scripts, untracked, on the owner's
machine in `artifacts/research-notes/living-world/`. It is a specification by
example, about 20,800 lines steered by 139 settings read from the environment. Its
`README.md` says which scripts are live.

- **Reference history:** `reference.sh NAME WORLD` runs the prototype with the
  recommended settings (`reference-settings.env`, `reference-scenario.json`) on the
  world Aethelara (`artifacts/aethelara/planet-3200k-v32`, 3.2 million nodes) from
  year 100 to 3000. `WORLD` 1.0 is the first world; 1.03 is the second, with harvests
  3 % richer, used to tell a rule's effect from chance.
- **It is pinned to a source.** The prototype builds its mesh with the product's
  `pipeline/planet_mesh.py`, so a change of that file gives another history from the first
  century on. The source the reports used is kept beside it in `.report-src`; with that it
  reproduces the reported history in every array (`reference_check.py`).
- **So a rule is compared at one source.** The
  [harness](../../../benchmarks/history_reference/README.md) runs the prototype against the
  port's own commit, and the figures below come from three histories of the prototype at one
  source that differ only in their seeds.

## Traps

Found during the research; each cost a round.

- Kingdoms are settled from each century's people alone. Any memory of old seats
  trades stability under small changes for calm (97 % of people keep their kingdom
  under a 3 % change without memory, 77 % with elder seats).
- A fortune multiplies a town's own size. As a pull in the competition between towns
  it reshuffles the whole order every century.
- Relations never move a border; only faith and division do. Raids never change the
  political history; they change towns only.
- The capital is chosen before the plunder of the century is applied.
- A kingdom whose union broke up absorbs nobody that century.
- Members of a league are not rivals: without that, a quarter of all raids went from
  one member to another.
- Read land and shore from the regional coast test, not from the mesh: beside the
  sea the mesh's coast distance is half a link.
- A site read from a way that was routed in a window moves when the window moves.
  Place it from the ground alone, once, and store it.
- Relations are worked out twice in a century: plainly when kingdoms are settled
  (the creed of courts reads that crown), and finally with bonds, faith and strength.
- The court's town changes in four places in a century (carried over, moved by a new
  house, chosen anew, taken by a conqueror); raids and standing read the earlier value.
- In the prototype stages write into each other's results: towns are placed before kingdoms, new towns
  are dropped from the plunder and a conqueror's sack is added after it, belief changes
  at a founding and again when it spreads. In the product each value is set once, so keep
  the order of the [stages](#one-century-in-order).
- A column `belief` or `creed` holds 0 for the old ways and the number of the faith plus one
  otherwise. Read as the number itself it gives a plausible and wrong map.
- Compare with an Earth table by that table's own rule of inclusion (cities that
  reached 10,000; capitals of kingdoms of 1.5 million and more).
- A threshold fitted on a sample looks better on it than on new places.

## Figures to keep

Per century unless said otherwise. Earth's figures come from the city table of Bosker,
Buringh and van Zanden and from Seshat, as the reports cite them. The reference histories
r1, r2 and r3 are the prototype at the source of 2026-11-20 with the recommended settings,
the homelands computed afresh (the product's eight) and seeds of their own for the troubles,
towns, unions and faith (made with `run_refs.sh` in
`artifacts/research-notes/living-world-refs/`; the
[whole-history report](../../research/living-world/2026-11-20-the-whole-history.md#11-three-new-reference-histories)
says how). The error of a value is `s · √(1 + 1/3)`, where `s` is the larger of the three
histories' standard deviation and their root-mean-square bootstrap error over the last 1,000
years (for the means of the last three centuries, the standard deviation alone).

| Figure | Earth | r1 | r2 | r3 | Error |
|---|---:|---:|---:|---:|---:|
| Towns plundered, % | 4.8 | 4.8 | 5.0 | 5.1 | 0.26 |
| Cost of a plunder after 1, 2, 3 centuries | 0.79; 0.64; 0.56 | 0.83; 0.67; 0.55 | 0.79; 0.61; 0.53 | 0.81; 0.66; 0.58 | 0.025; 0.035; 0.030 |
| Plundered under a large state; under another, % | 5.2; 4.0 | 5.0; 4.3 | 5.2; 4.5 | 5.3; 4.7 | 0.32; 0.41 |
| Towns under a large state, % | 64.9 | 70.1 | 71.5 | 69.8 | 1.73 |
| No longer under a large state a century later, % | 11.3 | 12.7 | 12.4 | 12.4 | 1.53 |
| Capitals that lose the court, % | 17.0 | 20.1 | 20.2 | 21.5 | 1.24 |
| A kingdom of 10 million and more grew, % | 26.1 | 23.1 | 19.9 | 26.9 | 6.12 |
| It lost a half to four fifths, % | 6.5 | 10.8 | 10.6 | 11.3 | 3.24 |
| Unions that break up, % | 15.0 | 11.4 | 13.7 | 13.1 | 1.94 |
| Rule changes faith, % | 2.7 | 3.7 | 4.1 | 4.0 | 0.76 |
| Towns within 300 km of a frontier of faith, % | 12.5 | 9.9 | 8.9 | 7.1 | 1.64 |
| Kingdoms, mean of the last three centuries |  | 475 | 494 | 440 | 31.3 |
| Raids a century |  | 105.4 | 114.7 | 118.3 | 7.69 |
| Leagues; their share of people, %, mean of the last three centuries |  | 41.0; 19.0 | 42.7; 19.7 | 35.7; 17.1 | 4.22; 1.54 |
| Risings of provinces; that break away, a century |  | 7.4; 4.1 | 8.5; 3.9 | 7.4; 4.3 | 1.03; 0.72 |

The figures fail no history: with so few references a sound history lies beyond three
errors on some value between 29 and 52 % of the time. `figures.py` gives each value and its
distance from the references' mean in errors, for reading. A change of a rule is read in
the [figures report](../../../benchmarks/history_reference/README.md#the-figures-report):
the same seeds built at the source before and after it, the difference per figure in the
errors of a difference, and the sacks of one town and the dated rows beside them. A figure
read before the year 3000 is no stand-in: the world keeps changing to the end.

## Known gaps

None is to be fitted further unless it shows on the map (owner).

- Self-rule and division are one thing; on Earth a city's own government and the
  small states of a land were two.
- The river rule for division rests on Europe.
- Towns outside large states change hands too often; capitals are plundered less
  than on Earth; unrest has no cause in the record.
- Courts return to a town they left too often; too few houses end young; a town's
  fortune has no cause; some great towns rule nothing.
- Capitals of larger kingdoms stand farther apart than on Earth, and nothing keeps
  an empire small when the world's people are few.
- A stronghold's place on local ground takes minutes to work out, so only chosen
  places are sited (LW-I7); the town and the raids stay at the mesh's place.
- Nothing invades from outside the settled world.
- The prototype has one people; several are track H.
- **Decided, not built:** a kingdom rules no place beyond its limit. Today it takes one link of
  the mesh past it at any cost (7.2 % of ruled nodes in one map of 800k nodes), and the same
  overshoot is in the founding of faiths and the 60 hours of markets
  ([review](../../research/reviews/2026-12-21-outcome-of-the-development-review.md#how-far-a-kingdom-rules)).
- A seat can be chosen where nobody may rule: one kingdom without land in 4,264
  kingdom-centuries.
- A raid's outcome can depend on the order of the century's raids, through the strongholds
  built meanwhile (23 of 330 ways).
- What the rules read once a century stays on whole centuries: the settings of an
  override, strength in the relations of the snapshot, a town's size, court and trade. So a
  ward against a pestilence or a dearth can change borders dated before it in its century,
  because people are counted before the kingdoms.
- A harm known only to its year (unrest, a sack of a war without a march) counts on the
  first day of that year.
- No rule forms a coalition against an aggressor; the formula is
  [LW-H2](work/h-races.md#the-coalition-against-an-aggressor)'s.
