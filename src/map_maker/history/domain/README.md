# History domain

The values of history and their invariants, as in the
[data model](../../../../docs/strategy/living-world/data-model.md). Values are frozen and checked
when they are made. Domain code reads no files, renders nothing and imports no adapter, pipeline or
UI framework; it may use `map_maker.terrain` domain values.

| Module | Holds |
|---|---|
| `ids.py` | identities, and the world-fixed cells they begin in |
| `dates.py`, `calendars.py` | standard dates and durations; local calendars |
| `record.py` | entities, events and facts; the lists of kinds, predicates and levers |
| `state.py`, `ground.py` | the snapshot of a century as tables; the fields of a planet build |
| `chance.py` | chance drawn by hash, with the registry of salts |
| `placement.py` | the year of an event within its century |
| `scenario.py` | the scenario with every default filled in |
| `settings.py`, `overrides.py`, `selectors.py` | the settings of the rules; overrides and which one wins; participants named by place or role |
| `fates.py` | what became of an entry of the scenario, in one century and over all |
| `names.py`, `sounds.py`, `text.py` | names and sound sets; tokens, templates and words of texts |
| `persons.py` | persons worked out from their town, year of birth and rank |
| `knowledge.py` | the knowledge formula, its tables, the cut of a row to a level, opaque keys |
| `campaign.py`, `journal.py` | a campaign, its party and where it has been; what the party was told |
| `cards.py` | cards of local events |
