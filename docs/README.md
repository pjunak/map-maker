# Documentation

## Use the tools

| Goal | Read |
|---|---|
| Import, map and review an SVG world | [World guide](terrain-worlds.md) |
| Generate whole-planet relief, climate, maps, views and regional detail | [Planet guide](world-planet.md) |
| Generate a history of peoples and kingdoms on a planet build | [History guide](world-history.md) |
| Add fantastical landmarks, at random or by hand | [Wonder guide](wonders.md) |
| Generate geographic context (coverage, water, shore distance, exposure) | [Context guide](world-context.md) |
| Author geology provinces, ranges, rivers, lakes and sea areas | [Geology guide](world-geology.md) |
| Start the desktop app and find the terrain code | [Terrain tool guide](../src/map_maker/terrain/README.md) |
| Understand how builds derive their random streams | [Seeds](terrain-seeds.md) |

## Develop

| Question | Read |
|---|---|
| What works now? | [Status](status.md) |
| What is open, in which order, by which rules? | [Plan](strategy/README.md), [living-world plan](strategy/living-world/README.md), [backlog](../TODO.md) |
| What was chosen, what failed and why? | [Decisions](decisions/README.md), one page per area |
| Which misses are left as they are for now? | [Accepted for now](strategy/accepted-for-now.md) |
| What was measured, and how? | [Research](research/README.md), dated reports by area |
| Which architectural decisions hold? | [ADRs](adr/README.md), by area |
| How is the code laid out? | [Architecture](architecture/README.md), [schemas](../schemas/README.md), [tests](../tests/README.md), [benchmarks](../benchmarks/README.md) |
| What does it depend on? | [Dependencies and licenses](DEPENDENCIES.md), [examples](../examples/README.md) |

## Which document wins

Current behaviour is defined, in order, by code, public schemas, tests and accepted ADRs.
The plan owns the order of work; the backlog is a list, not a sequence. A dated report
keeps its original evidence and may go stale: what still holds is on the decision page of
its area. Never rewrite a report to make a later decision look as if it had always been
known.
