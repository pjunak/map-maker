# ADR-0151: Flood basalts are hard rock, stripped from rising ranges

- Status: accepted (experimental product path)
- Date: 2026-11-18
- Refines the flood basalts of the procedural forcing
  ([ADR-0085](0085-generate-planet-relief-on-a-sphere-mesh.md),
  [volcanism](../research/relief/2026-10-08-volcanism.md#flood-basalts)) and the platform bounds
  of [ADR-0146](0146-platforms-sag-into-broad-basins.md); relief algorithm
  `sphere-mesh-stream-power-v48`.
- Evidence: [flood-basalt provinces](../research/relief/2026-11-18-flood-basalt-provinces.md).

## Context

Flood-basalt provinces rose at 150 m/Myr, for lava thickness and plume-head uplift, in
rock eroding at 0.35 times the usual rate. On the 3.2M builds their medians stood
1.3–2.6 km and their 95th percentiles 2.4–4.9 km. On seed 1337 they made up a third of
the highest 1 % of land. Earth's flood basalts on shields and platforms (Deccan,
Siberian Traps, Paraná, Columbia River, Etendeka) stand at medians of 0.40–0.85 km and
95th percentiles of 0.70–1.61 km on 12 km cells. Higher ones stand on uplift of their
own (the Afar dome, the Tibetan Plateau's margin). Where Aethelara's collision belts
crossed a province, its hard rock held the belt up to 3–4 km medians.

## Decision

1. **No uplift of their own.** Flood basalts erupted long before the run, so plume-head
   uplift is spent and the lava pile is part of the ground. They are hard rock only
   (`TRAP_ERODIBILITY` 0.35); `TRAP_UPLIFT` is removed.
2. **Stripped from rising ranges.** Where collision belts, minor ranges, margins,
   plateaus and rift shoulders rise faster than 30 m/Myr, the cover fades. It is gone at
   100 m/Myr (`TRAP_STRIP_UPLIFT`). Such ground exhumes a lava pile 1–2 km thick within
   a 30 Myr run, after which the rock beneath sets erodibility. The stored cover, its
   soils and its benches follow.
3. **Platform bounds.** Flood basalts bound platform basins by their cover alone, as
   they no longer rise (ADR-0146, point 2).
4. The relief algorithm becomes `sphere-mesh-stream-power-v48`.

## Alternatives considered

On 200,000-node builds of both seeds, medians and 95th percentiles over the five
largest provinces:

- **Lower trap uplift** (50 or 80 m/Myr): medians fell to 0.82–2.32 km, but provinces
  crossed by belts kept 95th percentiles of 4.6–5.2 km.
- **Stripping, with trap uplift kept:** belt-crossing parts fell, the rest stayed at
  1.4–2.4 km medians.
- **Stripping, with 15 or 30 m/Myr of trap uplift:** medians 0.54–1.04 / 0.67–1.21 km,
  above Earth's shield traps. Neither a spent plume nor an emplaced pile justifies a
  steady rate.

## Consequences

- On the 3.2M builds, provinces stand at medians of 0.29–0.94 km and 95th percentiles of
  0.63–1.62 km. On seed 1337, trap ground is 0.4 % of the highest 1 % of land (33 %).
- Provinces lose the parts crossed by fast belts: the default seed's northern province
  shrinks from 332k to 247k km².
- A default-seed province at 79°S is now 11 % under ice (93 %), and the ice-sheet share
  of land falls from 1.99 to 1.52 % (seed 1337: 1.75 to 1.62 %).
- Elsewhere heights barely change. Ice-free land above 2 / 3 km is 1.8 / 0.4 % (1.9 /
  0.5 %); on seed 1337 it is 2.1 / 0.6 % (2.6 / 0.9 %). Flat land and median heights
  move by at most 0.1 points and 3 m.
- Regional benches still require flat-lying flows (uplift under 0.3 mm/yr). After
  stripping, that check acts only at the cover's interpolated edges.
