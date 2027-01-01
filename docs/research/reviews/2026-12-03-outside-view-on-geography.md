# Outside view on geography generation: three models and a literature search

2026-12-03. Question: is geography close, is only a lot of work left, or would another
technique be a vast improvement? Two other models were asked, first blind (goals only),
then per open problem (method, measured gap, what was tried). A literature search ran
beside them. Nothing here was built or measured; every gain below is an estimate. A
third model, asked the same prompts and then given the repository to review, is in
[section 9](#9-a-third-model-blind-and-with-the-repository); it changes the order of
work.

The plan follows this report since 2026-12-03: see
[the gates' missing mechanisms](../../strategy/README.md#now-the-gates-missing-mechanisms).

## 1. Answer in brief

- **No better technique exists to switch to.** Asked blind, both models designed the
  pipeline the project already has: plates and provinces → uplift and erodibility →
  implicit stream-power erosion with depression filling → an analytic sea floor by age →
  a reduced climate → canonical zoom tiles. Both rank history simulation, moving plates
  and learned generation of the planet below it. The literature search found no published
  method with a shown planet-scale gain under the constraints (fixed coastlines, CPU,
  minutes, determinism).
- **The open gaps are not tuning problems.** Both models, independently and in the same
  words as the literature, tie each gap to a missing mechanism:
  - sea floor: features are placed one by one on isotropic noise instead of sharing one
    plate frame (flow lines, isochrons, spreading rate);
  - high ground and the land misses: no internal drainage during erosion, no deposition,
    plateaus built as wide ranges;
  - zoom: plains, lakes and outlets are resampled from triangles instead of carried as
    objects, and overlapping re-eroded tiles are blended.
- **Recommendation: keep the architecture, stop tuning shapes and constants, add the
  missing mechanisms in the order of section 6, each behind a cheap test.**
  - Sea-floor look: stop work on plateau outlines. Run the ceiling test (S0), then the
    oriented fabric (S1), then plateaus as events (S2). About two weeks; if S0 shows that
    real Earth fabric on the planet's own ridges still does not read as Earth at 12 km,
    park the look and keep v57's gates (they pass on 3.2M estimates; the 800k builds miss
    the near-margin S5, and S6 on seed 1337).
  - Land: three analyses that need no build (L0), then internal drainage with capped
    plateaus (L1). Deposition (L2) answers three accepted misses at once but is 2–3
    weeks; do it after the gates or not at all.
  - Zoom: the two cheap fixes (Z1, Z2) first; the non-overlapping catchment tiles (Z3)
    only if the gate still fails.
  - Climate: park. Both models say rain will not give great rivers; basin size will.
- Of the owner's three ways on: it is **not** "research a new technique", and "continue
  as now" would keep trading misses. It is a bounded continuation (about 3–4 weeks for
  S0–S2, L0–L1, Z1–Z2) and then moving on, with the accepted misses left accepted.

## 2. Who answered

