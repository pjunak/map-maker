# Land cover and civilization: the four open decisions, tested — 2026-11-10

Follows the [synthesis](2026-11-10-vegetation-and-civilization-synthesis.md), which
left four questions to the owner. Each is tried here in its variants, smallest
first, to find what works, what breaks and what each choice costs.
Catalog entries: D34 and D35 in the [decision catalog](../../decisions/living-world.md).

Nothing here is adopted. The recommendations are for the owner to accept or change.

## Question

1. Should a level's trees and symbols follow that level's forest edge, or the
   local level's everywhere?
2. How full is the world, and which number should set it?
3. Seafaring: what does each crossing range give, and what does it break?
4. How many levels of state, and how are they nested?

## Method

Aethelara `planet-3200k-v32`, the prototypes of the three earlier batches, source
as committed at 3e5f0c8. One world, one seed; every constant is a prototype's.

- **Edges:** the saved windows of the mountain site (20 km disc, levels 1 to 3)
  and the lowland site (province 60 km, local 12 km). Instances are the nested
  world-fixed points of the first batch, thinned by each level's forest field
  with the same marks.
- **Fullness:** one people, epochs of 375 years, no roads; years of settlement,
  a scale on capacity, and the pace of spread against the rate of growth.
- **Seafaring:** ocean within half a crossing range of land is sailable at
  10 km per travel hour (about twice walking pace), and each step between land
  and sea costs 4 hours. Seas whose warm season stays below 0 °C are closed.
  Settlers, markets, roads and states all use the same costs.
- **States:** provinces flood from all towns, kingdoms from cities, empires
  from metropolises, by hours of rule with 0.3 h per metre of divide relief
  (the cost the second batch found borders need).

## 1. Trees and forest edges between levels

Single trees are only ever drawn in local windows: the local level serves every
window up to 60 km radius, and trees need pixels of a few metres. So single
trees always read the local level's cover and there is nothing to decide for
them. The question is about forest symbols on region and province maps.

| Symbols compared (mountain site) | Not on the finer map | New on the finer map | Edge shift, median | 90th percentile |
|---|---:|---:|---:|---:|
| Region (5 km mesh) to province (1 km) | 21.1 % | 18.4 % | 664 m | 1,647 m |
| Province (1 km) to local (200 m) | 15.1 % | 11.5 % | 276 m | 828 m |

The differing symbols are lobes at the forest margin up to about a coarse mesh
spacing wide; a third to a half of them lie within 300 m of the finer edge
(`edges-mountain-l2-l3.png`).

| Option | Result | Cost |
|---|---|---|
| **Own level** (each level thins by its own field) | 12–21 % of symbols differ between neighbouring levels, all at margins | None |
| **Local level everywhere** | No difference | Local tiles under the whole window: about 33 for a 60 km window (5 minutes, 0.1 GB), 613 for 300 km (1.5 hours, 1.4 GB), 6,450 for 1,000 km (16 hours, 15 GB) |
| **Anchor** the finer field to the coarser over 500 m | Differences halve (7.1 % and 6.9 %) | Moves a tenth of the local forest off its own relief (overlap with itself 0.897) |
| Anchor over 1,000 m, the coarser level's own mesh | 11.1 % and 10.6 % | Little gained: the disagreement is finer than the coarse mesh |
| **Mark only core forest** on coarse maps (fraction over 0.9) | 9.0 % stand where the local map is open, against 16.5 % | Drops 17 % of the symbols |

Tile counts follow from the 24 km tile lattice; time and size are estimates from
this session's logs (about 9 s and 2.3 MB a local tile).

**Dry country is worse, for another reason.** At the lowland site forest covers
0.4 % of the province map and 0.7 % of the local one, and nine tenths of the
trees differ (89 % gone, 93 % new). They are gallery strips along rivers, and
the two levels draw different rivers: the province map shows a tributary the
local map does not. This is the river-identity problem of the third batch, not
a cover problem.

**Recommendation.** Each level's symbols follow its own cover; single trees are
local. No anchoring. Riverside woodland becomes stable when rivers keep one
line through levels (M6).

