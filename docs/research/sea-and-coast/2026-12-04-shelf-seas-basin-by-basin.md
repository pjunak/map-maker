# Shelf seas, basin by basin

2026-12-04. Question: Earth carries about 3.6 % of its sea as shallow water far from the
margins that the planet's margins draw (flooded continent in narrow and polar seas). The
planet has less. Is there a rule, read off the planet's geometry or its plate model, that
finds the sea that should be shallow, or does that have to be drawn basin by basin? The
three analyses continue the
[sea-floor port](../../adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md) and are
the first part of package 3 in the plan's
[missing mechanisms](../../strategy/README.md#now-the-gates-missing-mechanisms):

- **P3a:** what predicts Earth's shelf seas, node by node, and what such a rule does to
  the planet.
- **P3b:** which sea is flooded continent: the planet's plate model and crust definitions
  tried on Earth and on the planet.
- **P3c:** enclosed basins one by one on Earth and on the planet, a seeded default drawn
  from Earth's frequency, and the shelf's length by coast class.

Measured on Earth on its 3.6M mesh (ETOPO depth and sea-floor age, land mask) and on one
private drawn world: the kept 3.2M ground of relief v56 with the product's sea floor
recombined as of relief v59 (margins by type and the coastal trench). No images are kept
in Git. The scripts, logs and the three working notes are in the ignored folder
`artifacts/research-notes/sea-port-2026-12-03/` (`S` below). Gates are the scorecard's: S1
the shelf share (0–200 m, band 6.18–9.75 % of the sea), FS1 the far sea at 200–3,000 m
(7.48–11.20 %), FS2 the far sea at 5–6 km (19.23–30.32 %). On the planet before any change
they read 4.139, 3.366 and 30.836 %, with a far sea of 276.90 Mkm². The step bound of the
port is 412 m/km. Every "planet" figure below is on this floor, not on a planet build of
v59, which does not exist yet.

## Outcome

1. **Enclosure finds where Earth's shelf seas lie, but half of what it selects is
   deep.** The best geometric rules match Earth's shallow area in size (13.09 against
   13.04 Mkm² in the zone 50 km and more from the coast) and overlap 45 to 50 % of it, at
   precision 0.41 to 0.49. Latitude, width, the second landmass and the land envelope add
   little. On Earth the separating quantity is crust type, which the planet lacks.
2. **The planet's plate model has no sea that no ridge made.** Its age is filled
   everywhere; 91.5 % of the sea lies on one of its ridge's two plates. What is left of
   the ridge-and-line definitions makes straight-edged shadow wedges in open ocean, not
   continental seas.
3. **No crust definition from ridges, trenches and the land envelope finds Earth's
   continental sea well enough to place shallow water.** Earth's "no age" is not
   continental crust: it holds the undated deep basins. The best definitions reach
   precision 0.67 against no age, and 0.34 when used to place shelf by distance from the
   predicted edge (0.70 on the true edge). On the planet both rules flood the enclosed
   low-latitude basins, which are deep, and 71 % of the shelf the crust rule adds lies on
   floor 2 km or deeper today.
4. **Earth's enclosed basins fall in two groups, and only latitude tells them apart.**
   At the cut `lab7c60`, 27 of 68 basins are shallow throughout and the rest are a
   continuum of deep basins with partial shelves. Mostly shallow basins are 9 of 32
   below 40° and 25 of 36 from 40° up (Fisher p = 0.001). Size, width, openness, enclosure and coast
   class do not move it.
5. **The planet's basins are Earth's in size and shape and not in depth or place.** 44 of
   55 lie below 40° (Earth 32 of 68), and they are deep today (median of the basin
   medians 891 m, Earth 200 m).
6. **A seeded draw, basin by basin, at Earth's frequency by latitude adds 4.4 Mkm² at the
   median (2.6 to 6.8 over 20 seeds).** It leaves S1 at 5.40 % at the median (4.90 to
   6.10), below its band in every seed, and about half the shelf it makes lies on floor
   deeper than 2 km today. FS1 and FS2 barely move. The largest step is 270 m/km.
7. **Widening the shelf-sea class by coast class adds 0.46 Mkm²** (0.13 % of the sea) and
   makes a 543 m/km step.
8. **What stays short is largely the drawn world's own coast.** It has 4,257 km of
   northern polar coast against Earth's 32,995 km and 54,682 km of shelf-sea coast against
   113,782 km. After the median draw plus the shelf-length change 5.3 Mkm² of shallow sea
   remains short of Earth's share.

## Decisions

Decisions taken on these results:

- **A rule per node is not adopted**, neither P3a's enclosure rule nor P3b's crust
  definitions. Reason: half of what enclosure selects is deep (the Mediterranean, Gulf of
  Mexico, Caribbean, South China, Banda and Japan seas, the Red Sea and the Arctic
  basin's edge); the planet's plate model has no sea that no ridge made; and no definition from
  ridges, trenches and the envelope finds Earth's continental sea well enough: beyond
  100 km of the coast the envelope `env600` has precision 0.595 and recall 0.369, the
  ridge-line definitions 0.35 (land on the line from the ridge) and 0.03 (a trench
  between), and as a depth rule from the predicted edge 0.34. On the planet both flood
  every enclosed basin.
- **Which enclosed basin is shallow is history the planet does not have.** So the owner
  can say it, and the default draws it:
  1. an authored sea area with the setting `shelf-sea`, `marginal-basin` or `deep-basin`
     ([ADR-0181](../../adr/0181-geology-recipe-version-3.md),
     [ADR-0182](../../adr/0182-the-sea-floor-takes-authored-profiles.md); in the product
     today);
  2. **the default for a basin nobody authored is a seeded draw, basin by basin, at Earth's
     frequency by latitude:** the cut `lab7c60`, a chance of 0.28 below 40° and 0.69 from
     40° up (9 of 32 and 25 of 36 basins), a drawn basin shallow throughout with Earth's
     shallow-basin depth profile, and a fall to the neighbouring floor on its open side.
     **This is in the product since relief v62** (section 9). It leaves S1
     below its band at the median, and about half of the shelf it makes lies on floor
     deeper than 2 km today; a drawn basin is shallow throughout, as Earth's shallow
     basins are (section 6).
- **The flat chance of 0.5 is not taken.** Latitude is the only basin measure that moves
  Earth's frequency, and the flat draw puts more shelf in the low latitudes (at 0–30°,
  1.26 % of the sea against 0.66 % under the latitude split). Caveats: Earth has few
  basins, the small Arctic channels are not independent of one another, and former ice
  could not be tested (no data on disk).
- **Shelf length by coast class is not adopted.** It adds 0.13 % of the sea, and its
  per-segment widening makes a step above the port's bound.
- **What stays short is the drawn world's coast, not a missing rule.** Its northern polar
  coast and its enclosed (shelf-sea class) coast are a fraction of Earth's; no default can
  supply them. This part of the shelf gate's miss is accepted for now.
- **Package 3's order becomes** enclosed basins by the seeded default first, then the
  provinces that carry the far sea at 200 to 3,000 m (continental fragments, ridge-born
  plateaus, hotspot tracks, arcs), each scored on its own. Package 4 is unchanged.

## Method

- **Earth:** depth and sea-floor age on the 3.6M mesh; the Caspian lies in the sea mask
  and stays in the tables. Coast
  classes (passive, active, shelf sea = no 3 km within 1,500 km, polar, unmeasured) are
  the scorecard measure's. Areas use a third of each adjacent triangle, rescaled to the
  sphere.
- **Planet:** the kept 3.2M ground of relief v56 with the floor recombined as of v59;
  nodes of a rule take 70 m, Earth's mean shelf-sea depth (71 m). The official gate values
  are reproduced exactly with these measures.
- **Enclosure** `enc500`, `enc1000` and `enc2000` is the share of 16 rays from a sea node
  that meet land within the radius; sea width is the narrowest sum of two opposite rays;
  `env R` is the land mask closed with radius R.
- **Basins:** the cut `lab7c60` is the sea with `enc1000 >= 0.7` and cores of at least
  60 km, taken as basins of at least 50,000 km²: 68 on Earth (22.0 Mkm²) and 55 on the
  planet (16.0 Mkm²).

## 1. Earth's shallow seas away from the margins (P3a)

Sea under 200 m whose nearest coast segment is classed shelf sea or polar: 13.15 Mkm²,
3.64 % of the sea. The top five seas hold 48.8 %, the top ten 65.9 % and the top twenty
74.7 %. A second measure, sea under 200 m more than 100 km from the coast, is 7.71 Mkm²
(2.13 %).

| # | Sea | km² | mean m | centre lat |
|---|---|---|---|---|
| 1 | East Siberian, Laptev, Chukchi and northern Bering shelves | 2,256,000 | 51 | 71.6 |
| 2 | Sunda shelf | 1,533,000 | 51 | 2.6 |
| 3 | Sahul (Arafura and Timor shelves, Gulf of Carpentaria) | 1,414,000 | 59 | -12.1 |
| 4 | East China and Yellow Seas | 682,000 | 67 | 32.1 |
| 5 | Hudson Bay | 538,000 | 108 | 59.2 |
| 6 | North Sea | 509,000 | 78 | 57.0 |
| 7 | Kara Sea | 495,000 | 76 | 75.6 |
| 8 | Patagonian shelf | 473,000 | 110 | -49.0 |
| 9 | Caspian Sea | 433,000 | 37 | 44.8 |
| 10 | Sea of Okhotsk, northern shelf | 333,000 | 116 | 58.0 |

## 2. What predicts them (P3a)

Information gain for "under 200 m", in bits, beyond 100 km of the coast:

| predictor | gain |
|---|---|
| no sea-floor age (Earth only) | 0.070 |
| enc1000 | 0.062 |
| sea width | 0.059 |
| coast distance | 0.050 |
| env600 | 0.042 |
| distance to the second landmass | 0.030 |
| \|latitude\| | 0.009 |
| size of the nearest landmass | 0.005 |
| trench on the way to land | 0.002 |

P(under 200 m) beyond 100 km of the coast, with the sea (Mkm²):

