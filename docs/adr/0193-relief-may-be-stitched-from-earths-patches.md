# ADR-0193: Relief may be stitched from patches of Earth's land

- Status: accepted 2026-12-29 as an opt-in setting
- Date: 2026-12-29
- Builds on: ADR-0085 (planet relief on a sphere mesh), ADR-0188 (a kept ground) and
  ADR-0191 (collision highlands). Changes nothing in builds that do not ask for it.

## Context

The stream-power history gives every range the same comb of straight spurs, whatever
uplift, rock or starting relief it is given, Earth's own relief included
([report](../research/relief/2026-12-29-relief-look-comes-from-the-long-erosion.md)). It does give
the planet good broad heights: drawn ranges, highlands, plains and the scorecard's shares of
high and flat land. So the broad heights are worth keeping and the shapes within them are not.

Relief put together from real terrain is an old method in terrain synthesis. A trial on one
window and then on the whole drawn planet
([report](../research/relief/2026-12-29-stitched-relief-on-the-whole-planet.md)) removed the spurs
and lost no land gate.

## Decision

1. **A planet setting `relief`** (`--relief` of `world planet`) says where the shapes within
   the broad heights come from: `eroded`, the default, or `stitched`.
2. **What the erosion keeps.** A stitched planet runs the same forcing, calibration and
   erosion, then keeps only the relief spread over 200 km along the land. The land and sea
   of the drawing stay as they are, and the ground falls to the coast as Earth's does on
   average at that height and distance.
3. **What the patches give.** Square blocks of 480 km stand 300 km apart over the sphere.
   Each takes the patch of Earth's land, in one of eight positions, that has the most similar
   broad shape and height, the roughness the planet has there (scaled to Earth's at that
   height), little earlier use and the best join with its neighbours. Overlaps part along the
   cheapest cut.
4. **Drainage.** Every hollow of the stitched land is drained by a cut through its lowest rim,
   so that lakes come from the same causes as on eroded relief. Without it the hollows, as
   common as on Earth's own mesh, covered the wet half of the planet with lakes. A cut is
   widened to a valley: the ground beside it is lowered by half as much every 12 km.
5. **Order.** Stitching follows the last erosion and comes before the climate, so rain, ice,
   lakes and rivers belong to the relief that is shown. Sediment basins are filled before it,
   so that plains ask for smooth patches, and are not graded again.
6. **The library** of patches is a file of the package, made once by
   `benchmarks/planet/relief_library.py` from ETOPO 2022. Its hash is a constant of the
   stage, so it is part of a build's identity, and a build needs no download.
7. **Opt-in until the zoom follows.** Regional levels follow the stitched heights, but the
   detail they add below 12 km still comes from uplift and erosion, so `eroded` stays the default. When the regional levels
   take their shapes from the stitched planet, `stitched` becomes the only relief and the
   setting goes.

## Consequences

- Patches are real places. Turned, mirrored and blended at 480 km they are hard to
  recognise, but a famous range could be.
- Landforms narrower than about 200 km that the geology makes and Earth's patches do not
  know about, such as rift valleys and the foreland basins along belts, are lost from
  stitched relief. Drawn lakes and drawn rivers are cut into it afterwards as before.
- Valleys are not cut by the planet's own rivers: a river follows Earth's valleys and the cuts
  between them, and its valley does not grow with its water. Shaping valleys by the rivers in
  them is the step after the zoom.
- Rivers reach the sea in other places than on eroded relief, so their delta shelves and the
  depths beside them differ.
- The package grows by the size of the library.

## Refined 2026-12-29: the levels read Earth, the setting stays

[ADR-0194](0194-regional-levels-of-a-stitched-planet-read-earth-finer.md) makes regional levels
1 and 2 read the places on Earth that the patches came from. The library now also says how each
patch was turned and mirrored on Earth, and a build stores which patch lies where. `stitched`
does not become the only relief yet: that waits for valleys shaped by the planet's rivers, for
volcanoes that fit the ground, and for a way to hand over the data the regional levels read.

## Refined 2026-12-30: valleys grow with their rivers

[ADR-0195](0195-valleys-of-stitched-relief-grow-with-their-rivers.md) replaces the fixed 12 km of
decision 4: a cut is widened the farther the more land its river drains.
