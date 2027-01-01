# Strongholds at the shore: a landing is guarded at the water — 2026-11-12

Follows [strongholds on local ground](2026-11-12-strongholds-on-local-ground.md),
which found that a stronghold at a landing stands a cell inland. The owner
chose to take those strongholds down to the shore.
Catalog entry: D35 in the [decision catalog](../../decisions/living-world.md).

Nothing here is adopted. The recommendations are for the owner to accept or change.

## Question

1. How near the sea do real castles of the coast stand, and on what ground?
2. Where is the shore before a landing stronghold of the history?
3. Which rule puts the stronghold, and the port beside it, where real ones
   stand?
4. Does the place hold on another map?

## Answer in short

- **Real castles of the coast stand at the very shore.** Of 337 castles
  within 10 km of the sea in five regions of Europe, a fifth stand within
  250 m of it and a third within 500 m, where a twentieth and a tenth of the
  ground lie. Castles are five times as dense in the first 250 m as further
  inland; nothing gathers them a few kilometres back.
- **On gentle shores they stand 180 m from the sea and 9 m above it**, a
  little above the land around, and on points: nearly half have the sea on
  more than half the ground within 1 km, where a third of the shore has.
- **The strongholds of the history stand 6 to 9 km from the shore** on the
  planet mesh, and none within 2 km.
- **Their towns are ports.** In the year 3000 every town at a landing
  stronghold is a port, of 26,000 people at the median. Port and stronghold
  go to the shore together.
- **The local map has another shore than the mesh.** Before 24 sampled
  strongholds the shore lies 1 to 17 km from the place where the mesh has it
  at 6 to 8 km. Three places lie in the sea on the local map. The shore has
  to be found on a map, not read from the mesh.
- **The chosen rule.** The stronghold goes to the most seaward shore within
  2 km of the shore nearest its place and takes the highest ground within
  300 m of it, or stands at the water. The port goes to a stream's mouth
  within 3 km, else to the nearest shore.
- **That matches real castles on gentle shores** in distance to the sea
  (260 m against 180 m), height above it (6 m against 9 m), standing among
  the land around and points of the shore. The pull of castles to stream
  mouths is not reproduced.
- **The place holds as before**: it has no raiders' way in it; on a shifted
  map it moves over 150 m in 1 of 6 cases, so it is worked out once and kept.

## Method

**Earth.** OpenStreetMap castles (`historic=castle`; manors and palaces kept
apart), forts and towns in five boxes of two degrees: Wales, Argyll, the
Danish isles, Dalmatia and Brittany. The ground is Copernicus GLO-90 on a
90 m grid. The sea is the ground at sea level that joins the edge of the box
or covers 25 km² or more. Per site: distance to the sea, height above it,
height over the ground within 500 m, rank of its height among the land within
300 m, share of sea within 1 km, distance to the mouth of a stream that drains
20 km² or more. 40,000 random points of land per box give the baseline. Two
further boxes (Cornwall, the Peloponnese) could not be fetched: the public map
servers refused the requests.

"Earth on like ground" weights the sites within 1 km of the sea so that the
classes of relief weigh as among the generated sites; 23 of those 24 have
under 50 m of relief within 1 km.

**Generated.** 24 landing strongholds of the year 3000 of the first world:
the 12 of the last report and 12 more at random. For each:

- the distance to the shore on the mesh;
- a local window half-way to the place of sea next to it, where the mesh has
  its shore (10 km in radius, 90 m a pixel);
- a province map of 25 km around the place at 200 m a pixel, on which the
  nearest shore is found;
- a local window of 8 km at that shore, 90 m a pixel; six have twins shifted
  3 km and at half the pixel size.

Streams and measures are those of the last report, with the measures of the
Earth sites added.

**Rules tested** (16 on the same windows):

| Where the stronghold lands | Variants |
|---|---|
| The shore nearest its place | Highest ground within 200, 300, 500 or 1,000 m; or at the water. |
| Where the straight way from the place of sea meets the shore | Highest ground within 200 m. |
| A stream's mouth within 2, 3 or 5 km of the nearest shore, else that shore | Highest ground within 200 or 300 m. |
| The most seaward shore within 0.5, 1 or 2 km of the nearest shore | Highest ground within 200 or 300 m. |

