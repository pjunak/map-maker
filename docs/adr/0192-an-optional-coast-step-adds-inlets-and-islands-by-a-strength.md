# ADR-0192: An optional coast step adds inlets and islands by a strength

- Status: accepted 2026-12-14
- Date: 2026-12-11
- Builds on: ADR-0085 (planet relief on a sphere mesh), ADR-0090 (regional coast detail
  below the drawing's precision) and ADR-0095 (the refined coast exported as a source
  map). Takes up the item decision [D29](../decisions/sea-and-coast.md) deferred: coast
  detail by coast type and bays at drowned valleys.

## Context

A drawn coast is smoother than a real one. Against its own coast smoothed over 25 km,
Earth's coast on the planet's 12 km mesh is 1.64 times longer, holds 620 land bodies
above 150 km² where the smoothed line keeps 57, and has its detail in a few districts:
half of the 300 km stretches gain under 23 %, a tenth more than double. The planet keeps
the drawn coast exactly, and zoomed maps add only detail below the drawing's precision
(ADR-0090), so nothing in the product adds inlets and islands of 12 to 150 km.

A trial on Earth's own smoothed coast
([report](../research/sea-and-coast/2026-12-11-coast-step-on-earth.md)) compared the sources such a
step could use. What it measured:

- Flooding generated relief only drowns, and needs five to eight times Earth's bay area
  to reach Earth's coast length. Noise shapes reach the length as rounded blobs that move
  two to three times Earth's area.
- The sea let in along the full build's own rivers, plus islands as a population of their
  own, both stronger in the same districts, reach Earth's figures: coast length 1.69
  times the line, half of the shore within 8 km of it (Earth 8 km), 668 land bodies above
  150 km², inlets long and thin.
- A coarse build cannot stand in for the full one: it gives the coastal fields (former
  ice 0.99 correlation per 300 km of coast) but no shapes, since inlets need rivers on
  the full mesh.
- Coast type explains 8 % of where Earth's coast is intricate. Cold coasts are more
  intricate (median 1.6–1.7 times the line; warm 1.1–1.3), with a spread inside each
  class as wide as the difference.

[Adoption evidence](../research/sea-and-coast/2026-12-14-coast-adoption.md) includes the paired second-build
scorecard and the production seed checks.

## Decision

1. **The step is optional and separate from the build.** `map-maker world coast BUILD
   --output NEW.svg` (and an action in the World tab) reads a completed planet build and
   writes a new SVG source map. Nothing runs unless the author asks; a build never
   changes its own coast.
2. **Adoption stays the author's**, as in ADR-0095: the authored world and the build are
   unchanged, and the new map counts once the author imports it as a world and builds
   again. The order is: build, coast step, import, second build. The writer, the
   ownership of shapes by territory and the round trip are ADR-0095's; the new map
   declares the mesh spacing as the coast detail it carries, so zoomed maps add only
   finer detail.
