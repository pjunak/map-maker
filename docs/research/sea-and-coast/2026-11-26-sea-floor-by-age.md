# Sea floor by age — 2026-11-26 (revised 2026-12-01)

Catalog entry: D21 in the [decision catalog](../../decisions/sea-and-coast.md).
Decision: [ADR-0186](../../adr/0186-the-sea-floor-follows-earths-depth-by-age.md) (relief
`sphere-mesh-stream-power-v57`).

## Question

The planet's open sea was too deep: on the 3.2M builds of relief v56, 30.1 and 24.3 % of
the sea lay at 5–6 km (seeds 1337 and 20261006) against Earth's 20.2 %, and 200–3,000 m
water beyond the margins was short. Is the planet too deep at a given plate age, or does it
hold old floor where Earth's is young? How should the first tens of kilometres past the
shelf edge fall? And does the built relief reproduce what the trials on saved floors
promised?

## Gates, fixed before fitting

Coastline-independent, so that Aethelara's shorter margin (16.4 % of its sea within 200 km
of a shelf edge against Earth's 20.8 %) does not count against the generator. *Past the
shelf edge* is the great-circle distance to the nearest node that is land or sea shallower
than 200 m; the *far sea* lies at least 200 km past it (Earth 71.8 % of the sea, Aethelara
76.1 %). Bands follow the scorecard: [min − 0.1 E, max + 0.1 E] over Earth whole and with
the Atlantic, Indian and Pacific Oceans left out in turn. S1–S9 are the scorecard's FS1–FS9
([ADR-0180](../../adr/0180-accept-the-planet-against-an-earth-scorecard.md)).

| Gate | Earth | Band |
|---|---:|---|
| S1 200–3,000 m share of the far sea | 8.53 % | 7.48–11.20 % |
| S2 5–6 km share of the far sea | 26.2 % | 19.2–30.3 % |
| S3 4–5 km share of the far sea | 39.4 % | 34.6–45.5 %, and at most 2 points above the seed's v56 value |
| S4–S8 median depth at 0–25 / 25–50 / 50–75 / 100–150 / 300–500 km past the edge | 471 / 1,532 / 2,419 / 3,459 / 4,336 m | 343–521 / 1,067–1,708 / 1,791–2,701 / 2,787–3,838 / 3,844–4,790 m |
| S9 p10 / p50 / p90 at 800–1,200 km past the edge | 3,354 / 4,619 / 5,494 m | 2,884–3,741 / 4,107–5,122 / 4,819–6,090 m |
| S10 seas behind openings narrower than 400 km: median shallower than the ocean core by | 2.0 km | at least 1.0 km |
| S11 (informational) far-sea depth by plate age, bands of at least 1 % of the far sea | | median within 300 m, p10 and p90 within 400 m |

## Earth

**Data.** Sea-floor age: Seton et al. (2020), *A global data set of present-day oceanic
crustal age and seafloor spreading parameters*, G³, doi:10.1029/2020GC009214; file
`age.2020.1.GTS2012.6m.nc` from
https://www.earthbyte.org/webdav/ftp/earthbyte/agegrid/2020/Grids/ (8,068,550 bytes,
SHA-256 `3abeed4f6e9bfe9332ac6b5dff4c4f19c8a6374528a185f87e677db8152ba39e`, fetched
2026-11-25). NetCDF-4, 1,801 × 3,601 nodes at 6′, age in Myr. The README states no
licence; the EarthByte dataset page is under CC BY 4.0 and calls the grids freely
available. The file was read once into plain arrays and deleted after conversion.
Depths: ETOPO 2022 on the 3.6M Earth mesh
([continental slope](2026-11-18-continental-slope-and-rise.md)). Ages go to each mesh
node from the nearest grid node.