## 2. How full the world is

Without seafaring only the five landmasses with a homeland are ever lived, of
75 over 10,000 km². The other 70 hold 4.4 % of habitable land and 8.2 % of
capacity.

### Years of settlement move a frontier, not a density

| Years | People (million) | Habitable land settled | Good land still empty | Land holding half the people | Towns | Cities | Metropolises |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 750 | 51 | 5.8 % | 92 % | 1.0 % | 329 | 41 | 8 |
| 1,125 | 127 | 11.5 % | 86 % | 2.3 % | 932 | 89 | 8 |
| 1,875 | 364 | 26.6 % | 68 % | 6.1 % | 2,980 | 245 | 15 |
| 3,000 | 780 | 51.7 % | 42 % | 12.5 % | 6,724 | 517 | 43 |
| 4,500 | 1,132 | 74.4 % | 22 % | 18.0 % | 9,967 | 751 | 66 |
| 6,000 | 1,292 | 86.6 % | 10 % | 20.6 % | 11,652 | 894 | 79 |
| 9,000 | 1,347 | 91.2 % | 7 % | 21.5 % | 12,307 | 961 | 82 |

Good land is land that can hold five persons per km² or more. With growth of
0.7 per century, land is full a few centuries after it is reached, so what the
years change is how far the edge has moved. Inside the edge every age looks
much the same: by the third batch's quadtree rule the median person lives in a
village of 105 to 118, and most have a neighbour 2 to 4 km away. At about
Earth's density for 1300 (1,875 years), two thirds of the good land is empty
and half the people stand on 6 % of the land.

### Capacity changes density everywhere

With the land filled (9,000 years), a scale on capacity gives 177, 344, 679,
1,347 and 2,685 million at ×0.125, ×0.25, ×0.5, ×1 and ×2, always on 85–92 % of
the land. Villages thin out instead: every 3.9 km for most people at ×0.25
and ×0.5, every 7.8 km at ×0.125.

**Limit found:** at ×0.125 there are no towns at all. A town needs 20,000
people in its hinterland, an absolute number, and the nearest-town distance
stays at 45–51 km at every density because towns are spaced in mesh rings.
Both must be relative before a thin world works.

### The same total three ways

| World of about 360 million | Land settled | Good land empty | Towns | Metropolises | Largest town | Villages for most people |
|---|---:|---:|---:|---:|---:|---|
| 1,875 years, capacity ×1 | 26.6 % | 68 % | 2,980 | 15 | 320,000 | every 2.0 km |
| 3,000 years, capacity ×0.46 | 50.1 % | 40 % | 5,795 | 41 | 105,000 | every 3.9 km |
| 9,000 years, capacity ×0.26 | 87.9 % | 10 % | 4,679 | 58 | 224,000 | every 3.9 or 7.8 km |

Between the young and the old world 65 % of the people live somewhere else
(`same-total-three-ways.png`).

### Young worlds belong to their homelands

Moving every homeland 1,500 to 3,000 km on its own landmass:

| Years | People elsewhere | City sites shared |
|---:|---:|---:|
| 1,125 | 86 % | 8 % |
| 1,875 | 81 % | 9 % |
| 3,000 | 47 % | 30 % |
| 6,000 | 12 % | 60 % |
| 9,000 | 2 % | 71 % |

In a young world the homeland pins decide nearly everything, which is control
for the author and a warning that the default homelands are arbitrary.

### A third knob: fast spread, slow growth

| Spread, growth per century, 3,000 years | People (million) | Land settled | Settled land under a quarter full | Over three quarters full | Towns |
|---|---:|---:|---:|---:|---:|
| 1 km/yr, 0.7 (as before) | 780 | 51.7 % | 14 % | 86 % | 6,724 |
| 3 km/yr, 0.25 | 1,091 | 90.0 % | 3 % | 64 % | 10,602 |
| 3 km/yr, 0.15 | 555 | 86.3 % | 18 % | 0 % | 7,270 |
| 5 km/yr, 0.15 | 706 | 89.0 % | 1 % | 0 % | 9,114 |
| 5 km/yr, 0.10 | 311 | 84.3 % | 70 % | 0 % | 2,831 |

