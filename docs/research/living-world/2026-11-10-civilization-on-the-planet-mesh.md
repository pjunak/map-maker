# Civilization on the planet mesh: capacity, growth, roads, states — 2026-11-10

Second batch of the [vegetation and civilization programme](2026-11-10-vegetation-and-civilization-survey.md),
after [land cover and tree instances](2026-11-10-land-cover-and-tree-instances.md).
Catalog entry: D35 in the [decision catalog](../../decisions/living-world.md).

## Question

On the planet mesh alone, does staged growth from a people's needs give a
plausible population, town hierarchy, road network and states (E5–E8)? What do
epochs add over one pass, which of a people's numbers change the map, are pins
honoured, and does the result depend on the mesh?

## Method

Aethelara `planet-3200k-v32` (11.9 km spacing, 105.9 million km² of land), code
at 37fb621, with the cover fields of the first batch. Scratch scripts; nothing
in `src/` changed. Every constant below is a prototype's, not a calibrated one.

- **Capacity** (persons per km²) for a farming people: arable share from
  warm-season temperature, water over evapotranspiration, slope, wetland and
  sediment-basin or basalt soil, with river belts irrigated in drylands; plus
  herding on open ground, fishing on coasts and foraging.
- **Travel time** per mesh edge: Tobler's walking speed on slopes scaled to the
  ground walked, multiplied for forest, marsh, desert and steep ground, plus
  hours to cross a river by its discharge. Water, ice and lakes are closed.
- **Growth.** Homelands are the best node of each landmass over 2 million km²
  and the best nodes at least 3,000 km from those, eight in all. Over 3,000
  years in equal epochs, each epoch settles what lies within the hours that
  1 km a year allows, then grows logistically (0.7 per century at low density).
- **Towns** are local maxima, over two mesh rings, of the people within about
  30 km times a site bonus for rivers, coasts and river mouths, where at least
  20,000 people live around. Towns persist. A city is the largest town within
  150 km, a metropolis the largest city within 600 km. A town has 5 % of the
  people within ten hours of it, a city 2 % more of its region's, a metropolis
  0.4 % more of its realm's.
- **Roads** join towns whose market areas meet, along the cheapest route through
  the meeting edge, unless a third town offers a way round with both legs
  shorter. Each link carries trade of size × size / hours². Built roads cost 0.6
  of their hours in later epochs ("reuse").
- **States** are grown from metropolises by cost distance over the roads built.
  Staged states let each capital claim from its founding epoch and take ground
  held by another only at half the other's cost.
- **Reference.** World population in 1300 was 360–432 million (US Census Bureau
  compilation of historical estimates); scaled by land outside Antarctica
  (130.4 million km², HYDE 3.2) that is 292–351 million for Aethelara.

## Capacity needs a declared calibration; time sets how full the world is

- At 110 persons per km² of arable ground the planet held 2,834 million. At 55
  it holds 1,467 million: 13.9 per km² of land, 27.3 % of land arable, 93 % of
  capacity from farming and 5 % from herding. A sixth of habitable land holds
  under 0.5 per km² and a third 20–40.
- Growth passes Earth's scaled 1300 population after about 1,800 years:

| Year | 375 | 750 | 1,125 | 1,500 | 1,875 | 2,250 | 2,625 | 3,000 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| People (million) | 10 | 51 | 127 | 234 | 364 | 507 | 649 | 780 |
| Habitable land settled | 2 % | 6 % | 12 % | 19 % | 27 % | 36 % | 45 % | 53 % |
| Towns | 48 | 329 | 932 | 1,816 | 2,980 | 4,229 | 5,532 | 6,724 |

So the farm density is a calibration to declare, as the 800 mm of rain is, and
the years of settlement are the knob for how full the world is.

## Epochs give towns an age, not another place

