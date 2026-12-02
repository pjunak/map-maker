# Planet build memory — 2026-12-02

Catalog entry: D27 in the [decision catalog](decision-catalog.md). Earlier figures:
[planet build speed](2026-10-19-planet-build-speed.md).

## Question

A 3.2-million-node planet build peaked at 7.7 GiB on 2026-10-19 and at 14.5–14.8 GiB in
late November, more than the machine usually has free beside the owner's programs. The
build's own memory check asked for 15 GiB and refused. Where does the memory go, and can
it come down without changing a number?

## Method

- **Machine and build.** As for the earlier report: Ryzen 7 9800X3D, 31 GB, Windows 11,
  Python 3.14. `map-maker world planet` of the Four Shores example with its recipe,
  default settings, 4,096 px maps, through the heavy-run guard on 8 of 16 processors.
- **Memory by stage.** The process's private bytes (its commit) were sampled ten times a
  second from inside the run and attributed to the stage whose progress message came
  last: the level at a stage's start and its highest point.
- **Allocation sites.** With Python's `tracemalloc` on, the largest allocation sites were
  listed at each new high point. It sees NumPy arrays; Numba's and the native libraries'
  own allocations show only as the gap to private bytes.
- **A quarter-size walk first.** Only 12 GiB was available, so the first run was 800,000
  nodes with the coupling, climate and calibration meshes cut to a quarter (200,000,
  50,000 and 25,000 nodes): the 3.2M code path at a quarter of the size, under a 10 GiB
  ceiling. The full size followed after the fix, under a 12 GiB ceiling.

## Results

**One table took the peak.** In the quarter-size run memory stood at 1.2 GiB and rose to
4.3 GiB for a few seconds as the final erosion pass began. The allocation site was one
line of `planet_tectonics._plates`:

```python
nearest = np.argmax(mesh.xyz @ centres.T, axis=1)
```

It builds a table of every node against every plate centre. For the 18 plates and the 30
older plates that is small. The minor belts added on 2026-11 stand on the sutures of 450
terranes (`TERRANE_COUNT`), and the table for them is 2.7 GiB at 800,000 nodes and
10.7 GiB at 3.2 million. The table only supplies a plate for nodes the walk over the mesh
did not reach, which on a connected mesh is none.

**The fix.** The nearest centre is looked up only for nodes the walk missed. The planet
is unchanged: the 200,000- and 800,000-node builds have the same elevation raster and
rivers as before, bit for bit.

**Memory by stage at 3.2 million nodes, after the fix** (one map, a build that erodes):

| Stage | Seconds | Begins (GiB) | Highest (GiB) |
|---|---:|---:|---:|
| Mesh | 35 | 0.5 | 5.9 |
| Calibration and first erosion pass (800k mesh) | 58 | 1.6 | 2.4 |
| Climate and calibration before the final pass | 48 | 2.0 | 4.3 |
| Final erosion pass | 144 | 2.6 | 4.9 |
| Lakes | 8 | 2.9 | 3.4 |
| Ice sheets | 92 | 2.6 | 3.3 |
| Measuring | 4 | 2.8 | 3.5 |
| Files, with one map | 29 | 2.9 | 6.5 |

The mesh's 5.9 GiB is the hull computation and passes in seconds. With every map drawn
the files stage reaches 8.4 GiB: about 1.5 GiB of ground and dozens of raster fields of
0.19 GiB each (4,096 by 2,048 pixels, three 64-bit channels) held while the maps are
drawn.

**Peaks by size** (peak committed memory of the whole run, every map unless noted):

| Nodes | 4,096 px maps | 2,048 px maps | Time (4,096 px) |
|---|---:|---:|---:|
| 50,000 | 5.54 GiB | 1.87 GiB | 65 s |
| 200,000 | 5.69 GiB | 2.01 GiB | 132 s |
| 800,000 | 6.23 GiB | | 199 s |
| 1,600,000 | 6.97 GiB | | 275 s |
| 3,200,000 | 8.43 GiB (6.45 with `--maps relief`) | | 419 s with `--maps relief` |

The peak is now linear in the node count: 0.60 GiB, plus 0.292 GiB per megapixel of map,
plus 0.917 GiB per million nodes, within 0.01 GiB of every row. The build's memory check
is refitted to that; with its margin of a fifth it asks for 10.1 GiB at 3.2 million
nodes where it asked for 15.

**The owner's world.** Aethelara at 3.2 million nodes, built as its reference build
`planet-3200k-v56-rift` was (seed 20261006, volcanic islands, no recipe):

- the same planet: the elevation raster, rivers, lakes, volcanoes, relief image and
  metrics equal the reference build's of 2026-11-24, bit for bit;
- memory while generating: 6.0 GiB for the mesh, 4.9 GiB in the final erosion pass;
- the files stage: 6.6 GiB with `--maps relief` (from the kept ground, 143 s in all).
  With every map it had reached 8.25 GiB when the run was ended: another program took
  6.5 GiB of the machine during the build, and the run's own watchdog stops it when less
  than 1 GiB stays available. The peak with every map is therefore at least 8.25 GiB,
  and by the example about 8.4 GiB.

## Not measured

- **Recipes with drawn ranges, rivers and lakes.** The 14.7–14.8 GiB of 2026-12-01 came
  from Aethelara builds with a drawn test range, whose calibration runs may hold more
  than a build without one. They lose the same 10.7 GiB, but their new peak was not
  measured: with 8.1 GiB available the memory check refused the build.
- **Regional builds at levels 2 and 3,** as before.

## How to obtain these results again

1. Sample `PrivateUsage` from `GetProcessMemoryInfo` in a thread of the build's own
   process, ten times a second, and note the last progress message with each sample.
2. Start `tracemalloc` with twelve frames before the build and take a snapshot whenever
   private bytes pass their last high point by a quarter of a GiB; list its largest
   sites by traceback.
3. For the quarter-size walk set `COUPLING_NODES`, `CLIMATE_NODES` and
   `CALIBRATION_NODES` of `pipeline/planet_ground.py` to 200,000, 50,000 and 25,000 and
   build 800,000 nodes.
4. Run each build through `tools/heavy.py --memory 12`, which also prints the peak
   committed memory of the run.

The scripts used are kept outside Git with the other trial scripts.
