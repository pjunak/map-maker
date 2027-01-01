# ADR-0152: Ice of a colder age scours the lake basins

- Status: accepted (experimental product path)
- Date: 2026-11-18
- Refines the ice of
  [ADR-0093](0093-ice-sheets-from-mass-balance-and-shallow-ice-flow.md) and the
  planet's lakes; relief algorithm `sphere-mesh-stream-power-v49`.
- Evidence: [lakes where ice stood](../research/climate-and-water/2026-11-18-lakes-where-ice-stood.md).

## Context

The planet scoured lake basins up to 300 m deep into every lowland whose summers stay
below about 14–19 °C. On seed 1337 lakes covered 21 % of the ice-free land at
70–90°S and 15 % at 50–70°S, a blocky mosaic on the world map. On Earth, land that
ice covered 21,000 years ago holds 16 lakes of at least 283 km² (two nodes of a 12 km
mesh) per million km², on 3.8 % of it (HydroLAKES, ICE-6G_C). Cool land that ice
never covered holds 2–5 per million km², on 0.2–0.5 %. With the scour gated, the five
largest lakes left (62,500–128,300 km²) all lay in interior sags in sub-humid and
cold climates, where Earth's never-glaciated land holds few large lakes outside rifts.

## Decision

1. **A colder age.** The planet grows the ice of ADR-0093 once more with summers
   10 °C colder (`GLACIAL_COOLING_C`) and the air drier by 7 % per degree
   (`planet_ice.glacial_cover`). On Earth's relief and a 48 km mesh, in the planet's
   own climate, that ices 10.9 % of the land that is ice-free today; ice covered
   10.7 % of it 21,000 years ago.
2. **On the climate's coarse mesh.** The ice grows on the 200,000-node mesh the
   climate's moisture transport uses, from the relief before volcanoes and wonders,
   and its cover is carried to the full mesh. The planet's ground keeps it, so a
   wonder pass does not grow it again.
3. **Scour under that ice only.** Lowlands below 900–1,500 m that the colder age's ice
   covered and today's has left are scoured to 300 m: small basins from four-octave
   noise of 120 km wavelength cut between 0.3 and 0.6 (`GLACIAL_LAKE_SPACING_M`,
   `GLACIAL_SCOUR_CUT`), within the lake districts, and a few broad ones from
   two-octave noise of 400 km cut between 0.39 and 0.62 (`GLACIAL_BASIN_SPACING_M`,
   `GLACIAL_BASIN_CUT`). Summer temperature no longer scours anything.
4. **Sags stay open in dry climates.** An interior sag's depth fades as precipitation
   over potential evapotranspiration rises from 0.3 to 0.8 (`SAG_WETNESS_FADE`).
5. The relief algorithm becomes `sphere-mesh-stream-power-v49`.

## Alternatives considered

- **A colder summer threshold.** Earth's land with a warmest quarter below 16.5 °C is
  two and a half times its formerly glaciated land and overlaps it by a third (overlap
  over union 0.32); the cold, dry lands it adds hold few lakes.
- **The colder age's ice on the full mesh**: the same lowland ice (overlap over union
  0.85 with the 200,000-node mesh) in ten times the time, 110 s of a 3.2M build.
- **Small scour basins alone** (120 km, cut 1.2–2.4 deviations): Earth's number of
  lakes, 15.5 per million km², but 2.0 % cover and one lake above 10,000 km² where
  Earth has three on as much land.
- **Sags at full depth in every climate**: 1.86 % of never-glaciated land under lakes
  at P/PET 0.5–1 and 0.67 % at 1–2, against Earth's 0.80 % and 0.18 %. Fading over
  0.4–1.0 left 1.33 % at 0.5–1; over 0.2–0.6, 0.55 %.

## Consequences

- On the 3.2M seed 1337 lakes cover 0.80 % of the land (2.40 % under v48; Earth's
  lakes of that size 0.81 %): 447 lakes, from 954. At 70–90°S / 50–70°S / 50–70°N
  they cover 4.1 / 3.1 / 0.8 % (21.3 / 15.0 / 6.4 %).
- The land its colder age's ice covered and has left, 4.6 % of the ice-free land,
  holds 18 lakes per million km² on 3.8 % of it, three above 10,000 km² (Earth 16,
  3.8 % and 0.64 per million km²).
- Its never-glaciated land holds 0.67 % (1.77 %; Earth 0.45 %, 0.77 % with the
  Caspian) and nine lakes above 10,000 km² (28; Earth eight and the Caspian).
- Cool lowlands and wet sags are no longer pitted where no lake stood: 11 % of the
  land outside lakes stands higher, by up to 470 m. Climate, ice and the relief
  elsewhere are unchanged.
- Seed 20261006: lakes cover 0.66 % of the land (1.70 %), 8.8 / 1.1 / 0.25 % at
  70–90°S / 50–70°S / 50–70°N (17.9 / 6.1 / 5.5 %); the largest lake is 66,900 km²
  (197,900 km²).
- The colder age's ice follows the planet's zonal climate, which has no stationary
  waves. On Earth the same rules ice as much land as the last glacial maximum did but
  put ice on half of eastern Siberia and a third of High Asia, which stayed ice-free,
  and on a third of North America, where Earth's ice covered two thirds.
- Regional maps draw their smaller lakes as before
  ([ADR-0126](0126-lakes-below-the-planet-mesh.md)): by summer warmth, relief and
  wetness, gathered in the same lake districts.
- A build grows ice twice. The second run adds about 10 s to a 3.2M build.
