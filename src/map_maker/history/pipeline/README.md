# History pipeline

This package holds the rules of history: the stages of one century, which turn a
snapshot, the planet's ground and the scenario into the next snapshot, working out
people, kingdoms, towns and events in that order
([ADR-0161](../../../../docs/adr/0161-one-loop-per-century-over-snapshots.md)). A rule
writes the rows it causes when it causes them, and draws every chance by hash of an
identity or place, the year, its own salt and the stage seed. Stages take typed values
and read no files, clock or environment.

Every rule group of a century is ported (track B of the
[living-world plan](../../../../docs/strategy/living-world/work/README.md)): capacity,
travel, people and troubles; markets and town sites; division; potentials, kingdoms,
falls and lineage; relations; faith; houses and courts; risings and unions; wars
(`marches.py`), raids, strongholds and plunder; towns and their records. `step.py` runs
them in order over what `world.py` makes once for a build; `state_facts.py` writes who
holds what (the kingdom of each town and stronghold, each kingdom's capital and house,
the towns and strongholds that stand) as changes from the snapshot before to the one
after (LW-B10); and `dating.py`, its last stage, dates the century's rows in causal
order (LW-B9). `names.py`, `residents.py`, `spans.py` and `pages.py` work out names, the
people of a town, the plan of a war and what the pages of a build say about each entity
and event. `knowledge.py` works out what an observer (home towns and a date) knows of
every row: travel hours over a snapshot's roads, the weights of entities per snapshot,
bonds and secrecy, and the level of each row (LW-G1); `player.py` chooses what players
get, cuts it under opaque keys and works out their names, text and map. `places.py` holds
the towns of a day and answers tests of them, `offers.py` works out which cards of local
events are offered where, `card_words.py` tells an offer with the residents of its town,
`kept_cards.py` holds what a campaign keeps of them, and `local_events.py` chooses what goes on
about a place (LW-G6). `journal.py` finds what a name in the journal of a campaign means on its
day, and `accounts.py` works out what the party is told of it: the rows up to that day that touch
it, without secrets, through the cuts and the pages of the players' version (LW-G3).