| | 1 epoch | 4 epochs | 8 epochs | 8, no reuse |
|---|---:|---:|---:|---:|
| People (million) | 872 | 833 | 780 | 780 |
| Towns / cities / metropolises | 7,401 / 526 / 54 | 7,442 / 534 / 40 | 6,724 / 475 / 37 | 6,724 / 474 / 43 |
| Nearest town, median (km) | 45.8 | 45.5 | 45.2 | 45.2 |
| Largest town | 239,000 | 326,000 | 309,000 | 226,000 |
| Rank-size slope, top 300 | −0.41 | −0.44 | −0.45 | −0.42 |
| Town sites shared with 8 epochs | 93 % | 92 % | — | 100 % |
| Top 100 towns shared with 8 epochs | 26 | 47 | — | 42 |
| Roads (thousand km) | 852 | 879 | 813 | 875 |
| River crossings | 3,192 | 3,242 | 2,984 | 3,204 |
| Seconds | 4.2 | 5.2 | 8.7 | 8.2 |

- **Sites barely move.** Nine tenths of town sites are the same after one epoch
  as after eight: towns sit at the maxima of the final population.
- **Age shows in size.** With eight epochs the median town founded in the first
  has 5,799 people and one founded in the last 2,752; one pass has no ages.
- **Which town leads is fragile.** Only 26 of the top 100 towns are the same
  after one epoch, and 42 when roads are not reused. Near-equal neighbours
  change places with any change of detail.
- **Towns seek water.** 26 % stand on rivers above 100 m³/s, which are 5.1 % of
  settled land, and 8 % on coasts, which are 2.7 %.
- **Town shares are 5.9 % of people**; the hierarchy is flatter than Zipf's law
  because the shares above are flat.
- Two runs gave identical towns, densities and roads.

## Roads are a local net; trunks need a tier of their own

Eight epochs with reuse: 10,455 links, 813,000 km.

- **Detours are small:** route over straight distance is 1.06 at the median and
  1.15 at the 90th percentile. Links join towns 45 km apart on 12 km cells, so
  the mesh hides most winding.
- **Reuse saves 7 %** of road length and of river crossings and adds 0.01 to the
  detour.
- **Crossings** are 682 fords (under 50 m³/s), 2,110 bridges (to 2,000) and 191
  ferries. Roads cross rivers on 4.9 % of their edges against 3.8 % of all land
  edges: towns on rivers pull roads to them.
- **No continuous trunk roads appear.** Half the trade runs on 4.6 % of the road
  length, but that is short spokes around cities. Long routes need cities routed
  to cities over the net already built.

## Rivers are the spines of states; ridges make borders

Thirty-seven metropolises are capitals; two were founded in each of the first
four epochs, 29 in the last four.

| States from 37 capitals, reach 300 h | Median area (km²) | Largest (km²) | Detached pieces | Border on river | Border on divide |
|---|---:|---:|---:|---:|---:|
| One pass | 1,706,000 | 3,102,000 | 0 | 5.3 % | 4.7 % |
| Staged | 1,621,000 | 4,227,000 | 53 | 5.3 % | 5.3 % |
| One pass, river barrier 300 h | 1,934,000 | 11,274,000 | 0 | 5.0 % | 5.0 % |
| One pass, ridge 0.05 h per m | 1,626,000 | 3,363,000 | 0 | 4.3 % | 15.7 % |
| One pass, ridge 0.3 h per m | 1,723,000 | 4,616,000 | 0 | 3.1 % | 32.1 % |
| Among all edges | | | | 4.0 % | 6.8 % |

- **Travel-time borders ignore the land.** They cross rivers little more often
  than chance and lie on drainage divides less often than chance.
- **No river cost changes that.** Capitals stand on rivers, travel along a river
  is free of the crossing, and both banks are reached from it, so a river runs
  through the middle of a state.
- **A cost on divides works.** Charging each metre of a divide's local relief
  puts a sixth to a third of the border on divides. Much larger costs let one
  state grow to 12 million km².
- **Staging gives old states the ground** (largest 4.2 against 3.1 million km²)
  and leaves 53 detached pieces.
- **These are empires.** Kingdoms need the cities as seats, one level down.

## Pins hold

- An ordinary town pinned as a capital owned its own node and a state of
  300,517 km².
- A pinned town in a run with one pinned homeland was kept, founded before the
  first epoch and ranked a metropolis; nothing was settled off the homeland's
  landmass.
- Border pins were not tried. A line cannot be guaranteed by a flood, which
  goes round its ends; a pinned border should be a territory.

## A people's numbers: which move the map

One number changed at a time, homelands pinned, eight epochs, no roads.