People reach nearly all the land early and fill it slowly, so density grades
from old cores to thin margins instead of stopping at an edge. Earth's own rate
supports the slow end: the compilation used for the 1300 total gives 170–400
million in year 1 and 360–432 million in 1300, under 0.1 % a year.

### Pros and cons

| Knob | Gives | Costs |
|---|---|---|
| Years | Old cores, a frontier, empty lands to explore; strong control by homeland pins | A hard edge; whole continents empty; arbitrary without pins |
| Capacity | An evenly settled world at any total; robust to homelands | No frontier; towns vanish in thin worlds until thresholds are relative |
| Spread against growth | Land reached everywhere, cores fuller than margins, closest to Earth | Two numbers that trade against each other; no land ever full at the slow end |

**Recommendation.** Do not ask the author for one "fullness". Ask for a target
population (or a share of capacity) and an age. Default to fast spread and slow
growth, solve the growth rate for the target, and keep years for worlds that
should have a frontier. Fix the town threshold and spacing first.

## 3. Seafaring

| Widest crossing | People (million) | Habitable land settled | Other landmasses settled | Landmasses lived: over 100,000 / 10,000–100,000 / 1,000–10,000 km² | Port towns | Sea lanes (km) | States with land overseas | Seconds |
|---|---:|---:|---:|---|---:|---:|---|---:|
| None | 780 | 51.7 % | 0 % | 5 of 15 / 0 of 60 / 0 of 98 | 0 | 0 | 0 of 37 | 10.7 |
| 60 km | 939 | 60.2 % | 15 % | 7 / 12 / 38 | 944 | 103,000 | 19 of 48 | 11.8 |
| 200 km | 995 | 65.0 % | 28 % | 8 / 22 / 53 | 1,147 | 151,000 | 30 of 54 | 12.6 |
| 600 km | 1,076 | 68.6 % | 65 % | 11 / 41 / 74 | 1,447 | 275,000 | 36 of 62 | 14.9 |
| 2,000 km | 1,076 | 68.7 % | 65 % | 11 / 41 / 74 | 1,456 | 304,000 | 36 of 62 | 19.3 |
| Open ocean | 1,076 | 68.7 % | 65 % | 11 / 41 / 74 | 1,456 | 304,000 | 36 of 62 | 25.7 |
| 600 km, settlers only | 1,076 | 68.6 % | 65 % | 11 / 41 / 74 | 0 | 0 | 0 of 63 | 13.1 |

- **It works and repeats exactly.** Islands fill, sea lanes and ports appear
  from the road rule unchanged, and the cost is a few seconds
  (`sea-lanes-0-200-2000.png`: none, 200 km and 2,000 km).
- **Most of the gain is coasting, not islands.** People rise by 20–38 %, but
  only 14–60 million live on new landmasses. Sailing along a coast is faster
  than walking, so the same years reach more land. Seafaring therefore changes
  how full the world is and must be set before that is calibrated.
- **Range stops mattering at 600 km on this world.** What stays empty is too
  far for the time, not too wide: four warm landmasses over 100,000 km², with
  room for 3 to 5 million each, are unreached even on an open ocean.
- **Pace matters more than range.** At 600 km:

| Sailing | People (million) | Large landmasses lived | Port towns | Coastal among the 100 largest towns | Coastal metropolises |
|---|---:|---:|---:|---:|---:|
| 5 km/h | 889 | 9 of 15 | 524 | 0 % | 0 % |
| 10 km/h, port 4 h | 1,076 | 11 | 1,447 | 2 % | 8 % |
| 20 km/h | 1,320 | 13 | 2,160 | 7 % | 8 % |
| Port 0 h | 1,113 | 12 | 1,746 | 17 % | 26 % |
| Port 12 h | 1,023 | 11 | 855 | 1 % | 5 % |
| Port 40 h | 872 | 9 | 527 | 0 % | 0 % |

