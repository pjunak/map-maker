# Research: Source maps and authored geography

Dated reports, newest first. They are evidence and are not updated; what holds now is in
[the decisions](../../decisions/authoring.md).

- [Drawn ranges](2026-11-26-drawn-ranges.md) (2026-11-26): a drawn range replaces the generated
  uplift under it and is corrected to its drawn heights. On Aethelara at 3.2M nodes its crest
  stood 0.9 % rms from them, for 42 % more build time. Regional maps draw crests 5–10 % higher.
  The first reading, that tiles rise towards their rim, is withdrawn in the report itself.
- [Drawn lakes](2026-11-25-drawn-lakes.md) (2026-11-25): a lake is cut below its lowest rim and
  drains by a river or by a route the planet picks. On `four-shores` a lake on a long river holds
  110,206 km² inside its outline and none outside, where it had flooded 382–921 % of it.
- [Drawn river courses](2026-11-25-drawn-river-courses.md) (2026-11-25): held as the lowest line
  of its valley, a river follows its whole drawn course (1.00 on three test courses); six other
  ways left at least one course at 0.05. Later sections cover tiles, windows and low reaches.
- [Refined world map](2026-10-13-refined-world-map.md) (2026-10-13): Aethelara traced from its
  own zoomed coast builds the same world: 106.13 against 106.18 million km² of land. Zoomed maps
  added coast detail twice; stating the drawing's own detail cured that. The export is now a
  command ([ADR-0095](../../adr/0095-export-the-refined-coast-as-a-source-map.md)).
- [World-source workspace](2026-09-25-world-source-workspace.md) (2026-09-25): import, placement
  and saving of a whole-world SVG; 1,024 curved islands import in 3.7 s. The workspace it
  describes has since become six steps
  ([ADR-0096](../../adr/0096-guided-world-steps.md)).
- [World SVG import corrections](2026-09-25-world-import-corrections.md) (2026-09-25): layer
  names, export headers and self-crossing fills of real drawing programs, and conflicts shown for
  review instead of repaired.
- [Water-piece connectivity](2026-09-25-water-piece-connectivity.md) (2026-09-25): 53,622 water
  pieces and 104,503 openings on a 360 × 180 grid keep narrow straits open. One sliver of
  2.9e-12 km² still splits a water body.
- [Geographic world context](2026-09-25-geographic-world-context.md) (2026-09-25): land shares
  taken from the vectors keep the total area within 1.5e-8 km² and find the same 48 water bodies
  on three grids.
- [Geographic exposure](2026-09-25-geographic-exposure.md) (2026-09-25): shore distance is at
  most 12.5 km too long at the default grid; exposure to open water is a score, not wave fetch.
- [Context reopening and water openings](2026-09-25-context-reopening-and-gateways.md)
  (2026-09-25): a saved context is checked against its source, and the widths of openings
  between cells are measured.
- [Bounded world preparation](2026-09-25-bounded-world-preparation.md) (2026-09-25): small border
  errors are corrected in the derived map only; Aethelara's 185 shapes needed four corrections.
- [Authored world geology](2026-09-25-authored-world-geology.md) (2026-09-25): the first geology
  recipe. Its statement that nothing reads the recipe no longer holds: version 3 shapes the
  planet's uplift, rock, sea floor, rivers, lakes and ranges
  ([ADR-0181](../../adr/0181-geology-recipe-version-3.md)).
- [World-context enrichment](2026-09-24-world-context-enrichment.md) (2026-09-24): a survey of
  climate, tectonic and ocean models, before any was built. Its plan (WC0 to WC6) was dropped
  with the local generator ([ADR-0179](../../adr/0179-retire-the-local-composed-generator.md));
  the planet has its own [climate](../../decisions/climate-and-water.md) and plates instead.
