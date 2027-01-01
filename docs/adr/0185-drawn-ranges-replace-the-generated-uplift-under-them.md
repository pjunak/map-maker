# ADR-0185: Drawn ranges replace the generated uplift under them

- Status: accepted (experimental product path)
- Date: 2026-11-26
- Builds the ranges of the geology recipe of
  [ADR-0181](0181-geology-recipe-version-3.md) on the planet relief of
  [ADR-0085](0085-generate-planet-relief-on-a-sphere-mesh.md), beside the drawn rivers
  of [ADR-0183](0183-drawn-river-courses-are-held-as-the-lowest-line-of-their-valley.md)
  and lakes of [ADR-0184](0184-drawn-lakes-are-cut-below-their-lowest-rim.md). A recipe
  without ranges builds exactly what it built before, so the relief algorithm stays
  `sphere-mesh-stream-power-v56`.
- Evidence: [drawn ranges](../research/authoring/2026-11-26-drawn-ranges.md).

## Context

Recipe version 3 carries ranges, each a crest line with a height per vertex, a width and
a foreland side, but the planet refused them. Ranges on the planet come from plate
belts, older sutures and active margins, as uplift that erosion turns into mountains.
A drawn range must stand where it is drawn, at roughly its drawn heights, without a
moat or a seam beside it, and erosion must still make its valleys and peaks.

The 2026-11-24/25 structures design (three reviews) settled the mechanism on scratch code
around the pipeline: a belt replacing the procedural uplift inside its foot, calibrated
per stretch of the crest, with extra calibration runs on the final mesh.

## Decision

1. **Profile.** A range at least 300 km wide is a composite orogen (`orogen_profile`): a
   main ridge of half-width width/5 with a frontal range and foothills on the foreland
   side and a hinterland range on the other; `none` mirrors the foreland side to both.
   A narrower range is a single ridge (`ridge_profile`, half-width width/2). The profile
   is taken across the distance to the crest line, so the range ends in rounded caps.
   Its noise comes from the stage `planet.range.` plus the first 16 hex digits of the
   SHA-256 of the range's ID (an ID may hold capitals and run to 256 characters, which
   stage names may not).
2. **Replacement.** On land, with `w` the replacement weight,
   `uplift = (1 − w)·f + w·min(f, 2·m) + w_b·belt`, where `f` is the generated (or
   province) uplift, `m` its median over the land within half the width (at least 100
   km) beyond the foot, outside plate belts (uplift below a tenth of `BELT_UPLIFT`), per
   200 km along the line, `belt = BELT_UPLIFT · scale(along) · profile`, and `w_b` keeps
   the belt within its foot (1 to half a main half-width inside it). The pulse is
   multiplied by `1 − w`; basins are removed over the whole foot and out to the
   replacement's edge mirrored beyond it (1–1.35 feet), blending back over 0.4 foot
   beyond that; erodibility is unchanged.
3. **A ragged foot edge.** `w` falls from 1 to 0 over `0.4 × foot` inside an edge that
   lies `foot × (1 − 0.35 · clip(0.5 + 0.5·noise, 0, 1))` from the line, the noise being
   the composite's own front noise (`fbm3`, seed + 1601, 3 octaves, frequency 30): the
   edge wanders between 0.65 and 1 foot and never passes the foot. A plate belt the
   range crosses therefore ends along an irregular line inside the foot, and a plain
   beside it along one outside it, rather than in straight lines along the foot, and the land beyond the foot keeps its uplift exactly:
   heights there stayed within 0–7 m of the build without the range beside a composite
   crossing a plate belt, and above it beside a ridge parallel to one (800,000 nodes).
4. **Shaped or carried.** A mesh shapes a range when its main half-width is at least
   1.5 spacings. Otherwise the profile is widened to 1.5 spacings and scaled by
   true/widened half-width (its width-integrated uplift), and that mesh does not
   calibrate it. The same test decides both.
5. **Calibration.** Each vertex has a stretch centred on it, gaps filled with stretches at
   most 100 km apart; a stretch's crest is the area-weighted 90th percentile of the
   ground within max(half a main half-width, one spacing) of the line, leaving out drawn
   river corridors (course nodes and their neighbours) and lakes. Province intents and
   shaped stretches are corrected in the same runs (`calibrated_relief`): provinces by
   their existing rule with the ranges' feet left out of their measures, stretches by
   the power rule with the exponent in 0.5–1.5 (1 for the first correction on a mesh)
   and each correction within ×0.33–3. A stretch whose scale rose by 10 % while its
   crest grew by less than 1 % is not raised again on that mesh and is reported not
   reachable. Ranges the 100,000-node calibration mesh shapes make it calibrate even
   without provinces; a finer mesh is not calibrated for ranges in that loop (design
   §2.2: "every phase calibrates ranges on the 100k mesh"). Only the final phase then
   makes `range_calibration_runs` extra runs
   on the final mesh (a planet setting, default 4, 0 to 10), each resumed from the
   final run's surface at 70 % of the history with the calibrated province scales,
   changing only the stretches.
