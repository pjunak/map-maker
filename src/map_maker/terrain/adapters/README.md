# Terrain adapters

This package owns concrete file and rendering boundaries.

World inputs and their documents:
- `world_svg.py` retains world SVG shapes, hierarchy and immutable source text;
  `world_project.py` saves portable world projects atomically and `world_render.py`
  renders bounded source previews; `world_refined_svg.py` exports the refined coast
  as a new source map;
- `world_geology.py` and `landform_inputs.py`, `world_wonders.py` and
  `document_files.py` read and write geology recipes and wonder documents;
- `world_context.py`, `world_context_load.py`, `world_connectivity.py` and
  `world_context_render.py` export, verify and draw geographic context;
- `build_identity.py` holds canonical JSON, file hashes and the runtime fingerprint
  every build records; `archives.py` and `numeric.py` hold shared array formats.

Planet and map adapters:
- `planet_build.py` and `planet_load.py` write and verify planet builds, and
  `planet_features.py` the natural features beside one;
- `planet_ground.py` keeps the ground of recent builds in the user's cache (ADR-0188);
- `relief_library.py` reads the packaged patches of Earth's land (`earth_relief.npz`) that
  stitched relief uses, and `earth_ground.py` Earth's finer ground for its regional maps
  (`earth_ground.tif`, not in Git; ADR-0193, ADR-0194);
- `coast_step.py` writes the coast step's new SVG, world and geology (ADR-0192);
- `available_memory.py` reads the machine's free memory for the memory check;
- `planet_render.py` and `planet_natural.py` render world-frame rasters and the
  atlas;
- `map_views.py` is the theme registry, and `planet_maps.py` draws a planet's
  themes, each the first time it is asked for;
- `map_projection.py` draws globe, polar and flat views with the kernels in
  `pipeline/sphere_views.py`, with regional maps draped over them (ADR-0103),
  maps between view pixels and longitude and latitude (ADR-0101), and limits a
  globe's zoom by the regional maps under the cursor (ADR-0104);
- `globe_model.py` writes a map as a glTF globe model (ADR-0102), and
  `globe_spin.py` a view turning once as an animated WebP (ADR-0110);
- `map_topographic.py`, `map_parchment.py`, `map_cover.py` and `map_thematic.py`
  render themes;
- `map_instances.py` puts instance points in map pixels for parchment symbols and
  draws single trees on local maps (ADR-0169);
- `planet_region.py` composes and exports regional windows, with the oxbow lakes of
  `planet_oxbows.py`; `shared_pickle.py` lets tile processes share one copy of the planet;
- `map_overlays.py` is the overlay registry (lines, points, areas and labels in
  world coordinates, with GeoJSON export), `mesh_regions.py` outlines a value per
  mesh node as areas, and `overlay_draw.py` draws overlays above any theme in
  every projection and on regional maps (ADR-0171);
- `known_mask.py` reads the land a party knows from a history's player export
  (`map/known.npz`) and paints the `unknown` overlay over the rest of a view or a
  regional map (ADR-0166); it imports nothing of history.

See the [planet guide](../../../../docs/world-planet.md) and ADR-0087.

Read the [world guide](../../../../docs/terrain-worlds.md) for retained-source
formats. Vector products other than river, lake and overlay GeoJSON, and
external scientific-engine exchange, remain future adapters.

An adapter translates external behavior into domain contracts and reports its
effective tool/library versions where required by the build manifest.
