# ADR-0177: Winter highs weaken storms without stopping them

- Status: accepted (experimental product path)
- Date: 2026-11-22
- Amends [ADR-0176](0176-rain-follows-rising-air-under-pressure-winds.md), decision 4: how
  high pressure acts on storm rain. Climate algorithm `planet-climate-v13`, relief
  algorithm `sphere-mesh-stream-power-v54`.
- Amended by [ADR-0178](0178-poleward-air-rises-and-the-rain-constants-are-refitted.md):
  sinking air dries at 0.00176 per hPa, refitted with the other rain constants.
- Evidence: [winter snow under continental highs](../research/climate-and-water/2026-11-22-winter-snow-under-continental-highs.md).

## Context

Under ADR-0176 high pressure stopped mid-latitude storm rain in full at 11 hPa above
zero. The climate's winter highs over cold continents reach 15–18 hPa. On Earth's relief,
western Siberia and the US Plains therefore got no rain or snow in their cold half-year,
against Earth's 182 and 123 mm. In all, 32.5 % of land at 40–70°N got under 30 mm, against
6.1 % on Earth (WorldClim 2.1).

On Earth the winter highs dry the interiors but never stop their snow. Across lowland at
40–70°N, cold-half-year rain under NCEP/NCAR highs of 9–30 hPa above the global mean is
about half that under weaker ones (103–107 mm against 191–239 mm). Hardly any of that
lowland gets under 30 mm. The climate's winter highs over land are also about twice as
strong as Earth's: the standard deviation of their departure from the latitude mean is
11.2 hPa at 50–70°N, against Earth's 5.2, with a correlation of 0.84.

## Decision

1. Storm rain falls by the share of 40 hPa that the ascent pressure lies above zero, not
   11 hPa, so even the strongest winter highs only halve it.
2. Sinking air under high pressure dries the column by 0.003 of its moisture per step for
   each hPa, up from 0.0019. This keeps subtropical deserts and rain shadows as dry as
   before, now that highs no longer stop storms there either.
3. The climate algorithm becomes `planet-climate-v13` and, as runoff erodes, the relief
   algorithm becomes `sphere-mesh-stream-power-v54`.

## Alternatives considered

The pressure field itself was left unchanged; only its effect on storms was changed.

- **Weaker cold highs**, at half the thermal coefficient for ground colder than its
  latitude, as Earth's pressure suggests: about the same gain and a slightly better annual
  score, but wetter Central Asian winters, a second pressure constant, and the highs keep
  their place.
- **Land highs left out of storm stopping and drying**: Mongolia gets 17 times Earth's
  winter rain and the Kazakh steppe four times.
- **Pressure belts that stay put poleward of 30°**, as Earth's subpolar troughs do:
  the annual score worsens from 0.29 to 0.31–0.33.
- **No storm stopping at all**: similar winters, but a slightly worse annual score than at
  40 hPa.
- **A fit of nine constants**: it chose much the same values, a 40 hPa stop and stronger
  drying, and scored about the same as the two-constant change.

## Consequences

- **On Earth's relief:**
  - land at 40–70°N under 30 mm in its cold half-year falls from 32.5 % to 7.1 %
    (Earth 6.1 %);
  - western Siberia gets 31 mm (Earth 182), eastern Siberia 38 (90), the US Plains 120
    (123) and Russia at 55°N 122 (228);
  - the annual score holds (0.290 → 0.289), but the Congo dries from 885 to 747 mm
    (Earth 1,708);
  - rain shadows change little: the mean |log| of six windward/lee ratios goes from
    0.711 to 0.739.
- **On Aethelara:**
  - land at 40–70° with a cold half-year under 30 mm falls from 34 % to 9 % on both
    seeds;
  - interiors more than 1,000 km inland at 50–60° get about 40 mm instead of none;
  - on the 3.2M builds, dry climates (Köppen B) fall from 36.5 % and 35.3 % of land to
    33.9 % and 32.6 % (Earth about 30 %), and rivers and heights hold.
- **What remains:**
  - the climate's winter high sits over 55–70° rather than over Mongolia (48°N);
  - polar easterlies blow over Siberia, where Earth's surface winds bring Atlantic air;
  - the storm belt peaks at 47°N in northern winter.

  In winter:
  - Siberia stays too dry;
  - Mongolia, north-east China and the Kazakh steppe are too wet (99, 233 and 195 mm;
    Earth 17, 57 and 86);
  - a winter trough at 40–60°N, too deep and too far south, leaves Europe and the
    Mediterranean too wet in winter.
