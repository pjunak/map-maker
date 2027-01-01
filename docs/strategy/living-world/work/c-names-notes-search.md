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
- **Leave out:** moons (LW-J10).

## LW-C5: Pages of a whole history

- **Status:** done (2026-11-21, commits f3964d8 and 122cb29; the gate's numbers are in
  their messages).
- **As built:**
  - the store is the record read once into the `Book`'s indexes by identity. What grew
    with the record was the search for the nearest town of a place that names none,
    now a KD-tree query over the towns within 100 km, and the unbounded lists;
  - bounds: a row of a box names 20 things, a timeline holds 50 events, a line of a
    timeline tells 5 changes, an event's page 50 effects. Whatever is cut is on a list
    page: `_list/<kind>/<key>-<predicate>.md`, `-timeline.md` (the whole timeline by
    date under its centuries) and `_list/event/<key>-effects.md`;
  - lists are cut by the importance of the knowledge formula at the page's date
    (LW-G1: a town by its people, a kingdom by the people of its land, an event by its
    table row), read through the build's `knowledge.npz`, because a generated row
    writes none of its own (LW-R2). A timeline first keeps the events that begin
    or end the thing, then its other events as first participant, then those it takes
    part in otherwise, then those that only changed a fact about it; identity breaks
    ties. `--least-importance` compares the same value;
  - the player export's pages are cut only by what the export holds: a row's level,
    then a town's size band on the export's map, then the events it holds, then the
    opaque key;
  - `--output FOLDER`, `--only KIND|ID` (repeatable) and `--near LON,LAT,KM|ID,KM`; a
    part writes no indexes, and its pages equal those of a whole run;
  - pages are written in place, a file only when its text changed. A whole run removes
    `index.md` first and writes it last, so pages without it are unfinished;
  - a folder of pages is known by the file `.history-pages`, written first. A folder
    that holds files and no marker is refused before anything is written or removed
    (the build's own `pages/` excepted), and so is the build itself as `--output`:
    pages never replace or remove the owner's own notes;
  - measured on the whole history of the reference world, on half the processor
    (LW-R3): about 6 minutes at a peak of 2.6 GB, 385,584 files and 580 MB, 7.7
    million links and none broken; a part takes about a minute and a half, most of
    it reading the record;
  - an index over 1 MB is a head page that links parts (LW-R3): things by first
    letter, the events of a kind by century, a century by kind, and an event's
    effects in numbered parts. No page passes 1 MB (the largest is an effects part
    of 998 KB);
  - a thing that has ended is ranked in lists at its greatest importance, and a
    `named` fact gives its subject the name from its year on, in pages and in search
    (LW-R3).
- **After:** LW-C2, LW-B9c.
- **Read:** [the whole history](../../../research/living-world/2026-11-20-the-whole-history.md)
  (search and pages); `history/pipeline/pages.py` (`Book`), `adapters/pages.py`,
  `adapters/index.py` (how the index reads a build one century at a time).

The pages of LW-C2 hold the whole record in memory and write a page for every row. On
the first whole history (150,000 entities, 233,000 events, 807,000 facts) the run was
stopped after half an hour with 70,490 of about 382,000 files written: a town's page
took 24 ms against 1.4 ms on a build of six centuries, and a kingdom's page lists every
town founded on its land and reaches 2 MB.

- **Build:**
  - pages written from a store that does not grow with the record per page: the record
    read once into indexes by identity (or the search index of LW-C3 used as that
    store), so that a page costs the rows it shows;
  - lists on a page bounded: a kingdom's page names its capital, its greatest towns
    and its counts, and links to a list page for the rest; a timeline shows the most
    important events and links to the century's page; the bound goes by importance,
    never by order in the file;
  - `map-maker history pages BUILD --only KIND|ID|--near` for a part of the pages, and
    pages written again only where the build changed (a continued build shares its
    parent's centuries);
  - the player export's pages (LW-G1) through the same writer.
- **Gate:** the pages of the whole history of the reference world in under 15 minutes
  and 3 GB, every link resolving; the pages of the fixture unchanged but for the bounded
  lists; a page's content does not depend on which other pages were written.
- **Leave out:** a web server; images on pages.

## LW-C6: Ages and festivals

- **Direction:** one step for ages, small festivals and moons (LW-J10). Whether a
  festival is stored with a keeper and lapses fifty years after the keeper is gone,
  or is drawn when a page is drawn, awaits the owner
  ([outside view](../../../research/living-world/2026-12-03-outside-view-on-the-living-world.md#play-packages-that-need-a-design)).
- **Status:** design first. **After:** LW-C2, LW-C4.
- **Settle:**
  - ages: named spans of the standard calendar ("the Third Age begins at the
    Sundering"). Set by hand in the scenario with the event that begins each; offered
    from the record's greatest events for the owner to accept. How a date reads with
    its age on pages, and how an age differs from the era of a local calendar
    (LW-C4);
  - festivals of a town, a kingdom and a faith from their own dated events: a
    founding, a sparing by a ward, a siege that failed, a court's conversion, a union;
    a fair by a town's place among markets. Where the event has no day, the day
    LW-G0's function gives it, so a campaign's forecast and the festival agree. How
    many a town keeps by its size, when one fades, and its name;
  - where they show: the note of a settlement, with its smaller local festivals; the
    page of a faith and a kingdom; the campaign's page of the world now
    (LW-G0's `now.md`), and the player export at the level of the event behind them.
- **Leave out:** moons (LW-J10).