| group | sea | P |
|---|---|---|
| enc1000 0 | 176.7 | 0.001 |
| enc1000 0.25–0.5 | 47.1 | 0.035 |
| enc1000 0.5–0.75 | 17.0 | 0.193 |
| enc1000 0.75–1 | 6.3 | 0.373 |
| sea width under 600 km | 5.7 | 0.40 |
| inside env600 | 22.7 | 0.225 |
| trench on the way to land | 16.5 | 0.000 |
| no sea-floor age | 36.6 | 0.202 |
| age known | 286.6 | 0.001 |

Latitude multiplies P by 5 to 10 beyond 66° (0.107 and 0.117 against 0.012 to 0.041 below)
but adds little to enclosure, because the Arctic shelves are also enclosed. Earth's
missed polar area is 1.63 of 2.61 Mkm² north of 66°: wide passive margins (Siberian,
Barents, Kara) that reach 300 to 800 km from the coast.

The best rule is a lookup of enc1000 by coast distance (50 to 200 km from the coast, P at
least 0.379). Rules matched to Earth's area, with what each adds on the planet:

| rule | selected / real | recall | recall, shelf sea + polar | precision | planet adds Mkm² (% of sea) |
|---|---|---|---|---|---|
| enc1000 | 1.14 | .47 | .55 | .41 | 9.12 (2.63) |
| **enc1000 × coast** | **1.00** | **.45** | **.50** | **.45** | **8.19 (2.36)** |
| enc1000 × coast × lat | 1.11 | .52 | .58 | .47 | 8.33 (2.41) |
| enc1000 × width × coast | 1.00 | .47 | .54 | .47 | 8.57 (2.47) |
| enc2000 × width × lat | 1.02 | .50 | .59 | .49 | 6.98 (2.02) |
| env600 × coast | 1.36 | .50 | .55 | .37 | 8.80 (2.54) |
| width × coast | 1.10 | .46 | .52 | .42 | 9.34 (2.70) |
| d2 × coast | 1.02 | .38 | .39 | .38 | 5.82 (1.68) |

By region the chosen rule hits 1,912 and misses 866 thousand km² of shallow sea in
South-East Asia, Sunda and Sahul, but its false area (nodes 200 m or deeper) is 1,043 thousand km²
in the Gulf of Mexico and Caribbean against 434 hit, and 1,030 in the Mediterranean and
Black Sea against 120 hit. The false area lies in deep enclosed basins on oceanic or
thinned crust; the missed area is wide open shelves (Patagonia 758, the Siberian Arctic,
NW Australia, the Grand Banks, the Amazon shelf).

On the planet, with the selected nodes set to 70 m:

| gate | before | after | band |
|---|---|---|---|
| S1 shelf 0–200 m | 4.139 | **6.503** | 6.18–9.75 |
| FS1 far sea 200–3,000 m | 3.366 | 3.160 | 7.48–11.20 |
| FS2 far sea 5–6 km | 30.836 | 30.982 | 19.23–30.32 |
| far sea, Mkm² | 276.90 | 273.37 | |

Two thirds of the added area (1.73 of 2.36 points) is at \|lat\| under 30°, in the planet's
enclosed basins, which are 1.7 to 3.0 km deep now; by coast class 1.23 points lie on
passive coasts. The planet has 21 % less highly enclosed sea beyond 50 km than Earth
(10.3 against 13.1 Mkm² selected). Shelf seas fix S1 alone; FS1 falls because the new
shallow patches move the far sea's edge.

## 3. Crust definitions on Earth and on the planet (P3b)

**The planet's plate model.** Its sea-floor age is a distance over all mesh edges, land
included, from the nearest ridge node, filled everywhere. 18 plates, 12,204 ridge nodes.

| share of the planet's sea | value |
|---|---|
| on one of its ridge's two plates | 91.5 % |
| reachable from a ridge over sea-sea edges | 99.99 % |
| reachable when changing plate only at an opening boundary | 98.8 % |

The leftovers (a plate other than the ridge's pair, land on the straight line from the
ridge, long detours) make wedge-shaped shadows behind islands and plate sectors in open
ocean. Beyond 100 km of the coast the planet's sea (319.1 Mkm²) that no ridge made by any
of these is 46.5 Mkm² with 3 % under 200 m; the part of it that is enclosed is 12.5 Mkm²
with 9 % under 200 m and a mean depth of 3,003 m.

**Earth's "no age".** Beyond 100 km of the coast it is 36.62 Mkm², with 20.2 % under
200 m. It holds the undated deep basins: the boxes of the Mediterranean, Gulf of Mexico,
Caribbean, South China Sea basin, Sea of Japan and Banda and Celebes seas alone hold
4.2 Mkm² of no-age sea 1.9 to 3.5 km deep on average.

Candidate definitions against "no age" on Earth, beyond 100 km of the coast (ridge = age
under 20 Myr):

