# ADR-0173: A campaign keeps the date and a forecast of what is to come

- Status: accepted (implemented: LW-G0; planned: the conditions of a place by season,
  LW-I12, and a build continued from the present, LW-F3)
- Date: 2026-11-21
- Evidence: none measured.
- Plan: [campaign date and forecast](../strategy/living-world/rules.md#the-day-of-a-campaign),
  [the present](../strategy/living-world/rules.md#the-day-of-a-campaign).

## Context

A campaign has a present date (ADR-0167). The owner wants it as a working date
tracker: the date moves as the game is played, mostly by days, weeks or months and
rarely by years; events to come can be moved; and the place and season of the party
give context to the table.

The history steps by century (ADR-0160). An event of the century step has a year that
is a placement, and no day. A tracker that moves by days cannot say whether such an
event has happened.

## Decision

1. **The present is a standard date with a day,** kept in the campaign with the
   party's place. It only moves forward.
2. **The future is read from the build.** A campaign plays on a build that runs past
   its present, about a century. The rows after the present are the forecast: the
   game master sees them, players do not.
3. **The forecast can be edited.** An event of it can be shifted to another date or
   cancelled. Edits are kept in the campaign; the build is not changed.
4. **Days for placed events.** When the present comes within ten years of an event of
   the forecast that has no day, the event takes one, drawn by a hash of its identity:
   the same on every run, no earlier than the ends of its causes and no later than the
   start of a row it causes. The day is kept in the forecast, and the game master may
   shift it. The build's row is not dated again (ADR-0160).
5. **What the present passes has happened.** The event is stored with its date in the
   forecast. A cancelled event is left out wherever the campaign is read.
6. **Consequences inside the forecast are the game master's.** After a deed of the
   party, a shift or a cancellation, later rows of the build may no longer follow. The
   campaign lists the rows that name a changed event as a cause; the game master edits
   them, or continues the build from the present (ADR-0167, decision 3).
7. **Conditions, not weather.** What a place is like at a date is the normal state of
   its climate for that part of the year, read from the planet's seasonal climate.
   No weather is simulated or stored.

## Alternatives considered

- **Regenerate after every deed:** a rebuild takes minutes to half an hour and changes
  events the game master has prepared for.
- **Give every event a day at build time:** a day for the founding of a town three
  thousand years ago claims a precision the record does not have (ADR-0160).
- **Daily weather by hash:** the owner needs what is normal for the place and season,
  not the weather of a day.

## Consequences

- The campaign folder gains a file of the forecast's edits and the party's place.
- Pages, the page of the world now and the player export read a campaign's forecast
  over the build.
- Refines ADR-0160 and ADR-0167; decision 7 replaces the daily weather once planned
  with the moons (LW-J10).

## Refined 2026-12-30: when it was designed (LW-G0)

- **Decision 4.** The day is a function of the build alone, so it is the same whenever it
  is asked for. It shows when the event comes within ten years. It is written into the
  campaign when the present passes it, not ten years ahead: a year of the large world has
  about 175 such events, and their lines would bury the game master's own.
- **Decision 4.** Rows the record dates in one year as cause and effect, or as a thing and
  its first acts, share a day.
- **Decision 5.** What the present passes keeps its date in `forecast.jsonl`. The rows
  themselves are stored only when a build is taken up in place of another (LW-G3).
- **A change that names no event** holds after the last day of its century.
- **The party's place** orders what the game master is shown. It does not change what the
  party knows.
- **An edit is one line** of `forecast.jsonl`: a day, or cancelled. "Shifted" is not stored;
  it means another day than the build or its draw gives. An event with a line of its own
  neither moves nor goes with another. A line without which no event would stand elsewhere is
  dropped, but for those of the days `advance` has passed.
- **What has begun is never changed.** Where an edit would reach it, it gets a line that
  keeps it as it was.
- **A cancelled beginning** takes along the events its thing takes part in. An event that
  only touches the thing, as a pestilence does thousands of towns, stays without it.

## Refined 2026-12-30: how the readers take a campaign (LW-G0)

- **Pages, search and knowledge** read the campaign's rows up to the present; none of them
  looks at an edit. What a row would tell of the time ahead is taken out of it in one place
  (`so_far` in `pipeline/telling.py`): of an event still under way its length, its outcome,
  what its end brings and who comes into it by that, and how long an effect goes on after the
  present. The knowledge formula reads the rows as they are told, because a level and the
  order of a list show what it was worked out from (`history-knowledge-v6`).
- **What was over before the campaign began** reads with the build's date. It keeps the day
  drawn for it only where the build's date would put the changes of one thing in another
  order: what holds is decided by the days alone.
- **Names** are worked out from the build's dates, so no change of the forecast gives a thing
  another name.
- **The fates** of the scenario's entries are not on a campaign's pages.
- **A kingdom whose only capital goes to another court,** though the build had moved it away
  before, is listed among what no longer fits.
- **The weights of the knowledge formula** are the build's up to the snapshot before the
  campaign began, and at the present those of its own state. What has begun since and is in no
  snapshot yet counts as a middling one of its kind.
- **The pages of a campaign** are of one day: each names it, and a run for a part on another
  day removes the others.
- **A home that nobody lives in** learns nothing new. A party without another home knows the
  world as it stood before the last one was left.
- **The state at the present** is worked out from the snapshot before the campaign began
  (`pipeline/present.py`). What the facts say comes from the facts. The land, which has none,
  goes with the nearest town or stronghold of the kingdom that held it, when that passes. The
  snapshot ahead is not asked for it: its borders would tell of wars still to come.
- **The player version** of a campaign is made at its present, for its homes and party and
  under its secret. It does not say from which campaign: a hash would change with an edit of
  what is ahead, so `campaign_sha256` is gone from `player-v1`, and the hashes lie in the
  campaign's `player-secrets/`.
- **A century shown to the players** is dated by its first year and reads "in the 27th
  century". Until now a rumour of 2612 was dated 2600, which is the 26th
  (`history-knowledge-v5`).
