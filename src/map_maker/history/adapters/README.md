# History adapters

The files of history. A reader checks what it loads, and a writer never overwrites a file of the
record. The serialized field names belong to the
[schemas](../../../../schemas/README.md#history).

| Module | Reads and writes |
|---|---|
| `ground.py` | reads the fields of a planet build that history uses |
| `scenario_files.py` | a scenario, naming the entry at fault; the resolved scenario in canonical form |
| `record_files.py` | rows of the record and fates as JSON Lines, in one canonical order, so equal rows give equal bytes |
| `build_files.py` | a history build: a folder for each century, and the manifest last with the hash of every file |
| `pages.py`, `fates_pages.py` | the pages of a build as Markdown; what they say about the scenario's entries, with `fates.md` |
| `index.py` | the search index, `index.sqlite` (SQLite with FTS5): a cache, written again for another build |
| `knowledge_files.py` | what knowledge reads of the planet; its cache, `knowledge.npz` |
| `overlays.py` | a year of a build, a campaign or a player version as layers of a map |
| `player_export.py` | a player version, and the leak check before its manifest |
| `account_pages.py` | what the party was told and saw, as text on pages |
| `last_version.py` | the last player version of a campaign, and what the next must not take back |
| `campaign_files.py` | the files of a campaign, each replaced whole |
| `journal_files.py` | reads `journal.toml`; reads and writes `shown.jsonl` |
| `card_files.py`, `card_pages.py` | reads cards, the tool's in [`../cards/`](../cards) and the owner's; what they offer as Markdown |
