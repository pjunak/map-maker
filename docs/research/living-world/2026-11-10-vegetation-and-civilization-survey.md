# Vegetation and civilization generation: survey — 2026-11-10

Opens the land-cover and civilization research track. Catalog entries: D24, D28,
D34 and D35 in the [decision catalog](../../decisions/living-world.md). First measurements:
[land cover and tree instances](2026-11-10-land-cover-and-tree-instances.md).

## Question

Can the world generator add vegetation and civilization, and what is realistic?

- **Vegetation.** From far away only the type matters (forest, plains, bog). At
  middle zooms a tree is a dot or an icon, and only the borders must hold. In
  local views every tree must stand where it stood before, without billions of
  trees ever being generated or stored.
- **Civilization.** Routes, bridges, villages, fields, cities, fortresses,
  cathedrals, capitals, kingdoms and borders. They follow the generated world
  and change its vegetation in turn. The user may define the sentient peoples,
  with preferences and statistics, as input.

Owner decisions on 2026-11-10: civilization grows over a few coarse epochs,
neither placed in one pass nor narrated as history; the user may pin capitals,
homelands, borders and roads, and the generator fills in the rest; the first
version has one medieval-fantasy level of technology; at the closest zoom a
settlement is a footprint with walls, main streets and landmarks, not houses.

## What the planet already provides

Code at ff84a9f; reference build `planet-3200k-v32` (3.2 million nodes, 11.9 km
spacing, 6,000 km radius).

- **Per node, saved in `planet.npz`:** elevation, land, coast distance, flow
  receiver, contributing area, discharge, lakes, sediment basin depth, flood
  basalt, ice, and the provisional climate (`planet-climate-v7`): mean, warm- and
  cold-season temperature, annual and half-year precipitation, potential
  evapotranspiration, runoff, wind, continentality, 14 biome labels and 32
  Köppen classes. There is no soil, no resource layer, and no slope or terrain
  position on the mesh.
- **Vegetation exists only as display code.** `vegetation()` in
  `adapters/planet_natural.py` gives continuous cover, forest and wetland per
  pixel when a map is drawn. Nothing is saved or classed, and the `biome` field
  is never drawn. Parchment tree symbols are placed with a sequential random
  stream, so they are not tied to the ground.
- **Regional levels** have meshes of 5 km, 1 km and 200 m. Tiles store elevation
  only; climate, rivers, slope and terrain position are worked out per window.
  The smallest window is 2 km in radius, about 4 m per pixel at 1,024 pixels, so
  single trees can already be drawn.
- **Reusable parts:** world-fixed cubed-sphere cells with hashes of the cell and
  the seed (`pipeline/planet_grid.py`, ADR-0112); Dijkstra kernels that label
  each node with its nearest source and accept a cost per directed edge
  (`pipeline/planet_kernels.py`); the wonders document as the model for an
  authored overlay with seeded, scored suggestions (ADR-0097, ADR-0099).
- **Missing for civilization:** map labels, vector overlays above a theme, layer
  toggles, least-cost paths with their route (the kernels return distances
  only), and any authored input for peoples.

## Vegetation: what is known to work

