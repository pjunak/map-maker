# ADR-0128: Meanders that agree between overlapping windows

- Status: accepted (experimental product path)
- Date: 2026-11-10
- Refines the bends fixed to the place of
  [ADR-0112](0112-regional-waters-on-sphere-cells.md) (decision 7) and the
  inherited drainage of level parents
  ([ADR-0088](0088-nested-regional-detail-levels.md)); follows
  [ADR-0127](0127-oxbow-lakes-beside-meandering-rivers.md), whose oxbows come
  from the bends.
- Evidence: [meanders that agree between overlapping windows](../research/regional-maps/2026-11-10-meanders-that-agree-between-overlapping-windows.md).

## Context

Overlapping province maps 12 km apart drew 73 % of a big river's oxbow pixels
alike, and about 70 % of its bends. Bends are fixed to the place at landmark
nodes, so the bends differed because the river did: redrawn with the other
window's drainage area, one window drew the other's meanders exactly. Two things
made that area differ:

- A level parent, a coarser-level patch built about each window, weighted its
  own nodes by the runoff its tiles erode with (0.1-13 near the test site) but
  took the planet's rivers in unweighted, as the planet counts them. Where its
  rim cut a river decided how much of the basin was weighted: two windows'
  parents gave a river 29,178 and 32,228 km² at the same node.
- Landmarks lay at least two wavelengths apart, and between two of them a
  river runs the whole number of bends nearest its own wavelength. A few per
  cent more water flipped that number and moved every bend between them: 10 %
  more drainage kept 89 % of the bends within a pixel.

## Decision

1. **Drainage counted once.** A level parent also keeps the drainage area that
   counts each node's own area once (`RegionalParent.drainage_area_m2`), as the
   planet and windows count it, and windows take inherited rivers' area from
   it. Tiles keep the weighted area they erode with.
2. **Landmarks half a wavelength apart.** A node is a landmark when its mark is
   the least within half a wavelength up or down the river, so the whole number
   of bends between two landmarks rarely changes with a few per cent of
   wavelength, and a change moves a bend or two.
3. **Bend rate eased.** The phase passes through the landmarks along a monotone
   cubic (Fritsch and Carlson 1980) instead of a rate fitted per stretch, so
   bends do not change length abruptly at a landmark, where close landmarks made
   loops meet.
4. **One bend per wavelength.** Fitting whole bends between landmarks under a
   wavelength apart adds bends; the river's own wavelength is stretched by 1.07,
   so drawn bends keep one per wavelength on average.
5. **Reaches from smoothed marks.** Some reaches wind more than others: the
   nodes' marks, rehashed and smoothed down the river over 1.5 wavelengths, give
   each point its share of the reach swing (0.55-1.05), instead of a factor
   drawn per eight bends counted from a landmark.
6. **Identity.** Window outputs change: `planet-blended-tiles-v28`.

## Alternatives considered

- **Level parents and windows routed on world-fixed domains** (a patch per
  world-fixed site, shared by the windows near it). Windows near the same site
  would agree exactly, but those near different sites as before, and each patch
  and window would route several times the area.
- **Wavelengths rounded to fixed steps.** A small difference still changes the
  step near its edges, as often as it changed the bend count, and bends would
  jump in size along a river.
- **Weighted drainage for the planet's rivers too.** It would make every level
  count alike and let rivers carry their basins' runoff, but it changes the
  tiles' erosion; it is left to its own decision.
- **Landmarks half a wavelength apart with a rate fitted per stretch:** loops met
  in 2-7 of 40 synthetic rivers.
- **Landmarks 0.35 wavelengths apart:** no better agreement, and 27 % more bends
  to stretch away.

## Consequences

| Overlapping pair (Aethelara `planet-3200k-v33`) | Meanders within 1 px, before → after | Oxbow pixels | River ink |
|---|---:|---:|---:|
| Basin plain province, 12 km apart | 0.911 → 0.991 | 0.73 → 0.95 | 0.94 → 0.99 |
| Basin plain province, 25 km apart | 0.696 → 0.959 | 0.35 → 0.87 | 0.84 → 0.98 |
| Temperate lowland province, 12 km apart | 0.999 → 0.995 | (4 px) → 0.99 | 1.00 → 1.00 |
| Basin plain local map, 3 km apart | 1.000 → 0.969 | 1.00 → 1.00 | 1.00 → 0.99 |

- On the local maps 3 km apart one stretch near a window's rim, where the
  windows' drainage differs by 2 %, moved its bends.
- Local maps 8 km apart disagree before and after (0.15 and 0.20): one window
  drains the 28,000 km² river back out across its routing rim near where it
  takes it in. That seam is in how windows take inherited rivers in.

- A synthetic river whose wavelength is 5 % longer keeps 97-99 % of its bends
  within a pixel, against 84-93 % before.
- Bends vary in length about as Earth's do: half-bends' coefficient of
  variation is 0.29, against 0.34-0.61 on eight of Earth's meandering rivers and
  0.11 before. No loops meet on 40 synthetic rivers.
- Province and local maps' rivers carry the drainage the region map gives them:
  on the basin plain the province's big river drained 1.30-1.65 times the
  region's and now 0.90-0.98. In wet basins, where the parent weighted its own
  nodes up, big rivers drain less than before and are drawn narrower, with
  shorter bends and smaller oxbows; in dry ones more rivers meander.
- Windows still route a river 0.5-8 % more or less water where they cut its
  catchment differently; drawn widths follow it.
