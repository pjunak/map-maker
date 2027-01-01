# ADR-0186: The sea floor follows Earth's depth by age

- Status: accepted (experimental product path); built and measured at 3.2M nodes, with
  its constants refitted in relief v68 (ADR-0189, eighth revision)
- Date: 2026-12-03
- Refines the ocean floor of
  [ADR-0085](0085-generate-planet-relief-on-a-sphere-mesh.md) and the slope lengths of
  [ADR-0153](0153-continental-slopes-vary-and-rise-to-the-plates-floor.md); builds on the
  authored sea profiles of [ADR-0182](0182-the-sea-floor-takes-authored-profiles.md).
  Relief algorithm `sphere-mesh-stream-power-v57`.
- Revised 2026-12-03 by
  [ADR-0189](0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md): the spread of
  decision 4 is replaced by a weak long wave, and the isotropic abyssal hills and the
  500 m fracture troughs by a texture drawn in the plate frame; `relief_m` of an
  authored sea area (decision 7) now sets that texture's rms. Its P2 (relief v59)
  replaces the longer upper slope of decision 2 with slope lengths by margin type and
  land-part size. The rest stands.
- Evidence: [sea floor by age](../research/sea-and-coast/2026-11-26-sea-floor-by-age.md),
  [continental slope and rise](../research/sea-and-coast/2026-11-18-continental-slope-and-rise.md),
  [planet scorecard](../research/relief/2026-11-25-planet-scorecard.md).

## Context

