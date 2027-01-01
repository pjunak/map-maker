# Research: Technology, speed and memory

- [Planet build memory — 2026-12-02](2026-12-02-planet-build-memory.md) finds what took a 3.2M-node build from
  7.7 to 14.8 GiB: one table of every node against the 450 terranes' centres, 10.7 GiB,
  used only for nodes the plate walk misses. Looked up for those alone, the same planet
  builds in 8.4 GiB with every map and 6.5 GiB with one, and the memory check is
  refitted to a peak that is linear in the node count.
- [Planet build speed — 2026-10-19](2026-10-19-planet-build-speed.md) times full builds
  at 200k, 800k and 3.2M nodes and finds the heavy loops already compiled, so a Rust port
  would give a constant factor and lower memory, not kilometre-scale planets. A hosted
  version would need a background worker, a cache and lower map memory before the port.
- [Language and performance — 2026-09-05](2026-09-05-language-and-performance.md)
  measures the generator at that date, recommends a bounded foundation/performance
  pass in Python, compares a future Rust migration and records R45–R47 gates.
- [Technology and world systems — 2026-09-04](2026-09-04-technology-and-world-systems.md)
  refreshes numerical, GIS, hydrology, storage, climate-model, classification,
  and licensing options and turns them into staged recommendations.
