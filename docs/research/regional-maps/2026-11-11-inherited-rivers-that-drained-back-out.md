# Inherited rivers that drained back out — 2026-11-11

Decision: [ADR-0129](../../adr/0129-inherited-rivers-do-not-leave-beside-their-entry.md).
Catalog entry: D28 in the [decision catalog](../../decisions/maps-and-app.md).
Follows the plan's "inherited rivers that drain back out of a window" item, found
in the [meander report](2026-11-10-meanders-that-agree-between-overlapping-windows.md#overlapping-windows).

## Question

Two local maps of Aethelara's basin plain 8 km apart (`planet-3200k-v33`,
56.9° E 30.7° N, 10 km radius, level 3) disagreed about its 28,000 km² river: one
drew it across the map, the other a 2,000 km² tributary along the same course.
Why did the second lose the river, and how can every window keep the rivers it
inherits?

## Method

Window B (shifted 8 km east) composed from cached tiles, with its routing
captured: the parent river steps crossing its routing circle (12.5 km), the cell
the inflow entered at, the path its water took, and the heights along the
parent's course. Pairs and other windows as in the meander report.

## What happened

- The level-2 parent's river crosses B's routing circle 12.4 km east of its
  centre and runs west through it, leaving 12.4 km north-west.
- B took it in at the crossing: the water there ran 277 cells before reaching
  an outlet, more than a parent spacing (1 km), so the entry rule held.
- The ground is a basin plain held level: half of B's cells lie within
  5 cm of 633.4 m. The planet's channel is cut 2.4 m into it (631.0 m) but
  crosses the rim a kilometre south of the parent's crossing, and a sill of
  632.8 m inside separates that reach from the channel's run west.
- The inflow ran 3 km across the plain into that reach, filled it and left
  across the rim at 631.0 m, a kilometre from its entry and beyond the entry
  walls, which reach a parent spacing. In B's interior the channel then carried
  only local water.
- No cell within 1.3 km of the crossing drains more than 1.7 km inward, so
  choosing a different entry cell would not have helped.

## Sealing the rim where a river leaks

After routing, the outlet each inflow of a river of the drawn size reaches is
found. Where that outlet lies beyond the rim nearer to a parent river's entry
than to any parent river's exit, the rim within a parent spacing of it is raised
like an entry wall and the water routed again, up to four times. Water reaching
the sea or a lake, or leaving nearer an exit, is left alone, as are the
window's own streams.

In window B the sealed rim holds the reach: the river now fills it, spills over
the sill and leaves 0.6 km from where the parent's river leaves.

| Local maps 8 km apart | Before | After |
|---|---:|---:|
| Big river's drainage, B / A | 0.07 | 0.985 |
| Meanders within 1 px (shared rivers) | 0.20 | 0.965 |
| River ink within a pixel | 0.63 | 0.99 |
| Oxbow pixels within a pixel | 0 | 1.00 |
| Lake pixels in B | 79 | 79 |

## How often windows leaked

Twelve windows: the basin plain's region, province and local maps and the
province and local maps shifted 3-25 km, two temperate lowland provinces and the
southern lake district, dry interior and northern lake district provinces.

- 3 of the 25 inflows of rivers of the drawn size left beside their entry: a
  2,100 and a 2,500 km² tributary in the basin plain provinces shifted 12 and
  25 km, and the 27,000 km² river in the local map shifted 8 km. All three
  windows lie on the level basin plain.
- After sealing, none leaves beside its entry.

Overlapping pairs (meanders on rivers both windows draw, within a pixel; ink
within a pixel), with `planet-blended-tiles-v28` and now:

| Pair | Big river's drainage, B / A | Meanders | Oxbow pixels | River ink |
|---|---:|---:|---:|---:|
| Basin plain province, 12 km apart | 0.94-0.96 → 1.02-1.03 | 0.991 → 0.980 | 0.95 → 0.93 | 0.99 → 0.99 |
| Basin plain province, 25 km apart | 0.92-0.93 → 1.00-1.02 | 0.959 → 0.981 | 0.87 → 0.94 | 0.98 → 0.99 |
| Basin plain local map, 3 km apart | 0.995 → 0.995 | 0.969 → 0.969 | 1.00 → 1.00 | 0.99 → 0.99 |
| Basin plain local map, 8 km apart | 0.07 → 0.985 | 0.20 → 0.965 | 0 → 1.00 | 0.63 → 0.99 |
| Temperate lowland province, 12 km apart | – | 0.995 → 0.995 | 0.99 → 0.99 | 1.00 → 1.00 |

The shifted provinces' leaking tributaries now join the big river, which brings
its drainage within 3 % of the other window's. On the 12 km pair the bends
moved on one more stretch even so: with drainage a few per cent apart, which
stretches keep their bends is a matter of where landmark fits fall.

## What remains

- Level parents take the planet's rivers in at their own boundaries by the same
  kind of rule; whether they leak there is not measured.

## Disposition

Adopted as ADR-0129 (`planet-blended-tiles-v29`). Scripts are kept locally in
`artifacts/research-notes/meander-agreement/` (`entry.py`, `seal_debug.py`,
`seal_survey.py`, `atlas.py`, `discharge.py`, `pair_meanders.py`,
`ink_agree.py`), not tracked in the repository.
