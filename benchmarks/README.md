# Benchmarks and research harnesses

These repository-only tools measure the installed Python engine without adding
runtime dependencies or changing authored inputs. Run them from the repository
root with its development environment; they are not installed as `map-maker`
commands. Start every heavy run through `python tools/heavy.py -- <command>`
(see the root [AGENTS.md](../AGENTS.md)). Reports are generated artifacts and must
not be committed. Do not edit engine or benchmark Python files while measuring
them.

## Whole-planet relief

The product command is `map-maker world planet` ([guide](../docs/world-planet.md)).
The [planet tools](planet/README.md) generate realistic synthetic test worlds and
sample geology, run resolution sweeps of the planet relief and score relief
interpolation against Earth windows.

## Planet scorecard

The acceptance scorecard ([ADR-0180](../docs/adr/0180-accept-the-planet-against-an-earth-scorecard.md),
[report](../docs/research/relief/2026-11-25-planet-scorecard.md)) scores planet builds against
Earth, gate by gate:

```powershell
.\.venv\Scripts\python.exe tools/heavy.py --timeout 30 -- .\.venv\Scripts\python.exe -m benchmarks.planet.scorecard artifacts/aethelara/planet-3200k-v56-rift artifacts/aethelara/planet-3200k-v56-rift-s1337 --earth artifacts/research-notes --json artifacts/scorecard.json
```

- **What it prints.** Per build: its landmasses, then a table of every gate with Earth's
  figure, the planet-wide band (a), the build's figure, the landmass band (b), each
  landmass's figure, the bound of an item accepted for now, and the result. `--only R1,FS4`
  scores some gates only. Gates of later work packages are listed as not yet scored and
  do not fail the run.
- **Exit status.** 0 when every scored gate passes and no bound is broken; 1 when a gate
  fails or a bound is broken; 2 when an input is missing, a build's mean node spacing is
  not within 5 % of Earth's 11.9 km, the reference file is inconsistent, or the caches no
  longer give the reference file's Earth figures.
- **Reference.** [`planet/scorecard/reference.toml`](planet/scorecard/reference.toml) is the
  one place for Earth's figures, bands, bounds, classes, the landmass cut-off and the
  provenance of each cache. Every run recomputes Earth's figures from the caches and
  compares them with it.
- **Earth's caches** stay out of Git. `--earth DIR` names the folder that holds them, at
  the paths the reference file gives: `hypsometry/earth-3600000.npz` (ETOPO 2022 heights,
  land, ice sheets, node areas and coast distance on Earth's 3.6M-node mesh) and
  `continental-slope/earth-sea-3600000.npz` (ETOPO 2022 depths on the same mesh). They lie
  under `artifacts/research-notes/` until a later work package moves them to the default
  `artifacts/earth/`. The reference file says how each was made.
- **Cost.** About 1.5 minutes for Earth and two 3.2M builds.

## Generated history

The [history reference harness](history_reference/README.md) holds a ported stage, or
a whole century of the product, against the research prototype, and works out the
figures to keep of a whole history, from a prototype history or a product build, for
reading. Its figures report builds the reference scenario on the same seeds at two
commits and sets them side by side. The prototype and its world are not in the
repository.

## World water-piece connectivity

```powershell
.\.venv\Scripts\python.exe -m benchmarks.world_connectivity --output artifacts/world-connectivity.json
```

One fresh process per `--rows` value (default 90, 180, 360), with two deterministic
source-water graph constructions. The default source is public Four Shores;
`--source path/to/other.world.json` accepts another retained world without edits.
Records physical area bounds, graph components, fragmented source support, array
identity/bytes, source/runtime identity and native process peaks. Timings exclude
source preparation, shore/exposure fields, rendering and serialization. Peaks
include imports and allocator retention. No full-context memory or latency bound
is inferred. See the [measured implementation](../docs/research/authoring/2026-09-25-water-piece-connectivity.md).
