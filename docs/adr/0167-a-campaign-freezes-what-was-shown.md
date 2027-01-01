# ADR-0167: A campaign freezes what was shown; the past is data

- Status: accepted (implemented in part: the campaign folder, LW-G0, and what was shown,
  LW-G3 step 1; planned: deeds that change the world after the present, LW-F3 and LW-G3,
  and map data kept with a campaign, LW-G5)
- Date: 2026-11-18
- Evidence: none measured.
- Plan: [data model, campaign](../strategy/living-world/data-model.md#campaign), track G.

## Context

The owner wants a world that, once properly made, is not made again, and still wants
to add improvements later without losing anything already revealed to players. Much of
the world is worked out on demand by formula (ADR-0164), early development changes
algorithms and formats freely (ADR-0027), and regional maps are drawn from the planet
build by the current code.

## Decision

1. A **campaign** is an owned folder beside the scenario: the build it plays on, the
   present date, the party's home, what has been revealed, frozen rows, and a log of
   what the party did.
2. **Stored wins.** A row stored in the scenario or the campaign replaces what a
   formula would give for that identity. Showing something at the table freezes it.
3. What the party does is entered as events at the present. Only the time after the
   present is regenerated (ADR-0161); the past is copied as data.
4. A later improvement comes in one of two ways:
   - a new layer that derives from the record by identity is added to a build without
     regenerating it;
   - a changed rule applies from the present on, and earlier centuries stay as data.
5. Until the first campaign is frozen, formats change freely as in early development.
   From then on the formats of the record, the scenario and the campaign change by
   addition only, or come with a converter for that world. The root `AGENTS.md` is
   amended at that time.
6. The regional map data of revealed areas is kept with the campaign, so a change of
   terrain algorithms does not redraw a map players have seen.

## Alternatives considered

- **Regenerate and pin what was shown:** a chaotic history cannot be held to
  thousands of shown details.
- **Never update a world in play:** the owner wants improvements.

## Consequences

- A world in play is plain data that outlives the generator's version.
- Layers must attach to identities, never to positions in a file.
- Decision 6 is a contract with the terrain track; it is specified with package
  LW-G3.

## Refinements

2026-11-19, from the design of knowledge and campaigns (LW-G1 to LW-G5):

- Decision 3, made exact: nothing dated at or before the present changes. A continued
  build starts from the last snapshot at or before the present, imposes every row up
  to the present and the party's events, and dates what it adds after the present.
  Earlier centuries are copied as data.
- What an export gives the players is recorded as revealed, so a later change of
  settings cannot alter it.
- The player version uses opaque keys: a generated identity is a hash of a year and a
  place, which a player could otherwise work back.
- The map data of decision 6 is its own package (LW-G5).

2026-11-21, from the game master's tools (ADR-0172 to ADR-0174):

- The campaign also keeps the party's place, the edits of its forecast (events to
  come shifted, given a day or cancelled) and what was done with cards.
- The campaign is the highest rank of the order of precedence. After the present a
  contradiction is listed for the game master, not settled by a rule.

2026-12-31, from the [design of what was shown](../strategy/living-world/data-model.md#campaign)
(LW-G3, step 1):

- What was shown is kept as **accounts**: texts with their day, worked out from the world of that
  day, that no later code, setting, event or build changes. They stand beside what the formula
  gives the players and are never mixed into it. A stored level or a stored row would tell the
  players of changes nobody told them of, or contradict the rows beside it.
- What a version of the players gave and the next would not becomes an account too.
- So nothing of the build is copied to keep what was shown. The accounts and the last version
  hold every name the players have had; a later change of the rule for names must let them win.
- What was told and what the party did are entries of one file that the game master writes,
  `journal.toml`. There are no commands that reveal, freeze or log.