| Site | Model | Setting | Used for |
| --- | --- | --- | --- |
| chatgpt.com | GPT-6.2 | thinking effort Medium (2 of 3) | round one, round two 1–6 |
| gemini.google.com | "4 Neon" (deeper analysis) | thinking level lowest (the page default) | round one, round two 1, 3–6 |
| gemini.google.com | "4 Neon" | thinking level highest | round one and round two 1, 2, 3 (asked again after the owner's note) |

- The ChatGPT page offers no model named "Astra"; GPT-6.2 is its newest. Its highest
  effort is locked ("Usage limit reached"), so Medium is the most this account gives.
- Gemini's "4 Carbon" (code and complex tasks) is locked on this account.
- Gemini's first two tries at problem 2 failed (an error, then a truncated prompt); only
  the highest-level answer exists for it.
- Each prompt went into a new chat. No name, path, repository or world name was sent, and
  no image.
- The third model of section 9 was asked later, under the same rules for its blind
  answers.

The goal description, the prompts as sent, the full answers and two literature files
with their sources stay on disk, ignored by Git, in
`artifacts/research-notes/model-consultation-2026-12-03/`. To ask again: describe the
goals without the method (round one), then one prompt per open problem with the
method, the measured gap and what was tried (round two), each in a new chat at the
highest thinking level the account gives.

## 3. Round one: goals only

| Part | Gemini | ChatGPT | The project | Verdict |
| --- | --- | --- | --- | --- |
| Grid | HEALPix, nested; highest: icosahedral, nested | cubed sphere, nested | jittered Fibonacci points, Delaunay; regional tiles on world-fixed nodes | different. Both want one nested hierarchy for zoom; nothing measured blames the mesh |
| Land | plates fitted to the coasts, poles optimised so belts meet drawn ranges; uplift, erodibility and crust-thickness fields; Braun–Willett stream power, hillslope diffusion, deposition (Yuan 2019), Priority-Flood; highest: deposition is the centre of the method, plateaus from buoyant thick crust under a height cap | plates plus a province graph (cratons, sutures, old orogens); belts as curves with correlated width, height and strike; noise only as a modifier; implicit or analytic stream power; calibrate parameters, never remap heights | 18 plates, 30 older plates, 450 terranes → uplift and erodibility; implicit stream power (n = 1); Priority-Flood; graded basin plains; uplift rescaled per region | close. New: deposition, plates chosen against the coasts, belts as attributed curves, plateaus from crust thickness |
| Sea floor | age by fast marching, transforms on small circles, plate cooling, sediment by age and margin, fans, ridge-parallel hills, plateaus as thresholded warped noise; highest: ridges as staircases of segments joined by transforms, age along flow lines, sediment that buries hills into plains, and coast-distance curves with fractal noise ranked as the method that fails by eye | shared tectonics, age from a simple ocean-only spreading history, plate cooling, margin-type profiles, Goff–Arbic hills aligned to spreading, sediment smoothing | age from spreading boundaries, fitted depth by age, margin by coast distance, isotropic hills, troughs, stamped plateaus | close in skeleton, different in fabric. Gemini's blind plateau recipe is the one the owner rejected on 2026-12-02 |
| Climate | seasonal energy balance, belts, moisture advection, Smith–Barstad rain; about 8 constants fitted leaving a continent out; highest: adds wind-driven ocean gyres (Stommel) and a linear monsoon solver (Gill) | reduced circulation, surface currents, moisture transport, a fitted residual correction; no GCM | pressure belts, moisture on a 48 km mesh, linear orographic rain | close: the same class of model |
| Rivers, lakes | depression hierarchy, Fill–Spill–Merge with evaporation, drawn rivers by monotone regression | a persistent drainage graph that shapes the relief; depression hierarchy | Priority-Flood in erosion; open and closed lakes by water balance afterwards | partly close. Different: closed basins act during erosion; the graph is an object |
| Zoom | canonical nested tiles, boundaries owned by edges, rivers subdivided top-down (Génevaux 2013), mean-preserving correction, overlap fuzz test; highest: non-overlapping tiles built corners first, then edge strips, then interiors | canonical tiles, explicit drainage boundary conditions, vector structures kept across levels, conditioned residual detail | fixed overlapping tiles, re-eroded with a halo, blended; waters on world-fixed cells | close in intent, different in construction (see problem 3) |
| Learning | a small CNN for zoom texture, boosted trees for land cover | a terrain residual dictionary, a small climate-residual model, land cover | none | both confine learning to residual texture; neither would generate the planet with it |

Overall answers:

- **The one choice that matters most.** Gemini: a plate scaffold and an implicit erosion
  model on one nested grid. ChatGPT: make persistent geographic structures (belts,
  rivers, ridges, lakes) the source of truth and the raster a product of them. The
  second is the sharper point, and it is where the project is weakest at sea and in zoom.
- **Physics, composition or learning.** Both: physics for what must stay consistent
  (plate motion, depth by age, river profiles, water balance); Earth-fitted statistics
  for variety; learning only for residual texture.
- **What cannot all hold.** Both would give up the scorecard as an unconditional gate on
  the owner's own drawn world (a drawing can be un-Earth-like), exact climate on
  unfamiliar continents, and equal raw statistics across build sizes. Neither would give
  up fixed coasts, determinism or agreement between overlapping maps.

## 4. Round two: one problem each

Each bullet names who said it: G = Gemini, C = ChatGPT, R = literature search.

### Problem 1: the sea floor's look

- All three answers and R rank the same thing first: **a fabric in the plate's own
  frame.** From the existing rotation poles take flow-line direction, isochron direction
  and spreading rate at every sea node; stretch the roughness along isochrons, scale it
  inversely with rate, give slow ridges an axial valley and fast ridges an axial high,
  and make fracture zones an age step with a trough and a flanking ridge instead of a
  symmetric trough. R adds the scale: true abyssal hills (2–8 km) are below the 12 km
  mesh, so the fabric that reads at 3,000 km is the 24–160 km band.
- **Sediment** ponded into lows near margins and on old floor, not draped (G, C, R). It
  gives the contrast between smooth abyssal plains and rough hills. The uniform drape the
  project rejected is a different thing.
- **Plateaus are events, not shapes** (G, C, R). Born at a ridge or triple junction at a
  time, split by later spreading into conjugate pieces, built from a broad swell
  (600–1,400 km, under 1 km), elongated volcanic ridges along the fabric and a trailing
  ridge, with a flexural moat, cut by later fracture zones. This drops the rule "old
  floor far from land", which R shows is the wrong way round: about 90 % of Earth's
  large igneous provinces formed within 1,400 km of both a plume and a divergent
  boundary (Whittaker 2015).
- **Back-arc basins** as small oceans: an arc, an own spreading axis and age, a remnant
  arc, pinching out along strike (G, C, R).
- **History.** Both say do not move continents. G: two or three pole changes for the sea
  floor only (bent fracture zones and hotspot chains). C: an ocean-only spreading history
  of 150–200 Myr built from isochron strips; it is unsure this stays robust around
  arbitrary coasts.
- **Example-based.** Both rank third a synthesis of Earth's depth residual (depth minus
  the age curve), in spreading-aligned coordinates, by patch quilting; neural models only
  if that falls short. C warns to use GEBCO's source grid so the model does not learn the
  smoothness of gravity-predicted floor. R: no generative model of bathymetry exists;
  SYNBATH (Sandwell 2022) is the nearest prior art and can be reimplemented.
