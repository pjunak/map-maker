# East coasts and the monsoon — 2026-11-23

Catalog entry: D19 in the [decision catalog](decision-catalog.md); failed method T31 in
the [method register](terrain-method-decisions.md#t31---subtropical-circulation-fitted-to-earths-winds-with-a-rain-refit).
Follows [winter snow under continental highs](2026-11-22-winter-snow-under-continental-highs.md#what-remains).
Decision: none. The climate stays at `planet-climate-v13`.

## Question

Under ADR-0176 and ADR-0177, Earth's subtropical east coasts and great basins are
too dry on Earth's relief, and its west coasts too wet. The south-eastern US gets 0.32
of Earth's rain, the Paraná basin 0.11, southern Brazil 0.08 and eastern Australia
0.36. Chile at 30°S gets nine times Earth's rain, and Namibia five. Can the climate's
subtropical circulation be brought closer to Earth's without losing its rain score,
and in particular India's monsoon?

## Method

The climate runs on Earth's 225k-node mesh, as in the two previous reports, and is
compared with three references:

- WorldClim 2.1 rain;
- NCEP/NCAR Reanalysis 1 long-term means for 1991–2020: sea-level pressure, 850 hPa
  winds and 500 hPa vertical velocity (omega). They were meshed in the
  [rain follows rising air](2026-11-21-rain-follows-rising-air.md) work.
- NCEP 2 m air temperature: `air.2m.mon.ltm.1991-2020.nc`, 964 KB, from NOAA PSL.
  It was meshed by half-year and the download was deleted afterwards.

Each run is scored as before:

- **annual score** (lower is better);
- **winter score**;
- **shadow term;**
- **coast term,** the new measure: the mean |log(model / Earth)| of median annual rain
  over 21 boxes. These are the great-river basins of the
  [great rivers](2026-11-19-great-rivers.md) report, plus pairs of subtropical east
  and west coasts. Model rain is scaled to Earth's mean land rain.

The overall score is annual + 0.3 × shadow + 0.2 × winter + 0.3 × coast.

The wind measures are:

- **direction agreement:** the median cosine between model winds and NCEP's 850 hPa
  winds over land at 40°S–40°N;
- **vector correlation:** the same comparison, as a correlation of the wind vectors.

## Findings

### Winds can be fitted to Earth's

Three changes were fitted directly to NCEP:

- **Wind belts:** the latitude belts were fitted to NCEP's zonal-mean sea-level
  pressure. They follow the seasons by up to 0.61 of the thermal equator's shift.
- **Rising-air belts:** fitted to NCEP's zonal-mean omega, with different
  summer-side and winter-side values.
- **Poleward-wind term:** a Sverdrup-balance rule, in which air flowing poleward
  rises, fitted at 0.27 hPa per m/s.

With these changes, wind-direction agreement over land rises from 0.28 to 0.69–0.73.

### The rain gets worse

Two refits of the rain constants were made under the new circulation, each about 220
runs of a Powell search. Both improved the coast term and lost the annual score.

| Run | Overall | Annual | Winter | Shadow | Coast | Ganges | SE US | Paraná | Chile 30°S |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Current climate (v13) | 0.856 | 0.289 | 0.478 | 0.739 | 0.833 | 1.09 | 0.32 | 0.11 | 8.99 |
| Refit 1 (belts unchanged, poleward-wind term) | 0.824 | 0.336 | 0.439 | 0.656 | 0.678 | 0.10 | 0.19 | | |
| Refit 2 (all three changes) | 0.844 | 0.359 | 0.419 | 0.724 | 0.613 | 0.08 | 0.25 | 0.51 | 1.08 |

The box columns are model rain as a share of Earth's. In refit 2, Chile at 30°S and
south-eastern China come close to Earth's, but other boxes now miss the other way:
eastern Australia gets 3.4 times Earth's rain, and Namibia a third. India loses its monsoon: the
Ganges gets a twelfth of Earth's rain, and Arabia 486 mm against Earth's 101.

### The summer heat low sits over Tibet

The climate's deepest summer low lies at 33°N 89°E, at −24 hPa, centred on Tibet and
Mongolia. Earth's lies at 30°N 72°E, at −14 hPa, over Pakistan.

The low comes from the sea-level reduction of high ground. Earth's own temperatures
were put through the same pressure formula to see which part is wrong:

- **Placement:** the deepest summer low moves to 27°N 49°E, over Arabia, not Pakistan.
- **Pattern:** the correlation with NCEP's sea-level pressure departures (ground below
  1 km, 40°S–60°N) rises from 0.44 to 0.54 in the northern summer. In the southern
  summer it falls from 0.66 to 0.59.
- **Strength:** the departures become 2.9 times Earth's. The fitted gain of
  3.6 hPa per °C makes up for temperature contrasts that are too weak.
- **Tibet:** it still makes a −19 hPa low (NCEP −2).

Counting only part of the ground in the reduction, or fading out departures on high
ground, removes the Tibetan low. Neither moves it to Pakistan.

### The climate's temperatures are not rain-aware

The climate's half-year temperatures were compared with NCEP's at NCEP's own ground
height. Over land at 10–55°, the summer error correlates with the logarithm of
observed rain at r = −0.55 to −0.65.

| Box | Summer error (model − Earth) |
|---|---:|
| **Dry land** | |
| Iran | −7.3 °C |
| Pakistan | −6.2 °C |
| Arabia | −6.1 °C |
| South-western US | −5.5 °C |
| **Wet land** | |
| Central Amazon | +6.9 °C |
| South-eastern China | +3.6 °C |
| South-eastern US | +2.2 °C |

The climate has no evaporative cooling or cloud: dry land is too cold in summer and
wet land too warm.

A term warming dry land and cooling wet land in summer was fitted after the rain.
It cuts the summer error over land from 3.43 to 3.24 °C (root mean square) when it
uses the climate's own rain. With Earth's rain it would reach 2.57 °C. The gain
depends on the rain already being right: Pakistan stays 5.9 °C too cold because the
climate gives it 1,100 mm.

### Earth's low sits west of its rain

Earth's sea-level pressure departures were regressed on two terms: the smoothed
temperature departure, and NCEP's rising air moved west.

- **Temperature alone:** r = 0.65.
- **Rising air moved 1,000–2,000 km west:** r = 0.75. The July low falls at
  34°N 61–71°E, near Earth's.

This matches the Gill response to tropical heating: the low forms to the west of
the rain.

### Even Earth's pressure does not raise the rain score

Each of the following pressure fields was used for the winds and rising air. The
rain constants were refit 2's.

| Pressure from | Overall | Annual | Coast | Ganges | Wind direction |
|---|---:|---:|---:|---:|---:|
| Refit 2 | 0.844 | 0.359 | 0.613 | 0.08 | 0.69 |
| NCEP's own departures | 0.906 | 0.394 | 0.587 | 0.52 | 0.61 |
| Earth's temperatures, 0.86 hPa per °C | 1.009 | 0.418 | 0.851 | 0.16 | 0.64 |
| Earth's temperatures plus the westward low | 0.929 | 0.384 | 0.756 | 0.13 | 0.75 |
| Climate's temperatures plus the westward low | 0.845 | 0.362 | 0.607 | 0.07 | 0.75 |

NCEP's own departures give the model's winds a land vector correlation of only 0.35.
Refit 2's pressure, made from the climate's own temperatures, gives 0.44. So the frictional winds limit how much a better
pressure field can do. The rain score is set by the rain scheme and its rising air,
not by the shape of the pressure field.

## Decision

Not adopted. No circulation tried keeps the annual score near 0.29 while keeping
India's monsoon. Earth's own pressure field does not beat the current climate either.
The current climate stays as it is.

## What remains

- Subtropical east coasts stay at a third of Earth's rain or less, and west coasts at
  five to nine times.
- **Joint change that might work:**
  - a second climate pass in which the first pass's rain heats the air, with a low
    1,000–2,000 km west of it;
  - temperatures that know where it rains;
  - rain constants refitted with both.

  It needs a second climate pass, and it is only worth trying if the east coasts
  matter more to Aethelara's look than they do now.
- Low-latitude winds from sea-level pressure cannot reach NCEP's 850 hPa winds, even
  from Earth's own pressure.

Scripts are kept locally in `artifacts/research-notes/east-coasts/`, not tracked in the
repository:

| Script | What it does |
|---|---|
| `rainfit.py` | Scores and fits rain under a changed circulation, with hooks for each structural trial |
| `circfit.py` | Scores winds, pressure and rising air against NCEP |
| `belts.py` | Fits the wind belts to NCEP |
| `ascent_belts.py` | Fits the rising-air belts to NCEP |
| `obs_temps.py` | Meshes NCEP's 2 m temperatures |
| `temps.py` | Compares temperatures and the heat lows they make |
| `maps.py` | Draws pressure and winds |
| `coasts.py` | Prints rain, rising air and winds by box |

Logs: `rfit1.log`, `rfit2.log`, `temps1.log`, `obst1.log`, `gill1.log` and `orain.log`.
