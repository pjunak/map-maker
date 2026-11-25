# Examples

Examples are small, public, reproducible projects intended for learning,
documentation, integration tests, and performance comparisons.

Do not copy private campaign maps here. Every generated example artifact must be
rebuildable, and large outputs should remain outside Git.

## World

[`world/four-shores.world.json`](world/four-shores.world.json) embeds the
synthetic [`world/coastlines.svg`](world/coastlines.svg): four invented continents,
touching mainlands, owned islands, an inland hole, excluded furniture and a
periodic seam-crossing island. The source is purpose-built for this repository
and contains no campaign geography. Use **Save As** for your working copy.

```powershell
map-maker terrain gui --world examples/world/four-shores.world.json
map-maker world inspect examples/world/four-shores.world.json
```

The explicit full-sphere frame is (10, 10)..(370, 190), central meridian 0°,
radius 6,500 km. Its SVG display size intentionally differs from source units.
The [world guide](../docs/terrain-worlds.md) explains importing the raw SVG,
confirming ownership/frame. Use **Geographic context → Generate context** or the
[context command](../docs/world-context.md) to inspect this example's spherical
coverage, connected exterior water, inland hole and seam-island support.

The separate [`four-shores.geology.json`](world/four-shores.geology.json)
recipe (version 3) adds invented stable-interior defaults, a cross-continent active
belt and an explicit seam-crossing rift; its sea is automatic and it draws no ranges,
rivers or lakes. Open it with **World → Geology → Open a recipe…**
or inspect with `map-maker world inspect-geology examples/world/four-shores.geology.json`.
The [geology guide](../docs/world-geology.md) explains priorities and age/duration
semantics. It does not run erosion or change the source coastlines.

The separate [`four-shores.wonders.json`](world/four-shores.wonders.json) places
four invented wonders by hand: a titan volcano, an aged impact crater, a great
chasm and a tepui. Open it with **World → Wonders → Open wonders…**, or pass it to
`map-maker world planet examples/world/four-shores.world.json --wonders examples/world/four-shores.wonders.json --output artifacts/four-shores-wonders`.
The [wonder guide](../docs/wonders.md) explains each kind.

The separate [`four-shores.bathy.json`](world/four-shores.bathy.json) selects
Water 1 with an illustrative 100 km / 200 m shelf, 200 km slope and 4,000 m basin,
at 90 latitude rows. Open it with **World → Ocean floor → Open the ocean-floor editor… → Open inputs…** after
matching context is available, or run
`map-maker world bathymetry examples/world/four-shores.bathy.json --output artifacts/four-shores-ocean`.
See the [bathymetry guide](../docs/world-bathymetry.md) for numerical limits and
reopening/export commands. The profile is a scenario, not calibrated geology.
