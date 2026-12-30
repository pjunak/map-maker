# History reference harness

Holds a ported stage of the generated history against the research prototype
(package LW-B0 of the [living-world plan](../../docs/strategy/living-world/README.md)).
The prototype is untracked scratch code in `artifacts/research-notes/living-world/`
on the owner's machine and runs on a private world, so nothing here is part of the
test suite except the comparison logic itself.

## How a stage is compared

1. The prototype writes its arrays at the boundaries between the stages of chosen
   centuries (`DUMP_YEARS`), each boundary as one archive in `dump-YYYY/`.
2. [`stages.py`](stages.py) says, for each stage, which boundaries it reads and which
   boundary it owns. The boundary `people` also holds the state the century received
   from the one before, so one dumped century can feed every stage.
3. A package of track B adds `cases/<stage>.py`: `run(...)` builds the product stage's
   typed inputs from those arrays and runs it, and `arrays(...)` gives what it returns
   under the prototype's names; the checks of lists (houses, risings, wars, marches,
   raids, passes, unions) are functions of their own, so the whole century uses the same
   naming.
4. `compare stage` feeds it the prototype's arrays and compares: flags, indices and
   counts exactly; sums of floats (listed as `close` in `stages.py`) within the
   stage's tolerance. Where a boundary holds arrays of more than one stage, the case
   module's `OWNS` lists the stage's own, and its `CLOSE` the sums of floats; the
   commit that sets them says why. Arrays are read as they are asked for, since the
   boundary `start` alone holds gigabytes.

## Make a dump

