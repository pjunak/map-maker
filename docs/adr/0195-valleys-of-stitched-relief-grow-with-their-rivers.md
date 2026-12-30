# ADR-0195: Valleys of stitched relief grow with their rivers

- Status: accepted 2026-12-30, for planets built with `--relief stitched`
- Date: 2026-12-30
- Builds on: ADR-0193 (stitched relief), whose rule for the ground beside a cut it replaces,
  and ADR-0194 (regional levels). Changes nothing for eroded planets.

## Context

A stitched planet takes its valleys from Earth's patches, and every hollow is drained by a
cut through its lowest rim. The ground beside a cut was lowered by half as much every 12 km,
whatever river ran in it.

The ground beside rivers was measured on Earth and on the drawn planet, on the same 12 km
mesh and with rivers routed by the same cuts, by drainage area and broad height. Rivers
draining under 30,000 km² match Earth's. Greater ones run in slots. Median height of the
ground above the river, 12, 24, 50 and 100 km from it, for rivers draining 300,000 to
1,000,000 km²:

| Broad height | Earth | Planet, seed 20261006 | Planet, seed 1337 |
|---|---:|---:|---:|
| under 300 m | 12, 19, 31, 51 m | 38, 51, 65, 79 m | 36, 49, 70, 94 m |
| 300 to 1,000 m | 41, 59, 93, 138 m | 91, 124, 169, 220 m | 107, 141, 198, 246 m |

The excess is nearly the same at every distance: the bed was cut down and the country around
it was not. A great river crosses many patches that know nothing of each other, so its bed is
cut 84 m deep in the median on middle ground, where Earth's needs 8 m.

## Decision

1. **A cut reaches as far as its river is great.** The ground beside a cut is lowered by half
   as much every 20 km for a river draining 10,000 km², and that distance grows with the
   drainage area to the power 0.4. Measured widths of valley floors grow with the power 0.3 to
   0.5 ([Clubb et al. 2022](https://esurf.copernicus.org/articles/10/437/2022),
   [Turowski et al. 2024](https://esurf.copernicus.org/articles/12/493/2024)).
2. **A deep cut reaches less far.** The distance is divided by 1 + depth / 100 m, so great
   rivers keep their gorges in high ground, as Earth's do. Measured valleys are narrower the
   higher their sides, at least in loose ground
   ([Tofelde et al. 2022](https://doi.org/10.1029/2021AV000641)).
3. **The river stays lowest.** Ground above the river loses what is left of the cut there, or
   its height above the river where that is less, blended where the two are alike. So a valley
   floor keeps Earth's texture, scaled down, and no edge shows where the lowering ends.
4. **Drainage area, not discharge.** The climate follows the stitching, so the river's water
   is not known yet, and Earth's curve was measured against area as well.
5. **Land stays 1 m above the sea,** as in the erosion. A thousandth of the stitched land lay
   lower.

## Consequences

- On the stored heights of both seeds the height of the ground above great rivers (30,000 km²
  and more) differs from Earth's by a factor of 1.2 (rms of its logarithm 0.19 and 0.17)
  instead of 1.8 (0.58). At 300,000 to 1,000,000 km² it is 18, 27, 41, 54 m and 16, 25, 42, 62 m
  on low ground, and 41, 62, 104, 161 m and 52, 75, 118, 182 m on middle ground.
- The rest hardly moves. Land over 1 km goes from 20.5 to 20.5 % and from 17.4 to 17.4 %, over
  2 km from 4.3 to 4.4 % and from 4.8 to 4.9 %; the scorecard's flat land from 24.5 to 25.9 % and
  from 23.9 to 25.5 % (Earth 26.0 %). No gate changes its verdict. No hollow is left.
- Three figures move away from Earth's a little: the grain (0.280 to 0.277 and 0.275, Earth
  0.327), the flat coastal belt (R10, 28.5 to 29.9 % and 25.9 to 27.5 %, Earth 22.1 %, within
  its bound) and range continuity (R11, by 0.3 and 0.4 points).
- Beside rivers of 100,000 km² in high ground the first seed is now a quarter too low (95 m at
  12 km, Earth 125 m) and the second a tenth.
- It takes about a second on 3.2M nodes.
- Applied to Earth's own heights the rule lowers the ground beside great rivers too, because
  Earth's gorges are narrower than the mesh and are cut as well. It repairs cuts; it is no
  model of valleys.
- Regional levels carry the planet's surface down, so their valleys widen with it. How a level
  widens its own cuts, by a node or two, is unchanged.
- Valleys still do not know the planet's climate: a river through a desert has the valley of
  its drainage area.

## Alternatives

- **The same reach for every river** (12 km, as before): great rivers stay two to three times
  too deep.
- **Reach by area alone:** as good on low and middle ground, but it takes a third to a half of
  the height beside great rivers in high ground, where they already matched Earth.
- **Lowering every river's surroundings to Earth's profile:** flattens valleys that Earth's
  patches already made wide, and needs a table where three constants do.
- **Filling hollows instead of cutting their rims:** broadens high ground and breaks up ranges
  (tried for ADR-0193).

## Obtain the figures again

The scripts and results lie in the ignored `artifacts/research-notes/stitched-valleys/`:
`measure.py` (ground beside rivers), `cuts.py` (depth of the cuts), `fit.py` (the error of a
rule), `score.py`, `pictures.py`; `RESUME.md` says how to run them. `run7.sh` makes the figures of
this record in three minutes and 3.4 GiB.
