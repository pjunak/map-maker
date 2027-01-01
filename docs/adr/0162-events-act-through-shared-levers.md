# ADR-0162: Every event acts through shared levers; disasters and wards are events

- Status: accepted (implemented for generated and authored events and for wards, LW-E1
  and LW-E2, with each harm judged on its own day, LW-R8; disasters, LW-E3, and the
  levers of other planned packages are not built)
- Date: 2026-11-18
- Evidence: [troubles and falls](../research/living-world/2026-11-11-troubles-and-falls.md),
  [costly wars](../research/living-world/2026-11-11-costly-wars.md),
  [kingdoms that yield](../research/living-world/2026-11-18-kingdoms-that-yield.md).
- Plan: [data model, levers](../strategy/living-world/data-model.md#levers), track E.

## Context

The owner wants natural disasters, generated or set by hand, that change what follows;
events caused by nothing in the history, such as a divine intervention; and a city
spared all wars, raids and famine. The prototype has pestilences, droughts and cold
spells in a seeded schedule, plunder as a scar on a town's trade, and no way to exempt
a place.

## Decision

1. An event changes the world only through **levers**, a short list shared by every
   kind of event: people killed or moved, harvest for a time, damage to a town, a site
   founded or destroyed, a route closed, rule over land, a relation, belief, shares of
   peoples, the strength of a kingdom, protection, a size band, knowledge.
2. Wars, disasters, miracles and authored events use the same levers. A custom event
   is a label and levers; it needs no code.
3. **Disasters** come from a seeded schedule placed by the world: pestilence, drought
   and cold spell as today; flood on the plains of large rivers, eruption at the
   planet's volcanoes, earthquake at plate edges, sea wave on coasts that face them.
   The schedule is written into the resolved scenario, where entries are edited,
   deleted or added.
4. No event changes relief, rivers or climate. A disaster may change land cover and
   leaves a site (a crater, a drowned town) as a marked place.
5. A **ward** is the protection lever on a place for a period: it lists the harms it
   spares and may hold the town's size in a band. Every harm it turns away is written
   as an event of kind `spared`, linked to what would have caused it.
6. Disasters reduce people from the first version. Deaths in war have a lever that
   stays at zero until fitted to Earth.

## Alternatives considered

- **Code per kind of event:** every idea of the owner would need a programmer.
- **Disasters that reshape terrain:** the planet build is fixed, and a revisit must
  not age terrain (ADR-0048).

## Consequences

- The four new kinds of disaster need rates and sizes; they are declared from Earth
  catalogues in a short research round (package LW-E3).
- A warded city needs a size band, or two thousand spared years make it the largest
  city of the world.
- Notes can say why: every effect names its event, every event its causes.

## Refinements

2026-11-19, from the [disasters research](../research/living-world/2026-11-19-disasters-for-the-living-world.md):

- The planet build stores no plates. The history works them out again from the planet's
  forcing seed to place earthquakes and sea waves.
- No event drowns a town: sea waves leave none. Eruptions leave buried towns and
  craters.
- Damage to a town has two forms: plunder's lasting scar, and a disaster's blow that
  the town regains.
- The schedule of disasters is a file beside the resolved scenario, not a part of it:
  the reference world has 22,677 events in 3,000 years.

2026-11-20, from authored events (LW-E1):

- `relation` gains `free` (no overlord). `rule` is refused: a union moves land.
- `people` kills and moves no one yet; `town_damage` waits for the disasters (LW-E3),
  `protect` and `size_band` for the wards (LW-E2), `shares` for several races (LW-H2).
  A lever no rule can honour is refused by name, never ignored.

2026-11-21, from wards (LW-E2):

- A ward names a town by the identity a build gave it and acts in whole centuries like
  every authored event. A town that is not there stops the build.
- Each harm is turned away where its rule falls on the town: a raid's prize and
  stronghold, armies' plunder, a capital's sack and a conqueror's storm, unrest, the
  troubles in its market area. One `spared` event is written per town and cause.
- A size band scales the town's size. A drought or cold spell bounds the rows it
  causes by its start.

2026-12-30, from the build of harm checked on its day (LW-R8):

- A ward turns away a pestilence that starts on a day it holds, and takes the days it
  holds out of a drought or cold spell in its town's market area: the spell bites until
  the ward's first day and again after its last. One `spared` event is written per spell
  and town, on the first day held.
- Every war or raid that plundered a town, took it as a prize, stormed it or sacked it as
  a capital has a `sack` of its own there, one for all it did to the town.
- Each of a town's harms in a century (a sack that plundered it or an unrest) brings a
  lasting loss, with less and less weight: by date the first takes the share drawn for the
  town and century, the second half of it, the third a quarter. Several scars are worse
  than one and no catastrophe. What one war or raid did to the town is one harm; a storm at
  the century's end comes last. The town's trade takes the sum of their logs, its residents
  the product of the rows, so record and town agree. The alternative, one whole loss a
  century by arms, made a second sack cost nothing.
- A century dates its wars, raids and sacks before the towns grow, and the rest at its
  end. What the state at the century's end decides (a conqueror's storm that adds a sack,
  a court that moves to a larger town or with him, a fact no event sets) is dated in the
  century's last year instead of anywhere in it.
- A ward holds days against raids, sacks, conquest and unrest as well. The rules of wars,
  raids and plunder draw without reading a ward; the judge (`pipeline/harm.py`) then takes
  the dated harms in the order of their days and turns away each on a day a ward of its
  town holds. So a ward moves nothing dated before its first day. The alternative, asking
  the ward inside each rule, needs the date of a harm before its war is written.
- A raid turned away keeps its days and goes on to the next prize its scores name among
  the towns it has not passed. A stronghold falls whether or not its town is warded.
- What one war does to one town is one act, and a storm is judged with it. One `spared`
  event is written per town and cause, on the day the harm had.
- Strength decides one dated fight, a client's rising: by the whole factors that hold on
  the first day of the year it is placed in, which the rule draws before it decides. The
  relations of the snapshot keep each factor by the share of the century it holds; where
  they would decide a rising otherwise than its year did, its outcome is pinned like one
  set by hand. The alternative, one strength a century for both, let a blessing change the
  outcome of a rising dated before it.