**The age–area distribution.** Earth's far sea, with an age on 96.1 % of it: 26.7 / 21.5 /
20.1 / 18.3 / 13.5 % at 0–25 / 25–50 / 50–80 / 80–120 / > 120 Myr, mean 61.4 Myr. Seed 1337:
24.7 / 23.4 / 23.1 / 18.0 / 10.8 %, mean 60.0 Myr. Seed 20261006: 28.0 / 26.5 / 24.0 / 16.4 /
5.1 %, mean 51.7 Myr. The rest of Earth's far sea (3.9 %, without an age: continental
fragments and plateaus) has a median depth of 2,635 m; the v56 planet had no such ground.

**Depth by age, far sea** (m; Earth p10 / p50 / p90 against the v56 planet's median):

| Age (Myr) | Earth p10 | Earth p50 | Earth p90 | GDH1 | Seed 1337 p50 | Seed 20261006 p50 |
|---|---:|---:|---:|---:|---:|---:|
| 0–5 | 2,558 | 3,115 | 3,584 | 3,177 | 2,974 | 2,967 |
| 10–20 | 3,221 | 3,805 | 4,255 | 4,014 | 3,839 | 3,855 |
| 30–40 | 3,657 | 4,426 | 4,905 | 4,716 | 4,608 | 4,635 |
| 50–60 | 3,856 | 4,840 | 5,362 | 5,115 | 5,019 | 5,013 |
| 70–80 | 3,883 | 4,977 | 5,553 | 5,344 | 5,267 | 5,216 |
| 90–100 | 4,010 | 5,122 | 5,743 | 5,475 | 5,370 | 5,380 |
| 100–120 | 3,785 | 5,063 | 5,668 | 5,535 | 5,429 | 5,419 |
| 120–140 | 3,504 | 5,004 | 5,686 | 5,584 | 5,445 | 5,255 |
| 140–160 | 3,193 | 5,025 | 5,962 | 5,613 | 5,522 | 5,158 |

- **The planet was too deep at a given age,** increasingly with age (seed 1337): +0.14 km at
  20–30 Myr, about +0.2 km at 40–70 Myr, +0.3 km at 70–100 Myr and +0.4–0.5 km beyond
  100 Myr. Earth's median stops deepening near 5.0–5.1 km after about 80 Myr; GDH1 and the
  planet went on to 5.4–5.6 km.
- **Earth's spread is wide and skewed shallow.** About each band's median, Earth's p10 lies
  560–630 m shallower on young floor and 1,000–1,500 m shallower on floor older than
  50 Myr; its p90 lies 430–680 m deeper. The planet's p90 lay only 100–270 m below its
  median.

So the planet was too deep for its age; where the old floor lies is not the cause.

## Trials on saved floors

On the saved floors of both 3.2M v56 builds: the terms of the floor were saved per node, a
variant's floor is the saved floor plus (variant − v56), so delta shelves and seamounts
stay as built (recombining the v56 terms reproduced the v56 floor to 1e-12 m).

1. **Upper slope.** 200 km, spread 4.0 and a 30 km shortest length (from 125 km, 5.3 and
   15 km) bring S4 from 599 and 638 m to 494 and 509 m and keep S5–S8 in band; 250 km
   leaves S6 at 1,756–1,763 m on seed 1337.
2. **Curve alone.** Fitted to Earth's far-sea medians it meets them within ±40 m to
   120 Myr but piles the floor into 4–5 km (S3 45.8 and 50.2 %): the planet's spread is
   too narrow.
3. **Spread.** A symmetric field of 1,000–2,000 km features shifted band medians by up to
   400 m, as its few patches correlate with age; a field of about 500 km features centred to
   zero median in each age band does not. A symmetric spread put 2–4 % of the sea deeper
   than 6 km; halving its deep side keeps that at 1–2 %. The curve was refitted twice with
   the spread in place (least squares on 15 far-sea age bands weighted by Earth's area
   share, target = Earth's median − the planet's median of (composed floor − curve), both
   seeds averaged; band rms 97 m).
4. **Plateaus** over 1 % of the sea bring S1 to Earth's value; at 2 % or more S1 leaves its
   band.
5. **Basins.** On seed 1337, S10 was 871 m without basins; seas behind openings at
   2,000 / 2,500 / 3,000 m gave 1,656 / 1,156 / 871 m, back-arc basins alone at 3,000 or
   3,500 m 818–822 m, and both together (2,500 and 3,500 m) 1,107 m. Earth's seas behind
   such openings have a median of 2,401 m, so 2,500 m is chosen over 2,000 m.

## The built relief

Relief v57 is checked on Aethelara for both seeds. The figures under *Built on
2026-12-03* come from real v57 builds at 800,000 nodes and the four-shores example at
400,000 nodes. The sections after it come from estimates: the saved v56 floor of each
build plus the change of the composed floor (v57 minus v56, both on the build's own mesh,
with the build's own sea seed), so delta shelves and seamounts stay as built. Those
estimates were made with the earlier plateau outlines (unions of round lobes with flat
tops), before plateaus became chains of domes; on 800,000 nodes such an estimate and a
real build agreed within 0.01 point and 11 m on every gate in the first round.

### Built on 2026-12-03

**No 3.2M-node build of v57 exists.** The scorecard is judged on 3.2M builds, so the sea
gates are not confirmed for v57 at the size they are judged at. The 800,000-node results
below are an indication only.

Aethelara at 800,000 nodes, `--volcanic-islands --maps relief`, scored with
`w15_score.py` (S1–S11 as fixed above):

| Gate | Band | 1337 | 20261006 |
|---|---|---:|---:|
| S1 200–3,000 m, far sea | 7.48–11.20 % | 8.65 | 9.04 |
| S2 5–6 km | 19.2–30.3 % | 26.63 | 24.48 |
| S3 4–5 km | 34.6–45.5 % | 37.77 | 38.48 |
| S4 0–25 km | 343–521 m | 432 | 444 |
| S5 25–50 km | 1,067–1,708 m | **934** | **995** |
| S6 50–75 km | 1,791–2,701 m | **1,787** | 1,998 |
| S7 100–150 km | 2,787–3,838 m | 2,870 | 2,984 |
| S8 300–500 km | 3,844–4,790 m | 4,093 | 3,934 |
| S9 p10 / p50 / p90 at 800–1,200 km | 2,884–3,741 / 4,107–5,122 / 4,819–6,090 m | 3,323 / 4,602 / 5,591 | 3,352 / 4,513 / 5,507 |
| S10 behind openings | ≥ 1,000 m | 1,589 | 1,747 |
| S11 worst median (informational) | ≤ 300 m | 119 | **353** |
| S11 worst p10 (informational) | ≤ 400 m | **409** | **470** |
| S11 worst p90 (informational) | ≤ 400 m | 214 | 256 |
| Deeper than 6 km | Earth 0.9 % | 1.49 | 1.00 |
| Mean depth | Earth 3,698 m | 3,753 | 3,708 |
| Raised by plateaus | | 1.17 % | 1.24 % |

Seed 1337 fails S5 by 133 m and S6 by 4 m; seed 20261006 fails S5 by 72 m. These
near-margin medians lie 350–400 m shallower at 800,000 nodes than at 3.2M, as on v56
(see Mesh), and the 3.2M estimates below pass them; the v56 builds at 800,000 nodes
still passed S5 (1,183 and 1,295 m), so it is v57's shallower near-margin floor that
takes these gates out of band at that mesh. S11 is informational: seed
20261006's median misses at 140–160 Myr (353 m shallower than Earth's; 120–140 Myr is
173 m shallower), and both seeds' worst p10 lies just past 400 m (seed 1337 at
20–30 Myr). Totals: sea at 200–3,000 m 16.3 and 16.5 %, at 5–6 km 21.5 and 19.4 %.
Against the design's 800,000-node estimates for the final code, the shares moved by up
to 1.8 points and S4–S9 by up to 405 m (S5 on seed 20261006); S10 rose by 482 and 304 m.