On the 3.2M builds of relief v56 the sea was too deep for its age, too uniform and
short of ground at 200–3,000 m. Measured on the far sea (at least 200 km past a shelf
edge, so that Aethelara's shorter margin does not count), 5–6 km held 38.1 and 31.1 %
(seeds 1337 and 20261006) against Earth's 26.2 %, 200–3,000 m 6.1 and 6.3 % against
8.5 %, and the first 25 km past the shelf edge had a median of 599 and 638 m against
471 m. Four of the sea gates of the scorecard (FS1, FS2, FS4, and FS5–FS6 on the main
seed) failed.

With Seton et al. (2020) sea-floor ages on Earth's mesh, the planet's age–area
distribution is Earth-like (far-sea mean 60.0 Myr on seed 1337, 61.4 on Earth), but its
depth for a given age was too deep: +0.14 km at 20–30 Myr, +0.3 km at 70–100 Myr and
+0.4–0.5 km beyond 100 Myr, because GDH1 keeps deepening to 5.6 km where Earth's median
levels at 5.0–5.1 km. Earth's depth also scatters widely about that median, more to
the shallow side (10th percentile 1.0–1.5 km shallower on old floor, 90th percentile
0.4–0.7 km deeper); the planet's scatter was narrow. 3.9 % of Earth's far sea is
plateaus and continental fragments without an age, at a median of 2.6 km, which the
planet did not have; and seas behind narrow openings lay only 461 m above the open
ocean on seed 1337, against 2.0 km on Earth.

## Decision

1. **A sea-floor stage seed.** The sea-only features below draw their noise and
   placement from the stage seed `planet.sea-floor`. Ages, fracture zones, plates, the
   margin noise fields and the trench strike field stay on the forcing seed, so the
   trench strike field is still the land's.
2. **A longer upper slope.** Slope lengths are 200 km times exp(4.0 × noise), within
   30–800 km (from 125 km, 5.3 and 15–800 km); the formula of ADR-0153 is unchanged.
3. **Depth for age fitted to Earth.** The plate floor is `2,871 + 310·√t` m up to
   17.6 Myr (t smoothed over about 2 Myr at the crest, as before), then approaches
   5,678 m at 0.0286 per Myr, continuous at the join. The constants were fitted, with
   the spread of decision 4 in place, so that the composed floor's median follows
   Earth's far-sea median by age; the curve itself lies deeper than that median. GDH1
   is retired.
4. **A spread about the curve.** After composing, the floor is deepened by
   `blend · σ(t) · A`, with `blend` the margin fade of the abyssal hills (90–700 km
   past the shelf edge), `σ(t) = 350 + 350·(1 − e^(−t/40 Myr))` m and `A` a field of
   about 500 km features (`fbm3`, three octaves, frequency 12) scaled to unit standard
   deviation at sea, centred to a zero area-weighted median in each age band of the
   far sea (interpolated in age between band middles, so no band edge shows) and with
   its deeper side halved, as Earth's residuals are skewed shallow.
5. **Ocean plateaus as chains of domes.** Plateaus stand on floor older than 50 Myr
   and farther than 600 km from land until 1 % of the sea is raised by more than 100 m.
   Their centres are random points on the sphere, kept where the nearest node is
   eligible, each candidate with its own random stream, and the 1 % is counted on a
   fixed lattice of 200,000 points, so every mesh places the same plateaus. Each, of
   size R = 250–500 km and top 1.8–3.0 km, is a chain of one to four elliptical
   massifs: the first R·√q by R/√q (q = 1.2–2.2) on a random heading, each further
   one 0.55–0.85 of the one before and 0.7–1.0 as high, 0.6–1.0 of their summed
   half-lengths farther along a heading that turns by up to 0.5 rad. A massif has full
   weight within 0.3 of the way to its edge and none past 1.15, so it is a dome;
   massifs join as 1 − Π(1 − w), in saddles; the way to an edge is stretched by the
   exponential of two noise fields with features of about 430 and 130 km. A plateau
   lifts the floor by the height of its median above the top, so the top keeps the
   floor's relief within 1 km of the median, and a third field roughens it by up to
   0.8 km. Eight of Earth's plateaus were measured for comparison on ETOPO 2022
   (Ontong Java, Kerguelen, Shatsky, Manihiki, Hikurangi, Agulhas, the Mid-Pacific
   Mountains, the Beata Rise): outline area 0.39–0.80 of its convex hull, perimeter
   2.0–9.2 times a circle's, flank 21–185 km between 20 and 80 % of the rise, and
   0.6–2.2 km between the 10th and 90th percentile of depth on top.
6. **Seas behind narrow openings and back-arc basins.** Both lift the floor towards a
   target, keeping 0.3 of its relief about each basin's own median and never deepening
   it. Seas behind openings narrower than 400 km (connected sea more than 200 km from
   land other than the main ocean, grown to every sea node nearest to it, with a weight
   rising over 200 km of great-circle distance from its water edge) are lifted towards
   2,401 m, Earth's median depth of such seas measured on ETOPO 2022 in the design's
   straits trial; the design's 2,500 m was that figure rounded to the nearest trial
   value. The floor from 250–350 km behind closing ocean–ocean boundaries, on
   the overriding side and more than 150–300 km from land, is lifted towards 3,500 m;
   it breaks along strike into separate basins where a segment field (as for ocean
   trenches) is low, and its far edge lies 430–670 km behind the boundary, set by a
   width field, and fades over 250 km.
7. **Authored sea areas** (ADR-0182). The spread, plateaus and basins are scaled by the
   share of structure each area keeps (1 in an automatic area, 0.3 in marginal and deep
   basins, 0.1 on an ocean plateau, 0 in a shelf sea) and act before the residual pass,
   so targets still hold within 1 m.
8. **Invariants.** Water is at least 20 m deep on every build (it was already so inside
   authored areas); land, the coastline, plates, ages and the trench strike field are
   not touched; builds are deterministic.
9. The relief algorithm becomes `sphere-mesh-stream-power-v57` and the planet build
   records the stage seed `planet.sea-floor`.

## Alternatives considered

- **A lift-only noise field:** fitted the shares without a cause; the age grid showed
  the cause is depth for age.
- **Reshaping the age field:** the planet's ages already match Earth's distribution.
- **A uniform sediment drape:** fills 4–5 km and lifts the deep tail Earth keeps.
- **A symmetric spread:** 3.3–4.0 % of the sea deeper than 6 km against Earth's 0.9 %.
- **A spread of 1,000–2,000 km features:** too few patches; band medians moved by up
  to 400 m.
- **Plateaus over 2 % or more of the sea:** far-sea 200–3,000 m water leaves Earth's
  band.
- **More plate plumes for swells and plateaus:** would move land volcanoes.
- **Seas behind openings at 2,000, 2,500 or 3,000 m:** the trial values around Earth's
  measured 2,401 m; the measured value is used.
- **One median over all basins of a kind** (the design trial): the design text asks for
  each basin's own median, and a basin far shallower or deeper than the others would be
  lifted out of shape.
- **Flat-topped round plateaus** (the first build of this design): they read as painted
  discs.
- **Unions of four to seven round lobes with flat tops** (the second build): they read
  as clusters of round patches. On 2026-12-02 the owner compared them on 800,000 nodes
  with three chains of domes (ragged edges; smooth domes; smooth outlines with flatter
  tops) beside Ontong Java, Kerguelen and Shatsky, found none close to Earth's, and
  the smooth domes the least bad; those are built.
- **Unbroken back-arc bands of constant width** (the first build): they read as ribbons.
- **A shallow tail added to floor older than 100 Myr:** not needed once back-arc basins
  lift the oldest floor behind the trenches.

## Consequences

- Built on Aethelara at 800,000 nodes (seeds 1337 and 20261006), seed 1337 fails only
  S5 and S6 and seed 20261006 only S5, near the margin, where 800,000 nodes lie
  350–400 m shallower than 3.2M (as on v56; the 3.2M estimates pass): the median
  25–50 km past the shelf edge is 934 and 995 m (band 1,067–1,708 m), and 50–75 km on
  seed 1337 is 1,787 m (band from 1,791 m). The rest pass: far-sea shares at
  200–3,000 m 8.65 and 9.04 % (Earth 8.53 %), at 5–6 km 26.6 and 24.5 % (Earth 26.2 %);
  median 0–25 km past the shelf edge 432 and 444 m (Earth 471 m); seas behind narrow
  openings 1,589 and 1,747 m above the ocean core (at least 1,000 m). Sea deeper than
  6 km is 1.5 and 1.0 % (Earth 0.9 %); mean depth 3,753 and 3,708 m (Earth 3,698 m).
- Depth by age (informational): the far sea's median lies within 120 m of Earth's in
  every age band on seed 1337; on seed 20261006 within 90 m up to 120 Myr, 173 m
  shallower at 120–140 Myr and 353 m shallower at 140–160 Myr (tolerance 300 m). The
  worst p10 differs from Earth's by 409 and 470 m (tolerance 400 m), the worst p90 by
  214 and 256 m (within 400 m).
- **Not confirmed at 3.2M.** No 3.2M-node build of v57 exists. The scorecard is judged
  on 3.2M builds, so the 800,000-node results are an indication only; the 3.2M
  estimates of the report (made on saved v56 floors with the earlier lobed plateaus)
  are not a substitute.
- The sea-only noise moves the gates between sea seeds by up to about 1.5 points and
  120 m (standard deviations in the report), so the design's saved-floor figures are one
  draw among many, not a target for each build.
- The near-margin figures depend on the mesh: on 800,000 nodes the median 25–50 km past
  the shelf edge is 350–400 m shallower than on 3.2M nodes, as it already was on v56.
- Plateaus stand in the same places on every mesh and raise 1.17 and 1.24 % of the sea
  on the two 800,000-node builds. Their tops and flanks mostly fall within the ranges of
  Earth's eight measured plateaus, but many outlines are rounder and smoother: of 5 and
  11 measured outlines, 1 and 4 are more solid than Earth's most solid (0.80) and 2 and
  7 have a shorter perimeter than Earth's shortest (2.0 times a circle's). The owner
  found the outlines not close to Earth's on 2026-12-02. The look of the sea floor is
  taken up by the plate-frame prototype
  ([report](../research/sea-and-coast/2026-12-03-sea-floor-in-the-plate-frame.md)), whose port
  replaces this version's plateau and margin terms.
- Authored sea areas keep their targets: on the four-shores example at 400,000 nodes
  the ocean plateau, marginal basin and deep basin measure 2,000, 2,500 and 5,000 m
  against the same targets.
- An 800,000-node build of Aethelara with `--maps relief` took 2.9–3.3 minutes and
  peaked at 4.4 GiB; the four-shores example at 400,000 nodes took 1.9 minutes and
  3.9 GiB.
- Seas behind narrow openings are placed from the coastline alone, so a coast edit
  moves them; the owner can override them with a sea area.
- Plateaus and basins are not where an Earth map would put them; they follow the
  planet's own ages, plates and coasts.
- Land, lakes, rivers and climate on drawn land are unchanged; volcanic islands and
  seamounts stand on the new floor, so a few island nodes emerge or drown.
- Aethelara and its history are rebuilt once on the new relief.
