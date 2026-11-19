# Track F: time

Finer time, the present, and changing history from a point
([ADR-0160](../../../adr/0160-centuries-decades-refined-time-and-one-standard-calendar.md),
[ADR-0161](../../../adr/0161-one-loop-per-century-over-snapshots.md)).
[Board](README.md#board)

## LW-F1: Refinement

- **Status:** design first; a prototype on the reference history is advised.
- **After:** LW-B9.
- **Settle:**
  - (decided, [data model](../data-model.md#dates): every event of the century step
    already has its year, drawn by hash inside its century and no earlier than its
    causes; refinement keeps it and only adds days and child events;)
  - how a conquest becomes a campaign: battles and sieges on the army's way, placed
    at crossings, passes and strongholds, with outcomes that add up to the century's
    result;
  - how much is written at build time (years for every event) and how much on demand
    (days, battles) for a place and period.
- **Build:** `pipeline/refine.py`; child events with `part_of`; battle sites as
  entities; `map-maker history refine BUILD --where --from --until`.
- **Gate:** no refinement changes a snapshot; children of an event lie inside its
  years and place; the same request gives the same events; causes precede effects.
- **Leave out:** simulating at a finer step.

## LW-F2: The present

- **After:** LW-F1, LW-G3.
- **Build:** for a campaign's present date: events under way, with how far along
  they are; the state of every kingdom, town and office at that date; the forecast
  (events of the build after the present) marked as secret to players; a page "the
  world now" for the game master.
- **Gate:** an event that spans the present is listed as under way; nothing after
  the present appears in the player export.
- **Leave out:** new events invented for the present (hooks are LW-G4).

## LW-F3: Continue from a century

- **After:** LW-B9.
- **Read:** [data model, the build on disk](../data-model.md#the-build-on-disk).
- **Build:** `map-maker history continue BUILD --scenario FILE [--from YEAR]
  --output DIR`: compares the build's resolved scenario with the new one, finds the
  earliest year an entry changes, starts from the snapshot before it, and names the
  parent in the manifest. `--from` may only move the start earlier.
- **Gate:** an unchanged scenario gives a build with identical hashes; an event
  added in 1840 leaves every file up to 1800 identical; the report of the reference
  world says how many people keep their kingdom a century and five centuries after
  an edit, near it and far from it.
- **Leave out:** merging two edited builds.
