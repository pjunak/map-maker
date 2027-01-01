# Coastal belt — 2026-11-17

Catalog entry: D11 in the [decision catalog](../../decisions/relief.md).
Follows [coastal plains](2026-11-17-coastal-plains.md#what-remains).
No decision: no tested change moved it enough.

## Question

With delta plains (ADR-0150), land within 25 km of Aethelara's shore is as flat as
Earth's, but 25–100 km inland it is 12 % nearly flat on 12 km cells against Earth's
22 %. What is that band made of?

## Earth and Aethelara

ETOPO 2022 on the planet's 3.6M-node mesh ([hypsometry](2026-11-12-hypsometry.md)),
sediment from CRUST1.0 ([gentle ground](2026-11-16-gentle-ground.md)), against the 3.2M
v47 build. The band 25–100 km from the coast is 13.4 % of Earth's land without its ice
sheets and 14.4 % of Aethelara's.

| Earth | Share | Flat | Median slope | Median height |
|---|---:|---:|---:|---:|
| On more than 1 km of sediment | 38 % | 31 % | 0.0023 | 116 m |
| On 0.1–1 km | 37 % | 19 % | 0.0053 | 266 m |
| On less than 0.1 km | 25 % | 12 % | 0.0059 | 328 m |

| Aethelara | Share | Flat | Median slope | Median height |
|---|---:|---:|---:|---:|
| Basins and deltas | 34 % | 35 % | 0.0017 | 64 m |
| Shields | 29 % | 2 % | 0.0081 | 272 m |
| Active margins | 26 % | 0.2 % | 0.0236 | 565 m |
| Hill country, minor and great ranges | 12 % | under 1 % | 0.014–0.018 | 410–470 m |

Basins match Earth's land on thick sediment. Outside them Aethelara's band is far
rougher than Earth's thin-sediment land. It is no more mountainous: land over 1 km within
50 km reaches 35 % of the band against Earth's 32 %. But relief within 50 km is
moderate where Earth's is low. Shares of the band with relief within 50 km under 250 /
250–500 / 500–1,000 / 1–2 / over 2 km:

| | Under 250 m | 250–500 m | 500–1,000 m | 1–2 km | Over 2 km |
|---|---:|---:|---:|---:|---:|
| Earth | 33 % | 18 % | 22 % | 21 % | 7 % |
| Aethelara | 17 % | 15 % | 35 % | 27 % | 6 % |

Within each class the two are about as flat (Earth 48 / 16 / 10 / 6 / 4 %, Aethelara
45 / 10 / 6 / 3 / 3 %). Aethelara's coastal shields rise about 27–31 m/Myr (shield uplift
raised by the cratonic profile's marginal swell, and swells), against 11–17 inland
([lowlands outside basins](2026-11-17-lowlands-outside-basins.md#where)).

## Trials

3.2M builds; the band's flat share, its shares by relief within 50 km (under 250 /
250–500 / 500–1,000 / over 1 km), its median height (Earth 22.2 %, 33 / 18 / 22 / 28 %,
210 m):

| Change | Band flat | By relief | Median | Land above 1 km |
|---|---:|---|---:|---:|
| v46 | 11.8 % | 17 / 16 / 35 / 32 % | 255 m | 17.7 % |
| No marginal swell | 12.9 % | 20 / 16 / 34 / 30 % | 234 m | 16.4 % |
| Half the marginal swell | 12.3 % | 18 / 16 / 35 / 31 % | 245 m | 17.0 % |
| Swells rising steadily | 13.5 % | 22 / 21 / 31 / 26 % | 158 m | 9.6 % |
| Shields twice as erodible | 14.7 % | 24 / 21 / 31 / 23 % | 159 m | 8.6 % |
| Shields stop rising in the run's last fifth, total kept (v47) | 14.3 % | 20 / 16 / 34 / 30 % | 220 m | 16.7 % |

Every change gains one to three points. Changes to uplift and rock lower the land before
they smooth it; stopping shield uplift late keeps it but gains little. In steady state
a shield's relief and its height both follow uplift over erodibility, so the band cannot
be both as high and as smooth as Earth's. Earth's coastal shields are old surfaces worn
down over far longer than a run.

## What remains

- **Coastal land 25–100 km inland** is 12 % nearly flat against Earth's 22 %; its shields
  carry 500–1,000 m of relief within 50 km where Earth's mostly carry under 250 m.

Scripts are kept locally in `artifacts/research-notes/coastal-belt/` (`band.py`,
`kl_build.py`, `trials.sh`), with `steep-ground/kinds_late.py` (negative shares stop a
kind rising late), not tracked in the repository.
