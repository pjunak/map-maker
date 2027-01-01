# Decisions: The retired local generator

Until 2026-11-24 Map Maker also had a generator for one continent at a time. It composed a flat
height raster from a closed SVG coast, settings and drawn instructions (ridges, valleys, height
points, brush strokes), with its own Terrain tab, project files, regional sampling and water
budget. [ADR-0179](../adr/0179-retire-the-local-composed-generator.md) removed it: 77 modules and
about 17,000 lines. The planet path ([ADR-0085](../adr/0085-generate-planet-relief-on-a-sphere-mesh.md))
replaces it.

**What moved to the planet:** drawn ranges, rivers and lakes, moving a province's points, the
memory check, and the authored sea floor ([authoring](authoring.md)).

**What was given up:** flat maps without a planet, look settings (height ceiling, roughness,
coastal rise), brush strokes and single height points, drainage overlays and the water-budget
forecast. Nothing on the planet needs them today.

**To read the old text:**

~~~text
git show fb2f2b5:docs/research/decision-catalog.md           # D03 to D10 in full
git show fb2f2b5:docs/research/terrain-method-decisions.md   # T01 to T18 in full
~~~

## Why it failed

It drew features first and looked for drainage afterwards. Eighteen trials (T01 to T18) improved
one measure at a time, and each time rivers still climbed somewhere between the drawn points and
the delivered raster. The planet erodes the ground instead, and its water runs on the same mesh
that holds the heights.

## Methods, and what they still teach

| Number | Method | What holds now |
|---|---|---|
| D03 | Noise fixed to world coordinates | Still used, so a place looks the same in every window. Noise and a province's age are not geological history. |
| D04 | A drawn line owns its heights | Still the rule: a drawn range keeps its own summits and passes. |
| D05 | Smooth surfaces fitted through constraints (RBF, Poisson, ANUDEM) | Never compared. Erosion makes the surface now. |
| D06 | Priority-Flood for hollows | Used everywhere. Filled plains fall at least 1e-4 towards their outlet, and a filled hollow drains along the flood's path; steepest descent on a fill cut straight trenches. A filled level is neither ground nor a lake. Leaving fills out of erosion removed mountain valleys ([report](../research/regional-maps/2026-10-12-straight-display-lines.md)). |
| D07 | Better flow directions, stream order, channel density | They count water; they do not make valleys. Never raise a score by hiding channels. |
| D08 | Paths and ground solved together on a small mesh | One patch that passes is not a solver for a world. |
| D09 | How heights are delivered: bilinear cells, triangles, splines | Solver and map must share one surface. The planet is linear in the triangles of its mesh. |
| D10 | GRASS and Whitebox | References to compare with, not parts of the program. Check their licences before shipping anything. |

## Trials, and what they still teach

| Number | Trial | Result and lesson |
|---|---|---|
| T01 | Flow signals in place of valley shoulders | A strong flow signal is not a connected valley. |
| T02 | Stream order or fewer channels as the main fix | Widths broke downstream. Fewer lines are not better ground. |
| T03<a id="t03---preserve-parent-means-with-bilinear-bubble-detail"></a> | Detail that keeps each parent cell's mean | Means held, yet drawn heights moved by up to 29 m and eight channels got worse. A right mean does not protect a point or a river. |
| T04 | Erode on a grid, deliver bilinearly | Diagonal channels rose 37.5–45.5 m inside 625 m cells. Ground eroded on one surface must not be read on another. |
| T05 | Triangles split along the flow | All 1,030 routes ran clean, but the grid's eight directions stayed visible. The planet's irregular mesh has none. |
| T06 | Deform paths and ground together | All 22 cases still needed filling; 17 cut deeper than 30 m. |
| T07 | Fit a falling network into a fixed raster | A falling line is not a valley: none of four heads reached its mouth, with 16–19 sinks. |
| T08 | Add rules for the banks | 255 of 273 cross-sections still climbed inwards. Rules at points do not hold the ground between them. |
| T09 | Build connected valleys, then make a raster | 4 of 4 rivers worked locally, 3 at 250 m, none at 500 m and coarser. |
| T10 | Move the generated guide around a fixed height | Moving it 800 m solved the conflict. Move what was generated, never what was drawn. |
| T11 | Build heads and mouths as well | Right locally; the raster still failed 217 of 575 sections. |
| T12 | Tighter limits inside cells | The worst rise fell from 54 to 0.3 m, yet 214 sections failed. Correct nodes do not make correct cells. |
| T13 | Smoother curves between nodes | Failures fell from 238 to 25, but the surface overshot by 5.2 m and lost all four outlets. |
| T14 | Each drawn continent as its own terrain | A border between continents is not a coast. Join connected land first and keep straits open. |
| T15 | Fade each province inwards | Between provinces of 250 and 2,200 m the background of 4,000 m came through (1,225 m). Neighbours must share their weights. |
| T16 | The nearest line owns the ground | Crests drawn at 2,800, 1,400 and 2,400 m came out at 2,482, 1,429 and 2,173 m. Nearness alone does not decide. |
| T17 | Average ridge heights, smooth each line alone | Crests moved by up to 245 m, and a branch parted from its ridge by 75 km. |
| T18 | Bounds from the nearest four support points | They jumped 16 km within 2 mm of ground. Weighted means of valid bounds stay continuous. |
