# Coastal plains — 2026-11-17

Catalog entry: D11 in the [decision catalog](../../decisions/relief.md).
Follows [lowlands outside basins](2026-11-17-lowlands-outside-basins.md#what-it-points-to).
Decision: [ADR-0150](../../adr/0150-rivers-build-delta-plains.md).

## Question

Earth's low coastal land is largely built by deposition, and Aethelara's coast rises
straight from the sea. How much of Earth's low coastal land lies at river mouths, and
how does it scale with the river?

## Earth

HydroRIVERS v1.0 (Lehner and Grill 2013; the six continental shapefiles, about 480 MB
zipped, fetched 2026-11-17 and deleted after the item): 98,961 reaches end at the ocean
(no reach downstream, not endorheic), 84 of them draining over 100,000 km². Each mouth
is the centre of its reach's box. ETOPO 2022 on the planet's 3.6M-node mesh
([hypsometry](2026-11-12-hypsometry.md)); low coastal land is land below 25 m within
200 km of the coast, 3.76 % of Earth's land without its ice sheets, 79 % of it nearly
flat.

**Near mouths.** 67 % of it lies within 100 km of a mouth with at least 10 m³/s, 53 %
of one with at least 100 m³/s.

**Per mouth.** The low land nearer to a mouth than to any other mouth draining at least
1,000 km², within 300 km:

| Drainage area | Mouths | Earth median / mean | Aethelara v46 |
|---|---:|---|---|
| 1,000–10,000 km² | 2,810 | 281 / 951 km² | 0 / 377 km² |
| 10,000–100,000 km² | 578 | 702 / 1,783 km² | 140 / 714 km² |
| 100,000–1,000,000 km² | 71 | 2,386 / 3,370 km² | 700 / 1,538 km² |
| Over 1,000,000 km² | 13 | 2,526 / 6,154 km² | 1,050 / 3,137 km² |

It grows about as drainage area^0.46. A delta of that area in a half-disc has a
radius of about 13 km (median) to 25 km (mean) for a river draining 3,000 km², growing
as area^0.23. By discharge the picture is the same: 140 / 421 / 982 / 2,737 km²
(medians) for mouths of 10–100, 100–1,000, 1,000–10,000 and over 10,000 m³/s, against
Aethelara's 0 / 140 / 420 / 280.

## Trials

3.2M builds with delta plains: ground below 100 m within r × (A / 3,000 km²)^0.23 of a
mouth draining A ≥ 1,000 km² (at most 80 km) sinks and fills like a basin.

| Deltas | Low coastal land (% of land) | Flat | Coastal land flat, 0–12 / 12–25 km |
|---|---:|---:|---|
| None (v46) | 2.04 | 70 % | 10 / 13 % |
| 15 km, graded by drainage area, with fans | 2.03 | 70 % | |
| 20 km, at the plain floor gradient, with fans | 2.46 | 76 % | |
| 40 km, at the plain floor gradient, with fans | 2.92 | 82 % | |
| 20 km, at the plain floor gradient, no fans (v47) | 2.92 | 81 % | 22 / 21 % |
| Earth | 3.76 | 79 % | 20 / 22 % |

Graded like other plains, a delta's fill rose by its drainage-area gradient and by the
piedmont fans of the higher ground beside it, and gained no low land. Graded at the
plain floor gradient and kept free of fans, it stays at sea level's grade.

## Effects

**The 3.2M build** (`sphere-mesh-stream-power-v47`):

- **Coast.** Land within 12 / 12–25 / 25–50 / 50–100 km of the shore is 22 / 21 / 13 / 12 %
  nearly flat (v46 10 / 13 / 11 / 12; Earth 20 / 22 / 22 / 22). 12.6 % of land within
  100 km of the shore stands below 25 m (8.6 %; Earth 16.3 %).
- **Per mouth**, low land by drainage class: medians 140 / 490 / 1,260 / 1,750 km², means
  547 / 981 / 1,952 / 4,187 km² (Earth 281 / 702 / 2,386 / 2,526 and 951 / 1,783 /
  3,370 / 6,154).
- **All land**: 23.4 % nearly flat (22.5; Earth 26.0), 42 / 25 / 12 / 8 / 0 % by height
  (39 / 25 / 12 / 8 / 0; Earth 47 / 26 / 12 / 10 / 6). Heights, ranges and lakes barely
  change (678 lakes, 1.6 % of the land).
- **Seed 1337**: low coastal land 3.37 % of its land (2.32 %), 77 % flat (67 %); all
  land 24.1 % flat (23.1 %).

## What remains

- **Coastal land 25–100 km inland** stays about half as flat as Earth's (12–13 % against
  22 %).
- **Low coastal land** is 2.92 % of the land against Earth's 3.76 %; Earth's also comes
  from plains emerged since the ice age and passive-margin coastal plains away from
  river mouths.

Scripts are kept locally in `artifacts/research-notes/coastal-plains/` (`mouths.py`,
`low_coast.py`, `per_mouth.py`, `deltas.py`, `dl_build.py`, `trials.sh`; `mouths.npz`
keeps the 98,961 mouths), not tracked in the repository.

## References

- Lehner, B. and Grill, G. (2013). Global river hydrography and network routing:
  baseline data and new approaches to study the world's large river systems.
  Hydrological Processes 27, 2171–2186.
