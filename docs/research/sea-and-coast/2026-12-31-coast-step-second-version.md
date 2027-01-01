# A second version of the coast step: design before the trials

2026-12-31. The [coast step](../../adr/0192-an-optional-coast-step-adds-inlets-and-islands-by-a-strength.md)
is in the product and passes its gates. This report works out what a better version should
do, from the literature and from figures the earlier trials left. The owner
asked for the theory first and the trials together, once there is a batch;
[the batch](#the-batch-of-trials) is at the end. **The islands of section 1 have since
replaced the noise in the product**
([ADR-0192](../../adr/0192-an-optional-coast-step-adds-inlets-and-islands-by-a-strength.md#refinement-2026-12-31-islands-made-one-by-one));
**Section 2 was measured and dropped, and headlands took its place**
([headlands and deltas](2026-12-31-headlands-and-deltas.md)). The rest is not built. Each rule is marked
*measured*, *published*, *derived* (arithmetic on the first two), *tried* or *proposed*.

## What follows from it

1. **Islands should be made one by one, in chains, not cut out of a noise.** Earth's are
   long, parallel and in line with each other; the step's are round and lie at random. A
   trial generator that uses only Earth's statistics, and no outline of Earth, matches
   Earth's sizes, shapes, distances, crowding and chains on seeds it was not tuned on.
2. **Great rivers should end in deltas, not inlets.** The step drowns every river alike.
   On Earth 40 % of river mouths have a delta, and those rivers carry 85 % of the sediment.
3. **Existing detail should be measured by region,** so that a detailed continent no longer
   takes islands and inlets from a smooth one. The rule is written, not yet tried.
4. **Strength by continent** is the simplest control over where the step works. Continents
   are already assigned in every world; a painted mask can wait.
5. **The step does not see volcanic islands** that the planet makes itself. A build keeps
   them apart from its land, so the step neither counts nor avoids them.
6. **Below 12 km the coast needs types,** and that belongs to the zoomed maps: fjords, and
   barrier islands and lagoons, are all narrower than a node of the planet.

## 1. Islands made from Earth's statistics

A first draft proposed to move Earth's own islands onto the drawn coast. The owner turned
that down: a known island could be recognised. So Earth supplies numbers only, and every outline is made.

**What Earth's islands are like** (*measured* on the 12 km mesh: islands of 150 to
50,000 km², wholly off Earth's 25 km line and within 300 km of it; 327 of them, and 126 more
further out). The last column is the trial generator below, on
seeds that were not used to tune it.

| Measure | Earth | Step as shipped, 3 seeds | Made, 6 seeds: mean (range) |
|---|---|---|---|
| Islands within 300 km | 327 | 418 to 489 | 327 (given) |
| Size exponent, 150 to 2,000 km² | 0.61 | 0.56 to 0.60 | 0.61 (0.61 to 0.62) |
| Length over width, median | 2.1 | 1.6 to 1.7 | 2.1 (2.0 to 2.2) |
| Length over width, longest tenth above | 3.5 | 2.5 to 2.8 | 3.3 (3.1 to 3.5) |
| Share of its hull an island fills, median | 0.79 | 0.84 to 0.86 | 0.78 (0.77 to 0.79) |
| Gap to the line, median km | 60 | 52 to 57 | 62 (56 to 67) |
| The same, islands of 2,000 km² and more | 67 | 50 to 54 | 66 (60 to 74) |
| Gap to the line, furthest quarter beyond, km | 114 | 104 to 118 | 97 (85 to 103) |
| Long neighbours within 400 km that are parallel (chance 0.33) | 0.53 | 0.34 to 0.44 | 0.55 (0.33 to 0.67) |
| Islands in line with a long one's axis, within 150 km (chance 0.33) | 0.53 | 0.31 to 0.39 | 0.49 (0.40 to 0.61) |
| The same within 300 km | 0.48 | 0.32 to 0.37 | 0.47 (0.41 to 0.53) |
| Crowding at 60 to 120 km (1 = thrown at random at the same gaps) | 3.6 | 2.5 to 2.7 | 3.5 (3.0 to 4.2) |
| Crowding at 240 to 480 km | 2.1 | 1.2 to 1.6 | 1.7 (1.4 to 2.3) |

Shape is measured from 1,100 km² up (100 islands on Earth); smaller ones are under eight
nodes. Counts are lower than in the earlier trials (about 560 islands off the line), because
land is joined here by the distance between nodes and areas are node counts. Compare within
the table only.

**What that says:**

- **Islands come in lines.** They are long, parallel to their neighbours, and lie along each
  other's axis: the tops of drowned ridges and arcs. A noise that is alike in every
  direction cannot do this, and it is the clearest fault of the present step.
- **They do not follow the shore.** The long axis lies within 30° of the shore's direction in
  33 % of islands of 1,100 to 3,000 km², which is chance, and in 45 % of larger ones.
- **The kind of coast says little.** Earth has 0.84 islands per 1,000 km of line. Former ice
  gives 0.63, the rest 0.87; active margins 0.86, passive 0.83; without former ice, low
  coasts 0.7, middling 1.3, hilly 0.6. By latitude it runs from 0.6 to 1.5 with no trend.
  The skerries that former ice is known for are below the mesh. Broad random
  districts are therefore as good a guide to place as any field of a build.
- **The step puts Earth's whole number of islands near the shore.** It matches 453, of which
  126 lie beyond 300 km. Near the shore it makes a quarter to a half too many. The far ones
  are mostly oceanic, and the planet makes volcanoes of its own (section 5).

*Published* for comparison: exponent about 0.65 for 1 to 100,000 km², and perimeters that
grow as area^0.52, so small islands are smooth
([Self-Affine Scaling of Earth's Islands](https://arxiv.org/html/2512.16659v1)). Pacific
islands are clustered "mostly in linear patterns"
([Nunn et al. 2016](https://link.springer.com/article/10.1186/s40562-016-0041-8)).

**The generator** (*tried* in a research script, now in `pipeline/coast_islands.py`). It makes islands one by
one instead of cutting them out of a noise:

1. **Number and size.** 0.84 per 1,000 km of line at strength 1. Sizes from 150 to
   12,000 km², spread evenly over the law N(>A) ∝ A^-0.43 cut off at the top, which gives
   Earth's 0.61 below 2,000 km². Any first part of the list covers the law as well.
2. **Place.** Three in five stand alone: a gap from the shore drawn from Earth's spread, at a
   spot weighted by districts of 3,000, 1,200 and 500 km. The rest join a chain: from an
   island already there, a step of about 170 km along its axis (one in six beyond 340 km),
   20 km to either side. Of several such places the one with a likely gap from the shore is
   preferred, and an island that already has followers is chosen less often, so that chains
   run on instead of clumping.
3. **Direction.** From a smooth field that turns over about 2,500 km, with 15° of scatter. A
   chain member takes its parent's direction.
4. **Shape.** An ellipse of drawn length over width (median 2.4), bent a little like an arc,
   roughened by noise in proportion to its size. It grows node by node from its middle, best
   ground first, until it has its size. So it is one piece and never touches other land.
5. **Strength** is how many of the list stand. Every island has its own random stream and is
   placed after those before it, so a higher strength only adds (checked: strength 2 keeps
   all islands of strength 1).
6. **Islands already drawn** take the first places of their size class, so a class that is
   full gets none. Long ones can start a chain.
7. **Volcanic islands** keep 30 km of water around them (trial B).

Without chains the share in line stayed at chance (0.24 to 0.34). Chance drawn towards the
axis of older islands gave 0.31 to 0.48 and crowded them; so did chains with steps of 100 km.

**On Aethelara** (*tried*, drawn coast with the shipped step's inlets, two seeds). The share
is 294 islands; the drawing has 3 of 150 to 500 km², 17 up to 2,000 and 94 up to 12,000.

| Measure | As drawn | Step as shipped | Made, 2 seeds |
|---|---|---|---|
| New islands | | 235 | 212, 212 |
| Islands by the three classes | 3, 17, 94 | 87, 121, 139 | 141, 94, 94 and 142, 93, 94 |
| In line within 150 km | 0.30 | 0.32 | 0.48, 0.48 |
| In line within 300 km | 0.41 | 0.38 | 0.45, 0.49 |
| New islands within 30 km of a volcanic one | | 1 | 0, 0 |

The step adds 45 more large islands to a drawing that already has more than its share. The
generator adds small ones only, mostly about the drawn islands. That changes the map less at
strength 1; strength 2 adds 474.

**In the product** three things differ from the script, whose figures are above. Areas and
coast lengths are the mesh's own, which also see islands of one node: Earth then has 392 near
islands instead of 327, and the calibration is 1.09 per 1,000 km of the line the step
measures against, with an exponent of 0.48. Intricate stretches get fewer islands. The inlets
reach 12 km instead of 10. On the three seeds of the gates, against Earth: length over width
2.0 to 2.2 (2.1), gap 60 to 64 km (60), in line within 150 km 0.42 to 0.49 (0.53) and within
300 km 0.42 to 0.52 (0.48), crowding at 60 to 120 km 2.4 to 3.6 (3.6).

**Limits.** Single seeds scatter: two of six fall just below trial D's gate for the share in
line (0.41 against 0.43), and Earth itself is one draw of 243 pairs. The furthest quarter of
islands lies too near. The strikes of ranges are not used yet: where a build has them, the
direction should follow them, so that a range seems to run on under the sea. Finer shapes
belong to the zoomed maps (section 6). The regional rule of section 3 is not joined to it:
drawn islands are counted for the whole world.

**The size law over all land bodies** (*derived* from the earlier trials' counts above 150 /
500 / 2,000 / 10,000 km²; N(>A) falls as A^-k):

| Coast | k between the classes | k over all |
|---|---|---|
| Earth on the 12 km mesh | 0.54, 0.53, 0.54 | 0.54 |
| Earth's 25 km line | 0.00, 0.01, 0.08 | 0.03 |
| The step on that line, strength 1 | 0.57, 0.60, 0.49 | 0.55 |
| Aethelara as drawn | 0.00, 0.07, 0.46 | 0.20 |
| Aethelara, strength 1 | 0.40, 0.23, 0.45 | 0.35 |

Aethelara's drawing has the large islands and almost none of the small. At strength 1 it is
still short between 500 and 10,000 km².

## 2. Deltas at the mouths of great rivers

> Not adopted. [Earth's mouths](2026-12-31-headlands-and-deltas.md#measured-on-earth) have less land
> outside the line than its other shores, and the step leaves as many of them without a bay.

**On Earth** (*published*):

- Of 5,399 rivers over 50 m wide, 40 % have a delta, one per 300 km of shore, and those
  carry 85 % of the measured sediment. Load, discharge and catchment raise the chance;
  waves and tides lower it ([Caldwell et al. 2019](https://esurf.copernicus.org/articles/7/773/2019/)).
- About 80 % of deltas are shaped mainly by waves, 10 % by tides and 10 % by the river, but
  the large ones mostly by river and tide ([Nienhuis et al. 2020](https://www.nature.com/articles/s41586-019-1905-9)).
- 1,718 deltas hold 830,000 km² ([Nienhuis 2026](https://onlinelibrary.wiley.com/doi/full/10.1029/2026AV002503)).

**A physical rule was tried on paper and rejected** (*derived*). A valley drowned to depth H
by a river of slope S is H/S long, and sediment fills it from the head; whatever is not
filled is the inlet, and what overflows is the delta. With valley widths and depths near
those of [Wang et al.](https://eprints.whiterose.ac.uk/id/eprint/143288/1/wang%20et%20al_2019_sedimentology.pdf)
and 7,000 years of still sea it explains why load matters more than size. But no depth or
erosion rate tried gave both 40 % and 85 %, and of ten Mediterranean and Black Sea rivers
([Besset et al. 2017](https://online.ucpress.edu/elementa/article/doi/10.1525/elementa.139/112409/River-delta-shoreline-reworking-and-erosion-in-the))
it left eight without a delta that all have one, the Danube and the Nile among them.
Some of those loads are cut by dams, but the Danube would need more than three times its own.

**The rule instead** (*proposed*, fitted to the two published figures). A river with
sediment load Q has a delta with the chance

> P = 1 / (1 + (Q₀ / Q)^0.6)

with Q₀ about 2.5 times the median load of the mouths. It gives 40 % of mouths and 85 % of
sediment for all four assumed spreads of erosion rates tried, each with its own fit (an
exponent of 0.5 to 0.6, Q₀ of 2.4 to 2.8 medians). A fixed random number per mouth decides, so the seed
and strength do not reshuffle it. The load comes from the build's uplift summed down its
rivers, as the sea floor's delta shelves already do.

- **A river with a delta gets no inlet** at strength 1. Inlets elsewhere must then reach
  further to keep Earth's coast length: if they lose length in step with their number, the
  reach goes from 10 to about 17 km, to be fitted.
- **It pushes the coast out.** In the ten rivers above a quarter of the delta area lies
  beyond the old shore. For the world that is about 210,000 km², or 0.53 km² per km of
  line. The step now makes 3.06 km² per km of land outside the line and Earth has 4.13, so
  deltas would close half that gap.
- **Shape.** A half disc of the delta's protruding area at the mouth; one of 1,000 km² has a
  radius of 25 km, two nodes. Only deltas above roughly 600 km² show on the mesh.
- **Tides and waves** are not in the planet. Leave them out at first and add only an open or
  sheltered shore later, from the width of the sea around the mouth.

The second build lays its delta plains ([ADR-0150](../../adr/0150-rivers-build-delta-plains.md))
on whatever coast it gets, so a delta that juts out receives low ground without a change.
If its river moves, the delta stays as a low cape: the same risk as an inlet that loses its
river (one in five).

## 3. Existing detail by region

The three measures of ADR-0192's item 6 are single numbers for the world. *Proposed:* take
each around every 300 km district, weighting other districts by a Gaussian of 2,000 km. As
the width grows this becomes the present rule, which gives an exact regression check.

The width is a real trade-off (*derived*). Where Earth's own coast is bare, as in West
Africa, a narrow measure calls it unfinished and adds islands. Earth's real coast must gain
under a tenth, which sets the least width; a detailed and a smooth half must not affect each
other, which sets the greatest. Candidates: 1,000, 2,000, 3,000 and 5,000 km.

The islands of section 1 use the same measure: it scales their number in each district by
what the drawing still lacks.

## 4. Strength by continent

*Proposed:* `world coast BUILD --strength 0.8 --continent "Name=1.5"`, and a small table in
the panel. Every shore belongs to the nearest drawn continent, as new islands already do on
export. The strength is blended over 300 km of coast where two continents meet. This needs
no new file format and answers most wishes a painted mask would. Zero leaves a finished
coast alone.

## 5. Volcanic islands

*Measured* on the stitched v73 build: 211 volcanoes emerge, 208,000 km² in all, and none of
it is in the build's `land` (it is in `volcanic_island`). About a quarter lies within 300 km
of the drawn coast. The step reads `land` only. So it can raise an island on or beside a
volcano, and does not count volcanoes as islands already there. *Proposed:* read the mask,
count its bodies in the regional measure and keep 30 km of water around them. They must not
enter the exported drawing, since the next build makes its own.

## 6. Types of coast below 12 km

For the zoomed maps, which now add the same roughness everywhere
([ADR-0090](../../adr/0090-regional-coast-detail-below-drawing-precision.md)). *Published* shares
of Earth's shore, which depend on how finely it is measured:

| Source | Shares |
|---|---|
| [Dürr et al. 2011](https://link.springer.com/article/10.1007/s12237-011-9381-y) | small deltas 32 %, tidal systems 22 %, fjords 26 %, lagoons 8 % |
| [Nyberg and Howell 2016](http://onlinelibrary.wiley.com/resolve/reference/XREF?id=10.1016%2Fj.marpetgeo.2015.11.025) | built by sediment 28 %, rocky 72 %; fjords about 41 % of the length |
| [Stutz and Pilkey 2011](https://today.duke.edu/2011/04/barrier) | barrier islands along a tenth, 10 km long on average, 5 km in the Arctic |

*Proposed* types, all from fields a build has:

| Type | Where | Shape |
|---|---|---|
| Fjord | former ice and steep relief behind the shore | valleys flooded far inland, 2 to 5 km wide, width growing as drainage area^0.12–0.20 ([Bernard et al. 2021](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2021GL093101)) |
| Skerries | former ice and low hard ground | many small islets, rough shore |
| Built coast | low, on sediment, outside former ice | smooth shore, barrier islands and lagoons on part of it |
| Rocky | the rest | as now |

This is a package of its own. It changes regional tiles, not the coast step, and comes after
the sections above.

## Left out

- **Ice inside the inlet rule.** Fjords are below the mesh; the present weight for former
  ice stays.
- **Copying Earth's islands** as outlines: they could be recognised (the owner's decision).
- **OpenStreetMap coastlines** for finer statistics: share-alike licence. The mesh coast from
  the earlier trials is enough at 12 km. For finer coasts
  [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use) is public domain;
  any download needs the owner's word first.

## The batch of trials

In this order, each kept only if it passes. All on Earth's 3.6M mesh with the scouts already
on disk (about 3 GiB, a few minutes together), then Aethelara.

| Trial | Passes when |
|---|---|
| A. Regional measure, four widths | An endless width gives the shipped coast exactly. Earth's real coast gains under 10 % in length and under 5 % in islands. With half of Earth smoothed, that half comes within 10 % of what it gets when all is smooth |
| B. Volcanic islands seen. **Done** for the water around them; they are not counted as islands | No new island within 30 km of a volcanic one; none exported |
| C. Deltas. **Dropped** after measuring Earth's mouths; [headlands and coves](2026-12-31-headlands-and-deltas.md) are in the product | 40 ± 5 % of mouths, 85 ± 5 % of load; coast ratio back in 1.5 to 1.8 with the new reach; land outside the line nearer 4.13 |
| D. Islands made in chains. **Done and in the product**; some seeds miss the share in line by up to 0.02 | On seeds not used for tuning, within 300 km of Earth's line: number within a tenth of Earth's; size exponent 0.5 to 0.7; median length over width 1.9 to 2.4; median gap 50 to 75 km; share in line 0.43 to 0.58 within 300 km; crowding at 60 to 120 km 2.7 to 4.5. A higher strength only adds. Then the owner's eye against the present noise |
| E. Strength by continent | Zero leaves that continent's shore unchanged; one strength for all equals the plain setting |
| F. Aethelara on its stepped coast, `--relief stitched`, 3.2M nodes | Loses no gate that the unstepped build passes. Not yet done for any relief: only Earth's pair was scored |

F is one build of about ten minutes and 9 GiB and is worth doing only once A to E are
settled. If D fails, A to C and E stand without it.

## Rerun

`artifacts/research-notes/islands/`: the measures, the trial generator and the picture of
sections 1 and 5 (`RESUME.md`; a minute, about 1 GiB).

`artifacts/research-notes/coast-regional/`: `theory.py` gives the size exponents, the valley
rule and the fitted chance of a delta (seconds, no mesh). `trial.py` is trial A, written and
not run; `coast_step.patch` is the rule of section 3; `RESUME.md` has the commands.
