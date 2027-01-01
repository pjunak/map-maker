# ADR-0178: Poleward air rises, and the rain constants are refitted

- Status: accepted (experimental product path)
- Date: 2026-11-24
- Amends [ADR-0176](0176-rain-follows-rising-air-under-pressure-winds.md) (what makes
  air rise) and [ADR-0177](0177-winter-highs-weaken-storms-without-stopping-them.md)
  (drying under high pressure). Climate algorithm `planet-climate-v14`, relief algorithm
  `sphere-mesh-stream-power-v55`.
- Evidence: [east coasts and the monsoon](../research/climate-and-water/2026-11-23-east-coasts-and-the-monsoon.md#the-single-pass-refit).

## Context

Under ADR-0176 and ADR-0177, Earth's subtropical east coasts are too dry on Earth's
relief and its west coasts too wet. The south-eastern US gets 0.32 of Earth's rain, the
Mississippi 0.46 and eastern Australia 0.36; Chile at 30°S gets nine times Earth's rain.
Air rises in the climate only under low pressure. On Earth, below the subtropical
highs, air flowing poleward also rises and air flowing equatorward sinks, by the
vorticity balance β v = f ∂w/∂z (Rodwell and Hoskins 2001). That is why the western
flanks of the highs, over the east coasts, are humid and their eastern flanks dry.

Fitting the winds and pressure belts to NCEP/NCAR's made the rain worse and took India's
monsoon away (method T31). A second climate pass in which rain heats the air scored
better only with a rain low about a hundred times Earth's (T32). The control of that
trial, a single-pass refit of the rain constants with the poleward-air term, beat the
current climate on its own.

## Decision

1. Rising air gains 0.167 hPa of ascent per m/s that the surface wind flows poleward of
   its latitude's mean meridional wind, and sinks by as much for equatorward flow. The
   term fades in over 8–15° and out over 40–50° of latitude. It does not depend on the
   direction of rotation.
2. The rain constants are refitted with it on Earth's relief (225k mesh):

   | Constant | Before | Now |
   |---|---:|---:|
   | Rain per hPa of rising air | 0.11 | 0.166 |
   | Drying per hPa of sinking air | 0.003 | 0.00176 |
   | Inflow that fully feeds a heat low | 2.7 m/s | 3.2 m/s |
   | Land recycling | 0.81 | 0.967 |
   | Ocean evaporation | 0.2 | 0.395 |
   | Storm ascent, eddy diffusivity | × 1 | × 1.125, × 1.21 |
   | Inland fade of storm supply | over 8,000 km | none |

3. The climate algorithm becomes `planet-climate-v14` and, as runoff erodes, the relief
   algorithm becomes `sphere-mesh-stream-power-v55`.

## Alternatives considered

- **Winds and pressure belts fitted to NCEP's** (T31): wind direction agrees far better,
  but the rain score worsens and the Ganges gets a twelfth of Earth's rain.
- **A second climate pass** with a low west of the first pass's rain and rain-aware
  temperatures (T32): its best fit needs 34 hPa of low per unit of rain departure, where
  Earth's pressure supports −0.1 to 0.8 hPa; pressure departures become six times
  Earth's and Arabia gets five times its rain. It also doubles the running time.
- **Rain-aware temperatures alone:** 0.1–0.3 °C better on land and no better rain.

## Consequences

- **On Earth's relief** (225k mesh, against WorldClim 2.1; lower scores are better):
  - the overall score falls from 0.856 to 0.765, the annual score from 0.289 to 0.263,
    the winter score from 0.478 to 0.466 and the coast term from 0.833 to 0.599;
  - as a share of Earth's rain, the south-eastern US goes from 0.32 to 0.72, the
    Mississippi from 0.46 to 0.84, eastern Australia from 0.36 to 0.85, south-eastern
    China from 0.59 to 0.88 and the Congo from 0.44 to 0.60; the Ohio-Tennessee
    overshoots, from 0.53 to 1.40;
  - the Ganges keeps its monsoon (1.09 to 1.17), and the deserts stay as they were
    (Arabia 2.1, the Sahara 4.9);
  - the pressure field barely changes;
  - rain shadows score slightly worse (0.739 to 0.763).
- **On Aethelara** (3.2M builds of both seeds against the ADR-0177 builds):
  - subtropical east coasts at 25–35° get 17–19 % more rain (418 to 498 and 485 to
    568 mm), and west coasts the same or less;
  - dry climates (Köppen B) rise by under a point (33.9 to 34.7 %, 32.6 to 33.3 %), and
    land at 40–70° with a dry cold half-year falls slightly (8.6 to 7.9 %, 8.5 to 7.8 %);
  - water through basins over 100,000 km² rises from 47–50 % to 52–56 % (Earth 53 %);
    seed 1337's largest river grows from 18,600 to 29,300 m³/s; heights hold;
  - interior land at 50–60°S gets more rain (median 473 to 527 and 496 to 792 mm).
- **What remains:** on Earth's relief subtropical west coasts still get five to seven
  times Earth's rain, and the Paraná and southern Brazil a tenth to a fifth. Aethelara's
  subtropical east coasts get 1.1–1.7 times its west coasts' rain, where Earth's get
  about five times.
