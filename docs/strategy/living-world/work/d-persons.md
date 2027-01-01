# Track D: persons

Persons by formula, stored once shown
([ADR-0164](../../../adr/0164-persons-are-functions-of-place-and-time.md)). Numbers at
this level are declared defaults in the scenario, not fitted to Earth.
[Board](README.md#board)

## LW-D1: Temperament and reigns

- **Checked 2027-01-01:** right, with three additions since it was written. Each new member of
  the step goes into `WRITERS` of `tests/test_history_step_order.py`. Rows are dated twice in
  a century, so `attach_rulers` runs after the last dating. Pages, the player version and a
  campaign must not tell a `holds` fact or a `ruler` of a day still to come.
- **After:** nothing open. It uses the life table, the person numbers and the stage seed
  `history.persons` of the residents (`pipeline/lifetable.py`, `domain/persons.py`).
- **Read:**
  [ADR-0160](../../../adr/0160-centuries-decades-refined-time-and-one-standard-calendar.md),
  [ADR-0163](../../../adr/0163-races-are-multipliers-on-the-fitted-rules.md),
  [ADR-0164](../../../adr/0164-persons-are-functions-of-place-and-time.md);
  [data model](../data-model.md) (identities, dates, the record, persons);
  [ruling houses](../../../research/living-world/2026-11-11-ruling-houses.md);
  `pipeline/residents.py`; the modules named in the table of settings a house scales.

### Temperament of a house

- Four traits act through a house: `aggression`, `loyalty`, `unity`, `zeal`. For each
  trait t of house H, `z = normal(H, 0, "temperament.<t>", seed)` with the seed of
  the residents. The house's value is `h = T × exp(TEMPER_SPREAD × z − TEMPER_SPREAD² / 2)`,
  where T is the trait of the house's people (1.0 until LW-H1; the world's one people
  until LW-H2), so houses average their people's value.
- The house that holds the throne in a step's year acts for the whole century
  (ADR-0160). A setting S that trait t scales with exponent e (+1 or −1), already
  resolved for the place and people (LW-H1 applies the race traits there, with the same
  exponents), is used for that kingdom as
  `S × exp(e × TEMPER_SPREAD × z − TEMPER_SPREAD² / 2)`. The factor carries only the
  house's departure from its people and averages 1 over many houses. When
  `TEMPER_SPREAD` is 0 the factor is 1 whatever the traits, so it is not computed and
  the resolved S is used as it is.
- A chance stays clipped to [0, 1] where the rule clips it now.

| Setting it scales | Trait | e | Whose house | Module |
|---|---|---:|---|---|
| odds of a raid (`RAID_RIVAL`, `RAID_NEUTRAL`) | aggression | +1 | the raider's | `pipeline/raids.py` |
| the people a taker needs before a kingdom yields (`YIELD`) | aggression | +1 | the kingdom that may yield | `pipeline/marches.py` |
| the chance that a client rises (the sum of `REVOLT` and `REVOLT_FAITH` terms) | loyalty | −1 | the client's | `pipeline/risings.py` |
| the chance that a union breaks at the fall of its house (`UNION_BREAKS`) | unity | −1 | the new house of the union's head | `pipeline/unions.py` |
| the faith factor of a raid on a court of another faith (√(zeal × zeal) of the two faiths) | zeal | +1 | the raider's | `pipeline/raids.py` |
| the chance that a client court takes its overlord's faith (`FAITH_LORD_TURNS`) | zeal | −1 | the client's | `pipeline/faith.py` |

- LW-H1 scales the same settings by the race traits of the same names with the same
  exponents.
- The house's row, written by `pipeline/houses.py` when the house begins, gets four
  attributes `temperament_aggression`, `temperament_loyalty`, `temperament_unity` and
  `temperament_zeal`: the values h, rounded to 0.01.

### Reigns

