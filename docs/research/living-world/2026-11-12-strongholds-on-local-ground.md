# Strongholds on local ground: a stronghold goes to the water and takes the height over it — 2026-11-12

Follows [sited strongholds](2026-11-12-sited-strongholds.md), which gave every
stronghold a place on the planet mesh, a cell some 12 km across, and
[sites for defence](2026-11-11-sites-for-defence.md), which first placed a
stronghold inside such a cell. The owner chose the place on local ground for
this round.
Catalog entry: D35 in the [decision catalog](../../decisions/living-world.md).

Nothing here is adopted. The recommendations are for the owner to accept or change.

## Question

1. Where do real castles stand on ground like the generated strongholds'?
2. What ground do the strongholds of the history stand on?
3. Which rule puts a stronghold where a real castle would stand?
4. Does the place hold when the way of the raiders changes, in the other world
   and on another map?

## Answer in short

- **No new Earth data was needed.** The castles measured for sites for
  defence were sorted by the relief around them.
- **On gentle ground a real castle does not climb.** Where the relief within
  1 km is under 50 m it stands 0.4 m below the ground around it at the median,
  and a third stand by the water. Only on rugged ground do castles take spurs
  (34 to 56 %).
- **The strongholds of the history stand on gentle ground**: 32 of 47 sampled
  have under 50 m of relief within 1 km, and 10 have 100 m or more. The earlier
  rule, which always took the highest ground within 1.5 km, made them climb
  where real castles do not (68 % gained 5 m or more; Earth 19 % on like
  ground).
- **A place set against the raiders' way does not hold.** The way turns by
  19° from one century to another, and only 21 % of such places stay within
  150 m.
- **The ground alone gives the place.** A stronghold goes to the nearest
  stream or shore within 1 km (2 km in rugged ground) and takes the highest
  ground within 300 m of it; where there is nothing to climb it stands at the
  water, and without water in reach it stays where it is. On like ground this
  matches Earth's castles in distance to a stream, height above it, height
  gained and kind.
- **The place does not depend on the history**: it is the same in every
  century and in the other world. Worked out again on another map it moves
  over 150 m in 2 of 13 cases, so it is worked out once and kept; the kept
  place reads the same on other maps.
- **Local ground is not too smooth.** Rugged cells offer as much height as
  Earth's (69 m against 66 m). The doubt of sites for defence came from a
  gentle sample.
- **A stronghold at a landing stands a cell inland**: at 9 of 12 no sea lies
  within 9 km.

## Method

**Earth.** The 378 defensive castles and 509 towns of three hilly regions of
Europe measured for sites for defence (OpenStreetMap on the Copernicus GLO-90
surface, streams from 20 km² of catchment), sorted into four classes of relief
within 1 km. "Earth on like ground" weights the castles so that the classes
weigh as they do among the generated sites.

**Generated.** The history of the last report was run again to keep, for every
stronghold, the way of march through its cell; everything else came out
identical. From the strongholds that stand on a way in the year 3000 of the
first world, 47 were drawn at random: 18 behind a divide, 12 at a landing, 16
in an open border town and the only one behind a river. For each a local
window was composed, 9 km in radius at 90 m a pixel,
as the Earth data. Thirteen have a twin window shifted 3 km east and a twin at
45 m a pixel.

Streams are the world's own: those that gather the water of 20 km² at the mean
runoff, with the ones that run dry part of the year. The cell is the ground
within 5 km of the stronghold's place on the mesh. Measures are those of sites
for defence; "height gained" is the height over the mean ground within 500 m.

**Rules tested** (19 variants on the same windows):

| Rule | The stronghold stands |
|---|---|
| Earlier | On the highest buildable ground within 1.5 km of the place where the straight way crosses a stream. |
| Against the way | On the highest ground within 200 to 800 m of that crossing, on the inner bank. |
| By the ground alone | On the highest ground within 200 to 500 m of the water nearest its place, if that water lies within 1, 1.5, 2, 3 or 5 km. |

Under every rule ground steeper than 15° is not built on, and a stronghold with
less than 5 m to gain stands at the water, or on its place where there is none.

## 1. Real castles on ground like the generated

Defensive castles of the three regions; lower quartile, median, upper quartile.

| Relief within 1 km | Castles | Within 500 m of a stream (random ground) | Distance to a stream, km | Height above it, m | Height gained, m | On a spur, a high point, by the water, other |
|---|---:|---:|---:|---:|---:|---:|
| Under 50 m | 49 | 37 % (25 %) | 0.2, 0.8, 1.4 | 2, 8, 14 | −2.3, −0.4, +1.0 | 0, 6, 31, 63 % |
| 50 to 100 m | 70 | 47 % (16 %) | 0.1, 0.8, 2.2 | 5, 18, 43 | −6.4, −1.5, +4.5 | 10, 14, 24, 51 % |
| 100 to 200 m | 169 | 57 % (17 %) | 0.2, 0.4, 1.8 | 20, 62, 106 | −14.6, +4.8, +30.6 | 34, 21, 9, 35 % |
| Over 200 m | 90 | 70 % (15 %) | 0.2, 0.3, 0.6 | 40, 79, 138 | −11.7, +11.9, +41.2 | 56, 19, 10, 16 % |

