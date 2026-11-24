# Runtime dependency register

The terrain application uses the following runtime dependencies. The
version range in `pyproject.toml` is authoritative; versions below are the
minimum accepted versions when the dependency was adopted.

This register lists adopted runtime packages and development-only validation
tooling. Evaluated
candidates are indexed in the [decision catalog](research/decision-catalog.md),
with [dated evidence](research/README.md). The [implementation plan](strategy/README.md)
orders their evaluation; adoption still requires an immediate
need, supported-platform validation, and a completed license review.

| Dependency | Minimum | Purpose | License |
|---|---:|---|---|
| CPython Tk/ttk | 3.14 / Tk 9 | Native desktop widgets, progress, and file dialogs | PSF / Tcl-Tk BSD-style |
| NumPy | 2.5.2 | Deterministic array computation on meshes and rasters | BSD-3-Clause |
| SciPy | 1.18.1 | KD-tree and Delaunay queries, sparse graphs and solvers, image filters and interpolation | BSD-3-Clause; retain bundled native notices |
| Pillow | 12.3.0 | Map images, in-app previews and PNG/WebP export | MIT-CMU |
| Shapely | 2.1.2 | Polygon validity, land coverage and distance-to-coast queries | BSD-3-Clause |
| svgelements | 1.9.6 | SVG shape/path parsing, transforms, and curve evaluation | MIT |
| Rasterio | 1.5.1 | Float32 GeoTIFF export of planet builds and regional windows through GDAL | BSD-3-Clause |
| Affine | 3.0.1 | Explicit sample-to-raster affine mapping | BSD-3-Clause |

Primary references:

- [Python Tkinter documentation](https://docs.python.org/3/library/tkinter.html)
- [NumPy licensing](https://numpy.org/doc/stable/license.html)
- [Pillow licensing](https://github.com/python-pillow/Pillow/blob/main/LICENSE)
- [Shapely project documentation](https://shapely.readthedocs.io/)
- [svgelements package page](https://pypi.org/project/svgelements/)

## Development-only schema validation

`jsonschema >=4.25,<5` (MIT) validates build manifests and documents against the
public schemas in tests. Version 4.26.0 and its dependency stack were verified
on Windows / CPython 3.14.7. It is installed through the `dev` extra and is not
needed by the build command or desktop runtime. Its `referencing` dependency
provides the offline schema registry used by those tests.
See the [validator documentation](https://python-jsonschema.readthedocs.io/en/stable/validate/).

## Compiled planet kernels

`numba >=0.68,<1` (BSD-2-Clause) with its `llvmlite` dependency (BSD-2-Clause with
LLVM's Apache-2.0-with-LLVM-exception notices) compiles the
[whole-planet](world-planet.md) graph kernels: Priority-Flood, receivers,
accumulation, implicit stream power, diffusion, Dijkstra and interpolation.
Numba 0.68.0 / llvmlite 0.50.0 were installed from Windows x64 CPython 3.14
wheels and exercised with NumPy 2.5.2. It is a runtime dependency since
ADR-0085. Planet manifests record the Numba and llvmlite versions as
`compiled_kernels`; the shared runtime identity used by other products is unchanged. Compiled kernels are cached
next to the package on first use. Retain llvmlite's bundled LLVM notices when
packaging.

The repository itself still needs a distribution license before a public
release. Dependency permissions do not license project-owned code.

## GeoTIFF runtime

Rasterio 1.5.1 and Affine 3.0.1 passed local Windows / CPython 3.14.7 checks.
The environment rechecked on 2026-09-13 reports GDAL 3.12.4 and PROJ 9.8.1. Build manifests
record these package/native versions. Rasterio and Affine are runtime
requirements because every planet build writes a GeoTIFF and exported regional
windows do too; native I/O stays inside adapters. Domain and numerical generation do
not import them.

The upstream [Rasterio license](https://github.com/rasterio/rasterio/blob/main/LICENSE.txt)
and [Affine license](https://github.com/rasterio/affine/blob/main/LICENSE.txt)
permit redistribution with attribution/notice retention. GDAL uses an
[MIT-style license](https://gdal.org/en/stable/license.html); PROJ has its own
[MIT-style notice](https://proj.org/en/stable/about.html#license).
When packaging native wheels, retain their bundled third-party notices too.


## Spherical distance runtime

SciPy 1.18.1 was installed from its Windows x64 CPython 3.14 wheel and exercised
with NumPy 2.5.2 for [geographic exposure](world-context.md). The installed license
permits redistribution under BSD-3-Clause and includes bundled native notices.
Retain all applicable wheel notices when packaging; no SciPy source is vendored.
Runtime identity includes its version. See [ADR-0075](adr/0075-measure-spherical-geographic-exposure.md)
and the [KDTree API](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.KDTree.html).
