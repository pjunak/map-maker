# Plain grading, ice smoothing and atmospheric moisture

13 December 2026 · Relief v69 and climate v14 · Research only

| Decision | Evidence | Next check |
|---|---|---|
| Keep the existing graded flood for the planned 300 km² floor | Settling tentative heights later works at 225 km² but changes more exact outlets. | Include the land area changing outlet in the two complete v70 builds. |
| Prioritize faster albedo smoothing | A polynomial reduced two 3.2M ice integrations from about 98 to about 48 seconds. | Replay the actual pre-lake inputs, compare both ice fields, then verify lake and drainage outcomes. |
| Keep climate v14 unchanged | Two corrections remove diffusion drift but leave the largest rainfall discrepancies. | Separate tracer interpolation error from the effect of wind convergence. |

The tests use different surfaces. The plains trials use generated relief on Earth's
coastline. Ice trials use Aethelara exports. Moisture trials use observed Earth
relief. None changes a product algorithm, public format, test fixture or acceptance
threshold.

## Ice albedo

The most useful speed measurement concerns the graph smoother inside
[`ice_sheets`](../../../src/map_maker/terrain/pipeline/planet_ice.py). Ice flow itself uses
cotangent weights on active nodes. In contrast, the albedo calculation uses the
unweighted mean of neighbours on **every** node. This distinction matters for the
optimization.

### Derivation

Let A be unweighted symmetric adjacency, D the diagonal degree matrix and P = D⁻¹A.
One half-weight pass applies M = (I + P)/2. The 300 km reach at 11.89 km spacing
takes n = 637 passes, repeated 20 times over 100,000 years. That is 40.768 billion
node updates in albedo alone. P is similar to the symmetric normalized adjacency
D⁻¹ᐟ² A D⁻¹ᐟ², so its real spectrum lies in [−1, 1].

