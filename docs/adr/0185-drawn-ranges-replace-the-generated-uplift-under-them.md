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
- Evidence: [drawn ranges](../research/2026-11-26-drawn-ranges.md).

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
