# ADR-0161: One loop per century over snapshots; a build continues from any of them

- Status: accepted (implemented: LW-A3 and LW-B9; the command that continues from a
  century, LW-F3, is planned)
- Date: 2026-11-18
- Evidence: [towns that recover](../research/living-world/2026-11-11-towns-that-recover.md),
  [faith and division](../research/living-world/2026-11-13-faith-and-division.md).
- Plan: [data model, snapshots](../strategy/living-world/data-model.md#snapshots),
  packages LW-A3 and LW-F3.

## Context

The prototype computes people for the whole history first, then kingdoms and towns
century by century, holding state in memory. The owner wants to change history at a
point and regenerate only what follows, and to keep what was shown at the table.
Chance in the prototype is already drawn from a hash of place and century, so regions
that an edit does not reach tend to repeat: 85 % of towns changed the same way under a
change of settings.

## Decision

1. A century is one step: `state(N+1) = step(state(N), ground, scenario, year)`.
   People, kingdoms, towns and events are worked out inside it, in that order.
2. The **snapshot** of a century holds everything the next step needs and nothing
   else is carried in memory. The list of what it holds is the snapshot contract.
3. Every chance draw is a hash of an identity or place, the year, a named salt and
   the stage seed. No running generator is used, so order does not matter.
4. A build can **continue** from the snapshot of any century under a changed scenario.
   The result is a new build directory; earlier centuries are copied and verified,
   and the manifest names the parent build and the year.
5. The manifest records the algorithm identifiers per century. A build continued by
   newer rules keeps its earlier centuries as data.
6. The test of the contract: a history run whole and the same history stopped and
   continued give identical hashes.

## Alternatives considered

- **Rebuild from the start:** thirty times the cost and the past changes too.
- **Keep the prototype's two passes:** an event could not change people after it,
  and a continued build would need the people of the whole history again.

## Consequences

- An intervention costs about a minute per regenerated century at prototype speed.
- Snapshots take disk: package LW-A3 measures it on the reference world.
- Wars may later reduce people (ADR-0162) without a change of structure.

## Refinements

2026-11-19, from the design of the whole-history step (LW-B9):

- The schedule of troubles of earlier centuries is drawn again by hash and the
  potentials are solved from nothing each century, so neither is carried in the
  snapshot.
- Settings the world reads once per build cannot be overridden for a period; a
  scenario that tries is refused.
- A century in which no kingdom stands keeps the carried state of the century before
  and replaces only the people.
