# ADR-0194: Regional levels of a stitched planet read the same ground of Earth, finer

- Status: accepted 2026-12-29, for planets built with `--relief stitched`
- Date: 2026-12-29
- Builds on: ADR-0193 (stitched relief), ADR-0086 (regional tiles) and ADR-0088 (nested
  levels). Changes nothing for eroded planets.

## Context

A stitched planet takes its shapes from patches of Earth's land, but its regional levels
still enriched it with uplift and erosion: zooming in added the straight spurs that
stitching had removed. A patch is a real place, so there is no need to invent what lies
between two nodes of the planet: Earth's relief at a finer spacing says it.

## Decision

1. **The planet records its patches.** Stitching keeps where each block lies, which patch it
   took in which position, and which blocks make up each node's detail in which shares, with
   the broad heights the detail stands on. A build stores this in `planet.npz` (`stitch_*`).
   The library says how each patch was turned and mirrored on Earth, so any point of the
   planet has its place on Earth.
2. **Levels 1 and 2 are read, not eroded.** A tile's height is the planet's surface less what
   the planet itself read from Earth, sampled smoothly, plus Earth's relief at the tile's
   spacing. At the planet's nodes that is the planet's own height. Both levels read the
   planet, not each other, so level 2 needs no level-1 tiles, and a valley keeps its place
   from the world map down.
3. **Level 3 is enriched as before,** from level 2. Earth's relief at 200 m would be
   a hundred times the data, and at that spacing the display detail and the erosion give
   hillslopes their form.
4. **Water stays the planet's.** Lakes keep their levels and refined shores, and leave only by
   the planet's rivers. Every planet river draining eight nodes or more is laid through the
   tile's own low ground from the valley near one planet node to the valley near the next, and
   its bed only falls on the way; smaller streams follow the ground. Hollows are drained by a
   cut through their lowest rim.
5. **No warp.** Levels 1 and 2 have Earth's own bends, so their relief is sampled in place
   (`ReliefWarp` has no octaves there).
6. **The data stay on the machine.** Earth's relief at 30 arc seconds (ETOPO 2022, public
   domain) within the patches takes 206 MB, more than Git should carry. The tool that makes
   the library writes it beside the library (`earth_ground.tif`, ignored by Git), and it names
   the library it belongs to. Where it is missing, or belongs to another library, regional
   detail of a stitched planet stops with a message; nothing falls back to erosion.

## Consequences

- A stitched planet built before this decision does not know its patches. Its world map opens;
  its regional levels ask for a new build.
- A fresh clone draws no regional map of a stitched planet until the tool has run once, which
  needs a download of 1.5 GB. Eroded planets, the default, need nothing.
- Valleys still do not widen with the planet's rivers, and volcanoes stay as they were.

## Alternatives

- **Taking level 2 from level 1's surface.** Errors of the coarser reading would be carried
  down, and every level-2 tile would need the level-1 tiles around it.
- **Patches cut at 1 km in the package.** The patches overlap on Earth, so they hold three times
  the ground of one raster.
- **Lossy compression.** With heights within 2 m it takes 141 MB, still too much for Git, and
  puts 4 m steps into plains. JPEG 2000 at a tenth of the size loses the ridges of ranges
  (40 m rms on Tibet).
- **Terrain Diffusion for the zoom** ([report](../research/relief/2026-12-29-terrain-diffusion-trial.md)):
  strong at 90 m, but it needs a graphics card, 1.1 GB of weights and PyTorch, and invents what
  Earth already gives at these spacings. It stays a candidate for level 3.
