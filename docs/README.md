# Documentation

A reading guide. The [file inventory](FILE_INDEX.md) lists every document.

## Use the tools

| Goal | Read |
|---|---|
| Import, map and review an SVG world | [World guide](terrain-worlds.md) |
| Generate whole-planet relief, climate, maps, views and regional detail | [Planet guide](world-planet.md) |
| Generate a history of peoples and kingdoms on a planet build | [History guide](world-history.md) |
| Add fantastical landmarks, at random or by hand | [Wonder guide](wonders.md) |
| Generate geographic context (coverage, water, shore distance, exposure) | [Context guide](world-context.md) |
| Author geology provinces and landform intent | [Geology guide](world-geology.md) |
| Generate ocean-depth hypotheses | [Bathymetry guide](world-bathymetry.md) |
| Start the desktop app and find the terrain code | [Terrain tool guide](../src/map_maker/terrain/README.md) |
| Understand how builds derive their random streams | [Seeds](terrain-seeds.md) |

## Develop

- [Implementation plan](strategy/README.md): execution order and the same-commit
  update checklist.
- [Accepted for now](strategy/accepted-for-now.md): the known misses left within a
  bound until every gate passes, with figures, trials and what would reopen them.
- [Living-world plan](strategy/living-world/README.md): generated history, persons,
  notes and play; planned, with work packages.
- [Current status](research/status.md): what works now, with limits.
- [Decision catalog](research/decision-catalog.md): methods used, deferred or
  rejected, and when to revisit them. Failed trials are in the
  [method register](research/terrain-method-decisions.md).
- [Architecture](architecture/README.md): the planet and history paths, their layers
  and data flow.
- [ADRs](adr/README.md): accepted decisions (append-only).
- [Research index](research/README.md): dated reports with their measurements.
- [Backlog](../TODO.md), [schemas](../schemas/README.md),
  [examples](../examples/README.md), [dependencies and licenses](DEPENDENCIES.md).

## Which document wins

Current behaviour is defined, in order, by code, public schemas, tests and
accepted ADRs. The plan owns order of work; the backlog is a categorized list,
not a sequence. Dated research keeps its original evidence and may go stale.
Promote a chosen method into an ADR and tests, and never rewrite old research to
make a later decision look as if it had always been known.
