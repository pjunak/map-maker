# ADR-0179: Retire the local composed generator

- Status: accepted
- Date: 2026-11-24
- Supersedes: ADR-0002 to ADR-0025, ADR-0028 to ADR-0046, ADR-0049 to ADR-0063,
  ADR-0065 to ADR-0069 and ADR-0079 to ADR-0084 (the local composed generator, its editor, builds, parent
  regions and the world-to-terrain handoff).
- Keeps: ADR-0001, ADR-0026, ADR-0027, ADR-0047, ADR-0048, ADR-0064 and ADR-0070 to
  ADR-0078. They describe what the planet path, geographic context and bathymetry
  still use, and two rules the planet path follows: only inputs are edited
  (ADR-0047), and zoomed detail is generated from an unchanged parent, not edited
  (ADR-0048).

## Context

Map Maker had two ways to make relief. The **local composed generator** built a
Float32 DEM for one continent from closed SVG land, settings and drawn instructions
(height points, brushes, ridges, valleys, lakes, landform regions). It had its own
Terrain tab, project files, numeric builds, GeoTIFF export, regional sampling and
parent regions, a water-budget forecast, a world-to-terrain handoff that projected a
world continent into a local project, and an isolated landscape-evolution reference
in `benchmarks/evolution/`.

On 2026-10-06 the plan became world-first (decision D00a in the
[decision catalog](../research/decision-catalog.md)): whole-planet relief by uplift
and erosion on a sphere mesh (ADR-0085), regional tiles (ADR-0086) and map themes
and projections (ADR-0087). Since then every relief, climate, river, wonder and
history change has gone into the planet path, and the generated history
(ADR-0157) reads planet builds only. Nothing on the planet path used the local
generator's numerics. Code they shared was moved out in the commit before this one
(build identity, planar geometry, landform settings), so the generator stood alone:
77 modules with about 17,000 lines of source, their tests and benchmarks, seven
schemas, an example folder and fifteen guides, which every change to the window, the CLI or the
runtime fingerprint had to carry.

## Decision

1. **Remove the local composed generator.** Its pipeline, adapters, application
   and domain modules, the Terrain tab with its editor and structure-profile
   dialog, its commands (`terrain build`, `terrain water-budget`,
   `terrain sample-region`, `terrain sample-parent`, `terrain enrich-region`), its
   tests, benchmarks, `schemas/terrain/`, `examples/terrain/`, test fixtures and
   guides go.
2. **Remove the world-to-terrain handoff.** The World workspace's Local terrain
   tool, `world terrain`, the terrain-source schema and the binding of geographic
   context into coastal relief go.
3. **Remove the landscape-evolution reference** (`domain/evolution.py`,
   `benchmarks/evolution/`, its tests and plan page). The planet's own erosion
   replaced it as the product path.
4. **One window.** The app opens on the World workspace alone (`window.py`);
   `terrain gui` starts it, with `--world` to open a saved world.
5. **What stays.** The planet, regional, map-view, wonder and history paths;
   geographic context with its commands, schema and guide; bathymetry and the
   Ocean floor tool until the planet's sea floor replaces them; the named-stage seed
   policy; `pipeline/feature_extents.py`, which the planet's named features use.

### Carried into the planet path instead

The local path let the user do some things the planet cannot yet. These are
planned work on the planet path, in [TODO](../../TODO.md):

- drawn mountain ranges, river courses and lakes, as authored intent beside the
  geology provinces;
- a memory check before a large planet or regional build;
- moving a province's vertices in the Geology step;
- an authored sea floor, which replaces the ocean-floor tool.

### Not carried

- flat maps of one continent without a planet;
- look settings such as the height ceiling, roughness and coastal rise;
- brush strokes and single height points;
- depression and drainage diagnostic overlays;
- the water-budget forecast;
- geographic context bound into coastal relief.

Provinces, wonders, regional maps and the planet's own coast distance cover what
these were for.

## Alternatives considered

- **Keep the generator as a separate tool.** It would keep its own projects and
  editor beside the planet's, with tests and a fingerprint to maintain, for maps
  the planet's regional levels already draw.
- **Port its numerics to the planet path.** Its routing and channel conditioning
  work on a square DEM; the planet's erosion and regional tiles already make rivers
  and valleys on the sphere.

## Consequences

- The app, CLI, tests and documents describe only the planet path, geographic
  context, bathymetry and history.
- Saved `.terrain.json` projects, local builds, regional samples and parent regions
  no longer open; early development carries no old-format loaders (ADR-0027).
- The runtime fingerprint changes, so cached regional tiles are rebuilt once.
- Dated reports and superseded ADRs keep their links to the removed guides and code
  as a record; the [decision catalog](../research/decision-catalog.md) and the
  [method register](../research/terrain-method-decisions.md) keep the local
  generator's rows as a record.
