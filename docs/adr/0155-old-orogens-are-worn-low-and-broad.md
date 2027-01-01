# ADR-0155: Old orogens are worn low and broad

- Status: accepted (experimental product path)
- Date: 2026-11-18
- Refines [ADR-0154](0154-old-and-minor-belts-follow-sutures-of-older-plates.md) and
  replaces its decision 5 (the uplift of old and minor belts is no longer kept);
  relief algorithm `sphere-mesh-stream-power-v52`.
- Refined by [ADR-0190](0190-margin-ranges-stand-as-one-crest-and-belts-hold-their-height.md): margin ranges stand as one crest,
  and belts hold their height.
- Evidence: [old ranges, low and broad](../research/relief/2026-11-18-old-ranges-low-and-broad.md).

## Context

On the sutures of ADR-0154 old and minor ranges ran as open arcs, and read as thin
straight walls of even height that crossed each other and the rifts.

Sections across Earth's ranges (ETOPO 2022 on 12 km cells) show why. Paleozoic orogens
(Urals, Appalachians, Scandes, Great Dividing Range) stand 0.4–0.7 km above the land
150–300 km to either side and are 85–130 km wide at half that height; young ranges
(Alps, Pyrenees, Caucasus, Tian Shan) stand 1.5–2.6 km. The planet's old orogens rose
at 0.45 of an active belt's rate over half-widths of 40–100 km: they stood 1.7–1.9 km
high and 60 km wide, as high as the Pyrenees and half as wide as the Urals.

Minor belts carried one crest of even height. Active belts dipped lower between
massifs than Earth's young ranges: the lowest tenth of their crest stood 0.43–0.46 of
the median above the land beside it, against 0.44–0.75. And belts of different kinds
were laid independently, so they crossed and added up.

## Decision

1. **Old orogens rise at 0.02 of an active belt's rate** (`OLD_OROGEN_SHARE`, 44 m/Myr)
   over half-widths of 100–250 km (`OLD_HALF_WIDTH_M`).
2. **Minor belts vary along strike** through `strike_variation`, as great belts do:
   bends, sideways steps, width, massifs, saddles and gaps.
3. **Saddles stand at 0.3 of a massif** (`MASSIF_FLOOR`, from 0.15), on every kind of
   belt.
4. **A younger structure cuts an older one.** Old orogens and minor belts end at a rift
   (fading out over three half-widths of it, 75–135 km), and a minor belt gives way
   where an old or active belt stands.
5. **450 terranes** (`TERRANE_COUNT`, from 300) carry the minor belts, which keep about
   two thirds of their uplift. The uplift of old and minor belts is not held to its
   earlier amount: over eight seeds old belts add 0.8 m/Myr as a land mean (8.0) and
   minor belts 3.8 (6.1), while active belts add an eighth more.
6. `older_belts` in `planet_forcing` lays old orogens and minor belts and is tested on
   its own. The relief algorithm becomes `sphere-mesh-stream-power-v52`.

## Alternatives considered

- **Rates of 0.08–0.12** with half-widths of 72–180 km: old orogens 0.9–1.1 km above
  their base at 800,000 nodes. Height answers weakly to the rate, as slower belts also
  carry harder rock.
- **Softer rock on old orogens**, so that height follows the rate: old orogens are
  exhumed crystalline roots, and the shield-like rock keeps them standing at a rate
  Earth's old orogens could have.
- **Reshaping rift shoulders:** on Earth the higher shoulder stands 0.45–1.1 km above
  the floor and the planet's 0.9–1.2 km, about as wide; left as they are.
- **Keeping the uplift of old and minor belts** by adding more of them: the planet
  already has more rough low land than Earth (16.8 % of seed 1337's land against
  10.9 %) and less high smooth land.

## Consequences

- On the 3.2M builds old orogens stand 462 m (seed 1337) and 477 m (seed 20261006)
  above the land beside them at the median and are 108 and 96 km wide at half that
  height (Earth 0.4–0.7 km and 85–130 km); under v51 they stood 1.9 and 1.7 km and were
  60 km wide.
- Minor belts stand 0.95 and 0.67 km at the median with massifs of 1.2–1.3 km. The
  lowest tenth of an active belt's crest stands 0.54 and 0.47 of the median (0.46 and
  0.43; Earth 0.44–0.75).
- Heights hold: seed 1337's ice-free land has a median of 329 m (336 m) with 11.3 %
  above 1 km (11.8 %), seed 20261006's 395 m (395 m) with 17.3 % (17.4 %). Slopes at
  the 90th percentile are 0.0228 and 0.0221 (0.0245 and 0.0229; Earth 0.0229), nearly
  flat land 24.5 and 24.3 % (24.1 %; Earth 26.0 %), and land with 500 m of relief
  within 50 km 38.9 and 39.3 % (40.2 %; Earth 36.8 %).
- Seed 1337's rough ground keeps 0.28 of its strike over 400 km (0.32 under v51, 0.19
  under v50; Earth 0.36): the straight walls no longer count as rough ground. Seed
  20261006's keeps 0.31 (0.30).
- Over eight seeds, belts ring 24 of 3,600 terranes.
- What remains: rift shoulders run as twin ridges without a break; the planet still has
  more rough low land than Earth (15.6–16.3 % against 10.9 %) and less high smooth
  land; old orogens have gaps on a third of their length; the main seed has few minor
  belts.
