# Outcome of the development review of 18 to 21 December 2026

Two models, Codex (OpenAI) and Fable (Anthropic, with Opus workers), argued about the
strategy of Map Maker in twelve documents. Each corrected the one before, so none can be
read alone. This page says what the argument came to. It replaces the twelve, which stay
in Git.

It was about the whole project: what to build first, whether the planet is good enough,
whether a world can keep its identity when it is built again, and what a history must
guarantee before a campaign is played on it.

**How to cite and read the originals.** Figures below name their source by date and
number, for example (19 Dec, 5). Read one with
`git show d81ad54:docs/research/reviews/<name>`.

| Number | Author | File |
|---|---|---|
| 18 Dec, 1 | Codex | `2026-12-18-development-review.md` |
| 18 Dec, 2 | Fable | `2026-12-18-development-review-second-reading.md` |
| 18 Dec, reply | Codex | `2026-12-18-development-review-reply.md` |
| 18 Dec, 3 | Fable | `2026-12-18-development-review-third-reading.md` |
| 19 Dec, 4 | Codex | `2026-12-19-development-review-fourth-reading.md` |
| 19 Dec, 5 | Fable | `2026-12-19-development-review-fifth-reading.md` |
| 20 Dec, 6 | Codex | `2026-12-20-development-review-sixth-reading.md` |
| 20 Dec, 7 | Fable | `2026-12-20-development-review-seventh-reading.md` |
| 20 Dec, 8 | Codex | `2026-12-20-development-review-eighth-reading.md` |
| 20 Dec, 9 | Fable | `2026-12-20-development-review-ninth-reading.md` |
| 20 Dec, 10 | Codex | `2026-12-20-development-review-tenth-reading.md` |
| 21 Dec, 11 | Fable | `2026-12-21-development-review-eleventh-reading.md` |

"Note of 19 Dec" and "note of 20 Dec" are the two
[decision](2026-12-19-owner-decisions-after-the-development-review.md)
[notes](2026-12-20-owner-decisions-after-the-seventh-reading.md), which stay in this
folder. Scripts and data are on the owner's machine only, under
`artifacts/research-notes/review-*-2026-12-*/`.

**Worlds the figures come from.** "The tests' world" is a synthetic planet of 3,000
nodes, built for years 100 to 1500. "800k" and "3.2M" are planets of the drawn world by
mesh nodes. "The stored history" is a whole history of relief v70 at 3.2M nodes, years
100 to 3000. Relief v70 is the generated relief; relief stitched from Earth came later
([ADR-0193](../../adr/0193-relief-may-be-stitched-from-earths-patches.md)).

## The short answer

1. **Play before more relief.** No delivery to the table needs another relief version.
2. **A world's identity is its eroded ground.** Another erosion run is another world. A
   campaign therefore keeps its planet build and its history build.
3. **The scorecard's bands are narrower than the scatter they test.** Earth's own
   continents fail them. They compare versions; they cannot say that a drawn world is
   wrong. The owner agreed in principle; ADR-0180 is not revised yet.
4. **Regional windows agree in height and disagree in water,** because each window
   routes a different disc of ground. Exact repetition on world-fixed sheets is the
   owner's target. How the sheets join is unsolved.
5. **A harm must be judged on its own day,** and nothing dated before a change may move.
   That is built (LW-R8). A re-run of a century from a campaign's present is not.
6. **Keys must depend on nothing but what they name.** The raid and sack keys are
   repaired. The town key is decided, specified and **not built**.
7. **The century stays the unit of political history.**
8. **An own exact factorisation would cut a 3.2M history from about 21 minutes to
   between 2 and 5.5.** It is specified and not built.

## The owner's decisions

They are binding. The words are the owner's; the last column is the state on
1 January 2027.

### 19 December 2026