**Plateaus**, measured on the 800,000-node builds as Earth's are below
(`w15_plateau_shape.py`; a chain can show as several outlines):

| Measure | Earth (8) range | 1337 (5) median, range | 20261006 (11) median, range |
|---|---|---|---|
| Outline area / convex-hull area | 0.39–0.80 | 0.52, 0.41–0.91 | 0.72, 0.55–0.97 |
| Perimeter / a circle's | 2.0–9.2 | 2.38, 1.49–2.99 | 1.90, 1.31–3.39 |
| Flank, 20–80 % of the rise | 21–185 km | 123, 83–152 km | 136, 64–235 km |
| Relief on top, p10–p90 | 590–2,220 m | 1,360, 919–1,954 m | 1,180, 394–2,448 m |
| Equivalent radius | 200–909 km | 620, 351–705 km | 628, 159–837 km |

Flanks and tops mostly fall in Earth's ranges; outlines do not. One of seed 1337's five
outlines and four of seed 20261006's eleven are more solid than Earth's most solid, and
two and seven have a shorter perimeter than Earth's shortest: the domes read as round,
smooth patches. The owner compared the outlines with Earth's on 2026-12-02 and found them
not close. They stay as built; the look of the sea floor is taken up by the plate-frame
prototype ([report](2026-12-03-sea-floor-in-the-plate-frame.md)), whose port replaces
this version's plateau and margin terms.

