# Track D: persons

Persons by formula, stored once shown
([ADR-0164](../../../adr/0164-persons-are-functions-of-place-and-time.md)). Numbers at
this level are declared defaults in the scenario, not fitted to Earth.
[Board](README.md#board)

## LW-D1: Temperament and reigns

- **After:** LW-B9, LW-D2 (its life table and person numbers).
- **Read:** [ADR-0160](../../../adr/0160-centuries-decades-refined-time-and-one-standard-calendar.md),
  [ADR-0163](../../../adr/0163-races-are-multipliers-on-the-fitted-rules.md),
  [ADR-0164](../../../adr/0164-persons-are-functions-of-place-and-time.md);
  [data model](../data-model.md) (identities, dates, the record, persons);
  [ruling houses](../../../research/2026-11-11-ruling-houses.md); LW-D2 below; the
  modules named in the table of settings a house scales.

### Temperament of a house

- Four traits act through a house: `aggression`, `loyalty`, `unity`, `zeal`. Trait t
  of house H is `h = T × exp(TEMPER_SPREAD × z)`, where
  `z = normal(H, 0, "temperament.<t>", seed)` and T is the trait of the house's people
  (1.0 until LW-H1; the world's one people until LW-H2).
- The house that holds the throne in a step's year acts for the whole century
  (ADR-0160). A setting S that trait t scales with exponent e (+1 or −1) is used for
  that kingdom as `S × T^e × exp(e × TEMPER_SPREAD × z − TEMPER_SPREAD² / 2)`. Over
  many houses the factor averages `T^e`, the people's own. When `TEMPER_SPREAD` is 0
  the factor is not computed and S is used as it is.
- A chance stays clipped to [0, 1] where the rule clips it now.

| Setting it scales | Trait | e | Whose house | Module |
|---|---|---:|---|---|
| odds of a raid (`RAID_RIVAL`, `RAID_NEUTRAL`) | aggression | +1 | the raider's | `pipeline/raids.py` |
| the people a taker needs before a kingdom yields (`YIELD`) | aggression | +1 | the kingdom that may yield | `pipeline/marches.py` |
| the chance that a client rises (the sum of `REVOLT` and `REVOLT_FAITH` terms) | loyalty | −1 | the client's | `pipeline/risings.py` |
| the chance that a union breaks at the fall of its house (`UNION_BREAKS`) | unity | −1 | the new house of the union's head | `pipeline/unions.py` |
| the faith factor of a raid on a court of another faith (√(zeal × zeal) of the two faiths) | zeal | +1 | the raider's | `pipeline/raids.py` |
| the chance that a client court takes its overlord's faith (`FAITH_LORD_TURNS`) | zeal | −1 | the client's | `pipeline/faith.py` |

- LW-H1 takes these rows unchanged for the race traits of the same names.
- The house's row, written by `pipeline/houses.py` when the house begins, gets
  `attrs.temperament`: the four values h, rounded to 0.01.

### Reigns

- Reign n (1, 2, …) of house H is held by the ruler with the number
  `ruler_number(H, n) = mix(mix(K) ⊕ n ⊕ D)`, K the key number of the house's
  identity and D the first eight bytes of SHA-256 of `ruler`; its identity is made
  from the number as LW-D2 makes a person's. Its draws take that number as key and
  year 0:
  - accession age `a = L × clip(REIGN_AGE × exp(REIGN_AGE_SPREAD × z), 1, 70)`
    (z: "reign.age"; L: lifespan of the house's people);
  - age at death, alive at a: `age_at_death_after(u, a)` of LW-D2's life table
    (u: "reign.death");
  - years to a violent death `−ln(u) / REIGN_KILLED` (u: "reign.killed") and to
    deposition `−ln(u) / REIGN_DEPOSED` (u: "reign.deposed");
  - the reign ends at the first of the three: `died`, `killed` or `deposed`.
- Reign 1 starts in the house's first year; each next reign starts where the one
  before ended. The reign that reaches the house's end ends there (`lost the throne`);
  a house that still rules in the build's last year has an open last reign. A ruler
  whose reign was cut lives to the drawn natural death.
- The draws depend on the house and n only, so a house that ends earlier keeps its
  earlier reigns.
- Reign boundaries are real years. As standard dates they have precision `day`, with
  day = 1 + ⌊fraction of the year × `days_per_year`⌋.
- A ruler is a person: born at the start minus a; of the house's people; a woman with
  the chance `RULER_WOMEN` (u: "reign.sex"); of the house as family; with the four
  traits `h × exp(PERSON_SPREAD × z)` (z: "person.<trait>"). No rule reads a ruler's
  traits (ADR-0160); notes do.

### In the record

- In the century a reign starts, the fact `set holds` with s the ruler, o the kingdom
  and `at` the start; in the century it ends, `end holds`. Nothing else is written
  for a ruler: `reigns.of_house` works the person out when a page, an export or a
  freeze asks (ADR-0164, decision 7).
- Every event with a kingdom among its participants gets one more participant,
  appended after the others, `{"id": <ruler>, "role": "ruler"}`:
  1. the kingdom: the first participant that is a kingdom;
  2. the house: a house among the participants (the new one of `house_began`, the
     fallen one of `house_fell`), else the kingdom's house at the date;
  3. the date: the event's start when its precision is `year` or `day`; at precision
     `century`, the middle of the years the house ruled in the event's century;
  4. the ruler: the reign of that house that covers the date; at the house's last
     date, its last reign.
- The ruler of any other kingdom at a date is `reigns.ruler_at(kingdom, date)`.

### Settings

In the group `persons` of `domain/settings.py`, set in the scenario's `settings`.

| Setting | Default | Where it comes from |
|---|---:|---|
| `TEMPER_SPREAD` | 0.3 | declared: one house in eleven is half again as warlike (or loyal, …) as its people, one in a hundred twice |
| `REIGN_AGE` | 32 | chosen with `REIGN_DEPOSED` so that the mean reign is near Eisner's 14.5 years (European monarchs, 600 to 1800) |
| `REIGN_AGE_SPREAD` | 0.4 | declared: one ruler in ten accedes before about 19, one in ten after 53 |
| `REIGN_KILLED` | 0.010 a year of reign | Eisner: ten murders per 1,000 years of reign |
| `REIGN_DEPOSED` | 0.015 a year of reign | chosen with `REIGN_AGE` |
| `RULER_WOMEN` | 0.15 | declared: queens regnant were few in medieval Europe; 0.5 for a world without that custom |

`PERSON_SPREAD` is LW-D2's. Eisner, M. (2011), Killing kings: patterns of regicide in
Europe, AD 600–1800, *British Journal of Criminology* 51; the mean reign of 14.5
years (standard deviation 13.2) as cited by Morris (2025, *Ex Historia*).

### Build

- `history/pipeline/temperament.py`: `TRAITS`; the table above as data;
  `temperament(house, people_traits, spread, seed) -> dict[str, float]`;
  `factor(house, trait, exponent, people_traits, spread, seed) -> float`.
- The six uses of `factor` in `pipeline/raids.py`, `marches.py`, `risings.py`,
  `unions.py` and `faith.py`; `attrs.temperament` in `pipeline/houses.py`.
- `history/pipeline/reigns.py`: `Reign` (number, ruler identity, born, start, end,
  how, open, age at death, people, sex, traits); `of_house(house, since, until,
  people, settings, seed) -> list[Reign]`; `ruler_at(kingdom, date)`;
  `ruler_number(house, n)`; `attach_rulers(events, ...)`; the `holds` facts of each
  century.
- The settings above and their salts registered.
- `tests/test_history_temperament.py`, `tests/test_history_reigns.py`.

### Gate

- **Spread 0:** with `TEMPER_SPREAD` 0 and every trait 1.0, every snapshot file of
  the reference world has the hash of the build without this package; events differ
  only by their `ruler` participants and facts only by `holds` of a throne.
- **Tiling:** on every house of the reference world reign 1 starts at the house's
  first year, each reign starts where the one before ended, and the last ends at the
  house's end or is open; only an open reign in the build's last year may be empty.
- **Same house, same rulers:** two builds give the same rulers; a house given an
  earlier end keeps every reign that ended before it.
- **Figures,** measured by the prototype on the 4,096 houses of the reference
  history (`artifacts/research-notes/living-world-persons/reigns.py`), all reigns
  tiled:

  | Figure | Prototype | Band for the port |
  |---|---:|---:|
  | Rulers per house (mean; median) | 10.8; 9 | 9 to 13 |
  | Years a reign lasts, all (mean; median) | 15.6; 12.4 | 14 to 17.5 |
  | Years a reign lasts, before the house's end cuts it (mean; sd) | 16.8; 13.3 | |
  | Reigns that end inside the house: died, killed, deposed | 57.5, 17.0, 25.5 % | killed 15 to 20 % |
  | Killed among rulers who died reigning | 22.8 % (Eisner 22 %) | |
  | Accession age (10th, 50th, 90th percentile) | 19.2, 32.0, 53.2 | |

- **Temperament:** over the reference world's houses the factor of every row averages
  within 0.02 of 1 (prototype 0.988 to 1.011) and the four draws are uncorrelated
  (|r| < 0.03; prototype 0.011).
- **Default spread:** both worlds keep every [figure to keep](../rules.md#figures-to-keep)
  within the band of LW-B9. If one leaves it, lower `TEMPER_SPREAD` in steps of 0.05
  until all are in, and write the value here and as the default.
- **Rulers in events:** every event with a kingdom participant has exactly one
  `ruler`, of the house chosen above, whose reign covers the chosen date.

### Leave out

Rulers who change history by themselves (LW-D4); regnal names and numbers; regencies
and wars of succession; `reign` events (LW-F1); kin of a house other than its rulers
(LW-D3).

## LW-D2: Residents, families and trades

- **After:** LW-A2 (the tables go into the resolved scenario), LW-A3.
- **Read:** [ADR-0164](../../../adr/0164-persons-are-functions-of-place-and-time.md);
  [data model](../data-model.md) (identities, the record, persons, snapshots);
  [scenario](../scenario.md) (races and peoples; offices, trades and notables);
  `domain/chance.py`; [tree instances](../../../research/2026-11-10-land-cover-and-tree-instances.md)
  (the same rule: a shorter list is a part of a longer one).

### Life

- The chance of dying at age x (years) is `a1·e^(−b1·x) + a2 + a3·e^(b3·x)` (Siler's
  form) with `LIFE_TABLE` a1 0.39, b1 1.0, a2 0.0115, a3 0.00025, b3 0.085. It gives a
  life expectancy at birth of 29.9 years; 77 % live to 1, 64 % to 5, 53 % to 20, and
  at 20 another 33 years on average; one in 1,000 reaches 89. Of the living, 65.8 %
  are 16 or older, 12.5 % under 5 and 7.4 % 60 or older.
- A person of a people with lifespan L dies at L times the age drawn from this table
  (the inverse of the survival curve on a 0.01-year grid), at most at 100 × L.
  `age_at_death_after(u, a)` draws it for someone alive at age a.
- `E = Σ S(a)` over whole ages 0 to 100 (30.41): the number alive per yearly birth.

### Size by year

- The size N(s) of a town in year s comes from the snapshots before and after:
  `N0 × (N1 / N0 / Π(1 − q))^f × Π(1 − q of the events up to s)`, with
  f = (s − s0) / 100 and the products over the century's events, so the next
  snapshot's size is met and each event drops the size in its year.
- A town not standing at the earlier snapshot stands from its founding or resettling
  year (that event's start, else the earlier snapshot's year plus one) at the later
  size. A town not standing at the later snapshot keeps the earlier size until its
  `abandoned` event (else the later snapshot) and is 0 from then.
- Events: an effect `town_damage` on the town removes half its share at once
  (q = share / 2); an effect `people` whose extent covers the town's place removes
  its share (q = share). Both act in the event's start year.

### Births, ranks and positions

- Births a year that keep the size: `R(s) = N(s) × Σ_k sh_k / (E × L_k)`, where sh_k
  is the share of people k at the town's place in the snapshot at or after s.
- Every birth year y has persons of rank 0, 1, 2, … Person (town, y, r) has the
  64-bit number `mix(mix(mix(K) ⊕ y) ⊕ r ⊕ D)`: `mix` is the SplitMix64 finaliser of
  `domain/chance.py`, K the town identity's key number in `chance`, D the first eight
  bytes of SHA-256 of `person`. Its identity is `person-` and twelve base32
  characters of the number's top 60 bits. Every draw of the person takes the number as
  key and year 0.
- People: the shares of births `b_k ∝ sh_k(y) / L_k` against u ("person.people").
  Sex: a woman when u < 0.5 ("person.sex"). Age at death as above
  ("person.death"). Traits: the four of LW-D1, `T_k × exp(PERSON_SPREAD × z)`
  ("person.<trait>").
- A person's position starts at `r + φ_y`, with
  φ_y = uniform(`mix(mix(K) ⊕ y)`, 0, "residents.offset"), so that whole ranks count
  R(y) on average.
- In each year s after y, each birth year starts with the bound R(s−1), and in this
  order:
  1. **Events of year s,** one after the other: every person not yet removed with a
     position under the bound is removed when
     uniform(`mix(number ⊕ E)`, s, "residents.event") < q, E the key number of the
     event's identity. Positions above a removed person move down by one for each;
     the bound falls by the number removed in that birth year. A removed person
     `died` with the chance `DIED_IN` of the event's kind, else `fled`
     (u: "residents.died").
  2. **The town shrank:** if R(s) is under the bound, persons with positions from R(s)
     to the bound `left`, and positions at or above the bound move down by the
     difference.
  3. **The town grew:** nobody moves; positions under R(s) are now in the town
     (newcomers of every age).
- These steps keep the order of positions within a birth year, so a person's place
  in the order never changes while it is in the town, and no one removed comes back.

### The list

- `residents(town, t, count=None)`: everyone born from `t − 100 × max L` to t who is
  not removed, whose position is under `R_list = min(count, N(t)) × Σ_k sh_k / (E × L_k)`
  (without count, N(t)), and who is alive at t by its own age at death. The order of
  the list is the order of positions.
- Ranks 0 to M − 1 of every birth year are followed, starting with
  `M = ⌈(R_list + 8) / Π(1 − q)⌉` over the events of the window. When a birth year has
  no followed person, still in the records, whose position at t is at least R_list, M
  is doubled and the list made again: every rank above such a person stands higher
  still. Work is arrays of birth years × followed ranks, one pass over the years.
- `fate(town, y, r)`: the year the person came (at birth when its position was under
  R(y)), and the year and how it left the list: `left`, `died` or `fled` with the
  event, or death of age.
- A person stored in a campaign wins over the formula (LW-G3); nothing here is
  written into a build.

### Lines, families and trades

- **Line.** At birth a person is born into a line: one trade, the nobility or the
  common line, drawn against u ("families.line") with the chances of the town's size
  and kinds in year y (before the town stood: those of its first standing year):
  nobility `p_n = min(0.5, households × NOBLE_PEOPLE / N(y))`; trade x
  `rate_x / 1000 / A × (1 − p_n)`, where A = 0.658 is the adults' share of the living
  (the same at every lifespan); the common line takes the rest.
- **Family.** Each line holds F families of each people in the town: the households
  for the nobility, else `max(1, round(N(y) × sh_k(y) × p_line / FAMILY_PEOPLE))`.
  The person's family is j = ⌊u × F⌋ (u: "families.family"). Its number is
  `mix(mix(mix(mix(K) ⊕ P) ⊕ G) ⊕ j ⊕ D)`, with P the key number of the people's
  identity, G the first eight bytes of SHA-256 of the line's id (`blacksmith`,
  `noble`, `common`) and D that of `family`; its identity is `family-` and the key of
  that number. A family recurs as long as children are born into its line in the
  town.
- **Trade.** From the age `ADULT_AGE × L`: a noble is `noble`; anyone else practises
  the line's trade with the chance `TRADE_KEEP` (u: "families.keep"), else a trade
  drawn against u ("families.own") with the chances `rate_x / 1000 / A` of the year it
  came of age, or a common occupation with the rest. The common line and a common draw
  give a common occupation by the shares of the town's class in that year
  (u: "families.common"). Younger persons are `child`.
- So the holders of a trade per thousand people follow the table, and about
  `TRADE_KEEP` of them come from that trade's families. The first holder of a trade
  in the list's order is the one a page names.
- **Kinds of a town in a year:** `port` (a tag of the town's row), `capital` (the
  capital of a kingdom in the snapshot), `stronghold` (a stronghold stands at the town
  in the snapshot). Size classes: village under 1,000; small town under 5,000; town
  under 25,000; city.
- **Noble households:** 0.3 for a village; per thousand people 0.5 in a small town,
  0.3 in a town, 0.25 in a city; three times as many in a capital; one more with a
  stronghold. A town has the whole part and one more when
  uniform(K, 0, "families.noble") is under the fraction, so a village has its manor
  house or not for good. LW-D3 names the head of each household.

### Tables

Written into the resolved scenario as `trades` and `notables`:

```json
{"trades": {"classes": [1000, 5000, 25000],
  "rows": [{"id": "blacksmith", "per_thousand": [3.0, 1.5, 0.5, 0.17], "kinds": {"stronghold": 1.5}},
           {"id": "shipwright", "per_thousand": [0.5, 0.5, 0.4, 0.3], "only": "port"}],
  "common": [{"id": "farmer", "share": [0.80, 0.45, 0.15, 0.03]}]},
 "notables": {"village": 0.3, "per_thousand": [0.0, 0.5, 0.3, 0.25],
              "capital": 3.0, "stronghold": 1.0}}
```

Holders per thousand people. The city column is the count of taxpayers of the trade
in the Paris tax roll of 1292 divided by 200 (Paris of about 200,000), as listed by
Gies and Gies, *Life in a Medieval City* (1969), after Géraud's edition
(*Paris sous Philippe-le-Bel*, 1837). The other columns are declared: a village of
about 300 (the median town of the reference history) has a smith, a miller, an
alehouse and a weaver, and basic trades thin towards the city's rate while trades of
luxury and of the market appear with size.

| Trade | Village | Small town | Town | City | Source of the city column; kinds |
|---|---:|---:|---:|---:|---|
| blacksmith | 3.0 | 1.5 | 0.5 | 0.17 | Paris 34; stronghold ×1.5 |
| miller | 3.0 | 1.0 | 0.3 | 0.1 | declared |
| carpenter | 1.5 | 1.0 | 0.6 | 0.48 | Paris 95 |
| mason | 0.5 | 0.5 | 0.5 | 0.52 | Paris 104 |
| plasterer | 0 | 0.1 | 0.15 | 0.18 | Paris 36 |
| roofer | 0.3 | 0.2 | 0.15 | 0.14 | Paris 28 |
| weaver | 2.0 | 1.0 | 0.6 | 0.43 | Paris 86 |
| tailor | 0.5 | 0.8 | 1.0 | 0.99 | Paris 197 |
| shoemaker | 1.0 | 1.5 | 1.8 | 1.83 | Paris 366 |
| tanner | 0.3 | 0.3 | 0.2 | 0.12 | Paris 24 |
| furrier | 0 | 0.3 | 0.7 | 1.07 | Paris 214; capital ×1.5 |
| glover | 0 | 0.05 | 0.1 | 0.11 | Paris 21 |
| saddler | 0 | 0.2 | 0.3 | 0.38 | Paris 51 saddlers and 24 harness makers; stronghold ×1.5 |
| hatter | 0 | 0 | 0.2 | 0.27 | Paris 54 |
| purse maker | 0 | 0 | 0.15 | 0.23 | Paris 45 |
| scabbard maker | 0 | 0 | 0.15 | 0.29 | Paris 58 |
| cutler | 0 | 0.05 | 0.1 | 0.11 | Paris 22 |
| locksmith | 0 | 0.05 | 0.1 | 0.14 | Paris 27 |
| armourer | 0 | 0.05 | 0.1 | 0.1 | declared; capital ×2, stronghold ×3 |
| goldsmith | 0 | 0 | 0.3 | 0.66 | Paris 131 jewellers; capital ×2 |
| baker | 1.0 | 0.6 | 0.4 | 0.31 | Paris 62 |
| pastrycook | 0 | 0.2 | 0.4 | 0.53 | Paris 106 |
| butcher | 1.0 | 0.7 | 0.5 | 0.47 | Paris 51 poulterers and 42 butchers |
| fishmonger | 0 | 0.2 | 0.2 | 0.21 | Paris 41; port ×3 |
| brewer | 1.5 | 0.6 | 0.3 | 0.19 | Paris 37 beer sellers |
| wine seller | 0 | 0.2 | 0.28 | 0.28 | Paris 56 |
| cook | 1.0 | 0.8 | 0.7 | 0.65 | Paris 130 cooks and taverners |
| innkeeper | 0 | 0.3 | 0.2 | 0.12 | Paris 24; port ×2 |
| cooper | 0.5 | 0.4 | 0.35 | 0.35 | Paris 70; port ×1.5 |
| potter | 1.0 | 0.5 | 0.2 | 0.1 | declared |
| chandler | 0 | 0.3 | 0.35 | 0.36 | Paris 71 |
| oil merchant | 0 | 0.1 | 0.15 | 0.22 | Paris 43 |
| spice merchant | 0 | 0 | 0.1 | 0.18 | Paris 35; capital ×1.5 |
| mercer | 0 | 0.2 | 0.35 | 0.35 | Paris 70; capital ×1.5 |
| merchant | 0 | 0.3 | 0.5 | 0.5 | declared |
| old-clothes dealer | 0 | 0.2 | 0.5 | 0.61 | Paris 121 |
| wood seller | 0.3 | 0.2 | 0.1 | 0.11 | Paris 21 |
| barber | 0.3 | 0.6 | 0.75 | 0.76 | Paris 151 |
| bath keeper | 0 | 0.1 | 0.13 | 0.13 | Paris 26 |
| physician | 0 | 0 | 0.1 | 0.15 | Paris 29; capital ×1.5 |
| healer | 1.0 | 0.3 | 0.1 | 0 | declared |
| scribe | 0 | 0.05 | 0.1 | 0.12 | Paris 24 copyists; capital ×2 |
| painter | 0 | 0 | 0.1 | 0.17 | Paris 33; capital ×1.5 |
| laundress | 0 | 0.1 | 0.15 | 0.22 | Paris 43 |
| water carrier | 0 | 0 | 0.2 | 0.29 | Paris 58 |
| porter | 0 | 0.1 | 0.2 | 0.21 | Paris 42 |
| rope maker | 0 | 0.1 | 0.13 | 0.13 | Paris 26; port ×3 |
| shipwright | 0.5 | 0.5 | 0.4 | 0.3 | declared; ports only |
| shipmaster | 0.5 | 0.5 | 0.5 | 0.5 | declared; ports only |
| sailor | 8.0 | 6.0 | 5.0 | 5.0 | declared; ports only |
| fisher | 5.0 | 3.0 | 2.0 | 1.0 | declared; ports only |

| Common occupation, share of the other adults | Village | Small town | Town | City |
|---|---:|---:|---:|---:|
| farmer | 0.80 | 0.45 | 0.15 | 0.03 |
| labourer | 0.10 | 0.30 | 0.45 | 0.50 |
| servant | 0.10 | 0.25 | 0.40 | 0.47 |

Declared. Noble households of eight make 0.2 to 0.8 % of a town's people noble (0.6 %
in a capital city, 1.2 % in a small capital), under the 1 to 2 % commonly given for
medieval France and England, where most nobles lived on the land.

### Settings

In the group `persons` of `domain/settings.py`, set in the scenario's `settings`.

| Setting | Default | Where it comes from |
|---|---:|---|
| `LIFE_TABLE` | a1 0.39, b1 1.0, a2 0.0115, a3 0.00025, b3 0.085 | Siler's form (Siler 1979; fitted to model life tables by Gage and Dyke 1986); values chosen for a life expectancy at birth of 30, the level-5 West table of Coale and Demeny |
| `ADULT_AGE` | 16 | declared |
| `PERSON_SPREAD` | 0.3 | declared, as `TEMPER_SPREAD` |
| `FAMILY_PEOPLE` | 25 | declared: about five households of five |
| `TRADE_KEEP` | 0.7 | declared: most children of a craft stayed in it |
| `NOBLE_PEOPLE` | 8 | declared: the kin of a noble household |
| `DIED_IN` | `pestilence`, `drought`, `cold_spell` 1.0; `eruption`, `earthquake`, `sea_wave` 0.8; any other kind 0.5 | declared |

### Build

- `history/domain/chance.py` (LW-A1's file): `uniform_many`, `normal_many` over
  numpy arrays of integer keys, equal to `uniform` and `normal` for each key; `mix`
  and the key number of an identity made public.
- `history/domain/persons.py`: `Person` (identity, town, born, rank, people, sex,
  family, line, trade, age at death, traits), `Fate`, `person_number`, `family_number`,
  the key of a number.
- `history/pipeline/lifetable.py`: the table, `survival`, `age_at_death`,
  `age_at_death_after`, `E`, the adults' share.
- `history/pipeline/residents.py`: `TownHistory` (snapshot years, sizes, founding,
  resettling and abandonment years, events with their year, q and kind, shares of
  peoples, kinds by snapshot), `size_path`, `births_threshold`, `residents`, `fate`.
- `history/pipeline/trades.py`: the default tables and their checks (four values per
  row, none negative; common shares that sum to 1 in each class; kinds only `port`,
  `capital`, `stronghold`), lines, families, trades and noble households; the
  defaults written into the resolved scenario.
- `history/application/people.py`: a town's `TownHistory` from a build's snapshots and
  record; the listing.
- `map-maker history people BUILD TOWN YEAR [--count N]`: one row per resident in the
  list's order: identity, name (given and family name by LW-C1 when it is done, else
  the identities), people, sex, age, family, trade; then the count and the town's
  size. N is capped at the size.
- The settings above, their salts, the `trades` and `notables` shapes in
  `schemas/history/scenario-v1.schema.json`.
- `tests/test_history_residents.py`, `tests/test_history_trades.py`.

### Gate

On `TownHistory` values made in the tests: a village of 300 standing 1,000 years; a
town growing from 300 to 30,000; a town of 20,000 that halves and regrows; a city of
200,000 with three sacks and two pestilences; the same with three peoples, one of
lifespan 2.5, whose shares drift. Figures in parentheses are the prototype's on towns of
the reference history (`artifacts/research-notes/living-world-persons/`).

- **Shorter in longer:** lists of 20, 200, 2,000 and 10,000 at one date are each a
  part of the next and of the whole list (all held for a town of 16,177).
- **Same person:** listed every 10 years over a whole history, a person in two lists
  has the same attributes in both; one missing from the next list while alive by its
  own age has a recorded removal (`left`, or the event); nobody removed comes back
  (four towns, 796 pairs of years, 3.47 million persons in both lists of a pair: no
  difference, none missing without a cause, none came back).
- **Count:** over at least 400 town-years the mean of listed / N(t) is within 1 % of
  1, and 95 % lie within 2√N + 2 of N (400 town-years with a median size of 308:
  mean 0.997, (listed − N)/√N with mean −0.09, sd 0.74 and 95 % within 1.44; towns of
  5,000 and more within 1.6 %).
- **Peoples:** each people's share of the list is within 3 standard errors of the
  town's share (worst 1.98 in four lists of 2,161 to 20,049).
- **Events:** the persons a sack removes are spread over the order: their median
  position lies between 0.35 and 0.65 of the bound (a sack of 15 % in a town of 7,207:
  1,079 removed, median at 0.48).
- **Speed:** a town of 20,000 with families and trades under one second (16,036 in
  0.07 s; the list alone 0.03 s, with three peoples 0.09 s); `--count 20000` in a city
  of 1.76 million under one second (0.03 s; its whole list of 1.76 million 5.5 s).
- **Trades,** pooled over towns of each class: per trade (listed − expected)/√expected
  within ±3.5 and with a spread under 1.4; the holders from their own line within 0.05
  of `TRADE_KEEP` (village, small town, town, city: 98, 508, 1,535, 6,604 holders for
  84, 536, 1,529, 6,617 expected; spread 1.22, 0.87, 0.84, 0.96; largest 3.13; from
  their own line 0.67, 0.72, 0.71, 0.69).
- **Families:** in a town that did not shrink, at least 75 % of the families of a year
  had living members 60 years before (0.81, 0.91, 0.92, 0.96 by class; median family
  of 16 to 25 living members).
- **Noble households:** households with a living member equal the table's count
  within one per town (4 of 4, 12 of 12, 31 of 30, 104 of 104 pooled).

### Leave out

Persons who move between towns; households and kinship beyond the family name;
offices and notables (LW-D3); names beyond LW-C1's given and family name.

## LW-D3: Offices and notables

- **After:** LW-D2.
- **Read:** [scenario, offices](../scenario.md#offices-trades-and-notables).
- **Build:** `pipeline/offices.py`: which offices a town has at a date from the
  table's conditions; holders in sequence with tenures; hereditary offices inside a
  family; notables from the record (kin of the ruling house in a capital, heirs of a
  fallen house in their old capital, hostages of a client at the overlord's court),
  by formula, and from the scenario; a few generated lines per person from traits and
  the events of the tenure. Default table: lord or council head, master of coin,
  judge, garrison commander, harbour master, market warden, priests by rank.
- **Gate:** an office exists exactly when its condition holds; tenures tile the
  years; a person set by hand is the one listed; a town's page shows its offices,
  leading trades and notables for the page's date.
- **Leave out:** town maps of where they live (LW-I8).

## LW-D4: Great persons

- **After:** LW-D1, LW-E1.
- **Read:** [scenario, great persons](../scenario.md#great-persons).
- **Build:** the event kind `great_person` with a lifetime and levers; a seeded
  schedule of a few per century placed by people and size of kingdom, written into
  the resolved scenario, off by default until the owner turns it on.
- **Gate:** a conqueror set by hand raises his kingdom's strength for his reign only;
  the schedule is the same on every build; with the schedule off the history is the
  reference.
- **Leave out:** fitting how often great persons arise.
