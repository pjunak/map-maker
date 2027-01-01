# History reference harness

Two tools for somebody who changes the rules of the generated history:

- **The figures report** builds the same histories before and after a change and sets their
  figures side by side. Use it for every change of a rule.
- **The comparison with the prototype** holds each stage of a century against the research
  prototype that the rules were ported from.

The prototype is scratch code in `artifacts/research-notes/living-world/` on the owner's machine,
outside Git, and runs on a private world. So nothing here runs in the test suite except the
comparison logic itself (`tests/test_history_reference_*.py`).

Run everything from the repository root. `python` stands for `.venv/Scripts/python.exe`.

## The figures report

```powershell
python -m benchmarks.history_reference.report sources OLD NEW --output DIR
python -m benchmarks.history_reference.report seeded SCENARIO
python tools/heavy.py -- python -m benchmarks.history_reference.report measure BUILD --output FILE.json
python tools/heavy.py -- python -m benchmarks.history_reference.report compare --old X... --new X... --output FILE.md
```

**`sources`** is the one you need. It builds the reference scenario, the whole history on three
seeds, at two commits, measures the builds and writes `report.md` and `report.json` into `DIR`.
That is up to six builds of half an hour each.

| Option | Does |
|---|---|
| `OLD`, `NEW` | commits; `.` is HEAD with your uncommitted files |
| `--files F...`, `--remove F...` | for `.`: the files copied over HEAD, and those deleted. Refused when neither side is `.` |
| `--scenario FILE` | another scenario than `artifacts/research-notes/living-world-port/b9c/reference.scenario.json` |
| `--seeds N` | another number of seeds than 3 |
| `--until YEAR` | the last century, for a first look only |

- **Start it without `tools/heavy.py`.** It starts each build through the guard itself. Inside the
  guard its first build would wait for the guard's own place until the guard gives up (status 75).
- **One at a time.** It holds `artifacts/history-figures/sources.lock`; a second one is refused.
- **It goes on where it stopped.** If a build runs out of time or the guard gives up, the command
  ends with status 1 and keeps what was built. Run the same command again.
- **Builds are kept** under `artifacts/history-figures/builds/` and used again while the sources and
  the runtime are the same, so the old side often comes from the last report. Builds of the report
  before are removed when a report succeeds. You may delete the whole folder at any time.
- **What it refuses:** a `report.md` or `report.json` that exists, and a folder `DIR/old` or
  `DIR/new` that it did not make (one without `.report-copy`).
- **Two messages to act on.** A build folder without a manifest that is younger than ten minutes may
  still be written: wait and run the command again. A repeat that failed leaves `.failed-repeat` in
  its `again` folder: move or delete that folder first.

**`measure`** works out the figures of one build. **`compare`** pairs measures or builds in order
(the first `--old` with the first `--new`) and writes the report; it refuses a pair of two seeds,
two planets or other centuries. **`seeded`** writes the scenario once for each seed.

