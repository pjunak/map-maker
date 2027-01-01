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
and the planet reads all of them. The transition is the full width of the blend
across the province's edge, half inside and half outside, measured through land; the
coast is not an edge. Land beyond every province's transition keeps the planet's own
uplift and erodibility exactly, and where neighbouring provinces' transitions overlap
they share the land in between. Version 3 removed the landform's feature size and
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
| `automatic` | none | by spreading rate | 200 km | all | kept | kept |
| `shelf-sea` | 80 m | 30 m | 100 km | none | off | off |
| `marginal-basin` | 2,500 m | 300 m | 200 km | 0.3 | off | kept |
| `ocean-plateau` | 2,000 m | 250 m | 150 km | 0.1 | off | off |
| `deep-basin` | 5,000 m | 150 m | 300 km | 0.3 | kept | kept |

The defaults are Earth examples (North Sea, Sea of Japan, Ontong Java, abyssal
plains), not fits. An enclosed basin that no area sets is drawn shallow or left deep by
the planet's seed. An area with a setting other than `automatic` overrides that draw
for its water (changed nodes are blended back to the floor they had, by the area's weight), so an author
fixes which basin is a shelf sea
([ADR-0189](adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md), last
revision). The numbers act on the planet's own floor inside the area:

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
  procedural width, which follows the margin type (passive about 45 km, active about
  12 km, 6–300 km) and narrows round small islands. 0 means no shelf: the slope starts
  at the coast. Big rivers still widen any other width with a delta shelf. Where the
  margins of several lands reach the area, the width (and an authored slope length)
  applies to each, and the shallowest floor stands. A coastal trench stands off
  narrow shelves only: it fades where the shelf is wider than 100 km and is gone at
  205 km, whether the width is authored, procedural or a delta's.
- `slope_length_km` (10–800) replaces the procedural length of the continental
  slope (passive about 75 km, active about 45 km, 12–300 km): its fall from the shelf
  edge, `1 - exp(-(d/L)^1.4)`, starts gently and steepens, as Earth's slopes do, and
  reaches 63 % at that distance past the edge. The rise starts there, at the slope's
  foot, and its length stays procedural.
- `relief_m` (0–2,000) is the rms of the sea floor's fabric, the grain of troughs
  and abyssal hills drawn along the plates' flow
  ([ADR-0189](adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md)); the
  procedural rms is about 120–190 m by spreading rate, rougher where the ridge spread
  slowly. Old floor near passive margins fills part of it flat. The fabric fades out
  towards the coast, except in shelf seas.
- `transition_km` (10–1,000) is the full width of the blend across the area's edge,
  half inside and half outside, measured through water; the coast is not an edge.
  Neighbouring areas each blend over their own width and share the water in between,
  so the narrower of the two sets how quickly the floor changes there.

The planet's own sea-only features (the long wave about the depth for age, the
axial relief and seamounts of
[ADR-0189](adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md), ocean
plateaus, seas behind narrow openings and back-arc basins;
[ADR-0186](adr/0186-the-sea-floor-follows-earths-depth-by-age.md)) keep the setting's
share of plate structure inside an area, as the plate floor does: all of it in an
automatic area, 0.3 in marginal and deep basins, 0.1 on an ocean plateau and none in
a shelf sea. They act before the target is met, so a target still holds.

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
file keeps them in its `rivers` list (at most 512):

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

