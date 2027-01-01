# The sea floor in the plate frame: a prototype on kept ground

2026-12-03. Question: can the sea floor read as Earth's at the planet's mesh when it is
built in the frame of the plates, with fabric, seamounts, plains, margins by type and
ocean-scale provinces, and can it still pass the sea gates? This follows the
[ceiling test](2026-12-03-sea-floor-fabric-ceiling.md) (step S0), which found that Earth
reads as Earth at 12 km. It covers ideas S1 (fabric in the plate frame) and S2 (plateaus
born at a ridge) of the [outside view](../reviews/2026-12-03-outside-view-on-geography.md#6-ideas-ranked)
and the sea-floor line of the plan's
[missing mechanisms](../../strategy/README.md#now-the-gates-missing-mechanisms).

Nothing in the product changed. The candidate is recombined on kept ground of the 3.2M-node
v56 build. The notes, sheets, logs and scripts are in the ignored folder
`artifacts/research-notes/sea-fabric-2026-12-03/`. Three stages were run, and their versions
are named here S1 (rounds r1–r4), S2 (r1–r7) and S3 (r1–r5). The latest candidate is S3-r5.

## Outcome

- **What reads right against Earth.** At 10,000 km the S3-r5 floor reads as a sea floor:
  clean margins, a ridge, a grain along the flow and clustered seamounts. The cloud
  mottling of today's floor is gone. Trace persistence and wander, seamount counts and
  seamount clustering are near Earth's mesh measures.
  Plateaus are lobed patches, not ovals. Small islands have a narrow insular margin.
- **What does not.** Only one hotspot chain per window stands out (Earth shows 2–3).
  Plateaus are too broad and too low. Island arcs barely show. Trenches beside small
  islands sit too close to them, and one active peninsula has none. The ridge band is
  fainter than the Atlantic's. Plains are still too few near passive margins.
- **Gates.** Of the far-sea gates the prototype scores, all pass on S3-r5 with its long
  wave except the shallow share at 200–3,000 m: 4.98 % against a band of 7.48–11.20 %. The
  shortfall is spread over every setting (below), and it cannot be closed by tuning one
  term. Today's floor passes it at 8.80 % with noise that this prototype removes.
- **Findings for the product.** The planet's active coasts lie far from its plate
  boundaries (median 737 km), so the trench keeps a rule of its own. Flow lines are as
  curved as Earth's, so plate motions need no change. The faint ridge is a drawing matter,
  not the age-depth curve.

## Method

### Ground without a planet build

- **Ground.** The 3.2M build `artifacts/aethelara/planet-3200k-v56-rift` (seed 20261006,
  mesh spacing 11.9 km, radius 6,000 km). Its mesh, land, coast distance and plates are
  rebuilt with the relief v57 code (a copy in `artifacts/w17/repo`).
- **Parts.** `planet_parts.py` reruns the first half of `plate_sea_floor_age_myr` and keeps
  what the code throws away: the owning axis node, the signed distance across the ridge,
  the pair's relative pole, the segment and the local full opening rate. It also computes
  the v57 floor as built and "quiet" (without its isotropic hills and depth spread).
  `s3_parts.py` splits the quiet floor term by term (coastal trench weight, ocean-ocean
  trench, plateau lift, enclosed-sea and back-arc lifts) and adds the plate fields (plate,
  boundary distance, signed distance, convergence, leading edge, rotations, plumes). The
  recomposed quiet floor equals the parts file's to 0.00 m.
- **Plate frame.** Each sea node gets a ridge frame: signed distance from its segment's
  axis (across), R × its own colatitude about its pair's pole (along), age, local full
  rate |ω_rel × r|, pair, segment, distance to the segment edge and which side is older.
  Age keeps the code's construction: signed graph distance less a per-segment offset over
  one global half rate. Only the segment of each node changes, so the age step lies on
  the fracture zone. The median age change from the code's age is 2.1 Myr (p90 6.2).
- **Floor.** `s3_build.py` recombines the floor from the parts: margins, trenches,
  fragments, provinces, the code's basin lifts, arcs, fabric, plains, axis, seamounts, and
  last a fitted long wave. It writes the candidate with and without the long wave.

### Earth

All Earth figures are made on the cached 3.6M-node Earth mesh (about 12 km spacing): ETOPO
2022 depths and the Seton et al. 2020 sea-floor ages sampled to the nodes. Plateau shapes
use eight provinces on 10 km grids (`w15_plateau_shape.py`). Margin and track profiles,
arcs, fragments and ridge profiles are measured on the same mesh.

### Windows and sheets

- 3,000 km windows at 6 km pixels, 10,000 km windows at 12 km pixels, drawn alike for
  Earth and planet (colour ramp and hillshade of the ceiling test, north up).
- Earth: the Mid-Atlantic Ridge (slow, 34 mm/yr full), the East Pacific Rise (fast,
  154 mm/yr) and the equatorial Atlantic at 3,000 km; the Atlantic and Pacific at
  10,000 km.
- Planet: the main window (61.0°E, 18.3°S, 62–69 mm/yr), a second ocean, "other"
  (145.0°W, 37.4°N, 74–78 mm/yr), and the polar stress window (179.8°W, 84.5°N).
- A margin sheet (`s3-margins-rN.png`) shows the coastal trench and the island margins.

### Measures

Window measures are taken on sea more than 300 km from land.

- **Band roughness:** rms of the depth-by-age residual at 24–160 km and at 160–1,000 km.
  **Long/short** is the second over the first.
- **A and A(flow):** band power at 48–160 km with wave vectors across the ridge strike (or
  across the local flow) over power along it, on two flank squares.
- **Traces** on flow-aligned flank squares of 1,200 km, 100–1,300 km from the axis: line rms
  (after a 300 km along-flow mean), remainder rms, spacing of troughs deeper than half the
  line rms, persistence (correlation of 50 km profiles at an along-flow lag, unshifted and
  at the best lateral shift within ±30 km) and wander (rms of that shift).
- **Seamounts:** local maxima of the depth high-passed at σ 50 km, counted per 10⁶ km² of
  far sea by height; nearest-neighbour distance over that of random points (nn / random);
  half-height radius; heights.
- **Flat share:** share of nodes whose proxy (depth less its Gaussian mean at σ 30 km) is
  below 15 m, by age and by coast distance.
- **Margins:** 100 km coast segments, median depth in 12.5 km bins of coast distance;
  shelf width, slope width to 2 and 3 km, rise width and the pale band. A segment is active
  where 6.5 km is passed within 400 km. Polar and shelf-sea segments are left out.
- **Depth by age:** p10 / p50 / p90 per age band on the far sea (200 km or more past the
  shelf edge), against Earth.
- **Sea gates** of [ADR-0180](../../adr/0180-accept-the-planet-against-an-earth-scorecard.md),
  scored on the far sea: the shares at 200–3,000 m (gate S1 of the sea design), 5–6 km
  (S2) and 4–5 km (S3), and the depth p10 / p50 / p90 at 800–1,200 km past the shelf edge
  (S9). The shelf share and the median depths at 0–500 km past the shelf edge were not
  scored by the prototype.
- **Shallow share by setting:** the 200–3,000 m share split into ridge axis (< 10 Myr),
  arcs and back-arcs (< 500 km of a trench), no oceanic age, wide rises (< 500 km past the
  shelf edge), plateaus, ridges and edifices (> 1 km above the age curve), swells
  (0.3–1 km above it) and ordinary floor, taken in that order.

## Earth's measures

### Fabric (3,000 km windows)

| Window | rms 24–160 km | rms 160–1,000 km | long/short | A (two flanks) |
|---|---|---|---|---|
| Mid-Atlantic Ridge (34 mm/yr) | 161 m | 152 m | 0.9 | 0.27 / 0.32 |
| East Pacific Rise (154 mm/yr) | 103 m | 117 m | 1.1 | 0.34 / 0.46 |
| Equatorial Atlantic | 167 m | 187 m | 1.1 | strike taken from the transforms |
| Atlantic (10,000 km) | 215 m | 255 m | 1.2 | |
| Pacific (10,000 km) | 197 m | 190 m | 1.0 | |

### Traces

| Square | rms m | line m | remainder m | spacing p25 / 50 / 75 km | corr. 50 / 200 km | shifted corr. 200 / 400 / 800 km | wander km |
|---|---|---|---|---|---|---|---|
| Mid-Atlantic Ridge | 131–141 | 72–78 | 92–98 | 48–54 / 60–66 / 84–94 | 0.50 / 0.04–0.07 | 0.17–0.34 / 0.24 / 0.10–0.20 | 17–22 |
| East Pacific Rise | 84–90 | 30–38 | 65–79 | 42–54 / 72–84 / 123–126 | 0.05–0.30 / −0.03 | 0.20 / 0.12–0.14 / 0.13–0.25 | 18–27 |

### Axis

Residual high-passed at 1,000 km, positive deeper: the Mid-Atlantic Ridge has a valley of
+420 m with crests of −100 to −160 m at 30–40 km; the slow equatorial Atlantic +1,200 m and
−670 m at 84 km. The East Pacific Rise has no high that the mesh resolves (within ±50 m).

### Seamounts (10,000 km windows)

| | > 500 m per 10⁶ km² | > 1 km | > 2 km | > 1 km at 0–5 / 5–30 / 30–80 / 80–200 Myr | nn / random (> 1 km) | half-height radius | height p50 / p90 (> 1 km) |
|---|---|---|---|---|---|---|---|
| Atlantic | 27.4 | 8.9 | 3.0 | 16.7 / 3.6 / 10.0 / 9.6 | 0.54 (91 / 167 km) | 18 km | 1,642 / 2,770 m |
| Pacific | 24.8 | 11.7 | 3.8 | 5.5 / 8.1 / 7.9 / 23.7 | 0.58 (85 / 146 km) | 17 km | 1,612 / 2,721 m |

The ratio of seamounts over 2 km to those over 1 km is 0.33. The Atlantic's near-axis peaks
over 1 km are mostly rift mountains.

### Plains (flat share)

| | 80–120 Myr | 120–200 Myr | coast 300–500 / 500–800 / 800–1,200 km |
|---|---|---|---|
| Atlantic | 29 % | 32 % | 23 / 24 / 19 % |
| Pacific | 13 % | 14 % | 16 / 17 / 15 % |

The Pacific shows no ponding signal; its trenches trap the sediment.

### Margins (km, p25 / p50 / p75)

| | Segments | Shelf | Slope to 3 km | Rise | Pale band |
|---|---|---|---|---|---|
| Passive | 1,048 | 6 / 31 / 56 (p90 106) | 50 / 75 / 138 | 38 / 131 / 412 | 69 / 106 / 206 (p90 344) |
| Active | 128 | 6 / 12 / 19 | 38 / 56 / 88 | 25 / 38 / 75 | 53 / 69 / 106 |

Along-coast correlation of the shelf width at 100–200 / 200–400 / 400–800 / 800–1,600 km is
0.71 / 0.59 / 0.46 / 0.28; of the slope width 0.56 / 0.31 / 0.17 / 0.06.

### Provinces

- **Plateaus** (eight provinces): equal-area radius 200–909 km (median 428); top (p25 of
  the core) median 2.9 km; rise 1.2–3.8 km (median 2.4); flank (20–80 %) 21–185 km (median
  91); solidity 0.39–0.80 (median 0.54); top relief p10–p90 0.6–2.2 km (median 1.6).
- **Hotspot tracks:** Hawaii relief 4.6 km, 60 km wide at half relief, swell about 0.7 km
  at 100–300 km; Emperor relief 1.9 km, 48 km wide; aseismic ridges (Ninetyeast, Chagos,
  Cocos, Nazca, Carnegie) 1.4–3.2 km relief, 108–456 km full width. About 12 tracks are
  longer than 1,500 km; a 10,000 km window shows 2–3 prominent chains.
- **Arcs** (Mariana, Izu-Bonin, Tonga, Kermadec, western Aleutians, South Sandwich, New
  Hebrides; 5–18 profiles each, from the deepest trench nodes towards the overriding
  plate): frontal arc crest 120–210 km behind the trench (median about 150), top 0.4–1.9 km
  (site medians), full width at half height 70–220 km (median 110); back-arc basin
  2.2–4.0 km deep; remnant arc 450–850 km behind the trench, top 1.5–3.4 km (median about
  2.5), width 30–150 km (median about 60). The remnant values are read from the median
  profiles; the per-profile pick is crude.
- **Continental fragments:** see the findings below.

### Ridge cross-profile

Median depth by distance from the axis (age < 1 Myr) in 5,000 km windows: Atlantic 3,161 /
4,523 / 5,059 m at 0 / 500 / 1,000 km; Pacific 3,114 / 3,787 / 4,102 m.

### Flow-line curvature

Radius of curvature of flow lines (perpendicular to the age gradient smoothed at σ 75 km)
on 3,000 km windows, sea of 2–60 Myr, p10 / p25 / p50 / p75 / p90 in km: South Atlantic
411 / 735 / 1,550 / 3,451 / 8,654; North Atlantic 568 / 994 / 2,290 / 5,086 / 13,518; East
Pacific Rise 389 / 852 / 2,476 / 9,145 / 35,351; South-East Indian 744 / 1,324 / 2,797 /
6,576 / 16,069; Pacific-Antarctic 234 / 500 / 1,367 / 3,341 / 8,440.

## Mechanisms

Each mechanism is a rule in the prototype's code: `s1_fabric.py` (frame), `s3_fabric.py`
(fabric, fracture zones, axis, seamounts), `s3_provinces.py` (margins, trenches, arcs,
fragments, plateaus, tracks) and `s3_build.py` (plains, long wave, composition). Results
are for S3-r5 unless a version is named.

### Fabric traces

- **Rule.** Second-order discontinuity traces run along the flow (small circles about the
  pair's pole). Trace k of a pair sits at (k + 0.5 + jitter) × spacing in the along
  coordinate. Its course wanders by smooth noise in the across coordinate. It switches on
  and off along the flow, and its amplitude varies. Each trace is a Gaussian trough with a
  small crest on one side; the field sums the three nearest traces, so it is continuous.
  Isochron-parallel hills fill the remainder. Amplitude is Earth's band rms by full rate.
- **Constants.** Spacing 55 km (slow) to 70 km (fast), jitter 0.35, wander 40 km at
  300 km, on/off at 900 km of spreading, amplitude variation at 350 km, base strength
  0.4–1.0: set so that the measured traces come near Earth's on the mesh (s2_earth).
  Trough w = 1.3 mesh spacings (full width at half depth 2.2 spacings), crest 0.3 at 1.7 w:
  mesh-tied judgement. Remainder 0.4 × the traces' rms, from Earth's line and remainder
  rms. Hill aspect about 4 (25 × 110 km; Goff gives 3–6). Band rms 161 m at 34 mm/yr and
  103 m at 154 mm/yr, log-interpolated (the Earth windows), × GAIN 1.2 (calibration for
  power the mesh and rasteriser lose). Trace gate = smoothstep(R |tan θ|, 2,000, 4,000 km)
  × smoothstep(rate, 12, 30 mm/yr): judgement, with the ultraslow limit from Dick et al.
  2003. Where the gate is off (11.7 % of the sea), an isotropic remainder at 45 km and 70 %
  of the amplitude is drawn.
- **Result (S2-r7, main / other windows).** Persistence and wander match Earth: wander
  19–21 / 20–26 km against 17–27; shifted correlation at 200 / 400 / 800 km 0.13–0.22 /
  0.21–0.25 / 0.06–0.20 in the main window. Trough spacing p50 is 90–114 / 108–153 km, 1.3–1.6 ×
  Earth's, because faint traces fall below the trough threshold. The remainder is too high
  on one flank of each window.

### Fracture zones

- **Rule.** Fracture zones lie along small circles about the pair's pole, as on Earth
  (Morgan 1968), indexed by each node's own colatitude. A trough straddles the age step at
  full depth on the older side, with a ridge of half its height 45 km out on that side.
  The depth scales with the code's offset-contrast rule (`jump`). Transforms are off below
  12–20 mm/yr full rate.
- **Constants.** The code's 300 km segments and ±120 km offsets; trough 650 m (S2), width
  2.2 mesh spacings.
- **Result.** At the main window's median obliquity of 44° isochrons and fracture zones
  meet obliquely and the axis becomes a staircase, as at oblique Earth ridges. Fracture
  zones are faint: the jump gate (offset contrast 0.15–0.6) leaves most of them weak, where
  the Mid-Atlantic Ridge shows one every few hundred km.

### Axis

- **Rule.** A rift valley whose depth falls with rate, deeper at segment ends and at
  traces; crests on each side broken by an along-axis noise; an axial high at fast rates,
  lowered at traces. Applied beyond 80 km past the shelf edge.
- **Constants.** Valley 1,500 m at 25 mm/yr full rate, none above 70 mm/yr; high 300 m
  rising between 60 and 90 mm/yr (Macdonald; Small 1994). 1.3 × deeper at segment ends,
  1.35 × at traces; inner floor w = 2 spacings, crests at 4.5 spacings broken at 45 km,
  high w = 2.5 spacings (judgement).
- **Result (S2-r7).** Main window (62–69 mm/yr): valley +225 m, crests −40 to −125 m,
  between the Mid-Atlantic Ridge's +420 m and the East Pacific Rise's none. The ultraslow
  polar axis is a segmented rift with broken rims, no longer a double rope.

### Seamounts

- **Rule.** Gaussian edifices with a power-law height. Centres are drawn on the unit
  sphere from the seed. They sit in provinces with streaks along the flow, denser on old
  floor; a share forms chains along the flow with jittered steps; weak clusters sit near
  slow axes.
- **Constants.** Count 16 per 10⁶ km² of sea more than 250 km past the shelf; heights
  1.2–5 km with exponent 1.6 (so > 2 km over > 1 km is about 0.33, as on Earth); σ = 1.4
  spacings × (h / 2 km)^0.3, half-height radius 20 km (Earth 17–18). Age weight × 0.5 → 1
  over 20–100 Myr. Provinces 700 km with streaks 120 × 900 km along the flow covering 12 %
  of the far sea; chains of 3–10 at 20–80 km steps. Counts and sizes are from Earth's
  windows; the province layout is fitted to Earth's clustering.
- **Result.** Over 1 km: 7.1 / 8.9 per 10⁶ km² (main / other) against Earth's 8.9 / 11.7.
  nn / random 0.53 / 0.58 against 0.54 / 0.58 (S2-r7 had 0.78). In close-up they read as
  Earth's second texture.

### Plains

- **Rule.** Band texture deeper than a fill level is filled, and relief above the level is
  draped. The level falls from 3σ to −1σ as a pond weight P rises.
  P = max(age term 40–100 Myr × (1 − smoothstep(coast, 1,200, 2,200 km)), 0.9 × the rise
  term within 250–700 km past the shelf) × passive, where passive rises from 400 to 1,000 km
  from a trench. Drape 0.4 × P.
- **Constants.** Age and coast limits from the flat shares measured on ETOPO with Seton
  ages; drape and level are judgement fitted against the S9 p10 gate.
- **Result.** Flat share (with the long wave, coast over 300 km) 24 % at 80–120 Myr and
  32 % at 120–200 Myr, against the Atlantic's 29 / 32 %. By coast distance 20 / 17 / 20 %
  at 300–500 / 500–800 / 800–1,200 km, against 23 / 24 / 19 %.

### Margins by type

- **Rule.** Shelf width, slope e-fold and rise e-fold per coast point are passive or active
  medians blended by the margin type averaged along 150 km of coast, times log-normal smooth
  noise at coast-segment scale (300 km; 2,000 km regional for the shelf). Each length is
  scaled by the size of the land part: from 0.15 (shelf), 0.5 (slope) and 0.1 (rise) of the
  continental value at 10⁴ km² to 1 at 10⁶ km². Values spread offshore from the 24 nearest
  coast points.
- **Constants.** Passive / active: shelf 45 / 12 km, slope 55 / 28 km, rise 180 / 30 km;
  σ shelf 0.45 + 0.95 regional, slope 0.7, rise 0.9; clipped to 6–300, 12–200 and 15–450 km.
  Medians and segment scale follow Earth's margin measures; the noise and the island
  scaling are judgement.
- **Result.** Passive shelf 6 / 19 / 44 km (Earth 6 / 31 / 56), slope to 3 km 38 / 62 / 88
  (50 / 75 / 138), rise 38 / 75 / 188 (38 / 131 / 412). Active segments 63 (Earth 128).
  Along-coast correlation of the passive shelf at 100–1,600 km 0.70 / 0.44 / 0.17 / 0.01
  (Earth 0.71 / 0.59 / 0.46 / 0.28). The medians fell with the island scaling, because
  islands now count as short-margined segments; continental segments alone were not
  separated. Small islands lost the dark halo of the full continental margin (2.9 km deep
  at 100 km with a 180 km rise in S3-r4).

### Trench rule

- **Rule.** An envelope of the land (land, plus nodes where more than 6 % of the ground
  within 100 km is land) keeps islands over about 2,000 km² and narrow peninsulas and fills
  bays. Depth = 3.5 km × along-coast margin type × front × exp(−((d_env + 78 km − shelf −
  110 km) / 45 km)²). Front is smoothstep 0.1–0.5 of the cosine between the land plate's
  motion and the envelope's outward direction, averaged over the 24 nearest nodes. The
  ocean-ocean trench stays as the product draws it.
- **Constants.** 3.5 km is the code's trench depth; the offsets, widths and the 6 % test
  are judgement.
- **Result.** Small active islands get a short trench arc on the side their plate moves
  to, with no ring and no stipple. Those arcs sit about 60 km from the land, where Earth's
  lie 100–200 km from the arc.

### Plateaus from massifs

- **Rule.** Ridge-born plateaus: 7 provinces on floor 35–140 Myr more than 500 km from
  land. Each is 3–8 massifs with log-normal areas; each new massif sits beside a random
  earlier one, the spread stretched along the isochron or the flow. Profile
  w = exp(−ln 2 · ρ^p); the lift is the maximum over massifs of w × (depth − top_k), with
  lower tops for smaller massifs, a taper towards the axis side, top relief and 0–2
  edifices on large massifs. 70 % have a conjugate half across the axis. Head plateaus use
  the same builder (2–5 massifs, radius 200–450 km) at 40 % of track ends at sea.
- **Constants.** Equal-area radius 220–700 km log-uniform; areas σ 0.7, summing to 1.25 ×
  the province; neighbour distance 0.5–0.95 × (r + r_parent); spread aspect 0.6–2, own
  aspect 0.6–1.7; p 2.5–3.5; tops 1.5–3.6 km, smaller massifs up to 1,800 m deeper; taper
  200–600 m; top relief rms 300 m at 80 km; conjugate size 0.35–1. The ranges follow
  Earth's eight provinces; the layout is judgement.
- **Result.** Solidity 0.61 (Earth 0.54), top relief 1.33 km (1.6): no outlined ovals. Too
  broad and low: flank 171 km (91) and equal-area radius 621 km (428). Of the setting
  "plateaus, ridges and edifices", 13 % lies at 200–3,000 m against Earth's 25 %.

### Hotspot chains

- **Rule.** The 8 tectonic plumes leave tracks along great circles of the plate motion; 14
  sea plumes leave tracks along small circles about the plate's rotation (30 % start on floor
  younger than 5 Myr and live 15–60 Myr, the others 40–130 Myr). A continuous ridge forms
  where the floor was young (8–35 Myr blend); volume pulses vary the relief; a swell decays
  over 25 Myr; edifices come in clusters of 1–4. Major tracks (tectonic, or longer than
  1,500 km) get a stronger ridge under the chain, denser and taller edifices near the plume
  and fewer gaps.
- **Constants.** Relief 1.4–2.8 km, half width 55–120 km, swell 0.5–1.1 km, moat 6 %;
  edifice heights 0.9–4.3 km; major tracks: ridge share 0.5 (others 0.35), density × 1.5,
  heights × 1.3 within 15–25 Myr of the plume, gap chance 0.15 (others 0.3). Ranges follow
  Earth's track profiles; the rest is judgement.
- **Result.** 18 tracks, 11 major, 853 edifices. One long chain stands out in the main
  window, built on a low ridge. Only 4 of the 8 tectonic plumes leave a track at sea, and
  few tracks cross the two windows.

### Arc ridges

- **Rule.** On the overriding side of closing boundaries at sea, gated like the ocean-ocean
  trench: a frontal arc with lumps along strike, and a remnant arc 60 km past the back-arc
  basin's far edge within 100–250 km of a basin core. Applied after the back-arc lift. Tops
  stay below 300 m depth (the product has its own volcanic islands).
- **Constants.** Frontal arc 110 ± 25 km behind the boundary, half width at half height
  55 km, lumps 0.65–1 at 120 km, top 0.6–2.4 km; remnant half width 30 km, top 1.5–3.3 km.
  From Earth's arc profiles.
- **Result.** Frontal arc on 17,973 nodes and remnant on 10,414. The arc setting's shallow
  share triples (0.04 to 0.20 points) but stays at 3.1 % within the setting against Earth's
  8.2 %. No ocean-ocean convergent boundary crosses either window, so arcs barely show.

### Continental fragments

- **Rule.** Fragments rift off passive coasts (margin type below 0.1) of landmasses over
  10⁶ km² whose floor is over 30 Myr. The centre is carried along the flow line of the
  coast's ridge pair towards the axis by a gap plus half the short axis. It must land at
  sea, on the same flank, on younger floor, short of the axis. Each is 2–5 massifs
  stretched along the isochron, faded in at 100–200 km from the coast, and marks its crust
  as having no oceanic age.
- **Constants.** Count and areas are Earth's 14 continental fragments scaled by far-sea
  area (planet 291 M km² gives 14 parts summing to 1.63 % of the far sea); aspect 1.6–3.2;
  gap log-normal through 220 / 420 / 1,300 km; top 0.9–2.7 km. All from Earth's
  fragments.
- **Result.** 14 fragments of 19,000–2.79 M km². One reads as a pale elongated rise off a
  passive margin in the main window. They cover 0.8 % of the far sea after the earlier
  settings take their share, against Earth's 1.63 %: their flanks fade, and the largest
  lies partly within 500 km of shelves, where it counts as wide rise.

### Long wave

- **Rule.** A weak long-wave remainder (fbm3 at frequency 6, 3 octaves) replaces the
  depth spread, growing with age, with its deep side scaled. It is fitted by least squares
  over all age bands against Earth's depth by age.
- **Constants.** Fitted on S3-r5: young 200 m, old 800 m, deep side × 0.5.
- **Result.** It brings the 5–6 km share into its band (38.6 % to 29.1 %) and the shallow
  share from 3.84 % to 4.98 %.

### Measures of the whole candidate

| Window | rms 24–160 km | rms 160–1,000 km | long/short | A(flow) |
|---|---|---|---|---|
| Main, as built (3,000 km) | 48 m | 235 m | 4.9 | |
| Main, S3-r5 with long wave | 155 m | 315 m | 2.0 | 0.37 / 0.64 |
| Other, S3-r5 with long wave | 157 m | 296 m | 1.9 | 0.62 / 0.15 |
| Polar, S3-r5 with long wave | 192 m | 207 m | 1.1 | 0.60 / 1.48 |
| Main, as built (10,000 km) | 85 m | 326 m | 3.8 | |
| Main, S3-r5 with long wave (10,000 km) | 183 m | 282 m | 1.5 | |
| Other, S3-r5 with long wave (10,000 km) | 210 m | 324 m | 1.5 | |

The fabric alone (S2-r7) gave long/short 1.1 in the main 3,000 km window. S3-r5 adds the
ocean-scale provinces in the window, and the long band rises; the split was not measured.

| Far-sea gate (band) | As built | S3-r5 | S3-r5 with long wave |
|---|---|---|---|
| 200–3,000 m share (7.48–11.20 %) | 8.80 | 3.84 ✗ | 4.98 ✗ |
| 5–6 km share (19.2–30.3 %) | 24.04 | 38.64 ✗ | 29.13 |
| 4–5 km share (34.6–45.5 %) | 39.15 | 39.02 | 40.33 |
| p10 / p50 / p90 at 800–1,200 km (2,884–3,741 / 4,107–5,122 / 4,819–6,090 m) | 3,247 / 4,493 / 5,497 | 3,653 / 4,864 / 5,471 | 3,635 / 4,738 / 5,717 |

Depth by age (informational): the worst misses with the long wave are p10 767 m, p50 334 m
and p90 329 m. The p10 miss is in the 140–160 Myr band, where the candidate's p10 is
767 m deeper than Earth's; the p50 miss (334 m, above the 300 m tolerance) is at
100–120 Myr. S3-r4 had 549 / 314 / 377 m.

## Findings that change the plan or the product

### The far-sea shallow share is short in every setting

| Setting | Earth points (share within) | S3-r5 with long wave | Short by |
|---|---|---|---|
| Ridge axis (< 10 Myr) | 2.56 (25.3 %) | 2.12 (20.6 %) | 0.44 |
| Arcs and back-arcs (< 500 km of a trench) | 0.56 (8.2 %) | 0.20 (3.1 %) | 0.36 |
| No oceanic age | 2.04 (66 %); continental part 1.18 | 0.60 (75 %; 0.8 % of the far sea) | 0.58 against 1.18 |
| Wide rises (< 500 km past the shelf edge) | 2.08 (7.0 %) | 1.33 (5.6 %) | 0.75 |
| Plateaus, ridges, edifices | 1.25 (24.5 %) | 0.69 (13.3 %) | 0.56 |
| Swells | 0.05 | 0.03 | |
| **Total** | **8.54 %** | **4.98 %** | **3.56** |

- The share now comes from structure, and it misses the band by 2.5 points. No count was
  raised beyond Earth's figures.
- Earth's "no oceanic age" setting holds 0.86 points that are marginal basins and polar
  ground. The planet has no such unaged ground; it covers those places in other settings.
- The largest single shortfalls are the wide rises (rise p50 75 km against 131) and
  plateau tops that are too deep. Closing both in full would recover about 1.3 points;
  the rest is spread over the axis, arcs and fragments, each short of Earth.
- Today's floor passes at 8.80 % through noise. Removing its depth spread alone drops the
  share to 6.54 %. Fixing the slope-length noise as well (S2-r3) dropped it to 3.1 % and
  pushed the S9 p10 to 3,865 m, out of its band. That noise carries the shallow share
  where Earth carries it with rises, plateaus, arcs and fragments.

### Active coasts lie far from plate boundaries

- Coast nodes with an active-margin weight over 0.5 lie p10 / p25 / p50 / p75 / p90 159 /
  359 / 737 / 1,198 / 1,928 km from the nearest plate boundary.
- 9.1 % of coast lies within 300 km of a convergent sea boundary, and active coasts are no
  more common there (11.8 % against 14.1 % elsewhere).
- Near-coast convergent boundaries have the nearest land on the overriding side only
  15–32 % of the time (bins up to 400 km from the coast).
- So a trench placed from the boundary would leave the coastal ranges, which are built
  from the leading edges, without a trench, and would put trenches off passive coasts. The
  prototype keeps a leading-edge rule: the coastal trench lies on the side the land's plate
  moves towards (the trench rule above). The product decision is open: either the plate
  partition puts convergent boundaries along leading coasts, and trench and arcs follow
  the boundary, or the coastal trench keeps its own rule.

### Flow-line curvature is Earth-like

- On the same measure, the planet's flow lines have a median radius of curvature of
  1,639 km (main), 2,033 km (other) and 1,876 km (polar), against Earth's 1,367–2,797 km in
  five ridge windows. The p10 and p90 are in Earth's range too (planet 387–502 and
  10,620–19,480 km; Earth 234–744 and 8,440–35,351 km).
- At the planet's ridge nodes the pair poles lie at a median colatitude of 60° (p10
  33.8°); the analytic radius R |tan θ| has a median of 10,378 km. Only 7.1 % of ridge
  nodes have their pole within 30°.
