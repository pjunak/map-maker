# Decisions: Regional maps and zoom

## D25 — verified parent replay, residual detail, bilinear bubbles and history-conditioned refinement

**Disposition and conclusion**

**Used** parent identity/replay infrastructure; residual detail remains **experimental**.
**Rejected trial T03:** preserving bilinear means damaged authored structure and channels.
Same-field overlap is not independent enrichment or history replay.

**Evidence / reason to revisit**

[T03](retired.md#t03---preserve-parent-means-with-bilinear-bubble-detail),
parent reference, shared-edge
detail, LE6, [nested
levels](../research/regional-maps/2026-10-19-nested-regional-levels.md). **M6:** planet regional tiles (ADR-0086) are the
current path; nested levels need boundary/downsample/fine-flow controls; tiles are seeded from
smooth (Clough-Tocher) parent fields, since triangle-linear seeds left the parent's triangles as
creased facets
([report](../research/regional-maps/2026-10-12-straight-display-lines.md#faceted-regional-relief--2026-10-14)).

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
[report](../research/regional-maps/2026-10-12-straight-display-lines.md#straight-regional-rivers--2026-10-18)). Flat
resolution, routing over display relief (filled land 1 % to 11 %) and a plain domain warp (folds
by steepness 0.15, weak below) were rejected
([T20](#t20---straighten-regional-rivers-in-routing-over-display-detail-or-by-a-plain-warp)).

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
[T21](#t21---hold-regional-basin-plains-at-the-sampled-parent-surface-or-refill-them)).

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
[T23](#t23---carry-a-big-rivers-course-through-every-regional-level)).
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
[report](../research/regional-maps/2026-10-26-sphere-routing-grid.md)). HEALPix, icosahedral grids and H3, jittered nodes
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
[report](../research/regional-maps/2026-10-26-world-fixed-tile-nodes.md)). Nodes within 0.4 of a cell, as routing cells
are, bent flow up to 5° towards the grid's axes (1.4° anywhere in the cell, 0.5° on the
lattice).

**2026-10-27:** display valleys are carved on the routing cells. Windows had carved their
shading relief D8 over their own pixels, which drew straight grooves at 0°, 45° and 90° down
smooth slopes in 20-30 km maps; carved on the cells their hydrology builds, they branch like
gullies, at the same cost per window and faster renders ([ADR-0112
revision](../adr/0112-regional-waters-on-sphere-cells.md#revision-2026-10-27-display-valleys-on-the-cells),
[report](../research/regional-maps/2026-10-27-display-valleys-on-cells.md)). Sharing uplift corrections between
overlapping tiles helped some pairs and hurt others, and a larger halo barely helped
([T24](#t24---share-uplift-corrections-between-overlapping-regional-tiles)).

**2026-10-27:** every level takes the planet's sediment basins, lakes and uplift, erodibility
and runoff where its relief holds them, the point the relief warps carry each of its points to,
as its channels and plain were taken; windows find lake cores where their own warp shows each
cell. Sampled in place, finer tiles held lakes and stopped uplift a warp displacement (1.5 km on
average at level 1) off the coarser relief's lake basins and plains. On Aethelara, lake shores
moved 487 m on average between region and province maps instead of 724 m (overlap 94.8 % against
92.4 %), and 100 m instead of 187 m to the local map (`planet-blended-tiles-v21`, [ADR-0106
revision](../adr/0106-wind-regional-valleys-below-the-tile-mesh.md#revision-2026-10-27-fields-follow-the-warp),
[report](../research/regional-maps/2026-10-27-fronts-and-shores-between-levels.md)). Climate, coast, volcanoes and wonders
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
[report](../research/regional-maps/2026-11-08-threshold-tile-calibration.md)). A slope-limited calibration model, wider
fits and runs resumed from the first run did not settle the tiles
([T26](#t26---calibrate-threshold-tiles-with-a-slope-limited-model-wider-fits-or-runs-resumed-from-the-first)).

**2026-11-10:** the relief warp bends an octave fully only up to three spacings of its level and
not from six. Bending every octave, it folded the valleys province and local tiles resolve into
marbled swirls: on Aethelara's steepest range the most sinuous tenth of river paths stood at
1.47 (province) and 1.45 (local) against the Annapurna's 1.37 and 1.28, now 1.40 and 1.41;
tapers from two spacings straightened the same belt's local rivers below every Earth range
(`planet-blended-tiles-v24`,
[ADR-0123](../adr/0123-relief-warp-spares-octaves-a-level-resolves.md),
[report](../research/regional-maps/2026-11-10-relief-warp-octaves.md)).

**2026-11-10:** after its last calibration run each tile closes what it still misses of its
parent, moving ground over two valley spacings where uplift built relief; rivers cut through
where it rises. Overlapping province tiles had disagreed by their own misses, not for want of an
exchange: at the steepest range they agreed within 5 m and all missed their parent alike. Now
they differ by 28.5 m on average at the basin front instead of 47.6 m and 17.8 m at the volcano
instead of 45.3 m, local maps stand on their province within 9 m RMS in 5 km means instead of
221 m, and relief below the fit width is kept; closing at the parent spacing erased the tiles'
own valleys (relief −26 to −30 %) (`planet-blended-tiles-v25`,
[ADR-0124](../adr/0124-close-each-tiles-calibration-miss.md),
[report](../research/regional-maps/2026-11-10-tile-calibration-miss.md)).

**2026-12-03:** windows cut each main stem at every confluence and smooth and wind each stretch
from its own nodes, so overlapping windows draw a confluence's lines alike whichever branch
continues: 0 of 7,568 points over 1 m apart where four lay up to 306 m apart; widths and bends
still follow each window's water, by at most 0.03 pixel (`planet-blended-tiles-v41`, [ADR-0112
revision](../adr/0112-regional-waters-on-sphere-cells.md#revision-2026-12-03-main-stems-drawn-in-stretches),
[ADR-0149
revision](../adr/0149-inherited-rivers-bring-what-they-gathered-beyond-the-rim.md#revision-2026-12-03-where-windows-still-rank-a-confluence-differently)).
Ranking branches by the planet's area
([T34](#t34---rank-confluence-branches-by-the-planets-area)) and
holding an inherited river to a course fixed to the world
([T35](#t35---hold-an-inherited-river-to-a-course-fixed-to-the-world))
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
([T36](#t36---the-planets-erosion-terms-or-a-linear-start-fit-in-regional-tiles),
[report](../research/regional-maps/2026-12-03-regional-agreement-on-steep-ground.md)). Only shared context (corrections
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
[report](../research/relief/2026-12-04-the-coastal-crest-in-the-product.md#7-what-the-full-suite-found-on-the-new-relief)).
A floor at the planet's course line in a tile's erosion would narrow the entry dip of a tile's
course on a low reach (65.9 m to 35.2 m) but loses the level-2 window's course: not adopted
([T45](#t45---a-floor-at-the-planets-course-line-in-a-tiles-erosion));
the dip is accepted for now.

## D30 — regional lake shores: relief flood with refined outlines; cover gate, smooth or distance cover

**Disposition and conclusion**

**2026-12-03:** within a parent lake's outline (cover above 0) the parent's level holds the
water: ground at or below it, connected to the lake's core, is lake without the window's spill
test, which stays beyond the outline. A window whose routing rim crossed a lake's bed below its
level had drained the lake through the rim, so on a 3.2M-node planet of v56 one province window
dropped 76 km² that its neighbours drew. Lake drawn in one window only on shared ground fell from
2.51 % to 0.84 % of the lake area; a lake that three nearby windows had cut alike grows by
204–491 km² in each. Water confined to the outline everywhere, a rim walled at the level inside
the outline and every rim cell walled at the nearest lake's level were rejected
([T37](#t37---decide-a-parent-lake-in-a-window-by-the-cover-or-by-a-walled-rim);
`planet-blended-tiles-v44`, [ADR-0092
revision](../adr/0092-regional-lakes-fill-the-regional-relief.md#revision-2026-12-03-within-the-parents-outline-the-level-holds-the-water),
[report](../research/regional-maps/2026-12-03-regional-agreement-on-steep-ground.md#4-what-depends-on-the-window)). River
heads and the pond test still follow a window's routing reach (accepted for now).

**2026-12-30:** a lake spreads at its own level only, and its basin fills to that level. Taking the
nearest lake's level had let a great river run over a divide into a salt lake
(`planet-blended-tiles-v47`, [ADR-0092
revision](../adr/0092-regional-lakes-fill-the-regional-relief.md#revision-2026-12-30-a-lake-spreads-at-its-own-level-only)).

**2026-11-15:** closed lakes are saline water at the area their balance gives them on every map,
never dry salt pans; only dry closed hollows are playas, drawn as mottled crust, clay and damp
mud ([report](../research/relief/2026-11-15-benches-shields-and-closed-lakes.md)).

**2026-11-10:** lakes below the planet mesh: a density fitted to Earth's (HydroLAKES, WorldClim)
at world-fixed sites, dug as basins on top of the tiles and carved to their footprint's lowest
ground; such hollows fill to within 0.5 m of their spill and sediment never fills them, and
every hollow gathers its catchment's Budyko runoff instead of 0.3 m a year. Basins of fixed
depth filled 15 % of their area at the region level
([evidence](../research/regional-maps/2026-11-10-lakes-below-the-planet-mesh.md), ADR-0126). **Used (experimental):**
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

[Lake shores report](../research/regional-maps/2026-10-12-regional-lake-shores.md), [nested
levels](../research/regional-maps/2026-10-19-nested-regional-levels.md). Revisit when tiles regenerate lakes (lake beds,
storage) or when shores should follow sub-tile display relief.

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
[report](../research/regional-maps/2026-10-12-straight-display-lines.md#straight-regional-rivers--2026-10-18)).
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
([report](../research/regional-maps/2026-10-27-display-valleys-on-cells.md#shared-uplift-corrections)).
Revisit only with a joint solve or iterated exchange between neighbouring tiles.

**Follow-up (2026-11-10).** No exchange was needed: overlapping tiles disagreed by
each tile's own miss of its parent, which every tile now closes alone after its
last run ([ADR-0124](../adr/0124-close-each-tiles-calibration-miss.md),
[report](../research/regional-maps/2026-11-10-tile-calibration-miss.md)).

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
([report](../research/regional-maps/2026-10-29-fine-level-drainage-against-reference-terrain.md#what-remains)).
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
([report](../research/regional-maps/2026-11-08-threshold-tile-calibration.md)).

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
density they scale ([report](../research/regional-maps/2026-11-10-lakes-below-the-planet-mesh.md)).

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
([report](../research/regional-maps/2026-11-10-oxbow-lakes-beside-meandering-rivers.md)).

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
([report](../research/regional-maps/2026-11-10-meanders-that-agree-between-overlapping-windows.md)).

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
rework is parked ([report](../research/regional-maps/2026-12-03-regional-agreement-on-steep-ground.md#2-why-the-tiles-part)).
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
[report](../research/regional-maps/2026-12-03-regional-agreement-on-steep-ground.md#4-what-depends-on-the-window)).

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
[report](../research/relief/2026-12-04-the-coastal-crest-in-the-product.md#7-what-the-full-suite-found-on-the-new-relief)).
