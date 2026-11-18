# Track I: map content

What the map shows: cover, trees, overlays, villages, features, sites, town maps.
I1 and I2 are terrain work and need nothing from history.
[Board](README.md#board)

## LW-I1: Land cover

- **After:** nothing.
- **Read:** [ADR-0168](../../../adr/0168-land-cover-is-a-derived-layer-of-continuous-fields.md);
  [land cover and tree instances](../../../research/2026-11-10-land-cover-and-tree-instances.md);
  `adapters/planet_natural.py` (`vegetation`), `adapters/map_views.py`, ADR-0120.
  Prototype: `e1_cover.py`, `e2_borders.py`.
- **Build:** `terrain/pipeline/planet_cover.py`: tree cover, grass, bare and wetland
  as a pure function of the planet's fields at a world position, and classes on top;
  the atlas and parchment themes read it; a land-cover theme in the registry;
  `vegetation()` and the unused `biome` field removed; the planet guide updated.
- **Gate:** nested maps keep their tone (the tests of ADR-0120); the same position
  gives the same cover in overlapping windows of one level; class shares of the
  reference world against the report's table.
- **Leave out:** clearance by people (LW-I4); soil.

## LW-I2: Symbols and trees

- **After:** LW-I1.
- **Read:** [ADR-0169](../../../adr/0169-instances-stand-on-nested-world-fixed-cells.md).
  Prototype: `instances.py`, `e4_instances.py`.
- **Build:** `terrain/pipeline/planet_instances.py`: nested cells, hashed points,
  rank against density times zoom budget, separate hashes for thinning and ordering,
  the correction for cell size; parchment symbols on instance points; single trees
  in local windows.
- **Gate:** identical points in overlapping windows; a coarser set is part of a
  finer one; density within the report's error; the report's speed order.
- **Leave out:** rocks, houses.

## LW-I3: Overlays, labels and the political theme

- **After:** LW-A3, LW-C1.
- **Read:** [ADR-0171](../../../adr/0171-overlays-labels-and-history-themes-above-the-map-themes.md);
  `adapters/map_views.py`, `adapters/map_projection.py`. Prototype: `t5_layers.py`.
- **Build:** an overlay registry beside the theme registry (lines, points, areas,
  labels) drawn above any theme in every projection; `history/adapters/overlays.py`
  with the layers of the prototype's page (kingdoms, empires, relations, towns by
  size, capitals, roads, strongholds, marches, raids, faiths, leagues, land disposed
  to division); a political theme; the year as a setting of the view; label placement
  by importance; GeoJSON export of any overlay.
- **Gate:** an overlay is the same in flat, globe and polar views at shared places;
  labels do not overlap; every layer can be switched alone.
- **Leave out:** the player's mask (LW-G1); editing on the map.

## LW-I4: Land use

- **After:** LW-I1, LW-B4.
- **Read:** [regional units](../../../research/2026-11-10-regional-units-and-local-detail.md).
- **Build:** clearance for fields and pasture from the people each place holds, fed
  into cover once; tints on the atlas.
- **Gate:** nested tone; cleared land per person within the report's range.
- **Leave out:** single fields (LW-I9).

## LW-I5: Villages and road links

- **After:** LW-B4.
- **Read:** [ADR-0170](../../../adr/0170-regional-units-have-world-fixed-identity-and-one-deciding-level.md);
  [regional units](../../../research/2026-11-10-regional-units-and-local-detail.md).
  Prototype: `e9_windows.py`, `e9_regional.py`.
- **Build:** villages on a quadtree of world-fixed cells at the province level,
  holding the people the history gives their land; road links between neighbours;
  both as overlays and as entities of kind `village`.
- **Gate:** identical identities in overlapping and nested windows; shared roads
  identical; village people within 10 % of the planet's for the window.
- **Leave out:** bridges (need rivers with identity).

## LW-I6: Natural features

- **Status:** design first; rivers are blocked until they have an identity (terrain
  plan, M6).
- **After:** LW-C1.
- **Settle:** how a range, a sea, a bay, a lake, an island, a forest, a desert and a
  pass are found as wholes on the planet build, at which sizes, and which people
  names each (the one that holds most of it when it is first settled).
- **Build:** entities of kind `feature` with extents, names through LW-C1, labels
  through LW-I3.
- **Gate:** the same features on every build of the same planet; every land place
  above a size belongs to named features.

## LW-I7: Sites

- **After:** LW-B5.
- **Read:** the three reports on strongholds on local ground, at the shore and below
  the pass; [the shore of local maps](../../../research/2026-11-12-the-shore-of-local-maps.md).
  Prototype: `t17_local.py`, `t20_shore_sites.py`, `t24_pass_sites.py`.
- **Build:** entities of kind `site` from the record: ruins of deserted towns and
  abandoned strongholds, battlefields (after LW-F1), tombs of houses in their
  capitals, shrines where a ward spared a town, drowned and buried towns. For a
  stronghold and a port, the place on local ground by the reports' rules, worked out
  once in a window fixed to the place and stored.
- **Gate:** a site keeps its place when the window moves; every deserted town of the
  history has a ruin with its years; the reports' rules as tests on synthetic ground.

## LW-I8: Town maps

- **Status:** design first.
- **After:** LW-D3, LW-I5.
- **Settle:** the footprint by people and site; quarters by people; where offices,
  leading trades and noble houses stand as keyed points.
- **Gate:** every office and named trade of the town's page has a point on its map.

## LW-I9: Fields and parcels

- **After:** LW-I5. Drawn at the local level around villages; last of the track.

## LW-I10: Battle maps

- **Status:** design first.
- **After:** LW-I2.
- **Settle:** a map of any spot on a five-foot grid: which level it is cut from, what
  instances below the local level are needed (bushes, rocks), and its size.