- S2 had read the curved look of its flow lines as poles lying closer to the ridges than
  on Earth, a plate-geometry matter. This measure does not support that, so plate motions
  need no change for the sea floor. The curvature fade of the traces stays for the
  tightest arcs.

### Ridge prominence is a drawing matter

- The planet's median depth by distance from the axis is the Atlantic's within 100 m out
  to 1,000 km: main window 3,080 / 4,370 / 4,969 m at 0 / 500 / 1,000 km, Atlantic 3,161 /
  4,523 / 5,059 m.
- So the age-depth curve and the rate do not make the ridge faint. The Atlantic's band
  reads through its rough rift mountains and its dense, strong fracture-zone offsets. The
  planet's band is masked by seamount clutter and the long wave.
- A fix, if wanted, is in the drawing: axial roughness by rate and fracture-zone contrast
  near the axis.

### Earth's unaged ground is only partly continental

- Far sea without a Seton age is 3.9 % of Earth's far sea, in 70 parts over 5,000 km².
- Only 14 of them are submerged continent: Zealandia–Lord Howe, Campbell, Falkland /
  Maurice Ewing, Rockall, Exmouth, South Tasman Rise, Naturaliste, Flemish Cap, Galicia,
  Wallaby, the Macquarie edge, Vøring, East Tasman and Jan Mayen (classified by position).
  The rest are marginal basins Seton leaves unaged (Philippine Sea, Okhotsk, Japan Sea,
  Fiji, Solomon, Caribbean), the Arctic and Antarctic shelves, and Kerguelen.
