# Research: Source maps and authored geography

- [2026-11-26-drawn-ranges](2026-11-26-drawn-ranges.md): TODO: not in the old index.
- [Drawn river courses — 2026-11-25](2026-11-25-drawn-river-courses.md) builds the
  recipe's rivers on the planet: each course is held as the lowest descending line of
  its valley through erosion and on the final ground, so the planet's own routing
  follows it (1.00 on the synthetic courses at 20,000 and 40,000 nodes); courses drawn
  across the grain become trunk rivers and cut gorges through rising belts
  (ADR-0183).
- [2026-11-25-drawn-lakes](2026-11-25-drawn-lakes.md): TODO: not in the old index.
- [Refined world map — 2026-10-13](2026-10-13-refined-world-map.md) builds Aethelara from
  its planet land traced back into vector form: the same geography with cleaner coasts,
  whose level-1 coast detail regional levels add a second time.
- [World-source workspace — 2026-09-25](2026-09-25-world-source-workspace.md)
  implements and validates WC0 source import, spherical placement, semantic
  mapping, portable saves and World/Terrain navigation. Records public-fixture
  checks and bounded timing observations; world context/terrain remain planned.
- [World SVG import corrections — 2026-09-25](2026-09-25-world-import-corrections.md)
  fixes exported headers, semantic layer labels and self-crossing fill semantics;
  makes exclusions and source geometry conflicts visible for review.
- [Water-piece connectivity — 2026-09-25](2026-09-25-water-piece-connectivity.md)
  implements separate pieces and shared intervals, source-verified graph products,
  explicit precision-limit support and Context inspection. Records synthetic and
  private-world controls and isolated graph performance; terrain quality comes next.
- [Geographic world context — 2026-09-25](2026-09-25-geographic-world-context.md)
  implements WC1 spherical coverage, vector-derived water topology, mixed/subcell
  support, Context generation/preview/cancellation and reproducible exports.
  Records numeric/UI controls and measured cost; climate/terrain remain later work.
- [Geographic exposure — 2026-09-25](2026-09-25-geographic-exposure.md)
  adds bounded spherical shoreline distance, eight directional water-exposure and
  mixed-support fields, current-format reopening and editor inspection. The later
  authored-geology and bathymetry batches are linked above; physical transport remains.
- [Context reopening and water openings — 2026-09-25](2026-09-25-context-reopening-and-gateways.md)
  implements verified context loading, finite shared-face widths, seam-roundoff
  correction and editor inspection. The later exposure batch is linked above.
- [Bounded world preparation — 2026-09-25](2026-09-25-bounded-world-preparation.md)
  handles minor edge/border discrepancies and same-owner shared land in derived
  coverage, retaining original source with selectable adjustment reports.
- [Authored world geology — 2026-09-25](2026-09-25-authored-world-geology.md)
  adds retained-world recipes, continent defaults, cross-label/seam provinces,
  independent ages and priority coverage, with editor/save/history controls.
  These inputs do not yet drive rough terrain, climate or erosion.
- [World-context enrichment — 2026-09-24](2026-09-24-world-context-enrichment.md)
  evaluates retained world import, geography/oceans, tectonic hypotheses, seasonal
  climate and same-present regional aging; compares established tools and newer
  2026 ocean work. The WC0-WC6 plan (removed by ADR-0179; in Git history) moved minimum
  world context forward while retaining terrain-quality gates. Source research
  only: no new engine installed, numerical climate run or application feature.