- A house's years are those of the snapshot: its first year `since` and, once it has
  ended, its end year `until` (whole years; the year of `house_fell` or of its
  kingdom's end). As real years the house rules from `since` to `until`.
- Reign n (1, 2, …) of house H is held by the ruler with the number
  `ruler_number(H, n) = mix(mix(K) ⊕ n ⊕ D)`, K the key number of the house's
  identity and D the first eight bytes of SHA-256 of `ruler`; its identity is made
  from the number as a person's is made. Its draws take that number as key and
  year 0:
  - accession age `a = L × clip(REIGN_AGE × exp(REIGN_AGE_SPREAD × z), 1, 70)`
    (z: "reign.age"; L: lifespan of the house's people);
  - age at death: `L × age_at_death_after(u, a / L)` with the residents' life table
    (u: "reign.death");
  - years to a violent death `−ln(u) / REIGN_KILLED` (u: "reign.killed") and to
    deposition `−ln(u) / REIGN_DEPOSED` (u: "reign.deposed");
  - the reign ends at the first of the three: `died`, `killed` or `deposed`.
- Reign 1 starts at `since`; each next reign starts where the one before ended. The
  reign that reaches `until` ends there (`lost the throne`). A house that still rules
  in the build's last year has an open last reign. A house that begins and ends in one
  year has one empty reign.
- A deposed ruler, or one whose house ended, lives on to the drawn natural death; a
  killed ruler dies at the reign's end.
- The draws depend on the house and n only, so a house that ends earlier keeps its
  earlier reigns.
- Reign boundaries are real years. As standard dates they have precision `day`, with
  day = 1 + ⌊fraction of the year × `days_per_year`⌋.
- A ruler is a person: born at the start minus a; of the house's people; a woman with
  the chance `RULER_WOMEN` (u: "reign.sex"); of the house as family; with the four
  traits `h × exp(PERSON_SPREAD × z − PERSON_SPREAD² / 2)` (z: "person.<trait>"). No
  rule reads a ruler's traits (ADR-0160); notes do.

### In the record

- In the century a reign starts, the fact `set holds` with s the ruler, o the kingdom
  and `at` the start; in the century it ends, `end holds`. Nothing else is written
  for a ruler: `reigns.of_house` works the person out when a page, an export or a
  freeze asks (ADR-0164, decision 7).
- `attach_rulers` runs last in the step, when every event of the century is written
  and the century's house years are known. Every generated event with a kingdom among
  its participants gets one more participant, appended after the others,
  `{"id": <ruler>, "role": "ruler"}`. Authored and stored events get none.
  1. the kingdom: the first participant that is a kingdom;
  2. the date, as a real year: `start.year + 0.5` at precision `century` or `year`
     (a century event's year is a placement; data model, dates); `⌊year / 10⌋ × 10 + 5.5`
     at precision `decade`; `start.year + (day − 0.5) / days_per_year` at precision
     `day`;
  3. the house: a house among the participants (the new one of `house_began`, the
     fallen one of `house_fell`) when the date's year lies within its years, its end
     year included; else the house that ruled the kingdom in that year by the
     snapshot's house years. A kingdom with no house in that year gets no ruler;
  4. the ruler: the reign of that house that covers the date; a date after its last
     reign gives the last, so `house_fell` names the last ruler of the fallen house.
- The ruler of any other kingdom at a date is `reigns.ruler_at(kingdom, date)`.

### Settings

In the group `persons` of `domain/settings.py`, set in the scenario's `settings`.

| Setting | Default | Where it comes from |
|---|---:|---|
| `TEMPER_SPREAD` | 0.3 | declared: one house in fifteen is half again as warlike (or loyal, …) as its people, one in nine two thirds as much or less |
| `REIGN_AGE` | 32 | chosen with `REIGN_DEPOSED` so that the mean reign is near Eisner's 14.5 years (European monarchs, 600 to 1800) |
| `REIGN_AGE_SPREAD` | 0.4 | declared: one ruler in ten accedes before about 19, one in ten after 53 |
| `REIGN_KILLED` | 0.010 a year of reign | Eisner: ten murders per 1,000 years of reign |
| `REIGN_DEPOSED` | 0.015 a year of reign | chosen with `REIGN_AGE` |
| `RULER_WOMEN` | 0.15 | declared: queens regnant were few in medieval Europe; 0.5 for a world without that custom |

`PERSON_SPREAD` is the residents'. Eisner, M. (2011), Killing kings: patterns of regicide in
Europe, AD 600–1800, *British Journal of Criminology* 51; the mean reign of 14.5
years (standard deviation 13.2) as cited by Morris (2025, *Ex Historia*).

### Build

- `history/pipeline/temperament.py`: `TRAITS`; the table above as data;
  `temperament(house, people_traits, spread, seed) -> dict[str, float]`;
  `factor(house, trait, exponent, spread, seed) -> float`.
- The six uses of `factor` in `pipeline/raids.py`, `marches.py`, `risings.py`,
  `unions.py` and `faith.py`; the four temperament attributes in
  `pipeline/houses.py`.
- `history/pipeline/reigns.py`: `Reign` (number, ruler identity, born, start, end,
  how, open, age at death, people, sex, traits); `of_house(house, since, until,
  people, settings, seed) -> list[Reign]`; `ruler_at(kingdom, date)`;
  `ruler_number(house, n)`; `attach_rulers(events, ...)`, last in the step; the
  `holds` facts of each century.
- The settings above and their salts registered.
- `tests/test_history_temperament.py`, `tests/test_history_reigns.py`.

### Gate

- **Spread 0:** with `TEMPER_SPREAD` 0 and every trait 1.0, every snapshot file of
  the reference world has the hash of the build without this package; entities differ
  only by the four temperament attributes of houses, events only by their `ruler`
  participants and facts only by `holds` of a throne.
- **Tiling:** on every house of the reference world reign 1 starts at `since`, each
  reign starts where the one before ended, and the last ends at `until` or is open;
  only the one reign of a house of zero length, or an open reign in the build's last
  year, may be empty.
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
- **Default spread:** before its run the package names the figures temperament may
  move and which way (wars, unions, risings, kingdoms that grow or lose). The
  [figures report](../../../../benchmarks/history_reference/README.md#the-figures-report) of
  this package against the commit before it shows them. Where one of those named figures
  moves against the direction named, with its differences by seed all of one sign, lower
  `TEMPER_SPREAD` in steps of 0.05 and run the report again; write the value here and as the
  default. With three seeds a figure that does not move falls against its direction on all
  three one time in eight, so a lowered value stays only when the report after it no longer
  shows that figure against its direction; otherwise the value before is restored and the
  figure explained. A shift of another figure is explained in the commit, as for every
  package.
- **Rulers in events:** every generated event with a kingdom participant that had a
  house in the event's year has exactly one `ruler`, of the house chosen above, whose
  reign covers the date or is the house's last; no other event has one.

### Leave out

Rulers who change history by themselves (LW-D4); regnal names and numbers; regencies
and wars of succession; `reign` events (LW-F1); kin of a house other than its rulers
(LW-D3).

## LW-D3: Offices and notables

- **Checked 2027-01-01:** to complete first. Cards of local events already fill six offices by a
  rule of their own (`OFFICES` in `domain/cards.py`, `pipeline/card_words.py`), and a town
  must not have two reeves: one of the two takes over the other. A resident the players were
  shown (`shown.jsonl`) must keep its place and get a page for the game master. The design
  settles here whether it is copied into the campaign as a `stored` row, because LW-G3 waits
  for this package. The `offices` key
  is read and checked, and no rule uses it.
- **After:** nothing open.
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

- **Checked 2027-01-01:** right, and waits.
- **Status:** postponed until offices (LW-D3) and reigns (LW-D1) are read in play.
  **After:** LW-D1.
- **Read:** [scenario, great persons](../scenario.md#great-persons).
- **Build:** the event kind `great_person` with a lifetime and levers; a seeded
  schedule of a few per century placed by people and size of kingdom, written into
  the resolved scenario, off by default until the owner turns it on.
- **Gate:** a conqueror set by hand raises his kingdom's strength for his reign only;
  the schedule is the same on every build; with the schedule off the history is the
  reference.
- **Leave out:** fitting how often great persons arise.