- The 14 hold 4.23 M km², 1.63 % of the far sea, and 1.18 points of the shallow share, not
  2.04. Areas run from 2.49 M km² down to 17,000 km². Long over short axis 1.6–3.2 (median
  2.3); the long axis lies at a median 58° to the local age gradient (10 of 14 over 50°:
  along the rifted margin). Nearest edge to a landmass over 10⁶ km² 220 / 420 / 1,300 km
  (p10 / 50 / 90). Top (depth p10) 0.9 / 1.4 / 2.7 km; median depth 1.6 / 2.4 / 3.6 km.
- So the fragment target is 1.18 points, and the planet's fragments are short by 0.58.

## Rejected along the way

- **Orthogonal flow geometry** (fracture zones along the age gradient): its along
  coordinate would be the owner's position, which the ceiling test showed blocky ("bricks",
  A 1.6–2.1). Rejected without a full build.
- **S1 fabric as band noise:** r1 too faint (84 m), r2 beaded troughs one node wide, r3
  hard scratches. Troughs narrower than about 1.7 spacings show as dotted lines.
- **Ponding by a clip** (S1): about 12 % flat everywhere against about 30 % on old Atlantic
  floor; replaced by fill and drape.
- **Traces as wide troughs** (w = 2.2 spacings, S2-r1 to r6): they merge at Earth's spacing
  (corduroy in r1, merged troughs in r6).