6. **Checks against the world**, before any heavy work: a vertex at sea or a leg crossing
   the sea is refused with a message naming the range. The recipe already holds the
   other limits (64 ranges, 2–64 vertices 100 km apart, crests 300–9,000 m, widths
   1–800 km).
7. **Report.** `metrics.structures.ranges` lists each range: shaped or carried (with the
   size that shapes it), per stretch and vertex its crest on the finished ground against
   its drawn height, passes reported and not held, stretches covered by drawn rivers or
   lakes marked crossed and left out, unreachable stretches, the calibration runs and
   the seconds the ranges' calibration added. It is honoured when shaped with summits
   and ends within 5 % and stretches within 7 % rms. The command line and the Generate
   step print one line per range after the lakes.
8. **Rivers and lakes.** A drawn river crossing a range is held through it and cuts a
   gorge; a drawn lake may lie in a range's foot and is built as any lake (its outline
   has no uplift, applied after the range).
9. **Regional maps** take the planet's uplift, so tiles, levels and windows carry the
   range unchanged; they need no change.

## Alternatives considered

- **Replacing to a fixed quiet level (design version 2):** removed half of the hills
  beside a range too; with its blend outside the foot it dug a 104–200 m moat.
- **The median over all the land beside the range:** a range drawn beside a plate belt
  took the belt into its median, kept the belt's uplift under its foot and stood 28 %
  high at 200,000 nodes.
- **A straight foot edge** (the trialled design: the foot, half a main half-width of
  blend): a crossing plate belt and the basins beside it end in straight lines along the
  foot.
- **The foot edge moved both ways** (the design's proposal, `foot × (1 + 0.35 noise)`,
  blend a main half-width): where the noise is negative the blend of a single ridge
  reaches its crest line and a crossing plate belt stays under it (caught by the test of
  a range beside a plate belt).
- **The foot edge moved outward only** (1–1.35 feet, blend 0.4 foot): the cap then
  removes a parallel plate belt beyond the foot, which dug a trough 145 m below the build
  without the range at 1–1.25 feet beside Beltside (800,000 nodes): the moat the design
  had removed.
- **A crest strip of half a main half-width only:** at 80,000 nodes a stretch of a range
  near the shaping limit held about two nodes, and stretches went unmeasured.
- **A foreland basin beside the range (design version 2):** dropped with the move of the
  blend inside the foot; it would lower land outside the foot. Not built.

## Consequences

- A recipe without ranges builds the same planet, tiles and windows bit for bit; no
  version moves.
- ADR-0181's refusal of what the planet cannot build yet (`NOT_BUILT_YET`) is removed:
  ranges were its last kind.
- A new planet setting, `range_calibration_runs`, joins the planet build's settings:
  `schemas/world/planet-build-v2.schema.json` requires it, so every build's identity
  (`base_sha256`) changes and builds saved before it no longer validate against the
  schema (they still open: the loader fills the default).
- Ranges add the extra runs' time to a build (about half a relief run each) and, on
  their own, the calibration mesh's runs.
- Ranges near the narrowest a build shapes have few mesh nodes per stretch and come out
  rougher than the tolerance; ridges 3–4 spacings wide are shaped but untried.
- The editor's range tool is a later package; `application/world_ranges.py` already
  gives it the check against the world and the limits by build size.

## Revision (2026-11-26): the crest wanders between its drawn points

Evidence: [drawn ranges, follow-up](../research/authoring/2026-11-26-drawn-ranges.md#follow-up-a-wandering-crest-regional-crests-and-narrow-ranges).

A range drawn with points far apart was a ruler-straight ridge with straight flanking
ranges, unlike the plate belts beside it.

1. **The crest wanders.** Each leg is displaced sideways by smooth noise along the line
   (wavelengths 1,500 and 700 km, weights 1 and 0.4), shaped by sin²(π t) along the leg so
   it is level and zero at both drawn points, which are held exactly. A leg wanders by at
   most 120 km × (leg / 1,000 km)^0.5 times its own share in 0.4–1 (from the range's
   stage seed), never more than the range's width; legs under 200 km stay straight and
   the wander grows to full by 400 km. A leg whose wandered crest would leave the land
   wanders half as far, up to four times, then stays straight.
2. **Where the size comes from.** Followed along the ridge between points L apart, Earth's
   crests (ten ranges on ETOPO: Alps, Caucasus, Zagros, Tian Shan, Himalaya, Andes, Urals,
   Appalachians, Scandes, Great Dividing Range) depart from the straight line by 58, 69 and
   85 km rms for L = 500, 750 and 1,000 km, this planet's plate belts by 32, 40 and
   63 km. A bulge shaped as above departs by about 0.6 of its height rms; at the median
   share the drawn crest lies between the two.
3. **One line for every mesh.** The wandered crest is made when the range is checked
   against the world, as points 10 km apart, before any mesh sees it; the calibration
   strips, the foot, the replacement edge and the composite's flanking ranges (which keep
   their own along-strike variation) all follow it.
