# Mountain ice — 2026-11-13

Catalog entry: D31 in the [decision catalog](../../decisions/climate-and-water.md).
Follows [fast-rising belts](../relief/2026-11-13-fast-rising-belts.md#what-remains).
Decision: [ADR-0142](../../adr/0142-ice-melts-below-its-snowline-as-fast-as-earths-glaciers.md).

## Question

Ice on Aethelara's ranges averaged 801 m, about three and a half times Earth's
glaciers, and lifted land standing more than 1 km above the snowline from 0.022 %
(bedrock) to 0.096 % (Earth 0.038 %). How much ice do Earth's mountains hold at the
planet's scales, and what makes Aethelara's differ?

## Earth

**Glaciers.** The Randolph Glacier Inventory 6.0 (215,520 glaciers, 705,438 km²) with
the consensus volumes of Farinotti et al. (2019), 158,157 km³. Without the glaciers
around Greenland and Antarctica, 483,032 km² hold 95,998 km³, 199 m on average: ice
caps 272 m, valley and mountain glaciers 168 m, single glaciers over 1,000 km² 384 m.
Equatorward of 55°, 148,355 km² average 93 m.

**On the planet's mesh.** Each glacier's area and volume spread over the nearest
12 km cells of the 3.6M Earth mesh (as many as its area fills), against the planet's
own snowline function (warm-season freezing level plus 300 m), Antarctica and Greenland
left out, equatorward of 55°:

- Glaciers hold 0.12 m of ice per area of land.
- Share of land under glaciers, by the cell's height above the snowline function:

| Latitude | 500–0 m below | 0–500 m above | 500–1,000 m | 1,000–1,500 m |
|---|---:|---:|---:|---:|
| 20–35° | 1 % | 2 % | 9 % | 29 % |
| 35–55° | 4 % | 6 % | 15 % | 61 % |

The function is a fair yardstick in continental ranges: it lies within about 300 m of
the modern equilibrium line in the Alps, the Caucasus, the Tien Shan, the Pamirs and
the Karakoram, and far below it in very wet ranges (Patagonia, New Zealand) and above
it in dry ones (inner Tibet, Kilimanjaro).

**Mass balance by height.** WGMS Fluctuations of Glaciers (2024 release), elevation
bands of up to 300 m with at least three bands each side of the equilibrium line:
2,338 glacier-years on 179 glaciers.

| | Median | p25–p75 |
|---|---:|---:|
| Gradient below the equilibrium line | 7.2 mm w.e./m | 4.9–9.9 |
| Gradient above it | 1.4 mm w.e./m | 0.1–3.5 |
| Balance 400–600 m below it | -3.2 m w.e./yr | |

Per glacier, the gradient below the line is 11.2 mm/m at latitudes up to 35°, 7.3 at
35–55° and 6.5 poleward. Bare ice melts about twice as fast as snow per degree-day
(Hock 2003), and rain replaces snow lower down.

## Aethelara

**What the ice was.** On the 3.2M v37 build, 0.165 % of land carried mountain ice
(equatorward of 55°), 808 m thick on average, 1.53 m per area of land, 13 times Earth's.
One body made 86 % of it: an ice cap of 150,080 km² at 47° on the hard-rock massif,
888 m thick on a bed 3.6 km high. The next seven, 1,178–4,832 km², were 212–508 m
thick, as Earth's ice caps of their size are, and the 24 smaller ones 255 m on average. Ice covered far more of the land near the snowline than on
Earth, at 35–55°:

| | 500–0 m below | 0–500 m above | 500–1,000 m | 1,000–1,500 m |
|---|---:|---:|---:|---:|
| Aethelara, v37 | 41 % | 73 % | 98 % | 100 % |
| Earth | 4 % | 6 % | 15 % | 61 % |

**Why.** The Ohmura curve places equilibrium lines well, but used as a melt rate it
loses only 2.0–2.6 mm w.e. per metre below them, a third of Earth's 7.2 (its
accumulation gradient, 0.6–1.4 mm per metre, matches Earth's 1.4). Ice therefore
reached far below the snowline, and its own height and brightness kept it there.

**The same rules on Earth.** The planet's climate on the 225k Earth mesh, downscaled to
the 3.6M one as a 3.2M build does, and ice grown on Earth's land equatorward of 60°:
the ice covered as much land as Earth's glaciers (0.127 % equatorward of 55°) but held
0.60 m per area of land, five times Earth's, 473 m thick on average. Range by range it
follows the zonal climate's errors: too little ice in Patagonia and the Himalaya, too
much in the Caucasus and the Andes at 33° S.

**The flow step.** The shallow-ice flow caps its diffusivity so explicit 10-year steps
stay stable; on a 12 km mesh the cap binds on 69 % of mountain ice. Regrown on the v37
climate with steps of 2.5 years, the ice cap thins from 959 to 680 m. With the steeper
ablation below (tried at a factor of 3.5), steps of 2.5 years thin mountain ice from
569 to 530 m and steps of 0.625 years no further (526 m).

## Change

Below the equilibrium line the deficit is three times steeper (ADR-0142): glaciers with
500–1,000 mm a year lose 6.9–7.4 mm w.e. per metre and -3.1 to -3.4 m w.e. a year 500 m
down.

## Effects

The 3.2M build (`planet-climate-v10`, `sphere-mesh-stream-power-v38`), equatorward of
55°, against Earth's glaciers on the 3.6M Earth mesh:

| | Earth | v37 | v38 |
|---|---:|---:|---:|
| Land under mountain ice | 0.127 % | 0.165 % | 0.087 % |
| Its mean thickness | 93 m | 808 m | 531 m |
| Ice per area of land | 0.12 m | 1.53 m | 0.53 m |
| Largest body | | 150,080 km², 888 m | 71,976 km², 593 m |
| Land more than 1 / 1.5 / 2 km above the snowline | 0.038 / 0.002 / 0.0001 % | 0.096 / 0.054 / 0.012 % | 0.057 / 0.025 / 0.005 % |

Earth's thickness is per area of glacier; the planet's ice fills whole cells. Share of
land under ice at 35–55°, by height above the snowline function:

| | 500–0 m below | 0–500 m above | 500–1,000 m | 1,000–1,500 m |
|---|---:|---:|---:|---:|
| Earth | 4 % | 6 % | 15 % | 61 % |
| v37 | 41 % | 73 % | 98 % | 100 % |
| v38 | 12 % | 30 % | 78 % | 100 % |

- **Bedrock** more than 1 km above the snowline is unchanged at 0.022 %, so ice now
  lifts that share by 0.035 points instead of 0.074.
- **Polar ice** covers 2.16 % of land instead of 2.52 %; its margins melt faster too
  (WGMS glaciers poleward of 55° lose 6.5 mm per metre).
- **Lakes**: 540 instead of 519. The 1,244 nodes the ice left now carry young glacial
  basins (114 m deep on average), as recently glaciated ground does, and some hold
  lakes; no other height changes. Climate, runoff and Köppen classes are unchanged,
  since the ice does not feed back into them.
- **At 200,000 nodes**, the app's planet, mountain ice covers 0.029 % of land at
  750 m (0.033 % at 763 m before): its icefields there are one or two cells across,
  with no ablation zone to shorten. Polar ice covers 1.31 % of land instead of
  1.55 %. Steps of 2.5 years give the same ice there as steps of 10.
- **On Earth's relief** the planet's rules now hold 0.38 m of ice per area of land
  instead of 0.60, on 0.087 % of land, 435 m thick.
- **Maps.** The atlas and the app's globe hardly change at world scale: mountain ice
  is drawn as snow from the climate, not from the ice. Rivers and lakes now cross
  ground the ice no longer covers.

## What remains

- **Ice is still thick.** On Earth's relief the planet's rules hold 0.38 m of ice per
  area of land against Earth's 0.12, 435 m thick: ice fills each 12 km cell as a slab
  on the mesh's gentle slopes, where Earth's glaciers fill steep valleys.
- **The hard-rock massif** keeps an ice cap, as a massif of its height and breadth would
  on Earth at 47°.

Scripts are kept locally in `artifacts/research-notes/mountain-ice/` (`earth_glaciers.py`,
`fog_gradients.py`, `earth_ice.py`, `rerun.py`, `full_ice.py`, `diag.py`,
`planet_share.py`), not tracked in the repository.
