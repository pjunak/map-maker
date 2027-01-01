# ADR-0157: A generated history is a scenario build beside the planet build

- Status: accepted (implemented: `map-maker history build`; packages LW-A2, LW-A3 and
  LW-B9c)
- Date: 2026-11-18
- Evidence: [synthesis](../research/living-world/2026-11-10-vegetation-and-civilization-synthesis.md),
  [realms first](../research/living-world/2026-11-10-realms-first.md),
  [open decisions](../research/living-world/2026-11-10-living-world-open-decisions.md).
- Plan: [living world](../strategy/living-world/README.md), tracks A and B.

## Context

The planet build holds relief, climate, rivers and lakes, and no people. A research
track (2026-11-10 to 2026-11-18) prototyped peoples, towns, kingdoms and three
thousand years of history on the planet mesh, fitted to Earth data. The world-context
contract already says that human land use is authored, or a generated scenario marked
as a hypothesis that is never part of the planet build. The owner wants the result for
tabletop play: a game master sees everything, players a limited version.

## Decision

1. An authored **scenario** and one planet build give a **history build**: a separate
   derived build in its own new directory, with its manifest written last. Its identity
   is the planet build, the scenario, the master seed and the algorithm identifiers.
2. A history build never changes the planet build and feeds nothing back into relief,
   climate or rivers. Land cover takes clearance from it once (ADR-0168).
3. A history build belongs to one planet build: towns and kingdoms differ between
   meshes of the same world.
4. Everything in it is a hypothesis: plausible, not real.
5. Code lives in a new package `src/map_maker/history/` with the layers `domain`,
   `pipeline`, `adapters` and `application` and its own `AGENTS.md`. It may import
   `map_maker.terrain`; terrain never imports it. Map themes for history register in
   the existing theme registry. The command-line tool is `map-maker history`.
6. Kingdoms and their relations are settled before the towns, anew from each century's
   people.
7. The open decisions of the research are taken as recommended there: how full the
   world is comes from a target population and an age; a people has a sea-crossing
   range; states are kingdoms, overlords with clients, and leagues.

## Alternatives considered

- **Part of the planet build:** every change of a people would rebuild relief, and a
  hypothesis would sit beside measured-like terrain.
- **Inside `map_maker.terrain`:** the package already holds more than a hundred
  modules; history has its own data, rules and tests.
- **Towns placed in one pass, without time:** gives no ages, no former capitals and
  no events to write notes from.

## Consequences

- The planet's reproducibility rules extend to history: stage seeds, algorithm
  identifiers, a failed run never looks complete.
- Rank among towns is fragile (a 3 % change of harvests keeps a quarter of the cities),
  so what matters is stored and can be set by hand (ADR-0159).
- A new planet build needs a new history build.
