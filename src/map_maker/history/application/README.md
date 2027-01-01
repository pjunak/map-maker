# History application

The use cases that the command line and the desktop app call. They join the pipeline and the
adapters, and interfaces call only this layer. What each command does for the user is in the
[history guide](../../../../docs/world-history.md).

| Module | Does | `map-maker history` |
|---|---|---|
| `scenario.py`, `names.py` | starts a scenario; samples names of its sound sets | `new`, `names` |
| `build.py` | refuses what the step cannot do, writes the resolved scenario, makes the world once and steps century by century | `build` |
| `fates.py` | reads and folds the fates of the scenario's entries | the summary of `build` |
| `pages.py`, `find.py`, `people.py`, `diff.py` | writes pages; searches; lists residents; compares two builds | `pages`, `find`, `people`, `diff` |
| `knowledge.py` | tells what a home town knows of a row; writes a player version | `know`, `export`, `campaign export` |
| `reading.py` | opens a build, or the build of a campaign as the campaign has it, for every reader | |
| `campaign.py` | begins a campaign, moves the party and the present, changes what is to come, keeps local events | `campaign …` |
| `journal.py`, `learned.py` | reads the journal and makes the accounts that are missing; turns them into what the players have | `campaign journal`, `campaign export` |
| `cards.py`, `places.py` | works out the local events about a place; reads the towns of a day | `cards` |
| `overlays.py` | opens a build, a campaign or a player version as map layers; the command line hands it to the app, which knows nothing of history | |

`continue_history` in `build.py` goes on with a build from one of its centuries. Only tests call it;
a command for it is [LW-F3](../../../../docs/strategy/living-world/work/f-time.md#lw-f3-continue-from-a-century).
