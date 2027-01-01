# Disasters for the living world: floods, eruptions, earthquakes and sea waves — 2026-11-19

The research round of work package
[LW-E3](../../strategy/living-world/work/e-authored-history.md#lw-e3-disasters).
[ADR-0162](../../adr/0162-events-act-through-shared-levers.md) decided that disasters come
from a seeded schedule placed by the world and act only through the shared levers.
The prototype had pestilences, droughts and cold spells
([troubles and falls](2026-11-11-troubles-and-falls.md)), and a nameless calamity
that strikes one town in ten per century. This round adds the four new kinds.
Catalog entry: D35 in the [decision catalog](../../decisions/living-world.md).

Nothing here is adopted. The recommendations are for the owner to accept or change.

## Question

1. How often, and how large, were floods, eruptions, earthquakes and sea waves on Earth,
   counted the way a history of towns needs: events per century that badly damage or
   destroy a town or a region?
2. Where does the planet build let each happen?
3. How long does each last?
4. What does each do through the levers `people`, `harvest`, `town_damage` and `site`?
5. Does a seeded schedule on the reference world give Earth's counts per century?

## Answer in short

- **Earth, about 1800 to 1900, per century:** about 350 earthquakes that killed over a
  hundred people or destroyed over a hundred houses, 113 of them over a thousand;
  about 50 such eruptions; about 30 such sea waves. Earlier centuries show fewer mostly
  because fewer were written down. No catalogue counts pre-industrial floods;
  satellites now see about 480 floods a century beyond the hundred-year level within
  100 km of the large rivers.
- **Placed by the world.** Earthquakes by distance to the nearest plate boundary and
  its kind; eruptions at the active volcanoes by setting; sea waves on coasts facing
  sea boundaries; floods on the plains of rivers of 1,100 m³/s and more. The planet
  archive stores no plate field, so the plates are worked out again from the build's
  seed in about 15 seconds.
- **The reference world is more restless than Earth by land.** Its land lies nearer
  plate edges (5.4 % within 100 km of a converging edge, Earth 2.4 %), so Earth's rates
  give 380 earthquakes a century where Earth's count scaled by land alone gives 250.
  It has fewer volcanoes and trenches by land, so 27 eruptions and 10 sea waves
  instead of 38 and 23.
- **Lengths:** an earthquake or a sea wave is one day; an eruption runs 4 months at the
  median (VEI 3), with its climax at the start; a flood 9 days, and a great flood spoils
  the harvest for two years.
- **What they do:** they kill people and blow towns down, but towns rebuild: real
  cities hit by a destructive earthquake grew as much over the century as others. So a
  disaster's blow to a town is regained like the calamity's, not kept like a plunder's
  scar. An eruption buries the towns in its core; a great one cools a hemisphere for two
  years.
- **The schedule gives Earth's counts.** 22,677 disasters in 3,000 years on the
  reference world: 380 earthquakes, 341 floods, 26 eruptions and 9 sea waves a century,
  each within 7 % of the rate it was drawn from, the same in a second seed. In the
  reference history 107 earthquakes a century kill over a thousand or wreck over a
  thousand houses in its last millennium, as Earth's rate gives (106), but only 71 of
  the smaller class reach a hundred dead or houses (Earth's rate 256).

## Method

Scratch code in `artifacts/research-notes/living-world-disasters/`, reference world
Aethelara (6,000 km radius, build `planet-3200k-v32`, land 105.9 million km²) and the
reference history (`towns-sitefreeF-quick-100`, people of the troubled world). Earth's
land is 146.6 million km² on a quarter-degree grid of Natural Earth's coastlines, so
"scaled to the world's land" is × 0.722.

**Size classes.** An event is counted by what it did, as NOAA's catalogues record it:

| Class | Deaths, or houses destroyed | For a pre-industrial history |
|---|---|---|
| 1, damaging | 101 to 1,000 | badly damages a town |
| 2, destructive | over 1,000 | destroys a town |
| 3, catastrophic | over 10,000 dead | wrecks a region |

Where a record gives no number, NOAA's descriptor of the same range is used. Floods
are counted by deaths only (flood archives count no houses) and, physically, by
recurrence.

**Earth catalogues.** Each was downloaded into its own folder, read as data, measured
and deleted; the result tables are kept.

| Catalogue | What it counts | Incomplete where |
|---|---|---|
| NOAA NCEI significant earthquakes (6,698) | 10 or more dead, about $1 million of damage, magnitude 7.5 or more, intensity X or more, or a sea wave | before 1900 outside the Mediterranean, the Middle East, China and Japan |
| NOAA NCEI tsunami events (3,141; probable and definite used) and runups of 2 m or more since 1500 | every recorded wave and where it ran up | before the late 1800s |
| NOAA NCEI significant eruptions (903) | deaths, about $1 million of damage, VEI 6 or more, a wave or an earthquake | before 1800 |
| Smithsonian GVP: 1,214 Holocene volcanoes and their eruptions | every eruption with its VEI and dates | small eruptions before 1900 |
| USGS ComCat, magnitude 6 and more since 1900 | every earthquake | magnitude 6 to 7 before about 1960 |
| Dartmouth Flood Observatory archive (5,131 floods, 1985 to 2021) | large floods with area, length, deaths and recurrence class (1, 1.5 from 2000, 2 = over 100 years) | modern only |
| Bird's PB2002 plate boundaries and orogens | boundary kind per step, broad deforming belts | |
| Bosker, Buringh and van Zanden's city table, 800 to 1800 | cities and their people by century | Europe, the Middle East and North Africa |

**The world.** Read from the planet archive as single arrays: land, elevation, coast
distance, discharge, receivers and the 2,059 volcanoes. The plates are not stored; they
were worked out again by `plate_tectonics` on a 400,000-node mesh (34 km) with the
build's `planet.forcing` seed. A boundary node is a transform where the plates slide
within 20° of its strike, else converging or diverging.

**The schedule** (`disasters.py`) is drawn per century and kind from a seed and the
world only, as the troubles are. Its effects were applied to the reference history's
people and towns of the same century (`check.py`) to see what the record would hold.

## 1. How often on Earth

Events per century that badly damaged or destroyed a town (NOAA), and large eruptions
(GVP):

| Century | Earthquakes, class 1 / 2 / 3 | Eruptions, 1 / 2 / 3 | Sea waves, 1 / 2 / 3 | Sea waves of 5 m | VEI 4+ / 5+ / 6+ |
|---|---|---|---|---:|---|
| 1500s | 48 / 16 / 3 | 8 / 3 / 0 | 5 / 3 / 0 | 4 | 22 / 4 / 1 |
| 1600s | 66 / 35 / 15 | 7 / 6 / 0 | 11 / 8 / 0 | 14 | 32 / 12 / 2 |
| 1700s | 104 / 47 / 17 | 11 / 11 / 1 | 17 / 8 / 3 | 20 | 34 / 4 / 0 |
| 1800s | 216 / 89 / 15 | 42 / 7 / 2 | 22 / 7 / 3 | 48 | 44 / 9 / 2 |
| 1900s | 368 / 233 / 25 | 38 / 15 / 2 | 32 / 22 / 0 | 123 | 64 / 11 / 3 |

- **The record fills in, the world does not change.** Damaging earthquakes double from
  the 1700s to the 1800s; the two regions with long written records hold most of the
  early ones:

  | Century | Mediterranean and Middle East | East Asia | Elsewhere |
  |---|---:|---:|---:|
  | 1500s | 26 | 22 | 16 |
  | 1700s | 71 | 45 | 48 |
  | 1800s | 128 | 70 | 121 |
  | 1900s | 202 | 153 | 271 |

  In the 1900s the rest of the world had 0.76 for every one of the two regions; in the
  1800s 0.61. Raising the 1800s to the later ratio gives 348 a century (235, 97 and 16
  by class), the figure used. Another 100 records of the 1800s carry only a damage
  descriptor and are not counted.
- **The 1800s are the right century to copy.** Earth then held 1.0 to 1.6 billion
  people at 7 to 11 a km²; the reference history holds 0.6 to 1.0 billion at 6 to 10 a
  km² in its last thousand years. The 1900s count doubles with the people and is not
  used.
- **Most strong earthquakes hit nobody's town.** Shallow earthquakes within 50 km of
  land: 3,618 a century of magnitude 6 to 6.9, 496 of 7 to 7.9, 30 of 8 and more. The
  348 damaging ones of the 1800s are 8 % of them. So the schedule draws the damaging
  ones at their own rate, not every strong shock.
- **Eruptions were recorded completely from 1800:** 51 and 55 deadly ones in the last
  two centuries. Of the 106, 98 came from subduction volcanoes.
- **Floods.** The archive's floods beyond the hundred-year level number 2,364 a
  century over all land (2000 to 2021); deaths over 100 in 1,046 floods a century, over
  1,000 in 100, over 10,000 in 16 (1985 to 2021, with 5 to 8 billion people). 287 of
  the 387 floods with over a hundred dead were in South and East Asia.

## 2. Where on Earth, and where on the world

**Earthquakes follow plate edges and their broad belts.** Of 1,592 located damaging
earthquakes since 1500, 60 % lie in Bird's deforming belts, which cover 15 % of the land.
Half lie within 159 km of a boundary, a quarter beyond 337 km. Their shares by band,
over Earth's land in the band and times the 348 a century of section 1, give the rate
the schedule uses, per million km² of land and century:

| Distance to the boundary | Converging | Transform | Diverging |
|---|---:|---:|---:|
| 0 to 100 km | 19.5 | 10.0 | 8.2 |
| 100 to 250 km | 10.7 | 5.0 | 4.0 |
| 250 to 500 km | 4.4 | 3.2 | 2.6 |
| 500 to 1,000 km | 2.1 | 0.22 | 0.88 |
| over 1,000 km | 0.31 | 0.10 | 0.04 |

Land in those bands, million km²:

| Band | Earth: conv. / transf. / div. | World: conv. / transf. / div. |
|---|---|---|
| 0 to 100 km | 3.45 / 2.89 / 3.27 | 5.73 / 2.11 / 3.03 |
| 100 to 250 km | 6.09 / 3.75 / 4.72 | 6.91 / 2.52 / 3.32 |
| 250 to 500 km | 9.09 / 5.12 / 6.84 | 10.44 / 4.11 / 5.11 |
| 500 to 1,000 km | 13.18 / 7.78 / 10.40 | 16.10 / 6.90 / 9.66 |
| over 1,000 km | 20.21 / 19.62 / 30.23 | 16.39 / 5.49 / 8.09 |

- **The world's land is nearer its plate edges.** 22 % of it lies within 250 km of a
  boundary (Earth 16.5 %) and 28 % beyond 1,000 km (Earth 48 %): eighteen plates on a
  smaller planet, and no great shield far from every edge.
- **The recomputed plates are the build's.** Uplift within 100 km of a converging edge
  is 492 m per million years on average, against 156 to 168 beyond 500 km.
- **Boundaries:** 75,500 km converging, 42,900 km transform, 72,000 km diverging.

**Eruptions come from the volcanoes the build placed.** Earth has 1,214 Holocene
volcanoes (1,099 on land; 838 at subduction zones, 221 at rifts, 149 inside plates).
The world has 548 active ones, all on land or islands: 429 in arcs, 111 in rifts, 8 on
hotspots. That is 4.0 on land per million km² against Earth's 7.5. Deadly eruptions per
volcano and century (1800 to 1999): 0.058 at subduction volcanoes, 0.0068 at rifts,
0.017 inside plates. 8.7 % of the reference history's people live within 100 km of an
active volcano, as 8.8 % of Earth's did around 1990.

**Sea waves come from sea boundaries near land.** Of 324 damaging or 5 m waves since
1500, 67 % rose nearest a converging boundary, 15 % a transform, 17 % a diverging one;
62 % within 300 km of a subduction zone; half within 104 km of a boundary. Earth has
53,987 km of oceanic converging boundary within 300 km of land, 12,323 km of oceanic
transforms and 9,839 km of ridges. The world has 11,535, 4,759 and 6,306 km: its coasts
face few trenches.

**Floods follow large rivers, mildly.** Within 100 km of the rivers of Natural Earth's
ranks 1 to 4 (17.3 % of the land) lay 20 % of the floods beyond the hundred-year level,
28 % of those that killed over a hundred and 41 % of those that killed over a
thousand. On the world, land within 100 km of rivers of 1,076 m³/s and more is the same
17.3 % (18.4 million km²); 5,575 of their cells lie on plains (1 m a km or less).

## 3. How long

| Kind | Length | Source |
|---|---|---|
| Earthquake | a day; aftershocks not counted | |
| Sea wave | a day; the wave arrives within hours | |
| Eruption, VEI 2 | 62 days at the median (quartiles 12 and 224) | GVP, 1,103 eruptions since 1900 |
| Eruption, VEI 3 | 118 days (25, 508) | 337 eruptions |
| Eruption, VEI 4 | 83 days (15, 490) | 65 eruptions |
| Eruption, VEI 5 and more | 168 days (81, 497) | 9 eruptions |
| Flood beyond the hundred-year level | 9 days (4, 18; a tenth over 38) | DFO, 802 floods |

An eruption's deaths come at its climax, mostly in its first days, so the climax is the
start date and the length is the eruption's. A flood's harvest is lost for the season;
a great flood (class 2 or 3) also spoils the next one. A great eruption cools the summers
of its hemisphere for two years: after Tambora (1815) the few thermometers of the north
read 0.7 to 0.8 °C cooler in 1816.

## 4. What each does

**Real towns rebuild.** Bosker's cities with a damaging or worse disaster within 30 km
in the century, against the cities untouched in the same century:

| | Cases | Change over the century, against the century's median (quartiles) | After two centuries (median) | Lost a third |
|---|---:|---|---:|---:|
| Untouched | 1,660 | 0.81, 1.00, 1.31 | 1.00 | 10.3 % |
| Damaging | 48 | 0.79, 1.00, 1.20 | 0.98 | 10.4 % |
| Destructive or worse | 24 | 0.86, 1.10, 1.21 | 1.22 | 8.3 % |

So a disaster's blow to a town is regained within a lifetime, like the prototype's
calamity (a share lost at once, regrown over the town's lag), and leaves no lasting scar
as plunder does. The sample is small: an effect of 10 to 20 % would hide in it.

**Earthquakes kill fewer than they wreck.** Before 1900, 109 earthquakes give both
deaths and houses destroyed: 0.11 dead per house at the median (quartiles 0.045 and
0.38; 0.25 over all). With five people to a house that is one to eight deaths for every
hundred people whose house fell.

**Eruptions kill by flows, mudflows, ash, waves and hunger.** Of deadly eruptions since
1500, NOAA names pyroclastic flows in 47, mudflows in 42 (and secondary mudflows in 15),
falling ash in 35, sea waves in 20 and famine or disease afterwards in 16. Their VEI is
small at the median: two in three of the damaging class were VEI 3 or less.

**Defaults.** Each zone gives the share of people killed, the share of houses destroyed
(written into the event for the notes), the blow to a town (a share of its size lost at
once and regained like a calamity) and the harvest factor of the first year:

| Kind | Zone | Killed | Houses | Blow | Harvest |
|---|---|---:|---:|---:|---:|
| Earthquake | intensity VII | 0.001 | 0.05 | 0 | 1 |
| | VIII | 0.005 | 0.25 | 0.05 | 1 |
| | IX | 0.03 | 0.6 | 0.15 | 1 |
| | X and more | 0.10 | 0.9 | 0.3 | 1 |
| Eruption | core (pyroclastic flows) | 0.25 | 0.9 | 0.9, buried | 0 |
| | mudflow way | 0.2 | 0.5 | 0.3 | 0.3 |
| | ash of 10 cm or more | 0.005 | 0.1 | 0.05 | 0.3, then 0.7 |
| Sea wave | runup of 5 m | 0.10 | 0.5 | 0.3 | 0.6 |
| | runup of 2 m | 0.01 | 0.1 | 0.05 | 0.9 |
| Flood | class 1 | 0.001 | 0.05 | 0.02 | 0.5 |
| | class 2 | 0.0025 | 0.15 | 0.05 | 0.4, then 0.85 |
| | class 3 | 0.005 | 0.3 | 0.1 | 0.3, then 0.85 |

The earthquake rows give 0.1 to 0.56 deaths per destroyed house, in the upper half of
Earth's (median 0.11, over all 0.25). The other shares are set by hand against cases
(Pompeii, Saint-Pierre, Armero, Lisbon, Callao) and are not fitted. A town in an eruption's core is buried: a `site` of kind
`buried town` and the town's state `ruin`. VEI 6 and 7 leave a `crater` site and cool
their hemisphere by 0.4 and 0.75 °C for two years, applied through the cold spell's
capacity rule as a harvest factor.

**Footprints.**

- **Earthquake:** intensity by Bakun (2006),
  `I = 1.64 + 1.41 M − 0.00526 h − 2.63 log10 h`, with `h` the distance in km to a
  straight rupture of `10^(−2.44 + 0.59 M)` km (Wells and Coppersmith) through the
  epicentre at a drawn strike, and a depth of 10 km. A magnitude 7.5 has a 97 km
  rupture and intensity IX within 12 km of it; a 6.5 reaches VIII within 5 km.
- **Eruption:** circles around the vent by VEI (core 3, 5, 10, 20, 40, 60 km for VEI 2
  to 7; ash 5, 10, 30, 80, 200, 500 km) and a mudflow down the receivers (10, 20, 40,
  60, 100, 120 km).
- **Sea wave:** coast cells within the 2 m reach whose straight way to the source runs
  over sea beyond its first 15 km. The 5 m reach is drawn between NOAA's quartiles by
  class (the farthest 5 m runup of an event: 22, 86, 227 km, a tenth over 615 km); the
  2 m reach is 1.15 times it. Both are counted from the coast nearest the source: a wave
  crosses open sea with little loss, and every catalogued wave reached a coast.
- **Flood:** the river's own cells within the flooded area, where discharge is at
  least a tenth of the river's at the centre and the ground falls under 2 m a km.

## 5. The schedule on the reference world

Rates per century, drawn per century and kind; places on habitable land only (the
history's people of year 3000 stand for the land's capacity):

| Kind | Rate | Place | Size |
|---|---|---|---|
| Earthquake | the table of section 2 × the world's land in each band | a cell of the band, a strike | class 235 : 97 : 16; magnitude normal by class (6.5 ± 0.95, 6.6 ± 0.9, 7.45 ± 0.6) |
| Eruption | per volcano 0.058 (arc), 0.0068 (rift), 0.017 (hotspot); VEI 6 and 7 at 0.0019 per arc volcano, one in eight VEI 7 | the volcano | class 76 : 21 : 4 %, VEI by class from NOAA |
| Sea wave | per 1,000 km of sea boundary within 300 km of land: 0.40 converging, 0.40 transform, 0.56 diverging | a boundary cell | class 69 : 22 : 9 %; magnitude 7.6, 7.9, 8.5 by class |
| Flood | 18.8 per million km² of land within 100 km of large rivers | a plain cell of a large river | area log-normal (quartiles 17,600, 57,000, 170,000 km²); class by area at the quartiles |

The schedule holds 22,677 disasters in 3,000 years (11,390 earthquakes, 10,234 floods,
772 eruptions, 281 sea waves), 11 MB as JSON. Counts per century, Earth against the
world:

| Kind and class | Earth (1800s; floods 2000s) | Earth × land 0.722 | Rate on the world | Scheduled, mean (lowest, highest century) | In the history by what they did, 2000 to 2999 |
|---|---:|---:|---:|---|---:|
| Earthquake, 1 | 235 | 170 | 256 | 258 (224, 278) | 71 |
| Earthquake, 2 | 97 | 70 | 106 | 105 (88, 123) | 107 |
| Earthquake, 3 | 16 | 12 | 18 | 17 (9, 28) | 15 |
| Earthquakes | 348 | 251 | 380 | 380 (343, 405) | 194 |
| Eruptions | 53 | 38 | 27 | 26 (19, 36) | 8 |
| Sea waves | 32 | 23 | 10 | 9 (3, 15) | 6.6 |
| Floods beyond 100 years near large rivers | 477 | 345 | 345 | 341 (302, 375) | 117 kill over 100 |

- **The schedule keeps its rates.** Earthquakes and floods lie within 1 % of the rate
  they were drawn from, eruptions within 4 % and the few sea waves within 7 %; a second
  seed gives 383 earthquakes, 349 floods, 28 eruptions and 10 sea waves a century.
- **Destructive earthquakes come out as Earth's.** The schedule draws classes by what
  Earth recorded, but the history decides what an event does: in the last thousand years
  107 earthquakes a century reach class 2 and 15 class 3, Earth's rate gives 106 and 18.
- **The smallest class falls short.** 258 a century are drawn in it, but only 71 a
  century end in it by what they did; most small ones reach too few people. A magnitude 6 to 6.5 reaches intensity VIII in one 12 km cell, and the people
  of a cell are spread over it, not gathered in a town under the epicentre. A depth of
  5 km instead of 10 gives 80; placing on all land instead of habitable land gives 60.
- **Eruptions reach few people:** 8 a century of 26. The core of a VEI 4 is one cell,
  the vent's: it holds 84 people at the median and two in five are empty, and the cells
  within 30 km hold 300 against the land's 1,366. Earth's dead lived on the flanks.
- **Sea waves need their reach counted from the coast.** The world's wave sources lie
  125 km off the coast at the median, so counted from the source only 37 % of the waves
  reached any coast and 2.5 a century reached the catalogue. Counted from the coast
  nearest the source, 6.6 a century do, most by the houses of class 2 (5.4); coasts
  facing a source within 200 km hold more people than others (2,156 a cell against
  1,826).
- **Floods reach many.** 117 a century kill over a hundred in the last millennium
  (Earth's large-river floods: 292 a century with five to eight billion people); 37 kill
  over a thousand.
- **The cost is small beside pestilence.** In 3,000 years earthquakes kill 13.9 million,
  floods 2.3 million, sea waves 0.68 million and eruptions 0.45 million; pestilence
  killed 564 million in the troubles report's run of the same world. Floods spoil the
  equal of 69 million km²-years of harvest, about 23,000 km² a year.
- **Towns feel it rarely.** A blow of 15 % or more reaches 1.6 % of town-centuries, 5 % or
  more 6.8 %, mostly from earthquakes; the calamity strikes 10 %. Eight towns of 1,000 or
  more are buried by eruptions (19 in the second seed). 28 eruptions of VEI 6 and 7 cool
  a hemisphere.

## What this settles

Recommendations, for the owner to accept or change:

1. **Count disasters by what they did.** The schedule draws events that would enter
   Earth's catalogues (101 dead or houses, a thousand, ten thousand), at Earth's rates of
   the 1800s raised for the regions written down late, not every strong shock.
2. **Place them by the world, at Earth's rate for that setting.** Earthquakes by
   distance to the nearest plate boundary and its kind, eruptions per active volcano by
   setting, sea waves per km of sea boundary near land, floods per area near large
   rivers. The world then has more earthquakes and fewer eruptions and waves than Earth
   by land, and that is the world's character, not a fault.
3. **Recompute the plates in the history build** from the planet build's forcing seed
   on a coarse mesh, until the planet build stores a plate field.
4. **Lengths as standard dates:** one day for an earthquake and a sea wave, the GVP
   length for an eruption, days for a flood, and a harvest effect of one or two years.
5. **Effects through the levers,** with the defaults of section 4: people killed by
   zone, harvest by zone and year, a town's blow regained like a calamity (not a lasting
   scar), a buried town and a crater as sites.
6. **Keep the calamity as it is.** Disasters add a blow of 15 % to 1.6 % of
   town-centuries beside its 10 %; the towns' Earth fit should be checked again when
   both run.

## Problems found

- **The planet archive has no plates.** Plate index, boundary distance and kind exist
  only inside the build; this round recomputed them from the seed with the current
  `plate_tectonics`, which still divides the sphere as the v32 build did.
- **Small earthquakes and eruptions miss towns.** At 12 km cells the people of a town
  are spread over its cell, so effects smaller than a cell fall on few people, and a
  vent's cell is nearly empty. Applying a footprint to a town's own position would
  raise the first class; the town list stands at mesh nodes.
- **Earth's counts rest on the 1800s.** They are complete for destructive earthquakes in
  the long-recorded regions only; the rest is a ratio from the 1900s.
- **Effects are partly set by hand.** Deaths per destroyed house are fitted for
  earthquakes; eruption, sea-wave and flood shares follow cases.
- **`town_damage` has two meanings.** The data model gives it plunder's shape (half at
  once, the rest later, kept); disasters need a blow regained like a calamity. The lever
  needs a `lasting` share (0 for disasters).
- **Not tied together:** a sea wave's own earthquake does not shake the coast, an
  island eruption raises no wave, and aftershocks are not drawn.
- **Sea waves wreck too many houses:** in the history most reach class 2 by houses,
  against Earth's 22 % of class 2.
- **Bakun's relation is Californian** and the depth is fixed at 10 km.

## Limits

- One world, two seeds; the history's effects were measured on the reference history's
  people, not fed back into it.
- Habitable land is the history's people of year 3000, a stand-in for the land's
  capacity.
- Flood archives are modern; flood deaths in a pre-industrial world have no Earth count.
- Earth's catalogues mix regions and eras; NOAA's classes for old events are often a
  descriptor, not a number.
- The cooling of great eruptions was set, not run through the capacity rule.
- NOAA's codes for what killed in an eruption were read from known eruptions (Pelée,
  Nevado del Ruiz, Krakatau, Tambora), not from its documentation.
- No product code, schema or test changed.

## Sources

- NOAA National Centers for Environmental Information.
  [Global Significant Earthquake Database](https://doi.org/10.7289/V5TD9V7K),
  [Global Historical Tsunami Database](https://doi.org/10.7289/V5PN93H7) and
  [Global Significant Volcanic Eruptions Database](https://doi.org/10.7289/V5JW8BSH).
  Read through the [hazard service](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/earthquakes)
  on 2026-11-18; inclusion rules as stated on the
  [earthquake data page](https://www.ncei.noaa.gov/products/natural-hazards/tsunamis-earthquakes-volcanoes/earthquakes).
- Global Volcanism Program.
  [Volcanoes of the World](https://volcano.si.edu/gvp_votw.cfm), Smithsonian Institution:
  Holocene volcanoes and eruptions read through its
  [web feature service](https://webservices.volcano.si.edu/geoserver/GVP-VOTW/ows).
- U.S. Geological Survey.
  [ComCat event service](https://earthquake.usgs.gov/fdsnws/event/1/): magnitude 6 and
  more, 1900 to 2024.
- Brakenridge, G. R.
  [Global Active Archive of Large Flood Events](https://floodobservatory.colorado.edu/),
  Dartmouth Flood Observatory, University of Colorado; read through its
  [feature service](https://services1.arcgis.com/AXaYBvnJsB5Q7sDF/ArcGIS/rest/services/Global_Archive_of_large_flood_events/FeatureServer)
  (5,131 floods, 1985 to 2021). Severity: 1.5 is a recurrence of 20 to 100 years, 2 over
  100 years.
- Bird, P. (2003).
  [An updated digital model of plate boundaries](https://doi.org/10.1029/2001GC000252).
  *Geochemistry, Geophysics, Geosystems* 4. Steps and orogens from the
  [GeoJSON copy](https://github.com/fraxen/tectonicplates) (ODC-By).
- [Natural Earth](https://www.naturalearthdata.com/), 1:50 million land and rivers;
  public domain.
- Bosker, M., Buringh, E. and van Zanden, J. L. (2013).
  [Data of From Baghdad to London](https://doi.org/10.7910/DVN/24747). Harvard
  Dataverse, CC0.
- Bakun, W. H. (2006).
  [Estimating locations and magnitudes of earthquakes in southern California from
  modified Mercalli intensities](https://doi.org/10.1785/0120050205). *BSSA* 96.
- Wells, D. L. and Coppersmith, K. J. (1994).
  [New empirical relationships among magnitude, rupture length, rupture width, rupture
  area, and surface displacement](https://doi.org/10.1785/BSSA0840040974). *BSSA* 84.
- Newhall, C. G. and Self, S. (1982).
  [The volcanic explosivity index (VEI)](https://doi.org/10.1029/JC087iC02p01231).
  *Journal of Geophysical Research* 87.
- Small, C. and Naumann, T. (2001).
  [The global distribution of human population and recent volcanism](https://doi.org/10.3763/ehaz.2001.0309).
  *Environmental Hazards* 3. Read as abstract: 8.8 % of people within 100 km of a
  historically active volcano.
- St. George, S. and Anchukaitis, K. J. (2015).
  [On the AD 1815 Tambora eruption and the matter of misplaced tree rings](https://pastglobalchanges.org/publications/pages-magazines/pages-magazine/7170).
  *Past Global Changes Magazine* 23(2), 60–61: the north 0.7 to 0.8 °C cooler in 1816 by
  the few stations of the time, after Stothers (1984).
- Oppenheimer, C. (2003).
  [Climatic, environmental and human consequences of the largest known historic
  eruption: Tambora volcano (Indonesia) 1815](https://doi.org/10.1191/0309133303pp379ra).
  *Progress in Physical Geography* 27. Read in summaries.

## Files

Scripts and results are kept locally in
`artifacts/research-notes/living-world-disasters/`, not tracked:
`earth_catalogues.py`, `earth_more.py` and `earth_towns_hit.py` (the Earth measures, run
with `python -I` on the deleted downloads; results `out/earth.json`,
`out/earth_more.json`, `out/earth_towns_hit.json`), `world_hazards.py` (plates
recomputed, places on the world; `out/world.npz`, `out/world.json`), `disasters.py`
(the schedule and the footprints), `check.py` (counts and effects on the reference
history; `out/check-*.json`, schedules `out/schedule-*.json`), `near_volcanoes.py`,
`vent_and_coast.py` and `wave_reach.py` (people near volcanoes and coasts, where waves
reach), and `report_tables.py` (the figures of this report, `out/report_tables.txt`).
