# The shore of local maps: warped by design, and read by a test — 2026-11-12

Follows [strongholds at the shore](2026-11-12-strongholds-at-the-shore.md),
which found the shore of local maps 1 to 17 km from strongholds that the
planet mesh puts 6 to 8 km from it, and did not find why. The owner chose
that question for this round.
Catalog entry: D35 in the [decision catalog](../../decisions/living-world.md).

Nothing here is adopted. The recommendations are for the owner to accept or change.

## Question

1. Why does a local map draw the shore elsewhere than the planet mesh has it?
2. How far apart are the two, and how many places does it touch?
3. What should the generated civilization read, and what could the terrain
   change?

## Answer in short

- **It is by design.** [ADR-0090](../../adr/0090-regional-coast-detail-below-drawing-precision.md)
  keeps the drawn coast for the planet and gives every regional level a
  refined coast: the drawing smoothed, then moved by a warp. The planet's land
  is the drawing's at every one of its 3.2 million places.
- **The warp moves the coast by 5.5 km at the median**, by 10 km or more at
  one point in ten and by 20 km at most. A drawing unit of this world is
  13 km. Three coarse waves (105, 52 and 26 km long) do nearly all of it.
- **A second cause is the mesh's own figure.** Its distance to the coast is
  half a link. The drawn coast lies 5.7 to 12.9 km from the landing
  strongholds (quartiles) where that figure says 5.9 to 8.6 km.
- **Only the coast is touched.** On a local map 16 % of the places of land
  beside the sea are sea, and 14 % of the places of sea beside land are land.
  That is 0.6 % of the land either way, and it is the same at every regional
  level.
- **It touches the ports.** 930 towns have their place in the sea on a local
  map: 916 ports (12 % of them) and 14 others, among them 8 of 375 capitals
  and a city of 310,000. A third of all ports lie over 10 km from their local
  shore.
- **No map is needed to find the shore.** The product's coast test gives the
  land of a local window exactly, and the nearest shore by that test lies
  0.6 km from the one found on a province map, in four thousandths of a
  second a place.
- **Sea crossings hold**: 3 of 1,050 crossings of raiders' ways close on a
  local map.
- **The land the warp adds is low**: 7 m above the sea where the drawing's
  own land as near the shore has 20 m.

## Method

The code of the coast was read (`pipeline/planet_coast.py`, with its callers),
and its test was called from a frozen copy of the committed code of `d56943e`:
land as drawn, land after the smoothing alone, and land with the warp down to
the detail of the region, province and local levels. It was applied to:

- every place of the planet mesh (3.2 million);
- the towns, ports and strongholds of the history of the last report, and the
  sea crossings of its raiders' ways in the last 1,000 years;
- 406 distinct places of landing strongholds and 3,000 ports, for the
  distance to the nearest shore: 32 bearings, a step of 300 m, to 30 km;
- the 24 local windows of the last report, pixel by pixel.

Other warps were tried by calling the same displacement with other lists of
waves. No product code was changed.

## 1. What draws each shore

| Shore | Rule |
|---|---|
| The drawing | Polygons traced to about one drawing unit: 13.1 km in this world (a frame 2,880 units wide on a planet of 6,000 km). |
| The planet mesh | A place is land where the drawing has land. Its recorded distance to the coast is, beside the sea, half the link to the nearest place of sea. |
| Region, province and local maps | The drawing's rings smoothed over 0.3 units, then every point moved by nine waves of noise before the test. A finer level only adds finer waves. |

The waves of the warp in this world:

| Wavelength, km | 105 | 52 | 26 | 13 | 6.5 | 3.3 | 1.6 | 0.8 | 0.4 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Amplitude, km | 7.9 | 6.0 | 4.5 | 3.3 | 1.6 | 0.8 | 0.4 | 0.2 | 0.1 |
| Median move with the waves down to it, km | 3.7 | 4.8 | 5.2 | 5.4 | 5.4 | 5.5 | 5.5 | 5.5 | 5.4 |