- **Height is taken only where the ground is rugged.** Under 100 m of relief
  the median castle stands a little below the ground around it.
- **The more rugged the ground, the more a castle keeps to the stream**: from
  37 to 70 % within 500 m, while ground at random is no nearer.
- **A castle does not take the best height around.** At the median it takes
  2 % of the best height within 5 km; 16 % take half of it or more. Of all
  castles 42 % gain 5 m or more (ground at random 31 %), 29 % gain 20 m or
  more (8 %), and 32 % stand 5 m or more below the ground around them (31 %).
- **At a stream a castle stands a little above the ground as near.** Within
  500 m of a stream castles stand 25 m above it at the median, ground as near
  15 m and towns 7 m.

## 2. The ground strongholds stand on

Ground of the 47 cells; lower quartile, median, upper quartile.

| Stands behind | Cells | Relief within 1 km, m | Slope, degrees | The way crosses a stream | One that runs all year |
|---|---:|---:|---:|---:|---:|
| A divide | 18 | 39, 59, 172 | 1.2, 2.4, 6.3 | 56 % | 33 % |
| A landing | 12 | 21, 29, 40 | 0.7, 1.0, 1.5 | 92 % | 50 % |
| An open border town | 16 | 16, 27, 56 | 0.5, 0.9, 2.1 | 62 % | 12 % |
| All, with the one behind a river | 47 | 22, 38, 67 | 0.7, 1.3, 2.7 | 68 % | 32 % |
| Earth, the three hilly regions | | 78, 117, 167 | 2.4, 4.6, 8.1 | | |
| Earth, the Dutch–German lowland | | 10, 16, 22 | 0.3, 0.6, 1.3 | | |

- **Strongholds stand on gentle ground**, between Earth's lowland and its hill
  country. Even behind a divide 10 of 18 cells have under 60 m of relief
  within 1 km, and 6 have over 100 m: on the mesh a divide is a climb of the
  way over 12 km, not a wall at the place.
- **Streams are as dense as on Earth**: ground lies 1.4 km from a stream at
  the median (Earth 1.65 km).
- **A way crosses a stream in two cells of three**, so "a height above the
  crossing" can be asked for. Section 4 shows why it is not used.
- **At a landing the shore is not in the cell.** The way meets the sea inside
  the cell at 1 of 12 landings, and at 9 no sea lies within 9 km. The
  stronghold stands on the first place of land on the mesh, and the place of
  sea before it lies about 13 km away.

The best height to gain within 5 km, by the relief of the cell:

| Relief within 1 km | Cells | Best height over the ground around, m |
|---|---:|---:|
| Under 25 m | 14 | 4, 5, 7 |
| 25 to 50 m | 16 | 7, 10, 12 |
| 50 to 100 m | 8 | 12, 17, 23 |
| Over 100 m | 9 | 33, 69, 83 |
| Earth, ground of 100 to 200 m | | 55, 66, 78 |
| Earth, the lowland | | 15, 17, 19 |

Rugged cells offer what Earth's do. Gentle cells offer 5 to 10 m where the
lowland shows 17 m, on a surface that includes trees and buildings.

## 3. Three rules against Earth

All 47 strongholds; Earth's castles weighted to the relief of the sites.

| Measure | Earth on like ground | Earlier rule | Against the way, 300 m | By the ground alone (chosen) |
|---|---:|---:|---:|---:|
| Distance to a stream, km | 0.18, 0.69, 1.42 | 0.42, 0.73, 1.50 | 0.18, 0.25, 1.33 | 0.23, 0.28, 2.11 |
| Height above it, m | 2, 12, 33 | 9, 24, 65 | 2, 9, 26 | 6, 13, 35 |
| Height gained, m | −2.7, −0.3, +1.6 | +0.4, +6.6, +13.4 | −1.2, +0.4, +2.9 | −0.1, +0.7, +2.5 |
| Slope, degrees | 0.8, 1.6, 5.2 | 0.7, 1.0, 2.3 | 0.8, 1.5, 3.1 | 0.7, 1.5, 2.5 |
| Within 500 m of a stream | 43 % | 38 % | 68 % | 51 % |
| Gains 5 m or more | 19 % | 68 % | 15 % | 19 % |
| Stands 5 m or more below the ground around | 21 % | 0 % | 4 % | 2 % |
| On a spur, a high point, by the water, other | 10, 10, 25, 55 % | 15, 55, 17, 13 % | 11, 11, 43, 36 % | 13, 15, 26, 47 % |

