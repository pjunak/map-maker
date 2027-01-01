# ADR-0138: Erosion weights runoff weakly

- Status: accepted (experimental product path)
- Date: 2026-11-12
- Refines how the planet couples climate to erosion (milestone M4) and the default
  erodibility of [ADR-0085](0085-generate-planet-relief-on-a-sphere-mesh.md);
  relief algorithm `sphere-mesh-stream-power-v34`.
- Evidence: [climate passes that settle](../research/climate-and-water/2026-11-12-climate-passes-that-settle.md).
- Refined by [ADR-0140](0140-heights-follow-earths-land-without-ice-sheets.md): the
  Earth shares the erodibility was set against counted Antarctica's ice at its surface;
  heights now follow Earth's land without its ice sheets, by slower shield and swell
  uplift.

## Context

The planet erodes by drainage weighted by each node's runoff relative to the land
mean, floored at 0.05. At a given uplift, stream power then makes channels steeper
as the runoff weight to the power −0.45, so ground running off a tenth of the mean
stands 2.8 times steeper. On Aethelara, ground dry in the first climate rose by 930 m
on average and wet ground fell by 560 m; each climate pass moved the relief another
470–490 m rms and a fifth of the land's runoff more than twofold, so passes never
settled (ADR-0137).

Earth does not show that strength. In 2,180 basins dated by cosmogenic ¹⁰Be (OCTOPUS),
channel steepness from GLO-90 at a given erosion rate hardly follows runoff from
CHELSA: by χ, k_sn ∝ R^−0.02 (90 %: −0.11 to +0.06); by slope and area, R^−0.17
(−0.31 to −0.02); within studies it rises with runoff. The planet's weights predict
R^−0.45.

## Decision

1. **Weak weights.** A node's runoff relative to the land mean, floored at 0.05, is
   raised to the power 0.25 (`RUNOFF_EROSION_EXPONENT`) and the weights are normalised
   to a land mean of 1. Channel steepness then follows runoff as R^−0.11, within both
   estimates' ranges.
2. **Erodibility 3.3e-6.** The default base erodibility falls from 5e-6, so the planet
   keeps Earth's share of land above 2 km.
3. The relief algorithm becomes `sphere-mesh-stream-power-v34`; tiles erode by the
   new weights through their parents.
4. **Rim seals double.** Where an inherited river leaks out of a window beside its
   entry (ADR-0129), the stretch of rim closed doubles with each of up to six
   passes: on the new relief a local map's 80,000 km² river ran along the rim and
   still leaked out 2 km from its entry after four passes of one spacing each, so
   its overlapping twin drew it and it did not.

## Alternatives considered

- **No weights (power 0).** It matches the χ estimate and makes climate passes
  identical, but not the slope-and-area one; the climate would no longer touch the
  relief.
- **Half strength (power 0.5).** Passes move the relief 210 m rms each, a tenth of the
  land's runoff over twofold.
- **Keeping erodibility 5e-6.** With weak weights, land above 1, 2 and 3 km falls to
  17, 3 and 0.7 %, against Earth's 29, 11 and 5 %.

## Consequences

- Climate passes nearly settle: on the 200,000-node Aethelara the first pass moves the
  relief 246 m rms and later ones about 115 m, with 5 % of the land changing runoff
  over twofold (756 m, 480 m and 20 % before); ground dry in the first climate rises
  170 m instead of 930.
- The 3.2M Aethelara keeps Earth's share of land above 2 km (12.0 %; v33 12.2 %), its
  highest point rises from 6,966 to 7,793 m, and its deserts stand lower and warmer
  and are dissected by washes: arid land grows from 27 to 34 % (Earth about 30 %),
  ice sheets from 3.6 to 5.7 %.
- The 200,000-node planet stands lower than the 3.2M one (8.5 against 11.9 % of land
  above 2 km), more than under full weights.
- Maps still draw rivers by the present climate (ADR-0137), which now differs less
  from the one the planet eroded under.
- Wet ranges stand higher: around the Alps-like range the land within 150 km rises
  from 2.8 to 4.9 km on average and lies under ice.
