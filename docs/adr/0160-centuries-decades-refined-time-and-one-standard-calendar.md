# ADR-0160: Centuries for kingdoms, decades for people, finer time by refinement, one standard calendar

- Status: accepted (centuries, decades and the standard calendar are implemented, LW-A1
  and LW-B9, with local calendars, LW-C4, the days of every war, LW-F0, and a day for
  every event of a campaign, LW-G0; refined time, LW-F1, is planned)
- Date: 2026-11-18
- Evidence: [troubles and falls](../research/living-world/2026-11-11-troubles-and-falls.md),
  [ruling houses](../research/living-world/2026-11-11-ruling-houses.md),
  [costly wars](../research/living-world/2026-11-11-costly-wars.md).
- Plan: [data model, dates](../strategy/living-world/data-model.md#dates), track F.

## Context

Every rate of the prototype is fitted to Earth per century: plunder, the end of
kingdoms, the life of houses. People are stepped by decade. The owner wants events
with a start and a duration (years of floods, an eruption in a day), a present for
play, and one calendar a game master can plan in.

## Decision

1. Kingdoms, relations and towns are stepped by century, people by decade.
2. Every event has a start and a duration as **standard dates**: a year and a day of
   the year, with a stated precision (century, decade, year, day).
3. Finer time is **refinement**, as finer space is: the outcome of a century is split
   by formula into dated campaigns, battles, sieges and reigns that end in that
   outcome. A refinement never changes the outcome and is never fed back.
4. A short event acts on people in its decade and on kingdoms at the next century.
5. There is one standard calendar: years counted from the start of the history and
   days from 1 to `days_per_year`, set in the scenario. Every file, tool and plan uses
   it. Local calendars (an era, months, weeks, festivals) are views worked out from it
   by pure functions, and never stored in the record.
6. The present of a campaign is a standard date. Events that span it are under way;
   later ones are a forecast for the game master.

## Alternatives considered

- **A finer step everywhere:** kingdoms are settled anew at every step, so every rate
  would be fitted again, against Earth tables that count by century.
- **Local dates in the record:** every comparison of two dates would need a
  conversion, and a change of a calendar would rewrite the record.

## Consequences

- A single ruler cannot turn history inside a decade unless set by hand or drawn as a
  great person (ADR-0164); the house acts for the century.
- A day-level chronicle of a war exists on demand and agrees with the century.
- A campaign played in days needs no finer simulation.

## Refinements

2026-11-19, from the designs of persons and of refined time (LW-D1, LW-F0, LW-F1):

- Every event of the century step has a single drawn year from the start, no earlier
  than the end of its causes. The last stage of a step dates the century's rows in
  causal order.
- Decision 3, made exact: a war's dates and those of the rows it decides are fixed by a
  plan made by formula from what its rule knows (its way, the strongholds on it, the
  placed year, an authored act). No generated row is dated again.
- Refinement adds campaigns, battles and sieges inside that span. It is written at
  build time, at the end of the century's step, because the ways exist only there;
  reigns as events and an army's place on a date are worked out on demand.

2026-11-19, from the design of the whole-history step (LW-B9):

- Years a rule draws (a house's, the founding of a planned faith) are clamped into
  their century and kept by the dating stage, giving way only to a later end of a
  cause. The snapshot keeps the rule's years as its state; the record holds the dates.
- A new kingdom and its first house begin on one date. A fact without an event is dated
  by rule and never before its subject's birth.

2026-11-19, from local calendars (LW-C4):

- A local calendar belongs to peoples and kingdoms (`used_by`), one calendar each. A
  page shows the calendar of its thing's kingdom, else of its people, else none.
- An era has a name shown after the year; a month of one day is a day between months;
  the week begins on the era's first day and runs on across years.
- A date without a day shows its local years only, both when a standard year spans two.

2026-11-21, from the campaign's date (ADR-0173):

- An event after a campaign's present that has no day takes one in the campaign's
  forecast when the present comes within ten years of it. The build's row is not
  dated again.
- A place has the normal state of its season, read from the planet's climate; no
  weather is made.