4. **A stretch that cannot reach its height** says why: where a river draining at least
   5,000 km² crosses its crest strip, the report says the river holds it down and to move
   the line off that river or draw a pass there; otherwise that more uplift no longer
   raises it and to draw it lower there.
5. `application/world_ranges.py` passes the wandered crest to the editor, which should
   draw it so the author sees the line the build shapes.

Consequences: every recipe with ranges builds a different planet; recipes without ranges
are untouched, and no identifier moves.

**Regional crests (measured; tiles unchanged; open).** Tiles take a drawn range's uplift
exactly as they take a plate belt's. On a 200,000-node planet, windows over drawn ranges
stood above the planet's crest by 9–15 % (level 1) and 16–19 % (level 2), and level-2
windows 93–147 m above it on average, against 0–13 % and ±31 m over plate belts; softer
rock under the range changed nothing (1.087 → 1.088, 1.147 → 1.153 at level 1). On an
800,000-node planet the level-2 excess is gone (−15 and +27 m) and the drawn composite's
crest stands 5–8 % above the planet as a plate belt's does; the drawn single ridge beside
a plate belt still stands 9–11 % above (the belt 1–2 %). Open: that ridge's excess, level
3 and a 3.2M parent. The height an author types is the planet's crest.

## Revision (2026-12-01): the warning says what holds a range down; regional crests measured

Evidence: [drawn ranges, second follow-up](../research/authoring/2026-11-26-drawn-ranges.md#second-follow-up-the-range-tool-narrow-ridges-and-regional-crests).

Decision 7 changes: where a range is not honoured and stretches were flagged not
reachable, the warning (`not_honoured_because`, which the command line and the
Generate step print) says what holds them down and what to do, as the report line
already did per stretch: *N stretch(es) are held down where rivers cross the crest (the
largest draining A km²): move the line off them, or draw passes there*, and for the
others *N stretch(es) no longer rise with more uplift: draw the range lower there*. The
relief does not change.

The regional crests left open by the first revision were measured again on the
800,000-node synthetic planet. Read along each structure's own top on the parent, a
level-1 tile stands 4–5 % above the parent in its core over the drawn ridge and over
the plate belts alike, and higher towards its rim (9–11 % at 0.8–0.96 of its support),
over every structure. A window is its tiles blended (within 0.7 %); the drawn ridge's
window lies between tile centres, so it is made of rims and stands 10 % above, the
others 5–8 %. The excess belongs to the regional tiles, not to the drawn range: no
range change is made and decision 9 stands. On the 3.2M planet, read along each one's
top, a drawn range's windows stand 2 % and 5 % above the planet at levels 1–2 and a
plate belt's 1 % and 5 %; at level 3 each 15 km window's mean shift (96–176 m up over
the range, 156 m down over the belt) decides its crest.

Corrected later the same day: traced by distance from the tile centre on four tiles,
a tile shows no rise towards its rim (mean within 5 m of the planet, crest within 2 %
of the fit's target in every ring), so the reading of rims above is withdrawn; those
figures compared different stretches of ridge. The excess is still the tiles' and
not the drawn range's: 1–3 % is the smooth sampling of the planet a tile is fitted
to, the rest is not traced. Level-3 shifts are level 2's detail below the planet's
spacing (15 km squares of a level-2 window scatter by 90–210 m). Both stay open for
the regional tiles; no range change is made.


## Revision (2026-12-04): the generated ranges' rock gives way under a drawn range

Decision 2 said erodibility is unchanged under a range. That changes: **where the belt
replaces the generated uplift, the generated ranges' soft rock gives way as the uplift
does.** `Forcing.shield_rock` is the texture factor that turns the generated ranges' rock
(`SHIELD_ERODIBILITY + (1 - SHIELD_ERODIBILITY) * active`) into shield rock, and
`PlacedRanges.apply` multiplies the erodibility by `1 - replaced * (1 - shield_rock)`,
`replaced` being the largest replacement weight over the ranges. Land beyond the foot keeps
its uplift and its rock exactly, and a range with no generated range under it changes
nothing.

The reason: plate belts now run on without gaps
([ADR-0190](0190-margin-ranges-stand-as-one-crest-and-belts-hold-their-height.md)), and a
plate belt crossing a drawn range left a step in the rock inside one calibration stretch,
which the stretch scales, interpolated between the vertices, cannot follow. On the
composite-range test (80,000 nodes) one stretch stood 3,616 m against 2,667 m drawn
(3,071 m before the change), and the range's rms miss was 8.3 % against the bound of 7 %
(3.9 % before). The cap already removed the belt's uplift under the range; the cause was
the belt's rock, erodibility 1.4 to 1.5e-6 in the crest's strips at 1,700 to 1,850 km where
a belt lay against 0.6e-6 where there had been a gap. With the rule the test is within the
bound. Capping the rock at the median of the quiet ring beside the zone gave 4.4 %, and at
the replacement's cap times that median 8.2 %, which did not help; the rule that landed is
the weight of the replacement, not a cap. The evidence is in
[the coastal crest in the product](../research/relief/2026-12-04-the-coastal-crest-in-the-product.md#6-a-drawn-range-across-a-plate-belt).
