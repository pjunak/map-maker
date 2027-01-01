# Research and technology decision catalog

The local composed generator was retired by
[ADR-0179](../adr/0179-retire-the-local-composed-generator.md); its entries are kept here as
a record.

Updated 2026-10-27 from the repository's recorded evidence. Start here to answer
**Have we researched this, what did we conclude, and what would change that decision?**
The [implementation plan](../strategy/README.md) owns the order of work. This catalog is
an index of conclusions, not new experiments or a fresh upstream availability audit.
Package/platform/license observations retain the dates of their evidence reports.
Follow those reports for papers, DOI links, source inspections, controls and measurements.

## How to read and maintain this catalog

- **Used**: adopted in the application, only for the purpose stated. **Reference**:
  existing comparison or source review; execution is stated separately.
- **Experimental**: implemented/tried with acceptance still open. **Candidate**:
  researched but not executed/adopted here. **Deferred**: intentionally later,
  with a reason and trigger. **Rejected trial**: the named tested use failed;
  this does not reject every use of the package or mathematics.
- Stable D IDs below identify decision families; T IDs in the
  [method register](terrain-method-decisions.md) identify specific failed attempts.
  R/WC/LE backlog IDs remain in [TODO](../../TODO.md). Before investigating, search
  this page, the T register and [dated evidence index](README.md). Absence here alone
  is not proof that no earlier report exists.
- Each decision family is a section: a `### Dnn` heading that names its tools or
  mathematics, then **Disposition and conclusion** and **Evidence / reason to revisit**.
  Searching for `^### D` lists them all.