- **Scorecard.** Both: the gates pass because they are one-dimensional. Add directional
  spectra, fabric direction against spreading direction, slope tails and plateau shape
  at several contours, so the eye's verdict has a number.

### Problem 2: high ground

- **Closed basins must act during erosion** (G, C, R). Filling every depression to the
  sea drains every high basin; on Earth a plateau survives because its basins do not
  spill and keep their sediment. Use the depression hierarchy with a water balance: a
  basin that evaporates its inflow is a base level and collects what is eroded above it.
- **Plateau support apart from belt uplift** (G, C). A plateau is a raised, already
  smooth surface with its own drainage, not a wide range. C: a regional support field
  (300–1,200 km wide, 0.8–2.5 km) raised in the last 10–30 % of the run, from crust
  thickened by convergence and spread inland. G: a cap on belt uplift with height
  (4.5–5.5 km) that pushes the excess sideways, and late flat-topped swells on continents
  without a plateau. The project's late swells are the same idea and were kept; its late
  plateau on hard rock gave a 9.2 km massif, which a cap answers.
- **Continuity along strike** (G, C). Smooth convergence along the boundary before
  projecting it inland (400–700 km), keep a floor of uplift on oblique stretches, take
  isotropic noise out of belt uplift and put the texture into erodibility stretched
  along strike. C: first measure where continuity is lost, by scoring the statistic on
  the uplift field and on erosion snapshots.
- **High ground by continent** (G, C). G: draw 50–100 plate layouts, which costs a
  second, and keep one whose convergent margins reach several large landmasses. C: a
  budget per continent by area and tectonic suitability, with noise, so a low continent
  stays possible.
- **Fitting.** Both: fit a handful of macro parameters, never per-node uplift and never
  the finished heights. Seed A needs 2.2 points above 1.5 km and 1.3 above 2 km, which
  is a local change, not a global lift.

### Problem 3: zoom agreement

- **Both call blending overlapping re-eroded tiles the wrong construction** for exact
  agreement: erosion is non-local and captures flip, so overlaps always differ.
- **Their replacement:** world-fixed, non-overlapping catchment units cut from the
  parent's receiver tree (Pfafstetter-style), each computed once and cached, with parent
  rivers subdivided deterministically and pinned, divides as no-flow boundaries and the
  true upstream area entering at each inlet. A window is the union of the units it
  touches. G is unsure about creases along pinned divides and about flat divides on
  shields. This is not the project's failed single re-eroded window: that had no fixed
  domain.
- **A second replacement** (G, round one at the highest level): keep square canonical
  tiles but build each level in three passes: small patches at tile corners, then strips
  along tile edges with the parent rivers that cross them refined per edge, then
  interiors with those strips as fixed boundaries. No overlap, no blend, and a tile
  depends only on its parent, four corners and four edges.
