# Decisions: Land relief

## D02 — spherical climate grid, projected process domains, cubed sphere/JIGSAW

**Disposition and conclusion**

**2026-10-06 experimental M2:** jittered Fibonacci nodes with spherical Delaunay triangulation
(SciPy convex hull) as the whole-planet process mesh; no pole/seam special cases. **Used for
M1:** bounded AEQD local process domains with fixed support sampling and explicit polar-stencil
rejection. Selecting a continent may include connected neighbours, but domains beyond local
limits reject. **Candidate:** shared-boundary wider domains or more complex meshes when
pole/rotation/distortion evidence requires them.

**Evidence / reason to revisit**

[Domain review](../research/authoring/2026-09-24-world-context-enrichment.md), M1
evidence, world contract. **M5:** wider world with
explicit cross-domain exchange; do not extend the flat local stencil to global
longitude/latitude.

## D11 — Landlab reference, implicit stream power, conservative hillslope transport

**Disposition and conclusion**

**2026-12-13:** keep the planned 300 km² floor with the current flood. Settling
graded heights on pop produces a lower individual fill. With a 225 km² floor
it passes T6 on both grounds but changes more exact outlets. See the
[area draining to changed mouths](../research/climate-and-water/2026-12-13-flood-ice-and-moisture.md#plains-and-outlet-stability).

**2026-12-15.** [Relief v70](../research/relief/2026-12-15-plains.md) applies the approved
300 km² minimum to the slope calculation on basin plains. The flood queue and
the calculation of contributing areas stay unchanged. Both Earth grounds
passed the texture tests. No prior pass was lost on either Aethelara seed,
and flat land on the main seed now passes by landmass as well.

**2026-12-11 (the plain-grading floor and a rock fabric, after relief v69):** a floor of
**300 km²** on the drainage area in the plain grading's head grade is **decided** as relief v70
and not yet made ([report](../research/relief/2026-12-11-plain-floor-margins-and-rock-fabric.md#1-the-plain-grading-floor-t6)).
It is the only one of seven floors that passes on both of Earth's land grounds at 3.6M: the
platform's texture length goes from 2.21 to 3.28 and 2.14 to 3.22 mesh edges (Earth 3.34 and
3.41), its fine share from 0.29 to 0.20 (Earth 0.19), and no gate changes side in the planet's
own ice convention. The cause is the mesh: node areas run from about 2 to 386 km², a third of
graded nodes drain only themselves, and their head grade followed their own cell's size. The
quiz's 1,500 km tells lie mostly on swell and shield, not on graded plains, so the rest is
erosion's own short texture. A **scalar rock fabric** (erodibility bands of 60 to 150 km at
+/- 30 % and at twice that log contrast) is **not adopted**: it moves the grain by +0.003 to
+0.017 (rule +0.03) and R11's hit share by +0.1 to +0.9 points (rule +4), and the relief does
not take the bands' pattern
([register T50](#t50---a-scalar-rock-fabric-for-the-grain-and-range-continuity)).
Left for the grain: structure in the uplift, contrasts of several times on narrow lineaments,
and the measure with valleys under 50 km removed.

**2026-12-11 (grain and the plains' texture):** researched without a change
([report](../research/relief/2026-12-11-eye-tells-strips-grain-and-highlands.md)). At 1,500 km the owner
saw a repeating valley pattern on every generated quiz patch. Its measure is the grain: the direction coherence of valleys and ridges in
200 km cells, 0.327 on Earth and 0.217–0.229 on every generated surface, on Earth's land too.
It is not a sampling floor (isotropic fields give 0.135–0.167) nor Earth's source grid. The
generator's valleys run down the regional slope (36.5–41.5° to it), Earth's across or
regardless of it (49°): the missing ingredient is rock fabric, a scalar erodibility along a
strike field, not more tilt and not anisotropic routing. No measure of evenly spaced "veins"
passed ([register T48](#t48---measures-of-the-veins-the-eye-sees-at-1500-km)).
The plain grading, not erosion, writes the platform basins' short texture at 3.6M (texture
length 3.01 to 2.15 mesh edges, Earth 3.34); a floor of 400 km² on the drainage area in its
head grade gives 3.71 with flat land 27.3 % (Earth 26.0) and is the next step.

**2026-11-18 (flood basalts):** flood basalts are hard rock without uplift of their own,
stripped where ranges rise faster than 30–100 m/Myr. Raised at 150 m/Myr, provinces stood at
medians of 1.3–2.6 km and a third of seed 1337's highest land; Earth's on shields stand
0.40–0.85 km on 12 km cells, higher ones on uplift of their own. They now stand at 0.29–0.94 km.
Lower trap uplift alone left belt-crossing provinces at 4.6–5.2 km (p95)
([ADR-0151](../adr/0151-flood-basalts-are-hard-rock-stripped-from-rising-ranges.md),
[flood-basalt provinces](../research/relief/2026-11-18-flood-basalt-provinces.md)).

**2026-11-17 (coastal belt):** researched without a change. 25–100 km inland Aethelara's land is
12 % nearly flat against Earth's 22 %; its basins match Earth's land on thick sediment, but its
shields carry 500–1,000 m of relief within 50 km where Earth's mostly carry under 250 m.
Removing or halving the cratonic marginal swell, steady swells, twice as erodible shields and
shields that stop rising late each gained one to three points; in steady state relief and height
both follow uplift over erodibility ([coastal belt](../research/relief/2026-11-17-coastal-belt.md)).

**2026-11-17 (coastal plains):** rivers build delta plains: low ground within 20 km × (A / 3,000
km²)^0.23 of a mouth draining at least 1,000 km² fills to a plain graded from the sea, without
fans, and is held as a basin. Earth's low land per HydroRIVERS mouth grows about as drainage
area^0.46, two to five times Aethelara's; land within 25 km of the shore becomes as flat as
Earth's (22 / 21 % against 20 / 22 %), low coastal land 2.92 % of the land (2.04, Earth 3.76).
Deltas graded like other plains, with fans, gained no low land
([ADR-0150](../adr/0150-rivers-build-delta-plains.md), [coastal
plains](../research/relief/2026-11-17-coastal-plains.md)).

**2026-11-17 (lowlands outside basins):** researched without a change. Aethelara's lowlands
outside basins are as flat as Earth's inland, but within 100 km of the coast 2 % flat against
13–17 % on Earth's land on little sediment, with half Earth's share of land below 25 m; removing
or halving the cratonic marginal swell, steady swells and softer shields left them as they were.
Earth's low coastal land is largely deposited, which Aethelara does not model ([lowlands outside
basins](../research/relief/2026-11-17-lowlands-outside-basins.md)).

**2026-11-17 (lowland plains):** basin plains are graded per node at 0.0011 (A / 150 km²)^-0.6,
no gentler than 0.00027, times a smooth log-normal factor (spread 0.8) by plain: on Earth's
plains (thick sediment, under 250 m of relief within 50 km) 12 km cells fall from 0.0016 where
they drain only themselves to 0.0003 along big rivers, half of them flat in every rainfall
class, where Aethelara's evenly graded plains were 90 % flat. Plains are now 50.7 % flat (Earth
50.1 %); grading by area alone left only 5 % of headwater cells flat (Earth 32 %)
([ADR-0148](../adr/0148-plains-carry-shallow-valleys.md), [lowland
plains](../research/relief/2026-11-17-lowland-plains.md)).

**2026-11-16 (mid-height land):** basin plains are graded at 3e-4 instead of 1e-4, as Earth's
nearly flat land on thick sediment rises about 0.26 m per km inland (100 / 205 m at 100–300 /
300–700 km from the coast, where Aethelara's plains stood 63 / 98 m); minor ranges, hill country
and active margins cover less land; erodibility 2.9e-6, shields 11 and swells 34 m/Myr, refitted
with Earth's share of land with 500 m of relief within 50 km. Rough land falls from 49.4 to 42.7
% (Earth 36.8 %), smooth land at 200–500 m rises from 7.4 to 13.1 % (16.9 %); lowlands become
too flat on 12 km cells (59 % against 47 %). Slower ranges alone moved rough land by 1–4 points
([ADR-0147](../adr/0147-plains-rise-inland-and-ranges-cluster.md), [mid-height
land](../research/relief/2026-11-16-mid-height-land.md)).

**2026-11-16 (gentle ground):** old platforms sag 800 m into broad basins where the swell field
is low, filled like flexural basins and bounded by ranges, plateaus and flood basalts. On
CRUST1.0, 38 % of Earth's land lies on more than 1 km of sediment and holds half its nearly flat
land on 12 km cells, mostly in basins over 0.5 million km²; Aethelara's basins were 9 % of its
land. They now cover 32 %, flat land rises from 18.5 to 27.3 % (Earth 26.0 %) and the median
height falls to 374 m (Earth 379). Basins over all of the low swell field (47 % of the land)
stood the land too low; refitted rates gained no more than run-to-run scatter
([ADR-0146](../adr/0146-platforms-sag-into-broad-basins.md), [gentle
ground](../research/relief/2026-11-16-gentle-ground.md)).

**2026-11-15 (steep ground):** erosion is K (A + A0)^m S (1 + (A + A0)^m S / 190), quadratic
above a channel steepness instead of a slope, with a 40 km² process area and coarse edges at
(spacing / 12 km)^0.23 times their length. On 12 km cells Earth's mountain headwaters fell 0.027
and Aethelara's 0.018: the 600 km² process area was four cells, and a threshold slope halved
channel concavity on fast ground. The steepest tenth now falls 0.026 (0.015, Earth 0.023) and
range A stands p95 3,695 m (2,786; Andes 3,884); flat land falls to 18.5 % (24.5 %, Earth 26 %),
as the old process area had hidden gentle ground rougher than Earth's. A smaller process area
alone, the steepness threshold alone and shields rising late were not chosen
([ADR-0145](../adr/0145-steep-channels-by-steepness-not-slope.md), [steep
ground](../research/relief/2026-11-15-steep-ground.md)).

**2026-11-15:** plateaus behind great ranges rise steadily again, only swells late: raised late
on hard flood basalt, one stood 9,216 m on seed 1337 ([ADR-0144
revision](../adr/0144-swells-and-plateaus-rise-late-shields-slowly.md#revision-2026-11-15),
[plateaus on hard rock](../research/relief/2026-11-15-plateaus-on-hard-rock.md)).

**2026-11-14:** swells and plateaus rise 80 % in the run's last fifth and shields at 8.7 m/Myr,
fitted to Earth's flat share by height
([ADR-0144](../adr/0144-swells-and-plateaus-rise-late-shields-slowly.md), [uniform
relief](../research/relief/2026-11-14-uniform-relief.md)).

**2026-11-13:** basin plains rise in alluvial fans below their ranges at Earth's median piedmont
profile, and rivers cut through fans that would dam an outlet
([ADR-0143](../adr/0143-basin-plains-rise-in-fans-below-their-ranges.md), [piedmont
fans](../research/relief/2026-11-13-piedmont-fans.md)).

**2026-11-13:** planet erosion is K (A + A0)^m S (1 + S / S_c): linear on gentle ground and
quadratic on steep, S_c 0.0174 on a 12 km mesh falling as spacing^-0.4 so heights hold across
meshes. In 2,215 10Be-dated basins the slope exponent is about 2 (reduced major axis 1.9 pooled,
1.7 within studies); with n = 1 Aethelara's channels rising at 1–3 mm/yr were twice as steep as
Earth's and its land stood up to 4.4 km above the snowline where Earth's 12 km cells stand at
most 2.2 km above it. Now k_sn at 0.1–1 mm/yr matches Earth's, 4 cells stand above 6 km instead
of 1,585, and land more than 1 km above the snowline falls from 0.38 to 0.10 % (Earth 0.04 %). A
slope exponent of 2 everywhere was not chosen: gentle interiors then stood twice as high as
Earth's ([ADR-0141](../adr/0141-steep-channels-erode-faster-than-slope.md), [fast-rising
belts](../research/relief/2026-11-13-fast-rising-belts.md)).

**2026-11-12 (heights):** planet erosion counts each edge at (spacing / 12 km)^0.11 times its
length, as coarser meshes resolve fewer of a river's bends (flow paths 1.37 times the straight
distance at 48 km, 1.60 at 12 km, where Earth's routed alike wind 1.58), so heights hold across
meshes; and procedural shields rise at 14 m/Myr instead of 50 and swells at 36 instead of 80,
with 400 m of inherited relief, fitted to Earth's land without Antarctica and Greenland on the
planet's own mesh (ETOPO 2022: a fifth above 1 km, median 380 m; the old 29 % counted
Antarctica's ice). Lower erodibility was not chosen: it reached Earth's land above 3 km, which
is Tibet and the Altiplano, by steepening fast belts already twice as steep as Earth's
([ADR-0140](../adr/0140-heights-follow-earths-land-without-ice-sheets.md),
[hypsometry](../research/relief/2026-11-12-hypsometry.md)).

**2026-11-12:** erosion weights drainage by runoff relative to the land mean raised to 0.25 and
normalised to a mean of 1: in 2,180 basins dated by cosmogenic 10Be (GLO-90, CHELSA), channel
steepness at a given erosion rate follows runoff as R^-0.02 by chi and R^-0.17 by slope and
area, where full weights give R^-0.45; climate passes then move the relief about 115 m rms
instead of 480, and default erodibility 3.3e-6 keeps Earth's share of land above 2 km
([ADR-0138](../adr/0138-erosion-weights-runoff-weakly.md), [climate passes that
settle](../research/climate-and-water/2026-11-12-climate-passes-that-settle.md)).

**2026-10-06: in-house implicit stream power on the sphere mesh is the experimental M2 relief
process** (numba kernels, coast base level, process-scale area;
[evidence](../research/relief/2026-10-06-whole-planet-erosion-relief.md)). Landlab: **executed isolated
reference.** Chronology/uplift/resistance controls work; final channel profiles and grid
sensitivity prevent production acceptance. Chosen starting reference for integration, not
automatically a shipped runtime dependency.

**2026-10-29: regional hillslopes stand no steeper than 35° between nodes**, lowered after every
erosion step as landslides hold Earth's fast-rising ranges; the steepest local map on Aethelara
stood at a median 48.7° where the Annapurna stands at 33.9°, and now at 36.6°
([evidence](../research/regional-maps/2026-10-29-fine-level-drainage-against-reference-terrain.md),
[ADR-0114](../adr/0114-regional-hillslopes-at-a-threshold-slope.md)). Nonlinear hillslope
diffusion was not chosen: it needs explicit time steps at node spacing.

**Evidence / reason to revisit**

Executed comparison, equations/units, [dependency
boundary](../DEPENDENCIES.md). **M3-M4:** adapt existing
work; **M5:** accept or replace based on integrated evidence.

## D12 — Fastscape Python, Fastscapelib C++/Python and Fortran variants

**Disposition and conclusion**

**Deferred alternatives.** Front end, compiled dependency and Fortran implementation are
distinct. Recorded Windows/Python wheel and license boundaries favored the already executed
reference; no family-wide algorithm rejection.

**Evidence / reason to revisit**

[2026-09-24
comparison/probe](../research/relief/2026-09-24-landscape-evolution-models.md#alternatives-and-why-they-are-not-the-first-integration).
Recheck current platform/license facts only if the integrated reference has a concrete
capability or cost gap.

## D13 — analytical erosion, particle/grid erosion, HighMap and MultiScaleErosion

**Disposition and conclusion**

**Researched alternatives; not adopted.** Analytical approaches may supply fast maturity
effects; particles/grid transport and multiscale methods have different mass, continuity and
detail contracts. Do not replace chronological evidence with a visual smoothing pass.

**Evidence / reason to revisit**

[Evolution papers/options](../research/relief/2026-09-24-landscape-evolution-models.md), prototype
contracts, landform
diversity. Revisit a specific **M3
cost**, **M6 detail** or **M7 transport** failure.

## D14 — SPACE bedrock/mobile-cover erosion and deposition

**Disposition and conclusion**

**Reference import checked, experiment pending.** Incision-only evolution exports removed
material; it does not establish floodplains or deposition. SPACE needs compatible
single-receiver discharge, cover, porosity and flooded-node controls.

**Evidence / reason to revisit**

[Import/research evidence](../research/climate-and-water/2026-09-25-groundwater-and-terrain-architecture.md), LE4
ledger/model. **M7:** one material-balance comparison after the basic integrated path.

## D16 — LateralEroder, Lithology, resistant layers and canyons

**Disposition and conclusion**

**Imports checked; simulations untested.** Layer resistance/base-level change and lateral
erosion are candidate canyon mechanisms; full karst is not a prerequisite. Vertical carving
alone does not verify width/rims or material accounting.

**Evidence / reason to revisit**

[Canyon/layer review](../research/climate-and-water/2026-09-25-groundwater-and-terrain-architecture.md). **M7:** matched
vertical-only/lateral and layered/uniform controls after integrated ground is usable.

## D17 — karst/conduit graphs, MODFLOW-CFP, caves and collapse

**Disposition and conclusion**

**Deferred candidates.** Require explicit substrate, losing streams, springs, storage and
separate subsurface geometry. A single-valued terrain DEM cannot express a cave roof/floor
system.

**Evidence / reason to revisit**

[Karst discussion](../research/climate-and-water/2026-09-25-groundwater-and-terrain-architecture.md), [architecture
boundary](../architecture/README.md). Revisit only
after a simpler conservative surface/aquifer model and a concrete cave requirement.

## D18 — stochastic geomorphological transport, geotransport, CUDA backends

**Disposition and conclusion**

**Source-reviewed candidates, not locally validated.** Paper/model, library, GPU backend and
license are separate decisions. Conservation, reproducibility, Windows support and scaling
remain open.

**Evidence / reason to revisit**

[Recent transport review](../research/relief/2026-09-24-landscape-evolution-models.md), earlier GPU/prototype
review. **M7** or a measured compute blocker;
require CPU/reference controls and a dependency audit first.

## D23 — Plate tectonics: in-house kinematic plates; GPlates, pyGPlates/GPlately, WorldEngine/platec

**Disposition and conclusion**

**2026-12-11 (strips, margins and a cordillera, after relief v69):** researched without a
change ([report](../research/relief/2026-12-11-plain-floor-margins-and-rock-fabric.md)). Margin crests now make 49
to 80 % of the thin high strips left on v69, collision highlands of low or mid budget 8 to 39 %.
On Earth every region above 1.5 km and at least 1,500 km long is at least 242 km wide; v69's
narrowest long ones are 48 to 78 km. **Not adopted:** any margin change alone
([register T49](#t49---lower-or-re-rock-the-margin-crest-alone)).
The crest at a gain of 0.55 on range rock (M3b) removes 94 and 75 % of the margins' strips but
loses R11, R3a and R3b on ground 1337+3, because the margins are the generated relief's most
continuous rough ground (hit share 50.8 % against 40.9 % elsewhere, Earth 51.0 %) and much of
its high land; lowering sinks strips, it does not widen them. A subduction test selects nothing:
the plate model has no oceanic convergent boundary along its leading coasts
([register T51](#t51---select-margins-by-a-subduction-test)), while
leading stretches by motion are plentiful (best per ground 2,971 / 3,940 / 5,564 km at p10 / 50 /
90). **Decided as the next design:** a two-class margin (a low rough coast range at M3b or lower,
and at most one broad cordillera of 250 to 450 km on the stretch with the best length times
seaward rate, allowed to be absent; a 350 km body wholly above 1.5 km gives back 68 to 88 % of the
high land M3b takes), then the highland-and-belt step (a ramp on the budget from about 400 km, a
wider minimum, the belt under a small budget low and rough), then one product package with an
ADR that supersedes decisions 4 and 5 of
[ADR-0190](../adr/0190-margin-ranges-stand-as-one-crest-and-belts-hold-their-height.md). Strips are
scored by the thin length at 1.5 and 1.0 km at 3.6M; 900k, prominence strips and the refitted
forcing proxy do not serve ([register T52](#t52---a-900k-mesh-as-a-trial-mesh-for-strips-and-gates),
[T53](#t53---prominence-strips-and-the-refitted-forcing-proxy)).
ADR-0191's highland with almost no closing is rare (2 of 258 stretches on 28 seeds). Earth's
plateau interiors are gentle (32.5 % of their area under 1 km of 50 km relief, v69's mature cores
0 to 3.1 %): a package of its own after the strips. Scored in Earth's ice convention, which
counts land under the generator's own ice, ground 20261006+1 has slope p90 (R5) over its ceiling
([report](../research/relief/2026-12-11-plain-floor-margins-and-rock-fabric.md#2-two-scoring-conventions)).

**2026-12-11 (collision highlands, relief v69):** broad high ground behind long
convergent stretches with land on both sides is **adopted**: on the overriding plate unless
its land is under a quarter of the other's, as wide as the collision's budget (closing rate
times a maturity of 10–50 Myr) allows, lifted at 0.4 mm/yr towards 2 to 4.6 km; the swell
stands on a fixed 27 % of land, so its share no longer follows the seed
([ADR-0191](../adr/0191-collision-highlands-rise-behind-long-collisions.md),
[ADR-0144 revision](../adr/0144-swells-and-plateaus-rise-late-shields-slowly.md#revision-2026-12-10)).
On the drawn world at 3.2M every high-ground gate is inside its band on both seeds (v68
failed four and five); on Earth's land at 3.6M one ground of two passes them all, the other
stays under R2 and R9 (its one mature highland under the generator's ice, its swell lower on
the fine mesh, little highland in its draw). **Not adopted:** the down-going plate at a half
(median core area 3.83 against 3.33 % of land, the poorest seed unchanged, highland weight
on the wrong plate 0.14 against 0.03) and a lift scaled by the target, not run, since height
follows the lift rate and rich grounds already overshoot
([register T46](#t46---the-collision-highlands-side-at-one-half-and-a-lift-scaled-by-its-target)).
**Researched without a change**
([report](../research/relief/2026-12-11-eye-tells-strips-grain-and-highlands.md)): the owner told all 24
patches of a blind quiz apart, at 4,000 km by long thin high strips (Earth 476 km per 10 M km² of land above
1.5 km with length over width above 15, the generator 1,969 to 3,510, v69 2,000 and 2,226).
They come from margin ranges on shield rock (30–80 %) and active belts (20–64 %), not rift
flanks (0–7 %). Earth keeps high ground out of strips by being low (old ranges), joined to a
broad body or short; generated strips are 70–136 km wide, the Andes 247 km. The next step is
"height needs width": a collision budget gives a broad body or a low rough range, and margin
ranges stand on the range rock they are built for. Strips are scored at 3.6M: a 225k ground
reverses their order, and the forcing finds only half of them
([register T47](#t47---strips-read-on-a-225k-ground-and-the-forcing-as-a-score-for-strips)).

**2026-12-04 (the coastal crest in the product):** the crest in Earth's shape on a leading
coast, belts at one height along strike with a closing rate smoothed along the boundary, and
the leading push smoothed along the coast are **adopted** as one product change, relief v61
([ADR-0190](../adr/0190-margin-ranges-stand-as-one-crest-and-belts-hold-their-height.md)).
At 200k every high-ground figure moves toward Earth or holds against today's product on both
seeds, except R7 and R9 on 1337; R11 at 400 km is 41.0 on main (Earth 42.9) and 42.8 on 1337.
The margin's rock weight is the old band's (a crest in the rock texture softened its own rock
and took back half the gain), and the generated ranges' rock gives way under a drawn range
([ADR-0185](../adr/0185-drawn-ranges-replace-the-generated-uplift-under-them.md#revision-2026-12-04-the-generated-ranges-rock-gives-way-under-a-drawn-range)).
**Not adopted:** bridging or smoothing the leading gate further (the planet's leading coast
is as long as Earth's by coast share), sharing the crest's volume by stretch length, and any
share of the late lift tied to the ranges (a trade at every share). Continuity at 400 km on
main and the height of coastal crests stay without a mechanism, accepted for now
([report](../research/relief/2026-12-04-the-coastal-crest-in-the-product.md),
[register T42 to T44](#t42---bridge-or-smooth-the-leading-gate-further),
[accepted for now](../strategy/accepted-for-now.md#37-range-continuity-on-the-main-seed-and-the-height-of-coastal-crests)).
The port named in the entry below is this change.

**2026-12-04 (relief v62 at 3.2M nodes):** read on 3.2M builds of both seeds, every high-ground
figure that was short is closer and none is worse. R11 at 400 km is 41.5 on main (band from
42.0) and 42.1 on 1337; R10 gains 4.5 and 4.1 points and stays short; ranges above 1,500 m stand on
27.5 and 27.1 % of leading coasts against Earth's 28.4 % on the same measure (800,000-node
builds read 37 to 39 % on a like disc: the share falls on the finer mesh). Crest height (2.1 to 2.4 km) and the first crest's place (212 to
225 km inland, drawn at 150) stay accepted for now
([report](../research/relief/2026-12-04-relief-v62-at-3.2m-nodes.md#1-the-gates-v56-against-v62)).

**2026-12-04 (province blend):** an authored province changes the forcing only across its own
transition, by a distance-to-edge smoothstep per province's `transition_km`; smoothing all
land over the median transition took 5 to 46 % off belt uplift everywhere, differently by
mesh, and was a defect. **Adopted**, relief v60 (commit `c067ed2`,
[report](../research/relief/2026-12-04-coastal-ranges-against-earth.md#3-the-authored-province-smoothing-l6)).

**2026-12-04 (coastal ranges against Earth):** margin ranges are drawn as a crest in Earth's
shape (distance min(D, 0.45 W) with D about 150 km, 69 km seaward and 119 km inland at half
height) with `L3m`'s parts, as one product change: **adopted for the port**, which landed as relief v61 (entry above). At 200k against today's product land above 1, 1.5 and 2 km, R8,
R10 and R11 move toward Earth on both seeds; R11 at 400 km stays 40.9 on main (Earth 42.9)
and reaches 42.9 on 1337, held down where the leading-edge gate ends. A crest at a set
distance inland (284 or 396 km) passes the gate but is not Earth's distance (Earth's first
crest behind a trench coast: 138 km), so it is **not adopted**. A late lift tied to the
ranges is **held**: alone it fails and lowers R9 by 1 to 5 points. Remaining: the length of
leading stretches, then the crest's height
([report](../research/relief/2026-12-04-coastal-ranges-against-earth.md),
[register T38 and T39](#t38---smooth-the-uplift-of-all-land-over-the-median-province-transition)).

**2026-11-18 (rift flanks):** rift flanks rise at 0.4 mm/yr at the border faults and fall away
over 70 km, the flank away from the master fault at half the rate, and the floor lies 0.8 of its
half-width towards the master fault, so the valley steps sideways; twin shoulder ridges 25–45 km
wide were **replaced**, as Earth's six rifts stand in broad rises (ETOPO 2022). On both seeds'
3.2M builds the sections lie inside the six rifts' range at every distance, the main seed at the
high end, and the lower flank stands 0.20–0.30 of the higher one against 0.39
([report](../research/relief/2026-11-18-rift-flanks.md), ADR-0156).

**2026-11-18 (old ranges):** old orogens rise at 0.02 of an active belt's rate over half-widths
of 100–250 km and stand 0.46–0.48 km above the land beside them, about 100 km wide, as Earth's
Paleozoic orogens do (0.4–0.7 km and 85–130 km on sections across the Urals, Appalachians,
Scandes and Great Dividing Range, ETOPO 2022); at 0.45 of that rate over 40–100 km they had
stood 1.7–1.9 km high and 60 km wide and were **replaced**. Minor belts vary along strike,
saddles stand at 0.3 of a massif, and a younger structure cuts an older one
([report](../research/relief/2026-11-18-old-ranges-low-and-broad.md), ADR-0155).

**2026-11-18:** old orogens stand on the sutures of 30 older plates and minor belts on those of
300 terranes, drawn like the present plates, where they closed fast enough; zero lines of noise
were **replaced**, as they coil and close into rings. Where a node's nearest boundary changes,
the closing rate is blended over 100 km and what lies on one side of a boundary fades out, so
nothing ends at a straight seam. Ground with 500 m of relief keeps 0.30–0.32 of its strike over
400 km, from 0.19–0.24 (Earth 0.36, ETOPO 2022 on 12 km cells), at the same uplift and heights
([report](../research/relief/2026-11-18-ranges-as-open-arcs.md), ADR-0154). **Used (experimental):** an in-house
model of 18 noise-warped plates rotating about Euler poles. It places collision belts, rifts,
margins, trenches, sea-floor age with transform faults, and hotspots. Plates never move the
authored coast. **Deferred:** reconstruction tools and free tectonics, which would need authored
plate histories or would change protected geography.

**2026-10-19:** fold-and-thrust belts are trains of en echelon anticlines: spacing 45 km +/- 25
%, sideways steps of up to half a wavelength, and each anticline plunging out over its own
stretch of noise (segments about 200 km), with the belt's mean uplift kept. Even cos^2 folds had
run as identical parallel rails along whole belts, a stamped washboard on the world map. Meshes
coarser than about 2.2 nodes per wavelength get the mean instead of aliased folds.

**Evidence / reason to revisit**

[Plates report](../research/relief/2026-10-08-plate-tectonics-and-sediment.md), [world-context
review](../research/authoring/2026-09-24-world-context-enrichment.md). **M8:** revisit if explicit reconstruction
inputs or a geography-changing scenario are requested.

## D23a — Volcanism and wonders

**Disposition and conclusion**

**2026-12-30:** volcanoes on land have the heights of Earth's composite volcanoes (median
1,020 m, at most 3,100 m) and rise at most five times the relief around them, on the highest
ground within 28 km ([ADR-0196](../adr/0196-ordinary-volcanoes-have-earths-sizes-and-stand-in-rough-country.md)).
Lone round hills on gentle ground fell from 2.67 to 0.12 per million km² (Earth 0.16).
Rejected: Earth's sizes alone (0.36); no move to high ground (166,000 km² of dammed hollows
against 35,000). Arc volcanoes are not evenly spaced on Earth, as the volcanism report says,
but like random points (de Bremond d'Ars et al. 1995); ours keep their even spacing, which no
longer shows at the planet's scale.

**2026-11-18:** flood basalts are hard rock without uplift of their own and are stripped from
rising ranges, so their provinces stand as Earth's do on shields
([ADR-0151](../adr/0151-flood-basalts-are-hard-rock-stripped-from-rising-ranges.md)).

**2026-11-15:** shields flatten into an apron reaching 1.25 basal radii, (1 − (s/1.25)²)^1.5,
since the convex (1 − s²)^0.7 ended in a cliff; flood-basalt benches only where flows lie flat
(uplift under 0.3 mm/yr, none from 1 mm/yr) and above no snowline, wandering off the contours
([report](../research/relief/2026-11-15-benches-shields-and-closed-lakes.md)). **Used (experimental):** volcanoes
are young landforms drawn on the eroded relief: arcs, hotspots with tracks, rifts, seamounts,
calderas and flood basalts. Opt-in volcanic islands and wonders (a titan shield, a shattered and
a giant active volcano, impact craters, a great chasm, great cliffs, tepuis, oases and a
splitting river) are placed resolution-independently from their own random streams, or by hand
in their own wonder document with a seed each and the settings the catalog gives their kind
(ADR-0098), or kept from suggested sites that the random placers draw and stated hypotheses
score (ADR-0099). They are a pass on a base planet without them, so changing them never repeats
erosion and regional tiles come from the base (ADR-0097).

**2026-10-19:** maps cover a volcanic island's summit with lava and ash by its height above the
sea, and give its flanks hill detail fading only over its lowest 400 m. Measured from the sea
floor, whole islands had been drawn as fresh lava, and the authored coast's fade had left them
without detail.

**Evidence / reason to revisit**

[Volcanism report](../research/relief/2026-10-08-volcanism.md), [wonder pass
speed](../research/maps-and-app/2026-10-15-first-map-and-wonder-pass-speed.md). Revisit for eruption histories or
below-sea-level floors.

## D32 — polar land: true-distance opening/closing and pole covering; Gaussian ring smoothing, radial cap outlines, pulling land back from the pole

**Disposition and conclusion**

**Used (experimental):** poleward of 55° the planet's land is worked in a polar
azimuthal-equidistant plane, with an opening and closing of 0.25 drawing units, and land
touching a pole on part of the frame edge gets a 4° cap with lobes and a domain-warped outline
([ADR-0094](../adr/0094-planet-polar-land-in-true-distance.md)).

**2026-10-17:** polar land is first smoothed east-west along latitude circles, by a Gaussian
whose true width grows from 0 at 55° to 4 drawing units at the pole, keeping the drawn coast
where it moves less than a scan line ([ADR-0100](../adr/0100-smooth-polar-land-east-west.md));
drawn shapes had become radial fingers. A larger isotropic opening near the pole was rejected
(it removes east-west islands and straits), as was stretching deleted islets to their flat-map
proportions. **Rejected in trials:** arc-length Gaussian smoothing kept thin streaks (it only
rounds their tips); a cap radius from angle with many modes made a starburst of radial spikes;
pulling land back from the pole was declined by the user in favour of covering it.

**Evidence / reason to revisit**

[Polar land report](../research/relief/2026-10-13-polar-land.md). Revisit if worlds are drawn on a polar or
equal-area frame, or if sea ice is modelled.

## D33 — planet relief between nodes: triangle-linear; Clough-Tocher cubics, a planar twist

**Disposition and conclusion**

**Used:** world maps and exports draw the planet triangle-linear between nodes (ADR-0085).

**Rejected trial T22 (2026-10-19):** clipped or free Clough-Tocher cubics, and ADR-0106's
area-preserving twist, rebuilt Earth (ETOPO 2022) and a 3.2M-node synthetic build from 50 and 25
km nodes. On Earth, cubics had 5–11 % more height error and no better hillshade likeness (0.34).
On the synthetic planet they gained 0.03–0.04 likeness without better slopes. Both removed the
mesh's creases and straight contours. The twist moved features 8–16 km and lost the most
accuracy and river agreement. Regional cubic seeding (ADR-0086) and the regional twist
(ADR-0106) are separate uses and stay.

**Evidence / reason to revisit**

[Curved interpolation report](../research/relief/2026-10-19-curved-interpolation.md),
[T22](#t22---draw-planet-relief-between-nodes-with-cubics-or-along-a-twist).
Revisit when nodes carry slopes or receivers for a Hermite surface, or to compare a smoother
look for Standard builds against display detail.

## D36 — shapes of planet relief: patches of Earth over the erosion's broad heights; erosion alone, a learned generator

**Disposition and conclusion**

**Used, opt-in (2026-12-29):** `--relief stitched` keeps the erosion's heights spread over
200 km and takes the rest from patches of Earth's land (ADR-0193). It removes the comb of spurs
that 300 steps of erosion make of any start, and loses no land gate on two seeds. A blind
reviewer still recognised every planet picture, but took 7 of 12 inland pictures of Earth for
generated ones too.

**Used for the zoom (2026-12-29):** levels 1 and 2 of a stitched planet read the same places on
Earth at their own spacing (ADR-0194) instead of eroding them. Level 3 is still enriched.

**Valleys (2026-12-30):** the ground beside a cut is lowered by half as much every 20 km for a
river draining 10,000 km², farther with the area to the power 0.4 and less far beside deep cuts
([ADR-0195](../adr/0195-valleys-of-stitched-relief-grow-with-their-rivers.md)). Ground above rivers
of 30,000 km² and more is within a factor of 1.2 of Earth's instead of 1.8. Rejected: one reach
for every river (slots two to three times too deep); reach by area alone (flattens gorges in
high ground).

**Not used for the world map:** Terrain Diffusion, a learned generator, is weak at 12 km and
strong for the zoom to 90 m.

**Evidence / reason to revisit**

[Stitched relief](../research/relief/2026-12-29-stitched-relief-on-the-whole-planet.md),
[long erosion](../research/relief/2026-12-29-relief-look-comes-from-the-long-erosion.md),
[regional levels read from Earth](../research/regional-maps/2026-12-29-regional-levels-read-from-earth.md),
[Terrain Diffusion trial](../research/relief/2026-12-29-terrain-diffusion-trial.md). It becomes the only relief
once the data of its regional levels can be handed over.

## T22 - Draw planet relief between nodes with cubics or along a twist

**Hypothesis.** World maps draw the planet triangle-linear between nodes, so
Standard builds show triangular facets. Clough-Tocher cubics, with or without the
regional clip, or ADR-0106's area-preserving twist would rebuild ground closer to
the truth than straight lines do.

**Control and inputs.** `benchmarks/planet/interpolation.py`: a truth is sampled
at the nodes of coarse meshes of 200k and 800k nodes (50 and 25 km) and rebuilt
in 600 km windows at 1/8 of the spacing. The control is linear. There are two
truths:
- a 3.2M-node (12.6 km) build of the synthetic test world, eight windows;
- NOAA ETOPO 2022 at 60″, nine Earth windows, downloaded for the run and deleted
  afterwards.

The pass rules were set before the runs
([report](../research/relief/2026-10-19-curved-interpolation.md#pass-rules-set-before-any-run)).

**Outcome.**
- **On Earth, curves are less accurate and look no closer.**
  - Height error is 4.7 % and 8.8 % higher for the clipped cubic, 6.4 % and
    11.1 % for the free one.
  - Hillshade likeness stays at 0.34 (+0.001 to +0.004), and slope error rises
    1–2 %.
  - At 50 km the clipped cubic matches rivers worse (F1 0.408 against 0.435).
- **On the synthetic planet, cubics are slightly better.** Hillshade likeness
  rises by 0.026–0.040, river F1 by 0.07–0.13 and height error falls up to 3 %,
  but slope error drops by at most 1.2 %, short of the 5 % rule.
- **Mesh lines go in both.** The crease ratio falls from 10,000–29,000 to about
  2. Straight contours fall from 0.23–0.29 to 0.05–0.09, against the truth's
  0.014 on Earth.
- **The twist is the least accurate.** It is the least straight (0.04–0.05), but
  height error rises 8–21 %, hillshade likeness falls by 0.05–0.16 and river F1
  by 0.04–0.08. Points move 16 km at 50 km and 8 km at 25 km.

**Diagnosed cause.** Earth's relief between 25–50 km nodes is rough: valleys
5–15 km apart make node heights nearly independent samples. Cubic gradients
estimated from neighbours therefore add slope in the wrong places. The generated
planet is smoother below its spacing (height error 45 m against Earth's 212 m at
50 km), so it favours cubics a little. Hillshade likeness stays low (0.34 on
Earth) for every interpolant, because what the eye sees lies below the spacing.
A twist moves features away from the drawn rivers, which are routed on the
unwarped mesh.

**Disposition.** Rejected trial for world-map relief (D33). The planet keeps
triangle-linear relief (ADR-0085), with no planet-level twist. Regional seeding
(ADR-0086) and the regional twist (ADR-0106) are unaffected. Revisit when nodes
carry more than heights (erosion's own slopes or receivers for a Hermite surface),
or to compare a smoother look for Standard builds against display detail.

## T38 - Smooth the uplift of all land over the median province transition

**Hypothesis.** Smoothing the steady uplift, the pulse and the erodibility factor over all
land with the median `transition_km` of the authored provinces only softens the edges of
provinces and leaves the rest of the land as it was.

**Control and inputs.** The procedural steady uplift of both seeds at 3.2M and 200k, half
widths of 25, 100 and 250 km (median transitions of 50, 200 and 500 km), no erosion; far land
is more than 1,400 km from a 400 km disc standing for the province. The kept v56 builds have
no authored province.

**Outcome.** The smoothing is linear and runs over all land, so one province smooths the
uplift of every belt. Belt mean uplift fell by 5 to 7 % at 3.2M with the default 50 km
transition and not at all at 200k (no steps), by 21 to 27 % at 200 km and 41 to 46 % at
500 km; 51 to 97 % of far belts changed by more than 5 %.

**Diagnosed cause.** The reach was a number of diffusion steps, not kilometres, so the same
inputs gave different belts by mesh.

**Disposition.** Replaced by a distance-to-edge smoothstep per province's transition; land
beyond every transition keeps the procedural forcing exactly. Adopted, relief v60
([report](../research/relief/2026-12-04-coastal-ranges-against-earth.md#3-the-authored-province-smoothing-l6)).

## T39 - A margin crest at a set distance inland, and a late lift tied to the ranges

**Hypothesis.** Moving margin ranges inland as one crest (171, 284 or 396 km from the smoothed
coast) gives rivers more length and the ranges more height and continuity; a late lift that
follows the ranges in place of the free swell pulse raises land above 2 km on both seeds.

**Control and inputs.** `L3m` in the 3.2M forcing without erosion and in 200k builds of both
seeds against Earth on its 225k mesh; the crest's half-width solved for the area of `L3m`'s
band and its volume held. A hard core for margin ranges (`arccore`) in the same builds.

**Outcome.**
- The crests at 284 and 396 km pass land above 2 km, R8, the landmass gap and R11 at
  400 km (44.9 and 45.6; 47.1 and 47.0); at 171 km main's R11 is 40.8. R10 nearly doubles.
- The late lift alone fails on 1337 (land above 2 km 2.4 against 2.4) and lowers R9 by 1.8
  to 5.1 points, land above 1 km by 1.4 to 4.2 and R10 by 4.9 to 6.0; with the 396 km
  crest it passes every term but leaves R9 at 6.4 and 4.2 (Earth 11.7).
- `arccore` raised R7 by 1.5 and 1.8 and R8 by 0.4 and 0.8.

**Diagnosed cause.** Earth's first crest behind a trench coast stands at 138 km (median),
and 284 and 396 km lie at its 75th to 90th percentile and beyond: the crests passed by
moving margin volume inland into the reach of the interior belts' continuity. The late lift
concentrates the pulse on belts already high, and the uplands between belts, which the free
pulse lifted into flat uplands, stay low.

**Disposition.** The crest at a set distance is not adopted; the crest in Earth's shape
replaces it for the port ([catalog D23](relief.md)). The late lift is held. The
hard core is not adopted. Revisit the late lift with part of the pulse kept on the uplands
between belts
([report](../research/relief/2026-12-04-coastal-ranges-against-earth.md#4-the-margin-range-as-one-crest-at-a-set-distance-l7)).

## T42 - Bridge or smooth the leading gate further

**Hypothesis.** Coastal ranges lose continuity where the leading-edge gate ends, so
lengthening the gate along the coast (bridging its gaps, or smoothing its push over more
than 500 km) makes coastal ranges run on.

**Control and inputs.** The crest in Earth's shape handed the prototype's gate, in the 3.2M
forcing of two seeds without erosion; Earth's 17 trench stretches on its 3.6M mesh; the
gate's stretches on the 200k snapshots and the 3.2M forcing.

**Outcome.**
- The planet's leading coast already runs as long as Earth's trench coast by coast share:
  weighted median 1.6 to 1.8 thousand km at 3.2M against 1.36; 41 to 44 % in stretches of
  2,000 km or more against 19 %. Earth has one long stretch, the Andes (4,021 km, 100 %
  range, crest 4.3 km); the others are island arcs.
- Bridging gaps under 300 km (Earth's 25th percentile of gap, 309 km) moves matched
  continuity at 400 km by 0.0 and −0.2, raises coastal starts by 1.0 and 0.7, and spreads
  the volume over a fifth more land: the crest peak falls to 0.79 and 0.87 mm/yr (from 1.23
  and 1.31) and top-15 % continuity at 400 km falls by 2.6 and 2.2. Smoothing over 1,000 km
  instead of 500 changes no matched figure (+0.1, 0.0).

**Diagnosed cause.** Two thirds of the gate's ends are the coast turning against the plate's
motion, not plate changes (3 and 5 ends), and 43 and 47 % of the gaps between leading runs on
one coast are under 100 km against Earth's 22 % (9 gaps); the stretches are long by coast
share and many by count. A margin crest along a bending coast loses strike within 400 km
whatever the gate.

**Disposition.** Not adopted. Continuity at 400 km on the main seed is accepted for now
([accepted for now](../strategy/accepted-for-now.md#37-range-continuity-on-the-main-seed-and-the-height-of-coastal-crests),
[report](../research/relief/2026-12-04-the-coastal-crest-in-the-product.md#1-how-long-leading-coasts-run-earth-against-the-planet)).

## T43 - Share the crest's volume by the length of its stretch

**Hypothesis.** Earth puts its high range on its one long trench coast and little on the
island arcs, while the planet gives every stretch the same crest; weighting the gate by the
length of its stretch concentrates the volume on the long stretches and raises their crests.

**Control and inputs.** The prototype with the gate times a weight by stretch length (0.15 at
0 km, 0.2 at 1,000, 0.35 at 2,000, 1.5 at 3,000, 2.5 at 4,000 km, a shape read from few Earth
stretches), in the 3.2M forcing and in 200k builds of both seeds.

**Outcome.**
- Forcing: matched continuity at 400 km holds (−0.2 and −0.1); the crest peak rises to 3.20
  and 4.99 mm/yr from 1.23 and 1.31.
- 200k, main | 1337: rough land (R7) 28.4 | 30.3 falls to 26.7 | 29.6, R8 8.3 | 9.3 to 7.6 |
  9.0; land above 2 km 3.3 | 3.2 becomes 2.9 | 3.2; R11 at 400 km 40.9 | 42.9 becomes 40.5 |
  43.1; the crest's median height 2,121 | 1,955 m becomes 2,022 | 2,021 m (Earth 3,838).

**Diagnosed cause.** Uplift concentrated on a coastal crest does not limit its height: an
earlier analysis found margin ranges standing at half the height per uplift of interior
orogens (short rivers to the coast).

**Disposition.** Not adopted. The height of coastal crests is accepted for now
([report](../research/relief/2026-12-04-the-coastal-crest-in-the-product.md#2-sharing-the-crests-volume-by-stretch-length)).

## T44 - A share of the late lift tied to the ranges

**Hypothesis.** With the crest in Earth's shape, part of the late pulse tied to the ranges
and their hinterland raises land above 2 km and range continuity without the losses the
whole pulse tied to them caused (T39).

**Control and inputs.** The prototype in 200k builds of both seeds with 0, 30, 50, 70 and
100 % of the pulse on the ranges and their hinterland (cap 1.5 between landmasses), the rest
left as today's free pulse.

**Outcome.** Every figure moves monotonically with the share. R8, R11 and land above 2 km
move toward Earth (100 %: R8 6.5 | 7.2, R11 44.0 | 44.5, land above 2 km 4.1 | 3.5); land
above 1 km, flat land (R4), broad high ground (R9) and the coastal belt move away (100 %: R9
6.7 | 5.1 against 11.4 | 6.6 at 0 %, R10 11.7 | 14.3 against 15.3 | 19.8). No share holds
both groups.

**Diagnosed cause.** Today's free pulse makes the planet's broad uplands and much of its land
above 1 km; tied to the ranges it makes them higher and continuous instead, and one volume
cannot do both.

**Disposition.** Held, not adopted. More late volume on the ranges without taking it from the
uplands would be tuning the total, not a mechanism
([report](../research/relief/2026-12-04-the-coastal-crest-in-the-product.md#3-a-share-of-the-late-lift-tied-to-the-ranges)).

## T46 - The collision highland's side at one half, and a lift scaled by its target

**Hypothesis.** (a) Letting the down-going plate carry a collision highland whenever the
overriding plate's land behind the stretch is under half of the other's, not a quarter,
gives the poorest seeds more highland. (b) A lift that grows with the highland's target
(0.4 mm/yr × max(H, 2 km) / 2 km) lets high-target highlands reach their targets.

**Control and inputs.** (a) The forcing of relief v69 alone on Earth's 225k land, 28 seeds,
with the threshold at 0.25 (the product) and 0.5. (b) Traced 225k erosion runs of the trial
rule on two of Earth's land grounds.

**Outcome.** (a) Core area 0.59 / 3.83 / 9.28 % of land (minimum / median / maximum) at one
half against 0.59 / 3.33 / 9.00 at a quarter; the down-going plate's share of highland weight
rises from a median of 0.03 to 0.14, over one half on 4 seeds. (b) Not run. The traced runs
showed that every core settles where erosion matches its lift (1.9 to 3.2 km by 10 Myr) and
that the cap never binds on 4.6 km targets.

**Diagnosed cause.** (a) The poorest seed does not change (0.59 %); half a point of median
area is bought with highlands on the wrong plate. (b) Height is set by the lift rate, and
grounds rich in highlands already overshoot (20261006+2 at 225k: land above 1.5 km 13.1 %
against a band to 11.8).

**Disposition.** Not adopted: the side stays at a quarter
([ADR-0191](../adr/0191-collision-highlands-rise-behind-long-collisions.md)), the scaled lift
is held. A planet short of highlands is a draw of its plate layout (core area 0.80 to
10.25 % of land over 28 seeds) and is left to the strips' collision budget
([report](../research/relief/2026-12-11-eye-tells-strips-grain-and-highlands.md#7-how-the-highland-rule-was-found-and-why-one-ground-falls-short)).

## T47 - Strips read on a 225k ground, and the forcing as a score for strips

**Hypothesis.** Thin high strips (km of regions above 1.5 km with length over width above
15, per 10 M km² of land) can be read on a 225,000-node eroded ground, or predicted from the
forcing alone, so strip trials need no 3.6M run.

**Control and inputs.** Earth and the generator on Earth's land (E1, T1 and V2S27L grounds)
at 225k and 3.6M; a proxy height c (U/K)^p + d U_pulse fitted on one 3.6M ground and tested on
another.

**Outcome.** At 225k Earth reads 443 (476 at 3.6M) and 24 generated grounds 226 to 2,268
(1,969 to 3,021 at 3.6M on the five that exist at both); the order of grounds reverses
against 3.6M. The proxy (rms 310 m, r 0.79 to 0.80) finds 0.46 to 0.47 of the ground's thin
length, precision 0.78 to 1.00, recall 0.35 to 0.50, and no rift, minor-belt or hill strip.

**Diagnosed cause.** On a 48 km mesh strips two or three nodes wide merge into broader
bodies (7.9 against 6.0 M km² above 1.5 km); the proxy misses what erosion narrows.

**Disposition.** Not adopted as scores. Strip trials are scored at 3.6M; the proxy is kept
as a seconds-long pre-screen of which belts and margins become strips
([report](../research/relief/2026-12-11-eye-tells-strips-grain-and-highlands.md#6-plains-veins-and-a-screen-for-strips)).

## T48 - Measures of the "veins" the eye sees at 1,500 km

**Hypothesis.** The repeating pattern the owner saw on every generated 1,500 km quiz patch
is evenly spaced, sharp valleys, measurable per 200 km cell beside the grain (direction
coherence).

**Control and inputs.** Earth and four generated surfaces (two drawn builds, two of Earth's
land) on their own meshes; each measure
against Earth's band (continents and twelve province boxes left out, threshold changed by a
third) and on the twelve 1,500 km quiz patches.

**Outcome.** Valley spacing 66.2 to 67.1 km against Earth's 69.2 and its variation 0.246 to
0.251 against 0.258, inside the band. The correlation of fine relief with drainage area
(-0.574 to -0.597 against -0.499, band -0.557 to -0.442) separates surfaces but makes 3 errors
on the quiz, with patch p19 on Earth's side. Valley length per area (19.3 to 19.9 against
17.3 km per 1,000 km²) splits the quiz at one smooth and fails at others. The deep fine
valleys' share was 0 in the median cell on every surface.

**Diagnosed cause.** Not found. The generated spacing is as regular as Earth's; what the
eye reads may be the missing grain together with valleys that follow drainage more tightly.

**Disposition.** No measure adopted. The grain stays the texture measure and a remade quiz
the acceptance test by eye ([report](../research/relief/2026-12-11-eye-tells-strips-grain-and-highlands.md#6-plains-veins-and-a-screen-for-strips)).

## T49 - Lower or re-rock the margin crest alone

**Hypothesis.** Margin crests make 49 to 80 % of the thin high strips left on relief v69. A
fixed gain in place of the crest's rescaling to the old band's volume, the crest on range
rock, or a lower crest halves the margins' strips without losing a gate.

**Control and inputs.** Relief v69 on Earth's land at 3.6M, grounds 20261006+1 and 1337+3, in
scratch copies: M1 a fixed gain of 1.0; M2a and M2b the crest also on half or full range rock;
M3a and M3b M2b with the gain at 0.75 and 0.55. Pass rule fixed before the runs: the margins'
thin length at 1.5 km at least halved, the thin length at 1.0 km not higher, no gate lost that
v69 passes (planet's own ice convention).

**Outcome.** Margins' thin length on 1337+3 1,725 to 1,483 (M1), 934 (M2b), 547 (M3a), 429
(M3b); on 20261006+1 1,187 to 766 (M2b) and 70 (M3b). M3b loses no gate on 20261006+1 and loses
R11 (39.09, floor 42.04), R3a (4.73, floor 5.95) and R3b (2.72, floor 2.83) on 1337+3. M2a was
not run at 3.6M. Strips keep their width (28 to 58 km); the leading coast with a crest above
1.5 km falls from 47 % to 13 and 15 % (Earth 7.5 and 12 %).

**Diagnosed cause.** The margins are the generated relief's most continuous rough ground and a
large part of its high land: on 1337+3 they score R11 at a hit share of 50.8 %, the rest at
40.9 % against Earth's 51.0 %; land above 1.5 km falls from 6.91 to 4.94 % under M3b. Lowering
sinks strips; it does not widen them.

**Disposition.** Not adopted alone. M3b is kept as the low end of a two-class margin (a low rough
coast range and at most one broad cordillera that pays the high land back with width), which
needs an ADR superseding decisions 4 and 5 of
[ADR-0190](../adr/0190-margin-ranges-stand-as-one-crest-and-belts-hold-their-height.md)
([report](../research/relief/2026-12-11-plain-floor-margins-and-rock-fabric.md#5-margin-crests-lowered-or-re-rocked-t8)).

## T50 - A scalar rock fabric for the grain and range continuity

**Hypothesis.** Bands of erodibility 60 to 150 km wide along a strike field (belts, and a
province potential elsewhere) give the valleys Earth's grain and the rough ground outside the
margins Earth's continuity, and pay back the R11 that a lowered margin crest costs.

**Control and inputs.** Relief v69 on Earth's land at 3.6M in scratch copies: F2, bands at
+/- 30 % replacing part of the isotropic lithology's variance (both grounds); F3, twice F2's
log contrast, and F2 with the margin crest at 0.55 (ground 1337+3 only); F1, stronger bands on
belts only, at 900k. Pass rule: R11's hit share outside the margins up 4 points and the grain up
0.03 on both grounds, no gate lost; the pair keeps R11 at its floor.

**Outcome.** F2 +0.1 and +0.1 points and +0.003 and +0.004 of grain; F3 +0.9 points and +0.017
(0.218 to 0.236, Earth 0.327); F1 nothing. No gate lost; R6 does not rise. With the lowered crest
the fabric pays back 0.5 of 3.9 points of R11 (39.09 to 39.59, floor 42.04). Weak lineaments
(three times as erodible on narrow lines) were prepared and not run.

**Diagnosed cause.** The relief does not take the rock's pattern: the bands' coherence is 0.746,
the height change's 0.247, and the fabric explains 0.5 % of the 100 km relief residual's
variance. Reading, not tested: steepest descent lays valleys down the regional slope and a
scalar erodibility changes a channel's steepness, not its course; a quarter of the land is
graded flat. The response grows with the square of the contrast, so a passing fabric would swamp
the rock (inferred).

**Disposition.** Not adopted. Scalar banding at these contrasts is a failed method for the grain
and for R11. Left to try: structure in the uplift, contrasts of several times on narrow
lineaments, and the grain measured with valleys under 50 km removed
([report](../research/relief/2026-12-11-plain-floor-margins-and-rock-fabric.md#7-a-rock-fabric-t9)).

## T51 - Select margins by a subduction test

**Hypothesis.** Requiring an oceanic convergent boundary of the land plate within 250 km
seaward of a leading coast selects Andes-like margins, as an outside model proposed, and so
the stretch for one broad cordillera.

**Control and inputs.** The forcing of relief v69 on 28 plate draws on Earth's 225k land, two
Earth grounds at 3.6M and both drawn seeds at 3.2M; leading stretches with and without the test.

**Outcome.** With the test no ground of 32 has a run of 2,000 km (longest per ground 450 / 662 /
1,063 km at p10 / 50 / 90); 6.6 % of leading-coast nodes pass, and the median long stretch lies
1,502 km from such a boundary. Without it the best stretch per ground is 2,971 / 3,940 /
5,564 km, mostly on passive coasts of Earth's land.

**Diagnosed cause.** The plate model draws plates without regard to the land, and "leading"
is the land plate's seaward motion; boundaries are unrelated to coasts by design.

**Disposition.** Dropped. A cordillera is selected by motion (length times seaward rate, with a
threshold that makes it rare). Plates that know the continents would change the tectonic model
and wait for a consultation
([report](../research/relief/2026-12-11-plain-floor-margins-and-rock-fabric.md#6-where-a-broad-cordillera-could-stand-t10)).

## T52 - A 900k mesh as a trial mesh for strips and gates

**Hypothesis.** A ground of 900,000 nodes (about a quarter of a 3.6M run's time) reads thin high
strips, the gates and the grain closely enough to decide trials.

**Control and inputs.** Relief v69 controls on Earth's land at 900k and 3.6M, both grounds.
Rules: thin length within 25 % and the margins' share within 10 points; hit share within 2 points
and grain within 0.02.

**Outcome.** Thin length 1,139 and 1,081 against 2,084 and 2,158 (-45 and -50 %); flat land 32.7
against 24.3 % and slope p90 0.018 against 0.027 on 20261006+1. R11's hit share outside the
margins agrees within 1.6 points; the grain is 0.334 and 0.343 against 0.220 and 0.218.

**Diagnosed cause.** Strips two or three fine nodes wide merge on the coarser mesh; 200 km cells
hold a quarter of the nodes, and the coherence of few samples sits higher (Earth too: 0.390
against 0.327).

**Disposition.** Not adopted as a trial mesh. Strip and gate trials decide at 3.6M (about 8
minutes and 6 GiB a ground); 900k may screen R11's hit share only
([report](../research/relief/2026-12-11-plain-floor-margins-and-rock-fabric.md#5-margin-crests-lowered-or-re-rocked-t8)).

## T53 - Prominence strips, and the refitted forcing proxy

**Hypothesis.** (a) Ridges standing 500 m above the land smoothed over 200 to 300 km, with length
over width above 15, catch the low "rails" the eye sees beside the thin high ground. (b) The
forcing proxy of [T47](#t47---strips-read-on-a-225k-ground-and-the-forcing-as-a-score-for-strips),
refitted to the areas above 1.0, 1.5 and 2.0 km and given a highland term, finds the strips of
relief v69.

**Control and inputs.** Earth, the drawn world's v68 and v69 builds and Earth's land with v69 at
3.6M; the twelve 4,000 km quiz patches (rule: 11 split).

**Outcome.** (a) Stable on Earth (1,655 / 1,720 / 1,770 at 200 / 250 / 300 km) against 3,663 to
4,413 on v69, but 9 or 10 of 12 quiz patches split. (b) The area above 1.5 km is matched, recall
of strips 0.15 to 0.62, precision 0.0 to 0.91 on the drawn builds.

**Diagnosed cause.** (a) Not found; the thin length at 1.0 km (825 on Earth against 1,713 to
2,571) carries the rails. (b) The proxy fixes how much ground stands high, not where erosion
leaves it narrow.

**Disposition.** Neither adopted. The strip panel is the thin length at 1.5 and at 1.0 km;
prominence strips are reported. The proxy is no longer a pre-screen on v69
([report](../research/relief/2026-12-11-plain-floor-margins-and-rock-fabric.md#4-what-the-remaining-strips-are-t7)).

## T54 - Settle the graded flood on pop at the planned 300 km² floor

**2026-12-13.** Unequal edge lengths allow a later route to offer a lower fill.
Relaxing tentative heights fixes this in individual floods. Combined with the
300 km² grade floor, it takes platform length to 3.655 edges on one Earth
ground (3.344 ± 0.25) and moves a non-platform class by 0.05768 on the other
(limit 0.05). At 225 km² both pass, but exact outlets change for more land.
Keep the present queue for v70. See the
[paired comparison](../research/climate-and-water/2026-12-13-flood-ice-and-moisture.md#plains-and-outlet-stability).