- Once per batch, as the main plan's
  [update checklist](../strategy/README.md#keep-this-plan-current) says, update the
  affected decision's status, reason, evidence and revisit trigger. A new entry is a
  dated paragraph of its own, in lines of under 100 characters: the conclusion and a
  link to the report that holds the figures. Add a section for a newly considered
  family. Keep old failed controls and distinguish diagnosed cause from an unresolved
  hypothesis. Do not duplicate package versions and license terms owned by
  [DEPENDENCIES](../DEPENDENCIES.md).

**D00a — World-first order (selected plan, 2026-10-06).** Whole-planet relief is made by uplift
and implicit stream-power erosion on an irregular sphere mesh with a fixed process scale (M2),
then climate on the same mesh (M3), map views and regional zoom (M6). It replaced per-continent
local sequencing. Evidence: [planet harness](2026-10-06-whole-planet-erosion-relief.md). Revisit
if geology-driven forcing cannot express authored intent or if acceptance metrics fail on
reference worlds.

**2026-12-03:** the open gates are ordered by the mechanism the planet lacks, not by tuning
shapes and constants: a sea floor without a plate frame, no internal drainage or deposition on
land, and zoom that resamples plains and lakes instead of carrying them. Two other models and a
literature search reached the same ties; nothing in the report was built or measured ([outside
view](2026-12-03-outside-view-on-geography.md), plan section [missing
mechanisms](../strategy/README.md#now-the-gates-missing-mechanisms)). Since then, regional tiles
carry lakes' outlets and held plains (D25), and the sea floor follows Earth's depth by age, with
a prototype of the plate frame (D21).

## Geography, terrain specification and surface construction

### D01 — spherical coverage, water-piece topology, SciPy unit-sphere queries, GDAL/PROJ

**Disposition and conclusion**

**Used:** retained geography, context and bounded custom-radius world-to-metric handoff.
**Experimental M1 use:** immutable samples carry conservative spherical shoreline bounds into
rough terrain; the vector coast/mask remains authoritative. Numeric-context, producer-runtime
and sampled-binding identities are separate.

**Evidence / reason to revisit**

[Context](2026-09-25-geographic-world-context.md), [M1
evidence](2026-09-28-context-bound-rough-terrain.md),
[ADR-0084](../adr/0084-bind-geographic-context-to-rough-terrain.md),
[T14/T18](terrain-method-decisions.md#t14---treat-semantic-continent-pieces-as-separate-physical-terrain).
**M2:** consume retained latitude/exposure only through declared climate/runoff semantics.

### D02 — spherical climate grid, projected process domains, cubed sphere/JIGSAW

**Disposition and conclusion**

**2026-10-06 experimental M2:** jittered Fibonacci nodes with spherical Delaunay triangulation
(SciPy convex hull) as the whole-planet process mesh; no pole/seam special cases. **Used for
M1:** bounded AEQD local process domains with fixed support sampling and explicit polar-stencil
rejection. Selecting a continent may include connected neighbours, but domains beyond local
limits reject. **Candidate:** shared-boundary wider domains or more complex meshes when
pole/rotation/distortion evidence requires them.

**Evidence / reason to revisit**

[Domain review](2026-09-24-world-context-enrichment.md), [M1
evidence](2026-09-28-context-bound-rough-terrain.md), world contract. **M5:** wider world with
explicit cross-domain exchange; do not extend the flat local stencil to global
longitude/latitude.

### D03 — coordinate-addressed noise and geological landform blending

**Disposition and conclusion**

**Used:** deterministic initial fields and explicit plain/hill/plateau/mountain controls. Shared
coverage replaced inward background seams; noise and province age are not geological history.
M1's context consumer changes coastal distance only.

**Evidence / reason to revisit**

[Stable bands](2026-09-22-stable-detail-band-amplitudes.md),
[guidance](2026-09-27-geological-landform-guidance.md), [T15 and rejected
kernel](terrain-method-decisions.md#t15---use-inward-region-fades-as-a-complete-geological-partition).
Improve morphology after integrated evidence in **M5**.

### D04 — line-owned profiles, shape-preserving interpolation, distance-based crest shares

**Disposition and conclusion**

**Used:** explicit peak/pass/floor control and compatible absolute-ridge contacts. Independent
rounding and ordinary target averaging failed. Conflicting contacts/ambiguous loops are rejected
inputs, not a solved automatic ridge graph.

**Evidence / reason to revisit**

[Profiles](2026-09-27-line-owned-terrain-profiles.md),
[T16/T17](terrain-method-decisions.md#t16---use-proximity-alone-to-own-connected-ridge-profiles),
[crest evidence](2026-09-27-shared-ridge-crests.md). Preserve current intent in **M3**; new
handles/spurs/tangents wait for **M5** needs.

### D05 — local RBF, screened Poisson/biharmonic, ANUDEM-style conditioning

**Disposition and conclusion**

**Candidate replacements**, not adopted by SciPy's presence. Could connect curves/slopes and
roughness, but boundary conditions, inequalities, convergence and halos need comparison. T07's
executed constrained-network fit is a different, limited experiment.

**Evidence / reason to revisit**

[Surface alternatives](2026-09-03-terrain-algorithm-options.md#low-frequency-surface-solvers),
[T07](terrain-method-decisions.md#t07---fit-a-downhill-network-into-a-fixed-raster-under-native-caps).
Revisit for a measured integrated constraint/composition failure in **M5**, or a specific M1-M4
blocker.

## Hydrology, river geometry and terrain delivery

### D06 — Priority-Flood, convergent flat routing, selective breaching

**Disposition and conclusion**

**Used** flood/basin routing and bounded authored-outlet repair; **candidate** broader
flat/breach comparisons. Filled routing levels are not automatically the physical DEM or a lake.
Retain true closed basins.

**2026-10-12:** display carving and window rivers flood each depression lowest ground first and
drain fill cells to their flood parent, so flow follows the hollow's thalweg; steepest descent
on the 1 mm fill gradient had cut straight grid-direction trenches into plains. Skipping
incision on fill was rejected because it removed mountain valley networks.

**2026-10-19:** the planet fills sediment basins with a graded Priority-Flood: ground raised
from its flood parent stands at least 1e-4 of the edge length above it, the gradient of large
alluvial plains (Ganges and Indus 1-2e-4), so plains fall towards where they spill instead of
lying level; the second fill, which drains the fans, is graded too, or it flattened plains
behind fans that raised their outlet. On Aethelara basin land rose 16 m on average and nothing
outside basins changed; the 160,000 km2 river at 56.87 E 30.70 N now falls from 704 to 684 m
over 180 km, where it had been level at 681 m (`sphere-mesh-stream-power-v31`).

**Evidence / reason to revisit**

[Algorithms](2026-09-03-terrain-algorithm-options.md#drainage-and-valley-generation), [straight
display lines](2026-10-12-straight-display-lines.md), [flat
routing](2026-09-11-basin-flat-routing.md),
[depressions](2026-09-10-depressions-and-channel-conflicts.md). **M3/M5:** choose from
classified failures with fixed basin semantics.

### D07 — MFD, D8, D-infinity, Strahler order and channel density

**Disposition and conclusion**

**Used** MFD contributing area plus D8 topology. **Rejected trials:** full MFD terrain
substitution, flow-only shoulders and order/density as the main realism fix. D-infinity is a
directional comparator, not a physical channel shape.

**Evidence / reason to revisit**

[T01/T02](terrain-method-decisions.md#t01---replace-d8-valley-shoulders-with-flow-signals),
[connected review](2026-09-24-connected-drainage-review.md). **M3/M5:** compare final-ground
flow and spatial catchment coverage; do not improve a score by hiding channels.

### D08 — shared path/ground meshes, constrained networks, analytic valleys and bounds

**Disposition and conclusion**

**Experimental / failed controls retained:** T06-T12 improved capture, heads/mouths and local
banks, but raster delivery and wider/fixed controls remain unaccepted. A passing isolated patch
is not an accepted world solver.

**Evidence / reason to revisit**

[T06-T12](terrain-method-decisions.md#t06---deform-paths-and-ground-together-on-a-bounded-mesh),
[held-out limitations](2026-09-27-world-to-terrain-workflow.md). **M5**, unless the integrated
experiment isolates this as its blocker; retain hard targets and budgets.

### D09 — bilinear delivery, drainage-aligned triangles, generic quadratic/cubic splines, prepared feature snapshots

**Disposition and conclusion**

**Used** Float32 DEM authority. **Rejected trials:** diagonal bilinear channel humps and generic
spline replacements with capture/bound failures. Triangle controls and analytic prepared
snapshots are **experimental**, not new product authority or independently generated detail.

**Evidence / reason to revisit**

[T04/T05](terrain-method-decisions.md#t04---evolve-a-landscape-then-deliver-its-d8-nodes-bilinearly),
[T13](terrain-method-decisions.md#t13---preserve-features-instead-of-reconstructing-them-from-nodes),
[snapshot evidence](2026-09-27-prepared-feature-snapshots.md). **M5:** isolate delivery failure;
new authority needs an ADR and all consumers.

### D10 — GRASS and Whitebox hydrology comparisons

**Disposition and conclusion**

**External reference candidates**, not application engines. Pin the exact component/version; GIS
installation and license/distribution boundaries differ. A useful algorithm does not justify
adopting an entire product family.

**Evidence / reason to revisit**

[Tool review](2026-09-03-terrain-algorithm-options.md#tool-and-license-findings), [systems
review](2026-09-04-technology-and-world-systems.md#hydrology-and-landscape-processes),
[reference dependencies](../DEPENDENCIES.md). Revisit for
one independent **M5** fixture or an identified algorithm gap.

## Geological aging and material processes

### D11 — Landlab reference, implicit stream power, conservative hillslope transport

**Disposition and conclusion**

**2026-12-13:** keep the planned 300 km² floor with the current flood. Settling
graded heights on pop produces a lower individual fill. With a 225 km² floor
it passes T6 on both grounds but changes more exact outlets. See the
[area draining to changed mouths](2026-12-13-flood-ice-and-moisture.md#plains-and-outlet-stability).

**2026-12-15.** [Relief v70](2026-12-15-plains.md) applies the approved
300 km² minimum to the slope calculation on basin plains. The flood queue and
the calculation of contributing areas stay unchanged. Both Earth grounds
passed the texture tests. No prior pass was lost on either Aethelara seed,
and flat land on the main seed now passes by landmass as well.

**2026-12-11 (the plain-grading floor and a rock fabric, after relief v69):** a floor of
**300 km²** on the drainage area in the plain grading's head grade is **decided** as relief v70
and not yet made ([report](2026-12-11-plain-floor-margins-and-rock-fabric.md#1-the-plain-grading-floor-t6)).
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
([register T50](terrain-method-decisions.md#t50---a-scalar-rock-fabric-for-the-grain-and-range-continuity)).
Left for the grain: structure in the uplift, contrasts of several times on narrow lineaments,
and the measure with valleys under 50 km removed.

**2026-12-11 (grain and the plains' texture):** researched without a change
([report](2026-12-11-eye-tells-strips-grain-and-highlands.md)). At 1,500 km the owner
saw a repeating valley pattern on every generated quiz patch. Its measure is the grain: the direction coherence of valleys and ridges in
200 km cells, 0.327 on Earth and 0.217–0.229 on every generated surface, on Earth's land too.
It is not a sampling floor (isotropic fields give 0.135–0.167) nor Earth's source grid. The
generator's valleys run down the regional slope (36.5–41.5° to it), Earth's across or
regardless of it (49°): the missing ingredient is rock fabric, a scalar erodibility along a
strike field, not more tilt and not anisotropic routing. No measure of evenly spaced "veins"
passed ([register T48](terrain-method-decisions.md#t48---measures-of-the-veins-the-eye-sees-at-1500-km)).
The plain grading, not erosion, writes the platform basins' short texture at 3.6M (texture
length 3.01 to 2.15 mesh edges, Earth 3.34); a floor of 400 km² on the drainage area in its
head grade gives 3.71 with flat land 27.3 % (Earth 26.0) and is the next step.

**2026-11-18 (flood basalts):** flood basalts are hard rock without uplift of their own,
stripped where ranges rise faster than 30–100 m/Myr. Raised at 150 m/Myr, provinces stood at
medians of 1.3–2.6 km and a third of seed 1337's highest land; Earth's on shields stand
0.40–0.85 km on 12 km cells, higher ones on uplift of their own. They now stand at 0.29–0.94 km.
Lower trap uplift alone left belt-crossing provinces at 4.6–5.2 km (p95)
([ADR-0151](../adr/0151-flood-basalts-are-hard-rock-stripped-from-rising-ranges.md),
[flood-basalt provinces](2026-11-18-flood-basalt-provinces.md)).

**2026-11-17 (coastal belt):** researched without a change. 25–100 km inland Aethelara's land is
12 % nearly flat against Earth's 22 %; its basins match Earth's land on thick sediment, but its
shields carry 500–1,000 m of relief within 50 km where Earth's mostly carry under 250 m.
Removing or halving the cratonic marginal swell, steady swells, twice as erodible shields and
shields that stop rising late each gained one to three points; in steady state relief and height
both follow uplift over erodibility ([coastal belt](2026-11-17-coastal-belt.md)).

**2026-11-17 (coastal plains):** rivers build delta plains: low ground within 20 km × (A / 3,000
km²)^0.23 of a mouth draining at least 1,000 km² fills to a plain graded from the sea, without
fans, and is held as a basin. Earth's low land per HydroRIVERS mouth grows about as drainage
area^0.46, two to five times Aethelara's; land within 25 km of the shore becomes as flat as
Earth's (22 / 21 % against 20 / 22 %), low coastal land 2.92 % of the land (2.04, Earth 3.76).
Deltas graded like other plains, with fans, gained no low land
([ADR-0150](../adr/0150-rivers-build-delta-plains.md), [coastal
plains](2026-11-17-coastal-plains.md)).

**2026-11-17 (lowlands outside basins):** researched without a change. Aethelara's lowlands
outside basins are as flat as Earth's inland, but within 100 km of the coast 2 % flat against
13–17 % on Earth's land on little sediment, with half Earth's share of land below 25 m; removing
or halving the cratonic marginal swell, steady swells and softer shields left them as they were.
Earth's low coastal land is largely deposited, which Aethelara does not model ([lowlands outside
basins](2026-11-17-lowlands-outside-basins.md)).

**2026-11-17 (lowland plains):** basin plains are graded per node at 0.0011 (A / 150 km²)^-0.6,
no gentler than 0.00027, times a smooth log-normal factor (spread 0.8) by plain: on Earth's
plains (thick sediment, under 250 m of relief within 50 km) 12 km cells fall from 0.0016 where
they drain only themselves to 0.0003 along big rivers, half of them flat in every rainfall
class, where Aethelara's evenly graded plains were 90 % flat. Plains are now 50.7 % flat (Earth
50.1 %); grading by area alone left only 5 % of headwater cells flat (Earth 32 %)
([ADR-0148](../adr/0148-plains-carry-shallow-valleys.md), [lowland
plains](2026-11-17-lowland-plains.md)).

**2026-11-16 (mid-height land):** basin plains are graded at 3e-4 instead of 1e-4, as Earth's
nearly flat land on thick sediment rises about 0.26 m per km inland (100 / 205 m at 100–300 /
300–700 km from the coast, where Aethelara's plains stood 63 / 98 m); minor ranges, hill country
and active margins cover less land; erodibility 2.9e-6, shields 11 and swells 34 m/Myr, refitted
with Earth's share of land with 500 m of relief within 50 km. Rough land falls from 49.4 to 42.7
% (Earth 36.8 %), smooth land at 200–500 m rises from 7.4 to 13.1 % (16.9 %); lowlands become
too flat on 12 km cells (59 % against 47 %). Slower ranges alone moved rough land by 1–4 points
([ADR-0147](../adr/0147-plains-rise-inland-and-ranges-cluster.md), [mid-height
land](2026-11-16-mid-height-land.md)).

**2026-11-16 (gentle ground):** old platforms sag 800 m into broad basins where the swell field
is low, filled like flexural basins and bounded by ranges, plateaus and flood basalts. On
CRUST1.0, 38 % of Earth's land lies on more than 1 km of sediment and holds half its nearly flat
land on 12 km cells, mostly in basins over 0.5 million km²; Aethelara's basins were 9 % of its
land. They now cover 32 %, flat land rises from 18.5 to 27.3 % (Earth 26.0 %) and the median
height falls to 374 m (Earth 379). Basins over all of the low swell field (47 % of the land)
stood the land too low; refitted rates gained no more than run-to-run scatter
([ADR-0146](../adr/0146-platforms-sag-into-broad-basins.md), [gentle
ground](2026-11-16-gentle-ground.md)).

**2026-11-15 (steep ground):** erosion is K (A + A0)^m S (1 + (A + A0)^m S / 190), quadratic
above a channel steepness instead of a slope, with a 40 km² process area and coarse edges at
(spacing / 12 km)^0.23 times their length. On 12 km cells Earth's mountain headwaters fell 0.027
and Aethelara's 0.018: the 600 km² process area was four cells, and a threshold slope halved
channel concavity on fast ground. The steepest tenth now falls 0.026 (0.015, Earth 0.023) and
range A stands p95 3,695 m (2,786; Andes 3,884); flat land falls to 18.5 % (24.5 %, Earth 26 %),
as the old process area had hidden gentle ground rougher than Earth's. A smaller process area
alone, the steepness threshold alone and shields rising late were not chosen
([ADR-0145](../adr/0145-steep-channels-by-steepness-not-slope.md), [steep
ground](2026-11-15-steep-ground.md)).

**2026-11-15:** plateaus behind great ranges rise steadily again, only swells late: raised late
on hard flood basalt, one stood 9,216 m on seed 1337 ([ADR-0144
revision](../adr/0144-swells-and-plateaus-rise-late-shields-slowly.md#revision-2026-11-15),
[plateaus on hard rock](2026-11-15-plateaus-on-hard-rock.md)).

**2026-11-14:** swells and plateaus rise 80 % in the run's last fifth and shields at 8.7 m/Myr,
fitted to Earth's flat share by height
([ADR-0144](../adr/0144-swells-and-plateaus-rise-late-shields-slowly.md), [uniform
relief](2026-11-14-uniform-relief.md)).

**2026-11-13:** basin plains rise in alluvial fans below their ranges at Earth's median piedmont
profile, and rivers cut through fans that would dam an outlet
([ADR-0143](../adr/0143-basin-plains-rise-in-fans-below-their-ranges.md), [piedmont
fans](2026-11-13-piedmont-fans.md)).

**2026-11-13:** planet erosion is K (A + A0)^m S (1 + S / S_c): linear on gentle ground and
quadratic on steep, S_c 0.0174 on a 12 km mesh falling as spacing^-0.4 so heights hold across
meshes. In 2,215 10Be-dated basins the slope exponent is about 2 (reduced major axis 1.9 pooled,
1.7 within studies); with n = 1 Aethelara's channels rising at 1–3 mm/yr were twice as steep as
Earth's and its land stood up to 4.4 km above the snowline where Earth's 12 km cells stand at
most 2.2 km above it. Now k_sn at 0.1–1 mm/yr matches Earth's, 4 cells stand above 6 km instead
of 1,585, and land more than 1 km above the snowline falls from 0.38 to 0.10 % (Earth 0.04 %). A
slope exponent of 2 everywhere was not chosen: gentle interiors then stood twice as high as
Earth's ([ADR-0141](../adr/0141-steep-channels-erode-faster-than-slope.md), [fast-rising
belts](2026-11-13-fast-rising-belts.md)).

**2026-11-12 (heights):** planet erosion counts each edge at (spacing / 12 km)^0.11 times its
length, as coarser meshes resolve fewer of a river's bends (flow paths 1.37 times the straight
distance at 48 km, 1.60 at 12 km, where Earth's routed alike wind 1.58), so heights hold across
meshes; and procedural shields rise at 14 m/Myr instead of 50 and swells at 36 instead of 80,
with 400 m of inherited relief, fitted to Earth's land without Antarctica and Greenland on the
planet's own mesh (ETOPO 2022: a fifth above 1 km, median 380 m; the old 29 % counted
Antarctica's ice). Lower erodibility was not chosen: it reached Earth's land above 3 km, which
is Tibet and the Altiplano, by steepening fast belts already twice as steep as Earth's
([ADR-0140](../adr/0140-heights-follow-earths-land-without-ice-sheets.md),
[hypsometry](2026-11-12-hypsometry.md)).

**2026-11-12:** erosion weights drainage by runoff relative to the land mean raised to 0.25 and
normalised to a mean of 1: in 2,180 basins dated by cosmogenic 10Be (GLO-90, CHELSA), channel
steepness at a given erosion rate follows runoff as R^-0.02 by chi and R^-0.17 by slope and
area, where full weights give R^-0.45; climate passes then move the relief about 115 m rms
instead of 480, and default erodibility 3.3e-6 keeps Earth's share of land above 2 km
([ADR-0138](../adr/0138-erosion-weights-runoff-weakly.md), [climate passes that
settle](2026-11-12-climate-passes-that-settle.md)).

**2026-10-06: in-house implicit stream power on the sphere mesh is the experimental M2 relief
process** (numba kernels, coast base level, process-scale area;
[evidence](2026-10-06-whole-planet-erosion-relief.md)). Landlab: **executed isolated
reference.** Chronology/uplift/resistance controls work; final channel profiles and grid
sensitivity prevent production acceptance. Chosen starting reference for integration, not
automatically a shipped runtime dependency.

**2026-10-29: regional hillslopes stand no steeper than 35° between nodes**, lowered after every
erosion step as landslides hold Earth's fast-rising ranges; the steepest local map on Aethelara
stood at a median 48.7° where the Annapurna stands at 33.9°, and now at 36.6°
([evidence](2026-10-29-fine-level-drainage-against-reference-terrain.md),
[ADR-0114](../adr/0114-regional-hillslopes-at-a-threshold-slope.md)). Nonlinear hillslope
diffusion was not chosen: it needs explicit time steps at node spacing.

**Evidence / reason to revisit**

[Executed comparison](2026-09-24-landscape-evolution-reference.md), equations/units, [dependency
boundary](../DEPENDENCIES.md). **M3-M4:** adapt existing
work; **M5:** accept or replace based on integrated evidence.

### D12 — Fastscape Python, Fastscapelib C++/Python and Fortran variants

**Disposition and conclusion**

**Deferred alternatives.** Front end, compiled dependency and Fortran implementation are
distinct. Recorded Windows/Python wheel and license boundaries favored the already executed
reference; no family-wide algorithm rejection.

**Evidence / reason to revisit**

[2026-09-24
comparison/probe](2026-09-24-landscape-evolution-models.md#alternatives-and-why-they-are-not-the-first-integration).
Recheck current platform/license facts only if the integrated reference has a concrete
capability or cost gap.

### D13 — analytical erosion, particle/grid erosion, HighMap and MultiScaleErosion

**Disposition and conclusion**

**Researched alternatives; not adopted.** Analytical approaches may supply fast maturity
effects; particles/grid transport and multiscale methods have different mass, continuity and
detail contracts. Do not replace chronological evidence with a visual smoothing pass.

**Evidence / reason to revisit**

[Evolution papers/options](2026-09-24-landscape-evolution-models.md), [prototype
contracts](2026-09-04-terrain-prototype-contracts.md), [landform
diversity](2026-09-04-terrain-realism-and-landform-diversity.md). Revisit a specific **M3
cost**, **M6 detail** or **M7 transport** failure.

### D14 — SPACE bedrock/mobile-cover erosion and deposition

**Disposition and conclusion**

**Reference import checked, experiment pending.** Incision-only evolution exports removed
material; it does not establish floodplains or deposition. SPACE needs compatible
single-receiver discharge, cover, porosity and flooded-node controls.

**Evidence / reason to revisit**

[Import/research evidence](2026-09-25-groundwater-and-terrain-architecture.md), LE4
ledger/model. **M7:** one material-balance comparison after the basic integrated path.

### D15 — Dupuit groundwater, GroundwaterDupuitPercolator, GOEMod, MODFLOW

**Disposition and conclusion**

**Component import checked / external candidates untested.** Groundwater can change capture and
spring supply, but does not excuse unexplained surface sinks. Needs recharge, aquifer
head/storage and exchange, not an arbitrary underground receiver link.

**Evidence / reason to revisit**

[Groundwater review](2026-09-25-groundwater-and-terrain-architecture.md), G1 contract. **M7:**
analytic shallow-aquifer and water-ledger control, then a measured drainage-density gap.

### D16 — LateralEroder, Lithology, resistant layers and canyons

**Disposition and conclusion**

**Imports checked; simulations untested.** Layer resistance/base-level change and lateral
erosion are candidate canyon mechanisms; full karst is not a prerequisite. Vertical carving
alone does not verify width/rims or material accounting.

**Evidence / reason to revisit**

[Canyon/layer review](2026-09-25-groundwater-and-terrain-architecture.md). **M7:** matched
vertical-only/lateral and layered/uniform controls after integrated ground is usable.

### D17 — karst/conduit graphs, MODFLOW-CFP, caves and collapse

**Disposition and conclusion**

**Deferred candidates.** Require explicit substrate, losing streams, springs, storage and
separate subsurface geometry. A single-valued terrain DEM cannot express a cave roof/floor
system.

**Evidence / reason to revisit**

[Karst discussion](2026-09-25-groundwater-and-terrain-architecture.md), [architecture
boundary](../architecture/README.md). Revisit only
after a simpler conservative surface/aquifer model and a concrete cave requirement.

### D18 — stochastic geomorphological transport, geotransport, CUDA backends

**Disposition and conclusion**

**Source-reviewed candidates, not locally validated.** Paper/model, library, GPU backend and
license are separate decisions. Conservation, reproducibility, Windows support and scaling
remain open.

**Evidence / reason to revisit**

[Recent transport review](2026-09-24-landscape-evolution-models.md), [earlier GPU/prototype
review](2026-09-04-terrain-prototype-contracts.md). **M7** or a measured compute blocker;
require CPU/reference controls and a dependency audit first.

## Climate, oceans, tectonics and ecology

### D19 — seasonal energy balance, moisture advection and land-water/runoff budget

**Disposition and conclusion**

**2026-12-13:** mixing added the equivalent of 1.22–1.34% of simulated gross rain
to the atmospheric inventory on Earth. Both corrections closed that term but
worsened the overall shadow and coastal scores. Test advection separately
([moisture ledger](2026-12-13-flood-ice-and-moisture.md#atmospheric-moisture)).

**2026-11-24:** adopted the single-pass refit of T32's control (ADR-0178, `planet-climate-v14`).
In the subtropics air flowing poleward of its latitude's mean rises and equatorward air sinks,
at 0.167 hPa per m/s, and seven rain constants are refitted with it. On Earth's relief the score
falls from 0.856 to 0.765, the south-eastern US gets 0.72 of Earth's rain (0.32) and eastern
Australia 0.85 (0.36), and the Ganges keeps its monsoon (1.17); rain shadows score slightly
worse and west coasts stay five to seven times too wet. On Aethelara's climate mesh its
subtropical east coasts get a sixth to a third more rain, and dry land and winter snow hold; on
the 3.2M builds water through basins over 100,000 km² rises from 47–50 % to 52–56 % (Earth 53 %)
([east coasts and the
monsoon](2026-11-23-east-coasts-and-the-monsoon.md#adoption-of-the-single-pass-refit)).

**2026-11-23 (second pass):** rejected trial (T32). A second climate pass with a low west of the
first pass's rain and rain-aware temperatures scores 0.681 against 0.765 for a single-pass refit
of the same constants. Its fitted low is about a hundred times what Earth's pressure supports,
six times Earth's pressure spread, and wets Arabia; rain-aware temperatures alone gain 0.1–0.3
°C. The single-pass refit with a poleward-wind term (0.765 against 0.856, Ganges 1.17,
south-eastern US 0.72) is the open candidate ([east coasts and the
monsoon](2026-11-23-east-coasts-and-the-monsoon.md#a-second-climate-pass)).

**2026-11-23 (east coasts):** rejected trial (T31). Subtropical winds fitted to NCEP's, with the
rain refitted, agree far better with Earth's (direction 0.28 to 0.69–0.73) but score worse on
rain (0.34–0.36 against 0.29), and the Ganges loses its monsoon (0.08 of Earth's rain). Earth's
own pressure scores worse too. The climate's temperatures are 5–7 °C too cold over dry land in
summer and 2–7 °C too warm over wet land; Earth's monsoon low lies west of its rain ([east
coasts and the monsoon](2026-11-23-east-coasts-and-the-monsoon.md)).

**2026-11-22:** high pressure weakens storm rain over 40 hPa instead of stopping it at 11 hPa,
and dries the air at 0.003 per hPa. Earth's lowland at 40–70°N gets about half its winter rain
under highs of 9–30 hPa, and almost none of it goes without. Land there under 30 mm in its cold
half-year falls from 32.5 % to 7.1 % (Earth 6.1 %): western Siberia now gets 31 mm (Earth 182),
the US Plains 120 (123). The annual score holds at 0.29. The climate's winter highs are twice
Earth's strength and centred too far north, so Siberia stays too dry and Mongolia and north-east
China too wet ([ADR-0177](../adr/0177-winter-highs-weaken-storms-without-stopping-them.md),
[winter snow](2026-11-22-winter-snow-under-continental-highs.md)).

**2026-11-21:** winds come from sea-level pressure for each half-year (latitude belts plus heat
lows and cold highs from the planet's own temperatures, frictional balance), and rain follows
rising air: low pressure rains, high pressure stops storms and dries the air, and a summer heat
low rises only where westerly or poleward inflow feeds it. On Earth's relief the Sahara gets 151
mm (Earth 25; before 365), Arabia 205 (101; 1,155), India 1,093 (1,042; 483) and the western
Amazon 1,865 (2,503; 1,029), and the score falls from 0.63 to 0.29, about that of rain from
Earth's own rising air (NCEP/NCAR, 0.31–0.33); Earth's winds alone had left Arabia at 1,163 mm.
Rain shadows were scored in the last fit, as wet interiors had filled them; winters under
continental highs are too dry
([ADR-0176](../adr/0176-rain-follows-rising-air-under-pressure-winds.md), [rain follows rising
air](2026-11-21-rain-follows-rising-air.md)).

**2026-11-19 (great rivers):** researched without a change. Against HydroRIVERS, Aethelara's
largest river carries 10–16k m³/s (Amazon 206k) and its 10 largest 9 % of the sea-bound water
(Earth 38 %). Its basins gather drainage about as Earth's do apart from an Amazon, but its
million-km² basins are dry (2–160 mm of runoff) and its wet land is coastal. With the climate's
Earth error divided out of its rain, the largest would carry 26–33k m³/s and water through
basins over 100,000 km² would match Earth's (52–54 % against 53 %) ([great
rivers](2026-11-19-great-rivers.md)).

**2026-11-19 (rain inland):** researched without a change. Run on Earth's own relief against
WorldClim 2.1, the climate gets mid-latitudes right, but tropical and high-latitude interiors
get a third to two thirds of Earth's rain and the Sahara and Arabia 10–15 times it, as the
summer rain belt follows subtropical land with the trade easterlies. Recycling, storm reach,
mixing, seasonal capacity, Budyko recycling, rain by relative humidity and monsoons driven by
high ground each mended one region and broke another; a nine-parameter fit scored best by
erasing deserts ([rain inland and at high
latitudes](2026-11-19-rain-inland-and-at-high-latitudes.md)).

**2026-11-12:** moist low-level air rises over high ground only U/N (7 m/s over 0.01 s⁻¹, about
700 m) and flows round the rest without raining, and boundary currents take the side of their
basin averaged over 300 km: Aethelara's wettest 30 km got 21 m a year at 2–6 km where Earth's
(WorldClim, CHELSA) get about 7 m near sea level, and now 9.2 m on windward slopes at 0.4–1.5 km
([ADR-0139](../adr/0139-moist-air-flows-round-high-ground.md), [orographic
hotspots](2026-11-12-orographic-hotspots.md)).

**2026-11-10:** downscaled precipitation takes the windward and leeward contrast the moisture
mesh cannot hold from linear theory (D20, ADR-0125,
[evidence](2026-11-10-orographic-rain-below-the-moisture-mesh.md)).

**2026-10-07:** moisture transport runs on at most 200k nodes and is downscaled
([evidence](2026-10-07-earth-scale-landforms.md)). Also **2026-10-07:** moisture eddy mixing is
a physical, mesh-independent diffusivity (1.5–7×10⁵ m²/s by latitude)
([evidence](2026-10-07-world-scale-detail.md)).

**2026-10-06 experimental (planet harness):** prescribed latitude temperature with
lapse/continentality, two-season wind belts, semi-Lagrangian moisture with storm-track import
and recycling, Hargreaves PET, Budyko runoff; runoff weights erosion
([evidence](2026-10-06-planet-climate-v0.md)). Seasonal fields, continentality and monsoon shift
follow ([evidence](2026-10-08-continentality-and-koppen.md)). No energy balance yet.

**Evidence / reason to revisit**

[World review](2026-09-24-world-context-enrichment.md), equations/units. **M5:** energy-balance
check and accepted heat/water tests with declared uncertainty.

### D20 — Smith-Barstad orographic precipitation, Climlab, xclim

**Disposition and conclusion**

**2026-11-10: Smith-Barstad used** (implemented in-house, no dependency) below the planet's
moisture mesh: fitted to CHELSA at twelve Earth ranges (2,000 s delays, moist stability 0.003
s⁻¹), it removes 8–47 % of fine-scale precipitation variance at eight ranges at their known
winds and overshoots round isolated high volcanoes
([evidence](2026-11-10-orographic-rain-below-the-moisture-mesh.md), ADR-0125). Earlier: **source
references / untested adapters.** Orographic linear theory is a regional comparator; Climlab
supplies energy-balance controls; xclim derives indicators, not a planet's climate. None is
selected as an entire runtime engine.

**Evidence / reason to revisit**

[World-source comparison](2026-09-24-world-context-enrichment.md), [climate
tools](2026-09-04-technology-and-world-systems.md#climate-software). Revisit for a bounded
**M2/M5** validation need; verify current packaging when selected.

### D21 — authored shelf/slope/basin bathymetry and mixed-layer ocean hypotheses

**Disposition and conclusion**

**2026-11-18:** the planet's display ocean floor falls from the shelf edge towards a 3.5 km foot
over lengths that differ along the coast (walls to borderlands) and rises to the plate-age floor
over 350 km, fitted to ETOPO 2022 on 12 km cells by distance past the shelf edge. The wall of
3.2 km over a fixed 90 km was **replaced**; depths of 200–3,000 m cover 14 % of the sea, from 6
% (Earth 17 %) ([ADR-0153](../adr/0153-continental-slopes-vary-and-rise-to-the-plates-floor.md),
[report](2026-11-18-continental-slope-and-rise.md)). **Removed** on 2026-11-25 (ADR-0182): the
separate bounded depth product gave way to sea profiles on the planet's own sea floor;
**candidate** physical coupling. Geography cannot uniquely recover ocean history/depth.
Depth/error support is not water volume, seasonal mixed-layer heat capacity or a circulation
solution.

**2026-12-03 (the floor's look):** Earth's sea floor sampled at the planet's 12 km mesh and
drawn as the planet is still reads as Earth, so an oriented fabric can reach the look; the
readable grain runs mostly along the spreading direction. The planet's floor puts 3.6–4.9 times
as much roughness at 160–1,000 km as at 24–160 km, against Earth's 0.9–1.2
([report](2026-12-03-sea-floor-fabric-ceiling.md)).

**2026-12-03 (depth by age, relief v57):** the planet's floor was too deep for its age (GDH1
kept deepening to 5.6 km where Earth's median levels at 5.0–5.1 km; +0.3 km at 70–100 Myr,
+0.4–0.5 km beyond 100 Myr), so the plate floor now follows a curve fitted to Earth's depth by
age, with a spread about it that is skewed shallow, plateaus as chains of domes on 1 % of the
sea, and basins behind island arcs and narrow openings. Built at 800,000 nodes, seed 1337 fails
only FS5 and FS6 and seed 20261006 only FS5, near-margin medians that lie 350–400 m shallower on
that mesh than at 3.2M; no 3.2M build exists, so the gates are not confirmed where they are
judged ([ADR-0186](../adr/0186-the-sea-floor-follows-earths-depth-by-age.md),
[report](2026-11-26-sea-floor-by-age.md)). The plateau outlines are not close to Earth's (owner,
2026-12-02). A prototype of the floor in the plate's own frame, on kept ground of a 3.2M v56
build, reads as a sea floor at ocean scale and passes the far-sea gates it scores but the share
at 200–3,000 m (4.98 % against 7.48–11.20 %); its port replaces the plateau and margin terms
([report](2026-12-03-sea-floor-in-the-plate-frame.md)).

**2026-12-03 (margins and trench, relief v59):** margins follow their type and the size of
their land part, fitted to Earth's measured margins rather than to the gates: per coast point a
shelf, slope and rise blended in log between passive and active medians, shortened on small
land parts, falling as 1 − exp(−(d / L)^1.4) (Earth's passive and active medians fit the
exponent at 1.37–1.44), the rise from the slope's foot. Passive medians come to 31, 75 and
125 km (Earth 31, 75 and 131 km) and the median depth past a passive shelf edge lies within
250 m of Earth's to 500 km. A coastal trench lies 110 km past the shelf edge on the side the
land's plate moves to, with the margin as its inner wall, and fades off shelves wider than
100 km. Where several lands' margins reach a node, the shallowest floor stands, which removes
the 4.7 km step where the nearest coast changed from an island to a continent. The shelf share
(4.14 %), the far sea at 200–3,000 m (3.37 %) and at 5–6 km (30.84 %) and the 0–25 km median
(2 m above its band) are left out of band: Earth carries that shallow sea with shelf seas, polar
shelves and more coast, which the provinces of the next package are to make. Active margins lie
224–409 m too deep beyond the trench's axis. A trench wall down to the trench's own depth and a
passive rise of 260 km were not adopted. Measured by recombining the floor on kept ground of a
3.2M v56 build; no planet build of v59 exists
([ADR-0189](../adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md)).

**2026-12-04 (shelf seas, basin by basin):** no rule per node finds Earth's shelf seas
(T40). Enclosure matches Earth's shallow area in the zone 50 km and more from the coast but
half of what it selects is deep; the planet's plate model has no sea that no ridge made; no
crust definition from ridges, trenches and the land envelope places shallow water well
enough (precision 0.34 as a depth rule from the predicted edge, 0.70 on Earth's true edge).
Which enclosed basin is shallow is history the planet does not have: Earth's 68 enclosed
basins are shallow throughout or deep with partial shelves, and only latitude tells them
apart (9 of 32 mostly shallow below 40°, 25 of 36 from 40° up), while the planet's 55 are
low-latitude and deep. An authored sea area sets any basin (ADR-0181, ADR-0182); the default
for the rest is a seeded draw, basin by basin, at Earth's frequency by latitude (0.28 and
0.69), built next as relief v62 (below). On the kept ground over 20 seeds it adds 2.6 /
4.4 / 6.8 Mkm², takes the shelf share to 4.90 / 5.40 / 6.10 % (below its band, with about
half of the new shelf on floor deeper than 2 km today) and leaves the far-sea gates nearly
where they were. A flat chance of 0.5 and the shelf length by coast class (T41) were not
adopted. What stays short is largely the drawn world's shorter polar and enclosed coast,
accepted for now ([report](2026-12-04-shelf-seas-basin-by-basin.md),
[ADR-0189 revision](../adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md#revision-2026-12-04-package-3-starts-with-enclosed-basins-drawn-one-by-one)).

**2026-12-04 (the basins' default in the product, relief v62):** the seeded draw is built:
each enclosed basin of 50,000 km² and more is shallow with chance 0.28 below 40° and 0.69
from 40° up, keyed by the sea-floor stage seed and the cell of a 300 km grid that holds the
basin's centre, and takes Earth's shallow-basin depth by coast distance; its open side falls
to the floor outside, 90 % of the way at 436 km, Earth's measure. An authored sea area with a
setting other than automatic overrides the draw for its water. Over 20 seeds on the kept
ground it adds 3.02 / 4.47 / 5.77 Mkm² and takes the shelf share to 5.01 / 5.43 / 5.80 %,
below its band in every seed; FS1 3.57 % and FS2 30.74 % at the median. The open side's 90 %
(the prototype's was 100 %) puts FS1 about 0.1 point higher. The largest step at a changed
node is 512.8 m/km (514.8 before), the floor's own flank of a small shallow patch, not made
by the draw. The provinces of package 3 come next
([report](2026-12-04-shelf-seas-basin-by-basin.md#9-the-default-in-the-product-relief-v62),
[ADR-0189 revision](../adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md#revision-2026-12-04-second-the-basins-default-is-built)).

**2026-12-04 (relief v62 at 3.2M nodes):** on 3.2M builds of both seeds the basins' default
reads as it did recombined: 56 and 58 basins found, 22 and 17 drawn, all of them under
200 m. S1 (5.89 and 4.69 %) and FS1 (3.34 and 3.54 %) stay below their bands, the
plate-frame floor's known state, not a new loss; the far-sea area differs from the
recombined floor's (264.3 against 275.8 M km² on main), by the volcanism stage's islands and
shallow tops, as the next paragraph's report shows
([report](2026-12-04-relief-v62-at-3.2m-nodes.md#2-enclosed-sea-basins-on-the-builds)).

**2026-12-04 (ridge-born plateaus in the product, relief v63):** the sea floor's ocean
plateaus are provinces of massifs born at a ridge, in the frame of its pair: six per
123.2 M km² of sea 35 to 140 Myr old and over 500 km from land (Earth's density, the
fraction rounded by a draw; 7 or 8 on the measured world), each from its own stream of the
sea-floor stage seed, with smooth flanks (profile power 6 to 8) and no rim. Fitted over two
rounds to Earth's plateaus; over 20 seeds on the kept ground the radius is 437 km, the top
2,734 m and the flank 87 km (Earth 428 km, 2,900 m, 91 km); solidity 0.73 against 0.54 did
not move in 14 variants and top relief is 1,270 m against 1,600 m. A half fades out towards
the other side of its pair, which takes the largest step at a changed node from up to
2,144 m/km to 131 to 401 m/km (bound 412). No province keeps a conjugate half: the ridge
frame puts a ridge's two flanks in reversed pair numbers (99.0 % of ridge-boundary edges),
a defect found on the way and left as the next open item. FS1 rises 0.04 points at the
median (3.58 to 3.62 %). The far-sea area's difference is explained: the volcanism stage's
1,716 islands and 2,297 submerged tops shallower than 200 m, put into the recombined floor,
take 275.82 to the build's 264.28 M km² exactly
([report](2026-12-04-ridge-born-plateaus.md),
[ADR-0189 revision](../adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md#revision-2026-12-04-third-ridge-born-plateaus-are-built)).

**2026-12-04 (one ridge pair for both flanks, relief v64):** the ridge frame's defect is
fixed: the ridge's nodes are the opening-boundary nodes of the lower-numbered plate of
each boundary, chosen by the plates' identity (the sign of a distance of −0.0 is no
choice), so both flanks share one pair, one pole and one set of segments. On the kept
ground, ridge-boundary edges with one pair across them rise from 0.6 to 99.6 % and ridge
length with two flanks wider than 500 km from 1.9 to 47.4 %; over 20 seeds conjugates are
kept in 7 (ten in all, none on the world's own seed). No gate changes side (FS1 3.604 to
3.723 %). Depth by age is the one reading that got worse (the median at 120 to 140 Myr
308 m deeper than Earth's, the 10th percentile at 90 to 100 Myr 441 m shallower): accepted
for now, its refit is package 4's. The whole floor's largest step rises from 617 to
882 m/km at one axial nodal deep. One of 32 opening boundaries has no ridge now, kept as
the simpler rule
([report](2026-12-04-one-ridge-pair-for-both-flanks.md),
[ADR-0189 revision](../adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md#revision-2026-12-04-fourth-one-ridge-pair-for-both-flanks-of-a-ridge)).

**2026-12-04 (hotspot tracks with head plateaus, relief v65):** where a plate carried floor
over a fixed plume it left a track: an aseismic ridge on floor that was young then, a lower
and narrower ridge with a chain of edifices on floor that was old, a swell, a moat and, at 40 %
of the old ends at sea, a head plateau. The plumes are the tectonic ones and sea plumes of the
floor's own (14 on the measured world). The tracks are the floor's last step, a load that
lifts floor to no shallower than 300 m, so they make nothing shallower than 200 m (placed
among the sea features they added 0.024 M km² there, the fabric's hills drawn on floor lifted
to the cap); with authored seas the order is the floor, the shallow basins, the tracks, then
the authored targets. The ridge and chain are fitted to Earth's (ridge crest 1.43 km, a sea
plume's chain 1.81 km high and 60.1 km wide at half crest). On the own seed's recombined
floor FS2 falls from 30.544 to 27.717 % (inside its band, as on all 20 seeds) and FS1 rises
from 3.723 to 4.630 % (still under its band). The 10th percentile of depth at 90 to 100 Myr
is 569 m shallower than Earth's (441 before): accepted for now, package 4's refit. Open: an
on-ridge plume's bank looks too smooth by eye, and a tectonic track's finished look with the
volcanism stage's volcanoes is not verified
([report](2026-12-04-hotspot-tracks-on-the-sea-floor.md),
[ADR-0189 revision](../adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md#revision-2026-12-04-fifth-hotspot-tracks-with-head-plateaus)).

**2026-12-04 (continental fragments, relief v66):** a fragment is a sliver of continental
crust rifted off a passive coast and carried seaward; where its weight is full it replaces
the floor and its fabric down to its top and never deepens it. Count and areas follow
Earth's 14 submerged continental parts (areas scaled to `FRAGMENT_SHARE` 0.024 of the sea
at least 400 km from land); a draw is moved to a passive coastline of a land part over 1 M
km² and carried along the ridge pair's flow line by a log-normal gap through 220 / 420 /
1,300 km. The fragments come after the shallow basins and before the tracks, which lift
them as they lift any floor; what they lift stays 300 m deep, so they make nothing
shallower than 200 m. A fragment stands off any land by half its short axis plus 200 km:
without that the coast fade removed half the nominal area at the median fragment and the
fit needed 0.035, 2.15 times Earth's share; with it 0.024 gives 1.641 % of the gate's far
sea at the median of 21 seeds against Earth's 1.63 %. The top's relief of 150 m is judged
by eye, no Earth figure being on record. On the own seed's recombined floor FS1 rises from
4.630 to 6.330 % (still under its band), S1 does not move, and no changed node over the
step bound was steepened. The fragments' nodes raise the 10th percentile of old floor's
depth by up to 500 m (the worst p10 miss 1,072 m, 570 m without them: package 4's refit).
Accepted for now: two meshes share about three quarters of the fragments, and the largest
is 1.4 times Earth's largest on the own seed. Open: the nearly flat tops and smooth
outlines by eye, and a meeting with a margin feature at the shelf edge
([report](2026-12-04-continental-fragments-on-the-sea-floor.md),
[ADR-0189 revision](../adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md#revision-2026-12-04-sixth-continental-fragments)).

**2026-12-05 (island arcs, relief v67):** behind an ocean-ocean trench stands a frontal arc,
and past its back-arc basin a remnant arc; both are ridges under water that lift floor
towards their top and never deepen it, and what they lift stays 300 m deep, so they make
nothing shallower than 200 m. The frontal arc takes the trench gate's presence alone, so it
stands where its trench stands and its height does not follow the trench's depth: with the
trench's strength scaling it the top per profile came to a median of 2.42 km against Earth's
0.4 to 1.9; lumps of 0.8 to 1 and a drawn top of 0.4 to 1.9 km give 1.70 km (the fit of four
variants over 21 seeds). The remnant arc fades out where the nearest boundary changes:
without that, changed nodes were steepened past the step bound on 3 of 20 seeds. Arcs come
after the shallow basins and before the fragments. On the own seed's recombined floor FS1
rises from 6.330 to 6.963 % (still under its band; the arcs add 0.63 points where Earth's
carry 0.56), S1 does not move, and no changed node over the step bound was steepened.
Package 3 is complete; the depth law's refit is package 4's. Accepted for now: the share
near a trench at 200 to 3,000 m (9.2 % against Earth's 8.2 %), the arcs' FS1 points and the
trench axis lifted by up to 1.0 km at a few nodes. Open: back-arc basins as a field of their
own, and the arcs' look with the volcanism stage's islands
([report](2026-12-05-island-arcs-on-the-sea-floor.md),
[ADR-0189 revision](../adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md#revision-2026-12-05-seventh-island-arcs)).

**2026-12-05 (the depth refit and the builds, relief v68):** the depth for age and the long
wave are refitted to Earth's median by age on the corrected frame's ages; the form of both is
unchanged (ADR-0186), only the constants move (ridge depth 2,871 to 2,765 m, subsidence 310 to
298, old floor 5,678 to 5,537 m, long wave 200 / 800 m to 276 / 587 m with its age scale 40 to
138 Myr, its deep side 0.5 to 0.6). The law was fitted to the composed floor's median on the own
seed, the long wave to its p90 and p10 over 21 seeds. The mean signed miss of the median by age
band falls from +74.4 to +2.1 m and the worst misses p10 / p50 / p90 from 1,136 / 160 / 321 m to
947 / 93 / 377 m; the bands older than 70 Myr stay up to 93 m off, not the 60 m aimed at,
because the provinces lift the median unevenly and a monotone law cannot follow that without a
new term (none added). On the recombined floor FS1 rises from 6.963 to 7.120 %, FS2 falls from
26.81 to 24.52 % and S1 stays 5.793 %. Both seeds are built at 3.2M and 800k nodes, the first
planet builds since v62: FS2 is inside its band on both seeds (25.14 and 26.94 %), no sea gate
left its band against v62, and the drawn land, rivers and lakes are identical to v62's (only
volcanic islands move, so a later sea change leaves the land as it is). Accepted for now, with
numbers in [accepted for now](../strategy/accepted-for-now.md): S1 5.89 and 4.68 %, short
because the drawn world's coast is shorter than Earth's (at Earth's coast density 7.94 and
6.32 %); FS1 6.42 and 6.02 %, equal to Earth's aged ocean floor (6.34 %) while Earth's other
2.44 points stand on submerged continental crust and marginal seas; seed 1337's FS4 and FS5
13 and 21 m past their band; the depth by age in the old bands. Tested directly: on Earth's
own coastline the generator's S1 is 6.52 / 7.21 / 8.32 % over eight floors, inside the band on
every one, while its FS1 stays under (5.85 to 7.31 %). Open: the arcs, tracks,
fragments, plumes and basins by eye on the builds, FS1 higher at 800k than at 3.2M, the step
at an axial nodal deep and the look measures not read on a build
([report](2026-12-05-sea-depth-refit-and-relief-v68-builds.md),
[ADR-0189 revision](../adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md#revision-2026-12-05-eighth-the-depth-refit-and-the-builds-the-port-is-complete)).

**Evidence / reason to revisit**

[Bathymetry evidence](2026-09-25-authored-world-bathymetry.md), world contract. **Next:** none
for the removed product; the planet's sea floor takes authored sea profiles (ADR-0182). The
plate-frame port is complete (packages 1 to 4) and the sea is closed for now. S1's shortfall
is the drawn map's shorter coast (tested on Earth's own coastline) and rises only when the owner
draws more coast or authors shelf seas; the sea reopens with shelf seas far from the coast or a
province for submerged continental crust (FS1), with the volcanic islands' flanks or the
active margins (FS4 and FS5 on seed 1337), or to take up an open item of the sea floor in [TODO](../../TODO.md)
([plan](../strategy/README.md#now-the-gates-missing-mechanisms)).

### D22 — ExoPlaSim, Isca, ROCKE-3D, Generic-PCM reduced ocean and GEOCLIM7

**Disposition and conclusion**

**Deferred external references.** Larger climate/ocean/carbon models add build, cost and
calibration work; they are not needed to prove the first connected workflow. No local execution
is implied by the source audit.

**Evidence / reason to revisit**

[2026-09-24 comparison](2026-09-24-world-context-enrichment.md), [earlier systems
review](2026-09-04-technology-and-world-systems.md). **M8:** choose one only for a measured
circulation/history gap on frozen world fixtures.

### D23 — Plate tectonics: in-house kinematic plates; GPlates, pyGPlates/GPlately, WorldEngine/platec

**Disposition and conclusion**

**2026-12-11 (strips, margins and a cordillera, after relief v69):** researched without a
change ([report](2026-12-11-plain-floor-margins-and-rock-fabric.md)). Margin crests now make 49
to 80 % of the thin high strips left on v69, collision highlands of low or mid budget 8 to 39 %.
On Earth every region above 1.5 km and at least 1,500 km long is at least 242 km wide; v69's
narrowest long ones are 48 to 78 km. **Not adopted:** any margin change alone
([register T49](terrain-method-decisions.md#t49---lower-or-re-rock-the-margin-crest-alone)).
The crest at a gain of 0.55 on range rock (M3b) removes 94 and 75 % of the margins' strips but
loses R11, R3a and R3b on ground 1337+3, because the margins are the generated relief's most
continuous rough ground (hit share 50.8 % against 40.9 % elsewhere, Earth 51.0 %) and much of
its high land; lowering sinks strips, it does not widen them. A subduction test selects nothing:
the plate model has no oceanic convergent boundary along its leading coasts
([register T51](terrain-method-decisions.md#t51---select-margins-by-a-subduction-test)), while
leading stretches by motion are plentiful (best per ground 2,971 / 3,940 / 5,564 km at p10 / 50 /
90). **Decided as the next design:** a two-class margin (a low rough coast range at M3b or lower,
and at most one broad cordillera of 250 to 450 km on the stretch with the best length times
seaward rate, allowed to be absent; a 350 km body wholly above 1.5 km gives back 68 to 88 % of the
high land M3b takes), then the highland-and-belt step (a ramp on the budget from about 400 km, a
wider minimum, the belt under a small budget low and rough), then one product package with an
ADR that supersedes decisions 4 and 5 of
[ADR-0190](../adr/0190-margin-ranges-stand-as-one-crest-and-belts-hold-their-height.md). Strips are
scored by the thin length at 1.5 and 1.0 km at 3.6M; 900k, prominence strips and the refitted
forcing proxy do not serve ([register T52](terrain-method-decisions.md#t52---a-900k-mesh-as-a-trial-mesh-for-strips-and-gates),
[T53](terrain-method-decisions.md#t53---prominence-strips-and-the-refitted-forcing-proxy)).
ADR-0191's highland with almost no closing is rare (2 of 258 stretches on 28 seeds). Earth's
plateau interiors are gentle (32.5 % of their area under 1 km of 50 km relief, v69's mature cores
0 to 3.1 %): a package of its own after the strips. Scored in Earth's ice convention, which
counts land under the generator's own ice, ground 20261006+1 has slope p90 (R5) over its ceiling
([report](2026-12-11-plain-floor-margins-and-rock-fabric.md#2-two-scoring-conventions)).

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
([register T46](terrain-method-decisions.md#t46---the-collision-highlands-side-at-one-half-and-a-lift-scaled-by-its-target)).
**Researched without a change**
([report](2026-12-11-eye-tells-strips-grain-and-highlands.md)): the owner told all 24
patches of a blind quiz apart, at 4,000 km by long thin high strips (Earth 476 km per 10 M km² of land above
1.5 km with length over width above 15, the generator 1,969 to 3,510, v69 2,000 and 2,226).
They come from margin ranges on shield rock (30–80 %) and active belts (20–64 %), not rift
flanks (0–7 %). Earth keeps high ground out of strips by being low (old ranges), joined to a
broad body or short; generated strips are 70–136 km wide, the Andes 247 km. The next step is
"height needs width": a collision budget gives a broad body or a low rough range, and margin
ranges stand on the range rock they are built for. Strips are scored at 3.6M: a 225k ground
reverses their order, and the forcing finds only half of them
([register T47](terrain-method-decisions.md#t47---strips-read-on-a-225k-ground-and-the-forcing-as-a-score-for-strips)).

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
([report](2026-12-04-the-coastal-crest-in-the-product.md),
[register T42 to T44](terrain-method-decisions.md#t42---bridge-or-smooth-the-leading-gate-further),
[accepted for now](../strategy/accepted-for-now.md#37-range-continuity-on-the-main-seed-and-the-height-of-coastal-crests)).
The port named in the entry below is this change.

**2026-12-04 (relief v62 at 3.2M nodes):** read on 3.2M builds of both seeds, every high-ground
figure that was short is closer and none is worse. R11 at 400 km is 41.5 on main (band from
42.0) and 42.1 on 1337; R10 gains 4.5 and 4.1 points and stays short; ranges above 1,500 m stand on
27.5 and 27.1 % of leading coasts against Earth's 28.4 % on the same measure (800,000-node
builds read 37 to 39 % on a like disc: the share falls on the finer mesh). Crest height (2.1 to 2.4 km) and the first crest's place (212 to
225 km inland, drawn at 150) stay accepted for now
([report](2026-12-04-relief-v62-at-3.2m-nodes.md#1-the-gates-v56-against-v62)).

**2026-12-04 (province blend):** an authored province changes the forcing only across its own
transition, by a distance-to-edge smoothstep per province's `transition_km`; smoothing all
land over the median transition took 5 to 46 % off belt uplift everywhere, differently by
mesh, and was a defect. **Adopted**, relief v60 (commit `c067ed2`,
[report](2026-12-04-coastal-ranges-against-earth.md#3-the-authored-province-smoothing-l6)).

**2026-12-04 (coastal ranges against Earth):** margin ranges are drawn as a crest in Earth's
shape (distance min(D, 0.45 W) with D about 150 km, 69 km seaward and 119 km inland at half
height) with `L3m`'s parts, as one product change: **adopted for the port**, which landed as relief v61 (entry above). At 200k against today's product land above 1, 1.5 and 2 km, R8,
R10 and R11 move toward Earth on both seeds; R11 at 400 km stays 40.9 on main (Earth 42.9)
and reaches 42.9 on 1337, held down where the leading-edge gate ends. A crest at a set
distance inland (284 or 396 km) passes the gate but is not Earth's distance (Earth's first
crest behind a trench coast: 138 km), so it is **not adopted**. A late lift tied to the
ranges is **held**: alone it fails and lowers R9 by 1 to 5 points. Remaining: the length of
leading stretches, then the crest's height
([report](2026-12-04-coastal-ranges-against-earth.md),
[register T38 and T39](terrain-method-decisions.md#t38---smooth-the-uplift-of-all-land-over-the-median-province-transition)).

**2026-11-18 (rift flanks):** rift flanks rise at 0.4 mm/yr at the border faults and fall away
over 70 km, the flank away from the master fault at half the rate, and the floor lies 0.8 of its
half-width towards the master fault, so the valley steps sideways; twin shoulder ridges 25–45 km
wide were **replaced**, as Earth's six rifts stand in broad rises (ETOPO 2022). On both seeds'
3.2M builds the sections lie inside the six rifts' range at every distance, the main seed at the
high end, and the lower flank stands 0.20–0.30 of the higher one against 0.39
([report](2026-11-18-rift-flanks.md), ADR-0156).

**2026-11-18 (old ranges):** old orogens rise at 0.02 of an active belt's rate over half-widths
of 100–250 km and stand 0.46–0.48 km above the land beside them, about 100 km wide, as Earth's
Paleozoic orogens do (0.4–0.7 km and 85–130 km on sections across the Urals, Appalachians,
Scandes and Great Dividing Range, ETOPO 2022); at 0.45 of that rate over 40–100 km they had
stood 1.7–1.9 km high and 60 km wide and were **replaced**. Minor belts vary along strike,
saddles stand at 0.3 of a massif, and a younger structure cuts an older one
([report](2026-11-18-old-ranges-low-and-broad.md), ADR-0155).

**2026-11-18:** old orogens stand on the sutures of 30 older plates and minor belts on those of
300 terranes, drawn like the present plates, where they closed fast enough; zero lines of noise
were **replaced**, as they coil and close into rings. Where a node's nearest boundary changes,
the closing rate is blended over 100 km and what lies on one side of a boundary fades out, so
nothing ends at a straight seam. Ground with 500 m of relief keeps 0.30–0.32 of its strike over
400 km, from 0.19–0.24 (Earth 0.36, ETOPO 2022 on 12 km cells), at the same uplift and heights
([report](2026-11-18-ranges-as-open-arcs.md), ADR-0154). **Used (experimental):** an in-house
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

[Plates report](2026-10-08-plate-tectonics-and-sediment.md), [world-context
review](2026-09-24-world-context-enrichment.md). **M8:** revisit if explicit reconstruction
inputs or a geography-changing scenario are requested.

### D23a — Volcanism and wonders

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
([report](2026-11-15-benches-shields-and-closed-lakes.md)). **Used (experimental):** volcanoes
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

[Volcanism report](2026-10-08-volcanism.md), [wonder pass
speed](2026-10-15-first-map-and-wonder-pass-speed.md). Revisit for eruption histories or
below-sea-level floors.

### D24 — Koppen/bioclimatic or Holdridge-style classification, wetlands and land use

**Disposition and conclusion**

**2026-10-08: Köppen–Geiger classes** from the planet climate's seasonal fields
([evidence](2026-10-08-continentality-and-koppen.md)).

**2026-10-06: provisional Whittaker-style labels** from temperature, warm season and P/PET in
the planet harness ([evidence](2026-10-06-planet-climate-v0.md)); accepted classification still
deferred.

**2026-11-10:** continuous cover fields with 21 classes and a wetland overlay were derived from
the saved fields in a prototype; a 12 km mesh finds about 1.8 % wetland against Earth's 6.9 %
([evidence](2026-11-10-land-cover-and-tree-instances.md)).

**2026-11-19:** land cover is a pipeline stage (`planet_cover`, ADR-0168): continuous tree,
grass, bare and wetland with 21 classes; on planet-3200k-v32 the class groups match the
2026-11-10 report within 0.5 points. The provisional Whittaker labels are removed.

**Evidence / reason to revisit**

[Environmental
categories](2026-09-04-technology-and-world-systems.md#zones-biomes-and-environmental-categories),
world sequence. **M8:** accepted climate/water/substrate fields and explicit classification
thresholds.

## Regional detail, storage, display and implementation technology

### D25 — verified parent replay, residual detail, bilinear bubbles and history-conditioned refinement

**Disposition and conclusion**

**Used** parent identity/replay infrastructure; residual detail remains **experimental**.
**Rejected trial T03:** preserving bilinear means damaged authored structure and channels.
Same-field overlap is not independent enrichment or history replay.

**Evidence / reason to revisit**

[T03](terrain-method-decisions.md#t03---preserve-parent-means-with-bilinear-bubble-detail),
[parent reference](2026-09-23-verified-parent-detail.md), [shared-edge
detail](2026-09-23-shared-edge-detail.md), LE6, [nested
levels](2026-10-19-nested-regional-levels.md). **M6:** planet regional tiles (ADR-0086) are the
current path; nested levels need boundary/downsample/fine-flow controls; tiles are seeded from
smooth (Clough-Tocher) parent fields, since triangle-linear seeds left the parent's triangles as
creased facets
([report](2026-10-12-straight-display-lines.md#faceted-regional-relief--2026-10-14)).

**2026-10-18:** inherited flow is conserved across levels. Windows hold their routing rim as a
wall at the highest neighbouring height inside; outlets at zero beyond it had drained every rim
pixel straight out, 96-99.9 % of the inflow on Aethelara, so a local window on a 160,000 km2
river drew none. Each parent river enters where it crosses the rim, or at the nearest pixel
within one parent spacing from which the window's water runs inward. Level parents reach the
longest planet step beyond the area they serve, since planet rivers enter at their first node
inside; tiles no longer weight inherited drainage by the local runoff a second time
(`planet-blended-tiles-v10`). Sediment-basin margins are refined below the planet mesh like lake
shores: every level samples planet basin depth smoothly at points displaced by nested noise
octaves (four planet spacings down to twice its own spacing), so plain meets mountains along a
dissected front instead of a contour straight within each planet triangle; smooth sampling alone
only bent the kinks. Front roughness at each level's parent scale is self-similar, 3-5 % of the
parent spacing on the synthetic planet. Level parents take planet forcing smoothly too, and
smooth sampling works at unit scale: SciPy's gradient tolerance is absolute, so uplift in m/yr
had interpolated worse than linearly (`planet-blended-tiles-v11`, [ADR-0086
revision](../adr/0086-regional-planet-detail-from-blended-tiles.md#revision-2026-10-18)).

**2026-10-18:** level-1 rivers ran straight between tile nodes and met at right angles: they
followed valleys of the triangle-linear tile relief, creases along nearly collinear mesh edges
or inherited straight planet river segments, not routing artefacts. Windows and level parents
now sample the tile blend along an area-preserving curl-noise flow, one octave sequence from two
level-1 spacings for every level (amplitude 0.15 of each wavelength), each level taking the
octaves its tiles cannot carry down to its own spacing; valleys bend while heights, the area at
each height and depressions are kept. On Aethelara level 1, cells of rivers over 2,000 km² in
straight runs of ten steps fell from 0.156 to 0.058 and straight right-angle confluences from 22
to 5; at level 3 straight runs fell from 0.076 to 0.046 (`planet-blended-tiles-v12`,
[ADR-0106](../adr/0106-wind-regional-valleys-below-the-tile-mesh.md),
[report](2026-10-12-straight-display-lines.md#straight-regional-rivers--2026-10-18)). Flat
resolution, routing over display relief (filled land 1 % to 11 %) and a plain domain warp (folds
by steepness 0.15, weak below) were rejected
([T20](terrain-method-decisions.md#t20---straighten-regional-rivers-in-routing-over-display-detail-or-by-a-plain-warp)).

**2026-10-19:** smooth parent samples stay within the values at their parent triangle's corners.
With real gradients the cubics had overshot steep fronts: on Aethelara a province tile's target
fell 1,100 m below its triangle's lowest corner, 5 % of its nodes lay below theirs, and a ring
held at sea level at such a dip drained a 160,000 km2 river to it. Overlapping tiles then held
that river 100-170 m apart, and the levels below inherited a 50 m barrier on its course. Against
v12 the 90th percentile of overlapping tiles' spread over that window fell from 96 m to 83 m
(province) and from 47 m to 33 m (local); ridges in its mountains still differ by up to 1 km
between tiles (`planet-blended-tiles-v13`, [ADR-0086
revision](../adr/0086-regional-planet-detail-from-blended-tiles.md#revision-2026-10-19)).

**2026-10-19:** every level keeps the height of the level above at that level's spacing. Tiles
had been calibrated so that their relief, smoothed over the parent spacing, matched the parent
itself, which smoothing lowers at peaks, and the secant chased that target into overshoots: on
Aethelara provinces stood 205-531 m above regions in 5 km means above 2 km, and regions drew 5.3
km peaks over 2.4 km planet mountains. Calibrated against the parent smoothed alike, the
province lies 16 m below the region (69 m above on the steepest 30 %, where eroded basin plains
still lift the uplift around them), and the region 39 m above the planet on steep ground
(`planet-blended-tiles-v14`,
[ADR-0108](../adr/0108-calibrate-regional-relief-against-the-parent-smoothed-alike.md)).
Ratio-only, catchment-mean, damped and capped updates, weighting by the uplift each node gets,
and adding the remaining error after erosion were not chosen: none did better in mountain tiles,
where drainage couples the correction (100-300 m RMS); weighting flooded the province's lowered
basin plain, and adding the error tilts rivers.

**2026-10-19:** sediment-basin plains hold the planet's level at every level. Tiles had eroded
them 335-433 m below the planet on Aethelara, differently in each tile (200 m apart at level 1).
Basin land now never erodes below the planet's plain, which level parents carry on the planet
mesh; the floor holds inside the implicit erosion sweep and is breached where sampling leaves
sills between parent nodes (a Priority-Flood breach, the dual of the fill). Tiles start from the
breached parent surface, basins without random roughness. Parent rivers keep bankfull channels
(0.27 Q^0.39 m, Moody and Troutman 2002), traced along their links and cut through the ring only
where they leave; spurs of the refined basin margin stop at their banks; level parents let no
water out near where planet rivers enter. The plains lie within 2.3 m of the planet at every
level, and overlapping tiles differ there by 4.4, 4.2 and 0.6 m. Level plains had carried no
river course to the level below, so the planet now grades them (D06); refilling after erosion, a
fill to each tile's own spill and channels along the planet's links at every level were
rejected. Still open: at a junction there the province and local maps take another branch than
the region and the planet (`planet-blended-tiles-v15`, [ADR-0086
revision](../adr/0086-regional-planet-detail-from-blended-tiles.md#revision-2026-10-19-sediment-basin-plains),
[T21](terrain-method-decisions.md#t21---hold-regional-basin-plains-at-the-sampled-parent-surface-or-refill-them)).

**2026-10-19:** mountain tiles calibrate as well as smooth ones. A node's uplift lifts
everything upstream of it, and the per-node secant had ignored that: valley floors pinned by
their outlets took threefold jumps that smoothing spread onto the ridges above. The correction
is now fitted to the relief uplift builds along the drainage (steady-state steps U dx / (K (A +
A0)^m) summed down each path, held at basin floors), by least squares weighted by that relief
over two valley spacings, starting from the steady state of the starting surface; the lift from
corrections downstream counts where the last prediction held. On the Aethelara windows' tiles
the final error fell from 84 to 43 m RMS at level 1 and from 125 to 92 m at level 2, and the
mean high-ground bias per tile from 88 to 26 m and from 73 to 42 m; the synthetic test planet
converges 75-34-17-11-8 m against 156-120-24-16-11 m (`planet-blended-tiles-v16`,
[ADR-0109](../adr/0109-fit-regional-uplift-corrections-along-the-drainage.md)). Gauss-Newton on
the full fixed-network model, full coupling, measured gains and a linear starting factor were
not chosen: divides move between runs (level 2 answers 0.1 % more uplift with 14 m RMS of
noise), so they chased noise or overshot.

**2026-10-19:** a big river keeps one course through every level. Finer tiles had cut their
channels along their level parent's own drainage, routed on a lattice of its own: on the
Aethelara basin plain two province tiles cut the 160,000 km2 river 3.1 km apart on average (10.6
km at most), and the province and local maps took it north at a junction where the region runs
it north-west. Every level now traces the planet's links at its nodes carried into the planet's
relief through the level parents' chain of relief warps (`ReliefWarp.planet_points`), samples
the held plain at the same points, traces each link along its line from where it enters
(stepping towards the receiver drifted an eighth of the link's length off it) and grades channel
beds from the planet's height at one node to the next: sampled smoothly, the surface rose 30 m
across a link through a gap between hills, and a 252 km province tile filled 2,400 km2 of plain
behind it to drain out over its ring beside the river's entry. Province and local courses lie
2.0 and 1.2 km from the region's on average (5.1 and 4.5 km) and leave the window within 0.5 km
of where it does; the two tiles cut the river 0.5 km apart, the plain stays within 2 m of the
smooth planet, and six pairs of overlapping synthetic level-1 windows agree on 94.0 % of river
pixels near their edges (90.0 %) (`planet-blended-tiles-v18`, [ADR-0086
revision](../adr/0086-regional-planet-detail-from-blended-tiles.md#revision-2026-10-19-one-river-course-through-every-level),
[T23](terrain-method-decisions.md#t23---carry-a-big-rivers-course-through-every-regional-level)).
Routing level parents in the channels too changed no course and was not kept.

**2026-10-26:** windows work out rivers, lakes and ponds on the sphere and only draw them flat.
On their own pixels, overlapping windows had routed differently by where the pixels lay, not
where routing started, and pixel steepest descent steps in eight directions (a river on a plane
30° off a grid axis ran 15° off its slope); fixed flat charts left seams between charts. Windows
now route on one jittered node per cell of an equiangular cubed sphere, at the ladder size
(2^(k/4) m) nearest their pixels, joined by spherical Delaunay (planar Delaunay in the
stereographic plane), with ties broken by the cells' world order; lakes, ponds and playas are
worked out there too and drawn into pixels up to each nearest wet cell's level. Paths on a
tilted plane follow the slope within 2.3° (median) in any direction; on six pairs of overlapping
test windows every river pixel of one lies within 1.5 pixels of the other's ink (99.5-100 %
before) and 99.2-100 % on its river pixels (96.2-100 %) (`planet-blended-tiles-v19`,
[ADR-0112](../adr/0112-regional-waters-on-sphere-cells.md),
[report](2026-10-26-sphere-routing-grid.md)). HEALPix, icosahedral grids and H3, jittered nodes
joined to their lattice neighbours (6° off the slope), and windows cut from flat charts were not
chosen.

**2026-10-26:** regional tiles are built on world-fixed nodes. Each tile had eroded a jittered
lattice in its own plane, with texture and roughness seeded per tile, so overlapping tiles held
different nodes and their blend averaged valleys that lay apart. Tiles and level parents now
take the cubed sphere's nodes at each level's spacing (cells of a lattice node's area, nodes
anywhere in their cell), triangulated on the sphere, with texture and roughness seeded per
level. On Aethelara overlapping tiles' spread fell from 47.6 to 7.8 m on average at level 1
(median 103 to 34 m at level 2), tiles' rivers coincide where they overlap (95 to 100 %, 71 to
87 % and 72 to 96 % within 1.5 spacings at levels 1-3), basin plains agree to a millimetre, and
hollows of the blend itself halve; on the synthetic test planet level-1 spread fell from 43 to
6.3 m. What remains is each tile's own uplift correction: targets agree, corrections differ by
4-16 %, and one pair of level-2 mountain tiles that never settles differs by up to 1.6 km
(`planet-blended-tiles-v20`, [ADR-0113](../adr/0113-regional-tiles-on-world-fixed-nodes.md),
[report](2026-10-26-world-fixed-tile-nodes.md)). Nodes within 0.4 of a cell, as routing cells
are, bent flow up to 5° towards the grid's axes (1.4° anywhere in the cell, 0.5° on the
lattice).

**2026-10-27:** display valleys are carved on the routing cells. Windows had carved their
shading relief D8 over their own pixels, which drew straight grooves at 0°, 45° and 90° down
smooth slopes in 20-30 km maps; carved on the cells their hydrology builds, they branch like
gullies, at the same cost per window and faster renders ([ADR-0112
revision](../adr/0112-regional-waters-on-sphere-cells.md#revision-2026-10-27-display-valleys-on-the-cells),
[report](2026-10-27-display-valleys-on-cells.md)). Sharing uplift corrections between
overlapping tiles helped some pairs and hurt others, and a larger halo barely helped
([T24](terrain-method-decisions.md#t24---share-uplift-corrections-between-overlapping-regional-tiles)).

**2026-10-27:** every level takes the planet's sediment basins, lakes and uplift, erodibility
and runoff where its relief holds them, the point the relief warps carry each of its points to,
as its channels and plain were taken; windows find lake cores where their own warp shows each
cell. Sampled in place, finer tiles held lakes and stopped uplift a warp displacement (1.5 km on
average at level 1) off the coarser relief's lake basins and plains. On Aethelara, lake shores
moved 487 m on average between region and province maps instead of 724 m (overlap 94.8 % against
92.4 %), and 100 m instead of 187 m to the local map (`planet-blended-tiles-v21`, [ADR-0106
revision](../adr/0106-wind-regional-valleys-below-the-tile-mesh.md#revision-2026-10-27-fields-follow-the-warp),
[report](2026-10-27-fronts-and-shores-between-levels.md)). Climate, coast, volcanoes and wonders
stay in place.

**2026-11-08:** tiles calibrate in threshold terrain. Each calibration run had eroded the whole
history again, and every run after a spatially varying update drew a different drainage network,
moving valleys and the threshold ridges above them: a summit tile's error swung by hundreds of
metres. Now three runs erode the whole history and each later run reruns its last third from the
run before, moved by what the new correction builds along its drainage; tiles take five updates
for the cost of three. On Aethelara's steepest range the local map stands 125 m above its
province in 5 km means instead of 225 m, summits agree within about 100 m, and overlapping
province tiles at the basin front differ by 48 m on average instead of 150 m
(`planet-blended-tiles-v23`,
[ADR-0115](../adr/0115-resume-regional-calibration-on-the-last-drainage.md),
[report](2026-11-08-threshold-tile-calibration.md)). A slope-limited calibration model, wider
fits and runs resumed from the first run did not settle the tiles
([T26](terrain-method-decisions.md#t26---calibrate-threshold-tiles-with-a-slope-limited-model-wider-fits-or-runs-resumed-from-the-first)).

**2026-11-10:** the relief warp bends an octave fully only up to three spacings of its level and
not from six. Bending every octave, it folded the valleys province and local tiles resolve into
marbled swirls: on Aethelara's steepest range the most sinuous tenth of river paths stood at
1.47 (province) and 1.45 (local) against the Annapurna's 1.37 and 1.28, now 1.40 and 1.41;
tapers from two spacings straightened the same belt's local rivers below every Earth range
(`planet-blended-tiles-v24`,
[ADR-0123](../adr/0123-relief-warp-spares-octaves-a-level-resolves.md),
[report](2026-11-10-relief-warp-octaves.md)).

**2026-11-10:** after its last calibration run each tile closes what it still misses of its
parent, moving ground over two valley spacings where uplift built relief; rivers cut through
where it rises. Overlapping province tiles had disagreed by their own misses, not for want of an
exchange: at the steepest range they agreed within 5 m and all missed their parent alike. Now
they differ by 28.5 m on average at the basin front instead of 47.6 m and 17.8 m at the volcano
instead of 45.3 m, local maps stand on their province within 9 m RMS in 5 km means instead of
221 m, and relief below the fit width is kept; closing at the parent spacing erased the tiles'
own valleys (relief −26 to −30 %) (`planet-blended-tiles-v25`,
[ADR-0124](../adr/0124-close-each-tiles-calibration-miss.md),
[report](2026-11-10-tile-calibration-miss.md)).

**2026-12-03:** windows cut each main stem at every confluence and smooth and wind each stretch
from its own nodes, so overlapping windows draw a confluence's lines alike whichever branch
continues: 0 of 7,568 points over 1 m apart where four lay up to 306 m apart; widths and bends
still follow each window's water, by at most 0.03 pixel (`planet-blended-tiles-v41`, [ADR-0112
revision](../adr/0112-regional-waters-on-sphere-cells.md#revision-2026-12-03-main-stems-drawn-in-stretches),
[ADR-0149
revision](../adr/0149-inherited-rivers-bring-what-they-gathered-beyond-the-rim.md#revision-2026-12-03-where-windows-still-rank-a-confluence-differently)).
Ranking branches by the planet's area
([T34](terrain-method-decisions.md#t34---rank-confluence-branches-by-the-planets-area)) and
holding an inherited river to a course fixed to the world
([T35](terrain-method-decisions.md#t35---hold-an-inherited-river-to-a-course-fixed-to-the-world))
were rejected.

**2026-12-03 (lakes and plains):** each open lake of a level-1 tile drains where a drawn river
leaves it, else by the planet's outlet, with its outflow held below the lake, so its river runs
on into the planet's next lake: on three Aethelara tiles at 800,000 nodes the lakes' exits lie
0.9–3.4 km from the planet's outflow link (17.5–227 km before) and their median share of the
planet's water is 0.97–1.11 (`planet-blended-tiles-v42`, [ADR-0086
revision](../adr/0086-regional-planet-detail-from-blended-tiles.md#revision-2026-12-03-lakes-leave-by-the-planets-outlet)).
A held plain and the land on its way out stay at or below the planet's plain, which removes
every rise above 5 m on four of six traced tiles and leaves four lake-shore nodes on the other
two, 13 m at most (`planet-blended-tiles-v43`, [ADR-0124
revision](../adr/0124-close-each-tiles-calibration-miss.md#revision-2026-12-03-held-plains-drain-where-the-planets-do)).

**2026-12-03 (steep ground):** the general tile rework is **parked**. On four summit pairs of a
3.2M-node planet of v56, overlapping province tiles differ by 19–100 m RMS (p99 74–420 m) and
part at small streams, rarely at drawn-river size (1 of 22 at 200 km²); they diverge in their
first erosion runs from identical inputs on the overlap, by each tile's own extent and fit.
Finished province windows of the same ground agree within 0.3–1.1 m RMS, with the same courses
and no visible blend band, so the blend hides the tiles' disagreement; it would matter only
where a level reads one tile without it. The planet's steep-channel term removes about 90 % of
the tiles' unfitted overshoot, but with the tiles' linear fit the planet's steep-channel and
snowline terms made agreement worse (122–207 m RMS), and a start fit consistent with the tiles'
own law helped two pairs and hurt two (33 → 137 m on one) while redrawing the map by 105–124 m
RMS: neither is adopted
([T36](terrain-method-decisions.md#t36---the-planets-erosion-terms-or-a-linear-start-fit-in-regional-tiles),
[report](2026-12-03-regional-agreement-on-steep-ground.md)). Only shared context (corrections
fitted once per level and shared, or overlap heights taken from one tile) could close the
raw-tile difference; neither was tested.

**2026-12-04 (drawn rivers' mouths):** a drawn river leaves a window at its own mouth: the
cells beyond the routing reach beside the last cell of each stretch that leaves count as exits
for the entry walls and the seal. The planet's routing can leave a node of a course out, so the
parent river crossed a window's rim about 70 km from the course's mouth; the window closed the
rim at the mouth, the course filled to a sill (409.8 m at level 2, 433.7 m at level 3) and the
river left there, so windows kept 1.000, 0.608 and 0.710 of the course at levels 1, 2 and 3
and keep 1.000 at all three now (`planet-blended-tiles-v45`, [ADR-0129
revision](../adr/0129-inherited-rivers-do-not-leave-beside-their-entry.md#revision-2026-12-04-a-drawn-river-leaves-a-window-at-its-own-mouth),
[report](2026-12-04-the-coastal-crest-in-the-product.md#7-what-the-full-suite-found-on-the-new-relief)).
A floor at the planet's course line in a tile's erosion would narrow the entry dip of a tile's
course on a low reach (65.9 m to 35.2 m) but loses the level-2 window's course: not adopted
([T45](terrain-method-decisions.md#t45---a-floor-at-the-planets-course-line-in-a-tiles-erosion));
the dip is accepted for now.

### D26 — NPY/NPZ, Float32 GeoTIFF, Rasterio/Affine; GeoPackage, xarray/Zarr

**Disposition and conclusion**

**Used** numeric build archives and GeoTIFF exchange. Additional vector containers or
chunked/seasonal stores remain **deferred** until a consumer and measured size/read pattern
justify them. Storage format changes do not fix a terrain representation.

**Evidence / reason to revisit**

Build contract, [dependencies](../DEPENDENCIES.md), [storage
review](2026-09-04-technology-and-world-systems.md#multidimensional-and-chunked-data). Revisit
in **M4-M6** only for actual publication or partial-read needs.

### D27 — Python/NumPy/native libraries, Numba, Rust/PyO3, CPU/GPU kernels

**Disposition and conclusion**

**2026-10-06: Numba used** at runtime for planet graph kernels (ADR-0085). The native rewrite is
scheduled for M5 and ports the stabilised planet core. **Used** Python for iteration with native
numerical libraries. Other acceleration and Rust migration are **deferred**, not ruled out.
Clear typed array/graph/stage boundaries limit future rewrite cost; no scheduled rewrite without
evidence.

**2026-10-19:** a full 3.2M-node build takes 8.5 min and 7.7 GiB. Erosion already runs in Numba
kernels and the rest in compiled libraries, so a native port is expected to give a constant
factor (perhaps 2–3×) and lower memory, not kilometre-scale planets. A hosted version would need
a background worker, a result cache and lower map memory first; the port is not required for it
(estimate).

**2026-12-02:** kernels are 42–45 % of a planet build and a cold compile costs 6.6 s, so no port
or ahead-of-time compile is planned; a build can write fewer maps and start from a kept ground
([ADR-0188](../adr/0188-a-planet-build-can-start-from-a-kept-ground.md)), a 3.2M-node build's
peak fell from 14.8 to 8.4 GiB by dropping one table
([report](2026-12-02-planet-build-memory.md)), a regional window on that planet builds with tile
processes in 4.7 GiB where it ran out of memory
([report](2026-12-03-regional-window-memory.md)), and tile processes share the kernel threads
([T33](terrain-method-decisions.md#t33---a-compiled-parallel-loop-for-the-regional-smoother)).

**Evidence / reason to revisit**

[Language and measurements](2026-09-05-language-and-performance.md), [build
speed](2026-10-19-planet-build-speed.md), [current dependencies](../DEPENDENCIES.md), R45-R47 in
TODO. Revisit a measured end-to-end bottleneck with Windows packaging, deterministic output and
complete workflow comparison.

### D28 — scientific colour maps, shaded relief and scale-aware water display

**Disposition and conclusion**

**Used** derived previews and large-water visibility rules. Map themes (atlas, topographic,
parchment, thematic) are registered once and shown in flat, globe and polar projections
([ADR-0087](../adr/0087-map-themes-and-projections.md)). Real small-river generation remains
**planned**. Display smoothing or hidden channels cannot establish better ground. Scientific
plots and illustrated presentation have separate purposes.

**2026-10-12:** ridged display detail is damped by a continuous slope; damping by the
sign-flipping ridged gradient had drawn scarps along the value-noise lattice.

**2026-10-15:** the app draws a planet's themes on demand: Generate and Apply draw the map
shown, and others are drawn in the background when first chosen and kept; builds still write
every theme.

**2026-10-17:** atlas and relief images anti-alias coasts by each coast pixel's supersampled
share of land, with the other side's colour taken from its neighbours; regional lake shores are
softened as world lakes are. A hard pixel-centre mask had drawn coasts as pixel stair-steps.

**2026-10-17:** globe and polar views are drawn by compiled per-pixel kernels: the world-frame
image is box-filtered east-west by `1/cos φ` and mip-mapped, and each pixel blends the two
levels its ground footprint needs, so a frame takes about 10 ms and coasts no longer shimmer; a
cube map, a tiled level-of-detail pyramid and a GPU widget were not needed
([ADR-0101](../adr/0101-interactive-globe-views.md)). Maps are also saved as glTF globe models
(`.glb`): the map unchanged from 60° N to 60° S and azimuthal images on the polar caps, because
one equirectangular texture drew radial streaks around the poles in three.js
([ADR-0102](../adr/0102-globe-models-in-gltf.md)).

**2026-10-18:** world-map hillshade sees volcano edifices, drawn at pixel scale, at half their
height: the 13x exaggeration that brings out mesh-smoothed relief shaded them as glossy domes.
Thirty per cent read flat on Aethelara. Wonders keep full shading.

**2026-10-18:** the app draws maps of meshes finer than 400,000 nodes (Detailed and Fine) 4,096
pixels wide, so zoomed globes and maps show their valleys; Quick and Standard keep 2,048, about
three pixels per mesh spacing. Drawing 4,096-pixel maps in the background whenever a view zooms
in was not chosen: on a 200,000-node planet the atlas took 25 s instead of 9 s and its shared
inputs peaked at 5.1 GB (0.35 GB held at 2,048, 1.3 GB at 4,096). Regional rivers are drawn at
least as wide as their channel (4.8 sqrt(Q) m, Leopold and Maddock), and narrower ones taper by
discharge against a fixed 10,000 m3/s instead of the window's largest river, which had kept
every big river two pixels wide at any zoom and let other rivers change a river's width.

**2026-10-18:** regional meanders are laid about each river's valley line, its routed pixel path
smoothed over half a wavelength, as sine-generated curves in closed form; each bend draws its
own swing, scaled by reach, and the swing shrinks where the valley line turns tightly. Offset
along each pixel step's normal, they had crossed into tangles once a 1,500 m3/s river reached a
39 m-pixel local map, and reaches too steep or too small to meander had drawn a pixel-scale
wobble; they now follow the routed path. The meander-belt wander was dropped, since the routed
path already wanders, and rivers join a meandering river where it is drawn.

**2026-10-18:** globe and polar views show the opened regional maps of the shown theme over the
planet map, sampled through each window's azimuthal equidistant mapping with its own mip levels,
fading out over the outer 4% of the radius, the deepest level on top; pixels coarser than a
world texel skip them, and a draped region's outline gives way to its map once that shows in
full ([ADR-0103](../adr/0103-regional-detail-on-the-globe.md)). Drawing regional themes on
demand for the globe was not chosen: it would queue slow regional rendering with the globe's
frames.

**2026-12-15:** Globe and polar inspection uses the deepest fully drawn regional
map under the cursor. A blended colour has no single elevation. At a faded edge
inspection falls back to the parent map, and during the fade from the planet
it keeps the planet readout ([ADR-0103](../adr/0103-regional-detail-on-the-globe.md)).

**2026-10-18:** the globe zooms past 16x only towards ground inside an opened regional map,
until the finest one there shows a texel per screen pixel: 37.5x for a 150 km province and
187.5x for a 30 km local window on Aethelara in a 1,000-pixel-tall view; zooming out and turning
are unrestricted, and `world view` stays at 16x
([ADR-0104](../adr/0104-zoom-the-globe-into-regional-maps.md)). A fixed higher limit was not
chosen: it magnifies the planet map into blur away from the windows. Double precision keeps
screen positions within a ten-thousandth of a pixel at such zooms, even at the poles.

**2026-10-18:** nested regional windows agree in tone. Finer levels resolve steeper slopes
(median 1.9x region to province and 2.1x province to local on Aethelara, but 1.1x for half-width
pixels at one level), so with level-blind slope thresholds and hillshade a local window drew its
mountains brown and 10 levels of luminance darker than the province. Colour, hillshade,
waterfalls and sand seas now see each window's slopes scaled to the level-1 mesh by
`(spacing / 5 km)^0.5`, with hillshade exaggeration 2.9 at level 1 (1.3 at province, 0.58
local); terrain position takes its 3 and 15 km means over the window's disc only, since display
relief outside it had made a 30 km window read as ridge and its plains pale. Local minus
province luminance over shared ground went from +2.5 (steep ground −8.9, gentle +6.9) to −0.9
(+1.5, −1.0) on v10 tiles, and from +9.7 to −0.1 on v11 tiles
([ADR-0105](../adr/0105-regional-levels-see-level-1-slopes.md)). Scaling by pixel size was not
chosen: slopes follow the level, not the pixel. Keeping exaggeration 1.3 at level 1 was not
chosen: provinces lost their relief.

**2026-10-18:** every regional level is as warm as the planet at its height. Level parents had
sampled the planet's temperatures, which hold at the planet surface, but windows lapse-corrected
them from the coarser tiles, so on Aethelara a province was 6.5 °C too warm on level-1 mountains
1 km above the planet surface. That had browned its forests through higher evapotranspiration.
Colour also lapse-corrected the mean of display relief, which valley carving lowers 750 m below
level-1 tiles on steep ground, warming the region's mountains by 5 °C. Colour now lapse-corrects
display relief only about its own mean over a mesh spacing. Province minus region luminance on
the steepest 30 % went from +5.0 to +10.3, and on the gentlest from −2.9 to +0.8. The province
is brighter because its tiles stand 455–722 m above the region's in 5 km means above 3 km
height, and it draws them colder
([ADR-0107](../adr/0107-regional-temperatures-follow-height-above-the-planet.md)). Fixing only
the display was not chosen: its closer agreement came from the too-warm province offsetting the
higher tiles.

**2026-10-19:** a globe or polar view can be saved turning once as an animated WebP
(`world spin`, Explore step): full colour and 4.4 MB for the app's 120-frame, 720-pixel turn,
where an animated GIF took 29 MB and an animated PNG 49 MB; video was not chosen because it
needs an encoder dependency ([ADR-0110](../adr/0110-spinning-globes-as-animated-webp.md)).

**2026-10-19:** regional linear dunes follow the zero contours of world-anchored noise at the
2.5 km dune spacing, averaged over 30 km along the wind (line integral convolution, Cabral and
Leedom 1993). A phase measured across the wind from the window's corner, with varying spacing,
had drawn rings and whorls and changed with the window. Dunes fade out where pixels cannot
resolve their spacing.

**2026-10-20:** globe models saved from the app carry the opened regional maps as opaque
surfaces lifted 0.2 mm per level above the 1 m globe, their rim fade drawn into their images
against what lies below; blended surfaces were not chosen because three.js sorts them by object
and would draw a region over its province
([ADR-0111](../adr/0111-regional-maps-in-globe-models.md)).

**2026-11-09:** colours and hillshade count the slope of display relief smoothed over 2.5 km in
full at every level and scale only finer slopes to level 1. Scaled whole, the gradient flattened
the mountain flanks every level resolves: on Aethelara's steepest range the hillshade averaged
0.62, 0.78 and 0.86 at the region, province and local level, and each finer map read 3-11
luminance levels brighter; now 0.62, 0.60 and 0.59. A lower exponent matched tones worse
([ADR-0116](../adr/0116-shade-level-one-slopes-in-full.md),
[report](2026-11-09-nested-map-tone.md)).

**2026-11-09:** display detail height shrinks as spacing^0.5, the counterpart of the slope
factor, instead of spacing^1.2; its slopes had eased with each finer level and were scaled down
again, so texture fell about threefold per level and local maps looked smooth (a volcano's local
map had a twelfth of its region's texture). Texture is now nearly constant across levels
([ADR-0117](../adr/0117-display-detail-steepens-like-resolved-relief.md)).

**2026-11-09:** display valleys are carved on cells a third of the mesh spacing and widened over
1.3 of them instead of at the pixel size; finer pixels had drawn denser, narrower gorges, and
the steepest range's local map read 9.5 luminance levels darker at a fifteenth of its spacing
than at a third. Maps now keep their tone within 1.1 levels; three detail octaves instead of
five changed nothing ([ADR-0118](../adr/0118-carve-display-valleys-at-their-level.md)).

**2026-11-09:** regional tints, contours, the parchment theme and the atlas's high-altitude rock
see the tiles' height plus display relief's departure about its own mean, as the climate has
since ADR-0107; display relief stood up to 1.4 km below the tiles at level 1, 0.7 km at level 2
and 0.3 km at level 3, so unshaded, finer relief-theme maps read up to 5.5 levels brighter than
the level above on steep ground, now within 3.1
([ADR-0119](../adr/0119-tint-display-relief-at-the-tiles-height.md)). Terrain position's means
reach past the window, moved as the planet's surface beyond it moves them, its 15 km term reads
that height, and colours see the whole slope scaled to level 1 while the hillshade keeps the
split; over the window's disc alone a local map's 15 km means were mostly its own mean, so
unshaded atlas levels differed by up to 4.2 levels on steep ground, now within 1.0
([ADR-0120](../adr/0120-colour-nested-maps-by-the-same-terrain.md)). Making relief finer than
2.5 km tone-neutral in the hillshade, against the broad relief's light or the tiles', was
rejected: it closed the remaining 2-level gap at one site and opened one at another
([report](2026-11-09-nested-map-tone.md#drawn-provinces-fine-relief-in-the-hillshade)). Maps
drawn coarser than a third of their spacing carve valleys on the level's cells too, each pixel
taking the mean of the cells in it, so a province at two thirds reads at most 0.9 levels
brighter than at a third instead of 2.2
([ADR-0121](../adr/0121-carve-display-valleys-on-level-cells-at-any-pixels.md)).

**2026-11-09:** drawn through the app's shading beside Copernicus ranges, region and province
maps have about three quarters of Earth's colour slopes and local maps of threshold ranges 1.6
times, because display detail and the slope factor assume slopes steepen ×2.24 per level where
Earth's steepen ×1.2–1.9 below province pixels; an Earth-fitted slope factor with detail held at
threshold slopes was not adopted: the steepest range's local map read 3.3 levels darker than its
province ([report](2026-11-09-province-slopes-against-earth.md)).

**2026-11-10:** display detail adds Earth's relief about each level's mesh spacing and every
coarser level's (rms `0.115 (1 − exp(−t / 0.22))` per spacing at resolved slope `t`, on five
Copernicus ranges at 200 m to 5 km) where the window's relief lacks it, valleys cutting up to 20
times it, and the slope factor is `((spacing + 300 m) / 5.3 km)^0.5`; relief about the mesh went
from 0.67, 0.92–1.15 and 1.91–2.08 of Earth's at the region, province and local level to 0.76,
0.90–1.09 and 1.18–1.45. Detail about the window's own spacing alone broke nesting, and noise
carrying the relief drew speckle instead of valleys
([ADR-0122](../adr/0122-display-detail-adds-earths-relief-below-each-mesh.md)). The Annapurna
and Taiwan carry 1.11–1.14 times that law and the Zagros, Apennines and Nevada 0.79–0.83;
neither the slope nor the relief over five or ten spacings explains it, so no erosion-rate term
was added ([report](2026-11-09-province-slopes-against-earth.md#what-remains)).

**2026-11-10:** meandering rivers leave oxbow lakes: each bend, identified by its landmark and
count, holds one with chance 0.2 per wavelength of its channel, a loop of the sine-generated
curve turning 1.0-1.9 radians each way, a median 10 channel widths long and 0.3-0.7 of the
river's width, placed within the bends' amplitude plus a wavelength of the valley line and drawn
as a water line where it clears the rivers; it holds water from P/PET 0.2 to 0.5. Along ten of
Earth's meandering rivers (ESA WorldCover) a median 0.22 oxbows lie beside each wavelength of
channel, 9 widths long and 0.4 wide. Loops at cut-off (1.6-2.4 radians) were too closed, and a
narrower belt drew too few (T29,
[ADR-0127](../adr/0127-oxbow-lakes-beside-meandering-rivers.md)).

**2026-11-10:** overlapping maps draw a river's meanders alike: windows take a level parent's
drainage counted once per node, as the planet counts it, where the parent had weighted its own
nodes by runoff and changed a river's drainage by up to 10 % with where its rim cut it;
landmarks lie half a wavelength apart, the bend rate eased through them along a monotone cubic
and the river's own wavelength stretched by 1.07, and reaches' swings come from marks smoothed
over 1.5 wavelengths. Overlapping province maps 12 km apart draw 0.991 of their meanders within
a pixel (0.911) and 0.95 of their oxbow pixels (0.73), 25 km apart 0.959 (0.696) and 0.87
(0.35); half-bends vary in length by 0.29 of their mean, against 0.34-0.61 on eight of Earth's
rivers (WorldCover) and 0.11 before. A rate fitted per stretch made loops meet (T30,
[ADR-0128](../adr/0128-meanders-that-agree-between-overlapping-windows.md)).

**2026-11-11:** where a window's inherited river leaves across its routing rim nearer to where
parent rivers enter than to where they leave, the rim within a parent spacing of that point is
closed like an entry wall and the water routed again; on a level basin plain the planet's
channel had crossed a local map's rim a kilometre from the parent's river, and the map let a
28,000 km² river straight back out. 3 of 25 big inflows in twelve windows had leaked, all on
that plain ([ADR-0129](../adr/0129-inherited-rivers-do-not-leave-beside-their-entry.md)).

**2026-11-11:** every level weights inherited drainage by runoff, as the planet eroded: tiles
take the planet's rivers in, wall their entries and cut their channels by the planet's
runoff-weighted drainage, level parents route it alongside unweighted drainage, and windows draw
each river's width, meanders and oxbows from the runoff it gathers while picking rivers by area.
For Aethelara's rivers over 10,000 km² weighted drainage is a median 0.26 of unweighted
(0.05-3.5); the basin plain's river is drawn at 821 m³/s instead of 283 and the dry interior's
at 537 instead of 4,571 ([ADR-0130](../adr/0130-weight-inherited-drainage-by-runoff.md)).

**2026-11-11:** regional bends swing 0.85-2.0 radians times a reach factor of 0.7-1.05, at most
1.95, instead of 0.7-1.8 times 0.55-1.05: measured alike (channel over a valley line smoothed by
a wavelength), eight of Earth's meandering reaches (ESA WorldCover) run a median 1.52 times
their valley (1.28-1.75) and drawn rivers ran 1.27, now 1.52; Earth's tightest tenth of
half-bends reach 1.6-2.3 times their chord, drawn 2.0. Swings skewed towards open bends matched
Earth's median half-bend but not its sinuosity, and swings up to 2.1 made loops meet
([ADR-0131](../adr/0131-meanders-as-sinuous-as-earths.md)).

**2026-11-11:** Earth's relief about a band grows with the ground's erosion rate: in 1,826
basins dated by cosmogenic 10Be (OCTOPUS, Copernicus DEM) it is the law times 0.89, 1.19 and
1.55 about 200 m, 1 km and 5 km from 0.10, 0.57 and 1.4 mm/yr up, divided by 1.19, 1.16 and 1.39
for each tenfold slower rate, the parent's uplift standing in for the rate; below a 1 km mesh
slopes are taken to steepen x1.61 on slow ground and x1.33 on fast ground (x1.6 and x1.33 in the
basins). The steepest province went from 25.4 to 27.9 degrees on ground with over 1.6 km of
relief (Annapurna 30.0) and local maps of fast ranges from 1.3-1.4 to 1.2-1.25 times Earth's
relief at their rate; with ADR-0122's slope factor, their local maps read up to 5.7 levels
brighter than their province
([ADR-0132](../adr/0132-display-detail-grows-with-erosion-rate.md)).

**2026-11-11:** region maps of fast ranges carry 0.5-0.6 of Earth's relief about their 5 km mesh
at their rate: a band's noise puts 0.53-0.58 of its rms about its mesh (0.31-0.51 at finer
bands), and only province and local valleys, cutting into coarser bands' relief, make up the
rest. Dividing the 5 km band's noise by that share or carving region valleys on a ninth of the
spacing brought regions to 0.81-0.96 but darkened them against their provinces by up to 8.6
luminance levels; drawn alike beside the Annapurna and Taiwan, region and province maps both
carry three quarters of Earth's colour slopes, so no change was adopted
([report](2026-11-11-region-relief-about-its-mesh.md)).

**2026-11-11:** display detail is gradient noise, each octave on its own turned lattice: as
value noise on one lattice, ridged detail drew square blocks and straight creases, north-south
and east-west near the equator and the poles (about 10 km blocks on local maps of a range 2
degrees from the equator). It draws 0.8 of each band's deficit, so as much lies about the mesh
as with value noise; region maps keep their relief and provinces and local maps gain 2-11 %
([lattice blocks](2026-11-11-lattice-blocks-in-display-detail.md)).

**2026-11-11:** drawn alike at the app's pixel sizes, Aethelara's slopes are 0.80-1.14 of fast
ranges' at every level (three quarters only at an eighth of the spacing); above the treeline
rock follows slope from gentle slopes on, fitted to ESA WorldCover on the Alps and the Southern
Alps, and height draws none ([ADR-0133](../adr/0133-rock-follows-slope-above-the-treeline.md),
[Earth's slopes and rock](2026-11-11-earth-slopes-and-rock-at-every-level.md)).

**2026-11-11:** regional maps draw rivers by runoff-weighted drainage, as the planet's maps do,
at 2,000, 200 and 20 km² of land at the mean runoff on regions, provinces and local maps; on
Earth (HydroRIVERS) area-chosen rivers are as dense in every climate and three quarters dry in
deserts, discharge-chosen ones grow denser as runoff^0.58; overlapping maps agree better and
levels nest more closely; the atlas hides streams under perennial snow
([ADR-0134](../adr/0134-maps-draw-rivers-by-the-water-they-gather.md), [rivers by
runoff](2026-11-11-rivers-by-runoff.md)).

**2026-11-12:** rivers that run dry part of the year are drawn dashed once they drain a level's
threshold area, where their basin runs off less than the runoff at which half of Earth's rivers
of their size run dry for a month a year (GIRES; 249 mm at 18 km² to 8.5 mm at 560,000 km²);
display valleys stay carved by drainage area, as at a given erosion rate relief about a mesh
does not follow aridity (2,215 dated basins, CHELSA)
([ADR-0135](../adr/0135-intermittent-rivers-are-drawn-dashed.md), [intermittent
rivers](2026-11-12-intermittent-rivers-and-valleys-by-climate.md)).

**2026-11-12:** the world maps draw rivers that run dry part of the year dashed once they drain
`river_km2`, as regional maps do: arid land had shown under half its rivers of that size, and by
basin runoff the world map now dashes 0.77 of the length under 30 mm a year (Earth 0.64–0.94)
and 0.40 at 30–50 mm (0.46), though none at 50–300 mm, where a share of Earth's runs dry by
chance; each reach is drawn as the node it flows out of runs, and regional maps count water by
the planet's land mean runoff instead of a fixed 300 mm
([ADR-0136](../adr/0136-world-maps-draw-intermittent-rivers.md), [world
maps](2026-11-12-intermittent-rivers-on-the-world-maps.md)).

**2026-11-12:** regional maps choose, size and call rivers dry by the present climate's runoff,
which the maps colour, while tiles keep eroding by the runoff weights: climate passes do not
converge (each moves the relief about 500 m rms and a fifth of the land's runoff over twofold),
and over 300 km cells river density then ranks with the shown runoff at 0.83 against 0.71 by the
weights (Earth 0.86, HydroRIVERS); world and regional maps call the same rivers dry over 0.997
of the world map's river length
([ADR-0137](../adr/0137-maps-draw-rivers-by-the-present-climate.md), [rivers and the climate the
maps show](2026-11-12-rivers-and-the-climate-the-maps-show.md)).

**Evidence / reason to revisit**

[Colour ramp](2026-09-03-elevation-colour-ramp.md), [straight display
lines](2026-10-12-straight-display-lines.md), [relief
research](2026-09-03-cartographic-relief-style.md), [water
display](2026-09-17-water-display-scale.md), [first map
speed](2026-10-15-first-map-and-wonder-pass-speed.md), [nested
levels](2026-10-19-nested-regional-levels.md), [oxbow
lakes](2026-11-10-oxbow-lakes-beside-meandering-rivers.md), [meanders that
agree](2026-11-10-meanders-that-agree-between-overlapping-windows.md), [inherited
rivers](2026-11-11-inherited-rivers-that-drained-back-out.md), [runoff-weighted
drainage](2026-11-11-runoff-weighted-inherited-drainage.md), [meander
sinuosity](2026-11-11-meander-sinuosity.md), [lattice
blocks](2026-11-11-lattice-blocks-in-display-detail.md), [Earth's slopes and
rock](2026-11-11-earth-slopes-and-rock-at-every-level.md), [rivers by
runoff](2026-11-11-rivers-by-runoff.md), [intermittent
rivers](2026-11-12-intermittent-rivers-and-valleys-by-climate.md), [intermittent rivers on the
world maps](2026-11-12-intermittent-rivers-on-the-world-maps.md), [rivers and the climate the
maps show](2026-11-12-rivers-and-the-climate-the-maps-show.md). Fine river visibility only after
**M6** hydrology is resolved; political and civilization views need overlays above a theme
(D35).

### D29 — regional coast detail: domain-warped drawn coast; terrain-coupled or vector-subdivided coasts

**Disposition and conclusion**

**Used (experimental):** regional levels smooth the drawn coast at 0.3 drawing units and add
nested, rotated noise octaves as a domain warp before the inside test; the planet keeps the
exact coast ([ADR-0090](../adr/0090-regional-coast-detail-below-drawing-precision.md)); a world
that states the coast detail it already carries is not smoothed and gets only finer octaves;
`world refine-coast` exports that coast as an importable source map
([ADR-0095](../adr/0095-export-the-refined-coast-as-a-source-map.md)). Midpoint subdivision of
the vector was not chosen: it needs per-segment seeds, can self-intersect and does not nest
across windows. Coast roughness that follows coast type (rocky uplifted against sedimentary) and
bays placed at drowned valleys are **deferred**.

**2027-01-01, the inlets' rivers are held in the next build as drawn rivers:** 81 % of inlets then
keep a river of half the size on Earth's coast, 73 % without, and 82 % on Aethelara's; holding only the 128 largest
gives 75 % ([report](2027-01-01-rivers-held-in-inlets.md)).

**2026-12-31, headlands and coves adopted as `inlets-headlands-coves-and-islands-v3`; deltas
rejected at this scale:** against its 25 km line Earth's shore stands out and falls back alike
(2.42 and 2.43 km² per km), so one maker does both. River mouths have less land outside
the line than other shores, at every size of river
([report](2026-12-31-headlands-and-deltas.md)).

**2026-12-31, islands adopted as `river-inlets-and-chained-islands-v2`; the rest of its second
version designed, not tried:** islands made one by one from Earth's statistics instead of
noise, two in five in chains, because Earth's are long, parallel and in line. Candidates:
existing detail measured by region, strength by continent. A rule of drowned valleys filled by
sediment was rejected on paper: it gave eight of ten deltas none. Copying
Earth's islands as outlines was rejected by the owner, because they could be recognised
([design](2026-12-31-coast-step-second-version.md)).

**2026-12-14.** [ADR-0192](../adr/0192-an-optional-coast-step-adds-inlets-and-islands-by-a-strength.md) is adopted as
`river-inlets-and-islands-v1`. Explicit export and reimport keep the decision with
the author. The [paired Earth check](2026-12-14-coast-adoption.md) found no lost
required gate. The desktop preview and CLI measure the imported coast on the original mesh.

**2026-12-11, a coast step at planet scale (initial trial):** against its own
coast smoothed over 25 km, Earth's coast on the 12 km mesh is 1.64 times longer, with more
land outside the line than bays inside it, and the detail sits in a few districts. A scout
build gives the full build's coastal fields but no shapes; flooding the full build's relief
only drowns; noise shapes are blobs; coast type explains 8 % of where. The sea let in along
the full build's rivers plus islands as a population of their own, both by district, reach
Earth's length (1.69), island count (668 against 620) and thin inlets
([report](2026-12-11-coast-step-on-earth.md)). Open: the values, large islands, the second
build's rivers, and the coast below 12 km. Proposed as an optional step with one strength,
written as a new source map; its gates on Earth's land are met on three seeds ([ADR-0192](../adr/0192-an-optional-coast-step-adds-inlets-and-islands-by-a-strength.md)); the decision followed on 14 December.

**Evidence / reason to revisit**

[Coast detail report](2026-10-11-regional-coast-detail.md). Revisit when coast type or sea-level
history is modelled, or when authored coastal places must stay on the shore.

### D30 — regional lake shores: relief flood with refined outlines; cover gate, smooth or distance cover

**Disposition and conclusion**

**2026-12-03:** within a parent lake's outline (cover above 0) the parent's level holds the
water: ground at or below it, connected to the lake's core, is lake without the window's spill
test, which stays beyond the outline. A window whose routing rim crossed a lake's bed below its
level had drained the lake through the rim, so on a 3.2M-node planet of v56 one province window
dropped 76 km² that its neighbours drew. Lake drawn in one window only on shared ground fell from
2.51 % to 0.84 % of the lake area; a lake that three nearby windows had cut alike grows by
204–491 km² in each. Water confined to the outline everywhere, a rim walled at the level inside
the outline and every rim cell walled at the nearest lake's level were rejected
([T37](terrain-method-decisions.md#t37---decide-a-parent-lake-in-a-window-by-the-cover-or-by-a-walled-rim);
`planet-blended-tiles-v44`, [ADR-0092
revision](../adr/0092-regional-lakes-fill-the-regional-relief.md#revision-2026-12-03-within-the-parents-outline-the-level-holds-the-water),
[report](2026-12-03-regional-agreement-on-steep-ground.md#4-what-depends-on-the-window)). River
heads and the pond test still follow a window's routing reach (accepted for now).

**2026-12-30:** a lake spreads at its own level only, and its basin fills to that level. Taking the
nearest lake's level had let a great river run over a divide into a salt lake
(`planet-blended-tiles-v47`, [ADR-0092
revision](../adr/0092-regional-lakes-fill-the-regional-relief.md#revision-2026-12-30-a-lake-spreads-at-its-own-level-only)).

**2026-11-15:** closed lakes are saline water at the area their balance gives them on every map,
never dry salt pans; only dry closed hollows are playas, drawn as mottled crust, clay and damp
mud ([report](2026-11-15-benches-shields-and-closed-lakes.md)).

**2026-11-10:** lakes below the planet mesh: a density fitted to Earth's (HydroLAKES, WorldClim)
at world-fixed sites, dug as basins on top of the tiles and carved to their footprint's lowest
ground; such hollows fill to within 0.5 m of their spill and sediment never fills them, and
every hollow gathers its catchment's Budyko runoff instead of 0.3 m a year. Basins of fixed
depth filled 15 % of their area at the region level
([evidence](2026-11-10-lakes-below-the-planet-mesh.md), ADR-0126). **Used (experimental):**
windows fill each lake on the window relief from its core, up to its level and within basins
that spill no lower; closed lakes are routing sinks; ponds are measured with every lake as a
sink, and rivers route through open lakes over an outflow lowered to the lake's level up the
basin floor; tiles hold lakes without young relief; lake outlines take the nested warp of D29
([ADR-0092](../adr/0092-regional-lakes-fill-the-regional-relief.md)). Gating by the
triangle-linear parent cover was **replaced**: its contours are straight inside parent
triangles. A smooth or distance-based cover alone was not chosen: it rounds shores but ignores
the relief. Lowering an open lake's routed path across its basin was not chosen: the valley
floor beside it drained back to the lake as a parallel river.

**2026-10-18:** world maps and `lakes.geojson` draw lakes with the same refined outline, down to
two pixels, instead of the straight contours of the triangle-linear cover; regional levels add
only finer octaves.

**2026-10-19:** a window hollow overflows when its catchment's runoff (0.3 m a year) exceeds
what its area at the spill level evaporates (PET less precipitation), and an overflowing hollow
that its catchment's sediment fills within 10 kyr (0.1 mm a year, about the global mean yield of
170 t/km2) is a plain its river crosses. Craters, calderas and chasm floors, deep for their
catchments, keep their lakes and playas. Every hollow had ended rivers, so a 160,000 km2 river
ended in a 30 m blend hollow. Windows also let no water out within one parent spacing of where a
river of drawn size crosses in, so a hollow the river enters fills and spills onward; a province
window had sent that river straight back out past a 4 m sill. A pond-spill rule alone was not
enough, because the local window's river left before reaching any hollow.

**2026-10-19:** hollows of the tiles' blend are plains, not ponds. Tiles drain fully, but
overlapping tiles drain a plain through valleys that lie apart, and their weighted mean half
fills each valley with the other tile's flank: on Aethelara two region tiles drained a basin
plain through gorges 3-5 km apart, and their blend's sill closed a 28 m hollow under a 1,470 km²
lake; two others closed a 2,240 km² lake behind coastal channels 13 km apart. Windows now
measure ponds on the blend with its hollows filled plus the relief they draw on top (volcanoes,
craters, wonders), so only crater troughs, chasm floors, calderas and volcanic dams hold ponds;
planet lakes are unchanged. A blend that follows the lower tile (weighted soft-min) was not
chosen: it still left 490-1,370 km² of such hollows and lowered land 8-24 m (its top tenth 34-79
m) against the calibration ([ADR-0086](../adr/0086-regional-planet-detail-from-blended-tiles.md)
revision).

**Evidence / reason to revisit**

[Lake shores report](2026-10-12-regional-lake-shores.md), [nested
levels](2026-10-19-nested-regional-levels.md). Revisit when tiles regenerate lakes (lake beds,
storage) or when shores should follow sub-tile display relief.

### D31 — ice sheets: mass balance with shallow-ice flow; temperature class, balance-flux fixed point

**Disposition and conclusion**

**2026-12-13:** the half-weight albedo smoother takes most of the time in
two 3.2M replays. A Chebyshev polynomial roughly halves total ice time.
Verify both exported fields and downstream effects before adoption
([ice replays](2026-12-13-flood-ice-and-moisture.md#ice-albedo)).

**2026-11-18:** the same rules with summers 10 °C colder, grown on the climate's 200,000-node
mesh, give the ice of a colder age, and only lowlands it covered are scoured into lake basins.
Earth's land under ice 21,000 years ago holds 16 lakes of at least 283 km² per million km² on
3.8 % of it; cool land ice never covered holds 2–5 on 0.2–0.5 % (HydroLAKES, ICE-6G_C). Scouring
by cool summers was **replaced**: it put a fifth of seed 1337's land at 60–80°S under lakes.
Interior sags now fade in wet climates, where Earth's never-glaciated land holds few large lakes
outside rifts ([ADR-0152](../adr/0152-ice-of-a-colder-age-scours-the-lake-basins.md),
[report](2026-11-18-lakes-where-ice-stood.md)).

**2026-11-13:** below the equilibrium line the deficit is three times the Ohmura curve's, as
Earth's glaciers lose 7.2 mm w.e. per metre of descent there (WGMS), so mountain ice no longer
spreads far below the snowline
([ADR-0142](../adr/0142-ice-melts-below-its-snowline-as-fast-as-earths-glaciers.md)). **Used
(experimental):** ice grows where snowfall outweighs Ohmura-curve melt at the ice surface, with
lapse, drying and albedo feedbacks and a regional summer wander, and flows by the shallow-ice
approximation for 100 kyr; large sheets that bury their bed are drawn with their own surface
inside a warped margin
([ADR-0093](../adr/0093-ice-sheets-from-mass-balance-and-shallow-ice-flow.md)). The
warmest-month ice class was **replaced**: it ignored snowfall, flow and height. A fixed point of
routed balance flux and Nye's profile was a **rejected trial**
([T19](terrain-method-decisions.md#t19---find-ice-extent-as-a-fixed-point-of-balance-flux-and-a-plastic-profile)):
it never settled. Spatially varying flow did not move margins. Drawing every ice body as a sheet
was rejected: mountain icefields became flat blobs.

**Evidence / reason to revisit**

[Ice report](2026-10-13-ice-sheets.md), [mountain ice](2026-11-13-mountain-ice.md). Revisit for
ice shelves and sea ice, or when an energy-balance climate replaces the equilibrium-line fit.

### D32 — polar land: true-distance opening/closing and pole covering; Gaussian ring smoothing, radial cap outlines, pulling land back from the pole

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

[Polar land report](2026-10-13-polar-land.md). Revisit if worlds are drawn on a polar or
equal-area frame, or if sea ice is modelled.

### D33 — planet relief between nodes: triangle-linear; Clough-Tocher cubics, a planar twist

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

[Curved interpolation report](2026-10-19-curved-interpolation.md),
[T22](terrain-method-decisions.md#t22---draw-planet-relief-between-nodes-with-cubics-or-along-a-twist).
Revisit when nodes carry slopes or receivers for a Hermite surface, or to compare a smoother
look for Standard builds against display detail.

### D34 — land cover as continuous fields with classes on top; tree instances on nested world-fixed cells; recursive Wang tiles, plant-competition simulation

**Disposition and conclusion**

**Adopted for implementation 2026-11-18 (ADR-0168, ADR-0169); not implemented. Prototyped
2026-11-10.** Cover fields are functions of world position; classes are thresholds over them and
wetlands an overlay. Forest borders hold across pixel sizes at one level (overlap 0.997) and are
redrawn within about a mesh spacing between levels (median shift 0.14 and 0.28 of the parent
spacing). Each cell of a nested cubed-sphere grid owns the point of one hashed child, so coarser
levels hold exact subsets; overlapping windows gave identical trees, and density is within 2 %
once thinning and crowding use separate hashes and the kept share follows gap² over cell area.
Recursive Wang tiles were not tried: they tile a plane, not the sphere. Simulation is deferred:
on a map it mostly buys clumping.

**Regional, 2026-11-10:** drawn rivers repeat across pixel sizes and windows at the province
level (97-100 % of ink within 1.5 pixels) but not below it: a local window 4 km away drew twice
the ink from 200 km² catchments, and the local map meanders off the province's line.

**Edges between levels, 2026-11-10:** single trees are only drawn at the local level; of the
forest symbols on a coarser map 12-21 % differ on the next finer one, all at margins. Using the
local level everywhere needs 613 local tiles under a 300 km window, and anchoring the finer
field over 500 m halves the differences but moves a tenth of the local forest off its own
relief, so each level keeps its own cover. Riverside trees in dry country differ by nine tenths
because the levels draw different rivers.

**2026-11-19:** land cover and instances are pipeline stages (`planet_cover`,
`planet_instances`, ADR-0168, ADR-0169): parchment symbols and the single trees of local maps
stand on points carried down nested cells; overlapping windows give identical points, a coarser
budget an exact part of a finer one, density 0.98 to 1.01 of what is asked.

**Evidence / reason to revisit**

[Survey](2026-11-10-vegetation-and-civilization-survey.md),
[measurements](2026-11-10-land-cover-and-tree-instances.md). [Open
decisions](2026-11-10-living-world-open-decisions.md). [Regional
measurements](2026-11-10-regional-units-and-local-detail.md),
[synthesis](2026-11-10-vegetation-and-civilization-synthesis.md). Revisit when regional relief
gives wetlands and river forest, when terrain position no longer depends on the window, and when
rivers keep one line and identity through levels.

### D35 — generated civilization: staged growth on the planet mesh from authored peoples and pins; regional units with world-fixed identity; static one-pass placement, narrated history simulation

**Disposition and conclusion**

**Adopted for implementation 2026-11-18 (ADR-0157 to ADR-0167, ADR-0170, ADR-0171;
[plan](../strategy/living-world/README.md)); in progress, with the game master's tools accepted
on 2026-11-21 (ADR-0172 to ADR-0175). Research, 2026-11-10 to 2026-11-18.** Owner decisions:
growth over a few coarse epochs; pins for capitals, homelands, borders and roads; one
medieval-fantasy technology level; footprints with landmarks at the closest zoom. A scenario is
a separate derived build marked as a hypothesis, never part of the planet build. The planet
carries density, towns, trunk roads and states; villages, minor roads, bridges, parcels and
footprints are regional. One-pass placement was not chosen because it looks regular and has no
old cores; narrated history because it is sensitive to its seed and hard to steer.

**Prototyped on the mesh, 2026-11-10:** eight epochs with towns and roads take under ten seconds
and repeat exactly. Population density follows the world on an 800k and a 3.2M mesh (people
within 4 %), but towns counted in mesh rings do not, and which town leads is fragile (26 of the
top 100 shared between one and eight epochs), so rank is a suggestion and pins are the levers.
Epochs give towns an age and states old cores; nine tenths of town sites are the same in one
pass. Borders by travel time lie on divides less often than chance; no river cost changes that,
since capitals stand on rivers and states grow along both banks; a cost on divides does. Travel
pace and costs, climate comfort and ways of living move people; steep-ground tolerance, fishing,
irrigation and river cost do not.

**Regional units, 2026-11-10:** villages as leaves of a density-adaptive quadtree of world-fixed
cells, with a Gabriel road graph, are identical in overlapping and nested windows (0 of 238, 37
and 43 villages and of 462, 41 and 56 links differ) and hold 94-97 % of the planet's people.
Moving villages by a window's relief was rejected: a quarter land elsewhere in an overlapping
window, three quarters at another level. Bridges need rivers with an identity.

**Open decisions tested, 2026-11-10:** years of settlement move a frontier while settled land is
always full; a scale on capacity thins the world evenly but leaves no towns below a fixed
hinterland; fast spread with slow growth grades density from cores to margins. Seafaring as
sailable water within half a crossing range costs seconds, fills islands, draws lanes and ports
and raises the population by 20-38 %, mostly by coasting; ports stay small and states by sea
break into pieces. Provinces, kingdoms and empires nest only bottom-up or top-down, and
bottom-up keeps provinces as market areas. Seats picked in kilometres hold under a 3 % change
(98-100 %) where mesh rings lose a tenth, but no rule matches seats between an 800k and a 3.2M
mesh (16-39 %), so a scenario stays keyed on one planet build and accepted seats become pins.

**Town information, 2026-11-10:** time in closed form (an arrival year and a growth curve) gives
any year from one flood. Towns placed best site first, each needing 5,000 people within 10
hours, exist in thin worlds, space themselves by density and match England's count around 1300.
Towns competing for trade over a freight network with roadsteads (Harris-Wilson) grade into
cities, great cities and metropolises, with ports and river towns at the top; a separate
competition for rule gives royal and imperial seats whose flooded realms are compact. History in
steps with memory and lagged sizes gives founding years, ranks held and former seats; function,
setting and marks follow from the routes. A 3 % richer harvest keeps 98 % of towns in one pass
but a quarter of cities through a history, while a pin changes only its surroundings, so the
gazetteer is a stored build edited with pins.

**Realms first, 2026-11-10:** an audit found the towns sound for the land (94 of the 100 largest
on a navigable river) but blind to realms: 45 % of people traded with a great city in another
kingdom and borders ran through dense land a third more often than chance. Natural regions of
the population landscape alone give ten realms with most of the world, since a plain has no
valley of people. Kingdoms with seats a reach apart on the best sites, ranked by the people
within reach and the site's worth, and territory by whose rule arrives first, follow drainage
divides for 53 % of their border length (34 % before). Settled from each year's people alone
they hold through the history under a 3 % richer harvest (97 % of people in the same kingdom, 76
% before); with elder seats given first claim they do not (77 %). Relations follow from open
border and unequal weight: clients and overlords, empires, rivals and allies, all open to pins.
Trade discounted across borders, the capital as the largest town well inside, and fortress towns
on the roads between rival seats make towns answer to them. Town sites do not move, and cities
and capitals still re-roll.

**Sites for defence, 2026-11-11:** of 378 defensive castles in three hilly regions of Europe
(OpenStreetMap on Copernicus GLO-90), half stand within 370 m of a stream and 40 m above it, 30
% on a spur above a stream and 18 % on a high point; towns are as near the stream and 13 m above
it. On the planet a kingdom's enemies reach its heart on about five ways carrying 91 % of them;
a stronghold on each, at the bloc's edge or behind the first pass or landing, gives 569
strongholds where the earlier fortress towns covered ways with 45 % of the enemy. Ways aimed at
the heart keep 71 % of strongholds under a 3 % richer harvest, at the capital 51 %. Inside the
12 km cell the town stands where the way crosses a stream and the stronghold on the highest
ground within 1.5 km; generated towns match Earth's, strongholds gain 8 m of height where
Earth's upper quarter gain 26 m, on ground that offers 12 m against 62 m. Placed beside a road
routed in the window, half the sites moved when the window shifted; placed against the straight
way, one in ten. A site is therefore worked out once per cell and stored, at two minutes a cell.

**Wars and unions, 2026-11-11:** kingdoms settled every century and followed by their land, not
their seat, give a chronicle read off successive maps: of 941 kingdoms in 3,000 years 562 end,
43 % taken whole by one stronger kingdom (its overlord, a neighbour, seldom a rival), 31 %
partitioned and 25 % merged into a new kingdom. A tenth of kingdoms end per century and empires
that end have lived 200 years at the median, near the figures for Earth (Fazal; Arbesman). Under
a 3 % richer harvest 97 % of people are in the same kingdom in every century and 87 % of the
ends recur in the same century. A standing seat counted 1.25 or 2 times cuts the ends to 7 % and
4 % per century and the people in the same kingdom across the two worlds to 91 % and 81 %;
standing overlords gain as little; a rival's pressure on an open border is undone when the
rivalry ends. The reasons the chronicle shows are weights (the taker has more people 97 % of the
time, large kingdoms shed parts, land goes to the faster-growing); between rival blocs the
heavier side gains in under half the decided cases, so rivalry names an event without causing
it, and a lasting conquest needs memory or a pin.

**Troubles and falls, 2026-11-11:** Europe's towns of 5,000 and more shrank in 32 % of
town-centuries, by a fifth in 23 % and by half in 7.5 % (Buringh, 700 to 1800); under the
earlier rules generated towns lost a fifth in 2 % and never half. People are stepped by decades
under a seeded schedule of pestilences, droughts and cold spells that depends on the world alone
(lean spells lower the capacity through the habitat rule): a place ends a century a tenth lower
11 % of the time and the world ends 11 % below the untroubled one. A kingdom that ends while its
land loses 15 % of its people leaves the land beyond one reach of a standing seat to nobody for
that century: 45 kingdoms fall into chaos in 3,000 years, a seventh of kingdoms end per century
instead of a tenth, and the land is ruled again a century later (a slower return leaves 3 % of
people under nobody and is not recommended). Towns lose what their market lost, a sacked capital
loses 45 % in the century, one that loses its court 32 %, a town in lawless land 67 %, a town
that wins a court grows 2.8 times, and 47,000 market towns are abandoned; a tenth of towns then
lose a third in a century, as in Europe. Under a 3 % richer harvest kingdoms repeat as before
(97 % of people, 88 % of ends) but capitals move, so only three in ten sacks strike the same
town and the town list stays a stored build. Open: towns that fall do not come back (3 % within
a century against 34 %), none boom, and no kingdom falls from within. Every result was drawn as
its own layer with a switch and a century slider; politics is stored as the kingdom of every
place and drawn as fill, borders, empires, relations and lawless land.

**Towns that recover, 2026-11-11:** against the growth of the time only 8 % of Europe's towns
that fell by a third regained their place within a century and 82 % never did by 1800 (34 % and
39 % in plain numbers, because the median town grew 18 to 36 % a century), so the earlier gap
was mostly Europe's growth. People below the most their land has held regrow at 2 % a year
(Europe 1400 to 1500) and the fewest people of each century are kept; a fall is judged at that
worst moment and only when the land ends the century lower (59 kingdoms fall into chaos). Each
town has a fortune drawn from its place and the century, of which 0.6 lasts a century and a
usual turn is × 1.39 or × 0.72; as pull in the competition between towns it reshuffled the whole
order, so it multiplies the town's own size. Town changes then spread as Europe's (against the
century's median × 0.59 and × 1.57 at the tenths, Europe × 0.54 and × 1.67), the 100 largest
turn over almost as fast, and 7 % of fallen towns regain their place within a century. A
deserted site keeps its record and is resettled first (92 %, after one century at the median).
Under a 3 % richer harvest 85 % of towns change in the same direction (76 % before); capitals
still move. Open: 35 % of towns end under half their best (Europe 22 %), a former capital keeps
too little, fortune has no cause, and no kingdom falls from within. The owner asked that events,
kingdoms, wars and wonders carry detailed settings that are generated by default and can be
edited; that design is not done.

**Former capitals, 2026-11-11:** in the city table of Bosker, Buringh and van Zanden (793
cities, 800 to 1800) 43 capitals that lost their court kept 78 %, 62 % and 53 % of their people
over three centuries against the growth of the time, a city that won a court grew 21 % in the
century and 45 % by the next, and in 1800 former capitals held a third of their best as a
capital, 83 % of them still 5,000 or more. The generated court was too strong and too quick (58
%, 44 %, 37 %; a new court added 131 %). Fitted: a court half the size that comes over 300 years
and leaves over 150, a pull in trade of 1.2 of which 0.4 lasts each century after the court
leaves while the town gives up 0.3 of its place among towns, a capital that moves only for a
town three times its size, and a new kingdom that takes over the capital of its land. Former
capitals then keep 75 %, 61 % and 57 %, 63 % end under half their best (Earth 60 %) and the
median has 0.29 of a capital's people (Earth 0.29). Open: a court stays one century at the
median against two, because 38 % of kingdoms are seen in one century only and lasting kingdoms
move their capital in 11 % of centuries; a new court still adds 39 % at once; and the share of
towns that end under half their best (35 %, Europe 22 %) did not change, so its cause is the
town's fortune.

**Steadier courts, 2026-11-11:** the one-century stay was a fault of the measure: the Earth
table holds only cities that reached 10,000, and among generated towns chosen alike a court
stayed two centuries at the median (mean 3.1, Earth 2.9) and 10 % of capitals of 5,000 and more
lost the court in a century (Earth 17 %). In the Seshat databank a state with a capital lasts
145 years at the median (151 states) and a successor sits in a capital of the state before in 36
% of 174 successions; 54 % of generated kingdoms are seen in one century only (real states
looked at once a century: 47 %), but a kingdom of 2 to 10 million lasts six centuries. Of 372
capital moves inside a lasting kingdom 323 followed a border that had come near. Tested: a
capital that sits stays while it lies in its kingdom unless a town well inside is three times
its size, a kingdom without a capital in its land sits in the greatest old seat of that land,
and the court is 0.4 of its old size and leaves over 300 years. Moves inside a kingdom fall to
225 and a new holder of one of the 100 largest towns sits in the old capital in 22 % (15 %); the
city-table measures stay within the difference between two worlds; 7 % of capitals then lose the
court in a century and 44 % of capitals lie within 30 km of the other world's (47 %). Open: no
ruling house changes inside a kingdom that goes on, which is why large kingdoms last too long
and courts in large towns are too steady; 12 to 15 % of capitals are a capital more than once
(Earth 2 %).

**Ruling houses, 2026-11-11:** in Seshat a state lasts 145 years at the median whatever its size
(29 % end in the first century, two in three in each century after), and where a region passes
to another state the successor is about as large in 45 %, smaller in 22 % and larger in 32 % of
99 successions, keeping the capital in 53 %, 36 % and 44 %. Counted by the sovereign over a
place (the head of the bloc), the generated history changed 0.32 times a century at its 100
largest towns (Earth 0.62) with Earth's share of smaller and larger successors already, and
lacked only the change that leaves the realm whole (0.06 a century against 0.28); a kingdom
followed by its land is not to be compared with a state. Tested: every kingdom has a ruling
house that rules 170 years at the median (lognormal, spread 0.65, drawn from the kingdom's heart
and the year it began) and ends of itself or with its kingdom; the next house takes the throne
that year and chooses its seat by size among the towns the court could hold, the sitting capital
at half its size, never a town that held a court within five centuries, by a draw that belongs
to the town and the century; the court is again half its old size and leaves over 150 years. In
two worlds the sovereign then changes 0.62 and 0.64 times a century, the successor is about as
large in 51 and 57 %, houses rule 108, 154 and 222 years at the quartiles (Earth 96, 145, 212),
15 and 16 % of capitals of 5,000 and more lose the court in a century (Earth 17 %; before 7 %),
18 and 19 % of lost courts come with a sack (Earth 16 %; before 38 and 40 %), and 73 % of new
houses come in the same century under a 3 % richer harvest. Open: 15 % of capitals are a capital
more than once (Earth 2 %); 20 % of houses end in their first century (Earth 29 %); the fall of
a house does nothing but move the court; 41 % of capitals lie within 30 km of the other world's
(44 % before).

**House falls, 2026-11-11:** in the city table a capital that kept its court through a century
was plundered as often as any other city (4.3 % of 210 against 4.6 %), while a court that left
or arrived went with a plunder in 16 and 17 %; so the fall of a house brings no sack. Generated
empires broke up as often as real ones but not with their house: 60 and 63 % of changes to a
smaller sovereign came in a century when the old sovereign's house fell or its kingdom ended,
about half of which is chance. Tested: an overlord keeps a client he had while his own house
stands (down to 0.6 of what makes an overlord, until another presses 1.5 times harder), and a
kingdom that counts for a share of its people in the century its house fell. The loyal overlord
alone moves 74 and 72 % of break-ups to the fall of the house and keeps the fit (0.58 and 0.63
changes of sovereign a century, the new one in the old capital in 37 and 39 %, empires that
ended lived 200 years at the median), with 85 % of people in the same empire under a 3 % richer
harvest against 89 %. Weakness alone ties take-overs to the house only by churn (at half
strength an overlord is kept a century on in 53 % against 74 % and the old capital in 14 %);
with loyalty and 0.85 it ties 76 and 81 % of break-ups but repeats in 81 %. Open: take-overs are
not tied to the house; a war costs the towns it crosses nothing.

**Costly wars, 2026-11-11:** in the city table 4.8 % of cities of 5,000 and more were plundered
in a century, 2.4 % of those under 10,000 and 12.6 % of those of 50,000 and more; a plundered
city was plundered again the next century in 19.6 % against 4.1 % for others, hardly more often
near another plundered city than by chance (26 % against 21 % within 150 km), and stood at 0.79,
0.64 and 0.56 of its place in the century and the two after (unplundered 0.97, 0.92, 0.87).
Generated towns other than fallen capitals were never plundered (0.7 % in all). Marches from the
taker's capital to the loser's after a conquest, a partition or land taken by force plunder only
1 to 2 % of towns and in clumps. Tested and fitted: such marches, and raids between kingdoms of
rival blocs with a chance of 0.24 for a town of 20,000 at their border falling off over 85 hours
of rule; the chance grows with the town's people to the power 0.75, a sitting capital has 0.3 of
it, a part belongs to the town alone in every century (lognormal, spread 1.2), and a plundered
town loses 10 to 42 % of the trade its place calls for, half in that century and the rest in
those after. Two worlds then give 5.1 and 5.7 % plundered, 2.5 to 9.7 % and 2.7 to 11.2 % by
size, 15 and 17 % plundered again (others 5 %), 0.75, 0.61, 0.55 and 0.79, 0.67, 0.58 after a
plunder, and 71 % of plundered towns plundered in the other world in the same century. Open: a
raid has no route and no stronghold in its way; the towns in an army's way have no cause in the
ground; a city that wins a court is plundered in 2 and 5 % (Earth 17 %); 9 and 7 % of plundered
towns fall under 5,000 (Earth 21 %).

**Raids and strongholds, 2026-11-11:** at equal size 5.3 % of real cities on a Roman road or a
caravan way were plundered in a century against 3.4 % off them; cities on a river less (4.0 %
against 6.3 %); the most rugged and the highest thirds more than the flattest and lowest (5.7
and 6.1 % against 3.9 %); the table has no figure for fortresses. Tested: a kingdom raids each
neighbour of a rival bloc along the cheapest way between towns from its capital to the
neighbour's; the first town of the neighbour on that way, the towns fortified before and the
capital are strongholds; a stronghold holds with the chance 0.5 and a capital with 0.9 (one draw
for the town and the century), ending the raid, or falls and is plundered; a raid that gets
through takes one prize, the richest town it can reach within 60 hours of the way behind the
border. The chance near a hostile border and the per-town exposure of the last entry are
dropped. Two worlds give 3.9 and 3.8 % of towns plundered (Earth 4.8 %), 1.3 to 8.5 % and 1.5 to
9.0 % by size, 11 % plundered again against 4 % of others, 13 and 12 % with another plundered
town within 150 km against 9 % by chance, 0.74, 0.63, 0.52 and 0.78, 0.65, 0.60 after a plunder,
and 4.9 % on the greatest roads against 3.6 % off them. Against a twin with no strongholds but
capitals, strongholds turn back 59 % of raids (22 %), cut the plunder of towns of 5,000 and more
from 5.4 to 3.9 %, and are themselves plundered in 14.5 % of centuries against 3.7 % for other
towns. A raid that may plunder every town it reaches plunders in clumps (37 to 47 % near another
against 18 to 22 % by chance). Open: 42 % of plundered towns are plundered in the other world in
the same century (71 % before); a stronghold is a town on a way, not a site on the ground; only
neighbours of rival blocs raid each other.

**Sited strongholds, 2026-11-12:** no new Earth figure; measured inside the generated world. A
raid takes the cheapest way of march over the land from the raider's capital to its neighbour's.
The kingdom stands behind the strongest barrier that way crosses within 30 hours' march of its
border if it adds 5 hours or more (the barriers of sites for defence: a river, a divide, a
landing), else in its first town on the way; a town within 15 km is the stronghold's town.
Strongholds stand behind a divide in 38 %, at a landing in 26 %, in an open border town in 36 %
and behind a river in 0.3 %; 86 % have a town. Sited afresh against rivals only, 28 % stood
within 15 km of one a century before (town strongholds 33 %), because rivals and their ways
change; fortifying the way from every neighbour outside the bloc gives 48 %, and keeping a
stronghold until no way has passed it for three centuries 54 % (59 % behind a divide, 67 % at a
landing, 39 % in an open town), two centuries at a place at the median. Under a 3 % richer
harvest 45 % have a stronghold within 30 km in the other world (town strongholds 36 %). With
hold chances of 0.6 behind a barrier, 0.4 in an open town and 0.9 at a capital, raids by rivals
every century and by other neighbours with the chance 0.3, one prize a raid and a capital worth
a twentieth of a town of its size, two worlds give 4.2 and 4.3 % of towns plundered (Earth 4.8
%), 1.8 to 9.6 % and 2.3 to 10.1 % by size (Earth 2.4 to 12.6 %), 11 and 14 % plundered again
against 4 %, and 0.79, 0.67, 0.55 after a plunder; against a twin without strongholds they turn
back 48 % of raids and cut plunder from 7.3 to 4.2 %. Open: a capital that keeps its court is
raided in 7 and 8 % of centuries (Earth 4.3 %); the place is not taken down to local ground; a
stronghold without a town has nothing in it.

**Strongholds on local ground, 2026-11-12:** no new Earth data; the 378 castles of sites for
defence sorted by the relief within 1 km. Under 50 m of relief a real castle stands 0.4 m below
the ground around it at the median, 37 % lie within 500 m of a stream and 31 % stand by the
water; over 200 m of relief 56 % stand on a spur and 70 % within 500 m of a stream; a castle
takes 2 % of the best height within 5 km at the median. Of 47 strongholds of the year 3000 drawn
at random (18 behind a divide, 12 at a landing, 16 in an open border town, 1 behind a river;
local windows of 9 km at 90 m a pixel), 32 stand on ground with under 50 m of relief within 1 km
and 10 on 100 m or more. The rule of sites for defence (the highest ground within 1.5 km of the
way's crossing) over-climbs: 68 % gain 5 m or more where Earth's castles on like ground do in 19
%, and 55 % hold a high point (Earth 10 %). A place set against the raiders' way moves with the
way: the way turns by 19° between centuries and 21 % of places stay within 150 m (24 % under the
other world's way). Chosen rule, from the ground alone: the nearest stream or shore within 1 km
of the place (2 km where the relief within 1 km is 100 m or more); the highest buildable ground
within 300 m of it if 5 m or more above the water, else at the water; without water in reach the
highest ground within 300 m of the place if it gains 5 m, else the place. It gives 0.23, 0.28,
2.11 km to a stream (Earth on like ground 0.18, 0.69, 1.42), 6, 13, 35 m above it (2, 12, 33),
−0.1, +0.7, +2.5 m gained (−2.7, −0.3, +1.6), 19 % gaining 5 m or more (19 %), and spur, high
point, water, other in 13, 15, 26, 47 % (10, 10, 25, 55 %). It has no way in it, so the place is
one for every century and both worlds; worked out again in a window shifted 3 km it moves over
150 m in 2 of 13 cases and at half the pixel size in 5 of 13, so it is worked out once in a
window fixed to the place and kept, and a kept place reads the same on other maps (height gained
differs by 0.1 m at the median). Rugged cells offer as much height as Earth's (69 m against 66 m
within 5 km), so local ground is not too smooth. A stronghold at a landing stands a cell inland
(no sea within 9 km at 9 of 12). A cell takes about 100 s, 31 hours for the 1,155 strongholds of
the year 3000, so places are worked out when first needed. Open: 2 % of generated strongholds
stand 5 m or more below the ground around them (Earth 21 %); the rugged fit rests on ten sites;
the town stands at the very bank; the local road is not led past the stronghold.

**Strongholds at the shore, 2026-11-12:** OpenStreetMap castles and towns on Copernicus GLO-90
in five coastal boxes of Europe (Wales, Argyll, the Danish isles, Dalmatia, Brittany; 432
castles, 337 within 10 km of the sea). Of the castles of the coast 20 % stand within 250 m of
the sea and 34 % within 500 m (ground 5 and 11 %); per 1,000 km² of land there are 34.8 castles
in the first 250 m, 22.6 to 500 m and 6 to 8 from 500 m to 10 km, so only the shore draws them.
On shores of under 50 m of relief (40 castles) they stand 0.18 km from the sea, 9 m above it
(ground as near 3 m), at rank 0.57 among the land within 300 m, and 46 % have the sea on more
than half the ground within 1 km (shore ground 32 %, towns 4 %); 13 % lie within 1 km of a
stream's mouth (shore ground 7 %), towns 19 % (9 %). On the mesh the 1,332 landing strongholds
of the last 1,000 years stand 5.9, 7.2, 8.6 km from the shore and none within 2 km; in the year
3000 all 134 towns at landing strongholds are ports, of 26,000 people at the median. Before 24
sampled strongholds the local map's shore lies 1.0 to 17.0 km from the place (quartiles 4.9,
9.4, 11.6; mesh 5.9, 6.9, 7.5), three places lie in the sea locally and four places of sea are
land, so the shore is found on a province map of 25 km around the place. Chosen rules, from the
ground alone: the stronghold goes to the most seaward shore within 2 km of the shore nearest its
place and takes the highest buildable ground within 300 m if 5 m or more above the sea, else
stands at the water; the port goes to a stream's mouth within 3 km of the nearest shore, else
that shore. The stronghold then stands 0.09, 0.26, 0.29 km from the sea (Earth on like ground
0.09, 0.18, 0.28), 2, 6, 10 m above it (5, 9, 16), at rank 0.59 (0.57), with the sea on more
than half the ground within 1 km in 33 % (46 %); at the nearest shore none has. 16 of 24 ports
stand at a stream's mouth, twice the shore's share as for Earth's towns; the stronghold stands
1.2 km from its port at the median. On a window shifted 3 km the stronghold's place moves over
150 m in 1 of 6 cases and the port's in none. Open: why local maps and the mesh draw the shore
apart; a castle's pull to stream mouths; the port at the very waterline; strongholds behind a
divide not taken to the pass.

**The shore of local maps, 2026-11-12:** the cause is ADR-0090: the planet keeps the drawn coast
(its land is the drawing's at all 3.2 million places) and every regional level uses the drawing
smoothed and moved by a warp of nine waves. In this world a drawing unit is 13.1 km; the warp
moves a point of the coast by 3.6, 5.5, 7.7 km (quartiles), 9.9 km or more at one point in ten
and 19.8 km at most, and the three coarsest waves (105, 52, 26 km long; 7.9, 6.0, 4.5 km high)
do nearly all of it. The mesh's recorded distance to the coast is half a link beside the sea,
not the distance to the drawn coast (landing strongholds: 5.9, 7.1, 8.6 km on the mesh; 5.7,
8.7, 12.9 km to the drawn coast; 4.5, 9.3, 12.9 km on a local map). On a local map 15.6 % of the
places of land beside the sea are sea and 13.6 % of the places of sea beside land are land (0.63
and 0.57 % of the land; the same at region, province and local level; smoothing alone 1.4 %);
0.8 % of people live on such places; 930 towns have their place in the sea (916 ports, 12 % of
the ports; 14 others; 8 of 375 capitals; the largest of 310,000 people), and 33 % of ports lie
over 10 km from their local shore. Of 1,050 sea crossings of raiders' ways 3 close. Land the
warp adds stands 2, 7, 15 m above the sea where the drawing's own land as near the shore has 11,
20, 33 m. The product's coast test is the land of a local window at every pixel, and the nearest
shore by that test (32 bearings, 300 m steps) lies 0.2, 0.6, 0.8 km from the one found on a
province map (19 of 24 within 1 km), in 0.004 s a place. Recommended: the civilization reads
land and shore from the regional coast test, not from the mesh or a composed map; a town whose
place is sea locally stands on the nearest land; ADR-0090 can stay. Other warps, by the coastal
places that change between planet and local map: as it is 14.6 %, half the amplitude 7.5 %, from
one drawing unit down 5.2 %, smoothing alone 1.3 %; a planet given the two waves its mesh
resolves 7.5 %, with its own coast leaving the drawing at 12.7 %. Open: land the warp adds has
no place on the mesh (4,236 places' worth) and so no people.

**Strongholds below the pass, 2026-11-12:** on the mesh a divide is one link (99.8 % of 589;
10.1, 12.4, 15.0 km) whose ends drain to different river mouths; it costs 0.3 hours a metre of
the mesh's relief and counts from 5 hours, and the mesh does not see the crest. Earth
(OpenStreetMap on GLO-90, eight mountain boxes, 411 road passes, 14,426 km of the ways the water
takes down from them): defensive castles per 100 km of route 0.69, 0.37, 0.82, 1.64, 1.77, 2.81
at 0 to 1, 1 to 2, 2 to 5, 5 to 10, 10 to 20, 20 to 40 km below the pass (5 within 1 km of a
pass); forts 1.61 in the first kilometre against 0.20 to 0.69 below; the first defensive castle
stands 5.9, 10.8, 18.5 km below and 346, 554, 974 m lower, where the route falls 13 m a km, the
valley is half open and 175 km² of water have gathered, 64 m above the route and 0.37 km beside
it; 16 % of sides have one within 40 km; castles seek neither a narrows (25.5 % against 24.8 %)
nor a meeting of valleys (18.4 % against 18.4 %); no rule puts more than a quarter of first
castles within 2 km. Generated (60 strongholds behind a divide of the year 3000, province maps
of 30 km at 250 m): the watershed between the two catchments is found at 56, its lowest crossing
within 8 km of the link's middle falls 53, 86, 174 m within 5 km on the lesser side, and 22 are
passes (100 m or more on both sides); the mesh's place lies 2.2, 3.5, 8.0 km beside the
defenders' way down. Chosen: the valley point is the first place 1 to 20 km below the pass where
the route falls under 40 m a km, the valley is a third open and a stream of 50 km² has gathered
(7.9, 9.7, 11.2 km below, 253, 405, 628 m lower, 4.3, 8.6, 10.0 km from the mesh's place); the
stronghold stands there by the rule of local ground (0.25 km from the stream, 41 m above it, a
spur at 18 of 22; Earth on like ground 63 m). On maps shifted 3 km the pass lies 0.10 km apart
and the site, with the valley point kept, within 150 m at 9 of 11; with a stream of 20 km² it
holds at 4 of 15. The same link is fortified in the other world at 98 % of shared places. A
province map of a new place takes 62, 86, 108 seconds. Recommended: not to the pass but to the
valley below it; a gentle watershed keeps its place. Open: three divide strongholds in five
stand at no pass (the barrier counts from 17 m of relief; from 75 hours it would keep 16 of 22
passes and 4 of 34 gentle watersheds); the town, the raids and the way still use the mesh's
place; sites stand lower over the valley than real ones.

**Divides that are passes, 2026-11-12:** of eleven measures of the mesh at a divide's link, the
hours it adds (0.3 hours a metre of relief about its ends) tell a pass from a gentle watershed
best (93 % of pairs in the right order on the 56 crossings of the first sample; rank correlation
0.84 with the lesser fall within 5 km); from 70 hours (233 m) 21 of 22 passes and 7 of 34 gentle
watersheds stay, from 100 hours 13 and none. History re-run in both worlds with a divide a
barrier only from 70 hours: strongholds behind a divide 17 and 15 % of all (38 and 37 %), in an
open border town 57 % (36 %), at a landing 26 and 27 %; 83 and 81 % of ways are defended at the
same place; a way that loses its divide (57 and 59 % of divide ways) is defended in the first
town on it at 95 %, 22 and 23 km away; strongholds held 53 and 55 % of raids that came (57 and
59 %); towns plundered 4.4 % a century (4.2 and 4.3 %; Earth 4.8 %), a capital that kept its
court 7.4 and 8.4 % (7.2 and 7.8 %; Earth 4.3 %); towns, courts and the number of raids
unchanged. On province maps of a second sample of 40 strongholds from 70 hours the watershed is
found at 37 and 23 are passes (62 %; 75 % on the sample the threshold was fitted on); of the
divide strongholds of the new history in both samples 44 of 64 are passes (22 of 56 before) and
17 of the other 20 fall 50 to 100 m; over both samples from 80, 90, 100 and 125 hours 77, 82, 90
and 100 % are passes with 7, 11, 17 and 25 of 44 passes dropped; second measures fitted on the
first sample do not hold on the second. Valley points at the new passes: 9.0 km below, 354 m
lower, 8.2 km from the mesh's place. At 45 passes the valley point lies 8.6 km from the place,
the nearest mesh node is the place at 19, and the place's town lies within 15 km of the valley
point at 29 of 33. Recommended: a divide is a barrier only where its link adds 70 hours; the
province map stays the judge of the pass; the stronghold's town and the raids stay at the mesh's
place. Open: one divide stronghold in three at no pass; more than half of strongholds in open
border towns, which hold least; the hours of rule still charge every divide.

**Capitals and plunder, 2026-11-13:** Earth (Bosker, Buringh and van Zanden; 2,442
city-centuries of 5,000 and more): a capital that kept its court was plundered in 9 of 210
centuries (4.3 %, 95 % interval 2.3 to 7.9), a capital at the start of the century in 16 of 253
(6.3 %), one that lost its court in 7 of 43, a city that was no capital and won no court in 4.3
%; a capital's rate is flat in size (0 of 9, then 6.1, 3.0, 6.2 and 3.7 % from 10,000 to 100,000
and more) while that of other cities rises (2.4, 3.2, 5.3, 17.1, 27.8 %); Christian lands:
capitals 5.2 % (8 of 153), other cities 2.8 %, cities of 50,000 and more that were no capital 5
%; Muslim lands: capitals 1 of 57, other cities 9.5 %, large ones 30 %. Generated (the history
with passes only, both worlds): a capital that kept its court 7.4 and 8.4 %, rising with size
from 3 to 9 and 12 %; causes in the first world: a raid's prize 4.1 % of capital-centuries, the
sack at its kingdom's end 1.8 %, its stronghold fell 1.6 %, an army 0.6 %; with no raid that got
through 2.1 %, with one 13.2 %, with two 24.1 %. Variants (first world; a capital that kept its
court, a capital at the start, other towns, all towns): a capital worth 0.02 of a town as a
prize 4.7, 8.1, 3.1, 4.0 %; 0.01 3.9, 7.4, 3.1, 3.9 %; never a prize 3.5, 7.0, 3.1, 3.8 %; a
prize reach of 50 hours 6.5, 9.7, 3.1, 4.2 %; the prize goes to a town under 5,000 instead.
Chosen: 0.01 with neighbours that are no rivals raiding in 45 % of centuries: 4.2, 7.8, 3.6, 4.3
% and 3.9, 6.5, 3.7, 4.1 % (Earth 4.3, 6.3, 4.3, 4.8 %); capitals flat in size (3 to 5 %); raids
343 and 348 a century (275 and 284); a raid comes to 58 % of strongholds (47 %); towns, courts
and where strongholds stand unchanged. Open: nine real plunders cannot choose the number; a
capital that lost its court 27 and 20 % against 16 %; a town that won a court 4 and 3 % against
17 %; seven large towns in ten are capitals that kept their court (Earth 47 %).

**A conqueror moves in, 2026-11-13:** Earth (the same table): a city that won a court was
plundered in that century in 8 of 48 cases (16.7 %, 95 % interval 8.7 to 29.6; 5.6 % if
plundered as other cities of its size), a capital that lost its court in 7 of 43 (16.3 %, 8.1 to
30.0); capitals lose the court in 17.0 % of centuries and 2.2 % of other cities win one; 2 of
the 48 had been a capital before; at least four of the eight are conquests whose victor made the
city his seat (Jerusalem, Edessa, Tripoli, Konya). Generated (both worlds): a town that won a
court 4.2 and 2.8 %, a capital that lost its court 27.0 and 19.9 % (18 % sacked at the end of
the kingdom, 11 % by an army), capitals losing the court 15.6 and 16.2 %; a court moves only to
a town three times the capital's size, so a conqueror keeps his seat. Variants (first world;
conquerors who moved in 1,000 years, a town that won a court, a capital that lost it, a capital
that kept it): into the largest town he took if it has as much trade as his capital 37, 5.8,
23.0, 4.8 %; 1.5 times 15, 4.8, 23.4, 4.6 %; half 90, 6.3, 21.1, 5.3 %; only the taken kingdom's
capital 14, 4.9, 24.0, 4.8 %; as much and taken by storm 38, 7.5, 23.0, 4.8 %. Chosen: half as
much and taken by storm (plundered): 91 and 85 moved, 12.3 and 9.1 %, 21.1 and 15.8 %, 5.4 and
4.9 %; capitals lose the court in 17.0 % of centuries; all towns 4.6 and 4.3 % (Earth 4.8 %);
towns, strongholds and raids unchanged. The owner's notes of 2026-11-13, measured in the year
3000: land that can carry under 1, 1 to 5, 5 to 15 and 15 to 40 people a km² has 0.1, 1.3, 5.5
and 18.9 people a km², 1.7, 18, 81 and 262 towns per 100,000 km², and 0.3, 4, 20 and 45 % of
mesh cells on a road; the largest bloc holds 20 to 96 % of the people of a region (39 blocks of
20 degrees), and the bloc of the average person is larger where the land carries more (rank
correlation +0.43) and smaller on rugged ground (−0.50) and by the coast (−0.36); but small
states on their own hold 0.5 % of the people, none has an ally, and allies share 2 % of borders.
Open: 'taken by storm' is assumed; a court returns to a town that had one in 27 % of courts won
(Earth 4 %); no regions of small states held together by pacts.

**Small states and pacts, 2026-11-13:** Earth (the same table; 284 capital-centuries, 7 to 39
capitals a century): from a capital to the nearest other capital 145 km at the tenth, 214, 315
and 401 km at the quartiles, 587 km at the ninetieth (0.46 and 1.86 of the median); 21 % have
another within 200 km; rank correlation with the cities within 150 km −0.46, with ruggedness
−0.09, with the sea 0.01; by 1 to 3, 4 to 9, 10 to 19 and 20 or more cities around: 345, 301,
197 and 148 km; Italy holds 61 of the 284. Generated before: 196; 243, 312, 400; 493 km (0.63
and 1.58), 11 % within 200 km, correlation −0.19, 343, 309, 306, 290 km by quarters of towns
around; seats stand 140 hours apart everywhere and need 300,000 people; a kingdom holds 2.1
million at the median. Seats closer in full land everywhere: 743 and 1,380 kingdoms, people
under an empire of 10 million and more 37 and 16 % (64 %). Only in regions disposed to division
(a smooth field fixed by the place; spacing the reach times (16 people a km² / wide potential)²,
between 0.3 and 1): with 40 % of the land the seats of the year 3000 lie 357, 289, 189 and 147
km apart by quarters of the potential, 566 kingdoms. Pacts of one overlord's clients: 8 to 16
leagues, 1.5 to 3 % of people. Broad pacts (every cluster of neighbouring kingdoms under 1.5
million): with 40 % of the land 24 and 25 leagues, 285 and 296 kingdoms, 22 % of people, 3, 9
and 15 members, 45 and 46 % of people under a large empire, allies on 28 and 29 % of borders, 14
of 39 regions where no bloc holds 30 % (6), capitals 0.51 and 1.88 of the median, 39 and 42 %
within 200 km, correlation −0.39; with 25 % of the land 23 leagues, 14 % of people, 29 % of
capitals within 200 km. Cost with 40 %: raids 573 a century (342), towns plundered 8.1 and 7.6 %
(4.6 and 4.3 %; Earth 4.8 %), a capital that kept its court 9.4 and 9.1 %, strongholds on a way
1,060 a century (515), kingdoms fallen into chaos 151 in 1,000 years (56), other towns winning a
court 6 % a century; the 100 largest towns and the owner's first note unchanged. Recommended:
seats closer in full land only in regions disposed to division, the disposition a generated and
editable setting over 25 to 40 % of the land; every cluster of neighbouring small kingdoms a
league; not before raids are tuned again. Open: the disposition has no cause; pacts have no
Earth check; leagues grow as large as empires; small states hold 0.4 to 1.5 million, not one
city.

**Raids in a divided world, 2026-11-13:** Earth (the same table; 2,442 city-centuries, 116
plundered): plundered in a century by the other capitals within 300 km, none to five and more:
6.2, 4.7, 4.3, 2.0, 2.1 % (833, 825, 391, 248, 145 cities); by the spacing of capitals where the
city lies, under 150 km to 500 km and more: 1.6, 3.9, 4.7, 7.9 %; by the cities within 300 km (1
to 9, 10 to 29, 30 and more): 9.8, 2.3, 1.6 %, and within those classes with no or one capital
around against two and more: 9.7 and 10.3, 1.7 and 3.5, 1.5 and 1.7 %; Christian lands 4.4, 3.4,
3.7, 1.3, 2.1 %, Muslim lands 9 to 11 %; a commune 1.9 % against 3.2 %. Generated with division
as reported: 7.2, 6.4, 6.5, 10.7, 15.7 % by the capitals around, a league's towns 11.7 and 12.2
%. Causes: the pact rule chose rivals before it made members allies (74 of 317 borders inside a
league between rivals; 146 and 166 of 573 and 576 raids a century from one member on another);
raids follow borders (a kingdom under 1.5 million made 0.91 raids a century, a larger one 1.15,
with 0.7 against 3.9 million people); every partition was a war (91 to 249 in 1,000 years;
armies after a conquest 46 to 94 a century, capitals sacked 19 to 40). Kingdoms fallen into
chaos 151 against 56 leave the same people under nobody (3.8 against 3.7 million a century).
Rules, each added to the last, first world: peace in a league 446 raids and 7.3 % of towns
plundered; a raid with the chance (raider's people / what the raided stands with, itself or its
league) 266 and 5.9 %; a kingdom under 2.1 million raids in proportion to its people 232 and 5.5
%; a partition a war only for the shares a rival or a neighbour took 233 raids, 63 armies, 19
capitals sacked and 4.3 %; neighbours at 0.6 instead of 0.45: 274 and 267 raids, 4.4 and 4.3 %
(Earth 4.8 %, 4.0 to 5.7), a league's towns 2.8 and 2.4 %, a capital that kept its court 3.5 and
2.9 % (4.3 %), that lost it 16.9 and 17.4 % (16.3 %), a town that won one 10.6 and 9.4 % (16.7
%), three or four capitals around 5.8 and 5.9 %, five and more 4.4 and 3.9 %; kingdoms, leagues
(24 and 25, 22 % of people) and empires (45 and 46 %) unchanged; rivals on 9.5 and 7.9 % of
borders (17.4 and 16.5 %). Peace in a league with neighbours at 0.2 alone: 6.0 %. Without
division the rules give 3.3 % at 0.45 and 4.1 % at 0.9 (4.6 % as it was). Recommended: the four
rules with neighbours at 0.6, together with the rules for small states and pacts. Open: plunder
is level with division where Earth's falls; no invasion from outside for Earth's worst-plundered
lands; plundered again 12 and 15 % (Earth 20 %); towns of 50,000 and more 6.6 and 5.4 % (12.6
%); the neighbours' chance depends on the share of divided land; strongholds stay doubled.

**Faith and division, 2026-11-13:** Earth (the same table; its flag is the ruler's faith, Muslim
or Christian, not the people's): by the distance to the nearest city of 5,000 and more under the
other faith's rule (under 100, 100 to 300, 300 to 600, 600 to 1,200, 1,200 km and more)
plundered in a century 12.1, 9.9, 4.8, 4.1, 2.6 % (33, 273, 670, 964, 502 cities) and rule
changes faith 27.6, 11.6, 3.8, 0, 0 %; 59 of 2,197 a century (2.7 %), 30 to Christian and 29 to
Muslim rule, 2 of 47 back in the next century; plundered 20.3 % where rule changed against 4.0
%; a capital stays one in 7 of 14 against 86 %. Christian and Muslim rule: capitals 298 and 426
km apart (quartiles 197 to 373 and 317 to 1,057), under a large state 62 and 83 %,
self-governing from 1200 60.5 and 0.2 %, under an active parliament 56 and 0.6 %, plundered 3.4
and 9.3 %. Seats: bishops 33 to 54 % of cities, archbishops 11 to 17 % (1300 to 1700; 6, 10, 23,
50 % by size), still a seat a century later 97.7 and 99.3 % (capitals 91.4 %), 160 km to the
next archbishop, 43 % of capitals an archbishop's seat and 22 % of those seats capitals, no
growth found. Prototype: the faith of the people of every place and of every court; eight faiths
founded from 500 to 2400 by default, each with self-rule or not, zeal, pace of its word (120 to
260 hours a century among the old ways, 0.3 of it among other faiths for three centuries) and of
conversion under its courts (0.1 to 0.25 a century); a court takes the faith 60 % of its people
hold; land of a faith of self-rule is disposed to division; a league is of one faith and no
alliance crosses faiths; rule reaches 40 hours less far across a frontier; seats 120 and high
seats 300 km apart; one document with pins (region divided or united, court, people, high seat).
Final histories, both worlds: under a faith of self-rule and another, capitals 166 and 315; 162
and 318 km apart, in an empire 21 and 67; 26 and 65 %, in a league's kingdom 47 and 8 %;
disposed to division none in 1000, 10 % of people in 1500, 26 % in 3000; 534 and 555 kingdoms,
21 and 23 leagues with 19 and 20 % of people, 44 % under a large empire; by distance to the
frontier plundered 11.6, 8.5, 5.9, 5.0, 4.1 and 6.2, 7.0, 5.6, 3.9, 3.8 %, rule changes faith
29.4, 12.9, 3.8, 0.5, 0.1 and 14.8, 12.1, 4.3, 0.4, 0.2 %; 4.0 and 3.8 % of towns within 300 km
of a frontier (12.5 % of the table); changed again 4.8 and 4.2 % (22 % without the 40 hours);
plundered where rule changed 9.2 and 8.7 %; high seats 16.5 and 16.4 % of towns (9, 14, 23, 40 %
by size), seats 49 %, 341 and 351 km to the next high seat; plunder 4.5 and 4.0 % with
neighbours at 0.9 (4.1 and 3.5 % at 0.6). Zeal off, generated and doubled: 249, 253, 255 raids a
century. Another seed: 170 and 312 km, 52 and 8 % in a league. Six hand edits held (a faith
given self-rule 75 to 94 kingdoms in its land; a region pinned united 33 to 14; pinned divided
from 2000 6 to 28; a court converted in 2500; a high seat from 1500; people converted in 2200,
98 % still in 3000); more than 500 km from every edit 87 to 100 % of people keep the same
kingdom, century by century. Recommended: faith as two layers; a faith of self-rule as the cause
of division, with region pins; one generated and editable document; leagues of one faith; the 40
hours; seats as marks; neighbours at 0.9. Open: self-rule by faith rests on two faiths; paces of
conversion have no Earth figure; few towns near a frontier; a change of rule is too gentle;
edits ripple; a faith has no content.

**Frontiers of faith and authored situations, 2026-11-13:** Earth: the state over a place a
century later against now (Seshat Equinox, 29 places, states of 10,000 km² and more): territory
doubled 15.3 %, five times 7.7 %, ten times 4.7 %, halved 13.0 % (300 place-centuries); people
14.0, 5.6, 3.7, 9.3 % (214); doubled 2.0 % where the same state holds the place and 28.7 % where
another does; largest: Mongol Empire 315-fold, Kushan 150, Neo-Assyrian 122, Western Han 27,
Roman Republic 25, Japan's unifiers 20, Ottoman 12. Generated: people of the state over a town
doubled 18.6 and 18.7 %, five times 7.2 and 7.3 %, ten times 3.5 %, halved 17.5 and 17.1 %.
Conversion, from summaries: Stark, 40 % a decade for 260 years to a tenth of the Roman Empire in
300; Bulliet, Iran mostly Muslim by the early tenth century and about 80 % by the early
eleventh. Rules: a faith may be a schism (courts of its parent within 400 hours take it with 0.5
in its first century, their people follow at 0.6 a century); six faiths in land of their own
(500 to 1900) and four schisms (1800 to 2700) by default; people take a court's faith at 0.3 a
century; a court subjects a court of another faith with twice its people divided by its zeal, at
least 1.2 times, as a war (march, plunder, capital sacked one time in two); every faith has its
own numbers; pins union (the kingdom at a place makes every kingdom with its heart in a circle
its client by arms, while pinned) and relation (hostile, allied, neutral or client between the
kingdoms at two places, while pinned). Defaults, both worlds: towns within 300 km of a frontier
9.8 and 9.9 % (4.0 %; table 12.5 %); rule changes faith 3.3 and 3.4 % a century (Earth 2.7 %),
under 100 km 29.8 and 27.3 %, at 100 to 300 km 17.8 and 17.3 % (27.6 and 11.6 %); plundered
there 10.9, 9.1 and 12.6, 8.6 % (12.1, 9.9 %); plundered where rule changed 10.9 and 12.3 %
(20.3 %); a capital stays 66 and 69 % (50 %); changed again 2.2 and 4.1 %; wars of faith 5.2 and
4.9 a century; plunder 5.3 and 4.9 %; capitals 198 and 315; 176 and 315 km apart under a faith
of self-rule and another; disposed to division 22 and 24 % of people; three or four capitals
around 8.0 and 7.5 % plundered (6.2 and 6.4 %); high seats 20.4 and 19.3 % of towns. Without
wars of faith: 9.6 %, 3.2 %, 5.1 %. Another seed: 5.1 % of towns near a frontier. Set by hand: a
faith founded 1500 (word 500 hours, eight centuries at 0.8 among other faiths, 0.6 converted a
century, zeal 4) holds 11, 16, 22, 36, 38 and 41 % of people in 1500, 1700, 1900, 2000, 2100 and
3000; a union 2200 to 2400 over 1,200 km takes its crown from 4.6 and 4.7 to 55.3 and 56.9
million with all 15 kingdoms of the circle, 14 wars, 20.6 and 18.6 % of the circle's towns
plundered (4.9 and 2.0 %), and ends with the pin; a war pinned 2000 to 2300 between two
neighbours is hostile in every century with 6, 7, 7, 4 and 5, 10, 6, 6 raids; a faith of zeal 4
with a union 1700 to 2100 over 1,500 km rules 76 to 93 million and holds 18 % of people in 2100
and 15 % in 3000 after the union fell to 8 million. Recommended: schisms in the default; 0.3 a
century; a faith's own numbers; the union and relation pins; wars of faith as a setting. Open:
wars of faith do little; a schism makes divided land less peaceful; a union is an empire of
clients and ends with its pin; nothing resists a faith set to rise; too many seats with ten
faiths; the conversion pace rests on summaries of two cases.

**Kingdoms that merge, 2026-11-13:** Earth (Seshat Equinox): after a century in which the
territory of the state over a place grew at least fivefold (23 cases, 10 followed to their end)
the state stayed at least half as large for 1, 3 and 5 more centuries (quartiles); gone within
the next century 8.7 %; still large after one, two, three, five more centuries 89.5, 75.0, 58.3,
45.5 % of those followed that far (twofold, 46 cases: 89.2, 70.0, 61.5, 43.5 %). Rules: a union
makes one kingdom of every settled kingdom with its heart in its land (the land its kingdom held
a century ago and, while pinned, the pin's circle); the merged kingdom goes on from the
unifier's; a kingdom taken into a pinned union is taken in a war of unification (march, plunder,
capital sacked one time in two); after the pin the union holds while its ruling house stands and
breaks up with the chance 0.35 at the fall of the house (0.22 gave 7.5 % a century); annexation,
off by default: a client under one crown for two or three centuries is absorbed in peace. Union
pinned 2200 to 2400 over 1,200 km, both worlds: the kingdom at the place 4.6 and 4.7 million as
generated, 42.9 and 43.8 million set; one kingdom in the circle where 15 stood; 14 and 16 wars;
21.8 and 20.2 % of the circle's towns plundered (4.9 and 2.0 %), then 1 % and none; it broke up
in 2500 and 2700. In the circle: capitals 15 to 2, then 1; the capitals of before 0.78, 0.68,
0.55, 0.65 and 0.79, 0.74, 0.74, 0.69 of their size as generated; the greatest town 499, 695,
601, 638 thousand against 427, 460, 291, 365 (699 to 1,162 against 186 to 831 in the second
world). Six unions pinned for one century each (1,000 km; 11 to 39 kingdoms into one of 31 to 55
million) lasted 0, 3, 3, 3, 4 and 5 more centuries. The faith that rises by conquest with its
union merged: 18 % of people after a century, 22 % in 3000 (15 % with clients). Annexation after
two centuries and after three (first world; defaults in brackets): kingdoms in 3000 177 and 402
(535); people under an empire of 10 million and more 77 and 73 % (50 %); capitals among towns
7.5 and 16 % (22 %; Earth 10 %), by size 2, 5, 12, 29 and 4, 11, 27, 54 % (5, 15, 37, 78; Earth
2, 3, 11, 56 %); km to the nearest capital 205, 302, 458 and 156, 243, 367 (167, 258, 354; Earth
214, 315, 401); capitals within 200 km 24 and 38 % (32 %; 21 %); people of the state over a town
doubled 6 and 12 %, halved 5 and 12 % (19, 18 %; Earth 14, 9 %); plunder 1.5 and 3.2 % (5.3 %);
raids 92 and 192 a century (319); unions 53 and 47, lasting 2, 3, 6 and 2, 3.5, 5 centuries,
13.9 % breaking up a century (Earth about 15 %). Recommended: a union merges its kingdoms; it
lasts while pinned, then while its house stands (0.35); annexation a setting, off. Open: no war
inside a union; it breaks up all at once; a small unifier merges 14 kingdoms in one century;
annexation undoes the raid tuning.

**Annexation with a reach, 2026-11-14:** Earth (Bosker, Buringh and van Zanden; 2,442
city-centuries of 5,000 and more): 64.9 % under a large state; plundered in a century 5.2 % (4.2
to 6.4) under a large state against 4.0 % (2.9 to 5.5), 3.3 against 3.5 % under Christian rule,
9.8 against 7.5 % under Muslim rule; a city under a large state is still under one a century
later 89.0 %, comes under one 21.1 %; cities that are no capitals by the km to the nearest
capital (under 100, to 200, to 300, to 500, beyond; 21.2, 28.2, 20.3, 21.0, 9.3 % of them)
plundered 3.4, 3.9, 4.3, 4.6, 9.9 % (the last 6.5 to 14.7; 154 of its 203 cases under Muslim
rule, where plunder is 7 to 15 % at every distance; under Christian rule 2.2, 2.9, 3.0, 2.4,
14.3 %, the last on 49 cases). Rules: a kingdom sends a raid a century for every 3 million
people, shared among the borders it stands against by length, ways 150 km apart and at most 12
over one border, what the border has no room for taken as more towns by each raid; unrest far
from the court: a town is plundered with the chance 0.1 at 20,000 people (by its people as in a
conquest) times how far it lies from its kingdom's capital between 400 and 600 km, three tenths
of that for a client's town far from its overlord's capital, capitals left out; annexation: a
client under one crown for two centuries is absorbed if its heart lies within 500 km of the
overlord's, never in land disposed to division; an annex pin sets the centuries (0: never) and
the reach for a circle. Tried on the way (first world, annexation after three centuries at any
distance): a raid for every border 5.3 % plundered without annexation and 3.2 % with; a raid for
every million people limited by the border's room 6.5 and 4.1 % (2.3 % under a large state
against 8.1 %); a raid for every 2 million with the rest taken as more towns 4.9 and 3.3 % (1.7
against 6.9 %; by the km to the nearest capital of a larger kingdom 2.6, 3.5, 3.1, 1.8, 1.0 %;
226 of 508 raids found a border); sharing by the raided's people 3.3 against 3.2 %; no strength
rule 3.8 %, league towns 5.2 against 3.9 %; unrest fitted on that history gives 2.8, 3.8, 4.1,
4.8, 9.8 %. With all three rules (no annexation; recommended, first and second world; annexation
after two centuries at any distance; Earth in brackets): kingdoms in 3000 535; 478 and 504; 365;
plundered 4.5; 4.7 and 4.3; 6.8 % (4.8); under a large state against another 3.7, 5.6; 3.9, 6.6
and 3.8, 5.9; 6.6, 7.4 % (5.2, 4.0); by the km to the nearest capital of a larger kingdom,
recommended 3.8, 3.6, 3.3, 4.5, 5.2 and 3.2, 3.5, 2.8, 4.0, 6.9 %; towns under a large state
57.5; 69.8 and 74.2; 82.0 % (64.9), still under one 81.5; 91.7 and 92.3; 94.5 % (89.0); state
over a town doubled, five times, ten times, halved 18.4, 7.2, 3.5, 17.6; 14.7, 5.9, 3.7, 9.3 and
9.5, 4.6, 3.1, 9.3; 10.0, 3.7, 2.3, 8.0 % (14.0, 5.6, 3.7, 9.3); capitals of kingdoms of 1.5
million and more among towns 12.1; 10.6 and 9.9; 6.1 % (10.4), with another within 200 km 5.4
and 6.2 % (21); capitals of all kingdoms 21.7; 19.6 and 18.4; 12.6 %; towns more than 500 km
from the nearest capital of a larger kingdom 2.4; 5.7 and 8.3; 43.2 % (9.3); courts lost 18.0;
20.8 and 20.1; 26.4 % (17); unions 45 and 41, 13.7 and 11.5 % breaking up a century; raids 147;
106 and 103; 101 a century; largest kingdom 12.5; 36.1 and 37.3; 212 million. Causes of plunder,
recommended: an army of conquest 30 %, a raid 30 %, a court taken by storm 8 %, unrest 36 %.
Leagues 20 of 226 kingdoms with 16.0 % of people (24, 17.2 %); towns per 100,000 km2 by the land
unchanged. Annex pins (2,000 km): never: the circle's largest kingdom 7.7 against 53.6 million
in 2000 and at most 12.5 million; after one century from 1,500 km, 2200 to 2600: 4 kingdoms
against 24 in 2400, the largest 52.8 against 31.4 million, 24 against 56 in 3000. Recommended:
raids by people, unrest far from the court (a fitted chance, not a simulated cause), annexation
on with the reach. Open: towns outside large states plundered too much (conquest: 2.4 % of them
a century by an army against 0.6 %); close capitals bring plunder; capitals of larger kingdoms
too far apart and of all kingdoms too many; unrest never breaks a kingdom; the second world's
states too steady.

**Provinces that break away, 2026-11-18:** Earth (Seshat Equinox; the territory of the state
over a place a century later against now; states of 100,000 km2 and more, 245 place-centuries,
and of 500,000 km2 and more, 157): grew by a tenth and more 26.1 and 27.4 %, steady 46.1 and
36.3 %, lost a tenth to a half 13.1 and 17.2 %, a half to four fifths 6.5 and 9.6 %, more 8.2
and 9.6 %; of the centuries with a loss 47.1, 23.5, 29.4 %; of 25 declines from a peak to less
than half 60 % in one century, 16 % after one century of smaller losses, 24 % after more. City
table: a city under a large state that is no capital is no longer under one a century later 11.3
% (9.7 to 13.2), by the km to the nearest capital 11.2, 8.2, 10.9, 14.3, 14.4 %. Rules: a
province (a settled kingdom inside a merged kingdom that is not the unifier's) rises with the
chance 0.3 a century times how far its heart lies from the court between 400 and 600 km; the
crown marches on it (plunder on the way and in the province as in a conquest); one rising in two
breaks it away, enemies for that century, else it is put down; none while the union is pinned; a
secede pin sets chance and success for a circle. Correction: a merged kingdom whose union broke
up could absorb a client in the same century and stay whole (3 of 28 and 6 of 27 break-ups in
the recommended histories of 2026-11-14); it now absorbs nobody in that century. The recommended
setting of 2026-11-14 corrected (as reported), first and second world: kingdoms 486 (478) and
495 (504); plundered 4.5 (4.7) and 4.6 (4.3) %; state doubled, halved 13.2, 10.4 (14.7, 9.3) and
8.1, 9.1 (9.5, 9.3) %; capitals of larger kingdoms 10.4 (10.6) and 9.5 (9.9) %; unions breaking
up 14.2 (13.7) and 11.3 (11.5) % a century; without the reach a kingdom of 191 (212) million and
39.5 (43.2) % of towns beyond 500 km. With provinces against without (both corrected; first and
second world; Earth in brackets): kingdoms of 10 million and more lose a tenth to a half in 11.3
against 7.1 and 17.0 against 10.1 % of centuries (13.1; 17.2), a half to four fifths 17.5
against 9.8 and 13.1 against 5.1 % (6.5; 9.6), more 6.5 and 7.3 % (8.2; 9.6), grow 20.5 and 20.3
% (26.1; 27.4); kingdoms of 3 million and more lose a tenth to a half 16.6 against 14.1 and 17.1
against 13.4 %; a town under a large state still under one 89.0 against 92.6 and 88.7 against
93.1 % (89.0); no longer under one, no capitals, 10.2 against 6.5 and 10.6 against 6.0 % (11.3),
by the km to the nearest capital 13.2, 11.2, 9.5, 8.9, 11.6 and 10.9, 10.9, 10.7, 8.9, 21.4 %
(10.0, 7.7, 6.7, 5.1, 3.6 and 8.8, 7.8, 6.7, 4.1, 2.6 before); plundered 4.6 and 4.6 % (4.8);
under a large state against another 3.9, 5.9 and 4.2, 5.5 %; towns under a large state 65.8 and
68.2 % (64.9); state doubled, halved 12.4, 11.7 and 14.3, 14.5 % (14.0, 9.3); capitals of larger
kingdoms 11.0 and 10.4 %; courts lost 19.8 and 19.7 %; unions breaking up 15.4 and 12.5 % a
century; largest kingdom 30 and 27 million (35 and 64). Provinces: 67 and 90 risings, 37 and 46
broke away; 2.0 and 2.5 million people, 15 and 18 % of the kingdom at the median; 21.4 and 23.0
% of the province's towns plundered in the century it broke away against 4.3 and 5.1 % in the
rest of the kingdom; under its old crown in that century 16 and 17 %, a century later 71 and 88
%; back in the kingdom after three centuries 23 and 26 %. Chance 0.6: great kingdoms grow in
15.8 % and lose a half to four fifths in 18.4 % of centuries. Without the reach, provinces on:
largest kingdom 131 million, 15.7 % of towns beyond 500 km, plundered 6.7 %, 15.7 risings a
century. Pins: provinces of a 500 km circle set to break away from a pinned union in 2300: 4
kingdoms where 1 stood, the union 34.6 against 41.4 million; the union alone loses its first
province in 2500 and breaks up in 2600; provinces held in a circle of 1,200 km: no rising
against nine. Recommended: provinces rise (0.3, 400 to 600 km, one in two won); the secede pin;
the reach stays. Open: breaking away seldom lasts; too many losses of a half to four fifths and
great kingdoms grow too seldom; only merged kingdoms have provinces; a rising has no cause but
distance; the kingdom still ends all at once.

**Clients that rise, 2026-11-18:** Earth (Seshat Equinox, the bond a state stands in; 342
place-centuries under a state with a coded bond): vassalage 16.4 % (12.8 to 20.7), nominal
allegiance 11.4 %, alliance 30.7 %, none 41.2 %; a place under a client state (vassalage or
nominal allegiance) is under one a century later 58.9 % of 95 (65.1 % of the 86 coded), a place
under another state comes under one 12.1 % of 247 (14.0 % of 215); a spell of vassalage 78, 119,
217 years (27 spells, quartiles), of vassalage or nominal allegiance 64, 126, 212 (53); seen
once a century at 1, 2, 3 and more marks 49, 28, 23 %. Correlates of War: 61 wars of a state
against a dependency of its own 1816 to 2007, 85.2 % begun by the dependency; of the 57 with an
end the state won 71.9 %, the dependency 24.6 % (15.2 to 37.1), compromise or stalemate 3.5 %
(dependency 26.9 % of 26 before 1900, 22.6 % of 31 after); wars inside a state over local issues
1816 to 2014 (129): state 72.1 %, rebels 8.5 %, compromise or stalemate 19.4 %. The prototype
before (first and second world): clients 38.6 and 37.9 % of kingdoms, 47.1 and 46.4 % of towns
under a client; a town under a client is under one a century later 78.7 and 78.5 %, another
comes under one 21.0 and 19.7 %; a client a century later under the same crown 67.4 and 67.8 %,
one kingdom with it 5.7 and 5.3 %, under another crown 8.6 and 8.1 %, under none 17.4 and 18.0
%; it left under an overlord of another faith 42.5 and 36.7 % against 24.0 and 25.0 %; the
overlord marched on it 0.1 %; spells seen 1, 2, 3 and more times 61, 18, 21 and 55, 24, 21 %.
Rules: a client rises with the chance 0.3 a century times how far its heart lies from its
overlord's court between 600 and 1,200 km, plus 0.2 under an overlord of another faith; the
rising breaks the bond of loyalty (the overlord must press with twice its people, not 1.2
times); his army marches on it, plunder on the way and in its land as in a conquest, its capital
spared; still under its old crown it was put down, else it broke free, enemies for that century;
the unrest far from an overlord's court is removed; a revolt pin sets the chance (0 holds) and
may set the outcome for a circle, and where it sets them to win no kingdom of the circle gets an
overlord while it lasts. Settings tried, first world (risings a century; share won; towns
plundered; a capital that kept its court plundered; towns in unrest a century): none -; -; 4.6;
4.6 %; 145; far 0.1: 3.4; 23.5; 4.9; 5.5 %; 145; with faith 0.2: 4.1; 26.8; 4.9; 5.6 %; 145; far
0.2: 7.3; 30.1; 5.2; 6.5 %; 145; far 0.3 without that unrest: 11.6; 27.6; 4.9; 7.2 %; 61; the
capital spared: 12.0; 26.7; 4.5; 4.7 %; 61; and land disposed to division 0.3: 18.3; 29.0; 4.7;
4.7 %; 61 (Earth 25 % modern; 4.8; 4.3 %). Recommended, first and second world: 173 and 212
risings, 43 and 60 won; 12.0 and 15.2 a century, 26.7 and 25.7 % won; 8.2 and 10.7 % of clients
rise in a century; 2.3 and 2.7 million people, 1,070 and 1,100 km from the court at the median;
causes far 97.5 and 99.3 %, faith 11.7 and 15.1 %; towns plundered in the client 12.3 and 9.8 %,
in the overlord's own kingdom 3.1 and 3.8 %; a client that rose left its crown 26.7 and 24.7 %,
one that did not 25.7 and 26.0 %; of the clients that left for no crown 9.0 % rose in arms;
broke free and under its old crown again after one, two, three centuries 33, 37.5, 47 and 40.5,
27, 39 %. With against before: kingdoms 514 and 525 (514, 526); plundered 4.5 and 4.6 % (4.6,
4.6; Earth 4.8); of the plunder by a marching army 48 and 50 % (33, 33), in unrest 15 and 18 %
(31, 36); marches a century 71 and 70 (59, 55); under a large state against another 3.9, 5.6 and
4.3, 5.4 %; a capital that kept its court 4.7 and 4.7 % (Earth 4.3); by the distance to a
frontier of faith 9.3, 7.6, 4.3, 3.5, 4.3 and 5.7, 5.8, 4.4, 2.6, 5.0 % (7.8, 7.0, 5.0, 3.9, 4.3
and 6.3, 5.3, 4.6, 2.9, 4.9; Earth 12.1, 9.9, 4.8, 4.1, 2.6); a town leaves a large state 10.3
and 10.5 % (11.3); a crown of 10 million loses a tenth to a half 16.2 and 17.5 %; state doubled,
halved 11.8, 11.6 and 14.4, 14.3 %; courts lost 19.8 and 19.1 %; unions breaking up 15.4 and
12.5 %; the owner's notes unchanged. With land disposed to division: 18.3 and 22.5 risings a
century, 29.0 and 30.7 % won, half with that cause, plundered 4.7 and 4.9 %, towns of a faith of
self-rule in an empire 29.5 and 39.5 % (32.6, 41.7). Pins, first world: clients within 900 km
set to rise and win 2300 to 2500: 8 risings all won, no client there for three centuries, the
empire 9, 9, 8 million against 45, 52, 59, and 82 million with 8 clients there in 2600; clients
within 1,200 km set to rise in 2300 with strength deciding: 9 risings, all put down, the empire
unchanged; clients within 1,300 km held 2000 to 3000: no rising against 25 (4 won). Recommended:
clients rise (0.3 by distance, 0.2 by faith), strength decides, the capital spared, the unrest
far from an overlord's court removed, the revolt pin; risings in land disposed to division stay
off. Open: a rising does not change who leaves; its rate has no figure of its own and the share
won rests on modern wars; two causes only; a rising put down leaves nothing but plundered towns;
more land under clients than Seshat codes (47 against 16 to 28 %).

**Kingdoms that yield, 2026-11-18:** Earth (the city table, 2,442 city-centuries of 5,000 and
more, 856 outside a large state): plundered in a century by what became of the city's state:
stayed under a large state 4.6 % (1,416), left one 10.0 % (170; 6.3 to 15.4), came under one
10.0 % (190; 6.5 to 15.1), stayed outside 2.3 % (666; 1.4 to 3.7); under Christian rule 2.7,
7.8, 8.7, 2.3 %; no capitals 4.5, 10.8, 8.0, 2.0 %; no capitals, Christian rule 2.4, 8.3, 5.8,
2.2 %; capitals against other cities under a large state 4.6 (151), 5.2 % (1,435), under another
8.8 (102; 4.7 to 15.9), 3.3 % (754); a commune against another city, Christian rule: under a
large state 2.7 (526), 3.8 % (599), under another 1.8 (514), 7.2 % (235); from 1300 2.7, 1.9 %
and 1.6 (487), 5.1 % (178; 2.7 to 9.3); outside and stayed outside 1.6, 4.2 %, came under a
large state 2.8 (71), 14.9 % (67); communes 68.6 % of the cities outside large states under
Christian rule; a city outside comes under a large state in 22.2 % of centuries. The prototype
before (first and second world; a capital is that of a kingdom of 1.5 million and more, as the
table's): under a large state against another 3.9, 5.6 and 4.3, 5.4 %; stayed under a large
state, left, came under, stayed outside 3.2, 8.1, 9.5, 3.7 and 3.7, 9.6, 8.8, 3.6 %; outside:
capitals 11.5 and 11.2 % of the towns, plundered 10.2 and 9.6 %; capitals of smaller kingdoms
(0.86 million at the median) 22.5 and 24.6 %, plundered 8.9 and 8.1 %; other towns 66 and 64 %,
plundered 3.7 and 3.6 % (inside 3.6 and 4.3 %). Conquests in 1,000 years: kingdoms taken 93 and
83, parts taken in a partition 74 and 76, the loser's capital of 5,000 and more plundered in all
103 and 96 cases; land taken 340 and 276, capital plundered 12.1 and 16.3 %; 84 of 93 and 81 of
83 taken kingdoms under 1.5 million people; the taker's crown 21.6 and 17.9 times the loser's
people at the median. Rules: a kingdom taken or partitioned by force yields when the strongest
crown among its takers holds twice its people: no sack of its capital, no plunder on the march,
no storm of the town the conqueror moves into; none yields to a crown of another faith; unrest
far from a kingdom's own court 0.2 a century (0.1); a yield pin makes the kingdoms of a circle
yield or fight to the end. Settings tried, first world (plundered; under a large state, another;
a capital that lost its court; capitals of smaller kingdoms outside; 100 to 300 km from a
frontier of faith; kingdoms that yield a century): before 4.5; 3.9, 5.6; 20.3; 8.9; 7.6 %; -;
yield to five times 4.1; 3.8, 4.7; 15.8; 6.2; 5.8 %; 11.1; the same, never to another faith 4.2;
3.8, 5.0; 17.8; 7.3; 6.6 %; 8.8; twice, same faith 4.0; 3.6, 4.8; 16.7; 6.7; 6.5 %; 10.6; a
self-governing people on terms 4.1; 3.8, 4.6; 17.2; 6.9; 6.2 %; 6.4; twice, same faith, wars of
faith twice as harsh 4.2; 3.7, 5.1; 17.1; 7.3; 7.3 %; 10.6; twice, same faith, unrest 0.2: 4.6;
4.5, 4.9; 18.8; 6.7; 6.4 %; 10.5 (Earth 4.8; 5.2, 4.0; 16.3; -; 9.9 %). Recommended against
before, first and second world: plundered 4.6 and 4.9 % (4.5, 4.6); under a large state against
another 4.5, 4.9 and 5.1, 4.5 %; stayed under a large state, left, came under, stayed outside
3.9, 7.9, 7.3, 3.5 and 4.7, 9.5, 6.6, 3.3 %; outside capitals 9.5 and 8.2 %, other towns 4.4 and
4.1 % (5.0, 4.8; Earth 3.3); capitals of smaller kingdoms 6.7 and 5.7 %; kingdoms taken and
fought out 6.2 and 5.3 a century, yielded 10.5 and 10.5; a capital that lost its court 18.8 and
11.5 % (20.3, 15.0; Earth 16.3), kept it 3.9 and 4.0 %, no capital 3.8 and 4.6 % (Earth 4.3);
plundered again the next century 11.8 and 13.9 % (9.3, 11.6; Earth 19.6); by size 2.5, 4.5, 6.8,
9.3 and 2.6, 5.0, 6.7, 10.0 %; 500 km and more from the capital of a larger kingdom 6.3 and 11.7
% (4.1, 8.1; Earth 9.9), 300 to 500 km 6.1 and 6.5 % (Earth 4.6); 100 to 300 km from a frontier
of faith 6.4 and 5.6 % (7.6, 5.8; Earth 9.9); of the plunder by a marching army 38 and 39 %, in
unrest 29 and 31 % (48, 50; 15, 18); kingdoms 514 and 527; a town leaves a large state 10.4 and
10.6 %; courts lost 19.5 and 20.0 %; unions breaking up 15.4 and 12.8 %; risings of clients 11.9
and 14.7 a century, 26.9 and 23.1 % won; towns in unrest 122 and 149 a century (61, 78); the
owner's notes unchanged, league towns plundered 2.9 and 3.2 % (3.5, 3.4). Pins, first world:
kingdoms within 900 km set to yield in 2300: none fought out and 10 yielded against 8 and 2, no
capital of 10 plundered against 8, 3 of 149 towns plundered against 11; kingdoms within 1,300 km
set to fight to the end in 2200: all 4 fought out and all 4 capitals plundered against 4 yielded
and 1 plundered. Recommended: yielding at twice the people, never to another faith; unrest 0.2;
the yield pin. Open: towns that stay outside large states 3.5 and 3.3 % against 2.0 % (raids
between small neighbours 1.7 and 1.5 % of their ordinary towns, capitals of small kingdoms 4.4
and 3.6 %); self-rule is a matter of faith, so 45 of 58 courts subjected in a war of faith are
of a self-governing people and their towns that come under a large state are plundered 11.5 and
10.7 % against 4.5 and 3.3 % (Earth's communes 2.8 against 14.9 %); a third of the towns outside
large states are capitals; unrest has no name; a kingdom yields or fights and nothing lies
between.

**Self-rule untied from faith, 2026-11-18:** Earth (the city table, cities of 5,000 and more
under Christian rule from 1200, 2,256 city-centuries; a commune is a city with a government of
its own): communes 60.5 %; by century 3.8 % in 1100, 54.3, 65.6, 70.1, 59.4 % in 1200, 1300,
1500, 1700; Germany 91.0, Netherlands 92.5, France 70.0, Spain 66.0, UK 54.4, Italy 29.3 %;
under a large state 54.6 %, under another 69.1 %; on a navigable river 72.6 % (1,432), not 39.4
% (824); land around by ruggedness in thirds 73.6, 63.1, 44.7 %; cities of 5,000 to 10,000 57.7
%, of 50,000 and more 74.2 %; on the sea 51.1, not 62.9 %; the nearest other city a commune 76.4
%, none 37.5 %; a commune still one a century later 96.7 % (934), another city becomes one 16.2
% (582), 16.3 % under a large state and 15.9 % under another; a commune that came under a large
state still one 100 % (64); plundered 2.1 against 3.8 %. Cities outside a large state: 40.6 %;
Netherlands 97.2, Germany 82.1, Italy 43.7, France 15.7, Spain 1.2 %; the nearest other city
outside 90.4 %, inside 7.5 %; still outside a century later 83.8 %; on a navigable river 46.3,
not 30.7 %; by ruggedness 52.0, 39.8, 30.1 %; a commune 46.4, another city 31.7 %. Rules: a
river town is a town of 2,000 and more on a river of 300 m3/s and more; land is disposed to
division in the market areas of the towns that had 80,000 people in river towns within 150 km a
century ago; once disposed it stays so; a region pin overrides; a kingdom of such land taken by
a crown of its own faith yields on terms; an overlord absorbs a client in such land as any
other; whether a faith is of self-rule is not read. Settings tried, first world (kingdoms; towns
of 5,000 in self-rule; towns under a large state; a town leaves a large state; plundered,
inside, outside large states; self-rule towns that came under a large state plundered; courts
subjected in a war of faith, self-governing of all): the faith rule 514; 26.7; 65.5; 10.4 %;
4.6, 4.5, 4.9 %; 11.5 %; 45 of 58; river towns at 50,000 people 573; 20.1; 64.8; 15.7 %; 4.7,
4.8, 4.5 %; 1.9 %; 10 of 55; on terms 560; 20.1; 65.4; 15.0 %; 4.6, 4.7, 4.5 %; 1.5 %; 10 of 56;
kept once divided, on terms 658; 27.9; 59.7; 16.6 %; 4.0, 4.1, 4.0 %; 5.8 %; 19 of 47; the same,
twice as hard to subject 631; 28.2; 49.4; 17.0 %; 4.6, 4.9, 4.3 %; 5.9 %; 12 of 40; river towns,
on terms, clients absorbed 566; 18.9; 66.6; 13.8 %; 5.1, 5.3, 4.7 %; 4.5 %; 10 of 57; the same
kept once divided at 80,000 people (recommended) 553; 19.5; 71.3; 10.9 %; 4.6, 4.8, 4.1 %; 3.5
%; 8 of 50; the last without terms 553; 19.5; 71.3; 10.8 %; 4.7, 4.8, 4.3 %; 3.5 %; 8 of 50.
Recommended against before, first and second world: towns in self-rule 19.5 and 19.4 % (26.7,
26.8; communes 60.5); people in such land in 3000 245 and 240 million (225, 248); a town in
self-rule still so 100 % (91.5, 91.9), another comes into it 1.9 and 1.8 %; the nearest other
town in self-rule 61.1 and 66.3 %, not 8.8 and 7.1 % (96.6, 1.3 and 96.6, 1.0); on a river that
carries boats 37.5 and 37.8 %, not 12.6 and 12.5 % (30.2, 25.3 and 30.8, 25.2); under a large
state self-rule 70.4 and 66.4 %, another 71.6 and 70.3 % (32.0, 77.7 and 41.3, 77.8; communes
53.6, 68.3); in a league's kingdom 24.0 and 30.8 % against 14.5 and 14.9 % (35.2, 7.1 and 34.3,
6.1); capitals among the towns 32.9 and 36.1 % against 17.9 and 18.5 %; courts subjected in a
war of faith 8 of 50 and 26 of 70 self-governing (45 of 58, 47 of 62); self-rule towns that came
under a large state came under one of their own faith in 94 and 94 % (49, 63), plundered then
3.2 and 7.1 % (3.0, 4.9; communes 2.8), under another faith 7.7 and 38.5 % of 13 each (19.5,
20.3); stayed outside 2.8 and 1.8 % (3.4, 2.5; communes 1.6). With against before: kingdoms 553
and 585 (514, 527); plundered 4.6 and 4.8 % (4.6, 4.9; Earth 4.8); under a large state against
another 4.8, 4.1 and 4.9, 4.3 % (4.5, 4.9 and 5.1, 4.5; Earth 5.2, 4.0); towns under a large
state 71.3 and 69.5 % (65.5, 68.0; Earth 65); a town leaves a large state 10.9 and 12.5 % (10.4,
10.6; Earth 11.3), one outside comes under one 29.2 and 27.1 % (23.2, 24.6; Earth 21.1), is
still outside 70.8 and 72.9 % (76.8, 75.4; Earth 83.8); kingdoms of 10 million and more grew
26.0 and 26.6 %, steady 38.3 and 41.4 %, lost a tenth to a half 15.8 and 13.6 %, a half to four
fifths 8.1 and 8.3 %, more 11.9 and 10.0 % (21.7, 43.5, 10.4, 18.0, 6.3 and 23.5, 38.5, 17.0,
12.2, 8.8; Earth 26.1, 46.1, 13.1, 6.5, 8.2); state doubled, halved 13.0, 12.6 and 13.4, 13.7 %;
courts lost 21.1 and 19.6 %; a capital that lost its court plundered 12.1 and 13.6 %, kept it
2.7 and 3.3 % (Earth 16.3, 4.3); unions breaking up 13.0 and 13.0 %; merged kingdoms standing
17.6 and 17.0, clients absorbed 10.2 and 10.2 a century (10.8, 6.2 and 11.8, 5.0); risings of
provinces 8.3 and 8.7 a century (2.5, 5.2); risings of clients 17.1 and 19.4 a century, 17.5 and
30.4 % won; leagues 39 and 34 with 23.9 and 24.4 % of the people (22, 17.2 and 21, 18.1); of the
plunder by a marching army 40 and 42 %, in unrest 35 and 31 %; a town's rule changes faith 3.7
and 4.0 % (3.4, 3.3); towns per 100,000 km2 unchanged. Pins, first world, year 3000: a river
land within 700 km united: 6 kingdoms against 20, none of its towns in such land against 46 %,
99 % under a large state against 61 %; a land within 700 km divided from 1500: 31 kingdoms
against 5, half its towns in a league's kingdom against none, 66 % under a large state against
all. Recommended: the river towns, kept once divided, at 80,000 people; the faith not read;
yielding on terms; clients in such land absorbed. Open: self-rule and division are still one
thing (Earth had communes in six cities in ten, also in large kingdoms); the river rule rests on
Europe; self-rule has no beginning and spreads too little; towns outside large states change
hands too much; provinces rise three times as often in the first world.

**2026-11-19:** disasters (LW-E3, [report](2026-11-19-disasters-for-the-living-world.md)):
floods, eruptions, earthquakes and sea waves are counted by what they did and placed by the
world's plates, volcanoes, large rivers and coasts; a seeded schedule on the reference world
gives Earth's counts per century scaled to its land.

**2026-11-19:** several races (LW-H0, [report](2026-11-19-several-races-in-one-history.md)):
shares of peoples per place and a ruling people per kingdom; with every trait at 1.0 the
reference history is reproduced; traits move their own figures but not all beyond chance, and
nothing-else-moves failed; a coalition forms against an aggressor; several peoples cost 2 to 4.5
times the time of a history.

**Evidence / reason to revisit**

[Survey](2026-11-10-vegetation-and-civilization-survey.md). [Open
decisions](2026-11-10-living-world-open-decisions.md). [Town
information](2026-11-10-settlement-gazetteer.md). [Realms first](2026-11-10-realms-first.md).
[Sites for defence](2026-11-11-sites-for-defence.md). [Wars and
unions](2026-11-11-wars-and-unions.md). [Troubles and falls](2026-11-11-troubles-and-falls.md).
[Towns that recover](2026-11-11-towns-that-recover.md). [Former
capitals](2026-11-11-former-capitals.md). [Steadier courts](2026-11-11-steadier-courts.md).
[Ruling houses](2026-11-11-ruling-houses.md). [House falls](2026-11-11-house-falls.md). [Costly
wars](2026-11-11-costly-wars.md). [Raids and strongholds](2026-11-11-raids-and-strongholds.md).
[Sited strongholds](2026-11-12-sited-strongholds.md). [Strongholds on local
ground](2026-11-12-strongholds-on-local-ground.md). [Strongholds at the
shore](2026-11-12-strongholds-at-the-shore.md). [The shore of local
maps](2026-11-12-the-shore-of-local-maps.md). [Strongholds below the
pass](2026-11-12-strongholds-below-the-pass.md). [Divides that are
passes](2026-11-12-divides-that-are-passes.md). [Capitals and
plunder](2026-11-13-capitals-and-plunder.md). [A conqueror moves
in](2026-11-13-a-conqueror-moves-in.md). [Small states and
pacts](2026-11-13-small-states-and-pacts.md). [Raids in a divided
world](2026-11-13-raids-in-a-divided-world.md). [Faith and
division](2026-11-13-faith-and-division.md). [Frontiers of faith and authored
situations](2026-11-13-frontiers-of-faith-and-authored-situations.md). [Kingdoms that
merge](2026-11-13-kingdoms-that-merge.md). [Annexation with a
reach](2026-11-14-annexation-with-a-reach.md). [Provinces that break
away](2026-11-18-provinces-that-break-away.md). [Clients that
rise](2026-11-18-clients-that-rise.md). [Kingdoms that
yield](2026-11-18-kingdoms-that-yield.md). [Self-rule untied from
faith](2026-11-18-self-rule-by-river-towns.md). [Planet-mesh
measurements](2026-11-10-civilization-on-the-planet-mesh.md). [Regional
measurements](2026-11-10-regional-units-and-local-detail.md),
[synthesis](2026-11-10-vegetation-and-civilization-synthesis.md) with six proposed ADRs. Next:
the owner's decision; relief and rivers sampled as world functions before terrain-aware
placement.

### D36 — shapes of planet relief: patches of Earth over the erosion's broad heights; erosion alone, a learned generator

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

[Stitched relief](2026-12-29-stitched-relief-on-the-whole-planet.md),
[long erosion](2026-12-29-relief-look-comes-from-the-long-erosion.md),
[regional levels read from Earth](2026-12-29-regional-levels-read-from-earth.md),
[Terrain Diffusion trial](2026-12-29-terrain-diffusion-trial.md). It becomes the only relief
once the data of its regional levels can be handed over.

## Known chronology traps

- The 2026-09-04 systems review predates SciPy and Rasterio adoption. Their current
  runtime uses do not imply that the older RBF/Poisson or climate proposals shipped.
- The source-only 2026-09-24 evolution review predates the executed reference report
  from that date. Landlab has been exercised in an isolated environment; its output
  still has unaccepted quality and it is not part of normal application generation.
- World-to-metric extraction, geological landform transfer and shared crest handling
  were added after WC0/WC1's original reports. Read current status before interpreting
  an old report's remaining-work list.
- An old report's "next experiment" records its historical recommendation. The
  current plan supersedes execution order without rewriting those results.
- A component import, compatible wheel or upstream example is not a completed local
  simulation, licensing approval for a bundled stack, or acceptance of a product.

Use [all dated reports](README.md) for full evidence, [T01-T17](terrain-method-decisions.md)
for failures and replacements, [status](status.md) for current capabilities,
[ADRs](../adr/README.md) for accepted contracts and [the file inventory](../FILE_INDEX.md)
when locating a document by filename. No new scientific experiment ran for this catalog.
