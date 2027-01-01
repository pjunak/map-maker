# Decisions: Climate, ice and water

The climate of the planet, its rain, ice, runoff, lakes and the water its rivers carry. Reports:
[research index](../research/climate-and-water/README.md). Open work: [TODO](../../TODO.md).
How rivers erode is in [land relief](relief.md); rivers and lakes of zoomed maps are in
[regional maps](regional-maps.md).

## What holds now

**Climate** (`planet-climate-v14`, `pipeline/planet_climate.py`, `planet_circulation.py`,
`planet_orographic.py`). Two half-years, one pass, no energy balance:

1. Temperature is prescribed: sea temperature by latitude, lapse rate, distance that the air
   travelled over land, and extra warmth over broad high ground.
2. Winds come from sea-level pressure: latitude belts plus heat lows and cold highs from the
   planet's own temperatures.
3. Moisture is carried by those winds on at most 200,000 nodes (about 48 km) and rains out where
   air rises. High pressure weakens storms and dries the air.
4. Rain is brought down to the fine mesh with windward and leeward slopes from linear theory.
5. All rain is scaled to a stated land mean (800 mm a year by default).
6. Evaporation follows Hargreaves, runoff follows Budyko and Fu, zones follow Köppen and Geiger.

**Ice** (`planet_ice.py`) grows where snow outweighs melt and flows by the shallow-ice rule for
100,000 years. A second run, 10 °C colder, gives the ice of a colder age, whose bed is scoured into
lake basins. **Lakes** (`planet_lakes.py`) fill young basins: rifts, dry inland sags and
scoured lowland. A lake overflows, or shrinks until evaporation balances its inflow.

**Gates** ([ADR-0180](../adr/0180-accept-the-planet-against-an-earth-scorecard.md)). The scorecard
command does not score water and climate yet. These figures come from kept scripts.

| Climate v14 on Earth's own relief, against WorldClim 2.1 | Score | Rule |
|---|---:|---|
| C1 annual rain | 0.263 | at most 0.347: passes |
| C3 winter rain | 0.466 | at most 0.347: accepted for now |
| C2, C4, C5 deserts, subtropical coasts, rain shadows | | by region: accepted for now |
| The fit's own target over all terms | 0.765 | none |

| Water of the drawn world, 3.2M nodes, relief v56 | Earth | 20261006 | 1337 |
|---|---:|---:|---:|
| W1 lakes, share of land (stitched relief v73: 0.54 %) | 0.81 % | 0.82 % | 0.67 % |
| W3 water through basins over 100,000 km² | 52.7 % | 53.6 % | 55.8 % |
| W4 runoff that reaches the sea, mm a year | 278 | 254 | 243 |
| W5 dry land, under 250 mm a year | 21.9 % | 20.2 % | 19.0 % |

