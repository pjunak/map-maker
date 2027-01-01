# Plan

Updated 2027-01-01. This page holds the state of each part, what is open and in which
order it was last planned, and the rules for working through it. What works now is in
[status](../status.md), single open items are in [TODO](../../TODO.md), and what was
learned on the way is on the [decision pages](../decisions/README.md), by area.

**Goal:** interesting maps that look like Earth, a history that can be read and steered
on them, and a world its owner can change by hand, for playing D&D.

**Next step:** the remaining work below is to be analysed again and split into chunks
that can be worked on separately (the owner's request of 2027-01-01). Until then the
order below stands.

## State

| Part | State | Open |
|---|---|---|
| Planet relief ([ADR-0085](../adr/0085-generate-planet-relief-on-a-sphere-mesh.md)) | In use: uplift and erosion on a sphere mesh, plates, volcanoes, basins, ocean floor. Relief stitched from Earth's patches is built for the planet and for regional levels 1 and 2, with the planet's own rivers and volcanoes ([ADR-0193](../adr/0193-relief-may-be-stitched-from-earths-patches.md) to [ADR-0196](../adr/0196-ordinary-volcanoes-have-earths-sizes-and-stand-in-rough-country.md)) | Making stitched relief the only one |
| Climate and water | In use: seasonal temperature, winds, rain, runoff, lakes, rivers, ice | Water and climate gates; rain misses accepted for now |
| Coast | In use: an optional step that adds islands, spurs, headlands, coves and river inlets to a drawn coast ([ADR-0192](../adr/0192-an-optional-coast-step-adds-inlets-and-islands-by-a-strength.md)) | Detail by region; scoring the owner's world on its stepped coast |
| Regional maps | In use: 5 km, 1 km and 200 m levels from blended tiles ([ADR-0086](../adr/0086-regional-planet-detail-from-blended-tiles.md)) | Acceptance by the scorecard; steep ground at 200 m |
| Authoring | In use: geology recipe, version 3, with drawn ranges, rivers, lakes and sea areas ([ADR-0181](../adr/0181-geology-recipe-version-3.md)) | Cases listed in TODO |
| Map views and app | In use: themes, globe, polar views, exports ([ADR-0087](../adr/0087-map-themes-and-projections.md)) | Switching between two builds in one view |
| Acceptance against Earth | Relief and sea gates are scored ([ADR-0180](../adr/0180-accept-the-planet-against-an-earth-scorecard.md)) | Water, climate and regional gates; adoption |
| Living world | A 3,000-year history with pages, search, wards, authored events, overlays, a player version, campaigns and local events | [Its board](living-world/work/README.md#board) |

## Order of work

1. **Stitched relief becomes the only relief.** `eroded` is still the default, and the app
   makes nothing else. Left: a way to hand over `earth_ground.tif` (205 MB, outside Git),
   a reading on Earth's own land, drawn ranges on stitched ground, then rifts and foreland
   basins. The owner's eye is the test: generated patches must pass among Earth's in the
   blind quiz.
2. **Authored geography.** The open cases of drawn ranges, rivers and lakes on regional
   maps and on full-size planets.
3. **Tidy the planet path.** Window relief and waters move from
   `adapters/planet_region.py`, and meander geometry from `adapters/planet_natural.py`,
   into the pipeline, so they can be tested without drawing.
4. **Scorecard.** Water, climate and regional gates, and the tools that rebuild Earth's
   caches.
5. **Regional and local zoom** accepted by that scorecard, parent against child and
   window against window.
6. **Two builds in one view** in the app.
7. **Adoption:** both seeds accepted against the scorecard, and an ADR. From then on
   relief and climate change in announced batches, because the living world pins its
   reference history to one planet build.
8. **The return to what was accepted for now:** every item of
   [that page](accepted-for-now.md) gets a solution or a patch. The
   [outside view](../research/reviews/2026-12-03-outside-view-on-geography.md#6-ideas-ranked)
   names a mechanism for most of them.
9. **Wonders:** more kinds and settings where wanted ([guide](../wonders.md)).

The **living world** runs beside this, in the order of its
[own plan](living-world/README.md). Its next step is a rehearsal at the table, which is
prepared and needs the owner: 45 minutes of play on one town, writing down what the build
could not answer.

## Gates

| Theme | What is measured | Where it stands |
|---|---|---|
| High ground | Land above 1, 1.5 and 2 km, broad high ground, continuity of ranges, each large landmass | The planet passes on both seeds; one landmass of the main seed stands too high |
| Sea floor | Shares by depth, depths past the shelf edge | The shelf share (S1) and the far shallow sea (FS1) miss on both seeds, FS4 on seed 1337, FS5 on both with stitched relief; all accepted for now |
| Regional agreement | Confluences, held plains, lake districts, heights and rivers between levels | Measured by trial scripts only, not yet by the scorecard |

Run with `python -m benchmarks.planet.scorecard BUILD`
([how the bands are made](../adr/0180-accept-the-planet-against-an-earth-scorecard.md),
[latest figures](../research/relief/2026-12-29-stitched-relief-on-the-whole-planet.md)).

## Waiting for the owner

Decisions that other work depends on. Each stands with its details in [TODO](../../TODO.md).

| Decision | What waits for it |
|---|---|
| How is the 205 MB Earth file of stitched relief handed over? That it becomes the only relief is decided (ADR-0193) | Step 1, the app. Work that only concerns eroded relief is not worth starting |
| Which planet carries play? Relief v70 is pinned provisionally since 2026-12-19; stitched relief came after | The reference history, the first real campaign |
| Does a single landmass of the drawn map bind a gate? Are the shelf share (S1) and the far shallow sea (FS1) gates or only readings? | The scorecard's rule ([ADR-0180](../adr/0180-accept-the-planet-against-an-earth-scorecard.md)), adoption |
| The bound for temperature (4 °C proposed) and for mountain ice; does land under the generator's ice count? | The climate gates |
| Does geographic context stay? Nothing reads it | Its command, schema and tool |
| Is the sea floor opened again before step 8? It is closed since 2026-12-05 | Its items in the backlog |
| Do the fixes of regional windows paused on 2026-12-19 go on (lake floors, rivers at the edge)? | Regional agreement |
| What happens when a world in play is built again? | The second step of LW-G3 |
| A licence | Any distribution |

## Before a default is adopted

- **Always, experiments included:** authored inputs stay as they are; explicit units and
  coordinates; seeds that repeat; finite numbers; honest incomplete results; the
  experimental state kept on save and reopen.
- **Before adoption:** measured against Earth on both seeds, checked at both sides of a
  level change, and decided on the whole application, not on a benchmark alone.

## Deliberately deferred

| Deferred | Taken up when |
|---|---|
| A native core | A build must ship without Numba, or a profile shows more than a constant factor to gain |
| A project licence and a licence review | Before any distribution |
| Monthly climate outputs, an energy-balance check, basins below sea level, ice shelves and sea ice | A map or the living world needs them |
| Sediment that spreads sideways with room to subside | Step 8, or sooner if a gate fails on it |
| GIS and mesh exports, authored passes and breaklines | Wanted for use |
| Lake storage, glacial and karst landforms, sediment as material | A finished map shows the need; each with its own ledger |
| Ecology beyond land cover, stronger planetary climate models | After the climate gates |
| GPU work, speculative tuning | Not planned |

## Follow-ups and large checks

- **A defect found while building** is fixed in that step only when it breaks an invariant
  or shows on the owner's world or on an example world. Anything else becomes one line
  under "Accepted for now" on the page of its [area](../decisions/README.md), without
  further measurement.
- **Checks on 3.2M-node builds and on regional levels 2 and 3** run once per batch, not
  per change.
- **The generator is rated on Earth's own shape first, then on the drawn world** (the
  owner's rule of 2026-12-05). A part that is inside its band there is left as it is: a
  miss that shows only on the drawn world belongs to the drawn map. The shelf share is
  the example ([report](../research/sea-and-coast/2026-12-05-sea-depth-refit-and-relief-v68-builds.md#the-generator-on-earths-coastline-a-direct-test-of-s1)).
- **The look is judged by eye**, figures alone missed what the owner saw: before and
  after side by side on a full build, at full-resolution crops and in the overview.
- **A batch** is at most four changes. It also ends before a pause, a hand-over or a
  push.

## Keep this plan current

**With each change,** in the same commit:

1. The affected [TODO](../../TODO.md) items.
2. The change's own record: an [ADR](../adr/README.md) when architecture changes, a dated
   [report](../research/README.md) in the folder of its area for new measurements, with a
   line in that folder's index. Git keeps the results, how they were obtained and the
   steps to obtain them again. Reference data, builds, images and trial scripts stay in
   ignored `artifacts/`; only code that scores a gate belongs in `benchmarks/planet`.
3. The guide of a command or tool whose behaviour changed.

**Once per batch,** in one commit:

4. This page and [status](../status.md).
5. The [decision page](../decisions/README.md) of the area: what was decided, what failed
   and why, what is accepted for now.
6. The indexes ([ADRs](../adr/README.md), [architecture](../architecture/README.md),
   [tests](../../tests/README.md)) and a link check. An ADR that is wholly superseded
   leaves the tree; its number stays in the index.