- **Cheap and separate** (both, second place): carry plains, lakes and outlets as
  objects. Interpolate a plain or lake only from its own parent nodes (leave out the
  hillside corner of a triangle), cap at the spill height, and carve the outlet as a
  monotone channel along the parent's outlet edge before eroding. This targets the
  60–80 m sills and the lake districts' 0.15–0.17 directly. The project's T21 held plains
  at the sampled surface, which still contains the hillside corner; this does not.
- **Confluence jumps:** rank branches by the parent's global area or a world-fixed key,
  never by the window's truncated area (both).
- **Crests:** fitting a smoothed child to the parent keeps the mean, and deeper fine
  valleys pull the mean down, so the fit raises crests. Fit ridge and saddle nodes or an
  envelope instead. Both add that some crest rise with resolution is real; measure it on
  90 m data before calling 2–5 % an error.
- **Literature they name:** Génevaux 2013 (rivers first), Schott 2024 (multi-scale
  erosion amplification; ChatGPT says code is available, not checked), Barnes 2020–21
  (depression hierarchy, Fill–Spill–Merge), Lindsay 2016 (breaching). Learned
  super-resolution: poor fit, no hydrologic guarantee.

### Problem 4: mountains too gentle, lowlands too rough, no coastal plains

- **One cause, both say:** a single uplift–incision balance cannot make steep flanks,
  flat valley floors and depositional plains together. Uplift and erodibility cannot fix
  it, which matches the project's trials (each gained 1–3 points).
- **Deposition, with two conditions** that explain the three rejected per-node trials:
  spread laterally (on a single-receiver graph deposition builds ribbons along trunks),
  and give it room (slow subsidence in forelands and along passive margins). G: Yuan
  2019 with multiple flow directions only on low slopes. C: bedrock and sediment as two
  layers, fill connected low cells to a graded surface. R agrees and ranks this first on
  land.
- **Concavity.** C: sweep m (0.55–0.85) at n = 1 and the process area (0, 40, 150 km²);
  a cell is 141 km², so 40 km² matters near divides. G: n above 1. The project's
  fast-belts and steep-ground trials already cover erosion-law variants; the untried
  lever is valley floors flattened by deposition.
- **Coast with fixed coastlines.** G: hold base level at +60–120 m for most of the run,
  plane and blanket what is below, then drop it and let rivers cut a short while. Cheap
  to try on a finished ground. C: inherited low surfaces, raised or exposed late.
- **Post-processing:** only conditioned on drainage, and brittle under zoom (both).

### Problem 5: rain and great rivers

- **Both: better rain will not make great rivers.** The largest discharge is 7–10 times
  below the Amazon's; that is basin size. Test it by routing uniform runoff over the
  generated relief, and observed runoff over Earth's relief on the planet's mesh.
- **If the relief is the cause** (G): breach small barriers during erosion along
  least-cost paths instead of filling behind them, and keep only tectonic basins closed,
  so interiors gather into few large basins.
- **Rain shadows:** the orographic step adds rain upwind but does not take water out of
  the air, so lees stay wet. Use a conserving step (a drying ratio, or LFPM of Hergarten
  and Robl 2022) with blocking. Low cost.
- **Circulation:** a surface-pressure wind field cannot hold subsidence, stationary
  waves and monsoons, which is why fitting winds lost India's monsoon. C: two layers with
  a linear stationary-wave solver, and first drive the existing moisture solver with
  reanalysis winds to see how much a better circulation would buy. G: wrap a small GCM.
- **Check on G's claim:** it puts a small GCM at 15–60 s per model year. R found
  published figures of 3.75–6 minutes per model year for ExoPlaSim at T21 (and GPL), so
  a GCM does not fit a 7-minute build; it could only be an offline, cached option.

### Problem 6: cost of iteration

- **A frozen drainage graph** (both): with receivers fixed and n = 1 the implicit update
  is one linear pass, seconds per candidate, and uplift can be fitted by least squares.
  Test first whether it ranks five past edits as the full runs did. The steepness
  threshold must be frozen too.
- **Fewer constants** (both): screen (Morris) on 200k for the constants that move the
  gates, expect 15–50, then history matching, which also shows when no setting can pass
  all gates.
- **Whether work converges** (both): track the largest normalised gate violation and the
  correlation between gate residuals over past runs. Strongly opposed pairs are missing
  physics, not tuning.
- **Already there:** kept ground (143 s), relief-only maps, sea floor recombined in
  seconds. The models did not know the extent of this.

## 5. Own research

Two literature searches with their sources, in the folder named in section 2.

