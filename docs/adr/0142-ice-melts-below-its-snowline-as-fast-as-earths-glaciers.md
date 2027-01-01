# ADR-0142: Ice melts below its snowline as fast as Earth's glaciers

- Status: accepted (experimental product path)
- Date: 2026-11-13
- Refines the mass balance of
  [ADR-0093](0093-ice-sheets-from-mass-balance-and-shallow-ice-flow.md); climate
  algorithm `planet-climate-v10`, relief algorithm `sphere-mesh-stream-power-v38`
  (lakes follow the ice).
- Evidence: [mountain ice](../research/climate-and-water/2026-11-13-mountain-ice.md).

## Context

Ice melted by the Ohmura curve, the precipitation that balances a glacier at its
equilibrium line for its summer temperature. Used as a melt rate, the curve loses about
2.2 mm w.e. per metre of descent below the equilibrium line. In 2,338 glacier-years of
WGMS elevation-band balances, Earth's glaciers lose a median 7.2 mm per metre there
(p25–p75 4.9–9.9) and -3.2 m w.e. a year 400–600 m down, where bare ice and rain
replace the year's snow. With gentle ablation, ice spread far below the snowline: on
Aethelara at 35–55° it covered 41 % of land up to 500 m below the snowline function and
73 % up to 500 m above it, where Earth's glaciers cover 4 and 6 %, and its mountain ice
held 13 times Earth's volume per area of land. The same rules on Earth's relief held
5 times Earth's.

## Decision

1. **A deficit is three times steeper.** The balance stays zero where the Ohmura melt
   balances the snow, so equilibrium lines do not move; below them the deficit is
   multiplied by `ABLATION_FACTOR` = 3.0. Glaciers with 500–1,000 mm a year then lose
   6.9–7.4 mm w.e. per metre and -3.1 to -3.4 m w.e. a year 500 m below the
   equilibrium line. Accumulation keeps its gradient (0.6–1.4 mm per metre, Earth
   1.4).
2. The climate algorithm becomes `planet-climate-v10` and the relief algorithm
   `sphere-mesh-stream-power-v38`, since lakes form only off the ice.

## Alternatives considered

- **Shorter flow steps.** The diffusivity cap that keeps the explicit flow stable binds
  on thick mountain ice at 3.2 million nodes; a step of 2.5 years instead of 10 thins
  that ice by 7 % and changes nothing at 200,000 nodes. Not worth four times the steps.
- **A positive-degree-day melt model** from the seasonal cycle. It would move every
  equilibrium line; the Ohmura curve already places them, and only the gradient below
  them was wrong.

## Consequences

- On the 3.2M Aethelara, mountain ice covers 0.087 % of land instead of 0.165 %, 531 m
  thick instead of 808, 0.53 m per area of land against Earth's 0.12 (1.53 before).
  At 35–55° it covers 12 % of land up to 500 m below the snowline function and 30 %
  up to 500 m above it (Earth 4 and 6 %).
- Land more than 1 km above the snowline falls from 0.096 to 0.057 % (Earth 0.038 %,
  Aethelara's bedrock 0.022 %).
- Polar ice covers 2.16 % of land instead of 2.52 %. The ground the ice left carries
  young glacial basins, and 540 lakes form instead of 519; climate, runoff and Köppen
  classes are unchanged.
- At 200,000 nodes mountain ice hardly changes (0.029 % of land, 750 m): its
  icefields are one or two cells across.
- Ice still fills each cell as a slab on the mesh's gentle slopes: on Earth's relief
  the same rules hold three times Earth's glacier volume, and the hard-rock massif
  keeps a 72,000 km² ice cap.
