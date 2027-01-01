# History application

This package holds the use cases that the `map-maker history` command line and the
desktop app call: making a scenario, building a history century by century with
cancellation between centuries, continuing a build from a century, and exporting it.
It joins the pipeline and the adapters, and interfaces call only this layer.
`scenario.py` starts a scenario that names a planet build (`map-maker history new`).
`names.py` samples the names of a scenario's sound sets (`map-maker history names`).
`people.py` lists the residents of a town in a year of a build, with their families
and trades (`map-maker history people`).
`pages.py` writes the pages of a build, a wiki of its history for the game master
(`map-maker history pages`).
`find.py` finds the entities, events and facts of a build by words, kind, years,
place, link or date, writing its search index first when needed
(`map-maker history find`).
`cards.py` works out the local events that cards offer about a place on a day of a campaign
or a build (`map-maker history cards`), over the towns that `places.py` reads; what a campaign
keeps of them is written by `campaign.py` (`map-maker history campaign cards`).
`journal.py` reads the journal of a campaign, each entry in the world of its own day
(`map-maker history campaign journal`), and makes the accounts of it that are missing, for every
command that writes a campaign. `learned.py` makes of them what the players have, under opaque
identities and without the game master's part.
`diff.py` tells what changed between two builds of one planet, from their manifests,
rows and resolved scenarios (`map-maker history diff`).
`knowledge.py` opens a build for knowledge and tells what the people of a home town
know of a row at a date, with each term of its score (`map-maker history know`), and
writes the player version of a build for an observer (`map-maker history export`).
`overlays.py` opens a build as map overlays of the planet the desktop app shows
(LW-I3); the command line hands it to the app, which knows nothing of history.
`build.py` builds the history of a scenario file (`map-maker history build`): it refuses
what the step does not do yet, writes the resolved scenario into the build and runs
what it reads back, makes the world once and steps century by century; it also
continues a build from one of its centuries. The other use cases come from later
[work packages](../../../../docs/strategy/living-world/work/README.md).
