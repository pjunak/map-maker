# Track C: names, notes and search

What turns the record into something to read. These packages need only rows, so they
can be built on a small hand-written record before track B is done.
[Board](README.md#board)

## LW-C1: Names

- **After:** LW-A2.
- **Read:** [data model, names](../data-model.md#names);
  [ADR-0165](../../../adr/0165-names-are-looked-up-by-identity.md).
- **Build:**
  - `history/domain/names.py`: a sound set (onsets, vowels, codas, patterns, length,
    endings per kind of entity), a name row, a pattern that refers to other names.
  - `history/pipeline/names.py`: `generate(identity, sound set, kind)` by hash, with
    no two entities of one kind and people sharing a name within a distance;
    `lookup(identity, reader's people, date)` that takes overrides first, then names
    inside history, then the formula.
  - Six default sound sets that read differently, in the scenario defaults, and a
    generated set for a people that names none.
  - `map-maker history names SCENARIO --sample 40` prints samples per people and kind.
- **Gate:** a name is the same on every call; an override wins; a pattern follows a
  rename of what it refers to; no cycle in patterns; a sample sheet per sound set is
  sent to the owner for a look.
- **Leave out:** languages and exonym rules (LW-J9); names of persons beyond given
  name and family name.

## LW-C2: Notes and pages

- **After:** LW-A3, LW-C1.
- **Read:** [data model, text and links](../data-model.md#text-and-links).
- **Build:**
  - `history/domain/text.py`: tokens and templates; one template set per kind of
    event and entity, with variants chosen by hash so pages do not read alike.
  - `history/pipeline/pages.py`: for an entity, its facts as a box of current values,
    its events above an importance as a timeline, and sentences from the templates;
    for an event, its participants, causes and effects in words.
  - `history/adapters/pages.py`: Markdown files with front matter (identity, kind,
    dates) and relative links; an index page per kind and per century.
  - `map-maker history pages BUILD` writes them under `pages/` in the build.
- **Gate:** every link resolves; every token resolves; owner's text replaces the
  generated text of its row; pages of the same build are byte-identical on a second
  run; a page of a town lists its founding, courts, plunders and present state.
- **Leave out:** the player's pages (LW-G1); any viewer.

## LW-C3: Search

- **After:** LW-A3.
- **Read:** [data model, search](../data-model.md#search);
  [ADR-0158](../../../adr/0158-history-is-a-record-of-entities-events-and-facts.md).
- **Build:** `history/adapters/index.py` builds `index.sqlite` (standard library
  `sqlite3` with FTS5) from the JSON Lines files; `history/application/find.py` and
  `map-maker history find BUILD "words" [--kind] [--from] [--until] [--near lon,lat,km]
  [--linked ID] [--at YEAR]`.
- **Gate:** each kind of question on a small record with known answers; a deleted
  index is rebuilt with the same answers; the index is not in the manifest.
- **Leave out:** a server, a query language.

## LW-C4: Local calendars

- **After:** LW-A2.
- **Read:** [scenario, calendar](../scenario.md#calendar);
  [ADR-0160](../../../adr/0160-centuries-decades-refined-time-and-one-standard-calendar.md).
- **Build:** rendering of a standard date in a local calendar (era, month, day, week
  day, festival), the choice of calendar by the reader's people or kingdom, and both
  forms side by side for the game master: `1340, day 187 (3 Thaw 928)`.
- **Gate:** every day of a year maps to one local date and back; a festival falls on
  its day; pages show both forms.
- **Leave out:** moons and weather (LW-J10).
