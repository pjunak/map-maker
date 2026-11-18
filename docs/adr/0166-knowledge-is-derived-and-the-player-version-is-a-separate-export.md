# ADR-0166: Knowledge is derived from the record; the player version is a separate export

- Status: accepted (planned; not implemented)
- Date: 2026-11-18
- Evidence: none measured.
- Plan: [data model, knowledge](../strategy/living-world/data-model.md#knowledge), track G.

## Context

The world is made for tabletop play. The game master uses the full map and record;
players use a "blind" version. The owner wants libraries where players can learn
things and rumours they hear in taverns.

## Decision

1. The record holds the truth. Every row has an **importance** and a **secrecy**.
2. What an observer knows is worked out, not stored: a formula of importance,
   secrecy, travel time from the observer's place, age, and shared bonds (kingdom,
   faith, people, order). It gives one of four levels: unknown, rumour, known,
   detailed.
3. A **rumour** is a distorted telling (a wrong place, date, actor or size), drawn by
   a hash. The game master sees the telling and the truth side by side.
4. **Sources** shift the formula: a tavern knows what is recent and near, a library
   what is old and far in its subjects, a court its kingdom, a temple its faith.
5. The **player version** is a separate set of files, made by a filter from what the
   campaign has revealed and what a home town commonly knows. A hidden fact is absent
   from those files, not merely unlisted. It includes which parts of the map are
   known.
6. The numbers of the formula are declared defaults, set in the scenario.

## Alternatives considered

- **A list of knowers per fact:** millions of facts times thousands of towns.
- **One build with hidden parts:** whoever holds the file holds the secrets.

## Consequences

- In-world maps and biased chronicles are views of the same formula.
- A reveal at the table raises a row's level for the party and is stored in the
  campaign (ADR-0167).
- The map side needs a theme that masks unknown regions (package LW-G1).
