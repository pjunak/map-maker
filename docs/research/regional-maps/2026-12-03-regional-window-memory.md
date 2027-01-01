# Regional window memory — 2026-12-03

Catalog entry: D27 in the [decision catalog](../../decisions/engineering.md). Earlier figures:
[planet build memory](../engineering/2026-12-02-planet-build-memory.md).

## Question

A level-1 window on a 3.2-million-node planet could not be built with tile processes on
a machine with 5–6 GiB available, which is what this one usually has free beside the
owner's programs. The scripts of the regional work held themselves to two tile
processes and skipped windows for memory. Where does the memory go, and can it come
down with the same tiles?

## Method

- **Machine and window.** As for the earlier report. `map-maker world region` of
  Aethelara's 3.2M reference planet (`planet-3200k-v56-rift`), level 1, 200 km about
  129.966° W 1.862° S (five tiles), 1,024 px, a new tile cache for every run, through
  the heavy-run guard under a 6 GiB ceiling. The same window on a 200,000-node Aethelara
  planet, and two windows of the Four Shores example at 200,000 nodes, give the
  dependence on size and world.
- **Memory of every process.** Private bytes and working set of each process the run
  starts, and the machine's available memory, four times a second. The run is ended
  when less than 0.8 GiB stays available.
- **Allocation sites and time.** `tracemalloc` on the build in one process, as in the
  earlier report; `cProfile` on the window with its tiles already cached.

## Results

**Before.** With two tile processes the window was ended twice for memory. The build's
own process reached 5.4 GiB while it loaded the planet, before any tile was started; a
trace of that load failed at the ceiling inside `planet_mesh.mesh_from_triangles`. With
that mended, each tile process held 1.64 GiB a second after it started, for its own
copy of the planet, and the machine was out of memory again.

**Assembling the mesh.** A build stores a mesh as nodes and triangles, and every load
assembles neighbours, edge lengths, weights and areas again. The function held every
table of the half-edges at once, each 0.3 GiB at 3.2 million nodes, and sorted copies
of them. It now drops each table once it is used, reads both ends of an edge from the
sorted key instead of ordering two more tables, and measures edge lengths a million
edges at a time. The arrays are the same bit for bit on a tetrahedron, on spheres of
3,000, 50,000 and 800,000 nodes with a third of their triangles turned inward, and on
patches with a boundary. Its traced peak at 800,000 nodes fell from 1,344 to 385 MiB,
and loading the 3.2M planet now peaks at 2.3 GiB. The same function assembles every
tile's mesh and the planet build's.

**One copy of the planet for the tile processes.** The build wrote the job, with the
whole parent planet, to a file that each tile process unpickled into a copy of its own.
The job's arrays are now written beside its pickle, and a tile process maps the file:
its arrays are read-only views of the one mapping
([`shared_pickle.py`](../../../src/map_maker/terrain/adapters/shared_pickle.py)). All five
tiles of the 3.2M window are equal, array for array, built by two tile processes and
built in one process; so are the five of the 200k window.

**After** (Aethelara, five tiles; peak committed memory of the whole run):

| Planet | Processes | Time | Peak |
|---|---|---:|---:|
| 3.2M | one | 144 s | 3.95 GiB |
| 3.2M | two tile processes | 117 s | 4.75 GiB |
| 200k | one | 98 s | 2.38 GiB |
| 200k | two tile processes | 84 s | 2.34 GiB |

A tile process holds 1.40 GiB at 3.2 million nodes and 0.77 GiB at 200,000. While the
tile processes work, the 3.2M run holds 4.2 GiB with a moment at 4.7 GiB, which leaves
1.4 to 1.9 GiB for the build's own process; that process's peak, 3.8 GiB, is a second
of blending the window after they have ended. In one process the tile stage adds
0.5 GiB to the loaded planet, the node search of the planet's mesh included. Four Shores at 200,000 nodes, in one process: 2.29 GiB with
four tiles (200 km) and 2.10 GiB with eleven (500 km).

**The memory check.** The estimate dated from before the windows worked out their
waters and said 1.6 GiB for the 200k window that takes 2.4 GiB. It is refitted to the
builds above: 2.15 GiB, 0.52 GiB per million nodes and 0.029 GiB per tile for blending,
or, when that is more, what the tile processes need together while they work (the
build 0.5 GiB and 0.45 GiB per million nodes, each tile process 0.73 GiB and 0.21 GiB
per million nodes). Eight tile processes on a 3.2M planet come to 13 GiB, 16 GiB with
the check's margin.

**Tile processes that fit.** A window left to choose its tile processes (`--workers 0`,
and the app) asked for up to eight and was refused, or built anyway and paged. It now
takes as many as the available memory has room for by that estimate, says so when that
is fewer, and is refused only when not even one process fits. A number the caller
states still stands and is checked as before.

**Where a window's time goes** (3.2M, tiles cached, one process, 67 s in all):

| Part | Seconds |
|---|---:|
| Loading the planet | 29 |
| of it: the world map with its polar land, worked out from the drawing | 16 |
| of it: reading the drawing | 5 |
| Blending the window | 26 |
| of it: its waters | 12 |
| of it: its coast | 5 |
| Writing the region | 9 |

No stage stands out but the world map, which every `world region` works out again. It
is exact geometry that every planet depends on, so it was left alone. A script that
builds several windows of one planet avoids it by loading the planet once
(`read_planet_parent`, then `region_window` and `export_region` for each window).

## Not measured

- **More than two tile processes on the 3.2M planet.** They need 8 GiB and more; the
  machine had 4.6 GiB available. The estimate for them is the two-process figures
  carried on.
- **Levels 2 and 3,** as before.
- **Sharing the planet mesh's node search** among tile processes. Each builds its own
  now. It is a part of the 0.63 GiB a tile process holds more at 3.2 million nodes than
  at 200,000; how large a part was not separated.

## How to obtain these results again

1. Start the window as a child of a script that lists its descendant processes four
   times a second and reads `PrivateUsage` and the working set of each
   (`GetProcessMemoryInfo`) and the machine's available memory
   (`GlobalMemoryStatusEx`).
2. Run it through `tools/heavy.py --memory 6` with `--allow-low-memory` and a new
   `--cache`, once with `--workers 1` and once with `--workers 2`.
3. Compare the two caches' tiles array by array.
4. For the mesh, call `mesh_from_triangles` of the commit before and of this one on the
   same nodes and triangles under `tracemalloc` and compare every array of the result.

The scripts used are kept outside Git with the other trial scripts.
