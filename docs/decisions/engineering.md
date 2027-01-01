# Decisions: Technology, speed and memory

## D26 — NPY/NPZ, Float32 GeoTIFF, Rasterio/Affine; GeoPackage, xarray/Zarr

**Disposition and conclusion**

**Used** numeric build archives and GeoTIFF exchange. Additional vector containers or
chunked/seasonal stores remain **deferred** until a consumer and measured size/read pattern
justify them. Storage format changes do not fix a terrain representation.

**Evidence / reason to revisit**

Build contract, [dependencies](../DEPENDENCIES.md), [storage
review](../research/engineering/2026-09-04-technology-and-world-systems.md#multidimensional-and-chunked-data). Revisit
in **M4-M6** only for actual publication or partial-read needs.

## D27 — Python/NumPy/native libraries, Numba, Rust/PyO3, CPU/GPU kernels

**Disposition and conclusion**

**2026-10-06: Numba used** at runtime for planet graph kernels (ADR-0085). The native rewrite is
scheduled for M5 and ports the stabilised planet core. **Used** Python for iteration with native
numerical libraries. Other acceleration and Rust migration are **deferred**, not ruled out.
Clear typed array/graph/stage boundaries limit future rewrite cost; no scheduled rewrite without
evidence.

**2026-10-19:** a full 3.2M-node build takes 8.5 min and 7.7 GiB. Erosion already runs in Numba
kernels and the rest in compiled libraries, so a native port is expected to give a constant
factor (perhaps 2–3×) and lower memory, not kilometre-scale planets. A hosted version would need
a background worker, a result cache and lower map memory first; the port is not required for it
(estimate).

**2026-12-02:** kernels are 42–45 % of a planet build and a cold compile costs 6.6 s, so no port
or ahead-of-time compile is planned; a build can write fewer maps and start from a kept ground
([ADR-0188](../adr/0188-a-planet-build-can-start-from-a-kept-ground.md)), a 3.2M-node build's
peak fell from 14.8 to 8.4 GiB by dropping one table
([report](../research/engineering/2026-12-02-planet-build-memory.md)), a regional window on that planet builds with tile
processes in 4.7 GiB where it ran out of memory
([report](../research/regional-maps/2026-12-03-regional-window-memory.md)), and tile processes share the kernel threads
([T33](regional-maps.md#t33---a-compiled-parallel-loop-for-the-regional-smoother)).

**Evidence / reason to revisit**

[Language and measurements](../research/engineering/2026-09-05-language-and-performance.md), [build
speed](../research/engineering/2026-10-19-planet-build-speed.md), [current dependencies](../DEPENDENCIES.md), R45-R47 in
TODO. Revisit a measured end-to-end bottleneck with Windows packaging, deterministic output and
complete workflow comparison.
