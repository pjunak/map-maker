# ADR-0189: The deep sea floor is drawn in the plate frame

- Status: accepted (experimental product path); its first parts (P1, P2) are built,
  the ocean-scale provinces (P3) follow
- Date: 2026-12-03
- Refines the sea floor of
  [ADR-0186](0186-the-sea-floor-follows-earths-depth-by-age.md) (its depth spread and
  abyssal hills are replaced) and the relief of authored sea areas of
  [ADR-0182](0182-the-sea-floor-takes-authored-profiles.md), and the margins of
  [ADR-0153](0153-continental-slopes-vary-and-rise-to-the-plates-floor.md) (P2). Relief algorithm
  `sphere-mesh-stream-power-v58` (P1), `-v59` (P2).
- Evidence: [the sea floor in the plate frame](../research/sea-and-coast/2026-12-03-sea-floor-in-the-plate-frame.md)
  (a prototype recombined on kept ground of a 3.2M-node build, with Earth measured on its
  12 km mesh), after the
  [ceiling test](../research/sea-and-coast/2026-12-03-sea-floor-fabric-ceiling.md).

## Context

The planet's deep sea floor read as isotropic mottling: noise about its depth for age
(ADR-0186) and abyssal hills of `fbm3`, the same in every direction. Earth's floor at
12 km reads differently: a grain along the plates' flow lines, fracture zones on small
circles about the spreading poles, an axis whose relief follows the spreading rate,
seamounts in clusters and chains, and flat plains on old floor near passive margins. A
prototype drew these in the frame of the plates and came near Earth's measures for trace
persistence and wander, seamount counts and clustering, and the old-floor flat share,
while the depth gates held within a weak long wave.

## Decision

The deep sea floor is drawn in the frame of the ridge pair that made its crust. The port
comes in parts; this decision covers the whole of it, with the first part's rules in full.

### P1: the ridge frame and the deep floor's texture

1. **Ridge frame.** `plate_sea_floor_age_myr` returns, per node, the frame of its nearest
   ridge node's pair: the pair's relative rotation pole, the pair, the local full opening
   rate |ω_rel × r| at the ridge node, the signed distance across its segment's axis
   (`across`), the radius times the node's own colatitude about the pole (`along`), the
   age, the first-order segment, the distance to the segment's nearer edge, which side of
   that edge is older and the edge's prominence (`jump`). Segments are indexed by the
   node's own colatitude (they were indexed by the ridge node's), so fracture zones lie
   on small circles about the pole, as on Earth (Morgan 1968). Segment spacing (300 km),
   offsets (±120 km), the forcing seeds (+1701 / +1702), the half rate and the age's
   construction are unchanged. Transforms fade out below 12–20 mm/yr full rate.
2. **Fabric** (sea-floor seed + 2111–2113, 2131, 2141–2146). Second-order traces along the
   flow: trace k of a pair at (k + 0.5 + jitter) × spacing along the pole coordinate,
   spacing 55 km (slow) to 70 km (fast) by the pair's median rate, jitter 0.35, a wander of
   40 km at 300 km of spreading, on and off at 900 km, strength varying at 350 km, base
   strength 0.4–1.0; each a Gaussian trough of w = 1.3 mesh spacings with a crest of 0.3 on
   one side at 1.7 w. The field sums every trace that reaches the node, so it is
   continuous. Traces fade where the flow line's radius of curvature R |tan θ| is under
   2,000–4,000 km and on ultraslow ridges. Isochron-parallel hills (25 × 110 km) at 0.4 of
   the traces' rms fill the rest; where traces are off an isotropic remainder (45 km) takes
   over, lowered by 0.3. Rough and smooth patches (600 km, × 0.6–1.4) modulate the whole.
   The rms σ is Earth's 24–160 km band rms by full rate, 161 m at 34 mm/yr and 103 m at
   154 mm/yr, log-interpolated and held outside, times 1.2.
3. **Fracture zones.** A trough of 650 m × `jump` straddling the age step, w = 2.2 mesh
   spacings, full on the older side and 0.35 on the younger, with a ridge of 0.45 of it
   4.5 spacings out on the older side.
4. **Plains.** Fabric and fracture zones deeper than a pond level are filled, and what
   stands above it is draped by 0.4 P. The level falls from 3σ to −1σ as P rises;
   P = max(smoothstep(age, 40, 100 Myr) × (1 − smoothstep(coast, 1,200, 2,200 km)),
   0.9 × (1 − smoothstep(past the shelf edge, 250, 700 km))) × passive, where passive rises
   from 400 to 1,000 km from any trench of the floor deeper than 1,500 m (the coastal and
   ocean-ocean trench terms).
5. **Axial relief** (seed + 2151), beyond 80 km past the shelf edge: a rift valley of
   1,500 m at 25 mm/yr falling to none at 70 mm/yr, inner floor w = 2 spacings, 1.3 ×
   deeper at segment ends and 1.35 × at traces, with crests of 0.35 at 4.5 spacings broken
   along the axis on each side; a high of 300 m rising between 60 and 90 mm/yr, w = 2.5
   spacings, lowered at traces.
6. **Seamounts** (seed + 2161–2163), subtracted last, on sea more than 250 km past the
   shelf edge: 16 per 10⁶ km², heights a power law over 1.2–5 km with exponent 1.6,
   Gaussian σ = 1.4 spacings × (h / 2 km)^0.3. They stand in provinces covering 12 % of
   that sea (blobs of 700 km and streaks of 120 × 900 km along the flow), denser on old
   floor (× 0.5 → 1 over 20–100 Myr), half of them in chains of 3–9 along the flow at
   20–80 km steps, and in weak clusters near slow axes. Centres are drawn on the unit
   sphere from the seed.
7. **Composition.** The fabric and fracture zones fade in over 50–250 km past the shelf
   edge. The order is: margins and trenches (as in v57); ocean plateaus, seas behind
   narrow openings and back-arc basins (ADR-0186, unchanged); the filled fabric and
   fracture zones, the axial relief, then the seamounts; the floor's minimum depth of
   20 m; then the long wave; then the minimum depth again.
8. **The long wave replaces the depth spread.** A field of `fbm3` at frequency 6 with
   three octaves (seed + 2201), at unit standard deviation at sea, centred to a zero
   median in each age band of the far sea and with its deeper side halved, times
   200 m on young floor rising to 800 m on old (e-folding 40 Myr), faded in like the
   fabric. Its amplitudes were fitted on the prototype by least squares over every age
   band's p10, p50 and p90 against Earth's depth by age. The spread of ADR-0186 (fbm3 at
   frequency 12, 350–700 m) and the isotropic abyssal hills (`fbm3(seed + 909)`,
   120–400 m) are removed, as is the 500 m fracture trough on the old segment field.
9. **Authored sea areas** (ADR-0182). `relief_m` is now the fabric's rms σ in the area,
   blended across its edge; shelf seas keep their texture up to the coast. Fracture zones
   take the setting's fracture factor; the long wave, the axial relief and the seamounts
   scale with the share of structure kept. All act before the residual pass, so targets
   still hold.
