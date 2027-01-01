# Lakes where ice stood — 2026-11-18

Catalog entry: D31 in the [decision catalog](../../decisions/climate-and-water.md).
Decision: [ADR-0152](../../adr/0152-ice-of-a-colder-age-scours-the-lake-basins.md).

## Question

A review of the seed-1337 planet found a fifth of the land at 60–80°S under lakes, a
blocky mosaic on the world map, and one closed lake of 72,000 km² in cold semi-desert.
The planet scoured lake basins up to 300 m deep into every lowland whose summers stay
below about 14–19 °C. Where does Earth keep lakes large enough for a 12 km mesh, and
how many?

## Earth

- **Lakes.** HydroLAKES v1.0 points (Messager et al. 2016; 79 MB zipped, fetched
  2026-11-18 and deleted after the item): natural lakes (types 1 and 3) without the
  Caspian Sea, 1,421,000 lakes of 2.30 million km².
- **Former ice.** ICE-6G_C (VM5a) ice cover 21,000 years ago on a 1° grid (Peltier et
  al. 2015; 0.6 MB, fetched and deleted likewise).
- **Land.** ETOPO 2022 on the planet's 3.6M-node mesh
  ([hypsometry](../relief/2026-11-12-hypsometry.md)), without Antarctica and Greenland:
  131.8 million km². Ice covered 10.7 % of it 21,000 years ago.
- **Mesh-size lakes.** A planet lake needs two nodes, 283 km² on the 3.2M mesh.

| Land | Area | All lakes | Lakes ≥ 283 km² | Per million km² | ≥ 1,000 km² | ≥ 10,000 km² |
|---|---:|---:|---|---:|---|---|
| Under ice 21,000 years ago | 14.1M km² | 9.2 % | 231, 3.84 % | 16.4 | 57, 3.25 % | 9, 2.43 % |
| Never glaciated, warmest quarter below 10 °C | 7.0M km² | 2.0 % | 35, 0.45 % | 5.0 | 4, 0.23 % | none |
| Never glaciated, 10–14 °C | 8.5M km² | 1.0 % | 18, 0.24 % | 2.1 | 7, 0.17 % | none |
| Never glaciated, 14–19 °C | 15.1M km² | 1.0 % | 39, 0.49 % | 2.6 | 12, 0.41 % | 1, 0.21 % |
| Never glaciated, 19 °C and above | 87.2M km² | 0.7 % | 159, 0.46 % | 1.8 | 52, 0.39 % | 7, 0.24 % |

Former ice, not cool summers, marks Earth's lake country: land the ice left holds three
to eight times as many mesh-size lakes as cool land it never covered, on eight to
sixteen times the share of the land. Of the land with a
warmest quarter below 16.5 °C, which the planet scoured, two thirds was never
glaciated and holds 0.45 %.

## The planet before

Seed 1337 at 3.2M nodes (`sphere-mesh-stream-power-v48`): 953 lakes on 2.44 % of the
ice-free land.

| Warm season | Lake cover | Lakes per million km² |
|---|---:|---:|
| Below 10 °C | 12.7 % | 40 |
| 10–14 °C | 12.9 % | 42 |
| 14–19 °C | 7.0 % | 24 |
| 19 °C and above | 0.8 % | 4 |

Lakes covered 21.3 % of the ice-free land at 70–90°S, 15.0 % at 50–70°S and 6.4 % at
50–70°N.

## Where ice stood

The planet has no record of a colder age, so its own ice rules make one: the ice of
[ADR-0093](../../adr/0093-ice-sheets-from-mass-balance-and-shallow-ice-flow.md) grown with
summers colder by a fixed amount and the air drier by 7 % per degree.

**The cooling, fitted on Earth.** The rules ran on Earth's relief in the planet's own
climate (the cached climate of the [mountain ice](2026-11-13-mountain-ice.md) item),
on land north of 60°S:

| Cooling | Ice-free land iced, 3.6M mesh | On a 225,000-node mesh |
|---|---:|---:|
| 0 °C | 0.9 % | 0.6 % |
| 6 °C | 5.9 % | 3.9 % |
| 8 °C | 9.9 % | 7.6 % |
| 10 °C | 12.8 % | 10.9 % |
| 12 °C | 15.9 % | 13.5 % |
| Earth, 21,000 years ago | 10.7 % | 10.7 % |

**Where it puts the ice.** The amount fits; the place does not. At 10 °C on the fine
mesh the rules ice 38 % of North America's box (Earth 66 %) and 18 % of Europe and
western Siberia (14 %), but also 52 % of eastern Siberia and 39 % of High Asia, which
stayed ice-free. Overlap over union with ICE-6G is 0.28. The planet's climate is zonal
and has no stationary waves, so it cannot dry Siberia or feed the Laurentide sheet. A
summer threshold does no better: Earth's land with a warmest quarter below 16.5 °C
overlaps the former ice by 0.32 and is two and a half times as large.

