# Living world: the rules to port

What track B ports, where each rule comes from, and what the port is measured
against. The reports hold the reasoning and the Earth data; this page is the index.
[Plan](README.md) · [work packages](work/b-history-engine.md)

## The reference

The rules exist as a research prototype: scratch scripts, untracked, on the owner's
machine in `artifacts/research-notes/living-world/`. It is a specification by
example, about 20,800 lines steered by 139 settings read from the environment. Its
`README.md` says which scripts are live.

- **Reference history:** `reference.sh NAME WORLD` runs the prototype with the
  recommended settings (`reference-settings.env`, `reference-scenario.json`) on the
  world Aethelara (`artifacts/aethelara/planet-3200k-v32`, 3.2 million nodes) from
  year 100 to 3000. `WORLD` 1.0 is the first world; 1.03 is the second, with harvests
  3 % richer, used to tell a rule's effect from chance.
- **It is pinned to a product source.** The prototype builds its mesh with the
  product's `pipeline/planet_mesh.py`. With the source the reports used (kept beside
  the prototype in `.report-src`) the reference run reproduces the reported history
  `towns-sitefreeF-quick-100` in every array (checked 2026-11-18 with
  `reference_check.py`). With the source of 2026-11-18, after `planet_mesh.py`
  changed in commit `5771c41`, the same settings give another history from the first
  century on: 9 kingdoms in the year 100 instead of 10.
- **So a port is compared at one source.** Stage comparisons (LW-B0) run the
  prototype against the port's own commit, and the figures below come from three
  histories of the prototype at one source that differ only in their seeds.

## One century, in order

The order of the prototype's `run()` in `t2_towns.py`, which the product's step keeps.
Each stage ends at a boundary where the prototype can dump its arrays
([harness](../../../benchmarks/history_reference/README.md)); the prototype's
`STAGES.md` gives the lines, the arrays and the state carried between centuries.

| # | Stage | Does | Prototype | Package |
|---|---|---|---|---|
| 1 | People | people of the century and of the one before, read from the decade steps | `t0_people.py`, `troubles.py`, `settle.py` | LW-B1 |
| 2 | Town sites | this century's market sites, with founding years, deserted sites and ruins carried over | `settle.py`, `t2_towns.py` | LW-B4 |
| 3 | Division | land where river towns stood thick last century | `t2_towns.py` (`PRONE_BY`) | LW-B8 |
| 4 | Kingdoms | the potential, seats, land, merged unions, falls into chaos, identity by land; plain relations once | `fall.py`, `p1_realms.py`, `realm.py`, `unions.py`, `chronicle.py` | LW-B2, LW-B7 |
| 5 | Faith at court | new faiths, the creed of every court | `faith.py` (`found`, `courts`) | LW-B6 |
| 6 | Houses | the capital carried over; houses that fall and begin | `t2_towns.py` | LW-B4 |
| 7 | Relations | final clients, rivals, allies and leagues, with bonds, faith and strength; clients that rise | `polity.py`, `t2_towns.py` | LW-B3, LW-B7 |
| 8 | House seat | a new house may move the court; courts subjected by arms | `t2_towns.py` | LW-B4 |
| 9 | Wars | conquests, kingdoms that yield, sacks, wars of faith and of unification, marches | `t2_towns.py` | LW-B5, LW-B6 |
| 10 | Raids | ways, strongholds kept and sited, prizes | `t2_towns.py` (`march_raids`), `defence.py` | LW-B5 |
| 11 | Plunder | which towns are plundered and why, with unrest | `t2_towns.py` | LW-B5 |
| 12 | Towns and courts | the order of towns, sizes, fortune, scars, capitals, the conqueror who moves in | `polity.py` (`orders`, `capitals`), `t2_towns.py` | LW-B4 |
| 13 | Unions after | unions break, clients absorbed, provinces rise | `unions.py` (`after`) | LW-B7 |
| 14 | Faith in the land | belief spreads, high seats | `faith.py` (`spread`, `high_seats`) | LW-B6 |
| 15 | Carry | what the next century reads | `t2_towns.py` | LW-A3 |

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

