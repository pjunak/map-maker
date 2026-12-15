# Terrain method decisions and failed experiments

The local composed generator was retired by [ADR-0179](../adr/0179-retire-the-local-composed-generator.md); its rows are kept here as a record.

Updated 2026-12-13 through T55 moisture diffusion and T54 graded flooding.
Earlier work includes T53 prominence strips and the refitted forcing proxy, T52 a 900k
trial mesh, T51 margins selected by a subduction test, T50 a scalar rock fabric and T49 the
margin crest lowered or re-rocked alone (none adopted); before that T48 measures of the veins
the eye sees (none adopted), T47
strips read on a 225k ground or scored from the forcing (a pre-screen only) and T46 the
collision highland's side at one half and a lift scaled by its target (not adopted);
before that T45 a floor at the planet's course line in a tile's erosion (not
adopted); before that T44 the leading gate bridged or smoothed further, the crest's
volume shared by stretch length and a share of the late lift tied to the ranges (none
adopted); before that T41 shelf seas by a rule per node, by shelf length by coast class
and by a flat chance per basin (none adopted), and T39 a margin crest at a set
distance inland and a late lift tied to the ranges, and T37 lake rules for windows whose rim cuts a parent lake (the
parent's level within its outline was adopted instead).
This is the living record of
material generation approaches that were rejected, constrained or retained only
as references. A failed method does not remove its desired feature from the plan.
The [strategy](../strategy/README.md) owns execution order; dated reports own the
original measurements, source identities, commands and validation boundaries.
The [decision catalog](decision-catalog.md) indexes used, deferred and untested
method families. M1-M4 integration now precedes further isolated refinement;
T entries preserve failure evidence and the requirements for adopting a replacement.
Supporting sampling/convergence and performance rejections remain indexed in
[research status](status.md), including the slower
[coast-index candidate](2026-09-05-selective-terrain-sampling.md). This register
concentrates on methods that change the generation-quality decision.
The [groundwater and architecture reassessment](2026-09-25-groundwater-and-terrain-architecture.md)
explains the replacement proposals. Groundwater, karst and lateral erosion remain
untested here; T09-T13 measure valley construction, automatic placement, bounded
raster delivery and exploratory feature preservation.

## How to maintain this record

For each substantive numerical experiment, update this register, its dated report,
the affected [catalog decision](decision-catalog.md), [status](status.md) and
[TODO](../../TODO.md) checkpoint together using the main plan's update checklist.
Record the hypothesis, unchanged control, input roles, measured outcome, diagnosed
cause versus unresolved explanation, reusable work, disposition and revisit gate.
Keep stable IDs below. Add later evidence to the disposition; never rewrite a
historical report to imply a failed candidate was accepted.

Distinguish unsupported input, a proven constraint conflict, solver failure,
budget exhaustion and a completed candidate failing quality. Only a verified
conflict witness establishes infeasibility. Tests passing means the experiment
behaves as specified, not that its terrain is realistic. New methods need new
identities and prospective gates; a changed fixture is not a repair of an old result.

## T01 - Replace D8 valley shoulders with flow signals

**Tried:** fully flow-connected D8 shoulders and full MFD replacement. The
[algorithm report](2026-09-03-terrain-algorithm-options.md) records retained D8 gaps
for the former and worse finished-surface drainage diagnostics for the latter.

**Why / boundary:** a better accumulation signal did not establish a connected
continuous valley. This evidence rejects those replacements, not MFD accumulation
as a hydrological tool. A small, major-trunk-gated MFD correction was retained.

**Replacement / revisit:** construct shared bed, bank and junction geometry (B/R48),
using accumulation as an input. Compare contributing-area accuracy separately from
surface capture; merely increasing the MFD blend is not the next experiment.

## T02 - Use stream order or lower density as the main quality fix

**Tried:** direct Horton-Strahler width and 3%/1% depth adjustments in the
[algorithm report](2026-09-03-terrain-algorithm-options.md). Width violated the
synthetic downstream-width invariant; depth increased coarse diagnostic fill on
Tharkeniss. A later default density of 0.75 failed the existing shoulder-width
control in the [connected-review batch](2026-09-24-connected-drainage-review.md).

**Why / boundary:** topology alone is not a material/confinement/flow model;
changing initiation also changes actual incision. Fewer visible lines cannot
establish better ground. These results do not reject authored density controls.

**Retained:** order as a descriptor, explicit density with default 1.0, connected
scale-aware inspection. **Replacement:** discharge, material and confinement for
width; recharge/transmissivity as a separate drainage-density hypothesis (R18/R24).
Revisit against the original invariants plus complete-network coverage and actual
terrain, rather than accepting a less crowded screenshot.

## T03 - Preserve parent means with bilinear bubble detail

The [parent-cell experiment](2026-09-23-parent-cell-preservation.md) preserved nodes,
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

The [first history comparison](2026-09-24-landscape-evolution-reference.md) completed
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

The [frozen comparison](2026-09-24-frozen-channel-reconstruction.md) retained all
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

The [physical-path comparison](2026-09-25-physical-channel-paths.md) retained all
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

The [network-led fit](2026-09-25-constrained-network-surface.md) preserved native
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

The [bank experiment](2026-09-25-valley-bank-feasibility.md) added 525 physical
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
[report](2026-09-26-connected-valley-patches.md) keeps the fixed/native control and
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
[report](2026-09-26-hard-target-valley-layout.md) preserves every original vertex,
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
[report](2026-09-26-valley-heads-and-mouths.md) keeps the same 575 bank pairs,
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
negative capacities. The [report](2026-09-27-cell-safe-terrain-delivery.md) derives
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
of prepared valley fields. The [report](2026-09-27-feature-preserving-terrain-delivery.md)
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
The [guarded snapshot follow-up](2026-09-27-prepared-feature-snapshots.md) now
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

The [world-to-terrain report](2026-09-27-world-to-terrain-workflow.md) records a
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

The [world handoff report](2026-09-27-world-to-terrain-workflow.md) records a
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

The [landform transfer report](2026-09-27-geological-landform-guidance.md) records
a 5.088 s public paired build with the same world, coast and mask. Explicit controls
reach the terrain and preserve nested overrides, but visible polygon-shaped rims
remain. Every inward weight reaches zero at a shared recipe boundary, exposing
the generic background; equal settings avoid this after dissolving.

The [replacement comparison](2026-09-27-shared-landform-blending.md) now separates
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
physical model. [Line-owned profiles](2026-09-27-line-owned-terrain-profiles.md)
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
[shared-crest follow-up](2026-09-27-shared-ridge-crests.md) replaces target averaging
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
[M1 report](2026-09-28-context-bound-rough-terrain.md).

## T19 - Find ice extent as a fixed point of balance flux and a plastic profile

**Hypothesis.** Ice lies where accumulation routed down its surface outlasts melt,
on Nye's perfectly plastic profile from the resulting margin; iterating the two
reaches a self-consistent extent without time stepping.

**Control and inputs.** Aethelara 800k nodes, the planet's climate and relief, the
same mass balance later adopted (Ohmura melt, lapse, drying, albedo share).

**Outcome.** No fixed point. About 345 margin nodes flipped every iteration as
routing changed with the surface. A monotone growth phase settled after 95
iterations at 8,164 nodes; trimming unsupported nodes then removed 587, 364, 172,
107, 77, 62, 46, 43, 41 and 35 nodes in turn without stopping.

**Diagnosed cause.** Extent is binary while flux, surface and routing respond
continuously: removing a margin node lowers its neighbours' plastic surface and
their balance, which unsupports the next ring.

**Disposition.** Replaced by shallow-ice time stepping, which converges by time
([ADR-0093](../adr/0093-ice-sheets-from-mass-balance-and-shallow-ice-flow.md),
[report](2026-10-13-ice-sheets.md)). Revisit only for a steady-state solver with a
continuous margin (for example a level set) that is cheaper than time stepping.

## T20 - Straighten regional rivers in routing, over display detail or by a plain warp

**Hypothesis.** Level-1 windows drew big rivers as long straight runs with
right-angle junctions because of how they are routed, so routing changes or
routing over the display relief would bend them.

**Control and inputs.** Aethelara `planet-3200k-v30`, 56.869° E 30.703° N, a 250 km
level-1 window of 1,024 pixels (488 m) and a 20 km level-3 window; every
`grid_flow` input captured from the unchanged window. Measure: the share of the
cells of rivers over 2,000 km² in runs of ten or more identical D8 steps.

**Outcome.**
- Flat resolution (Barnes et al. 2014: towards the outlet, away from the shore)
  across filled depressions: 0.15 to 0.19 at level 1, 0.07 to 0.20 at level 3,
  with 45° and 0° lines and parallel channels across flats. Fill cells with an
  exactly level neighbour were 21 river cells at level 1 and none at level 3.
- Routing over the display relief before carving: 0.15 to 0.08, but filled
  ground rose from 1 % to 11 % of the land, small rivers changed course and a
  deep tile valley kept a straight 40-pixel tributary.
- A plain domain warp of the tile relief (`displace`, rotated octaves from 20 km):
  0.156 to 0.128 at steepness 0.08; at 0.15 (0.102) its Jacobian fell to zero,
  so it folds the relief.

**Diagnosed cause.** Fill depth along the straight runs is 0. Rivers follow valleys
of the triangle-linear tile relief, straight between nodes and along straight
12-30 km planet river segments the tiles inherit; 72 % of the run cells lie on
creases and 23 % on planar facets. Routing reproduces them faithfully.

**Disposition.** Relief is sampled along an area-preserving curl-noise flow, which
bends valleys without folding, filling or moving heights
([ADR-0106](../adr/0106-wind-regional-valleys-below-the-tile-mesh.md),
[report](2026-10-12-straight-display-lines.md#straight-regional-rivers--2026-10-18)).
Revisit routing only with relief that resolves valley floors below the window
pixel, and display-relief routing only with a lake and pond policy for its hollows.

## T21 - Hold regional basin plains at the sampled parent surface, or refill them

**Hypothesis.** Regional tiles eroded sediment-basin plains far below the planet's,
which fills its basins after erosion. Holding basin land at the parent surface
while tiles erode, or filling it back up afterwards, would keep the plain, and the
big rivers crossing it would carry through every level.

**Control and inputs.** Aethelara `planet-3200k`, a 36 km box at 56.869° E
30.703° N whose planet surface is a basin plain (1,187 of 1,369 points in full
basins), and 20 km province and local windows there; tiles of levels 1-3
regenerated in scratch caches for each variant, first on the level plains of
`sphere-mesh-stream-power-v30` (681 m), then on the graded plains of `-v31`. On
the test planet, the four largest inland rivers crossing full basins, in 400 km
tiles of 20 km spacing.

**Outcome.**
- A floor at the smooth parent surface held the plains, but 49, 56 and 59 m above
  the planet's at levels 1-3. Where the plain's river leaves between two planet
  nodes, the tile samples a 60-80 m sill from a higher third corner. The floor
  held it, and the two level-1 tiles filled the plain to their own sills at 741 m
  and 760 m.
- Breaching those sills in the floor alone left the level-1 plain 18 m high
  (median 19 m above the parent). Tiles started from the unbreached surface, so
  the plain first filled like a lake, and at 3 % of the erodibility it kept most
  of the fill.
- Breached floor and start held the plains within a few metres at every level,
  but on v30's level plains nothing marked a river's course. In the province
  window's parent the 160,000 km² river entered 53 km from the centre and left
  through the boundary 14 km away, five nodes later, and the province window
  drew no big river. Each level routed the flat plain in its own flood order.
- Channels as deep as a narrow channel lowers a coarse cell on average (0.2 m at
  level 1 for that river) were lost among the plain's centimetre differences once
  the next level resampled them; channels cut through nodes merely near a link
  had gaps that let the water out sideways. Full bankfull channels traced along
  connected paths, walls at level parents' entries and floodplain corridors kept
  the river in the province and local parents, but on v30 the windows still lost
  it: their relief put the channel's crossing of the rim 2.5 km from where the
  parent's river enters, beyond the entry walls.
- On v31's graded plains the same design carried the river across the province
  and local windows (161,000 and 155,000 km² entering, one exit each). Cutting the
  channels along the planet's links at every level instead lost it again 146
  pixels (6 km) after the province window's entry.
- Filling basins back to the parent's plain after erosion, on the test planet,
  dammed valleys just outside basins that had graded to the eroded plain: up to
  5 nodes per tile filled flat by 8-29 m on two of four tiles. The margin stayed
  lower than with a floor during erosion (-41 m against -29 m mean).

**Diagnosed cause.** A sampled parent surface does not drain on a finer mesh, and
a plain that barely erodes keeps every metre it is started or filled above its
outlet. A plain held level carries no river course to the level below; HEAD's
tiles carried it by incising the plain hundreds of metres. A fill to a tile's own
spill level, as the planet fills, was not run: the spill would be set by each
tile's ring, the disagreement being removed.

**Disposition.** The planet grades its basin plains (D06,
`sphere-mesh-stream-power-v31`). Tiles start from the breached parent surface
with the parent rivers' bankfull channels cut in, basin land never erodes below
the planet's plain (less a margin ramp), basins start without random roughness,
and level parents wall their boundary where planet rivers enter
([ADR-0086 revision](../adr/0086-regional-planet-detail-from-blended-tiles.md#revision-2026-10-19-sediment-basin-plains)).
At levels 2-3 the river then took another branch at a junction than level 1 and
the planet; [T23](#t23---carry-a-big-rivers-course-through-every-regional-level)
carries one course through every level.

**Later evidence (2026-12-03).** The rises that remained on level-1 tiles were not
the plain's own floor: every one was a pond filled during a route, which erosion
then kept, and lake margins (up to 120 m on one tile) are lake, not plain. A ceiling
at the planet's plain, routed as the run sees the plain's way out, leaves none above
5 m on four of six traced tiles and four lake-shore nodes on the other two
([ADR-0124
revision](../adr/0124-close-each-tiles-calibration-miss.md#revision-2026-12-03-held-plains-drain-where-the-planets-do),
`planet-blended-tiles-v43`).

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
([report](2026-10-19-curved-interpolation.md#pass-rules-set-before-any-run)).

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

## T23 - Carry a big river's course through every regional level

**Hypothesis.** On a held basin plain the province and local maps took a big river
by another branch than the region and the planet. If every level cut its channels
along the planet's links where its relief carries them, instead of along its level
parent's own routing, tiles would agree on the channel and every level on the
course.

**Control and inputs.** Aethelara `planet-3200k-v31`; a 30 km region window and
20 km province and local windows at 56.869° E 30.703° N, where the 160,000 km²
river crosses a full basin; tiles of every level regenerated in scratch caches
for each variant. A course is the routed path from the biggest inflow, compared
with the region's inside 20 km of the centre (control: 5.1 and 4.5 km from it on
average at levels 2 and 3, leaving the circle 30 km from where the region does).
On the synthetic test planet, two overlapping finer tiles and six pairs of
overlapping level-1 windows.

**Outcome.**
- Channels along the planet's links, at tile nodes carried into the planet's
  relief through the level parents' warps, brought the two province tiles over
  the window from 3.1 km apart on average (10.6 km at most) to 0.7 km.
- Each link had been traced by stepping to the neighbour nearest its receiver,
  which drifts off the line by about an eighth of the link's length: 20-30 km on
  a 200 km test link, 1.4 km on a 12 km planet link. Tracing along the line, and
  from where a link crosses into the region, brought the tiles to 0.5 km.
- With those channels the province window's river ran back out of the window
  7 km after its entry. Routing the level parents in the same channels changed
  nothing there, nor later in the final design, and was dropped. Sampling the
  held plain at the same carried points let the river cross the window, but by
  the northern branch, 7.4 km from the region's course on average.
- That branch came from a dam. Downstream, the planet's river runs between nodes
  at 682.9 and 681.1 m through a gap between hills, where the smoothly sampled
  surface rises to 710-714 m. Province tile 7577 (252 km across) breached its
  plain over its own ring beside the river's entry, at 695.7 m, and filled
  2,400 km² to that level; region tiles, 1,260 km across, breach the sill. Beds
  graded along each link, from the planet's height at one node to the next less
  the channel's depth, removed the dam. Province and local courses then lay 2.0
  and 1.2 km from the region's and left the window within 0.5 km of where it does.

**Diagnosed cause.** Each level re-derived a big river's course: tiles from their
level parent's routing on a lattice of their own, and their plains from the
outlets their own rings offered. A held plain carries only the planet's links and
heights, so every level has to take both from the planet, at the same places.

**Disposition.** Every level traces the planet's links of at least its process
area at its nodes carried into the planet's relief, samples the held plain there,
and grades channel beds along the links; level parents let planet rivers in where
the warps carry them
([ADR-0086 revision](../adr/0086-regional-planet-detail-from-blended-tiles.md#revision-2026-10-19-one-river-course-through-every-level),
`planet-blended-tiles-v18`). Not chosen: channels along the planet's links at the
nodes' own places (T21), stepping towards the receiver, and routing level parents
in the channels. Rivers the planet does not resolve still take each tile's own
course; revisit with tile boundary exchange.

## T24 - Share uplift corrections between overlapping regional tiles

**Hypothesis.** On world-fixed nodes (ADR-0113) overlapping tiles get the same
targets but fit their own uplift corrections, which differ by 4-16 % and track
their remaining height differences. If every tile eroded once more with one
correction field, the covering tiles' corrections blended as the relief is,
overlapping tiles would agree.

**Control and inputs.** `planet-blended-tiles-v20` tiles. The synthetic test
planet's four level-1 tiles around its land centre (three calibration iterations),
with pass-1 corrections of all 17 tiles covering them. Aethelara province tiles
7810, 7954, 7865 and 8098, with pass-1 corrections of their 18 covering tiles.
Heights compared at shared nodes where both tiles weigh a quarter or more.

**Outcome.**
- Synthetic pairs went 8.0 → 0.8 m, 27.4 → 8.9 m and 25.9 → 18.9 m, but 20.6 →
  37.0 m and 12.6 → 23.5 m. Calibration error went from 18-31 m to 30-39 m RMS.
- The worst Aethelara province pair went from 521 to 259 m on average (1,643 to
  879 m at most), another from 287 to 312 m. Two tiles' calibration worsened
  (136 → 218 and 156 → 182 m RMS, bias up to 48 m).
- Doubling or tripling the halo (200 → 400 → 600 km on the synthetic tiles) brought
  the pooled difference from 18.0 to 15.9 and 15.3 m for 1.3-1.6 times the nodes,
  and left the worst pair at 28-30 m.

**Diagnosed cause.** A tile's own correction partly makes up for its own drainage
and domain; borrowed, it calibrates worse and moves the disagreement. Catchments
cut at rings explain little of it. What remains is the sensitivity of erosion and
calibration, which no shared input removes.

**Disposition.** Not adopted; it would also need tiles built in two phases
([report](2026-10-27-display-valleys-on-cells.md#shared-uplift-corrections)).
Revisit only with a joint solve or iterated exchange between neighbouring tiles.

**Follow-up (2026-11-10).** No exchange was needed: overlapping tiles disagreed by
each tile's own miss of its parent, which every tile now closes alone after its
last run ([ADR-0124](../adr/0124-close-each-tiles-calibration-miss.md),
[report](2026-11-10-tile-calibration-miss.md)).

## T25 - Cap hillslopes per receiver, and settle threshold tiles by their calibration model

**Hypothesis.** Regional tiles stand steeper than Earth's threshold hillslopes
(ADR-0114). Capping each node's height above its receiver at tan 35° in the
implicit stream-power sweep would bound slopes. Once slopes were bounded,
capping each step in the calibration model the same way, damping its updates or
iterating longer would let threshold tiles keep their parent's height.

**Control and inputs.** Aethelara `planet-3200k-v31`, `planet-blended-tiles-v21`
tiles. A synthetic 20 km tile raised fast in hard rock for the cap. For the
calibration, the level-3 summit tile (405399) of the steepest range at
129.966° W 1.862° S, rebuilt alone, and the 20 km local and province windows there.

**Outcome.**
- The receiver cap left slopes of 0.90 (42°) on the synthetic tile against a
  limit of 0.70: receivers change from step to step.
- In the calibration model 92 % of the summit tile's nodes were capped, and it
  predicted the smoothed relief's change worse than the uncapped model
  (correlation 0.68, 0.29 and 0.65 over three updates against 0.79, 0.47 and 0.74).
  With either model the local window stood 225-237 m above its province in 5 km
  means.
- After three iterations the tile ended 420 m RMS off its parent (HEAD 284 m).
  Halving each update gave 353 m (+159 m mean), halving the last 312 m (+96 m),
  dividing by the measured gain 348 m (+83 m), six iterations 315 m (−15 m), with
  ring errors still changing sign by ±200 m between iterations.

**Diagnosed cause.** The cap needs every neighbour, not the receiver alone: the
exact limit (`limit_slopes`) holds it. Calibration in threshold terrain is not
explained: within 10 km of the summit the tile's error alternates by 250-600 m
from one iteration to the next under every update rule tried.

**Disposition.** The exact limit is adopted with the uncapped calibration model
([report](2026-10-29-fine-level-drainage-against-reference-terrain.md#what-remains)).
The receiver cap, the capped model and the update rules are not adopted. Revisit
calibration in threshold terrain with a response measured per tile rather than
modelled, or a joint solve with neighbouring tiles.

## T26 - Calibrate threshold tiles with a slope-limited model, wider fits or runs resumed from the first

**Hypothesis.** The summit tile of T25 swings because its calibration model ignores
the threshold slope, because its correction is fitted too locally, or because each
run rebuilds its drainage network from the starting surface. Then a slope-limited
model, a wider fit, or runs that resume the first run's surface would settle it.

**Control and inputs.** Aethelara `planet-3200k-v31`, `planet-blended-tiles-v22`.
The level-3 summit tile (405399) of the steepest range at 129.966° W 1.862° S and
the level-3 tile nearest 132.564° W 4.253° S (422445), rebuilt alone with five
updates; the 20 km local and province windows at both sites; the synthetic test
planet's 20 km level-1 region of `test_regional_relief_matches_its_parent_at_parent_scale`.

**Outcome.**
- Raising the first correction uniformly by 0.1 % and 1 % moved the summit tile's
  smoothed relief by 18 and 42 m RMS. The swings are not divide noise: under the
  calibration's own updates, which vary by ±20 % within a few kilometres, the
  smoothed relief moved 1.5-2.3 times as far as predicted, and each full rerun drew
  a different drainage network.
- Lowering the model's steady state to the threshold slope (`limit_slopes`) made it
  unbiased (the run's mean height within 10 m, where the uncapped model stands
  250-380 m above it) but predicted changes no better (correlation 0.45-0.71
  against 0.59-0.77). Calibrated with it, the summit ring ended 1,259 m too high
  after the third update.
- Fitting the correction over twice or four times the width (the smoother stops
  near 4 km) left 292 m RMS after five updates (394 m) with the summit ring still
  changing sign by 120-216 m.
- Resuming every later run from the first run's surface where its pulse begins
  kept the summit network and converged steadily (730, 417, 329, 272, 233, 195 m).
  At 132.564° W the first run stood 1.7 km too high, more than 6 Myr of erosion
  removes: corrections reached their floor of 0.02, the tile stalled 419 m too high
  and the local map stood 811 m above its province (17 m with full reruns).
  Resuming 10 or 15 Myr before the end brought back gains of 1.3-2.8 and the swings.
- Resuming each run from the run before, without moving its surface by the
  predicted change, ended the synthetic region 15.3 m off its parent (full reruns
  7.4 m): its drainage takes longer than the resumed 2 Myr to settle, so later runs
  carried the old correction.

**Diagnosed cause.** In threshold terrain the relief at one to five kilometres
follows where valleys lie, since ridges stand at the threshold slope above them.
A full rerun after a spatially varying correction rebuilds the network and moves
the valleys, which the drainage model cannot predict. A resumed run keeps the
network but must also erode away whatever the run it resumes got wrong.

**Disposition.** Not adopted. ADR-0115 erodes the whole history three times, then
resumes the run before from its predicted surface
([report](2026-11-08-threshold-tile-calibration.md)).

## T27 - Orographic rain without airflow dynamics, or kept to half the moisture spacing

**Hypothesis.** Rain shadows below the planet's moisture mesh need only upslope
ascent delayed by condensation and fallout, which advection on the mesh could
carry without tangent-plane patches; and the moisture mesh resolves its own
orographic rain down to half its spacing.

**Control and inputs.** CHELSA 1981-2010 annual precipitation and Copernicus
GLO-90 relief at twelve Earth ranges; Aethelara `planet-3200k-v32` with its
200,000-node moisture mesh.

**Outcome.**
- Without the airflow term of the linear theory (moist stability or moisture
  scale height zero), the correlation with Earth's precipitation below 25 km fell
  at eight of twelve ranges (mean 0.57 to 0.52), and the best-fitting winds
  turned away from the known ones at the Western Ghats and the Alborz.
- Divided by its mean over half the moisture spacing, the full theory's factor
  stayed within 0.91-1.07 on 98 % of Aethelara's land, where Aethelara's rain did
  not follow its relief below 100 km either (median correlation 0.25).

**Diagnosed cause.** Rain shadows of mesoscale ranges are shifted upwind and
damped with height by the moist airflow over them, which an upslope model omits;
the moisture mesh's own orographic rain follows relief only over several of its
spacings.

**Disposition.** Not adopted. ADR-0125 solves the full theory on patches and
keeps the moisture mesh's mean over one spacing
([report](2026-11-10-orographic-rain-below-the-moisture-mesh.md)).

## T28 - Small lake basins of fixed depth, and lake districts normalised over land

**Hypothesis.** Basins of a lake's typical depth (6-13 m), dug at world-fixed
sites into a regional window's relief, hold lakes of their intended size; and a
district field normalised to a mean of one over land keeps the planet's number
of small lakes.

**Control and inputs.** Aethelara `planet-3200k-v33`; region, province and local
windows at 80.7° E 61.4° N, the densest lake district the Earth fit predicts.

**Outcome.**
- With fixed depths, the median lake filled 15 % of its intended area on the
  region map (1-10 km²), 40 % on the province map (0.1-1 km²) and none of 10-100
  km² held water: the ground across a larger lake fell more than its basin was
  deep.
- Normalised over land, the districts happened to lie off Aethelara's cold
  lowlands, and the planet's small lakes fell from 4.5 to 2.8 per 1,000 km².

**Diagnosed cause.** Regional tiles drain fully, so their lowland relief slopes
everywhere; a lake needs its basin carved to its footprint's lowest ground. A
district field multiplies a density that is itself uneven, so it must keep the
density-weighted total.

**Disposition.** Not adopted. ADR-0126 carves each basin to its footprint's
lowest ground, by at most three basin depths, and normalises the districts by the
density they scale ([report](2026-11-10-lakes-below-the-planet-mesh.md)).

## T29 - Wide oxbow loops placed close to the channel

**Hypothesis.** Oxbows drawn as loops of the sine-generated curve turning
1.6-2.4 radians each way from their apex, the bend at cut-off, placed within the
bends' amplitude plus 0.6 wavelengths of the valley line with three candidates,
match Earth's oxbows (ESA WorldCover water along ten meandering rivers).

**Control and inputs.** A synthetic meandering river at 11 pixels a wavelength;
Aethelara `planet-3200k-v33` basin-plain province and local windows.

**Outcome.**
- The loops' extent was 0.38-0.49 of their length, against Earth's 0.57.
- 0.13-0.17 oxbows per wavelength of channel were drawn, against Earth's median
  0.22, and 90 % lay within 0.4 wavelengths of the channel, against 0.6-0.9 on
  Earth's Amazonian reaches.

**Diagnosed cause.** Earth's oxbows are mostly partly filled crescents, shorter
and more open than the loop at cut-off, and lie across the whole meander belt; a
narrow belt sent most candidates into the river's clearance.

**Disposition.** Not adopted. ADR-0127 turns loops 1.0-1.9 radians and tries five
candidates within the amplitude plus one wavelength
([report](2026-11-10-oxbow-lakes-beside-meandering-rivers.md)).

## T30 - Close meander landmarks with a bend rate fitted per stretch

**Hypothesis.** Landmarks half a wavelength apart, instead of two, keep a
river's bends in place when overlapping windows route it a few per cent more or
less water, with the river running the whole number of bends nearest its own
wavelength between two landmarks at one rate per stretch, as before.

**Control and inputs.** Aethelara `planet-3200k-v33` basin-plain province
windows 12 km apart, with level parents counting drainage once; 40 synthetic
meandering rivers at 40 and 12 pixels a wavelength.

**Outcome.**
- Agreement rose from 0.958 to 0.983 of the meanders within a pixel, and a river
  10 % wetter kept 0.961 of its bends, from 0.822.
- Loops met in 7 of 40 rivers at 40 pixels a wavelength and 2 of 40 at 12, where
  none had.
- Rivers ran 7.6 % more bends than their wavelength gives.

**Diagnosed cause.** The rate changed abruptly at every landmark, which the
closed-form sine-generated curve assumes it does not, and a long bend's lobe met
the short bend beside it. The fit never runs fewer than half the bends a
stretch's own wavelength gives, which adds bends when landmarks lie under a
wavelength apart.

**Disposition.** Not adopted. ADR-0128 eases the rate through the landmarks
along a monotone cubic and stretches the river's own wavelength by 1.07
([report](2026-11-10-meanders-that-agree-between-overlapping-windows.md)).

## T31 - Subtropical circulation fitted to Earth's winds, with a rain refit

**Hypothesis.** Subtropical east coasts and great basins are dry, and west coasts
wet, because the climate's subtropical circulation is wrong. Three changes were
fitted to NCEP/NCAR 1991–2020 means, and the rain constants were then refitted:

- wind belts fitted to Earth's zonal-mean pressure;
- rising-air belts fitted to Earth's omega, with summer and winter sides;
- poleward-flowing air rising, as in Sverdrup balance.

**Control and inputs.** `planet-climate-v13` on Earth's 225k mesh against WorldClim
2.1 and NCEP. Its overall score is 0.856, with an annual score of 0.289, a coast term
of 0.833 and the Ganges at 1.09 of Earth's rain.

**Outcome.**
- Wind-direction agreement over land rose from 0.28 to 0.69–0.73.
- The coast term fell to 0.61–0.68, but the annual score rose to 0.34–0.36.
- The Ganges got 0.08–0.10 of Earth's rain.
- Earth's own sea-level pressure departures, used in place of the climate's, scored
  0.906 under the refitted constants.

**Diagnosed cause.**
- The climate's summer heat low sits over Tibet because high ground is reduced to sea
  level. Earth's temperatures put it over Arabia; Earth's lies over Pakistan, west of
  its monsoon rain (a Gill response).
- The climate's temperatures are 5–7 °C too cold over dry land in summer and 2–7 °C
  too warm over wet land.
- Frictional winds from Earth's own pressure match NCEP's 850 hPa winds worse than the
  climate's own winds do.

**Disposition.** Not adopted; the climate stays at v13. A second climate pass in which
rain heats the air, with temperatures that know where it rains, was tried next as T32
([report](2026-11-23-east-coasts-and-the-monsoon.md)).

## T32 - A second climate pass in which rain heats the air

**Hypothesis.** The climate's heat lows sit in the wrong places and its summer
temperatures ignore rain. A second pass could fix both from the first pass's rain:

- a low west of each rain departure, as in the Gill response to tropical heating;
- dry land warmer and wet land cooler.

The rain constants and T31's poleward-wind term were refitted with them.

**Control and inputs.** `planet-climate-v13` on Earth's 225k mesh against WorldClim
2.1 and NCEP: overall score 0.856, annual 0.289, coast term 0.833, Ganges 1.09. A
second control refitted the same constants and the poleward-wind term with one pass.

**Outcome.**
- Overall score: 0.681 with two passes, against 0.765 for the single-pass refit.
- Rain low: the fit drove it to 34 hPa per unit of relative rain departure, moved
  3,780 km west.
- Pressure: departures from the latitude mean became 6.2–6.3 times Earth's, and their
  correlation with Earth's fell from 0.42–0.65 to 0.05–0.21.
- Lows: the deepest summer low reached −71 hPa (Earth −14).
- Rain: Arabia got 5.2 times Earth's rain, and the Ganges 0.69.
- Temperatures: the land error fell by 0.1–0.3 °C.

**Diagnosed cause.** Regressed on Earth's pressure with the climate's thermal part, a
rain departure built the same way is worth −0.1 to 0.8 hPa in summer. It adds at most
0.03 to the correlation. The fitted low is about a hundred times that, a free knob on
the winds rather than a physical low.

**Disposition.** Not adopted. The single-pass refit, at 0.765 with the Ganges at 1.17,
was adopted instead as ADR-0178 (`planet-climate-v14`)
([report](2026-11-23-east-coasts-and-the-monsoon.md#adoption-of-the-single-pass-refit)).

## T33 - A compiled, parallel loop for the regional smoother

**Hypothesis.** A regional tile smooths its fields with about a hundred sparse products
per call (`planet_mesh.land_smoother`). In a level-1 window made in one process that was
19 of 76 seconds: 67,392 products on tiles of about 50,000 nodes. A compiled loop over the
rows, run on several threads, would give the same numbers sooner.

**Control and inputs.** The level-1 window of 400 km radius (nine tiles) on the
200,000-node Four Shores build, through the guard on 8 processors with Numba's cache
filled, two runs each; and three problems saved from its tiles for a micro-benchmark.

**Outcome.**
- Numbers: identical to SciPy's product bit for bit on all three problems, serial and
  parallel, and the window's files were the same.
- One thread: the compiled loop took 34–37 ms where SciPy took 27–30 ms.
- Eight threads: 5.4–6.0 ms, five times as fast as SciPy.
- Window in one process: 61 s against 76 s.
- Window with the usual eight tile processes: 46.3 and 46.4 s against 48.2 and 47.9 s.

**Diagnosed cause.** With the usual tile processes every processor is already busy, so
the loop finds no spare thread and runs at its slower one-thread speed. The run also
showed why the processors were crowded: each of the eight tile processes started as many
kernel threads as the whole run may use.

**Disposition.** Not adopted. The tile processes now share the kernel threads among them
instead (`planet_tiles.kernel_threads_each`): the same window took 42.0 and 41.7 s, 13 %
less than before, with the same files.

## T34 - Rank confluence branches by the planet's area

**Hypothesis.** Overlapping regional windows can rank the branches of a confluence near
a routing rim differently, since each ranks them by its own water. Ranking by the
planet's area sampled at the branches' donors would agree between windows by
construction, so they would continue the same branch.

**Control and inputs.** Overlapping windows traced over the regional tests' parent, with
its old rates and today's belts and with today's rates ([ADR-0112
revision](../adr/0112-regional-waters-on-sphere-cells.md#revision-2026-12-03-main-stems-drawn-in-stretches)).
Each pair drew one confluence's lines apart, up to 306 m and 232 m.

**Outcome.**
- With the old rates, a 44,975 km² parent river crossed each window's rim at points of
  its 160 km step 60 km apart, and the finer relief led it into another branch from each.
- With today's rates no river entered: window A's rim cut both branches (7,951 and
  5,173 km²), B's only one (8,810 and 11,599 km²).
- The planet's area at the donors agrees between windows but picks another main stem
  than the window's water at 115 of 209 confluences, 84 of them a branch with under
  half the water.

**Diagnosed cause.** The windows disagree where a rim cuts a branch's catchment, not
for want of a shared key: an inherited river enters elsewhere, or the rim cuts hillside
that no planet river drains. The planet's area cannot rank water it does not see.

**Disposition.** Not adopted. Branches are still ranked by discharge, with the
world-fixed rank breaking ties (`main_donors`). The lines are made to agree by drawing
main stems in stretches between confluences instead
([ADR-0112 revision](../adr/0112-regional-waters-on-sphere-cells.md#revision-2026-12-03-main-stems-drawn-in-stretches)).

## T35 - Hold an inherited river to a course fixed to the world

**Hypothesis.** An inherited river enters each window where its parent step crosses
that window's rim, and the window's relief then leads it into a branch of its own. A
course fixed to the world, taken in at the first course cell on each window's land,
would give every window the same river.

**Control and inputs.** The same overlapping windows as T34. Each parent step the map
draws was routed over the world's cells within half a parent spacing of the step, from
its upstream node to past its downstream node.

**Outcome.**
- Lines agreed as well as stretches do: 0 of 7,627 points apart. The largest discharge
  gap between windows fell from 79 % to 49 %.
- The tiles' valleys run up to 97 km off the parent's steps, so in three of four steps
  the courses ran 17–32 % of their cells over filled ground, and drew straight rivers up
  to about 100 km long beside the natural valley.
- Every window needed tiles one parent step and half a spacing beyond its routing reach.
- Starting the river at the steepest descent from its upstream node instead ended in a
  hollow of the tiles' blend within 3–20 cells, before most windows, and changed nothing.

**Diagnosed cause.** The tiles cut a river's channel along the parent's step only into
the ground they start from, and their erosion moves the valley off it. A course fixed
to the world cannot follow the valley the tiles drew.

**Disposition.** Not adopted. Drawing main stems in stretches gave the same agreement
(0 of 7,568 points) with natural valleys. The patch and its reproduction scripts are
kept in `artifacts/research-notes/gates-batch-2026-12-03/z2` (see the ADR revision).

## T36 - The planet's erosion terms or a linear start fit in regional tiles

**Hypothesis.** Overlapping province tiles on steep ground differ by 19–100 m RMS because a
tile erodes to a steady state far above the planet's: with the planet's uplift and no fit its
summits stand kilometres above the target. Giving the tiles the planet's steep-channel and
snowline terms, or a first uplift correction that the tiles' own law can reach, would start
both tiles near the target and leave less for each tile's own fit to pull apart.

**Control and inputs.** Province tiles `planet-blended-tiles-v43` on a 3.2M-node planet of
v56: summit pairs 7776/7920 and 14071/14304, then 7428/7572, 17390/17534 and the lowland pair
16134/16367. Heights compared where both tiles weigh 0.25 or more; terms patched in memory.

**Outcome.**
- First run, no fit: the steep-channel term (k_c 190) alone brings the summit third from
  6.2–7.3 km to 0.74–0.79 km above target and the overlap difference from 1.2–1.9 km to
  0.35–0.43 km RMS; the snowline is second; the planet's length scale overcorrects at 1 km.
- Full tile pipeline, overlap RMS after the closure (as produced 100 and 75 m): steep and
  snow 207 and 161 m; with the linear start fit 122 and 128 m; with a start fit for the steep
  law 128 and 130 m; with start correction 1, 190 and 95 m.
- The tiles' own law with the unclipped least-squares start fit ("lin"): 87 and 53 m, but
  33 → 137 m (p99 119 → 499 m, parting streams at 6 km² 2 → 38) on 7428/7572, 19 → 19 m on
  17390/17534 and 11 → 18 m on the lowland pair. In finished windows agreement is unchanged
  (about 1 m) and the map moves by 105–124 m RMS.

**Diagnosed cause.** The tiles' fit models a linear law in its start, its steps and its
factor; with the steep law and that fit, the start cuts uplift too far and the iterations
pull the tiles apart again. With identical uplift on the overlap the steep law's first run
still differs by 350–430 m RMS: once the level is right, the difference comes from each
tile's own extent (upstream ground, divides, edge inflows) and its own correction field.

**Disposition.** Neither is adopted; finished windows already agree, and the general tile
rework is parked ([report](2026-12-03-regional-agreement-on-steep-ground.md#2-why-the-tiles-part)).
Revisit with context shared between overlapping tiles (corrections fitted once per level, or
overlap heights from one tile as the other's boundary), or with a fit that follows the
nonlinear law in every part, if a level comes to read raw tiles.

## T37 - Decide a parent lake in a window by the cover or by a walled rim

**Hypothesis.** A window dropped a parent lake whose bed its routing rim crossed below the
level, because the rim drained the lake. Deciding the lake by the parent's cover alone, or
walling the rim at the lake's level for the spill test, would make every window draw it.

**Control and inputs.** Province windows of tiles v43 on a 3.2M-node planet of v56: three
windows each on four summit pairs, five planet lakes and three basin floors (36 windows), with
the rule patched in memory. Lake 152 (6,067 km², level 1,014.7 m) lost 76 km² in one window.

**Outcome.** Lake drawn in one window only on shared ground, before 2.51 %:
- "cover" (no spill test, water only within the parent's cover): 0.71 %, the case closed, but
  lakes the tiles hold on flats beyond the outline lose up to 445 km² (lakes 0 and 162).
- "rim" (rim cells inside the cover walled at the level + 2 m): 2.34 %, the case not closed;
  the water leaves across low rim ground just outside the outline.
- "rimall" (every rim cell walled at the nearest lake's level + 2 m): 0.68 %, the case
  closed, but lake 115 grows by 283–920 km² in its three windows.
- A doubled routing reach: both windows reach the tiles' own sill, 8.2 m below the level, and
  drop the lake, and a new 74 km² pond appears in one window only.

**Diagnosed cause.** Whether a parent lake stands was read from routing over the window's
reach, which sees or misses the basin's sill; lake 115's earlier agreement was the same
dependence in three nearby windows alike.

**Disposition.** Not adopted. Within the parent's outline the parent's level holds the
water, with the spill test beyond it (0.84 %; tiles v44,
[ADR-0092 revision](../adr/0092-regional-lakes-fill-the-regional-relief.md#revision-2026-12-03-within-the-parents-outline-the-level-holds-the-water),
[report](2026-12-03-regional-agreement-on-steep-ground.md#4-what-depends-on-the-window)).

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
([report](2026-12-04-coastal-ranges-against-earth.md#3-the-authored-province-smoothing-l6)).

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
replaces it for the port ([catalog D23](decision-catalog.md)). The late lift is held. The
hard core is not adopted. Revisit the late lift with part of the pulse kept on the uplands
between belts
([report](2026-12-04-coastal-ranges-against-earth.md#4-the-margin-range-as-one-crest-at-a-set-distance-l7)).

## T40 - A rule per node for shelf seas: enclosure or a crust definition from the plate model

**Hypothesis.** Where Earth's shelf seas lie can be read off geometry the planet already
has (enclosure by rays to land, sea width, the land envelope, distance to a second
landmass), or off its plate model (sea that no ridge made stands for flooded continent),
so shallow water can be placed by a rule per node.

**Control and inputs.** Earth on its 3.6M mesh: sea under 200 m beyond 50 km of the coast
(13.04 Mkm² in the zone) and sea without a sea-floor age beyond 100 km (36.62 Mkm², 20.2 %
shallow). The planet: the kept 3.2M ground of relief v56 with the v59 floor, 18 plates,
12,204 ridge nodes; selected nodes take 70 m.

**Outcome.**
- The best enclosure rule (enc1000 by coast distance) selects 13.09 Mkm² against 13.04 and
  overlaps 45 % of Earth's shallow area at precision 0.45. On the planet it adds 8.19 Mkm²
  and takes S1 to 6.503 % (band 6.18–9.75) but FS1 to 3.160 (band 7.48–11.20).
- 91.5 % of the planet's sea lies on one of its ridge's two plates and 99.99 % is reachable
  from a ridge over sea; what no ridge made is straight-edged wedges in open ocean.
- On Earth the envelope `env600` has recall 0.369 and precision 0.595 against no age beyond
  100 km, land on the line from the ridge 0.222 and 0.354, a trench between 0.024 and 0.032.
  Earth's no age holds undated deep basins.
- Shelf at 69 m beyond 600 km of the continent's edge has precision 0.70 on Earth's true
  edge and 0.34 on the predicted one. On the planet it adds 5.26 Mkm² and takes S1 to
  5.657, FS1 to 3.310 and FS2 to 30.883, with 71 % of it on floor deeper than 2 km today
  and a step of 1,127 m/km.

**Diagnosed cause.** Enclosure finds where Earth's shelf seas lie but also its deep enclosed
basins on oceanic or thinned crust; the planet's enclosed basins are low-latitude and deep,
and its plate model carries no history of rifted margins from which to tell flooded
continent from basin.

**Disposition.** Not adopted. Which enclosed basin is shallow is history the planet does not
have, so an authored sea area sets it and the default is a seeded draw at Earth's frequency
by latitude ([catalog D21](decision-catalog.md),
[report](2026-12-04-shelf-seas-basin-by-basin.md#decisions)). Revisit with a continental
block drawn from the plate history, to which Earth's edge rule would then apply
([report](2026-12-04-shelf-seas-basin-by-basin.md#3-crust-definitions-on-earth-and-on-the-planet-p3b)).

## T41 - Widen the shelf-sea class by coast class, and a flat chance of 0.5 for the basin draw

**Hypothesis.** The planet's shelf is shorter than Earth's by coast class, so widening each
class to Earth's width closes the shelf share; and a flat chance of 0.5 per enclosed basin
is a fair default for the draw.

**Control and inputs.** Shelf widths by class on Earth and on the planet (coast 141,719 km
passive and 113,782 km shelf sea on Earth, 152,834 and 54,682 km on the planet); the same
kept 3.2M ground; 20 seeds of the draw under each chance.

**Outcome.**
- Only the shelf-sea class is narrower on the planet (median 68.8 against 93.8 km); the
  polar shelves are wider and the passive coasts match. Widening it adds 0.462 Mkm² (0.133 %
  of the sea): S1 4.139 to 4.273. Its largest step is 542.9 m/km against 269.8, over the
  bound of 412.
- A flat chance of 0.5 adds 4.42 / 6.16 / 7.89 Mkm² and takes S1 to 5.41 / 5.92 / 6.42 %
  (the latitude split: 2.62 / 4.36 / 6.80 Mkm², 4.90 / 5.40 / 6.10 %), but puts more of it
  in the low latitudes, where Earth's frequency is lowest.

**Diagnosed cause.** The planet's miss is in the length of its coast (4,257 km of northern
polar coast against 32,995 km; 54,682 km of shelf-sea coast against 113,782 km), not in the
width of its shelves. Latitude is the only basin measure that moves Earth's frequency.

**Disposition.** Neither adopted. A wider shelf-sea class would need blending across
segments before a port. The part of the miss that is the drawn world's coast is accepted for
now ([accepted for now](../strategy/accepted-for-now.md#36-the-shelf-share-on-the-drawn-world),
[report](2026-12-04-shelf-seas-basin-by-basin.md#7-shelf-length-by-coast-class-p3c)).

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
[report](2026-12-04-the-coastal-crest-in-the-product.md#1-how-long-leading-coasts-run-earth-against-the-planet)).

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
([report](2026-12-04-the-coastal-crest-in-the-product.md#2-sharing-the-crests-volume-by-stretch-length)).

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
([report](2026-12-04-the-coastal-crest-in-the-product.md#3-a-share-of-the-late-lift-tied-to-the-ranges)).

## T45 - A floor at the planet's course line in a tile's erosion

**Hypothesis.** A tile's drawn course on a low reach lies up to 65.9 m below the planet's
course line at the tile's upstream entry because the tile's erosion grades the entering big
river to the lowest level downstream; a floor at the planet's course line in that erosion
keeps the course within the test's 60 m bound.

**Control and inputs.** The river tests' synthetic world, the belt course's tile and the
other course's, on the parents of relief v61 and relief v60. The floor was the planet's
course heights (linear between the held course nodes) at the tile's course nodes, added to
the deposit floor of the tile's erosion and its final maximum (about 30 lines). Also tried:
the floor less the channel depth.

**Outcome.** The largest gap falls from 65.9 m (median 25.1 m) to 35.2 m (median 13.1 m);
on relief v60's parent from 56.7 m (median 15.8 m) to 20.0 m (median -0.1 m); less the
channel depth, 35.2 m (median 13.8 m). The other course's largest stays at -1.5 m (median
-8.0 to -11.3 m). But the
level-2 window then keeps 0.608 of the course (level 3: 1.000): its inner course is a filled
flat for about 80 km (350.6 m without the floor, 361.8 m with it), and raised it spills
sideways at 372 m. And a tributary's last node stands 0.06 m above its trunk where a test
asks 0.5 m (the product's rule is one scaled step, about 0.03 m on 10 km tiles).

**Diagnosed cause.** The course starts 10 to 30 m under the planet's line (a channel cut of
10 to 11 m and a smooth sample flat at 178.8 m over nodes 0 to 8), the tile's erosion cuts
the entering river's stretch from about 168 m to 87 m at node 10, the closure lifts it to 106
m, and the hold carries that level about 200 km on. Downstream a residual 35 m remains at
nodes 46 to 58: the smooth (Clough-Tocher) sample of a basin plain, clipped to its
triangle's low corner (79.7 m against 114 m linear), which also sets the plain's ceiling.
The window's inner course lies below its mouth already, with or without the floor, which the
floor exposes.

**Disposition.** Not adopted. It needs the window's course and its mouth level reworked
first; the entry dip is accepted for now
([accepted for now](../strategy/accepted-for-now.md#5-authored-geography-limits-accepted-by-design),
[report](2026-12-04-the-coastal-crest-in-the-product.md#7-what-the-full-suite-found-on-the-new-relief)).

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
([report](2026-12-11-eye-tells-strips-grain-and-highlands.md#7-how-the-highland-rule-was-found-and-why-one-ground-falls-short)).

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
([report](2026-12-11-eye-tells-strips-grain-and-highlands.md#6-plains-veins-and-a-screen-for-strips)).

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
the acceptance test by eye ([report](2026-12-11-eye-tells-strips-grain-and-highlands.md#6-plains-veins-and-a-screen-for-strips)).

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
([report](2026-12-11-plain-floor-margins-and-rock-fabric.md#5-margin-crests-lowered-or-re-rocked-t8)).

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
([report](2026-12-11-plain-floor-margins-and-rock-fabric.md#7-a-rock-fabric-t9)).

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
([report](2026-12-11-plain-floor-margins-and-rock-fabric.md#6-where-a-broad-cordillera-could-stand-t10)).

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
([report](2026-12-11-plain-floor-margins-and-rock-fabric.md#5-margin-crests-lowered-or-re-rocked-t8)).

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
([report](2026-12-11-plain-floor-margins-and-rock-fabric.md#4-what-the-remaining-strips-are-t7)).

## T54 - Settle the graded flood on pop at the planned 300 km² floor

**2026-12-13.** Unequal edge lengths allow a later route to offer a lower fill.
Relaxing tentative heights fixes this in individual floods. Combined with the
300 km² grade floor, it takes platform length to 3.655 edges on one Earth
ground (3.344 ± 0.25) and moves a non-platform class by 0.05768 on the other
(limit 0.05). At 225 km² both pass, but exact outlets change for more land.
Keep the present queue for v70. See the
[paired comparison](2026-12-13-flood-ice-and-moisture.md#plains-and-outlet-stability).

## T55 - Correct moisture diffusion alone to improve rain

**2026-12-13.** A global correction and symmetric edge exchange both remove
the mixing inventory drift on Earth's 225k mesh. Neither repairs the Sahara or
Patagonia. Both worsen the mean shadow and coast errors. Keep the v14 control
and isolate advection next. See the
[water ledger](2026-12-13-flood-ice-and-moisture.md#atmospheric-moisture).

## What the failures change

Preserve the feature goals: believable rivers, geological aging, useful zoom detail
and varied valleys. Change the construction method when an experiment isolates a
representation or input-policy restriction. Separate authored requirements from
procedural guesses before fitting; test coupled relief and network evolution before
freezing a final DEM. Keep the application and Python implementation boundaries.

Groundwater, karst and lateral erosion are **new, untested hypotheses here**, not
explanations established by T01-T13. They need independent controls and budgets.
The [reassessment's staged experiments](2026-09-25-groundwater-and-terrain-architecture.md#implementation-sequence-and-stop-rules)
retain proposed comparisons and larger-change criteria. The current M1-M8 plan
selects when to run them; its integration priority supersedes that older ordering.
