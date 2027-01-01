# Decisions: Technology, speed and memory

How Map Maker is built and run: language, file formats, build identity, memory, and the rules
for heavy runs and tests. Packages and licences are in the
[dependency register](../DEPENDENCIES.md), the code's layers in the
[architecture overview](../architecture/README.md), the dated evidence in the
[research index](../research/engineering/README.md).

## Ground rules

- Python 3.14 for everything ([ADR-0001](../adr/0001-python-3-14.md)).
- No compatibility modes, old-format loaders or migrations
  ([ADR-0027](../adr/0027-develop-current-behavior-without-legacy-support.md)).
- Each stage derives its seed from its own fixed name (`named-stage-sha256@1`), so adding or
  moving a stage does not change the others
  ([ADR-0026](../adr/0026-version-named-terrain-stage-seeds.md)).
- A running build stops at safe points between steps, with no promise how soon. A cancelled build
  never looks complete ([ADR-0064](../adr/0064-cancel-generation-at-safe-checkpoints.md)).

## D26 — NPY/NPZ, Float32 GeoTIFF, Rasterio/Affine; GeoPackage, xarray/Zarr

**What holds now.** Builds keep their arrays as NPY and NPZ, export heights as Float32 GeoTIFF
through Rasterio, and write rivers as GeoJSON.