**A coarse mesh is enough.** On seed 1337 at 6 °C the 3.2M mesh ices 4.60 % of the
land in 110 s. A 200,000-node mesh ices 3.87 % in 12 s, with an overlap over union of
0.85 on land below 1,500 m; an 800,000-node mesh 4.15 % in 33 s (0.91). The planet
grows the colder age's ice on the climate's 200,000-node mesh, where 10 °C fits Earth.

On seed 1337 that ice covered 6.1 % of the land and 4.6 % of the land that is
ice-free today (4.77 million km²): nearly all land beyond 70° and 15–18 % of the land
at 50–70° in both hemispheres, which is dry.

## Scour pattern

Trials on the 3.2M seed-1337 ground, lakes on formerly glaciated land. Cuts are in
standard deviations of the noise:

| Scour | Lakes | Cover | Per million km² | ≥ 1,000 km² | ≥ 10,000 km² |
|---|---:|---:|---:|---|---|
| Old: 60 km, cut −0.2 to 1.1 | 252 | 16.7 % | 52.8 | 110 | 18, 8.9 % |
| 60 km, cut 0.8 to 2.0 | 198 | 7.5 % | 41.5 | 88 | 4, 2.1 % |
| 60 km, cut 1.2 to 2.4 | 163 | 4.8 % | 34.2 | 58 | 2, 1.4 % |
| 120 km, four octaves, cut 1.0 to 2.2 | 100 | 4.8 % | 21.0 | 38 | 3, 1.9 % |
| 120 km, four octaves, cut 1.4 to 2.6 | 81 | 3.2 % | 17.0 | 27 | 1, 1.1 % |
| Earth | | 3.8 % | 16.4 | 4.0 per million km² | 0.64 per million km², 2.4 % |

These rows include one sag lake of 53,900 km² at the pole. With sags fading in wet
climates (below), which removes it:

| Scour | Lakes | Cover | Per million km² | ≥ 1,000 km² | ≥ 10,000 km² |
|---|---:|---:|---:|---|---|
| 120 km, cut 1.2 to 2.4 | 74 | 2.0 % | 15.5 | 29, 1.6 % | 1, 0.3 % |
| With broad basins: 400 km, cut 1.6 to 2.4 | 79 | 2.7 % | 16.6 | 32, 2.3 % | 2, 0.7 % |
| With broad basins: 400 km, cut 1.3 to 2.1 (adopted) | 90 | 3.8 % | 18.9 | 37, 3.3 % | 3, 1.5 % |
| With broad basins: 400 km, cut 1.1 to 1.9 | 100 | 5.3 % | 21.0 | 47, 4.9 % | 5, 2.3 % |
| Earth | | 3.8 % | 16.4 | 3.25 % | 0.64 per million km², 2.4 % |

Small scour basins give Earth's number of lakes but none of its few giants (Superior,
Great Bear), which hold most of the area. Broad basins from two-octave noise of 400 km
wavelength add them. The adopted pattern's three largest are 33,500, 25,800 and
12,800 km².

## Interior sags

With the scour gated, the five largest lakes (62,500–128,300 km²) all lay in interior
sags, at precipitation over potential evapotranspiration (P/PET) of 0.62–1.03, four
of them at 48–63°S. Earth's mesh-size lakes on never-glaciated land, by P/PET
(WorldClim half-degree cells of [ADR-0126](../../adr/0126-lakes-below-the-planet-mesh.md)'s
fit):

| P/PET | Earth land | Earth lakes ≥ 283 km² | Sags at full depth | Fading over 0.4–1.0 | 0.3–0.8 (adopted) | 0.2–0.6 |
|---|---:|---|---:|---:|---:|---:|
| Below 0.2 | 25.2M km² | 49, 0.54 % | 0.21 % | 0.21 % | 0.21 % | 0.21 % |
| 0.2–0.5 | 21.9M km² | 53, 0.28 % (2.00 % with the Caspian) | 0.73 % | 0.77 % | 0.79 % | 0.73 % |
| 0.5–1 | 33.5M km² | 77, 0.80 % | 1.86 % | 1.33 % | 0.95 % | 0.55 % |
| 1–2 | 25.3M km² | 56, 0.18 % | 0.67 % | 0.26 % | 0.26 % | 0.26 % |
| Over 2 | 11.7M km² | 16, 0.11 % | 0.07 % | 0.06 % | 0.06 % | 0.06 % |