- **The earlier rule over-climbs**: a high point in 55 % of cases where Earth
  has 10 %.
- **Against the way, too many stand at the water** (68 % within 500 m of a
  stream; Earth 43 %), because a way crosses a stream in most cells.
- **By the ground alone the mix is Earth's.** The chosen rule seeks water
  within 1 km, or within 2 km where the relief within 1 km of the place is
  100 m or more, and climbs within 300 m of it.

The chosen rule by relief, against Earth's castles of the same relief:

| Measure | Sites under 50 m (32) | Earth under 50 m | Sites over 100 m (10) | Earth 100 to 200 m | Earth over 200 m |
|---|---:|---:|---:|---:|---:|
| Distance to a stream, km | 0.24, 0.72, 2.23 | 0.2, 0.8, 1.4 | 0.20, 0.25, 1.69 | 0.2, 0.4, 1.8 | 0.2, 0.3, 0.6 |
| Height above it, m | 4, 10, 15 | 2, 8, 14 | 29, 50, 91 | 20, 62, 106 | 40, 79, 138 |
| Height gained, m | −0.6, +0.4, +1.1 | −2.3, −0.4, +1.0 | +4, +12, +16 | −15, +5, +31 | −12, +12, +41 |
| Slope, degrees | 0.5, 0.9, 1.8 | 0.7, 1.0, 1.7 | 5.3, 6.5, 10.0 | 4.3, 6.9, 11.3 | 6.6, 11.1, 17.8 |
| Within 500 m of a stream | 50 % | 37 % | 70 % | 57 % | 70 % |
| On a spur, a high point, by the water, other | 0, 12, 34, 53 % | 0, 6, 31, 63 % | 60, 20, 0, 20 % | 34, 21, 9, 35 % | 56, 19, 10, 16 % |

Five sites have 50 to 100 m of relief, too few for a row.

Under the chosen rule the 47 strongholds stand:

| | Strongholds |
|---|---:|
| On the height over a stream | 19 |
| On a height where they are, with no water in reach | 5 |
| At the water (four at a stream, one at a lake) | 5 |
| On their place: no water in reach and nothing to climb | 18 |

What the variants showed:

- **One search distance of 1 km** fits gentle ground and fails the rugged:
  there the strongholds lie 1.1 km from a stream at the median and 40 % within
  500 m (Earth 0.3 to 0.4 km and 57 to 70 %).
- **A search over 2 km or the whole cell** sends 74 to 89 % to a stream.
- **A reach of 500 m** climbs too often: 28 to 32 % gain 5 m or more.

## 4. Does the place hold?

The same stronghold with the way of another century (52 ways at 17
strongholds, turned by 19° at the median) and of the other world (33 ways at
22 strongholds, turned by 2°); and the same rule on the twin windows of 13
strongholds.

| Rule | Within 150 m under another century's way | Under the other world's way | Moved over 150 m in a window shifted 3 km | At half the pixel size |
|---|---:|---:|---:|---:|
| Earlier | 52 % | 82 % | 3 of 13 (most 2.0 km) | 3 of 13 (most 0.9 km) |
| Against the way, 300 m | 21 % | 24 % | 6 of 13 (most 0.4 km) | 4 of 13 (most 0.6 km) |
| By the ground alone (chosen) | all | all | 2 of 13 (most 0.6 km) | 5 of 13 (most 1.3 km) |

- **A place set against the way moves with the way.** A turn of a few degrees
  shifts the crossing by a pixel or two and the highest ground near it changes;
  under another century's way two places in five move over 500 m.
- **The ground rule has no way in it**, so the place is one for the whole
  history and for both worlds.
- **Another map may still choose another spot**, where two heights or two
  streams are nearly alike. The place is therefore worked out once, in a
  window fixed to the stronghold's place and of a fixed pixel size, and kept.
- **A kept place reads the same on other maps.** Read at the same spot in the
  shifted window, its height gained differs by 0.1 m at the median (2.0 m at
  most) and all 13 keep their kind; at half the pixel size by 0.3 m (3.1 m)
  and 12 of 13.

## 5. The town below its stronghold

Over the last 1,000 years of the first world:

| Stands behind | A town at the place | At the next place of the mesh | None |
|---|---:|---:|---:|
| An open border town | 98 % | | 1 % |
| A landing | 77 % | 18 % | 5 % |
| A divide | 28 % | 41 % | 31 % |

