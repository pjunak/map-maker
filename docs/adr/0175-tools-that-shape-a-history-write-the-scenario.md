# ADR-0175: Tools that shape a history write the scenario

- Status: accepted (the tools that see are built in part: the comparison of two builds,
  LW-K2, the fates of entries, LW-R5, and the finder's tests, LW-K1; the tools that
  write entries, LW-K3 to LW-K8, are planned)
- Date: 2026-11-21
- Evidence: none measured.
- Plan: [shaping tools](../strategy/living-world/work/k-shaping-tools.md).

## Context

The owner asked which tools a game master needs to make a world to their liking,
beyond single events and wards. The answers fall in two groups: tools to see (find a
place that fits an idea, see what an edit changed) and tools to say what is wanted
(keep a generated event, draw one again, doom a town, set a goal, lay down a whole
situation, choose the tone of the world).

One scenario document is the only authored input of a history (ADR-0159). A tool that
changed a build directly would make a second one.

## Decision

1. **Tools that see read builds only:** the finder, the comparison of two builds, the
   fates of the entries (ADR-0172).
2. **Tools that say what is wanted write entries of the scenario,** and the build is
   made again from it, in whole or from the century of the change (LW-F3):
   - keeping a generated event writes it as an authored event;
   - drawing again writes a redraw: an entry that changes one draw;
   - a doom is an entry like a ward;
   - a situation expands into entries, and the resolved scenario shows them;
   - a tone is a named set of overrides, published with the figures its history gives
     on the reference world;
   - a goal is an entry that is tried and reported (ADR-0172). The draws of the try
     that is kept are written as redraws, so the resolved scenario built again gives
     the same history.
3. **An entry a tool wrote is an entry like any other.** The owner can read, change or
   remove it, and it follows the order of precedence.

## Alternatives considered

- **Edit a build in place:** the build would no longer follow from its scenario, and a
  repeat would lose the edit.
- **A separate file of tool edits:** two documents to keep in step.

## Consequences

- Every tool's effect can be read in the scenario and repeated.
- A situation or a tone can be shared as a part of a scenario.
- Seeing what an entry did needs the comparison of two builds (LW-K2).
- Refines ADR-0159: a goal tries draws for a state wanted at a date; history is still
  only imposed forward.
