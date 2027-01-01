# Flood-basalt provinces — 2026-11-18

Catalog entry: D11 in the [decision catalog](../../decisions/relief.md).
Follows [benches, shields and closed lakes](2026-11-15-benches-shields-and-closed-lakes.md)
and [plateaus on hard rock](2026-11-15-plateaus-on-hard-rock.md).
Decision: [ADR-0151](../../adr/0151-flood-basalts-are-hard-rock-stripped-from-rising-ranges.md).

## Question

On seed 1337 all four flood-basalt provinces were the planet's highest massifs. How high
do Earth's flood basalts stand, and what lifts Aethelara's?

## Earth

ETOPO 2022 on the planet's 3.6M-node mesh ([hypsometry](2026-11-12-hypsometry.md)), in
boxes over each province's present outcrop. The boxes include some land beside the lavas.

| Province | Box area | Height p50 / p90 / p95 / max |
|---|---:|---|
| Deccan | 624k km² | 427 / 639 / 700 / 1,062 m |
| Siberian Traps | 1,085k km² | 397 / 680 / 816 / 1,440 m |
| Paraná | 944k km² | 443 / 855 / 954 / 1,565 m |
| Columbia River | 193k km² | 854 / 1,480 / 1,610 / 2,350 m |
| Etendeka | 56k km² | 721 / 1,199 / 1,256 / 1,716 m |
| Ethiopian Traps | 574k km² | 1,606 / 2,460 / 2,677 / 3,824 m |
| Emeishan | 276k km² | 1,872 / 2,677 / 3,035 / 4,433 m |
| Karoo (Lesotho) | 71k km² | 1,697 / 2,562 / 2,742 / 3,151 m |

Provinces on shields and platforms stand 0.4–0.9 km. The higher three stand on uplift of
their own: the Afar dome, the Tibetan Plateau's margin and southern Africa's Great
Escarpment. The lava piles were 1–2 km thick, up to 3.5 km in the Siberian Traps, and
erupted 16–252 Myr ago. A plume head's uplift decays within some tens of Myr.

## Aethelara

Provinces are connected flood-basalt cover above 0.5 on ice-free land of the 3.2M v47
builds. Uplift is the run average.

| Seed | Province | Area | Height p50 / p95 / max | Uplift |
|---|---|---:|---|---:|
| 20261006 | 66.8°E 48.1°N | 332k km² | 1,997 / 3,577 / 4,257 m | 183 m/Myr |
| 1337 | 134.8°E 56.9°N | 398k km² | 1,316 / 2,415 / 2,870 m | 159 m/Myr |
| 1337 | 86.5°W 37.0°N | 391k km² | 2,213 / 4,010 / 4,726 m | 162 m/Myr |
| 1337 | 90.8°W 12.0°S | 306k km² | 2,375 / 4,707 / 5,683 m | 183 m/Myr |
| 1337 | 94.1°E 30.2°N | 303k km² | 2,565 / 4,864 / 5,428 m | 187 m/Myr |

The default seed's second province, at 79°S, lay 93 % under ice.

The forcing raised every province at 150 m/Myr (`TRAP_UPLIFT`), for lava thickness and
plume-head uplift, in rock eroding at 0.35 times the usual rate. Splitting the uplift
by source on the 200,000-node builds, the trap term gave 133–139 m/Myr of every province's
uplift. Shields and swells gave 9–32 m/Myr. On 1–40 % of a province, collision belts
or plateaus also rose faster than 100 m/Myr. Off those ranges provinces stood
1.4–2.4 km (median). Where belts crossed a fifth or more of a province, that part stood
3.0–4.2 km, as the hard rock held the belt up too.

Neither is Earth's state. The lavas erupted long before the run, so their plume uplift
is spent. A belt rising at 1–2 mm/yr exhumes a 2 km pile within 1–2 Myr, after which
the rock beneath erodes.

## Trials

