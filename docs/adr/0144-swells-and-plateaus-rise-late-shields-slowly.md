# ADR-0144: Swells and plateaus rise late, shields slowly

- Status: accepted (experimental product path)
- Date: 2026-11-14
- Refines the procedural forcing of
  [ADR-0085](0085-generate-planet-relief-on-a-sphere-mesh.md) and the rates of
  [ADR-0140](0140-heights-follow-earths-land-without-ice-sheets.md) and
  [ADR-0141](0141-steep-channels-erode-faster-than-slope.md); relief algorithm
  `sphere-mesh-stream-power-v40`.
- Evidence: [uniform relief](../research/relief/2026-11-14-uniform-relief.md).

## Context

On ETOPO 2022 averaged onto the planet's 12 km cells, 26 % of Earth's land without its
ice sheets falls less than 1 m per km to its steepest neighbour: 47 / 26 / 12 / 10 / 6 %
below 200 m, at 200–500 m, 500–1,000 m, 1–2 km and above 2 km. Aethelara had 11 %:
25 / 11 / 3 / 1 / 0 %. Its flat land was short everywhere, far from big rivers and in
every climate, and on its uplands most of all. Procedural shields, swells and plateaus
rose steadily for the whole run, so every interfluve eroded to the steady slope that
balances its uplift: rivers of 1,000 km² on shields settled at 0.002, Aethelara's median
lowland slope.

## Decision

1. **Swells and plateaus rise late.** 80 % of their uplift over a run comes in its final
   fifth (`SLOW_PULSE_SHARE`, the window authored plateaus already use), so their
   surfaces are old and little dissected while rivers cut in from their edges.
2. **Rates refitted** on the 200,000-node planet with its climate pass to Earth's
   hypsometry without ice sheets or plateaus, its coast-band medians, channel steepness
   by erosion rate, bedrock above the snowline, and now its share of nearly flat land at
   each height and median slope (48 km cells): shields 8.7 m/Myr (17), swells 29 m/Myr
   over a run (43), erodibility 3.2e-6 (2.9e-6); the inherited relief stays 440 m.
3. The relief algorithm becomes `sphere-mesh-stream-power-v40`.

## Alternatives considered

- **Slower shields with more inherited relief** alone flattened the lowlands (land below
  200 m 47 → 68 % flat at 48 km, Earth 70 %) but not the uplands, and lowered the land
  below Earth's.
- **790 m of inherited relief** fitted as well (total error 2.21 against 2.35), but
  authored low regions could no longer reach their targets: the calibration's median
  error rose from under 0.2 to 0.23.
- **Weighting erosion by aridity.** Earth's flat share rises with dryness at every height,
  but Aethelara's was about half Earth's in every rainfall class: the shortfall was the
  relief model's, not the climate's.

## Consequences

- On the 3.2M Aethelara, 24.2 % of the land is nearly flat on 12 km cells (11.0 %
  before, Earth 26.0 %): 41 / 22 / 15 / 9 / 0 % below 200 m, at 200–500 m, 500–1,000 m,
  1–2 km and above 2 km (Earth 47 / 26 / 12 / 10 / 6). The median slope is 0.0032
  (0.0044, Earth 0.0028); the steepest tenth stays gentler than Earth's (0.0152 against
  0.0229).
- The median land height is 382 m (Earth 379); land above 1 km falls from 15.9 to
  14.3 % (Earth 17.8 % without its plateaus). Range A stands lower (p95 within 150 km
  2,786 m against 3,111), the basin-front range higher (3,953 m against 3,085).
- 623 lakes form instead of 554. Broad interiors draw smoother
  on the world maps and in the app's globe.
- Regional nesting moves within 0.07 at most sites; pooled on the basin front it is 0.68
  (0.71). The arid site's local rivers are now all seasonal.

## Revision (2026-11-15)

Point 1 also raised procedural plateaus late. Plateaus rise up to ten times faster than
swells, and on seed 1337 one lay over flood basalt eroding about twelve times slower than
the default: it gained 7.6 km in the last 6 Myr that erosion never took back, and stood
9,216 m on 12 km cells (7,702 m under v39). Plateaus behind great ranges now rise steadily
again; only swells rise late. On seed 1337 the highest cell stands 7,216 m and land above
4 km is 0.37 % (0.80 % under v41, 0.50 % under v39); on the default seed flat land, 24.5 %,
and heights barely change (land above 2 km 1.4 % instead of 1.7 %). The relief algorithm
becomes `sphere-mesh-stream-power-v42`
([plateaus on hard rock](../research/relief/2026-11-15-plateaus-on-hard-rock.md)).

## Revision (2026-12-10)

The swell rose where its noise field passed fixed thresholds (−0.05 to 0.45), so its share
of land followed the seed: on Earth's land, above half its height on 7 to 35 % of it by
realisation (4 to 45 % on the drawn land), and land above 1 km followed it (r = 0.97). On eight realisations of
Earth's own land (225k nodes) land above 1 km spread over 8.8 points and the share of
mountain land (R9) over 7.2.

The swell's thresholds now come from quantiles of its field over land, as the platform
basins' do: it stands above half its height on `SWELL_LAND_SHARE` = 27 % of every world's
land, rising over 0.25 of its field on either side of that quantile. Held at 21 % (the
median over 28 forcing seeds), the spreads fell to 3.2 and 2.4 points, but the eight
realisations lost high swell they had (their own median share is 27 %: land above 1 km
−2.8 points, R9 −2.5, out of its band); at 27 % the spreads stay small and the medians stay
inside Earth's bands. The relief algorithm becomes `sphere-mesh-stream-power-v69`, with
the collision highlands of [ADR-0191](0191-collision-highlands-rise-behind-long-collisions.md)
(evidence: `T1-provinces.md` in the geography track's notes of 2026-12-10).
