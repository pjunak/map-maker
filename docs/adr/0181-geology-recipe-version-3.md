# ADR-0181: Geology recipe version 3 carries seas, ranges, rivers and lakes

- Status: accepted (the planet builds every part: seas ADR-0182, rivers ADR-0183, lakes
  ADR-0184, ranges ADR-0185)
- Date: 2026-11-25
- Extends the authored geology of
  [ADR-0076](0076-author-world-geology-inputs.md); schema
  [`geology-v3`](../../schemas/world/geology-v3.schema.json) replaces `geology-v2`.
- Carries the work [ADR-0179](0179-retire-the-local-composed-generator.md) moved to
  the planet path: drawn mountain ranges, river courses and lakes, and an authored sea
  floor that replaces the ocean-floor tool.

## Context

A geology recipe held continent defaults and priority provinces of land. The owner
also wants to say where a range runs and how high it stands, where a river flows,
where a lake lies and what kind of sea an area is: a shallow shelf sea, a marginal
basin, an ocean plateau or a deep basin. The local composed generator had drawn
ranges, rivers and lakes (ADR-0179); the planet had none, and its sea floor is
wholly procedural.

The landform settings also carried `feature_size_km` and `orientation_deg`. The
local generator read them; the planet never did, and the Geology step said so beside
the two inputs.

## Decision

1. **One recipe.** The `.geology.json` recipe, version 3, carries beside its continent
   defaults and provinces:
   - `sea`, the **ocean default**: the sea profile of all water no province claims,
     required and never null;
   - a `sea` part on every province: a sea profile, or `null` to claim no water;
   - `ranges` (at most 64), `rivers` (at most 128) and `lakes` (at most 64), each
     with an ID prefixed by its kind and a unique name, placed on the source map like
     a province (anchored in the frame, unwrapped across the seam).
2. **What each will mean when built.** Each kind lands with its own package, ADR and
   report, which hold the detailed decisions and the trials behind them:
   - a **sea profile** names a setting (automatic, shelf-sea, marginal-basin,
     ocean-plateau or deep-basin) and optional floor depth, shelf width, slope
     length, hill relief and transition; areas blend across their edges, and an
     automatic profile with nothing set is today's procedural floor;
   - a **range** is a crest line with a height per vertex, a width and a foreland
     side; it replaces procedural uplift under it and is calibrated to its crests;
   - a **river course** runs from source to mouth and the planet's rivers follow it;
     a river may end in the sea, in a drawn lake or on another river, never in a loop;
   - a **lake** is an outline the planet keeps as a basin, full whatever the climate
     when marked so.
3. **Validity and size are separate.** The recipe refuses only what is invalid at
   any build size: numbers out of their ranges, malformed IDs, lists over their
   limits, range vertices closer than 100 km, a crest height missing for a vertex,
   rivers ending on each other in a loop. Whether a
   structure lies on land and how large a build must be to honour it are checked by
   the package that builds it, against the world; a structure too fine for a build is
   carried or skipped and reported, never refused.
4. **Refused until built.** A planet build refuses, before any work, a recipe with a
   non-automatic sea profile or any range, river or lake, naming what it cannot build
   yet; the application checks before the run and the pipeline's base generation
   checks again. Each package withdraws its own kind with a one-line change
   (`NOT_BUILT_YET` in `domain/world_geology.py`). A recipe that uses none of them
   builds exactly the planet it built before; the relief version does not change.
5. **Two landform fields go.** `feature_size_km` and `orientation_deg` leave the
   landform settings, the reader, the editor, the schema, the examples and the guide:
   the planet never read them, and a range's direction is now drawn as a range.
6. **No loader for version 2.** A version 2 file is refused with a message naming
   the conversion, which the guide describes; existing recipes are converted once,
   by hand or a throwaway script outside the repository (ADR-0027).

## Alternatives considered

- **Seas anchored by a point,** each sea filling the water connected to it: the
  owner's sea is one connected body, so a point cannot tell one sea from another; a
  sea is a drawn area's sea part, resolved by priority like land.
- **A separate document per kind** (seas, ranges, rivers, lakes beside the geology
  and wonder documents): each would retain its own world identity and editor
  lifecycle, while all of them share the provinces' frame, priorities and editing,
  and a river ends in a lake of the same recipe.
- **Keep the two landform fields for later use:** a drawn range says more than a
  province's direction, and early development keeps no unused settings.

## Consequences

- Version 2 recipes no longer open; the two examples are version 3. Converted
  recipes build the same planets, and their input identity changes because the
  document does.
- The editor opens, edits and saves a recipe holding seas, ranges, rivers and lakes
  without losing them, but offers no controls for them until their packages land.
- Regional maps of builds with rivers wait for the rivers package's regional remedy.

## Refinement, 2027-01-01

A recipe holds up to 512 rivers instead of 128, for the rivers the coast step adds
([ADR-0192](0192-an-optional-coast-step-adds-inlets-and-islands-by-a-strength.md#refinement-2027-01-01-rivers-held-in-inlets)).
