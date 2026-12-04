# ADR-0190: Margin ranges stand as one crest and belts hold their height

- Status: accepted (experimental product path)
- Date: 2026-12-04
- Refines the generated ranges of the planet relief of
  [ADR-0085](0085-generate-planet-relief-on-a-sphere-mesh.md): its plate belts and its
  ranges on leading coasts. Refines [ADR-0185](0185-drawn-ranges-replace-the-generated-uplift-under-them.md)
  (the rock under a drawn range, see its revision of this date). Relief algorithm
  `sphere-mesh-stream-power-v61`.
- Evidence: [coastal ranges against Earth](../research/2026-12-04-coastal-ranges-against-earth.md)
  (the crest's shape measured on Earth and scored as a prototype) and
  [the coastal crest in the product](../research/2026-12-04-the-coastal-crest-in-the-product.md)
  (how long leading coasts run, the port into the product and why it first gained less).

## Context

The high-ground gates failed on both seeds, and range continuity at 400 km most clearly:
ranges on the planet ran on a fifth less often than Earth's. Three things broke them
into pieces. A plate belt followed the closing rate of each boundary node, so it broke
where the boundary bent. Its height, where it ended and its segments' strength carried
noise (massifs, saddles and gaps), so belts were drawn in pieces where Earth's run on; the
erosion raises massifs and cuts passes by itself. And a range on a leading coast was a
band 60 to 120 km inland of a coast that followed every bay and headland, where Earth's
leading margins stand as one crest about 150 km inland, 95 km wide at half height (69 km to
seaward, 119 km inland), along the arc of the plate edge.

A prototype that drew these changes (the crest in Earth's shape, the smoothed leading
gate, belts at one height with a smoothed closing rate) moved land above 1, 1.5 and 2 km,
R8, R10 and range continuity toward Earth at 200,000 nodes on both seeds. The planet's
leading coast already runs as long as Earth's trench coast by coast share, so the gate's
length was not the problem. The first port of the prototype gained less than it scored,
because the crest softened its own rock.

## Decision

### Belts

1. **The closing rate belts follow is smoothed along the boundary and floored.**
   `Tectonics.belt_convergence` is a Gaussian mean along the boundary of one plate pair
   (`BELT_CLOSING_ALONG_M`, 500 km at half height); on a convergent stretch it stays at
   least `BELT_CLOSING_FLOOR` (0.25) of the plates' relative speed, so an oblique stretch
   still builds its range. It is computed for plate tectonics only; sutures keep their rate.
   Belts, rifts, the plateau, the rock texture and the basins follow it.
2. **Belts keep one height along strike.** The noises in a belt's height (massif and
   saddle), in where it ends (gaps) and in its segments' strength are removed
   (`MASSIF_FLOOR` with them). Each is replaced by its land mean, measured on the planet
   at 200,000 nodes on two seeds, so the belts keep their uplift: `BELT_HEIGHT` 0.55 for
   active belts, old orogens, minor belts and rift flanks, `SEGMENT_HEIGHT` 0.795 for
   segments. One constant each, though the means differ by seed (active belts 0.546 and
   0.591, old orogens 0.511 and 0.563, minor belts 0.516 and 0.575, segments 0.784 and
   0.806), so a single belt kind can stand up to about 7 % off on a seed. The bend, the steps
   and the width still vary along strike (`strike_variation` returns the bent distance and
   the half-width).

### Ranges on leading coasts

3. **The leading push is smoothed along the smoothed coast.** `margin_leading` is a
   Gaussian mean of the seaward push along the coast (`MARGIN_LEADING_ALONG_M`, 500 km at
   half height, on the same landmass, seaward directions agreeing), rank-matched to the
   unsmoothed push so the gate keeps its share of the coast (`MARGIN_GATE`).
4. **One crest** (`margin_ranges`), on the coast smoothed over `MARGIN_COAST_SMOOTHING_M`
   (150 km; `smooth_coast`: a point is land where more than half of the mesh within that
   radius is land): it stands at a distance drawn as a normal by the rank of a noise along
   the coast (mean 150 km, standard deviation 74 km, quartiles 100 and 200 km), no nearer
   than 40 km and at most 0.45 of the land's width (twice the largest coast distance
   reachable over land within 400 km, `land_reach`). Its half-widths at half height are 69 km
   to seaward and 119 km inland (`ridge_profile` at 0.625 of its parameter). Its height
   varies slowly along the arc (0.35 to 1) and fades within 20 to 60 km of the coast.
   **Its volume is held:** it carries the land-mean
   uplift of the deformed band it replaced (`_margin_band`, as a share of `MARGIN_UPLIFT`),
   the volume the high-ground gate was fitted with. Seeds +232 (the height; the offset is
   shared with the band's noise and the sea floor's copy) and +233 (the distance).
5. **The rock weight of a leading margin is the band's, not the crest's.** The texture's
   `active` term takes the band (the deformed margin 20 to 250 km from the coast); the
   uplift takes the crest. A range's core is not weaker rock than the margin it stands in
   (arc cores are batholiths), and a crest in `active` softened its own rock: erodibility on
   the crest's footprint was 1.48 and 1.44 times relief v60's and erosion took back half the
   gain.