**Not adopted:** xarray, Zarr and GeoPackage. Nothing reads parts of a build yet, and a format
does not improve the terrain
([review](../research/engineering/2026-09-04-technology-and-world-systems.md#multidimensional-and-chunked-data)).

**Reopens** when something must read a small part of a large build, such as a web map, or when
builds are published for GIS users.

## D27 — Python/NumPy/native libraries, Numba, Rust/PyO3, CPU/GPU kernels

**What holds now.** Python with NumPy, SciPy, Pillow and Shapely, and Numba for loops over the
mesh ([ADR-0085](../adr/0085-generate-planet-relief-on-a-sphere-mesh.md)). No rewrite in Rust or
another language is planned.

- The heavy loops are machine code already: 80 Numba functions take 42–45 % of a planet build and
  36–38 % of a regional window. Most of the rest runs inside NumPy, SciPy and Pillow.
- Compiling them costs 6.6 s with an empty cache and is not what anybody waits for.
- A rewrite would make a build perhaps 1.4 to 2 times faster (an estimate). Its rounding would
  differ, so fitted constants and pinned references would have to be made again.
- Finer planets are limited by memory and time, not by the language. Estimates: 6 km spacing
  (12.8M nodes) needs 25–35 minutes and 15 GiB; 3 km does not fit this machine.
- A hosted version needs a background worker, a cache of results and less memory for maps before
  it needs a faster core.

**Rejected:** Numba's ahead-of-time compiler (deprecated), Cython or mypyc (under 10 %), and a
parallel smoother for regional tiles
([T33](regional-maps.md#t33---a-compiled-parallel-loop-for-the-regional-smoother)).

**Reopens** when a build must ship without Numba and LLVM, when meshes over 4M nodes are wanted,
or when the planet is accepted and its algorithms stop changing.

Evidence: [build speed](../research/engineering/2026-10-19-planet-build-speed.md),
[build memory](../research/engineering/2026-12-02-planet-build-memory.md), and the analysis
`artifacts/research-notes/compiled-code-analysis-2026-12-01.md` (not in Git). The
[first language report](../research/engineering/2026-09-05-language-and-performance.md) measured
the retired generator.

## Build identity

**What holds now** ([ADR-0187](../adr/0187-a-build-fingerprints-only-the-sources-that-can-run-in-it.md),
`adapters/build_identity.py`)

- A build records a hash of the sources that can run in it, and the versions of Python and the
  libraries. Terrain builds hash the four terrain layers; history builds hash `history/` as well.
  The desktop app and `cli.py` are in neither.
- The hash is taken at the start and at the end. If it changed, the build is refused
  ("changed during"). So those files must not be edited while a build or test runs.
- `tests/test_build_identity.py` fails when a hashed layer imports something outside the hash.

**Rejected:** hashing only the files imported at run time (late imports are missed), and separate
packages (see [One repository](#one-repository-one-package)).

## Kept ground

**What holds now** ([ADR-0188](../adr/0188-a-planet-build-can-start-from-a-kept-ground.md))

- `world planet --reuse-ground` keeps the ground after erosion and climate in the user's cache,
  the newest three. A later build starts from it when world, recipe, settings and the sources
  listed in `GROUND_SOURCES` are the same. The result equals a full build.
- It saves most of the time: 18 s instead of 92 at 200,000 nodes, 31 s instead of 162 at 800,000
  (both with `--maps relief`).
- It survives changes to the sea floor, wonders, land cover and maps. Lakes and ice are made
  inside the ground, so a change there erodes again.
- It is a private cache, not a format: about 0.5 KiB per node, so about 1.6 GiB at 3.2M nodes.

## Memory

**What holds now** (`application/build_memory.py`; builds
[measured](../research/engineering/2026-12-02-planet-build-memory.md), windows
[measured](../research/regional-maps/2026-12-03-regional-window-memory.md))

- A build asks for its estimated peak plus a fifth, and refuses when less is free. Otherwise the
  machine would page for half an hour. `--allow-low-memory` or "Build anyway" goes ahead.
- Planet builds, regional windows, opening a saved planet, the coast preview and the app's planet
  export are checked. A window takes as many tile processes as fit.
- A planet build peaks at 0.60 GiB + 0.292 per megapixel of map + 0.917 per million nodes:

| Build | Peak | The check asks for |
|---|---:|---:|
| 3.2M nodes, every map at 4,096 px | 8.4 GiB | 10.1 GiB |
| 3.2M nodes, `--maps relief` | 6.5–6.8 GiB | 8.1 GiB |
| 200,000 nodes, every map at 4,096 px | 5.7 GiB | |
| Level-1 window on a 3.2M planet, one process | 4.0 GiB | |
| The same with two tile processes | 4.75 GiB | |

- **The lesson of the largest fault:** one table of every node against 450 terranes took 10.7 GiB
  although only a few nodes needed it. Look for tables of nodes × something first.

Stitched relief with `--maps relief` peaked at 6.7–7.0 GiB at 3.2M nodes, inside the estimate.
**Not measured:** stitched relief with every map, recipes with rivers and lakes, more than two
tile processes, and levels 2 and 3. Any choice of maps other than relief alone is counted as
every map.

## Heavy runs

**What holds now** (`tools/heavy.py`; the rules are in [AGENTS.md](../../AGENTS.md#heavy-runs))

- One heavy run at a time on the whole machine, on 8 of 16 logical processors, under 70 % of its
  memory, ended after 30 minutes unless told otherwise.
- The reason: the machine resets when every core is loaded for minutes, and the cause was never
  found. Do not widen these limits before it is.

What the slowdown of November 2026 taught
(`artifacts/research-notes/slowdown-investigation-2026-12-01.md`, not in Git):

- The queue for the one place sets the pace. Three workers with heavy runs waited for 27 hours
  together; a second one only adds waiting.
- Work that stops unattended, after a freeze, an update or a usage limit, costs more than any
  slow build. Every run needs a time limit and results that survive it.
- Long-lived workers cost most: every call reads their whole context again. One fresh worker per
  package is cheaper.
- Open-ended research needs a stop rule. One 17-hour attempt ended without a commit.
- The full suite runs once per batch, not once per worker.

## Tests

**What holds now** ([tests guide](../../tests/README.md))

- Fast tier (`-m "not slow"`): about 5 minutes. Full suite: about 41 minutes, `--timeout 75`.
  One area: `-k planet`, `regional`, `history`, `world` or `ui`.
- CI runs `ruff`, `pyright` and the fast tier on Windows. The full suite runs only here.
- `SLOW_FILES` in `tests/conftest.py` lists files of over 15 s. They hold almost nine tenths of
  the suite's time.

**Rejected:** choosing tests by what imports the changed file. A change in the pipeline reaches
92 % of the suite's time.

## One repository, one package

**What holds now.** The layers separate the parts well enough. What tied them together were three
shared mechanisms, and two are solved: one hash for the whole package (now per subsystem) and a
planet build that kept nothing (now the kept ground and `--maps relief`). The third, regional work
without a fixed planet to compare on, is in the [TODO](../../TODO.md).

**Rejected:** several packages in one repository (220 files move, every path in the documents
changes, and the direction of imports is clean already) and several repositories (each shared
change becomes two commits and a pinned version).

**Reopens** with a second developer or a hosted version. Source:
`artifacts/research-notes/project-split-analysis-2026-12-01.md` (not in Git).

## Accepted for now

- **About 400 tuned constants and unnamed seed offsets** stand in the planet pipeline. Naming or
  moving them would change outputs, so they stay. Reopens once the planet is accepted.
- **Drawing maps at 4,096 px holds about 3.7 GiB,** so even a 50,000-node build peaks at 5.5 GiB.
  Nothing was tried. Reopens with a hosted version or smaller machines.
- **Kilometre-scale planets are out of reach.** Regional maps give that detail.
- **Dated reports and superseded ADRs** name commands, files and guides that are gone. They are
  records and are not rewritten.

Code to tidy (repeated helpers, long functions, pipeline work inside adapters) is in the
[TODO](../../TODO.md).
