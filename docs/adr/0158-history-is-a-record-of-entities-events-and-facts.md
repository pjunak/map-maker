# ADR-0158: History is a record of entities, events and facts

- Status: accepted (implemented: `history/domain/record.py`, package LW-A1)
- Date: 2026-11-18
- Evidence: [wars and unions](../research/living-world/2026-11-11-wars-and-unions.md),
  [troubles and falls](../research/living-world/2026-11-11-troubles-and-falls.md),
  [towns that recover](../research/living-world/2026-11-11-towns-that-recover.md).
- Plan: [data model](../strategy/living-world/data-model.md), track A.

## Context

The prototype stores arrays per century and reads events off them afterwards by
comparing the maps of two centuries. That loses causes, and a deserted town once lost
its record. The owner wants readable, linked notes for every place, a "wiki of the
world", that is robust, expandable, searchable and linkable.

## Decision

1. The record has three kinds of row:
   - an **entity** is something with an identity (a town, a kingdom, a person);
   - an **event** is something that happens, with a start, a duration, a place,
     participants with roles, causes and effects;
   - a **fact** is a statement about entities that holds for a time ("this town
     belongs to that kingdom"), begun and ended by events.
2. The rule that makes something happen writes its event and its cause then. Only the
   identity of a kingdom is still followed by its land from century to century.
3. An identity is `kind-key`. The key of a generated thing is a hash of its kind, the
   year and the world-fixed cell where it began; the key of an authored thing is a name
   chosen by the author. No identity depends on the order of a run.
4. Nothing loses its record: an entity that ends keeps its rows, so ruins,
   battlefields and extinct peoples stay.
5. The record is stored as JSON Lines, one folder per century, written once. These
   files are the source and are hashed in the manifest. Numbers per place, town and
   kingdom stay in arrays (ADR-0161).
6. Search runs on an index built from those files (SQLite with full-text search from
   the standard library). The index is a cache that can be deleted and rebuilt.
7. Kinds of entity and event, predicates of facts and levers (ADR-0162) are lists
   that grow by addition; adding one changes no existing row.

## Alternatives considered

- **A database as the source:** not diffable, harder to hash and to copy by century,
  and a failed write could look complete.
- **Events reconstructed from maps:** what the prototype does; no causes, and anything
  that leaves no trace on a map is lost.
- **One document per build:** cannot be continued from a century without rewriting it.

## Consequences

- A page about a place is its facts and the events it takes part in; no page is
  written by hand unless the owner overrides it.
- A fact's end is a later row, so earlier centuries are never rewritten.
- The record grows with every new layer; old rows are not touched.

## Refinements

2026-12-20, from the
[seventh reading of the development review](../research/reviews/2026-12-20-development-review-seventh-reading.md#41-history-failures-and-the-raid-key):

- **A raid's identity is the way it was sent:** the century, the raider and the two
  ends of the link it crossed between the two kingdoms, at cell level 30. Before, it
  was the kind, the century, the level-12 cell of its place and the raider. The raided
  kingdom was not in it, so raids of one kingdom on different neighbours competed for
  places, the identity depended on the order in which the century's raids were worked
  out, and 8 of 60 synthetic histories stopped. The outcome is no part of the identity:
  a raid that a ward turns back is the same raid.
- **A storm of a town another army sacked is a sack of its own,** a child of the
  taking. Before, it joined the other army's sack, which then had two wars as causes;
  each war could wait for the other's sack and the dates had no order (2 of 60
  histories). A town still bears one lasting loss a century.
- An identity is tested by perturbation: the opposite order of the work, and an
  outcome changed by a ward, must leave it unchanged.

2026-12-30, from the build of harm checked on its day (LW-R8): a town bears a lasting loss
for each harm of a century, each of less weight than the one before
([ADR-0162](0162-events-act-through-shared-levers.md#refinements)).