10. **Without an opening boundary at sea** there is no ridge frame; the floor follows the
    fallback age and has no texture.
11. The relief algorithm becomes `sphere-mesh-stream-power-v58`.

### P2: margins by type and the coastal trench

`planet_sea_margins` holds these rules; relief `sphere-mesh-stream-power-v59`.

1. **Lengths per coast point.** Coast points are sea nodes within 1.3 mesh spacings of
   land. Each gets a shelf width, a slope length and a rise length:
   the passive and active medians (shelf 45 / 12 km, slope 75 / 45 km, rise 300 / 40 km)
   blended in log by the margin type, times exp(σ z) and clipped to 6–300, 12–300 and
   15–1,500 km. z is smooth noise of unit spread at 300 km along the coast (forcing seed
   + 7071 / 7081 / 7091), and for the shelf 0.45 × that plus 0.95 × a regional draw at
   2,000 km (+ 7072); σ is 1 (shelf), 0.7 (slope) and 0.9 (rise).
2. **Margin type** is the coastal ranges' margin weight (leading edges × the strike
   field, unchanged, so the land does not move), averaged over the coast points within
   a 150 km ball, so it also takes the coast across straits and narrow peninsulas.
3. **Land-part size.** Each length is multiplied by a share that rises from 0.15
   (shelf), 0.5 (slope) and 0.1 (rise) at 10⁴ km² to 1 at 10⁶ km² (smoothstep in log
   area) of the land part, connected over mesh edges, nearest the coast point. Small
   islands rise from the deep with an insular shelf and no sediment rise.
4. **Offshore** each sea node takes the Gaussian-weighted mean, in log, of its 24
   nearest coast points' values, weighted by their distance beyond the nearest over
   40 km + 0.35 × the nearest's distance. Delta shelves still widen the shelf, and
   authored shelf widths and slope lengths still replace the procedural ones in their
   areas (ADR-0182); the rise stays procedural there. The floor is composed as before
   (ADR-0153's shelf, slope with its foot and rise to the plate's floor) with these
   lengths in place of the shelf-width noise (`fbm3(seed + 707)`), the slope-length
   noise (`fbm3(seed + 808)`) and the fixed 350 km rise, which are removed.
   **Where the margins of several lands reach a sea node, the shallowest floor stands**
   (an island on a continent's shelf sits on the shelf). Beside the margins of the
   nearest land, each node gets those of the land parts of at least 10⁴, 10⁵ and 10⁶ km²
   alone (`LAYER_AREA_M2`), spread from their own coast points as above and measured
   from their own coast: the mesh's coast distance plus how much farther that coast is.
   A layer is computed only where the previous one's 24 points include a smaller part;
   elsewhere it equals it. Each layer's floor (margin, and the trench's wall and trough
   of 6 drawn on it) is composed, and the shallowest stands. The minimum of continuous
   floors is continuous, so no seam forms where the nearest coast changes from one land
   to another: before this a sea node took the narrow margin of an island 100–250 km off
   a continent's 300 km shelf and the shelf's edge fell 4.7 km over one or two edges.
   What follows the margins reads the margin that stands: per node the least distance
   past a shelf edge and the shallowest shelf over the layers, both continuous. The
   fabric, the plains, the axial relief, the seamounts and the long wave fade in by that
   distance, authored areas take their depth targets on it, and authored shallow floors
   are levelled across that shelf; read from the nearest land's layer alone, they drew
   deep-sea relief on a continent's shelf about an island.
5. **Profile shape.** Slope and rise each fall as 1 − exp(−(d / L)^1.4)
   (`margin_fall`, `MARGIN_SHAPE`) instead of one exponential: the slope from the shelf
   edge over its length, the rise from one slope length past the edge, at the foot,
   over its length. Earth's median depth by distance past the shelf edge asks one
   exponential for e-folds of 139, 81, 63 and 44 km at 12, 37, 62 and 125 km; its
   passive and active medians fit the exponent at 1.40–1.44 and 1.37. The lengths in 1
   were set by measuring the recombined 3.2M floor both ways (coast segments and depth
   past the edge by margin type), not against the scorecard's gates.
