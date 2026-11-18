# Track G: knowledge and play

What people know, what players get, and what stays once shown
([ADR-0166](../../../adr/0166-knowledge-is-derived-and-the-player-version-is-a-separate-export.md),
[ADR-0167](../../../adr/0167-a-campaign-freezes-what-was-shown.md)).
[Board](README.md#board)

## LW-G1: Knowledge and the player export

- **Status:** design first.
- **After:** LW-C2, LW-C3.
- **Settle:**
  - the formula: how importance, secrecy, travel hours, age and shared bonds combine
    into the four levels, with default numbers, and what each level shows of a row
    (existence, name, place, date, participants, causes);
  - default importance and secrecy per kind of row;
  - what "common knowledge of a home" is;
  - what the player export holds and how the map marks unknown land.
- **Build:** `pipeline/knowledge.py`; `adapters/player_export.py` writing a directory
  with only what passes; a map theme option that masks unknown regions;
  `map-maker history export BUILD --campaign DIR --output DIR`.
- **Gate:** a search of the exported files for the identity and name of every hidden
  row finds nothing; a row's level never rises with distance or age alone; the export
  of the same campaign is byte-identical.
- **Leave out:** rumours (LW-G2).

## LW-G2: Rumours and sources

- **After:** LW-G1.
- **Build:** tellings: a row with one or two fields changed by hash, more with
  distance; sources as facts of places (`tavern` for towns on a road above a size,
  `library` with a level and subjects, `court`, `temple`); `map-maker history learn
  BUILD --at TOWN --date D --source tavern` lists what can be learned there, each
  with the telling and, for the game master, the truth.
- **Gate:** a tavern's list is the same on every call for the same date; a library
  gives older and farther rows than a tavern; every telling names its true row.
- **Leave out:** who tells it (persons of track D can be attached later).

## LW-G3: Campaign, reveal and freeze

- **Status:** design first, for the map data kept with a campaign.
- **After:** LW-G1.
- **Settle:** with the terrain plan: which regional data is kept for a revealed area
  (tiles of each level), how a map reads it instead of drawing anew, and how much
  disk it takes.
- **Build:** `domain/campaign.py`, `adapters/campaign_files.py`;
  `map-maker history campaign new | reveal ID | freeze ID | log EVENT | advance DATE`;
  stored rows win in residents, offices, names and tellings; the log's events are
  added to the scenario for LW-F3; `schemas/history/campaign-v1.schema.json`.
- **Gate:** a frozen person is the same after the formula's settings change; a
  revealed town's page is unchanged after a continue from the present; the campaign
  folder is never written by a build.
- **Leave out:** amending the root `AGENTS.md` for formats; that happens with the
  first real freeze.

## LW-G4: Hooks and prophecies

- **After:** LW-F2, LW-G2.
- **Build:** hooks from what is open at the present (a disputed throne, a client
  about to rise, a town on a raid's way, heirs of a fallen house, refugees), ranked by
  nearness to the party; a prophecy as the telling of a future authored event.
- **Gate:** every hook names the rows it comes from; a prophecy never shows the true
  date and place together.
- **Leave out:** plots written as stories.
