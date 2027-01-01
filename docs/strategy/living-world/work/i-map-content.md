# Track I: map content

What the map shows. Land cover, symbols and trees, overlays with the political theme and
natural features are built ([planet guide](../../../world-planet.md),
[history guide](../../../world-history.md#see-a-build-on-the-map)).
[Board](README.md#board)

## LW-I4: Land use

- **Checked 2027-01-01:** right. The cover is `terrain/pipeline/planet_cover.py`, a pure function of
  the planet's fields; terrain must not read history, so cleared land reaches it as an input.
- **After:** nothing open.
- **Read:**
  [regional units](../../../research/living-world/2026-11-10-regional-units-and-local-detail.md).
- **Build:** clearance for fields and pasture from the people each place holds, fed
  into cover once; tints on the atlas.
- **Gate:** nested tone; cleared land per person within the report's range.
- **Leave out:** single fields (LW-I9).

## LW-I5: Villages and road links

- **Checked 2027-01-01:** the "Direction" holds, the "Build" is older than it. No count of villages
  exists yet: make that first.
- **Status:** design first: a short pass that brings the text below in step with the
  direction. **After:** nothing open.
- **Direction:** villages take fixed candidate slots. The planet fixes candidate sites per
  world-fixed cell, history decides which are occupied, and the founding year is no part of
  a village's key; a site by water belongs to a river reach or a shore segment. Two more
  gates: with a valley's people changed by 10 % the occupied sites keep their identities; an
  estuary on a seam between cube faces is the same in shifted windows. Stored or made on
  demand waits for the count of villages. It stays within ADR-0170 and is recorded there as
  a dated section when built
  ([outside view](../../../research/living-world/2026-12-03-outside-view-on-the-living-world.md#villages-and-map-units)).
- **Read:**
  [ADR-0170](../../../adr/0170-regional-units-have-world-fixed-identity-and-one-deciding-level.md);
  [regional units](../../../research/living-world/2026-11-10-regional-units-and-local-detail.md).
  Prototype: `e9_windows.py`, `e9_regional.py`.
- **Build:** villages on a quadtree of world-fixed cells at the province level,
  holding the people the history gives their land; road links between neighbours;
  both as overlays and as entities of kind `village`.
- **Gate:** identical identities in overlapping and nested windows; shared roads
  identical; village people within 10 % of the planet's for the window.
- **Leave out:** bridges (need rivers with identity).

## LW-I6: Rivers as features

- **Status:** blocked: terrain must first give every river one identity from source to
  mouth. Every other kind of natural feature is built
  ([data model](../data-model.md#natural-features)).
- **After:** the terrain work of points 1 to 3 below.
- **Read:**
  [ADR-0170](../../../adr/0170-regional-units-have-world-fixed-identity-and-one-deciding-level.md)
  (decision 4), [ADR-0112](../../../adr/0112-regional-waters-on-sphere-cells.md) (cells);
  `terrain/pipeline/planet_features.py`, `terrain/domain/features.py`.
- **Checked 2027-01-01:** right; the family `river` is reserved and holds nothing.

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

- **Gate:** one identity for a river in overlapping and nested windows and on the planet;
  every other feature keeps its identity; two runs give equal bytes.

## LW-I7: Sites

- **Checked 2027-01-01:** right. Deserted towns and lost strongholds are in the record with their
  years, and the cards' test `ruin` finds the towns; no `site` row exists.
- **After:** nothing open; battlefields after LW-F1.
- **Read:** the three reports on strongholds on local ground, at the shore and below the
  pass;
  [the shore of local maps](../../../research/living-world/2026-11-12-the-shore-of-local-maps.md).
  Prototype: `t17_local.py`, `t20_shore_sites.py`, `t24_pass_sites.py`.
- **Build:** entities of kind `site` from the record: ruins of deserted towns and
  abandoned strongholds, battlefields (after LW-F1), tombs of houses in their
  capitals, shrines where a ward spared a town, drowned and buried towns. For a
  stronghold and a port, the place on local ground by the reports' rules, worked out
  once in a window fixed to the place and stored.
- **Gate:** a site keeps its place when the window moves; every deserted town of the
  history has a ruin with its years; the reports' rules as tests on synthetic ground.

## LW-I8: Town maps

- **Checked 2027-01-01:** right, and waits.
- **Status:** design first.
- **After:** LW-D3, LW-I5.
- **Settle:** the footprint by people and site; quarters by people; where offices,
  leading trades and noble houses stand as keyed points.
- **Gate:** every office and named trade of the town's page has a point on its map.

## LW-I9: Fields and parcels

- **Checked 2027-01-01:** not wanted yet.
- **Status:** postponed: two outside reviewers would drop it, and whether it is wanted
  [awaits the owner](../README.md#what-is-not-decided).
- **After:** LW-I5. Drawn at the local level around villages; last of the track.

## LW-I10: Battle maps

- **Checked 2027-01-01:** not wanted yet.
- **Status:** postponed until a campaign asks for one; design first when taken up.
- **After:** nothing open.
- **Settle:** a map of any spot on a five-foot grid: which level it is cut from, what
  instances below the local level are needed (bushes, rocks), and its size.

## LW-I11: Names of natural features

- **Checked 2027-01-01:** right. The predicates `named_by` and `called_by` and the scenario key
  `features` are not in the schemas yet; the knowledge tables already rank a feature by size.
- **After:** nothing open; rivers after LW-I6.
- **Read:** [ADR-0165](../../../adr/0165-names-are-looked-up-by-identity.md),
  [ADR-0159](../../../adr/0159-one-scenario-document-with-overrides-and-authored-events.md);
  [data model](../data-model.md) (identities, names, predicates); the
  [knowledge tables](../rules.md#knowledge);
  [natural features](../data-model.md#natural-features).

The features of [natural features](../data-model.md#natural-features) become entities of the
record, are named by the people that first settles them, and are labelled on the map.

- **Rows.** Before the first century, every feature of the planet's features folder
  (made when missing; the history manifest names its hash) becomes an entity
  row of kind `feature` in the first century's folder: the finder's identity; `born` year 0
  at precision `century`; `where` its anchor; attributes `family`, `sub_kind`, `parent`
  (an identity), `size_km2` and its measures; importance from the knowledge table by its size;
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
  carries the name given there
  ([ADR-0184](../../../adr/0184-drawn-lakes-are-cut-below-their-lowest-rim.md): the lakes of
  the planet manifest's `metrics.structures`). Such a name is read as an owner's name row
  from year 0, so no people names that lake; matching a feature to the drawn lake is part of
  this package. Drawn rivers follow when rivers are features.
- **A rebuilt planet.** `map-maker history carry-features SCENARIO PLANET -o NEW`
  pairs the features of the planet the scenario names with those of the new planet by
  `match_features`, writes a new scenario in which every entry about a feature
  (hidden, names, the owner's texts) names its paired identity, and reports every pair
  (old identity, new identity, shares) and every entry left unpaired. The old scenario
  is never changed.
- **Labels.** A `features` overlay: names by `lookup`, placed from the finder's
  label data, by label rank = importance + 0.1 × ss(summit, 2000, 6000) for peaks,
  volcanoes, ranges and systems + 0.15 × min(1, log10(people near) / 6), people near
  from the snapshot of the view's year, within 0 and 1.

| Setting (history group `features`) | Default |
|---|---|
| `near_km`, `shore_km` | 50; 500 |
| `named_at`, `own_name_share` | 500 people; 0.25 |
| `reach_km` | 1,000 |

- **Changes to finished packages:**
  - The scenario schema gains `features` entries (`id`, `hidden`) and the
    settings above.
  - Sound sets gain endings per feature sub-kind; `generate` takes the
    sub-kind; `lookup` reads `called_by`.
  - Data model: predicates `named_by` (single) and `called_by` (many); the `feature`
    sub-kinds with the attribute `family`; the features folder as an input the history
    manifest names.
- **Build:** `history/pipeline/features.py` (rows, importance, `name_features` after
  each century, the fallback after the last); `history/application/carry_features.py`
  and `map-maker history carry-features`; the `features` overlay in
  `history/adapters/overlays.py`; the endings in the default sound sets.
- **Gate:** on the finder's synthetic sphere with a toy history of two peoples: the people
  holding most of a feature's people when it first holds `named_at` names it; a later
  people with a quarter gets `called_by` and reads its own name; a sea is not named from
  a shore beyond d + `shore_km` of its anchor; a feature nobody reaches is named by the
  fallback at the last century; a hidden feature has no label; `carry-features` from
  the 20,000-node to the 80,000-node world moves every entry of an area of at least 50
  nodes of the coarser mesh and reports the rest; rows are byte-identical on a second
  run.
- **Leave out:** languages and exonym rules (LW-J9); features below the planet mesh.

## LW-I12: Conditions of a place by season

- **Checked 2027-01-01:** right. The cards' tests `warm`, `cold`, `rain`, `wet` and `rains`
  (`pipeline/places.py`) already read the seasons at a town; share that reading.
- **Direction:** one pure function of the monthly climate and the latitude, polar day and
  night included
  ([outside view](../../../research/living-world/2026-12-03-outside-view-on-the-living-world.md#play-packages-that-need-a-design)).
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
