# Trap benches, shield aprons and closed lakes on fine maps

2026-11-15. A showcase of Aethelara (seed 1337, 3.2M nodes, volcanic islands,
`sphere-mesh-stream-power-v39`) drew three things no satellite map shows:
- contour lines across a snowfield on a province map;
- a volcano as a round disc with a cliff for a rim;
- a salt flat of 91,000 km².

Each had one cause, fixed here. Scripts and images stay out of Git in
`artifacts/research-notes/fine-map-flaws/`.

## Flood-basalt benches

**Cause.** Regional maps cut every flood-basalt pixel into 150 m stairs at fixed
heights: a tread over 70 % of each package and a riser over the rest. On a
dissected plateau the risers trace the contours. On this build all four trap
provinces are its highest massifs:
- median heights 2.4–3.7 km and 95th percentiles 5.0–6.7 km;
- one of them lies across a fold belt rising at up to 2.4 mm/yr, its summit at
  7.9 km under perennial snow.

Ruled terraces drew contour lines across that snowfield.

**Change.** Benches stand only where the flows still lie flat:
- full where ground rises as a plateau does, under 0.3 mm/yr;
- none where it rises as fast as a minor range, 1 mm/yr, because a rising belt
  folds and tilts the flows;
- none above the snowline (the summer temperature at the equilibrium line, at
  the tile relief), because snow and glacier ice bury them.

Benches also wander up and down by up to 0.3 of a package over about 12 km, as
flows thicken and thin. Weathering and soil wear them to 30 % on some slopes
over about 20 km, so they no longer trace the contours.

| Province window (1 km detail) | Basalt land with benches over 15 m, before → after | Under snow | Rising over 1 mm/yr |
|---|---:|---:|---:|
| Great massif, 91.8°E 29.0°N, 150 km | 84 % → 13 % | 84 % → 0 (63 % of the basalt) | 80 % → 0 (30 %) |
| Tropical range flank, 90.55°W 12.85°S, 120 km | 85 % → 65 % | 85 % → 0 (6 %) | none rises that fast |

**Not changed.** The trap provinces stand high because the planet raises them by
0.15 mm/yr in rock eroding at 0.35 times the usual rate. Earth's flood-basalt
plateaus mostly stand 0.5–2.5 km, and the Ethiopian highlands reach 4.5 km.
Lowering them is a relief calibration for its own work.

## Shield volcanoes

**Cause.** Shields had the convex profile (1 − s²)^0.7. Its slope grows without
bound at the basal radius, so every land shield ended in a cliff around a near
circle. A 2.1 km rift shield of 23 km radius drawn at 98 m pixels fell its last
850 m within 6 km of its rim. The tiles' hills inside the disc and the plain
outside it met at that wall.

**Change.** Shields follow (1 − (s/1.25)²)^1.5. They keep almost the old flanks
and flatten into an apron of lava flows that ends 1.25 basal radii out, with no
slope at its foot:
- the steepest slope, at mid-flank, is about 1.2 times the height over the basal
  radius (0.11 for the usual 0.09);
- the volume grows 6 %;
- an ocean island 6 km high on a floor 4 km deep has its coast at 0.61 basal
  radii instead of 0.66.

This build has 200 shields (111 on hotspots, 89 in rifts). A titan keeps its
cliff, which is its point. The planet's cones use the same profile, so the
relief identifier moves on.

## Closed lakes and playas

**Cause.** Maps drew closed lakes in hot (over 12 °C), arid (rain under 0.35 of
potential evaporation) basins as dry salt pans. On this build that was 46 of its
174 closed lakes, 129,000 km² in all. The largest was 91,000 km²; Salar de
Uyuni, the largest salt flat on Earth, is 10,600 km².

A closed lake's area is where its evaporation balances its inflow. For the
largest, 3,570 m³/s flows in and its 79,000 km² of lake nodes evaporate
3,980 m³/s. That is a permanent lake larger than the Aral Sea was (68,000 km²),
fed by more water than the Nile carries (about 2,800 m³/s).

**Change.**
- Every map draws closed lakes as saline water, paler and greener than fresh
  water, at the area the balance gives them.
- Only dry closed hollows of regional maps remain playas. They are drawn as white
  salt crust in the middle, grading over 3 km into clay pan and damp mud at the
  shore, mottled from 8 km down to three pixels and fixed to the world.
- Their shore grades over about 60 m instead of one pixel.

On a local map (29 m pixels) of a 67 km² playa at 128.93°E 24.84°N, the flat
cut-out became a mottled bed with a crust in its lowest part.

## Validation

Focused tests cover each change:
- a round shield has no slope steeper than 1.3 times its height over its radius
  and none at its apron's foot;
- benches wander along a contour, and none stand on folded or snow-covered
  flows;
- closed lakes take the saline colour, and playas are brighter in the middle
  than at the shore.

Before/after images of the four windows above are in the research notes.
