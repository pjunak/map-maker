# ADR-0127: Oxbow lakes beside meandering rivers

- Status: accepted (experimental product path)
- Date: 2026-11-10
- Extends the regional meanders (decision catalog D28) that
  [ADR-0112](0112-regional-waters-on-sphere-cells.md) fixes to the place, and
  follows [ADR-0126](0126-lakes-below-the-planet-mesh.md), which left oxbows
  undrawn.
- Evidence: [oxbow lakes beside meandering rivers](../research/regional-maps/2026-11-10-oxbow-lakes-beside-meandering-rivers.md).

## Context

Regional maps wind big rivers into meanders on gentle ground, but drew no
oxbows, the cut-off loops a migrating river leaves on its floodplain. Along ten of
Earth's meandering rivers (ESA WorldCover 2021 water, 10-25 m pixels) a median
0.2 oxbows lie within 1.5 meander wavelengths of the channel per wavelength of
channel (0.03 on the semi-arid Murray, 0.6 on the subarctic Koyukuk), a median
0.17-0.32 wavelengths from it. They are a median 9 channel widths long and 0.4
wide, curved so that their extent is 0.57 of their length.

## Decision

1. **From the bends.** Meandering rivers keep their bends (`MeanderBends`: valley
   line, phase, wavelength and swing). Each bend, identified by its landmark and
   count as its swing is, holds an oxbow with chance 0.2 times its channel
   length in wavelengths, half a wavelength over J0 of its swing, fading where
   the swing falls below the least bend's. Its place and shape are drawn from that
   identity, so every map that draws the bend draws the same oxbow.
2. **Shape.** A loop of the sine-generated curve turning 1.0-1.9 radians each
   way from its apex, lognormally 10 channel widths long (log spread 0.65, 4-40
   widths; a wavelength is 11 widths), 0.3-0.7 of the river's drawn width,
   tapering to 0.35 of that towards its ends, which fill first.
3. **Place.** Within a quarter wavelength up or down the valley from the bend's
   apex and within the bends' amplitude plus one wavelength across the valley
   line, apex pointing away from it, tilted up to 0.35 radians. Of five
   candidates the first is drawn that lies on land without lakes, playas, ice or
   molten rock, and clears the rivers and the oxbows drawn before it by half the
   river's width and at least a pixel; larger rivers come first.
4. **Water.** An oxbow holds water with probability rising from 0 at P/PET 0.2
   to 1 at 0.5 at its place, else it is a dry scar and not drawn.
5. **Drawing.** Oxbows are drawn as anti-aliased water lines with the rivers.
6. **Identity.** Window outputs change: `planet-blended-tiles-v27`.

## Alternatives considered

- **Loops turning 1.6-2.4 radians:** extent over length 0.38-0.49 against
  Earth's 0.57.
- **Three candidates within 0.6 wavelengths beyond the amplitude:** 0.13-0.17
  oxbows per wavelength were drawn, and 90 % lay within 0.4 wavelengths of the
  channel against 0.6-0.9 on Earth's Amazonian reaches.
- **Oxbows as lake cells of the window's hydrology:** they are thinner than a
  routing cell at every level, and the meanders they come from are drawn, not
  routed.

## Consequences

| `planet-3200k-v33`, 1,024 pixels | Meandering channel, wavelengths | Oxbows drawn | Per wavelength |
|---|---:|---:|---:|
| Basin plain province, 56.9° E 30.7° N (40 km) | 260 | 60 | 0.23 |
| The same, local map (10 km) | 66 | 11 | 0.17 |
| Temperate lowland province, 27.1° E 41.8° S | 73 | 9 | 0.12 |
| Southern lake district province, 64.8° E 62.1° S | 22 | 3 | 0.13 |
| Dry interior province, 135.1° E 10.9° S | 173 | 0 | 0 |

- On a synthetic meandering river oxbows match Earth's medians: 0.20 per
  wavelength, 8.6 widths long, 0.41 wide, extent 0.55 of length, 0.35
  wavelengths from the channel (90 % within 0.70).
- Region maps draw almost none: their meanders are only a few pixels long.
- Overlapping province maps 12 km apart share 73 % of oxbow pixels. Where the
  river's bends coincide its oxbows do; its bends coincide over 70 % of its
  length, as the river's discharge, and so its meander wavelength, differs between
  the windows.
- Drawing oxbows takes about 0.1 s per window.
- Oxbows do not change the relief, the hydrology or lake masks, and nested levels
  draw their own, as they draw their own meanders.