6. **Coastal trench.** The land's envelope is the land and the sea nodes where more
   than 6 % of the nodes within 100 km are land; it keeps islands over about 2,000 km²
   and narrow peninsulas and fills bays. Each envelope node has an offset: 78 km, the
   envelope's offset off a straight coast, times the size share of the land part nearest
   it (0 at 10⁴ km², 1 at 10⁶ km², as in 3). The trench distance is the least, over the
   envelope's nodes, of the distance to the node plus its offset (the straight distance
   to the envelope plus what the offsets add to the least path along mesh edges): where
   one land governs it is that land's distance plus its offset, and it does not step
   where the nearest land changes. Inside the envelope it runs on to the coast (the offset less the distance to
   the envelope's edge). Weight = margin type × front × a fade off wide shelves; the axis
   lies 110 km past the shelf edge on the trench distance, within 450 km. The fade takes
   the weight to nothing between shelves 100 km wide and 205 km wide, where the axis plus
   three seaward half-widths would meet the 450 km reach, so nothing is cut there. A shelf
   that wide is a passive margin's or a delta's, and on Earth trenches filled by sediment
   lose their relief as well. The trough is 3.5 km × weight × a Gaussian of the distance
   past the axis, 45 km wide seaward and 25 km landward. **Inner wall:** landward of the
   axis the margin becomes one wall of the margins' own shape (`margin_fall`) from the
   shelf edge to the margin's depth at the axis, half the axis's distance past the edge
   long (Earth's active margins fall so: 56 km, half the 110 km from their edge to the
   trench). The axis's distance is taken past each layer's own shelf edge, with no
   minimum however near the edge the axis lies, so the wall meets each layer's margin at
   the axis without a step. The wall replaces the margin in a share
   smoothstep(weight, 0, 0.25), whole from weight 0.25, so the short slopes of small land
   parts give way to it, and the margin returns without a step where the trench ends. A wall down to the trench's own depth (the
   margin's depth at the axis + 3.5 km) was tried and not adopted: it overshoots Earth's
   active medians by 350–1,140 m at 0–100 km past the edge, which follow a wall to about
   the plate's depth; the trench shows as a narrow landward flank instead.
   The front is smoothstep 0.1–0.5 of the cosine between the motion of the nearest land
   node's plate and the envelope's outward direction at the node: the trench lies on the
   side the land's plate moves to, with no ring round an island. Each node off the
   envelope within the reach, and each sea node inside it, takes the mean of that over
   the trench nodes within a fixed 50 km ball (`FRONT_BALL_M`), weighted
   (1 − (d / 50 km)²)², so the front does not step where the nearest land or its plate
   changes and is the same at every mesh size; a node with none in its ball takes the
   nearest's. The ocean-ocean trench is unchanged.
7. The relief algorithm becomes `sphere-mesh-stream-power-v59`.

**Departures from the prototype.** Land parts are connected over mesh edges with the
mesh's node areas (the prototype joined land nodes within 1.5 spacings with equal areas;
0.7 % of the kept ground's land nodes fall in a part of another size). Values are spread
to sea nodes only. The noise is scaled to unit spread over the whole sphere, not over the
coast points: on a world with little coast the prototype's scaling blew the draws up (a
150 km island on a test sphere got a 145 km active shelf). The island offset of the
trench (in 6) is one of the prototype's two named follow-ups: the axis of the coastal
trench lay a median 100 km off land parts under 2 × 10⁴ km² and now lies 186 km off them
(169 km at 2 × 10⁴–10⁵ km², 157 km at 10⁵–10⁶ km², 123 km off larger land, where the
prototype's lay 128 km off), within Earth's 100–200 km from the arc. The other
follow-up, a passive rise e-fold of 260 km, was not adopted: in its trial the measured
passive rise median stayed at 75 km (Earth 131). The profile shape (5) and the start of the rise at the foot are not the
prototype's: with one exponential, lengths that met Earth's segments near the edge left
the floor 500–700 m too deep 0–150 km past it.

### Following parts

- **P3: provinces.** Continental fragments, ridge-born plateaus of massifs, hotspot tracks
  with head plateaus in place of the current plateau outlines, and arcs behind closing
  boundaries.
- **P4:** builds of both seeds at 800k and 3.2M nodes, the scorecard's new measures and a
  refit of the depth gates (the 0–25 km gate stands 2 m above its band after P2).

## Alternatives considered

- **Flow geometry orthogonal to the isochrons** (fracture zones along the age gradient):
  its along coordinate is the owner's position, which drew blocky bricks.
- **Fabric as band noise:** too faint, or beaded troughs one node wide, or hard scratches.
- **Traces as wide troughs** (2.2 spacings): they merge at Earth's spacing into corduroy.
- **Plains by a clip:** about 12 % flat everywhere against about 30 % on old Atlantic
  floor.
- **A drape of 0.75:** Earth's old-floor flat share, but the far sea's p10 leaves its band.
- **Even bead strings of seamounts, or seamounts spread evenly:** replaced by tight
  provinces streaked along the flow (nearest neighbour over random 0.53–0.58, Earth's
  0.54–0.58).
- **The long wave ungated** (the prototype's): it also moves shelves and slopes by
  hundreds of metres; it fades in with the fabric instead, which leaves the far sea as
  the prototype had it.
- **The three nearest traces only** (the prototype's): on coarse meshes, where troughs
  are wide, a trace leaving that set steps the field; every trace that reaches a node is
  summed instead (five at 3.2M nodes, more on coarser meshes).

## Consequences

- At 10,000 km the deep floor reads as a sea floor: a grain along the flow, fracture zones
  meeting the isochrons obliquely on oblique ridges, an axis whose relief follows the
  rate, clustered seamounts, plains on old floor. The isotropic hills are gone. The long
  wave still shows as broad pale and dark patches: in the prototype's two 10,000 km
  windows the 160–1,000 km band holds 1.4–1.7 times the rms of the 24–160 km band,
  against 3.8 before and 1.0–1.2 in Earth's Atlantic and Pacific.
- Measured by recombining the product's floor on the kept ground of a 3.2M-node build
  of relief v56, not on a planet build of v58: the far sea holds 7.84 % at 200–3,000 m,
  25.62 % at 5–6 km and 38.94 % at 4–5 km, with depths of 3,567 / 4,672 / 5,633 m at
  p10 / p50 / p90, all inside the scorecard's bands. Depth by age misses Earth's by at
  most 157 m (median) and 196 m (p90); its p10 misses by 707 m on floor of 120–140 Myr
  (420 m at worst without the long wave). The long wave's amplitudes were fitted on the
  whole prototype and are refitted in P4, once P3 has replaced the plateaus.
- The fabric reproduces the prototype's: band rms on young far sea by rate within 16 m,
  seamounts over 1 km 5.6 per 10⁶ km² against 5.8, the flat share by age 8–20 % against
  9–20 %. The sea floor of a 3.2M-node planet takes 25.8 s against 17.3 s.
- Ages change: segments follow each node's colatitude, so the age step moves onto the
  fracture zone (median change 2.1 Myr on the prototype's ground). The sea-floor age map
  and everything placed by age (plateau eligibility) move with it.
- Coarse meshes draw wide traces (widths are in mesh spacings); the texture is meant for
  the 3.2M mesh and reads as softer relief below it.
- Seamounts of this decision are the floor's own; `planet_volcanism`'s volcanoes and
  seamounts still stand on it and are unchanged.
- Aethelara and its history are rebuilt once on the new relief.
- **P2, measured on the same kept ground.** Before the two departures below the margin
  fields equalled the prototype's on the median and the floor without the long wave lies
  within 25 m of the prototype's by coast distance. With the fitted lengths, shape,
  inner wall and shallowest-floor rule, margins against Earth (km, p25 / p50 / p75):
  passive shelf 19 / 31 / 69 (Earth 6 / 31 / 56; P1 19 / 56 / 131), passive slope to
  3 km 50 / 75 / 112 (50 / 75 / 138), passive rise 50 / 125 / 312 (38 / 131 / 412);
  active shelf 19 / 19 / 31 (6 / 12 / 19), slope to 3 km 50 / 56 / 62 (38 / 56 / 88),
  rise 34 / 50 / 66 (25 / 38 / 75), pale band 69 / 81 / 81 (53 / 69 / 106), on 1,147
  passive and 28 active segments. The median depth past the shelf edge on passive
  margins lies within 250 m of Earth's passive median at 0–500 km, shallower at every
  distance and most at 25–50 km: 572 / 1,729 / 2,690 / 3,215 / 3,537 / 3,896 / 4,256 m
  against Earth's 663 / 1,974 / 2,856 / 3,288 / 3,581 / 3,975 / 4,341 m at 0–25 / 25–50
  / 50–75 / 75–100 / 100–150 / 150–300 / 300–500 km. The passive rise's upper quartile
  stays short: longer rises would take the floor 300–500 km out above Earth's. The rise
  was 450 km before the shallowest-floor rule (4): with the rule, islets along a
  continent's coast no longer narrow its margin, the floor came up (212 m at 150–300 km)
  and 300 km restores the fit. The far sea's median depth by age lies 115–309 m deeper
  than Earth's (P1 within 160 m), most on floor of 100–140 Myr; the worst misses are
  325 m (p10), 309 m (median) and 338 m (p90).
- **Active margins come within 190 m of Earth's to 100 km past the edge and lie too
  deep beyond.** Their median depth past the edge is 717 / 2,020 / 3,232 / 4,118 / 4,943
  / 5,250 / 5,317 m, against Earth's active 743 / 2,126 / 3,420 / 4,149 / 4,636 / 4,841 /
  5,093 m: 26–188 m shallower at 0–100 km, and 307, 409 and 224 m deeper at 100–150,
  150–300 and 300–500 km, past the trench's axis (110 km past the edge). The class
  counted as active is not the same as before the fade off wide shelves and the
  ball-averaged front: 28 segments, where there were 36. That miss stays open.
  The inner wall (6) closed the earlier excess of the slope with the rise stacked on it
  (840 m at 25–50 km, 830–900 m at 50–100 km); the active slope to 3 km has Earth's
  median (56 km) but a narrower spread.
- **Some sea gates stay out of their bands, by decision.** With margins of Earth's
  passive length and shape the shelf share is 4.14 % (P1 7.53 %; band 6.18–9.75 %), the
  far sea at 200–3,000 m 3.37 % (7.84 %; 7.48–11.20 %) and at 5–6 km 30.84 % (25.62 %;
  19.23–30.32 %). **The median depth 0–25 km past the shelf edge is 523.1 m, 2 m above
  its band (343.3–521.0 m)**; at 25–50 / 50–75 / 100–150 / 300–500 km it is in band
  (1,624 / 2,586 / 3,529 / 4,250 m), as are the 4–5 km share (40.88 %) and the far
  sea's p10 / p50 / p90 (3,667 / 4,793 / 5,686 m). No term is added for the misses; P3
  owns the shares, and P4's refit of the depth gates takes up the 0–25 km band. Earth's passive margins alone are 663 / 1,974 / 2,856 m deep 0–75 km past
  the edge, above those bands: Earth's pooled figures and its shelf share are carried by
  sea the planet has little of. Its shelf (0–200 m) by margin class, in % of all sea,
  Earth against the planet: shelf seas (no 3 km within 1,500 km) 2.73 against 1.00,
  polar coasts 0.91 against 0.18, unmeasured coast (islands, narrow seas) 1.89 against
  1.29, passive 1.48 against 1.64, active 0.07 against 0.03; 7.08 against 4.14 in all.
  Earth has 1.67 km of coast per 1,000 km² of sea, the planet 1.24; at the planet's
  coast density Earth's shelf share would be about 5.3 %. Passive shelves are Earth's
  width per km of coast (38.8 km² per km against 37.6). Earth's shelf seas are flooded
  continental crust in narrow and polar seas, which P2's margins do not make; P1 met the
  gates with margins three times as
  long as Earth's by the segment measure. The prototype with the same margins and no
  provinces misses alike (shelf 2.7 %, far sea at 200–3,000 m 3.3 %). P3's shelf seas,
  fragments, plateaus, tracks and arcs, and P4's refit, are meant to carry the shallow
  share.
- Midway between coasts the 24 nearest coast points switch from one coast to the other,
  so the nearest land's lengths step there (the prototype's rule does the same). The
  floor does not: the shallowest of the layers stands (4). The floor between two lands
  of the same size class still follows the nearest one's lengths; the rise is nearly
  complete midway between coasts farther apart than about 600 km, so it barely shows.
- Without the plate-frame relief the largest step between neighbouring sea nodes within
  450 km of the coast on the 3.2M floor is 4,214 m and the steepest gradient there
  387 m/km, under the step test's bound of 412 m/km (shortest slope 6 km); no edge
  exceeds it. With it the steepest is 614 m/km and two edges exceed the bound, both at
  lon −140.8°, lat −19.6°, 264 km off the coast: the plate-frame relief's, left to P3 or
  P4. Over all sea edges the largest step is 4,496 m and the 99.99th percentile 2,294 m.
- The sea floor of a 3.2M-node planet takes 42 s against 26.5 s for P1 (margins 7.4 s,
  four spreads of the coast points, one per layer; the trench's distance and front
  4.4 s: two runs over the mesh's edges and the ball mean), 2.26 GiB traced against 1.54.

## Revision 2026-12-04: package 3 starts with enclosed basins drawn one by one

Three analyses of shelf seas, node by node and basin by basin, on Earth's 3.6M mesh and on
kept 3.2M ground of relief v56 with the v59 floor
([report](../research/sea-and-coast/2026-12-04-shelf-seas-basin-by-basin.md)), changed how package 3
begins. Decisions taken on these results:

- **A rule per node is not adopted** (an enclosure rule, crust definitions from the plate
  model). Enclosure finds where Earth's shelf seas lie, but half of what it selects is
  deep. The planet's plate model has no sea that no ridge made. No definition from
  ridges, trenches and the land envelope finds Earth's continental sea well enough to
  place shallow water (precision 0.595 for the envelope against no age, 0.34 as a depth
  rule from the predicted edge). On the planet both flood every enclosed basin, and 71 %
  of the shelf the crust rule adds lies on floor deeper than 2 km today.
- **Which enclosed basin is shallow is history the planet does not have.** The owner can
  say it: an authored sea area with the setting `shelf-sea`, `marginal-basin` or
  `deep-basin` sets any basin ([ADR-0181](0181-geology-recipe-version-3.md),
  [ADR-0182](0182-the-sea-floor-takes-authored-profiles.md); in the product today). **The
  default for a basin nobody authored is a seeded draw, basin by basin, at Earth's
  frequency by latitude:** a chance of 0.28 below 40° and 0.69 from 40° up (Earth's
  enclosed basins, 9 of 32 and 25 of 36 mostly shallow), a drawn basin shallow throughout
  on Earth's shallow-basin profile, falling to the neighbouring floor on its open side.
  **This is the next product step of package 3 and is not built yet.** On the kept
  ground over 20 seeds it adds 2.6 / 4.4 / 6.8 Mkm² (min / median / max) and takes S1
  to 4.90 / 5.40 / 6.10 %: below its band (6.18–9.75 %) at the median and in every seed.
  FS1 stays at 3.4 to 3.5 %, FS2 at 30.7 to 30.8 %, the far sea at 275.2 to 276.4 Mkm²,
  and the largest step is 270 m/km, under the bound of 412. About half of the shelf it
  makes lies on floor deeper than 2 km today: a drawn basin is shallow throughout, as
  Earth's shallow basins are, and the planet's basins are deep.
- **A flat chance of 0.5 is not taken.** Latitude is the only basin measure that moves
  Earth's frequency. The caveats: few basins, small Arctic channels that are not
  independent of one another, former ice not testable.
- **Shelf length by coast class is not adopted.** It adds 0.13 % of the sea, and widening
  each segment alone makes a 543 m/km step, above the bound.
- **What stays short is the drawn world's coast, not a missing rule:** its northern polar
  coast (4,257 km against Earth's 32,995 km) and its shelf-sea class coast (54,682 km
  against 113,782 km). That part of the shelf gate's miss is accepted for now
  ([accepted for now](../strategy/accepted-for-now.md#36-the-shelf-share-on-the-drawn-world)).

**The order of package 3 becomes:** enclosed basins by the seeded default first; then the
provinces that carry the far sea at 200 to 3,000 m (continental fragments, ridge-born
plateaus, hotspot tracks, arcs), each scored on its own: the provinces under "Following
parts" above come after the basins. Package 4 is unchanged.

## Revision 2026-12-04 (second): the basins' default is built

The seeded default above is in the product as relief `sphere-mesh-stream-power-v62`, in
`pipeline/planet_sea_basins.py`, called at the end of `authored_ocean_floor`. The
[report](../research/sea-and-coast/2026-12-04-shelf-seas-basin-by-basin.md#9-the-default-in-the-product-relief-v62)
has the rule in full and the measures. In short:

- **The rule.** A sea node is enclosed where at least 0.7 of 16 rays meet land within
  1,000 km. Each connected core (enclosed sea 60 km and more from the coast) is a basin
  with the enclosed sea nearest to it through enclosed sea; basins under 50,000 km² are
  not drawn. A basin is shallow with chance 0.28 where its area-weighted centre lies
  below 40° of latitude and 0.69 from 40° up. A drawn basin takes Earth's shallow-basin
  depth by coast distance where that is shallower, and outside it the floor falls
  linearly to the floor already there. A basin not drawn keeps its floor beyond a drawn
  neighbour's fall. An authored sea area with a setting other than `automatic` blends the
  changed nodes back by its weight; land is unchanged.
- **Differences from the prototype, and why.** The open side reaches 90 %, not 100 %, of
  the way at 436 km, which is Earth's measure (all the way at 484 km). That puts FS1
  about 0.1 point above the prototype's (median 3.570 against 3.497 with the prototype's
  100 %). Basins join their cores by metres, not by hops (FS1 3.561 with hops); a node in
  two falls takes the nearest basin's (identical to the prototype's shallowest on the
  kept ground).
- **The draw's key and its cost.** The draw is keyed by the `planet.sea-floor` stage seed,
  a stream of its own and the cell of a 300 km cubic grid that holds the basin's centre.
  It does not depend on the basins' order or labels, and the same world at another node
  count keeps a basin's draw unless its centre crosses a cell. Two basins whose centres
  share a cell share one number, which is rare from 50,000 km² up. No stage identifier is
  added. At 3.2M nodes the sea floor takes 49.6 s against 40.7 s.
- **Result** (kept 3.2M ground, 20 seeds, median and range): shallow added 4.47
  (3.02 to 5.77) Mkm², S1 5.43 (5.01 to 5.80) %, below its band in every seed; FS1 3.57,
  FS2 30.74, far sea 275.89 Mkm². The largest step at a changed node is 512.8 m/km (514.8
  before the draw), the flank of a small shallow patch 436 km from land that the floor
  already held; it is not one of the plate-frame edges named above, and what makes it is
  not determined.
- **What remains of package 3:** the provinces that carry the far sea at 200 to 3,000 m
  (continental fragments, ridge-born plateaus, hotspot tracks, arcs), each scored on its
  own. The shelf gate's remaining miss is the drawn world's coast
  ([accepted for now](../strategy/accepted-for-now.md#36-the-shelf-share-on-the-drawn-world)).

## Revision 2026-12-04 (third): ridge-born plateaus are built

The sea floor's ocean plateaus are ridge-born plateaus of massifs, in the product as
relief `sphere-mesh-stream-power-v63` (`ocean_plateaus` in
`pipeline/planet_sea_features.py`), in place of the outlines dropped on old floor. The
[report](../research/sea-and-coast/2026-12-04-ridge-born-plateaus.md) has the rule, the fit and the
evidence. In short:

- **The rule.** Six provinces per 123.2 M km² of eligible sea (floor 35 to 140 Myr old,
  over 500 km from land), which is Earth's density; the fraction is rounded by a draw
  (7 or 8 provinces on the measured world). Each province is 3 to 8 massifs laid out in
  the frame of its ridge pair (along the isochron and the flow line), on one side of the
  axis, with smooth flanks (profile power 6 to 8) and no rim, tops 1.5 to 3.6 km deep and
  600 m of top relief. A half lifts only its own side of its ridge pair and fades out
  over `max(100 km, 2.5 node spacings)` towards the other side, at the axis and at seams.
  70 % of provinces try a conjugate half across the axis, found by walking the flow line
  to the axis crossing. Each province draws from its own stream of the `planet.sea-floor`
  stage seed (no stage identifier is added) and draws every value before the mesh is
  read, so what one mesh refuses changes nothing else; between meshes all but at most
  one province are shared.
- **Differences from the prototype, and why.** The count follows Earth's density in place
  of a fixed seven; the first massif is kept short of the axis, as the later ones are;
  the sign of the way to the axis is read from probes 500 km either way (the prototype's
  100 km flipped on test meshes, because a transform segment's offset jumps the
  distance); the 0 to 2 top edifices are dropped (the fabric's seamounts stand there);
  the fade replaces a clip at the sign change of `across_m`, which cut walls of up to
  2,144 m/km at seams (131 to 401 m/km now, under the bound of 412); and the walk along
  the flow line replaces the turn by twice the gap, which lands short of the axis or in
  another pair. The shape fits Earth's plateaus in radius (437 against 428 km), top
  (2,734 against 2,900 m) and flank (87 against 91 km); solidity (0.73 against 0.54) and
  top relief (1,270 against 1,600 m) stay off, and solidity did not move in 14 variants.
- **Conjugates wait on a defect of the ridge frame.** `plate_sea_floor_age_myr` takes the
  ridge's nodes on both plates of an opening boundary (the other plate's boundary nodes
  have a distance of −0.0, which passes `across_m >= 0`), and the ordered pair number
  gives the two flanks of one ridge reversed numbers, each with a positive side: 99.0 %
  of ridge-boundary edges have the reversed number across them, and only 1.9 % of ridge
  length has two flanks wider than 500 km in the frame, where one pair per boundary
  would give 46.6 %. So on the measured world no province keeps a conjugate. The fabric,
  the ages and the fracture zones read the same frame, so its fix is a change of its own
  with its own evidence; it is not part of this change.
- **What remains of package 3:** the frame's fix first, then hotspot tracks with head
  plateaus, continental fragments and arcs, each scored on its own. The far-sea
  difference between the 3.2M build and the recombined floor is explained by volcanism
  (islands and shallow tops added after the sea floor).

## Revision 2026-12-04 (fourth): one ridge pair for both flanks of a ridge

The ridge frame's defect named in the third revision is fixed, in the product as relief
`sphere-mesh-stream-power-v64` (`plate_sea_floor_age_myr` in
`pipeline/planet_sea_floor.py`). The
[report](../research/sea-and-coast/2026-12-04-one-ridge-pair-for-both-flanks.md) has the evidence. In
short:

- **The rule.** The ridge's nodes are the opening-boundary nodes on one plate of each
  boundary, the lower-numbered one (`plates.plate < plates.across_plate`). Both flanks of a
  ridge share one pair number, one pole and one set of transform segments; the ridge
  plate's flank is the positive side and every other node the negative side. The tectonics
  is unchanged.
- **Why identity and not the sign.** Both plates' boundary nodes lie at a distance of zero,
  and the sign of −0.0 is no choice: `across_m >= 0` took the other plate's nodes as well.
  An ordering of the plates tells them apart, and gives the pair one number from either
  flank.
- **What it changes.** Segments and offsets are drawn once per ridge, not once per flank,
  so fracture zones continue across the axis (the same segment across ridge edges 3 to 8 %
  before, 97 to 99 % after, on a small test planet). Every segment has zero-age floor on
  one side of its boundary only (30 to 40 % of pair-and-segment groups had none before).
  On the measured 3.2M ground, ridge nodes fall from 12,204 to 6,715 and ridge length with
  two flanks wider than 500 km rises from 1.9 to 47.4 %. Plateau conjugates are kept: 0 to
  10 over 20 sea seeds, in 7 of them (none on the world's own seed). No gate changes side;
  FS1 rises from 3.604 to 3.723 %. One of 32 opening boundaries has no ridge now (two
  nodes at the edge of the opening threshold); kept, as the simpler rule.
- **What it leaves open.** Depth by age is the one reading that got worse: the median at
  120 to 140 Myr is 308 m deeper than Earth's (241 before) and the 10th percentile at 90 to
  100 Myr is 441 m shallower (283 before). The depth law was fitted on the defective
  frame's ages; its refit belongs to package 4 and is accepted for now. The whole floor's
  steepest step rises from 617 to 882 m/km, at one axial nodal deep that the axis now
  carries (judged plausible for a slow ridge); it joins the open item on plate-frame edges
  over the step bound of 412 m/km.
- **What remains of package 3:** hotspot tracks with head plateaus, continental fragments
  and arcs, each scored on its own.

## Revision 2026-12-04 (fifth): hotspot tracks with head plateaus

Package 3's second province is built, in the product as relief
`sphere-mesh-stream-power-v65` (`pipeline/planet_sea_tracks.py`, called from
`pipeline/planet_sea_floor.py`). The
[report](../research/sea-and-coast/2026-12-04-hotspot-tracks-on-the-sea-floor.md) has the evidence. In
short:

- **The rule.** Where a plate carried floor over a fixed plume it left a track: an
  aseismic ridge on floor that was young then, a lower and narrower ridge with a chain of
  edifices on floor that was old, a swell near the plume, a shallow moat beside the load,
  and at 40 % of the old ends at sea a head plateau (a ridge-born plateau's half). The
  plumes are the tectonic plumes (the volcanism stage's chains and the land's flood
  basalts; a tectonic track has no sea-floor edifices, the volcanism stage's volcanoes
  stand on its ridge) and sea plumes of the sea floor's own (14 over the 267.5 M km² of
  sea at least 400 km from land on the measured world, on-ridge with chance 0.3). A track
  ends at its life, land, sea within 150 km of land, younger floor or another plate. Each
  track draws from its own stream of the `planet.sea-floor` stage seed; no stage
  identifier is added.
- **Tracks are the floor's last step, and why.** A track is a load on the finished floor,
  after the fabric, the basins and the shallow basins, and what it lifts stays 300 m deep
  (a smooth cap), so it makes nothing shallower than 200 m (zero on every one of 20 sea
  seeds). Placed among the sea features, before the fabric, the tracks added 0.024 M km²
  shallower than 200 m: the fabric's hills and seamounts were drawn on top of floor lifted
  to the cap.
- **The authored order.** With authored seas: the floor, the shallow basins, the tracks,
  then the authored targets. An authored area scales the tracks by the share of structure
  it keeps and its targets are met after them, so met targets stay met (with the tracks
  after the targets they moved by up to 76 m against a tolerance of 1 m); there the area's
  own targets decide the depth, not the tracks' cap.
- **Fitted to Earth,** as the prototype measured it: ridge crest 1.43 km, a sea plume's
  chain 1.81 km high and 60.1 km wide at half crest. The chain's crest (a little under
  Emperor's 1.9 km) and the moat (0.162 km against 0.13 km) are left as they are.
- **Gates.** On the own seed FS1 rises from 3.723 to 4.630 % (still under its band of 7.48
  to 11.20) and FS2 falls from 30.544 to 27.717 %, inside its band, and inside on all 20
  sea seeds. S1 does not move. The tracks' own steps stay under the bound (at most 157.2
  m/km on the own seed, 276.0 over the seeds). `ocean_floor` at 3.2M nodes takes 49.9 s
  (the tracks 3.0 s).
- **What it leaves open.** The 10th percentile of depth at 90 to 100 Myr is 569 m
  shallower than Earth's (441 before), accepted for now to package 4's refit of the depth
  law; the worst median miss falls from 308 to 195 m. An on-ridge plume's bank at the cap
  looks too smooth by eye. A tectonic track's finished look with the volcanism stage's
  volcanoes is not verified (no 3.2M build of v63 to v65 exists; the evidence floor is
  recombined before volcanism). On coarse meshes a chain on old floor is narrower than the
  node spacing: a limit of the mesh.
- **What remains of package 3:** continental fragments, then arcs, each scored on its own;
  FS1 is still 2.9 points under its band.

## Revision 2026-12-04 (sixth): continental fragments

Package 3's third province is built, in the product as relief
`sphere-mesh-stream-power-v66` (`pipeline/planet_sea_fragments.py`, called from
`pipeline/planet_sea_floor.py`). The
[report](../research/sea-and-coast/2026-12-04-continental-fragments-on-the-sea-floor.md) has the
evidence. In short:

- **The rule.** A fragment is a sliver of continental crust rifted off a passive coast and
  carried seaward as the ocean opened. Where its weight is full it replaces the floor down
  to its top, so the fabric under it goes; it never deepens the floor. Count and areas
  follow Earth's 14 submerged continental parts, as the prototype measured them: their
  number per area of sea at least 400 km from land, their areas in rank order scaled to a
  sum of `FRAGMENT_SHARE` (0.024) of that sea. A draw is moved to the nearest passive
  coastline of a land part over 1 M km² (floor at the coast older than 30 Myr, within 300
  km), and carried along the flow line of the coast's ridge pair towards the axis by a gap
  (log-normal through 220 / 420 / 1,300 km) plus half its short axis. The reach to a
  passive coast is read to the coastline, not to the coast node. Each fragment draws from
  its own stream of the `planet.sea-floor` stage seed; no stage identifier is added.
  Without a ridge frame there are no fragments.
- **The order, and why.** Floor and fabric, shallow basins, continental fragments, hotspot
  tracks, then (authored seas only) the authored targets. A fragment replaces the fabric
  under it, so it follows the fabric; a track that crosses a fragment lifts it as it
  lifts any floor, so the tracks stay last. An authored area scales the fragments by the
  share of structure it keeps, and its targets are met after them.
- **The shape.** 2 to 5 massifs of the plateaus' builder, long along the isochron (aspect
  1.6 to 3.2), the top 0.9 to 2.7 km below sea level, banks and troughs of 150 m rms,
  faded in over 100 to 200 km from land. What a fragment lifts stays 300 m deep, so it
  makes nothing shallower than 200 m (zero on every one of 20 sea seeds). The first build
  lifted each core to a level floor; the 150 m of relief is judged by eye, with no Earth
  figure on record, and set so the top is less rough between neighbouring nodes than the
  rough open floor beside it.
- **The stand-off and the fit.** A fragment stands off any land by half its short axis
  plus 200 km (the far end of the coast fade). Without it the coast fade removed half the
  nominal area at the median fragment, the fit needed `FRAGMENT_SHARE` 0.035 (2.15 times
  Earth's 0.0163) and the largest stood at 5.3 M km², twice Earth's largest. With it the
  area with weight over 0.5 is 0.639 / 0.818 / 0.949 of the nominal (p10 / p50 / p90), and
  0.024 gives 1.641 % of the gate's far sea at the median of 21 seeds against Earth's
  1.63 % (band 1.4 to 1.9 %).
- **Gates.** On the own seed FS1 rises from 4.630 to 6.330 % (6.021 % at the median of 20
  seeds), still under its band of 7.48 to 11.20; the fragments add 1.70 points of FS1
  (1.39 at the median) where Earth's carry 1.18. S1 does not move (5.794 %); FS2 goes from
  27.72 to 27.30 % and FS3 from 40.66 to 39.65 %, inside their bands. No changed node over
  the bound of 412 m/km was steepened. `ocean_floor` at 3.2M nodes takes about 56 s, the
  fragments 2.0 s.
- **What it leaves open.** The fragments' own nodes raise the 10th percentile of depth at
  80 to 120 Myr floor by up to 500 m (the worst p10 miss is 1,072 m, and 570 m without the
  fragments' nodes, the like comparison with Earth's fragment-free depth by age, an
  inference); the refit of the depth law is package 4's. The tops read as nearly flat and
  the outlines as too regular by eye (an hourglass of two smooth ovals), and a fragment
  can meet a margin feature at the shelf edge, since the stand-off is measured from land;
  both are to be looked at on the first 3.2M build of the new relief (package 4). Accepted
  for now: two meshes share about three quarters of the fragments (78 of 101 between 40k
  and 160k nodes), the gates being read to a node's spacing; the largest fragment is 1.4
  times Earth's largest on the own seed (the seeds' median is 2.37 M km² against Earth's
  2.49). The finished look is not verified (no 3.2M build of v63 to v66 exists; the
  evidence floor is recombined before volcanism).
- **What remains of package 3:** arcs, scored on their own; FS1 is still 1.2 points under
  its band on the own seed.

## Revision 2026-12-05 (seventh): island arcs

Package 3's last province is built, in the product as relief
`sphere-mesh-stream-power-v67` (`pipeline/planet_sea_arcs.py`, called from
`pipeline/planet_sea_floor.py`). The
[report](../research/sea-and-coast/2026-12-05-island-arcs-on-the-sea-floor.md) has the evidence. In short:

- **The rule.** Behind an ocean-ocean trench, on the overriding plate, stands the frontal
  arc; past the back-arc basin behind it stands the remnant arc, the older arc the basin
  split off. Both are ridges under water: a ridge lifts the floor towards its top, never
  deepens it, and whatever it lifts stays at least 300 m deep, so arcs make no land and
  nothing shallower than 200 m (zero on every one of 20 sea seeds); the volcanism stage
  stands the islands. The frontal arc's crest is about 150 km behind the trench axis
  (110 km behind the boundary), its half width 55 km and its top drawn from 0.4 to 1.9 km
  below sea level. The remnant arc's crest is 60 km past the back-arc basin's far edge,
  only beside a basin and 300 to 1,000 km behind the boundary, its half width 30 km and
  its top 1.5 to 3.3 km, faded in over 100 to 200 km from land and out where the nearest
  boundary changes. The noise fields use the `planet.sea-floor` stage seed with offsets of
  their own (4101 to 4105); no stage identifier is added.
- **The gate.** `ocean_trench_gate` gives where an ocean-ocean trench stands (the
  presence: closing boundaries away from land, in segments) and how deep it runs along
  strike (the strength, 0.55 to 1). The trench takes their product, as before (without
  arcs the floor equals v66, largest difference 0.0004 m). The frontal arc takes the
  presence alone: it stands where its trench stands, and its height does not follow the
  trench's depth. With the strength scaling its weight and lumps of 0.65 to 1 the top per
  profile came to 1.38 / 2.42 / 3.26 km (p10 / p50 / p90), the one profile measure outside
  Earth's range, because the crest rarely reached its weight of 1.
- **The order, and why.** Floor and fabric, shallow basins, island arcs, continental
  fragments, hotspot tracks, then (authored seas only) the authored targets. Arcs come
  after the fabric, as every step that lifts floor towards a top does, and before the
  fragments and the tracks, which lift them as they lift any floor. An authored area
  scales the arcs by the share of structure it keeps, and its targets are met after them.
- **The fit.** One round of four variants set the frontal arc's lumps and top, pooled over
  21 seeds: lumps 0.65 to 1 with a top of 0.6 to 2.4 km, lumps 0.8 to 1, a top of 0.4 to
  1.9 km, and both. Adopted: both (lumps 0.8 to 1, top 0.4 to 1.9 km), the variant whose
  median top (1,707 m) lies inside Earth's 0.4 to 1.9 km (the top-only variant's is 1,900.3
  m). FS1 points added 0.567 / 0.636 / 0.679 (min / median / max) where Earth's carry
  0.56. Without the remnant's fade where the nearest boundary changes, 1 or 2 changed
  nodes on 3 of 20 seeds were steepened past 412 m/km, up to 664 m/km; with it no changed
  node over 412 m/km is steepened on any seed.
- **Gates.** On the own seed FS1 rises from 6.330 to 6.963 % (6.971 % at the median of 20
  seeds), still under its band of 7.48 to 11.20; S1 does not move (5.794 %); FS2 goes from
  27.30 to 26.81 % and FS3 from 39.65 to 39.22 %, inside their bands. On profiles from 269
  trench-axis stations the frontal arc stands 160 km behind the axis, its top 1.70 km and
  its width 110 km (medians; Earth's about 150, 0.4 to 1.9 and 110); the remnant arc 650
  km behind, top 2.84 km, width 70 km (Earth's 450 to 850, 1.5 to 3.4 and about 60).
  `ocean_floor` at 3.2M nodes takes about 52 s, the arcs 0.52 s.
- **What it leaves open.** Back-arc basins take their segments from a field of their own,
  so a basin and its remnant arc can stand without a trench or frontal arc, and a basin
  reads as a rectangle by eye. The arcs' smooth crests, and their look with the
  volcanism stage's islands, are to be looked at on the first 3.2M build of the new relief
  (package 4); the evidence floor is recombined before volcanism and no 3.2M build of
  v63 to v67 exists. Depth by age: the worst p10 miss is 1,136 m (1,072 m before); the
  refit of the depth law is package 4's. Accepted for now: the share of the far sea near
  a trench at 200 to 3,000 m is 9.2 % on the own seed against Earth's 8.2 %, the arcs' FS1
  points a little over Earth's (0.63 against 0.56), and the frontal arc's flank lifts its
  trench's axis by up to 1.0 km at a few nodes (median 30 m).
- **Package 3 is complete:** ridge-born plateaus, hotspot tracks, continental fragments
  and island arcs are in. FS1 is still under its band (6.963 % on the own seed against
  7.48 %) and S1 is unchanged (5.794 % against 6.18 %); what is left belongs to package 4
  (the refit of the depth law on the corrected frame, then builds of both seeds).

## Revision 2026-12-05 (eighth): the depth refit and the builds; the port is complete

Package 4 is done, in the product as relief `sphere-mesh-stream-power-v68`
(`pipeline/planet_sea_floor.py` and `pipeline/planet_sea_features.py`: constants only). It
has two halves, a refit of the depth for age and of the long wave, and planet builds of
both seeds on the result. The
[report](../research/sea-and-coast/2026-12-05-sea-depth-refit-and-relief-v68-builds.md) has the
evidence. In short:

- **The refit replaces the fitted values of ADR-0186 and of the long wave's first fit; the
  form and the rule stay.** The law is still `RIDGE_DEPTH_M + SUBSIDENCE_M * sqrt(t)` up to
  `OLD_FLOOR_FROM_MYR`, then an approach to `OLD_FLOOR_DEPTH_M`, continuous at the join,
  and the composed floor's median still follows Earth's median by age while the curve
  itself lies deeper. The long wave is still centred to a zero median in each age band. No term or noise field was added. The law
  was fitted on a ridge frame that had a defect (fixed in v64) and the long wave on a
  prototype without the provinces; on v67 the far sea's median was deeper than Earth's in
  nearly every age band.

  | Constant | v67 | v68 |
  |---|---|---|
  | `RIDGE_DEPTH_M` | 2,871 | 2,765 |
  | `SUBSIDENCE_M` | 310 | 298 |
  | `OLD_FLOOR_DEPTH_M` | 5,678 | 5,537 |
  | `OLD_FLOOR_RATE` | 0.0286 | 0.0301 |
  | `OLD_FLOOR_FROM_MYR` | 17.6 | 19.4 |
  | `LONG_WAVE_YOUNG_M` | 200 | 276 |
  | `LONG_WAVE_OLD_M` | 800 | 587 |
  | `LONG_WAVE_AGE_MYR` | 40 | 138 |
  | `LONG_WAVE_DEEP_SIDE` | 0.5 | 0.6 |

  The law was fitted to Earth's median by age on the composed floor of the own seed, the
  long wave's p90 (0 to 140 Myr) and p10 (below 30 Myr) to Earth's over 21 sea seeds.
  `LONG_WAVE_DEEP_SIDE` stops at 0.6 so that the field stays skewed shallow, as the test
  states.
- **What the fit reached (own seed, recombined floor).** The mean signed miss of the
  median by age falls from +74.4 to +2.1 m (aim within 20 m: met); the worst misses
  p10 / p50 / p90 fall from 1,136 / 160 / 321 m to 947 / 93 / 377 m. Every band within 60
  m is not met: the bands older than 70 Myr miss by up to 93 m, changing sign from band to
  band where the provinces lift the median, which a monotone law cannot follow without a
  new term. The long wave's p90 is within 150 m in every band to 140 Myr (largest 78 m).
- **Gates on the recombined floor.** FS1 6.963 to 7.120 %, FS2 26.81 to 24.52 %, FS3 39.22
  to 42.52 %, S1 5.794 to 5.793 %; every gate that was inside its band stays inside. No
  step over the bound is new (largest 889.3 m/km, at an axial nodal deep). The two rule
  tests pass unchanged; two digests in `tests/test_planet.py` are re-pinned.
- **The builds.** Both seeds at 3.2M nodes (8.1 and 7.9 min, 6.74 GiB) and 800k nodes (3.2
  min, 4.40 GiB) are the first planet builds since v62. On the 3.2M builds FS2 is inside
  its band on both seeds (25.14 and 26.94 %), FS5 and FS6 moved inside on main, FS6 and
  FS9's p10 on seed 1337; no sea gate moved out of its band against v62.
- **Outside the band on the builds, and why.** S1 is 5.89 and 4.68 % (band 6.18 to 9.75):
  the drawn world's coast is shorter than Earth's (1.24 against 1.67 km per 1,000 km² of
  sea), and at Earth's coast density S1 would be 7.94 and 6.32 %. FS1 is 6.42 and 6.02 %
  (band 7.48 to 11.20): the planet equals Earth's aged ocean floor (6.34 %), and Earth's
  other 2.44 points stand on submerged continental crust and marginal seas. FS4 and FS5
  on seed 1337 are 534 and 1,730 m against band edges of 521 and 1,708.
- **The land is unchanged** (measured on both seeds, v62 build against v68 build): the
  drawn land mask, its elevation, rivers and lakes are identical; only volcanic islands
  differ, and with them their climate. A later change of the sea floor needs a new relief
  identifier, so planet builds, regional tiles and a history are rebuilt, but the drawn
  land, rivers and lakes come out the same.
- **Accepted for now** (numbers in
  [accepted for now](../strategy/accepted-for-now.md)): S1 and FS1 on both seeds, FS4 and
  FS5 on seed 1337, and the median depth by age within 93 m of Earth's instead of 60 m in
  the bands older than 70 Myr.
- **Open** (in [TODO](../../TODO.md)): the arcs read as ridges and the volcanism stage's
  volcanoes stand 100 to 150 km behind them; no volcano stands on a hotspot track; flat
  fragment tops; on-ridge plumes as smooth swells; box-shaped back-arc basins; smooth
  oval plateaus; cross-hatched fabric; FS1 1.3 to 1.6 points higher at 800k than at 3.2M
  nodes (cause not determined); the step at an axial nodal deep; the look measures not read on
  builds.
- **Package 4 is done, and with it the port is complete:** packages 1 to 4 are in the
  product and the builds of both seeds are scored. **The sea is closed for now** (the
  owner's decision of 2026-12-05); work on the geography returns to the other gates when
  the owner says so.
- **Tested directly the same day:** given Earth's own coastline, the generator makes a
  shelf share of 6.52 / 7.21 / 8.32 % (minimum / median / maximum of eight floors), inside
  Earth's band on every floor, so the drawn world's low S1 is its shorter coast's. Its
  shelf stands elsewhere than Earth's (about half shared on a map), and FS1 stays under
  its band on Earth's coastline too (5.85 to 7.31 %), so FS1's shortfall is not the
  coast's.

## Refined 2026-12-30: a seamount depends on the seed and its own place (relief v73)

The number of draws followed the area of the sea beyond the shelves, so one wider delta moved
every seamount. Candidates are now drawn over the whole sphere and each chain has its own
stream. The sea beyond the shelves only picks which edifices stand: a wider shelf removes
those under it and moves no other (all 5,322 remaining centres of a trial, against 2,005 of
5,124 before). Densities and provinces are measured over all water. Over 30 seeds the count
(5,204 against 5,248), the heights and the cover are as before; the count now varies between
seeds (standard deviation 173 against 42). A change of the coastline, the plates or the ages
can still shift densities a little.