- **Limit: ports do not become great cities.** A town's size counts people
  within 10 hours over land, and a coast site has half a hinterland. Only a
  free port moves large towns to the sea. Size needs to count what a port
  reaches by water, or the traffic it carries.
- **Limit: states scatter.** With rule by sea at 600 km the median state has
  three separate pieces and the worst has 20; 36 of 62 hold land overseas. Without it
  ("settlers only") no state crosses water and 6 % of settled land has no state.
  Rule by sea needs its own reach, or islands need their own seats.
- **Small polar islands stay empty** whatever the range: 27 of the 35 unlived
  islands under 1,000 km² touch no unfrozen sea.

**Several peoples.** Only those who sail get islands, and they also gain on
their own coasts.

| Who sails | Lowlanders (million) | Highlanders | Forest folk | Steppe riders | Island land lived | Mixed land |
|---|---:|---:|---:|---:|---:|---:|
| Nobody | 162 | 119 | 51 | 178 | 0 % | 3.6 % |
| Lowlanders, 600 km | 234 | 119 | 51 | 178 | 16 %, all theirs | 3.3 % |
| Forest folk, 2,000 km | 162 | 117 | 70 | 176 | 2 %, all theirs | 7.3 % |
| All, 600 km | 234 | 135 | 63 | 254 | 41 %, split 40 / 19 / 2 / 40 | 10.7 % |

Island land is on landmasses under one million km². When all sail, land held by
two peoples triples.

**Recommendation.** Add seafaring as a people's crossing range, with sailing
pace and port cost as declared constants. Start with settlers, lanes and ports;
leave rule by sea out until states have a sea reach of their own. Give ports
their water hinterland before trusting which towns are large.

## 4. Levels of state

Three levels cost a few floods of a second or two each.

| Level | Seats | Units | Median area (km²) | 10th–90th percentile | Median people | 10th–90th percentile |
|---|---|---:|---:|---|---:|---|
| Province | every town | 6,724 | 4,344 | 2,284–10,788 | 104,000 | 53,000–186,000 |
| Kingdom | cities | 512 | 74,565 | 19,130–192,005 | 1.30 million | 0.27–3.05 million |
| Empire | metropolises | 37 | 1,325,265 | 330,946–2,221,577 | 14.6 million | 3.1–47.9 million |

A kingdom holds 11 provinces at the median (1 to 56; 25 hold one) and an empire
12 kingdoms (1 to 34).

### Three ways to nest them

| Way | Provinces cut by a kingdom border | Kingdoms cut by an empire border | Province layer | Seats without a parent (province / kingdom) | Detached pieces (kingdom / empire) | Borders on divides (kingdom / empire) |
|---|---:|---:|---|---|---|---|
| Independent floods | 2,094 (10.6 % of land) | 142 (10.0 %) | The market areas | 42 / 31 | 0 / 0 | 36 % / 32 % |
| Top-down (children flood inside the parent) | 0 | 0 | 10 % of land changes | 102 / 31 | 0 / 0 | 34 % / 32 % |
| Bottom-up (a province follows the city that reaches its seat first) | 0 | 0 | The market areas | 42 / 31 | 5 / 8 | 39 % / 42 % |

Divides are 6–7 % of all edges, so borders follow them five to six times more
often than chance at every level. Picture: `levels-independent-vs-bottom-up.png`
(independent above, bottom-up below; empire borders red, kingdoms coloured).

- **Independent floods do not nest:** a tenth of the land lies under another
  parent than its unit's seat.
- **Top-down nests** but redraws provinces, so they stop being market areas,
  and it strands more seats.
- **Bottom-up nests and keeps the provinces.** Upper borders run along province
  borders, a pinned territory is a list of provinces, and borders sit on
  divides most often. It makes a few exclaves, and land beyond a province's
  reach (10 % of settled land here) belongs to no kingdom.

### The levels are two distances