6. **Under a drawn range the generated ranges' soft rock gives way as the uplift does**
   (a revision of [ADR-0185](0185-drawn-ranges-replace-the-generated-uplift-under-them.md#revision-2026-12-04-the-generated-ranges-rock-gives-way-under-a-drawn-range)).
7. **Other consumers keep the raw plate values.** `Tectonics.convergence` and
   `Tectonics.leading` are byte-identical to before: sea floor, sea features, volcanism,
   thematic maps and suggestions read them. Only the belts read `belt_convergence` and only
   the margin crest reads `margin_leading`.
8. The relief algorithm becomes `sphere-mesh-stream-power-v61`.

## Alternatives considered

- **A crest at a set distance inland** (171, 284 or 396 km): passes the continuity gate
  at 284 and 396 km by moving margin volume inland, but Earth's first crest behind a trench
  coast stands at 138 km (median). Not adopted ([report](../research/2026-12-04-coastal-ranges-against-earth.md#4-the-margin-range-as-one-crest-at-a-set-distance-l7)).
- **The crest in the rock texture's `active` term**, the first port: gained half of what the
  prototype scored ([report](../research/2026-12-04-the-coastal-crest-in-the-product.md#5-why-the-first-port-gained-less-than-the-prototype)).
- **Bridging the leading gate over gaps under 300 km, or smoothing its push over
  1,000 km:** no gain in continuity at 400 km (−0.2 to +0.1); bridging spreads the volume
  over a fifth more land and costs top-15 % continuity
  ([T42](../research/terrain-method-decisions.md#t42---bridge-or-smooth-the-leading-gate-further)).
- **Sharing the crest's volume by stretch length:** rough land falls, but the crests stand
  no higher ([T43](../research/terrain-method-decisions.md#t43---share-the-crests-volume-by-the-length-of-its-stretch)).
- **A share of the late lift tied to the ranges:** a trade at every share
  ([T44](../research/terrain-method-decisions.md#t44---a-share-of-the-late-lift-tied-to-the-ranges)).
- **Keeping the noise in the belts' height and ends:** it breaks belts where Earth's run
  on, and the erosion makes massifs and passes itself.

## Consequences

- **Every planet changes.** Belts, margin ranges, the rock texture and, through them, the
  land, rivers and delta shelves differ from relief v60.
- At 200,000 nodes against the product before, on two seeds, land above 1, 1.5 and 2 km,
  R4, R8, R10 and range continuity move toward Earth or hold, except R7 and R9 on seed 1337
  (29.5 to 29.8; 6.9 to 6.6). Continuity at 400 km is 41.0 and 42.8 against Earth's 42.9 and
  relief v60's 35.2 and 38.4. Ranges above 1,500 m stand on 34.3 and 34.0 % of leading coasts
  (Earth's trench coasts 28 %, relief v60 15.7 and 14.6 %); the crest's median height is 2,138
  and 1,952 m against Earth's 3,838 m.
- At 800,000 nodes, product builds of both seeds before and after, the same figures move the
  same way: continuity at 400 km 36.0 → 42.8 and 38.3 → 43.4, land above 2 km 1.7 → 3.0 and
  2.1 → 2.6 %, rough lowland (R8) 14.0 → 11.4 and 13.5 → 11.7, leading coasts with a range
  above 1,500 m 19.8 → 35.0 and 19.5 → 37.2 %, crest height 1,803 → 2,358 and 1,792 →
  2,137 m. The sea-floor figures hold (main within 0.04 points and 6 m; seed 1337 FS2
  30.30 → 30.53).
- **A continuous crest can close a basin.** At 800,000 nodes seed 1337 gains a terminal
  lake of 0.60 M km² behind the range that now runs unbroken along its southern continent's
  east coast (relief v60's largest lake there: 0.10 M km²). The lake rule makes it; lakes
  are read again on the next 3.2M builds
  ([report](../research/2026-12-04-the-coastal-crest-in-the-product.md#at-800000-nodes)).
- **Five digests are re-pinned:** two in `tests/test_planet.py` and three in
  `tests/test_planet_rivers.py`. The first two are the sea-floor example's: the land
  changed, so its rivers carry other sediment to the delta shelves. The landform example's:
  the margin's rock weight changes the texture, and the example draws no ranges, so the rock
  rule is not behind it. The rivers file's three, a tile and two windows without rivers:
  the parent changed (the centre is still lowland). A test of the regional channel beds now picks the first of the 30
  largest inland river steps whose premise holds, as a changed parent made its first
  choice flat.
- **The new relief exposed a window fault and an entry dip** in drawn rivers, found by the
  river tests in the full suite. A window closed its rim at a drawn river's own mouth: fixed
  as regional `planet-blended-tiles-v45`
  ([ADR-0129 revision](0129-inherited-rivers-do-not-leave-beside-their-entry.md#revision-2026-12-04-a-drawn-river-leaves-a-window-at-its-own-mouth)).
  A tile's course on a low reach starts up to 65.9 m below the planet's course line against
  a bound of 60 m: accepted for now, its test an expected failure
  ([accepted for now](../strategy/accepted-for-now.md#5-authored-geography-limits-accepted-by-design)).
- `procedural_forcing` takes 1.9 s at 200,000 nodes against 1.4 to 1.5 s: the coast is
  smoothed on a coarse sphere of 60,000 points, the closing rate and the push are Gaussian
  means along their lines, and the crest is drawn once.
- A range drawn across a plate belt stands at its drawn height: the composite-range test's
  rms miss is within the 7 % bound (8.3 % without the rock rule).
- **What stays open:** continuity at 400 km on the main seed (41.0 against 42.9) and the
  height of coastal crests (about 2 km against 3.8 km); neither has a mechanism
  ([accepted for now](../strategy/accepted-for-now.md#37-range-continuity-on-the-main-seed-and-the-height-of-coastal-crests)).
  The gates are read on the next 3.2M builds.
