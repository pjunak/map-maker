# Track E: authored history

Points the owner sets, and disasters
([ADR-0159](../../../adr/0159-one-scenario-document-with-overrides-and-authored-events.md),
[ADR-0162](../../../adr/0162-events-act-through-shared-levers.md)).
[Board](README.md#board)

## LW-E1: Authored events

- **After:** LW-B3, LW-B7.
- **Read:** [scenario: events, selectors, pins table](../scenario.md#events);
  [frontiers of faith and authored situations](../../../research/2026-11-13-frontiers-of-faith-and-authored-situations.md);
  [kingdoms that merge](../../../research/2026-11-13-kingdoms-that-merge.md).
  Prototype: `faith.forced`, the `pins` of `polity.relations`, the pin blocks of
  `unions.py` and `t2_towns.py`.
- **Build:**
  - `pipeline/levers.py`: applying each lever of the [table](../data-model.md#levers)
    to a snapshot at the right step (people in the decade, kingdoms at the century).
  - `pipeline/authored.py`: resolving selectors against a snapshot; forcing the
    participants and outcome of a built-in kind; custom events; overrides reaching
    every rule through `resolve`; the fit note.
  - Each row of the [pins table](../scenario.md#from-the-prototypes-pins).
- **Gate:** the measured cases of the research, as tests on a small world and as a
  run on the reference world: a union for exactly its years, a pinned war, a faith
  that rises as set, a client held or freed, a land kept united or divided; far from
  an edit the history is unchanged within the figures of those reports; an entry that
  cannot be honoured stops the build.
- **Leave out:** steering earlier history.

## LW-E2: Wards

- **After:** LW-B5, LW-E1.
- **Read:** [scenario, wards](../scenario.md#wards).
- **Build:** the `protect` lever checked wherever a harm falls on a place (plunder,
  conquest of the town's kingdom leaves the town unsacked, troubles and disasters in
  its market area), the `size_band` lever, and the `spared` event linked to the harm.
- **Gate:** the worked example of the scenario document: the city is never plundered,
  never loses people to a listed harm, stays in its band, and has one `spared` event
  per harm turned away; a raid turned away takes another prize.
- **Leave out:** protection of a whole kingdom (an override can forbid its fall).

## LW-E3: Disasters

- **Status:** research first.
- **After:** LW-B1.
- **Settle, in a dated report:** for flood, eruption, earthquake and sea wave: how
  often and how large on Earth (public catalogues), where the planet build places
  them (plains of large rivers by discharge; the planet's volcanoes; plate edges;
  coasts that face them), how long each lasts, and what each does through the levers
  `people`, `harvest`, `town_damage` and `site`. Check that the seeded schedule gives
  Earth's counts per century on the reference world.
- **Build:** the four kinds in `pipeline/troubles.py`'s schedule, written into the
  resolved scenario; sites left behind (a drowned or buried town) as entities.
- **Gate:** the report's counts; a disaster set by hand happens at its date, lasts
  its duration and changes people after it; with the new kinds off the history is the
  reference.
- **Leave out:** any change of relief, rivers or climate.