The report says where the files of each pair part, which algorithms and runtime keys differ, and
sets old beside new, with the difference in the errors of a difference: the
[figures to keep](../../docs/strategy/living-world/rules.md#figures-to-keep), the sacks of one town
and the busiest year of a century ([`rows.py`](rows.py)). It judges nothing. It fails only when one
source and scenario gave different files, or a build is of another source than its copy.

## Figures of a whole history

```powershell
python tools/heavy.py -- python -m benchmarks.history_reference.figures HISTORY... [--json OUT] [--planet PLANET]
```

Gives each [figure to keep](../../docs/strategy/living-world/rules.md#figures-to-keep) of a history
and its distance from the mean of three reference histories, in their errors. It fails no history.
The references' values are constants in `FIGURES` of [`figures.py`](figures.py).

A `HISTORY` with a `manifest.json` is a build of `map-maker history build`, read a century at a time
([`product_history.py`](product_history.py)). Any other is a folder of the prototype
([`prototype_history.py`](prototype_history.py)), on `--planet` or the reference planet. Both give
the same view ([`history_view.py`](history_view.py)).

## Compare with the prototype

```powershell
python tools/heavy.py -- python -m benchmarks.history_reference.compare stage STAGE HISTORY YEAR
python tools/heavy.py -- python -m benchmarks.history_reference.compare century HISTORY YEAR
python tools/heavy.py -- python -m benchmarks.history_reference.compare self HISTORY_A HISTORY_B YEAR
```

`HISTORY` is a folder of the prototype with a dump of `YEAR` (below). Each command prints every
array that differs, and ends with status 1 when any does.

- **`stage`** feeds one stage of the product the prototype's arrays and compares what it gives:
  flags, indices and counts exactly, sums of floats within the stage's tolerance.
- **`century`** ([`century.py`](century.py)) runs the product's whole century from the prototype's
  state and holds every stage against its boundary. It needs about 6 GB and prints each stage's
  seconds. `--potentials product` solves the potentials instead of taking the dump's, and fails when
  they lie more than 1e-3 apart. `--draws product` uses the product's own draws and only checks that
  the century runs.
- **`self`** holds two prototype histories against each other; two runs with the same settings and
  source must be the same.
- `cases.kingdoms HISTORY YEAR` runs the kingdoms with the dump's potentials and checks the merge of
  a union; `cases.raids barriers HISTORY YEAR` checks the barriers
  (`python -m benchmarks.history_reference.cases.…`).

**A known difference:** `century` differs in the scars, trade and sizes of towns harmed more than
once in a century, and in what follows from them. The prototype scars a town once a century, the
product for each harm.

### Make a dump

```bash
cd artifacts/research-notes/living-world
mkdir -p .frozen-src && git -C ../../.. archive HEAD src benchmarks | tar -x -C .frozen-src
SRC=.frozen-src bash reference.sh siteport 1.0 UNTIL=1500 DUMP_YEARS=1400,1500
```

The prototype runs against the product commit under test, so that both use the same mesh code
([why](../../docs/strategy/living-world/rules.md#the-reference)). A history to the year 3000 takes
about 10 minutes and 4 GB. `.frozen-src/COMMIT` names the commit. One dump serves every stage until
terrain's mesh code changes.

### How a stage is compared

1. The prototype writes its arrays at the boundaries between the stages of the years in
   `DUMP_YEARS`, one archive a boundary in `dump-YYYY/` ([`dumps.py`](dumps.py) reads them). Lists
   such as wars, marches, raids and houses lie beside each archive as JSON.
2. [`stages.py`](stages.py) says which boundaries a stage reads and which one it owns. The boundary
   `people` also holds the state received from the century before, so one dumped century feeds
   every stage.
3. `cases/<stage>.py` has `run(...)`, which builds the stage's typed inputs from those arrays and
   runs it, and `arrays(...)`, which gives the result under the prototype's names. Where a boundary
   holds arrays of several stages, its `OWNS` lists the stage's own; `CLOSE` lists the sums of
   floats.

| Stage | Owns the boundary |
|---|---|
| `people` | `people` |
| `town_sites` | `towns-sites` |
| `division` | `division` |
| `kingdoms` | `kingdoms` |
| `faith_court` | `faith-court` |
| `houses` | `houses` |
| `relations` | `relations` |
| `house_seat` | `house-seat` |
| `wars` | `wars` |
| `raids` | `raids` |
| `plunder` | `plunder` |
| `towns_courts` | `towns-courts` |
| `unions` | `unions` |
| `faith_land` | `faith-land` |

No stage owns `start` (once a run, in the first dumped century's folder) and `carry` (what a century
hands to the next): `century` holds the world against `start` and its snapshot against `carry`, but
for identities and leagues, which the prototype does not carry. The prototype's `STAGES.md` lists
every array of every boundary.