| candidate | selected Mkm² | recall | precision | share under 200 m |
|---|---|---|---|---|
| land on the line from the ridge | 22.9 | .222 | .354 | .154 |
| detour over water > 1.3 × straight | 1.9 | .036 | .712 | .338 |
| trench between | 27.4 | .024 | .032 | .007 |
| any of the three | 46.9 | .243 | .190 | .078 |
| env600 | 22.7 | .369 | .595 | .225 |
| any of the three, or env600 | 61.6 | .452 | .269 | .094 |
| any of the three ∩ enc1000 ≥ .5 | 10.9 | .194 | .651 | .321 |
| any of the three ∩ (enc1000 or env600) | 11.4 | .197 | .634 | .309 |

Beyond 50 km, `env600` alone has recall 0.445 and precision 0.667; the union with the
enclosed ridge-line part (K10) selects 37.3 Mkm² for an overlap of 24.1 with 49.6 Mkm² of
no age. Hudson Bay and the North Sea stay in under every definition; the Arctic shelves
fall out of every ridge-line definition (the Gakkel Ridge reaches them over open water).
The deep basins stay in where land surrounds them, and the South China, Japan and Banda
basins fall out only because their own young floor acts as a ridge.

**The depth of Earth's sea without an age, by distance from aged floor** (the true
continent–ocean edge; beyond 50 km of the coast):

| edge km | Mkm² | P(under 200 m) | median m |
|---|---|---|---|
| 0–50 | 6.91 | .039 | 2,911 |
| 50–100 | 8.37 | .071 | 2,381 |
| 100–150 | 6.88 | .124 | 1,880 |
| 150–200 | 4.77 | .151 | 1,555 |
| 200–300 | 6.31 | .212 | 949 |
| 300–400 | 4.42 | .312 | 539 |
| 400–600 | 5.17 | .437 | 301 |
| 600–800 | 2.53 | .653 | 87 |
| 800–1,200 | 3.18 | .831 | 61 |
| over 1,200 | 1.04 | .870 | 90 |

The shallow part's median depth is 71 m. The rule that follows is shelf at 69 m where the
block's edge lies at least 600 km behind, a ramp from today's floor over 400 to 600 km,
nothing nearer. With Earth's true edge it calls 8.9 Mkm² shelf at precision 0.70 and
recalls 48 % of the shallow sea beyond 50 km. With the edge of a geometric selection (K10)
it calls 18.8 Mkm² at precision 0.34 (recall 0.49): P stays at 0.11 to 0.40 at every
distance, because the selection holds the deep basins and its edge is not the
continent's.

**On the planet** (crust P5 = env600 ∪ (the ridge-line leftovers ∩ enclosed), 24.4 Mkm²
beyond 50 km; the edge rule at 600 km with a 400 to 600 km ramp):

| gate | before | after | band |
|---|---|---|---|
| S1 shelf 0–200 m | 4.139 | 5.657 | 6.18–9.75 |
| FS1 far sea 200–3,000 m | 3.366 | 3.310 | 7.48–11.20 |
| FS2 far sea 5–6 km | 30.836 | 30.883 | 19.23–30.32 |
| far sea, Mkm² | 276.90 | 275.31 | |

It adds 5.26 Mkm² (1.52 % of the sea): 77 % at \|lat\| under 30° and 64 % beside passive
coasts, on floor that is 0.62 Mkm² 200–1,000 m, 0.89 Mkm² 1–2 km, 1.37 Mkm² 2–3 km, 1.18
Mkm² 3–4 km and 1.21 Mkm² deeper than 4 km today (71 % deeper than 2 km). The largest step
against the neighbouring floor is 1,127 m/km (p99 154), against 362 (p99 94) at the same
nodes before. The planet's selected sea is 2.3 to 3.4 km deep at the median at every
distance from its predicted edge (P under 200 m 0.05 to 0.16): its "no ridge" seas are deep
basins, unlike Earth's continental seas at the same distance. Earth's median depth by
predicted edge used as a cap adds no shallow sea (3,150 m at the edge to 674 m beyond
800 km), moves FS1 to 4.59 % and FS2 to 30.54 % and makes steps of 1,093 m/km.

## 4. Earth's enclosed basins one by one (P3c)

At `lab7c60` Earth has 68 basins (22.0 Mkm²). The share of a basin shallower than 200 m
runs in 0.1 bins (edges 0 to 1) 6, 9, 7, 6, 6, 3, 3, 1, 6 and 21 basins (1.10, 6.29, 1.19,
2.78, 0.52, 1.17, 0.41, 0.07, 4.71 and 3.79 Mkm²): one tight group shallow throughout (27
basins at 0.8 or more) and a continuum of deeper basins with partial shelves. 34 of 68
basins (46 % of the area) are mostly shallow. Examples, with the share under 200 m and the
median depth: the Sunda shelf 0.85 and 49 m; Arafura, Timor and Carpentaria 0.89 and 55 m;
Hudson Bay 0.97 and 109 m; the North Sea 0.95 and 55 m; the Yellow Sea and northern East
China Sea 1.00 and 45 m; the Baltic 1.00 and 43 m; the Persian Gulf 1.00 and 32 m; against
the Gulf of Mexico 0.36 and 1,196 m; the eastern Mediterranean 0.15 and 1,835 m; the
Caribbean 0.18 and 2,269 m; the Sea of Japan 0.20 and 1,550 m; the Banda Sea 0.11 and
2,744 m; the Celebes Sea 0.10 and 4,256 m.

