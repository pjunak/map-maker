# Where the planet's high ground is lost

2026-12-03. Question: before any change to the land, which missing mechanism do the
failing high-ground gates point to? The planet has too little land above 1.5 and 2 km,
ranges that keep their strike less far than Earth's, and on the main seed high ground
gathered on one landmass. The
[outside view](../reviews/2026-12-03-outside-view-on-geography.md#6-ideas-ranked) asked for three
analyses of existing builds (its step L0) to choose between closed basins as base levels
with plateau support (L1), belt continuity along strike (L3) and a plate layout chosen
for its spread (L4). This is the high-ground line of the plan's
[missing mechanisms](../../strategy/README.md#now-the-gates-missing-mechanisms).

Nothing in the product changed. The scripts, logs, per-build figures and the 200k
erosion histories are in the ignored folder
`artifacts/research-notes/high-ground-2026-12-03/`. Gates are named as in the
[scorecard](../../../benchmarks/planet/README.md): R1 median land height, R2 land above
1 km, R3a above 1.5 km, R3b above 2 km, R4 flat land, R5 slope p90, R6 steep ground,
R7 rough land, R8 rough land below 500 m, R9 broad high ground, R10 the coastal belt,
R11 range continuity at 400 km. "Main" is seed 20261006.

## Outcome

1. **Range continuity is lost about half in the forcing and half after it, and none of
   it to valleys cut through belts.** At 3.2M (v56) the steady belt uplift, taken over
   the same share of land as the eroded rough ground, holds its strike at 400 km on
   44.4 % (main) and 43.2 % (1337) of steps. Earth's relief holds it on 50.8 % (band
   42.0–57.5). The eroded relief holds it on 36.4 % and 38.1 %. At 200k the erosion
   history shows continuity rising from 7.7 % to 35.2 % (main) and 38.4 % (1337),
   levelling off near the steady uplift's own 37.3 % and 38.8 % by step 120 and never
   falling afterwards. So erosion does not wear continuity away over time: the relief
   copies the forcing's layout. The extra loss at 3.2M is low ground where belt uplift
   is still present: held basin plains (13 % of steps) and coasts, not valleys
   (about 1 % of steps). This points to **L3**.
2. **Almost no high ground sits on depression fill, now or at any point in the
   history.** At 200k, no closed depression stood above 1.5 km at any step on the
   main seed. On seed 1337 at most 17,000 km² did, around step 30, and it was gone by
   step 120. Summed over 30 Myr, depression fill under today's land above 1.5 km is
   2–4 m. On the 3.2M builds, 0.02 % of land above 1.5 km is on fill flats. Range gaps
   are no more likely to be spill routes than any low land is (5 % against 5 %). Closed
   basins kept as base levels (L1's main part) would hold basins that the forcing never
   creates. On Earth, perhaps 15–20 % of land above 2 km drains internally (on this mesh
   the figure ranges from 9 to 73 % by definition), so even matching Earth would add at
   most about 1 point of the 1.3–4.2 missing points above 2 km. The missing high land
   lies in the uplift itself: 87–95 % of land above 1.5 and 2 km is in the top 15 % of
   uplift.
3. **Which gates move against each other.** Across 35 kept 3.2M builds (v36–v56, both
   seeds; 32 changes from one version to the next, about 16 independent ones), the
   high-ground gates move together: R3a with R2 (ρ +0.85), R3b (+0.83), R1 (+0.67) and
   R11 (+0.48). They conflict with the roughness gates:
   - R11 (range continuity) rises with R8 (rough land below 500 m, +0.55), which already
     lies above its band, and with R7 (+0.55);
   - R9 (broad high ground) falls as slopes and rough land rise (R5 −0.72, R8 −0.73,
     R6 −0.65).

   No single tuning knob raised R11 or R3a without raising R7 and R8 too, except one
   change to the forcing layout. The best past change was **v51, which lays old and
   minor belts on the sutures of older plates**:
   - seed 1337: R3a +0.35, R3b +0.46, R11 +3.67, with every other relief gate within
     ±0.6;
   - main seed: R11 +2.21, R3a −0.07.

   The biggest single gain came from **v43, which erodes steep channels by steepness**
   (R3a +1.07/+1.05, R11 +4.5/+3.0). It also pushed R7 up by 11–13, R8 up by 5.5 and R4
   down by 6–7, all out of their bands, and v45 took it back.
4. **The plate layout (L4) is not the cause of the main seed's lopsided high ground.**
   Its two large landmasses hold similar shares of the top 15 % of steady uplift (16.3 %
   and 12.9 %), but 5.7 % against 2.3 % of land above 1.5 km. The own plate layout
   spreads closing boundaries across the landmasses better than 27 of 30 alternative
   layouts (spread 0.85 against a median of 0.66).

**Recommendation:** **L3** first. Then the late plateau support of L1, a change to the
forcing, rather than closed basins as base levels. **L4** last. Details are below.

**Tested the same day** ([follow-up](#follow-up-the-forcings-continuity-put-to-the-test)):
L3 as proposed does not make the forcing continuous (47 % against the 50 % asked for).
Most of the loss is on the belts along active margins, which follow the drawn coast.
The coast's shape itself explains only 1–2 points; margin ranges on a smoothed coast
gain about 3 points of R11 in 200k builds without rough lowland
([second follow-up](#follow-up-what-a-drawn-coast-can-meet-and-margin-ranges-on-a-smooth-arc)).

## Method

Everything ran through `tools/heavy.py` (each run 0.1–2.3 min, at most 3.7 GiB). The
scorecard's own code (`benchmarks.planet.scorecard`:
`local_relief`, `strike`, `continuity`, `build_figures`) does all of the measuring, so
the R11 figures match the gate exactly. The equivalent harness measure in
`range-shapes/relief_shapes.py` was not used. `forcing_lib.source_fields` (stale) was not
needed, because the kept builds store `steady_uplift_m_per_yr`, `pulse_uplift_m_per_yr`
(`uplift_m_per_yr` = steady + pulse, checked), `erodibility`, `basin_depth_m`,
`receiver` and `contributing_area_m2`.

- **Forcing continuity.** For a forcing field F (steady uplift, steady/K, pulse, total),
  "rough ground" is the top of land without ice sheets by F, with the same area as the
  eroded rough ground (≈ 40 % of land). The strike is F's own, with the same smoothing
  (25/60 km), coherence above 0.3, and the same 400 km steps. A stricter mask, the top
  15 % of land ("belts"), is given as well.
- **Erosion history** (`snap200k.py`). A 200k Aethelara build of the working tree (head
  e2297d8, relief v58) ran in-process with `planet_evolution.evolve` and `route`
  wrapped. It kept the surface at 13 steps of the final phase's 300 and, per node, the
  depression fill each step added (filled − routed surface). It stopped after the
  erosion of the final phase. At 47.6 km spacing, relief within 50 km is a single hop,
  so the 200k figures are compared with Earth on its own 225k mesh (same spacing), not
  with the 3.2M gate.
- **Fill on 3.2M builds.** A fill flat is land whose drop to its receiver is under 1 cm
  (as priority flood leaves it). Lakes and held basin plains (`basin_depth_m > 0`) are
  counted separately.
- **Earth's internal drainage** (`earth_endorheic.py`). Steepest descent on ETOPO
  heights on the 3.6M mesh, with the world ocean as outlet and the Caspian treated as
  land. A node drains internally when its path ends in a pit at least D m below the
  level at which it would spill to the ocean.
- **Gate table** (`gate_table.py`, `gate_corr.py`). All scored gates of 35 kept 3.2M
  builds, and Spearman correlations of the changes between consecutive versions of one
  seed.

## 1. Where range continuity is lost

400 km continuity, % of steps (`stages-*.json`, `stages-main2.log`, `stages-1337.log`):

| Field (area-matched to the eroded rough ground) | main v56 | 1337 v56 |
|---|---:|---:|
| Eroded relief (R11) | 36.4 | 38.1 |
| Eroded rough ground, stepped along the uplift's strike | 37.2 | – |
| Steady uplift | 44.4 | 43.2 |
| Steady uplift / erodibility | 44.7 | 44.4 |
| Steady + pulse (late uplift) | 57.8 | 57.2 |
| Pulse alone | 72.4 | 73.7 |
| Steady uplift, top 15 % of land only | 25.2 | 29.9 |
| Earth relief (gate) | 50.8 | |

At 200 km the eroded relief holds 48.8 % and 50.5 % against 58.7 % and 57.7 % for the
steady uplift. At 800 km it holds 26.3 % and 26.7 % against 31.9 % and 31.2 %.

**Erosion history at 200k** (`snapstats-*.log`; Earth at 225k: 42.9 %):

| Step | 0 | 15 | 30 | 60 | 120 | 180 | 240 | 299 | steady uplift | late uplift |
|---|---|---|---|---|---|---|---|---|---|---|
| main | 7.7 | 22.2 | 26.4 | 30.8 | 33.8 | 34.6 | 34.5 | 35.2 | 37.3 | 51.4 |
| 1337 | 6.8 | 23.1 | 29.0 | 33.4 | 36.8 | 37.6 | 37.9 | 38.4 | 38.8 | 46.1 |

The pulse (late swells) rises in the last 30 steps. It lifts land above 1 km from 6.7 %
to 17.7 % (main), but it hardly changes continuity (34.5 to 35.2), because the swells are
broad and smooth and make no rough ground.

**Where the 400 km steps land, 3.2M, % of steps** (`stages-*.json`, `earth-breaks.log`):

| Where the step lands | main | 1337 | Earth |
|---|---:|---:|---:|
| Rough, coherent ground (hit) | 36.4 | 38.1 | 50.8 |
| Sea | 25.0 | 24.2 | 18.2 |
| Rough ground, incoherent strike | 8.4 | 8.6 | 7.6 |
| Low ground (relief < 500 m), in total | 29.9 | 28.8 | 23.3 |
| – uplift there under half the start's (gap in the forcing) | 14.5 | 16.7 | |
| – uplift kept, relief < 500 m | 15.4 | 12.1 | |
| – – on a valley with drainage area ≥ 10,000 km² | 1.3 | 1.0 | |
| – – flat (slope < 0.001) | 3.8 | 3.0 | |
| Low landing on a held basin plain (overlaps the rows above) | 13.1 | 12.3 | |
| Start oblique to the uplift's strike (> 45°), all steps | 11.1 | 9.8 | |
| Gap in the forcing with an oblique start | 1.2 | 1.4 | |

Of the eroded rough ground, 72 % (main) and 75 % (1337) lies in the forcing's
area-matched mask. The mask's own steps land at sea on 17.4 % and 18.1 % of steps, as
on Earth. So the 7-point excess of the relief's steps landing at sea comes from rough
ground beside the coasts, not from the belts. (This reading is not verified separately.)

**Reading.** At the same share of land, the forcing holds its strike about 6–7 points
less than Earth's relief. Its belts proper (top 15 %) hold it on only 25–30 % of steps.
At 3.2M the eroded relief loses about another 7 points: half to more steps landing at
sea, half to low ground where belt uplift is kept, mostly held basin plains. Valleys cut
through belts account for about 1 point; oblique stretches account for little
(1.2–1.4 points of forcing gaps start oblique).

**Confidence.**
- High for the 200k history and the 3.2M forcing figures.
- Medium for splitting the 3.2M loss between forcing and erosion: the share-matched mask
  is one convention, and the stricter top-15 % mask gives lower forcing continuity than
  the relief has.
- Snapshots during erosion at 3.2M were not taken (histories were limited to 200k nodes),
  so it is not known
  whether the 3.2M loss after the forcing grows during erosion or comes from
  resolution (held plains resolved between ridges).

## 2. High ground on fill paths

**History at 200k** (`snapstats-*.log`):

| | main | 1337 |
|---|---:|---:|
| Land above 1.5 km at the end (% of land) | 4.6 | 5.0 |
| – of it filled in ≥ 10 % of steps | 0.2 % | 1.0 % |
| – of it ever filled while above 1.5 km | 0.0 % | 0.7 % |
| – mean fill summed over 30 Myr | 2 m | 4 m |
| Land above 2 km filled in ≥ 10 % of steps | 0.0 % | 1.2 % |
| Broad high ground (1 hop) filled in ≥ 10 % of steps | 1.4 % | 1.8 % |
| Largest filled area above 1.5 km in any kept step | 0 | 17,000 km² (step 30) |

After step 60 the fill area is under 0.3 M km² until the pulse begins, then about
1.5 M km², all below 1–1.5 km. Steps that land on low ground where the uplift holds are
on a spill route (≥ 1,000 km² of often-filled ground upstream) 5 % of the time; for all
low land the rate is 5 % (main) and 4 % (1337), so range gaps are no more likely than
average to be spill routes.

**Final 3.2M builds** (`stages-*.json`):

| Share of each class that is… | Fill flat | Lake | Held basin plain |
|---|---|---|---|
| Land above 1.5 km | 0.02 % / 0.02 % | 0.03 % / 0.01 % | 6.6 % / 10.2 % |
| Land above 2 km | 0.02 % / 0.01 % | 0.07 % / 0.0 % | 6.6 % / 11.7 % |
| Broad high ground (R9) | 4.2 % / 0.01 % | – | 3.5 % / 3.5 % |

Figures are main / 1337. In top-15 % uplift belts: 87 % / 86 % of land above 1.5 km and
95 % / 95 % of land above 2 km.

**Earth, share of land above 2 km draining internally** (`endorheic-2.log`). The answer
depends on the definition, because a 12 km mesh dams narrow gorges:

| Definition | Earth |
|---|---:|
| Any pit at least 50 m deep | 72.6 % |
| Any pit at least 100 m deep | 55.9 % |
| Any pit at least 300 m deep | 18.0 % |
| Basins of at least 10⁴ km² per pit, at least 50 m deep | 8.9 % |

The largest internal basins it finds are recognisable: Tarim, the Chad/Bodélé basins,
Sistan, Fergana, Qaidam's neighbourhood. Tibet's Changtang comes out split into many
pits. An estimate (a reading, not data): 15–20 % of Earth's land above 2 km drains
internally, mostly Changtang, Qaidam, the Altiplano and the high parts of the Great
Basin and Iran. That is about 1 point of land. On the planets' final surfaces the same
measure gives 4–9 %: held plains and lakes after erosion.

**Answer.** Holding closed basins as base levels during erosion would keep basins that
never form at height in this pipeline, because the uplift field raises belts and broad
swells, not rims around a raised interior. Its direct gain is close to nothing. If
plateau forcing created such basins, Earth's share suggests an upper bound of about 1
point above 2 km, against 1.3 (1337) to 4.2 (main, to Earth's 5.7) points missing.

**Confidence.** High for the planet. Low for the Earth percentage itself, which is a
bracket plus a reading.

## 3. Gates by build

`gate-corr.log` holds the full table:
- 35 builds: 19 main (v36–v56 and one trial) and 16 for seed 1337 (v39–v56).
- 32 changes from one version to the next.
- The two seeds share most changes, and several are near zero (v46→v47, v48→v50,
  c13→c14), so the effective sample is about 16 changes. Treat each ρ as ±0.3.

**Rank correlations of changes (ρ).**
- **Move together:**
  - R3a–R2 +0.85, R3a–R3b +0.83, R3a–R1 +0.67;
  - R3a–R11 +0.48, R3b–R11 +0.40;
  - R11–R5 +0.74, R11–R7 +0.55, R11–R8 +0.55;
  - R4–R10 +0.78.
- **Move against each other:**
  - R9–R8 −0.73, R9–R5 −0.72, R9–R6 −0.65, R9–R7 −0.52;
  - R4–R1 −0.58.
- **Unrelated:** R3a–R9 −0.14, R3a–R8 +0.09.

**Pairs one knob cannot close.**
- R11 against R8. Rough land below 500 m is 16.6–16.8 % against a band top of 13.7, so
  it already fails high, and every past rise in R11 that came from roughening raised it.
- R9 against R5 and R8 on the main seed. Broad high ground is already at the band top
  (9.9), and its largest landmass is above the regional band. Roughening lowers R9;
  broad lifts raise it.
- R3a/R3b against R4 (flat land) and R10 (the coastal belt), weakly (ρ −0.34).

**Past changes** (R3a / R3b / R11, main then 1337):

| Change | Effect |
|---|---|
| v42→v43, erode steep channels by steepness | +1.07/+0.56/+4.53 and +1.05/+0.44/+3.04, but R7 +12.7/+11.0, R8 +5.6/+5.4, R4 −5.9/−7.2 and R9 −2.0/−1.5 took four gates out of band |
| v50→v51, lay old and minor belts on sutures of older plates | 1337 +0.35/+0.46/+3.67, every other relief gate within ±0.6. Main −0.07/+0.04/+2.21, R7 −2.1 |
| v36→v37, steep channels erode faster | main −1.47/−1.53 (both high-ground gates' largest loss) |
| v39→v40, late swells and plateaus, slow shields | main −1.89/−0.44/−4.75, with R4 from 11 % to 24 %, into its band |

So the change that best moved the high-ground gates without hurting others was the
forcing-layout change v51. The changes to the erosion law moved the most but traded
against R7, R8 and R4.

**Per landmass** (`layouts-builds.log`, `layouts-cand.log`):

| Seed | Landmass | Land above 1.5 km | Land above 2 km | Top-15 % steady uplift |
|---|---|---:|---:|---:|
| main | 50.6 M km² | 5.7 % | 2.1 % | 16.3 % |
| main | 28.8 M km² | 2.3 % | 1.2 % | 12.9 % |
| 1337 | 50.6 M km² | 5.2 % | 2.9 % | 13.9 % |
| 1337 | 28.8 M km² | 2.8 % | 0.9 % | 13.2 % |

At 200k, the main seed's own plate layout puts closing boundaries (convergence > 0.004)
under 63.5 % and 54.0 % of its two landmasses, a spread of 0.85. Over 30 other forcing
seeds the median spread is 0.66 and the best 0.95; 10 % of them beat the own layout.
The measure is coarse: closing covers half the land, and it is not the belts.

## Recommendation

1. **L3 first: continuity along strike in the forcing.** The forcing's continuity at the
   share of land the relief makes rough is 43–44 %, against Earth's 50.8 %, and the
   steady belts proper hold their strike on only 25–30 % of steps. The relief follows
   the forcing closely at 200k (within 0.4–2 points), and the only past change that
   raised R11 without hurting other gates changed the belt layout (v51). L3 also raises
   high ground a little (R3a–R11 ρ +0.48; v51 gave +0.35/+0.46 on 1337).
   - **Cheapest decisive test.** No erosion first: apply the L3 forcing in memory
     (convergence smoothed along strike over about 500 km, a floor of uplift on oblique
     stretches) and score `stages.py`'s area-matched steady-uplift continuity on the
     3.2M meshes of both seeds, from the cached `land`/`coast` (`procedural_forcing` on
     the stored mesh; seconds to a minute).
   - **Pass for the forcing:** 50 % or more at 400 km and 35 % or more for the top 15 %,
     with belt area unchanged.
   - **Then one 200k build per seed** (`snap200k.py` gives the history for free):
     continuity at 200k at or above Earth's 42.9 % on the 225k mesh, with rough land and
     the share of rough lowland at 200k no higher than today.
   - **Watch R8:** any gain in continuity bought with rough lowland will fail it.
2. **The land above 1.5 and 2 km needs uplift, not base levels.** The plateau-support
   part of L1 (a broad, late raised surface, capped belts) belongs to the forcing.
   Closed basins as base levels only become worth building once such a surface makes
   high closed basins; even then they would add about 1 point at most.
3. **L4 is not supported.** The lopsidedness of the main seed comes from equal belt
   shares giving unequal heights, not from where the belts lie.

## Follow-up: the forcing's continuity put to the test

The same day the test of the recommendation was run without erosion: can the forcing's
belts be made to keep their strike by the changes the outside view proposed for L3? It
cannot, and the test moved the cause.

**Method.** `l3lib.py` copies `procedural_forcing` with its parts (active, old and minor
belts, active-margin belts, plateau, rift flanks, hills, background) and a switch for
each cause; with everything on it equals the product exactly and the stored steady uplift
of the v56 builds to 4.6e-10 m/yr. A cause switched off is replaced by its land mean, so
its volume stays. Each variant is scored on both seeds' 3.2M meshes with the scorecard's
strike and continuity, on the area-matched mask (40.7 % of land on main, 39.3 % on 1337)
and on the top 15 % of land by uplift.

**Continuity at 400 km, area-matched / top 15 %** (pass was set at 50 / 35):

| Forcing | main | 1337 |
|---|---|---|
| As built | 44.4 / 25.2 | 43.2 / 29.9 |
| L3 as proposed: convergence smoothed 500 km along the boundary, a floor of uplift on oblique stretches, belt noise out, the leading-edge push smoothed along the coast | 47.3 / 30.6 | 46.7 / 33.8 |
| The same with active-margin belts laid on a coast smoothed at 150 km | 48.6 / 34.0 | 47.4 / 35.5 |
| Upper bound of the present layout: active orogens alone, noise out | 55.2 / 51.1 | 49.7 / 44.3 |

No 200k builds followed, because the forcing did not pass.

**Points per cause** (main; 400 km, area-matched / top 15 %):

| Cause switched off or changed | Points |
|---|---|
| Convergence smoothed along the boundary, 500 km (2,000 km) | +0.2 / +0.2 (+0.5 / +0.6) |
| Floor of uplift on oblique stretches | −0.1 / 0 |
| Massif and gap noise of the belts | +0.4 / +2.3 (1337: +1.3 / +1.0) |
| Crest bend and step | +0.2 / +1.8 |
| Gates of the subsidiary ranges | +1.4 / +1.2 |
| Hills replaced by their mean | +0.2 / +1.4 |
| Old orogens or minor belts removed | −0.3 / 0, −0.1 / +0.3 |
| Plateau removed | −0.6 / −1.3 |
| Leading-edge push smoothed 500 km along the coast, area kept | +2.0 / +2.6 |
| Active-margin band and push on a smoothed coast, volume kept | +3.4 / +6.2 (1337: +1.9 / +4.0) |
| Active-margin belts removed (a diagnosis, not a candidate) | +4.9 / +13.1 (1337: +3.3 / +12.4) |

**Reading.**

- The great orogens are not where most continuity is lost. The belts along active margins
  are: they make up half of the top 15 % of uplift (7.8 % of land at a land mean of
  39 m/Myr, against 3.7 % and 24 m/Myr for the active orogens), and a band 20–250 km from
  a drawn, bending coast cannot hold a straight 400 km step. Of all top-15 % steps on the
  main seed, 18.5 points start on a margin belt and land at sea, 13.5 land inland beyond
  the band and 8.1 land where the leading-edge gate, read from the coast's normal at mesh
  scale, switches off.
- The causes the outside view named are small: the closing rate is not where the belts
  break, and the belt noise is worth at most 2.3 points while its saddles are an Earth
  figure (0.44–0.75 of the crest).
- On the area-matched mask 46 % of steps start on background uplift (craton, swell,
  hills), whose layout is a ring 150 km inland of the coast and isotropic swells. Whether
  that part matters for the eroded rough ground is not known.
- Earth's uplift is not known, so whether Earth's margin ranges hold their strike better
  because its active coasts are straighter is a reading, not a figure. Both seeds share
  the same drawn land, so the two figures are not independent on this point.

**What it means for the plan.** Belt continuity is not a switch in the forcing. The
candidates are a layout change (margin ranges laid as objects along a smooth plate-edge
arc; expected gain 2–4 points of R11, still short of Earth's 50.8) and the question
whether a drawn, bending coast can meet this gate at all. Both are measured before
anything is built: Earth's continuity split into coastal and interior ranges against the
planet's, and the margin-arc forcing in 200k builds for its effect on R11, R7 and R8.

## Follow-up: what a drawn coast can meet, and margin ranges on a smooth arc

Both measurements asked for above, and a first look at the lower of the two large
landmasses. Nothing in the product changed: the 3.2M figures are analyses of the kept v56
builds, the 200k figures come from builds with the forcing patched in memory.

**Method.**

- **R11 by where a step starts** (`l5_coast.py`). The scorecard's continuity, with each
  step counted by where it starts: within 250 km of the coast (coastal) or farther
  (interior), by landmass size, on the planet's leading edges (margin gate above 0.5),
  and on Earth's coasts with water deeper than 6,000 m within 300 km offshore (a
  trench). Earth is ETOPO on its 3.6M mesh. A class's share is its share of coherent
  rough ground, the steps' weight. The gate figures come out as scored: Earth 50.8, main
  36.4, 1337 38.1.
- **The coast alone.** A band 20–250 km inland (land without ice), stepped along the
  strike of the coast-distance field: how often a straight step lands in the band again.
  It asks what a coast-following range could hold if it followed the coast perfectly.
- **Strike against the coast.** The angle between the relief's strike and the
  coast-distance field's strike, for coherent rough ground within 250 km of the coast.
- **Margin arcs in the relief** (`l5_snap.py`). 200k builds made as the erosion history
  above, with the steady uplift taken from `l3lib`'s parts. `base` equals the product to
  0.0 and reproduces the history's 35.2 and 38.4. `L3m` is L3 as proposed with the
  active-margin band and push laid on a coast smoothed at 150 km (the third row of the
  forcing table above); `marc150` is the margin band and push on the smoothed coast, with
  the leading-edge push smoothed 500 km, without the rest of L3. One build per seed and
  variant, compared with Earth on its 225k mesh, not with the 3.2M bands.

**R11 by start, 3.2M** (share of steps / continuity at 400 km, %):

| Steps start | Earth | main | 1337 |
|---|---|---|---|
| All | 100 / 50.8 | 100 / 36.4 | 100 / 38.1 |
| Coastal, within 250 km | 50.2 / **42.1** | 58.2 / **25.0** | 54.7 / **27.8** |
| – within 100 km | 26.5 / 35.6 | 29.5 / 22.1 | 27.5 / 24.5 |
| – 100–250 km | 23.7 / 49.4 | 28.7 / 27.9 | 27.2 / 31.1 |
| Interior, beyond 250 km | 49.8 / **59.5** | 41.8 / **52.2** | 45.3 / **50.7** |
| Large landmasses (≥ 17.4 M km²) | 91.1 / 53.4 | 81.4 / 39.5 | 72.9 / 41.1 |
| Medium (1–17.4 M km²) | 1.2 / 17.5 | 13.7 / 27.1 | 21.1 / 34.5 |
| Small (< 1 M km²) | 7.7 / 25.0 | 4.9 / 9.5 | 6.0 / 14.3 |
| Earth coastal with a trench | 3.9 / 51.5 | | |
| Planet coastal on a leading edge | | 22.2 / 25.2 | 19.2 / 29.1 |
| Planet coastal, not on a leading edge | | 36.1 / 24.9 | 35.5 / 27.0 |

Coastal steps land on rough ground again on 42.1 % (Earth), 25.0 % and 27.8 %; at sea on
34.0, 40.4 and 41.3 %; on low ground on 17.7, 26.6 and 23.4 %, of which beyond 250 km
inland 6.5, 17.7 and 15.3 %. Interior steps land on low ground on 29.0, 34.6 and 35.4 %.

**The coast alone** (share of the band; landing in the band again at 100 / 200 / 400 /
800 km, %):

| Coasts | Share | Continuity | At 400 km: sea / beyond 250 km / strip under 20 km |
|---|---:|---|---|
| Earth, all | 100 | 88.9 / 70.6 / **45.2** / 26.9 | 22.1 / 27.3 / 5.4 |
| Earth, with a trench | 3.1 | 86.0 / 72.7 / **52.3** / 33.1 | 31.6 / 9.0 / 7.1 |
| Earth, large landmasses | 84.6 | 90.0 / 71.7 / 45.9 / 28.3 | |
| main, all | 100 | 87.6 / 71.5 / **41.8** / 23.9 | 27.9 / 24.6 / 5.2 |
| main, leading edges | 23.8 | 87.0 / 71.0 / **39.8** / 22.6 | 29.8 / 24.5 / 5.3 |
| 1337, all | 100 | 87.7 / 71.5 / **41.9** / 23.9 | 28.0 / 24.5 / 5.2 |
| 1337, leading edges | 20.9 | 87.1 / 71.3 / **42.6** / 23.1 | |

With other trench definitions (−6,000 m within 400 km, −5,500 m within 350 km) Earth's
trench coasts hold 47.3 and 49.1 %. The trench marks 66–77 % of the band on the Pacific
coast of the Andes, 0 % on Atlantic coasts, 0–1 % on the North American Cordillera (no
deep trench) and 12–22 % in the Japan–Kamchatka and Sunda boxes. The set is 3–5 % of
Earth's band, so its figure is uncertain by a few points.

**Strike of coastal rough ground against the coast**:

| | Earth | main | 1337 |
|---|---:|---:|---:|
| Within 45° of the coast, % of coastal rough ground | 81.0 | 61.4 | 61.9 |
| More than 60° across it | 11.2 | 29.1 | 28.4 |
| Continuity at 400 km, starts along the coast | 43.5 | 28.3 | 30.8 |
| – their steps landing on low ground beyond 250 km | 4.8 | 13.7 | 12.1 |
| Continuity at 400 km, starts across the coast | 36.3 | 19.7 | 22.8 |
| Coastal rough ground stepped along the coast's strike, at 400 km | 42.9 | 31.6 | 32.2 |

**How much the coast explains.** The planet's coastal band holds 3.4 points less than
Earth's (41.8 against 45.2). Scaling main's coastal ranges by that gap (25.0 × 45.2 / 41.8
= 27.0) adds 2.0 points on coastal steps, **1.2 points of R11**. The stricter comparison,
leading edges (39.8) against Earth's trench coasts (52.3) on the leading-edge share,
gives 25.2 × 52.3 / 39.8 = 33.1 there, **1.8 points of R11**. Giving the planet's coastal
starts Earth's mix of along- and across-coast strikes adds about 1 more. Against the 14.4
and 12.7 points R11 lacks to Earth's 50.8, that is 1–2 points.

**Counterfactuals** (each class's share times a class continuity):

| If | main | 1337 |
|---|---:|---:|
| As built | 36.4 | 38.1 |
| Coastal ranges held their strike as Earth's (42.1) | 46.3 | 46.0 |
| Interior ranges held it as Earth's (59.5) | 39.4 | 42.2 |
| Both | 49.4 | 50.0 |

The rest of the way to Earth's 50.8 is the planet's larger share of coastal rough ground
(58.2 % and 54.7 % against 50.2 %).

**Landmass size.** The planet puts 14 % and 21 % of its coherent rough ground on medium
landmasses (Earth 1.2 %), which hold their strike on 27–35 % of steps; on the large
landmasses Earth holds 53.4 %, the planet 39.5 % and 41.1 %. Size is a minor share of the
gap.

**Margin ranges in 200k builds** (`l5-snapcmp.log`; R11 at 200 / 400 / 800 km; the last
column is the steady uplift's own continuity at 400 km, area-matched / top 15 %):

| Run | > 1 km | > 1.5 km | > 2 km | R4 | R7 | R8 | R9 | R10 | R11 | Forcing |
|---|---|---|---|---|---|---|---|---|---|---|
| Earth 225k | 19.8 | 9.3 | 5.5 | 38.6 | 23.1 | 5.3 | 11.7 | 26.3 | 57.9 / 42.9 / 29.3 | |
| main base | 18.0 | 4.6 | 1.9 | 24.5 | 29.4 | 9.7 | 13.2 | 12.3 | 49.4 / 35.2 / 23.1 | 37.3 / 25.3 |
| main L3m | 19.6 | 6.1 | 2.7 | 24.1 | 29.2 | 8.6 | 12.5 | 12.4 | 55.5 / **38.7** / 24.8 | 41.4 / 32.6 |
| main marc150 | 19.1 | 5.5 | 2.3 | 24.4 | 28.6 | 8.4 | 12.7 | 12.4 | 53.2 / 36.8 / 23.9 | 39.5 / 29.4 |
| 1337 base | 12.6 | 5.0 | 2.4 | 27.2 | 29.5 | 9.8 | 6.9 | 15.0 | 52.0 / 38.4 / 25.1 | 38.8 / 28.8 |
| 1337 L3m | 13.9 | 5.8 | 3.0 | 27.1 | 30.5 | 9.5 | 6.9 | 15.4 | 56.1 / **41.3** / 26.3 | 43.5 / 33.5 |
| 1337 marc150 | 13.2 | 5.5 | 2.6 | 27.3 | 29.4 | 9.2 | 6.7 | 15.5 | 54.2 / 39.1 / 24.7 | 40.5 / 31.4 |

Every gate measured here, `L3m` against `base` (main / 1337): R11 +3.5 / +2.9;
R2 +1.6 / +1.3; R3a +1.5 / +0.8; R3b +0.8 / +0.6; R8 −1.1 / −0.3; R7 −0.2 / +1.0;
R9 −0.7 / 0.0; R4 and R10 within ±0.4. `marc150`: R11 +1.6 / +0.7, R3a +0.9 / +0.5,
R8 −1.3 / −0.6.

**Caveats.**

- **Uplift volume.** `L3m` changes the land-mean steady uplift from 87.3 to 89.2 m/Myr on
  main (+2.2 %: taking out the belt noise widens the active belts) and from 96.1 to
  92.7 m/Myr on 1337 (−3.6 %). So part of main's height gain may be volume. `marc150`
  keeps it (86.7 and 96.2 m/Myr) and still gains 0.9 and 0.5 points above 1.5 km.
- **Band width.** Laying the margins on the smoothed coast keeps their volume by widening
  the margin band: ×1.205 (main) and ×1.151 (1337) at 200k, ×1.39 and ×1.25 at 3.2M. A
  wider band is a broader range, not only a straighter one.
- **One build** per seed and variant; `base` reproduces the earlier histories exactly.

**Reading.**

- **The drawn coast is not what holds R11 down.** Earth's and the planet's coasts keep a
  straight 400 km step in the coastal band about equally (45.2 against 41.8 and 41.9 %),
  and the planet's leading edges as well as its other coasts. Yet Earth's coastal ranges
  hold their strike nearly as well as the band itself (42.1 %) and the planet's on only
  25.0 % and 27.8 %. The coast's shape explains 1–2 points of the 13 to 14 missing.
- **The margin belts break along the coast and are cut across it.** The planet's coastal
  rough ground runs across the coast far more often than Earth's (29 % against 11 % more
  than 60° from it); even its coast-parallel part holds its strike on only 28–31 %, and
  its misses land on low ground inland two to three times as often as Earth's. This is a
  reading from strike angles; the dissection was not traced.
- **Margin ranges on a smoothed coast follow into the relief.** The relief gains 3.5 and
  2.9 points of R11 for the forcing's 4.1 and 4.7, with more land above 1.5 and 2 km and
  less rough lowland. `L3m` is the first forcing change that raises continuity and high
  ground without rough lowland. Seed 1337 comes within 1.6 points of Earth's 42.9 at 200k,
  main within 4.2.
- **Expected at 3.2M:** about 39.9 (main) and 41.0 (1337), adding the 200k gains to the
  v56 figures; the forcing gained about as much at 3.2M (4.2 points on both seeds) as at
  200k. Main would still miss the band's 42.0 by about 2 points. Confidence is high for
  the 200k figures and medium for the transfer to 3.2M, which only a product build
  measures.

**The two large landmasses.** Measured: the smaller one (28.9 M km² at 200k, 28.8 M km²
at 3.2M) stands lower on both seeds, not only on main. Land above 1.5 km is 2.7 % against
7.2 % (main) and 3.4 % against 6.8 % (1337) at 200k, and 2.3 % against 5.7 % and 2.8 %
against 5.2 % at 3.2M. The seeds share the drawn land, and on main the two hold similar
shares of the top 15 % of uplift (12.9 % and 16.3 %), so the shared cause is more likely
the landmass's shape or position (width, the coast distance of its belts, climate) than
the plate layout; that is a reading. `L3m` raises the smaller landmass on 1337 (3.4 to
5.7 %) but hardly on main (2.7 to 3.1 %), which suggests its belts are of another kind
(margins against orogens) on the two seeds. Not determined: the mechanism. `l5_land.py`
(uplift by kind per landmass, the coast distance of its belts, erodibility, runoff, flow
length, and the step at which the heights part) is written and has not been run; the
commands are under Reproduce.

**What it means for the plan.** The coast's geometry is not worth changing. Margin ranges
on a coast smoothed at 150 km (`L3m`) are the change to build on, but are expected to miss
the band on main at 3.2M, so they do not land alone. Next: why the smaller landmass
stands lower; then the margin range as one continuous crest at a set distance from the
smoothed arc, with its own height profile along it, narrower across and continuous
along, tested in the forcing at 3.2M without erosion and then in 200k builds on top of
`L3m`. Still open: whether the arc reduces the across-coast dissection (the strike split
on the 200k runs is coarse at 47.6 km spacing, or on a 3.2M build with the arc), and a
better mark of Earth's active coasts than a deep trench (a plate-boundary dataset would
include the North American Cordillera).

The analyses that followed (the smaller landmass, the basin fill, the authored province,
the crest at a set distance and in Earth's shape, the late lift) are in
[Coastal ranges against Earth](2026-12-04-coastal-ranges-against-earth.md).

## Not determined

- Whether the 3.2M loss after the forcing (44 → 36–38) grows during erosion or comes
  from resolution. No snapshots were taken at 3.2M; at 200k that loss
  is only 0.4–2 points.
- Earth's internal-drainage share of high land, robustly. On this mesh it ranges from 9
  to 73 % by definition. A catchment dataset (for example HydroBASINS endorheic flags)
  would settle it; none was fetched for this analysis.
- What closed basins as base levels would do in a run. No in-memory variant was built;
  the conclusion rests on the absence of high closed depressions in the history.
- Why the smaller of the two large landmasses stands lower on both seeds with a similar
  belt share ([follow-up](#follow-up-what-a-drawn-coast-can-meet-and-margin-ranges-on-a-smooth-arc)).
  Candidates are its width (coast distance), the pulse swells, erodibility or runoff.
- R11 at 3.2M with margin ranges on a smoothed coast (`L3m`): only a product build
  measures it.
- The forcing/erosion split under other mask conventions. The top-15 % mask makes the
  forcing look less continuous than the relief, so the "half and half" figure depends on
  the share-matched convention.

## Reproduce

From the repository root, each through
`.venv/Scripts/python.exe tools/heavy.py --timeout 5 --memory 12 -- .venv/Scripts/python.exe -u <script> …`.
`H` stands for `artifacts/research-notes/high-ground-2026-12-03`.

- Gate table: `bash $H/gates.sh` (runs `gate_table.py` 7 builds per guarded run), then
  `$H/gate_corr.py` (no guard needed) → `figures/*.json`, `gate-corr.log`.
- Forcing against relief, breaks, fill on 3.2M:
  `$H/stages.py artifacts/aethelara/planet-3200k-v56-rift[-s1337]` →
  `stages-planet-3200k-v56-rift[-s1337].json`.
- Earth's breaks: `$H/earth_breaks.py` → `earth-breaks.log`.
- History: `$H/snap200k.py 20261006|1337 $H/snap-<seed>.npz` (about 1 min, under 1 GiB),
  then `$H/snap_stats.py $H/snap-<seed>.npz` → `snapstats-<seed>.log`.
- Internal drainage:
  `$H/earth_endorheic.py artifacts/aethelara/planet-3200k-v56-rift artifacts/aethelara/planet-3200k-v56-rift-s1337`
  → `endorheic-2.log`.
- The continuity test: `$H/l3run.py BUILD VARIANT…` (1.7–3.0 min, 4.4 GiB; presets in the
  script, among them `base`, `conv500`, `floor25`, `massif+gaps`, `margins`, `lead500m`,
  `L3`, `marc150`, `L3m`, `ub-active`) → `l3-<build>.jsonl`, `l3-*.log`; the note is
  `L3-test.md`.
- Landmasses and layouts: `$H/layouts.py BUILD…`, and
  `$H/layouts.py candidates $H/snap-20261006.npz 20261006 30` → `layouts-*.log`.
- What a drawn coast can meet: `$H/l5_coast.py earth` (0.8 min, 4.0 GiB; reads
  `hypsometry/earth-3600000.npz` and `continental-slope/earth-sea-3600000.npz` under
  `artifacts/research-notes/`) and `$H/l5_coast.py artifacts/aethelara/planet-3200k-v56-rift[-s1337]`
  (0.6 min, 3.8 GiB) → `l5-coast-<name>.json|.log`; `$H/l5_show.py` prints a JSON.
- Margin arcs at 200k: `$H/l5_snap.py 20261006|1337 base|L3m|marc150 $H/l5snap-<seed>-<variant>.npz`
  (1 min, under 1 GiB each), then `$H/l5_snapcmp.py $H/l5snap-*.npz` → `l5-snapcmp.log`;
  `$H/l5_batch1.sh` runs these and the coast analyses in turn. The note is `L5-report.md`.
- The two large landmasses (not yet run):
  `$H/l5_land.py artifacts/aethelara/planet-3200k-v56-rift artifacts/aethelara/planet-3200k-v56-rift-s1337`
  (`--timeout 5 --memory 10`, about 4.5 GiB) and
  `$H/l5_land.py snap $H/l5snap-20261006-base.npz $H/l5snap-1337-base.npz $H/l5snap-20261006-L3m.npz $H/l5snap-1337-L3m.npz`
  (`--timeout 4 --memory 4`, under 1 GiB).