In the sample 28 strongholds have a town at their place. Put on gentle dry
ground at the same water, or on the place where there is none, the town lies
190 m from its stronghold and 4 m below it at the median (up to 270 m and 10 m
at the upper quartile). Against Earth's towns on like ground it stands too
close to the water: 0.09 km from a stream and 5 m above it, where real towns
keep 0.4 km and 9 m.

## 6. Cost

A new cell takes about 100 seconds of local terrain (one cell timed alone),
and 160 with two composed side by side.

| Strongholds | Places | Time |
|---|---:|---:|
| Standing in the year 3000 | 1,155 | 31 hours |
| Every place a stronghold stood at in 3,000 years | 3,166 | 86 hours |
| New in a century | about 160 | 4 hours |

Because the place hangs on the ground alone, it need not be worked out with
the history. It can wait until a map of the place is first drawn.

## Pictures

No layer was added: the pages show the world by mesh cells, and this result
lies inside one cell. Each sampled stronghold has a local map instead (47, and
a sheet of twelve): relief, streams (pale where they run dry part of the
year), the cell, the raiders' way, the stronghold by the chosen rule in red
and by the earlier rule as a hollow square.

## What this settles

Recommendations, for the owner to accept or change:

1. **A stronghold's place on local ground comes from the ground alone**, not
   from the way of the raiders.
2. **It goes to the water**: the nearest stream or shore within 1 km of its
   place, within 2 km where the relief within 1 km is 100 m or more.
3. **It takes the height over the water**: the highest buildable ground within
   300 m, if that is 5 m or more above the water; else it stands at the water.
4. **Without water in reach it takes the highest ground within 300 m of its
   place**, if that gains 5 m, and else stays on its place.
5. **The place is worked out once**, in a window fixed to the stronghold's
   place (9 km, 90 m a pixel), and kept; other maps draw the kept place.
6. **It is worked out when it is first needed**, not with the history.
7. **The rule of sites for defence is dropped**: the highest ground within
   1.5 km of the crossing over-climbs on gentle ground.

## Problems found

- **No castle stands low.** On Earth 21 % of castles on like ground stand 5 m
  or more below the ground around them; of the generated, 2 %.
- **The fit on rugged ground rests on ten sites.** The 2 km and the 100 m were
  set on them.
- **A stronghold at a landing stands a cell inland**, not at the shore. To
  stand at the shore its place on the mesh would have to move to the coast.
  ([Strongholds at the shore](2026-11-12-strongholds-at-the-shore.md) takes it there, with its
  port.)
- **A stronghold "behind a divide" seldom has a height.** The barrier is the
  climb of the way; at the place the ground is often gentle.
  ([Strongholds below the pass](2026-11-12-strongholds-below-the-pass.md) finds the pass and takes the
  stronghold to the valley below it.)
- **The town stands at the very bank**, nearer the water than real towns.
- **The road is not led past the stronghold.** With the way out of the rule,
  the stronghold need not stand on it; a local road would have to pass it.
- **The pixel size is part of the rule**: at half the size 5 of 13 places
  move.
- **Unchanged from the last report:** a capital is raided too often, a
  stronghold without a town has nothing in it, and the hold chances are
  choices.

## Limits

- 47 strongholds of one year of one world, drawn at random within each kind
  and not in the kinds' proportions; ten of them on rugged ground.
- The Earth data are those of sites for defence: three regions of Europe,
  castles of all centuries as mapped by volunteers, a surface model with trees
  and buildings. Under 50 m of relief there are 49 castles.
- Earth's streams drain 20 km²; the generated ones gather the water of 20 km²
  at the mean runoff, so dry land has fewer.
- At 16 of the 47 the way passes more than 6 km beside the place (12 of them
  open border towns); the rules against the way then used its direction alone.
- The windows were composed with the committed code of `d56943e`.
- No product code, schema or test changed.

## Sources

- Castles and towns: © OpenStreetMap contributors, under the
  [Open Database Licence](https://www.openstreetmap.org/copyright), as measured
  for sites for defence on 2026-11-11. Nothing was downloaded for this report.
- Ground: Copernicus DEM, GLO-90 (© DLR e.V. 2010–2014 and © Airbus Defence and
  Space GmbH 2014–2018, provided under COPERNICUS by the European Union and
  ESA), as measured then.

## Files

Scripts and results are kept locally, not tracked. In
`artifacts/research-notes/defence-sites/`: `earth_like.py` with
`earth-like.json` (castles by relief, from the kept `earth-sites.npz`). In
`artifacts/research-notes/living-world/`: `t2_towns.py` (mode `site`, now
keeping `way_*` in the step files; run `siteway`), `t16_windows.py` (the
sample and its windows), `t17_local.py` (the rules, the measures and the
pictures; the chosen rule is `water300-rugged2km`), `sitefeat.py`; results
under `out/t16` (`sample.json`, `local.json`, `site-*.png`, `sheet.png`).