**Frequency by latitude** (shallow = mostly shallow, 34 of 68):

| latitude | basins | shallow | chance |
|---|---|---|---|
| below 40° | 32 | 9 | 0.28 |
| 40° and above | 36 | 25 | 0.69 |

Fisher p = 0.001. Size, width, openness, enclosure and coast class do not move the
frequency. Caveats: 68 basins, small Arctic channels that are not independent of one
another, and former ice could not be tested.

- **Shallow basins' depth by coast distance** (median, m): 0–25 km 21, 25–50 45, 50–100
  58, 100–150 67, 150–200 74, 200–300 99.
- **The open side:** the neighbouring floor is reached at L90 p25 / p50 / p75 =
  338 / 436 / 474 km (18 basins).
- **Deep basins have narrower shelves** than ordinary margins of their class (p50): passive
  18.8 km against 31.2 km, shelf sea 31.2 km against 68.8 km, active 6.2 km against
  18.8 km.

## 5. The planet's basins against Earth's (P3c)

The same cut: 55 basins, 16.0 Mkm².

| measure | Earth | planet |
|---|---|---|
| basins | 68 | 55 |
| below 40° | 32 | 44 |
| at or above 66° | 14 | 2 |
| median of the basins' median depths, m | 200 | 891 |
| median p90, m | 540 | 2,963 |
| basins with a median of 2,000 m or more | 7 (2.89 Mkm²) | 11 (6.69 Mkm²) |
| mostly shallow today | 34 (46 % of the area) | 14 (23 %) |
| basins with a share of 0.8 or more | 27 | 7 |
| median area, thousand km² | 134 | 182 |
| median width, km | 280 | 260 |
| greatest coast distance, km | 172 | 177 |
| openness | 0.30 | 0.28 |

Size, width, coast distance and openness are like Earth's. The depth and the place are
not: the planet has no tight shallow group, and most of its basins are 10 to 30 % shelf
around a deep middle.

## 6. The seeded default (P3c)

A basin drawn shallow takes Earth's shallow-basin profile (21 / 45 / 58 / 67 / 74 / 99 m
at 12.5 to 250 km, held beyond) wherever that is shallower than today, and its open side
falls linearly to today's floor over 436 km. Over 20 seeds:

| default | added Mkm² (min / median / max) | % of the sea | S1 % | FS1 % | FS2 % | far sea Mkm² |
|---|---|---|---|---|---|---|
| chance 0.28 below 40°, 0.69 from 40° up | 2.62 / 4.36 / 6.80 | 0.76 / 1.26 / 1.96 | 4.90 / 5.40 / 6.10 | 3.39 / 3.45 / 3.53 | 30.73 / 30.77 / 30.83 | 275.2 / 275.8 / 276.4 |
| flat chance 0.5 | 4.42 / 6.16 / 7.89 | 1.27 / 1.78 / 2.28 | 5.41 / 5.92 / 6.42 | 3.44 / 3.47 / 3.57 | 30.69 / 30.75 / 30.83 | 274.9 / 275.7 / 276.2 |

The expected yield is 4.55 Mkm² under the latitude split and 6.36 under 0.5. 16 to 24 of
55 basins are drawn under the latitude split, 23 to 34 under 0.5.

- **Under the latitude split S1 stays below its band in every seed** (6.10 at most against
  6.18). FS1 stays at 3.4 to 3.5 %, far from 7.48, and FS2 barely moves.
- **About half of the new shelf is on floor deeper than 2 km today** (seed medians, Mkm²:
  200–1,000 m 1.23, 1–2 km 0.84, 2–3 km 0.84, over 3 km 1.23 under the latitude split;
  1.74, 1.22, 1.58 and 1.58 under 0.5). A drawn basin is shallow throughout, as Earth's
  shallow basins are; the planet's basins are deep today, so a draw turns deep floor into
  shelf.
- **By \|lat\|, seed medians (% of the sea):** under the latitude split 0.66 at 0–30°, 0.35
  at 30–55°, 0.15 at 55–66° and 0.10 beyond; under 0.5, 1.26, 0.34, 0.08 and 0.08.
- **Steps:** at the changed nodes the p99 is about 62 m/km after a draw against 107 before,
  and the largest over all seeds 269.7 m/km against 361.7 before, under the bound of
  412. The draw smooths the floor it touches.

## 7. Shelf length by coast class (P3c)

Width of the 200 m shelf by coast class (p25 / p50 / p75 km, with coast length):

| class | Earth | Earth coast km | planet | planet coast km | Earth / planet median |
|---|---|---|---|---|---|
| passive | 6.2 / 31.2 / 56.2 | 141,719 | 18.8 / 31.2 / 68.8 | 152,834 | 1.00 |
| active | 6.2 / 12.5 / 18.8 | 17,521 | 18.8 / 18.8 / 31.2 | 3,579 | 0.66 |
| shelf sea | 31.2 / 93.8 / 168.8 (34 % censored) | 113,782 | 31.2 / 68.8 / 131.2 (16 % censored) | 54,682 | 1.36 |
| polar north | 18.8 / 56.2 / 131.2 (24 % censored) | 32,995 | 81.2 / 106.2 / 143.8 | 4,257 | 0.53 |
| polar south | 6.2 / 6.2 / 6.2 | 17,724 | 18.8 / 18.8 / 31.2 | 13,210 | 0.33 |