**Land.** Compared node by node with the v56 build of the same seed (`w15_land.py`): the
land mask and every land node's height, water surface, discharge, rain, temperature,
runoff, ice, coast distance, lake and receiver are unchanged on both seeds (187,315 and
187,299 land nodes). 92.7 and 92.8 % of sea nodes change depth (median 275 m where they
change). Volcanic island nodes go from 634 to 626 and from 505 to 488, with the same
volcanoes (1,826 and 1,863) at the same places.

**Authored sea areas.** Four-shores at 400,000 nodes, the example recipe without and with
three sea areas (`w15_authored.py`): the ocean plateau, marginal basin and deep basin
measure 2,000, 2,500 and 5,000 m against the same targets. Their 10–90 % depth spread
falls from 2,085 to 287 m, 1,573 to 734 m and 2,009 to 631 m against the plain build.
Outside the areas 2.8 % of water nodes differ (transitions, draws and medians), with a
median change of 0 m.

**Cost.** Each 800,000-node build took 2.9–3.3 minutes and peaked at 4.4 GiB; each
four-shores build 1.9 minutes and 3.9 GiB.

### Plateaus against Earth's

Eight of Earth's large plateaus were measured on ETOPO 2022 on the 3.6M Earth mesh and
the planet's plateaus on the 3.2M estimates, alike: on a 10 km grid around each, the
floor is the 75th percentile of depth (trenches left out), the top the 25th percentile
of the part shallower than the floor by 1 km, the outline the part shallower than half
the rise (land and shelf shallower than 200 m left out), and the flank the distance
between where the median depth by distance from the outline crosses 20 and 80 % of the
rise.

| Measure | Earth (8) median | Earth range | Planet (9) median | Planet range | Outside Earth's range |
|---|---:|---|---:|---|---|
| Outline area / convex-hull area | 0.54 | 0.39–0.80 | 0.64 | 0.56–0.82 | one plateau (0.82) |
| Perimeter / a circle's of the same area | 3.9 | 2.0–9.2 | 2.66 | 1.87–3.25 | two (1.87, 1.98) |
| Flank, 20–80 % of the rise | 91 km | 21–185 km | 88 km | 56–324 km | one (324 km: the outline there takes in a neighbouring rise) |
| Relief on top, p10–p90 | 1,560 m | 590–2,220 m | 1,180 m | 780–1,930 m | none |
| Equivalent radius | 428 km | 200–909 km | 568 km | 384–727 km | none |

Earth's set is Ontong Java, Kerguelen, Shatsky, Manihiki, Hikurangi, Agulhas, the
Mid-Pacific Mountains and the Beata Rise. The first build of this design had near-round
discs (solidity about 0.9–0.95, perimeter 1.4) with flat tops; the lobes, the warped edge
and the top keeping the floor's relief brought the planet's set into Earth's ranges, with
the edges above. The planet's plateaus are smoother-edged and a little more compact than Earth's on
the whole (median perimeter 2.7 against 3.9, solidity 0.64 against 0.54): Earth's edges carry seamounts and ridges at
scales the 3.2M mesh does not resolve.

