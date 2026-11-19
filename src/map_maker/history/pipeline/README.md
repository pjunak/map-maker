# History pipeline

This package will hold the rules of history: one step per century that turns a
snapshot, the planet's ground and the scenario into the next snapshot, working out
people, kingdoms, towns and events in that order
([ADR-0161](../../../../docs/adr/0161-one-loop-per-century-over-snapshots.md)). A rule
writes the rows it causes when it causes them, and draws every chance by hash of an
identity or place, the year, its own salt and the stage seed. Steps take typed values
and read no files, clock or environment. No rule exists yet; track B of the
[living-world plan](../../../../docs/strategy/living-world/work/README.md) ports them.
`pages.py` works out what the pages of a build say about each entity and event.