**Report.** The command line prints one line per river after the build (only a count
above 24 rivers), and the
manifest lists each under `metrics.structures.rivers`: whether this build held it
(`enforced`, with the reason and `needs_nodes` if not), whether each coarser mesh did
(`coarser_meshes`), the share of the drawn line within one mesh spacing of the river
the finished planet routes from its source (`followed_share`), the drainage area and
discharge where that river reaches the sea or its trunk (`mouth_area_km2`,
`mouth_discharge_m3_s`), how far that is from where the drawn line reaches the sea or
its trunk (`mouth_distance_km`, usually within two mesh spacings) and how far the
river lies at most below its lowest bank (`deepest_cut_m`), and how much of its drawn
line, from its source, the finished planet held (`held_km`, null when not enforced). A
river ending in a lake also gives the lake it ends in (`ends_in_lake`), the lake's level
(`lake_level_m`), the height of its source (`source_m`) and how far along its line the
finished planet stopped holding it because the ground there lies too low to fall to
the lake (`below_lake_from_km`: 0 when it starts there, null when held to the lake; see
[lakes](#lakes)). For example:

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
- *It starts below the lake's level*, or *its ground falls below the lake's level*: a
  river into a lake has to run downhill to it. Start it on ground higher than the
  lake, draw it where the land falls all the way to the lake, or end it elsewhere.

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
  orange with the size it needs (where drawn lines crowd, zoom in to read all names). A river ending in a lake that size skips is not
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
did not enforce drains as the land does on regional maps as well. A window lets a drawn
river leave at its own mouth, where the planet's routing may cross the window's rim
elsewhere ([ADR-0129](adr/0129-inherited-rivers-do-not-leave-beside-their-entry.md),
revision 2026-12-04). Builds without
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

**A river cannot pull its lake down.** Another river ending in a lake that a river
leaves (the one the planet picked, or one drawn through it) is never cut below the
lake: while the planet erodes it stays above where the lake drains, and on the finished
ground above the lake's rim, each point of it high enough to still fall to the lake.
Where a bank beside it lies lower, it is held at that height rather than cut below the
bank. From the first point where the ground under its line lies too low (it would have
to climb to reach the lake) the planet leaves it as it lies, and its water drains as the
land does there. On four-shores, a river drawn from Ironflow's coastal lowland into
Glassmere starts at 544 m against the lake's 562 m (200,000 nodes); held down into the
lake, it drained the lake backwards and left it at the land floor with no water. Now
the lake stands where it stands without that river, and the river is reported not
honoured, saying where it starts, the lake's level and what to do:

```text
WARNING: drawn river Eastfeed is not honoured: it starts at 544 m, below Glassmere's level (562 m), so it cannot run into the lake and drains as the land does; start it on ground higher than the lake, or end it elsewhere.
```

A river whose line starts above the lake but crosses lower ground on its way is held
down to there and reported with the distance along its line where the ground first lies
below the lake. Regional maps hold such a river's stretch only above the lake's water
in the same way. The build records how much of each such river it held (saved with the
planet as `course_held_nodes`): planet maps, regional tiles and windows draw only that
part as a drawn river, and the rest as the rivers the land makes there, which show only
where they carry enough water.

A river that does reach the lake brings its water, and more water through the outlet
wears the outlet, and so the lake, down faster: a river drawn into Glassmere from the
high ground to the north-west leaves it at 536 m instead of 562 m at 200,000 nodes (the
same level at 50,000).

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

## Ranges

A version 3 recipe may draw mountain ranges, and the planet builds them
([ADR-0185](adr/0185-drawn-ranges-replace-the-generated-uplift-under-them.md)). Draw them
in the Geology step ([Drawing ranges in the app](#drawing-ranges-in-the-app)); the recipe
file keeps them in its `ranges` list (at most 64):

```json
"ranges": [
  {"id": "range-ashpeaks", "name": "Ashpeaks",
   "vertices": [[150.0, 80.0], [160.0, 82.0], [170.0, 85.0]],
   "crest_m": [3000.0, 4200.0, null], "width_km": 250.0, "foreland": "right"}
]
```

- A range is its crest line: 2–64 vertices at least 100 km apart, placed like a province
  outline (the first point inside the frame, the others unwrapped across the seam). Its
  legs are great circles on the planet.
- `crest_m` gives one crest height per vertex, 300–9,000 m; `null` means 3,000 m inside
  and 2,000 m at the ends. Between vertices the crest is drawn as a straight slope. A
  vertex drawn lower than both neighbours is a **pass**.
- `width_km` (1–800) is the range's full width, foot to foot.
- **The crest wanders between your points.** A range is not a ruler between two points:
  between each pair of drawn points its crest bends sideways by smooth noise, up to about
  120 km on a 1,000 km leg and 85 km on a 500 km one (at most the range's width), and
  returns exactly to every point you drew. Legs shorter than 200 km stay straight, so add
  points where you want the crest to go. The bend comes from the build's seed and the
  range's ID: it is the same on every build size and each time the recipe is built with
  that seed; a leg that would bend out to sea bends less.
- `foreland` (`left`, `right` or `none`, seen from the first vertex) is the side where a
  composite range's frontal range and foothills step down to the lowland; the
  hinterland range stands on the other side. `none` steps down alike on both sides. A
  single ridge has no sides.
- The ID starts `range-` and the name is unique among ranges. Every vertex must be on
  land and no leg may cross the sea; this is checked against the world before any heavy
  work, and a refusal names the range, for example *Ashpeaks: a range must lie on land;
  it crosses the sea near 12.3°, -40.1°.*

### Drawing ranges in the app

- **New range** (under the region list) starts a draft: click its crest points from one
  end to the other, at least two and 100 km apart, then press Enter or **Apply
  changes**. Backspace removes the last point; Escape or **Revert** discards the draft.
- The range form holds its name, **Width** (1–800 km, foot to foot), **Foreland side**
  (*Left*, *Right* or *None*, seen from the first point) and **Crest heights**: one row
  per point, filled in as the points are clicked, in metres or blank for the default.
  Each row says what the build will call the point: *end*, *summit* or *pass* (lower
  than both neighbours), and the height a blank one gets. A new range is 200 km wide
  with no foreland side.
- Ranges are listed under **Ranges** by name with their width and passes. Selecting one
  shows its form, its profile (single ridge or composite, with the main ridge's width),
  its crest length, its passes, and its points as small squares. Its points are moved,
  added on a leg and deleted as a river's are; a point added on a leg takes the height
  the crest has there (blank between two blank inner points), a deleted point takes its
  height with it. Each change is one Undo step. The step list counts the ranges beside
  the rivers and lakes.
- The map shows what the build shapes, not the straight legs: the wandered crest in
  lilac through the drawn points (dots, a dot at the first point and an arrow at the
  last, so the foreland side reads from the line), passes named *pass*, and the foot,
  dotted, half the width either side with rounded ends. It is drawn again after each
  change of the points, the width or the seed: the crest wanders with the Generate
  step's seed, and when the step is shown again after the seed changed, its crests are
  checked and drawn anew (not an Undo step). While a point is dragged the legs are shown
  straight until the change is applied.
- A range may cross the map's left/right edge, as a province or a river may: click its
  points where the map shows them, and those past the edge are stored next to the point
  before (beyond the frame). The crest and foot are drawn at both sides of the map, a
  click on either part selects it, and a point dragged across the edge stays beside its
  neighbours.
- Each range, river and lake is named once on the map, at the middle of its line. Where
  that name would overlap one already drawn, it moves along the line (to a third, two
  thirds, a fifth, …); where no place is clear it is left out until the map is zoomed in.
  The selected structure's name, and the name of one the chosen build size would not
  honour (which says the size it needs), always show; names they would cover are left
  out until the map is zoomed in.
- A change is checked against the world as a build checks it, and a refusal is shown in
  the status line with the build's message (a point at sea, a leg crossing the sea,
  points closer than 100 km, a crest height outside 300–9,000 m, a width outside
  1–800 km, a name another range has, or more than 64 ranges): a new range stays a draft
  to fix, and a moved point goes back. Ranges are checked apart from rivers and lakes: a
  recipe opened whose ranges the world refuses still opens, its ranges' forms say why a
  build would refuse them, and its rivers and lakes stand.
- The range form shows, for the build size chosen in the Generate step, how wide a single
  ridge and a composite range must be to be shaped. A range that size would carry
  instead is marked in the list (*carried at this size*), in its form (its width, the
  width needed and the size that shapes it), and on the map, dashed in orange with the
  size it needs. Nothing is refused for size.

**What the planet does.** While the planet erodes, the range's belt replaces the
generated uplift under it, and erosion makes the mountains: their valleys, spurs and
peaks are the planet's own, and the rock is the rock already there, except that the
soft rock of the generated ranges gives way as their uplift does: where the belt
replaces the uplift, the rock becomes shield rock in the same share, so a plate belt
the range crosses leaves no step of rock inside a calibration stretch
([ADR-0185](adr/0185-drawn-ranges-replace-the-generated-uplift-under-them.md#revision-2026-12-04-the-generated-ranges-rock-gives-way-under-a-drawn-range)).

- **Shape across the range.** A range at least 300 km wide is a composite orogen: a main
  ridge a fifth of the width wide on each side of the line, with a frontal range and
  foothills on the foreland side and a hinterland range on the other, which appear and
  fade along the range; between the main ridge and the flanking ranges lie broad
  longitudinal valleys. A narrower range is a single ridge, half its width either side.
- **What it replaces.** Within the foot (half the width from the line) generated uplift
  above twice the median uplift of the land beside the range, outside plate belts, is
  replaced: a plate belt the range crosses or runs beside is removed under it, so a crest
  lower than the plate belt can be drawn, while hills and plains keep their own uplift.
  The late plateau pulse is removed under it. The replacement ends along a ragged line
  0.65–1 foot from the crest line, following the range's own front noise, and blends
  out over 0.4 of the foot inside that, so a plate belt the range crosses ends
  irregularly, not in a straight line along the foot. Sediment basins are removed over
  the whole foot and out to the same line mirrored outside it, so plains beside the range
  end irregularly too. Beyond the foot
  the land keeps its uplift exactly; no moat forms beside the range.
- **Calibration.** Each vertex has a calibration stretch centred on it, and the gaps
  between vertices are filled with stretches at most 100 km apart, with heights on the
  straight slope between the vertices. A stretch's crest is the 90th percentile of the
  ground within half a main ridge's half-width of the line (at least one mesh spacing),
  leaving out drawn river corridors and lakes. Its uplift is corrected towards the drawn
  height in the same runs that calibrate provinces (on the 100,000-node calibration
  mesh), and then by `--range-runs` extra runs on the final mesh (default 4), each resumed
  from the final run's surface at 70 % of the history. Province heights are measured with
  the ranges' feet left out, and keep their calibrated uplift in the extra runs. A
  stretch whose uplift rose by 10 % while its crest grew by less than 1 % is held there:
  it no longer grows with uplift (the glacial buzzsaw, or a river cutting a gap), and the
  report calls it not reachable. The line says why: where a river draining at least
  5,000 km² crosses the crest there (a water gap, often a plate belt's river running
  across a range drawn beside the belt), move the line off that river or draw a pass
  there; otherwise more uplift no longer raises it (glaciers or the rock cap it), so draw
  it lower there.
- **Accuracy.** After the four extra runs summits and ends come within a few per cent of
  their drawn heights and all stretches within a few per cent rms: on Aethelara at 3.2
  million nodes the test range stood within 0.9 % rms, summits and ends within 0.3 %,
  its pass 3 % high. A pass may stand a little high or become a water gap below its
  height. Narrowness costs nothing measured down to the shaping limit (single ridges
  3.05–3.6 mesh spacings wide at 800,000 nodes: 1.0–1.1 % rms); a range drawn beside a
  plate belt is held down where the belt's rivers cross it (a 260 km ridge: 9–11 % rms
  at 800,000 nodes), and the report
  says where. Without the extra runs a range stood 35–60 % above its drawn heights on a
  3.2-million-node build in the design's trials.
- **Heights on regional maps.** The heights you draw are the planet's crest. Regional
  maps resolve sharper peaks: on the synthetic test world at 800,000 nodes a drawn
  composite's crest stood 5 % higher on region maps (level 1) and 8 % higher on province
  maps (level 2) than on the planet, as plate belts do (1–6 %); a 260 km ridge beside a
  plate belt stood 9–11 % higher. On a 200,000-node planet, too coarse for such ridges,
  they stood up to 19 % higher.
- **Rivers and lakes.** A drawn river crossing a range cuts a gorge through it, hundreds
  of metres to over a kilometre below its banks, and both are reported: the river with its
  deepest cut, the range with the stretches the river covers marked *crossed by a drawn
  river or lake, not measured*. A drawn lake may lie inside a range's foot: it gets no
  uplift as everywhere, and is built and reported as any other lake.
- **Regional maps** take the planet's uplift, so the range reaches regional tiles,
  levels and windows as any range of the planet does. Their crests stand 5–10 % above
  the planet's, over drawn ranges and plate belts alike (800,000 nodes).

**Build size.** A build shapes a range when its main ridge is at least 1.5 mesh spacings
wide on each side of the line: a single ridge at least 3 spacings wide, a composite at
least 7.5. On an Earth-sized planet that is a 36 km ridge at 3.2 million nodes, 71 km at
800,000 and 143 km at 200,000; a composite of 300 km or more is shaped at 800,000 nodes
and above, and needs 357 km at 200,000. Ridges down to that limit keep their heights:
single ridges 3.05, 3.25, 3.5 and 3.6 spacings wide (77–91 km at 800,000 nodes) stood
within 1.0–1.1 % rms of their drawn heights, summits and ends within 1 %. A narrower
range is not refused: the build carries it as its width-integrated uplift (spread over
1.5 spacings either side and lowered to keep the same total), does
not calibrate it and says so, with the size that would shape it. Coarser meshes eroded
first carry what they cannot shape in the same way.

**Report.** The command line prints one line per range after the river and lake lines,
and the manifest lists each under `metrics.structures.ranges`: its profile
(`composite` or `single ridge`), `width_km`, `foreland` and `length_km`; whether this
build shaped it (`shaped`, and `needs_nodes` if not) and each coarser mesh did
(`coarser_meshes`); `calibration_runs` on the final mesh and `added_seconds`, the time
the ranges' calibration added to the build (shared by all ranges); each stretch
(`stretches`: `along_km`, `drawn_m`, `crest_m`, `reachable`, `crossed`); each vertex
(`vertices`: `kind` summit, end or pass, `drawn_m`, `crest_m`, `miss_pct`, `crossed`);
and `rms_pct` over the measured stretches. For example:

```text
Spine: shaped at this size as a composite range 650 km wide; after 4 calibration runs on this mesh its crest stands 2.8% rms from its drawn heights over 21 stretches; end 1: 2,559 m for 2,500 m (+2%); summit 2: 4,644 m for 4,500 m (+3%); pass 3: 1,607 m for 1,500 m (+7%); summit 4: 4,034 m for 4,000 m (+1%); end 5: 1,994 m for 2,000 m (-0%); the ranges' calibration added 11 s to this build.
```

A range is **honoured** when this build shaped it, every summit and end lies within 5 %
of its drawn height and its stretches within 7 % rms; a pass is reported, not held.
Otherwise a warning follows the report lines, for example *WARNING: drawn range Hillridge
is not honoured: it is carried, not shaped: it is 150 km wide; it needs 210,000 nodes
(3 x 49.3 km).* Where stretches could not reach their heights, the warning also says
what holds them down and what to do: *…; 1 stretch(es) are held down where rivers cross
the crest (the largest draining 37,651 km²): move the line off them, or draw passes
there*, or that more uplift no longer raises them and to draw the range lower there; the
report line names each such stretch, its height and the river. The Generate step lists
the range lines and warnings after the lake lines, and Explore's summary counts the
honoured ranges.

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
[validation evidence](research/authoring/2026-09-25-authored-world-geology.md) and the
[planet guide](world-planet.md).
