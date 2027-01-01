# Owner decisions after the development review — 19 December 2026

The owner answered the six questions of the
[third reading](2026-12-21-outcome-of-the-development-review.md#19-december-2026). This
note records the answers and the problems that stay open for Codex, Opus and Fable.

**Six decisions are made; three standing questions and nine problems are open.** The
[terrain plan](../../strategy/README.md), the
[living-world board](../../strategy/living-world/work/README.md), the ADRs and the code are
unchanged. They follow when the work is scheduled.

## Decisions

| # | Question | Decision | In the owner's words |
|---|---|---|---|
| 1 | The key of a town | **Key a town by its mesh node,** with no founding year and no counter. Every town key changes once, and scenario entries that name a generated town are rewritten in the same change. | "like your variant better" |
| 2 | A town refounded on its old site | **The same town.** Its notes must record the desertion and the rebuilding. | "the same town, the notes need to have the rebuilding" |
| 3 | A ward holds against a final assault | **The assault's three days are spent.** The army gives up after them and no other date moves. Raids keep going on to the next prize. Simplicity decides. | "The three days shouldn't make that much of a difference, so we can keep it that way for the simplicity." |
| 4 | The parent planet for play | **Pin relief v70 provisionally,** before the M5 certificate. "Provisional" means the format freeze of ADR-0167 does not start and the pin may still move before the first real campaign. | "pin provisionally" |
| 5 | The scorecard's landmass rule and the drawn world | **Agreed in principle:** a landmass miss warns, with a veto only for the absurd, and a drawn world is read against Earth, not gated. ADR-0180 is not revised yet. First look for the root of the problem; if none is found, the agreed direction stands. | "I agree, perhaps we can do a bit further analysis on this issue and try to find the root of the problem. If not, this also works." |
| 6 | The paused geography track | **The regional diagnostics may run now.** They measure existing planets and change nothing. The fixes (lake floors, window discharge) and the Earth-land ensemble stay paused. | "Allright, do that." |

Two readings of mine, to be corrected if wrong:

- **Decision 3** is recorded as the variant I recommended (time spent). The sentence
  could also mean "keep today's behaviour", which frees the army three days early. One
  tested case behaves that way today (`tests/test_history_wards.py:157`) and would
  change.
- **Decision 2** asks for more than a key. A town's page and notes must show when it
  was deserted, when it was rebuilt and by whom. What exactly they show is problem 2
  below.

## What the decisions settle

- **Town identity** ([N1](2026-12-21-outcome-of-the-development-review.md#what-identifies-a-thing)).
  Codex's counter by rank is out. The split of a place from its settlements is not
  needed now, because a refounded town stays one town.
- **LW-R8.** Dates no longer depend on whether a ward held. That removes the freed army
  from the design space. It does not remove the three breaks of a fixed schedule
  ([third reading, 4.2](2026-12-21-outcome-of-the-development-review.md#when-harm-happens-and-what-a-later-change-may-touch)).
- **The order of work.** The provisional pin follows the town key, the ground digest and
  the solver, and one seed built on v32 and on v70 with the same code
  ([third reading, section 9](2026-12-21-outcome-of-the-development-review.md#the-proposals-and-their-state)).
- **Diagnostics.** The three regional tests of
  [N4](2026-12-21-outcome-of-the-development-review.md#do-regional-windows-agree)
  may use the guarded slot now.

## Standing questions

No one has decided these. Each has a leaning of mine and wants a proposal.

1. **Which sea misses does adoption carry?** The shelf's share (S1) and the far sea at
   200 to 3,000 m (FS1) miss on both v70 builds, and the median depths just past the
   shelf edge (FS4, FS5) on seed 1337. The reference file codes them as gates while the
   documents treat some as accepted, so M5 cannot pass as coded. My leaning: the areas
   of shelf and far sea follow the owner's drawn coast and should be readings; the
   depth gates stay, judged on Earth's own land.
2. **May an inflow move a drawn lake's level?** My leaning: the drawn outline is the
   owner's and stays; the level follows from the outline; the inflow changes how the
   outlet is cut.
3. **What may a rebuild change once players saw a fact or a map?** My leaning: nothing.
   Rivers do not survive a change of the erosion
   ([third reading, N9](2026-12-21-outcome-of-the-development-review.md#can-a-world-keep-its-rivers-when-it-is-built-again)),
   so a rebuilt planet is a new world and a campaign stays on its pinned one.

## Open problems

Each names what a solution must show. Figures and scripts are in the third reading and
under `artifacts/research-notes/review-third-2026-12-18/`.

1. **The root of the scorecard's failures** (decision 5). Earth's own continents fail
   the landmass rule held out (three of four miss a gate), and a planet made of two
   real continents fails the planet-wide rule in five of six pairs. Why? Candidates: the
   continents are no sample of one kind (size, latitude, tectonic setting); the band is
   the error of a mean over four regions and is applied to worlds with two; single
   measures scale with a landmass's area. Wanted: the cause shown on Earth's own data
   with no build (pieces of Earth of a landmass's size from the cache, the two-continent
   composites scored with the scorecard's own code, each measure against area and
   latitude), and the rule that follows from the cause.
2. **The town key in full** (decisions 1 and 2). A design that carries the key through
   the town table, the deserted-site table, resettlement and court moves; the same
   audit for strongholds, houses and events, whose keys also use the coarse cell; the
   one-off rewrite of authored entries; and what a town's page and notes show for a
   desertion and a rebuilding. Try to break the node key first.
3. **LW-R8 with the time spent** (decision 3). Does the one-pass design
   ([N5](2026-12-21-outcome-of-the-development-review.md#when-harm-happens-and-what-a-later-change-may-touch))
   hold? Three fixtures are still owed end to end: two wars on one town with one ward;
   the storm that makes its own war wait; and a court move dated before the ward that
   changes with it, which needs a rival trade centre. N5 also changes two rules (a sack
   per war and town; a move-in judged on sizes from before the century). Show what they
   do to the history's turnover figures, or a design that needs neither.
4. **Water that depends on the window** (decision 6). Two overlapping windows agree in
   heights and river cells and disagree in drainage area: on 96 % of shared river cells
   at level 2, median 13 %. Wanted: the measurement on the v70 planet at 3.2M nodes for
   levels 1 to 3 (equal heights at identical points, equal receivers, discharge at
   fixed gauges against other placements and against the planet), and a design in which
   a river's flow belongs to the world cell and the finer map stays a generation from
   its parent. The lake-floor defect needs a floor fixed to the lake site. Fixes wait;
   designs and measurements do not.
5. **The provisional pin** (decision 4). The protocol of the parent study, what one
   build alone can and cannot show, and which seed to pin. On the main seed the large
   continent is high (median 638 m, a third above 1 km; Earth's highest continent has a
   median of 494 m); seed 1337 reads 383 m and has other rivers. The owner chooses after
   seeing both.
6. **A held course's own cut.** A held trunk lowers its own head (11 m at the median,
   521 m at the 99th percentile at 200k nodes) and takes its neighbours' land. Is that
   the kernel or the 47 km cells? It decides how safe drawn rivers are.
7. **A fill that prefers the incumbent.** Is the eroded ground of v69 equal to v70's
   before basins are filled? If so, the 5.8 % of land that changed outlet arose in the
   fill alone, and a fill that keeps a still-valid receiver could hold it near zero.
8. **Reach matching without a size threshold.** Two thirds of the reaches classed as
   changed between v69 and v70 sit at a junction where one branch is near the
   threshold.
9. **Reproducibility across machines.** Unverified. Decisions that record their margin
   ([N8](2026-12-21-outcome-of-the-development-review.md#the-potential-solve))
   would put a number on the risk without a second machine. Is a keyed tie-break inside
   a small margin a change of rules or of bookkeeping?
