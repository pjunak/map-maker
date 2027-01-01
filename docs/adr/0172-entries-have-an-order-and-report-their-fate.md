# ADR-0172: Entries have an order of precedence and each reports its fate

- Status: accepted (implemented: the fates and the precedence of a scenario's entries,
  LW-R5 and LW-R6, and the edits of a campaign's forecast, LW-G0; the ranks of the
  shaping tools are planned)
- Date: 2026-11-21
- Evidence: none measured.
- Plan: [rework](../strategy/living-world/scenario.md#events),
  [shaping tools](../strategy/living-world/work/k-shaping-tools.md).

## Context

The owner shapes a history through several tools: single events, wards and overrides
in the scenario (ADR-0159, ADR-0162), and, as planned, dooms, situations, tones, goals,
cards and the log of a campaign. Two of them can ask for things that cannot both hold:
a ward and a doom on one town, a goal against an event set by hand, a deed of the
party against an event that was to come.

Until now an entry that no rule can honour stops the build, and an authored event
carries a fit note. Nothing says which entry gives way to which, and an entry that
gives way has no place to say so. The owner asked to be told whenever something is
overridden.

## Decision

1. **Order of precedence,** highest first:
   1. the campaign: what was shown, frozen or logged, and the edits of its forecast
      (ADR-0167, ADR-0173);
   2. single entries of the scenario: events, wards, dooms, places, overrides;
   3. entries a situation or a tone expands into;
   4. goals;
   5. cards: an offer or a pin gives way to every rank above; a card that was played
      is part of the campaign's log;
   6. what the rules generate.
2. **A higher rank wins without stopping the build.** The entry that gave way says
   so.
3. **Two entries of one rank that contradict stop the build by name.** Where the
   document shows it (one target, years that meet, levers that oppose), before the
   build starts; else in the century that shows it. Overrides are the exception: of
   two overrides of one rank the narrower scope wins, then the later entry, as before.
4. **An entry that no rule can honour, with no rival, still stops the build**
   (ADR-0159).
5. **Every entry has a fate:** `honoured`, `in_part`, `overridden` (naming the entry
   that won, the place and the date) or, for a goal, `not_reached`. The fit note of an
   authored event is part of its fate. When an entry counts as `in_part` is settled
   per kind.
6. **Nothing is dropped silently.** The fates are a file of the build, the build
   command prints their summary, and an entry's page says its fate.
7. **Goals are soft.** A goal is tried and reported; it never forces a result over a
   higher rank.
8. **In a campaign,** stored wins at or before the present (ADR-0167). After the
   present a contradiction is listed for the game master to settle by hand: a campaign
   moves a few years, and the cases are few.

## Alternatives considered

- **The later entry in the file wins, for every kind of entry:** an order by position
  is easy to break by moving a line.
- **Stop the build on every contradiction:** a situation of thirty entries would be
  unusable beside one event set by hand.
- **Solve contradictions by search:** too slow for a build of half an hour, and the
  owner asked only to be told.

## Consequences

- The scenario loader checks pairs of entries; the build writes the fates.
- The fit note of LW-E1 and LW-E2 moves into the fate.
- Refines ADR-0159 (an entry that cannot be honoured) and ADR-0167 (stored wins).

## Refinements

2026-11-23, from the design of fates (LW-R5):

- `not_reached` is also the fate of an entry that found nothing to act on: a rising
  set for an area in which nothing could rise, an override whose scope no rule read.
- A build holds its fates per century, beside the century's rows.
- An entry that acts on a whole century though its years cut it is `in_part` there,
  and its fate names what it did outside its years.

2026-11-26, from the build of fates (LW-R5):

- An event wins over an override where it acts: the override is `in_part` there
  and names the event.
- A drawn outcome takes the value another entry sets for the same thing.
- Two entries whose years do not meet do not contradict, though both touch one
  century: the later one's value is applied and the earlier says so (`gave_way`).
  Two beliefs contradict only when set for one date.

2026-12-04, from the build of entries that start inside a century (LW-R6):

- An entry is exact where its rule has dates. A state is forced in the snapshot of
  every century whose last day it holds, and one that lies inside a single century
  in that century (`outlived`). Rows it causes start in its years unless what they
  follow ends later (`caused_late`).
- A ward against raids, sacks, conquest or unrest and an override still act on
  whole centuries.
- `cut_short` is gone, and `gave_way` arises only between entries that force one
  snapshot.

2026-12-30, from the build of harm checked on its day (LW-R8):

- An entry holds whole days: from the day it starts until the first day it no longer
  holds. An instant holds the day it is dated to, or its year where no day is given.
  Two entries meet when they hold a day in common.
- A ward takes the days it holds out of a drought or cold spell, so it acts in no
  century its years do not touch, and `under_way` is gone.
- A state that lies inside one century sets no snapshot, and `outlived` is gone. The
  record holds it with its interval: an overlord or a creed is a fact from the entry's
  start, and who or what held before, or an end, from the day it is over; any other
  relation is the entry's row. A size band there finds no size to hold (`not_reached`).
  Every effect of an event counts as a part, so a ward that held beside such a band is
  `in_part`.
- A ward turns away raids, sacks, conquest and unrest on the days it holds, so it is
  `honoured` in every century its years touch. `whole_century` is left to overrides: the
  rules read their settings once a century.
