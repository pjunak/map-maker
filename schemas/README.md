# Schemas

The formats of the files that the project reads and writes, one current version each. An older
version is refused; there are no loaders for old formats and no migrations. Superseded schemas
are in Git history.

The modules are under `src/map_maker/`. The program does not load the schemas: it checks a file by
rules of its own, and the tests hold what it writes against the schema.

## World and planet

Adapters in `terrain/adapters/`.

| Schema | File | Written by | Read by |
|---|---|---|---|
| [`project-v1`](world/project-v1.schema.json) | `.world.json`: the drawn source, its sphere, which shape is which continent or island, and optionally the finest detail of the drawn coast | `world_project.py` | the same |
| [`context-v4`](world/context-v4.schema.json) | the context of a world: coverage, pieces of water, widths, shore distance and exposure, with the hashes of its arrays | `world_context.py` (`spherical-geography-v5`) | `world_context_load.py` |
| [`geology-v3`](world/geology-v3.schema.json) | `.geology.json`: continents, provinces, landforms, sea areas, drawn ranges, rivers and lakes | `world_geology.py` | the same |
| [`wonders-v2`](world/wonders-v2.schema.json) | `.wonders.json`: wonders placed by hand, with kind, position, seed, size, age and fixed settings | `world_wonders.py` | the same |
| [`planet-build-v2`](world/planet-build-v2.schema.json) | the manifest of a planet build: settings, algorithms and the hash of every file | `planet_build.py` (`sphere-mesh-stream-power-v73`, `planet-climate-v14`, and `earth-patches-v3` for stitched relief) | `planet_load.py` |
| [`planet-region-v1`](world/planet-region-v1.schema.json) | the manifest of a regional window | `planet_region.py` (`planet-blended-tiles-v48`) | no command; it is for you and other programs |
| [`planet-features-v1`](world/planet-features-v1.schema.json) | the manifest of a planet's natural features | `planet_features.py` (`planet-features-v1`) | the same |

Rules that the schema of `geology-v3` cannot say are in `terrain/domain/`: one crest height for
each vertex of a range, vertices of a range at least 100 km apart, and no rivers that end on each
other in a loop.

## History

Adapters in `history/adapters/`.

| Schema | File | Written by | Read by |
|---|---|---|---|
| [`scenario-v1`](history/scenario-v1.schema.json) | `.scenario.json`, and `scenario.resolved.json` in a build: everything set by hand | you, `scenario_files.py` | `scenario_files.py` |
| [`build-v2`](history/build-v2.schema.json) | `manifest.json` of a history build: the planet build, the scenario, the seed, the algorithms and the hash of every file | `build_files.py` | the same |
| [`record-v1`](history/record-v1.schema.json) | a row of `entities.jsonl`, `events.jsonl` or `facts.jsonl` of a century | `record_files.py` | the same |
| [`fates-v1`](history/fates-v1.schema.json) | a row of a century's `fates.jsonl`: what became of an entry of the scenario | `record_files.py` | the same |
| [`player-v1`](history/player-v1.schema.json) | the files of a player version: manifest, rows, names, calendars and `accounts.jsonl` | `player_export.py` | the same, `last_version.py`, `overlays.py`, and terrain's `known_mask.py` for the map |
| [`campaign-v1`](history/campaign-v1.schema.json) | `campaign.json`, `forecast.jsonl`, `cards.jsonl` and `shown.jsonl` of a campaign | `campaign_files.py`; `shown.jsonl` by `journal_files.py` | the same |
| [`journal-v1`](history/journal-v1.schema.json) | `journal.toml` of a campaign, as its TOML is once parsed | you | `journal_files.py` |
| [`cards-v1`](history/cards-v1.schema.json) | a file of cards, the local events, as its TOML is once parsed | you; the tool's own are in `history/cards/` | `card_files.py` |

- Equal rows give equal bytes: a file of rows is in one canonical form and order.
- A player version does not say that it was made from a campaign. A hash of the campaign would
  tell the players of a change that is still to come.

## When a format changes

- Change the schema, the adapter, the example and the guide in one commit, and give a format that
  can no longer read the old files a new version. Do not add a loader for the old one.
- `geology-v3` and `wonders-v2` refer to `project-v1`, and `cards-v1` to `record-v1`, by `$id`.
  To validate a file, register all schemas locally; nothing is fetched.

What the files mean is in the [world guide](../docs/terrain-worlds.md), the
[context guide](../docs/world-context.md), the [planet guide](../docs/world-planet.md), the
[history guide](../docs/world-history.md) and the
[data model of a history](../docs/strategy/living-world/data-model.md). Recorded seeds follow the
[seed contract](../docs/terrain-seeds.md).