**Type from climate.** Classifying temperature and moisture into biomes is
standard: Whittaker's temperature–precipitation chart, Holdridge life zones and
Köppen classes. [WorldEngine](https://github.com/Mindwerks/worldengine) uses
Holdridge on generated climate; [Undiscovered Worlds](https://github.com/JonathanCRH/Undiscovered_Worlds)
and [Frozen Fractal's climate notes](https://frozenfractal.com/blog/2023/12/29/around-the-world-9-climates/)
describe wind-carried moisture on a sphere much like `planet-climate-v7`. The
planet already has every input these need.

**Wetlands and river forest from terrain.** Height above the nearest drainage
(Rennó et al. 2008, [doi:10.1016/j.rse.2008.03.018](https://doi.org/10.1016/j.rse.2008.03.018))
marks floodplains from a flow network alone. Flat, cool, humid ground gives
peat. Both need relief finer than the planet mesh to find small wetlands.

**Positions without storage.** Three methods are established:

- A hashed point per fixed cell, kept where a second hash is below the density.
  Trivially repeatable; spacing is only weakly even.
- Wang tiles of precomputed even points ([Cohen et al. 2003](https://graphics.uni-konstanz.de/publikationen/Cohen2003WangTilesImage/Cohen2003WangTilesImage.pdf))
  and recursive Wang tiles ([Kopf et al. 2006](https://johanneskopf.de/publications/blue_noise)),
  whose points are progressive: zooming in adds points between those already
  shown. They tile a plane, not a sphere.
- Per-class spacing so that each species and their union are evenly spread
  (Wei 2010, multi-class blue noise).

Guerrilla's [placement system for Horizon Zero Dawn](https://www.guerrilla-games.com/media/News/Files/GDC2017_VanMuijden_GPUBasedProceduralPlacementInHorizonZeroDawn.pdf)
is the production precedent: everything is placed from painted density maps,
deterministically and locally, and nothing is stored per plant.

**Simulation.** Plant-competition models (Deussen et al. 1998,
[doi:10.1145/280814.280898](https://doi.org/10.1145/280814.280898);
[Gain et al. 2017](https://people.cs.uct.ac.za/~Jgain/wp-content/papercite-data/pdf/gain2017.pdf);
[Kapp et al. 2020](https://perso.liris.cnrs.fr/egalin/Articles/2020-ecolearn.pdf);
[Makowski et al. 2019](https://wp.faculty.wmi.amu.edu.pl/papers/Makowski.etal-2019-Synthetic-Silviculture.pdf))
add realistic clumps, gaps and succession. On a flat map they mostly buy the
clumping, which a low-frequency density field also gives.
[Cordonnier et al. 2017](https://cs.purdue.edu/homes/bbenes/papers/Cordonnier17ToG.pdf)
couple vegetation with erosion; that is the one to revisit if vegetation should
ever shape relief.

## Civilization: what is known to work

**Settlement sites.** Generators and archaeological site models score the same
things: fresh water, farmland within an hour's walk, confluences, fords, river
mouths, sheltered coast, dry ground, defensible height. Sites are taken from the
best score down with a minimum spacing, large places first, which gives a
central-place hierarchy. [Azgaar's Fantasy Map Generator](https://github.com/Azgaar/Fantasy-Map-Generator/wiki/Culture-types)
is the best-documented complete pipeline; Martin O'Leary's
[fantasy maps](https://mewo2.com/notes/terrain) score river flux and distance to
other cities. Greedy placement by score looks too regular unless strong sites
override the spacing.

**Local layouts.** Emilien et al. 2012
([paper](https://perso.liris.cnrs.fr/egalin/Articles/2012-villages.pdf)) grow
villages on real terrain from interest functions, then roads, parcels and
buildings. [Watabou's city generator](https://github.com/watabou/TownGeneratorOS)
builds walled towns from Voronoi wards. Tensor-field streets
([Chen et al. 2008](https://web.engr.oregonstate.edu/~zhange/images/street_sig08.pdf))
and parcel splitting ([Vanegas et al. 2012](https://www.cs.purdue.edu/cgvlab/papers/aliaga/eg2012.pdf))
cover larger cities.

**Routes.** Roads are least-cost paths over a cost that depends on the direction
of travel: slope, river crossings, forest, marsh
([Galin et al. 2010](https://perso.liris.cnrs.fr/egalin/Articles/2010-roads.pdf)).
A hierarchy joins cities first and prunes redundant links
([Galin et al. 2011](https://www.cs.purdue.edu/homes/bbenes/papers/Galin11CGF.pdf)).
Tobler's hiking function (NCGIA Technical Report 93-1, 1993) gives walking speed
by slope: about 5 km/h on the flat, fastest slightly downhill. Trunk roads appear
when used paths become cheaper to follow
([Helbing et al. 1997](https://arxiv.org/abs/cond-mat/9805158)). Bridges and
fords follow from the crossing cost. [ORBIS](https://orbis.stanford.edu), the
Stanford model of Roman travel, is a reference for a real pre-modern network.

**Borders.** States grow from capitals by cost distance; rivers and ridges
become borders because crossing them costs more (Azgaar, O'Leary). This is one
static partition. Simulated history adds exclaves, ruins and borders that
ignore geography; [Turchin et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC3799307)
show that a small grid model of competing states can place large empires
plausibly. Full narrated history, as in Dwarf Fortress, is sensitive to its seed
and hard to steer.

**Land use.** People clear land in proportion to their number: farmland nearest
the settlement, then pasture, managed wood and wild land (von Thünen's rings).
Two global reconstructions give calibration: HYDE 3.2
([Klein Goldewijk et al. 2017](https://essd.copernicus.org/articles/9/927/2017/))
puts cropland at 2.2 % and grazing land at 5.1 % of land outside Antarctica in
1700, and KK10 ([Kaplan et al. 2011](https://doi.pangaea.de/10.1594/PANGAEA.871369))
derives clearance from population and is generally higher.

**Peoples as input.** Azgaar's culture types (nomadic, highland, naval, river,
hunting) carry a cost table per biome and for rivers and coasts, divided by an
expansion factor. Dwarf Fortress defines each civilization's biomes and values
in data files. Both show that a short list of habitat and movement numbers per
people is enough to change the map.

## What is realistic

| Feature | Expectation | Main limit |
|---|---|---|
| Vegetation type at far zoom | Solid | Annual-mean climate; no soil |
| The same borders at every zoom | Holds within a level | Each level redraws the edge on its own relief, within about a mesh spacing |
| Repeatable trees, nothing stored | Solid | Natural clumping needs tuning |
| Population, cities, towns | Good with tuning | Plausible spacing and sizes, no reasons beyond geography |
| Main roads, passes, crossings | Good | Bridges are only as stable as drawn rivers |
| Kingdoms and borders | Good | Growth gives old cores and exclaves, not wars |
| Villages, minor roads, fields | Achievable | Identical results in overlapping windows |
| Fortresses, cathedrals, ports | Plausible by rule | No validated model; mines need a resource layer |
| Town footprints | Good for small towns | Large cities need tuning |
| Peoples with statistics | Feasible | Keep only numbers that visibly change the map |
| Names, history, relations, monuments | Stay authored | Suggestions at most |
| People reshaping terrain | Cosmetic, local | No feedback into erosion or climate |

## Consequences for the design

1. **One-way chain.** Potential land cover, then civilization on the planet
   mesh, then land cover with clearance, then regional detail. Clearance does not
   change climate or erosion; that is a stated limit.
2. **Land cover must be a function of world position.** Classes are thresholds
   over continuous fields, as the plan already requires (D24): bog, plain, tundra
   and field stay separate layers.
3. **The planet carries what is larger than its cells:** population density,
   cities and towns, trunk roads, states. A 12 km cell holds several villages, so
   villages, minor roads, bridges, parcels and footprints are regional.
4. **Regional features need a world-fixed identity and bounded support,** so any
   window that touches one computes the same one. They cannot be computed per
   window, as rivers are.
5. **Civilization is a separate derived build,** keyed on the planet build and
   an authored peoples document with pins, like the wonder pass. It is a
   generated scenario, marked as a hypothesis, and never part of the planet build.
6. **Display needs overlays:** lines, points and labels above any theme, a
   political theme, and layer toggles.

## Programme

Prototypes are scratch scripts under `artifacts/research-notes/living-world/`,
not tracked. Each batch gets a dated report.

| Batch | Experiments |
|---|---|
| Flora | E1 cover fields and classes on the mesh; E2 cover across pixel sizes and levels; E3 rivers across pixel sizes; E4 tree instances on nested cells |
| Planet civilization | E5 carrying capacity and land use; E6 staged growth; E7 roads; E8 states, pins and sample peoples |
| Regional and local | E9 regional units in overlapping windows; E10 land-use colour and parcels; E11 town footprints and landmark sites |

E9 decides whether regional civilization is feasible as designed.

## Other improvements recorded

Travel-time maps from the road cost model; a night-lights globe from population;
name suggestions per people and map labels; a resource layer for mines and
trade; navigable rivers, sea lanes and ports; animal ranges from the same habitat
curves as peoples; an epoch slider; monthly climate and seasonal views; vector
exports with a hex overlay for tabletop use.

## Limits

- Sources were found by web search on 2026-11-10. The Azgaar algorithms are
  described from its wiki, not read in its source. Demographic rules of thumb
  (town spacing, urban share, farmland per person) were not verified and are not
  used here; HYDE grids will calibrate population instead.
- Biome-area tables for Earth could not be retrieved; see the measurement report
  for what was compared.
