# Track R: rework

Debts in what is built, and what the decisions on the game master's tools
([ADR-0172](../../../adr/0172-entries-have-an-order-and-report-their-fate.md) to
[ADR-0175](../../../adr/0175-tools-that-shape-a-history-write-the-scenario.md)) ask of
it. **Rework comes first:** while a package of this track is not done, no package of
another track is started.

A package here names the packages it reworks. Their rows on the board say `done;
rework Rn` and their sections begin with a Rework line; both are removed when the
package here is done. Each package also corrects the
[history guide](../../../world-history.md) where it says otherwise.
[Board](README.md#board)

## LW-R1: Facts of ended kingdoms

- **After:** LW-B10. Reworks LW-B10.
- **Found:** on the whole history of the reference world a kingdom that ended about
  2461 is still overlord to 38 kingdoms and holds to its faith at 3000. Facts of state
  with an ended thing as subject or object stay open. The two seen are `overlord`,
  which the relations write (LW-B3), and `creed`, which the faith writes (LW-B6).
- **Read:** [LW-B10](b-history-engine.md#lw-b10-facts-of-state);
  [data model, kinds](../data-model.md#kinds); `history/pipeline/state_facts.py` and its
  check.
- **Build:** when an entity ends, every open fact of state that names it as subject or
  object ends on that date, by the event that ended it. Facts of origin (who founded,
  who built) stay. The fix is made once, where an entity's end is recorded, not in
  each rule. The check that replays the facts refuses an open fact of state on an
  ended thing. `state-facts` is bumped. The report lists, for the data model, which
  predicates are facts of state.
- **Gate:**
  - synthetic: a kingdom with a client, a faith and a capital ends; each fact ends at
    its end;
  - the whole history of the reference world, as a recorded run: open facts that name
    an ended thing, per predicate, before and after (after: none); the replay gives
    every snapshot; every snapshot file is byte-identical to the build before;
  - the page of the kingdom that showed it names no client and no faith after its end.
- **Leave out:** facts that overlap inside one century (a limit of LW-B10).

## LW-R2: One importance

- **Status:** design first. **After:** LW-G1, LW-C5. Reworks the rules that write a
  fixed importance (LW-B4, LW-B5, LW-B6, LW-E2) and its readers (LW-C3, LW-C5, LW-G1).
- **Found:** the rules write a fixed importance per kind (a town 0.3, a conquest 0.6, a
  faith's founding 0.9, a sparing 0.3; unions and risings write 0). The knowledge
  tables hold the real one. Pages read the tables'; the search index stores the
  record's; `--least-importance` compares the tables' value on pages and the record's
  in search.
- **Settle:**
  - whether a generated row carries an importance at all, and what an authored row's
    own importance means beside the tables';
  - one function that pages, search, `know`, the player export and
    `--least-importance` read;
  - what the index stores when importance depends on the date (a town by its people);
  - which identifiers are bumped, and that nothing but the importance of rows changes.

## LW-R3: Pages and search, leftovers

- **After:** LW-C2, LW-C3, LW-C5. Reworks them.
- **Read:** their sections; [data model, names](../data-model.md#names) and
  [text and links](../data-model.md#text-and-links); `history/pipeline/pages.py`,
  `adapters/pages.py`, `adapters/index.py`, `adapters/build_files.py`.
- **Build:**
  1. An ended thing is ranked in lists by its importance when it was greatest, not by
     its importance now, which is nothing: the great kingdoms of the past lead a list.
  2. The indexes by kind, by kind of event and by century are split so that no page
     passes 1 MB, under a head page that links the parts.
  3. A renaming inside history is followed: a `named` fact gives the name from its
     date on, in pages and in search, in the order of the data model's lookup.
  4. One reader of a century's rows without its snapshot, used by the index and the
     pages; one function for an event's end and one for its title, used by both.
- **Gate:**
  - a test for each of the four;
  - the pages of the whole history of the reference world, as a recorded run: time and
    peak memory within a tenth of 8.0 minutes and 2.7 GB; no broken link; the largest
    page, in the commit message;
  - `find` gives the same rows as before for the queries of LW-C3's gate, and finds a
    renamed thing by its old and its new name.
- **Leave out:** who gave a name, which the record does not hold.

## LW-R4: The step, leftovers

- **After:** LW-B9c, LW-E1. Reworks LW-B9a, LW-F0.
- **Read:** `history/pipeline/world.py` (`schedule`, `KEPT_SCHEDULES`);
  [LW-F0](f-time.md#lw-f0-spans-of-wars), "Time".
- **Build:**
  1. `World.schedule` forgets the schedule of the year it has just drawn once four
     later centuries are kept, and the next read fails. Fix: keep the schedule in use.
  2. Wars shortened to end in their century are 0.9 % on the whole history (24 of
     2,773) but 10 of 95 in the century to 1600 of the run with authored events of
     LW-E1's gate, against 2 without them. Find the cause. A defect is fixed, with the
     identifier bumped; a consequence of the entries is written into LW-F0's section.
- **Gate:**
  - a test that steps an early century after later ones in one world;
  - the century to 1600 of that run measured again, with the cause in the commit
    message;
  - where no rule changed, the reference centuries 100 to 600 are byte-identical to
    the build before.

## LW-R5: Fates and precedence

- **Status:** design first. **After:** LW-E1, LW-E2. Reworks them.
- **Read:** [ADR-0172](../../../adr/0172-entries-have-an-order-and-report-their-fate.md);
  [LW-E1](e-authored-history.md#lw-e1-authored-events) and
  [LW-E2](e-authored-history.md#lw-e2-wards), "As built"; `history/pipeline/authored.py`
  (the fit), `levers.py`, the scenario loader.
- **Found:** an authored event has a fit note and nothing else says what became of an
  entry. A ward's fit covers only its first century.
- **Settle:**
  - the file of fates in a build: its name and rows, one per entry (events, wards,
    overrides), and its place in the manifest;
  - what `honoured`, `in_part` and `overridden` mean for each kind of entry and each
    lever, over every century the entry acts in, and how the fit note is carried;
  - the pairs of entries that contradict by the document, and those that show only in
    a century; overrides keep their rule (the narrower scope, then the later entry);
  - the summary the build prints and the line on an entry's page;
  - how the ranks that are not built yet (campaign, situations, tones, goals, cards)
    enter later without a change of the file.

## LW-R6: Entries that start inside a century

- **Status:** design first. **After:** LW-E1, LW-E2. Reworks them.
- **Found:** an authored event and a ward act in every century their years touch. A
  ward from 800 spares its town from 701; a strength set from 850 holds from 801. The
  guide tells the owner to start an entry in the first year of a century.
- **Settle:**
  - for each lever, how an entry acts from its start only: a harm dated before the
    start is not turned away (a trouble has its date from the schedule; a raid and a
    war get theirs from their plans after they are decided); a factor counts for the
    share of the century it holds;
  - what that costs in the step, and that a build still repeats and continues;
  - the same for an entry's end.

## LW-R7: The player version on the map

- **After:** LW-G1, LW-I3. Reworks them.
- **Found:** LW-G1 specified two parts that were not built: the app's history overlays
  reading a player export (`present/state.npz`), and the export's mask of unknown land
  in the desktop app (the commands `world view --mask` and `world region --mask`
  exist). The overlays also still carry a stand-in people for a scenario without one,
  which cannot occur since every scenario has a default people; the guide describes
  both.
- **Read:** [LW-G1](g-knowledge-and-play.md#lw-g1-knowledge-and-the-player-export), "The
  player export" and "Unknown land";
  [LW-I3](i-map-content.md#lw-i3-overlays-labels-and-the-political-theme);
  `history/adapters/overlays.py`; the terrain `AGENTS.md`.
- **Build:** the World tab opens a player export as it opens a history build: its
  overlays read the export's present state and names, and the map is drawn with the
  export's mask. The stand-in people is removed and the guide says one thing.
- **Gate:** tests of the overlays on an export of the synthetic world: nothing shown
  that the export does not hold; the view inspected in the running app with a build
  and with its export, side by side.
- **Leave out:** revealing by hand (LW-G3); map data kept with a campaign (LW-G5).
