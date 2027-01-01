# Headlands and deltas for the coast step

2026-12-31. After its [islands](2026-12-31-coast-step-second-version.md#1-islands-made-from-earths-statistics)
the [coast step](../../adr/0192-an-optional-coast-step-adds-inlets-and-islands-by-a-strength.md)
made a third of Earth's land outside the line. The design expected headlands and deltas to
close the gap.

## What follows from it

1. **Deltas need no rule at this scale.** Earth's river mouths have less land outside the
   line than its other shores, at every size of river, and as many mouths without a bay as
   the step leaves.
2. **Headlands were missing, and so were their mirror image, wide low bays.** Earth's shore
   stands out and falls back alike: the same number, areas and shapes.
3. **One maker now does both,** from Earth's numbers and no outline of Earth. It is in the
   product as `inlets-headlands-coves-and-islands-v3`.
4. **Inlets became rarer and longer,** as Earth's estuaries are: most stretches have hardly
   any, a few have long ones.
5. **Above strength 1 the funnels are narrower.** They merged and drowned whole districts.

## Measured on Earth

Earth's coast on the 3.6M mesh (12 km) against itself smoothed over 25 km, the line of
390,000 km. A headland is a body of land outside the line that hangs on it, a bay the same of
the sea.

| Per 1,000 km of line | under 300 km² | 300 to 1,000 | 1,000 to 3,000 | above |
|---|---|---|---|---|
| Headlands | 5.7 | 2.0 | 0.30 | 0.01 |
| Bays | 5.2 | 1.7 | 0.30 | 0.06 |

- **Area:** 2.42 km² per km of line for headlands, 2.43 for bays.
- **Size law:** the number above an area A falls as exp(−√A / 6.94 km). One formula fits every class, and it
  does not depend on the mesh once half a node is the least area.
- **Shape:** at 300 to 1,000 km² a headland sits on 38 km of shore and reaches 17 km out, so it is a wide low
  bump. At 1,000 km² and more it is 46 km by 38 km. Bays are the same up to 3,000 km². The 22 larger ones
  reach 141 km inland through a mouth of 41 km: the estuaries.
- **Place:** large headlands stand where the shore already bulges (land share within about 40 km 0.33,
  any shore 0.56), and bays where it falls back. Otherwise they lie at random: the count in cells of
  300 km varies as chance would have it (variance over mean 0.8).

**River mouths** (HydroRIVERS outlets of 1,500 km² and more, moved to the line):

| Within 30 km | Land outside, km² | Bay, km² |
|---|---|---|
| Any shore | 140 | 164 |
| Mouths of 1,500 to 5,000 km² | 90 | 192 |
| 5,000 to 20,000 | 85 | 198 |
| 20,000 to 100,000 | 96 | 217 |
| 100,000 to 500,000 | 107 | 230 |
| above | 113 | 227 |

Of the mouths above 100,000 km², 48 % have no bay within 25 km on Earth and 51 % had none in
the step. So the design's rule by sediment load has nothing to correct here. *Limit:* a delta
wider than about 50 km survives the smoothing and is part of the line, so this says nothing
about whether a drawing should have one. The second build lays delta plains at the mouths of
its rivers whatever the coast ([ADR-0150](../../adr/0150-rivers-build-delta-plains.md)).

## The maker

`pipeline/coast_spurs.py` lets one side of the shore grow into the other. Coves are headlands of the sea.

1. **Number and size** from the law above, up to 4,000 km² for headlands and 1,000 km² for coves, since the
   inlets are the larger bays.
2. **Place:** any shore, the larger the more it must bulge already. Small ones prefer notches.
3. **Shape:** half an ellipse on the shore, wider than long when small and longer than wide when
   large, slightly rough, grown node by node.
4. **A spur hangs on one stretch of shore.** One that would touch another is dropped, so
   no strait is closed and no neck cut. No cove takes the ground a headland hangs on. Headlands
   stay 30 km from volcanic islands.
5. **Strength** picks from one list laid out for strength 2, so more strength only adds. It uses the
   measure of existing detail that the inlets use.

## Result

Earth's 25 km line at strength 1, seeds 20261006, 1337 and 4242:

| Measure | Earth | Before | Now |
|---|---|---|---|
| Coast length over the line | 1.59 without far islands, 1.64 in all | 1.53 to 1.56 | 1.63 to 1.65 |
| Land outside the line, km² per km | 4.13 in all | 1.3 | 3.56 to 3.61 |
| Bays inside the line, km² per km | 2.89 | 2.0 to 2.2 | 2.53 to 2.65 |
| Headlands per 1,000 km, by the four classes | 5.7, 2.0, 0.30, 0.01 | 0 | 5.2 to 5.3, 1.9 to 2.0, 0.23 to 0.27, 0.01 to 0.03 |
| Bays per 1,000 km | 5.2, 1.7, 0.30, 0.06 | 2.3, 1.4, 0.48, 0.04 (one seed) | 3.9 to 4.0, 1.8 to 1.9, 0.27 to 0.41, 0.03 to 0.05 |
| Headlands of 300 to 1,000 km²: shore by reach | 38 by 17 km | none | 37 by 17 km (one seed) |
| Land bodies above 150 km² | 467 near, 620 in all | 453 to 460 | 425 to 439 |

- **Earth's real coast** as input gains 4 % in length and 14 land bodies of 620.
- **Strength:** 1.12, 1.29, 1.63 and 2.29 times the line at 0.25, 0.5, 1 and 2. Each keeps what the one below made.
- **Aethelara** (stitched v73): the coast is 1.19 times as long at strength 1 (1.17 before), with 310,000 km² of
  new sea and 460,000 km² of new land. Alone, headlands and coves add 6 % to its length, islands 7 %, inlets 6 %.
- **Funnels at strength 2:** the inlets drowned 2.57 million km² of Aethelara before this change and 1.48 million
  with the new reaches. With mouths of 30 km instead of 80 they drown 0.60 million and the coast is longer.

**Limits.** Inlets are one node wide, so bays of 1,000 to 3,000 km² are narrower and longer than
Earth's (23 by 88 km against 42 by 43). Small bays are a quarter too few. An island can touch a
headland and become part of it, which is why there are fewer bodies than before.

## The second build's rivers

Run on 2027-01-01: the step's land of seed 1337 at strength 1, built again at 3.6M nodes (8.3
minutes, 5.8 GiB). The gate asks that four inlets in five receive a river of half the size the
first build had at their head. **It is missed: 73 % do** (82 % on 2026-12-12, another seed
with the inlets of that version).

