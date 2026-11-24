# East coasts and the monsoon — 2026-11-23

Catalog entry: D19 in the [decision catalog](decision-catalog.md); failed methods
[T31](terrain-method-decisions.md#t31---subtropical-circulation-fitted-to-earths-winds-with-a-rain-refit)
and [T32](terrain-method-decisions.md#t32---a-second-climate-pass-in-which-rain-heats-the-air)
in the method register.
Follows [winter snow under continental highs](2026-11-22-winter-snow-under-continental-highs.md#what-remains).
Decision: the single-pass refit is adopted as
[ADR-0178](../adr/0178-poleward-air-rises-and-the-rain-constants-are-refitted.md)
(`planet-climate-v14`, `sphere-mesh-stream-power-v55`); the circulation fitted to
Earth's winds (T31) and the second pass (T32) are not.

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

## A second climate pass

The joint change the findings above pointed to was tried next (T32). The climate runs
twice, and the second pass adds two terms built from the first pass's rain:

- **Rain low:** each half-year's rain departure from its latitude mean, relative to the
  mean land rain, is smoothed and moved west. It lowers the pressure that sets the winds
  by a fitted number of hPa per unit of departure, but not the pressure that sets rising
  air, which scored worse.
- **Rain-aware temperatures:** land warms by 1.7 °C for each tenfold fall in rain below
  1,150 mm a year, and cools as much for each tenfold rise, in both half-years. The
  change is kept out of the pressure, which scored worse with it (0.938).

The low's strength, reach and westward shift were fitted with the poleward-wind term
of T31 and eight rain constants: 440 runs of a Powell search, in two stages. A control
fitted the poleward-wind term and the same rain constants with a single pass, until
the search stopped after 374 runs.

### Scores

| Run | Overall | Annual | Winter | Shadow | Coast | Summer temp. error | Ganges | SE US | Paraná | Chile 30°S | Arabia |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Current climate (v13) | 0.856 | 0.289 | 0.478 | 0.739 | 0.833 | 3.43 °C | 1.09 | 0.32 | 0.11 | 8.99 | 2.17 |
| One pass, refitted | 0.765 | 0.263 | 0.466 | 0.763 | 0.599 | 3.45 °C | 1.17 | 0.72 | 0.10 | 6.94 | 2.13 |
| Two passes, refitted | 0.681 | 0.258 | 0.489 | 0.685 | 0.398 | 3.30 °C | 0.69 | 0.45 | 0.22 | 2.80 | 5.20 |

The box columns are model rain as a share of Earth's. The temperature error is the
root mean square over land at 10–55°. After the first 220 runs of each search, the
two-pass climate led by only 0.020 (0.749 against 0.769). It pulled ahead in the second
stage, as its rain low grew from 19 to 34 hPa per unit of departure.

### The second pass's gain is not physical

The fitted low is far stronger than Earth's. These are pressure departures from the
latitude mean over ground below 1 km at 40°S–60°N, with each pair for October–March
and April–September:

| Measure | Current climate | Two passes | Earth (NCEP) |
|---|---|---|---|
| Spread, as a multiple of Earth's | 2.0, 1.8 | 6.2, 6.3 | 1 |
| Correlation with Earth's | 0.65, 0.42 | 0.05, 0.21 | 1 |
| Deepest summer low over Afro-Eurasia | −25 hPa, 33°N 89°E | −71 hPa, 26°N 67°E | −14 hPa, 30°N 72°E |

The low lies near Earth's but is five times as deep, and the pressure pattern stops
resembling Earth's. The rain follows it. Arabia gets 5.2 times Earth's rain (current climate 2.2),
the Sahara 7.5 (5.2) and Pakistan 0.14 (2.6). Arabia's wet bias is the same failure as
refit 2's above.

Earth sets the size of such a low. Earth's sea-level pressure departures were regressed
on two terms: the current climate's thermal part, and a rain departure built as the
second pass builds it, smoothed over 1,000–1,640 km and moved 0–3,780 km west.

- **Rain term:** −0.1 to 0.8 hPa per unit in April–September, and −1.5 to −0.2 in
  October–March. This holds with Earth's land rain (WorldClim) and with the climate's
  own rain, sea included.
- **Correlation gain:** at most 0.02 in April–September and 0.03 in October–March.

The fitted 34 hPa is about a hundred times the summer value. Earth's low lies west of
its rising air (above), but a rain departure adds almost nothing to the climate's own
heat lows. At 4 hPa, already several times Earth's value, the low improved the overall
score by only 0.01–0.02 under the old rain constants. The second pass gains only by
using the low as a free knob on the winds.

### Rain-aware temperatures

The temperature term lowers the land error at 10–55° from 3.43 to 3.30 °C in summer
and from 3.72 to 3.45 °C in winter. It does not help the rain: with a 4 hPa low, adding
it moved the overall score from 0.836 to 0.860. Applied after the rain, it would need
no second pass. The gain is small while the rain is wrong where the error is largest,
as in Pakistan.

### The single-pass refit

The control alone clearly beats the current climate:

- The overall score falls from 0.856 to 0.765, the annual score from 0.289 to 0.263
  and the coast term from 0.833 to 0.599.
- The Ganges keeps its monsoon (1.17), and the pressure field barely changes.
- The south-eastern US gets 0.72 of Earth's rain (0.32), the Mississippi 0.84 (0.46)
  and eastern Australia 0.85 (0.36).
- The deserts stay as they are: Arabia 2.1, the Sahara 4.9.
- Rain shadows score worse (0.763 against 0.739). Chile (6.9), Namibia (5.3) and the
  Paraná (0.10) stay far off.

Its constants:

| Constant | Refit | Current |
|---|---:|---:|
| Rising air per m/s of poleward wind departure from its latitude mean, tapered in from 8–15° and out over 40–50° | 0.17 hPa | none |
| Rain per hPa of rising air | 0.166 | 0.11 |
| Drying per hPa of sinking air | 0.0018 | 0.003 |
| Inflow that fully feeds a heat low | 3.2 m/s | 2.7 m/s |
| Land recycling | 0.97 | 0.81 |
| Ocean evaporation | 0.40 | 0.20 |
| Storm ascent, eddy diffusivity | × 1.13, × 1.21 | × 1 |
| Inland decay of storm supply | none | 8,000 km |

It was adopted on 2026-11-24 after the checks [below](#adoption-of-the-single-pass-refit).

## Decision on the second pass

Not adopted. The second pass beats the single-pass refit only with a rain low about a
hundred times Earth's. That low wrecks the pressure pattern and wets Arabia, and the
pass doubles the climate's running time. Rain-aware temperatures alone give 0.1–0.3 °C.

## Adoption of the single-pass refit

The refit was written into the climate as
[ADR-0178](../adr/0178-poleward-air-rises-and-the-rain-constants-are-refitted.md), with
its constants rounded to three figures. On Earth's relief the source scores as the fit
did: overall 0.765, annual 0.263, coast term 0.599, Ganges 1.17, south-eastern US 0.72.

On Aethelara's 200k climate mesh, with the relief of the v52 builds, against the
current climate:

| Measure | Seed 20261006, v13 | v14 | Seed 1337, v13 | v14 |
|---|---:|---:|---:|---:|
| East coasts (warm current) at 25–35°, median rain (mm) | 345 | 432 | 377 | 494 |
| Their summer half-year (mm) | 151 | 226 | 177 | 247 |
| West coasts (cold current) at 25–35° (mm) | 391 | 387 | 359 | 353 |
| East coasts at 15–25° (mm) | 609 | 664 | 827 | 798 |
| West coasts at 15–25° (mm) | 570 | 558 | 634 | 646 |
| Land under 250 mm a year | 21.2 % | 21.5 % | 20.2 % | 20.5 % |
| Köppen B (dry) share of land | 34.8 % | 35.2 % | 33.9 % | 34.2 % |
| Land at 40–70° under 30 mm in its cold half-year | 8.6 % | 7.9 % | 8.6 % | 7.7 % |
| Mean runoff on land (mm) | 274 | 270 | 262 | 258 |

Coasts are land within 250 km of the sea, on a warm or cold boundary current.

No 3.2M builds were made: with the machine's other programs holding most of its
memory, a 3.2M build stalled with its own memory paged out. Instead, 800k builds of
both versions were made from frozen copies of the repository with and without the change:

| Build | Seed 20261006, v13 | v14 | Seed 1337, v13 | v14 |
|---|---:|---:|---:|---:|
| East coasts at 25–35°, median rain (mm) | 439 | 528 | 500 | 574 |
| Their summer half-year (mm) | 234 | 313 | 277 | 326 |
| West coasts at 25–35° (mm) | 422 | 375 | 351 | 345 |
| Median rain at 20–30° (mm) | 249 | 239 | 279 | 262 |
| Median rain at 50–60°S (mm) | 461 | 501 | 486 | 729 |
| Land under 250 mm a year | 19.4 % | 19.7 % | 18.3 % | 18.9 % |
| Köppen B (dry) share of land | 33.4 % | 34.0 % | 32.1 % | 32.6 % |
| Land at 40–70° under 30 mm in its cold half-year | 8.7 % | 8.1 % | 8.4 % | 7.6 % |
| Mean runoff on land (mm) | 257 | 257 | 245 | 247 |
| Rivers over 5,000 / 10,000 m³/s | 27 / 6 | 26 / 9 | 21 / 8 | 21 / 10 |
| Largest river (m³/s) | 16,900 | 19,500 | 20,600 | 21,800 |
| Water through basins over 0.1 M km² | 48.7 % | 53.5 % | 49.5 % | 55.6 % |
| Ice-free land: median height, above 1 km | 398 m, 16.4 % | 398 m, 16.2 % | 328 m, 11.3 % | 328 m, 11.3 % |

The east coasts get 15–20 % more rain, the west coasts the same or less, and dry land
and heights hold. More water reaches the great rivers: the share through basins over
100,000 km² comes close to Earth's 53 % ([great rivers](2026-11-19-great-rivers.md)).
Interior land at 50–60°S, 77 % of it over 300 km from the sea, gets more rain now that
storm supply no longer fades inland. On Earth's relief the same change brings the Ob
and Lena closer to Earth's rain (0.72 to 1.01 and 0.79 to 0.90).

## What remains

- **West coasts and the Paraná:** after the adopted refit, subtropical east coasts on
  Earth's relief get 0.7–0.9 of Earth's rain. Chile at 30°S still gets 6.9 times
  Earth's rain and Namibia 5.3, and the Paraná and southern Brazil a tenth to a fifth
  of theirs. Earth's subtropical east-coast boxes get about five times the rain of its
  west-coast boxes; Aethelara's east coasts at 25–35° get only 1.1–1.7 times its west
  coasts'.
- **Temperatures that know where it rains:** a correction after the rain is cheap but
  worth only 0.1–0.3 °C.
- Low-latitude winds from sea-level pressure cannot reach NCEP's 850 hPa winds, even
  from Earth's own pressure.

Scripts are kept locally in `artifacts/research-notes/east-coasts/`, not tracked in the
repository:

| Script | What it does |
|---|---|
| `rainfit.py` | Scores and fits rain under a changed circulation, with hooks for each structural trial and the second pass |
| `twocheck.py` | Rain and its summer share by box, and pressure against NCEP's |
| `rgcalib.py` | Regresses Earth's pressure on the climate's thermal part and a rain departure moved west |
| `srccheck.py` | Scores the climate as the source stands, with every coast box |
| `aeth_c14.py` | Runs the climate on Aethelara's climate mesh: dry land, Köppen B, coasts by their current |
| `builds_c14.py` | Compares planet builds' climate, coasts and heights; `great-rivers/rivers.py` gives their rivers |
| `circfit.py` | Scores winds, pressure and rising air against NCEP |
| `belts.py` | Fits the wind belts to NCEP |
| `ascent_belts.py` | Fits the rising-air belts to NCEP |
| `obs_temps.py` | Meshes NCEP's 2 m temperatures |
| `temps.py` | Compares temperatures and the heat lows they make |
| `maps.py` | Draws pressure and winds |
| `coasts.py` | Prints rain, rising air and winds by box |

Logs: `rfit1.log`, `rfit2.log`, `temps1.log`, `obst1.log`, `gill1.log` and `orain.log`;
for the second pass `tfit1.log`, `tfit2.log`, `ofit1.log`, `ofit2.log`, `checks1.log`,
`rgcalib.log` and `rgcalib-model.log`; for the adoption `srccheck.log`, `aeth_c14.log`
and `builds_c14.log`.
