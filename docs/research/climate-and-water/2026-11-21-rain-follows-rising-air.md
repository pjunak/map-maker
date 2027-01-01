# Rain follows rising air — 2026-11-21

Catalog entry: D19 in the [decision catalog](../../decisions/climate-and-water.md).
Follows [rain inland and at high latitudes](2026-11-19-rain-inland-and-at-high-latitudes.md#what-remains).
Decision: [ADR-0176](../../adr/0176-rain-follows-rising-air-under-pressure-winds.md).

## Question

On Earth's own relief the climate gave the Sahara and Arabia 10–15 times Earth's rain
and India, the Amazon and the Congo half of theirs. Its winds blew in prescribed belts
that moved with the season, plus up to 10° more over subtropical land, and its rain
followed a latitude table of ascent that moved with them. Would winds driven by
land–sea pressure contrasts place the rain where Earth's falls?

## Method

The climate was run on Earth's 225k-node mesh against WorldClim 2.1 (1970–2000) as in
the previous report, 35–80 s a run. Each run is scored as
- 0.4 × the land-weighted mean |log(model / Earth)| of median rain in 10° latitude bands
  by distance from the coast (the previous report's score, "bins");
- 0.3 × the same of the 10th–90th percentiles within each latitude band, so that dry
  and wet land are both placed;
- 0.3 × the mean |log| of the median rain of 16 regions (deserts, monsoons, wet tropics,
  steppes, boreal interiors), each normalised by its land mean.

Earth's winds and rising air come from the NCEP/NCAR Reanalysis 1 long-term monthly
means for 1991–2020 (Kalnay et al. 1996; NOAA PSL): sea-level pressure, winds at 10 m,
850 and 700 hPa, vertical velocity ω at 500 and 700 hPa and precipitable water, 34 MB
in all, averaged onto the mesh for each half-year and deleted after the item.

## Earth's winds do not place the rain

Run with Earth's own winds, the planet's moisture transport and latitude table of
ascent did worse than with its own belts. Region medians in mm a year:

| Run | Score | Bins | Sahara | Arabia | India | Sahel | S China | W Amazon | Congo | W Siberia | Under 250 mm |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Earth | – | – | 25 | 101 | 1,042 | 538 | 1,525 | 2,503 | 1,708 | 508 | 21.8 % |
| v52 climate | 0.63 | 0.49 | 365 | 1,155 | 483 | 248 | 1,298 | 1,029 | 820 | 185 | 14.9 % |
| Pressure winds, latitude table (fitted) | 0.49 | 0.29 | 233 | 505 | 306 | 624 | 462 | 1,191 | 946 | 236 | 19.1 % |
| Earth's 850 hPa winds, latitude table | 0.72 | 0.49 | 441 | 1,163 | 742 | 491 | 867 | 148 | 47 | 306 | 9.3 % |
| Earth's 850 hPa winds, Earth's rising air | 0.33 | 0.23 | 24 | 422 | 492 | 169 | 2,370 | 2,264 | 1,312 | 457 | 22.0 % |

- **Pressure winds** from the planet's own temperatures (below) gained a fifth of the
  score, but only by blending into the prescribed belts poleward of 25°. Rain still
  followed the latitude table, so Arabia kept five times Earth's rain.
- **Earth's winds** with the latitude table left Arabia at 1,163 mm and the Sahara at
  441, and emptied the Amazon and the Congo.
- **Earth's rising air** made the difference. Rain was set by the rising part of ω at
  500 hPa, month by month and averaged over each half-year: 1.5 columns of moisture per
  1,000 km at 0.05 Pa/s. The sinking part stopped storm rain and dried the air. The
  Sahara fell to 24 mm and the Amazon rose to 2,264 mm. Taking ω whole, so that a
  half-year's rising and sinking months cancel, scored 0.85–0.93. Arabia keeps 422 mm:
  its summer air comes onshore from the Arabian Sea.

## The planet's pressure as rising air

Rain needs rising air, so the planet needs its own. Sea-level pressure was built for
each half-year from latitude belts placed by the season's thermal equator and a thermal
part, lower over ground warmer than its latitude and higher over colder ground. Then
rain was set by how far pressure lay below zero, with high pressure stopping storms and
drying the air as Earth's descent had. These runs used the planet's own winds and
pressure:

| Run | Score | Bins | Sahara | Arabia | India | Sahel | S China | W Amazon | Congo | W Siberia | Under 250 mm |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Rain under low pressure | 0.45 | 0.26 | 588 | 440 | 754 | 925 | 861 | 1,400 | 733 | 263 | 11.9 % |
| Heat lows only under westerly inflow | 0.40 | 0.28 | 167 | 230 | 1,046 | 1,021 | 432 | 1,427 | 526 | 343 | 20.6 % |
| … the deep tropics rising whatever the inflow | 0.38 | 0.26 | 149 | 206 | 934 | 931 | 386 | 1,859 | 885 | 306 | 22.3 % |
| … westerly or poleward inflow | 0.35 | 0.23 | 143 | 198 | 989 | 931 | 939 | 1,809 | 853 | 295 | 21.1 % |
| … with less rain per hPa | 0.33 | 0.20 | 144 | 253 | 834 | 844 | 918 | 1,531 | 809 | 297 | 19.3 % |

- **Every heat low rains** when low pressure alone sets the rain: the Sahara and inland
  Australia get monsoons.
- **Monsoons are fed heat lows.** Earth's summer heat lows rain where moist air flows
  into them across the equator or from the sea on their equatorward side, westerly or
  poleward (India, West Africa, southern China, northern Australia). Under easterly,
  equatorward trades they stay shallow and dry beneath subsiding air (Sahara, Arabia;
  Rodwell and Hoskins 1996). Counting a heat low only as far as westerly or poleward
  inflow of 3 m/s feeds it gave the model, on its own, the score of Earth's rising air.
- **Westerly inflow alone** dries southern China, whose monsoon blows from the south.

## Fit

The product version (`planet_circulation`, ADR-0176) has 15 constants: the thermal
pressure and its reach, friction, the latitudes where pressure winds blend into the
prevailing belts, the wind cap, the storm table's scale, rain per hPa, the pressure that
stops storms, drying, the monsoon inflow, recycling, ocean evaporation, storm reach,
eddy mixing and a pressure offset. Powell's method fitted them in stages on Earth:

| Stage | Runs | Score | Bins |
|---|---:|---:|---:|
| All 15 (four held at a script's narrower bounds) | 62 | 0.301 | 0.195 |
| The eight not yet moved | 130 | 0.279 | 0.183 |
| The four held before, and mixing | 37 | 0.266 | 0.175 |
| Belts blended from 30–45°, offset dropped | – | 0.271 | 0.156 |
| Moisture constants, with rain shadows scored | 45 | 0.290 | 0.186 |

- **Belts.** Pressure winds blending into the belts from 37–52° scored best, but over a
  mid-latitude continent its heat low then turned the westerlies, and the synthetic
  range in `test_planet` kept a windward/lee ratio of 1.19 against the 1.3 it requires.
  Blending from 30–45° costs 0.004 and gives 1.34; from 25–40° costs 0.04.
- **Rain shadows.** The score does not see them, and the fit wetted interiors with
  recycling, storm moisture reaching 6,200 km inland, three times the eddy mixing and a
  third of the ocean evaporation. Earth's mid-latitude rain shadows filled in. Windward
  over lee median rain on the 225k mesh:

  | Range | Earth | v52 climate | Before the shadow refit | Final |
  |---|---:|---:|---:|---:|
  | Cascades 44–49°N | 4.5 | 2.0 | 1.4 | 1.8 |
  | Sierra Nevada 36–40°N | 2.7 | 1.7 | 1.3 | 1.3 |
  | Rockies 45–52°N | 1.7 | 1.6 | 1.4 | 1.6 |
  | Patagonia 40–50°S | 10.8 | 1.7 | 1.3 | 1.5 |
  | Norway 59–64°N | 2.4 | 1.8 | 1.1 | 1.7 |
  | Southern Alps 42–46°S | 1.5 | 1.2 | 1.1 | 1.2 |

  No single constant restored them, nor did confining rain under low pressure to the
  tropics or a stronger orographic share; the old moisture constants did, at a score
  of 0.42. A last fit of the six moisture constants added 0.3 × the mean |log| of
  these ratios against Earth's to the score: ocean evaporation went back up to 0.2,
  mixing down to 2.2 times its old value, recycling to 0.81 and storm reach to
  8,000 km.

Final constants: thermal pressure 3.6 hPa per °C over 955 km, friction
2.06×10⁻⁴ s⁻¹, belts blended from 30–45°, wind cap 1.35, storm table as before ×1.04,
rain 0.11 of the column per 1,000 km per hPa, storms stopped at 11 hPa, drying 0.0019
per step per hPa, monsoon inflow 2.7 m/s, recycling 0.81, ocean evaporation 0.2,
storm reach 8,000 km and eddy mixing 3.3×10⁵–1.5×10⁶ m²/s.

## The climate on Earth

Median rain on land, mm a year:

| Latitude | Earth | v52 climate | ADR-0176 |
|---|---:|---:|---:|
| 0–10° | 1,735 | 1,251 | 1,941 |
| 10–20° | 846 | 622 | 729 |
| 20–30° | 314 | 740 | 300 |
| 30–40° | 404 | 606 | 323 |
| 40–50° | 478 | 518 | 559 |
| 50–60° | 533 | 373 | 474 |
| 60–70° | 365 | 228 | 335 |

By distance from the coast (0–100 / 100–300 / 300–600 / 600–1,000 / 1,000–1,500 km):

| Belt | Earth | v52 climate | ADR-0176 |
|---|---|---|---|
| Tropics 0–20° | 1,712 / 1,145 / 1,130 / 1,231 / 1,246 | 2,744 / 1,806 / 1,138 / 812 / 622 | 1,440 / 1,499 / 1,698 / 1,646 / 855 |
| Subtropics 20–35° | 405 / 284 / 286 / 351 / 357 | 1,178 / 895 / 743 / 563 / 276 | 468 / 302 / 217 / 355 / 208 |
| 35–55° | 805 / 598 / 533 / 356 / 337 | 896 / 642 / 481 / 358 / 329 | 845 / 701 / 550 / 389 / 367 |
| 55–70° | 495 / 459 / 380 / 454 / 465 | 430 / 307 / 225 / 200 / 210 | 490 / 433 / 340 / 323 / 365 |

Regions, annual median with the warm and cold half-years' totals:

| Region | Earth | v52 climate | ADR-0176 |
|---|---|---|---|
| Sahara | 25 (13 / 4) | 365 (230 / 92) | 151 (140 / 2) |
| Arabia | 101 (32 / 65) | 1,155 (813 / 263) | 205 (155 / 50) |
| Kazakh steppe | 156 (70 / 86) | 524 (181 / 337) | 467 (343 / 111) |
| Gobi | 112 (96 / 11) | 252 (69 / 180) | 252 (233 / 0) |
| India | 1,042 (931 / 106) | 483 (286 / 216) | 1,093 (1,069 / 4) |
| Sahel | 538 (516 / 23) | 248 (167 / 71) | 933 (927 / 0) |
| Southern China | 1,525 (1,099 / 380) | 1,298 (1,080 / 211) | 1,429 (1,384 / 36) |
| Inland Australia | 263 (181 / 75) | 734 (517 / 183) | 176 (169 / 6) |
| Mexico | 551 (416 / 112) | 1,136 (813 / 246) | 395 (261 / 94) |
| Western Europe | 795 (397 / 402) | 765 (388 / 402) | 788 (205 / 589) |
| Russia 55°N | 551 (327 / 228) | 334 (203 / 131) | 493 (386 / 94) |
| Western Siberia | 508 (325 / 182) | 185 (110 / 73) | 314 (311 / 0) |
| Eastern Siberia | 350 (251 / 90) | 180 (94 / 86) | 277 (269 / 5) |
| Interior Canada | 440 (311 / 129) | 322 (164 / 154) | 401 (296 / 96) |
| Western Amazon | 2,503 (1,531 / 964) | 1,029 (599 / 432) | 1,865 (1,623 / 159) |
| Congo | 1,708 (1,060 / 664) | 820 (395 / 403) | 988 (775 / 329) |

Land under 250 mm a year is 19.1 % (Earth 21.8 %, v52 14.9 %); over 2,000 mm 12.0 %
(8.1 %, 9.7 %). The score falls from 0.63 to 0.29 and the bins from 0.49 to 0.19.

- **Deserts and monsoons are where Earth's are.** The Sahara and Arabia get a sixth of
  their former rain, India, the Sahel and southern China summer monsoons, and the
  tropics keep their rain far inland.
- **Boreal interiors** get 0.6–0.9 of Earth's rain, from 0.4–0.7.
- **Summer rain is right; winters are too dry.** Winter highs stop storms and dry the
  air in full, so continental interiors get almost nothing in the cold half-year
  (western Siberia 0 mm against Earth's 182). Western Europe's summer is too dry
  (205 against 397 mm) and its winter too wet.

## The product path

Planet builds carry moisture on a coarser mesh and downscale its rain to the fine mesh by
linear theory (ADR-0125). Run that way on Earth, from the 225k mesh to the 3.6M one,
windward over lee median rain is:

| Range | Earth | v52 climate | ADR-0176 |
|---|---:|---:|---:|
| Cascades 44–49°N | 4.8 | 1.9 | 1.6 |
| Sierra Nevada 36–40°N | 3.0 | 1.7 | 1.4 |
| Rockies 45–52°N | 1.8 | 1.6 | 1.7 |
| Patagonia 40–50°S | 10.7 | 1.7 | 1.5 |
| Norway 59–64°N | 2.7 | 1.7 | 1.6 |
| Southern Alps 42–46°S | 1.3 | 1.2 | 1.2 |
| Western Ghats 10–18°N | 3.6 | 0.3 | 3.8 |

Under the monsoon the Western Ghats rain on their windward side as Earth's do, where the
belts' easterlies had wetted their lee. Mid-latitude ranges keep most of their earlier
contrast, still well under Earth's (Patagonia 1.5 against 10.7).

## Aethelara

The climate run on Aethelara's 200k climate mesh with the relief of the v52 builds,
median rain on land, mm a year:

| Latitude | Seed 20261006, v52 | ADR-0176 | Seed 1337, v52 | ADR-0176 |
|---|---:|---:|---:|---:|
| 0–10° | 1,211 | 1,499 | 1,171 | 1,493 |
| 10–20° | 584 | 754 | 550 | 804 |
| 20–30° | 608 | 194 | 563 | 233 |
| 30–40° | 508 | 193 | 523 | 196 |
| 40–50° | 551 | 524 | 552 | 513 |
| 50–60° | 357 | 420 | 360 | 431 |
| 60–70° | 226 | 275 | 232 | 289 |

- **Subtropical interiors become deserts.** On seed 20261006 subtropical land gets 472,
  282, 166, 73 and 24 mm at 0–100, 100–300, 300–600, 600–1,000 and 1,000–1,500 km from
  the coast (1,125, 848, 537, 465 and 295 mm before). Land under 250 mm grows from 15.7
  to 24.5 % (seed 1337: 16.5 to 23.2 %; Earth 21.8 %).
- **Tropical interiors stay wet:** 1,171 mm at 600–1,000 km (565 mm before).
- **High latitudes are wetter.** The dry 50–60°S land gets 408 and 437 mm on the two
  seeds (319 and 330 mm before).

The 3.2M builds with the new climate (`planet-climate-v12`, relief
`sphere-mesh-stream-power-v53`) against the v52 builds:

| Build | Seed 20261006, v52 | ADR-0176 | Seed 1337, v52 | ADR-0176 |
|---|---:|---:|---:|---:|
| Median rain at 20–30° (mm) | 617 | 233 | 564 | 268 |
| Median rain at 50–60°S (mm) | 317 | 419 | 330 | 443 |
| Land under 250 mm | 15.7 % | 22.7 % | 16.8 % | 21.4 % |
| Köppen B (dry) share of land | 28.3 % | 36.6 % | 28.5 % | 35.4 % |
| Mean runoff on land (mm) | 244 | 263 | 244 | 251 |
| Rivers over 5,000 / 10,000 m³/s | 8 / 1 | 25 / 4 | 11 / 0 | 23 / 7 |
| Largest discharge (m³/s) | 16,500 | 18,500 | 10,000 | 19,000 |
| Water through basins over 0.1 M km² | 33 % | 46 % | 34 % | 50 % |
| Ice-free land: median height, above 1 km | 395 m, 17.3 % | 394 m, 16.0 % | 329 m, 11.3 % | 326 m, 10.4 % |

Earth's sea-bound water passes 53 % through basins over 100,000 km² and 35 % through
those over 1 M km² (HydroRIVERS); on the two seeds basins over 1 M km² now carry 5 and
9 %, from 2.5 and 3.5 %. About 30 % of Earth's land is dry (Köppen B; Peel et al.
2007).

## What remains

- **Winters are too dry under continental highs.** Winter highs stop storms in full and
  dry the air, so interiors get almost no cold-season rain or snow (western Siberia
  0 mm against Earth's 182 in its cold half-year). Fitting how far highs stop storms
  needs a score for each half-year.
- **Mid-latitude rain shadows** are weaker than Earth's on the moisture mesh and after
  downscaling: Patagonia's lee gets 860 mm against Earth's 200.
- **The Sahel and the wet tropics.** The Sahel gets 933 mm against 538, the Congo 988
  against 1,708 and the western Amazon 1,865 against 2,503.
- **Arabia** keeps twice Earth's rain, most of it in summer (155 mm in the warm half
  against 32).
- Recycling (0.81) and storm moisture reach (8,000 km) ended near the bounds of their
  fit.

Scripts are kept locally in `artifacts/research-notes/inland-rain/`, not tracked in the
repository:
- `obs_winds.py` puts the NCEP/NCAR long-term means onto the 225k mesh
  (`obs-winds-225000.npz`, kept; the downloads are deleted);
- `oracle.py` runs the climate with Earth's winds, Earth's rising air or the model's
  pressure as rising air; `wind_skill.py`, `transect.py` and `oracle_diag.py` compare
  winds and moisture along sections;
- `fit_circ.py` and `fit_asc.py` fit the prototype (`fita1–3.log`), `fit_shadow.py` the
  product's moisture constants with the rain-shadow term (`fits1.log`);
- `prod_check.py` scores a product tree on Earth, `rainshadow.py` and `fine_shadow.py`
  give the windward/lee ratios on the 225k and 3.6M meshes, `synth_check.py` the
  synthetic test cases, `report_tables.py` the tables above, and `aeth_trial.py` the
  climate on Aethelara's 200k mesh.