These four pass. W2 (very large basins) misses and is kept under
[land relief](relief.md#water-through-very-large-river-basins). C6 (temperature) and W6 (mountain
ice) are [blocked](relief.md#blocked-checks).

## D15 — Dupuit groundwater, GroundwaterDupuitPercolator, GOEMod, MODFLOW

**Not built.** Groundwater could change how dense streams are, feed springs and move divides. It
must not excuse an unexplained pit in the surface. It needs recharge, aquifer storage and exchange
with rivers, not a link to an arbitrary outlet. Only the import of Landlab's component was checked;
the other programs are untested. **Reopens with** a measured gap in drainage density that the
surface processes cannot close
([review](../research/climate-and-water/2026-09-25-groundwater-and-terrain-architecture.md)).

## D19 — seasonal energy balance, moisture advection and land-water/runoff budget

**Rain follows rising air** ([ADR-0176](../adr/0176-rain-follows-rising-air-under-pressure-winds.md)).
Winds from pressure alone left Arabia wet, even Earth's own winds. So low pressure rains, high
pressure dries, and a summer heat low rises only where westerly or poleward inflow feeds it. It
brought the Sahara from 365 to 151 mm and gave India its monsoon. The annual score is close to that
of rain from Earth's own rising air
([report](../research/climate-and-water/2026-11-21-rain-follows-rising-air.md)).

**Winter highs weaken storms** over 40 hPa and do not stop them
([ADR-0177](../adr/0177-winter-highs-weaken-storms-without-stopping-them.md)). Earth's lowland at
40–70° N gets about half its winter rain under highs
([report](../research/climate-and-water/2026-11-22-winter-snow-under-continental-highs.md)).

**Air flowing poleward rises** in the subtropics, and the rain constants are refitted with it
([ADR-0178](../adr/0178-poleward-air-rises-and-the-rain-constants-are-refitted.md)). The overall
score fell from 0.856 to 0.765. The south-eastern US gets 0.72 of Earth's rain, eastern Australia
0.85 and the Ganges 1.17
([report](../research/climate-and-water/2026-11-23-east-coasts-and-the-monsoon.md#adoption-of-the-single-pass-refit)).

**Moist air flows round high ground.** It climbs only about 700 m, and ocean currents follow their
coast over 300 km ([ADR-0139](../adr/0139-moist-air-flows-round-high-ground.md)). Without this the
wettest 30 km of Aethelara got 21 m of rain a year at 2–6 km height; now 9.2 m on lower slopes
(Earth about 7 m, [hotspots](../research/climate-and-water/2026-11-12-orographic-hotspots.md)).

**Mixing** uses a physical diffusivity (0.4–1.8 × 10⁶ m²/s by latitude), so it does not change with
the mesh.

**The moisture budget does not close.** Mixing adds 1.22–1.34 % of the gross rain and the carrying
step loses 3.9–7.2 %. Correcting the mixing alone made rain worse (T55). Next: test the carrying
step with a passive tracer in a rotating wind, to tell its error from real convergence
([ledger](../research/climate-and-water/2026-12-13-flood-ice-and-moisture.md#atmospheric-moisture)).

**Rejected.** Each of these mended one region and broke another: recycling, storm reach, mixing,
seasonal capacity, Budyko recycling, rain by relative humidity, and monsoons driven by high ground.
A fit of nine constants scored best by erasing the deserts
([report](../research/climate-and-water/2026-11-19-rain-inland-and-at-high-latitudes.md)). See also
T31 and T32.

**Great rivers.** Drainage gathers as Earth's does, apart from an Amazon. The great basins are dry
because the drawn world puts most of them 15–40° from the equator. Figures and bound are under
[land relief](relief.md#water-through-very-large-river-basins)
([report](../research/climate-and-water/2026-11-19-great-rivers.md)).

**Reopens with** an energy balance, or a circulation idea with a physical basis.

## D20 — Smith-Barstad orographic precipitation, Climlab, xclim

**Smith and Barstad's linear theory is used** below the moisture mesh, written in-house without a
dependency ([ADR-0125](../adr/0125-orographic-rain-below-the-moisture-mesh.md)). It was fitted to
CHELSA rain at twelve ranges of Earth: delays of 2,000 s and a moist stability of 0.003 s⁻¹. At
eight ranges it removes 8–47 % of the fine-scale variance. It overshoots round isolated high
volcanoes ([report](../research/climate-and-water/2026-11-10-orographic-rain-below-the-moisture-mesh.md)).

**Climlab and xclim are untested.** Climlab could serve as a control for an energy balance. xclim
derives indicators and makes no climate
([comparison](../research/authoring/2026-09-24-world-context-enrichment.md),
[climate tools](../research/engineering/2026-09-04-technology-and-world-systems.md#climate-software)).

## D22 — ExoPlaSim, Isca, ROCKE-3D, Generic-PCM reduced ocean and GEOCLIM7

**Deferred; none was run.** Full climate, ocean and carbon models add build, cost and calibration
work. Choose one only for a measured gap in circulation or climate history, on fixed test worlds
([comparison](../research/authoring/2026-09-24-world-context-enrichment.md),
[systems review](../research/engineering/2026-09-04-technology-and-world-systems.md)).

## D24 — Koppen/bioclimatic or Holdridge-style classification, wetlands and land use

**Köppen–Geiger classes are used**, from twelve months rebuilt from the two half-years
(`planet_koppen.py`, [report](../research/climate-and-water/2026-10-08-continentality-and-koppen.md)).
Rain with two peaks a year therefore cannot appear.

**Land cover is a stage of its own**, `planet_cover`: continuous shares of trees, grass, bare
ground and wetland, and 21 classes
([ADR-0168](../adr/0168-land-cover-is-a-derived-layer-of-continuous-fields.md)). It replaced the
Whittaker labels. A 12 km mesh finds about 1.8 % wetland, Earth has 6.9 %
([report](../research/living-world/2026-11-10-land-cover-and-tree-instances.md)).

A Holdridge-style view and land use by people are not built here.

## D31 — ice sheets: mass balance with shallow-ice flow; temperature class, balance-flux fixed point

**Present ice** ([ADR-0093](../adr/0093-ice-sheets-from-mass-balance-and-shallow-ice-flow.md)).
Melt follows Ohmura's curve at the surface of the ice, with lapse, drying and albedo feedbacks.
Below the snowline the loss is three times that curve's, because Earth's glaciers lose 7.2 mm of
water per metre of descent there
([ADR-0142](../adr/0142-ice-melts-below-its-snowline-as-fast-as-earths-glaciers.md)). Sheets of
100,000 km² and more that bury their bed are drawn with their own surface. Other ice is drawn as
snow and glaciers.

**Ice of a colder age** ([ADR-0152](../adr/0152-ice-of-a-colder-age-scours-the-lake-basins.md)).
Only lowland it covered is scoured into lake basins. Earth's land under ice 21,000 years ago
holds 16 large lakes per million km², cool land without that ice 2–5. Inland sags fade in wet
climates ([report](../research/climate-and-water/2026-11-18-lakes-where-ice-stood.md)).

**Rejected:**

- An ice class from the warmest month: it ignores snowfall, flow and height.
- Scour by cool summers alone: it put a fifth of seed 1337's land at 60–80° S under lakes.
- Flow that varies from place to place: it did not move the margins.
- Every ice body drawn as a sheet: mountain ice became flat blobs.
- A fixed point of balance flux (T19).

**Candidate, not adopted:** a Chebyshev smoother for the albedo field saves about half of the 98 s
that ice takes in a 3.2M build. It was tested on replays only; the exported ice and the lakes that
follow from it must be checked first
([replays](../research/climate-and-water/2026-12-13-flood-ice-and-moisture.md#ice-albedo)).

**Limits.** No ice shelves and no sea ice. The colder ice follows the zonal climate, so on Earth it
would put much of it in eastern Siberia and High Asia. **Reopens with** ice shelves, sea ice or an
energy balance ([ice sheets](../research/climate-and-water/2026-10-13-ice-sheets.md),
[mountain ice](../research/climate-and-water/2026-11-13-mountain-ice.md)).

## Trials that failed

## T19 - Find ice extent as a fixed point of balance flux and a plastic profile

**Result.** No fixed point: about 345 margin nodes flipped at every iteration (800,000 nodes), and
trimming unsupported nodes went on without end.

**Cause.** Extent is yes or no, while flux and surface are continuous. Removing one margin node
lowers its neighbours and unsupports the next ring. Flow in time steps converges instead. **Reopens
with** a steady-state solver with a continuous margin that is cheaper than time stepping
([report](../research/climate-and-water/2026-10-13-ice-sheets.md)).

## T27 - Orographic rain without airflow dynamics, or kept to half the moisture spacing

**Result.** Without the airflow term the correlation with Earth's rain below 25 km fell at eight of
twelve ranges (mean 0.57 to 0.52), and the fitted winds turned away from the real ones. Kept to
half the moisture spacing, the full theory stayed within 0.91–1.07 on 98 % of the land and changed
nothing.

**Cause.** The airflow over a range shifts and damps its rain shadow. The moisture mesh follows
relief only over several of its spacings. So the full theory acts over one whole spacing
([report](../research/climate-and-water/2026-11-10-orographic-rain-below-the-moisture-mesh.md)).

## T31 - Subtropical circulation fitted to Earth's winds, with a rain refit

**Result.** Wind belts, rising-air belts and a poleward term were fitted to NCEP. Agreement in wind
direction rose from 0.28 to 0.69–0.73. But the annual rain score worsened (0.289 to 0.34–0.36) and
the Ganges kept 0.08–0.10 of its rain. Earth's own pressure scored worse too (0.906 overall).

**Cause.** The summer heat low sits over Tibet, because high ground is reduced to sea level;
Earth's lies over Pakistan. Dry land is 5–7 °C too cold in summer and wet land 2–7 °C too warm.
Winds made from pressure do not reach NCEP's 850 hPa winds even with Earth's pressure. Only the
poleward term was kept (ADR-0178)
([report](../research/climate-and-water/2026-11-23-east-coasts-and-the-monsoon.md)).

## T32 - A second climate pass in which rain heats the air

**Result.** It scored best, 0.681 against 0.765 for the single pass that was adopted, but for the
wrong reason. The fitted rain low is about a hundred times what Earth's pressure supports, pressure
spreads six times as wide as Earth's, and Arabia gets 5.2 times its rain. Temperatures that know
the rain gain only 0.1–0.3 °C.

**Cause.** The low was a free knob on the winds, not a physical low
([report](../research/climate-and-water/2026-11-23-east-coasts-and-the-monsoon.md#a-second-climate-pass)).

## T55 - Correct moisture diffusion alone to improve rain

**Result.** A global correction and a symmetric exchange between nodes both close the mixing's
error. Neither mends the Sahara or Patagonia, and both worsen rain shadows and coasts. Test the
carrying step before any new correction
([ledger](../research/climate-and-water/2026-12-13-flood-ice-and-moisture.md#atmospheric-moisture)).

## Accepted for now

All ratios are the model's rain over Earth's on Earth's own relief, so they serve every drawn
world. The rule is a factor of two either way. The bound lets a ratio move a tenth further out. An
entry reopens when its bound is passed, or when pressure, winds or the moisture mesh change.

**Deserts too wet.**

| Region | Earth, mm a year | Ratio | Bound |
|---|---:|---:|---:|
| Sahara | 25 | 4.79 | at most 5.27 |
| Arabia | 101 | 2.05 | at most 2.26 |
| Kazakh steppe | 156 | 3.02 | at most 3.32 |
| Gobi | 112 | 2.06 | at most 2.27 |

Why: no cooling by evaporation and no clouds, so dry land is too cold in summer, and the heat low
sits over Tibet. Tried: ADR-0176, T31, T32. Untried: moving the heat low off Tibet.

**Winter rain: 0.466 (rule 0.347, bound 0.501).**

| Region | Earth, mm in the cold half-year | Ratio | Bound |
|---|---:|---:|---:|
| Western Siberia | 182 | 0.24 | at least 0.22 |
| Eastern Siberia | 90 | 0.49 | at least 0.45 |
| Eastern US | 531 | 0.33 | at least 0.30 |
| Mongolia | 17 | 3.40 | at most 3.74 |
| North-east China | 57 | 3.23 | at most 3.55 |

Why: the winter high is twice as strong as Earth's and stands at 55–70° N instead of about 48° N.
The storm belt peaks at 47° N. Tried: the storm limits, high strengths and two fits listed in
ADR-0177; none moved the high. Untried: the latitude of the storm belt, the belts poleward of
45°, the depth of the winter trough, a fit for winter alone.

**Subtropical coasts and basins.** Fifteen of 21 regions pass.

| Region | Ratio | Bound |
|---|---:|---:|
| Chile at 30° S | 6.97 | at most 7.67 |
| Namibia | 5.36 | at most 5.90 |
| California | 2.17 | at most 2.39 |
| Middle Niger | 2.13 | at most 2.34 |
| Paraná | 0.10 | at least 0.091 |
| Southern Brazil | 0.19 | at least 0.173 |

On Aethelara, east coasts at 25–35° get 1.1–1.7 times the rain of west coasts, on Earth about five
times. The Paraná moved only under changes that lost the monsoon. Untried: cold currents that dry
west coasts further.

**Rain shadows**, as windward over lee, divided by Earth's: Cascades 0.40 (bound 0.36), Sierra
Nevada 0.38 (0.35), Patagonia 0.12 (0.11; its lee gets 860 mm, Earth's 200). Rockies and Norway
pass. Tried: ADR-0125, a shadow term in the fit, recycling, mixing and storm reach. Untried: rain
that dries the air which goes on, together with the blocking of ADR-0139.

**Wet tropics.** The Congo gets 0.60 and the western Amazon 0.72 of Earth's rain; inside the rule,
but it costs great rivers.

**Blocked checks.** Temperature (RMS 3.45 °C in summer, 3.72 °C in winter) and mountain ice (about
three times Earth's volume, measured under climate v10) wait for recorded sources. What unblocks
them is under [land relief](relief.md#blocked-checks).
