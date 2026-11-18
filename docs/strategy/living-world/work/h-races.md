# Track H: races

Races and peoples with traits
([ADR-0163](../../../adr/0163-races-are-multipliers-on-the-fitted-rules.md)).
[Board](README.md#board) · [scenario, races](../scenario.md#races-and-peoples)

## LW-H0: Several races in one history

- **Status:** research first. A round on the prototype with a dated report.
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

- **Status:** blocked by LW-H0.
- **After:** LW-H0, LW-H1.
- **Build:** what the report of LW-H0 specifies: shares per place in the snapshot,
  the ruling people of a kingdom, the coalition, displacement, extinction with the
  event `died_out`, a relations matrix between peoples.
- **Gate:** the report's measures as tests on a small world and as figures on the
  reference world; one people reproduces LW-H1.
- **Leave out:** mixed descent.
