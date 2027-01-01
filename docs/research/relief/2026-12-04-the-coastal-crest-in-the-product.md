# The coastal crest in the product

2026-12-04. Question: can the crest in Earth's shape and the continuity changes of the
earlier [coastal-ranges report](2026-12-04-coastal-ranges-against-earth.md) go into the
product as they were scored, and what is left of the high-ground misses once they are in?
The analyses are the steps L10 and L11 of the high-ground line in the plan's
[missing mechanisms](../../strategy/README.md#now-the-gates-missing-mechanisms), the port of
the prototype into the planet's forcing, and the diagnosis of why the first port gained
less than the prototype. They end in relief `sphere-mesh-stream-power-v61`
([ADR-0190](../../adr/0190-margin-ranges-stand-as-one-crest-and-belts-hold-their-height.md),
[ADR-0185's revision](../../adr/0185-drawn-ranges-replace-the-generated-uplift-under-them.md#revision-2026-12-04-the-generated-ranges-rock-gives-way-under-a-drawn-range)).

Measured on one private drawn world built with two seeds, 20261006 ("main") and 1337, at
200,000 nodes, and in the forcing of the kept 3.2M builds of relief v56; Earth on its
225k mesh for the gates and on its 3.6M mesh for the trench coasts. No images were made.
The scripts, logs and working notes are in the ignored folder
`artifacts/research-notes/high-ground-2026-12-03/` (`H` below). Gates are named as in the
earlier reports: R4 flat land, R7 rough land, R8 rough land below 500 m, R9 broad high
ground, R10 the coastal belt, R11 range continuity at 400 km. The prototype is `L3me` (the
crest in Earth's shape with the smoothed leading gate and the smoothed belts), `L3melen`
is the same with the crest's volume shared by stretch length, and "today" is the product
before relief v61.

## Outcome

1. **The planet's leading coast is not too short.** By coast share its stretches run as
   long as Earth's trench coast (weighted median 1.6 to 1.8 thousand km at 3.2M against
   Earth's 1.36). Earth's trench coasts are long in one place, the Andes; the rest are
   island arcs as long as their islands. Bridging the gate or smoothing it further gains
   no continuity.
2. **Sharing the crest's volume by stretch length** (the Andes' share of Earth's high
   range) lowers rough land but does not raise the crests: a forcing peak of 3.2 and
   5.0 mm/yr against 1.23 and 1.31 gives the same 2.0 km median.
3. **A share of the late lift tied to the ranges is a trade at every share** (30, 50, 70
   and 100 %): rough lowland, continuity and land above 2 km gain, broad high ground,
   land above 1 km, flat land and the coastal belt lose.
4. **The ported crest gained less than the prototype for one reason:** it softened its own
   rock. With the crest in the rock texture's `active` term, erodibility on the crest's
   footprint was 1.48 and 1.44 times today's, and erosion took back half the gain. With
   the margin's weight in the rock taken from the old coastal band, the port equals the
   port with today's texture to within 0.2 points, and that reproduces the prototype to
   within 0.4 points on every gate figure.
5. **A plate belt crossing a drawn range left a step in the rock** inside one calibration
   stretch, once belts ran on without gaps; the range stood a third above its drawn
   height there. The generated ranges' rock now gives way under a drawn range as the
   uplift does.
6. **The new relief exposed a window fault and an entry dip in drawn rivers** that the
   river tests found in the full suite (section 7): a window closed its rim at a drawn
   river's own mouth (fixed), and a tile's course on a low reach starts up to 65.9 m below
   the planet's course line (accepted for now).
7. **At 800,000 nodes the change holds** on product builds of both seeds, before and after
   (section 4): continuity at 400 km 36.0 → 42.8 and 38.3 → 43.4, land above 2 km 1.7 → 3.0
   and 2.1 → 2.6 %, ranges above 1,500 m on 35.0 and 37.2 % of leading coasts (19.8 and
   19.5 % before). One thing moved that was not expected: a crest that runs unbroken closes
   a basin on seed 1337, which gains a terminal lake of 0.60 M km².

**Decisions** taken on these results:

- **The crest in Earth's shape and the continuity changes land as one product change
  (relief v61),** although continuity at 400 km on main stays below Earth's (41.0 against
  42.9; 1337 reaches 42.8). Reason: against today's product every high-ground figure at
  200k moves toward Earth or holds on both seeds, except R7 and R9 on 1337.
- **The rock weight of a leading margin is the band's, not the crest's.** The texture's
  `active` takes the deformed band 20 to 250 km from the coast; the uplift takes the
  crest. Reason: section 5. A range's core is not weaker rock than the margin it stands in
  (arc cores are batholiths).
- **Under a drawn range the generated ranges' soft rock gives way as the uplift does.**
  Reason: section 6.
- **Consumers that are not range uplift keep the raw plate values:** sea floor, sea
  features, volcanism, thematic maps and suggestions read the closing rate and the leading
  edge unchanged (both are byte-identical to before); only the belts read the smoothed
  closing rate and only the margin crest the smoothed leading edge.
- **Not adopted:** bridging or smoothing the leading gate further, sharing the crest's
  volume by stretch length, and any share of the late lift tied to the ranges
  ([register T42 to T44](../../decisions/relief.md#t42---bridge-or-smooth-the-leading-gate-further)).
- **Two misses stay without a mechanism and are accepted for now:** continuity at 400 km on
  main, and the height of coastal crests (about 2 km against Earth's 3.8 km median). Both
  are in [accepted for now](../../strategy/accepted-for-now.md#37-range-continuity-on-the-main-seed-and-the-height-of-coastal-crests).
- **A drawn river leaves a window at its own mouth** (regional `planet-blended-tiles-v45`),
  and the entry dip of a tile's course is accepted for now; the floor at the planet's course
  line is not adopted. Reason: section 7.

## Method

Every run went through `tools/heavy.py`; the largest peak was under 7 GiB (the 3.2M
forcing), the 200k builds under 1 GiB.

- **Stretches (section 1).** Coast samples of Earth's 3.6M mesh (11.9 km spacing, a
  trench of more than 6,000 m within 400 km, landmasses of at least 1e5 km²), linked within
  2.5 spacings; a stretch is a connected run after bridging gaps shorter than the gap
  setting, its length the graph's diameter plus one spacing. The planet's gate was read at
  the same samples on the 200k snapshots and on the 3.2M forcing (the gate of the
  prototype, from one forcing-only run per seed), against the kept v56 builds' eroded
  ranges. Four other trench criteria give the same reading.
- **Trials (sections 1 and 2).** Three variants of the prototype's gate handed to the crest
  alone, scored in the 3.2M forcing without erosion (matched and top-15 % continuity at 200,
  400 and 800 km, coastal and interior starts at 400 km); the one that moves height was also
  built at 200k.
- **Late lift (section 3).** `l7lib.late_lift` with a share of the late pulse on the ranges
  and their hinterland (cap 1.5 between landmasses), the rest left as today's free pulse;
  200k builds of both seeds on the prototype.
- **The port (sections 4 to 6).** The prototype's parts moved into the planet's forcing
  (`planet_tectonics.py`, `planet_forcing.py`), their land means measured on the harness
  and pinned; product 200k builds of both seeds scored beside today's, the prototype's and
  Earth's with the same scripts; then the footprint of the crest and today's texture and
  basins put back into the port one at a time.

## 1. How long leading coasts run (Earth against the planet)

Earth's trench coasts, gap setting 100 km (300 km gives the same 17 stretches):

| class of stretch | stretches | km | range share (> 1,500 m) | crest p25 / p50 / p75 (m) |
|---|---|---|---|---|
| < 400 km | 5 | 948 | 19.4 % | 1,626 / 1,885 / 4,331 |
| 400-1,000 km | 4 | 2,915 | 0.5 % | |
| 1,000-2,000 km | 7 | 9,678 | 15.9 % | 1,783 / 2,006 / 2,161 |
| > 2,000 km | 1 (the Andes, 4,021 km) | 4,021 | 100 % | 3,816 / 4,298 / 4,534 |

77 % of trench coast lies in stretches of 1,000 km or more, but only 19 % in stretches of
2,000 km or more, and that is the Andes. The others are island arcs whose length is the
island's (Honshu, Java, Sumatra, Sulawesi, Luzon, Kamchatka, New Guinea); what range they
carry stands about 2 km high (Middle America 70 % at 2.15 km, New Guinea 63 % at 1.94 km).
The trench criterion moves the numbers but not the reading: under each of the five tested the
Andes is the one stretch above 2,000 km with a range, 4.2 to 4.4 km high.

The gate on the planet, gap 100 km, share of leading coast in stretches of at least 400 /
1,000 / 2,000 / 4,000 km and the weighted median:

| | stretches | share in ≥ 400 / 1,000 / 2,000 / 4,000 km (%) | weighted median (km) |
|---|---|---|---|
| Earth, trench coast | 17 | 96 / 77 / 19 / 19 | 1,355 |
| 3.2M, main, gate > 0.5 | 160 | 89 / 68 / 44 / 9 | 1,815 |
| 3.2M, 1337 | 140 | 91 / 63 / 41 / 19 | 1,647 |
| 200k, main, the prototype's gate | 80 | 87 / 67 / 40 / 10 | 1,421 |
| 200k, 1337, the prototype's gate | 68 | 89 / 62 / 31 / 23 | 1,675 |
| 200k, main, today's gate | 259 | 64 / 17 / 0 / 0 | 556 |
| 200k, 1337, today's gate | 219 | 61 / 26 / 11 / 0 | 579 |

The planet's gate is long by coast share, but it leaves many short slivers and short gaps:
43 and 47 % of the gaps between leading runs on one coast are under 100 km (Earth 22 %,
9 gaps), and most stretches are under 400 km (they hold only a tenth of the leading
coast). What ends a stretch (3.2M, gate > 0.5; main / 1337): the coast turns against the
plate's motion at 209 / 167 ends, coast and motion both at 79 / 87, a plate change at 3 /
5, motion turning or slowing at 2 / 3, the smoothing at 2 / 13, a landmass ending at 4 / 2.
Two thirds of the ends are the coast turning; Earth's trench coasts end mostly where the
trench ends with the coast running straight on (18 ends, 8,898 km). Range share by class on
the planet is the same 1.7 to 2.0 km crest in every class, where Earth puts its high range
on its one long stretch: 4 / 11 / 16 / 31 % (main) and 8 / 16 / 13 / 19 % (1337) by class,
against 19 / 0.5 / 16 / 100 %.

Three trials on the prototype's gate, in the 3.2M forcing without erosion (main | 1337):

| variant | matched @400 | top 15 % @400 | coastal @400 | interior @400 | crest peak (mm/yr) |
|---|---|---|---|---|---|
| prototype | 49.8 \| 48.3 | 35.4 \| 37.4 | 39.8 \| 36.1 | 61.0 \| 59.2 | 1.23 \| 1.31 |
| gaps under 300 km bridged | 49.8 \| 48.1 | 32.8 \| 35.2 | 40.8 \| 36.8 | 60.3 \| 59.0 | 0.79 \| 0.87 |
| push smoothed over 1,000 km (not 500) | 49.9 \| 48.3 | 36.5 \| 38.2 | 39.8 \| 36.2 | 61.2 \| 59.2 | 1.23 \| 1.32 |
| volume by stretch length (`L3melen`) | 49.6 \| 48.2 | 35.3 \| 38.8 | 39.5 \| 35.9 | 61.0 \| 59.2 | 3.20 \| 4.99 |

Bridging (the bound is Earth's 25th percentile of gap, 309 km: only 2 of its 9 gaps are
shorter, against 62 % of the planet's) raises coastal starts by 1.0 and 0.7 but spreads the
same volume over a fifth more land, so the crest falls and top-15 % continuity loses 2.6 and
2.2. Smoothing over 1,000 km changes nothing at the matched figure. `L3melen` weights the
gate by its stretch's length (0.15 at 0 km, 0.2 at 1,000, 0.35 at 2,000, 1.5 at 3,000, 2.5
at 4,000 km, a shape read from few Earth stretches, not a fit).

## 2. Sharing the crest's volume by stretch length

`L3melen` built at 200k on both seeds (main | 1337; Earth in brackets):

| measure | prototype | `L3melen` |
|---|---|---|
| land above 2 km (5.5) | 3.3 \| 3.2 | 2.9 \| 3.2 |
| R7 rough land (23.1) | 28.4 \| 30.3 | 26.7 \| 29.6 |
| R8 rough lowland (5.3) | 8.3 \| 9.3 | 7.6 \| 9.0 |
| R9 broad high ground (11.7) | 11.4 \| 6.6 | 11.9 \| 6.5 |
| R10 coastal belt (26.3) | 15.3 \| 19.8 | 15.4 \| 20.0 |
| R11 at 400 km (42.9) | 40.9 \| 42.9 | 40.5 \| 43.1 |
| leading coasts with a range above 1,500 m (28 %) | 33.9 \| 35.1 | 30.7 \| 30.6 |
| crest height, median (3,838 m) | 2,121 \| 1,955 | 2,022 \| 2,021 |
| crest height, p90 (m) | 3,029 \| 3,317 | 3,075 \| 3,709 |

Rough land falls and the number of leading coasts with a range comes toward Earth's, but the
crests stand no higher and land above 2 km does not gain. Uplift concentrated on a coastal
crest is not what limits its height; the earlier report found margin ranges standing at
half the height per uplift of interior orogens (short rivers to the coast). Not adopted.

## 3. A share of the late lift tied to the ranges

On the prototype, 200k, main | 1337 (Earth on its 225k mesh); the rest of the pulse stays
today's free pulse:

| share to the ranges | > 1 km | > 2 km | R4 | R8 | R9 | R10 | R11 @400 |
|---|---|---|---|---|---|---|---|
| Earth | 19.8 | 5.5 | 38.6 | 5.3 | 11.7 | 26.3 | 42.9 |
| 0 % (the prototype) | 19.2 \| 14.3 | 3.3 \| 3.2 | 24.6 \| 27.2 | 8.3 \| 9.3 | 11.4 \| 6.6 | 15.3 \| 19.8 | 40.9 \| 42.9 |
| 30 % | 17.1 \| 13.3 | 3.5 \| 3.3 | 23.1 \| 25.8 | 7.5 \| 8.6 | 9.0 \| 5.5 | 11.1 \| 16.0 | 41.3 \| 43.4 |
| 50 % | 16.1 \| 13.1 | 3.6 \| 3.3 | 22.7 \| 25.3 | 7.1 \| 8.1 | 7.6 \| 5.2 | 10.1 \| 14.6 | 41.7 \| 43.6 |
| 70 % | 15.9 \| 13.1 | 3.8 \| 3.3 | 22.4 \| 25.2 | 6.6 \| 7.7 | 7.1 \| 5.0 | 9.7 \| 13.7 | 42.7 \| 43.9 |
| 100 % | 16.0 \| 13.3 | 4.1 \| 3.5 | 22.4 \| 25.5 | 6.5 \| 7.2 | 6.7 \| 5.1 | 11.7 \| 14.3 | 44.0 \| 44.5 |

Every figure moves monotonically, and no share holds the first group (R8, R11, land above
2 km) and the second (land above 1 km, R4, R9, R10) together. With all of the pulse on the
ranges broad high ground falls by 4.7 and 1.5 points, land above 1 km by 3.2 and 1.0, the
coastal belt by 3.6 and 5.5 and flat land by 2.2 and 1.7. Today's free pulse makes the
planet's broad uplands and much of its land above 1 km; tied to the ranges it makes them
higher and continuous instead, and one volume cannot do both. More late volume on the
ranges without taking it from the uplands would be tuning the total, not a mechanism. Held.

## 4. The crest in the product

Relief v61 has four parts, from the prototype:

- **Belts' closing rate** smoothed along the boundary of one plate pair (a Gaussian mean,
  500 km at half height) and, on a convergent stretch, floored at a quarter of the plates'
  relative speed, so an oblique stretch still builds its range. With the rate of each node
  belts broke where the boundary bent, and ranges ran on at 400 km a fifth less often than
  Earth's.
- **Belts at one height:** the noises in a belt's height (massifs and saddles), in where it
  ends and in its segments' strength are gone, replaced by their measured land means
  (active belts 0.55, segments 0.795; old orogens 0.511 / 0.563, minor belts 0.516 / 0.575,
  active belts 0.546 / 0.591 and segments 0.784 / 0.806 on main and 1337), so the belts keep
  their uplift. Erosion still raises massifs and cuts passes.
- **The leading push** smoothed along the smoothed coast (500 km at half height, same
  landmass, seaward directions agreeing) and rank-matched to the raw push, so the gate keeps
  its share of the coast.
- **One crest on a leading coast,** on the coast smoothed over 150 km, at a distance drawn
  as a normal of mean 150 km and standard deviation 74 km along the coast, no nearer than
  40 km and at most 0.45 of the land's width, 69 km wide seaward and 119 km inland at half
  height, holding the land-mean uplift of the band 60 to 120 km inland that the margin gate
  was fitted with.

Today, the prototype, the first port and relief v61 at 200k (main and 1337; Earth on its
225k mesh). The first port is the version whose crest softened its own rock (section 5):

| | > 1 km | > 1.5 | > 2 km | R4 | R7 | R8 | R9 | R10 | R11 @400 |
|---|---|---|---|---|---|---|---|---|---|
| Earth | 19.8 | 9.3 | 5.5 | 38.6 | 23.1 | 5.3 | 11.7 | 26.3 | 42.9 |
| today, main | 18.0 | 4.6 | 1.9 | 24.5 | 29.4 | 9.7 | 13.2 | 12.3 | 35.2 |
| prototype, main | 19.2 | 6.5 | 3.3 | 24.6 | 28.4 | 8.3 | 11.4 | 15.3 | 40.9 |
| first port, main | 19.6 | 6.1 | 2.6 | 24.0 | 28.6 | 8.2 | 13.3 | 12.4 | 41.0 |
| **v61, main** | 19.5 | 6.7 | 3.3 | 24.7 | 28.9 | 8.4 | 11.6 | 15.4 | 41.0 |
| today, 1337 | 12.6 | 5.0 | 2.4 | 27.2 | 29.5 | 9.8 | 6.9 | 15.0 | 38.4 |
| prototype, 1337 | 14.3 | 6.3 | 3.2 | 27.2 | 30.3 | 9.3 | 6.6 | 19.8 | 42.9 |
| first port, 1337 | 13.3 | 5.2 | 2.6 | 26.9 | 29.3 | 8.9 | 7.2 | 16.3 | 42.2 |
| **v61, 1337** | 14.0 | 6.1 | 3.0 | 27.3 | 29.8 | 9.1 | 6.6 | 19.8 | 42.8 |

Against today every figure moves toward Earth or holds except R7 (29.5 to 29.8) and R9 (6.9
to 6.6) on 1337. R11 at 400 km: 41.0 on main (Earth 42.9) and 42.8 on 1337. Continuity of
the steady uplift at 400 km, matched and top 15 %: 42.4 and 34.7 (main), 44.2 and 35.7
(1337), against 37.3 and 25.3, 38.8 and 28.8 today. The range on leading coasts (the coastal-range
measure of the earlier report; main | 1337):

| | leading coasts with a range above 1,500 m | crest height, median (m) |
|---|---|---|
| Earth, trench coasts | 28 % | 3,838 |
| today | 15.7 \| 14.6 % | 1,670 \| 1,769 |
| prototype | 33.9 \| 35.1 % | 2,121 \| 1,955 |
| first port | 23.2 \| 19.5 % | 1,819 \| 1,836 |
| **v61** | 34.3 \| 34.0 % | 2,138 \| 1,952 |

Against the prototype's uplift, the product's differs at most by 2.0 and 4.5 % of the peak
(RMS 0.27 and 0.67 %), its land mean by +1.7 and -3.6 %. `procedural_forcing` takes 1.9 s
at 200k on both seeds against 1.4 and 1.5 s today. The raw closing rate and leading edge
equal today's exactly.

### At 800,000 nodes

Product builds of both seeds on relief v60 (from a copy of the committed tree) and on v61,
with `world planet ... --nodes 800000 --volcanic-islands --maps relief`. The height field is
the build's land elevation (with volcanoes, without ice), not the erosion's last surface as
in the 200k rows. Earth exists only on its 225k and 3.6M meshes and these measures depend on
the mesh (800k: 23.8 km spacing), so the evidence is each seed's own before and after;
Earth's column is for orientation.

| | main, v60 → v61 | 1337, v60 → v61 | Earth 225k \| 3.6M |
|---|---|---|---|
| land above 1 km (%) | 16.1 → 17.9 | 11.0 → 12.6 | 19.8 \| 19.9 |
| above 1.5 km | 4.1 → 6.0 | 4.2 → 5.3 | 9.3 \| 9.5 |
| above 2 km | 1.7 → 3.0 | 2.1 → 2.6 | 5.5 \| 5.7 |
| R4 | 31.2 → 31.7 | 32.9 → 33.3 | 38.6 \| 26.0 |
| R7 | 36.1 → 34.2 | 34.8 → 33.6 | 23.1 \| 36.9 |
| R8 | 14.0 → 11.4 | 13.5 → 11.7 | 5.3 \| 11.0 |
| R9 | 10.2 → 9.7 | 4.5 → 4.7 | 11.7 \| 8.0 |
| R10 | 18.5 → 25.0 | 17.1 → 22.6 | 26.3 \| 22.0 |
| R11 at 400 km | 36.0 → 42.8 | 38.3 → 43.4 | 42.9 \| 50.8 |
| landmass gap above 1.5 km | 3.7 → 5.4 | 2.6 → 0.6 | −0.4 |

The range on leading coasts (the same coasts in both versions: the unsmoothed leading edge
is unchanged), on the 24 km cell and on a disc about 50 km across as at 200k:

| | main, v60 → v61 | 1337, v60 → v61 | Earth, trench coasts (3.6M) |
|---|---|---|---|
| leading coasts with a range above 1,500 m, 24 km cell | 19.8 → 35.0 % | 19.5 → 37.2 % | 28 % |
| the same, 50 km disc | 21.7 → 37.2 % | 22.4 → 39.3 % | 28 % |
| first crest from the coast, median (km), cell / disc | 150 / 138 → 200 / 188 | 138 / 138 → 200 / 188 | 138 |
| crest height, median (m), cell | 1,803 → 2,358 | 1,792 → 2,137 | 3,838 |
| crest height, median (m), disc | 1,825 → 2,384 | 1,828 → 2,151 | 3,838 |
| half-width at half height, median (km) | 62 → 56 | 56 → 56 | 95 |

The figures move as at 200k, by as much or more. Three things to read with them:

- **The range share passes Earth's** (35 to 39 % against 28 %), while the crests stay lower
  and narrower than Earth's, and the first crest stands farther inland (188 to 200 km
  against 138 km).
- **R10 rises 6 to 7 points** on both seeds, on main to 25.0 against the 3.6M band's top of
  24.7 (the band is not valid at 800k).
- **A continuous crest can close a basin.** Seed 1337 gains a terminal lake of 0.60 M km²
  (1,059 nodes; level 204 m, bed 63 to 203 m) near 59° E, 49° S on its southern continent,
  behind the range that now runs unbroken along that continent's east coast; relief v60's
  largest lake on that seed was 0.10 M km². Over the lake the rain is 620 mm, the potential
  evaporation 694 mm and the runoff 172 mm: the lake rule lets it grow until evaporation
  balances its inflow, below its spill, so its outlet is not cut. A second new lake of
  0.14 M km² (overflowing) lies at 41° E, 61° S. Lake nodes go from 1,048 to 2,502 on seed
  1337 and from 1,315 to 1,469 on main, whose largest lake shrinks (0.147 to 0.110 M km²).
  Lakes are not a scored gate; the lake is left as the product's rules make it and is read
  again on the next 3.2M builds.

The sea-floor figures hold: on main none moves by more than 0.04 points or 6 m; on seed
1337 S1 3.613 → 3.630, FS1 4.576 → 4.612, FS2 30.30 → 30.53 (the 3.6M band's top is 30.32)
and FS9, a far-sea figure over few nodes at this mesh, by +130 / +133 / +63 m at p10 / p50 /
p90.

### At 3.2M nodes

Product builds of both seeds on relief v62 (v61 plus the enclosed sea basins), beside the
kept builds of v56, read once for the whole batch
([report](2026-12-04-relief-v62-at-3.2m-nodes.md)). Main | 1337, v56 → v62; Earth's band
or figure in brackets:

| | main | 1337 |
|---|---|---|
| land above 1.5 km (5.9–12.0 %) | 3.7 → 5.3 | 4.0 → 4.8 |
| above 2 km (2.8–7.6 %) | 1.5 → 2.6 | 2.0 → 2.4 |
| R10 coastal belt (19.6–24.7 %) | 12.6 → 17.1 | 12.5 → 16.6 |
| R11 at 400 km (42.0–57.5 %) | 36.4 → 41.5 | 38.1 → 42.1 |
| leading coasts with a range above 1,500 m (28.4 %) | 13.5 → 27.5 | 13.8 → 27.1 |
| crest height, median (3,838 m) | 1,790 → 2,375 | 1,736 → 2,075 |
| first crest from the coast, median (138 km; drawn at 150) | 162 → 212 | 188 → 225 |

Every high-ground figure that was short is closer and none is worse. R11 stands just
below its band on main and just in on 1337; R10 and the land above 1.5 and 2 km are closer
and still short. The range share is read on a 19-node disc, the measure Earth's 28.4 % and
3,838 m come from: by it the planet's share equals Earth's. The 800,000-node builds
above read higher on a like disc (37.2 and 39.3 %), as their baselines did, so the share
falls on the finer mesh. Crest height and the first
crest's place stay as the two misses accepted for now. Seed 1337's terminal lake of the
800,000-node build is an open lake of 0.158 M km² at 3.2M, with an outlet to the south.

## 5. Why the first port gained less than the prototype

The first port reached 2.6 / 2.6 % land above 2 km where the prototype scored 3.3 / 3.2,
and the leading coasts with a range stood at 23.2 / 19.5 % against 33.9 / 35.1. Today's
texture and today's basins were put back into the port one at a time, 200k, main | 1337,
final evolve surface (the basins are applied after erosion, so these snapshots do not feel
them):

| | first port | prototype | today's texture | today's basins | both |
|---|---|---|---|---|---|
| land > 2 km (%) | 2.6 \| 2.6 | 3.3 \| 3.2 | 3.4 \| 3.1 | 2.6 \| 2.6 | 3.4 \| 3.1 |
| R9 broad high | 13.3 \| 7.2 | 11.4 \| 6.6 | 11.5 \| 6.6 | = first port | = texture |
| R10 coastal belt | 12.4 \| 16.3 | 15.3 \| 19.8 | 15.3 \| 19.9 | = first port | = texture |
| R11 @400 km | 41.0 \| 42.2 | 40.9 \| 42.9 | 41.2 \| 42.8 | = first port | = texture |
| leading coasts with a range (%) | 23.2 \| 19.5 | 33.9 \| 35.1 | 34.3 \| 34.2 | 23.2 \| 19.5 | 34.3 \| 34.2 |
| crest height, median (m) | 1,819 \| 1,836 | 2,121 \| 1,955 | 2,137 \| 1,951 | = first port | = texture |

"= first port" means identical to the decimal. The texture costs the whole gain; the basins
cost nothing at this stage. The cause is one term: the rock texture is
`SHIELD_ERODIBILITY + (1 - SHIELD_ERODIBILITY) * active`, rock outside active structure
being four times as hard, and `active` includes the margins' weight. Today that weight is
the 20 to 250 km coastal band, which covers about half of where the crest stands (mean 0.25
on the crest's footprint); in the first port it was the crest itself (0.50 there), so
wherever the crest lifted, the rock softened. On the footprint (land with the crest's uplift
above 1e-4 m/yr, 7.38 and 6.38 M km²) the texture was 0.643 and 0.622 against today's 0.461
and 0.457, a mean log ratio of 0.393 and 0.364 (1.48 and 1.44 times today's erodibility),
all of it from the `active` term. The footprint's mean height was 962 / 841 m, 1,169 / 1,023
with today's texture; p90 1,667 / 1,420 against 2,217 / 1,891. Inland 300 km the texture
hardly differs (0.294 against 0.271, 0.280 against 0.274). The prototype had borrowed
today's texture and so raised the crest on shield rock.

Earth's high crests of active margins are largely arc batholiths and volcanic rock, strong
crystalline rock, while soft rock lies in the fore-arc and back-arc basins (from general
knowledge, not looked up); against it, fractured rock in fast-rising ranges erodes faster
and young arc volcanics are weak. The product takes the first reading: `active` takes the
band, the uplift the crest. The result (v61 above) equals the texture row to within 0.2
points. The first port's basin behaviour, which is right, stays: its crest uplift enters
the ranges, which close the platform basin under a margin crest (today 126 / 131 m on the
footprint, none in the port).

## 6. A drawn range across a plate belt

With belts running on without gaps, a drawn range that crosses a plate belt put the belt's
soft rock under the range. In the composite-range test (80,000 nodes) the range's rms miss
rose from 3.9 to 8.3 % against a bound of 7 %, and one calibration stretch stood 3,616 m
against 2,667 m drawn (today 3,071 m). The cap already replaces the belt's uplift under the
range, so the cause is not the uplift: in the range's strips erodibility is 1.4 to 1.5e-6
where a belt lay against 0.6e-6 where today had a gap, a step inside one stretch that the
stretch scales (interpolated between vertices) cannot follow. Capping the rock at the
quiet ring's median under the replaced zone brought the miss to 4.4 % (today 3.9);
capping at the replacement's cap times the median gave 8.2 % and did not help. The rule that landed,
`Forcing.shield_rock` applied in `PlacedRanges.apply` by the replaced weight (the maximum
over the ranges), turns the rock to shield rock as far as the uplift is replaced; land
beyond the foot keeps its uplift and rock exactly. With it the composite test passes within
7 %. A new test, a 1,500 m single ridge on the belt's north leg, passes with and without the
rule (rms 4.7 and 4.4 %) and asserts the core's rock, which fails without it.

Two digests were re-pinned in `tests/test_planet.py`: the sea-floor example (the changed
land's rivers carry other sediment to the delta shelves; at the first re-pin 6,090 of 8,384
sea nodes differed, median 0.17 m, 1 % by more than 400 m) and the landform example (the
margin's rock weight, which changes the texture; the example draws no ranges, so the rock
rule is not behind it). The channel-bed test of the regional tiles picked a river step
whose premise (smooth ground rising 20 m above both ends of the link) failed on the
changed parent; it now takes the first of the 30 largest inland steps whose premise holds,
and fails if none does.

## 7. What the full suite found on the new relief

The full suite on relief v61 failed four tests of `tests/test_planet_rivers.py`, which
builds a small synthetic world with hand-placed drawn river courses. The file was not in
the covering run of the other files, so the suite found what the focused runs had not.
Each failure was another thing.

1. **A fixture's premise moved.** The test took "the plain planet's drainage follows less
   than half of course 1" as its premise. Course 1's lower half is a natural river: 0.471 of
   its links were followed on relief v60, 0.529 on v61 (courses 2 and 3: 0.273 and 0.208,
   then 0.227 and 0.208). The test now states the premise for every course (the river from
   each source leaves the course at once and never meets it again) and for the three
   together (0.30 on both reliefs). The product assertions are unchanged.
2. **A window fault, fixed (regional `planet-blended-tiles-v45`).** The planet's routing can
   leave one node of a drawn course out: on the belt course node 8 drains to node 10, not 9,
   so the parent river crosses a window's rim about 70 km from where the course leaves it.
   The window took the course's own mouth for ground beside a river's entry and closed the
   rim there (`entry_walls`, `sealed_entries`); the carved course filled to a sill along the
   rim (409.8 m at level 2, 433.7 m at level 3) and the river left at that sill. Windows
   kept 1.000, 0.608 and 0.710 of the course at levels 1, 2 and 3 (1.000 at all three on
   relief v60's parent); with the fix 1.000 at all three. The rule: a drawn river leaves a
   window at its own mouth, the cells beyond the routing reach beside the last cell of each
   stretch that leaves (`course_mouths` in `adapters/planet_region.py`) count as exits for
   the entry walls and the seal (`window_flow`). Lowering the rim wall as well was tried and
   is not needed. Windows of builds with drawn rivers change; tiles, and builds without
   drawn rivers, do not
   ([ADR-0129 revision](../../adr/0129-inherited-rivers-do-not-leave-beside-their-entry.md#revision-2026-12-04-a-drawn-river-leaves-a-window-at-its-own-mouth)).
3. **Digests re-pinned** for a tile and two windows without rivers: the parent changed (the
   centre is still lowland).
4. **One miss accepted for now.** On a low reach a tile's drawn course lies up to 65.9 m
   below the planet's course line (median 25.1 m) against the test's bound of 60 m; on
   relief v60's parent 56.7 m (median 15.8 m); when the bound was set, 39 m (median 20 m).
   The promise the test was written for holds: a tile's course falls no faster than the
   planet's (137 m against 148 m over the reach; 142 against 149 before).

**Where the gap comes from.** It sits at the tile's upstream entry. Measured on the belt
course's tile on relief v61's parent: the course starts 10 to 30 m under the planet's course
line (a channel cut of 10 to 11 m, and a smooth sample flat at 178.8 m over nodes 0 to 8).
The tile's erosion then cuts the entering big river's stretch from about 168 m to 87 m at
node 10, grading it to the lowest starting level downstream; the closure lifts it to 106 m
and the hold, which only lets a course descend, carries that level about 200 km on. The low
start downstream (nodes 46 to 58: 79.7 m against a course line of 114.7 m) is the smooth
(Clough-Tocher) sample of a basin plain, clipped to its triangle's low corner; the linear
sample gives 114 m, and the same 79.7 m sets the basin plain's ceiling.

**Tried: a floor at the planet's course line in the tile's erosion** (about 30 lines). The
gap falls to 35.2 m (median 13.1 m; on v60's parent 20.0 and -0.1 m). But the level-2
window then keeps 0.608 of the course: its inner course is a filled flat for about 80 km
(350.6 m without the floor, 361.8 m with it), and raised it spills sideways at 372 m. And a
tributary's last node stands 0.06 m above its trunk where a test asks 0.5 m (the product's
rule since an earlier change is one scaled step, about 0.03 m on 10 km tiles, so that bound
is older than the rule). Not adopted: it needs the window's course and its mouth level
reworked first
([T45](../../decisions/regional-maps.md#t45---a-floor-at-the-planets-course-line-in-a-tiles-erosion)).

**Decision.** Accepted for now under the plan's follow-up rule: the defect is on a
synthetic test world, breaks no invariant, and the owner's world has no drawn rivers
([accepted for now](../../strategy/accepted-for-now.md#5-authored-geography-limits-accepted-by-design),
entry "A tile's drawn course dips at its upstream entry on a low reach"). The bound stays
60 m, as its own test marked as an expected failure that fails the suite the day it passes
(`test_a_tile_course_enters_a_low_reach_within_60_m_of_the_planet`, `xfail(strict=True)`).
The rest of the old test stays strict
(`test_a_tile_holds_a_course_on_a_low_reach_as_high_as_the_planet`: medians under 30 m, no
rising receivers, the other course under 60 m).

**Lesson.** The river tests belong to the covering files of any relief change: a new relief
changes the parent every drawn river is held against, so the file that builds drawn rivers
on a synthetic world must run with the others, not only in the full suite.

## Not determined

- **The gates at 3.2M.** v61 is scored at 200,000 and 800,000 nodes; the gates are read on
  the next 3.2M builds.
- **Whether seed 1337's terminal lake stands at 3.2M** and with more climate passes; why
  the first crest reads 188 to 200 km from the coast at 800k where it is drawn at 150 km.
- **L3me's eroded ranges at 3.2M:** no such build exists; the 3.2M range figures of
  section 1 are the kept v56 builds'.
- **Earth's ends by plate cause:** no plate data on disk; only trench ends, coast turns and
  landmass ends from the inland direction. Kurils, Aleutians and Tonga are absent
  (landmasses under 1e5 km²).
- **The weight curve of `L3melen`** on more than a handful of Earth stretches (one stretch
  over 2,000 km under the main test, three under looser ones).
- **Which weight of the crest in `active`** would land between the two rows; not tried.
- **The effect of the basins on the finished surface** (after `fill_basins` and the later
  stages): the snapshots stop at the final evolve call, as the scores do.
- **Where the level-2 window's inner flat comes from:** its course is a filled flat for
  about 80 km with and without the floor of section 7; the window's interior course lies
  below its mouth, why was not traced.
- **Whether the entry dip shows on a world with drawn rivers at 200,000 nodes and above:**
  it is measured on the river tests' synthetic world only.

## Found while reading

- The earlier report's "Earth's trench coasts run thousands of km (Andes, Sunda, Japan to
  Kamchatka)" holds only for the Andes under this test.
- "Gaps shorter than Earth's typical gap": Earth's typical gap is about 1,700 km (median); the
  trial used its 25th percentile, 309 km.
- The planet's leading stretches are short by count (most are slivers) and long by coast
  share.

## Reproduce

From the repository root, `H=artifacts/research-notes/high-ground-2026-12-03`, each run
through `.venv/Scripts/python.exe tools/heavy.py --timeout T --memory G -- ...`. Times and
memory as the working notes give them.

- **Stretches (section 1).** Earth: `$H/l10_stretch.py earth` (1 s, no mesh); criteria:
  `$H/l10_stretch.py earth_alt -7000:400 -5000:300 -6000:600 -4500:250` (under 1 min, under
  1 GiB). 200k: `$H/l10_stretch.py snap <snapshots>` (seconds). 3.2M gate: `bash
  $H/l10_coast.sh` (0.5 min per build, peak about 5 GiB), then `$H/l10_stretch.py force`.
- **Trials (sections 1 and 2).** `bash $H/l10_force.sh L3me L3meb300 L3melen L3me1000` (3.9 min
  per build, 5.7 GiB peak). `L3melen` at 200k: `bash $H/l7_pairs.sh L3melen:none` on a frozen
  copy of commit `c067ed2` (2.1 min, 1.00 GiB), scored with `$H/l5_snapcmp.py` and
  `$H/l9_crest.py`.
- **Late lift (section 3).** `bash $H/l7_pairs.sh L3me:mix30 L3me:mix50 L3me:mix70
  L3me:lift` on the same frozen copy (2.0 min and 0.98 GiB per pair), then `$H/l5_snapcmp.py`
  on the snapshots (0.2 min, 0.84 GiB).
- **The port (section 4).** The prototype's parts and today's forcing on the 200k harness:
  `bash $H/g2a_harness.sh` (0.9 min, 0.90 GiB); the product's fields and times: `bash
  $H/g2a_product.sh`, compared by `$H/g2a_compare.py`; 200k product builds: `bash
  $H/g2d_pair.sh` (1.9 min, 0.95 GiB), scored with `$H/l5_snapcmp.py` and `$H/l9_crest.py`.
- **800,000 nodes (section 4).** `bash $H/g2b_builds.sh` (four product builds, v60 from a
  frozen copy of commit `c067ed2` by `PYTHONPATH`; 3.0 to 3.1 min and 4.4 GiB peak each,
  about 7.5 GiB available asked by the build's own check), `bash $H/g2b_score.sh`
  (`gate_table.py` 25 s, 1.2 GiB; `g2b_snap.py` and `l5_snapcmp.py` 40 s, 1.3 GiB;
  `g2b_crest.py` 23 to 38 s per run), `$H/g2b_sheets.py` (the before/after sheets) and
  `$H/g2b_lake.py` (the largest lakes).
- **Put-back builds (section 5).** `bash $H/g2c_runs.sh` (six 200k builds, 5.7 min, peak
  0.95 GiB, `--timeout 16 --memory 3`); `bash $H/g2c_score.sh` (`l5_snapcmp.py`,
  `l9_crest.py`, `g2c_terms.py` against a frozen copy of `c067ed2`, `g2c_crest.py`; 0.7 min,
  peak 0.85 GiB).
- **The river tests (section 7).** `$H/g2e_diag.sh` and `$H/g2e_diag.py` (tree against the
  frozen parent of relief v60), `$H/g2e_f2.py` (pickles the builds the later scripts reuse),
  `$H/g2e_f3.py` to `g2e_f3d.py` (the window fault and its fix, the rim wall tried);
  `$H/g2f_cause.py` (the tile's start level and what erosion does to it), `bash
  $H/g2f_below.sh` (the gap before and after the floor, `$H/g2f-floor.patch` holds the
  floor), `$H/g2f_win.py` (the level-2 window's inner course).
- **Tests.** The fast tier: 1,315 passed, 3.6 min, 2.00 GiB; `ruff` and `pyright` clean. The
  covering files (`test_planet.py`, `test_planet_ranges.py`, `test_planet_province_blend.py`,
  `test_planet_regional.py`, `test_planet_margin_crest.py`): 5.2 min, 2.50 GiB. The rivers
  file (`test_planet_rivers.py`) was not in that run and belongs to it (section 7).