Ground steeper than 15° is not built on, and with less than 5 m above the
sea to gain the stronghold stands at the water.

## 1. Real castles by the sea

| Region | Land within 10 km of the sea | Castles | Of them within 10 km of the sea | Within 1 km |
|---|---:|---:|---:|---:|
| Wales | 41 % | 101 | 75 | 31 |
| Argyll | 95 % | 53 | 52 | 39 |
| The Danish isles | 79 % | 18 | 18 | 8 |
| Dalmatia | 36 % | 46 | 31 | 21 |
| Brittany | 49 % | 214 | 161 | 44 |
| All | | 432 | 337 | 143 |

Of the 432 castles 94 are tagged defensive.

Sites within 10 km of the sea:

| | Ground | Castles (337) | Defensive castles (72) | Towns (155) |
|---|---:|---:|---:|---:|
| Distance to the sea, km (quartiles) | 1.26, 3.02, 5.72 | 0.27, 1.73, 4.79 | 0.18, 0.45, 2.17 | 0.40, 1.14, 3.65 |
| Within 250 m | 5 % | 20 % | 32 % | 13 % |
| Within 500 m | 11 % | 34 % | 53 % | 35 % |
| Within 1 km | 21 % | 42 % | 60 % | 47 % |

Castles per 1,000 km² of land, by the land's distance from the sea:

| Distance from the sea | Castles | Defensive castles |
|---|---:|---:|
| Under 250 m | 34.8 | 11.9 |
| 250 to 500 m | 22.6 | 6.9 |
| 0.5 to 1 km | 7.9 | 1.5 |
| 1 to 2 km | 6.9 | 1.5 |
| 2 to 5 km | 6.1 | 0.9 |
| 5 to 10 km | 6.6 | 0.7 |
| Over 10 km | 3.2 | 0.7 |

- **The shore draws castles, and only the shore.** Beyond 500 m the density
  is that of the country inland.
- **Nothing stands "behind" a landing.** No band a few kilometres from the
  sea holds more castles than the next.

Castles within 1 km of the sea, on shores like the generated (40 castles on
shores with under 50 m of relief carry nearly all the weight):

| | Castles | Ground within 300 m of the sea | Towns |
|---|---:|---:|---:|
| Distance to the sea, km | 0.09, 0.18, 0.28 | 0.09, 0.18, 0.20 | 0.32, 0.40, 0.46 |
| Height above the sea, m | 5, 9, 16 | 2, 3, 8 | 6, 10, 14 |
| Rank among the land within 300 m | 0.35, 0.57, 0.79 | 0.21, 0.38, 0.56 | 0.31, 0.48, 0.55 |
| Share of sea within 1 km | 0.17, 0.50, 0.67 | 0.34, 0.43, 0.54 | 0.17, 0.27, 0.36 |
| Sea on more than half the ground within 1 km | 46 % | 32 % | 4 % |
| Within 1 km of a stream's mouth | 13 % | 7 % | 19 % |

- **A castle of the shore takes a small height**: 9 m above the sea where
  ground as near has 3 m.
- **It leans to points of the shore**, a town does not.
- **A town leans to a stream's mouth**: 19 % within 1 km where 9 % of the
  ground within 1 km of the sea is; a castle less (13 % against 7 %).

## 2. The shore before a landing stronghold

On the planet mesh, the last 1,000 years of the first world:

| Stands behind | Strongholds | Distance to the shore, km (quartiles) | Within 2 km |
|---|---:|---:|---:|
| A landing | 1,332 | 5.9, 7.2, 8.6 | none |
| A divide | 1,998 | 212, 337, 530 | none |
| An open border town | 1,870 | 307, 478, 727 | none |

All but three of the landing strongholds have a place of sea next to theirs,
12 to 17 km away, and the mesh has its shore half-way.

On local maps, the 24 sampled:

| | |
|---|---:|
| Distance to the shore on the mesh, km (quartiles) | 5.9, 6.9, 7.5 |
| Distance to the shore on the local map, km | 4.9, 9.4, 11.6 |
| Least and most | 1.0 and 17.0 |
| Places that lie in the sea on the local map | 3 (1.0, 2.7 and 3.0 km from land) |
| Places of sea on the mesh that are land on the local map | 4 |
| Windows half-way to the place of sea that show no sea | 2 |