200,000-node builds of both seeds. Medians and 95th percentiles over the five largest
provinces (Earth's shield and platform traps: medians 0.40–0.85 km, p95 0.70–1.61 km):

| Change | Medians | p95 |
|---|---|---|
| v47 (150 m/Myr) | 1.36–2.77 km | 2.6–5.3 km |
| Trap uplift 80 m/Myr | 1.02–2.32 km | 1.9–5.2 km |
| Trap uplift 50 m/Myr | 0.82–2.11 km | 1.5–5.1 km |
| Stripped by fast ranges, 150 m/Myr | 1.42–2.37 km | 2.6–4.2 km |
| Stripped, 30 m/Myr | 0.67–1.21 km | 1.2–2.1 km |
| Stripped, 15 m/Myr | 0.54–1.04 km | 0.9–1.9 km |
| Stripped, no trap uplift (v48) | 0.34–0.85 km | 0.6–1.7 km |

"Stripped" removes the cover, its hard rock and its uplift, where collision belts,
minor ranges, margins, plateaus and rift shoulders rise faster than 30–100 m/Myr.
Lower uplift alone left the belt-crossing provinces' 95th percentiles at 4.6–5.1 km. Stripping alone left
the other provinces as high as before. Together, with no trap uplift, the provinces
stand as Earth's do on shields.

## Result

On the 3.2M v48 builds:

| Seed | Province | Area | Height p50 / p90 / p95 / max |
|---|---|---:|---|
| 20261006 | 67.1°E 48.0°N | 247k km² | 627 / 1,341 / 1,578 / 2,629 m |
| 20261006 | 15.6°E 79.4°S | 354k km² | 379 / 646 / 780 / 1,081 m |
| 1337 | 134.9°E 56.9°N | 430k km² | 290 / 554 / 633 / 1,161 m |
| 1337 | 86.5°W 37.1°N | 393k km² | 767 / 1,312 / 1,548 / 4,439 m |
| 1337 | 94.7°E 30.9°N | 195k km² | 716 / 1,365 / 1,624 / 2,058 m |
| 1337 | 89.5°W 12.6°S | 149k km² | 853 / 1,279 / 1,378 / 1,648 m |
| 1337 | 92.6°W 11.3°S | 93k km² | 935 / 1,289 / 1,389 / 1,796 m |

- **Highest land.** On seed 1337, trap ground is 0.4 % of its highest 1 % of land, from
  33 %.
- **Area.** Provinces crossed by belts lose those parts. The 90.8°W province splits in
  two.
- **The polar province** at 79°S is now 11 % under ice, from 93 %. The ice-sheet share
  of the land falls from 1.99 to 1.52 % (seed 1337: 1.75 to 1.62 %).
- **Heights elsewhere** barely change. Ice-free land above 2 / 3 / 4 km is 1.8 / 0.4 /
  0.1 % (1.9 / 0.5 / 0.1 % under v47); on seed 1337 it is 2.1 / 0.6 / 0.2 % (2.6 / 0.9 /
  0.3 %). Median heights are 403 and 329 m (405 and 332 m). Flat land is 23.5 and
  24.2 % (23.4 and 24.1 %).

A level-1 window of 300 km radius over the 86.5°W province shows a snow-capped,
dissected massif under v47 (median 2,727 m) and a low tableland with benches under v48
(median 860 m).

## What remains

- **Basins that end at straight lines.** The window also shows a straight escarpment
  35 km long where a basin stops. Plate fields come from the nearest plate boundary,
  and here that boundary switches, 410 km from both a converging and a diverging one.
  Convergence, distance across strike and the foreland basin's depth (976 m) all jump
  between neighbouring nodes. Under v47 it was a 2 km step. On both seeds, a quarter of
  the land edges where basin depth changes by more than 300 m lie where the nearest
  boundary's convergence or distance jumps.

Scripts are kept locally in `artifacts/research-notes/traps/` (`traps.py` for provinces
and Earth boxes, `parts.py` for uplift by source, `st.log` for trials, `region-v47-s1337`
and `region-v48-s1337` for the windows), with
`mid-height/trials.sh` and `pf_build.py`, not tracked in the repository.