- **A drape of 0.75:** gave Earth's old-floor flat share (25 % at 80–120 Myr, 36 % at
  120–200 Myr) but pushed the S9 p10 out of its band.
- **Fixing the slope length alone** (S2-r3): long/short at 10,000 km 1.6 to 1.4, but the
  shallow share fell to 3.1 % and the S9 p10 rose to 3,865 m. Reverted.
- **Seamounts as even bead strings** (S2-r4), then too evenly spread (nn / random 0.78 in
  S2-r7): replaced by fewer, tighter provinces with streaks along the flow.
- **Coastal trench variants:** following every bay (teeth, S3-r1); along a 70 km smoothed
  coast (rings, S3-r3); along a 120 km smoothed coast (no trench by small islands or
  peninsulas, S3-r4); the nearest coast point's own margin weight (wedges and stipple,
  S3-r5a); an envelope trench with stipple (S3-r5b).
- **Trench from the plate boundary:** rejected on the boundary finding above.
- **The continental margin for small islands** (S3-r4): a dark halo; replaced by scaling
  with land-part size.
- **Single-lens plateaus** (S3-r4 and before): outlined ovals; replaced by massifs.
- **Over-wide pale rises** (S3-r1).
- **Fitting the long wave to the single worst band:** it picked zero, because the
  120–140 Myr p10, which is plateaus, dominated. Least squares over all bands is used.

