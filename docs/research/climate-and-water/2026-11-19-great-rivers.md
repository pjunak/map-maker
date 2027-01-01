# Great rivers — 2026-11-19

Catalog entry: D19 in the [decision catalog](../../decisions/climate-and-water.md).
Follows the 2026-11-18 review of seed 1337 and
[rain inland and at high latitudes](2026-11-19-rain-inland-and-at-high-latitudes.md#what-remains).
No decision: the drainage is gathered as Earth's is; the rivers wait on the rain.

## Question

The review found no great rivers on Aethelara: its largest carried 9,400 m³/s, where
Earth has a dozen above 10,000 and the Amazon carries about 206,000. Is its drainage too
scattered, or its big basins too dry?

## Earth and Aethelara

Earth's mouths are the 98,961 ocean outlets of HydroRIVERS v1.0 (Lehner and Grill 2013)
kept from [coastal plains](../relief/2026-11-17-coastal-plains.md), with their upstream area and
mean discharge, on land outside Antarctica (134 million km²). Aethelara's are the land
nodes of the 3.2M v52 builds draining to the sea (105.9 million km² of land).

| | Earth | Aethelara | Seed 1337 |
|---|---:|---:|---:|
| Water reaching the sea | 1,162k m³/s (274 mm) | 792k m³/s (236 mm) | 800k m³/s (238 mm) |
| Largest river | 206k m³/s | 16.5k m³/s | 10.0k m³/s |
| Rivers over 10k / 20k m³/s | 12 / 6 | 1 / 0 | 0 / 0 |
| Share of the water in the 10 largest | 38 % | 9 % | 9 % |
| Largest basins | 5.9, 3.7, 3.2 M km² | 2.4, 2.1, 1.6 M km² | 2.5, 2.3, 1.9 M km² |
| Land in basins over 1 M km² | 23 % | 10 % | 17 % |
| Water through basins over 1 M km² | 35 % | 2.5 % | 3.5 % |
| Water through basins over 0.1 M km² | 53 % | 33 % | 34 % |

## Drainage

Aethelara's basins gather drainage about as Earth's do:
- its largest continent drains as much through its largest basin as Eurasia does
  through the Ob;
- the next takes two thirds of the Congo's or the Mississippi's share of their
  continents;
- none holds a basin like the Amazon, a third of South America.

Each continent's largest basin, as a share of the continent:

| Continent | Earth | Aethelara | Seed 1337 |
|---|---|---:|---:|
| 51–55 million km² | Ob, Eurasia: 5 % | 4.7 % | 4.5 % |
| 25–30 million km² | Congo, Africa: 12 %; Mississippi, North America: 13 % | 7.3 % | 8.5 % |
| 13–18 million km² | Amazon, South America: 33 % | 10 % | 14 % |
| 4–8 million km² | Murray–Darling, Australia: 14 % | 12–19 % | 9–11 % |

## Wetness

Aethelara's big basins are dry, and its wet land drains through short rivers.
- **Big basins.** Its basins over 1 million km² have 2–160 mm of runoff a year, against
  the Amazon's 1,100, the Ganges–Brahmaputra's 810 and the Congo's 340. On seed 1337
  a 1.9 million km² basin centred 6° from the equator gets 815 mm of rain and sheds
  91 mm.
- **Wet land.** Land with more than 500 mm of runoff is 14 % of the land. 88–89 % of it
  lies within 300 km of the coast, where 47 % of all land does. 1 % of it drains through
  basins over 1 million km², and a quarter through basins over 100,000 km².

The climate gives tropical interiors half of Earth's rain
([rain inland and at high latitudes](2026-11-19-rain-inland-and-at-high-latitudes.md)).
To estimate what Earth's rain would do, each node's rain was divided by the climate's
own error on Earth at its latitude band and distance from the coast. It was rescaled to
the same land mean and run off by Budyko with the build's evapotranspiration, through
the same drainage:

| Earth-like rain | Aethelara | Seed 1337 |
|---|---:|---:|
| Largest river | 33.3k m³/s | 26.4k m³/s |
| Rivers over 10k / 20k m³/s | 8 / 2 | 6 / 2 |
| Share of the water in the 10 largest | 19 % | 17 % |
| Water through basins over 0.1 M km² | 52 % | 54 % |
| Water through basins over 1 M km² | 4 % | 8 % |

Earth without the Amazon puts 26 % of its water in its 10 largest rivers and 21 % through
basins over 1 million km².

## What remains

- **Rain.** With Earth-like rain, Aethelara's rivers would gather their water as Earth's
  do at 100,000 km² and carry two rivers over 20,000 m³/s. The rain-placement item comes
  first ([rain inland and at high latitudes](2026-11-19-rain-inland-and-at-high-latitudes.md#what-remains)).
- **Geography.** Most of Aethelara's million-km² basins lie 15–40° from the equator, in
  the dry belt. That is the drawn world, not the model. Seed 1337 has two near the
  equator (1.9 and 1.1 million km²), and they get 815–845 mm of rain against the
  Amazon basin's 2,200 mm.

Scripts are kept locally in `artifacts/research-notes/great-rivers/` (`rivers.py`
measures outlets, discharge and basins; `rain_fix.py` gives the Earth-like rain
estimate), not tracked in the repository.