| # | Question | Decision | In the owner's words | State |
|---|---|---|---|---|
| 1 | The key of a town | **Key a town by its mesh node,** with no founding year and no counter. Every town key changes once, and scenario entries that name a generated town are rewritten in the same change. | "like your variant better" | **Not built.** |
| 2 | A town refounded on its old site | **The same town.** Its notes must record the desertion and the rebuilding. | "the same town, the notes need to have the rebuilding" | Built for identity: a resettled town keeps it. The town's record has a dated row with a sentence for the desertion and for the resettling; neither says who came. |
| 3 | A ward holds against a final assault | **The assault's three days are spent.** The army gives up after them and no other date moves. Raids keep going on to the next prize. Simplicity decides. | "The three days shouldn't make that much of a difference, so we can keep it that way for the simplicity." | Built (LW-R8, `c546003`). |
| 4 | The parent planet for play | **Pin relief v70 provisionally,** before the M5 certificate. "Provisional" means the format freeze of ADR-0167 does not start and the pin may still move before the first real campaign. | "pin provisionally" | Not recorded in the plan or the board. The rehearsal history stands on v70. |
| 5 | The scorecard's landmass rule and the drawn world | **Agreed in principle:** a landmass miss warns, with a veto only for the absurd, and a drawn world is read against Earth, not gated. ADR-0180 is not revised yet. First look for the root of the problem; if none is found, the agreed direction stands. | "I agree, perhaps we can do a bit further analysis on this issue and try to find the root of the problem. If not, this also works." | Root found ([below](#does-the-scorecard-test-the-right-thing)). ADR-0180 still to revise. |
| 6 | The paused geography track | **The regional diagnostics may run now.** They measure existing planets and change nothing. The fixes (lake floors, window discharge) and the Earth-land ensemble stay paused. | "Allright, do that." | Diagnostics done. Fixes open. |

### 20 December 2026

