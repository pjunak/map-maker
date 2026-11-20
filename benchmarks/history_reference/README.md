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

All print every array that differs and end with status 1 when any does.

## Figures of a whole history

```powershell
.\.venv\Scripts\python.exe -m benchmarks.history_reference.figures HISTORY... [--json OUT]
```

Works out the [figures to keep](../../docs/strategy/living-world/rules.md#figures-to-keep)
from a history's arrays and gives each value's distance from the mean of the three
reference histories in their errors. A history is one of the references' process when
no value lies beyond three errors (status 1 otherwise); values beyond two are marked.
The references' values and spreads are constants in `FIGURES`, made once from three
prototype histories at one source. When a rule is changed on purpose, the prototype no
longer follows it: the references then become product builds of three seeds at the
commit before the change, with the bootstrap of their errors in the harness.
[`history_view.py`](history_view.py) is the view of a history the figures read. A `HISTORY` with a `manifest.json` is a product build of `map-maker history
build`, which [`product_history.py`](product_history.py) reads one century at a time on
the planet build its resolved scenario names; any other is a prototype folder, which
[`prototype_history.py`](prototype_history.py) reads on `--planet` (the reference
planet by default).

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
