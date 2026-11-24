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

## Generated history

The [history reference harness](history_reference/README.md) holds a ported stage, or
a whole century of the product, against the research prototype, and works out the
figures a whole history must keep, from a prototype history or a product build. The
prototype and its world are not in the repository.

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
is inferred. See the [measured implementation](../docs/research/2026-09-25-water-piece-connectivity.md).
