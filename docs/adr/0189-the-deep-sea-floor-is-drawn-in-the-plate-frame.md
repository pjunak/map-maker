# ADR-0189: The deep sea floor is drawn in the plate frame

- Status: accepted (experimental product path); the first of its parts (P1) is built,
  the margins (P2) and the ocean-scale provinces (P3) follow
- Date: 2026-12-03
- Refines the sea floor of
  [ADR-0186](0186-the-sea-floor-follows-earths-depth-by-age.md) (its depth spread and
  abyssal hills are replaced) and the relief of authored sea areas of
  [ADR-0182](0182-the-sea-floor-takes-authored-profiles.md). Relief algorithm
  `sphere-mesh-stream-power-v58`.
- Evidence: [the sea floor in the plate frame](../research/2026-12-03-sea-floor-in-the-plate-frame.md)
  (a prototype recombined on kept ground of a 3.2M-node build, with Earth measured on its
  12 km mesh), after the
  [ceiling test](../research/2026-12-03-sea-floor-fabric-ceiling.md).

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

### Following parts

- **P2: margins** by margin type and the size of the land part (shelf, slope and rise
  lengths at coast-segment scale) in place of the shelf-width and slope-length noise, and
  the coastal trench on the side the land's plate moves to.
- **P3: provinces.** Continental fragments, ridge-born plateaus of massifs, hotspot tracks
  with head plateaus in place of the current plateau outlines, and arcs behind closing
  boundaries.
- **P4:** builds of both seeds at 800k and 3.2M nodes, the scorecard's new measures and a
  refit of the depth gates.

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