Only the shelf-sea class is narrower on the planet (ratio 1.36). The
planet's polar shelves are already wider and its passive coasts match. Widening the
355 shelf-sea segments adds 0.462 Mkm² (0.133 % of the sea): S1
4.139 → 4.273, FS1 3.366 → 3.325, FS2 30.836 → 30.858, far sea 276.90 → 276.69 Mkm². Its
p99 step is 104.8 m/km (83.0 before) and its largest 542.9 m/km (269.8 before), over the
bound; each segment is widened alone, so seams between widened and unchanged segments are
the likely cause, which was not verified. Earth's shelf-sea median is a lower bound
(34 % censored), so the gain is one too. With the median latitude-split draw on top: S1
5.560, FS1 3.436, FS2 30.752, far sea 275.31 Mkm².

## 8. What stays short, by cause

Shallow sea in Mkm² short of Earth's share of the sea. The rows are disjoint; the first
three cover the sea 50 km and more from the coast, the last the strip within 50 km.

| cause | today | shelf by class | median draw | draw and shelf |
|---|---|---|---|---|
| polar (\|lat\| 60° and over) | 2.65 | 2.64 | 1.93 | 1.93 |
| enclosed below 60° (enc1000 ≥ 0.5 or env600) | 4.66 | 4.36 | 1.98 | 1.70 |
| open below 60° | 0.38 | 0.35 | 0.38 | 0.35 |
| within 50 km of the coast | 2.50 | 2.38 | 1.37 | 1.29 |
| total | 10.19 | 9.73 | 5.66 | 5.27 |

- **Polar, 1.93 Mkm²:** the drawn world's shorter polar coast (4,257 km of northern polar
  coast against 32,995 km; 2 basins at 66° and above against 14). Its polar shelves are
  already wider than Earth's, so no shelf-length rule makes up the difference.
- **Enclosed below 60°, 1.70 Mkm²:** partly the drawn world's shorter enclosed coast
  (54,682 km of shelf-sea coast against 113,782 km) and partly the draw. The split could
  not be determined.
- **Open shelves below 60°, 0.35 Mkm²:** wide shelves (Patagonia, NW Australia, the Grand
  Banks) that enclosure does not reach.
- **Fragments and islands:** P3a's coast comparison counts about 1.9 Mkm² of shallow sea
  from the island coast the planet lacks; no class in the P3c scripts marks islands.
- **The far sea at 200–3,000 m** (FS1) needs about 20.4 Mkm² for 7.48 % of 273 Mkm²; with
  the P3a rule that leaves about 11.8 Mkm² of plateaus, fragments, arcs and rises. FS2
  needs about 1.8 Mkm² (0.66 points of the far sea) of 5 to 6 km floor to leave its band.

## 9. The default in the product (relief v62)

The seeded default of section 6 is built: relief `sphere-mesh-stream-power-v62`, the
module `planet_sea_basins.py` called at the end of `authored_ocean_floor`. The rule is
the prototype's, with these points as built:

- **Basins.** A sea node is enclosed where at least 0.7 of 16 rays meet land within
  1,000 km (rays sampled every 20 km on a 10 km land raster, from a 50 km lattice).
  Cores are enclosed sea at least 60 km from the coast; each connected core is one basin
  with the enclosed sea nearest to it through enclosed sea, measured in metres (the
  prototype counted hops). Basins under 50,000 km² are not drawn. The product finds 56
  basins on 16.29 Mkm² (prototype 55 on 16.0).
- **The draw.** Shallow with chance 0.28 where the basin's area-weighted centre lies
  below 40° of latitude, 0.69 from 40° up. It is keyed by the `planet.sea-floor` stage
  seed, a stream number of its own and the cell of a 300 km cubic grid that holds the
  centre. It does not depend on the basins' order or labels, and the same world at
  another node count keeps a basin's draw unless its centre crosses a cell. Two basins
  whose centres share a cell share one number, which is rare from 50,000 km² up. There
  is no new stage identifier.
- **The floor.** A drawn basin takes Earth's shallow-basin depth by coast distance where
  that is shallower (21, 45, 58, 67, 74, 99 m at 12.5, 37.5, 75, 125, 175, 250 km, held
  beyond). Outside it, through water, the floor falls linearly from the basin's median
  depth at its opening to the floor already there, 90 % of the way at 436 km (Earth's
  measure; all the way at 484 km). A node takes the nearest drawn basin's fall, and the
  fall only makes the floor shallower. A basin not drawn that lies beside a drawn one is
  reached by that fall; beyond it, and everywhere else, a basin not drawn keeps its floor
  node for node.
- **Authored sea areas win.** Where an authored sea area has a setting other than
  `automatic`, changed nodes are blended back to the floor they had by the area's
  weight. Land is byte-identical.