### Gates

Estimates on 3.2M nodes. For each planet seed: the build's own sea seed (stage seed
`planet.sea-floor`), and the mean ± standard deviation over that seed and six other sea
seeds (seven draws of the sea-only noise on the same planet).

| Gate | Band | 1337 stage seed | 1337 mean ± sd | 20261006 stage seed | 20261006 mean ± sd |
|---|---|---:|---:|---:|---:|
| S1 200–3,000 m, far sea | 7.48–11.20 % | 8.42 | 8.48 ± 0.21 | 8.79 | 9.04 ± 0.20 |
| S2 5–6 km | 19.2–30.3 % | 26.76 | 27.68 ± 0.55 | 24.22 | 24.03 ± 0.35 |
| S3 4–5 km | 34.6–45.5 %, ≤ v56 + 2 (38.9 / 43.8) | 38.52 | 38.03 ± 0.60 | 39.26 | 39.62 ± 0.39 |
| S4 0–25 km | 343–521 m | 494 | 494 ± 1 | 510 | 510 ± 1 |
| S5 25–50 km | 1,067–1,708 m | 1,282 | 1,286 ± 3 | 1,401 | 1,396 ± 3 |
| S6 50–75 km | 1,791–2,701 m | 1,994 | 2,001 ± 6 | 2,172 | 2,165 ± 8 |
| S7 100–150 km | 2,787–3,838 m | 2,949 | 2,945 ± 13 | 3,051 | 3,043 ± 15 |
| S8 300–500 km | 3,844–4,790 m | 4,116 | 4,107 ± 17 | 3,963 | 3,967 ± 20 |
| S9 p10 at 800–1,200 km | 2,884–3,741 m | 3,387 | 3,413 ± 64 | 3,403 | 3,347 ± 63 |
| S9 p50 | 4,107–5,122 m | 4,627 | 4,657 ± 49 | 4,568 | 4,538 ± 32 |
| S9 p90 | 4,819–6,090 m | 5,588 | 5,626 ± 39 | 5,542 | 5,514 ± 31 |
| S10 behind openings | ≥ 1,000 m | 1,582 | 1,599 ± 33 | 1,742 | 1,744 ± 14 |
| S11 worst median (informational) | ≤ 300 m | 133 | 195 ± 35 | 324 | 258 ± 49 |
| S11 worst p10 (informational) | ≤ 400 m | 368 | 412 ± 63 | 423 | 534 ± 87 |
| S11 worst p90 (informational) | ≤ 400 m | 205 | 211 ± 22 | 257 | 318 ± 57 |
| Deeper than 6 km | Earth 0.9 % | 1.33 | 1.33 ± 0.08 | 0.88 | 0.90 ± 0.08 |
| Mean depth | Earth 3,698 m | 3,740 | 3,746 ± 5 | 3,691 | 3,692 ± 6 |

Every pass/fail gate passes for the stage seed and for every one of the seven sea seeds
on both planet seeds (S2 at most 28.4 %, S3 at most 40.2 %, S10 at least 1,555 m). S11
stays informational: seed 20261006's 140–160 Myr band is 324 m shallower than Earth's at
the median (as in the design), and its worst p10 is 414–654 m over the sea seeds.
Totals: sea at 200–3,000 m 16.6 and 16.8 % (scorecard band 15.4–22.6 %), at 5–6 km 21.2
and 18.9 % (band 13.7–23.4 %).

On 800,000 nodes (estimates, stage seed) S1–S3 and S8–S10 agree with 3.2M within 0.9
point and 80 m; S5 (940 and 1,003 m) and S6 on seed 1337 (1,792 m) fail there, as the
near-margin bands did on v56 at that mesh (see Mesh).

### Mesh

