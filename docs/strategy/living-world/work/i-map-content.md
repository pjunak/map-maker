# Track I: map content

What the map shows: cover, trees, overlays, villages, features, sites, town maps.
I1 and I2 are terrain work and need nothing from history.
[Board](README.md#board)

## LW-I1: Land cover

- **After:** nothing.
- **Read:** [ADR-0168](../../../adr/0168-land-cover-is-a-derived-layer-of-continuous-fields.md);
  [land cover and tree instances](../../../research/living-world/2026-11-10-land-cover-and-tree-instances.md);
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

- **Status:** built (2026-11-20, commits a6c3a98, c9a57c6, c1a809a and the app's; the
  gate's numbers are in their messages). Marches and raids are marked where they were
  decided: a build does not store their ways. User guide:
  [world history, see a build on the map](../../../world-history.md#see-a-build-on-the-map).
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
- **Read:** [regional units](../../../research/living-world/2026-11-10-regional-units-and-local-detail.md).
- **Build:** clearance for fields and pasture from the people each place holds, fed
  into cover once; tints on the atlas.
- **Gate:** nested tone; cleared land per person within the report's range.
- **Leave out:** single fields (LW-I9).

## LW-I5: Villages and road links

- **Status:** design first: a short pass that brings the text below in step with the
  direction. **After:** LW-B4.
- **Direction:** villages take fixed candidate slots. The planet fixes candidate
  sites per world-fixed cell, history decides which are occupied, and the founding
  year is no part of a village's key; a site by water belongs to a river reach or a
  shore segment. Two more gates: with a valley's people changed by 10 % the occupied
  sites keep their identities; an estuary on a seam between cube faces is the same
  in shifted windows. Stored or made on demand waits for the count of villages. It
  stays within ADR-0170 and is recorded there as a dated section when built
  ([outside view](../../../research/living-world/2026-12-03-outside-view-on-the-living-world.md#villages-and-map-units)).
- **Read:** [ADR-0170](../../../adr/0170-regional-units-have-world-fixed-identity-and-one-deciding-level.md);
  [regional units](../../../research/living-world/2026-11-10-regional-units-and-local-detail.md).
  Prototype: `e9_windows.py`, `e9_regional.py`.
- **Build:** villages on a quadtree of world-fixed cells at the province level,
  holding the people the history gives their land; road links between neighbours;
  both as overlays and as entities of kind `village`.
- **Gate:** identical identities in overlapping and nested windows; shared roads
  identical; village people within 10 % of the planet's for the window.
- **Leave out:** bridges (need rivers with identity).

## LW-I6: Natural features

- **Status:** built for every kind but rivers (2026-11-19, commit 91fd2ee). **Rivers wait
  for river identity:**
  terrain must first give every river one identity from source to mouth on the planet
  and at every regional level (see [Rivers](#rivers-later)). Names, rows and labels are
  [LW-I11](#lw-i11-names-of-natural-features).
- **After:** LW-I1.
- **Read:** [ADR-0170](../../../adr/0170-regional-units-have-world-fixed-identity-and-one-deciding-level.md)
  (decision 4: outlines come from a window's own masks);
  [ADR-0112](../../../adr/0112-regional-waters-on-sphere-cells.md) (cells);
  `pipeline/planet_cover.py`, `pipeline/planet_grid.py`; `encode_archive` in
  `history/adapters/build_files.py`. Prototype (untracked):
  `artifacts/research-notes/living-world-features/` (`pipeline2.py`, `tree.py`,
  `geometry.py`; `t15` to `t22` measure).

The finder is terrain work. It reads a planet build only and writes the features
beside it; the same planet build always gives the same bytes. Its rules and limits
are fixed and versioned by the algorithm identifier `planet-features-v1`, bumped
whenever outputs change. No scenario setting changes them: a scenario may only hide
or rename a feature (LW-I11).

### Inputs

The planet mesh as a graph: nodes (`xyz`), neighbours from `triangles`, node areas
(a third of each triangle's area to each corner), and distances as shortest paths
along edges in metres. Fields from `planet.npz`: `land`, `elevation_m`,
`water_surface_m`, `lake`, `lake_endorheic`, `coast_distance_m`, `receiver`,
`contributing_area_m2`, `basin_depth_m`, `flood_basalt`, `ice_m`, the climate fields
and the volcano arrays. Heights are the water surface on lakes.

Land cover is the natural cover before any clearing by people (LW-I4 never feeds
back): `land_cover(xyz, radius, LocalClimate(temperature_c, warm_season_c,
precipitation_mm, potential_evapotranspiration_mm, precipitation_warm_half_mm),
slope)` with no terrain position and no river belts, where a node's slope is its
largest height difference to a neighbour over their distance; classes from
`cover_classes(cover, climate, land, ice_m > 0, elevation_m, lapse_c_per_km)` with the
build's lapse rate. A build without climate fields has no forests or deserts; one
without drainage no passes; one without volcanoes no volcanoes.

### How features are found

Three tools:

- **Merge tree** of a field over a domain. Nodes are taken by falling value; ties
  break by a hash of the node's position, never its number. A node that joins several
  components keeps the one with the highest peak (the elder rule); each other closes
  there. A closed branch records its peak node, its saddle node and value, and its area
  when it closed (the area above its saddle). Its persistence is peak minus saddle.
- **Cut.** Given the branches to keep, flood from their peaks in falling order:
  components with a kept peak never merge; a component without one joins the first
  kept one it meets (the eldest where several meet). This gives a partition; the
  parent rule below makes nested partitions nest exactly.
- **Thin parts** of the sea or the land at half-widths R of 25, 50, 100, 200 and
  400 km, of which only the rungs of at least three mesh spacings are used (on 3.2
  million nodes 50 to 400 km, on 800,000 100 to 400, on 200,000 200 and 400). The
  thick part is every node within R (along the region) of a node at least R from the
  region's edge (`coast_distance_m`); the rest is thin. On each rung the thin nodes are
  split by a merge tree of their distance from the thick part: a branch is a part of
  its own when its persistence is at least R/2, and a part is kept when its greatest
  distance from the thick part (its reach) is at least R/2 and its area at least R²
  (and four nodes). Going up the rungs, a part that holds exactly one kept part of the
  rung below and less than 2.5 times that part's first area is that part grown: its
  extent becomes the larger one and its anchor stays. Otherwise it is a new feature,
  the parent of the parts it holds. The final extent is the one of the highest rung at
  which the part is still the same. A part touching one thick part is an embayment or
  a protrusion, two or more a strait or an isthmus, none a whole thin island or a
  thin water: on land it is dropped (it is an island already); on the sea it is an inlet,
  unless it is a sea of its own.

Every feature needs at least four nodes. Seas, ranges, peaks, passes and the splits
of regions and of thin parts exist by persistence and area, which a change of the
field by ε moves by at most ε. Other decisions rest on masks or limits and can split,
merge, make or lose a feature when a single node changes: islands and separate water
bodies (the land mask), what is thin on a rung and whether it touches one thick part
or two (the distance R), lakes (the build's lakes), forests, deserts and ice (the cover
and ice limits) and the landform classes (the largest membership). Measured on the
prototype: ±1 m of height noise kept 100 % of identities; relief v47 against v45 of
the same planet kept 99 % (lakes 82 %, landforms 97 %, passes 96 %, all others 100 %),
and 99.8 % of areas pair again by matching (below). A finer mesh resolves more small
features (on one world from 200,000 to 3.2 million nodes: lakes 40 to 336, peaks 162
to 812), but above a common size the counts agree (lakes of 9,000 km² 39 and 38, bays
and peninsulas of 40,000 km² 75 and 72, 76 and 74, landforms 188 and 163); ranges and
peaks differ (168 and 378 ranges of 20,000 km²) because each mesh erodes its own
relief.

**Landform classes.** The relief r of a node is the highest minus the lowest height
within round(50 km / spacing) rings of neighbours, at least one; h is the height.
Memberships, with ss the smoothstep and f = 1 − ss(r, 200, 400) the flatness:
mountains m = max(ss(r, 600, 1000), ss(h, 2000, 3000)); hills ss(r, 200, 400)(1 − m);
plateau ss(h, 450, 750) f (1 − m); plain (1 − ss(h, 450, 750)) f (1 − m). Each is
smoothed on land by round((100 km / spacing)²) diffusion steps, each moving a
node halfway to its neighbours' mean, and the class is the largest. Ice at least 50 m
thick is class ice; mountain ground is class mountains. On Earth's ice-free land north
of 60° S (ETOPO on 3.6 million nodes) the limits' midpoints give 25 % mountains (Kapos
et al. 2000: 24 %), 26 % hills, 5 % plateaus and 44 % plains; on the prototype world
at 800,000 nodes the classes give 23, 31, 5 and 42 %.

### Kinds

A feature has a family (fixed list, grown by addition: `sea`, `bay`, `strait`,
`island`, `archipelago`, `peninsula`, `isthmus`, `range`, `peak`, `pass`, `landform`,
`forest`, `desert`, `ice`, `lake`, `river`) and a sub-kind. Its **anchor** is the most
stable point of its kind and fixes its identity; its **label point** is the core, the
node farthest from the extent's edge.

| Family | Sub-kinds | Found by | Kept | Anchor | Parent families |
|---|---|---|---|---|---|
| sea | ocean, sea | merge tree of the distance from land over the sea | the root of the world ocean, always an ocean; a branch whose neck is at most half as wide as itself (relative persistence ≥ 0.5) with 20,000 km² at closing; a branch of persistence ≥ 500 km with 1 million km²; another separate water body of 20,000 km². An ocean has its centre ≥ 1,000 km from land | its peak, farthest from land | the sea it closes into |
| bay | gulf, bay, inlet | thin parts of the sea touching one thick part (inlet: none) | as thin parts; a gulf from 100,000 km². A bay that shares half its nodes both ways with a sea's own region is that sea | its reach maximum (the head) when first found | bay, strait, sea |
| strait | strait | the neck of every kept sea but an ocean; thin sea touching two thick parts, at most 200 km wide | every such neck; thin straits as thin parts. A thin strait that holds a sea's neck is that neck's strait, with the thin part as its extent | the neck node; a thin strait's reach maximum | sea |
| island | continent, island | components of land, lakes counted as land | four nodes; a continent from 5 million km² | min-hash (below) | archipelago |
| archipelago | archipelago | single linkage of the components of land over sea gaps | three components and no continent, four nodes of land, and a gap to other land at least twice its largest gap inside. Extent: its land and the sea within half that largest gap | min-hash of its land | archipelago |
| peninsula | peninsula | thin land touching one thick part | as thin parts. Its tip (the reach maximum) is kept as the point a cape label uses | its tip when first found | peninsula, island |
| isthmus | isthmus | thin land touching two thick parts | as thin parts | its reach maximum when first found | peninsula, island |
| range | system, range | merge tree of height over land; extent: the nodes of its cut region on mountain ground | system: persistence (prominence) 1,500 m and 100,000 km² at closing; range: 500 m and 5,000 km²; either needs 5,000 km² of extent. A range that is its system's own branch and holds 80 % of it is not kept apart | its peak (the summit) | range |
| peak | peak, volcano | leaves of the height tree; the build's volcano list | peak: prominence 300 m and four nodes above its saddle, on mountain ground; volcano: on land, active or 1,500 m high. A peak within a volcano's base radius (or one mesh spacing) is the volcano | the summit; the volcano's listed position | range |
| pass | pass | saddles of kept peaks on mountain or hill ground | the steepest descents on the saddle's two sides reach different valleys (a valley is a river segment between confluences of rivers draining 2,000 km²); the lowest saddle per pair of valleys | the saddle | range |
| landform | hills, plateau, trap plateau, plain, basin, mountains | regions of the hills, plateau and plain classes, split where a neck is at most 0.3 of the depth (the distance from the class's edge) | 50,000 km² | min-hash of its class region | none |
| forest | taiga, temperate rainforest, temperate broadleaf forest, cold-temperate mixed forest, tropical rainforest, tropical seasonal forest (the commonest in it) | the land of those classes (the closed forest of `COVER_GROUPS`), split at necks (0.5) | 10,000 km² | min-hash | none |
| desert | hot desert, cold desert | land bare for want of water (`LandCover.dry` ≥ 0.5) and not ice, split at necks (0.5); hot when its median annual temperature is 18 °C or more | 10,000 km² | min-hash | none |
| ice | ice sheet, ice cap | land under ice of 50 m or more, split at necks (0.5) | 10,000 km²; a sheet from 100,000 km² | min-hash | none |
| lake | lake, salt lake | the build's lakes; salt when closed | four nodes | min-hash | none |

**Min-hash anchor:** among the nodes at least half the deepest distance from the
extent's edge (the coast for islands, the shore for lakes, the class's edge for
regions, as found before any cut), the node with the smallest position hash. A small
change of the extent leaves it in place unless the change takes in a node of smaller
hash; between relief v45 and v47 it kept 82 % of lakes and 97 % of landforms, where the
farthest point kept 72 % and 91 %.

**Seas.** The cut's own regions tile the sea; a sea's extent is its own region and the
extents of the seas that close into it, so a sea made of basins (the Mediterranean on
Earth) is one feature over all of them, and its basins are its children.

**Landforms tile the land.** Mountain ground in a system's cut region belongs to that
system; hills, plateau and plain regions as above; nodes of an ice feature belong to
it. Any other land node takes the nearest of these over land (ice excluded), and a
land mass of at least 50,000 km² that holds none becomes one region of its commonest
class (sub-kind `mountains` when that class is mountains). A plain with half its
extent on basin sediment of 100 m or more is a basin; a plateau with half on flood
basalt of 0.5 or more a trap plateau.

**Parents.** Anchors are taken on the uncut extents. A feature's parent is the
smallest feature of its parent families whose uncut extent holds its anchor and is
larger (a range keeps the system it was cut from; an archipelago the smallest
archipelago holding all its islands). A parent that is not kept hands its children to
its own parent. Then, going down the hierarchy from the top, a child's extent is cut
to its parent's, and a point whose anchor is no longer inside its parent takes the
smallest cut feature of its parent families that holds it. So every feature lies
inside its parent, except a sea or a strait, whose parent is the water it opens into.

**Identity.** `feature-<key>`, where the key is the data model's generated key of
`feature_<family>` (the family is hashed so that families anchored in one cell never
share a counter), year 0, the level-12 cell of the anchor, and a counter for features
of one family anchored in one cell: by depth in the hierarchy, parent first, then by
the anchor's position hash. Identities depend on the mesh: a different mesh size gives
other identities, which LW-I11 carries over by matching.

**Matching.** `match_features(old, new)` pairs features of one family. Two areas may
pair when each holds at least a third of the other's cells, both taken at the coarser
of the two extent levels; an old feature takes the new one it shares most cells with,
and a new feature claimed twice keeps the old one sharing more. Two points may pair
when they lie within two spacings of the coarser mesh, the nearest first. It returns
every pair with its shares and every feature left unpaired on either side. On the
prototype, between relief v45 and v47 on one mesh it paired every area of
100,000 km² and 1,027 of 1,029 areas. From 200,000 to 3.2 million nodes of one world,
whose relief and climate differ because each mesh erodes its own valleys, it paired
332 of 400 areas of 100,000 km² (ranges 73 of 86, landforms 86 of 117, forests 44 of
48, islands 17 of 17), 90 % of peaks and 72 % of passes; with the 3.2 million fields
sampled onto the coarse mesh, 355 of 415. Intersection over union of at least a half
paired only 213 of the 400.

**Extent.** The cells of one level whose centres' nearest node belongs to the feature;
a point feature has its anchor's cell. The level is the coarsest whose cells at a
face's centre are at most 0.8 of the mesh spacing: 8 on 200,000 nodes, 9 on 800,000,
10 on 3.2 million. A cell's index is face × 4^level + its Morton number, the faces in
the order of `planet_grid.FACE_AXES` (+X, −X, +Y, −Y, +Z, −Z) and the angles i, j as
`ids.cell_of` takes them; bit 2k + 1 of the Morton number is bit k of i, bit 2k is bit
k of j. An extent is stored as sorted half-open ranges of indices, so a quadtree block
is one range. Each feature also has a bounding cap (the normalised mean of its nodes
and the largest angle from it), so a regional map tests only the features whose cap
meets the window. Extents serve membership and labels; a map's outlines come from its
own coast and lake masks. Per node and family the file keeps the deepest feature that
holds it, so a history, a continued build or a map never finds the features again. On
the prototype, compressed: at 800,000 nodes 2,712 features, 117,000 ranges, 0.46 MB of
extents and caps and 0.36 MB of memberships; at 3.2 million nodes 4,894 features,
286,000 ranges, 1.1 MB and 1.4 MB.

**Scales.** A feature is decided at the coarsest level that resolves it. The planet
keeps what the table keeps; smaller ones belong to the levels below, found by the same
tools on the level's world-fixed cells (ADR-0112) in world-fixed blocks with a halo of
one block (a feature belongs to the block holding its anchor; one that reaches the
halo's outer edge belongs to the coarser level), when a window of that level is built.
A later package builds them.

| | Planet | Province (1 km cells) | Local (200 m cells) |
|---|---|---|---|
| islands, lakes, bays, peninsulas, isthmuses, woods | the table's limits | 4 km² | 0.16 km² |
| capes, coves, points | none | 4 km² | 0.16 km² |
| peaks and passes | 300 m and four nodes | 100 m | 30 m |
| seas, ranges, landforms, ice, forests, deserts | the table's limits | none | none |

### What a label needs

For every feature: the anchor and the **label point** (the core of an area; the summit,
saddle or neck of a point); the **spine**, from the core to the farthest node by a path
that keeps to deep ground (each edge costs its length over (1 + depth/spacing)², depth
being the distance from the extent's edge), from there to the farthest again, the path
between smoothed over five nodes and resampled to at most 32 points, with its length;
the **depth** (largest distance from the edge); **elongation** (spine length² / area);
the **size** S in km²: the area; for a range or system its extent; for a peak the land
above its saddle; for a volcano its base disc; for a pass the smaller drainage of its
two valleys; for a strait the smaller water it joins; for an isthmus the smaller land
mass; for an archipelago its land; for a river its catchment. A peninsula also keeps
its tip.

LW-I3 draws a feature with elongation 4 or more along its spine, other areas centred
on the label point and spaced to their width, and points with a symbol. A label shows
at map scales where its spine, twice its depth for a compact area, or √S for a point
spans at least 60 pixels, so a peak with 2,000 km² above its saddle appears where 45 km
spans 60 pixels; volcanoes, with small S, follow peaks.

### Rivers (later)

A planet build holds the rivers its author drew, each with an identity and a name
([ADR-0183](../../../adr/0183-drawn-river-courses-are-held-as-the-lowest-line-of-their-valley.md):
`course_id`, `course_name`, `course_nodes`). Generated rivers have neither yet, so
both conditions below stand.

A river becomes a feature of family `river` once terrain provides:

1. **Planet rivers:** every river the world maps draw: discharge at least
   `river_threshold_m3_s(result, DEFAULT_RIVER_KM2)` (the water of 25,000 km² of land
   at the mean runoff, `application/planet.py`), or drying in part of the year
   (`runs_dry`) with 25,000 km² of drainage, as `river_layer` decides; each with its
   main stem from source to mouth by the rule of ADR-0112 (through each junction along
   the largest donor, ties by world-fixed order), its mouth (sea, lake or sink), the
   river it joins and where, its catchment, mean discharge and length, from `receiver`,
   `contributing_area_m2` and `discharge_m3_s`.
2. **Regional identity:** at every regional level, every river line a window draws
   carries the identity of its river: the planet river it continues (from the inflow
   it takes from its parent, ADR-0149), else, for a stream only that level draws
   (`LEVEL_RIVER_KM2`), its mouth's cell at that level, the same in every window that
   draws any part of it. A stream's mouth may lie outside the window, so it must come
   from the level's world-fixed cells, not from the window.
3. **One course:** where a level draws a planet river, its main stem through each
   junction is the planet's.

Then a river is anchored at its mouth; its extent is the cells of its main stem; its
spine the main stem (up to 64 points); its size its catchment; its parent the river it
joins, and the sea or lake it enters an attribute. Passes then name their valleys by
river. No other kind changes.

### Output

`<build>.features/` beside the planet build, like its `.tiles` folder:
`features.npz` and a `manifest.json` written last with the planet's `build_sha256`,
the algorithm identifier and the file's hash. The archive is written by the
equal-bytes writer of LW-A3 (`encode_archive`: sorted members, fixed zip dates), which
this package moves to terrain. Tables: per feature its family, sub-kind, anchor
(node, position and level-12 cell), counter, parent, label point, size, measures
(summit, prominence, depth, width, centre distance, active), cap, tip, spine offsets
and points, extent offsets and ranges; per node and family the deepest feature.

- **Build:**
  - `terrain/domain/features.py`: the families, sub-kinds, fixed limits (the tables
    above), `ALGORITHM = "planet-features-v1"`, `Feature`.
  - `terrain/pipeline/planet_features.py`, Numba kernels where loops are long:
    `merge_tree`, `cut`, `thin_parts`, `relief_within`, `landform_classes`,
    `minhash_anchor`; a finder per family; `parents`; `label_geometry`;
    `find_features(graph, fields)`; `match_features(old, new)`.
  - `terrain/pipeline/feature_extents.py`: cell index and Morton number both ways,
    extents as ranges, caps, membership.
  - `terrain/adapters/archives.py`: `encode_archive` and `decode_archive` moved from
    `history/adapters/build_files.py`, which imports them from there (LW-A3's module,
    behaviour unchanged).
  - `terrain/adapters/planet_features.py`: read the graph and fields from a planet
    build, write and verify `<build>.features/`.
  - `terrain/application/features.py` and `map-maker world features BUILD`.
  - `docs/world-planet.md`: the features folder in Outputs.
- **Gate:**
  - A synthetic sphere of radius 1,000 km and 20,000 nodes (spacing 25 km, rungs 100,
    200 and 400 km) whose fields are formulas: a continent with a narrow tongue, a
    narrow bridge to a second land mass and a bay, three islets in a row, a sea joined
    by a narrow neck, two cones joined by a saddle on mountain ground, one lake; drainage
    by steepest descent on the formula heights. It gives
    the root ocean, the necked sea and its strait at the neck, a bay, a peninsula, an
    isthmus, an archipelago, two peaks and a pass whose depth is the lower cone over the
    saddle, the lake; every land node of the continent in one landform-level feature;
    every child inside its parent.
  - The same world at 20,000 and 80,000 nodes: every area of at least 50 nodes of the
    coarser mesh pairs by `match_features`.
  - ±1 m of height noise keeps every identity; two features of one family in one cell
    take counters parent first, then by hash; the root ocean is kept on a world of one
    ocean; an extent survives its encoding both ways; two runs give equal bytes.
  - Time and peak memory on a planet of 3.2 million nodes, in the commit (the untuned
    prototype: 77 s, 3.1 GB and 4,894 features on 3.2 million nodes; 12 s on 800,000;
    2 s on 200,000).
- **Leave out:** names, entity rows and labels (LW-I11); rivers (above); features of
  the province and local levels (a later package, by the rule above); clearing by
  people; embayments wider than 800 km, which stay part of their ocean.

## LW-I7: Sites

- **After:** LW-B5.
- **Read:** the three reports on strongholds on local ground, at the shore and below
  the pass; [the shore of local maps](../../../research/living-world/2026-11-12-the-shore-of-local-maps.md).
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

- **Status:** postponed: two outside reviewers would drop it, and whether it is wanted
  [awaits the owner](../README.md#what-is-not-decided).
- **After:** LW-I5. Drawn at the local level around villages; last of the track.

## LW-I10: Battle maps

- **Status:** postponed until a campaign asks for one; design first when taken up.
- **After:** LW-I2.
- **Settle:** a map of any spot on a five-foot grid: which level it is cut from, what
  instances below the local level are needed (bushes, rocks), and its size.

## LW-I11: Names of natural features

- **After:** LW-I6, LW-C1, LW-B9, LW-I3.
- **Read:** [ADR-0165](../../../adr/0165-names-are-looked-up-by-identity.md),
  [ADR-0159](../../../adr/0159-one-scenario-document-with-overrides-and-authored-events.md);
  [data model](../data-model.md) (identities, names, predicates); the knowledge tables
  of [LW-G1](g-knowledge-and-play.md#lw-g1-knowledge-and-the-player-export);
  [LW-I6](#lw-i6-natural-features).

The features of [LW-I6](#lw-i6-natural-features) become entities of the record, are
named by the people that first settles them, and are labelled on the map.

- **Rows.** Before the first century, every feature of the planet's features folder
  (made by LW-I6 when missing; the history manifest names its hash) becomes an entity
  row of kind `feature` in the first century's folder: LW-I6's identity; `born` year 0
  at precision `century`; `where` its anchor; attributes `family`, `sub_kind`, `parent`
  (an identity), `size_km2` and its measures; importance from LW-G1's table by its size;
  secrecy 0. Extents stay in the features folder.
- **Whose people.** For a land feature: the people on its land and within `near_km` of
  it. For a water feature (sea, bay, strait, lake): the people on shores within
  `near_km` of its extent and within d + `shore_km` of its anchor, d being the anchor's
  distance from land, so a people names a sea from the coasts nearest its centre and
  never from a far shore of an ocean. Counted per people from the snapshot.
- **Who names it.** After each century step, for every feature without a namer: when
  its people first reach `named_at`, the people holding most of them names it: fact
  `named_by` (single, never ended), dated the century's snapshot year at precision
  `century`, `by` empty.
- **Before it is named** a feature has no name: maps of earlier years draw no label
  for it and pages call it by its sub-kind ("an unnamed range").
- **Other peoples.** Each other people that holds `own_name_share` of the feature's
  people in a century gets fact `called_by` (many), dated alike. It never ends: a
  people keeps the name it gave. `lookup(identity, reader's people, date)` shows the
  name of the reader's people when it has `called_by` by the date, else the namer's.
- **Never reached.** A feature still unnamed after the last century is named at that
  century's year from its snapshot: by the people with most people within `reach_km`
  of its anchor, else by the most numerous people of that snapshot.
- **Names** come from `generate(identity, sound set, sub-kind)` with endings per
  sub-kind ("{name} Mountains", "Mount {name}", "Gulf of {name}", "{name} Pass", "Lake
  {name}", "the {name} Isles"; a peninsula's tip "Cape {name}").
- **Hide and rename only.** A scenario may hide a feature (`features: [{id, hidden}]`)
  or name it with the data model's name rows; nothing else about a feature can be set.
  A hidden feature has no label and no page and is never exported to players.
- **Names drawn on the planet.** A lake its author drew in the geology recipe
  carries the name given there ([ADR-0184](../../../adr/0184-drawn-lakes-are-cut-below-their-lowest-rim.md):
  the lakes of the planet manifest's `metrics.structures`). Such a name is read as
  an owner's name row from year 0, so no people names that lake; matching a feature
  to the drawn lake is part of this package. Drawn rivers follow when rivers are
  features.
- **A rebuilt planet.** `map-maker history carry-features SCENARIO PLANET -o NEW`
  pairs the features of the planet the scenario names with those of the new planet by
  `match_features` (LW-I6), writes a new scenario in which every entry about a feature
  (hidden, names, the owner's texts) names its paired identity, and reports every pair
  (old identity, new identity, shares) and every entry left unpaired. The old scenario
  is never changed.
- **Labels.** A `features` overlay of LW-I3: names by `lookup`, placed from LW-I6's
  label data, by label rank = importance + 0.1 × ss(summit, 2000, 6000) for peaks,
  volcanoes, ranges and systems + 0.15 × min(1, log10(people near) / 6), people near
  from the snapshot of the view's year, within 0 and 1.

| Setting (history group `features`) | Default |
|---|---|
| `near_km`, `shore_km` | 50; 500 |
| `named_at`, `own_name_share` | 500 people; 0.25 |
| `reach_km` | 1,000 |

- **Changes to finished packages:**
  - LW-A2: the scenario schema gains `features` entries (`id`, `hidden`) and the
    settings above.
  - LW-C1: sound sets gain endings per feature sub-kind; `generate` takes the
    sub-kind; `lookup` reads `called_by`.
  - Data model: predicates `named_by` (single) and `called_by` (many); the `feature`
    sub-kinds with the attribute `family`; the features folder as an input the history
    manifest names.
- **Build:** `history/pipeline/features.py` (rows, importance, `name_features` after
  each century, the fallback after the last); `history/application/carry_features.py`
  and `map-maker history carry-features`; the `features` overlay in
  `history/adapters/overlays.py`; the endings in the default sound sets.
- **Gate:** on LW-I6's synthetic sphere with a toy history of two peoples: the people
  holding most of a feature's people when it first holds `named_at` names it; a later
  people with a quarter gets `called_by` and reads its own name; a sea is not named from
  a shore beyond d + `shore_km` of its anchor; a feature nobody reaches is named by the
  fallback at the last century; a hidden feature has no label; `carry-features` from
  the 20,000-node to the 80,000-node world moves every entry of an area of at least 50
  nodes of the coarser mesh and reports the rest; rows are byte-identical on a second
  run.
- **Leave out:** languages and exonym rules (LW-J9); features below the planet mesh.

## LW-I12: Conditions of a place by season

- **Direction:** one pure function of the monthly climate and the latitude, polar day
  and night included ([outside view](../../../research/living-world/2026-12-03-outside-view-on-the-living-world.md#play-packages-that-need-a-design)).
- **Status:** design first. **After:** nothing.
- **Read:** [ADR-0173](../../../adr/0173-a-campaign-keeps-the-date-and-a-forecast.md),
  decision 7; the planet guide and the climate arrays of a planet build.
- **Settle:** what is normal for a place at a part of the year, for the note of a
  settlement and the campaign's present ("deep frost, snow and strong wind are normal
  here at this time of year"):
  - which seasonal values the planet keeps per place (temperature and rain of the two
    half-years; wind, if it is kept) and whether a regional window is needed;
  - how a day of the year blends the two half-years, by hemisphere;
  - the words and their thresholds: frost, deep frost, snow on the ground, heat, rains,
    a dry season, strong wind; and the hours of daylight from latitude and day;
  - `map-maker world conditions PLANET LON,LAT --day DAY`, and the function the
    history's pages and the campaign call.
- **Leave out:** the weather of a single day.
