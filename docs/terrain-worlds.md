# Import and review a world map

The app's **World** workspace keeps a world you have drawn, assigns its shapes to continents and
islands, sets the planet's size and frame, and saves it all as one `.world.json` file. From there
it makes a whole planet ([planet guide](world-planet.md)).

## The steps

The workspace guides you through numbered steps down its left side. Each shows a status line, and
**Next** at the foot of a page moves on:

1. **Source map**: import the SVG and assign each shape to a continent.
2. **Planet**: name the world, set its radius and check how the map wraps the globe. **Next**
   checks the world.
3. **Geology** (optional): regions, seas, and drawn ranges, rivers and lakes
   ([geology guide](world-geology.md)). Skip it for automatic mountain ranges.
4. **Generate**: detail, seed and features; then **Generate planet**.
5. **Wonders** (optional): fantastical landmarks placed by hand, kept in their own file and applied
   to the planet without eroding it again ([wonder guide](wonders.md)).
6. **Explore**: maps, projections, regional zoom and export.

**More tools** holds [Geographic context](world-context.md). The map on the right follows the open
step; the Geology and Wonders steps show maps of their own.

## Try the public example

After the installation in the [README](../README.md):

```powershell
map-maker terrain gui --world examples/world/four-shores.world.json
map-maker world inspect examples/world/four-shores.world.json
```

`world inspect` checks a world and lists its continents and areas. The example has four invented
continents, two of them touching, islands with owners, an inland hole, excluded map furniture and an
island across the map's edge. Its radius of 6,500 km is a demonstration, not a default. **Save As**
makes your working copy.

`terrain gui` alone opens the workspace without a world; `--world` opens a saved world and
`--planet` a [planet build](world-planet.md#open-a-planet-build-again) with its world.

## Import your own source

1. **Export a UTF-8 SVG** from your drawing program, with explicit vector shapes and a numeric
   `viewBox`. Native Affinity documents and raster maps are not accepted. For precise coasts export
   more decimal places and flattened transforms.
2. **Import SVG map…** keeps the original text, element IDs, transforms and groups in the world
   file. Nothing is moved, and no planet size is guessed.
3. **Suggest from SVG groups** proposes continents and owners; it can be undone. It knows the
   group names `Land Shapes`, `islands` and `Map Furniture`; the group above `Land Shapes` owns its
   shapes. Where land layers exist, other layers are proposed as excluded. Check every proposal.
4. **Assign the rest.** Select shapes in the list or on the map (Ctrl-click adds), choose or type
   a **Continent**, choose **Mainland** or **Island**, then **Assign**. **Exclude** keeps a shape
   out of the world. Every shape needs one or the other; **Next** selects any that are left.
5. **Set the frame in the Planet step.**
   - **Radius** starts at Earth's 6,371 km; **Earth**, **Mars** and **Large** fill in common sizes.
     The line below says how many km one SVG unit is.
   - **Map edges** are the exact bounds of the geographic rectangle, without page margins, legends
     and scale bars. The `viewBox` only suggests them. The section opens by itself when the
     suggestion is not twice as wide as tall.
   - **Coast detail already drawn** stays blank for a hand-drawn map. For a map that carries refined
     coast detail enter the finest detail in km, so zoomed maps add only finer detail. A
     [`world refine-coast`](world-planet.md#the-refined-coast-as-a-source-map) export fills it in.
6. **Next** (or **Check now**) runs the **World check**. It lists continent areas and small
   adjustments it made ([below](#checks-and-adjustments)); selecting one highlights its shapes.
   Larger problems must be corrected, and the check then opens the Source map step with those
   shapes selected.
7. **Save As** writes the `.world.json`. Saving checks the world again and replaces the file in one
   step; a failed check leaves the old file.

For the public raw SVG the frame is left **10**, top **10**, width **360**, height **180**,
radius **6,500 km** and centre longitude **0°**; the page around it is 380 by 210 units. The
suggestion calls `seam-island` a mainland; assign it as **Island** to match the saved example.

A continent is an owner, not a piece of land: it can have several pieces and touch another
continent. Islands keep the owner you chose. **Rename continent…** keeps its shapes. A continent
that loses its last shape is removed; Undo brings it back.

## Navigation and documents

- **Map:** the wheel zooms at the pointer, dragging pans, a click selects, **Fit** or **F** shows
  everything. Zooming the source generates nothing.
- **Cursor:** longitude and latitude once frame and radius are valid, source positions before.
- **Colours:** one for each continent, gold outlines for the selection, grey for unassigned and
  muted for excluded shapes. Colours can change when the continents do. **Show excluded shapes on
  the map** changes only the preview.
- **Keys:** **Ctrl+O** opens, **Ctrl+S** saves, **Ctrl+Shift+S** saves as, **Ctrl+Z** and
  **Ctrl+Y** undo and redo, and **Ctrl+Enter** runs the open step's main action. In the Geology
  and Wonders steps save and undo act on their own documents. Inside text fields the usual
  editing keys apply.
- **Undo** covers assignments and renames, not the frame's text fields.
- **Unsaved work:** opening, importing and closing ask first, for the world, the recipe and the
  wonders. A world must be complete before it can be saved; there is no draft format.
- **Long jobs** (context, planet, regions, geology checks) show progress and **Cancel**. Import,
  open, check and save are short and cannot be cancelled. The window stays open until a job
  finishes.

## The frame and the source

- **Projection.** Only full-world equirectangular (Plate Carrée) maps are supported: the frame's
  width is 360° and its height +90° to −90°. Radius is in km and the central meridian in [−180°,
  180°).
- **Crossing the map's edge.** Draw such a shape with continuous coordinates, for example x = 350 to
  370 in a frame of 0 to 360, or split it into two shapes of the same continent. A path that jumps
  from x = 359 to x = 1 is read as a long line across the map.
- **The original SVG is kept** unchanged with a SHA-256 hash. Geometry is flattened from it at
  1/32,768 of the larger `viewBox` side, so curved edges and areas have a small sampling error.
  Fill rules, holes, self-crossings and transforms count as SVG defines them
  ([ADR-0071](adr/0071-interpret-exported-svg-fills.md)). Tiny gaps and holes are not repaired.
- **Areas** are measured on the sphere.

### Checks and adjustments

Three small faults are handled without changing the source, and each affected shape is reported
([ADR-0072](adr/0072-bound-world-source-imperfections.md)):

- **Land past the top or bottom edge** by at most 0.001 % of the shorter frame side is clipped.
- **Land shared within one continent** counts once. Every shape keeps its ID, role and owner.
- **Narrow overlaps between continents** are given to one of them when they lie within the same
  distance of both edges and cover at most 0.01 % of each shape: mainland before island, then the
  larger shape, then the ID.

Everything beyond these is an error: larger overlaps and overflow, invalid or unassigned shapes.
Correct the source or the ownership; do not enlarge the frame to pass the check.

### Limits

- The SVG may have 8 MiB, 30,000 XML elements, 4,096 shapes and 500,000 points. A saved world may
  have 32 MiB.
- `use`, embedded or external images, nested SVG, scripts and foreign objects must be exported as
  plain paths first. Clipped, masked or open shapes are shown as issues: fix or exclude them.
  Text is kept but is not land.
- Ordinary `DOCTYPE` headers are accepted and nothing is downloaded. Internal DTD subsets, custom
  entities, duplicate IDs and anonymous shapes that cannot be told apart are refused.
- Layer names of Affinity, Serif and Inkscape are recognised.

The [schema](../schemas/world/project-v1.schema.json) owns the format. Other versions,
projections and unknown fields are refused. Import an older world again from its SVG.