## What still reads wrong

1. Only one chain per window stands out; Earth shows 2–3. Few tracks cross the windows.
2. Plateaus are too broad and too low (flank 171 km against 91; radius 621 km against
   428). Next: profile power 4–6 and overlap 1.0, tops towards a 2.9 km median.
3. Passive rises are too short (p50 75 km against 131). Next: raise the passive rise
   e-fold from 180 to about 260 km and check the pale band, which looked too wide in S3-r1.
4. Trenches by small islands sit about 60 km out (Earth 100–200 km from the arc), and the
   narrow active peninsula at (159°, 42°) gets none. Next: a larger envelope offset for
   islands; find whether the front or the margin type removes the peninsula's trench.
5. Arcs barely show, because no ocean-ocean convergent boundary crosses either window.
6. The ridge band is fainter than the Atlantic's (a drawing matter, above).
7. Dark short trench segments lie along the big active coast at the top of the main
   window.
8. Fracture zones are faint, trace spacing is 1.3–1.6 × Earth's, and the polar window is
   isochron-heavy (A(flow) 0.60 / 1.48; Earth's A 0.27–0.46).
9. The other window still looks combed at 3,000 km; S2 traced it to the one-sided crest
   and the hillshade, not the strength.
10. Plains near passive margins are short of the Atlantic's (17–20 % against 23–24 %).
11. Ridge-end isochrons are round, because age is a graph distance.
12. The shallow share misses its band by 2.5 points, and depth by age misses its p50
    tolerance by 34 m.

## Port

### Order of terms

1. `plate_sea_floor_age_myr` returns the ridge frame instead of `(age, fracture)`: the
   segment from the node's own colatitude, the rate |ω_rel × r_owner|.
2. Margin composition by margin type and land-part size instead of the shelf-width and
   slope-length noise; the coastal trench by the envelope and plate-motion rule; the
   ocean-ocean trench as built.
3. Continental fragments.
4. Ridge-born plateaus, hotspot tracks and head plateaus instead of the current plateau
   outlines; then the code's enclosed-sea and back-arc lifts; then the arcs.
5. Fabric and fracture zones, gated in over 50–250 km past the shelf; filled to the pond
   level with the drape; axial relief beyond 80 km past the shelf; seamounts subtracted
   last; the floor's minimum depth.
6. The long wave replaces the depth spread (`spread_field`, `depth_spread`); the isotropic
   hills (`fbm3(seed + 909, …)`) go.
7. Under authored seas, `hill_relief_m` scales the fabric's σ.

### Frame fields

Ridge frame (across, along, age, rate, pair, segment, edge distance, older side, jump) and
each node's pair pole; coast distance and land; the tectonics fields (plate, rotation,
boundary distance, signed distance across the boundary, convergence, side, leading edge,
plumes with heading and speed); the active-margin weight; the back-arc basin weight. The
passive gate of the plains should use the code's own trench terms (`active`, `closing`)
rather than the prototype's depth test.

