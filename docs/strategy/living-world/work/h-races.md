# Track H: races

Races and peoples with traits
([ADR-0163](../../../adr/0163-races-are-multipliers-on-the-fitted-rules.md)).
[Board](README.md#board) · [scenario, races](../scenario.md#races-and-peoples)

## LW-H0: Several races in one history

- **Status:** done: a round on the prototype with a dated report.
- **Report:** [several races in one history](../../../research/living-world/2026-11-19-several-races-in-one-history.md);
  its findings specify LW-H2.
- **After:** nothing; it runs on the prototype beside the port.
- **Settle:**
  - **Shares:** people per place split by people; growth of each on land that fits
    it; movement along trade; what a conquest does to the conquered (stay, leave, be
    displaced), by the conqueror's openness.
  - **Rule:** a kingdom's ruling people; which settings read the ruler's traits and
    which the subjects'; how much more often subjects of another people rise.
  - **Three cases the owner named:** a people of small settlements in hard places
    (separatism and a site score for remote ground); a people of giant kingdoms
    (unity); an aggressor whose neighbours ally against it (a coalition rule: who
    joins, how long it lasts, what it does to raids and conquests).
  - **Extinction:** when a people counts as gone, what remains (ruins, names).
  - **Habitat:** strict and loose habitats; a people that keeps to one kind of land.
- **Measure:** each trait moved alone to 0.5 and 2: direction, size, and that
  nothing else moves by more than the spread between two worlds; a world of three
  peoples with all traits at 1.0 against the reference; repeat under a 3 % change.
- **Gate:** the report gives, for every rule above, the formula, its settings with
  defaults, and the measured effect; this page's LW-H2 section is completed from it.

## LW-H1: Traits of one race

- **After:** LW-B9.
- **Read:** the [traits table](../scenario.md#races-and-peoples);
  [rules, settings](../rules.md#settings).
- **Build:** `history/domain/races.py` (race, people, traits, habitat);
  `pipeline/traits.py`: the table from trait to settings, applied through the same
  `resolve` as overrides; the habitat as the comfort ranges and ground costs of
  `capacity` and `travel`; generated default race and people; lifespan scaling the
  life of houses.
- **Gate:** all traits at 1.0 give the reference history with identical hashes; each
  trait moved alone changes its own figures in the stated direction on a small world;
  a strict habitat leaves land outside it empty.
- **Leave out:** more than one people in a history.

## LW-H2: Several races

- **Status:** ready.
- **After:** LW-H0, LW-H1, LW-D1 (the house a trait acts through).
- **Read:** [several races in one history](../../../research/living-world/2026-11-19-several-races-in-one-history.md)
  (the report of LW-H0, with its peoples documents in section 11);
  [ADR-0163](../../../adr/0163-races-are-multipliers-on-the-fitted-rules.md);
  [scenario, races](../scenario.md#races-and-peoples); [data model](../data-model.md)
  (snapshots, kinds, levers); LW-D1 (temperament). Prototype:
  `artifacts/research-notes/living-world-races/races.py` and its hooks in that folder's
  `t2_towns.py`, `polity.py`, `unions.py`, `faith.py` and `p1_realms.py`.

### Shares

The state of the peoples is the **land share** `s[j, i]`: the share of what place i
carries that people j holds; over j it sums to 1 on land a people reached and to 0
elsewhere.

- **The reference people is the scenario's first people.** Its habitat goes through
  LW-H1's path: capacity and ground costs in LW-B1 give `P_i`, the place's people, and
  the hours of travel and rule. Every other people j is expressed against it by
  `c[j, i] = k_j(i) × economy_j / (k_1(i) × economy_1)`, with `k_j` the capacity of
  LW-H1 under people j's habitat (0 where `k_1` is 0); `c[1, i] = 1`. For a strict
  habitat `c[j, i] = 0` where `k_j × economy_j / (k_1 × economy_1) < STRICT_CUT`. With
  one people c is 1 everywhere and LW-H2 is LW-H1.
- People j's people at place i are `P_i × s[j, i] × c[j, i]`; the place's people are
  `P'_i = P_i × Σ_j s[j, i] c[j, i]`, and the actual share of people j is
  `a[j, i] = s c / Σ_j s c`. While every c is 1 and no land is empty, `P'` is `P` and
  is not computed. Every consumer of the century's people uses `P'`, and the fewest of
  the century `low` is scaled by the same factor.
- **First split** (the first century). The arrival year `a_j(i)` is LW-B1's arrival
  computed from people j's homelands alone (its `seeds` among the reference homelands
  and its `homelands` places), on the reference people's travel hours. Then
  `s[j, i] ∝ exp(−min(a_j(i) − min_k a_k(i), 50 MIX_Y) / MIX_Y) × c[j, i]^GROW_FIT`,
  normalised over j. Places that no front reaches take, for traits only, the split of
  the nearest land that has one (multi-source least cost on the hours of rule). The
  first split is written once as `region[i] = argmax_j s[j, i]`; a tie goes to the
  people whose identity sorts first.
- **Each later century,** before the century's people are used, in this order:
  1. *New people.* `q_i = clip(min(low_i, P_i(t − 100)) / P_i(t), 0, 1)` is the
     share that lived through the century (`low` the fewest of the century, LW-B1;
     `q_i = 1` where `P_i(t)` is 0); `s ← q s + (1 − q) norm(s × fertility_j ×
     c^GROW_FIT)`. Skipped while every fertility and every c is 1.
  2. *Movement along trade,* on last century's markets and town links: the mix of
     town t is `T_t = Σ_{i in market(t)} P_i s_i / Σ P_i`; with the towns u it links
     to directly and `w_tu = exp(−hours_tu / TRADE_H) × P_u`,
     `T'_t = (1 − TRADE) T_t + TRADE × Σ_u w_tu T_u / Σ_u w_tu`. Every place of a
     market takes `s_i ← (1 − m_i) s_i + m_i T'_{market(i)}`,
     `m_i = clip(MIX × openness_i, 0, 1)`.
  3. *Pins:* `extinct` (below).
  4. *Tidy,* in this order: shares under `FLOOR` are dropped; a strict people's share
     is 0 where its c is 0; a people that died out has none; a people pinned to
     survive keeps at least `SURVIVE` on reached land within `SURVIVE_KM` of its
     homelands where its c is above 0; land with no share left takes the first split
     of the peoples that may live there and still live (if none, the land is empty and
     `P'_i = 0`); every place is normalised.
- **At the century's end,** after the wars (LW-B5), in this order:
  1. *Extinction* (below), each people in the order of its identity, then the tidy
     step.
  2. *Displacement.* The **takings by force** of a century are the events of its
     lineage (LW-B2, the settlement against the century before, judged by the
     relations of the century before): the taker of a `conquest` by a rival or a
     neighbour, of the share of a `partitioned` that such a taker holds, and of land
     from a rival or a neighbour. On land so taken the conqueror's ruling people R
     takes `D = min(1, DISPLACE / openness_R)` of the others:
     `s_R ← s_R + D (1 − s_R)`, every other share `× (1 − D)`. A strict R does not
     settle where its c is 0. Two takings of one place apply in the order of the
     lineage's events, each to the shares the one before left. This is the lever
     `shares` of the conquest event.
  3. The tidy step.
- **A town's people by people** are the mix of its market by actual people,
  `Σ P'_i a_i / Σ P'_i`; LW-D2's persons draw their people from it.
- **Potentials.** When `P'` differs from `P`, LW-B2's two potentials are the
  reference's plus the potential of `(P' − P) / area`, each solved from the stored
  potential of the difference of the century before (none: from zero) with a relative
  tolerance of `POTENTIAL_TOL` on the difference (`pipeline/potential.py`). Both
  potentials of the difference are stored in the snapshot.
- **One path.** Every century starts from the snapshot as stored (shares as float32,
  the potentials of the difference as float32), whether the build runs on or continues
  from a century (LW-F3), so a continued build equals an unbroken one.
- **Cost.** While c is 1 everywhere and no land is empty, a century costs what LW-B9's
  does. Otherwise each century solves the two potentials of the difference: in the
  prototype a history took 641 to 860 s of loop time against 327 s for the reference
  and 188 s for interleaved peoples at 1.0.

### Ruling people, and whose traits a rule reads

- A kingdom's **ruling people** is its house's. The first house of a kingdom that
  begins is of the people with most people in its land (a tie: the people whose
  identity sorts first). When a house falls, the next is of a people drawn among the
  kingdom's peoples with weight equal to that people's people in the kingdom, the
  fallen house's people `HOUSE_KIN` times: a Gumbel draw per people keyed by a hash
  of the kingdom's heart and the people's identity, salt `house.people`, year of the
  fall, with no cap on the number of peoples. A people that died out has weight 0. If
  every weight is 0, the fallen house's people rules on, unless it died out; then the
  people with most people in the kingdom. A kingdom that goes on keeps its house. The
  house row gets `attrs.people`.
- **A rule about what a court does reads its ruling people's trait; a rule about what
  a place or its people do reads the place's people:** the geometric mean
  `exp(Σ_j a[j, i] ln T_j)`; at sea, the first split of the nearest land.
- **Temperament.** On LW-D1's six rows the setting is multiplied by the people's trait
  and by LW-D1's deviation factor of the house, never by the trait twice. The court
  rows of the table outside LW-D1's six read the people's trait alone, and so does the
  coalition's aggressor test.
- **Traits are positive.** Where a mean or a power reads a trait it is clipped to 0.01
  to 100. `seafaring` 0 is a flag, not a factor: the people crosses no sea, and links
  over sea, lakes and landings carry no rule where every people of the land they leave
  from has it.

| Setting | Trait | Exponent | Whose | Module | Tested in LW-H0 |
|---|---|---:|---|---|---|
| odds of a raid (`RAID_RIVAL`, `RAID_NEUTRAL`) | aggression | +1 | the raider's | `pipeline/raids.py` | yes |
| people a crown must press with to make a client (`CLIENT`; also in the cascade) | aggression | −1 | the pressing crown's | `pipeline/relations.py` | yes |
| a rival: `PEER` divided, and the tension multiplied, by the larger aggression of the two crowns | aggression | ±1 | the two crowns' | `pipeline/relations.py` | yes |
| people a taker needs before a kingdom yields (`YIELD`) | aggression | +1 | the kingdom that may yield (LW-D1) | `pipeline/marches.py` | declared, untested |
| chance that a client rises (all its terms) | loyalty | −1 | the client's | `pipeline/risings.py` | yes |
| unrest far from the court (`UNREST`) | loyalty | −1 | the town's people | `pipeline/raids.py` | yes |
| spacing of seats (the reach times the density factor, divided; never above the reach) | separatism | −1 | the place's | `pipeline/kingdoms.py` | yes |
| river-town people that dispose land to division (`WATER_PEOPLE`) | separatism | −1 | the town's place | `pipeline/division.py` | yes |
| chance that a province rises (`RISE`) | separatism | +1 | the province's heart | `pipeline/risings.py` | yes |
| people under which a kingdom joins a league (`PACT_PEOPLE`) | separatism | +1 | the kingdom's | `pipeline/relations.py` | yes |
| hours of rule over land (both ends' geometric mean) | unity | −1 | the place's | `pipeline/kingdoms.py` | yes |
| a crown's reach to its clients (`REACH_E`) | unity | +1 | the crown's | `pipeline/relations.py` | yes |
| centuries before a client is absorbed (`ANNEX`); its reach (`ANNEX_KM`) | unity | −1; +1 | the crown's | `pipeline/unions.py` | yes |
| chance that a union breaks when its house falls (`UNION_BREAKS`) | unity | −1 | the union's new house (LW-D1) | `pipeline/unions.py` | with loyalty × unity, not unity alone |
| what the land carries (harvest) | economy | +1 | the place's land share (in c) | `pipeline/peoples.py` | yes |
| hours of rule over sea, lakes and landings | seafaring | −1 | the place's (at sea: the nearest land's) | `pipeline/kingdoms.py` | yes |
| life of a house (`HOUSE_YEARS`) | lifespan | +1 | the house's people | `pipeline/houses.py` | yes |
| split of a century's new people | fertility | +1 | the place's peoples | `pipeline/peoples.py` | yes |
| strength to subject a court of another faith | zeal | +1 | the subjecting court's | `pipeline/relations.py` | yes |
| rivalry between courts of two faiths | zeal | +1 | both crowns' (geometric mean) | `pipeline/relations.py` | declared, untested |
| the faith factor of a raid on a court of another faith | zeal | +1 | the raider's (LW-D1) | `pipeline/raids.py` | declared, untested (the prototype used the mean of both courts) |
| chance that a client court takes its overlord's faith (`FAITH_LORD_TURNS`) | zeal | −1 | the client's (LW-D1) | `pipeline/faith.py` | declared, untested |
| conversion of a place to its court's faith (`FAITH_CONVERT`) | zeal | +1; −1 | the court's; the place's | `pipeline/faith.py` | yes |
| reach of missions (`FAITH_MISSION_H`) | zeal | +1 | the source place's | `pipeline/faith.py` | yes |
| mixing with the market's people (`MIX`) | openness | +1 | the place's | `pipeline/peoples.py` | yes |
| displacement at conquest (`DISPLACE`) | openness | −1 | the conqueror's | `pipeline/peoples.py` | yes |

A chance stays clipped where the rule clips it now. A setting whose trait is 1.0 for
every people is used as it is, not multiplied by 1.0, so the reference's hashes hold.

### Subjects of another people

- A client's chance to rise gains `REVOLT_PEOPLE × (1 − share of its overlord's ruling
  people among its people)`, before loyalty divides the chance.
- A province of a merged kingdom gains `RISE_PEOPLE × (1 − share of the ruling people
  at its heart)`.
- Unrest far from the court is multiplied by
  `1 + UNREST_PEOPLE × (1 − share of the ruling people among the town's people)`.

### The coalition against an aggressor

- A kingdom's **record** holds, for each of the last `COALITION_SPAN` centuries (this
  one included; carried through `pred`), whether it was a taker by force in that
  century's lineage (as above). The bit of the century is set from the lineage, before
  the relations of the century are made.
- A kingdom whose record holds `COALITION_TAKES` or more and whose ruling people's
  aggression (the people's trait, without temperament) exceeds `COALITION_FROM` is an
  **aggressor** in the century.
- The relations of the century are made (LW-B3). Then, for every aggressor, the
  **members** are every kingdom of every bloc that borders the aggressor's bloc in
  those relations, and the **joined people** of that coalition is the people of all
  its members. Coalitions are pooled: a kingdom in several coalitions resists with the
  largest joined people among them.
- The relations are made again with:
  1. every member resisting a pressing kingdom of any aggressor's bloc with
     `max(its weight, its largest joined people)`, directly and in the cascade;
  2. every aggressor's crown hostile to every member crown, and every member crown
     allied with every other member crown (the crowns of this second pass; an
     aggressor's crown is never counted among the members);
  3. an authored relation (ADR-0159) winning over the coalition for the pair it names.

  These relations are the century's; the pass after risings of clients (LW-B7) keeps
  them, adding only its own hostilities.
- It lasts while the record holds, so it ends at most
  `COALITION_SPAN − COALITION_TAKES + 1` centuries after the last conquest. Events
  `coalition_formed` (in the first century against a kingdom; participants: the
  aggressor with `role: target`, the member crowns with `role: member`) and
  `coalition_ended`.

### Peoples' stance

The scenario's matrix `relations` between peoples (−1 hostile, 0 none, 1 allied) acts
on two crowns by their ruling peoples: hostile multiplies their tension by
`STANCE_HOSTILE`; allied sets it to 0, so they are never rivals.

### Extinction

- A people whose actual people `Σ_i P'_i a[j, i]` fall below `EXTINCT`, after a peak
  above it, **dies out** in that century: its shares go to 0, and the tidy step gives
  its land to the peoples that may live there or leaves it empty. Event `died_out`
  (participant: the people; `attrs`: `why` (`fewer than the least`, `set by hand`), the
  last place, the peak).
- A pin `extinct` (people, year) ends a people in that century; a pin `survives`
  (people) keeps it as in the tidy step, and it never dies out.
- What remains is the record: towns keep their names (`by` its people), towns in land
  left empty become deserted sites (LW-B4), kingdoms and houses keep their rows.

### Settings

In the group `peoples` of `domain/settings.py`, set in the scenario's `settings`.

| Setting | Default | Where it comes from |
|---|---:|---|
| `MIX_Y` | 60 years | declared: fronts that arrive within about a lifetime share a place |
| `GROW_FIT` | 1.0 | declared: new people follow what the land carries for each people |
| `MIX` | 0.1 a century | declared (0.5, with `TRADE` 0.6 and `DISPLACE` 0.3, doubles mixed land in the report) |
| `TRADE` | 0.3 | declared |
| `TRADE_H` | 40 hours | declared: the range of a town's direct trade |
| `DISPLACE` | 0.1 | declared |
| `FLOOR` | 0.002 | keeps shares from lingering everywhere at nothing |
| `EXTINCT` | 20,000 people | declared |
| `STRICT_CUT` | 0.5 | declared |
| `HOUSE_KIN` | 3 | declared |
| `REVOLT_PEOPLE` | 0.2 | as `REVOLT_FAITH` |
| `RISE_PEOPLE` | 0.2 | as `REVOLT_FAITH` |
| `UNREST_PEOPLE` | 1.0 | declared |
| `COALITION_TAKES`; `COALITION_SPAN` | 2; 3 | declared |
| `COALITION_FROM` | 1.0 | only above the fitted aggression (section 5 of the report) |
| `STANCE_HOSTILE` | 2.0 | declared |
| `SURVIVE`; `SURVIVE_KM` | 0.5; 300 km | declared |
| `POTENTIAL_TOL` | 1e-3 | gives the kingdoms of 1e-4 |

### Snapshot and record

- Place arrays: `share` (peoples × places, float32), `region` (int8, written once),
  the two potentials of the difference (float32, present while `P'` differs from `P`),
  and `market` (int32, the town whose market holds the place, −1 none) unless LW-A3's
  snapshot already carries it.
- Kingdom arrays: `ruling_people` (int8), `record` (uint8, one bit a century of the
  span), `aggressor` and `coalition_member` (bool).
- Town array: `peoples` (towns × peoples, uint16 per mille; for pages and persons, no
  step reads it).
- Carried: every people's peak, who died out, whether any land was left empty.
- House rows: `attrs.people`. Event kinds: `died_out` (in the data model), and
  `coalition_formed`, `coalition_ended` (add to the kinds table). Conquest events gain
  the lever `shares`.

### Build

- `history/domain/races.py` (LW-H1): several peoples per race with `seeds` and
  `homelands`, the stance matrix, the pins `extinct` and `survives`.
- `history/pipeline/peoples.py`: first split, the century step, the end of the century,
  town mixes, `place_trait(name)`, `ruling_trait(name, kingdom)`.
- `history/pipeline/potential.py`: the potential of the difference, started from the
  stored one.
- The rows of the table in their modules; the people terms of risings and unrest; the
  coalition in `pipeline/relations.py`; the house's people in `pipeline/houses.py`.
- The settings and salts registered; `tests/test_history_peoples.py`,
  `tests/test_history_coalition.py`.

### Gate

- **Same history:** a scenario of one people at 1.0 builds the reference with LW-H1's
  hashes. The report's separate world (section 11), every trait at 1.0 and the rules
  that tell peoples apart on, gives every snapshot array and record row the
  reference's except the new ones: `share`, `region`, `ruling_people`, `record`,
  `aggressor`, `coalition_member`, the towns' `peoples` and the houses'
  `attrs.people`. This tests that the hooks do nothing at 1.0, not that they work.
- **Continued build:** a build continued from the snapshot of 1500 equals the unbroken
  build in every later snapshot, once with every c at 1 and once with the herders of
  the report (potentials of the difference present).
- **Small world** (tests): shares sum to 1 on reached land after every step; with
  every trait at 1.0 a place's shares change only by movement and displacement; a
  conquest gives the conqueror `s + D (1 − s)`; a people under `EXTINCT` dies out once,
  and its land takes the others' first split or empties; a strict people holds nothing
  where its c is 0; a coalition member resists every aggressor bloc with its largest
  joined people, and an authored relation wins over it; ties and zero weights resolve
  as written above.
- **Reference world,** with the report's documents (section 11). The band is the same
  sign as the prototype's change and from half to twice its size, or, for a level,
  from two thirds to one and a half times the prototype's value. Only figures that
  moved beyond the spread between the two worlds in the report are gates:

  | Document | Figure (first land of the people, last 1,000 years) | Prototype |
  |---|---|---:|
  | traits, aggression | raids a century, west at 0.5; east at 2 | −20 %; +73 % |
  | | kingdoms that are clients; towns under a large state, west at 0.5 | −44 %; −45 % |
  | traits, loyalty | towns in unrest, west at 0.5; east at 2 | +105 %; −33 % |
  | | client risings a century, east at 2 | −73 % |
  | traits, separatism | kingdoms; people in leagues, west at 0.5 | −30 %; −92 % |
  | | the same, east at 2 | +217 %; +309 % |
  | traits, unity | people of a kingdom; km from town to capital, west at 0.5 | −65 %; −48 % |
  | | the same, east at 2 | +277 %; +125 % |
  | traits, economy | people, west at 0.5; east at 2 | −50 %; +100 % |
  | traits, seafaring | kingdoms on two landmasses or more, west at 0.5; east at 2 | −19 %; +26 % |
  | traits, lifespan | years a house lasts, west at 0.5; east at 2 | −40 %; +31 % |
  | traits, zeal | wars of faith a century, west at 0.5 | −57 % |
  | interleaved, every trait at 1.0 | people on mixed land in 3000 (whole world) | 4.1 % |
  | | towns with a second people of a tenth or more in 3000 (whole world) | 4.2 % |
  | | figures to keep with a shift beyond two in the LW-R10 report against one people on the same seeds | each explained (read, not a gate) |
  | red at aggression 2, coalition on | coalitions a century, last 1,000 years | 3.9 |
  | | red's kingdoms that are clients, against the history without the coalition | 44.5 against 50.2 % |
  | one people, `COALITION_FROM` 0 | coalitions a century, last 1,000 years | 18.7 |
  | green of hard places | kingdoms; people in leagues; median height of capitals | 441; 99.6 %; 421 m |
  | green ended by a pin in 2500 | the world's people in 3000 against the reference | 897 against 1,023 million |
  | herders, strict | reference people of land left empty in 3000 | 115 million |

### Leave out

Mixed descent; ground costs of peoples other than the first (the first people's hours
serve every people; another people's habitat changes only what the land carries);
languages (LW-J9); the parts of the scenario's traits table that LW-H0 did not test
(economy's town share, trade reach and recovery; seafaring's ports; openness toward
other peoples, which the stance matrix takes).