3. **One strength, from 0 to 2; 1 is Earth-like.** At 0 the output is the drawn coast.
   At 1 a coast drawn to 25 km precision gets about Earth's length and island counts (the
   trial's values). Between them the reach of inlets and the number of islands grow with
   the strength, and the coast's length nearly in step with it (1.12, 1.27, 1.45 and 1.65
   times the line at 0.25, 0.5, 0.75 and 1). Above 1 is for worlds more broken than Earth
   (the owner's wish, 2026-12-13): the excess over 1 is added on every coast, detailed or
   not, inlets stop growing longer at 1.25 and widen into funnel bays, and at 2 the coast
   is about 1.5 times as long as Earth's with three times its islands
   ([report](../research/sea-and-coast/2026-12-11-coast-step-on-earth.md#strength-above-1)). The seed
   and the mesh stay fixed, so a higher strength extends what a lower one made and does
   not redraw it.
4. **Two sources, each with its own switch.**
   - *Inlets:* land on a river of the build (drainage above a threshold) within a reach
     of its mouth, measured along the river, becomes sea.
   - *Islands:* sea near the coast becomes land where a noise, raised in the districts
     and lowered with distance from the coast, passes a threshold. The noise is laid out
     in space, not along the shore, and the threshold rises in narrow waters, so gulfs
     and straits stay open. There are two populations: small islands near the shore,
     which may join it, and larger ones up to 300 km out, which keep 30 km of water
     from drawn land.
5. **Strength sits in districts.** A seeded field with a lognormal spread scales both
   sources, so most of the coast changes little and a few districts change much. A
   switch, on by default, favours coasts with former ice in the build. The fields do not
   decide more than that; a later version may let the author paint districts.
6. **A coast that is already detailed changes less.** The strength is scaled twice: by
   a measure of the whole coast, one per source, and by each 300 km stretch's length
   against its own 25 km-smoothed line. The whole-coast measures are the coast's length
   against that line for the inlets (nothing is added at Earth's 1.64), the islands of
   150 to 2,000 km² already there for the near-shore islands, and those of 2,000 to
   50,000 km² for the offshore islands (nothing is added at Earth's count per length of
   line). The step fills what is missing and leaves drawn detail alone. The stretch's
   measure alone was not enough: a quarter of Earth's stretches are as smooth as a drawn
   line; and length alone did not see islands already drawn.
7. **Only features the mesh holds.** Inlets and islands are at least a node wide (12 km
   on a 3.2M-node planet). Fjords, rias, skerries and barriers below that stay with the
   zoomed maps and are not part of this decision.
8. **Preview before writing.** The step reports, and the app draws, the coast it would
   write with the length gained, the area moved each way and the islands added. It
   computes from the kept build in about a minute; no coarse build is used.
9. **A build keeps its former ice,** as a hashed optional majority mask
   in `former-ice-v1.npy`. Without it the step reports that ice weighting is off.
10. **Reproducible.** The same build, strength, switches and seed give the same file. The
   seed derives from the master seed under a stage identifier of its own
   ([seeds](../terrain-seeds.md)), and the step has its own algorithm identifier.

## Adoption gates

Measured with Earth's land first, then on Aethelara. On Earth's land the first four are
met ([report](../research/sea-and-coast/2026-12-11-coast-step-on-earth.md#the-gates-of-adr-0192)):
the length rises steadily from no change at 0; Earth smoothed over 12.5 km comes to
1.69; 82 % of inlets keep a river of half the first build's size. On
Aethelara the coast gains 16 % at strength 1 and the inlets read as estuaries. A first
island source filled narrow gulfs and ringed small islands there; the one in item 4 does
not ([report](../research/sea-and-coast/2026-12-11-coast-step-on-earth.md#the-step-on-aethelara)), and
the figures here are with it and with item 6's measures: three seeds 1.60 to 1.67 and
608 to 670 bodies, of which 133 to 151 above 2,000 km² (Earth 155), Earth's real coast
+3 % with no island added. The owner judged Aethelara's result good by eye at full
strength (2026-12-13). The paired scorecard retained every passing required gate.

- At strength 1 on Earth's 25 km line: coast length 1.5 to 1.8 times the line, land
  bodies above 150 km² within a quarter of 620, bays and land outside the line each
  under 1.5 times Earth's (2.89 and 4.13 km² per km), on three seeds.
- At strength 0 the output's land equals the input's on the mesh; length and island
  count rise with the strength without a fall.
- On Earth's real coast as input, a step at strength 1 lengthens the coast by under a
  tenth (item 6 works).
- In the second build, four inlets in five receive a river of half the size of the
  first build's river at their head.
- The second build passes the gates the first passed.

## Consequences

- A finished world costs one more planet build: about 8 minutes at 3.2M nodes, and the
  kept ground of the first build (ADR-0188) cannot be reused, because the land changed.
- Authored content tied to the coast (drawn ranges, lakes, wonders near the shore) may
  fall into new sea or onto new islands. The step lists what it would drown, and the
  import reports conflicts as it does now.
- A world with a history is a new world after adoption; histories are built on the
  second build.
- Known misses: new islands lie nearer the coast than Earth's and the large ones are
  rounded, the most intricate stretches are more intricate than Earth's, and the
  island measures of item 6 are whole-world counts, blind to where the islands are.
- The step does not smooth its input. On Aethelara, smoothing the drawn coast over 25 km
  first ends at the same coast length at strength 1 but replaces drawn detail (46 of 160
  large islands, a fifth of the coast's length) with generated detail; a lower strength
  on the coast as drawn keeps the drawing
  ([report](../research/sea-and-coast/2026-12-11-coast-step-on-earth.md#lower-strength-or-a-smoother-drawn-coast)).
- Detail is placed by a seeded draw, not by geography; only the statistics are Earth's.
- A fifth of the inlets have no river of their size in the second build: they read as
  bays, not estuaries.
- With one detailed and one smooth continent, the smooth one gets less than it would
  alone, because the whole coast's detail scales the strength.

## Alternatives considered

- **Changing the coast inside the build** (erode, change the land, erode again in one
  run). Rejected: the build's land would no longer be the authored input, the author
  could not see or edit the result in a drawing program, and regional levels read the
  coast from the source map.
- **A coarse build first, then one full build.** Rejected on measurement: a 225,000-node
  build lengthens the coast by 1–5 % when flooded and has no rivers fine enough for
  inlets. It could return as a preview of districts only.
- **Flooding the build's relief, or warping the coast with noise.** Rejected on
  measurement (see Context).
- **Placing detail by coast type alone.** Rejected: it explains 8 % on Earth at this
  scale; kept as a weight for former ice.
- **Applying the strength everywhere alike.** Rejected: it spreads detail evenly where
  Earth concentrates it.

## Refinement, 2026-12-31: islands made one by one

The owner chose this over the noise of item 4 and ruled out copies of Earth's islands, since
they could be recognised. The algorithm is `river-inlets-and-chained-islands-v2`
([measures](../research/sea-and-coast/2026-12-31-coast-step-second-version.md#1-islands-made-from-earths-statistics)).
Where this section differs from the text above, it holds.

- **Item 4, islands.** One population of 150 to 12,000 km², made one by one from Earth's
  numbers: how many to a length of coast, sizes, length over width, distance from the shore.
  Two in five follow another island along its axis, because Earth's lie in chains. Each is
  one body that touches no drawn land and stays 30 km from the planet's volcanic islands.
- **Item 3, strength.** The islands stand in one fixed order and the strength says how many
  of them are made, so a higher strength keeps those of a lower one.
- **Item 5, districts.** The islands have a district field of their own. Former ice no longer
  favours them: on Earth it does not (0.63 islands per 1,000 km against 0.87 elsewhere). The
  switch acts on the inlets.
- **Item 6, existing detail.** Drawn islands take the first places of their size class, for
  the world as a whole, and long ones can start a chain. A stretch that is already intricate
  gets fewer of the islands up to strength 1.
- **The reach of inlets** is 12 km instead of 10 in a middling district. The noise also made
  headlands, which had supplied some of the coast's length.
- **Islands beyond 300 km** are left to the planet's volcanoes. So the count at strength 1 is
  measured against Earth's 467 land bodies without its 153 far ones, instead of against 620.

| At strength 1 on Earth's 25 km line, three seeds | Earth | Now | Before |
|---|---|---|---|
| Coast length over the line | 1.64 | 1.53 to 1.56 | 1.60 to 1.67 |
| Land bodies above 150 km² | 467 near, 620 in all | 453 to 460 | 608 to 670 |
| Islands of 150 to 500, 2,000 and 12,000 km² | 202, 121, 68 | 197 to 200, 124 to 127, 66 to 67 | 266, 163, 80 (one seed) |
| Bays inside the line, km² per km | 2.89 | 2.0 to 2.2 | 1.8 to 1.9 |
| Land outside the line, km² per km | 4.13 | 1.3 | 2.7 (one seed) |

Earth's real coast gains 3 % in length and no island. On Aethelara the coast
gains 17 % at strength 1 (16 % before) and 280 land bodies. Strengths 0.5, 1 and 2 each keep
the islands of the one below.

**Open.** Land outside the line fell further below Earth's: headlands and deltas are missing
([deltas](../research/sea-and-coast/2026-12-31-coast-step-second-version.md#2-deltas-at-the-mouths-of-great-rivers)).
The second build and its river check (four inlets in five) were not run again with the
longer reach. Chains do not follow the strikes of ranges.

## Refinement, 2026-12-31: headlands and coves

The algorithm is `inlets-headlands-coves-and-islands-v3`
([measures](../research/sea-and-coast/2026-12-31-headlands-and-deltas.md)). Where this section differs from
the text above, it holds.

- **Item 4, a third source with its own switch:** headlands, and coves that mirror them. On
  Earth the two are alike in number, area and shape, so one maker does both. A spur hangs on one
  stretch of shore: it closes no strait and cuts no neck. The islands' switch now only acts on
  islands.
- **Deltas get no rule.** At this scale Earth's river mouths have less land outside the line
  than other shores, and the step already leaves about as many great mouths without a bay.
- **Items 3 and 5, inlets.** The reach is 2 km in a middling district instead of 12, and spreads
  more from district to district (exponent 2.5 instead of 1.5): most coasts have hardly any,
  a few have long estuaries. At strength 2 a mouth is 30 km wide instead of 80, because
  the funnels merged and drowned whole districts.
- **Items 3 and 6** hold for headlands and coves as for inlets: they use the same measure of the
  detail already there, and a higher strength keeps what a lower one made.

| At strength 1 on Earth's 25 km line, three seeds | Earth | Now |
|---|---|---|
| Coast length over the line | 1.64 | 1.63 to 1.65 |
| Land bodies above 150 km² | 467 near, 620 in all | 425 to 439 |
| Bays inside the line, km² per km | 2.89 | 2.53 to 2.65 |
| Land outside the line, km² per km | 4.13 | 3.56 to 3.61 |

Earth's real coast gains 4 % in length. On Aethelara the coast gains 19 % at strength 1.

**Open.** The river gate is missed: in a second build 73 % of inlets, not four in five,
receive a river of half the first build's size (87 % of those of four nodes or more). Rivers
without an inlet shift too, but mostly by less than 50 km
([measures](../research/sea-and-coast/2026-12-31-headlands-and-deltas.md#the-second-builds-rivers)).
Chains still do not follow the strikes of ranges.

## Refinement, 2027-01-01: rivers held in inlets

Where this section differs from the text above, it holds
([measures](../research/sea-and-coast/2027-01-01-rivers-held-in-inlets.md)).

- **The step saves three files:** the SVG, the new world (`.world.json`) with its frame and
  continents, and a geology recipe (`.geology.json`) for it. They open and build as they are.
- **The recipe holds the rivers of the inlets** as drawn rivers (ADR-0183), each the finished
  planet's main stem. The rest of an empty recipe changes nothing, so the planet still places its own ranges,
  margins and sea floor. They are ordinary drawn rivers: the author can move or delete them.
- **The build's own geology is carried over,** its continents matched by name. Its drawn rivers keep their place,
  and no inlet river is added beside them. One that the new coast breaks is reported.
- **The river gate is passed:** 81 % of inlets on Earth's coast, one seed, and 87 % of those of rivers above
  20,000 km². Without the recipe it is 73 %. On Aethelara's coast with the recipe it is 82 %.

**Alternatives.** Holding only the 128 largest gives 75 %. Holding them apart from the recipe, in a file of
their own or marked as natural, would need a new input or a new recipe version, and the author could not edit them.