### Seeds

Geometry stays on the forcing seed (+1701 / +1702). Margins use the forcing seed + 7071,
7072, 7081, 7091; arc gating + 1402, 1403. On the sea-floor seed: fabric remainder
+ 2111–2113, patches 2131, traces 2141–2146, crests 2151, seamounts 2161–2163, long wave
2201; tracks 3201–3204; plateaus 3101, 3103, 3104; heads 3301; fragments 3401 (with
3103 / 3104 + 2000 + k for their lobes and relief); arcs 4101–4105. The relief and
sea-floor algorithm identifiers are bumped.

### Tests the port should carry

- On a two-plate sphere with a known pole, fracture-zone edges lie on small circles
  (colatitude spread along an edge under half a node), and the age step across an edge
  equals the offset difference over the half rate.
- The fabric's band rms on young far sea falls with rate between Earth's two values
  (±15 %); the trace field is continuous away from pair and segment edges; the measured
  trough spacing is within × 1.6 of the constant.
- The axial relief is a valley below 30 mm/yr and a high above 90 mm/yr.
- Seamount counts per area within ±20 % of the constant, heights in range.
- On old passive floor of a synthetic ocean the flat share is at least 20 %.
- Margin values vary continuously between neighbouring sea nodes; a small island's margin
  is narrower than a continent's and has no rise.
