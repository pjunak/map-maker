# History adapters

This package owns the files of history. `record_files.py` writes and reads the
record's rows as JSON Lines, one row type per file, in a canonical form and order so
that the same rows always give the same bytes. `build_files.py` writes and reads
history build directories: one folder per century, archives that give equal bytes
for equal arrays, and the manifest written last with the hash of every file.
`ground.py` reads the fields of a planet build that history uses.
`scenario_files.py` reads a scenario with bounds, naming the entry at fault, and
writes the resolved scenario in canonical form. `pages.py` writes a build's pages as
Markdown with front matter, relative links and indexes, replacing the pages before them
whole. `index.py` writes a build's search index, `index.sqlite` in the build folder
(SQLite with FTS5), from its record read one century at a time and its resolved
scenario, and answers questions from it; the index is a cache that the manifest does
not name, records the build it was made from and is written again for another.
`overlays.py` reads a build as map overlays for a year (LW-I3): kingdoms, empires,
leagues, faiths and land disposed to division as areas, relations and roads as lines,
towns, capitals, strongholds, wars and raids as points, and their names as labels, for
terrain's overlay registry to draw. `knowledge_files.py` reads the nodes, land and
landmasses of a planet build for knowledge and keeps the weights of a build in
`knowledge.npz` beside it, a cache like the index. `player_export.py` writes the player
version of a build for an observer into a new folder (rows cut to their level, names,
calendars, the political map and the known land, pages and an index) with its manifest
last, after the leak check has read every file back; what the party of a campaign was told and saw
is laid on those pages by `account_pages.py`. `last_version.py` keeps the last such version in the
campaign and reads what the next one must not take back. `card_files.py` reads the cards of local
events, those of the tool in `cards/` and an owner's folder over them, and checks each;
`card_pages.py` writes what they offer as Markdown. `campaign_files.py` reads and replaces the
files of a campaign's folder, and `journal_files.py` reads the journal the game master writes in
it and what the tool keeps of that, `shown.jsonl`, whose texts `account_pages.py` writes. Readers verify what they load; writers never
overwrite a file of the record.
The serialized field names belong to the schemas under
[`schemas/history/`](../../../../schemas/history/).
