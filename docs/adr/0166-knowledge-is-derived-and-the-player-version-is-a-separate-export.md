# ADR-0166: Knowledge is derived from the record; the player version is a separate export

- Status: accepted (implemented: LW-G1, and LW-R7 for the map; rumours and sources,
  LW-G2, are planned)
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

## Refinements

2026-11-19, from the design of knowledge and campaigns (LW-G1, LW-G2):

- A row shown below `detailed` is cut for real: its date is floored to what the level
  shows and a rumour's place is a coarse cell, so nothing finer is in the file.
- The owner's own text and a row's attributes are for the game master unless a text
  row is marked for players.
- A telling is fixed by the row, the town and the source, so a rumour is the same
  whoever asks.

2026-11-20, from the player export and an adversarial check of real exports (LW-G1):

- The secret of the opaque keys is never derived from anything an export holds. An
  export made without one draws it and keeps it beside the folder.
- A place is shown no finer than the level of the thing whose position it is; rows are
  stored by shown date and opaque key, so their order tells nothing; an event under way
  shows no end; a participant that is not exported is told by its kind.
- Names in a calendar that belong to something hidden are replaced by neutral ones.