Where it differs from the prototype: the open side reaches 90 %, not 100 %, at 436 km;
basins are joined to their cores by metres, not hops; a node in two basins' falls takes
the nearest basin's, where the prototype took the shallowest of all; the draw's key is
the seed, the stream and the centre's cell, not the basin's label.

On the kept 3.2M ground of the private drawn world, with the product's floor recombined
(20 seeds; min / median / max):

| | before (v61) | build's own seed | product, 20 seeds | prototype, 20 seeds |
|---|---|---|---|---|
| shallow added (Mkm²) | – | 5.74 | 3.02 / 4.47 / 5.77 | 2.62 / 4.36 / 6.80 |
| S1 (%) | 4.139 | 5.796 | 5.01 / 5.43 / 5.80 | 4.90 / 5.40 / 6.10 |
| FS1 (%) | 3.366 | 3.510 | 3.49 / 3.57 / 3.69 | 3.39 / 3.45 / 3.53 |
| FS2 (%) | 30.836 | 30.804 | 30.67 / 30.74 / 30.80 | 30.73 / 30.77 / 30.83 |
| far sea (Mkm²) | 276.90 | 275.82 | 275.49 / 275.89 / 276.35 | 275.2 / 275.8 / 276.4 |

The product's floor equals the draw applied to the floor without it. The shelf gate's
band (6.18 to 9.75 %) is still not reached in any seed; what stays short is the drawn
world's coast ([accepted for now](../../strategy/accepted-for-now.md), 3.6).

- **FS1 stands about 0.1 point above the prototype's** because the open side reaches
  90 %, not 100 %, at 436 km. One-at-a-time variants over six seeds (the build's own
  seed and seeds 0 to 4): open side at 100 %, FS1 median 3.497 against 3.570; joining by
  hops 3.561; the shallowest of all falls instead of the nearest, identical (no node lies
  in two falls here).
- **Steps.** At changed nodes the 99th percentile is 57 to 67 m/km after against 97 to
  113 before. The largest is 512.8 m/km (514.8 before the draw; bound 412) and is the
  floor's own: the flank of a small shallow patch 436 km from land at −62.1°, 36.4° (11
  nodes shallower than 1,000 m within 60 km, down to 20 m), lessened by the draw, not
  made by it. It is not one of the plate-frame edges
  [ADR-0189](../../adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md) names. The
  next is 341.4 m/km (386.7 before). In 12 of the 20 seeds the largest is 177 to
  341 m/km (339 to 387 before). What makes the patch is not determined.
- **Cost.** 4.5 s at 200k nodes (58 basins, 21 drawn, 0.81 GiB). At 3.2M the sea floor
  takes 49.6 s against 40.7 s, 8.9 s more.
- **Small builds.** The pinned sea-floor example moved (17 of its 54 enclosed basins
  drawn, 137 of 8,384 sea nodes changed; land equal). The landform example holds no basin
  and did not move.

**On the builds themselves.** Relief v62 is built at 3.2M nodes on both seeds of the
private drawn world, 7.7 min and 6.75 GiB each
([report](../relief/2026-12-04-relief-v62-at-3.2m-nodes.md)), beside the last builds of v56.

| | v56 main / 1337 | v62 main / 1337 | band |
|---|---|---|---|
| S1 shelf (%) | 7.52 / 7.59 | 5.89 / 4.69 | 6.18–9.75 |
| FS1 far sea at 200–3,000 m (%) | 6.29 / 6.12 | 3.34 / 3.54 | 7.48–11.20 |
| FS2 far sea at 5–6 km (%) | 31.05 / 38.05 | 31.11 / 31.26 | 19.2–30.3 |
| far sea (M km²) | 263.8 / 263.6 | 264.3 / 266.5 | – |

- **Basins.** The builds find 56 (main) and 58 (1337) enclosed basins and draw 22 and 17,
  which stand 100 % under 200 m (the same basins on v56: 54 to 63 %). The drawn shallow
  area is 7.83 and 4.43 M km².
- **The gates stay out of their bands,** as the plate-frame floor recombined on the v56
  ground did: on main S1 is 5.892 against 5.796 recombined, FS1 3.344 against 3.510,
  FS2 31.107 against 30.804. The fall of S1 and FS1 from v56 to v62 is the plate-frame
  floor's (v57, v59), since the v56 builds carry the floor from before the plate frame. The
  largest step on main is the same 512.8 m/km at the same place; on 1337 363.3 m/km at
  −62.74°, 15.43°, and one island gives the largest step inside a drawn basin there,
  195.7 m/km.