Following the polynomial approach to random walks in
[Sachdeva and Vishnoi](https://arxiv.org/abs/1309.4882), put x = cos θ and expand
((1 + x)/2)ⁿ = cos²ⁿ(θ/2). The coefficients of Tₖ(x) = cos(kθ) are the central
binomial probability for k = 0 and twice the corresponding off-centre probability
for k > 0. Compute them without factorials.

~~~text
p[0] = 1
p[k] = p[k-1] * (n-k+1)/(n+k) for k = 1..n
double p[1..n], then divide all p by their sum
tail = sum(p[d+1..n])
c = p[0..d] / (1 - tail)
v0 = ice indicator
v1 = P v0
vk = 2 P v(k-1) - v(k-2)
share = clip(sum(c[k] vk), 0, 1)
~~~

The prototype uses two rolling vectors plus the sum. Each pass reads neighbours in
CSR order, one independent iteration per node, without fast math. No dense matrix.
The dropped mass bounds the unnormalized scalar error. Renormalizing preserves
constants in exact arithmetic and changes the bound to twice that tail. This is a
spectral bound in the degree-weighted norm. It does not bound individual nodes or
the final nonlinear ice state.

### Test design

Two 3.2M Aethelara v69 archives supply the stored triangles, positions, land,
elevation, warm-season temperature and precipitation. Reconstruct the mesh at
6,000 km radius. Set both the bed and climate reference surface to the exported
elevation, use the build seed and 6.5 °C/km. This is a controlled replay of the
**whole ice integrator**. The build normally uses distinct pre-lake and eroded
surfaces, and its land mask precedes volcanic islands. These timings and comparisons
therefore apply to the paired replays only. All other ice equations, time steps,
thresholds and updates are unchanged.

First apply both operators to the archived ice mask (>10 m), before clipping. At
degree 64, 96 and 128 the main seed's maximum absolute share errors were 4.37e−4,
1.22e−7 and 8.90e−13. Each repeated polynomial evaluation gave identical arrays.
A separate 4,000-node random-field check covered both a full degree-10 expansion
and a truncated degree-128 expansion of 637 steps. Flow, dilation and both
smoothers were warmed before timing. Each table row is one integration on eight
logical processors. Times include 20 calls to the albedo smoother.

### Timing and output comparison

| Seed and run | Smoother | Ice total, s | Albedo, s | Max thickness change, m | Different Float32 thickness / balance values |
|---|---|---:|---:|---:|---:|
| 20261006 first | 637 passes | 99.03 | 63.17 | — | — |
| 20261006 first | Degree 128 | 47.79 | 12.44 | 1.14e−7 | 0 / unmeasured |
| 20261006 first | Degree 96 | 45.03 | 9.39 | 8.44e−3 | 1,762 / unmeasured |
| 1337 | 637 passes | 97.20 | 63.16 | — | — |
| 1337 | Degree 128 | 46.30 | 12.29 | 1.45e−7 | 0 / 1 |
| 1337 | Degree 144 | 48.10 | 14.12 | 2.65e−10 | 0 / 0 |
| 20261006 repeat | 637 passes | 98.57 | 63.04 | — | — |
| 20261006 repeat | Degree 128 | 52.06 | 15.57 | 1.14e−7 | 0 / 0 |
| 20261006 repeat | Degree 144 | 49.30 | 14.02 | 1.54e−10 | 0 / 0 |

All variants preserved the footprint (27,478 ice nodes on 20261006 and 19,700
on 1337). Counts compare numerical values after the same Float32 cast as
[planet export](../../../src/map_maker/terrain/adapters/planet_build.py). The
control and degree 128 each reproduced their own Float64 thickness hashes on the
repeat, with their run order reversed. The approximations differ from the
control in Float64. Degree 144 was integrated once per seed. Its largest
balance difference was 1.06e−12 m/year. Even with no footprint change, degree
96 missed the 1 mm thickness tolerance. Degree 128 met that tolerance but changed
one stored balance value. Counting only ice pixels would have missed both.

**Recommendation.** Take degree 144 to integration testing. It saved 49.27 and
49.11 seconds in the paired trials. This is roughly 2× for ice, with no measured
end-to-end planet speedup yet. For other resolutions, use the actual n. Choose
the smallest degree with omitted mass ≤5e−16 and keep direct mixing where it is
cheaper. That cutoff generalizes this case by hypothesis. Benchmark the crossover,
retain direct mixing on short runs, and scope the polynomial to constant
half-weight albedo. In particular, do not apply this polynomial to the variable
moisture weights.

Before adoption, compare the pre-lake surfaces on both seeds, the climate-mesh
glacial cover and ice edges near 10 m. Repeat the candidate itself, compare both
stored arrays, lake membership and outlet assignments, and record any differences
in final products. The new arithmetic would need an owning algorithm review even
where the exported fields agree.

## Plains and outlet stability

### What the queue decides

In [graded_flood](../../../src/map_maker/terrain/pipeline/planet_kernels.py), discovery
locks in a land node's first fill. This meets the documented descending-path
requirement. A different question is whether it achieves the **lowest** fill with
such a path. For original height h, required slope s and edge length L, the least
reachable height at land j satisfies

~~~text
candidate(i,j) = max(h[j], z[i] + max(0.001 m, s[j] * L[i,j]))
z[j] = min over reachable neighbours i of candidate(i,j)
~~~

The lowest settled neighbour need not offer the lowest candidate. With a 0.001
slope and a 1 m land node, a 100 m outlet 20 km away offers 120 m. A 105 m
outlet 5 km away offers 110 m. The existing kernel returned 120 m, the variant
110 m. This distinction disappears for the uniform increment of ordinary
Priority-Flood. A similar edge-cost issue occurred in
[earlier routing](../../adr/README.md#superseded).

Initialize unvisited land to infinity and enqueue water touching land at its fixed
height. Pop (height, node), skip stale entries, and push each strictly improved
candidate for non-water neighbours. Keep original heights on unreachable components
to match existing behaviour. Each edge update is monotone and strictly raises its
source height, so the first non-stale pop settles the least reachable height.
No receiver is forced.

**Independent check.** On 40 jittered 80-node spheres, seeds 0 to 39, a synchronous
all-edge relaxation to convergence was the reference. Random heights 0–2,000 m,
9% water probability plus node zero, random stream 1337. On even seeds slopes were
zero, on odd seeds uniform from 0 to 0.002. The proposed heap matched the reference
and its own repeat bit for bit in all cases. Both heaps matched on every zero-slope
case. They differed on every variable-slope case, with no node higher under the new
heap in a single flood.

### A paired test on Earth's land

Use the [T6 inputs and rules](../relief/2026-12-11-plain-floor-margins-and-rock-fabric.md#1-the-plain-grading-floor-t6).
A and B throughout this section are 20261006+1 and 1337+3, two v69 forcing
realizations on the **same** 3.6M Earth mesh. Restore saved Float32 inputs to
Float64 and run [fill_basins](../../../src/map_maker/terrain/pipeline/planet_forcing.py)
with the candidate in all three graded floods. Keep breaching, fan generation and
delta gradients fixed. First cross the two algorithms with no area floor and
300 km². Then screen 200, 225 and 250 km² with relaxation. The smaller floors
are exploratory. The original decision rule stays fixed.

| Method and floor in km² | Platform length in edges A / B | Fine share A / B | Flat land % A / B | T6 verdict |
|---|---:|---:|---:|---|
| Earth | 3.344 / 3.405 | .192 / .192 | 26.02 | Reference |
| Current, none | 2.206 / 2.143 | .293 / .296 | 22.50 / 24.48 | Both fail |
| Relax, none | 2.622 / 2.558 | .247 / .252 | 23.10 / 25.16 | Both fail |
| Current, 300 | 3.283 / 3.222 | .197 / .200 | 24.71 / 26.87 | Both pass |
| Relax, 200 | 3.155 / 3.137 | .202 / .204 | 24.13 / 26.31 | B too short |
| Relax, 225 | 3.287 / 3.269 | .195 / .197 | 24.47 / 26.67 | Both pass |
| Relax, 250 | 3.418 / 3.395 | .190 / .188 | 24.81 / 27.00 | B changes another class too far |
| Relax, 300 | 3.655 / 3.637 | .178 / .178 | 25.40 / 27.64 | A too long, B changes another class too far |

Length is the median of the one-edge correlation length on residual relief in 200 km
cells. Fine share compares short-scale and 100 km residual energy. T6 requires
absolute errors ≤0.25 edges and ≤0.03 respectively. The maximum length change in
other measured classes must be ≤0.05 edges. That change on B is 0.04601 at 225,
0.05052 at 250 and 0.05768 at 300 with relaxation. No belt cells supplied a
median. Flat share must lie in 22.28–30.61% and move no farther from Earth's value.
As in T6, its estimate adds the fill delta to the saved final surface and omits
both Earth and generated ice. It does not recompute lakes or ice.

Without a floor, changing the queue lowers mean graded height by 2.36 / 2.38 m.
Individual changes reach 200 / 486 m. On 3,254 / 8,875 scored graded nodes the
result even rises by more than 1 cm. The single-flood ordering guarantee does
not extend through recomputed fan masks and breaching. The fill calls in the
initial comparison took 5.06–5.73 s each, including grade calculation. This
experiment gives no reason to switch for speed.

### Where rain would leave the land

A count of outlets can hide a large catchment switching rivers. Follow the
steepest receiver of **every** dry node on each fill to its last dry node.
Compare that outlet with its counterpart on the recomputed v69 control, in
great-circle distance. Weight by contributing source cell area, counting each
source once. These percentages describe land area, without runoff weights, before
the later lake stage. The first column also counts moves to the next shore node.

| Variant | Different outlet % A / B | Over 25 km % A / B | Over 100 km % A / B |
|---|---:|---:|---:|
| Current, 300 | 3.05 / 4.45 | 2.18 / 2.39 | 1.52 / 1.27 |
| Relax, 225 | 7.68 / 10.06 | 1.37 / 2.70 | 0.78 / 1.04 |
| Relax, 300 | 8.62 / 10.74 | 2.54 / 3.50 | 1.73 / 1.40 |

All measured fills were finite, preserved water heights and had strictly descending
receivers on all dry nodes. The six overlapping runs in the two experiments gave
identical Float64 fill hashes. Relaxation at 225 reduces moves above 100 km on
both grounds, but changes the exact outlet more often. Stability relative to v69
measures disruption, not accuracy against Earth.

**Recommendation.** Keep first discovery and 300 km² for the already planned
v70 validation. The 225 km² variant is a credible alternative if minimum fill
becomes a goal. Before changing the queue, isolate the largest height changes
by comparing the first fill, fan footprint, breach and last fill separately.
Check authoritative courses and lake outlets in a complete build. Neither
candidate has passed those integration tests here.

## Atmospheric moisture

### What is being conserved

The [v14 moisture loop](../../../src/map_maker/terrain/pipeline/planet_climate.py)
uses a dimensionless column quantity q. The inventory here is the area-weighted
mean of q. This diagnostic is separate from the surface runoff budget. Advection
by interpolated departure points preserves constants, but a spatially varying
wind and a row-stochastic interpolator do not guarantee that the area integral
stays fixed. A change in that integral can reflect wind convergence as well as
numerical interpolation. It is not by itself evidence that real water vanished.

For diffusion, let Aᵢ be node area, dᵢ degree and wᵢ the existing positive
per-substep mixing fraction. The update adds (wᵢ/dᵢ) Σⱼ(qⱼ − qᵢ). Every edge
cancels in the sum weighted by dᵢ/wᵢ. It need not cancel in the sum weighted by
Aᵢ. The distinction matters for varying cell areas and latitude-dependent weights.

Test the actual 225k Earth climate harness with no refit. Only the q diffusion
line inside the two seasonal loops changes. Continentality, advection, temperature,
orographic effects, supply, recycling and final normalization keep the product
rules. Use three variants.

1. **Control.** Instrument the existing solver. Require identical annual rainfall
   to a separate uninstrumented run.
2. **Global correction.** After each batch of diffusion substeps, multiply q by
   its pre-mix inventory divided by its post-mix inventory. This isolates the
   effect of changing the total alone and is a diagnostic only.
3. **Symmetric exchange.** Set bᵢ = Aᵢ wᵢ/dᵢ and Cᵢⱼ = 2 bᵢ bⱼ/(bᵢ+bⱼ).
   Each substep adds Σⱼ Cᵢⱼ(qⱼ − qᵢ)/Aᵢ at node i, with both directions reading
   the same input buffer. This conserves the inventory pairwise and reproduces
   the old update when area, degree and weight are uniform. Since Cᵢⱼ ≤ 2 bᵢ,
   the outgoing fraction is at most 2 wᵢ ≤ 1. Check that bound on the actual
   graph, conservation and repeatability on the initial field, and nonnegative
   finite annual rain on every run. The harmonic mean also changes local
   diffusivity. This is a conservative graph model, not a calibrated physical
   finite-volume discretization.

For each time step log the changes across advection, diffusion and the remaining
column sources and sinks. Check their accumulated sum against final minus initial
inventory to 1e−10. Divide the first two signed sums by accumulated gross model
rain before recycling and before global rainfall normalization, using the whole
sphere for both numerator and denominator. These are percentages of model rain,
not amounts in mm or a percentage of Earth's observed rain.

### Climate results

The control matched the uninstrumented solver exactly for annual rain. Each
season ran 420 steps. The table gives net change divided by gross rain in %.
Southern and northern refer to summer seasons of the entire simulation.

| Moisture update | Advection, southern | Diffusion, southern | Advection, northern | Diffusion, northern |
|---|---:|---:|---:|---:|
| Product | −7.180 | +1.342 | −3.930 | +1.221 |
| Global correction | −7.133 | ≈0 | −3.876 | ≈0 |
| Symmetric exchange | −7.151 | ≈0 | −3.860 | ≈0 |

All four corrected diffusion residuals were below 1e−12% in absolute value.
Advection and diffusion in the control partially offset each other. Correcting
diffusion alone leaves the larger advection term in place.

Use the same area-weighted WorldClim 2.1 diagnostic as the original climate
comparison. Smaller errors are better. Annual combines errors of latitude and
coast-distance bins (40%), within-latitude quantiles (30%) and regional medians
(30%). Winter combines bin and regional errors in the cold half-year with a
30 mm floor. Shadow is the mean absolute log error in the windward/lee ratios,
including the small Southern Alps box in this research harness. Coasts uses
the harness's full set of coastal and basin boxes. These are diagnostic scores,
not new acceptance bands.

| Variant | Annual | Winter | Shadow | Coasts | Mean absolute change on land, mm/year |
|---|---:|---:|---:|---:|---:|
| Product | .26311 | .46612 | .74667 | .59850 | 0 |
| Global correction | .26254 | .46646 | .75082 | .60527 | 5.33 |
| Symmetric exchange | .26381 | .46039 | .75678 | .61940 | 15.89 |

Symmetric exchange gives a small winter gain while annual, rain-shadow and
coastal errors worsen. The Sahara's regional model/observed ratio rises from
4.79 to 4.88. The western Amazon stays at 0.72 and Congo at 0.60 to two
decimals. Patagonia's windward/lee ratio rises from 1.332 to 1.340 against
10.739 observed. No variant addresses the main regional discrepancies.

**Recommendation.** Keep v14 for now. Retain the inventory diagnostic for
future transport trials. Test advection separately by running a passive tracer
with all sources and sinks disabled in solid-body rotation, then in the actual
divergent winds. Measure area-integral drift, return error after one rotation
and spreading. For divergent winds, compare transport of column water with
transport of a mixing ratio carried by an explicit air-mass field. A global
rescale cannot distinguish those two interpretations. Only then judge a
vapour and cloud-water model by the same river-basin and shadow boxes.

## Reproducing the experiments

Repository source at `88640f4`. Later coast documentation did not change the
tested code. All scripts and JSON records are local to the ignored research
directory. Each JSON is written when its case finishes. The scripts use the
working tree's project environment. Run only one at a time through the guard.

~~~powershell
$S = 'artifacts/research-notes/terrain-audit-2026-12-13'
$py = '.venv/Scripts/python.exe'
$env:PYTHONPATH = (Resolve-Path src).Path.Replace('\','/')
& $py tools/heavy.py --timeout 5 --memory 6 -- $py "$S/flood.py"
& $py tools/heavy.py --timeout 6 --memory 6 -- $py "$S/rivers.py"
& $py tools/heavy.py --timeout 7 --memory 5 -- $py "$S/ice.py"
& $py tools/heavy.py --timeout 7 --memory 5 -- $py "$S/second.py"
& $py tools/heavy.py --timeout 7 --memory 5 -- $py "$S/repeat.py"
& $py tools/heavy.py --timeout 4 --memory 3 -- $py "$S/climate.py"
~~~

The numerical recipes above allow independent implementations. A checkout alone
lacks the following data and research helpers.

- `flood.py` and `rivers.py` use the T6 setup, forcing caches and fills in
  `geography-2026-12-10` under `artifacts/research-notes`. Use the
  [original reproduction instructions](../relief/2026-12-11-plain-floor-margins-and-rock-fabric.md#how-to-regather-the-data).
  Outputs are `small.json`, `ground-*.json` and `rivers-*.json`.
- `ice.py`, `second.py` and `repeat.py` read the private `planet.npz` files in
  `artifacts/aethelara/planet-3200k-v69` and its `-s1337` counterpart.
  Compare `kernel-*.json`, `ice-*.json`, `diff-*.json` and their `s1337-` and `repeat-` versions.
- `climate.py` uses the existing local `scorecard/climate_v2.py` harness, its
  observation caches and the 225k Earth relief. Outputs are `climate-*.json`.
  [Rain limits](../../decisions/climate-and-water.md#accepted-for-now) give the regional definitions
  and earlier comparisons.

| Script | Elapsed minutes | Peak committed GiB |
|---|---:|---:|
| flood | 2.0 | 3.58 |
| rivers | 2.8 | 3.53 |
| ice | 3.4 | 2.12 |
| second | 3.4 | 2.12 |
| repeat | 3.7 | 2.12 |
| climate | 2.4 | 0.85 |