A region map uses the first four, a province map six, a local map all nine.

How far the whole warp moves a point of the coast:

| | km |
|---|---:|
| Lower quartile, median, upper quartile | 3.6, 5.5, 7.7 |
| Nine points in ten move less than | 9.9 |
| 99 in 100 less than | 13.7 |
| The most | 19.8 |

The ADR expected "up to about one drawing unit". One point in a hundred moves
further.

## 2. Places that change

Of 749,099 places of land, 29,916 have a place of sea next to them; 30,626
places of sea have land next to them.

| | After smoothing alone | Region map | Province map | Local map |
|---|---:|---:|---:|---:|
| Places of land beside the sea that are sea | 1.4 % | 15.6 % | 15.6 % | 15.6 % |
| Other places of land that are sea | none | 0.01 % | 0.01 % | 0.01 % |
| Places of sea beside land that are land | 1.3 % | 13.5 % | 13.6 % | 13.6 % |
| Other places of sea that are land | none | none | none | none |

- **4,734 places of land are sea on a local map and 4,236 places of sea are
  land**: 0.63 and 0.57 % of the land.
- **The levels agree with each other.** Between a province and a local map
  0.6 % of the coastal places differ.

## 3. People, towns and ways

The history of the last report, in the year 3000:

| | |
|---|---:|
| People on places of land that are sea on a local map | 0.8 % |
| Towns whose place is sea on a local map | 930 of 142,627 |
| Ports among them | 916 of 7,607 (12 %) |
| Other towns | 14 |
| Towns of 5,000 and more among them | 16 of 2,639 |
| Capitals among them | 8 of 375 |
| The largest | 310,000 people |
| Landing strongholds of the last 1,000 years whose place is sea | 7.4 % |
| Strongholds behind a divide or in an open border town | none |
| Sea crossings of raiders' ways that close on a local map | 3 of 1,050 |

A sea crossing is 30 places of sea long at the median, so a warp of a few
kilometres seldom closes one.

## 4. The distance to the shore

Nearest shore from the place, lower quartile, median, upper quartile:

| | On the mesh | Of the drawing | Of the local map |
|---|---:|---:|---:|
| Landing strongholds (406 places), km | 5.9, 7.1, 8.6 | 5.7, 8.7, 12.9 | 4.5, 9.3, 12.9 |
| Ports (3,000), km | 5.7, 6.9, 8.2 | 3.9, 7.5, 11.1 | 3.6, 7.2, 11.4 |

| Landing strongholds | |
|---|---:|
| Drawing less mesh, km | −0.7, +2.1, +4.7 |
| Local map less drawing, km | −2.7, +0.3, +3.2 |
| Local shore within 2 km of the drawing's | 37 % |
| Further than 5 km from it | 26 % |
| Least and most on a local map, km | 0.3 and 28.2 |

| Ports | |
|---|---:|
| Over 10 km from the local shore | 33 % |
| Over 15 km | 10 % |
| Place is sea on a local map | 12 % |

- **Two things widen the spread.** The mesh's figure is half a link whatever
  the drawing does, and the warp then moves the drawn shore by about 3 km
  either way.
- **The mesh's figure is no distance to the shore.** It is a figure of the
  mesh, not of the drawing.

## 5. The ground the warp adds

The 24 local windows; land within 3 km of the local shore.

| | Land the drawing has as sea | The drawing's own land |
|---|---:|---:|
| Share of the land near the shore (quartiles over windows) | 0.5, 19, 52 % | |
| Height above the sea, m | 2, 7, 15 | 11, 20, 33 |
| Relief within 1 km, m | 8, 16, 22 | 20, 29, 42 |
| Under 2 m | 28 % | 4 % |

The added land is a low apron before the drawn coast. The strongholds of the
last report stood 6 m above the sea where real ones stand 9 m; how many of
them stand on such ground was not counted.

