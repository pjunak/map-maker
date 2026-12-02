# ADR-0188: A planet build can start from a kept ground

- Status: accepted
- Date: 2026-12-02
- Builds on: ADR-0097 (the planet is made in two passes, the ground first) and ADR-0187
  (a fingerprint covers only the sources that can run).

## Context

A planet build erodes and then finishes. The first part ends in the **ground**: the mesh,
the forcing, the calibrated relief straight from erosion, the climate and the ordinary
volcanoes. The second part adds wonders and works out lakes, ice and the sea floor, and
the files follow. ADR-0097 keeps the ground in memory so the app can change wonders
without eroding again. Nothing kept it between runs.

On the Four Shores example, everything up to the ground takes 72 of 133 seconds at
200,000 nodes and 124 of 199 seconds at 800,000. A build made again for other maps,
another width, other wonders or after a change to how maps are drawn paid for it every
time. Sessions that tuned later stages wrote their own files of pickled ground to avoid
it, each time anew.

## Decision

1. **The ground can be kept.** With `--reuse-ground` (`ground_cache=` in the application
   layer) a build writes its ground to a per-user cache, and a later build with the option
   starts from a ground kept under the same identity. Without the option nothing is read
   or written; the desktop app does not use it yet.
2. **A ground's identity** is the hash of its inputs in canonical form (world and geology
   documents), every planet setting, the runtime identity over `GROUND_SOURCES`
   (`terrain/domain` and `terrain/pipeline`, with the versions of Python, the platform
   and the libraries) and the versions of Numba and llvmlite. Maps, files and the
   application layer are not in it, because they cannot change a ground: the test of
   ADR-0187 holds the pipeline's and the domain's imports inside themselves, and what
   adapters hand over is hashed as input.
3. **A build from a kept ground is the same build** as one that eroded: the same data
   and, by the usual rule, the same `base_sha256`. The manifest does not record where
   the ground came from.
4. **The cache is private and small.** It is written in Python's own serialization
   (pickle), which runs code when read, so it holds only grounds this installation made
   and is no build product: it lies in the user's cache folder (`planet-grounds`), never
   beside a build. The newest three grounds by use are kept.
5. **Failures are told.** A kept ground that cannot be read is reported and the planet
   erodes again; a ground that cannot be written fails the build, and the cache folder is
   made before any work.

## Consequences

- Measured on the Four Shores example with `--maps relief`, through the guard on 8 of 16
  processors:

  | Nodes | Build that erodes and keeps | Build from the kept ground | Ground on disk |
  |---|---:|---:|---:|
  | 200,000 | 92 s | 18 s | 99 MiB |
  | 800,000 | 162 s | 31 s | 393 MiB |

  Keeping the ground added no measurable time (92 s with and without). With every map
  drawn the 200,000-node build from a kept ground took 60 s against 133 s. Each pair
  of builds has the same `base_sha256`, elevation raster and rivers.

- A ground takes about 0.5 KiB per node on disk, so about 1.6 GiB at 3.2 million nodes
  (by proportion; not built).
- Any change under `terrain/pipeline` or `terrain/domain` makes kept grounds unusable,
  also a change to lakes, ice or the sea floor, which run after the ground. That is
  coarse on purpose: a ground used with code that did not make it would give a planet
  that looks valid and is not.
- Results do not change, so no algorithm identifier does.

## Alternatives

- **An identity per stage,** so that work on lakes or the sea floor keeps the ground. It
  needs the finishing pass moved out of `pipeline/planet.py` into modules of its own, so
  that imports can tell the two apart. Left for when that work resumes.
- **Trusting a named build's ground whatever the code,** as the pickled files did.
  Rejected: nothing would tell a stale ground from a fresh one.
- **The ground beside the build, or as a public archive.** A pickle in a folder that
  may be passed on is unsafe to open, and a described format for 25 nested fields is a
  large contract for a cache.

## Refinements

2026-12-02, from moving the making of the ground into `pipeline/planet_ground.py`:

- **The identity is narrower.** It hashes `GROUND_SOURCES`, now declared in that module:
  the module itself and every package source it imports, directly or through others (24
  of the pipeline's 49 modules), with the domain types as a whole. A test holds the list
  equal to those imports, in both directions.
- **What a kept ground now outlives:** changes to the finishing pass
  (`pipeline/planet.py`), the sea floor, wonders, river forks, land cover, natural
  features and the regional modules, as well as maps and files. This narrows decision 2
  and the second consequence above, and does the first alternative for the finishing
  pass.
- **What it still does not:** changes to lakes and ice. Erosion's own code reaches
  `planet_lakes.py`, and the ground's glaciated cover comes from `planet_ice.py`.
- **Checked at 200,000 nodes.** The build has the same elevation raster and rivers as
  before the move. A copy of the sources with `planet.py`, `planet_sea_floor.py`,
  `planet_wonders.py` and `adapters/planet_natural.py` edited started from the kept
  ground (0.3 minutes); with `planet_lakes.py` edited as well it eroded again
  (1.5 minutes).