Plateau centres are random points on the sphere, each candidate drawn from its own random
stream, and the stop at 1 % is counted on a fixed lattice of 200,000 points, so the
meshes place the same plateaus as far as their eligible floor agrees. Of the area raised
on either the 800k or the 3.2M mesh, 96.9 % is raised on both on seed 1337. On seed
20261006, 63.5 %: four of five plateaus are the same, and the fifth differs (one mesh
accepts a candidate at 149°E, 65°S that the other refuses, because plate ages, from graph
distances on each mesh, differ near the 50 Myr limit). With one stream for all draws the
two meshes had shared only 8.4 % of the raised area on that seed.
Between 800,000 and 3.2M nodes the shares agree within 0.9 point and S8 and S10 within
35 m; the near-margin medians do not (S4 about −60 m, S5 −340 to −400 m, S6 −160 to
−200 m, S7 −70 to −90 m on 800k), as on v56 (S5 1,183 against 1,676 m and 1,295 against
1,857 m): at 24 km spacing the first 75 km past the shelf edge are three nodes wide. S9
moves 5–80 m between the meshes, against 60–165 m on v56.

### Basins

Each basin is lifted about its own median, as the design text says; the design trial
used one median for all seas behind openings and one for all back-arc basins. On the
3.2M estimates (stage seed):

| | S1 | S10 | Largest sea behind openings | Its v56 depth |
|---|---:|---:|---:|---:|
| 1337, one median per basin | 8.42 % | 1,582 m | 2,397 m | 3,304 m |
| 1337, one median per kind | 8.11 % | 1,114 m | 2,955 m | |
| 20261006, one median per basin | 8.79 % | 1,742 m | 2,399 m | 2,974 m |
| 20261006, one median per kind | 8.50 % | 1,389 m | 2,515 m | |

Per basin, each sea reaches its target (2,397 and 2,399 m against 2,401 m) and each
back-arc basin 3,500–3,502 m; with one median per kind they land 100–550 m off it
(3,308–3,743 m for back-arc basins, 2,515–2,955 m for the largest seas), because a
basin's depth is set against the others'. No other gate moves by more than 0.03 point or
5 m. Seas already shallower than their target (two shelf-like seas at 140 and 857 m, and
one at 947–1,335 m) are not deepened.

The target of seas behind narrow openings is 2,401 m, Earth's median depth for seas
behind openings narrower than 400 km measured on ETOPO 2022 in the design's straits trial
(main ocean core 4,370 m); the design wrote 2,500 m, the trial value nearest to it.

### Ridges

Profiles across two of seed 1337's ridges on 800,000 nodes: on the clean cross-section the
crest stands 993 m above the floor at 20–40 Myr in v57, against 1,524 m in v56 and about
1,300 m on Earth's far-sea median (3,115 m at 0–5 Myr, 4,426 m at 30–40 Myr). On floor
younger than 5 Myr the planet's 10–90 % spread is 446–657 m against Earth's 1,026 m, so
the spread does not hide the crest; v56's GDH1 crest was 300–500 m shallower than Earth's
median, and that is what made v56's ridges stand out more. Drawn at one scale and colour ramp beside the East Pacific
Rise and the Mid-Atlantic Ridge, v57's ridges read as broad pale swells, as the East
Pacific Rise does, but only faintly: weaker than v56's, and broken in places by the
spread's mottle of comparable amplitude. Neither v56 nor v57 has the Mid-Atlantic
Ridge's axial valley and rough flank fabric, which make Earth's slow ridges read as lines;
that is outside this package. No ridge change was made.

### Land

On both 800k seeds every land node's height, lake, river routing, discharge, rain,
temperature, runoff and ice equals v56's bit for bit (first round; the round-two changes
act on the sea floor only). The round-two 800,000-node builds confirm it: the land mask and every land node's height
are unchanged on both seeds; volcanic island nodes went from 634 to 623 and from 505 to 496
(seamounts on a raised or lowered floor), with the same volcanoes at the same places. Those
800k builds, with the lobed plateaus, and their estimates agreed within 0.01 point and 10 m
on every gate. The builds with chains of domes are under *Built on 2026-12-03*.

