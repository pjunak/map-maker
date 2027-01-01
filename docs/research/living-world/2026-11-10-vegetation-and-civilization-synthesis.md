# Vegetation and civilization: synthesis and proposed path — 2026-11-10

Closes the research programme opened by the [survey](2026-11-10-vegetation-and-civilization-survey.md).
Evidence: [land cover and tree instances](2026-11-10-land-cover-and-tree-instances.md),
[civilization on the planet mesh](2026-11-10-civilization-on-the-planet-mesh.md),
[regional units and local detail](2026-11-10-regional-units-and-local-detail.md).
Catalog entries: D34 and D35 in the [decision catalog](../../decisions/living-world.md).

**Update 2026-11-18:** the owner accepted the path. Proposals A and D became
[ADR-0157](../../adr/0157-a-generated-history-is-a-scenario-build-beside-the-planet.md), B
[ADR-0168](../../adr/0168-land-cover-is-a-derived-layer-of-continuous-fields.md), C
[ADR-0169](../../adr/0169-instances-stand-on-nested-world-fixed-cells.md), E
[ADR-0170](../../adr/0170-regional-units-have-world-fixed-identity-and-one-deciding-level.md) and F
[ADR-0171](../../adr/0171-overlays-labels-and-history-themes-above-the-map-themes.md); ADR-0158 to
ADR-0167 add the record, the scenario, time, persons, names, knowledge and play.
The work is planned in the [living-world plan](../../strategy/living-world/README.md).
What follows is kept as written.

Nothing here is adopted. The ADRs below are proposals for the owner to accept,
change or drop; none is written.

## What the prototypes showed

| Wanted | Result | Evidence |
|---|---|---|
| Vegetation type from far away | Works from saved fields; wetlands need finer relief | E1 |
| The same borders at every zoom | Exact within a level; redrawn within about a mesh spacing between levels | E2 |
| Repeatable trees, none stored | Exact in overlapping windows; coarser zooms show exact subsets; 200,000 trees a second | E4 |
| Population and towns | Deterministic, seconds per run; density follows the world; rank is fragile | E5, E6 |
| Roads | A complete local net with small detours; no trunk roads yet | E7 |
| Kingdoms and borders | Pins hold; rivers become spines; divides need a cost; one more level for kingdoms | E8 |
| Peoples as input | Six or seven numbers move the map; arrival order decides who holds what | E8 |
| Villages and their roads | Identical in overlapping and nested windows; 94–97 % of the planet's people | E9 |
| Bridges, riverside sites | Not stable: they need rivers with an identity | E3, E9 |
| Fields, town footprint | Drawn; mechanism sound, style crude | E10, E11 |

## Rules the measurements give

1. **Build units from the world, never from a window.** World-fixed cells,
   hashes of the cell and seed, and planet fields repeat exactly. Anything read
   from a window's rasters did not: a quarter of villages moved between
   overlapping windows.
2. **Decide each kind of unit at one level.** Cover borders and rivers are
   redrawn at every level. Villages belong to the province level, parcels and
   footprints to the local level; finer levels only draw them.
3. **Thin and order with separate hashes,** and correct density for the cube
   cell's size, or density drifts by up to 30 %.
4. **Keep what is larger than a mesh cell on the planet:** density, cities,
   states. Define towns in kilometres, not mesh rings, so small changes do not
   move them. They still differ between meshes: a scenario belongs to one
   planet build.
5. **Treat generated rank as a suggestion.** Which town leads changes with any
   detail. Homelands, capitals and towns that matter are pins.
6. **Calibrations are declared,** as the planet's 800 mm of rain is: farm
   density, and the years of settlement that set how full the world is.
7. **Rivers are roads for states, ridges are walls.** Borders need a cost on
   divides.

## Proposed architecture

A one-way chain. Each stage is a function of the stages before it, the authored
inputs and its own stage seed.

1. **Land cover** (planet and regional): continuous fields with classes on top.
   Replaces the display-only `vegetation()` as the single source for atlas
   colour, symbols and instances.
2. **Instances**: nested world-fixed cells with hashed points; trees, symbols
   and later rocks or houses are streams of the same generator.
