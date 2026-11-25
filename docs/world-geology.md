# Authored world geology

The World workspace's **Geology** step holds the pre-generation instructions
for a world. It resolves continent defaults and explicit provinces into
inspectable land coverage. The planet turns each region's setting, ages and
landform into soft height targets and rock hardness ([planet guide](world-planet.md)).
These are procedural generation instructions, not reconstructed Earth history.

The step is optional: without a recipe, mountain ranges are placed automatically.
Wonders are not geology: they are placed in their own step and file
([wonder guide](wonders.md)).

## Try it

1. Open a saved world, or import one and assign its continents.
2. Open the **Geology** step and click **Create a geology recipe** (or **Open a
   recipe…**). The step's map replaces the world map while it is open.
3. Select a continent default. Choose its **Geological setting**; the line below it
   says what the setting means, and the key under **Regions** gives its map
   colour. **Automatic** leaves the region to the generator. **Crust age** and
   **Time since uplift** are in million years; blank means unknown. Crust older
   than 1,000 million years erodes more slowly, and older uplift leaves lower,
   smoother ranges. **Apply changes** validates the complete coverage.
   Under **Exact landform (optional)**, choose plain, hills, plateau or mountains
   to set heights directly instead of the setting's usual ones. **Use starting
   values** fills editable base height, relief and transition. **Use background
   terrain** leaves this region to the setting.
4. Choose **Draw province**, click at least three corners, enter a name and
   priority, then **Apply changes** or press Enter on the map.
   Backspace removes the last corner; Escape or **Revert** discards the draft.
   A selected province shows its corners as small squares, and its outline can be
   edited on the map:

   - drag a corner to move it; the outline follows the pointer, and the coverage
     is worked out again when you let go;
   - click on an edge (within a few pixels, away from the corners) to add a corner
     there, and keep the button down to drag it at once;
   - point at a corner, or click one, and press Delete to remove it. An outline
     keeps at least three corners.

   Corners drawn again across the map's left/right edge edit the same corner. An
   edit that would make an invalid province (a corner outside the world, two
   corners in one place, a crossed outline) is undone and the status line says
   why. Each edit is one **Undo** step. While a draft is open, or the region's
   form has edits not yet applied, the corners cannot be edited: apply or revert
   first. Delete acts only when the map has the keyboard, never in a text field.
