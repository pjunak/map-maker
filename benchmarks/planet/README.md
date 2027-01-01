# Planet development tools

Fixtures and measurements used to build and check `map-maker world planet`
([guide](../../docs/world-planet.md)). The [scorecard](../README.md#planet-scorecard) is in
`scorecard/`.

```powershell
# Deterministic fractal test world: polar and seam-crossing land, inland seas, islands.
.\.venv\Scripts\python.exe -m benchmarks.planet.synthetic_world --seed 7 --output artifacts/planet/worlds

# A sample geology recipe for that world (old interiors, young/worn belts, plateaus, basins).
.\.venv\Scripts\python.exe -m benchmarks.planet.sample_geology artifacts/planet/worlds/fractal-world.world.json --output artifacts/planet/worlds/fractal-world.geology.json

# Resolution sweep: relief statistics should converge as the mesh is refined.
.\.venv\Scripts\python.exe -m benchmarks.planet.sweep artifacts/planet/worlds/fractal-world.world.json --nodes 50000 200000 800000

# Landform scales of a build (range widths, valley spacing, river lengths vs Earth).
.\.venv\Scripts\python.exe -m benchmarks.planet.scale_metrics my-planet --json scales.json

# Straight against curved interpolation (T22): rebuild a finer build's relief, or an
# Earth DEM, from coarse mesh nodes with each interpolant and score it against the truth.
.\.venv\Scripts\python.exe -m benchmarks.planet.interpolation planet truth-build --output interp.json --crops crops
.\.venv\Scripts\python.exe -m benchmarks.planet.interpolation dem ETOPO_2022_v1_60s_N90W180_surface.tif --output earth.json

# The library of Earth's patches that `--relief stitched` reads (ADR-0193) and the same ground
# for its regional maps (ADR-0194), from Earth's relief on a sphere mesh and ETOPO 2022 at 30
# arc seconds, into a folder. A new library needs its hash in pipeline/planet_stitch.py.
.\.venv\Scripts\python.exe -m benchmarks.planet.relief_library earth-3600000.npz ETOPO_2022_v1_30s_N90W180_surface.tif made
```

Generated worlds and recipes are development fixtures, not authored canon. Keep
their outputs under ignored `artifacts/`. Reference data such as the Earth DEM
([source](../../docs/research/relief/2026-10-19-curved-interpolation.md#truths)) is
downloaded into ignored `artifacts/` for a run and deleted afterwards.
