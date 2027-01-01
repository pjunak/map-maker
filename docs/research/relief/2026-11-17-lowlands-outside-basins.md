# Lowlands outside basins — 2026-11-17

Catalog entry: D11 in the [decision catalog](../../decisions/relief.md).
Follows [lowland plains](2026-11-17-lowland-plains.md#what-remains).
No decision: no tested change moved them.

## Question

Below 200 m, Aethelara's land outside its sediment basins is 20 % nearly flat on 12 km
cells, where Earth's lowlands on less than 1 km of sediment are 41 %. Where is the
difference, and what causes it?

## Where

ETOPO 2022 on the planet's 3.6M-node mesh ([hypsometry](2026-11-12-hypsometry.md)),
sediment from CRUST1.0 ([gentle ground](2026-11-16-gentle-ground.md)), against the 3.2M
v46 build.

**Near the coast.** Flat share of these lowlands by distance from the coast:

| | 0–50 km | 50–100 km | 100–300 km | 300–700 km | Beyond |
|---|---:|---:|---:|---:|---:|
| Earth, share of these lowlands | 29 % | 14 % | 29 % | 19 % | 10 % |
| Earth, flat | 23 % | 35 % | 44 % | 57 % | 59 % |
| Aethelara, share | 48 % | 12 % | 17 % | 18 % | 5 % |
| Aethelara, flat | 4 % | 11 % | 24 % | 53 % | 73 % |

Inland they are as flat as Earth's; within 100 km of the coast they are not. There,
land outside basins is 2 % flat with a median slope of 0.010–0.015, where Earth's land
on less sediment is 13–17 % flat at 0.005–0.007.

**Low coastal land is scarce.** Of the land within 100 km of the shore, Earth has 16.3 %
below 25 m (77 % of it flat) and 9.9 % at 25–50 m; Aethelara 8.6 and 10.5 %, and outside
its basins only 1.5 and 3.4 %. Its coastal land rises straight from the shore: shores
with land over 250 m within 50 km are 70 % of Aethelara's and 61 % of Earth's, though
Earth's more often rise above 1 km (16 against 6 %).

**Not higher, but rougher.** Earth's land on little sediment rises from the coast about
as Aethelara's shields do (median 125 / 250 / 369 m at 0–25 / 25–50 / 50–100 km, against
135 / 224 / 292 m). Aethelara's coastal shields are 86 % of these lowlands and rise
about 27–31 m/Myr within 300 km of the coast (half shield uplift, raised by the
cratonic profile's marginal swell, half swells), against 11–17 inland.

## Trials

3.2M builds; flat share of lowlands outside basins at 0–50 / 50–100 / 100–300 km from
the coast (Earth 23 / 35 / 44 %):

| Change | Coastal lowlands flat | All land flat | Land above 1 km |
|---|---|---:|---:|
| v46 | 4 / 11 / 24 % | 22.5 % | 17.7 % |
| No marginal swell in the cratonic profile | 4 / 13 / 28 % | 23.4 % | 16.4 % |
| Half the marginal swell | 4 / 12 / 24 % | 22.8 % | 17.0 % |
| Swells rising steadily, not late | 6 / 12 / 22 % | 20.5 % | 9.6 % |
| Shields twice as erodible | 6 / 13 / 24 % | 24.6 % | 8.6 % |

None moves the coastal lowlands much. Slower uplift or softer rock lowers the land
(land above 1 km falls to 9 %) before it flattens the coast.

## What it points to

Earth's low coastal land is largely built by deposition: deltas, coastal plains on
passive margins and plains emerged since the ice age. Aethelara builds no land below
its rivers' mouths; its coast is the fixed base level its steady-state relief rises
from. Earth's rivers cannot be traced on its cell means (pits break the routing; only
7 mouths of rivers draining over 50,000 km² came out), so testing deltas needs a river
dataset such as HydroRIVERS.

## What remains

- **Coastal lowlands**: within 100 km of the coast Aethelara's land outside basins is 2 %
  flat (Earth's on less sediment 13–17 %), and land below 25 m is half Earth's share.

Scripts are kept locally in `artifacts/research-notes/lowlands/` (`lowlands.py`,
`coastal.py`, `cprofile.py`, `cp_build.py`, `trials.sh`), not tracked in the repository.