- No published technique shows a large planet-scale gain under the constraints. The two
  released learned planet models (Terrain Diffusion, 2025; PlanetDiffusion, 2026; both
  MIT) need a GPU, are judged by image scores, and take no fixed coastline or hydrology.
- No generative model of bathymetry exists; only super-resolution.
- The measured land gaps line up with processes the erosion leaves out: deposition (Yuan
  2019, linear time), internal drainage (Sobel 2003; about a fifth of Earth's land),
  strength-limited plateaus, relict surfaces.
- One idea the models did not have: invert Earth on the planet's own mesh (a steepness
  field from ETOPO against the generated uplift), about a week of analysis, to see which
  uplift patterns the generator cannot produce.
- Check which ETOPO surface (ice or bedrock) the high-land targets use.

## 6. Ideas ranked

Gain and cost are estimates (cost in working days for this project). "Build" means the
test needs the heavy-run slot.

| # | Idea | From | Expected gain | Cost | Cheapest test |
| --- | --- | --- | --- | --- | --- |
| S0 | Ceiling test for the sea-floor look | R, C | decides whether S1–S2 can reach "reads as Earth" at 12 km | 1 | Put Earth's high-pass depth residual, rotated into ridge coordinates, on one of the planet's ridge flanks in a 3,000 km window; compare by eye. No build (sea floor recombines from kept ground) |
| S1 | Fabric in the plate frame: oriented 24–160 km roughness by rate, stepped fracture zones, axial valley or high, ponded sediment | G, C, R | the largest visual gain at sea; removes the cloud mottling under everything else | 5–8 | One 3,000 km window with flow-line coordinates from the existing poles. No build |
| S2 | Plateaus as events: born at a ridge, split into conjugates, swell + elongated ridges + tail + moat | G, C, R | ends the pasted-patch look; replaces the outline work | 4–6 | One plateau on 800k beside Shatsky, Ontong Java and Kerguelen, as on 2026-12-02. No build |
| Z1 | Plains, lakes and outlets carried as objects: masked interpolation, carved outlet edge, locked lake divides | G, C | ponding under 5 m; lake districts towards 0.9 | 3–5 | The basin with the 72 m error and one lake district at level 1. Tile runs only |
| Z2 | Branch ranking by global area | G, C | the four 306–310 m confluence jumps | 1 | Re-measure the four points |
| L0 | Three analyses before any land change: continuity on the uplift field and on erosion snapshots; share of plateau area and range gaps on fill paths; residual correlation between gates over past scorecards | C, G, R | tells which of L1, L3 and L2 is worth its cost | 2–3 | Analysis of existing builds |
| L1 | Closed basins as base levels during erosion, with a capped belt uplift and late support for plateaus | G, C, R | land above 1.5 and 2 km, broad high ground with low relief | 10–15 | 200k build: basins with inflow below evaporation become sinks that fill from upstream. Build |
| L3 | Belt continuity: convergence smoothed along strike, uplift floor on oblique stretches, texture moved into strike-aligned erodibility | G, C | 400 km continuity from 36–38 % into Earth's band | 3–5 | 500 km smoothing on both seeds, re-score. Build |
| L4 | Plate layout chosen from 50–100 candidates for spread of convergence over continents | G | high ground no longer on one landmass; rescues low seeds | 2–3 | Score candidate layouts on both seeds; no erosion needed to see the spread |
| S3 | Back-arc basins as small oceans | G, C, R | removes the flat blocks behind arcs | 4–6 | One basin, without the depth override |
| S4 | Two or three pole changes for the sea floor only | G | bent fracture zones and chains, abandoned ridges | 3–5 after S1 | One ocean in the S1 window |
| L2 | Conserving deposition with lateral spread and subsidence room | G, C, R | coastal belt +7–12 points, rough lowland −3–6, valley floors (the models' guesses) | 10–15 | 200k build, deposition coefficient 0, 0.5, 1, 2 with spread on low slopes. Build |
| L5 | Late high base level to plane the coastal belt | G | coastal belt +6–10 points (guess) | 2–3 | On a kept ground: plane land under +80 m, five erosion steps. Build |
| Z3 | Non-overlapping tiles: catchment units with pinned parent rivers, or square tiles built corners, edges, interiors | G, C | tile disagreement gone by construction | 15–25 | One disagreeing tile pair split along parent divides |
| I1 | Frozen-graph linear erosion for fitting uplift | G, C | seconds per candidate for uplift questions | 3–5 | Rank five past edits; need rank correlation above 0.85 |
| I2 | Screening, then history matching, of the constants | G, C | 400 constants to a few tens; shows when no setting can pass | 4–6 plus overnight runs | Morris screen of 40 constants on 200k. Many builds |
| C1 | Great rivers: uniform runoff on generated relief, observed runoff on Earth's | G, C | says whether the 8.8–17 % (Earth 34.7 %) is relief or rain | 1–2 | Routing only, no build |
| C2 | Conserving orographic rain with blocking | G, C | rain shadows from 0.12–0.40 of Earth's towards 1 | 3–5 | Patagonia and Cascades on Earth's relief |
| S5 | Earth residual synthesis by quilting, in spreading coordinates | G, C | Earth-like texture without hand-set noise; mainly for 1–5 km zoom | 8–12 | Only if S1 falls short of S0 |
| C3 | A small GCM, offline | G, C | circulation right for any continents | weeks, GPL, not in the build | Run one on Earth and score it; not now |

Not worth adopting:

- A new grid (HEALPix or cubed sphere): a rebuild of everything for no measured gap.
- Moving continents or a full plate reconstruction: both models and R say it fights the
  fixed coastlines.
- A learned generator for the planet or the sea floor: GPU-bound, no constraints, none
  exists for bathymetry.
- More plateau outlines, more octaves of isotropic noise, more per-region uplift
  rescaling: the models call these limits architectural, and the project's own trials
  agree.

## 7. Recommendation

**Sea-floor look.** The plateaus were never the main fault; the canvas under them is.
Earth's floor reads as Earth because nearly everything on it is aligned to spreading,
and the planet's floor has no direction. So:

1. Keep v57 as designed. Its gates pass on 3.2M estimates; at 800,000 nodes, the only
   size it was built at, S5 fails on both seeds and S6 on seed 1337 (section 9). Do no
   more outline work.
2. S0, one day: does real fabric on the planet's ridges read as Earth at 12 km and at
   3,000 km? If not, the look is out of reach at this mesh and should be parked.
3. If it does: S1, then S2 on top of it. Plateaus only look right once the floor around
   them has grain and they are cut by it.
4. Add two or three look measures to the sea scorecard (fabric direction against
   spreading direction, a directional spectrum), so the next comparison is not by eye
   alone.

**Overall approach.** Continue, but not as now.

- Do not change technique. Three independent views end at this architecture.
- Stop the loop of tuning a constant, building at 3.2M and trading one miss for another.
  Both models read the failed trials as missing mechanisms.
- Spend one bounded batch (about 3–4 weeks) on the mechanisms that carry the three
  gates: S0–S2 for the sea, L0 then L1 (and L3, L4 where L0 points) for high ground, Z1
  and Z2 for zoom agreement.
- Then move on. Deposition (L2), climate (C2, C3), catchment tiles (Z3) and the
  constants (I2) are each real but large; they belong to a later return, with the misses
  staying on the accepted list.
- Both models, unprompted, would not hold the owner's own drawn world to every Earth
  gate. Worth deciding which gates are for Earth-on-the-mesh and seeds, and which also
  for the drawn world.

## 8. How far to trust this

- The models saw only the prompts. They did not know of kept ground, the harnesses or
  most past trials, and some advice repeats what exists (stage caching, late swells,
  fitted depth by age, subsidence drying).
- Their gains and run times are guesses, and they say so. One was checked and was wrong
  (GCM speed). Their references were not all checked; those that also appear in the two
  research files were.
- Agreement between the two models is weaker evidence than it looks: they share training
  literature. The stronger evidence is that the mechanisms they name match the project's
  own failed trials and the measured gaps.
- The higher thinking level on Gemini sharpened the answers without turning them: the
  round-two answers asked twice rank the same ideas first, and round one at the highest
  level commits harder to deposition on land, a kinematic sea floor and non-overlapping
  zoom tiles.

## 9. A third model, blind and with the repository

A third model (GPT-6.2-Astra) was asked the seven blind prompts of sections 3 and 4
unchanged, and was then given the repository read-only at commit `e1be0cc` (relief v58,
without the sea margins then in progress) for a review of the plan and one follow-up.
Its answers are in the folder named in section 2.

**Blind, it ranks the same ideas first** as the other two: provinces with separate
height, uplift and erodibility fields; implicit stream power with deposition; a
ridge–transform–trench network with ages along flow lines; a reduced seasonal climate;
lakes from a depression hierarchy. Two emphases are its own: geography as a network of
features with stable identities (provinces, belts, divides, reaches, lakes, margins),
which the height grids of every resolution measure; and zoom from fixed blocks with one
owner per shared edge. All three models now say that overlapping re-eroded tiles cannot
agree on which tributary exists. The feature network is not a technique to switch to (the
erosion core is the same) but a direction for the code's structure, which the project
already follows one feature at a time.

**Verdict: continue in a different order.** Keep the planet generator. The sea floor is
within reach at ocean scale, high ground is the largest remaining planet-wide miss, and
province valleys are the one gate that may need another technique. It estimates 3–5
working weeks for the bounded changes and 3–5 more if province drainage has to be
replaced, and calls passing all three gates in the first interval uncertain.

**Its findings from the code**, by gate:

- **High ground.** The automatic plateau is a widened, offset profile of the convergent
  belt and fades towards the coast. The late uplift follows one broad noise field, whose
  low end also admits the platform basins and switches the hills off. So little can stay
  high away from a crest: 95 % of the land above 2 km lies in the strongest 15 % of
  steady uplift. A uniform plateau lift would worsen the imbalance between the
  landmasses.
- **Sea floor.** Shelf width and slope length come from two separate noise fields. A
  broad, directionless long wave is added after the plate-frame fabric; it brings the
  5–6 km share into its band and leaves broad patches (long to short relief 1.9–2.0 in
  3,000 km windows against Earth's 0.9–1.1). The far sea is measured from every patch
  shallower than 200 m, so a bank lifted through 200 m takes its surroundings out of the
  count. Committed v58, recombined on kept ground, has 7.84 % of the far sea at
  200–3,000 m, 0.36 points above the band's floor; neither it nor the prototype is a finished
  two-seed build.
- **Ranges.** The leading-edge signal is taken from the unsigned coast distance at shore
  nodes and carried inland from the nearest one, so capes and bends break it. The median
  active coast lies 737 km from the nearest plate boundary, so ranges moved onto plate
  edges would part mountains, arcs and trenches. R11 tests only the end of a straight
  step; among steps that end on land the planets score about 48.5 and 50.3 % against
  Earth's 62.1 %.
- **Zoom.** Each province tile builds its own coarser parent disc and routes water on it;
  mountain rivers may change course while the tile is fitted and eroded, and the tile
  cache drops receivers and drainage areas, so windows route again. Two tiles can meet
  the same height target with valley floors kilometres apart. The river-line test
  compares B's lines with A's only.

**Four one-day diagnostics** on kept builds come before anything is built, because each
decides how much its gate will cost:

| | Diagnostic | Decides |
| --- | --- | --- |
| D1 | Replay the steep province pair of the [tile calibration miss](../regional-maps/2026-11-10-tile-calibration-miss.md) and find where the two tiles' courses of one stream first part, measured both ways, through the blend, two shifted windows and a child window | whether zoom needs a shared course per catchment (days), a new way to make province valleys (3–5 weeks), or can be parked |
| D2 | Matched catchments on the two large landmasses: late uplift, erodibility, runoff-weighted drainage area, channel distance to the outlet | whether a late lift can raise the high land without growing the imbalance |
| D3 | The sea floor recombined one part at a time on both kept 3.2M grounds, with and without the long wave, scored with the far-sea area held fixed beside the official count, shallow area in km² by setting | which parts earn their shallow area, and whether the depth gates pass without directionless noise |
| D4 | Continuity split into coastal and interior ranges, traced around bends, before and after the basin fill | whether ranges are lost in the forcing, the erosion, the basin fill or the measure |

D1 is new and its first recommendation; D2 to D4 sharpen steps the plan already had.
D4's split into coastal and interior ranges has since been measured
([what a drawn coast can meet](../relief/2026-12-03-where-high-ground-is-lost.md#follow-up-what-a-drawn-coast-can-meet-and-margin-ranges-on-a-smooth-arc));
the trace around bends and the comparison before and after the basin fill are open.

**Its follow-up, ranked:**

1. Automatic plateaus inherit the belt's cross-section and rise steadily. Reuse the
   finite late uplift that authored plateaus already have over a broad hinterland, with a
   cap on the total rise (an earlier uncapped trial made a 9,216 m massif); keep it only
   if the land above 2 km gains on both seeds while rough lowland and the imbalance hold.
2. The broad ocean noise buys a passing depth distribution. Freeze its amplitude while
   rises and plateaus are tested, then keep the smallest that improves depth scatter on
   both seeds.
3. A coastal bend can switch off a range and its trench together: one smoothed coastal
   arc for both, from a signed distance.
4. Tiles fit heights one by one where the disagreement is which valley carries the
   stream: one course per disputed catchment before either tile erodes.
5. One authored province smooths the uplift of all land: the forcing takes the median
   transition width of all authored nodes and diffuses uplift and erodibility over the
   whole land by half of it.
6. The river-line test should run both ways.

It would leave alone one field for swell and low (only its double use, hills off and
basin filled, is worth a test), the erodibility of belts and the snowline boost (which cut
an 11.3 km peak to 6.4–7.2 km), and the official far-sea count, with a fixed-area count
beside it. Its first ten days run the diagnostics, then the coastal arc and the capped
hinterland at 200k, each with a rule for parking it, and the strongest survivor at 3.2M.

**What was checked.** The consultation session read the code and documents at every place
the review cites, and each said what the review says: the plateau term, the shared swell
field and the erodibility of belts (`pipeline/planet_forcing.py`), the snowline boost in
the erosion kernel, the leading-edge signal and the unsigned coast distance, the two
margin noise fields and the long wave added after the fabric, the far-sea mask and the
straight-step continuity of the scorecard, the basin fill and the kept ground's two
surfaces, the tile cache, the parent disc per tile and the one-way line test, the
scorecard figures and v57's results at 800,000 nodes. On item 5 it found more than the
review said: the diffusion takes (half width / mesh spacing)² steps, so with the default
50 km it is 4 steps at 3.2M, 1 at 800k and none at 200k, and a wide transition on one
province softens every range of the planet; the effect on the owner's world is not
measured. Not checked: the review's arithmetic on the continuity counts, the 737 km and
95 % figures (which it took from the dated reports), and its estimates of effort.

**Ideas of this page that did not hold when tested** the same day:

- closed basins as base levels (L1's main part): 2–4 m of fill lies under today's high
  land ([report](../relief/2026-12-03-where-high-ground-is-lost.md));
- ranking branches by the planet's drainage area (Z2): it differs from the locally fuller
  branch at 115 of 209 junctions;
- belt continuity in the forcing (L3): 47 % where 50 % was asked.

**What it corrects.**

- **v57's gates.** Sections 1 and 7 said they pass. At 800,000 nodes, the only size v57
  was built at, S5 fails on both seeds and S6 on seed 1337; the gates pass on the 3.2M
  estimates, and no 3.2M build exists
  ([sea floor by age](../sea-and-coast/2026-11-26-sea-floor-by-age.md#built-on-2026-12-03)). Both
  sentences are corrected above.
- **Per-region uplift rescaling** (section 6, among the things not worth adopting) does
  not shape the automatic world: only authored or setting-implied height targets are
  corrected, so the calibration gives the author control and hides no mechanism.
- **Tiles** inherit the planet's uplift but erode with other drainage areas and without
  the planet's steep-channel and snowline terms (checked); unfitted province runs stood
  420–1,880 m RMS from their parents. The review infers that the fit makes up for this
  change of law and leaves the valley's position free; the test is the disagreeing pair
  with no fit, the starting fit alone, and production.
- **A plate-edge arc** for the margin ranges (L3 as phrased in section 6) would move them
  away from the coast; the arc to test is tied to the coast.
- **High ground, not the sea floor, is now the least certain gate.** Two of the three
  land ideas were set aside and the third fell short, and the code ties high land to the
  crests by construction.

**What this changes.** The answer stays: no other technique, a bounded continuation,
then move on. The diagnostics run first, and zoom gains a decision for the owner: if the
split survives into the map and one shared course does not hold valley depth and
discharge, 3–5 more weeks on province drainage or accepting valleys that overlapping
province maps draw differently. The plan follows in
[the gates' missing mechanisms](../../strategy/README.md#now-the-gates-missing-mechanisms).
Cheap tests from the blind answers worth adding to section 6:

- the ridge-normal profile of cooling curve, sampled age and final terrain, before the
  ridge crest is raised (problem 1);
- the unlimited-sediment fill of candidate plains, the most deposition can do, before L2
  is planned (problem 4);
- a child window with no detail seen at parent resolution on one ridge, to split the
  crest overshoot into interpolation and detail (problem 3);
- ten past changes replayed at both mesh sizes, to learn which cheap results can be
  trusted (problem 6).
