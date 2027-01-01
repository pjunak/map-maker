# Adopting the optional coast step

The [coast proposal](../../adr/0192-an-optional-coast-step-adds-inlets-and-islands-by-a-strength.md)
is available in the World tab and through [world coast](../../world-planet.md#improve-a-planets-coast).
The author chooses whether to save the preview and import that SVG as a new world.
A normal build still uses the author's coast.

## Earth before and after a second build

The [earlier trial](2026-12-11-coast-step-on-earth.md) kept two 3.6 million node
builds on Earth's mesh with seed 20261006 and relief v68. One used Earth's land
smoothed over 25 km. The other rebuilt the planet on the trial's proposed land.
For each one, load the saved surface, add ice to the bed on land, apply the
scorecard's ice-sheet mask and score both global and landmass figures with the
same reference. The paired run took 57 seconds and peaked at 3.47 GiB.

| Measure | Smoothed | Rebuilt | Result |
|---|---:|---:|---|
| Shelf share S1 (%) | 5.757 | 6.490 | Now passes |
| FS4 (m) | 522.716 | 484.859 | Now passes |
| Rough lowland R8 (%) | 13.254 | 14.071 | Leaves the Earth band, stays inside the accepted bound |
| Flat land R4 (%) | 27.939 | 27.368 | Passes both |
| R2 (%) | 15.669 | 14.857 | Already failed by landmass, now misses globally too |

No previously passing required measure became a failure. R1, R2, R3a, R3b,
R11, FS1 and FS2 still fail. The trial's estimate that 82% of inlets retained a
river of at least half the original size belongs to this earlier experiment.
An inlet can become a bay when the next build changes the drainage.

## Checking the shipped stage seed

Run `improve_coast` at strength 1 with the stage seed derived from each master
seed, using the original scout's coast distances, land, receivers, drainage and
majority former-ice mask on the 3.6 million node mesh. Count connected land
bodies of at least 150 km². Areas below are divided by original coast length.
These figures describe the proposed masks before SVG conversion. They use the
new seed stream, so the exact islands differ from the earlier paired trial.

| Input | Seed | Length ratio | New sea (km²/km) | New land (km²/km) | Bodies before | After |
|---|---:|---:|---:|---:|---:|---:|
| Smoothed | 20261006 | 1.658 | 1.79 | 3.55 | 55 | 686 |
| Smoothed | 1337 | 1.605 | 1.85 | 2.66 | 55 | 596 |
| Smoothed | 4242 | 1.670 | 1.92 | 3.24 | 55 | 648 |
| Original | 20261006 | 1.025 | 0.15 | 0.00 | 620 | 620 |

Earth's ratio is about 1.64. The original, already intricate shore gains
about 2.5% in length without gaining islands. The four checks took under a
minute together and peaked at 2.75 GiB.

## Aethelara in the desktop app

Open Improve coast from the World tab, select the 3.2 million node v69 planet
with seed 20261006, preview at strength 1 and save to a fresh SVG. This build
predates the ice mask, so the preview reported ice weighting off. After importing
the proposal on the original frame and sampling its polar treatment, the preview
showed 432,865 to 515,276 km, 246,867 km² of new sea and 266,738 km² of new
land. The count rose from 177 to 400. The saved SVG matched the preview text.
This check took 39 seconds and peaked at 2.21 GiB.

The preview highlights changed mesh samples. It cannot predict the next
build's rivers. Check the result in a drawing editor, especially narrow passages
and coastlines near authored features. Existing islands and the two populations
of added islands share a world-wide detail budget, so a detailed continent can
still reduce the additions on a smooth one.

## 2026-12-15. Reimport on the v70 builds

The [new 3.2 million node builds](../relief/2026-12-15-plains.md#aethelara-rebuilds)
include the former-ice mask. At strengths 1 and 2, cutting inlets on the
main seed left thin polygons that rounded to a line or a point in the SVG.
Reimport rejected one shape at strength 1 and two at strength 2. Applying
the writer's precision to the geometry after cutting and joining removes
collapsed rings before writing. A synthetic test cuts just inside a mainland
edge and checks that both continent owners survive reimport.

Run `world coast BUILD --strength N --output NEW.svg` with the default switches.
The CLI imported each proposal back on its original mesh before saving.
Peak memory was 2.20 GiB per export. At strength 1 on seed 20261006, the
desktop preview and save took 38 seconds and peaked at 2.22 GiB. The saved
file matched the CLI export byte for byte.

| Seed | Strength | Coast before and after (km) | New sea (km²) | New land (km²) | Bodies ≥150 km² |
|---|---:|---:|---:|---:|---:|
| 20261006 | 1 | 432,865 → 512,866 | 239,872 | 259,430 | 177 → 399 |
| 20261006 | 2 | 432,865 → 794,918 | 2,658,738 | 2,468,792 | 177 → 1,438 |
| 1337 | 1 | 433,458 → 523,937 | 272,854 | 532,394 | 181 → 410 |

These are separate proposed drawings. The plains comparison used the original
coast throughout. A new planet built from a proposal may reroute its rivers.
