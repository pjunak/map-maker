# Decisions: Climate, ice and water

## D15 — Dupuit groundwater, GroundwaterDupuitPercolator, GOEMod, MODFLOW

**Disposition and conclusion**

**Component import checked / external candidates untested.** Groundwater can change capture and
spring supply, but does not excuse unexplained surface sinks. Needs recharge, aquifer
head/storage and exchange, not an arbitrary underground receiver link.

**Evidence / reason to revisit**

[Groundwater review](../research/climate-and-water/2026-09-25-groundwater-and-terrain-architecture.md), G1 contract. **M7:**
analytic shallow-aquifer and water-ledger control, then a measured drainage-density gap.

## D19 — seasonal energy balance, moisture advection and land-water/runoff budget

**Disposition and conclusion**

**2026-12-13:** mixing added the equivalent of 1.22–1.34% of simulated gross rain
to the atmospheric inventory on Earth. Both corrections closed that term but
worsened the overall shadow and coastal scores. Test advection separately
([moisture ledger](../research/climate-and-water/2026-12-13-flood-ice-and-moisture.md#atmospheric-moisture)).

**2026-11-24:** adopted the single-pass refit of T32's control (ADR-0178, `planet-climate-v14`).
In the subtropics air flowing poleward of its latitude's mean rises and equatorward air sinks,
at 0.167 hPa per m/s, and seven rain constants are refitted with it. On Earth's relief the score
falls from 0.856 to 0.765, the south-eastern US gets 0.72 of Earth's rain (0.32) and eastern
Australia 0.85 (0.36), and the Ganges keeps its monsoon (1.17); rain shadows score slightly
worse and west coasts stay five to seven times too wet. On Aethelara's climate mesh its
subtropical east coasts get a sixth to a third more rain, and dry land and winter snow hold; on
the 3.2M builds water through basins over 100,000 km² rises from 47–50 % to 52–56 % (Earth 53 %)
([east coasts and the
monsoon](../research/climate-and-water/2026-11-23-east-coasts-and-the-monsoon.md#adoption-of-the-single-pass-refit)).

**2026-11-23 (second pass):** rejected trial (T32). A second climate pass with a low west of the
first pass's rain and rain-aware temperatures scores 0.681 against 0.765 for a single-pass refit
of the same constants. Its fitted low is about a hundred times what Earth's pressure supports,
six times Earth's pressure spread, and wets Arabia; rain-aware temperatures alone gain 0.1–0.3
°C. The single-pass refit with a poleward-wind term (0.765 against 0.856, Ganges 1.17,
south-eastern US 0.72) is the open candidate ([east coasts and the
monsoon](../research/climate-and-water/2026-11-23-east-coasts-and-the-monsoon.md#a-second-climate-pass)).

**2026-11-23 (east coasts):** rejected trial (T31). Subtropical winds fitted to NCEP's, with the
rain refitted, agree far better with Earth's (direction 0.28 to 0.69–0.73) but score worse on
rain (0.34–0.36 against 0.29), and the Ganges loses its monsoon (0.08 of Earth's rain). Earth's
own pressure scores worse too. The climate's temperatures are 5–7 °C too cold over dry land in
summer and 2–7 °C too warm over wet land; Earth's monsoon low lies west of its rain ([east
coasts and the monsoon](../research/climate-and-water/2026-11-23-east-coasts-and-the-monsoon.md)).

**2026-11-22:** high pressure weakens storm rain over 40 hPa instead of stopping it at 11 hPa,
and dries the air at 0.003 per hPa. Earth's lowland at 40–70°N gets about half its winter rain
under highs of 9–30 hPa, and almost none of it goes without. Land there under 30 mm in its cold
half-year falls from 32.5 % to 7.1 % (Earth 6.1 %): western Siberia now gets 31 mm (Earth 182),
the US Plains 120 (123). The annual score holds at 0.29. The climate's winter highs are twice
Earth's strength and centred too far north, so Siberia stays too dry and Mongolia and north-east
China too wet ([ADR-0177](../adr/0177-winter-highs-weaken-storms-without-stopping-them.md),
[winter snow](../research/climate-and-water/2026-11-22-winter-snow-under-continental-highs.md)).

**2026-11-21:** winds come from sea-level pressure for each half-year (latitude belts plus heat
lows and cold highs from the planet's own temperatures, frictional balance), and rain follows
rising air: low pressure rains, high pressure stops storms and dries the air, and a summer heat
low rises only where westerly or poleward inflow feeds it. On Earth's relief the Sahara gets 151
mm (Earth 25; before 365), Arabia 205 (101; 1,155), India 1,093 (1,042; 483) and the western
Amazon 1,865 (2,503; 1,029), and the score falls from 0.63 to 0.29, about that of rain from
Earth's own rising air (NCEP/NCAR, 0.31–0.33); Earth's winds alone had left Arabia at 1,163 mm.
Rain shadows were scored in the last fit, as wet interiors had filled them; winters under
continental highs are too dry
([ADR-0176](../adr/0176-rain-follows-rising-air-under-pressure-winds.md), [rain follows rising
air](../research/climate-and-water/2026-11-21-rain-follows-rising-air.md)).

**2026-11-19 (great rivers):** researched without a change. Against HydroRIVERS, Aethelara's
largest river carries 10–16k m³/s (Amazon 206k) and its 10 largest 9 % of the sea-bound water
(Earth 38 %). Its basins gather drainage about as Earth's do apart from an Amazon, but its
million-km² basins are dry (2–160 mm of runoff) and its wet land is coastal. With the climate's
Earth error divided out of its rain, the largest would carry 26–33k m³/s and water through
basins over 100,000 km² would match Earth's (52–54 % against 53 %) ([great
rivers](../research/climate-and-water/2026-11-19-great-rivers.md)).

**2026-11-19 (rain inland):** researched without a change. Run on Earth's own relief against
WorldClim 2.1, the climate gets mid-latitudes right, but tropical and high-latitude interiors
get a third to two thirds of Earth's rain and the Sahara and Arabia 10–15 times it, as the
summer rain belt follows subtropical land with the trade easterlies. Recycling, storm reach,
mixing, seasonal capacity, Budyko recycling, rain by relative humidity and monsoons driven by
high ground each mended one region and broke another; a nine-parameter fit scored best by
erasing deserts ([rain inland and at high
latitudes](../research/climate-and-water/2026-11-19-rain-inland-and-at-high-latitudes.md)).

**2026-11-12:** moist low-level air rises over high ground only U/N (7 m/s over 0.01 s⁻¹, about
700 m) and flows round the rest without raining, and boundary currents take the side of their
basin averaged over 300 km: Aethelara's wettest 30 km got 21 m a year at 2–6 km where Earth's
(WorldClim, CHELSA) get about 7 m near sea level, and now 9.2 m on windward slopes at 0.4–1.5 km
([ADR-0139](../adr/0139-moist-air-flows-round-high-ground.md), [orographic
hotspots](../research/climate-and-water/2026-11-12-orographic-hotspots.md)).

**2026-11-10:** downscaled precipitation takes the windward and leeward contrast the moisture
mesh cannot hold from linear theory (D20, ADR-0125,
[evidence](../research/climate-and-water/2026-11-10-orographic-rain-below-the-moisture-mesh.md)).

**2026-10-07:** moisture transport runs on at most 200k nodes and is downscaled
([evidence](../research/relief/2026-10-07-earth-scale-landforms.md)). Also **2026-10-07:** moisture eddy mixing is
a physical, mesh-independent diffusivity (1.5–7×10⁵ m²/s by latitude)
([evidence](../research/maps-and-app/2026-10-07-world-scale-detail.md)).

**2026-10-06 experimental (planet harness):** prescribed latitude temperature with
lapse/continentality, two-season wind belts, semi-Lagrangian moisture with storm-track import
and recycling, Hargreaves PET, Budyko runoff; runoff weights erosion
([evidence](../research/climate-and-water/2026-10-06-planet-climate-v0.md)). Seasonal fields, continentality and monsoon shift
follow ([evidence](../research/climate-and-water/2026-10-08-continentality-and-koppen.md)). No energy balance yet.

**Evidence / reason to revisit**

[World review](../research/authoring/2026-09-24-world-context-enrichment.md), equations/units. **M5:** energy-balance
check and accepted heat/water tests with declared uncertainty.

## D20 — Smith-Barstad orographic precipitation, Climlab, xclim

**Disposition and conclusion**

**2026-11-10: Smith-Barstad used** (implemented in-house, no dependency) below the planet's
moisture mesh: fitted to CHELSA at twelve Earth ranges (2,000 s delays, moist stability 0.003
s⁻¹), it removes 8–47 % of fine-scale precipitation variance at eight ranges at their known
winds and overshoots round isolated high volcanoes
([evidence](../research/climate-and-water/2026-11-10-orographic-rain-below-the-moisture-mesh.md), ADR-0125). Earlier: **source
references / untested adapters.** Orographic linear theory is a regional comparator; Climlab
supplies energy-balance controls; xclim derives indicators, not a planet's climate. None is
selected as an entire runtime engine.

**Evidence / reason to revisit**

[World-source comparison](../research/authoring/2026-09-24-world-context-enrichment.md), [climate
tools](../research/engineering/2026-09-04-technology-and-world-systems.md#climate-software). Revisit for a bounded
**M2/M5** validation need; verify current packaging when selected.

## D22 — ExoPlaSim, Isca, ROCKE-3D, Generic-PCM reduced ocean and GEOCLIM7

**Disposition and conclusion**

**Deferred external references.** Larger climate/ocean/carbon models add build, cost and
calibration work; they are not needed to prove the first connected workflow. No local execution
is implied by the source audit.

**Evidence / reason to revisit**

[2026-09-24 comparison](../research/authoring/2026-09-24-world-context-enrichment.md), [earlier systems
review](../research/engineering/2026-09-04-technology-and-world-systems.md). **M8:** choose one only for a measured
circulation/history gap on frozen world fixtures.

## D24 — Koppen/bioclimatic or Holdridge-style classification, wetlands and land use

**Disposition and conclusion**

**2026-10-08: Köppen–Geiger classes** from the planet climate's seasonal fields
([evidence](../research/climate-and-water/2026-10-08-continentality-and-koppen.md)).

**2026-10-06: provisional Whittaker-style labels** from temperature, warm season and P/PET in
the planet harness ([evidence](../research/climate-and-water/2026-10-06-planet-climate-v0.md)); accepted classification still
deferred.

**2026-11-10:** continuous cover fields with 21 classes and a wetland overlay were derived from
the saved fields in a prototype; a 12 km mesh finds about 1.8 % wetland against Earth's 6.9 %
([evidence](../research/living-world/2026-11-10-land-cover-and-tree-instances.md)).

**2026-11-19:** land cover is a pipeline stage (`planet_cover`, ADR-0168): continuous tree,
grass, bare and wetland with 21 classes; on planet-3200k-v32 the class groups match the
2026-11-10 report within 0.5 points. The provisional Whittaker labels are removed.

**Evidence / reason to revisit**

[Environmental
categories](../research/engineering/2026-09-04-technology-and-world-systems.md#zones-biomes-and-environmental-categories),
world sequence. **M8:** accepted climate/water/substrate fields and explicit classification
thresholds.

## D31 — ice sheets: mass balance with shallow-ice flow; temperature class, balance-flux fixed point

**Disposition and conclusion**

**2026-12-13:** the half-weight albedo smoother takes most of the time in
two 3.2M replays. A Chebyshev polynomial roughly halves total ice time.
Verify both exported fields and downstream effects before adoption
([ice replays](../research/climate-and-water/2026-12-13-flood-ice-and-moisture.md#ice-albedo)).

**2026-11-18:** the same rules with summers 10 °C colder, grown on the climate's 200,000-node
mesh, give the ice of a colder age, and only lowlands it covered are scoured into lake basins.
Earth's land under ice 21,000 years ago holds 16 lakes of at least 283 km² per million km² on
3.8 % of it; cool land ice never covered holds 2–5 on 0.2–0.5 % (HydroLAKES, ICE-6G_C). Scouring
by cool summers was **replaced**: it put a fifth of seed 1337's land at 60–80°S under lakes.
Interior sags now fade in wet climates, where Earth's never-glaciated land holds few large lakes
outside rifts ([ADR-0152](../adr/0152-ice-of-a-colder-age-scours-the-lake-basins.md),
[report](../research/climate-and-water/2026-11-18-lakes-where-ice-stood.md)).

**2026-11-13:** below the equilibrium line the deficit is three times the Ohmura curve's, as
Earth's glaciers lose 7.2 mm w.e. per metre of descent there (WGMS), so mountain ice no longer
spreads far below the snowline
([ADR-0142](../adr/0142-ice-melts-below-its-snowline-as-fast-as-earths-glaciers.md)). **Used
(experimental):** ice grows where snowfall outweighs Ohmura-curve melt at the ice surface, with
lapse, drying and albedo feedbacks and a regional summer wander, and flows by the shallow-ice
approximation for 100 kyr; large sheets that bury their bed are drawn with their own surface
inside a warped margin
([ADR-0093](../adr/0093-ice-sheets-from-mass-balance-and-shallow-ice-flow.md)). The
warmest-month ice class was **replaced**: it ignored snowfall, flow and height. A fixed point of
routed balance flux and Nye's profile was a **rejected trial**
([T19](#t19---find-ice-extent-as-a-fixed-point-of-balance-flux-and-a-plastic-profile)):
it never settled. Spatially varying flow did not move margins. Drawing every ice body as a sheet
was rejected: mountain icefields became flat blobs.

**Evidence / reason to revisit**

[Ice report](../research/climate-and-water/2026-10-13-ice-sheets.md), [mountain ice](../research/climate-and-water/2026-11-13-mountain-ice.md). Revisit for
ice shelves and sea ice, or when an energy-balance climate replaces the equilibrium-line fit.

## T19 - Find ice extent as a fixed point of balance flux and a plastic profile

**Hypothesis.** Ice lies where accumulation routed down its surface outlasts melt,
on Nye's perfectly plastic profile from the resulting margin; iterating the two
reaches a self-consistent extent without time stepping.

**Control and inputs.** Aethelara 800k nodes, the planet's climate and relief, the
same mass balance later adopted (Ohmura melt, lapse, drying, albedo share).

**Outcome.** No fixed point. About 345 margin nodes flipped every iteration as
routing changed with the surface. A monotone growth phase settled after 95
iterations at 8,164 nodes; trimming unsupported nodes then removed 587, 364, 172,
107, 77, 62, 46, 43, 41 and 35 nodes in turn without stopping.

**Diagnosed cause.** Extent is binary while flux, surface and routing respond
continuously: removing a margin node lowers its neighbours' plastic surface and
their balance, which unsupports the next ring.

**Disposition.** Replaced by shallow-ice time stepping, which converges by time
([ADR-0093](../adr/0093-ice-sheets-from-mass-balance-and-shallow-ice-flow.md),
[report](../research/climate-and-water/2026-10-13-ice-sheets.md)). Revisit only for a steady-state solver with a
continuous margin (for example a level set) that is cheaper than time stepping.

## T27 - Orographic rain without airflow dynamics, or kept to half the moisture spacing

**Hypothesis.** Rain shadows below the planet's moisture mesh need only upslope
ascent delayed by condensation and fallout, which advection on the mesh could
carry without tangent-plane patches; and the moisture mesh resolves its own
orographic rain down to half its spacing.

**Control and inputs.** CHELSA 1981-2010 annual precipitation and Copernicus
GLO-90 relief at twelve Earth ranges; Aethelara `planet-3200k-v32` with its
200,000-node moisture mesh.

**Outcome.**
- Without the airflow term of the linear theory (moist stability or moisture
  scale height zero), the correlation with Earth's precipitation below 25 km fell
  at eight of twelve ranges (mean 0.57 to 0.52), and the best-fitting winds
  turned away from the known ones at the Western Ghats and the Alborz.
- Divided by its mean over half the moisture spacing, the full theory's factor
  stayed within 0.91-1.07 on 98 % of Aethelara's land, where Aethelara's rain did
  not follow its relief below 100 km either (median correlation 0.25).

**Diagnosed cause.** Rain shadows of mesoscale ranges are shifted upwind and
damped with height by the moist airflow over them, which an upslope model omits;
the moisture mesh's own orographic rain follows relief only over several of its
spacings.

**Disposition.** Not adopted. ADR-0125 solves the full theory on patches and
keeps the moisture mesh's mean over one spacing
([report](../research/climate-and-water/2026-11-10-orographic-rain-below-the-moisture-mesh.md)).

## T31 - Subtropical circulation fitted to Earth's winds, with a rain refit

**Hypothesis.** Subtropical east coasts and great basins are dry, and west coasts
wet, because the climate's subtropical circulation is wrong. Three changes were
fitted to NCEP/NCAR 1991–2020 means, and the rain constants were then refitted:

- wind belts fitted to Earth's zonal-mean pressure;
- rising-air belts fitted to Earth's omega, with summer and winter sides;
- poleward-flowing air rising, as in Sverdrup balance.

**Control and inputs.** `planet-climate-v13` on Earth's 225k mesh against WorldClim
2.1 and NCEP. Its overall score is 0.856, with an annual score of 0.289, a coast term
of 0.833 and the Ganges at 1.09 of Earth's rain.

**Outcome.**
- Wind-direction agreement over land rose from 0.28 to 0.69–0.73.
- The coast term fell to 0.61–0.68, but the annual score rose to 0.34–0.36.
- The Ganges got 0.08–0.10 of Earth's rain.
- Earth's own sea-level pressure departures, used in place of the climate's, scored
  0.906 under the refitted constants.

**Diagnosed cause.**
- The climate's summer heat low sits over Tibet because high ground is reduced to sea
  level. Earth's temperatures put it over Arabia; Earth's lies over Pakistan, west of
  its monsoon rain (a Gill response).
- The climate's temperatures are 5–7 °C too cold over dry land in summer and 2–7 °C
  too warm over wet land.
- Frictional winds from Earth's own pressure match NCEP's 850 hPa winds worse than the
  climate's own winds do.

**Disposition.** Not adopted; the climate stays at v13. A second climate pass in which
rain heats the air, with temperatures that know where it rains, was tried next as T32
([report](../research/climate-and-water/2026-11-23-east-coasts-and-the-monsoon.md)).

## T32 - A second climate pass in which rain heats the air

**Hypothesis.** The climate's heat lows sit in the wrong places and its summer
temperatures ignore rain. A second pass could fix both from the first pass's rain:

- a low west of each rain departure, as in the Gill response to tropical heating;
- dry land warmer and wet land cooler.

The rain constants and T31's poleward-wind term were refitted with them.

**Control and inputs.** `planet-climate-v13` on Earth's 225k mesh against WorldClim
2.1 and NCEP: overall score 0.856, annual 0.289, coast term 0.833, Ganges 1.09. A
second control refitted the same constants and the poleward-wind term with one pass.

**Outcome.**
- Overall score: 0.681 with two passes, against 0.765 for the single-pass refit.
- Rain low: the fit drove it to 34 hPa per unit of relative rain departure, moved
  3,780 km west.
- Pressure: departures from the latitude mean became 6.2–6.3 times Earth's, and their
  correlation with Earth's fell from 0.42–0.65 to 0.05–0.21.
- Lows: the deepest summer low reached −71 hPa (Earth −14).
- Rain: Arabia got 5.2 times Earth's rain, and the Ganges 0.69.
- Temperatures: the land error fell by 0.1–0.3 °C.

**Diagnosed cause.** Regressed on Earth's pressure with the climate's thermal part, a
rain departure built the same way is worth −0.1 to 0.8 hPa in summer. It adds at most
0.03 to the correlation. The fitted low is about a hundred times that, a free knob on
the winds rather than a physical low.

**Disposition.** Not adopted. The single-pass refit, at 0.765 with the Ganges at 1.17,
was adopted instead as ADR-0178 (`planet-climate-v14`)
([report](../research/climate-and-water/2026-11-23-east-coasts-and-the-monsoon.md#adoption-of-the-single-pass-refit)).

## T55 - Correct moisture diffusion alone to improve rain

**2026-12-13.** A global correction and symmetric edge exchange both remove
the mixing inventory drift on Earth's 225k mesh. Neither repairs the Sahara or
Patagonia. Both worsen the mean shadow and coast errors. Keep the v14 control
and isolate advection next. See the
[water ledger](../research/climate-and-water/2026-12-13-flood-ice-and-moisture.md#atmospheric-moisture).
