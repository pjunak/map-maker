# ADR-0182: The sea floor takes authored profiles

- Status: accepted (experimental product path)
- Date: 2026-11-25
- Builds the sea part of the geology recipe of
  [ADR-0181](0181-geology-recipe-version-3.md) on the ocean floor of
  [ADR-0085](0085-generate-planet-relief-on-a-sphere-mesh.md) and
  [ADR-0153](0153-continental-slopes-vary-and-rise-to-the-plates-floor.md). A recipe
  whose sea profiles are all automatic builds exactly what it built before, so the
  relief algorithm stays `sphere-mesh-stream-power-v56`.
- Supersedes [ADR-0077](0077-generate-authored-ocean-depths.md): the stand-alone
  ocean-floor tool is removed (see the revision of 2026-11-25).

## Context

The planet built its sea floor wholly from continental margins and plate age. A
separate ocean-floor tool carried authored depth hypotheses on its own grid, without
plate age, and nothing read its output. On 2026-11-24 the owner decided to control
the sea as the geology recipe controls land and to retire the tool. Recipe version 3
carries the controls (an ocean default sea profile and an optional sea part on each
province) but the planet refused any that was not automatic.

On Aethelara the sea is one connected body (other bodies are 0.01 % of it), so a sea
chosen by clicking a point would select all of it.

## Decision

1. **Areas.** The ocean default governs all water that no sea part claims. A
   province's sea part claims the water inside its outline, by priority as on land;
   sea parts of equal priority may not share water. The resolved regions cover the
   world's water once (area checked on the custom sphere). A sea part that covers no
   water, or that has a floor target and less than 10,000 km² of water, is refused
   before any heavy work. There are no seas anchored by a point.
2. **Blending.** Each area's weight is 1 inside it and falls to 0 across its
   transition, half inside and half outside, by graph distance through water from
   its edge; the coast is not an edge. The weights of all areas and the ocean default
   are normalised to 1 at every water node, so priority, decided first, is never
   undone. A setting's number at a node is the weighted sum over areas.
3. **What the numbers do** (the per-setting defaults and fixed factors are in
   [Seas](../world-geology.md#seas)):
   - an authored shelf width or slope length replaces the procedural noise field;
     delta shelves still widen any shelf but one of width 0;
   - the plate floor keeps the setting's share of its structure about the area's
     median, `median + k (floor - median)`;
   - a target shallower than the 140 m shelf edge levels the area at it, rising from
     20 m at the coast across the shelf;
   - relief is the amplitude of the abyssal hills; hills keep their fade towards the
     coast except in shelf seas;
   - fracture-zone troughs and trenches are scaled by the setting's factors.
4. **Targets are met on the composed floor.** One residual pass adds `(target -
   median) w` to each area, fading in over the first 200 km past the shelf edge. The
   median is taken where the area alone governs the water at least 200 km past the
   shelf edge (all such nodes in a shelf sea), so the target holds there within 1 m,
   slopes, rises, troughs and trenches included. With fewer than 20 such nodes the
   median is taken where the area has at least half the weight, farther than one
   spacing from the coast; with fewer than 5 the target is left unapplied and
   reported as not resolved at this mesh. Seamounts and volcanic islands are drawn
   after, on top of the met floor.
5. **Land and plates never change.** The stage writes water nodes only and keeps them
   at least 20 m deep; the coastline, the plates, sea-floor ages and the trench
   strike field are not touched.
6. **Fast path.** When every profile is automatic with every number blank the floor is
   computed exactly as before, bit for bit.
7. **Report.** The build's metrics and manifest list each authored area under
   `metrics.sea_regions`: target, measured median, the measure used, the nodes
   measured and whether the target is met within 1 m.

## Alternatives considered

- **Seas anchored by a point** (a click picks the water body): selects the whole
  ocean on Aethelara. An editor helper that proposes an outline around water behind a
  narrow opening is left for the editor.
- **A separate list of drawn seas:** a second kind of drawn area beside provinces,
  with its own priorities; sea parts of provinces reuse the land's outlines and rules.
- **Replacing the floor inside an area with a flat depth:** loses slopes, rises and
  trenches at the area's edge and the plate structure the owner may want to keep.
- **Shifting the plate floor only, before composing:** slope, rise and trenches then
  move the area's median off its target; the residual pass on the composed floor meets
  it in one step.
- **Smoothing the profile over land with the mesh smoother:** its step cap shortens
  long transitions on fine meshes; graph distance through water does not.
- **Keeping the ocean-floor tool and letting the planet read it:** a second grid
  without plate age; retired at the owner's request.

## Consequences

- An authored target holds within 1 m of the composed floor's median wherever an area
  is resolved, at any mesh size that resolves it, so two mesh sizes give the same
  area medians.
- Each area blends over its own transition and the normalised weights share the water
  between them, so where two areas meet the narrower transition sets how fast the
  floor changes: a wide transition drawn inside the ocean default (200 km) changes the
  floor over little more than that width at its edge.
- A province outline that crosses the coast also claims that land with its land
  profile; a sea area is best drawn over water.
- Regional maps sample the planet's floor and show the authored floor without further
  work. The sea-floor theme maps crust age, which profiles do not change; depths show
  on the atlas, relief and topographic maps.
- The default depths and reliefs are Earth examples, not fits; the realism package
  checks them against Earth and may change them as a documented default change.
- The editor for sea profiles comes next; until then they are written in the recipe
  file.

## Revision (2026-11-25): the ocean-floor tool is removed

The Geology step now edits sea profiles and previews the sea floor they make, and the
planet builds that floor, so the stand-alone ocean-floor tool of ADR-0077 has nothing
left to do; its result never reached a map. It is removed, and ADR-0182 supersedes
ADR-0077.

Removed:

- the `world_bathymetry*` modules of the domain, pipeline, adapter and application
  layers, and `world_bathymetry_ui.py`;
- the commands `map-maker world bathymetry` and `map-maker world inspect-bathymetry`;
- the **Ocean floor** tool of the World workspace, with its page, its editor window and
  its part of the unsaved-changes guard;
- the schemas `world/bathymetry-inputs-v1` and `world/bathymetry-v1`, the example
  `four-shores.bathy.json`, the bathymetry guide and the tests of all of these.

Kept: geographic context and its commands, tool, schema and guide. It stays a check on
how well a grid resolves straits and islands and a background in the Geology step, and
the helpers the removed code shared with it (`water_topology`, `read_numeric_archive`)
still serve it. Saved `.bathy.json` inputs and bathymetry results no longer open; early
development carries no old-format loaders. Dated reports and ADR-0077 keep their links
to the removed guide and code as a record. Sea profiles are edited in the Geology step, which also previews the sea floor, so the Consequences' note that they are written in the recipe file until an editor exists no longer applies.