5. Draw rivers (see [Drawing rivers in the app](#drawing-rivers-in-the-app)) with
   **New river**: click from the source to the mouth.
6. Shape the sea floor (see [Seas](#seas)): select **Ocean default** in the list, or
   click water no sea part claims, and choose its sea setting; or give a province a
   **Sea part**. **Preview sea floor** shows the resulting depths in a few seconds.
7. Review **Geology coverage** colours, effective land area and numeric hover.
   Use **Source** or an available geographic context layer as the background.
   **Look** selects the direction for exposure/support backgrounds. The
   Geographic context page owns their numeric scales and geographic limitations.
8. **Save** a separate **`.geology.json`** recipe. **Open…** restores one against
   the currently open world.
9. **Next** goes to the Generate step, which uses the recipe as it stands in this
   step, saved or not. An edit that is not applied yet stops generation with a
   message rather than being left out. **Remove geology** goes back to automatic
   ranges.

Editing the world after making geology (renaming it, changing its radius or
frame, or reassigning shapes) does not lose the recipe: when you return to the
Geology step it follows the edited world. Continent defaults stay with their
continents, new continents start Automatic, and provinces stay where they were
drawn on the map. Save the recipe again to keep that version; the file
on disk still names the world it was saved with. A recipe drawn on another source
map is closed when that map is imported.

To use the synthetic example, open
[`four-shores.world.json`](../examples/world/four-shores.world.json), choose
**Geology → Open a recipe…**, and open
[`four-shores.geology.json`](../examples/world/four-shores.geology.json).
Use Save As for experiments. It has an active belt crossing two continent labels
and a rift crossing the longitude seam; its old-crust/young-rejuvenation values
are invented examples, not defaults for another world.

```powershell
map-maker terrain gui --world examples/world/four-shores.world.json
map-maker world inspect-geology examples/world/four-shores.geology.json
```

Use the tree or click the map to select a region or a river. Drawing an outline or a
river takes every click, and a press on the selected shape's corner (within 6 pixels)
or edge (within 5) edits it. Otherwise a click within 6 pixels of a drawn river's line
selects the nearest river; else it selects what governs that point after priority: on
land the province whose land coverage holds it, else its continent default; on water
the province whose sea part holds it, else the ocean default. **Redraw outline**
replaces the selected province's boundary, or the selected river's points, after
validation; **Delete** removes it. Defaults cannot be
deleted, and continent names/ownership are edited in the Source map step.
Twenty accepted edits are retained for Undo/Redo during a session. Apply or revert
an unfinished edit before changing selection or using history. Zoom and pan move
the view, not the authored geometry. There is no output sculpting.

## Try a complete landform example

Open [landform-world.world.json](../examples/world/landform-world.world.json),
then load [landform-world.geology.json](../examples/world/landform-world.geology.json)
in the **Geology** step. It contains two contiguous continent labels, plain defaults,
a western mountain belt, an eastern plateau and a higher-priority lowland inside
the plateau. The geometry is deliberately simple so its guidance can be inspected.

```powershell
map-maker world planet examples/world/landform-world.world.json --geology examples/world/landform-world.geology.json --output artifacts/landform-demo
```

The command builds the planet with the recipe's landforms as soft height targets.
Choose a fresh output folder for each build. The coastline is the same with or
without the optional recipe.

## Values and overlap rules

- `setting`: unspecified, stable-interior, active-belt, rift, volcanic, or
  sedimentary-basin. These categorical hypotheses carry no implicit physical coefficients.
- `crust_age_ma`: optional age of the crust, in million years before the common present.
- `rejuvenation_age_ma`: optional time since uplift/rejuvenation, in the same units.
- `evolution_duration_ma`: optional requested simulation duration ending at that
  common present. It is not a crust age, an instruction to run a solver now, or
  permission to advance a refined region beyond its parent present.

Each age/duration value is finite and in 0–1,000,000 Ma, or null/blank. This broad
admission bound is not geological calibration. Zero is distinct from unknown.
The fields are independent: old crust may carry recent rejuvenation. No
age-to-erodibility conversion, lithology or epoch schedule is inferred.
Explicit `landform` controls are a character (plain, hills, plateau or mountains),
nonnegative base height and relief in metres, and a positive transition length in
kilometres. These are artistic physical-unit controls, not geological coefficients,
and the planet reads all of them. Version 3 removed the landform's feature size and
direction, which the planet never read: a range's direction is drawn as a range.
Selecting a setting or changing an age never creates landform guidance automatically.

Each continent has one complete default profile. A province overrides that
**entire profile**, including unspecified settings, blank ages and background-only
landforms. Higher
integer priority wins (0–100). Equal-priority provinces that compete for the
same effective land are rejected with their names. Boundary-only contact is
allowed; exact shared-edge inspection uses stable IDs. A higher-priority
province may mask a lower-priority conflict; removing that mask must resolve
without ambiguity or the deletion is rejected. Overlap over water is harmless
unless both provinces have sea parts (see [Seas](#seas)).

Province boundaries are independent of continent labels. Authored footprints
can include water, but only their intersection with prepared land receives
geology. A fully masked or ocean-only province is retained and reports zero
square kilometres; it is not silently deleted. The resolved regions cover all
prepared land exactly once, including existing source preparation adjustments.
Areas use the declared custom sphere, not pixel counts.

## Coordinates and limits

A province is a simple source-linear polygon with 3–256 distinct vertices,
without a repeated closing point or holes. Each edge, including closure, spans
at most half a world width in longitude; use intermediate vertices for longer
boundaries. The first vertex is inside the declared longitude frame. Subsequent
x coordinates may be unwrapped by one world width to cross its seam; the whole
ring spans at most one world width. Latitudes remain inside the world frame.
The editor unwraps each click to the nearest previous longitude. The closing
edge is checked rather than guessed; an unsupported winding must be redrawn.
Self-intersections and degenerate polygons fail without geometric repair.

There are at most 128 provinces. Coverage is a hard categorical partition.
Its boundary is **not** an elevation discontinuity or a physical forcing taper.
Vertex dragging, multipart/holed provinces, polar winding conventions and
per-field inheritance are follow-ups. An open recipe follows edits of its own world
(see [Try it](#try-it)); opening a file still requires its exact world.

## Seas

A version 3 recipe ([ADR-0181](adr/0181-geology-recipe-version-3.md)) controls the
planet's sea floor as provinces control land
([ADR-0182](adr/0182-the-sea-floor-takes-authored-profiles.md)), edited in the
Geology step.

- `sea`, the **ocean default**, is required: the sea profile of all water that no
  province claims.
- Each province also has a `sea` part, or `null` to claim no water. Its outline
  claims the water inside it, by priority as on land; the ocean default takes the
  rest. The same outline also claims the land it covers with the province's land
  `profile`, so draw a sea area over water, or give it the land profile you want.

A sea profile has a `setting` and five numbers, each `null` for the setting's
default or the procedural value:

| Setting | Floor target | Relief | Transition | Plate structure kept | Fracture zones | Trenches |
|---|---:|---:|---:|---:|---:|---:|
| `automatic` | none | by crust age | 200 km | all | kept | kept |
| `shelf-sea` | 80 m | 30 m | 100 km | none | off | off |
| `marginal-basin` | 2,500 m | 300 m | 200 km | 0.3 | off | kept |
| `ocean-plateau` | 2,000 m | 250 m | 150 km | 0.1 | off | off |
| `deep-basin` | 5,000 m | 150 m | 300 km | 0.3 | kept | kept |

The defaults are Earth examples (North Sea, Sea of Japan, Ontong Java, abyssal
plains), not fits. The numbers act on the planet's own floor inside the area:

- `floor_depth_m` (metres below sea level, 20–7,000) is the area's **floor target**.
  Before it is met the plate floor keeps only the setting's share of its structure
  about the area's median; then the whole floor (slope, rise, hills, troughs and
  trenches included) is shifted so that its median depth meets the target. The
  median is taken where the area alone governs the water at least 200 km past the
  shelf edge (anywhere in it for a shelf sea), and the shift fades in over those
  200 km. An `automatic` area has no target unless one is set; then it keeps all its
  structure and is only shifted. A shelf sea is at most 200 m deep, and any target
  shallower than the shelf edge (140 m) levels the area at it, rising from 20 m at
  the coast across the shelf.
- `shelf_width_km` (coast to the 140 m shelf edge, 0–1,000) replaces the
  procedural width of 10–260 km. 0 means no shelf: the slope starts at the coast.
  Big rivers still widen any other width with a delta shelf.
- `slope_length_km` (10–800) replaces the procedural length over which the
  continental slope falls to its foot (15–800 km).
- `relief_m` (0–2,000) is the amplitude of the abyssal hills; the procedural
  amplitude is 120–400 m by crust age. Hills fade out towards the coast, except in
  shelf seas.
- `transition_km` (10–1,000) is the full width of the blend across the area's edge,
  half inside and half outside, measured through water; the coast is not an edge.
  Neighbouring areas each blend over their own width and share the water in between,
  so the narrower of the two sets how quickly the floor changes there.

Land, the coastline and the plates never change, and the sea stays at least 20 m
deep. When every profile is `automatic` with every number `null`, the planet is
exactly the one it built before the recipe had seas.

Before any heavy work a build refuses a sea part that covers no water, one with a
target and less than 10,000 km² of water after higher priorities, and two sea parts
of equal priority that share water. A build too coarse to measure a small area uses
a broader measure (most of the area, away from the coast) and, below five nodes,
leaves the target unapplied and reports it as not resolved at this mesh; it does
not fail. Each authored area is reported in the build manifest's
`metrics.sea_regions`: its target, the measured median, the measure used, the nodes
measured and whether the target is met within 1 m.

For example, a shallow sea 60 m deep drawn over open ocean east of Eastreach in the
four-shores example (its outline stays off the land, so no land profile changes; a
shelf width acts only along coasts inside an area):

```json
{
  "id": "province-eastern-shelf",
  "name": "Eastern Shelf",
  "priority": 30,
  "vertices": [[285.0, 55.0], [340.0, 55.0], [340.0, 110.0], [285.0, 110.0]],
  "profile": {"setting": "unspecified", "crust_age_ma": null, "rejuvenation_age_ma": null,
              "evolution_duration_ma": null, "landform": null},
  "sea": {"setting": "shelf-sea", "floor_depth_m": 60, "shelf_width_km": 120,
          "slope_length_km": null, "relief_m": null, "transition_km": null}
}
```

### Editing seas in the app

- **Ocean default** is in the region list under the continent defaults; a click on
  water that no sea part claims selects it too. Its form has the sea profile only.
- A province's form has a **Sea part**: **Off** (the province claims no water) or a
  sea setting. The line under the setting says what it means and what blank numbers
  take; **Use starting values** fills the setting's floor, relief and transition
  (shelf width and slope length have no setting default and stay blank). Each number
  shows its unit and range; **Apply changes** refuses a number outside it, or a shelf
  sea deeper than 200 m, with a message naming the range. Each applied change is one
  Undo step.
- On **Geology coverage** the water a sea part governs after priority is striped in
  its setting's colour (key under **Regions**), so it never reads as land coverage.
  The selected province's corners are edited over water as over land.
- **Apply changes** checks the sea parts against the world as a build does and
  shows a refusal in the status line, keeping the edit to fix: a sea part over no
  water, one with a target over too little water, two of equal priority sharing water.
  These checks use the drawn coast; a build also covers land reaching a pole, which
  can take water a sea part held there.
- **Preview sea floor** runs only the sea-floor stage for the applied recipe, on a
  200,000-node mesh with the Generate step's seed, in the background (Cancel stops
  it), and shows the depths as the **Sea floor preview** layer, with hover depths.
  Beside the button each authored area lists its target against the median measured
  on that mesh, or *not resolved at this mesh*. It has no erosion or rivers, so the
  shelves river sediment widens are missing and a built planet differs there and in
  detail. On four-shores it takes about 2 seconds. An edit marks the preview as made
  with an earlier recipe.

## Rivers

A version 3 recipe may draw rivers, and the planet builds them
([ADR-0183](adr/0183-drawn-river-courses-are-held-as-the-lowest-line-of-their-valley.md)).
Draw them in the Geology step ([below](#drawing-rivers-in-the-app)); the recipe
file keeps them in its `rivers` list (at most 128):

```json
"rivers": [
  {"id": "river-silverrun", "name": "Silverrun",
   "vertices": [[110.0, 60.0], [140.0, 72.0], [165.0, 95.0], [172.0, 112.0]]},
  {"id": "river-brook", "name": "Brook",
   "vertices": [[165.0, 80.0], [155.0, 70.0], [140.0, 72.0]]}
]
```

- A river is 2–256 points, source first, placed like a province outline (the first
  point inside the frame, the others unwrapped across the seam). Its legs are great
  circles on the planet.
- Its **source** must be on land, and it must run on land to its **mouth**: let the
  last leg run out into the sea, end it inside a drawn [lake](#lakes), or end the
  river within 1 km of another river's line to make it a **tributary** of that river
  (Brook above ends on Silverrun). Rivers ending on each other in a loop are refused.
- Rivers may not cross themselves or each other, except where one ends on another.
  A river may run through a drawn lake, entering and leaving it at most once.
- These are checked against the world before any heavy work, and a refusal names the
  river, for example *Silverrun: a river must run on land to its mouth; it crosses the
  sea near 12.3°, -40.1°.* or *Silverrun: a river may enter and leave Mirrormere at
  most once.*

**What the planet does.** During the whole erosion history, and once more on the
finished ground after volcanoes and wonders, each river is kept the lowest
descending line of its own valley: every point of it at least 0.5 m below the land
beside it and below the point upstream. The planet's own drainage then follows it;
nothing forces the water. Heights along a river and its size cannot be drawn: the
climate and the land it gathers decide them.

- **Against the grain.** A river drawn across the natural drainage becomes a trunk
  river: it gathers the land it crosses and cuts off the rivers that drained it, so
  it can become one of the planet's largest rivers. Draw rivers with the slope of the
  land if you want the rest of the drainage kept.
- **Across a range.** Where a river crosses a rising range it cuts a gorge through it,
  hundreds of metres to over a kilometre below its banks, as the Arun cuts through
  the Himalaya.
- **On the maps.** Drawn rivers are drawn on every planet map and written to
  `rivers.geojson` (with `"authored": true`) whatever the river threshold, dashed
  where the climate leaves them dry, except under ice sheets.

**Build size.** A build erodes on coarser meshes before its final one. A mesh holds a
river when its drawn line is at least three mesh spacings long and at least three
spacings from every earlier river (trunks come before their tributaries), except
within six spacings of a confluence or the coast, so a tributary joining its trunk at
30° or more is held. At 3.2 million nodes on an
Earth-sized planet that is about 36 km; at 800,000 about 71 km; at 200,000 about
143 km. A river the final mesh cannot hold is not refused: the build drains it as the
land does and says so, with the size that would hold it.

**Report.** The command line prints one line per river after the build, and the
manifest lists each under `metrics.structures.rivers`: whether this build held it
(`enforced`, with the reason and `needs_nodes` if not), whether each coarser mesh did
(`coarser_meshes`), the share of the drawn line within one mesh spacing of the river
the finished planet routes from its source (`followed_share`), the drainage area and
discharge where that river reaches the sea or its trunk (`mouth_area_km2`,
`mouth_discharge_m3_s`), how far that is from where the drawn line reaches the sea or
its trunk (`mouth_distance_km`, usually within two mesh spacings) and how far the
river lies at most below its lowest bank (`deepest_cut_m`). For example:

```text
Ironflow: enforced at this size; the planet's rivers follow 100% of it; where it reaches the sea it drains 19,343,812 km² (65,856 m³/s), 29 km from the drawn mouth; it lies up to 1,223 m below its banks.
```

**Honoured or not.** Each river's entry also says whether the build **honoured** it
(`honoured`, with the reason in `not_honoured_because` if not). A river is honoured
when this build enforced it, the planet's rivers follow at least 95 % of it, and its
water reaches its outlet (the sea, or the river it ends on) within two mesh spacings
of the drawn mouth. The build still completes when one is not; after the river lines
the command line prints a warning for each, for example:

```text
WARNING: drawn river Brook is not honoured: its water does not reach Ironflow: it ends inland near 18.1°, 15.0°, because its valley falls lower than Ironflow where it joins; redraw it to fall towards the confluence.
```

What to do:

- *Not enforced at this size*: build at the size the reason names, or draw the river
  farther from the earlier one.
- *Its valley falls lower than the river it joins*: a tributary has to run downhill to
  its trunk. Redraw it so its land falls towards the confluence, join it to the trunk
  farther downstream, or let it reach the sea on its own.
- *The planet's rivers leave it near …*, or *it reaches its outlet far from the drawn
  mouth*: check the place named; a finer build follows a course more closely.

### Drawing rivers in the app

- **New river** (under the region list) starts a draft: click its points from the
  source to the mouth, then press Enter or **Apply changes**. Backspace removes the
  last point; Escape or **Revert** discards the draft. A click within 6 pixels of
  another river puts the point on that river's line, so a river whose last point is
  placed there ends on it as a tributary.
- Rivers are listed under **Rivers** by name, with what each ends in (*to the sea*,
  *ends in* the lake it ends in, or *ends on* the river it joins). Selecting one shows
  its form, its name, what it ends in and the lakes it runs through, and its points as
  small squares. Its points are moved, added on a leg and
  deleted as a province's corners are (see [Try it](#try-it)); a river keeps at least
  two points. Rename it in the form and apply; **Delete** removes it. Each change is
  one Undo step.
- Rivers are drawn along their great-circle legs, as the planet sees them, with a dot
  at the source and an arrow at the mouth. Adding a point uses the straight line
  between two points, so on a long leg click near that line, or add points first.
- A change is checked against the world as a build checks it, and a refusal is shown
  in the status line with the build's message (a river starting at sea, crossing the
  sea, without a mouth, crossing another, entering or leaving a lake twice, or rivers
  ending on each other in a loop): a new river stays a draft to fix, and a moved point
  goes back. A recipe opened (or carried to an edited world) whose rivers or lakes the
  world refuses still opens, and each river's and lake's form says why a build would
  refuse them.
- The river form shows, for the build size chosen in the Generate step, how long a
  river must be and how far from earlier rivers to be enforced, in kilometres. A
  river that size would not enforce is marked in the list (*not enforced at this
  size*), in its form (why, and the size that would), and on the map, dashed in
  orange with the size it needs. A river ending in a lake that size skips is not
  enforced either, and its form says so (*it ends in Mirrormere, which is not built at
  this size*) with the size that builds the lake. These are estimates from the drawn
  lines and outlines; nothing is refused for size. The form also warns that a river drawn against the natural
  drainage captures it and cuts gorges through ranges.
- After **Generate planet**, the Generate step lists each drawn river's report line
  as the command line prints it, then a warning for each river the build did not
  honour; Explore's summary counts the honoured ones.

**Regional maps** follow drawn rivers too
([ADR-0183](adr/0183-drawn-river-courses-are-held-as-the-lowest-line-of-their-valley.md),
revision 2026-11-25). Every regional, province and local tile traces each river the
build enforced over its own nodes and holds it by the same rule as the planet, after
every erosion step and once more on its finished ground: from where the river enters
the tile (or its source) to where it leaves it, reaches the sea or a lake, or joins
its trunk. Only the node just before such an exit is held above it, by 0.5 m. A
regional map's rivers are routed over the river's line carved 0.1 m per cell below its
banks (the drawn relief is not changed), and the map draws a drawn river from its own
line whatever the map's river threshold, dashed where it runs dry. A river the build
did not enforce drains as the land does on regional maps as well. Builds without
rivers make exactly the regional maps they made before.

## Lakes

A version 3 recipe may draw lakes, and the planet builds them
([ADR-0184](adr/0184-drawn-lakes-are-cut-below-their-lowest-rim.md)). Draw them in the
Geology step ([below](#drawing-lakes-in-the-app)); the recipe file keeps them in its
`lakes` list (at most 64):

```json
"lakes": [
  {"id": "lake-mirrormere", "name": "Mirrormere", "always_full": false,
   "vertices": [[175.0, 90.0], [178.0, 90.0], [178.0, 93.0], [175.0, 93.0]]}
]
```

- A lake is an outline of 3–128 distinct points, not repeating the first, placed like
  a province outline, with an ID starting `lake-` and a name unique among lakes.
- Its depth and level are not drawn. `always_full: false` lets the climate fill it;
  `true` keeps it full in any climate, a fantastic lake fed by water from nowhere.
- The outline must lie on land and not cross itself, and lakes may not overlap. These
  are checked against the world before any heavy work, and a refusal names the lake,
  for example *Mirrormere: a lake must lie on land and be a simple outline.* or
  *Glassmere and Mirrormere overlap; lakes may not overlap.*

**What the planet does.** While the planet erodes, the ground inside the outline gets
no uplift, fading to the uplift around it over one mesh spacing outside, so the
outline wears down into a low basin. On the finished ground its bed is cut as a bowl
from just below its lowest rim at the shore to 100 m below that rim at the point
farthest inside; the young basins of rifts, sags and glacial scour are left out of
the lake and its shore. Then the planet's lakes fill it: by its climate, so a lake in
a dry place may stay small or closed, or to its brim if it is always full. Its level
is where it spills, not drawn; an open lake flows out at the lowest point of its rim.
The outline's ground is left out of the measures of province height targets.

**Rivers and lakes.** A river ending inside a lake ends at the lake's shore and drains
into it. A river through a lake is held while the planet erodes as one line falling
through the lake, so the lake never stands as a dam above the river's reach upstream;
on the finished ground the lake's bed is cut below its lowest rim, which is then where
the river leaves it, and the river is held as two rivers: down to the lake, then from
the lake's outlet (its first point past the lake) on, starting below that rim, so the
lake drains there into the river. The lake's water is not part of any river, and no
node of the river above the lake lies below the lake's level.

**A river ending in a lake** needs somewhere for the lake to drain. Where no drawn
river leaves the lake, the planet picks one: the first river ending in it (in recipe
order) is held on across the lake and on to the sea by the shortest route over land,
as if it had been drawn through the lake. The route is picked once on the final mesh
and kept by every mesh; it keeps three mesh spacings (of the coarsest mesh holding the
lake) from the whole line of the river it carries on, so it crosses the lake and leaves
it clear of that river, and from every other river that ends in a lake except near this
lake's shore; it crosses none of them, keeps off other drawn lakes and their shores, and may instead end on a
drawn river that reaches the sea, joining it as a tributary. It is not a drawn river:
the river report does not list it, maps mark only the drawn part of the river as
drawn, and the lake's line says where it reaches the sea (*…; the planet picked its
outlet: a 2,216 km course to the sea near -8.4°, 0.9°.*). Other rivers ending in the
lake drain into it, and a lake a drawn river runs through drains by that river. Where
no route exists (the lake's land reaches no sea past the other rivers and lakes), the
line says so and the lake may flood its river's valley; nothing is refused.

A river ending in a lake makes the lake no higher than the river's last reach, so a
second river drawn into it from low ground pulls the lake down with it: on
four-shores, a river drawn from Ironflow's coastal lowland into Glassmere left the
lake at the land floor at 200,000 nodes, with no bed and no water, and the report
says so.

**Build size.** A lake needs at least 8 nodes of the final mesh inside its outline:
on an Earth-sized planet about 1,100 km² at 3.2 million nodes, 4,500 km² at 800,000
and 18,000 km² at 200,000. A smaller lake is not refused: the build skips it (no
basin, no water) and says so, with the size that would hold it. A river ending in a
skipped lake is not enforced at that size; a river through it runs on as if it were
not there. Coarser meshes eroded before the final one cut no basin but keep the
outline free of uplift.

**Report.** The command line prints one line per lake after the river lines, and the
manifest lists each under `metrics.structures.lakes`: whether this build held it
(`built`, with `nodes_inside`, and `needs_nodes` if not), the lake water over the
outline (`level_m`, `area_km2`, `endorheic`, and `outflow_m3_s` for an open lake),
the share of the outline under water (`filled_share`), water standing outside the
outline (`outside_km2`), the lowest rim the bed was cut below (`rim_m`) and, for a
lake the planet picked an outlet for, `outlet`: the river held on through it
(`river`), whether this build holds it (`held`), whether a route was found (`found`),
what it reaches (`reaches`: `sea` or the joined river's ID), where (`mouth_lonlat`)
and its length past the lake (`length_km`); `outlet` is null otherwise. For
example:

```text
Fullmere: built at this size (always full); level 434 m, 257,890 km² of water covering 100% of its outline; open, flowing out at 905 m³/s.
```

Water standing beyond the ring of mesh nodes round the outline is printed in the line
(*…covering 100% of its outline, 1,051,712 km² of it outside the outline…*). A lake
is **honoured** when the build held it, water covers at least half its outline and
the water outside it covers at most a quarter of the outline's area. Otherwise a
warning follows the report lines, for example *WARNING: drawn lake Tinymere is not
honoured: it is skipped at this size: its outline holds 0 nodes of this mesh, fewer
than 8; it needs 370,000 nodes.* For a lake its climate leaves mostly dry the warning
says to mark it always full or draw it where more water reaches it; for a lake whose
lowest rim is at the land floor (land stays 1 m above sea level, so it has no bed) it
says to draw it on higher ground; for a lake flooding past its outline it says how
much water stands outside. The Generate step lists the lake lines and warnings after the river
lines, and Explore's summary counts the honoured lakes.

**Maps.** A drawn lake is a lake of the planet like the others: planet maps and
regional maps show it as water at its level, and regional tiles hold a river through
it on both sides. A river drawn into a lake is drawn as a river up to the lake's shore:
a regional map lets the lake's water reach no farther than two of its level's spacings
up a drawn river's valley (10 km on a region map), where a big river near its lake lies
within the 2 m of the lake's level that a lake's shore may stand. A lake a drawn river
leaves, or the river the planet picked for it, drains into that river where it leaves
the lake, on the planet and on regional maps alike; where a river snapped to the
planet's nodes would run on along the shore past the lake, it leaves the lake from the
last node beside it instead. Regional maps keep the ground about such a lake no lower
than the lake, as the planet does, so a river cannot slip past the lake along its shore.

### Drawing lakes in the app

- **New lake** (under the region list) starts a draft: click the corners of its shore,
  at least three, then press Enter or **Apply changes**. Backspace removes the last
  corner; Escape or **Revert** discards the draft. An outline may cross the map's
  left/right edge, as a province's may.
- Lakes are listed under **Lakes** by name, marked *always full* where they are.
  Selecting one shows its form: its name, the checkbox *Always full (fantastic: water
  from nowhere)*, the area of its outline and the drawn rivers ending in it or running
  through it, and its corners as small squares. Its corners are moved, added on an
  edge and deleted as a province's are; a lake keeps at least three. Rename it or
  switch always full in the form and apply; **Delete** removes it. Each change is one
  Undo step. The step list counts the lakes beside the rivers.
- Lakes are drawn as aqua outlines with straight edges between their corners on the
  source map, as the planet reads them (the outline is a polygon in the map's
  coordinates; a river's legs are great circles instead).
- A change is checked against the world as a build checks it, lakes before the rivers
  that end in them or run through them, and a refusal is shown in the status line
  with the build's message: an outline off the land or crossing itself, lakes that
  overlap, a river entering or leaving a lake twice, fewer than 3 or more than 128
  corners, a name another lake has, or more than 64 lakes. A new lake stays a draft
  to fix, and a moved corner goes back.
- The lake form shows, for the build size chosen in the Generate step, the area a
  lake needs to be built (8 points of the mesh) in square kilometres. A lake that
  size would skip is marked in the list (*skipped at this size*), in its form (its
  area, the area needed and the size that builds it), and on the map, dashed in
  orange with the size it needs; a river ending in it is marked not enforced. These
  are estimates from the outline's area; nothing is refused for size.
- After **Generate planet**, the Generate step lists each lake's report line after the
  river lines, then a warning for each lake the build did not honour; Explore's
  summary counts the honoured ones.

## Ranges (not built yet)

A version 3 recipe also holds drawn ranges. The planet does not build them yet: it
refuses a recipe that uses them, before any work, for example *This version cannot
yet build drawn ranges (1).* A recipe without them builds exactly the planet it
built before. The editor does not offer them yet, but it keeps them when it saves a
recipe.

- `ranges` (at most 64): a crest line of 2–64 vertices at least 100 km apart, one
  `crest_m` per vertex (300–9,000 m, or `null`: 3,000 m inside, 2,000 m at the
  ends), `width_km` (1–800) and `foreland` (`left`, `right` or `none`, seen from
  the first vertex).

A range's ID starts `range-` and its name is unique among ranges. Crest lines are
placed like provinces. Whether a range lies on land and how large a build must be to
honour it are checked when the package that builds ranges lands.

## Converting a version 2 recipe

Version 2 recipes are refused with a message pointing here; the repository has no
loader for them. Convert one by hand: set `version` to 3; delete
`feature_size_km` and `orientation_deg` from every `landform`; add the automatic
ocean default `"sea": {"setting": "automatic", "floor_depth_m": null,
"shelf_width_km": null, "slope_length_km": null, "relief_m": null,
"transition_km": null}`; add `"sea": null` to every province; and add empty
`ranges`, `rivers` and `lakes` lists. The converted recipe builds the same
planet; its input identity changes because the document does.

## Persistence and cancellation

The [current v3 schema](../schemas/world/geology-v3.schema.json) embeds the
retained world and a canonical SHA-256 identity of its entire source document:
SVG bytes, importer/preparation, frame/radius/meridian, names and assignments.
A different world is rejected, even if it reuses the same SVG. Reordered world
records have the same identity. Geographic context v4 and world-source v1 remain
separate formats; no generated bundle is modified when saving geology.

Old geology formats are rejected; no migration is provided (see
[Converting a version 2 recipe](#converting-a-version-2-recipe)). World source
projects keep their current format.

Recipes are limited to 40 MiB; their embedded world still has its 32 MiB limit.
Unknown fields, duplicate JSON keys and unsupported versions fail. Saving
validates geometry and retained source, writes a temporary sibling, flushes it,
then replaces the target. A loaded file's byte hash is checked before replacement;
an external edit or deletion requires reopening or Save As to another path.
This guard is not a cross-process filesystem lock.

Coverage/open jobs run off the Tk thread and support cooperative cancellation
between bounded geometry operations; an individual GEOS call or SVG parse is
not interruptible. Cancellation/failure retains applied inputs and the current
form/draft. Geology jobs share the World workspace's status bar and its one job at a
time. Atomic saves finish before closing. Closing or replacing world input
also checks the recipe's unsaved work. Save applies a valid pending edit first;
invalid input cannot disappear through a Save confirmation.

See [ADR-0076](adr/0076-author-world-geology-inputs.md),
[ADR-0181](adr/0181-geology-recipe-version-3.md),
[ADR-0182](adr/0182-the-sea-floor-takes-authored-profiles.md),
[validation evidence](research/2026-09-25-authored-world-geology.md) and the
[planet guide](world-planet.md).
