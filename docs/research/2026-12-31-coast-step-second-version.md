# A second version of the coast step: design before the trials

2026-12-31. The [coast step](../adr/0192-an-optional-coast-step-adds-inlets-and-islands-by-a-strength.md)
is in the product and passes its gates. This report works out what a better version should
do, from the literature and from figures the earlier trials left. **Nothing here has been
run on a mesh, and nothing in the product changes.** The owner asked for the theory first
and the trials together, once there is a batch; [the batch](#the-batch-of-trials) is at the
end. Each rule is marked *measured*, *published*, *derived* (arithmetic on the first two)
or *proposed*.

## What follows from it

1. **Islands should be copied from Earth, not drawn from noise.** Give each stretch of the
   drawn coast an Earth stretch of similar shape as its counterpart, and move that stretch's
   islands over as whole objects. Sizes, shapes, distances and patchiness are then Earth's
   by construction, which are the misses the noise has kept through four versions.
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

## 1. Islands copied from Earth

**What is wrong now** (*measured*, [trials](2026-12-11-coast-step-on-earth.md)): generated
islands lie 48 to 88 km off the line at the median by size class where Earth's lie about
110 km, the large ones are rounded, and the most intricate stretches are more intricate
than Earth's.

**The size law** (*derived* from the measured counts above 150 / 500 / 2,000 / 10,000 km²).
The number of land bodies above an area A falls as A^-k:

| Coast | k between the classes | k over all |
|---|---|---|
| Earth on the 12 km mesh | 0.54, 0.53, 0.54 | 0.54 |
| Earth's 25 km line | 0.00, 0.01, 0.08 | 0.03 |
| The step on that line, strength 1 | 0.57, 0.60, 0.49 | 0.55 |
| Aethelara as drawn | 0.00, 0.07, 0.46 | 0.20 |
| Aethelara, strength 1 | 0.40, 0.23, 0.45 | 0.35 |

- Earth keeps one exponent over the whole range, so one number checks all size classes.
- The published value for islands of 1 to 100,000 km² is about 0.65, with a slight bend
  ([Self-Affine Scaling of Earth's Islands](https://arxiv.org/html/2512.16659v1)). The mesh
  gives less, probably because it joins or loses small islands: compare mesh with mesh.
- The present step already has the right sizes on Earth's line. Its faults are shape and
  place, which no threshold on a noise will mend.
- Aethelara's drawing has the large islands and almost none of the small. At strength 1 it
  is still short between 500 and 10,000 km².

**The method** (*proposed*). [Image analogies](https://www.cs.princeton.edu/courses/archive/fall14/cos526/papers/hertzmann01.pdf)
learn a change from a pair of pictures and apply it to a third. Here the pair is Earth's
25 km line and Earth's real coast, and the third is the drawn coast. The project already
does this for relief ([ADR-0193](../adr/0193-relief-may-be-stitched-from-earths-patches.md)).
Islands make it easier, because they are separate objects and need no seams:

1. **Library.** Cut Earth's 25 km line into stretches of about 600 km. Keep for each: the
   land and sea around it, whether ice covered it, the relief behind it, its islands wholly
   outside the line as outlines, and its area of bays per km. The mesh has about 560 such
   islands above 150 km², 1.4 per 1,000 km of line.
2. **Match.** For each stretch of the drawn coast, rank the library's stretches, turned to
   the same direction and optionally mirrored, by how alike the land and sea around them
   are, then by ice and relief. Draw one of the best few by the seed, with a penalty for
   reuse.
3. **Move.** Carry each island over whole. Slide it along the local normal until it is as
   far from the drawn coast as it was from Earth's. Drop it if it touches land or would
   close a narrow water (the present rule stays).
4. **Strength.** Every island has a fixed random rank; strength S keeps the ranks below S.
   Above 1 a second counterpart adds its islands. So a higher strength only adds.
5. **Limit.** No island over 50,000 km², and none from more than 300 km out: three in ten
   of Earth's are, and most of those are oceanic, which the planet makes as volcanoes.

A counterpart without islands gives none, so patchiness needs no district noise. The same
counterpart can set how strongly the inlets of the stretch are cut, so that islands and
inlets agree in character.

**Risks.** A known group of islands might be recognised; mirroring and turning help. A
strongly curved drawn coast has few good counterparts. Earth's 390,000 km of line must serve
Aethelara's 330,000, so reuse matters. The fallback is the present noise.

## 2. Deltas at the mouths of great rivers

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

The second build lays its delta plains ([ADR-0150](../adr/0150-rivers-build-delta-plains.md))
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

With counterparts the same measure applies: the counterpart says how many islands of each
size a stretch should have, those already there are taken off, and the regional measure
scales the rest.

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
([ADR-0090](../adr/0090-regional-coast-detail-below-drawing-precision.md)). *Published* shares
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
- **Islands along the strike of drowned ranges** (Dalmatia). Real, but
  [described as very rare](https://link.springer.com/rwe/10.1007/1-4020-3880-1_107), and
  counterparts bring such islands along.
- **OpenStreetMap coastlines** as a library: share-alike licence. The mesh coast from the
  earlier trials is enough at 12 km. For finer coasts
  [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use) is public domain;
  any download needs the owner's word first.

## The batch of trials

In this order, each kept only if it passes. All on Earth's 3.6M mesh with the scouts already
on disk (about 3 GiB, a few minutes together), then Aethelara.

| Trial | Passes when |
|---|---|
| A. Regional measure, four widths | An endless width gives the shipped coast exactly. Earth's real coast gains under 10 % in length and under 5 % in islands. With half of Earth smoothed, that half comes within 10 % of what it gets when all is smooth |
| B. Volcanic islands seen | No new island within 30 km of a volcanic one; none exported |
| C. Deltas | 40 ± 5 % of mouths, 85 ± 5 % of load; coast ratio back in 1.5 to 1.8 with the new reach; land outside the line nearer 4.13 |
| D. Counterpart islands | Counts in all four classes within a quarter of Earth's on three seeds; size exponent 0.49 to 0.59; median distance 80 to 140 km; the most intricate tenth nearer Earth's 2.33 times the line than the 2.90 of ADR-0192's first gates. Then the owner's eye against the present noise |
| E. Strength by continent | Zero leaves that continent's shore unchanged; one strength for all equals the plain setting |
| F. Aethelara on its stepped coast, `--relief stitched`, 3.2M nodes | Loses no gate that the unstepped build passes. Not yet done for any relief: only Earth's pair was scored |

F is one build of about ten minutes and 9 GiB and is worth doing only once A to E are
settled. If D fails, A to C and E stand without it.

## Rerun

`artifacts/research-notes/coast-regional/`: `theory.py` gives the size exponents, the valley
rule and the fitted chance of a delta (seconds, no mesh). `trial.py` is trial A, written and
not run; `coast_step.patch` is the rule of section 3; `RESUME.md` has the commands.
