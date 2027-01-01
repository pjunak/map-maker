# Rivers held in inlets - 2027-01-01

The coast step now saves the rivers of its inlets with the new coast, as drawn rivers, and the
next build holds them. On Earth's coast this brings the inlets that keep their river from 73 to
81 %, past the gate of four in five, and on Aethelara's 82 % keep it
([ADR-0192](../../adr/0192-an-optional-coast-step-adds-inlets-and-islands-by-a-strength.md#refinement-2027-01-01-rivers-held-in-inlets)).

## The problem

An inlet is cut along a river of a finished planet. A build on the new coast runs plates,
uplift and erosion again, and by itself its rivers leave a quarter of the inlets
([measures](2026-12-31-headlands-and-deltas.md#the-second-builds-rivers)).

## What is held

For each inlet, the main stem of the largest river entering it: from the inlet upstream along the
largest tributary, to where it drains a tenth of what it does at the inlet, or 1,500 km². Inland a
stem stops three mesh spacings short of a larger one, the distance at which a mesh tells two
courses apart ([ADR-0183](../../adr/0183-drawn-river-courses-are-held-as-the-lowest-line-of-their-valley.md)).
Stems of fewer than four nodes on land are left out, since the build could not hold them.

## On Earth

The step's land of seed 1337 at strength 1 (844 inlets), built again at 3.6M nodes. Share of inlets that
receive a river of half the size the first build had at their head:

| Inlets | Count | Nothing held | The 128 largest held | All 539 held |
|---|---|---|---|---|
| all | 844 | 73 % | 75 % | **81 %** |
| 1 node | 359 | 62 % | 65 % | 74 % |
| 2 or 3 nodes | 218 | 73 % | 74 % | 77 % |
| 4 nodes or more | 267 | 87 % | 90 % | 94 % |
| river of 20,000 km² or more | 105 | 57 % | 81 % | 87 % |
| river of 100,000 km² or more | 32 | 56 % | 84 % | 84 % |

- **Honoured:** 125 of 128, and 522 of 539.
- **The land stays as it was:** its mean height is 461 m against 469 m, its median 318 m against 330 m, and 6 %
  of it moves by more than 100 m. Half of the held rivers lie less than 52 m below their banks, nine
  in ten less than 291 m; the deepest cut is 2,142 m.
- **The recipe's limit** of 128 rivers was too low, so it is 512 now. The checks of 182 rivers take under a second.

One seed. The gate is passed by less than a point.

## On Aethelara

The step at strength 1, built again at 3.2M nodes (stitched relief, seed 20261006) with the 180 inlet
rivers it holds, and without the volcanic islands of the first build. No build without held rivers
was made, so what holding adds is known from Earth only.

| Inlets | Count | 180 held |
|---|---|---|
| all | 273 | **82 %** |
| 1 node | 87 | 80 % |
| 2 or 3 nodes | 95 | 85 % |
| 4 nodes or more | 91 | 80 % |
| river of 25,000 km² or more | 49 | 88 % |
| river of 100,000 km² or more | 21 | 90 % |

All 180 are enforced and 173 honoured. Half of them lie less than 46 m below their banks, nine in ten
less than 313 m; the deepest cut is 1,099 m.

## Limits

- A third of the inlets get no held river: theirs are too short for the mesh or too close to another.
- Held rivers are drawn rivers, so every map shows them, also those below its river threshold.
- A recipe keeps 64 places free for the author's own rivers, so at most 448 are held.

## Rerun

`artifacts/research-notes/inlet-rivers/`, through the guard: `build.py NAME MOST` is the second build on Earth (9
minutes, 6 GiB), `score.py NAME...` scores it, `aeth.sh` builds Aethelara and `gate.py` scores it.