## 6. Reading the shore without a map

| | |
|---|---:|
| Pixels of the 24 windows whose land is the coast test's | all |
| Nearest shore by the test, km | 5.0, 9.6, 12.0 |
| Nearest shore found on a province map (last report), km | 4.8, 9.3, 11.6 |
| Between the two shore points, km | 0.2, 0.6, 0.8 |
| Within 1 km of each other | 19 of 24 |
| The most | 3.5 km |
| Time for a place | 0.004 s |

The test is a pure function of the world, its seed and the position. The
province map of the last report took five seconds a place with its tiles
already made. Where two shores are almost as near, the two ways can choose
different ones.

## 7. What the terrain could change

Coastal places are the places of land beside the sea and of sea beside land.

| Warp | Coastal places that change between planet and local map | A point moves, km (median; nine in ten under) |
|---|---:|---:|
| As it is | 14.6 % | 5.4; 9.9 |
| Half the amplitude | 7.5 % | 2.7; 5.0 |
| Without the two coarsest waves | 7.7 % | 2.8; 5.0 |
| From one drawing unit down (without the three coarsest) | 5.2 % | 1.8; 3.3 |
| No warp, smoothing alone | 1.3 % | none |
| The planet given the two waves its mesh resolves | 7.5 % | as it is |

- **Half the disagreement is in waves the mesh could carry.** A planet built
  with the 105 and 52 km waves would differ from local maps at 7.5 % of
  coastal places, but its own coast would leave the drawing at 12.7 % of
  them.
- **A warp from one drawing unit down** stays within what the drawing does
  not resolve and leaves 5 %.
- Each of these is a change to ADR-0090 and to every regional map.

## Pictures

Eight maps of 60 km around landing strongholds: the drawn coast as a black
line, land the warp adds in orange, land it takes in darker blue, and the
places of the mesh as dots, green for land and blue for sea.

## What this settles

Recommendations, for the owner to accept or change:

1. **The civilization reads land and shore from the regional coast test**,
   not from the mesh and not from a composed map. This replaces "found on a
   province map" in the last report.
2. **A town whose place is sea on a local map stands on the nearest land**; a
   port goes to its shore by the rule of the last report in any case.
3. **The mesh's distance to the coast is not used as a distance to the
   shore.**
4. **Sea crossings and landings need nothing.**
5. **The coast rule can stay as it is.** With recommendation 1 the
   civilization does not need the planet and the local maps to agree. If the
   owner wants them nearer, the warp from one drawing unit down costs least.

## Problems found

- **Land the warp adds has no place on the mesh**: 4,236 places' worth, 0.6 %
  of the land. It has no people, and a regional map there has no town to
  show.
- **That land is low and flat.**
- **The greatest port stands in the sea** on local maps until it is moved.
- **The nearest-shore test looks along 32 bearings**; an inlet narrower than
  the gap between two of them can be missed.
- **Unchanged from the last report:** a castle's pull to stream mouths, the
  port at the very waterline, strongholds behind a divide not taken to the
  pass.
  ([Strongholds below the pass](2026-11-12-strongholds-below-the-pass.md) takes up the last.)

## Limits

- One world and one drawing; the sizes follow from its drawing unit of 13 km.
- The ground of section 5 comes from 24 windows on gentle shores.
- Distances to the shore are to the nearest 300 m and stop at 30 km.
- Other warps were tried on the places of the mesh only; no map was drawn
  with them.
- No product code, schema or test changed.

## Files

Scripts and results are kept locally in `artifacts/research-notes/living-world/`,
not tracked: `c1_coast.py` (places, towns, ways, distances and other warps),
`c2_coast_ground.py` (the added ground and the pictures), `c3_coast_check.py`
(the test against the province maps; people and capitals); results under
`out/c1` (`coast.json`, `ground.json`, `check.json`, `coast-*.png`,
`coast-sheet.png`).
