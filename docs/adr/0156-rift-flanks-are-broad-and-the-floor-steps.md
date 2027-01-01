# ADR-0156: Rift flanks are broad and the floor steps

- Status: accepted (experimental product path)
- Date: 2026-11-18
- Refines the rifts of
  [ADR-0085](0085-generate-planet-relief-on-a-sphere-mesh.md); relief algorithm
  `sphere-mesh-stream-power-v56`.
- Evidence: [rifts in broad flanks](../research/relief/2026-11-18-rift-flanks.md).

## Context

A rift's shoulders were two ridges, each rising at 1 mm/yr over a half-width of
25–45 km beside the floor: thin parallel walls 2,000 km long on a plain, the last
straight walls left after [ADR-0155](0155-old-orogens-are-worn-low-and-broad.md).

Sections across six of Earth's rifts (Kenya, Ethiopia, Tanganyika, Rhine, Baikal, Rio
Grande; ETOPO 2022 on 12 km cells) show a trough in a broad rise. The higher flank
stands 440–480 m above the floor 50–70 km from the axis and still 220 m at 144 km, and
the lower flank about 0.4 of that. The planet's higher shoulder stood 0.7–1.0 km at
70 km and was gone by 144 km, and its lower shoulder, rising at a fifth of the rate,
still stood as a ridge. The valley ran as straight as the plate boundary.

## Decision

1. **Flanks are broad.** `rift_profile` gives each flank its full rate at the border
   fault and lets it fall away as exp(−distance / 70 km) (`RIFT_FLANK_M`). The rate is
   0.4 mm/yr (`RIFT_FLANK_UPLIFT`), its own constant instead of the minor belts'.
2. **The flank away from the master fault rises at half the rate**
   (`RIFT_LOW_FLANK`).
3. **The floor lies against the master fault,** 0.8 of its half-width to that side
   (`RIFT_STEP`): where the master fault changes sides, every 100–200 km, the valley
   steps sideways. Old orogens and minor belts end at the stepped valley.
4. The relief algorithm becomes `sphere-mesh-stream-power-v56`.

## Alternatives considered

- **Flanks falling away over 100–200 km:** 300–390 m above the floor at 144 km on
  800,000 nodes, where Earth's stand 220 m.
- **Rates of 0.15–0.3 mm/yr:** higher shoulders 400–600 m above the floor at the
  median, against 450–1,120 m on Earth's six.
- **A broad swell under each rift** as a separate uplift: Earth's rifts stand on domes
  (East Africa, Baikal), and the sections, taken against ground 200–300 km out, do not
  show how high those are; left to the planet's swells.
- **Cutting the shoulders into separate blocks** along strike: the flanks already rise
  into massifs and fall to saddles, and the stepping floor breaks the line.

## Consequences

- On the 3.2M builds both seeds' rift sections lie inside the range of Earth's six at
  every distance from the axis, and so do the shoulders' medians: 626 m (seed 1337)
  and 974 m (seed 20261006), against 449–1,122 m. Under v55 they stood 915 and
  1,264 m, and the main seed rose above Earth's range at 72 km.
- The higher flank keeps a fifth to a third of its crest at 144 km, where under v55 it
  kept at most a tenth (Earth's mean section 0.46). Summed over six distances from the
  axis, seed 1337's higher side is 27 % closer to Earth's mean section than under v55,
  the main seed's 41 %.
- The main seed stands at the high end of Earth's rifts, between Kenya and Ethiopia;
  on 800,000 nodes it left Earth's range at 72 and 144 km.
- The lower flank stands 0.20 (seed 1337) and 0.30 of the higher one, against 0.39 for
  Earth's mean section (0.07–0.64 across the six); 0.32 and 0.38 under v55.
- Heights, slopes, flat land, relief, basins and the sea floor move by less than the
  seeds differ. Lakes move towards Earth's 0.81 % of the land: 0.60 to 0.64 % on seed
  1337 and 0.95 to 0.79 % on the main seed. Rough ground keeps 0.01–0.04 less of its
  strike over 400 km, within the seeds' spread.
- What remains: one flank rate for all rifts, which puts the main seed at the high
  end; a lower flank lower than Earth's.
