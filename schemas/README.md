# Schemas

Only the current formats are supported:

- [World project v1](world/project-v1.schema.json): portable `.world.json` source
  snapshot, full-sphere frame/radius and explicit continent/island assignments.
  Optional `coast_detail_km` states the finest coast detail the drawing already
  carries, so regional maps add only finer detail (ADR-0090). This is a validated
  source, not a climate/terrain build or generated parent.

- [World context v4](world/context-v4.schema.json): generated spherical coverage using
  `spherical-geography-v5`, separate water-piece connectivity/support,
  vector-derived water regions, shared-edge widths, shore distance, eight-direction
  water exposure, resolution support and hashes of the numeric
  arrays, previews and original world snapshot. This is not a terrain parent.

- [World geology v3](world/geology-v3.schema.json): separate `.geology.json`
  input recipe with retained world identity, continent defaults, priority provinces
  and independent ages/duration, plus optional explicit landform controls
  (character, height, relief, transition). The planet turns settings, ages and
  landforms into soft height targets and rock hardness. It also carries the ocean
  default sea profile, a sea part per province, and drawn ranges, river courses and
  lakes (ADR-0181); the planet builds rivers (ADR-0183), lakes (ADR-0184) and ranges
  (ADR-0185); the domain also checks one crest height per range vertex, range vertices 100 km apart and rivers
  ending on each other in a loop. Version 2 is refused. Wonders are not geology: a
  recipe holding the former `landmarks` is refused.

- [World wonders v2](world/wonders-v2.schema.json): separate `.wonders.json`
  document of wonders placed by hand, with retained world identity. Each has a kind,
  source position (and end for two-ended kinds), its own shape seed, an optional
  size and age (ADR-0097), and the settings it fixes, named by the catalog
  (ADR-0098).

- [Planet build v2](world/planet-build-v2.schema.json): experimental whole-planet relief
  (`sphere-mesh-stream-power-v73`), provisional climate and ice sheets
  (`planet-climate-v14`), with wonder settings and the identity of the planet
  without wonders (`base_sha256`, ADR-0097). Its settings include
  `range_calibration_runs`, the extra relief runs that calibrate drawn ranges
  (ADR-0185), and may include `relief`: `stitched` where Earth's patches make the
  shapes (`earth-patches-v3`, ADR-0193, ADR-0195; the build then stores which patch lies where, ADR-0194). Node elevation on the sphere mesh is authoritative; world-frame
  GeoTIFF/images are derived. Not a world parent.

- [Planet region v1](world/planet-region-v1.schema.json): experimental regional detail
  window (`planet-blended-tiles-v48`) from cached tiles of a planet build; local
  azimuthal-equidistant GeoTIFF and previews.

- [Planet features v1](world/planet-features-v1.schema.json): the natural features
  beside a planet build (`planet-features-v1`, LW-I6): `features.npz` (features,
  extents as Morton ranges of world-fixed cells, memberships per node) and the
  manifest, written last, with the planet's `build_sha256`.

- [Record v1](history/record-v1.schema.json): one row of a history's record (an
  entity, event or fact, ADR-0158) as one line of JSON Lines; a file holds one row
  type in canonical form and order, so the same rows give the same bytes. An
  authored event also carries `strength`, `odds`, `cause` and `outcome`.
- [Scenario v1](history/scenario-v1.schema.json): the one authored input of a history
  build (ADR-0159): settings by group, overrides by scope and period, races, faiths,
  local calendars of peoples and kingdoms, authored events, entities, facts, names,
  sound sets and text, with the tables of
  trades and notables; every key but `schema` and
  `planet` has a default, and the resolved scenario lists them all.
- [Build v2](history/build-v2.schema.json): the manifest of a history build
  (ADR-0161): the planet build and scenario it was made from, the master seed, the
  algorithm identifiers and the hash of every file per century, `fates.jsonl` among
  them, and for a continued build its parent and the last year taken from it.
- [Fates v1](history/fates-v1.schema.json): one row of a century's `fates.jsonl`:
  what became of an authored entry in that century, with its fit and the notes
  that say why (ADR-0172).
- [Player v1](history/player-v1.schema.json): the player version of a history build
  for one observer (ADR-0166): its manifest, the rows of its century files cut to
  their level under opaque keys, its name rows and its calendars. Knowledge v5 shows a
  rumour's century by its first year, which stands for the whole of it. `accounts.jsonl` holds
  what the party of a campaign was told and saw (LW-G3). An export made from
  a campaign does not say so: a hash of the campaign would tell the players of a change
  ahead of them.
- [Campaign v1](history/campaign-v1.schema.json): the files of a campaign folder
  (ADR-0173). `campaign.json`: the history build it is played on and its hash, the day it
  began, the present, where the party is and has been, and its homes, party and secret of the
  players' keys. `forecast.jsonl`: a line for each event the game master has shifted, with its new
  date, or cancelled, and for each the present has passed to which the build gives no day,
  with the date it came on. `cards.jsonl`: a line for each local event that was pinned,
  dismissed or played (ADR-0174), an offer in a town with its words as they were told.
  `shown.jsonl`: a line for each thing the party was told of or saw, with its day and text.
- [Journal v1](history/journal-v1.schema.json): `journal.toml` of a campaign, in which the
  game master writes what the party was told, by day, as its TOML is once parsed.
- [Cards v1](history/cards-v1.schema.json): a file of cards, the local events a game
  master is offered (ADR-0174), as its TOML is once parsed. A card has tests of a town,
  a season or an event that brings it, its persons, and texts with slots; `off` switches
  cards or subjects off. Those that come with the tool are in `src/map_maker/history/cards/`.

Register all current schemas locally by `$id` for validation; none depends on
obsolete formats. The [world guide](../docs/terrain-worlds.md) describes the source
format, the [context guide](../docs/world-context.md) the geographic result, the
[planet guide](../docs/world-planet.md) planet builds and regions, and the
[seed contract](../docs/terrain-seeds.md) the recorded stage seeds.

During early development, replace obsolete formats and update the current
example, tests and documentation. Version identifiers record provenance and
reject unsupported input; old saves, compatibility loaders and migration paths
are out of scope. Superseded schemas are available in Git history.
