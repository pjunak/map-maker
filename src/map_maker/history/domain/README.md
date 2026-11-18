# History domain

This package holds dependency-light history values and their invariants: identities,
standard dates, the rows of the record, chance drawn by hash, and later the scenario,
settings and snapshots of the [data model](../../../../docs/strategy/living-world/data-model.md).
Values are frozen and checked when they are made. Domain code reads no files, renders
nothing and imports no adapter, pipeline or UI framework; it may use
`map_maker.terrain` domain values. No value exists yet; package LW-A1 adds the first.
