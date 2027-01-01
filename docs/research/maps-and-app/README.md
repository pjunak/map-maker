# Research: Maps, globe and the app

Dated reports, newest first. What holds now is in [the decisions](../../decisions/maps-and-app.md).
How nested regional maps are toned and detailed was studied under
[regional maps](../regional-maps/README.md).

- [Checking elevation readouts on the globe - 2026-12-15](2026-12-15-map-inspection.md): the globe
  reads the same pixel, height and lake as the flat regional map, at 749 of 749 samples on each of
  three levels (ADR-0103).
- [Intermittent rivers, and valleys by climate - 2026-11-12](2026-11-12-intermittent-rivers-and-valleys-by-climate.md):
  GIRES gives the runoff below which half of Earth's rivers of a size run dry; such rivers are
  dashed (ADR-0135). At a given erosion rate relief does not follow climate, so display valleys
  do not.
  **Replaced:** that world maps draw none (next report).
- [Intermittent rivers on the world maps - 2026-11-12](2026-11-12-intermittent-rivers-on-the-world-maps.md):
  world maps dash dry rivers too, and every level counts water by the planet's mean runoff
  (ADR-0136). **Replaced:** that regional rivers follow the erosion climate (next report).
- [Rivers and the climate the maps show - 2026-11-12](2026-11-12-rivers-and-the-climate-the-maps-show.md):
  climate passes do not converge (each moves the relief about 500 m RMS), so maps draw rivers by the
  climate they colour; density then follows runoff at 0.83 (0.71 before, Earth 0.86) (ADR-0137).
- [Rivers by the runoff they gather - 2026-11-11](2026-11-11-rivers-by-runoff.md): on Earth, rivers
  chosen by discharge grow denser as runoff to the power 0.58. Maps draw them by water, a tenth as
  large per level (ADR-0134).
- [First map and wonder pass speed - 2026-10-15](2026-10-15-first-map-and-wonder-pass-speed.md): only
  the shown map is drawn after a run, in 4-6 s instead of 11 s, and creep in a wonder pass runs in
  implicit steps, in seconds instead of minutes.
- [Natural-looking planet and regional maps - 2026-10-07](2026-10-07-natural-map-rendering.md):
  continuous land colour and display detail replaced one colour per biome. **Replaced in part:** its
  pixel-carved valleys, detail and snow by the later regional reports.
- [World-scale detail and softer climate boundaries - 2026-10-07](2026-10-07-world-scale-detail.md):
  forcing varies at several scales, moisture mixing no longer depends on the mesh, and the world
  atlas carves display valleys. Relief and climate have moved on since; see
  [relief](../../decisions/relief.md) and [climate](../../decisions/climate-and-water.md).
- [Cartographic relief style - 2026-09-03](2026-09-03-cartographic-relief-style.md) and
  [Elevation colour ramp - 2026-09-03](2026-09-03-elevation-colour-ramp.md): an illustrated style and
  a scientific one (`oleron`) for the local generator. **Retired** with it on 2026-11-24 (ADR-0179);
  no present theme uses either ramp. The reasons for an ordered ramp still hold.