3. **Civilization build**: a separate derived build keyed on the planet build
   hash, a peoples document with pins, settings and algorithm id. Holds density
   per people, routes, realms and a gazetteer of towns with size, age and kind
   ([prototype](2026-11-10-settlement-gazetteer.md)). Realms and the relations
   between them are settled before the towns ([realms first](2026-11-10-realms-first.md)).
   Strongholds stand on the ways an enemy would take, and their sites are
   stored ([sites for defence](2026-11-11-sites-for-defence.md)). A chronicle of
   kingdoms and events is derived from the maps of every century
   ([wars and unions](2026-11-11-wars-and-unions.md)). People are set back by a
   seeded schedule of troubles, kingdoms can fall into chaos and towns carry
   what happened to them ([troubles and falls](2026-11-11-troubles-and-falls.md)).
   Towns regrow, have a fortune of their own and resettle deserted sites
   ([towns that recover](2026-11-11-towns-that-recover.md)), and a capital keeps what real
   capitals kept when the court leaves ([former capitals](2026-11-11-former-capitals.md))
   and stays while it lies in its kingdom ([steadier courts](2026-11-11-steadier-courts.md)).
   Every kingdom has a ruling house that falls of itself and may move the
   court ([ruling houses](2026-11-11-ruling-houses.md)); an overlord keeps his clients
   while his house stands ([house falls](2026-11-11-house-falls.md)), and armies and
   raiders plunder towns ([costly wars](2026-11-11-costly-wars.md)); a raid follows a way
   and a stronghold may stop it ([raids and strongholds](2026-11-11-raids-and-strongholds.md));
   the stronghold stands where the ground helps ([sited strongholds](2026-11-12-sited-strongholds.md)),
   and on local ground goes to the water and takes the height over it
   ([strongholds on local ground](2026-11-12-strongholds-on-local-ground.md));
   at a landing it stands at the shore with its port
   ([strongholds at the shore](2026-11-12-strongholds-at-the-shore.md)),
   and land and shore are read from the regional coast test
   ([the shore of local maps](2026-11-12-the-shore-of-local-maps.md));
   behind a pass it stands in the valley below
   ([strongholds below the pass](2026-11-12-strongholds-below-the-pass.md)),
   and a divide is a barrier only where it is a pass
   ([divides that are passes](2026-11-12-divides-that-are-passes.md)),
   and a raid seldom takes the capital
   ([capitals and plunder](2026-11-13-capitals-and-plunder.md)),
   while a conqueror moves into the town he took
   ([a conqueror moves in](2026-11-13-a-conqueror-moves-in.md));
   small states stand in regions disposed to division, in leagues
   ([small states and pacts](2026-11-13-small-states-and-pacts.md));
   a raid needs strength and a league keeps peace within
   ([raids in a divided world](2026-11-13-raids-in-a-divided-world.md));
   a faith of self-rule divides its land, from one editable document
   ([faith and division](2026-11-13-faith-and-division.md));
   situations can be set directly in that document
   ([frontiers of faith and authored situations](2026-11-13-frontiers-of-faith-and-authored-situations.md));
   a unification merges its kingdoms into one
   ([kingdoms that merge](2026-11-13-kingdoms-that-merge.md));
   an overlord absorbs long-held clients within reach of his court
   ([annexation with a reach](2026-11-14-annexation-with-a-reach.md));
   a province far from the court may rise and break away
   ([provinces that break away](2026-11-18-provinces-that-break-away.md));
   a client may rise against its overlord, and strength decides
   ([clients that rise](2026-11-18-clients-that-rise.md));
   a kingdom yields to a crown with twice its people without a sack
   ([kingdoms that yield](2026-11-18-kingdoms-that-yield.md));
   land is disposed to division where river towns stand thick, not by
   a faith ([self-rule untied from faith](2026-11-18-self-rule-by-river-towns.md)).
   Marked as a hypothesis.
4. **Land use**: clearance from the people each place holds, feeding back into
   cover once. No feedback into climate or erosion.
5. **Regional units**: villages (quadtree), road links, parcels, footprints,
   decided at their level and drawn at any finer one.
