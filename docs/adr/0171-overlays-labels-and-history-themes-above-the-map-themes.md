# ADR-0171: Overlays, labels and history themes above the map themes

- Status: accepted (implemented 2026-11-20, LW-I3; the player version by LW-G1)
- Date: 2026-11-18
- Evidence: [troubles and falls](../research/living-world/2026-11-11-troubles-and-falls.md#6-layers)
  (every result as a layer),
  [synthesis](../research/living-world/2026-11-10-vegetation-and-civilization-synthesis.md) (proposal F).
- Plan: [track I](../strategy/living-world/work/i-map-content.md), package LW-I3.

## Context

Map themes are registered once and shown in any projection (ADR-0087). They are
rasters. History needs lines (roads, borders, marches), points (towns, strongholds,
sites) and labels above any theme, and the owner asked that every result be a layer
that can be shown or hidden. The prototype drew them in a one-file page.

## Decision

1. An **overlay** is a named layer of lines, points or areas drawn above any theme in
   any projection. Overlays are registered like themes and switched one by one.
2. **Labels** are an overlay: names looked up by identity (ADR-0165), placed by rank
   so that the important ones show first at every zoom.
3. Politics is stored as the kingdom of every place and drawn as fill, borders,
   empires and relations. A political theme is one registered theme of the history
   build.
4. Every overlay reads a history build for a year. The year is a setting of the view.
5. The player version draws the same overlays from the filtered files and masks what
   is unknown (ADR-0166).

## Alternatives considered

- **Drawing history into the themes:** every theme would be drawn again for every
  year and every switch.
- **A separate viewer:** the prototype's page; the app already has the globe, the
  projections and the regional maps.

## Consequences

- Vector exports (GeoJSON) come from the same overlays.
- Label placement at every zoom is its own piece of work.
