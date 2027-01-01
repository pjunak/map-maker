# ADR-0163: Races are multipliers on the fitted rules; each place holds shares of them

- Status: accepted (planned, LW-H1 and LW-H2; not implemented: a build refuses traits
  other than 1 and more than one people). The prototype round for decisions 4 to 7 is
  done (LW-H0,
  [several races in one history](../research/living-world/2026-11-19-several-races-in-one-history.md)).
- Date: 2026-11-18
- Evidence: [civilization on the planet mesh](../research/living-world/2026-11-10-civilization-on-the-planet-mesh.md)
  (several peoples by density, once); every later report ran one people.
- Plan: [scenario, races](../strategy/living-world/scenario.md#races-and-peoples), track H.

## Context

The owner wants any number of races with characteristics such as aggression, loyalty,
separatism and skill in economy, set by hand or generated. A race sets the average;
individuals vary around it. Some races keep to small settlements in hard places, some
build giant kingdoms, some expand until their neighbours unite against them; a race
may prefer or keep to a kind of land, and may die out. The rules of the prototype are
fitted to Earth with one people.

## Decision

1. A race has ten **traits**: aggression, loyalty, separatism, unity, economy,
   seafaring, lifespan and fertility, zeal, openness, habitat. Each trait multiplies
   named settings of the rules. A trait of 1.0 is the fitted behaviour, so a world of
   one average race reproduces the reference history. That is a test.
2. A **people** is a group within a race that may override any value. By default a
   race has one people. Two human cultures are two peoples of one race.
3. Habitat is a range of comfort in temperature and moisture and a cost per kind of
   ground. A strict habitat is not left; a loose one thins out.
4. Every place holds a share of each people. A kingdom's ruling people is that of its
   house, and its rules read the ruler's traits. Subjects of another people rise more
   often, as subjects of another faith do.
5. Shares change by growth on fitting land, movement along trade and displacement at
   conquest. Races stay distinct; there is no mixed descent in the first version.
6. Extinction is an outcome with its own event, and can be set or forbidden by hand.
7. Neighbours of a crown that keeps taking land by force ally against it.

## Alternatives considered

- **A set of rules per race:** no baseline to test against, and no Earth figure for
  any of it.
- **Race as a label on towns:** changes nothing the map shows.

## Consequences

- Traits of one race can ship with the engine (package LW-H1): they only scale
  settings that exist.
- Decisions 4 to 7 have no Earth figure to fit. They are declared departures, tested
  for direction, size and repeatability in a prototype round before implementation.
- Rules read a house's own temperament, drawn around these averages (ADR-0164).

## Refinements

2026-11-19, from the design of persons (LW-D1):

- Decision 1 holds when houses draw no temperament of their own (a spread of 0). With
  a spread, a house's factor is its deviation only; the people's trait comes in once.
- "The ruler's traits" in decision 4 are the house's: no rule reads a single ruler
  (ADR-0160).
