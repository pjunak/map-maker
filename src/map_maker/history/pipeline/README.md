# History pipeline

The rules of history. A century is one step: it turns a snapshot, the planet's ground and the
scenario into the next snapshot and the rows of what happened
([ADR-0161](../../../../docs/adr/0161-one-loop-per-century-over-snapshots.md)). A rule writes the
rows it causes when it causes them, and draws every chance by a hash of an identity or place, the
year, its own salt and the stage seed. Stages take typed values and read no files, clock or
environment.

**The step**

| Module | Does |
|---|---|
| `step.py` | runs the stages of a century in order |
| `world.py` | what every century shares, worked out once for a build; which settings an override may change |
| `state_facts.py` | who holds what, as changes from one snapshot to the next |
| `dating.py`, `spans.py` | dates the rows in causal order; the days of a war's battles and sieges |
| `draws.py`, `graphs.py` | draws of chance for the rules; least-cost search and drainage on the mesh |

**The rules of a century**

| Module | Does |
|---|---|
| `capacity.py`, `travel.py`, `people.py`, `troubles.py` | what the land carries; hours of travel; people; pestilences, droughts and cold spells |
| `markets.py`, `towns.py`, `town_records.py` | trade between towns; their sites, founding and sizes; their rows |
| `division.py`, `potential.py`, `kingdoms.py`, `lineage.py`, `falls.py` | land disposed to division; hours of rule; kingdoms settled each century, followed by their land, and their falls |
| `relations.py`, `unions.py`, `risings.py` | borders, overlords, leagues and rivals; unions; provinces and clients that rise |
| `faith.py` | faiths, creeds of courts, belief, high seats |
| `houses.py`, `courts.py` | ruling houses; where courts sit |
| `marches.py`, `raids.py`, `strongholds.py`, `plunder.py` | wars, raids, strongholds and which towns are plundered |

**What the scenario sets**

| Module | Does |
|---|---|
| `authored.py`, `levers.py` | events and overrides set by hand, and what an effect may change |
| `harm.py`, `wards.py` | which harms fall on a day a ward holds; wards |
| `fates.py` | what became of every entry in a century |

**Reading a history**

| Module | Does |
|---|---|
| `names.py`, `pages.py` | names by formula and their lookup; what a page says |
| `residents.py`, `lifetable.py`, `trades.py` | the residents of a town; their lives; families, trades and noble households |
| `knowledge.py`, `player.py` | the level of every row for an observer; what the players get |

**A campaign**

| Module | Does |
|---|---|
| `event_days.py` | a day for every event that a build dates only to its year |
| `forecast.py`, `edits.py`, `telling.py` | the rows a campaign gives, with the game master's changes; the same as its readers get them, with nothing ahead |
| `campaign_world.py`, `present.py` | what holds on the present day; its snapshot for the maps |
| `agenda.py`, `now.py` | what is under way and to come; the page of the present in words |
| `journal.py`, `accounts.py` | what a name in the journal means; what the party is told of a thing |

**Local events**

| Module | Does |
|---|---|
| `places.py` | the towns of a day, and the tests asked of them |
| `offers.py`, `card_words.py` | which cards are offered where; an offer's persons and words |
| `local_events.py`, `kept_cards.py` | what goes on about a place; what a campaign keeps of it |