| Change | People | People living elsewhere | Town sites shared | Top 100 shared |
|---|---:|---:|---:|---:|
| Travel twice as fast | ×1.60 | 34 % | 93 % | 12 |
| Forest travel cost 1.6 → 3 | ×0.83 | 14 % | 71 % | 24 |
| Farms on drier ground | ×1.20 | 13 % | 86 % | 34 |
| Growth ×1.5 | ×1.08 | 6 % | 98 % | 73 |
| Summer comfort 3 °C cooler | ×0.93 | 5 % | 87 % | 62 |
| Herding ×4 | ×1.13 | 5 % | 93 % | 55 |
| Forest living, 6 per km² | ×1.11 | 4 % | 88 % | 45 |
| Fishing ×4 | ×1.02 | 2 % | 97 % | 88 |
| No irrigation | ×0.99 | 1 % | 97 % | 98 |
| Farming ×1.5 | ×1.47 | 1 % | 98 % | 83 |
| River cost ×3 | ×1.00 | 0.4 % | 97 % | 79 |
| At home on steep ground | ×1.00 | 0.3 % | 99 % | 97 |
| Town share ×1.5 | ×1.00 | 0 % | 100 % | 100 |

Travel pace and terrain costs, the climate comfort ranges and the ways of living
move people; farming yield and town share only scale; steep-ground tolerance,
fishing, irrigation and river cost do almost nothing at this scale.

**Four sample peoples** (lowland farmers, highlanders, forest folk, steppe
riders), two homelands each on landmasses over 5 million km², at least 1,200 km
apart: riders, at 0.4 of the travel time, lead on 56 % of lived land at 5.7 per
km², farmers on 16 % at 18.5, highlanders on 17 %, forest folk on 12 %. Two
peoples share 3.6 % of lived land. Who arrives first decides most of it.

## The same world on a coarser mesh

An 800,000-node build of the same world (23.8 km), homelands pinned to the same
places:

- Capacity 1,495 against 1,467 million and people 812 against 780 million;
  54 % against 53 % of habitable land settled.
- Towns 2,142 against 6,724 and a town share of 3.5 % against 5.5 %: towns are
  counted in mesh rings.
- 81 % of the fine build's cities have a coarse city within 150 km, but only
  42 % of its metropolises have one within 300 km.

Density follows the world; towns as defined follow the mesh.

## Rejected trials

- **Competition by how full each people's own capacity is.** A people that had
  filled a tiny capacity counted as occupying the cell. Replaced by others'
  density taken from capacity person for person, weighted by how alike their
  living is. In 3,000 years the two rules differ little (4.8 % against 3.6 %
  shared land), because peoples meet only along thin belts.
- **Homelands by comparative advantage anywhere.** Forest folk were seeded on
  islands of 140,000 and 10,000 km² and stayed at 2.1 million, and no two
  peoples met.

## What this settles

- The planet stage is cheap enough to rerun at will: under ten seconds.
- Keep population density, cities and states on the planet. Define towns in
  kilometres, or place them with the regional units.
- Generated rank is a suggestion. Pins and homelands are the real levers, as
  suggested wonder sites are (ADR-0099).
- Staged growth earns its place through ages, old cores and detached pieces,
  not through where towns stand.
- Borders need a cost on divides and a second level for kingdoms.
- A peoples document needs habitat ranges, ways of living, travel pace and
  terrain costs, growth and homelands. Seafaring is missing and islands stay
  empty without it.

## Limits

- HYDE's gridded population was not used: its data server answers scripts with
  a bot check. Only world totals were compared, so the spread of density is
  not validated.
- Every share, bonus and cost is a prototype constant. The sample peoples and
  their rivalry weights are invented.
- Mesh slopes are far gentler than ground slopes; mountain passes are not
  resolved, and detours are understated.
- Land use and its effect on cover (E5's second half) moves to the regional
  batch, where fields are drawn.

## Files

Scripts and results are kept locally in `artifacts/research-notes/living-world/`,
not tracked: `civ.py`, `e5_growth.py`, `e8_borders.py`, and under `out/civ/` the
result tables (`*.json`) and maps of population, towns and roads
(`growth-*.png`), states (`states-*.png`) and peoples (`peoples-world.png`).
