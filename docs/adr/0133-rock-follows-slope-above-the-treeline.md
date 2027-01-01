# ADR-0133: Rock follows slope above the treeline

- Status: accepted (experimental product path)
- Date: 2026-11-11
- Refines the atlas's slope colours of
  [ADR-0105](0105-regional-levels-see-level-1-slopes.md) (decision catalog D28).
- Evidence: [Earth's slopes and rock at every level](../research/regional-maps/2026-11-11-earth-slopes-and-rock-at-every-level.md).

## Context

The natural-colour atlas mixed in bare rock by slope alone, 0.75 of
`smooth(s, 0.08, 0.3)` in units of `slope_scale` (3.5 on regional maps), and a
quarter more from 3,000 to 4,500 m whatever the climate. The thresholds were set by
eye. Drawn alike at the app's pixel sizes, Aethelara's colour slopes match Earth's
ranges at every level (0.80–1.14 of the Annapurna's, Taiwan's and the Southern
Alps'), so Earth's land cover at those slopes can set them.

On seven ranges, ESA WorldCover shows that rock depends on whether vegetation grows.
Forest belts are 1–13 % bare at any drawn slope. Wet alpine ground in the Alps and
the Southern Alps is about a fifth bare at colour slope 0.1 and three quarters from
0.35. The atlas drew almost no rock on alpine slopes (0.01 against WorldCover's
0.44–0.56 in the Alps), and drew rock on warm high ground that Earth keeps forested
or farmed.

## Decision

1. **Above the treeline** (the tundra weight, `1 − smooth(summer, 7.5, 10.5)` of the
   warm season), rock covers 0.75 of `smooth(s, 0, 0.1 × slope_scale)`.
2. **Below it** the steep-slope curve stays: 0.75 of `smooth(s, 0.08, 0.3)` in units
   of `slope_scale`.
3. **No rock by height.** Cold high ground carries its rock through the treeline.
4. Display only: the atlas on planet and regional maps changes; tiles, exported
   relief and the algorithm identifiers do not.

## Alternatives considered

- **Thresholds lowered everywhere.** Forest belts would turn grey on ground Earth
  keeps green: at colour slope 0.3–0.45 Earth's forest is 3–5 % bare.
- **Rock under forest from Earth's own curve** (0.12–0.15 of a ramp up to colour
  slope 1.05–1.2). It fits forest belts slightly better (rms 0.005–0.014 against
  0.010–0.024), but forested ground seldom reaches the slopes where the two differ.
- **Bare drylands as rock.** The Zagros' and Nevada's bare ground at any slope is
  drawn by the atlas's desert and bare-dryland colours, which follow aridity.

## Consequences

- Rock on alpine ground drawn alike matches WorldCover within 0.02–0.15: Alps 0.40
  against 0.48 on provinces, Southern Alps 0.43 against 0.45. The error over slope
  bins there falls 2.5–4 times.
- Tropical ranges such as Aethelara's ranges A and C stay below the treeline and
  barely change. Alpine slopes turn a little greyer: rock and tundra are close in
  colour, and mean lightness moves by up to 0.5 L*.
- High cold deserts are drawn bare through their vegetation, not rock. Plateaus such
  as the Annapurna's Tibetan side lose the rock the height term gave them.
