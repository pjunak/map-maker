# ADR-0180: Accept the planet against an Earth scorecard

- Status: accepted (experimental product path)
- Date: 2026-11-25
- Defines what milestone M5 accepts: both seeds of the planet
  ([ADR-0085](0085-generate-planet-relief-on-a-sphere-mesh.md)) against Earth.
- Evidence: [planet scorecard](../research/relief/2026-11-25-planet-scorecard.md);
  owner's classes in [accepted for now](../strategy/accepted-for-now.md).

## Context

Every realism change so far was judged against Earth by its own script, its own mask and
its own weighting, so figures of different reports did not add up to a verdict on the
planet. Milestone M5 needs one definition of done that any build can be scored against,
on both seeds (20261006 and 1337), and that says which misses must be fixed and which
are accepted for now. The scorecard was designed and reviewed three times; the owner
sorted the misses on 2026-11-25.

## Decision

1. **One command.** `python -m benchmarks.planet.scorecard BUILD [BUILD ...]` scores
   builds gate by gate and prints a table and a JSON record. Exit status 0 when every
   scored gate passes and no bound is broken, 1 when a gate fails or a bound is broken,
   2 when an input is missing, a mesh is refused or Earth's caches no longer give the
   reference figures.
2. **One reference file.** `benchmarks/planet/scorecard/reference.toml` holds Earth's
   figures, the bands, the bounds, the classes, the landmass cut-off and the provenance
   of each cache. Every run recomputes Earth's figures from the caches and stops (exit 2)
   when one drifts by more than one part in 10,000. Caches, builds and logs stay out of
   Git.
3. **One weighting and one mask.** Every figure is area-weighted on both sides, on land
   without ice sheets (Antarctica and Greenland on Earth; land with ice poleward of 55°
   on the planet), heights at the surface. Earth's cached mesh and a build's mesh go
   through the same code.
4. **The band rule.** A gate passes only if both hold:
   - (a) the planet-wide figure lies between the lowest and the highest of Earth's figure
     recomputed with each large region left out in turn, widened at both ends by a tenth
     of the whole-Earth value. Large regions are the continents with at least 10 million
     km² of ice-free land (Eurasia with New Guinea, Africa, North America, South America)
     and the oceans with at least 50 million km² (the Atlantic with the Gulf of Mexico and
     the Caribbean, the Indian, the Pacific). Land and sea outside them stay in every
     composite.
   - (b) each landmass of the planet, connected land without ice sheets of at least
     17.4 million km² (Earth's smallest large continent), lies between the lowest and the
     highest of Earth's large continents, widened alike. Sea gates have part (a) only.
5. **Classes, as the owner chose them.**
   - Relief gates: median land height, land above 1, 1.5 and 2 km, flat land, slope p90,
     rough land, broad high ground and range continuity.
   - Accepted for now, each within a bound: steep ground, rough land below 500 m and the
     coastal belt. A bound is today's worst value on the v56 builds made a tenth of
     Earth's value worse, rounded toward the stricter side to three significant figures;
     the same construction gives a bound per landmass.
   - Sea gates: the shelf share and the nine coastline-independent gates of the sea
     design, scored on the sea past the shelf edge: shares at 200–3,000 m, 4–5 km and
     5–6 km of the sea at least 200 km past it, median depths at 0–25, 25–50, 50–75,
     100–150 and 300–500 km past it, and p10, p50 and p90 at 800–1,200 km. *Past the shelf
     edge* is the great-circle distance to the nearest node that is land or sea shallower
     than 200 m, on Earth and planet alike. The total shares at 200–3,000 m and 5–6 km are
     informational.
6. **One mesh.** Earth's figures are made on 12 km cells. The command refuses a build
   whose mean node spacing is not within 5 % of Earth's 11.9 km.
7. **Deferred to later work packages,** each listed in the reference file with its class
   and printed as not yet scored: water and Aethelara's own climate (W1–W5; W2, great
   river basins, accepted for now), the climate on Earth's relief (C1–C6; C2–C5 accepted
   for now, C6 blocked on its data source), mountain ice (W6, blocked), the regional
   agreement gates (G1–G7), and moving and rebuilding Earth's caches.

## Alternatives considered

- **The regional-extremes rule** of the second design: the planet-wide figure within the
  range of Earth's single large continents. A planet uniformly like Earth's most extreme
  continent would pass: land above 1.5 and 2 km passed at 39 % and 26 % of Earth's value,
  and the slope p90 band spanned a factor of three, so an all-Africa planet passed. Left
  out in turn, the continents move Earth's own figure far less, which is what a mixture of
  several landmasses should match.
- **Total sea shares** (200–3,000 m and 5–6 km of the whole sea) as gates: they penalise an
  authored coastline. Aethelara has less margin than Earth (16.4 % of its sea within
  200 km of a shelf edge against 20.8 %), which alone costs about 2.7 points at
  200–3,000 m. Scored past the shelf edge, the gates measure the generator, not the drawing.
- **A landmass cut-off of 10 million km²,** as the design had: it counted a third
  landmass near 57° S (10.5–10.7 million km²) smaller than any of Earth's large
  continents, against a range made of continents of 17.4 million km² and more. Three
  misses came only from it.
- **An allowance derived from the spread between seeds:** seeds differ by 44 % of the
  value above 1 km, more than any allowance meant for matching figures should absorb. The
  tenth is a stated tolerance for the choice of boxes and the mesh.

## Consequences

- On the v56 builds (relief `sphere-mesh-stream-power-v56`, climate `planet-climate-v14`)
  both seeds exit with status 1. On both, land above 1, 1.5 and 2 km, broad high ground,
  range continuity and the far sea's shares at 200–3,000 m and 5–6 km and its median
  depth just past the shelf edge fail; the main seed also fails median height (its largest
  landmass) and the median depths at 25–75 km. Steep ground, rough low land and the
  coastal belt miss within their bounds. The [report](../research/relief/2026-11-25-planet-scorecard.md) has
  the tables.
- A relief or climate change is now judged by the command; its figures replace the
  per-report scripts for the gates it covers.
- The scorecard scores only 12 km builds. Coarser builds need their own Earth references.
- The bounds differ slightly from the accepted-for-now page's design figures where the
  stricter rounding moves them: steep ground at least 0.0296 (not 0.0295), the coastal
  belt at least 10.4 % (not 10.3 %) and 5.34 % on a landmass (not 5.3 %).