Run the prototype against the product commit under test, so that both use the same
mesh code (the [rules](../../docs/strategy/living-world/rules.md#the-reference) say
why), for the centuries wanted:

```bash
cd artifacts/research-notes/living-world
mkdir -p .frozen-src && git -C ../../.. archive HEAD src benchmarks | tar -x -C .frozen-src
SRC=.frozen-src bash reference.sh siteport 1.0 UNTIL=1500 DUMP_YEARS=1400,1500
```

A history takes about 10 minutes and 4 GB up to the year 3000. `.frozen-src/COMMIT`
names the commit a dump was made at; one dump serves every stage until the mesh code
of terrain changes.

## Commands

Run from the repository root with the development environment.

```powershell
.\.venv\Scripts\python.exe -m benchmarks.history_reference.compare self HISTORY_A HISTORY_B YEAR
.\.venv\Scripts\python.exe -m benchmarks.history_reference.compare stage STAGE HISTORY YEAR
.\.venv\Scripts\python.exe -m benchmarks.history_reference.compare century HISTORY YEAR
```

- `self` holds two prototype histories against each other at every boundary of a
  century. Two runs with the same settings and source must be the same.
- `stage` compares the ported stage `STAGE` with the dump of `YEAR` in the history
  folder (for example
  `artifacts/research-notes/living-world-port/out/t/towns-siteport-quick-100`).
  `python -m benchmarks.history_reference.cases.kingdoms HISTORY YEAR` runs the
  kingdoms stage with the dump's potentials and checks the union merge.
- `century` ([`century.py`](century.py)) makes the world from the reference planet and
  holds it against `start`, runs the product's whole century (`pipeline/step.py`) from
  the prototype's carried state as a snapshot ([`cases/carried.py`](cases/carried.py))
  with the dump's people and each stage's prototype draws, and holds every stage's owned
  arrays and lists against its boundary, the plain relations and borders against
  `kingdoms`, the roads against the run's `roads-YYYY.npz` and the snapshot against the
  carried state at `carry` (identities and leagues, which the prototype does not carry,
  left out). `--potentials product` solves the potentials instead of taking the dump's
  and reports how far they lie from the dump's (failing beyond 1e-3) and how many places
  change kingdom; `--draws product` runs the century with the product's draws and only
  checks that it runs. It prints each stage's seconds and the peak working set; it needs
  about 6 GB.

All print every array that differs and end with status 1 when any does. `century` differs
in the scars, trade and sizes of towns harmed more than once in the century, and in what
follows from them: the prototype scars a town once a century, the product for each harm.

## Figures of a whole history

```powershell
.\.venv\Scripts\python.exe -m benchmarks.history_reference.figures HISTORY... [--json OUT]
```

Works out the [figures to keep](../../docs/strategy/living-world/rules.md#figures-to-keep)
from a history's arrays and gives each value and its distance from the mean of the three
reference histories in their errors, for reading. It fails no history. The references'
values and spreads are constants in `FIGURES`, made once from three prototype histories
at one source. [`history_view.py`](history_view.py) is the view of a history the figures
read. A `HISTORY` with a `manifest.json` is a product build of `map-maker history
build`, which [`product_history.py`](product_history.py) reads one century at a time on
the planet build its resolved scenario names; any other is a prototype folder, which
[`prototype_history.py`](prototype_history.py) reads on `--planet` (the reference
planet by default).

## The figures report

```powershell
.\.venv\Scripts\python.exe -m benchmarks.history_reference.report sources OLD NEW --output DIR
.\.venv\Scripts\python.exe -m benchmarks.history_reference.report seeded SCENARIO
.\.venv\Scripts\python.exe tools\heavy.py -- .\.venv\Scripts\python.exe -m benchmarks.history_reference.report measure BUILD --output FILE.json
.\.venv\Scripts\python.exe tools\heavy.py -- .\.venv\Scripts\python.exe -m benchmarks.history_reference.report compare --old X... --new X... --output FILE.md
```

`sources` builds the reference scenario on three seeds, the whole history, at two
commits (`.` is HEAD with the files named by `--files` copied over it and those named
by `--remove` deleted; both are refused when neither side is `.`, and a path with a
drive, a root or a `..` part is refused before any file is touched), each build through
`tools/heavy.py` from a copy of its source, and has each copy measure its own builds
(`measure`). It starts its builds through the guard itself, so start it without
`tools/heavy.py`: the guard does not mark the commands it runs, so `sources` cannot
tell, and inside the guard its first build would wait for the guard's own place until
the guard gives up (status 75). `measure` and `compare` on build folders read whole
builds and run through the guard, as above. One `sources` runs at a time: it holds
`artifacts/history-figures/sources.lock`, and a second one is refused, naming the
holder; the lock of a process that has ended is taken over.

The copies go to `DIR/old` and `DIR/new`, made again on every run; a folder of that
name that the command did not make (it has no `.report-copy`) is refused. A report
whose `report.md` or `report.json` exists is refused at the start. Builds are kept
under `artifacts/history-figures/builds/` by source fingerprint; a kept build is
reused when its manifest's runtime, the source fingerprint and `map_maker_version`
aside, is what a build made now writes. The old side thus usually reuses the last
report's builds. During a run, a kept build of another runtime and a build folder
without a manifest whose newest file is older than ten minutes are removed with their
measure and built again; a younger one may be a build still being written, so the
command stops with status 1 and asks to be run again later. The removal at the end of
a report waits for status 0: it then removes the builds of the report before it (named
in `last-report.json`) that it does not share, and its `again` builds. A repeat that
fails leaves `.failed-repeat` in its `again` folder, and a later run of that source
refuses to start until the folder is moved or deleted. A build the guard gave up waiting for
(status 75) or ended at its time limit ends the command with status 1 and keeps what
was built: run the command again to go on. The last line names every other build
folder with its size; the whole `builds` folder may be deleted by hand at any time.

`seeded` writes a scenario's seeded files. `compare` pairs measures or builds by order
(the first `--old` with the first `--new`), refuses a pair of two seeds, two planets,
other centuries or one folder on both sides, and writes the report: where the files of
each pair part, the algorithms and runtime keys that differ, the figures, the sacks of
one town and the busiest year of the century for dated rows, old beside new, with the
difference in the errors of a difference. It fails nothing, except a pair of one
source and scenario whose files differ (in `sources`, where both sides read one seeded
file, also one whose resolved scenarios differ), or a build of another source than its
copy.
[`rows.py`](rows.py) works out the two measures of the record; the
[package](../../docs/strategy/living-world/work/r-rework.md#lw-r10-figures-as-a-report)
says what each column holds.

## Stages

| Stage | Package | Owns the boundary |
|---|---|---|
| `people` | LW-B1 | `people` |
| `town_sites` | LW-B4 | `towns-sites` |
| `division` | LW-B8 | `division` |
| `kingdoms` | LW-B2 | `kingdoms` |
| `faith_court` | LW-B6 | `faith-court` |
| `houses` | LW-B4 | `houses` |
| `relations` | LW-B3 | `relations` |
| `house_seat` | LW-B4 | `house-seat` |
| `wars` | LW-B5 | `wars` |
| `raids` | LW-B5 | `raids` |
| `plunder` | LW-B5 | `plunder` |
| `towns_courts` | LW-B4 | `towns-courts` |
| `unions` | LW-B7 | `unions` |
| `faith_land` | LW-B6 | `faith-land` |

The boundaries `start` (once a run, in the first dumped century's folder) and `carry`
(what a century hands to the next) are owned by no stage: `compare century` holds the
world against `start` and the step's snapshot against `carry`. Lists that are not arrays
(wars, marches, raids, houses) lie beside each archive as JSON; the cases hold them
against the stage's own. The prototype's `STAGES.md` lists every array of every boundary
and where in its loop each stage begins and ends.
