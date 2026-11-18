# History domain

This package holds dependency-light history values and their invariants, as in the
[data model](../../../../docs/strategy/living-world/data-model.md): identities and the
world-fixed cells they begin in (`ids.py`), standard dates, durations and local
calendars given as data (`dates.py`), the record's entities, events and facts with
their places, effects and the growing lists of kinds, predicates and levers
(`record.py`), and chance drawn by hash with a registry of salts (`chance.py`). Values
are frozen and checked when they are made. Domain code reads no files, renders
nothing and imports no adapter, pipeline or UI framework; it may use
`map_maker.terrain` domain values.
