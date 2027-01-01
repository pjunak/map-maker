# ADR-0176: Rain follows rising air under winds from pressure

- Status: accepted (experimental product path)
- Date: 2026-11-21
- Replaces the climate's prescribed wind belts and its latitude table of ascent
  (ADR-0125 keeps its downscaling, now under each season's pressure winds); climate
  algorithm `planet-climate-v12`, relief algorithm `sphere-mesh-stream-power-v53`.
- Amended by [ADR-0177](0177-winter-highs-weaken-storms-without-stopping-them.md): high
  pressure weakens storm rain over 40 hPa instead of stopping it at 11 hPa, and dries
  the air at 0.003 per hPa.
- Amended by [ADR-0178](0178-poleward-air-rises-and-the-rain-constants-are-refitted.md): air
  flowing poleward in the subtropics rises, and the rain constants are refitted.
- Evidence: [rain follows rising air](../research/climate-and-water/2026-11-21-rain-follows-rising-air.md).

## Context

On Earth's own relief the climate gave the Sahara and Arabia 10–15 times Earth's rain
and India and the wet tropics half of theirs ([rain inland and at high
latitudes](../research/climate-and-water/2026-11-19-rain-inland-and-at-high-latitudes.md)). Its winds blew
in prescribed belts that moved with the season, plus up to 10° more over subtropical
land, and its rain followed a latitude table of ascent that moved with them. In northern
summer that put the tropical rain belt, with its trade easterlies, over the Sahara and
Arabia.

Run on Earth with NCEP/NCAR reanalysis winds (1991–2020 long-term means), the moisture
transport still rained 1,200 mm on Arabia: better winds alone do not place the rain.
Rain driven by the reanalysis's own rising and sinking air at 500 hPa scored 0.31–0.33
where the climate scored 0.63 (lower is better). Rain needs rising air, and rising air
comes from the pressure field.

## Decision

1. **Sea-level pressure** for each half-year (`planet_circulation`) is latitude belts
   placed from the season's thermal equator (8° at Earth's tilt) plus a thermal part:
   3.6 hPa lower for each °C a region's sea-level temperature exceeds the mean of its
   latitude, smoothed over about 950 km. Summer heat lows and winter continental highs
   follow from the planet's own temperatures.
2. **Surface winds** balance the pressure gradient, the Coriolis force and linear
   friction (2.06×10⁻⁴ s⁻¹), so they cross the isobars towards low pressure. Their median
   is scaled to the climate wind speed and capped at 1.35 times it. Between 30° and 45°
   latitude they blend into the prevailing westerly and polar belts.
3. **Rising and sinking air** come from an ascent pressure: the belts, plus a heat low
   only as far as the monsoon feeds it, in full under westerly or poleward inflow of
   2.7 m/s and not at all under easterly, equatorward trades. Within 5–15° of the
   equator the trough rises whatever its inflow.
4. **Rain** removes 0.11 of the column per 1,000 km for each hPa of ascent pressure below
   zero. Mid-latitude storms keep a latitude table, but high pressure stops them (in full
   at 11 hPa) and dries the air (0.0019 of its moisture per step per hPa). The latitude
   table of ascent and the extra monsoon shift are removed.
5. Land recycling becomes 0.81 (0.38), ocean evaporation 0.2 (0.25), storm moisture
   reaches 8,000 km inland (1,200 km) and eddy mixing is 2.2 times its earlier
   diffusivity. The constants were fitted on Earth's 225k-node mesh against WorldClim 2.1
   by rain in latitude and coast-distance bands, its spread and 16 regions, with the
   windward/lee ratios of six mid-latitude ranges scored for the moisture constants.
6. The climate keeps each season's winds (`season_wind_east`, `season_wind_north`);
   downscaled rain takes the fine relief's windward contrast under them. The climate
   algorithm becomes `planet-climate-v12` and, as runoff erodes, the relief algorithm
   `sphere-mesh-stream-power-v53`.

## Alternatives considered

- **Pressure winds with the latitude table of ascent** (fitted, 0.49): winds better
  placed, but rain still followed latitude, so Arabia kept five times Earth's rain.
- **Observed winds** with the latitude table (0.72–0.77): see Context.
- **Rain under any low pressure** (0.45): every heat low rains, so the Sahara gets
  588 mm and inland Australia 452 mm (Earth 25 and 263).
- **Heat lows fed by westerly inflow only** (0.38): southern China's monsoon blows from
  the south and dries to 386 mm (Earth 1,525).

## Consequences

- On Earth's relief the score against WorldClim falls from 0.63 to 0.29. The Sahara gets
  151 mm (Earth 25; before 365), Arabia 205 (101; 1,155), India 1,093 (1,042; 483), the
  Sahel 933 (538; 248) and the western Amazon 1,865 (2,503; 1,029); 19.1 % of land gets
  under 250 mm (21.8 %; 14.9 %).
- Mid-latitude rain shadows stay about as they were: windward over lee rain after
  downscaling is 1.6 behind the Cascades (1.9 before, Earth 4.8) and 1.5 behind the
  Andes in Patagonia (1.7, 10.7). The Western Ghats rain on their windward side (3.8,
  Earth 3.6), where they were wet in their lee (0.3).
- On the 3.2M builds median rain at 20–30° falls from 617 and 564 mm to 233 and 268 mm,
  dry 50–60°S land gets 419 and 443 mm (317 and 330), and dry land grows from 16–17 % to
  21–23 %. Twice to three times as many rivers carry over 5,000 m³/s, and basins over
  100,000 km² carry 46–50 % of the sea-bound water (33–34 %; Earth 53 %). Heights hold.
- What remains: winters under continental highs get almost no rain or snow, as highs
  stop storms in full; mid-latitude rain shadows are weaker than Earth's; the Sahel is
  too wet and the Congo too dry.
