# History domain

This package holds dependency-light history values and their invariants, as in the
[data model](../../../../docs/strategy/living-world/data-model.md): identities and the
world-fixed cells they begin in (`ids.py`), standard dates and durations
(`dates.py`), local calendars and how a standard date is shown in one
(`calendars.py`), the record's entities, events and facts with
their places, effects and the growing lists of kinds, predicates and levers
(`record.py`), chance drawn by hash with a registry of salts (`chance.py`), the
snapshot of a century as tables of typed columns and the result of a century's step
(`state.py`), the planet fields history reads (`ground.py`), the year of a
century's event (`placement.py`), the rule settings as typed groups with their
defaults (`settings.py`), cards of local events (`cards.py`), a campaign with the places its
party has been to (`campaign.py`) and what the party was told (`journal.py`), overrides by scope
and period and how they resolve (`overrides.py`), selectors that name a participant by place or role
(`selectors.py`), sound sets, name rows and patterns that refer to other names
(`names.py`), the default sound sets and the set drawn for a people (`sounds.py`),
the tokens and templates of pages and dates and numbers in words (`text.py`),
the scenario with every default filled in (`scenario.py`), the knowledge formula with
its levels, settings, importance and secrecy tables, the cut of a row to a level and
opaque keys (`knowledge.py`), and the numbers,
identities and values of persons worked out from their town, year of birth and rank
(`persons.py`). Values are frozen and checked when they are made. Domain code reads no files, renders
nothing and imports no adapter, pipeline or UI framework; it may use
`map_maker.terrain` domain values.
