# The fastest belts — 2026-11-14

Follows [fast-rising belts](2026-11-13-fast-rising-belts.md#what-remains).
No decision: the erosion law stays as ADR-0141 made it.

## Question

Channels rising 1–3 mm/yr on Aethelara stood a third steeper than Earth's by channel
steepness (k_sn 249 against 181). Should the erosion law steepen less on the fastest
ground?

## Earth

**Pooled.** In the 2,215 basins dated by cosmogenic 10Be (OCTOPUS v.2, k_sn from
Copernicus GLO-90; [relief by erosion rate](../regional-maps/2026-11-11-relief-by-erosion-rate.md)),
median k_sn by erosion rate:

| mm/yr | <0.03 | 0.03–0.1 | 0.1–0.3 | 0.3–1 | 1–2 | 2–3 | 3–5 | >5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Basins | 550 | 541 | 450 | 395 | 168 | 49 | 42 | 20 |
| k_sn | 48 | 86 | 112 | 168 | 181 | 198 | 222 | 215 |

Above 0.3 mm/yr steepness barely grows.

**Within studies** of six or more basins spanning half a decade of rates, the reduced
major axis slope of log k_sn on log rate is a median 0.67 below 0.3 mm/yr (63
studies, 1,110 basins; a slope exponent of about 1.5) and 0.39 above it (31 studies,
483 basins; weighted 0.26; an exponent of 2.6–3.8). Earth's channels grow less steep
with rate on fast ground than ADR-0141's law, whose exponent tops out at 2.

**At the map's scale.** ETOPO 2022 averaged onto 12 km cells of the planet's own mesh
([hypsometry](2026-11-12-hypsometry.md)), steepest slope to a neighbour on land
without ice sheets, against the 3.2M Aethelara (v39):

| Height | Earth p25 / p50 / p90 | Aethelara p25 / p50 / p90 |
|---|---|---|
| All land | 0.0009 / 0.0028 / 0.0229 | 0.0021 / 0.0044 / 0.0161 |
| Below 200 m | 0.0004 / 0.0011 / 0.0053 | 0.0010 / 0.0022 / 0.0059 |
| 200–500 m | 0.0009 / 0.0023 / 0.0121 | 0.0019 / 0.0034 / 0.0116 |
| 500–1,000 m | 0.0022 / 0.0054 / 0.0247 | 0.0042 / 0.0066 / 0.0171 |
| 1–2 km | 0.0035 / 0.0101 / 0.0418 | 0.0065 / 0.0108 / 0.0252 |
| Above 2 km | 0.0111 / 0.0256 / 0.0784 | 0.0179 / 0.0282 / 0.0524 |

On the map Aethelara's steep ground is gentler than Earth's at every height, not
steeper, and its gentle ground is less flat: its relief is too uniform.

## Aethelara

**Where the excess sits.** In the steepness sample (drainage 1,000–100,000 km² between
12 km nodes) the channels rising 1–2 mm/yr have a median slope of 0.0154, below the
law's threshold slope S_c = 0.0175, and 42 % of them stand steeper than it; at 2–3
mm/yr all do, but only 71 reaches rise that fast. Erodibility there is not low (a
median 2.2e-6 against 7.7e-7 on all land).

**An exponent of 3.** E = K (A + A0)^m S (1 + S / S_c)^2 on the 200,000-node planet
with its climate pass, k_sn at 0.03–0.1 / 0.1–0.3 / 0.3–1 / 1–2 / 2–3 mm/yr and land
rising over 2 mm/yr (median / p90 height):

| Law | k_sn | Fast land |
|---|---|---|
| ADR-0141 (exponent to 2) | 54 / 104 / 157 / 230 / 403 | 2,675 / 3,844 m |
| Exponent to 3, S_c × 1 | 45 / 80 / 112 / 157 / 252 | 1,850 / 2,437 m |
| Exponent to 3, S_c × 2 | 53 / 101 / 147 / 211 / 357 | 2,413 / 3,354 m |
| Exponent to 3, S_c × 3 | 57 / 113 / 168 / 241 / 415 | 2,815 / 3,995 m |
| Earth | 86 / 112 / 168 / 181 / 198 | |

The ratio of the 1–2 to the 0.3–1 mm/yr bin stays 1.43–1.46 under every law (Earth
1.08): the reaches in those bins sit near the threshold slope, where the law's shape
changes little. Whatever lowers the fast bins lowers the middle ones too, and the fast
belts with them, where range A already stands lower than the Andes at Chimborazo.

## Conclusion

The excess steepness of the fastest channels is not visible on the maps: at the
mesh's scale Aethelara's steep ground is gentler than Earth's. A law steepening less
on fast ground would lower it further. The law stays.

## What remains

- **Relief is too uniform at the map scale.** At every height Earth's land has more
  nearly flat ground and steeper steep ground than Aethelara's (p25 slope 0.0009
  against 0.0021, p90 0.023 against 0.016).

Scripts are kept locally in `artifacts/research-notes/fast-belts/` (`ksn_bins.py`,
`steep_q.py`, `try_q.py`), not tracked in the repository.
