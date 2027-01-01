# ADR-0164: Persons are functions of place and time, stored once shown

- Status: accepted (residents, families and trades are implemented, LW-D2; reigns,
  offices and great persons are planned)
- Date: 2026-11-18
- Evidence: [ruling houses](../research/living-world/2026-11-11-ruling-houses.md),
  [land cover and tree instances](../research/living-world/2026-11-10-land-cover-and-tree-instances.md)
  (the same method for trees).
- Plan: [data model, persons](../strategy/living-world/data-model.md#persons), track D.

## Context

The owner wants individuals to matter, the people of every town listed with their
race, and named holders of the important roles: lord, master of coin, judge, priests
where the faith has them, the blacksmith, shop owners, and notable persons such as
high nobility who hold no office and are there at that time. The world holds hundreds
of millions of people over three thousand years; none can be stored.

## Decision

1. Every ruling house draws its **temperament** around the average of its people, by a
   hash of the house. The house acts for the century (ADR-0160).
2. **Rulers** are reigns inside a house, worked out by formula. A major event names
   the ruler of its year as protagonist.
3. A **resident** is a function of town, year of birth and rank. The list of a town
   in a year is everyone alive whose rank is under the town's size, so a shorter list
   is always a part of a longer one. Race comes from the town's shares, the name from
   the people, the trade from what the town is.
4. Persons belong to **families** that recur in a town.
5. **Offices** are a table in the scenario: a condition (a capital, a port, a size, a
   faith with clergy, a kingdom with courts of law), a title per people, a count and a
   way of succession. **Notables** without office come from the record (kin of a
   house, heirs of a fallen one, hostages of a client), from a formula by size and
   kind of town, or from the owner. Every stay in a town has dates.
6. **Great persons** (a conqueror, a prophet, a saint) are records with a lifetime
   and levers, set by hand or drawn from a seeded schedule.
7. Nothing of this is stored until it is shown, frozen or edited. A stored person
   then wins over the formula (ADR-0167).
8. Numbers at this level (trades per thousand people, nobles per town) are declared
   defaults, not measured against Earth.

## Alternatives considered

- **Simulate every ruler:** needs a step of a generation and a refit of every rate.
- **Store every resident:** hundreds of millions of rows that nobody reads.

## Consequences

- Any town at any year can be opened and gives the same people.
- An event thins a list by rank, so a person's note can say they died in a sack.
- A person lives in one town in the first version; office holders move with a court.

## Refinements

2026-11-19, from the design of persons (LW-D1, LW-D2):

- Decision 3: a person is on a town's list while their position, the rank less those
  removed below it, is under the births that keep the town's size. A rank alone would
  bring the dead back when a town regrows.
- A fact may name a person who has no stored row; the person is worked out from the
  identity.

2027-01-01, from the record of what the players were told (LW-G3):

- The births follow the town's size, and that follows the build's events between two
  snapshots. What a campaign moves or cancels counts only from its day on and fades until
  the next snapshot, so a change of the days ahead changes nobody who lives today.