| City radius, metropolis radius | Kingdoms | Median area (km²) | Median people | Empires | Median people | Kingdoms per empire | Empires of one kingdom |
|---|---:|---:|---:|---:|---:|---:|---:|
| 100 km, 600 km | 1,155 | 31,500 | 0.57 million | 36 | 15.6 million | 28.5 | 0 |
| 150 km, 600 km (as before) | 512 | 73,800 | 1.26 million | 37 | 14.6 million | 12 | 1 |
| 250 km, 600 km | 187 | 229,000 | 3.2 million | 42 | 12.8 million | 3.5 | 9 |
| 150 km, 1,000 km | 512 | 73,800 | 1.26 million | 15 | 37.8 million | 32 | 0 |
| 250 km, 1,500 km | 187 | 229,000 | 3.2 million | 10 | 59.7 million | 12 | 0 |
| 400 km, 1,000 km | 80 | 489,000 | 7.4 million | 19 | 21.2 million | 3 | 4 |

"How many levels" matters less than these two numbers. Levels closer than about
four to one in distance give parents with a single child.

### How stable each level is

| Test | Province | Kingdom | Empire |
|---|---:|---:|---:|
| Harvest 3 % richer: land keeping its seat | 96 % | 83–85 % | 85–87 % |
| Harvest 3 % richer: seats kept, picked by mesh rings | 99.9 % | 89 % | 92 % |
| Harvest 3 % richer: seats kept, picked in kilometres | — | 100 % | 98 % |
| Another mesh (800k): seats matched, mesh rings | — | 31 % | 16 % |
| Another mesh: seats matched, picked in kilometres | — | 39 % | 33 % |

Seats "in kilometres" are peaks of the people within about 40 km, kept best
first and at least 150 km apart (600 km for empires). That rule gives 461
kingdom and 99 empire seats here, so its distances need retuning.

- **A small change moves a sixth of the land** to another kingdom or empire
  when seats come from mesh rings. Picking them in kilometres removes that.
- **Neither rule survives another mesh.** Only 29 % of kingdom land has the same
  capital on both meshes. The synthesis made this a gate of its fourth slice;
  it is not reachable, and not needed while a scenario is keyed on one planet
  build.
  Seats the author accepts must be saved as pins so a rebuild keeps them.
- **A pin stays local.** One town made a capital changed no land outside its
  new kingdom in any of the three ways, and no empire border.

**Recommendation.** Three levels, nested bottom-up, with the two distances as
the author's settings. Pick seats in kilometres. Give every province a kingdom
(the nearest by cost, without a reach limit) so no land is left over.

## What this settles

| Decision | Recommended | Why |
|---|---|---|
| Trees and edges | Own level; trees are local | The alternative costs hours of tiles, and anchoring bends the local map |
| Fullness | Target population and age; fast spread, slow growth by default | Years alone move a frontier; capacity alone has none |
| Seafaring | A crossing range per people; settlers, lanes and ports first | Cheap and exact; rule by sea and port size need more work |
| State levels | Three, bottom-up, two distances as settings | The only way that nests and keeps provinces as market areas |

Changes to the synthesis: its rule that towns defined in kilometres would agree
across meshes is withdrawn, and the gate of its fourth slice becomes "seats hold
under small changes and accepted seats are saved as pins".

Problems found that the slices must solve:

- Town threshold and spacing are absolute and mesh-bound (no towns in a thin
  world, 45 km spacing at any density).
- Ports stay small.
- States by sea break into many pieces.
- Riverside woodland differs between levels until rivers have identity.
- Default homelands are arbitrary and decide a young world.

## Limits

- One world and seed; one or two sites for edges; prototype constants.
- The fullness runs have no roads, so their city counts differ slightly from
  the second batch (517 against 512).
- The two-mesh test compares two growth runs, not one population on two meshes.
- Local-tile cost is estimated, not run.
- Earth is compared by world totals only.
- No product code, schema or test was written.

## Files

Scripts and results are kept locally in `artifacts/research-notes/living-world/`,
not tracked: `d1_tree_edges.py`, `d2_fullness.py`, `d2b_pace.py`,
`d3_seafaring.py`, `d4_states.py`, with results and the pictures named above
under `out/d1` to `out/d4`.