- **The shore cannot be read from the mesh.** It was found on a province map
  around each place, and that shore agreed with the local windows.
- **The shore of these windows is gentle**: 19 m of relief within 1 km at the
  median. A third of it lies within 1 km of a stream's mouth, where 7 to 9 %
  of Earth's shore does.

Towns at strongholds, in the year 3000:

| Stands behind | Strongholds | With a town at the place | Of them ports | People (median) |
|---|---:|---:|---:|---:|
| A landing | 165 | 134 | 134 | 26,000 |
| A divide | 221 | 63 | none | 325 |
| An open border town | 212 | 210 | none | 371 |

A landing stronghold is the castle of a port city. One town in nineteen of
the world is a port.

## 3. Rules against Earth

The 24 strongholds; Earth's castles within 1 km of the sea on like ground.

| Measure | Earth's castles | Nearest shore, 200 m | Nearest shore, 300 m | Where the way lands, 200 m | A stream's mouth, 300 m | A point of the shore, 300 m (chosen) |
|---|---:|---:|---:|---:|---:|---:|
| Distance to the sea, km | 0.09, 0.18, 0.28 | 0.09, 0.20, 0.27 | 0.31, 0.36, 0.37 | 0.09, 0.09, 0.20 | 0.13, 0.25, 0.33 | 0.09, 0.26, 0.29 |
| Height above the sea, m | 5, 9, 16 | 1, 7, 10 | 6, 10, 13 | 1, 3, 6 | 2, 6, 10 | 2, 6, 10 |
| Height over the ground within 500 m, m | −0.5, +2.9, +8.3 | −0.7, +0.5, +1.9 | 0.0, +0.8, +3.0 | −0.4, +0.4, +2.2 | +0.3, +0.7, +1.9 | +0.4, +1.8, +3.5 |
| Rank among the land within 300 m | 0.35, 0.57, 0.79 | 0.04, 0.54, 0.61 | 0.48, 0.59, 0.62 | 0.05, 0.50, 0.62 | 0.46, 0.52, 0.65 | 0.39, 0.59, 0.66 |
| Share of sea within 1 km | 0.17, 0.50, 0.67 | 0.27, 0.31, 0.40 | 0.20, 0.24, 0.35 | 0.38, 0.41, 0.46 | 0.28, 0.37, 0.43 | 0.40, 0.42, 0.51 |
| Sea on more than half the ground within 1 km | 46 % | none | none | 8 % | 4 % | 33 % |
| Within 1 km of a stream's mouth | 13 % | 12 % | 12 % | 33 % | 67 % | 33 % |

- **The nearest shore is a bay.** The shore nearest a place inland faces it:
  no stronghold there has the sea on half its surroundings.
- **A point of the shore fits best**: distance, height, standing and the sea
  around come out near Earth's.
- **Where the way lands is no better than the nearest shore**, and lies
  1.1 km from it at the median.
- **Under the chosen rule 17 of 24 stand on a height over the landing** and
  7 at the water, 5 to 12 km from their place on the mesh at the quartiles.

The port, put on gentle dry ground at a stream's mouth within 3 km of the
nearest shore, else at that shore:

| | Earth's towns on like ground | The port |
|---|---:|---:|
| Within 1 km of a stream's mouth | 19 % (ground 9 %) | 67 % (shore 33 %) |
| Distance to the sea, km | 0.32, 0.40, 0.46 | 0.09 |
| Height above the sea, m | 6, 10, 14 | 1, 2, 3 |

- **Twice the shore's share, as on Earth**: 16 of 24 ports stand at a mouth.
  With a search of 2 km it is 54 %, with 5 km 83 %.
- **The stronghold stands 0.6 to 1.7 km from its port** (1.2 km at the
  median) and 5 m above it.

## 4. Does the place hold?

The six strongholds with twin windows:

| Rule | Moved over 150 m in a window shifted 3 km | At half the pixel size |
|---|---:|---:|
| The stronghold: a point of the shore, 300 m | 1 of 6 (most 0.2 km) | 2 of 6 (most 0.3 km) |
| The port | none (most 56 m) | 1 of 6 (most 0.2 km) |
| Nearest shore, 200 m | 2 of 6 (most 0.3 km) | 1 of 6 (most 0.6 km) |

A kept place read on the shifted map lies 1.0 m higher or lower at the median
(2.1 m at most) and as far from the sea within a pixel.

Nothing in the rule depends on the raiders' way or on the century, so the
place is one for the whole history and for both worlds, as in the last report.

## Pictures

Each sampled stronghold has a local map at its shore (24, and a sheet of
twelve): the stronghold in red, the port as a black dot, the straight way from
the place of sea as a brown line, and a ring where the place on the mesh lies
inside the map.

## What this settles

Recommendations, for the owner to accept or change:

1. **A stronghold at a landing stands at the shore**, and its port with it.
2. **The shore is the local map's.** It is found on a province map around the
   place, not taken from the mesh.
3. **The stronghold goes to a point of the shore**: the most seaward shore
   within 2 km of the shore nearest its place. It takes the highest buildable
   ground within 300 m of it, if that is 5 m or more above the sea, and else
   stands at the water.
4. **The port goes to a haven**: a stream's mouth within 3 km of the nearest
   shore, else that shore.
5. **The place is worked out once and kept**, as in the last report, which
   this rule replaces for strongholds at a landing.

## Problems found

- **Local maps and the mesh disagree about the shore**, by up to 10 km, and
  three places of land lie in the sea locally. Why was not found. Every port
  of the world (one town in nineteen) will meet this.
  ([The shore of local maps](2026-11-12-the-shore-of-local-maps.md) finds the cause, a warp of
  the coast decided in ADR-0090, and reads the shore by the product's coast
  test instead of a province map.)
- **A castle's pull to a stream's mouth is missing** (33 % as the shore;
  Earth's castles twice the shore's share), and the port's is set by one
  number.
- **The port stands at the very waterline**, where real towns keep 400 m and
  10 m above the sea.
- **Generated shores have far more stream mouths than the Earth boxes** (a
  third of the shore within 1 km of one, against 7 to 9 %). The streams are
  not counted alike, so this is not a finding about the terrain.
- **The stronghold stands a little low**: 6 m above the sea against 9 m.
- **Strongholds behind a divide were not taken to the pass.**
- **Unchanged:** no castle stands low inland, the rugged fit rests on ten
  sites, a capital is raided too often.

## Limits

- 24 strongholds of one year of one world, six with twin windows. All their
  shores are gentle; rugged shores were not tested.
- Earth: five boxes of Europe, castles of all centuries as mapped by
  volunteers, a surface model with trees and buildings. On gentle shores
  there are 40 castles and 26 towns.
- The sea of the Earth boxes is ground at sea level; reclaimed land and tidal
  flats are counted with it.
- Earth's streams drain 20 km²; the generated ones gather the water of 20 km²
  at the mean runoff.
- Local windows were composed with the committed code of `d56943e`.
- No product code, schema or test changed.

## Sources

- Castles, forts and towns: © OpenStreetMap contributors, under the
  [Open Database Licence](https://www.openstreetmap.org/copyright), read
  through the Overpass API on 2026-11-12.
- Ground: Copernicus DEM, GLO-90 (© DLR e.V. 2010–2014 and © Airbus Defence and
  Space GmbH 2014–2018, provided under COPERNICUS by the European Union and
  ESA; read from the public AWS bucket). Downloads were deleted after the
  measurement.

## Files

Scripts and results are kept locally, not tracked. In
`artifacts/research-notes/defence-sites/`: `coast_fetch.py`, `coast_sites.py`
with `coast-sites.json` and `coast-sites.npz`. In
`artifacts/research-notes/living-world/`: `t18_landings.py` (strongholds and
the mesh's shore), `t19_shore.py` (the sample, the province maps and the
windows), `t20_shore_sites.py` (the rules, the measures and the pictures; the
chosen rules are `head300` and `port`); results under `out/t19` (windows where
the mesh has its shore) and `out/t19s` (`sample.json`, `shore.json`,
`site-*.png`, `sheet.png`).
