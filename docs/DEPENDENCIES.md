# Dependency register

The packages Map Maker needs to run and to be developed, with their licences. The version ranges
in `pyproject.toml` are authoritative; "Lowest" below is the lowest version it accepts. What was
considered and not adopted is in the [engineering decisions](decisions/engineering.md).

A new dependency needs an immediate use, a check on Windows with Python 3.14, and a look at its
licence. When the program is packaged, keep the notices that come inside each wheel: SciPy,
Shapely, Rasterio and llvmlite carry compiled libraries with licences of their own.

**The repository has no licence of its own.** It needs one before anything is published; the
licences below do not cover the project's own code.

## To run

| Package | Lowest | Used for | Licence |
|---|---:|---|---|
| CPython with Tk/ttk | 3.14 / Tk 9 | everything; the desktop app's windows | PSF / Tcl-Tk (BSD style) |
| NumPy | 2.5.2 | arrays on meshes and rasters | BSD-3-Clause |
| SciPy | 1.18.1 | nearest points, Delaunay, sparse solvers, image filters | BSD-3-Clause |
| Numba with llvmlite | 0.68 | compiled loops over the mesh: drainage, erosion, diffusion | BSD-2-Clause; llvmlite also Apache-2.0 with the LLVM exception |
| Pillow | 12.3.0 | map images, previews, PNG and WebP | MIT-CMU |
| Shapely | 2.1.2 | polygons, land coverage, distance to the coast (GEOS) | BSD-3-Clause |
| svgelements | 1.9.6 | reading SVG shapes, transforms and curves | MIT |
| Rasterio | 1.5.1 | Float32 GeoTIFF files (GDAL and PROJ) | BSD-3-Clause; GDAL and PROJ MIT style |
| Affine | 3.0.1 | the pixel-to-map transform of those files | BSD-3-Clause |

- These are all the third-party imports of `src/`.
- Numba stores its compiled loops next to the package on first use. A planet build records the
  versions of Numba and llvmlite as `compiled_kernels`, and every build records the other
  versions, GEOS, GDAL and PROJ included, in its runtime identity
  ([ADR-0187](adr/0187-a-build-fingerprints-only-the-sources-that-can-run-in-it.md)).
- File formats stay in the adapters: domain and pipeline code imports no Rasterio.

## To develop

Installed with the `dev` extra; the program does not need them.

| Package | Used for | Licence |
|---|---|---|
| pytest | tests | MIT |
| ruff | lint and import order | MIT |
| pyright | type checks | MIT |
| jsonschema | checking builds and documents against the public schemas in tests | MIT |

The package itself is built with hatchling (MIT).

## Data in the program

| File | What it is | Source and licence |
|---|---|---|
| `src/map_maker/terrain/adapters/earth_relief.npz` (4.6 MB, in Git) | patches of Earth's relief for `--relief stitched` ([ADR-0193](adr/0193-relief-may-be-stitched-from-earths-patches.md)) | NOAA ETOPO 2022, public domain |
| `src/map_maker/terrain/adapters/earth_ground.tif` (205 MB, not in Git) | the same places finer, for regional maps of stitched planets ([ADR-0194](adr/0194-regional-levels-of-a-stitched-planet-read-earth-finer.md)) | the same; [how to make it](world-planet.md#earths-relief-for-regional-maps) |
