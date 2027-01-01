# Research: Technology, speed and memory

Dated reports, newest first. They are evidence and are not updated; what holds now is in
[the decisions](../../decisions/engineering.md).

- [Planet build memory](2026-12-02-planet-build-memory.md) (2026-12-02): one table of every node
  against 450 terranes took 10.7 GiB and was needed for a few nodes only. Without it a 3.2M-node
  build peaks at 8.4 GiB instead of 14.8, and the peak grows in a straight line with the nodes.
  The memory check uses this fit.
- [Planet build speed](2026-10-19-planet-build-speed.md) (2026-10-19): the heavy loops are
  compiled already, so a rewrite gives a constant factor, not kilometre-scale planets, and a
  hosted version needs a worker, a cache and smaller maps first. That holds. Its times and its
  7.7 GiB are replaced by the report above.
- [Language and performance](2026-09-05-language-and-performance.md) (2026-09-05): measures the
  retired local generator and prefers Rust if a rewrite is ever needed. Its figures no longer
  apply; the present answer is [D27](../../decisions/engineering.md).
- [Technology and world systems](2026-09-04-technology-and-world-systems.md) (2026-09-04): a
  survey of libraries and models. SciPy and Rasterio were adopted. Landlab, xarray, Zarr and
  climlab were not: erosion and climate are the project's own code.
