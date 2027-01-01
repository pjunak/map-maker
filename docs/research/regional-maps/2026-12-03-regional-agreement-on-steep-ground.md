# Regional agreement on steep ground

2026-12-03. Question: do overlapping province tiles on steep ground draw different
valleys, does it show in the finished maps, and should the tiles be reworked so that
overlapping tiles share their context? This is D1 of the
[outside view's review](../reviews/2026-12-03-outside-view-on-geography.md#9-a-third-model-blind-and-with-the-repository)
and the regional line of the plan's
[missing mechanisms](../../strategy/README.md#now-the-gates-missing-mechanisms). The
[tile calibration miss](2026-11-10-tile-calibration-miss.md) had found a steep province
pair whose two tiles took different courses (planet v31, tiles v25); the review read it
as tiles that erode without a shared context.

Everything was measured on the owner's 3.2M-node planet of relief v56 (seed 20261006,
`planet-3200k-v56-rift`, kept outside Git), with tiles `planet-blended-tiles-v43` and,
for the lake rule that landed, v44. Level names: region (level 1, 5 km spacing, 600 km
tiles), province (level 2, 1 km, 120 km tiles), local (level 3, 200 m). The scripts,
logs, figures and the working note `Z3-trace.md` are in the ignored folder
`artifacts/research-notes/gates-batch-2026-12-03/z3/`.

## Outcome

1. **On steep ground overlapping province tiles do take different valleys, but rarely
   at the size a map draws.** On four summit pairs in four ranges, 1 of 22 streams
   parts at 200 km² (the province map's river threshold), 14 of 93 at 24 km² and 50 of
   333 at 6 km². The one split at 200 km² runs up to 3.2 km apart over about 15 km and
   rejoins where both leave the overlap. The tiles' heights disagree far more: 19 to
   100 m RMS (p99 74 to 420 m), 2 to 10 times the 10 m target. The 2026-11-10 site is
   lowland on v56; there no stream parts and the tiles agree within 0–11 m.
2. **The tiles part in their first erosion runs, from identical inputs on the
   overlap.** Target, start surface, channels and final correction are the same in both
   tiles; each tile's own extent (upstream ground, edge inflows) and its own uplift fit
   differ. Without the fit the tiles grow summits of 12–19 km and differ by 1.2–1.9 km
   RMS, so the fit narrows the difference rather than causing it. The planet's
   steep-channel term is the main term the tiles lack: alone it removes about 90 % of
   the overshoot. But putting the planet's terms into the tiles made agreement worse
   (122 to 207 m RMS), and a start fit consistent with the tiles' own law helped two
   pairs and hurt two others.
3. **Finished province windows of the same steep ground agree: 0.3 to 1.1 m RMS**
   (p99 0.7–4.7 m), the same courses, and no visible blend band. The blend of the tiles
   hides their disagreement. What still differs between windows follows each window's
   routing reach (1.25 window radii): one parent lake drawn in one window only, river
   heads, and the test that calls a hollow a pond.
4. **The lake is fixed** (tiles v44,
   [ADR-0092 revision](../../adr/0092-regional-lakes-fill-the-regional-relief.md#revision-2026-12-03-within-the-parents-outline-the-level-holds-the-water)):
   within the parent's lake outline the parent's level holds the water. Lake drawn in
   one window only on shared ground falls from 2.51 % to 0.84 % of the lake area.

**Decisions** taken on these results:

- The general tile rework is **parked**. The raw-tile disagreement is accepted for now;
  it would matter only where a level reads one tile without the blend.
- The planet's steep-channel and snowline terms in the tiles: **not adopted**. The
  changed start fit of the tiles' correction: **not adopted**.
- Parent lakes held within their outline: **adopted** (v44). The rules "cover", "rim"
  and "rimall": rejected.
- River heads cut by the routing reach and the pond test's dependence on where inflows
  enter: [accepted for now](../../strategy/accepted-for-now.md#agreement-of-regional-maps).

## Method

Every run went through `tools/heavy.py`; the largest peak was 3.6 GiB.

- **Tiles with their stages kept** (`z3tiles.py`). The tiles of a pair are built as the
  product builds them, keeping the target, the start surface, each of the six erosion
  runs, the closure and the final surface. Nothing goes into the product's tile cache.
- **Overlap.** Nodes where both tiles weigh 0.25 or more. Heights compared there.
  Streams are followed from every channel entry into the overlap down both tiles'
  receivers; a stream "parts" when the two courses lie more than 1.5 spacings apart.
  Valley floors are compared both ways (each tile's channel nodes to the other's
  nearest), and "one-tile" channel nodes are those with no channel of the other tile
  within 1.5 km (`z3pair.py`, `z3extra.py`).
- **Steep pairs** (`z3pick.py`). Relief of the planet surface in 0.5° bins; steep nodes
  are land in bins at the 99th percentile of land-bin relief; each goes to the pair of
  its two heaviest tiles; pairs ranked by steep nodes and kept more than 1,000 km apart.
  All four province pairs are summit ground (overlap median 1.1–3.4 km). At 120 km
  tiles an overlap holds only 7–11 steep planet nodes, so the ranking is coarse.
- **Controls.** `one`: the uplift correction held at 1 (no fit); `start`: the analytic
  start fit alone. Tile steady states (`z4ss.py`): the first erosion run rerun with one
  of the planet's terms switched in, in memory. The full tile pipeline with terms
  patched in (`z4tiles.py`).
- **Finished windows** (`z5win.py`, `z5cmp.py`). Three province windows (25 km radius,
  512 px, about 98 m pixels) per pair, built in process: two overlapping by half over
  the blend band, the third on the band shifted 16.7 km across it. Compared on shared
  land: heights, river pixels more than 1 km from the other window's, lakes in one
  window only; seams inside the third window, in the band (tile weight share 0.2–0.8)
  against both sides.
- **Window waters** (`z6diag.py`). The same windows rebuilt with each routing cell's
  ground, routing and waters saved, and with candidate lake rules patched in memory.
  Lake sites: five planet lakes of 300–5,000 km² (every 34th by id) and three basin
  floors, three windows each, 16.7 km apart.

## 1. Do overlapping tiles take different valleys?

**At the 2026-11-10 site** (129.966° W, 1.862° S), now low ground on v56: no stream
parts, 0 of 152 at region level and 0 of 109 on six province pairs; valley floors 0 km
apart at the median and p90; heights 0–11 m RMS. The 2026-11-10 split is not reproduced
on the current planet and code.

**On steep ground** (final surfaces):

| Pair (range) | Overlap h p50 / max m | dh RMS / p99 / max m | Share > 10 m | Streams parting at 200 / 24 / 6 km² |
|---|---|---|---:|---|
| 7776/7920 (61° E) | 3,410 / 4,765 | 100.5 / 420 / 695 | 73 % | 0 of 4 / 9 of 31 / 23 of 95 |
| 7428/7572 (88° E) | 3,265 / 5,314 | 32.6 / 119 / 141 | 40 % | 0 of 6 / 0 of 15 / 2 of 66 |
| 14071/14304 (129° W) | 2,422 / 4,351 | 75.2 / 252 / 453 | 57 % | 1 of 4 / 2 of 27 / 18 of 107 |
| 17390/17534 (141° E) | 1,107 / 1,833 | 19.1 / 74 / 93 | 30 % | 0 of 8 / 3 of 20 / 7 of 65 |
| Region 532/566 (72° E) | 1,711 / 3,983 | 32.6 / 177 / 330 | 21 % | none at 2,000, 600 and 200; 10 of 354 at 24 |

- Parting courses lie 1–15 km apart; at 24 km² valley floors are 0–3.2 km apart at p90
  and 3.9–14.4 km at most. On 7776/7920 most parting streams start as heads of under 25 km².
- At 200 km² one tile alone carries a channel along 39 % of 7776's channel nodes and
  21 % and 15 % on 14071/14304 (stretches up to 13.7 km); 0–5 % elsewhere.
- On the region pair the ten parting streams start at ridge-top heads of 31–121 km²,
  nine of them in one patch, the patch of the largest height difference: divides and
  heads moving, not two courses of a drawn river (a region map draws rivers from
  2,000 km²).
- Against the 2026-11-10 steep pair (p99 43 m, 236 m after the relief-keeping
  correction), p99 is above 43 m on all four pairs and above 236 m on two.

## 2. Why the tiles part

**The stages.** On the overlap every input is identical in both tiles: target, start
surface (0.0 m RMS), land, fixed nodes, the final correction field, and the channels at
the start. What differs lies outside the overlap: each tile's own upstream ground and
edge inflows (7776 takes 32,890 km² through its edge where 7920 takes 1,919 km²) and its
uplift fit. On 7776/7920 both tiles overshoot the target by about 2.8 km on the overlap
in the first erosion run and differ by 977 m RMS; the fit's iterations pull them back
(358, 263, 204, 161, 154 m over the next five runs) and the closure leaves 100 m. Courses
that moved in the first runs stay moved. On 14071/14304: 231 m, 300 m at the third run,
75 m at the end.

**The controls** (overlap after the last stage):

| Pair, control | Overlap h p50 / max m | dh RMS / p99 m | Parting at 200 / 24 / 6 km² |
|---|---|---|---|
| 7776/7920, no fit | 12,095 / 17,963 | 1,867 / 5,564 | 3 of 9 / 18 of 32 / 54 of 110 |
| 7776/7920, start fit alone | 6,238 / 8,690 | 977 / 2,421 | 0 of 3 / 13 of 32 / 48 of 113 |
| 7776/7920, as produced | 3,410 / 4,765 | 100 / 420 | 0 of 4 / 9 of 31 / 23 of 95 |
| 14071/14304, no fit | 6,646 / 18,831 | 1,158 / 3,865 | 0 of 5 / 3 of 31 / 19 of 94 |
| 14071/14304, start fit alone | 3,194 / 8,725 | 231 / 928 | 1 of 7 / 6 of 27 / 13 of 91 |
| 14071/14304, as produced | 2,422 / 4,351 | 75 / 252 | 1 of 4 / 2 of 27 / 18 of 107 |

So the review's reading, that the fit leaves the valley's position free, does not hold:
the tiles part in the erosion itself and part most without the fit.

**The tile's steady state.** The first erosion run with the planet's uplift and no fit,
one term of the planet's law at a time (mean excess above target on the tiles' summit
third, four tiles; overlap dh RMS on the two pairs):

| Variant | Summits above target | dh RMS 7776/7920 / 14071/14304 |
|---|---|---|
| As produced (linear stream power, 1 km mesh, A0 24 km²) | 6.2–7.3 km | 1,867 / 1,158 m |
| Steep-channel term (k_c 190) | 0.74–0.79 km | 348 / 431 m |
| Planet's snowline | 2.1–3.9 km | 471 / 358 m |
| Planet's river length scale (0.56 at 1 km) | 2.7–3.2 km | 1,509 / 226 m |
| Process area of the region level (600 km²) | 2.4–3.2 km | 1,558 / 233 m |
| A 2 km mesh | 4.6–5.7 km | 2,412 / 1,066 m |
| Steep-channel term and snowline | 0.56–0.78 km | 366 / 431 m |

The steep-channel term removes about 90 % of the overshoot: without it a tile's channels
must steepen until erosion balances uplift, where the planet's stop near k_c. The
length scale overcorrects at 1 km when added to it (summits 0.6–1.3 km below target),
being an extrapolation below the meshes it was measured on.

**The full tile pipeline with the changes patched in** (overlap dh RMS / p99 after the
closure):

| Variant | 7776/7920 | 14071/14304 |
|---|---|---|
| As produced | 100 / 420 m | 75 / 252 m |
| Steep-channel term and snowline | 207 / 572 m | 161 / 564 m |
| The same, with a start fit for the steep law | 128 m | 130 m |
| The same, start correction 1 | 190 m | 95 m |
| The same, with the linear start fit | 122 / 410 m | 128 / 472 m |
| Tiles' own law, linear start fit ("lin") | 87 / 317 m | 53 / 196 m |

- **The planet's terms in the tiles: not adopted.** The tiles' uplift fit models a
  linear law: its start fit cuts uplift towards its floor although the steep law needs
  about 0.85, and its iterations predict a linear response. With the law changed and
  the fit not, agreement is twice as bad; a fit that follows the nonlinear law in every
  part is a larger change with no evidence here that it reaches the target. With
  identical uplift on the overlap the steep law's first run already differs by
  350–430 m RMS: once the level is right, the difference comes from each tile's own
  extent and correction, not from the law.
- **The linear start fit: not adopted.** The produced start fit is exp(ratio) clipped
  to a factor of 3, which cannot reach the 0.1–0.2 the tiles' law needs; "lin" takes
  the unclipped least-squares ratio of wanted to settled relief. On three more pairs:

  | Pair | As produced, dh RMS / p99 / max m | "lin" | Parting at 200 / 24 / 6 km² |
  |---|---|---|---|
  | 7428/7572 (summit) | 32.6 / 119 / 141 | 137.1 / 499 / 735 | 0/0/2 → 2/4/38 |
  | 17390/17534 (summit, low overlap) | 19.1 / 74 / 93 | 19.0 / 77 / 91 | 0/3/7 → 0/3/8 |
  | 16134/16367 (lowland) | 11.0 / 46 / 85 | 18.0 / 83 / 142 | 0/0/1 → 0/0/1 |

  It helps two pairs (100 → 87 and 75 → 53 m), leaves one unchanged and makes two
  worse, one four times. In finished windows it changes agreement by nothing (section
  3) and redraws the map by 105–124 m RMS, with 6–22 % of river pixels moved more than
  1 km. It is a different map of the same ground, not a better-agreeing one. The
  regional tests' overlap, nesting and agreement tests would pass with it (9 of 9).

## 3. Finished windows

Two finished province windows of the same ground, as produced (12 window pairs on the
four summit pairs; shared land 758–942 km² a pair):

| Pair | Raw tiles dh RMS | Windows dh RMS / p99 / max m | Share > 10 m |
|---|---:|---|---|
| 7776/7920 | 100 m | 0.6–1.0 / 2.7–4.4 / 15–21 | 0.0–0.1 % |
| 7428/7572 | 33 m | 0.6–0.7 / 2.3–3.1 / 10–14 | 0.0 % |
| 14071/14304 | 75 m | 0.9–1.1 / 4.0–4.7 / 22–29 | 0.0–0.1 % |
| 17390/17534 | 19 m | 0.3–0.4 / 0.7–1.5 / 20–22 | 0.0 % |

- **Heights agree within the 10 m target.** A window samples one blend of the tiles,
  fixed to the sphere, so two windows show one surface; what is left is resampling and
  display detail at single pixels.
- **Courses are the same** (within 250 m both ways). What differs are stretches drawn
  in one window only, 1–9 % of one window's river pixels, up to 1.7–6 km, with 0 % the
  other way: river heads (section 4).
- **The blend band is not visible.** In the window on the band, 1 km relief, slope and
  drawn-river density in the band lie between or within the two sides' values (within
  about 10–15 %); D8 channels stand 0.3–1.0 points denser in the band on three pairs, a
  slight excess of short channels, not a line. The four hillshades show no seam, step
  or smoothed strip, and rivers cross the band's edges without a kink.
- **The split at 200 km²** of 14071/14304 does not show as two valleys: in all three
  windows over it one tile's course is a valley (floor 24–36 m below the ground 1 km to
  either side) and the other's crosses a sill of about 60 m; the windows agree within
  10 m along both.
- **One exception, a lake:** on 17390/17534 one window draws about 75 km² of lake on
  shared ground where the other two draw lowland with a river through it. Heights there
  agree (0.4 m RMS).

**Reasoning for parking the tile rework.** A viewer sees finished windows, and those
agree in height to about 1 m, keep the same courses and show no band, on the four
steepest pairs found. The raw-tile disagreement (19–100 m RMS, short valley splits)
would matter only where a level reads one tile without the blend, or at the local level
if its tiles read one province tile (not checked). Closing it would need context shared between tiles (corrections fitted once per
level and shared by overlapping tiles, or overlap heights from one tile as the other's
boundary condition); neither was tested. What differs between windows is not tile
context but window-centred work, taken up below.

## 4. What depends on the window

**The lake** (17390/17534). It is the parent's lake 152 (6,067 km², level 1,014.7 m),
one of a chain of rift lakes, whose tiles hold its bed 21 m (p50) to 245 m (max) below
the level. On the 7,438 routing cells in question both windows have the same ground,
parent level, cover and sites. In the window that drops the lake the basin's routed path
leaves across the routing rim at a sill of 972.3 m, at a point that lies inside the
parent lake: the rim, walled at its highest inside neighbour, opens an outlet 42 m below
the level, and the spill test then drops the whole lake. That window walls 687 rim cells
in the lake's core below its level; the window that keeps the lake, none.

- **How common.** On eight further sites (five planet lakes, three basin floors, 24
  windows) no lake over 1 km² is drawn in one window only. The rim cuts a lake's core
  below its level in 10 of the 15 lake windows, but those lakes stand on flats the tiles
  hold at the level (core ground 0 m below it at p50 and p90), so every window decides
  alike. Exposed is a parent lake whose tiles hold its ground more than the 2 m shore
  tolerance below its level, cut by a window's reach.
- **A doubled reach** (`ROUTE_PAD` 2.0) moves the problem: both windows reach the
  tiles' real sill, 1,006.5 m, 8.2 m below the level, and both drop the lake; and a new
  one-window pond of 74.4 km² appears (below).

**Lake rules tried** (36 windows: the summit pairs and the eight sites; lake drawn in
one window only on shared land, summed over window pairs):

| Rule | The 17390 case | Lake in one window only | Lakes the windows had agreed on |
|---|---|---|---|
| As produced (v43) | one window only (0.6 / 75.9 km²) | 135.0 of 5,372 km² (2.51 %) | |
| "cover": no spill test, water only within the parent's cover | fixed | 40.0 of 5,606 km² (0.71 %) | lake 0 −13 / −296 / −445 km², lake 162 −10 / −53 / −289 km², lake 115 +204 / +441 / +491 km² |
| "rim": the rim walled at level + 2 m inside the cover | not fixed (0.0 / 75.9 km²) | 125.6 of 5,372 km² (2.34 %) | lake 69 +9.6 km² in one window |
| "rimall": every rim cell walled at the nearest lake's level + 2 m | fixed | 42.9 of 6,307 km² (0.68 %) | lake 115 +283 / +763 / +920 km², lake 162 up to +28.7 km² |
| "union": no spill test within the cover, the spill test beyond it (adopted, v44) | fixed (0.1 / 0.3 km²) | 50.5 of 6,024 km² (0.84 %) | lake 115 +204 / +441 / +491 km²; lakes 69 and 162 within 7 km²; the rest unchanged |

Heights were unchanged under every rule (0.00 m in every window). The "rim" runs left out
the two lakeless pairs (30 windows).

**Reasoning for the rule.** "Cover" removes up to 445 km² of lake that the tiles hold on
flats at the level beyond the parent's outline. "Rim" fails because the tiles' low
ground reaches beyond the outline and the water leaves across it. "Union" and "rimall"
both close the case, but grow lake 115 in all three of its windows. "Rimall" shows why:
lake 115 is lost across the rim in all three windows alike (they lie within 33 km of
each other), so its agreement before was the same dependence on the reach, not a sill of
the tiles that every window sees. "Union" puts the parent's lake where the parent has it,
as the zoom rule asks (a finer map generates from the level above and does not edit it),
needs no routing inside the outline, and changes less than "rimall". Its cost: a lake
can stand where the tiles' own ground would drain it (8.2 m on lake 152). A synthetic
test holds the case: a bed 40 m below the level, one window that holds the basin and one
whose rim crosses the bed; before the rule they shared no lake pixel, now both draw it.

**River heads.** The one-window stretches of section 3 are heads of rivers whose
catchment at that point is 135–190 km² in the window that draws them and 20–35 % smaller
in the other, the share of that catchment beyond the other window's routing reach. The
parent brings nothing in for such ground (a catchment of a few hundred km² is about one
parent node, 141 km² at 3.2M nodes). With the 200 km² threshold the head starts 1–6 km
further down. A doubled reach drew the heads of 17390/17534 in both windows, at about
twice the time per window (38–66 s against 16–31 s) and 3.6 instead of 3.0 GiB.

**The pond test.** A hollow counts as filled with sediment when its volume is small
against its catchment's yield, and the catchment includes the parent rivers that enter
where a window's reach crosses them. With the doubled reach one window drew a 74.4 km²
pond (a hollow 41–164 m deep in the rift) that the other drew as plain: the same ground,
depth and spill, but a catchment of 12,274 km² against 45,193 km² at the spill, because
a 40,000 km² parent river enters where each reach crosses it.

Both stay as they are, [accepted for now](../../strategy/accepted-for-now.md#agreement-of-regional-maps).

## Not determined

- Level-3 windows. The province courses do not sample a local window's 200 m floors;
  a check needs the local window's own rivers routed and compared.
- Whether the tiles' own ground drains lake 115 at a sill beyond 31 km. The run with a
  doubled reach needs 4.8 GiB and was refused twice (1.9–2.0 GiB free).
- The run-by-run cause of the first run's overshoot is separated by term (section 2)
  but only on two pairs; the lowland pairs were run only for the start fit.
- Why the same province window through `map-maker world region ... --workers 1`
  stalled at "Level 1 detail tiles: 0 of 4" for 5 minutes under the guard, while the
  call in process ran in 0.8 min.
- Heads with the doubled reach on 7776/7920 and 7428/7572.
- Whether the blend's height difference on summit ground reads as a seam in a picture at
  other window sizes; only the four 25 km windows on the band were looked at.

## Reproduce

From the repository root. `Z` is `artifacts/research-notes/gates-batch-2026-12-03/z3`,
`B` is `artifacts/aethelara/planet-3200k-v56-rift`, `P` is `.venv/Scripts/python.exe`,
and `G` is `$P tools/heavy.py --timeout 6 --memory 5 -- $P`. Level-1 parents are built
into `$Z/cache/` on first use.

- Pairs: `$G $Z/z3pick.py $B` (0.4 min, 2.6 GiB) → `pick-l1.txt`, `pick-l2.txt`.
- Tiles with stages: `$G $Z/z3tiles.py $B 2 60.944 30.030 7776 7920` (also
  `88.257 31.552 7428 7572`, `-128.569 5.534 14071 14304`, `140.592 -6.394 17390 17534`;
  region `1 72.172 6.645 532 566`; the 2026-11-10 site `2 -129.966 -1.862 16134 16367`);
  7–24 s a tile, 2.7 GiB. Controls: add `--control one|start`.
- Comparison: `$G $Z/z3pair.py 2 7776 7920 --thr 200,24,6`,
  `$G $Z/z3extra.py 2 7776 7920 --thr 200,24,6 [--control ...]`,
  `$G $Z/z3inputs.py 2 7776 7920` (region: `1 532 566 --thr 2000,600,200,24`).
- Steady states: `$G $Z/z4ss.py $B base,steep,snow,len,a600,a181,uscal,ufit,s2km`
  (1.5 min, 3.6 GiB) and the combinations (`steep+snow`, `steep+snow+len`, ...).
- Full pipeline with terms: `$G $Z/z4tiles.py z4a steep+snow $B 2 60.944 30.030 7776 7920`
  (`z4b steep+snow+lin`, `z4c lin`, `z4d steep+snow+start1`, `z4e steep+snow+steepsteps`;
  about 1 min a pair, 3.6 GiB), then `$Z/z4stages.py` and `$Z/z4cmp.py`.
- Finished windows: `$P tools/heavy.py --timeout 8 --memory 6 -- $P $Z/z5win.py $B prod 7776 7920`
  (one pair a run, 1–2.5 min, 3.1 GiB; `lin` builds its tiles into `cache-lin/`), then
  `$P tools/heavy.py --timeout 6 --memory 3 -- $P $Z/z5cmp.py prod 7776 7920 7428 7572 14071 14304 17390 17534`
  and `$Z/z5pl.py` for the map change of "lin".
- Window waters: `$G $Z/z6diag.py $B 17390 17534` (0.9 min, 3.0 GiB; `Z6FIX=cover|rim|rimall|union`
  patches a lake rule, `Z6PAD=2` doubles the reach, 1.5 min, 3.6 GiB); sites
  `$Z/z6sites.py $B 5 3` (0.5 min, 2.7 GiB), then `z6diag.py --at TAG LON LAT` per site
  (2.3 min, 3.0 GiB); measures `$Z/z6eval.py`, `$Z/z6pairs.py`, `$Z/z6count.py`,
  heads `$Z/z6riv.py I J`.
- The adopted rule as a patch on v43: `$Z/z7-lake.patch`; the test before the rule:
  `$Z/z7head.py`.