| # | Question | Decision | In the owner's words | State |
|---|---|---|---|---|
| 1 | Build the raid key and the storm's own row | **Yes.** | "Yes, do that." | Built (`d22aaa8`). |
| 2 | Play the rehearsal now | **Yes.** | "Yes, do that." | Prepared (the town Derirwick). Not played. |
| 3 | Is a kingdom's reach meant literally | **Recorded as the strict rule,** as its own change before a real campaign. The owner asked for an explanation and raised no objection to the recommendation; this is Fable's reading, to be corrected if wrong. | none | **Not built.** |
| 4 | One scar twice on residents | **Scars stack with diminishing weight:** several are worse than one, but not catastrophic. | "Perhaps the scars could 'stack diminishingly' so multiple scars would be worse than one, but not so catastrophic." | Built (`a9c01dc`): shares of 1, 1/2, 1/4 in order of date. |
| 5 | Maps: exact repetition, or agreement on what is drawn | **Exact repetition on world-fixed sheets is the target.** No shortcut that can surface later. | "Wouldn't A be the 'proper' solution? I would like to avoid taking shortcuts when those can bite us later." | **Not built;** design open. |
| 6 | The closing year | **Accepted:** a century's closing state holds after its last year. The owner would ideally have exact dates for large events and proposed splitting history from the present. | "I understand. Ideally we would have exact dates for such a large events like monarch changes or changing of a capital city." | Built: state without an event takes the century's last year (`8a3c8e6`); every event has a day (`37f7bbe`); a campaign holds the present (LW-G0). |
| 7 | The reproducibility promise | **Promise what is tested:** the same bytes on this machine and runtime, across processor kernels and compiler targets. | "ok" | Not met by the potential solve ([below](#the-potential-solve)). |
| 8 | The seed | **The main seed, for now.** In the product a seed is random or typed by the user. | "let's use the main for now. The seed will be randomly generated or inserted by the user in the real program, we can use the current for our purposes." | In force (20261006). |

Decision 3 of 19 December and decision 3 of 20 December are readings by Fable of an
answer that left room; the notes ask the owner to correct them if they are wrong. The one
of 19 December could also have meant "keep today's behaviour".

## The questions and their answers

### Which planet carries play

**Conclusion.** Separate a *pin* (the build a campaign stands on) from a *certificate*
(the claim that a planet passes Earth's gates). Pin early, certify later. A history
opens only on the ground it was built on.

- The reference histories stand on relief v32, 38 relief versions before v70
  (18 Dec, 2). Both meshes have identical points and land, so a v32 history opened on
  v70 without an error, for the game master and for the player (18 Dec, 3).
- v70 has 7.9 % more capacity than v32, 34 % arid land against 27 %, and a median height
  of 375 m against 724 m (19 Dec, 5). Nobody has compared two whole histories on them.
- On what history reads, the seeds 20261006 and 1337 differ by 5 % or less, but their
  heights correlate at 0.20: two unrelated mountain layouts, because the owner drew
  coasts only (19 Dec, 5).
- **Two identities are needed** (20 Dec, 7). A history is valid on any build with the
  same *ground*: a hash of what history reads, with ocean heights set to zero. A
  *picture* belongs to one build: the existing build hash. Ten places join a history to
  a planet. The hash of four arrays first proposed missed discharge, climate and radius.
- **Withdrawn:** the lean to seed 1337 (19 Dec, 4), which rested on an aggregate of four
  drawn continents.

### Does the scorecard test the right thing

**Conclusion.** No, for a landmass or a drawn world. The band is how far Earth's figure
moves when one continent is left out. It is used as if it were the difference between two
Earths, which is two to three times larger.

- Held out one at a time, Earth's four large continents miss 4, 7, 0 and 4 of nine
  landmass gates (Eurasia, Africa, North and South America; 19 Dec, 4). Three of four
  fail at least one.
- Planets made of two of Earth's continents fail the planet-wide rule in five of six
  pairs (18 Dec, 3).
- A leave-one-out band is about a third of the continents' spread. Another world of four
  Earth-like continents differs from Earth by 0.71 of that spread, of two by 0.87
  (19 Dec, 5).
- The main seed's high landmass (median 638 m against a ceiling of 532 m; 18 Dec, 1) lies
  inside what pieces of Earth of 20 million km² give: 177 to 826 m (19 Dec, 4).
- **Refuted, each by the next reading:** an allowance for the widest held-out miss
  (circular); "Earth inside the middle 90 % of the generator's seeds" (rewards a noisy
  generator); a multiplier by count of landmasses; a distance of 6.53 as a veto (never
  fires on flat worlds); a predictive distance *z* (two real pieces of Earth read 4.15,
  and about a third of ordinary pairs of 17.4 million km² read beyond 2; 20 Dec, 6 and
  7); an envelope of Earth's pieces as a veto (Earth with 200 m more sea breaks it:
  12.49 % flat land against a limit of 12.81 %; 20 Dec, 6).
- **Agreed at the end:** no veto. Print each figure beside Earth's and the range of its
  continents, with one word (within, higher, lower). To judge a *generator change*,
  compare versions on Earth's own land with at least five common seeds (18 Dec, 3).
  More statistics on one Earth have diminishing returns (20 Dec, 7).
- **Not the map's fault:** the far sea at 200 to 3,000 m (FS1) is too small on Earth's
  own coast as well, 5.85 to 7.31 % on eight floors against a lower limit of 7.48 %
  (19 Dec, 4). The shelf share (S1) follows the drawn coast.

### Can a world keep its rivers when it is built again

**Conclusion.** Only if the eroded ground is kept. Rivers are a legacy of one erosion
run; no later device restores them without cutting the land.

- From v69 to v70, with the same mesh and land, 5.8 % and 5.6 % of land drained to
  another outlet (18 Dec, 3; the 6.9 and 7.5 % quoted first counted each node of a closed
  lake as an outlet).
- At 200k nodes a rule that acts after erosion moves 0.9 % of outlets, a new erosion seed
  52 % (18 Dec, 3).
- **Refuted: kept drainage,** that is, exporting a build's trunk rivers and holding them
  in the next build. In 16 builds, holding a build's own trunks with *nothing else
  changed* moved 10.5 % of land to another outlet, lowered the median height by about
  7 %, and cut gorges of 650 to 1,170 m through raised ground (18 Dec, 3).
- **The kernel for drawn rivers has two defects** (19 Dec, 5). It makes a river's source
  lower than its lowest neighbour off the course, so a source becomes a pit. And an
  interior node can fall below the level it drains to (150 m became 9.5 m with the end
  held at 50.5 m). A rule that lowers each next node only as far as needed cut the source
  by 0.1 m at the median instead of 55 m.
- **Possible, for rules after erosion only:** a fill that keeps the old receiver while it
  descends at least half as steeply as the best one. Land to another outlet fell from
  0.898 to 0.157 % at 200k without a cycle (19 Dec, 5). The earlier cycle
  (19 Dec, 4) came from mixing two surfaces. It makes a build depend on its predecessor,
  so the predecessor must be a named input (20 Dec, 6).
- **Telling what changed** is possible on one mesh: class every receiver edge, and report
  area moved, mouths moved and lakes by footprint. Whole-basin overlap is not enough: 57
  of 669 basins that kept 95 % both ways had a changed main stem (18 Dec, 3). Across
  meshes nothing matches (5 of 867 major rivers).

With stitched relief the planet's ground comes from Earth's patches, and
[ADR-0195](../../adr/0195-valleys-of-stitched-relief-grow-with-their-rivers.md) decides
its valleys. The first conclusion holds there too: what is not stored is another world.

### Do regional windows agree

**Conclusion.** Heights yes, water no. The cause is the routed disc, which follows the
camera. The direction is water computed on world-fixed sheets.

**Measured.**

- At identical points the ground of two windows is bit-equal. The 0.3 to 1.5 m RMS on
  record is resampling (18 Dec, 3). The one real difference is the floor of a small lake,
  taken from the window's own pixels: 3.6 m RMS and at most 23 m on lakes the rim cuts.
- On v70, cells that are drawn as river in one of two windows only: 0 at level 1, 243 at
  level 2, 354 at level 3 (20 Dec, 6). The trunk agrees within 0.06 % (19 Dec, 5).
- The routed disc alone causes this; the grid and the level above contribute nothing
  (20 Dec, 9).
- A wider disc helps without being monotone: at level 3 the count runs 354, 193, 29, 38,
  0 for margins of 1.25, 1.5, 1.75, 2.25 and 3 radii (note of 20 Dec). At level 2 it is
  0 from 1.5 on. A threshold on a sum over different ground cannot be monotone.
- Each crossing node's own area is left out of what enters a window. Restoring it takes
  level 2 from 243 cells to 114 (20 Dec, 9). The part inside the rim must not be counted
  twice.
- The seals beside river entries
  ([ADR-0129](../../adr/0129-inherited-rivers-do-not-leave-beside-their-entry.md)) are
  needed: without them five inherited rivers of 2,500 to 31,400 km² leave a level-1 window
  at once (20 Dec, 7).

**Designs, in the order they fell.**

| Design | Why it failed, or what it costs |
|---|---|
| The parent cell as routing unit | Floods the land: 6.2 % under more than 10 m of fill against 0.4 % (19 Dec, 5). |
| No seals | Rivers leak (20 Dec, 6 and 7). |
| Inherited rivers held on the parent's course | Kept every inflow and failed its gates: a straight line between planet nodes is not where the valley is (note of 20 Dec). Untested along the warped course. |
| One exact solution over all sheets, by summaries of spills | Exact, and unbounded: every request on the fixture fetched all 24 sheets, and level 3 has about 10¹² cells (20 Dec, 9). |
| Catchment units with one port each | Exact and conserving, with false geometry: long runs of river along unit edges rise from 39 to 247 (21 Dec, 11). |
| **A world-fixed sheet with a fixed halo,** exits and inflow from the level above, no walls | **Standing proposal, not built.** Repeats by construction. Its price is at the seams: on the fixture 12 to 21 drawn links per 36 units step down in discharge and 3 to 11 streams end there (21 Dec, 11). |

- On five real sites, 98 % of level-1 sheets settle their fill within two rings of
  neighbours and 97 % their receivers, but 39 % their supply, because a river imports rain
  from hundreds of kilometres. Without the level above nothing inland settles
  (21 Dec, 11).
- **The next experiment** is fixed: the plain and the lake site at levels 2 and 3, a
  block of 3 × 3 sheets. Abandon the design if more than about 5 % of drawn cells change
  at seams, or if the plain's inflow misses by more than 20 % of drawn discharge.
- **Measure by destination.** A percentile hides the loss of a whole stream: one joined
  cell lost 99.86 % of its water while the 90th percentile stayed near 2 % (20 Dec, 6 and
  7). The gate is "no drawn cell loses over 2 %".

### What identifies a thing

**Conclusion.** A key may depend only on what it names: not on a date, a counter, a
neighbour, the order of work or an outcome.

- **Towns.** The key uses a cell of about 2.3 km, the founding century and no counter.
  Mesh points are jittered, so close pairs occur everywhere: 1,211 pairs of land nodes
  share a cell at 3.2M (18 Dec, 3). Two towns founded together in one cell stop the
  build; an 800k history stopped in 2100 (18 Dec, 2).
  - *Refuted:* a counter by rank (removing one twin gives its key and its notes to the
    other); a hash of the stored coordinates (changes on 2.9 of 3.2 million nodes when
    worked out again from longitude and latitude); carrying the key in the tables.
  - *Agreed:* the hash of the node's level-30 cell (about 9 mm), worked out where it is
    needed (19 Dec, 5). 107,223 towns and 2,884 strongholds of the stored history give no
    collision (21 Dec, 11). A stronghold's key adds its century, because 192 places carry
    more than one. The public cell stays at level 12: it is what a player may know.
  - *Specified* in `review-eleventh-2026-12-21/batch/REPORT.md` of the research notes.
- **Raids.** The old key left out the defender and depended on the order of jobs; with
  the sack merge below it stopped 10 of 60 synthetic histories (20 Dec, 7). The key is
  now the century, the raider and the link crossed. All 60 build (note of 20 Dec).
- **Sacks.** One row for a town and century could not name two armies, and made one war
  wait for another. Now each cause has its own row and the town's lasting loss lies on
  the earliest act that earned it: 900 of 900 century snapshots stayed byte-equal and
  sack rows rose from 78,782 to 106,150 (21 Dec, 11; built in `57a87ed`).
- **Still dependent on order:** the strongholds a raid meets are changed while the
  century's raids are worked out, so 23 of 330 ways met one built by an earlier job
  (20 Dec, 9).

### When harm happens, and what a later change may touch

**Conclusion.** Nothing dated before a change may move. Harm is dated first, judged on its
day, and only then do towns grow.

- The old rule masked a whole century. A ward from 1470 gave a storm of 1453 a lasting
  loss of 0.212 (20 Dec, 8).
- *Refuted:* a second pass over a fixed schedule (three loops, one of which makes a war
  wait for the sack it causes; 18 Dec, 3 and 19 Dec, 4); judging a court's move on sizes
  from before the century (changes 264 of 594 decisions; 19 Dec, 5); a general engine of
  resumed armies (21 Dec, 11).
- LW-R8 built the judge by day, with its own design and wider checks. A conqueror's storm
  is judged on the century's last day, or with the act of its war at that town. That also
  settles the closing occupation under a ward, which the note of 20 December left open.

**Running the century of a campaign's present again** is agreed in outline and not built.
LW-G3's second step waits for these rules (21 Dec, 11):

| Rule | The case that makes it necessary |
|---|---|
| **R1.** An intervention turns away named acts, listed against the history accepted when it was entered. | Judging against the last history undid the first of two interventions in 4 of 4 plans. |
| **R2.** An act begun at or before the present completes. | A raid under way was cut from 82 to 59 days. |
| **R3.** A spared row names only interventions that start before the act. | A second ward re-dated a row of 251. |
| **R4.** Politics read the people they first read; deaths and the closing people are real. So the century's political people must be stored. | Without it a second ward changed 14 events and 3 facts of the past. Returning the stored people whole published a false death toll. |
| **R5.** Residents follow the accepted path up to each intervention. | 42,115 of 396,667 listed persons vanished from a year already shown. |
| **R6.** The check: rows at or before the present are byte-equal, ends after it excepted, and every eligible intervention removes its act. | A conquest ward passed by doing nothing. |
| **R7.** A reload is the stored build and the ordered interventions. | Passed. |

Campaign changes now leave earlier residents alone (`f9f99d7`), which meets R5 for a
forecast, not for a re-run. Open inside the rules: what "eligible" means for a conquest,
whose march and storm share dates, and where the political people are kept.

### What a closing date means

**Conclusion.** The political map is drawn again from each century's people. A change that
no event explains is an inference about the century's end and is dated in its last year.

- In the stored history 44,249 facts without a cause lay on a drawn year before the
  century's last; with the last year none does, and no new fact precedes its cause
  (21 Dec, 11).
- *Refuted:* treating every row without a day as late (hides a ward whose effect is
  visible; 20 Dec, 8); one key for when any row takes effect (puts 287 participants
  before their birth; 20 Dec, 10); naming a town's founding as the cause of its ownership
  (too early in 15,093 of 24,352 cases; 20 Dec, 10).
- 28,780 of 106,770 towns changed hands at least once with no event (20 Dec, 9). Both
  sides recommend saying so on the page ("by the close of the 27th century held by Wond,
  a client of Sosun; no recorded event explains it") and inventing no war. No such
  wording was found in the code.

### Could history run in shorter steps

**Conclusion.** No, and it is not needed. The map of kingdoms has no memory; the rules
read it each step and explain the differences as wars and falls. Read ten times as often,
it makes more events.

- Over 1,000 years on four seeds: 352 kingdoms ended at decade steps, 156 at century
  steps (note of 20 Dec). With the political map redrawn only each century the decade
  runs fall to 184 (20 Dec, 9).
- With the same draws of troubles, people and the settled map were identical at all 40
  checkpoints (21 Dec, 11). The step changes the record, not the world.
- **Open:** whether a political model with memory could run finer. Nobody proposes it
  before real play.

### The potential solve

**Conclusion.** Replace the iteration by a factorisation made once per build, in our own
compiled kernels.

- On v70 at 3.2M the two solves took 165 of 177 s over five centuries (20 Dec, 10).
- Keeping the assembled matrices saves about 2 %, a warm start 3 to 26 % of iterations
  (18 Dec, 2).
- The matrix is symmetric with every pivot at least 1, so no pivoting is needed. With a
  nested-dissection ordering the fill at 3.2M is 44,137,487 entries; ordering takes about
  0.5 s, a factor about 3 s, a solve about 0.09 s (20 Dec, 6; note of 20 Dec). Both
  factors together keep 0.86 GiB (20 Dec, 8).
- Today's solve gives other bytes under another processor kernel or thread count;
  SuperLU's under another kernel. The own factorisation kept its bytes in every variant
  tried (19 Dec, 5).
- Expected saving, derived and not measured: about 21 minutes down to between 2 and 5.5
  (21 Dec, 11).
- *Refuted:* keeping SuperLU's own object (4.3 GiB a range), multigrid, a fixed number of
  iterations, and a keyed tie-break for near ties (nothing is near enough).

The package
[LW-B12](../../strategy/living-world/work/b-history-engine.md#lw-b12-the-potential-solve)
still plans the kept matrices and excludes a factorisation "(memory, a copyleft
dependency)". Both reasons are refuted.

### How far a kingdom rules

**Conclusion.** A kingdom owns one link past its limit, at any cost. The strict rule is
the documented one.

- At 800k in the year 600, 7.2 % of ruled nodes lay past the limit of 840 weighted hours,
  by up to 29,168 hours (20 Dec, 7).
- Strict, on four seeds at 800k: ruled nodes −5.3 % and ruled people −0.9 % on each.
  Conquests moved by −12.4, −6.2, +7.8 and −12.6 %, so event totals cannot judge the rule
  (20 Dec, 9).
- **The gate is an oracle:** a plain shortest-path search on small graphs. A wrong cut at
  the exact boundary gives the same bytes on the tests' world (21 Dec, 11).
- The same overshoot exists in the "far from other faiths" test and in the 60 hours of
  markets (at most 0.23 % of served people; one town loses up to 27 %).
- **Kingdoms without land.** A seat can be chosen where nobody may rule. The stored
  history has one such kingdom in 4,264 kingdom-centuries (21 Dec, 11).

## The proposals and their state

State on 1 January 2027, checked against the code and the Git log.

### Built

| Proposal | Where |
|---|---|
| Raid key by the link; a storm's own row | `d22aaa8`, refined in [ADR-0158](../../adr/0158-history-is-a-record-of-entities-events-and-facts.md) |
| A row for each cause of a sack; the loss on the act that earned it | LW-R8, `57a87ed` |
| Harm judged on its day; a raid goes on to the next prize | LW-R8, `8a3c8e6`, `c546003` |
| Diminishing scars | LW-R8, `a9c01dc` |
| Closing state in the century's last year; the shown century | `8a3c8e6`, `302d2f0` |
| The present of a place: date, forecast, pages, map and player export agree | LW-G0, [ADR-0173](../../adr/0173-a-campaign-keeps-the-date-and-a-forecast.md) |
| The record of play without tellings, ahead of LW-G2 | LW-G3 step 1, `7e7c89f` to `63ae27f` |
| What changed between two histories | LW-K2, `451acd5` |
| The app opens a stored planet build | `de5c77b` |
| A history refused on another planet build | Partly: in the app, for a planet opened from its build (`de5c77b`) |

### Open

| Proposal | State |
|---|---|
| Town and stronghold keys from the mesh node | Decided 19 Dec (1). The code still uses the founding century and the level-12 cell. |
| Strict reach, with the faith and market cuts | Decided 20 Dec (3). `kingdoms@1`, `faiths@2` unchanged. |
| No kingdom without land | About ten lines. `kingdoms@1` unchanged. |
| Own factorisation | LW-B12 is rewritten to it (1 Jan 2027). `kingdoms-potential@1` unchanged. |
| Raid spacing in double precision | At spacing 0, 295 of 472 selections came back short (20 Dec, 8). No effect at the default of 150 km. |
| Ground hash at the joins; a mask bound to its build | The overlay adapter checks the node count and 64 towns; `--mask` takes any matching file. |
| Parent study on v32 and v70; the pin written down | Which planet to pin is open again, now that relief can be stitched. |
| The rehearsal | Prepared, not played. |
| Re-run of the present century (R1 to R7) | LW-G3 step 2. |
| Water on world-fixed sheets; own area of crossing nodes; a margin per level; a lake floor fixed to its site | Nothing built. |
| Regional scorecard checks: heights, receivers and discharge at fixed gauges | The seven regional entries have no scorer. |
| Revision of ADR-0180 and a scorecard print-out | Agreed in principle 19 Dec (5). |
| A switch between two planet builds; a list of changed rivers and crossings | The last item of M4. |
| The two defects of the drawn-river kernel | Open. |
| Scorecard caches anyone can rebuild (18 Dec, 1) | The scripts that make both Earth caches lie in `artifacts/`, which Git ignores. |
| Perturbation tests for every key (20 Dec, 7) | Written for raids (`d22aaa8`); the town and stronghold keys wait for their change. |
| Window calculations moved from the adapter into the pipeline | `adapters/planet_region.py` has 2,417 lines. |

### Ideas nobody tested

- **A classifier** that tells patches of Earth from generated ones and names why
  (18 Dec, 2), with whole spatial blocks held out. It could judge stitched relief.
- **Six questions on two towns and a road** as a repeatable test of the tools
  (18 Dec, reply).
- **A clue check:** count the independent sources that reach the party for a secret
  (18 Dec, reply). Needs LW-G2.
- **One dated ruin,** visible before and after its event (18 Dec, reply).
- **One sheet for a world:** relief, climate, capacity and a table by drawn continent
  (19 Dec, 5).
- **Observed winds into the moisture solver,** to bound what a better circulation could
  gain (18 Dec, 2). Parked: a failure would not clear circulation.
- **History against Earth's regularities,** such as how long large states last. Start with
  one matched definition (18 Dec, reply).

### Rejected or overtaken

| Proposal | Why |
|---|---|
| Kept drainage | Refuted by 16 builds (18 Dec, 3). |
| Linear replay of uplift | Its premise was kept drainage. Stitched relief takes heights from Earth. |
| Comparing landmasses by uplift class | The cause was known: a swell that falls by chance on one landmass (18 Dec, 2). |
| Any landmass veto | Refuted on Earth's own land (20 Dec, 6). |
| Decade steps | Measured; see above. |
| A wider margin as the way to exact repetition | Not monotone (20 Dec, 8 and 9). It stays an aid for today's windows. |
| Blame by the earliest-dated raid | Overtaken by a row for each cause (21 Dec, 11). |
| A keyed tie-break inside a small margin | A change of rules with nothing to decide (19 Dec, 4 and 5). |

## Problems the argument found that are still open

1. **Two towns in one cell stop a build.** The error says "the mesh is too fine"; the
   cause is the key.
2. **Water depends on the camera** at levels 2 and 3, and no design for the joins is
   proven.
3. **Water on lakes, coasts and stitched ground is unmeasured.** The window pairs are
   few, all on one generated planet; level 3 was never in the census.
4. **A raid's outcome can depend on the order of raids,** through the strongholds.
5. **Nobody knows what a change of parent does to a history.**
6. **Reproducibility on another machine is untested.**
7. **FS1 is a defect of the generator,** not of the drawn coast.
8. **Events that name kingdoms born later.** 175 in the stored history, 141 of them
   `partitioned` (21 Dec, 11). The dating rules have changed since; nobody has counted
   again.
9. **Three standing questions of 19 December,** each with a leaning and no decision:
   which sea misses adoption may carry (leaning: areas that follow the drawn coast are
   readings, FS1 is a known defect); whether an inflow may move a drawn lake's level (no:
   the outline stays and the conflict is reported,
   [ADR-0184](../../adr/0184-drawn-lakes-are-cut-below-their-lowest-rim.md)); what a
   rebuild may change once players saw it (nothing they saw).

## What the argument taught about method

- **Test the smallest case that could refute a proposal before defending it.** Kept
  drainage, the landmass veto and three water designs fell to short experiments.
- **Show that an arm was exposed.** A ward that removes nothing proves nothing: 285 of
  453 replay arms had nothing to act on (21 Dec, 11).
- **Hold the draws common** when two rules are compared; otherwise the seed is measured.
- **Gate a rule on what it touches directly,** or on an independent computation of its
  definition. Event totals of one history are chaotic.
- **Compare everything a reader reads.** Equal snapshots hid moved effects, places and
  dates.
- **Perturb every key:** reverse the order of work, remove a sibling, change the outcome.
  Keys of untouched things must not move.