### Authored sea areas

On four-shores at 400,000 nodes with three sea areas added to the example recipe, the deep
basin, ocean plateau and marginal basin meet their targets (5,000, 2,000 and 2,500 m)
within 1 m. Inside them the planet's own features keep the setting's share of structure
(first round: the plateau area's 10–90 % spread 288 m against 2,028 m on the plain build,
the marginal basin's 930 m against 1,809 m).

## Reasoning

- Depth for age, not the age field, is what was wrong, so the curve and its scatter change
  and the ages do not.
- The curve was fitted with the scatter in place: a skewed scatter moves the median, so the
  curve lies deeper than Earth's median and the composed floor's median follows it.
- Plateaus stand for the 3.9 % of Earth's far sea that has no age; 1 % is what the S1 band
  allows, because Aethelara's far sea already gains shallow ground from the longer slope.
- Seas behind narrow openings and back-arc basins are the two kinds of shallow sea Earth
  has that plate age alone does not make.

## How to obtain these results again

The scripts are kept locally in `artifacts/research-notes/sea-age/scripts/` and
`artifacts/research-notes/designs-2026-11-24/seafloor/` (`w15_*.py`), not tracked in the
repository. To redo:

1. Fetch the age grid above into an empty folder, convert it with `convert_age.py`
   (`python -I`), tabulate Earth's far-sea depth by age with `earth_age.py` (it writes
   `earth-depth-by-age.npz`), and delete the grid.
2. Build both seeds at 800,000 and 3.2M nodes with `map-maker world planet` on Aethelara
   with `--volcanic-islands` and otherwise default settings, each through `tools/heavy.py`.
3. Score each build with `python -m benchmarks.planet.scorecard` (FS1–FS9) and with
   `w15_score.py` (S1–S11 as fixed above, S11 leaving out the nodes plateaus raise).
4. For the trials, `w15_dev.py` estimates a v57 floor on a saved v56 build (saved floor
   plus the change of the composed floor) and `w15_seeds.py` repeats it with other sea seeds.
5. `w15_land.py` compares a v57 build with the v56 build of the same seed node by node.
6. `w15_plateau_shape.py earth` measures Earth's plateaus on the ETOPO 2022 caches of the
   3.6M Earth mesh (`hypsometry/earth-3600000.npz`, `continental-slope/earth-sea-3600000.npz`),
   and `w15_plateau_shape.py BUILD` a planet's alike; `w15_estimate.py` writes an estimated
   v57 build from a v56 one for these looks.
7. `w15_mesh.py` compares the plateaus of two meshes, `w15_median.py` one median per basin
   against one per kind, and `w15_closeups.py` draws Earth and planet close views (plateaus,
   back-arc basins, ridges) at one scale.
8. The builds and measurements of *Built on 2026-12-03* come from one chain,
   `artifacts/research-notes/designs-2026-11-24/seafloor/w17_land.sh small`, which runs
   every step through `tools/heavy.py` and skips finished builds. Its inputs: the world
   `artifacts/aethelara/planet-3200k-v56-rift/input.world.json`; the v56 builds
   `artifacts/aethelara/planet-800k-v56-rift-s1337` and `-s20261006` for the land
   comparison; `examples/world/four-shores.geology.json` and
   `artifacts/w15/builds/four-shores-seas.geology.json` (the example with three sea
   areas). It writes builds to `artifacts/w17/builds/` and logs to `artifacts/w17/logs/`
   (`build_*`, `score_*`, `land_*`, `shape_*`, `images_*`, `closeups_*`, `authored.log`).
   The script's `R` (where builds run) and `w17_env.sh` (`PYTHONPATH` for the measuring
   scripts) name the code to build and measure; point both at the repository.
   `w17_land.sh large` builds both seeds at 3.2M and runs the scorecard's sea gates and
   `w15_mesh.py` on them; it has not been run on v57.