| Inlets | Count | With a river of half the size | Largest river in / first build's, p25 / p50 / p75 |
|---|---|---|---|
| all | 844 | 73 % | 0.47 / 0.86 / 1.61 |
| 1 node | 359 | 62 % | 0.31 / 0.67 / 1.07 |
| 2 or 3 nodes | 218 | 73 % | 0.47 / 0.85 / 1.34 |
| 4 nodes or more | 267 | 87 % | 0.79 / 1.30 / 3.40 |

Long inlets keep their rivers as before. The great rivers do worst: of 32 inlets made by a river
above 100,000 km², 56 % keep half of it.

Rivers also move where there is no inlet. Mouths of the first build's rivers that have a river of
half the size near them in the second:

| First build's mouth | Count | Within 25 km | Within 50 km |
|---|---|---|---|
| drowned by an inlet, searched round the whole inlet | 916 | 67 % | 76 % |
| no inlet, shore changed within 50 km | 2,682 | 74 % | 92 % |
| shore unchanged within 50 km | 327 | 88 % | 94 % |

Other rivers mostly shift by a few nodes; a quarter of those with inlets go farther or split.
Part of that is the measure: a drowned trunk lets its tributaries reach the sea one by one. One
seed; what the headlands add to this was not separated.
[Holding the inlets' rivers](2027-01-01-rivers-held-in-inlets.md) passes the gate.

## Rerun

`artifacts/research-notes/headlands/`, each about a minute and under 3 GiB through the guard:
`spurs.py` and `mouths.py` measure Earth, `where.py` the place of headlands, `product.py
line|real` rates the product, `shapes.py` its shapes, `aeth.py` Aethelara, `funnel.py` the
funnels, `sheet.py earth|aeth` draws the pictures, `second_as_before.py` and
`second_control.py` score the second build's rivers. `common.py` keeps the mesh in `cache.pkl`
(900 MB, made again when missing). River mouths are `coastal-plains/mouths.npz`.
