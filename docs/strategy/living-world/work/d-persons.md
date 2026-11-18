# Track D: persons

Persons by formula, stored once shown
([ADR-0164](../../../adr/0164-persons-are-functions-of-place-and-time.md)). Numbers at
this level are declared defaults in the scenario, not fitted to Earth.
[Board](README.md#board)

## LW-D1: Temperament and reigns

- **Status:** design first.
- **After:** LW-B4.
- **Settle:**
  - how a house's temperament is drawn around its people's traits (spread, which
    traits) and which settings it scales for the century;
  - how a house's years are split into reigns (lengths by the people's lifespan, the
    first and last reign cut by the house's dates);
  - that the reference history is unchanged when the spread is 0.
- **Build:** `pipeline/temperament.py`, `pipeline/reigns.py`; persons with a `holds`
  fact for the throne; the ruler of an event's year as its participant with the role
  `ruler`.
- **Gate:** spread 0 reproduces the history; reigns tile a house's years without gap
  or overlap; the same house gives the same rulers.
- **Leave out:** rulers who change history by themselves (LW-D4).

## LW-D2: Residents, families and trades

- **Status:** design first.
- **After:** LW-A3.
- **Settle:**
  - the formula `person(town, birth year, rank)`: how many are born in a town in a
    year for its size, how lifespans are drawn, how rank thins the list when the town
    shrinks, and how an event (a sack, a pestilence) picks who dies;
  - families: how many per town, how a child gets one, how a trade stays in one;
  - the table of trades per thousand people by kind and size of town.
- **Build:** `pipeline/residents.py`; `map-maker history people BUILD TOWN YEAR
  [--count N]` lists residents with people, family, trade and age.
- **Gate:** the list of a year is a part of the list at a larger size; a person
  alive in two years is the same person; the count follows the town's size within a
  stated error; shares of peoples follow the town's shares; a list of 20,000 takes
  under a second.
- **Leave out:** persons who move between towns; households and kinship beyond the
  family name.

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