- The coastal trench lies only on the side the land moves to, with no ring (trench share by
  azimuth about an island below 0.6).
- Arcs lie only on the overriding side of closing boundaries; arc and fragment tops stay
  below sea level; fragments never change land or coast distance; each fragment lies on
  its parent coast's flank, on younger floor, short of the axis.
- Each plateau half lies on one side of its axis; a conjugate exists only across it.
- Track age rises along a track, which ends before land; on-ridge plumes start on floor
  under 5 Myr. Track edifices of tectonic plumes do not double `planet_volcanism`'s chains.
- The same seeds give the same lists of provinces, tracks and fragments.

After the port, the depth gates are refitted on the 800k and 3.2M builds of both seeds,
and the shelf share and median-depth gates, not scored here, are checked. The scorecard
gains long/short (needs no frame) and A(flow) on ridge flanks with a 100 m rms floor.

## Reproduce

From `artifacts/research-notes/sea-fabric-2026-12-03/` in Git Bash. The environment
script sets `PYTHONPATH` to the relief v57 copy in `artifacts/w17/repo`. Every run goes
through the guard.

~~~sh
source ../designs-2026-11-24/seafloor/w17_env.sh
G="$PY L:/GitHub/map-maker/tools/heavy.py --timeout 10 --memory 4 --"
B=L:/GitHub/map-maker/artifacts/aethelara/planet-3200k-v56-rift
G6="$PY L:/GitHub/map-maker/tools/heavy.py --timeout 10 --memory 6 --"
$G6 $PY -u planet_parts.py $B parts-v56-3200k.npz > planet_parts.log 2>&1   # 1 min, 3.5 GiB
$G $PY -u s3_parts.py $B parts-v56-3200k.npz s3-parts.npz > s3_parts.log 2>&1   # 1 min, 3.2 GiB
MEASURE=1 bash s3_run.sh -r5                                               # about 6 min of runs
$G $PY -u s3_earth_r5.py > s3_earth_r5.log 2>&1                        # 0.7 min, 1.0 GiB
$G $PY -u s3_diag_r5.py parts-v56-3200k.npz s3-parts.npz s3-cand.npz s3-figures-r4.json > s3_diag_r5.log 2>&1
$G $PY -u s3_arcs.py parts-v56-3200k.npz s3-cand.npz s3-figures-r1.json > s3_arcs.log 2>&1   # 0.3 min
~~~