6. **Overlays**: lines, points and labels above any theme; a political theme;
   layer toggles. Every result is its own layer; politics is stored as the
   kingdom of every place and drawn as fill, borders, empires and relations
   ([layers tested](2026-11-11-troubles-and-falls.md#6-layers)).

## The peoples document

Keep, per people: name and colour; comfortable summer temperature and moisture
ranges; yields for farming, herding and forest living; travel pace and costs
for forest, marsh and desert; growth; town share; homelands. Add seafaring
range, the smallest market and its reach, the ranges of trade, the reach of a
kingdom, the weight that makes an overlord and the discount on trade across a
border.
Drop steep-ground tolerance, fishing, irrigation and river cost until a
regional use needs them. Pins: homelands, towns, capitals and territories as
areas (lists of provinces), not lines. Relations between peoples are one
authored matrix.

## Proposed ADRs

| Proposal | Decision to take |
|---|---|
| A | Generated civilization is a scenario from authored peoples and pins: a separate derived build, marked as a hypothesis, with rank offered as suggestions |
| B | Land cover is a derived layer of continuous fields with classes on top; the display vegetation reads it |
| C | Instances stand on nested world-fixed cells; a level's instances follow that level's cover |
| D | The civilization build: capacity, growth in time, a stored gazetteer of towns with size, age, kind and realm, routes; declared calibrations |
| E | Regional units have world-fixed identity and one deciding level; relief and rivers are sampled as world functions |
| F | Overlays, labels and a political theme above the registered themes |

## Shippable slices, in order

1. **Cover layer and class theme.** `vegetation()` moved into the pipeline as a
   pure function; a land-cover theme on the planet and regional maps; the
   unused `biome` field retired. Gate: nested maps keep their tone (ADR-0120).
2. **World-fixed symbols and trees.** Parchment symbols on instance points;
   single trees in local windows. Gate: overlap identity and density tests.
3. **Overlays and labels.** Needed by everything after it.
4. **Peoples document, planet growth, political theme.** Gate: pins honoured
   and local, runs repeat, and the gazetteer is stored with the build: a small
   change of settings moves most seats ([measured](2026-11-10-settlement-gazetteer.md)), so
   accepted towns and seats are saved as pins. Kingdoms hold under a local
   change of people and through the history, and a relation pin changes only
   its surroundings ([realms first](2026-11-10-realms-first.md)).
5. **Land-use colour.** Clearance tints on the atlas. Gate: nested tone.
6. **Villages and road links.** Gate: the E9 identity tests in the test suite.
7. **Rivers with identity, then bridges, least-cost road geometry, parcels and
   footprints.** The river work belongs to M6.

Slices 1 and 2 need no decision about civilization and improve today's maps.

## Open questions for the owner

Each was tried in its variants afterwards; the
[measurements](2026-11-10-living-world-open-decisions.md) give the pros, cons and limits.

- **How full is the world?** Earth in 1300 corresponds to about 1,800 years of
  settlement here; 3,000 years gives 780 million people. Recommended: a target
  population and an age, with fast spread and slow growth, since years alone
  only move a frontier.
- **How many levels of state?** Empires from metropolises, kingdoms from
  cities, provinces below; the prototype has only the first. Recommended:
  three, nested bottom-up, sized by two distances, with seats from a
  competition for rule ([town information](2026-11-10-settlement-gazetteer.md)).
  Tried since: kingdoms placed before the towns, seats a reach apart on the
  best sites, empires as an overlord with its clients, and the capital as the
  largest town well inside ([realms first](2026-11-10-realms-first.md)); recommended over
  the competition.
- **Should a level's trees follow that level's cover,** as measured, or should
  every level use the local level's border where it exists? Recommended: its
  own; single trees are always local.
- **Seafaring:** without it, islands stay empty and peoples never cross seas.
  Recommended: a crossing range per people, for settlers, lanes and ports.

## Other improvements recorded

Travel-time maps from the road cost model; a night-lights globe from population;
name suggestions per people; a resource layer for mines and trade; navigable
rivers, sea lanes and ports; animal ranges from the same habitat curves; an
epoch slider with ruins and old borders; monthly climate and seasonal views;
vector exports with a hex overlay.

## Limits of the programme

- One world, one or two sites per experiment, prototype constants throughout.
- Population spread was compared with Earth only by world total; no gridded
  reference could be fetched.
- No product code, schema or test was written.
