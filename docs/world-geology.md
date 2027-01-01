# Authored world geology

A geology recipe (`.geology.json`) says what a planet should be like before it is generated:
the setting, age and height of its land, the kind and depth of its seas, and drawn mountain
ranges, rivers and lakes. The planet treats heights as soft targets and lets erosion shape every
valley ([planet guide](world-planet.md)). These are instructions for a generator, not a
reconstruction of real history.

The recipe is optional: without one, ranges and seas are placed automatically. Wonders are not
geology; they have their own step and file ([wonder guide](wonders.md)). Why things work this
way is in the [authoring decisions](decisions/authoring.md).

## Try it

1. Open a saved world, or import one and assign its continents.
2. Open the **Geology** step and click **Create a geology recipe** or **Open a recipe…**. The
   step's own map replaces the world map while it is open.
3. Select a continent default and choose its **Geological setting**; the line below says what it
   means. **Automatic** leaves the land to the generator. **Crust age** and **Time since uplift**
   are in million years; blank means unknown. Crust older than 1,000 million years erodes more
   slowly, and older uplift leaves lower, smoother ranges. Under **Exact landform (optional)**
   choose plain, hills, plateau or mountains to set heights yourself: **Use starting values** fills
   them in and **Use background terrain** takes them away. Click **Apply changes**.
4. For a smaller area choose **Draw province**, click at least three corners, give a name and
   priority, and apply (or press Enter on the map).
