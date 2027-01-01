# Decisions: The retired local generator

## D03 — coordinate-addressed noise and geological landform blending

**Disposition and conclusion**

**Used:** deterministic initial fields and explicit plain/hill/plateau/mountain controls. Shared
coverage replaced inward background seams; noise and province age are not geological history.
M1's context consumer changes coastal distance only.

**Evidence / reason to revisit**

Stable bands,
guidance, [T15 and rejected
kernel](#t15---use-inward-region-fades-as-a-complete-geological-partition).
Improve morphology after integrated evidence in **M5**.

## D04 — line-owned profiles, shape-preserving interpolation, distance-based crest shares

**Disposition and conclusion**

**Used:** explicit peak/pass/floor control and compatible absolute-ridge contacts. Independent
rounding and ordinary target averaging failed. Conflicting contacts/ambiguous loops are rejected
inputs, not a solved automatic ridge graph.

**Evidence / reason to revisit**

Profiles,
[T16/T17](#t16---use-proximity-alone-to-own-connected-ridge-profiles),
crest evidence. Preserve current intent in **M3**; new
handles/spurs/tangents wait for **M5** needs.

## D05 — local RBF, screened Poisson/biharmonic, ANUDEM-style conditioning

**Disposition and conclusion**

**Candidate replacements**, not adopted by SciPy's presence. Could connect curves/slopes and
roughness, but boundary conditions, inequalities, convergence and halos need comparison. T07's
executed constrained-network fit is a different, limited experiment.

**Evidence / reason to revisit**

Surface alternatives,
[T07](#t07---fit-a-downhill-network-into-a-fixed-raster-under-native-caps).
Revisit for a measured integrated constraint/composition failure in **M5**, or a specific M1-M4
blocker.

## D06 — Priority-Flood, convergent flat routing, selective breaching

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

Algorithms, [straight
display lines](../research/regional-maps/2026-10-12-straight-display-lines.md), flat
routing,
depressions. **M3/M5:** choose from
classified failures with fixed basin semantics.

## D07 — MFD, D8, D-infinity, Strahler order and channel density

**Disposition and conclusion**

**Used** MFD contributing area plus D8 topology. **Rejected trials:** full MFD terrain
substitution, flow-only shoulders and order/density as the main realism fix. D-infinity is a
directional comparator, not a physical channel shape.

**Evidence / reason to revisit**

[T01/T02](#t01---replace-d8-valley-shoulders-with-flow-signals),
connected review. **M3/M5:** compare final-ground
flow and spatial catchment coverage; do not improve a score by hiding channels.

## D08 — shared path/ground meshes, constrained networks, analytic valleys and bounds

**Disposition and conclusion**

**Experimental / failed controls retained:** T06-T12 improved capture, heads/mouths and local
banks, but raster delivery and wider/fixed controls remain unaccepted. A passing isolated patch
is not an accepted world solver.

**Evidence / reason to revisit**

[T06-T12](#t06---deform-paths-and-ground-together-on-a-bounded-mesh),
held-out limitations. **M5**, unless the integrated
experiment isolates this as its blocker; retain hard targets and budgets.

## D09 — bilinear delivery, drainage-aligned triangles, generic quadratic/cubic splines, prepared feature snapshots

**Disposition and conclusion**

**Used** Float32 DEM authority. **Rejected trials:** diagonal bilinear channel humps and generic
spline replacements with capture/bound failures. Triangle controls and analytic prepared
snapshots are **experimental**, not new product authority or independently generated detail.

**Evidence / reason to revisit**

[T04/T05](#t04---evolve-a-landscape-then-deliver-its-d8-nodes-bilinearly),
[T13](#t13---preserve-features-instead-of-reconstructing-them-from-nodes),
snapshot evidence. **M5:** isolate delivery failure;
new authority needs an ADR and all consumers.

## D10 — GRASS and Whitebox hydrology comparisons

**Disposition and conclusion**

**External reference candidates**, not application engines. Pin the exact component/version; GIS
installation and license/distribution boundaries differ. A useful algorithm does not justify
adopting an entire product family.

**Evidence / reason to revisit**

Tool review, [systems
review](../research/engineering/2026-09-04-technology-and-world-systems.md#hydrology-and-landscape-processes),
[reference dependencies](../DEPENDENCIES.md). Revisit for
one independent **M5** fixture or an identified algorithm gap.

## T01 - Replace D8 valley shoulders with flow signals

**Tried:** fully flow-connected D8 shoulders and full MFD replacement. The
algorithm report records retained D8 gaps
for the former and worse finished-surface drainage diagnostics for the latter.

**Why / boundary:** a better accumulation signal did not establish a connected
continuous valley. This evidence rejects those replacements, not MFD accumulation
as a hydrological tool. A small, major-trunk-gated MFD correction was retained.

**Replacement / revisit:** construct shared bed, bank and junction geometry (B/R48),
using accumulation as an input. Compare contributing-area accuracy separately from
surface capture; merely increasing the MFD blend is not the next experiment.

## T02 - Use stream order or lower density as the main quality fix

**Tried:** direct Horton-Strahler width and 3%/1% depth adjustments in the
algorithm report. Width violated the
synthetic downstream-width invariant; depth increased coarse diagnostic fill on
Tharkeniss. A later default density of 0.75 failed the existing shoulder-width
control in the connected-review batch.

**Why / boundary:** topology alone is not a material/confinement/flow model;
changing initiation also changes actual incision. Fewer visible lines cannot
establish better ground. These results do not reject authored density controls.

**Retained:** order as a descriptor, explicit density with default 1.0, connected
scale-aware inspection. **Replacement:** discharge, material and confinement for
width; recharge/transmissivity as a separate drainage-density hypothesis (R18/R24).
Revisit against the original invariants plus complete-network coverage and actual
terrain, rather than accepting a less crowded screenshot.

## T03 - Preserve parent means with bilinear bubble detail

The parent-cell experiment preserved nodes,
bilinear boundaries and cell means to Float32 rounding, with exact same-density
overlaps. It nevertheless lost source structure, moved authored heights by up to
29.161 m, changed shared samples across densities and worsened eight sampled
channel edges. Rejected for runtime use.

**Why / boundary:** preserving statistics relative to a bilinear reconstruction
was not preservation of the actual authored field or inherited hydrology.
**Retained:** explicit restriction tests, immutable-parent identity and overlap
controls. **Replacement / revisit:** condition on accepted parent landforms,
constraints and boundary flux; preserve supported structure through a deterministic
reconstruction and test coarse-scale agreement and channels together (D/R34/LE6).
The implemented residual-detail tools remain experimental, not accepted history replay.

## T04 - Evolve a landscape, then deliver its D8 nodes bilinearly

The first history comparison completed
22 cases and demonstrated useful chronology, uplift and resistance response.
Endpoint-descending diagonal channels still had internal rises of 37.51-45.48 m
in the 625 m examples; a 312.5 m case retained a 24.64 m rise. Cardinal controls
were clean. A 156.25 m, 197,505-node run stopped at the 60 s solver budget and
has no accepted final state.

**Why / boundary:** delivered interpolation and grid-direction sensitivity remain
problems even when solver controls pass. Float32 rounding was much smaller than
these rises. The budget stop is a cost observation, not proof the physical model
is wrong or that additional resolution would pass.

**Retained:** isolated Landlab reference, chronological forcing, analytic tests,
material accounting and complete/incomplete publication. **Replacement / revisit:**
co-evolving terrain/network plus hydrologically supported reconstruction; separate
process scale from export resolution. Revisit on fixed quality/cost gates. Do not
respond only by globally refining the grid or raising the runtime ceiling.

## T05 - Require routing diagonals in a triangle reconstruction

The frozen comparison retained all
1,183 full routes across 22 states. All 1,030 nodally nonascending routes had zero
sampled ascent at 100 m and 25 m station spacing. The 153 routes with nodal climbs
remained unresolved. This uses saved Float64-snapshot routing, not the first
history report's rerouted delivery graph; those totals are not a direct before/after.

**Why not adopted:** unchanged D8 directions, slope creases, off-grid target errors
and reconstruction-volume changes. Exact nodes are insufficient to preserve a
continuous authored height field. **Retained:** numerical control and full-route
accounting. **Replacement / revisit:** shared physical valley geometry with explicit
hard-target evaluation and a separate composition-volume ledger (B/R32/R48).

## T06 - Deform paths and ground together on a bounded mesh

The physical-path comparison retained all
1,183 routes without new uphill routes and reduced D8-aligned length to 56.99%.
All 22 cases failed sampled no-fill admission; 17 exceeded the diagnostic 30 m cut
limit. That limit was not the later native regional-cap implementation. Spacing
changes also moved many receivers/outlets at shared physical locations.

**Why / boundary:** geometry improvement required inadmissible surface changes;
native authoring/divide acceptance was not established. Long straight pieces and
creases remained. **Retained:** coupled geometry and receiver/outlet diagnostics.
**Replacement / revisit:** constrained construction before freezing the surface,
with generated relief distinguished from authored hard targets. Preserve this
fixed-state comparison rather than relabeling its cuts as geological erosion.

## T07 - Fit a downhill network into a fixed raster under native caps

The network-led fit preserved native
cut/no-fill bounds, protected heights and divide, and removed 34.7356 m of sampled
network ascent. Independent routing on a common 125 m grid still found 16 interior
sinks at 500 m process spacing and 19 at 250 m; zero of four heads reached their
intended mouths. The source had zero interior sinks.

**Why / boundary:** a descending guide is not necessarily a transverse minimum,
nor a connected valley that surrounding water reaches. More samples on that guide
cannot by themselves address the missing surface geometry. An ambiguous L1 fit
was replaced by a unique quadratic objective; fixing optimization ambiguity did
not fix capture.

**Replacement / revisit:** river-aligned cross-sections, confluences and coastal
transitions, checked in both the local field and delivered raster. Keep this hard
fixture as a control; use a separately identified fresh-construction case to test
movable automatic guides. Native limits are not silently widened (B/R48).

## T08 - Add bank endpoint inequalities to the fixed surface

The bank experiment added 525 physical
probes, nearest-reach junction ownership and a sea-level mouth taper. All endpoint
checks passed in feasible 500/250 m cases, but 255/273 inward cross-sections still
climbed and no head reached its mouth. Sinks changed from 16 to 15 at 500 m and
19 to 30 at 250 m. At 1,000 m, six bank pairs were locally infeasible under the
conservative bounds. A separate pinned-bed conflict had a verified shortfall.

**Why / boundary:** bank endpoint drops do not constrain the intervening surface.
The report's limited bilinear-cell argument explains a representation restriction
for exact straight oblique minima; it does not prove that rasters or other valley
representations cannot work. Conservative incident-cell bounds can over-restrict a
candidate; local infeasibility is not geological impossibility.

**Assumptions corrected:** constant positive bank drop at a zero-height mouth
contradicted the no-fill/nonnegative constraints; tapering removed that conflict.
Junction probes needed ownership by the nearest network reach. A solver returning
invalid ground is an execution failure, not evidence that authored inputs conflict.

**Retained / replacement:** keep conflict diagnostics and the manufactured positive
control. Stop expanding endpoint inequalities as the main strategy. Test connected
local patches, then bounded alternate representation if delivery itself remains
the blocker. An open-draining control still needs four captured heads and zero new
sinks; groundwater is not an exemption for this fixture.

## T09 - Construct connected local valleys then deliver a raster

**Tried:** analytic rounded valley unions, explicit coastal transitions and compact
hard-height support, followed by bounded Float32 raster projection. The
report keeps the fixed/native control and
a separately declared 600 m / 120 km3 fresh-construction envelope. The same guides
are retained; automatic relocation and history evolution are not yet tested.

**Measured:** fresh local routing on the common 125 m grid captures 4/4 heads with
zero interior sinks. At 250 m, raster delivery captures 3/4 with one sink; at
500/1,000 m it captures none. Fixed/native quality remains rejected. One fresh
local guide route, 29/525 inward sections and six bank endpoints still fail, so
successful capture does not accept the complete local field. Removing only the
mouth transition changes fresh local capture to 0/4 with four sinks. Repeat and
quarter-turn checks pass; no general-angle or world-scale result is claimed.

**Why / boundary:** coastal approach geometry affects actual capture. The remaining
250 m raster blockage is near a hard-height correction of up to 121.756 m; the
local field routes around that neighbourhood. This diagnoses a layout/support/
delivery interaction, not proof that the hard target is impossible or rasters are
unsuitable. Uniform refinement does not resolve the coarse failures by itself.

**Failed assumptions corrected:** node cut bounds allowed 376/262/210 inter-node
violations of a nonlinear fresh cap. Conservative incident-cell bounds remove
them without increasing budgets. Computing pin corrections from an unclipped
proposal also falsely rejected a feasible case; use the admitted field as the
base. Regression controls and hard-admission checks cover both errors. Genuine
constraint conflicts and unsupported overlapping pin cells remain explicit.

**Retained / replacement:** retain analytic sections, shared junctions, the
coastal transition, separate composition accounting and local/delivery diagnostics.
Keep production rejection. Next compare hard-target-aware layout and bounded
automatic guide movement, then one local reconstruction if delivery still blocks
quality. Preserve the fixed control, hard targets, coast/divide and declared
envelopes. Require guide/bank/capture acceptance on actual delivery before coupling
history, expanding the cohort or adopting LE3/WC2. Groundwater cannot hide this
open-drainage failure.

## T10 - Move automatic guides around hard height targets

**Tried:** explicitly automatic-edge relocation within a 1,500 m corridor, with
1,000 m pin clearance and at most 25% reach-length growth. The
report preserves every original vertex,
head, junction, mouth and reach ownership, the same broad source, all hard targets
and the previous fresh envelope. Fixed/native controls are rerun unchanged.

**Measured:** an 800 m detour changes 250 m raster capture from 3/4 to 4/4, interior
sinks from one to zero, unresolved guide routes from one to zero and interior
samples missing the coast from 1,115 to zero. Repeat and quarter-turn checks pass.
All hard-input gates remain intact. Local banks still have 21/575 inward failures;
the raster has 222/575, and coarser delivery still fails. The control's 525 bank
probes and candidate's 575 are different denominators, not matched-pair counts.

**Why / boundary:** a generated guide need not intersect the neighbourhood used
to represent a genuine height target. The correction remains large (126.313 m at
250 m), but the relocated channel avoids it. No target was lowered, and no river
outlet was dropped. Four-head capture and coast coverage do not establish bank
shape, prescribed basin areas or realism on unseen landscapes.

**Rejected alternatives:** a sine-squared candidate family could not clear the
pin within the same corridor; this was search exhaustion, not global infeasibility.
A sampled-envelope bed lift worsened local inward failures from 21 to 25 despite
fewer endpoint errors. It is not retained. The dated report preserves these
exploratory observations separately from the controlled final cohort.

**Retained / replacement:** retain bounded automatic placement and original-route
matching. Finish bank construction at heads/junctions/cap transitions; compare a
bounded channel-conforming reconstruction only after separating local shape from
delivery loss. Keep coarse failures and native-control rejection visible. Require
complete bank/guide/capture and held-out evidence before adopting this replacement
for default generation. M3-M4 can integrate the existing history reference
experimentally; this result does not justify a whole backend rewrite.

## T11 - Construct head and mouth sections before raster delivery

**Tried:** a cap-aware generated head adjustment ending at its first confluence,
perpendicular mouth sections and an explicit inland outlet wedge. The
report keeps the same 575 bank pairs,
60.732 km graph, source, hard heights and 600 m / 120 km3 fresh envelope.

**Measured:** ordinary local inward/endpoint failures change from 21/5 to 0/0.
An added <=2.5 m bank check also passes the existing 1 cm tolerance; maximum local
rise is 0.006195 m. Local capture and the 250 m raster capture remain 4/4, with zero
sinks. All hard-input gates pass. Raster banks still fail: at 250 m, 217/575
ordinary and 241/575 dense inward sections, plus five endpoints. Coarser raster
capture remains zero. Twelve control cases retain their previous numeric hashes.

**Why / boundary:** the source-minus-cut floor tilted one clipped head bank
uphill; the coastal-plane taper tilted oblique sections away from the channel.
Changing the generated profile/section geometry fixes those local cases without
moving a hard target. Raster delivery still combines conservative cap projection
and interpolation loss. Sampled success is not a continuous or world-scale proof.

**Rejected alternatives:** local radial-envelope lifts remove the main head
failure but create new bend defects. A whole-tributary cubic taper passes 25 m
stations but fails three sections when sampled more densely. Quintic and
straight-tail-only tapers also leave defects. A linear taper adds constant grade
without the cubic's steeper middle. The first perpendicular-mouth trial left an
outlet-plane edge defect; preserving relief in the inland wedge removes it. Do
not restore any of these recipes as hidden fallbacks or loosen the dense check.

**Retained / replacement:** retain the local head/mouth component, matched bank
profiles, dense guard and original capture controls. T12 now isolates and reduces
cap-projection loss while preserving whole-cell protection. T13 subsequently
isolates representation loss and prioritizes a feature-preserving query boundary.
Keep production rejection until complete delivered bank/guide/capture, held-out
and broader orientation gates pass. No history, groundwater or product engine
was added by this experiment.

## T12 - Protect cell interiors with tighter delivery capacities

**Tried:** one-sided curvature allowances for the smooth rectangular-divide cap,
with constant whole-cell protection where subtracting the allowance would create
negative capacities. The report derives
the bilinear interior bound and retains the same graph, local field, 575 bank
pairs, hard targets and fresh budgets. Five separate rectangle controls exercise
unaligned corners, a thin footprint and domain boundaries.

**Measured:** worst 250 m dense bank rise falls from 54.062 to 0.316 m; ordinary /
dense failures from 217/241 to 214/238, endpoints from five to two. Capture remains
4/4, with zero sinks and descending guides. Hard-input and cap checks pass;
repeat and quarter-turn delivery match exactly. The maximum envelope correction
falls from 93.045 to 18.175 m, but the hard-height correction remains 118.714 m.
Coarse routing and complete delivered bank quality remain rejected.

**Why / boundary:** the incident-cell minimum safely overprotected large areas.
A second-order interpolation allowance removes the large artificial head rise.
Bilinear sampling still displaces many bank minima, so smaller error amplitude
is insufficient. The proof covers this cap and bilinear field, not arbitrary
geometry, another interpolator, a native-limit policy or a new landscape.

**Rejected alternatives:** nodal caps alone violate the interior limit. Clipping
negative curvature-adjusted capacities also breaks the bound beside a quadratic
zero; valid nodes do not prove valid cells. The regression retains that explicit
counterexample. Omitting cap or hard-height projection is not a delivery option.

**Retained / replacement:** retain the tighter capacities and matched evidence.
T13 supplies representation evidence before the proposed large bilinear bank
solve: analytic alignment changes bank quality at similar height error, and
preserved features retain the local field through reopening. Keep local
feasibility checks and defer larger solves until their cell layout can represent
the requirements. Establish a new interior bound for any changed interpolator.
Complete delivered and held-out acceptance still precedes normal generation,
history coupling or LE3/WC2.

## T13 - Preserve features instead of reconstructing them from nodes

**Tried:** seven analytic valley orientations, bounded single-cell bank feasibility,
quadratic/cubic interpolation of the current network, and trusted numeric storage
of prepared valley fields. The report
records exact settings, sources, hashes and short timings. These are exploratory
ignored scripts; no supported benchmark API or product reader was added.

**Measured:** world-bilinear analytic sampling fails 114/238 profiles, while a
river-aligned strip fails none at similar maximum height error. On the network,
quadratic interpolation reduces dense failures from 238 to 25 but raises the
worst excursion from 0.316 to 5.195 m and loses all four outlets. Cubic and
bounded hard-pin variants also fail. Prepared-field saving/reopening exactly
preserves all 575 profiles, common Float32 heights and sampled quality gates at
three background spacings plus a quarter turn. Bilinear delivery after reopening
restores 267 / 251 / 238 / 238 failures.

**Why / boundary:** scalar height accuracy does not determine whether the intended
bed remains a transverse minimum. Higher-order interpolation can overshoot and
move extrema; restoring sampled caps and pins does not restore capture. The
one-cell witness supports the existing limited bilinear restriction, not global
infeasibility. Roundtrip equality preserves an already passing local fixture;
it is not unseen-landscape, safe-reader, tile/LOD or continuous-field acceptance.

**Disposition / replacement:** reject the tested generic spline substitutions.
The guarded snapshot follow-up now
retains geometry and background parameters in a formal benchmark artifact, with
complete network reopening, deterministic identity and bounded validation. All
575 dense profiles and original metrics remain exact; query order, batches and
same-field tile/halo agreement pass. A returned-metadata ownership issue was
fixed and covered by a regression. Keep held-out geometry, irregular mouths and
real parent/detail filtering as the next gates. These overlap results do not
certify newly generated detail or replace raster authority. Prefer local analytic
patches, with channel-aligned strips or constrained triangles as measured
fallbacks. Defer the full bilinear solve behind representability checks. Current
Float32 DEM authority remains in force; any richer source requires an ADR and
coherent schema/consumer changes. Keep history and world integration gated.
Consult the user before longer tests; the completed probes took 0.855 / 20.625 s.

### T13 follow-up: wider geometry and product priority

The world-to-terrain report records a
12.07 s exploratory probe of four modified layouts. Capture, hard controls and
bounds passed; 1–4 inward sections failed per case, with 0.106–0.606 m excursions
and no endpoint failures. The cause of each small excursion remains unisolated.
This is evidence against general acceptance of the current patch family, not
proof that the underlying feature is impossible. Retain analytic patches with
aligned strips or constrained triangles as fallback candidates.

The user chose a usable world-to-terrain workflow next. Further small bank tuning
is deferred behind major features; it remains required when adopting the new
construction model. The handoff uses the existing terrain engine and preserves
the Float32 authority contract.

## T14 - Treat semantic continent pieces as separate physical terrain

The world handoff report records a
projection-centre change caused solely by splitting identical physical land
into unequal ownership pieces. Separate selection would additionally make an
internal border a coastline. Dissolve connected physical land before both
projection-centre selection and terrain generation. Exact mask and Float32
equality now guard equivalent ownership partitions.

Source offsets are a distinct cause: matching native border curves displaced
by 0.0015-0.0101 map units retained false coastal grooves even after connected
components were selected. Confirmed source repairs remove those slivers.
Globally buffering or closing every narrow water gap was rejected because it
would alter genuine straits. The native export API was unavailable; a precise
SVG segment correction preserved all other imported features. Private source
repair is not an automatic importer heuristic or a new erosion model.

The same batch replaced a false continental-area subtraction check with direct
MultiPolygon topology validation; its 0.05078125 m² roundoff was not overlap.
Retain these workflow fixes while keeping regional projection support and
physical generation acceptance as separate next gates.

## T15 - Use inward region fades as a complete geological partition

The landform transfer report records
a 5.088 s public paired build with the same world, coast and mask. Explicit controls
reach the terrain and preserve nested overrides, but visible polygon-shaped rims
remain. Every inward weight reaches zero at a shared recipe boundary, exposing
the generic background; equal settings avoid this after dissolving.

The replacement comparison now separates
coverage fades from neighboring-recipe weights. Its flat plain/plateau seam changes
from 4,000 m background to 1,225 m between 250/2,200 m recipes; the transect is
monotone and remains inside their height envelope. Blank holes and established
enclave interiors are retained. Accept this composition fix, not general realism.

A normalized signed-distance-only probe gave 513.514 m in an established 250 m
enclave, because the parent's wider support retained weight. Reject that variant;
the implemented core term suppresses outside recipes in established interiors.
Slope bounds, thin-region feedback and connected terrain structure remain open.
Scientific cut-limit support changes the range/lowland fixture to @2; @1 physical
bank results stay historical. Calibrated forcing and aging remain separate.

The full-suite follow-up records a mixed drainage result on regional seed 42:
mean cardinal excursion increases from 0.165912 to 0.237557 m with the changed
river population, while the worst all-direction excursion falls from 55.721313
to 48.008911 m. The old 70% relative floor-improvement check fails; the current
empirical envelope requires a two-thirds reduction plus a 0.25 m absolute mean
ceiling. This is an explicit threshold revision, not a repaired floor algorithm.
A smooth-core-union trial still misses the original ratio and is not adopted.
The isolated diagonal correction's aggregate ratio also misses its old target
(0.402153 versus 0.4), but its affected diagonal population improves by 75.17%
while cardinal channels are exactly unchanged. Apply that stage's existing 60%
reduction gate to diagonals, with unchanged counts/cardinals and combined-mean
improvement required. This scopes the empirical gate; it is not a runtime repair.
Preserve all hard physical/canonical gates and the unresolved drainage-quality
status; do not report a complete realism gain from smoother regional borders.

Triangulation and implicit category/age conversion were rejected design shortcuts,
not executed failed experiments. Triangulation would introduce artificial fade
edges under the current rule; age conversion would invent unreviewed coefficients.

## T16 - Use proximity alone to own connected ridge profiles

Point-derived profiles remain useful, but absolute points can affect multiple
nearby lines and relative points detach on an ambiguous nearest match. This is
an ownership limitation for deliberate peak/pass/spur control, not a failed
physical model. Line-owned profiles
now provide explicit ownership and reuse the existing shape-preserving curve.
A replacement noise carrier was considered but not executed or adopted.

The public connected example exposes a remaining composition limit: its requested
2,800/1,400/2,400 m crest controls deliver about 2,482/1,429/2,173 m after other
line influences combine, although isolated-line controls meet their targets.
Do not treat ownership as exact network junction solving. Shared junction
constraints and generated branching were left open at that checkpoint; no acceptance
threshold was relaxed. T17 below implements the next absolute-ridge slice; the
river/history gates remain open.

## T17 - Blend ridge targets and round connected lines independently

Gaussian ridge-target averaging shifted authored crests by up to 244.800 m in
the bounded scale comparison. Independent smoothing moved a main ridge 75 km
away from an attached branch at a corner. The
shared-crest follow-up replaces target averaging
with stable distance-based crest ownership and preserves exact authored contacts
through smoothing. Tested control errors and that contact gap fall to zero.

Retain the limited scope: explicit absolute ridges only. Conflicting contact
heights and ambiguous loops/shared spans are rejected; no snapping, automatic
graph editing or branch generation is implied. Valleys and hard points keep
later authority, and broad smooth shoulders/sharp junction turns remain visible.

## T18 - Take extrema from the nearest four context-distance cones

The first M1 transfer bounded a query by taking the maximum lower cone and minimum
upper cone from the four active support vertices. Each interval was conservative,
but changing the bilinear stencil could abruptly replace the winning vertex. A
public vertical-edge probe only `0.000002 km` wide produced a
`16.078688316394533 km` upper-bound jump. The bound was valid and unsuitable as a
continuous terrain input.

The accepted replacement convex-combines the four valid per-vertex intervals with
the same nonnegative bilinear weights used for continuous context fields. At the
geographic-to-support step each source node contributes lower
`shore - source_error - distance` and upper `shore + distance`; at metric queries
the retained node's lower/upper interval replaces that source form. Clamp the
weighted lower bound to zero. A departing vertex's weight reaches zero at a cell
edge, so adjacent stencils meet continuously while the convex combination retains
conservative validity. The corrected edge probe differs by only
`0.000002333701814904998 km`.

The intervals can be slightly wider than pointwise extrema. Keep exact projected
vector distance and use `min(vector distance, context upper bound)` for the coastal
terrain consumer. Do not use the lower bound as a height driver: that would create
a false zero-height strip near coarse support. Revisit only if tighter continuous
bounds have a measured terrain benefit and preserve the same proof, edge continuity
and source-coast zero behavior. See the
M1 report.