- **The far-sea area differs by volcanism.** It is 264.28 M km² on the main build against
  275.82 recombined, with the same gates function. The build's floor holds volcanic
  islands (about 1,700 sea-mask nodes above sea level on main, 2,300 on 1337). A later
  check ([ridge-born plateaus report](2026-12-04-ridge-born-plateaus.md#the-far-seas-difference-explained)) put the
  volcanism stage's 1,716 islands and 2,297 submerged tops shallower than 200 m into the
  recombined floor and took 275.82 to 264.28 exactly (islands alone 266.70, tops alone
  269.36); the far sea counts sea at least 200 km from land or from sea shallower than
  200 m.

## Not determined

- Former ice as a predictor of shelf seas (no data on disk, no downloads).
- Why the Baltic is in neither of P3a's lists of Earth's shallow seas (it is in the basin
  table, with share 1.00).
- Earth's true continental crust: no crustal-type data was used (CRUST1.0 would give it;
  nothing was downloaded). "No age" mixes continental shelves with undated oceanic basins.
- How the drawn world's enclosed shortfall splits between its shorter coast and the draw.
- Whether blending widened and unchanged shelf segments removes the 543 m/km step of the
  shelf-length change.
- A crust field of the planet's own: a continent–ocean boundary drawn from the plate
  history (a continental block with a stretched margin set per coast), after which Earth's
  edge rule would apply with precision 0.70. Not attempted.
- A few of P3a's coast-class figures differ from P3c's for the same measure; see below.
- What makes the shallow patch at −62.1°, 36.4°, 436 km from land, whose flank holds the
  floor's largest step (512.8 m/km).

## Differences between the notes

- **Unmeasured coast:** P3a gives Earth 280,200 km and planet 200,400 km; P3c gives
  270,772 and 194,247 km. This report uses P3c's in section 7 and does not restate P3a's.
  Shelf-sea and polar coast agree (P3a 113,800 / 54,700 and 50,700 / 17,500 km; P3c
  113,782 / 54,682 and 32,995 + 17,724 / 4,257 + 13,210 km).
- **The shortfall by cause:** P3a counts it by coast class (shelf sea 5.1 + 1.3, polar
  2.2 + 0.5, unmeasured 1.9 Mkm²); P3b and P3c count it by group (polar 2.65, enclosed
  4.66, open 0.38 Mkm² today). This report uses the group count in section 8.

## Reproduce

From the repository root, with the frozen copy of commit `c067ed2` for P3b and P3c
(`PYTHONPATH` as a `C:/` path to its `src`); `G` is
`.venv/Scripts/python.exe tools/heavy.py --timeout T --memory M -- .venv/Scripts/python.exe`
(P3a: `--timeout 8 --memory 5`; P3b: 6 and 6; P3c: 6 and 4), `N` is `S`.

~~~text
# P3a: each run under 1.5 min, peak 0.9 to 2.0 GiB
$G $N/p3a_pred.py earth
$G $N/p3a_pred.py planet artifacts/aethelara/planet-3200k-v56-rift $N/p2-cand.npz
$G $N/p3a_anal.py seas       # -> p3a-seas.json
$G $N/p3a_anal.py tables     # -> p3a-tables.json
$G $N/p3a_anal.py rules 70   # -> p3a-rules.json
$G $N/p3a_fit.py 70 "enc1000 x coast_km" "enc1000"   # -> p3a-fit.json

# P3b: needs p3a-pred-earth.npz and p3a-pred-planet.npz
$G $N/p3b_plates.py artifacts/aethelara/planet-3200k-v56-rift $N/p2-cand.npz  # 0.4 min, 3.2 GiB
$G $N/p3b_anal.py describe   # 0.2 min, 1.4 GiB -> p3b-describe.json
$G $N/p3b_depth.py P5        # 0.2 min, 1.8 GiB -> p3b-depth-P5.json
$G $N/p3b_edge.py 600        # 0.1 min, 1.6 GiB -> p3b-edge-600.json

# P3c
$G $N/p3c_cut.py earth                          # 0.2 min, 1.4 GiB
$G $N/p3c_earth.py lab7c60                      # 0.2 min, 2.4 GiB
$G $N/p3c_cut.py planet                         # 0.1 min, 1.3 GiB
$G $N/p3c_planet.py lab7c60 lat:0.28,0.69,40    # 0.4 min, 1.7 GiB
$G $N/p3c_planet.py lab7c60 0.5                 # 0.4 min, 1.7 GiB
$G $N/p3c_shelf.py $N/p3c-draw-lat0.28_0.69_40-median.npy   # 0.2 min, 1.3 GiB

# The product (relief v62) on the working tree, on the kept 3.2M ground
$G $N/p3d_floor.py time artifacts/aethelara/planet-3200k-v56-rift   # the stage's parts
$G $N/p3d_floor.py run artifacts/aethelara/planet-3200k-v56-rift    # 3.2 min, 4.17 GiB, 20 seeds
$G $N/p3d_floor.py sheet artifacts/aethelara/planet-3200k-v56-rift  # under 1 min, about 1 GiB
$G $N/p3e_small.py                                                  # the synthetic fast build
$G $N/p3e_step.py artifacts/aethelara/planet-3200k-v56-rift         # about 1.5 GiB
$G $N/p3e_fs1.py                                                    # 3.0 min, 2.36 GiB
~~~

The planet's ground is `artifacts/aethelara/planet-3200k-v56-rift` with the recombined v59
floor `p2-cand.npz` for P3a to P3c; the product's runs build the floor themselves. The sheets that show the draws and the crust classes are private to
the machine and are not part of the results.