5. Draw [rivers](#drawing-rivers-in-the-app), [lakes](#drawing-lakes-in-the-app) and
   [ranges](#drawing-ranges-in-the-app), and shape the [seas](#editing-seas-in-the-app).
6. Check **Geology coverage**: its colours, areas and the readout under the cursor. The source map
   and any [geographic context](world-context.md) layer can lie behind it.
7. **Save** the recipe, then **Next** goes to Generate. Generation uses the recipe as it stands
   in the step, saved or not. An edit not applied yet stops generation with a message. **Remove
   geology** returns to automatic ranges.

**Editing outlines and lines.** The selected shape shows its points as small squares.

- Drag a point to move it. Click an edge to add a point there, and keep the button down to drag it.
  Point at one and press **Delete** to remove it.
- While drawing, **Backspace** removes the last point and **Escape** or **Revert** drops the draft.
- An edit that would make an invalid shape is undone, and the status line says why.
- **Redraw outline** replaces a province's or river's points; **Delete** removes the shape.
  Continent defaults and the ocean default cannot be deleted.
- A shape may cross the map's left and right edge.
- While a draft is open or a form has unapplied edits, points cannot be edited.
- Each applied change is one Undo step; twenty are kept.

**Selecting.** A click within 6 pixels of a drawn line selects the nearest. Otherwise it selects
what governs that point: the province of highest priority, else the continent default; on water
the province whose sea part holds it, else the ocean default.

**Editing the world afterwards** (names, radius, frame, assignments) keeps the recipe open and it
follows: defaults stay with their continents, provinces stay where they were drawn. Save it
again; the file on disk still names the old world. A recipe of another source map is closed on
import.

### Examples

```powershell
map-maker terrain gui --world examples/world/four-shores.world.json
map-maker world inspect-geology examples/world/four-shores.geology.json
map-maker world planet examples/world/landform-world.world.json --geology examples/world/landform-world.geology.json --output artifacts/landform-demo
```

- [`four-shores.geology.json`](../examples/world/four-shores.geology.json) has an active belt
  across two continents and a rift across the map's edge.
- [`landform-world.geology.json`](../examples/world/landform-world.geology.json) has plain
  defaults, a mountain belt, a plateau and a lowland of higher priority inside it.

`world inspect-geology` checks a recipe and lists its regions with areas, ages and landforms. It
generates nothing. The values are invented, not defaults for another world.

## Values and overlap rules

| Field | Meaning |
|---|---|
| `setting` | `unspecified`, `stable-interior`, `active-belt`, `rift`, `volcanic` or `sedimentary-basin`. |
| `crust_age_ma` | Age of the crust in million years before the present, 0–1,000,000 or `null` (unknown). |
| `rejuvenation_age_ma` | Time since uplift, in the same units. Old crust may be uplifted recently. |
| `evolution_duration_ma` | A wished simulation length (**Recorded only** in the app). Nothing reads it; `--duration-myr` sets the planet's. |
| `landform` | `null`, or a character (plain, hills, plateau, mountains) with base height and relief in metres and a transition in km. |

- **The transition** is the full width of the blend across the province's edge, half inside and half
  outside, measured through land; the coast is not an edge. Land beyond it keeps the planet's own
  uplift and rock exactly.
- **A province replaces the whole profile** of what lies under it, blank fields included.
- **Higher priority wins** (0–100). Provinces of equal priority may touch but not share land; they
  are refused by name. Overlap over water is harmless unless both have sea parts.
- A province outline may cover water, but its land profile counts only on land. One that holds no
  land is kept and reports zero area.

**Limits.** At most 128 provinces of 3–256 corners, without holes. An edge spans at most half the
world's width and a province at most the whole. Corners past the map's edge are stored next to
the one before, beyond the frame. Outlines that cross themselves are refused, not repaired.

## Seas

The recipe shapes the sea floor as provinces shape land
([ADR-0182](adr/0182-the-sea-floor-takes-authored-profiles.md)). Its `sea` field, the **ocean
default**, is required and covers all water no province claims. Each province has a `sea` part, or
`null` to claim no water. The same outline also gives its land profile to the land it covers, so
draw a sea area over water.

A sea profile has a `setting` and five numbers; `null` takes the setting's value or the
planet's own:

| Setting | Floor target | Relief | Transition | Plate structure kept | Fracture zones | Trenches |
|---|---:|---:|---:|---:|---:|---:|
| `automatic` | none | by spreading rate | 200 km | all | kept | kept |
| `shelf-sea` | 80 m | 30 m | 100 km | none | off | off |
| `marginal-basin` | 2,500 m | 300 m | 200 km | 0.3 | off | kept |
| `ocean-plateau` | 2,000 m | 250 m | 150 km | 0.1 | off | off |
| `deep-basin` | 5,000 m | 150 m | 300 km | 0.3 | kept | kept |

| Number | Range | Meaning |
|---|---:|---|
| `floor_depth_m` | 20–7,000 m; shelf sea at most 200 | The area's median depth. The whole floor is shifted to meet it, measured at least 200 km past the shelf edge (anywhere in a shelf sea). A target above 140 m makes the area flat shelf. |
| `shelf_width_km` | 0–1,000 km | From the coast to the 140 m shelf edge. 0 means no shelf. Blank follows the kind of coast. Big rivers still widen it. |
| `slope_length_km` | 10–800 km | Length of the continental slope past the shelf edge. |
| `relief_m` | 0–2,000 m | Roughness (rms) of the floor's texture; the planet's own is about 120–190 m. |
| `transition_km` | 10–1,000 km | Full width of the blend across the area's edge, through water. |

- An area with a setting other than `automatic` decides whether its enclosed sea is shallow or
  deep; elsewhere the seed does.
- The planet's own plateaus, basins, ridges and seamounts keep the setting's share of "plate
  structure" inside an area. Targets are met after them.
- Land, the coastline and the plates never change, and the sea stays at least 20 m deep.
- A coastal trench fades where the shelf is wider than 100 km and is gone at 205 km.

**Checks.** A build refuses, before heavy work, a sea part that covers no water, one with a target
and less than 10,000 km² of water, and two of equal priority that share water. A mesh too coarse
to measure a small area leaves its target unapplied and says so. The manifest lists each area
under `metrics.sea_regions`: target, measured median, and whether it is met within 1 m.

A shallow sea of 60 m in the four-shores example:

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

- Select **Ocean default** in the list, or click water no sea part claims. A province's form has
  a **Sea part**: **Off** or a setting. **Use starting values** fills in the setting's floor,
  relief and transition. Each number shows its unit and range.
- On **Geology coverage** water governed by a sea part is striped in its setting's colour.
- **Apply changes** makes the checks above on the drawn coast. A build also covers land at a
  pole, which can take water a sea part held there.
- **Preview sea floor** shows the depths of the applied recipe in a few seconds, on a
  200,000-node mesh with the Generate step's seed, and each area's target beside its measured
  median. It has no erosion or rivers, so shelves widened by rivers are missing and details
  differ. An edit marks the preview as made with an earlier recipe.

## Rivers

The recipe's `rivers` list (at most 512) holds river courses, source first
([ADR-0183](adr/0183-drawn-river-courses-are-held-as-the-lowest-line-of-their-valley.md)):

```json
"rivers": [
  {"id": "river-silverrun", "name": "Silverrun",
   "vertices": [[110.0, 60.0], [140.0, 72.0], [165.0, 95.0], [172.0, 112.0]]},
  {"id": "river-brook", "name": "Brook",
   "vertices": [[165.0, 80.0], [155.0, 70.0], [140.0, 72.0]]}
]
```

- A river has 2–256 points; its legs are great circles on the planet.
- It starts on land and runs on land to its **mouth**: let the last leg run into the sea, end it
  inside a drawn [lake](#lakes), or end it within 1 km of another river to make it a **tributary**
  (Brook joins Silverrun).
- Rivers may not cross themselves or each other, nor end on each other in a loop. One may run
  through a drawn lake, entering and leaving it at most once.
- These rules are checked before heavy work, and a refusal names the river and the place.

**What the planet does.** Each river is kept the lowest descending line of its own valley during
the whole erosion and on the finished ground. The planet's drainage then follows it. You cannot
draw a river's height or size; the climate and the land it gathers decide them.

- A river drawn across the natural drainage cuts off the rivers that drained that land and can
  become one of the planet's largest. Draw with the slope of the land to keep the rest.
- Across a rising range it cuts a gorge, hundreds of metres to over a kilometre deep.
- Every map shows drawn rivers whatever its river threshold, dashed where they run dry, except
  under ice sheets. Regional, province and local maps hold them too.

**Build size.** A mesh holds a river when its line is at least three mesh spacings long and three
from every earlier river, trunks first. Near a confluence or the coast they may come closer. On an
Earth-sized planet three spacings are about 36 km at 3.2 million nodes, 71 km at 800,000 and
143 km at 200,000. A river the mesh cannot hold is not refused: it drains as the land does, and
the report says which size would hold it.

**Report.** The build prints a line for each river, or only a count above 24:

```text
Ironflow: enforced at this size; the planet's rivers follow 100% of it; where it reaches the sea it drains 19,343,812 km² (65,856 m³/s), 29 km from the drawn mouth; it lies up to 1,223 m below its banks.
```

A river is **honoured** when the mesh held it, the planet's rivers follow at least 95 % of it, and
its water reaches its outlet within two mesh spacings of the drawn mouth. Otherwise the build
completes and prints a warning with the reason:

| Reason | What to do |
|---|---|
| Not enforced at this size | Build at the size named, or draw it farther from the earlier river. |
| Its valley falls lower than the river it joins | Make it fall towards the confluence, join farther downstream, or let it reach the sea. |
| The planet's rivers leave it near …; it reaches its outlet far from the drawn mouth | Look at the place named; a finer build follows more closely. |
| It starts, or its ground falls, below the lake's level | Start it higher, draw it where the land falls all the way to the lake, or end it elsewhere. |

The manifest holds the figures under `metrics.structures.rivers`
([schema](../schemas/world/planet-build-v2.schema.json)).

### Drawing rivers in the app

- **New river** starts a draft: click from the source to the mouth, then press Enter or **Apply
  changes**. A click within 6 pixels of another river puts the point on it, so a last point there
  makes a tributary.
- The list and the form say what each river ends in and which lakes it runs through. Lines have a
  dot at the source and an arrow at the mouth. To add a point on a long curved leg, click near
  the straight line between its ends.
- Changes are checked as a build checks them. A refused new river stays a draft; a refused move
  goes back. A recipe whose rivers or lakes the world refuses still opens, and their forms say
  why.
- For the size chosen in the Generate step the form gives the length and distance a river needs.
  One that would not be enforced is marked in the list and drawn dashed orange with the size it
  needs. These are estimates; nothing is refused for size.
- After generating, the Generate step lists the report lines and warnings of all drawn
  structures, and Explore counts the honoured ones.

## Lakes

The recipe's `lakes` list (at most 64) holds outlines
([ADR-0184](adr/0184-drawn-lakes-are-cut-below-their-lowest-rim.md)):

```json
"lakes": [
  {"id": "lake-mirrormere", "name": "Mirrormere", "always_full": false,
   "vertices": [[175.0, 90.0], [178.0, 90.0], [178.0, 93.0], [175.0, 93.0]]}
]
```

- 3–128 points, on land, not crossing itself. Lakes may not overlap, and names are unique.
- You cannot draw depth or level. `always_full: false` lets the climate fill the lake; `true`
  keeps it full in any climate.

**What the planet does.** The ground inside gets no uplift and wears into a basin. Its bed is
then cut to 100 m below its lowest rim, and the lake fills by its climate or to the brim. It
drains at the lowest point of its rim, so in a dry place it may stay small or closed.

- **A river through a lake** is held down to the lake and again from its outlet.
- **A river ending in a lake** drains into it. Where no drawn river leaves the lake, the planet
  carries the first one on to the sea by the shortest route over land, and the lake's line says
  where. That part is not a drawn river. Where no route exists the line says so, and the lake may
  flood its valley.
- **Another river into such a lake** is never cut below the lake, so it cannot drain it backwards.
  Where its line lies too low to reach the lake, it drains as the land does and is reported as
  not honoured. Maps draw only the part that was held.
- More water through the outlet wears the lake down: a river drawn into Glassmere of the
  four-shores example lowers it from 562 m to 536 m.

**Build size.** A lake needs 8 mesh nodes inside: on an Earth-sized planet about 1,100 km² at
3.2 million nodes, 4,500 km² at 800,000 and 18,000 km² at 200,000. A smaller one is skipped and the
report names the size it needs. A river ending in it is then not enforced; one through it runs on.

**Report.** One line for each lake follows the rivers:

```text
Fullmere: built at this size (always full); level 434 m, 257,890 km² of water covering 100% of its outline; open, flowing out at 905 m³/s.
```

A lake is **honoured** when it was built, water covers at least half its outline, and water
outside covers at most a quarter of the outline's area. Otherwise a warning says what to do: mark
a dry lake always full or move it to more water, draw one whose rim is at the land floor on
higher ground, or build larger. The figures are under `metrics.structures.lakes`.

### Drawing lakes in the app

**New lake** starts a draft: click at least three corners of the shore and apply. The form holds the
name, **Always full (fantastic: water from nowhere)**, the area, and the rivers that end in it or
run through it. Checks, size estimates and marks work as for rivers; a lake that would be skipped
is dashed orange.

## Ranges

The recipe's `ranges` list (at most 64) holds the crest lines of mountain ranges
([ADR-0185](adr/0185-drawn-ranges-replace-the-generated-uplift-under-them.md)):

```json
"ranges": [
  {"id": "range-ashpeaks", "name": "Ashpeaks",
   "vertices": [[150.0, 80.0], [160.0, 82.0], [170.0, 85.0]],
   "crest_m": [3000.0, 4200.0, null], "width_km": 250.0, "foreland": "right"}
]
```

- **Points:** 2–64, at least 100 km apart. Every point is on land and no leg crosses the sea.
- **`crest_m`:** one height for each point, 300–9,000 m. `null` means 3,000 m inside and 2,000 m
  at the ends. A point lower than both neighbours is a **pass**.
- **`width_km`:** 1–800, foot to foot. From 300 km a range is a **composite**: a main ridge with
  a frontal range and foothills on one side and a hinterland range on the other. A narrower one
  is a single ridge.
- **`foreland`:** `left`, `right` or `none`, seen from the first point: the side where a
  composite steps down to the lowland.
- **The crest wanders between your points** by up to about 120 km on a 1,000 km leg and 85 km on a
  500 km one, never more than the width, and passes through every point. Legs under 200 km stay
  straight. The bends come from the seed and the range's ID and are the same at every build size.

**What the planet does.** Within its foot the range replaces the generated uplift of plate belts and
basins, and erosion makes the mountains. Ground beyond keeps its uplift. The crest is measured
in stretches of at most 100 km and its uplift corrected, with the provinces and then by
`--range-runs` extra runs on the final mesh.

- **Accuracy.** After four extra runs all stretches stood within about 1 % rms of their heights,
  a pass up to 3 % high, for ranges away from plate belts. Beside a plate belt the belt's rivers
  hold stretches down (9–11 % rms for a 260 km ridge at 800,000 nodes). Without extra runs ranges
  stand 35–60 % too high.
- **Unreachable stretches.** Where a river cuts through the crest, or glaciers cap it, more
  uplift does not help. The report names the stretch: move the line off the river, draw a pass
  there, or draw it lower.
- **Regional maps** show crests 5–10 % above the planet's, as they do for plate belts, and up to
  19 % on a 200,000-node planet.
- A drawn river may cross a range in a gorge and a drawn lake may lie inside one; those stretches
  are not measured.

**Build size.** A single ridge must be at least 3 mesh spacings wide and a composite 7.5: 36 km and
300 km at 3.2 million nodes on an Earth-sized planet, 71 and 300 km at 800,000, 143 and 357 km at
200,000. A narrower range is **carried**: spread as gentler uplift, not corrected, and reported
with the size it needs.

**Report.** One line for each range follows the lakes:

```text
Spine: shaped at this size as a composite range 650 km wide; after 4 calibration runs on this mesh its crest stands 2.8% rms from its drawn heights over 21 stretches; end 1: 2,559 m for 2,500 m (+2%); summit 2: 4,644 m for 4,500 m (+3%); pass 3: 1,607 m for 1,500 m (+7%); summit 4: 4,034 m for 4,000 m (+1%); end 5: 1,994 m for 2,000 m (-0%); the ranges' calibration added 11 s to this build.
```

A range is **honoured** when it was shaped, every summit and end lies within 5 % of its height and
its stretches within 7 % rms. Passes are reported, not held. The figures are under
`metrics.structures.ranges`.

### Drawing ranges in the app

- **New range** starts a draft: click the crest from end to end and apply. The form has the name,
  **Width** (200 km at first), **Foreland side** and a **Crest heights** row for each point,
  which says whether it is an *end*, *summit* or *pass* and what a blank height gives.
- The map shows what the build will shape: the wandered crest in lilac, passes, and the dotted
  foot. They follow the Generate step's seed. While you drag a point the legs are straight.
- A point added on a leg takes the crest's height there.
- Checks, size estimates and marks work as for rivers. Ranges are checked apart from rivers and
  lakes. A range that would be carried is dashed orange.
- Names that would overlap are moved along their line or left out until you zoom in. The selected
  structure's name, and that of one the size would not honour, always show.

## Converting a version 2 recipe

Version 2 recipes are refused with a message pointing here; there is no loader. Convert one by
hand; the planet it builds is the same:

1. Set `version` to 3.
2. Delete `feature_size_km` and `orientation_deg` from every `landform`.
3. Add the ocean default: `"sea": {"setting": "automatic", "floor_depth_m": null,
   "shelf_width_km": null, "slope_length_km": null, "relief_m": null, "transition_km": null}`.
4. Add `"sea": null` to every province.
5. Add empty `ranges`, `rivers` and `lakes` lists.

## Files and saving

- The [schema](../schemas/world/geology-v3.schema.json) owns the format. A recipe embeds its
  world and a hash of it, and opens only with exactly that world. Recipes are at most 40 MiB.
- Unknown fields, duplicate keys and other versions are refused.
- Saving checks the recipe, writes a temporary file and replaces the old one. If another program
  changed or deleted the file meanwhile, reopen it or use **Save As**.
- Closing, or replacing the world, asks about unsaved work. A pending valid edit is applied
  before saving; an invalid one stops the save.
- Long checks run in the background with **Cancel**. Cancelling or a failure keeps the applied
  recipe and your draft.
