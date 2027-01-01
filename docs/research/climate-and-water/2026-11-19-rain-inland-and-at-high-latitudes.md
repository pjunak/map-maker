# Rain inland and at high latitudes — 2026-11-19

Catalog entry: D19 in the [decision catalog](../../decisions/climate-and-water.md).
Follows the 2026-11-18 review of seed 1337
([old ranges, low and broad](../relief/2026-11-18-old-ranges-low-and-broad.md#what-remains)).
No decision: no tested change improved rain inland without losing deserts or monsoons.

## Question

A review of the seed-1337 planet found its land drying fast away from the coast and
towards the poles, with dry land at 50–70°S. How does the planet's rain compare with
Earth's by latitude and distance from the coast, and how far does its moisture travel?

## Earth and Aethelara

WorldClim 2.1 monthly precipitation at 5′ (Fick and Hijmans 2017; `wc2.1_5m_prec.zip`,
22.7 MB, deleted after the item) was averaged onto the planet's 3.6M- and 225k-node
Earth meshes ([hypsometry](../relief/2026-11-12-hypsometry.md)). It covers land without its ice
sheets, north of 60°S. "Model on Earth" is the planet's climate run on Earth's own
relief and coasts ([mountain ice](2026-11-13-mountain-ice.md)). That isolates the
climate model from Aethelara's geography. Median rain on land, mm a year:

| Latitude | Earth | Model on Earth | Aethelara v52 (seed 1337) |
|---|---:|---:|---:|
| 0–10° | 1,738 | 1,267 | 1,215 (1,191) |
| 10–20° | 846 | 621 | 585 (554) |
| 20–30° | 313 | 737 | 617 (564) |
| 30–40° | 403 | 612 | 518 (532) |
| 40–50° | 475 | 516 | 554 (560) |
| 50–60° | 531 | 372 | 358 (358) |
| 60–70° | 366 | 228 | 229 (234) |

By distance from the coast (0–100 / 100–300 / 300–600 / 600–1,000 / 1,000–1,500 km):

| Belt | Earth | Model on Earth | Aethelara v52 |
|---|---|---|---|
| Tropics 0–20° | 1,709 / 1,194 / 1,109 / 1,122 / 2,164 | 2,643 / 1,427 / 776 / 717 / 846 | 1,877 / 1,295 / 853 / 557 / 470 |
| 35–55° | 790 / 562 / 474 / 390 / 342 | 878 / 597 / 435 / 349 / 324 | 744 / 583 / 411 / 336 / 294 |
| 55–70° | 490 / 461 / 389 / 449 / 467 | 421 / 299 / 220 / 199 / 215 | 371 / 304 / 247 / 160 / 190 |

On Earth's own relief the model gets the same errors as on Aethelara, so they come from
the model, not the world.
- **Mid-latitudes are right.**
- **Tropical interiors get two thirds of Earth's rain.** Along 3°S Earth's rain stays
  at 1,700–3,300 mm and is highest near the Andes, where the model's falls from 2,000
  to 1,150 mm.
- **High latitudes get half to two thirds,** less with distance inland. Along 60°N
  Earth's rain falls from 665 to 410 mm over 6,000 km. The model's falls from 410 to
  250 mm within the first 500 km and to 170–210 mm beyond.
- **The 20–30° belt gets twice Earth's rain.** Land under 250 mm a year is 16 % of the
  model's land on Earth and 23 % of Earth's.

Aethelara's dry 50–70°S land is this same deficit: it gets 317 and 160 mm, where
Earth's 50–70°N gets 531 and 366 mm and the model on Earth 369 and 228 mm.

## Where the model's rain goes

The planet scales its rain to a land mean of 800 mm (Earth's here: 794 mm), so rain
that falls in the wrong belt is missing from the others. Median rain, model / Earth,
mm a year:

| Region | Model on Earth | Earth |
|---|---:|---:|
| Sahara | 365 | 25 |
| Arabia | 1,155 | 101 |
| Kazakh steppe | 524 | 156 |
| India | 483 | 1,042 |
| Western Amazon | 1,029 | 2,503 |
| Congo | 820 | 1,708 |
| Western Siberia | 185 | 508 |
| Interior Canada | 322 | 440 |

- **The summer rain belt lands on the deserts.** It moves 8° with the season, plus up to
  10° more over large subtropical land. In northern summer that puts it over the Sahara
  and Arabia, whose summers are dry on Earth. There their air rains 8 % of its moisture
  every 47 km, the tropical peak. Arabia's summer rate is 1,455 mm a year against
  Earth's 63. India gets the same 18° shift, but its summer air carries less than half
  of Arabia's moisture: the belt keeps the trade easterlies, so India's summer air comes
  from the east, not onshore from the Arabian Sea.
- **Inland air empties.** Under the rain belts, air over land rains out at 1.0–1.8 of
  its moisture per 1,000 km. Recycling returns 38 % of that, so the air loses 0.6–1.1
  of its moisture per 1,000 km.
- **High-latitude summers are the driest part.** At 60–70° Earth's warm half-year rains
  488 mm a year and the model's 227 mm; the cold half 251 against 170 mm.

## Trials

The climate was run on Earth's 225k-node mesh, about 15–60 s a run. The score is the
land-weighted mean |log(model / Earth)| of median rain in 10° latitude bands by
distance from the coast, each normalised by its land mean. Region medians are in mm a
year.

| Change | Score | Sahara | Arabia | India | W Amazon | Congo | W Siberia | Under 250 mm |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Earth | – | 25 | 101 | 1,042 | 2,503 | 1,708 | 508 | 21.8 % |
| v52 model | 0.49 | 365 | 1,155 | 483 | 1,029 | 820 | 185 | 14.9 % |
| Recycling 0.6 instead of 0.38 | 0.47 | 498 | 1,224 | 565 | 1,150 | 894 | 202 | 12.4 % |
| No extra monsoon shift | 0.37 | 403 | 913 | 389 | 825 | 919 | 195 | 11.3 % |
| … and a narrower tropical belt | 0.35 | 384 | 813 | 375 | 808 | 1,020 | 205 | 11.6 % |
| Storm moisture 3,500 km inland, twice the mixing at 50–65° | 0.45 | 352 | 1,116 | 467 | 1,017 | 839 | 237 | 11.0 % |
| Capacity by each half-year's temperature | 0.50 | 385 | 1,226 | 503 | 920 | 719 | 182 | 14.8 % |
| Recycling at the Budyko evapotranspired share | 0.54 | 901 | 1,179 | 802 | 1,345 | 966 | 222 | 11.0 % |
| Rain by column relative humidity | 0.52 | 276 | 1,154 | 393 | 738 | 535 | 173 | 16.3 % |
| Monsoon shift by nearby high ground, not land | 0.44 | 352 | 1,180 | 593 | 557 | 992 | 190 | 13.2 % |
| Fit of nine moisture parameters | 0.26 | 408 | 720 | 322 | 1,183 | 1,231 | 295 | 5.8 % |

- **The fit** (Powell, 220 runs) removed the extra monsoon shift and set:
  - recycling to 0.70, its bound;
  - tropical rain-out to 0.61 times its value and subtropical to 0.06 times;
  - polar rain-out to 3 times, its bound;
  - storm moisture reach to 3,460 km and mixing to 1.5 times.

  It scores best by making the rain even: deserts nearly vanish, and India and southern
  China dry further.
- **Every structural change mends one region and breaks another.** Monsoons driven by
  high ground lift India by a fifth and dry inland Australia and the Kazakh steppe
  towards Earth's, but halve the western Amazon. Rain by relative humidity dries the
  Sahara a little and the wet tropics a lot.
- **Moisture-transport constants alone** gain at most four points of score, and each
  makes deserts wetter.

## Rain placement trials

A second round tried to place the rain belts instead of tuning the transport. It ran on
the same Earth mesh, with the same score and regions (Sahel observed 538 mm, Kazakh steppe
156 mm).

| Change | Score | Sahara | Arabia | India | Sahel | Kazakh | W Amazon | W Siberia | Under 250 mm |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| v52 model | 0.49 | 365 | 1,155 | 483 | 248 | 524 | 1,029 | 185 | 14.9 % |
| Monsoon winds turn westerly across the equator (full by 5°) | 0.50 | 371 | 1,083 | 492 | 516 | 546 | 909 | 193 | 12.8 % |
| … with a narrower belt and the rain at the base shift | 0.38 | 299 | 799 | 423 | 416 | 635 | 1,133 | 212 | 11.5 % |
| Rain belt at half the monsoon shift | 0.45 | 423 | 1,100 | 502 | 209 | 545 | 1,030 | 187 | 14.4 % |
| Winter highs over continental interiors (0.8) | 0.55 | 350 | 1,221 | 442 | 228 | 418 | 877 | 161 | 21.1 % |

- **Cross-equatorial monsoon winds** give the Sahel Earth's rain. They dry the western
  Amazon, where Earth's trades still blow in from the Atlantic in its wet season.
- **Winter highs** dry Central Asia towards Earth's and restore Earth's share of dry
  land. They also dry Siberia and Canada, whose winters on Earth are dry but not empty.
- **Arabia** stays 8–12 times too wet whatever is tried. Its air holds as much moisture
  as the warm seas round it, in summer under easterlies from the Arabian Sea and in
  winter under calm air. On Earth it lies under subsiding air west of the Asian monsoon
  (Rodwell and Hoskins 1996), with northerly winds.
- **A learned correction does not carry over.** An additive model of the log error was
  fitted by backfitting on generic features: latitude, coast distance, continentality,
  the model's rain, height, distance from each season's rain belt and boundary currents.
  With each continent held out in turn, it cut the held-out error only from 0.84 to
  0.76, and not at all in North America or Eurasia.

## What remains

- **The summer rain belt follows land, not moist inflow.** On Earth it reaches 15–25°
  only where moist monsoon air flows onshore from a warm sea on its equatorward side
  (India, West Africa to the Sahel, northern Australia). The heat lows over the Sahara
  and Arabia stay dry under subsiding air. The planet's belt keeps the trade easterlies
  and moves the full 18° over any wide subtropical land.
- **The belts are latitude bands.** Seasonal shifts by latitude cannot give Asia a
  strong monsoon and Arabia none, or a dry Siberian winter beside a wet Siberian summer.
  That needs winds from land–sea pressure contrasts: onshore monsoon flow into summer
  heat lows, offshore flow from winter highs, with rain where moist air converges.
- **Interiors run dry.** Once the belts are placed, tropical and boreal interiors need
  to keep Earth's rain 1,500 km inland: recycling, and storms that carry moisture deep
  into continents at 55–70°.
- Great rivers depend on both: the Amazon and Congo basins get half of Earth's rain.

Scripts are kept locally in `artifacts/research-notes/inland-rain/`, not tracked in the
repository:
- `obs_mesh.py` puts WorldClim onto a mesh; the derived `obs-3600000.npz` and
  `obs-225000.npz` are kept;
- `rain.py` gives rain by latitude and coast distance;
- `earth_trial.py` and `fit.py` run the Earth trials and the fit;
- `aeth_trial.py` runs the climate on Aethelara's 200k climate mesh;
- `learn.py` runs the held-out learned correction;
- `final.log` holds the trial table.