The product's typed defaults (LW-A2) are the prototype's defaults with the
recommended values below in their place. The meaning of each setting is the comment
beside it in its module.

Recommended values that differ from the module defaults (`reference-settings.env`):

| Group | Values |
|---|---|
| Strongholds, raids, plunder | `PASS_H=70` `PRIZE_CAPITAL=0.01` `MOVE_IN=0.5` `MOVE_SACK=1` `RAID_MATCH=1` `PART_FORCE=1` `RAID_PEOPLE=2100000` `RAID_NEUTRAL=0.9` `RAID_HOST=3000000` `RAID_DEEP=1` `UNREST=0.2` `UNREST_LORD=0` |
| Seats and leagues | `SEAT_U0=16` `SEAT_DENSE=2` `PACT=1` `PACT_ALL=1` `PACT_PEOPLE=1500000` |
| Faith | `FAITH=1` |
| Unions and risings | `ANNEX=2` `ANNEX_KM=500` `ANNEX_FREE=0` `RISE=0.3` `REVOLT=0.3` `REVOLT_FAITH=0.2` `REVOLT_CAPITAL=0` |
| Yielding | `YIELD=2` `YIELD_FAITH=1` `YIELD_FREE=1` |
| Division | `PRONE_BY=water` `WATER_KEEP=1` `WATER_PEOPLE=80000` |

Module defaults, as read from the prototype on 2026-11-18:

```text
t2_towns.py
UNTIL=3000 COURT_SHARE=0.5 SEAT_IN=300 SEAT_OUT=150 SEAT_PULL=1.2 STANDING_KEEP=0.4 COURT_DAMAGE=0.3
SEAT_HOLD=3 CAPITAL_STAYS=1 OLD_SEAT=0.3 HOUSE_YEARS=170 HOUSE_SPREAD=0.65 HOME_STAY=0.5 STRIFE=1 LOYAL=1
HOUSE_FRESH=0.01 WAR_MARCH=1 WAR_LAND=0.2 WAR_CAPITAL=0.3 WAR_SCAR_LO=0.1 WAR_SCAR_HI=0.55 WAR_SCAR_KEEP=0.95
WAR_BLOW=0 WAR_SCAR_NOW=0.5 WAR_SCAR_LATER=0.6 WAR_EXPOSURE=1.2 WAR_SIZE=0.75 WAR_RAID=0.24 WAR_REACH=85
FORT_HOLD=0.5 WAR_FORTS=1 WAR_GATES=1 WAR_SIDE=1.5 ROUTE_RAID=0.5 ROUTE_REACH=60 HOLD_SITE=0.6 HOLD_OPEN=0.4
SIDE_KM=50 SITE_TOWN_KM=15 SITE_BARRIER=defence.BARRIER_H FORT_ABANDON=3 FORT_NONE=0 RAID_NEUTRAL=0.3
RAID_MATCH=0 RAID_PEOPLE=0 RAID_RIVAL=1 RAID_HOST=0 RAID_WAY_KM=150 RAID_MOST=12 RAID_SHARE=length UNREST=0
UNREST_LORD=0 UNREST_KM=400,600 PRONE_BY=faith WATER_Q=300 WATER_KM=150 WATER_PEOPLE=50000 WATER_TOWN=2000
WATER_KEEP=0 FREE_NEED=1 WATER_FROM=0 YIELD=0 YIELD_FREE=0 YIELD_FAITH=0 HOLY_LAND=1 REVOLT=0
REVOLT_KM=600,1200 REVOLT_FAITH=0 REVOLT_FREE=0 REVOLT_FOE=1 REVOLT_LAND=1 REVOLT_CAPITAL=1 RAID_DEEP=0
PART_FORCE=0 PRIZE_CAPITAL=0.05 FORT_ALL=1 FORT_WAY_KM=20 MOVE_IN=0 MOVE_CAPITAL=0 MOVE_SACK=0 PASS_H=0
SITE_FIRST=0 MARCH_REACH=100 CAPITAL_HOLD=0.9 PRIZE_SIZE=1 PRIZE_LUCK=0.5 WAR_PRIZES=1 WAR_DAMAGE=0
CALAMITY=0.10 FORTUNE_KEEP=0.6 FORTUNE_TURN=0.33

polity.py
PACT=0 PACT_PEOPLE=1e6 PACT_PEACE=1 PACT_ALL=0

faith.py
FAITH=0 FAITH_COUNT=6 FAITH_FIRST=500 FAITH_LAST=1900 FAITH_SCHISMS=4 FAITH_SCHISM_FIRST=1800
FAITH_SCHISM_LAST=2700 FAITH_SCHISM_H=400 FAITH_SCHISM_SHARE=0.5 FAITH_MISSION_H=200 FAITH_FOUND_H=40
FAITH_ADOPT=0.6 FAITH_CONVERT=0.3 FAITH_COURT_TURNS=0.6 FAITH_ZEAL=2 FAITH_HOLY=1 FAITH_HOLY_SACK=0.5
FAITH_SELF_RULE=0.4 FAITH_FAR_H=500 FAITH_YOUNG=3 FAITH_RIVAL_MISSION=0.3 FAITH_BORDER_H=40
FAITH_LORD_TURNS=0.3 FAITH_SEAT_KM=120 FAITH_HIGH_KM=300 FAITH_SEAT_PEOPLE=5000 FAITH_SEED=20261114

unions.py
UNION_BREAKS=0.35 ANNEX=0 ANNEX_P=1 RISE=0 RISE_WINS=0.5 RISE_FOE=1 RISE_KM=400,600 ANNEX_KM=0 ANNEX_FREE=1

p1_realms.py
SEAT_DENSE=0 SEAT_U0=10 SEAT_MIN=0.3 SEAT_NEED=0 SEAT_PRONE=1 SEAT_WAVE_KM=3000
```

