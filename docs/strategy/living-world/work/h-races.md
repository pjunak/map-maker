# Track H: races

Races and peoples with traits
([ADR-0163](../../../adr/0163-races-are-multipliers-on-the-fitted-rules.md)).
[Board](README.md#board) · [scenario, races](../scenario.md#races-and-peoples)

## LW-H0: Several races in one history

- **Status:** research first. A round on the prototype with a dated report.
- **Report:** [several races in one history](../../../research/2026-11-19-several-races-in-one-history.md);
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
- **Read:** [several races in one history](../../../research/2026-11-19-several-races-in-one-history.md)
  (the report of LW-H0);
  [ADR-0163](../../../adr/0163-races-are-multipliers-on-the-fitted-rules.md);
  [scenario, races](../scenario.md#races-and-peoples); [data model](../data-model.md)
  (snapshots, kinds, levers); LW-D1 (temperament). Prototype:
  `artifacts/research-notes/living-world-races/races.py` and its hooks in that folder's
  `t2_towns.py`, `polity.py`, `unions.py`, `faith.py` and `p1_realms.py`.

### Shares

The state of the peoples is the **land share** `s[j, i]`: the share of what place i
carries that people j holds; over j it sums to 1 on land a people reached and to 0
elsewhere. People j's people there are `P_i × s[j, i] × c[j, i]`, where `P_i` is the
place's people as LW-B1 gives it for the reference people and
`c[j, i] = k_j(i) / k(i) × economy_j`, with `k_j` the capacity of LW-H1 under people
j's habitat and k the reference people's (0 where k is 0). For a strict habitat
`c[j, i] = 0` where `k_j / k < STRICT_CUT`. A place's people are
`P'_i = P_i × Σ_j s[j, i] c[j, i]`; while every c is 1 and no land is empty, `P'` is
`P` and is not computed. The actual share of people j is
`a[j, i] = s c / Σ_j s c`.

- **First split** (the first century). The arrival year `a_j(i)` is LW-B1's arrival
  computed from people j's homelands alone (its `seeds` among the reference homelands
  and its `homelands` places), on the reference people's travel hours. Then
  `s[j, i] ∝ exp(−min(a_j(i) − min_k a_k(i), 50 MIX_Y) / MIX_Y) × c[j, i]^GROW_FIT`,
  normalised over j. Places that no front reaches take, for traits only, the split of
  the nearest land that has one (multi-source least cost on the hours of rule). The
  first split is written once as `region[i] = argmax_j s[j, i]`.
- **Each later century,** before the century's people are used, in this order:
  1. *New people.* `q_i = clip(min(low_i, P_i(t − 100)) / P_i(t), 0, 1)` is the
     share that lived through the century (`low` the fewest of the century, LW-B1);
     `s ← q s + (1 − q) norm(s × fertility_j × c^GROW_FIT)`. Skipped while every
     fertility and every c is 1.
  2. *Movement along trade,* on last century's markets: the mix of town t is
     `T_t = Σ_{i in market(t)} P_i s_i / Σ P_i`; with the towns u it links to
     directly and `w_tu = exp(−hours_tu / TRADE_H) × P_u`,
     `T'_t = (1 − TRADE) T_t + TRADE × Σ_u w_tu T_u / Σ_u w_tu`. Every place of a
     market takes `s_i ← (1 − m_i) s_i + m_i T'_{market(i)}`,
     `m_i = clip(MIX × openness_i, 0, 1)`.
  3. *Pins:* `extinct` (below).
  4. *Tidy:* shares under `FLOOR` are dropped; a strict people's share is 0 where its
     c is 0; a people that died out has none; a people pinned to survive keeps at
     least `SURVIVE` within `SURVIVE_KM` of its homelands; land with no share left
     takes the first split of the peoples that may live there and still live (if none,
     the land is empty and `P'_i = 0`); every place is normalised.
- **After the wars of the century** (LW-B5), on land taken by force (the taker of a
  `conquest`, of a forced share of a `partitioned`, or of land from a rival or a
  neighbour) the conqueror's ruling people R takes `D = min(1, DISPLACE / openness_R)`
  of the others: `s_R ← s_R + D (1 − s_R)`, every other share `× (1 − D)`. A strict R
  does not settle where its c is 0. This is the lever `shares` of the conquest event.
- **A town's people by people** are the mix of its market by actual people,
  `Σ P'_i a_i / Σ P'_i`; LW-D2's persons draw their people from it.
- **Potentials:** when `P'` differs from `P`, LW-B2's two potentials are the
  reference's plus the potential of `(P' − P) / area`, solved from the solution of the
  century before with a relative tolerance of `POTENTIAL_TOL` on the difference
  (`pipeline/potential.py`).

### Ruling people, and whose traits a rule reads

- A kingdom's **ruling people** is its house's. The first house of a kingdom that
  begins is of the people with most people in its land. When a house falls, the next
  is of a people drawn among the kingdom's peoples with weight equal to that people's
  people in the kingdom, the fallen house's people `HOUSE_KIN` times (Gumbel draw, salt
  `house.people`, key the kingdom's heart, year of the fall); a people that died out
  is not drawn. A kingdom that goes on keeps its house. The house row gets
  `attrs.people`.
- **A rule about what a court does reads its ruling people; a rule about what a place
  or its people do reads the place's people:** the geometric mean
  `exp(Σ_j a[j, i] ln T_j)`; at sea, the first split of the nearest land. LW-D1's
  temperament of a house multiplies its people's trait where the rule reads a house.

| Setting | Trait | Exponent | Whose | Module |
|---|---|---:|---|---|
| odds of a raid (`RAID_RIVAL`, `RAID_NEUTRAL`) | aggression | +1 | the raider's | `pipeline/raids.py` |
| people a crown must press with to make a client (`CLIENT`; also in the cascade) | aggression | −1 | the pressing crown's | `pipeline/relations.py` |
| a rival: `PEER` divided, and the tension multiplied, by the larger aggression of the two crowns | aggression | ±1 | the two crowns' | `pipeline/relations.py` |
| people a taker needs before a kingdom yields (`YIELD`) | aggression | +1 | the kingdom that may yield | `pipeline/marches.py` (LW-D1) |
| chance that a client rises (all its terms) | loyalty | −1 | the client's | `pipeline/risings.py` |
| unrest far from the court (`UNREST`) | loyalty | −1 | the town's people | `pipeline/raids.py` |
| spacing of seats (the reach times the density factor, divided; never above the reach) | separatism | −1 | the place's | `pipeline/kingdoms.py` |
| river-town people that dispose land to division (`WATER_PEOPLE`) | separatism | −1 | the town's place | `pipeline/division.py` |
| chance that a province rises (`RISE`) | separatism | +1 | the province's heart | `pipeline/risings.py` |
| people under which a kingdom joins a league (`PACT_PEOPLE`) | separatism | +1 | the kingdom's | `pipeline/relations.py` |
| hours of rule over land (both ends' geometric mean) | unity | −1 | the place's | `pipeline/kingdoms.py` |
| a crown's reach to its clients (`REACH_E`) | unity | +1 | the crown's | `pipeline/relations.py` |
| centuries before a client is absorbed (`ANNEX`); its reach (`ANNEX_KM`) | unity | −1; +1 | the crown's | `pipeline/unions.py` |
| chance that a union breaks when its house falls (`UNION_BREAKS`) | unity | −1 | the union's new house (LW-D1) | `pipeline/unions.py` |
| what the land carries (harvest) | economy | +1 | the place's land share (in c) | `pipeline/peoples.py` |
| hours of rule over sea, lakes and landings | seafaring | −1 | the place's (at sea: the nearest land's) | `pipeline/kingdoms.py` |
| life of a house (`HOUSE_YEARS`) | lifespan | +1 | the house's people | `pipeline/houses.py` |
| split of a century's new people | fertility | +1 | the place's peoples | `pipeline/peoples.py` |
| a court's zeal: strength to subject a court of another faith, rivalry and raids across faiths | zeal | +1 | the subjecting court's; both crowns' in a rivalry; the raider's (LW-D1) | `pipeline/relations.py`, `pipeline/raids.py` |
| chance that a client court takes its overlord's faith (`FAITH_LORD_TURNS`) | zeal | −1 | the client's (LW-D1) | `pipeline/faith.py` |
| conversion of a place to its court's faith (`FAITH_CONVERT`) | zeal | +1; −1 | the court's; the place's | `pipeline/faith.py` |
| reach of missions (`FAITH_MISSION_H`) | zeal | +1 | the source place's | `pipeline/faith.py` |
| mixing with the market's people (`MIX`) | openness | +1 | the place's | `pipeline/peoples.py` |
| displacement at conquest (`DISPLACE`) | openness | −1 | the conqueror's | `pipeline/peoples.py` |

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
  one included; carried through `pred`), whether it took land by force as above.
- A kingdom whose record holds `COALITION_TAKES` or more and whose ruling people's
  aggression exceeds `COALITION_FROM` is an **aggressor** in the century.
- With the century's relations made (LW-B3), the **members** are every kingdom of
  every bloc that borders the aggressor's bloc. The relations are then made again
  with:
  1. a member resisting a pressing kingdom of the aggressor's bloc with
     `max(its weight, the joined people of all members)`, directly and in the cascade;
  2. the aggressor's crown hostile to every member crown, and the member crowns allied
     with each other.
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
  (people) keeps it as above, and it never dies out.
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
| `COALITION_FROM` | 1.0 | only above the fitted aggression: against anyone it moves two figures to keep out of their band |
| `STANCE_HOSTILE` | 2.0 | declared |
| `SURVIVE`; `SURVIVE_KM` | 0.5; 300 km | declared |
| `POTENTIAL_TOL` | 1e-3 | gives the kingdoms of 1e-4 |

### Snapshot and record

- Place arrays: `share` (peoples × places, uint16 per mille; the people and potentials
  of a century use the float values in memory) and `region` (int8, written once).
- Kingdom arrays: `ruling_people` (int8), `record` (uint8, one bit a century of the
  span), `coalition` (the identity of the aggressor a member stands against, else
  empty).
- Town array: `peoples` (towns × peoples, uint16 per mille).
- Carried: every people's peak, who died out, whether any land was left empty.
- House rows: `attrs.people`. Event kinds: `died_out` (in the data model), and
  `coalition_formed`, `coalition_ended` (add to the kinds table). Conquest events gain
  the lever `shares`.

### Build

- `history/domain/races.py` (LW-H1): several peoples per race with `seeds` and
  `homelands`, the stance matrix, the pins `extinct` and `survives`.
- `history/pipeline/peoples.py`: first split, the century step, displacement,
  extinction, town mixes, `place_trait(name)`, `ruling_trait(name, kingdom)`.
- `history/pipeline/potential.py`: the potential of the difference.
- The rows of the table in their modules; the people terms of risings and unrest; the
  coalition in `pipeline/relations.py`; the house's people in `pipeline/houses.py`.
- The settings and salts registered; `tests/test_history_peoples.py`,
  `tests/test_history_coalition.py`.

### Gate

- **Same history:** a scenario of one people at 1.0 builds the reference with LW-H1's
  hashes. The report's separate world (west: reference homelands 1, 4, 6; east: 0, 7;
  south: 5, 2, 3), every trait at 1.0 and the rules that tell peoples apart on, gives
  every snapshot array the reference's hash except `share`, `region`, `ruling_people`
  and the towns' `peoples`.
- **Small world** (tests): shares sum to 1 on reached land after every step; with
  every trait at 1.0 a place's shares change only by movement and displacement; a
  conquest gives the conqueror `s + D (1 − s)`; a people under `EXTINCT` dies out once,
  and its land takes the others' first split or empties; a strict people holds nothing
  where its c is 0; a coalition member resists with the joined people of all members;
  each trait at 0.5 and at 2 moves its own figure the way section 4 of the report
  gives.
- **Reference world,** with the report's documents. The band is from two thirds to
  one and a half times the prototype's value, or, for a change, the same sign and from
  half to twice the prototype's change:

  | Document | Figure | Prototype |
  |---|---|---:|
  | separate world, each trait at 0.5 (west) and 2 (east) | the trait's own figures in the table of section 4 of the report | as there |
  | interleaved, every trait at 1.0 | people on mixed land in 3000 | 4.1 % |
  | | towns with a second people of a tenth or more in 3000 | 4.2 % |
  | | clients of another people that rise, against the overlord's own | 15.7 against 8.5 % a century |
  | | figures to keep outside the band of LW-B9 | none |
  | red at aggression 2 | coalitions a century, last 1,000 years | 3.9 |
  | | the aggressor's clients with the coalition, against without it | 332 against 507 |
  | one people, `COALITION_FROM` 0 | coalitions a century, last 1,000 years | 18.7 |
  | green of hard places | kingdoms; people in leagues; median height of capitals, on its first land | 441; 99.6 %; 421 m |
  | green ended by a pin in 2500 | reference people of land left empty in 3000 | 126 million |
  | herders, strict | reference people of land left empty in 3000 | 115 million |

### Leave out

Mixed descent; a people's own travel costs over ground (the reference people's hours
serve every people; a habitat changes only what the land carries); languages (LW-J9);
the parts of the scenario's traits table that LW-H0 did not test (economy's town share,
trade reach and recovery; seafaring's ports; openness toward other peoples, which the
stance matrix takes).