- `planet_parts.py`: the frame parts and the v57 floor as built and quiet on the v56 ground.
- `s3_parts.py`: the quiet floor term by term and the plate and plume fields.
- `s3_run.sh`: build, sheets, margins and, with `MEASURE=1`, roughness, Earth and planet
  traces and seamounts, plateau shapes and the shallow share by setting.
- `s3_build.py`: the candidate (3.9 min, 2.6 GiB). Switches `S3_NO_PROVINCES`,
  `S3_OLD_MARGINS`, `S3_NO_SEAMOUNTS`, `S3_NO_FRAGMENTS`, `S3_NO_ARCS`.
- `s3_provinces.py`, `s3_fabric.py`, `s1_fabric.py`: the mechanisms, port-shaped.
- `s3_sheets.py`: the 3,000 and 10,000 km sheets and the window measures (0.9 min).
- `s3_margins.py`: margin widths (`earth` or `planet`) and Earth's track profiles.
- `s3_rough.py`: roughness and flat share by age and coast distance.
- `s3_earth.py`: trace, axis and seamount measures for Earth and the candidate.
- `s3_plateaus.py`: plateau and fragment shapes; Earth's from
  `../designs-2026-11-24/seafloor/w15_plateau_shape.py earth`.
- `s3_settings.py`: the shallow share by setting.
- `s3_earth_r5.py`: Earth's arcs, fragments and ridge profiles.
- `s3_diag_r5.py`: plate boundaries against coasts, island margins, the planet's ridge
  profile.
- `s3_arcs.py`: flow-line curvature on Earth and the planet.
- `s2_earth.py`, `s2_nearland.py`, `s1_rough.py` and the S1 / S2 build and sheet scripts
  reproduce the earlier versions (their notes, `S1-prototype.md` and `S2-prototype.md`,
  give the commands). Earlier code is kept as `*-rN.py.txt`.

Every run needs under 4 GiB and takes 0.1–4 minutes. The large files are derived and may
be deleted when done: `parts-v56-3200k.npz` (272 MB), `s3-parts.npz` (179 MB),
`s3-cand.npz` (182 MB), `s2-cand.npz` (170 MB) and `s1-cand.npz` (144 MB).