Constants that are not read from the environment (in `troubles.py`, `defence.py`,
`settle.py`, `civ.py`, `fall.py`, `realm.py` and `polity.py`) become settings too.
`FAITH_SELF_RULE` and `SEAT_PRONE` are not ported: division comes from river towns.

## Chance

Every draw of the prototype's history is a hash of places, the year and a number
that names the rule (`hash01`, `normal01` in `t2_towns.py` and `faith.py`); the
schedule of troubles alone uses a seeded generator, once, for the whole history. The
product names every salt in a registry (LW-A1) and draws the schedule of troubles
century by century by hash (LW-B1); LW-E3 writes the disasters beside the resolved
scenario.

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
- Stages write into each other's results: towns are placed before kingdoms, new towns
  are dropped from the plunder and a conqueror's sack is added after it, belief changes
  at a founding and again when it spreads.
- Two salts of the prototype's draws are shared by two rules each (13 and 33). A port
  that must reproduce the prototype keeps those pairs.
- Compare with an Earth table by that table's own rule of inclusion (cities that
  reached 10,000; capitals of kingdoms of 1.5 million and more).
- A threshold fitted on a sample looks better on it than on new places.

## Figures to keep

Per century unless said otherwise. Earth's figures come from the city table of
Bosker, Buringh and van Zanden and from Seshat, as the reports cite them. The reference
histories r1, r2 and r3 are the prototype at the source of 2026-11-20 with the
recommended settings, the homelands computed afresh (the product's eight) and seeds of
their own for the troubles, towns, unions and faith (made with `run_refs.sh` in
`artifacts/research-notes/living-world-refs/`; the
[whole-history report](../../research/living-world/2026-11-20-the-whole-history.md#11-three-new-reference-histories)
says how). The error of a value is `s · √(1 + 1/3)`, where `s` is the larger of the three
histories' standard deviation and their root-mean-square bootstrap error over the last
1,000 years (for the means of the last three centuries, the standard deviation alone).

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

The figures fail no history. `figures.py` gives each value and its distance from the
references' mean in errors, for reading. A change of a rule is read in the
[figures report](work/r-rework.md#lw-r10-figures-as-a-report): the same seeds built at
the source before and after it, the difference per figure in the errors of a
difference, and the sacks of one town and the dated rows beside them. `sum_annex.py` in
the prototype prints these figures and some sixty more.

## Known gaps

Open at the end of the research; none blocks the port, and none is to be fitted
further unless it shows on the map (owner, 2026-11-18).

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
