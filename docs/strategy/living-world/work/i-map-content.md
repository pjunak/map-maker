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

- **Status:** ready for every kind but rivers. **Rivers wait for river identity:**
  terrain must first give every river one identity from source to mouth on the planet
  and at every regional level (see [Rivers](#rivers-later)).
- **After:** LW-A3, LW-B9, LW-C1, LW-I3.
- **Read:** [ADR-0165](../../../adr/0165-names-are-looked-up-by-identity.md),
  [ADR-0170](../../../adr/0170-regional-units-have-world-fixed-identity-and-one-deciding-level.md),
  [ADR-0171](../../../adr/0171-overlays-labels-and-history-themes-above-the-map-themes.md);
  [data model](../data-model.md) (identities, places, kinds, names);
  `pipeline/planet_cover.py`, `pipeline/planet_grid.py`; the knowledge tables of
  [LW-G1](g-knowledge-and-play.md#lw-g1-knowledge-and-the-player-export).
  Prototype (untracked): `artifacts/research-notes/living-world-features/`
  (`tree.py`, `ladder.py`, `pipeline.py`, `geometry.py`).

Natural features are found once per planet build on the planet mesh, written into the
history build as entities of kind `feature`, named by the people that first settles
them, and labelled through LW-I3.

### How features are found

Everything works on the mesh as a graph: nodes, neighbours from the triangles, node
areas, and distances as shortest paths along edges in metres. Three tools find every
kind:

- **Merge tree** of a field over a domain. Nodes are taken by falling value; ties
  break by a hash of the node's position, never its number. A node that joins several
  components keeps the one with the highest peak (the elder rule); each other closes
  there. A closed branch records its peak node, its saddle node and value, and its area
  when it closed (the area above its saddle). Its persistence is peak minus saddle.
- **Cut.** Given the branches to keep, flood from their peaks in falling order:
  components with a kept peak never merge; a component without one joins the first
  kept one it meets (the eldest where several meet). This gives a partition. Stricter
  limits keep a subset of the branches, so the partitions nearly nest; the parent rule
  below makes them nest.
- **Thin parts** of a region (the sea, or the land) at half-widths R of 25, 50, 100,
  200 and 400 km: the region less the union of discs of radius R that fit inside it.
  That union, the thick part, is every node within R (along the region) of a node at
  least R from the region's edge (`coast_distance_m`). Thin parts are split by a merge
  tree of their distance from the thick part and kept when they reach at least R/2
  beyond it and pass the kind's area. Going up the ladder of
  R, a part that holds exactly one kept part of the step below and less than 2.5 times
  its area is that part grown; otherwise it is a new feature and the parent of the
  parts it holds. A thin part that touches one thick part is an embayment or a
  protrusion, two or more a strait or an isthmus, none a whole thin island or water
  body, which is dropped (it is an island or a sea already).

No feature is decided by whether nodes connect at a threshold. A feature exists when
its persistence and its area at closing pass the kind's limits, and a change of the
field by ε moves a persistence by at most ε. On the prototype a height change of ±1 m
kept every identity, and relief v47 against v45 of the same planet kept 97 %.

**Landform classes.** The relief r of a node is the highest minus the lowest height
within 50 km, taken as round(50 km / spacing) rings of neighbours and at least one
(lakes at their level); h is the height. Memberships, with ss the
smoothstep: mountains m = max(ss(r, 600, 1000), ss(h, 2000, 3000)); hills
ss(r, 200, 400)(1 − m); plateau ss(h, 450, 750)(1 − ss(r, 200, 400))(1 − m); plain
(1 − ss(h, 450, 750))(1 − ss(r, 200, 400))(1 − m). Each is smoothed on land by
(60 km / spacing)² diffusion steps, at most 40, each moving a node halfway to its
neighbours' mean; the class is the largest. Ice at least 50 m thick is class ice.
Mountain ground is class mountains. On Earth's ice-free land north of 60° S (ETOPO on
3.6 million nodes) the limits' midpoints give 25 % mountains (Kapos et al. 2000: 24 %),
26 % hills, 5 % plateaus and 44 % plains; on the prototype world at 800,000 nodes the
classes give 23, 31, 5 and 41 %.

### Kinds

Every feature has a family (fixed list, grown by addition: `sea`, `bay`, `strait`,
`island`, `archipelago`, `peninsula`, `isthmus`, `range`, `peak`, `pass`, `landform`,
`forest`, `desert`, `ice`, `lake`, `river`) and a sub-kind.

| Family | Sub-kinds | Found by | Kept on the planet | Anchor | Parent |
|---|---|---|---|---|---|
| sea | ocean, sea | merge tree of the distance from land over the sea | a neck at most half as wide as the sea (relative persistence ≥ 0.5) and 20,000 km² at closing; or persistence ≥ 500 km and 1 million km²; or a separate water body of 20,000 km². An ocean has its centre ≥ 1,000 km from land | its peak, the point farthest from land | the sea it closes into |
| bay | gulf, bay, inlet | thin parts of the sea | 1,000 km²; a gulf from 100,000 km²; an inlet touches no thick sea. A bay sharing half its nodes both ways with a sea is that sea | core | the bay or sea holding most of it |
| strait | strait | the neck of every kept sea; thin sea touching two thick parts | every sea's neck; thin sea up to 200 km wide | the neck node; the core | the smaller water it joins |
| island | continent, island | components of land, lakes counted as land | every one; a continent from 5 million km² | the point farthest from the sea | archipelago |
| archipelago | archipelago | islands joined by single linkage over sea gaps | 3 islands and no continent; its gap to other land at least twice its largest gap inside | the node nearest its islands' area-weighted centre | the archipelago holding it |
| peninsula | peninsula, cape | thin land touching one thick part | 1,000 km²; under 5,000 km² it is a cape | core; a cape its tip, farthest from the thick land | the peninsula or island holding it |
| isthmus | isthmus | thin land touching two thick parts | 1,000 km² | core | island |
| range | system, range | merge tree of height over land (lakes at their level); extent is the branch's mountain ground | system: persistence (prominence) 1,500 m and 100,000 km² at closing; range: 500 m and 5,000 km². A range that is its system's own branch and covers 80 % of it is not kept apart | core | system |
| peak | peak, volcano | leaves of the height tree; the build's volcano list | peak: prominence 300 m on mountain ground; volcano: on land and 500 m high. A peak within one mesh step of a volcano is the volcano | the summit; the volcano's position | the range, else the system, holding it |
| pass | pass | saddles of the height tree on mountain or hill ground | depth (the lower peak over the saddle) 300 m; the steepest descents on its two sides reach different valleys, a valley being a river segment between confluences of rivers draining 2,000 km²; the lowest saddle per pair of valleys | the saddle | the range holding it |
| landform | hills, plateau, trap plateau, plain, basin; mountains (below) | regions of the hills, plateau and plain classes, split at necks (relative persistence 0.5 of the distance from the class's edge) | 20,000 km² | core | none |
| forest | the commonest cover class in it | the closed-forest classes of LW-I1, split at necks | 10,000 km² | core | none |
| desert | hot desert, cold desert | land bare for want of water (`LandCover.dry` ≥ 0.5), split at necks; hot when its median annual temperature is 18 °C or more | 10,000 km² | core | none |
| ice | ice sheet, ice cap | land under ice at least 50 m thick, split at necks | 10,000 km²; a sheet from 100,000 km² | core | none |
| lake | lake, salt lake | the build's lakes; salt when closed | every one | the point farthest from its shore | none |

The core of an area is its node farthest from the extent's edge, ties by the position
hash. A range is anchored at its core, not at its summit, which anchors its highest
peak.

**Parents.** A parent that is dropped hands its children to its own parent. Going down
the hierarchy from the top, a child's extent is cut to its parent's; a point, or a
child left with nothing inside its parent, takes as parent the smallest feature of the
table's parent families that holds its anchor. So every feature lies inside its
parent, except a sea or a strait, whose parent is the water it opens into.

**Landforms tile the land.** Mountain ground under a system belongs to that system;
hills, plateaus and plains are found as above; nodes of an ice feature belong to it.
Any other land node takes the nearest of these over land (ice excluded), and a land
mass of at least `landform_km2` that holds none becomes one region of its commonest
class (sub-kind `mountains` when that class is mountains). A plain with half its
extent on basin sediment of 100 m or more (`basin_depth_m`) is a basin; a plateau with
half on flood basalt of 0.5 or more is a trap plateau. So every land node of a land
mass of at least `landform_km2` belongs to exactly one system, landform region or ice
feature, and every sea node of a water body of at least `sea_km2` to exactly one sea
or ocean.

**Scales.** A feature is decided at the coarsest level that resolves it: at least four
cells of the level, which on the planet are four mesh nodes (560 km² on 3.2 million
nodes), or the kind's own limit when larger. Smallest kept:

| | Planet (this package) | Province (1 km cells) | Local (200 m cells) |
|---|---|---|---|
| areas (bay, peninsula, cape, isthmus, forest or wood, desert) | the table's limit, at least 4 nodes | 4 km² | 0.16 km² |
| islands and lakes | every one the mesh holds | 4 km² | 0.16 km² |
| peaks and passes | 300 m | 100 m | 30 m |
| seas, ranges, landforms, ice | the table's limits | none | none |

Features of the province and local levels are found by the same tools on the level's
world-fixed cells (ADR-0112), in world-fixed blocks with a halo of one block; a
feature belongs to the block that holds its anchor, and one that reaches the halo's
outer edge belongs to the coarser level. They are found when a window of that level is
built, and become entity rows only when shown, frozen or renamed, as persons do
(ADR-0164). A later package builds them.

**Identity.** `feature-<key>`, where the key is the data model's generated key of
`feature_<family>` (the family is hashed so that families anchored in one cell never
share a counter), year 0, the level-12 cell of the anchor, and a counter that rises
for the second feature of a family anchored in one cell, the larger first. `born` is
year 0 at precision `century`. The same planet build gives the same features. A
scenario entry (a name, a text) that names a feature the build does not have is listed
as a warning with the nearest feature of its family, so a rebuilt planet never stops a
history build.

**Extent.** A list of cells at level 10 (9 km at a face's centre, finer than the nodes
of every planet build): the cells whose centre's nearest node belongs to the feature;
a point feature has its anchor's cell. Extents are stored as sorted ranges of the cells'
Morton order on each face, so a block of cells is one range. On the prototype at
800,000 nodes all extents take 293,000 ranges (4.7 MB).

### Names and importance

- **Who names it.** After each century step, for every feature with no namer: its
  people are those on land within `near_km` of its extent (its own land included; for
  water, its shores), counted per people from the snapshot. When they first reach
  `named_at`, the people holding most of them names the feature: fact `named_by`
  (single) at the century's year, `by` empty. Each other people that later holds
  `own_name_share` of the feature's people in a century gets fact `called_by` (many)
  from that century; LW-C1's `lookup` shows each reader the name of their people, else
  the namer's. A feature never settled by the last century is named by the people with
  most people within `reach_km` of it, else by the most numerous people.
- **Names** come from LW-C1's `generate` with endings per sub-kind ("{name}
  Mountains", "Mount {name}", "Gulf of {name}", "{name} Pass", "Cape {name}", "Lake
  {name}", "the {name} Isles"), added to the default sound sets.
- **Importance** of the entity row is LW-G1's: (log10 S − 2) / 5 within 0 and 1, where
  S in km² is the feature's size: its area; for a range or system its extent; for a peak
  the area above its saddle (a volcano not in the tree: its base disc); for a pass the
  smaller drainage of its two valleys; for a strait the smaller water it joins; for an
  isthmus the smaller land mass; for a cape its peninsula's area; for an archipelago its
  islands' land; for a river its catchment.
- **Label rank** in a view's year, for LW-I3: importance + 0.1 × ss(summit, 2000, 6000)
  for peaks, volcanoes, ranges and systems + 0.15 × min(1, log10(people near) / 6),
  with people near from the snapshot of the view's year; within 0 and 1.

### What a label needs

For every feature, in `features.npz` beside its extent:

- the anchor and the **label point**: the core of an area; the summit, saddle, tip or
  neck of a point feature;
- the **spine**: from the core, the farthest node by a path that keeps to deep ground
  (each edge costs its length over (1 + depth/spacing)², depth being the distance from
  the extent's edge); from there the farthest again; the path between, smoothed over
  five nodes and resampled to at most 32 points, and its length;
- the **depth** (largest distance from the edge) and **elongation** (spine length² /
  area).

LW-I3 draws a feature with elongation 4 or more (most ranges, straits, long lakes,
islands and peninsulas) along its spine, other areas centred on the label point and
spaced to their width, and points with a symbol. A label shows at map scales where its
spine, or twice its depth for compact areas, spans at least 60 pixels, ranked by label
rank.

### Rivers (later)

A river becomes a feature of family `river` once terrain provides:

1. **Planet rivers:** for the planet mesh, every river whose catchment reaches the
   planet maps' drawing threshold, with its main stem from source to mouth by the rule
   of ADR-0112 (through each junction along the largest donor, ties by world-fixed
   order), its mouth (sea, lake or sink), the river it joins and where, its catchment,
   mean discharge and length, worked out from `receiver`, `contributing_area_m2` and
   `discharge_m3_s`.
2. **Regional identity:** at every regional level, every river line a window draws
   carries the identity of its river: the planet river it continues (from the inflow
   it takes from its parent, ADR-0149), else, for a stream only that level draws, its
   mouth's cell at that level, the same in every window that draws any part of it. A
   stream's mouth may lie outside the window, so it must come from the level's
   world-fixed cells, not from the window.
3. **One course:** where a level draws a planet river, its main stem through each
   junction is the planet's.

Then a river is anchored at its mouth; its extent is the cells of its main stem; its
spine is the main stem (up to 64 points); its size its catchment; its parent the river
it joins, and the sea or lake it enters an attribute. Passes then name their valleys
by river. No other kind changes.

### Settings

Group `features` of the scenario (validated by LW-A2), with these defaults:

| Setting | Default | Meaning |
|---|---|---|
| `sea_km2`, `sea_neck` | 20,000; 0.5 | smallest sea; widest neck as a share of the sea's width |
| `ocean_width_km`, `ocean_km2`, `ocean_centre_km` | 500; 1,000,000; 1,000 | open-water branch; ocean when its centre is this far from land |
| `widths_km` | 25, 50, 100, 200, 400 | half-widths of thin parts |
| `reach`, `growth` | 0.5; 2.5 | reach beyond the thick part, in R; area growth that is still the same part |
| `bay_km2`, `gulf_km2`, `peninsula_km2`, `cape_km2`, `strait_km` | 1,000; 100,000; 1,000; 5,000; 200 | |
| `continent_km2`, `archipelago_islands`, `archipelago_gap` | 5,000,000; 3; 2 | |
| `system_m`, `system_km2`, `range_m`, `range_km2` | 1,500; 100,000; 500; 5,000 | prominence and area at closing |
| `peak_m`, `volcano_m`, `pass_m`, `valley_km2` | 300; 500; 300; 2,000 | |
| `relief_km`, `landform_km2`, `landform_neck` | 50; 20,000; 0.5 | |
| `forest_km2`, `desert_km2`, `ice_km2`, `ice_m` | 10,000; 10,000; 10,000; 50 | |
| `near_km`, `named_at`, `own_name_share`, `reach_km` | 50; 500; 0.25; 1,000 | naming |

- **Build:**
  - `terrain/domain/features.py`: `FeatureSettings` with the defaults above; the
    families; `Feature` (family, sub-kind, anchor node, nodes, parent, size in km²,
    measures such as summit, prominence, depth, width).
  - `terrain/pipeline/planet_features.py`, Numba kernels where loops are long:
    `merge_tree`, `cut`, `thin_parts`, `relief_within`, `landform_classes`; one finder
    per family (`seas`, `bays`, `straits`, `islands`, `archipelagos`, `peninsulas`,
    `ranges`, `peaks`, `passes`, `landforms`, `cover_regions` for forests, deserts and
    ice, `lakes`); `label_geometry`; `find_features(graph, fields, settings)`.
  - `terrain/adapters/planet_features.py`: the graph and fields read from a planet
    build (`xyz`, `triangles`, `land`, `elevation_m`, `water_surface_m`, `lake`,
    `lake_endorheic`, `coast_distance_m`, `receiver`, `contributing_area_m2`,
    `basin_depth_m`, `flood_basalt`, `ice_m`, the climate fields and the volcano
    arrays), land cover at the nodes through `planet_cover`, and the level-10 extents.
  - `history/pipeline/features.py`: identities, entity rows (`where` the anchor;
    attrs `family`, `sub_kind`, `parent`, `size_km2` and the measures), importance,
    written in the first century's folder; `name_features` called by the century loop,
    writing `named_by` and `called_by`.
  - `history/adapters/feature_files.py`: `features.npz` at the build's root, written
    once before the first century and hashed in the manifest: per feature its identity,
    anchor, label point, spine and extent ranges, with verified reading.
  - A `features` overlay in `history/adapters/overlays.py` (LW-I3): area outlines,
    point symbols and labels.
  - The endings per feature sub-kind in LW-C1's default sound sets; `features.npz` in
    the build schema.
- **Gate:**
  - Two runs on one planet build give byte-identical `features.npz` and feature rows.
  - Every land node of a land mass of at least `landform_km2` belongs to exactly one
    system, landform region or ice feature; every sea node of a water body of at least
    `sea_km2` to exactly one sea or ocean; every child but a sea or a strait lies
    inside its parent.
  - Synthetic ground with known answers: a cone gives one peak; two cones give two
    peaks and a pass at the saddle whose depth is the lower cone's height over it; a
    sea with a narrow-necked lobe gives a sea and a strait at the neck; a land block with
    a narrow tongue gives a peninsula and with a narrow bridge an isthmus; three islets
    far from a continent give an archipelago; ±1 m of noise on the synthetic relief
    keeps every identity.
  - A toy history with two peoples: the people holding most of a feature's people when
    it is first settled names it; a later majority gets `called_by`; each people reads
    its own name.
  - Cost on a planet of 3.2 million nodes written into the commit (the untuned
    prototype: 4 s on 200,000 nodes, 12.5 s and 0.7 GB on 800,000; about 40 s and 3 GB
    expected on 3.2 million).
- **Leave out:** rivers (above); features of the province and local levels (a later
  package, by the rule above); embayments wider than 800 km, which stay part of their
  ocean; drawing features by hand (an authored `region` serves).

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