Earth's lakes at P/PET 0.5–1 are mostly rift lakes (Tanganyika, Malawi, Baikal) and
Victoria. A sag in a wet climate overflows, its outlet cuts down and sediment fills
it, as in the Congo and West Siberian basins; dry interiors keep theirs (Chad, Eyre,
the Tarim). Sags that fade between P/PET 0.3 and 0.8 leave 9 lakes above 10,000 km² on
never-glaciated land, from 14 (Earth 8, and the Caspian), the largest 108,000, 50,100
and 39,800 km² (128,300, 119,000 and 92,900 km²).

## Result

The 3.2M builds under `sphere-mesh-stream-power-v49` (lakes of two nodes and more):

| Seed 1337 | v48 | v49 | Earth |
|---|---:|---:|---:|
| Lakes, share of land | 2.40 % | 0.80 % | 0.81 % |
| Lakes | 954 | 447 | |
| Closed lakes | 293 | 183 | |
| Formerly glaciated land under lakes | 16.4 % | 3.8 % | 3.8 % |
| Lakes there per million km² | 52.8 | 18.4 | 16.4 |
| Lakes there above 10,000 km² | 18 | 3 | 0.64 per million km² |
| Never-glaciated land under lakes | 1.77 % | 0.67 % | 0.45 % (0.77 % with the Caspian) |
| Lakes there above 10,000 km² | 28 | 9 | 8, and the Caspian |
| Land under lakes at 70–90°S | 21.3 % | 4.1 % | |
| At 50–70°S | 15.0 % | 3.1 % | |
| At 50–70°N | 6.4 % | 0.8 % | |
| Lakes south of 50°S | 1.36M km² | 0.27M km² | |

- **Earth's total** is what its two kinds of land give together: 3.84 % of 14.1 and
  0.45 % of 117.7 million km².
- **By wetness**, lakes cover 0.21 / 0.79 / 0.95 / 0.26 / 0.11 % of never-glaciated land
  at P/PET below 0.2, 0.2–0.5, 0.5–1, 1–2 and above (Earth 0.54 / 0.28–2.00 / 0.80 /
  0.18 / 0.11 %).
- **The largest lakes** are 108,000 km² (48°S, open, in a sag at P/PET 0.6), 50,100,
  39,800 and 34,400 km²; the largest on formerly glaciated land are 34,400, 26,900 and
  12,200 km².
- **Dry ground.** Cool lowlands and wet sags are no longer pitted where no lake
  stood: 11 % of the land outside lakes stands higher than under v48, by up to 470 m.
- **Rivers.** Climate, ice and relief elsewhere are unchanged. Fewer lakes evaporate
  less, and rivers reroute on 6 % of the land.
- **Seed 20261006.** Lakes cover 0.66 % of the land (1.70 %), 293 lakes (683):
  8.8 / 1.1 / 0.25 % at 70–90°S / 50–70°S / 50–70°N (17.9 / 6.1 / 5.5 %), and 3.2 % at
  60–80°S (12.8 %). The largest are 66,900, 62,500 and 56,100 km² (197,900, 131,200
  and 71,800 km²). Three broad glacial basins hold 6.3 % of its land south of 70°S.

On the world map the far south shows a few lakes beside the ice cap instead of a
mosaic.

## What remains

- **Where the ice stood.** The colder age's ice follows the planet's zonal climate. On
  Earth that puts much of it in eastern Siberia and High Asia. A climate with
  stationary waves would place it better.
- **Sags in semi-arid land.** Lakes cover 0.79 % of never-glaciated land at P/PET
  0.2–0.5, between Earth's 0.28 % without the Caspian and 2.00 % with it.
- **The review's closed lake** at 36°E 60°S remains, 50,100 km² and 14 m deep on
  average, from 73,100 km² and 71 m. Its sag has faded to 37 m at most, but on a flat
  basin plain a closed lake spreads until evaporation balances its inflow, whatever
  its depth. In size, depth and climate it is like the Aral Sea before 1960
  (68,000 km², 16 m). Sags fading over P/PET 0.2–0.6 left 22,000 km² there.
- **The glaciated land's other marks.** Ice also leaves fjords, moraines and drumlin
  fields; only lake basins are made.

Scripts are kept locally in `artifacts/research-notes/glacial-lakes/` (`earth_lakes.py`
and `earth_by_wetness.py` for Earth, `earth_glacial.py` and `earth_glacial_coarse.py`
for the cooling, `ground.py` and `trial_lib.py` for a pickled planet ground,
`lakes_trial.py`, `sag_trial.py`, `coarse_check.py`, `giants.py`, `measure_build.py`),
not tracked in the repository.
