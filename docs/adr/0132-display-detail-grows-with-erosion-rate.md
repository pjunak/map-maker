# ADR-0132: Display detail grows with erosion rate

- Status: accepted (experimental product path)
- Date: 2026-11-11
- Refines Earth's relief about a mesh and the slope factor of
  [ADR-0122](0122-display-detail-adds-earths-relief-below-each-mesh.md) (decision
  catalog D28).
- Evidence: [relief about a mesh by erosion rate](../research/regional-maps/2026-11-11-relief-by-erosion-rate.md).

## Context

Display detail adds the relief Earth has about each level's mesh spacing s,
`s × 0.115 (1 − exp(−t / 0.22))` rms at resolved slope t, fitted on five ranges, and
colours and hillshade see finer levels' slopes scaled to level 1 by
`((s + 300 m) / 5.3 km)^0.5`, Earth's average steepening between levels. The two
ranges that erode fastest carried 1.11–1.14 times that relief and the three slow ones
0.79–0.83; Aethelara's steepest province stood at 25.4° on ground with more than
1.6 km of relief within 5 km, against the Annapurna's 30.0°, and its local maps drew
1.2–1.4 times the law.

In 1,826 basins dated by cosmogenic ¹⁰Be (OCTOPUS) relief about a mesh grows with
the basin's erosion rate until the ground stands at threshold slopes about that
spacing, and the rate where it stops grows with the spacing. Below a 1 km mesh,
slopes of fast-eroding basins steepen less: ×1.33 from pixels of 333 m to 67 m
against ×1.6 on slow ground.

## Decision

1. **Relief by rate.** Earth's relief about a band of spacing s is the law above
   times a share that depends on the ground's erosion rate (`erosion_relief`): the
   share at saturation from the saturation rate up, divided by a factor for each
   tenfold slower rate (ground slower than 5 mm/kyr counts as 5), interpolated in
   log spacing between:

   | Spacing | Share at saturation | Saturation rate | Factor per tenfold slower |
   |---|---:|---:|---:|
   | 200 m | 0.89 | 0.10 mm/yr | 1.19 |
   | 1 km | 1.19 | 0.57 mm/yr | 1.16 |
   | 5 km | 1.55 | 1.4 mm/yr | 1.39 |

2. **Uplift stands in for the rate.** Windows keep the parent's rock uplift (steady
   and pulse) at their pixels; at steady state ground erodes as fast as it rises.
3. **Slopes steepen less below 1 km on fast ground.** The slope factor's exponent
   below a 1 km mesh falls from 0.5 on ground eroding slower than 0.15 mm/yr to 0.3
   faster than 0.84 mm/yr, log-linearly between: from province to local, slopes are
   taken to steepen ×1.61 on slow ground and ×1.33 on fast ground. From region to
   province it stays ×2.02 (dated basins: ×2.1–2.2 at every rate).
4. Display only: tiles, exported relief and the regional algorithm do not change.

## Alternatives considered

- **One share by rate at every spacing** (the 1 km fit): between slow and fast
  ground Earth's relief differs ×1.25 about 200 m and ×2.3 about 5 km.
- **Relief by rate with ADR-0122's slope factor:** over the central 20 km, local
  maps of the three fast sites read 1.9–5.7 luminance levels brighter than their
  province (HEAD 0.7–3.7). Their slopes now steepen from province to local as the
  Annapurna's do (×1.22 on range A at pixels a third of the spacing, ×1.43 before),
  and the factor took them to steepen ×1.61. With the factor by rate the step is
  0.5–4.2.

## Consequences

| Aethelara `planet-3200k-v33` | Range A | Range C | Volcano |
|---|---|---|---|
| Uplift (mm/kyr) | 3,080 | 1,540 | 830 |
| Province relief about its mesh ÷ Earth's at its rate | 0.94 → 1.01 | 0.97 → 1.06 | 0.70 → 0.79 |
| Local relief about its mesh ÷ Earth's at its rate | 1.37 → 1.25 | 1.34 → 1.19 | 1.30 → 1.17 |
| Province slope, ground with > 1.6 km relief | 25.4° → 27.9° | 20.6° → 22.0° | 20.6° → 22.2° |
| Local slope, ground with > 1.6 km relief | 34.8° → 33.7° | 24.6° → 24.4° | 27.5° → 27.1° |

- The steepest province stands at 27.9° on ground with more than 1.6 km of relief
  (Annapurna 30.0°); local maps of the fast ranges lose some speckle and keep their
  ridges.
- Region maps of the fast ranges gain relief about their 5 km mesh (0.73 → 0.96 of
  the five-range law on range A) but stay at 0.62 of what Earth's fast basins carry.
- Nested tone at the four sites, levels drawn at a third and an eighth of their
  spacing, keeps within 4.4 luminance levels (HEAD 3.8); the step between province
  and region moves by up to 1.9 levels, as region maps of the fast ranges gain
  relief about their 5 km mesh.
- Slow ground changes little: the temperate lowland's maps are unchanged; over
  Aethelara's median uplift (96 mm/kyr) detail about 5 km and 1 km is 1.06 times
  the law and about 200 m 0.88.
