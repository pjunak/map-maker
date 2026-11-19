# Track B: the history engine

A port of the prototype's rules into `src/map_maker/history/pipeline/`, with their
settings as typed values and their events written when they happen. The rules, their
settings and the traps are in [rules](../rules.md). [Board](README.md#board)

Common to B1 to B8:

- Port behaviour, not structure. The prototype is one long function steered by the
  environment; the product has one module per rule group, typed inputs and no global
  state.
- Every stage takes a `Snapshot` and typed settings and returns arrays and rows. It
  reads no file.
- Every stage has a stable identifier, its own seed and an algorithm identifier.
- Write the events, facts and entities named for the stage in the
  [kinds tables](../data-model.md#kinds), with `caused_by` where the rule knows it.
- Gate of every stage: unit tests on small synthetic graphs that show the rule's
  direction and its invariants; a repeat run with identical hashes; and the stage
  comparison of LW-B0 on the reference world, recorded in the commit message.

## LW-B0: Reference harness

- **Status:** done (2026-11-19).
- **Built:** [`benchmarks/history_reference`](../../../../benchmarks/history_reference/README.md):
  - the prototype writes its arrays at 16 boundaries of chosen centuries
    (`DUMP_YEARS`); the first boundary also holds the state the century received,
    so one dumped century feeds every stage;
  - `stages.py` names the 14 stages, the boundaries each reads and the one it owns;
  - `compare stage` feeds a ported stage (`cases/<stage>.py`) the prototype's arrays
    and compares what it returns; `compare self` holds two prototype runs against
    each other;
  - `figures` works out the [figures to keep](../rules.md#figures-to-keep) of a whole
    history.
- **Gate met:** two prototype runs to the year 1100 give identical dumps at every
  boundary of the years 1000 and 1100; with the dump on, the history equals the
  reference history in every century file up to 1100; the figures tool gives every
  value of the rules page for the three reference histories.
- **For B1 to B8:** add `cases/<stage>.py` for each stage of your package (the table
  in the harness page says which). Where the boundary you own holds arrays another
  stage makes, list your own in the case module's `OWNS`, and sums of floats in its
  `CLOSE`; say why in the commit. Do not edit `stages.py`. Lists that are not arrays
  (wars, marches, raids, houses) come with each boundary your case is handed
  (`reads[name].lists()`); the tool does not compare them, so assert on them in your case. A
  shared dump of the years 300, 1000 and 2000 is in the prototype's
  `out/t/towns-siteport-quick-100`; make your own only if terrain's mesh code has
  changed since the commit named in `.frozen-src/COMMIT`.
- **Settings and state:** read settings from `history/domain/settings.py` and do not
  edit it; a number that is missing there is a constant in your module, listed in
  your report. Declare your snapshot columns beside your rule (`Column`).
- **Dates:** a stage writes its rows undated ([data model](../data-model.md#dates)):
  an event carries the snapshot's year at precision `century` and its causes, and the
  identity of what it begins uses that year. The last stage of the step (LW-B9, with
  LW-F0's plans of wars and `history/domain/placement.py`) dates every row in causal
  order. Only a schedule (troubles) dates its own events. So a stage never needs a
  date that a later stage decides, such as the end of a kingdom taken in a war.
- **Not covered:** the dump was run to the year 1100 only; later centuries use the
  same hooks but were not run with it.

## LW-B1: Ground, capacity and people

- **After:** LW-A3, LW-B0.
- **Stages:** `people`.
- **Read:** [rules: people](../rules.md#rule-groups);
  [civilization on the planet mesh](../../../research/2026-11-10-civilization-on-the-planet-mesh.md);
  [troubles and falls](../../../research/2026-11-11-troubles-and-falls.md);
  [towns that recover](../../../research/2026-11-11-towns-that-recover.md).
  Prototype: `civ.py` (capacity, travel hours), `settle.py` (`people_at`, the
  settlement front), `troubles.py`, `t0_people.py`.
- **Build:** `pipeline/capacity.py`, `pipeline/travel.py`, `pipeline/people.py` (the
  decade step with spread from homelands, growth, die-back and recovery),
  `pipeline/troubles.py` (the seeded schedule of pestilence, drought and cold spell,
  written as events with the `people` and `harvest` levers).
- **Gate:** with no troubles the stepped people equal the closed form; people of the
  reference world per century against the prototype's people file.
- **Leave out:** several peoples (one people, as the prototype); new disasters.

## LW-B2: Kingdoms

- **After:** LW-A3, LW-B0.
- **Read:** [realms first](../../../research/2026-11-10-realms-first.md);
  [wars and unions](../../../research/2026-11-11-wars-and-unions.md);
  [small states and pacts](../../../research/2026-11-13-small-states-and-pacts.md).
  Prototype: `realm.py`, `p1_realms.py`, `fall.py`, `chronicle.py` (`link`).
- **Build:** `pipeline/potential.py` (the potential by sparse solve),
  `pipeline/kingdoms.py` (seats a reach apart, closer in land disposed to division,
  land by flood), `pipeline/falls.py` (a kingdom that ends while its land loses people
  falls into chaos), `pipeline/lineage.py` (a kingdom's identity followed by its
  land). Events `kingdom_began`, `kingdom_ended`, `partitioned`, `fell_into_chaos`.
- **Gate:** kingdoms of chosen centuries against the prototype, given its people and
  its land disposed to division as input.
- **Leave out:** the division rule itself (LW-B8); unions (LW-B7).

## LW-B3: Relations

- **After:** LW-A3, LW-B0.
- **Read:** [realms first](../../../research/2026-11-10-realms-first.md);
  [house falls](../../../research/2026-11-11-house-falls.md);
  [raids in a divided world](../../../research/2026-11-13-raids-in-a-divided-world.md).
  Prototype: `polity.py` (`relations`, `borders`, `need`).
- **Build:** `pipeline/relations.py`: borders between kingdoms, overlords and
  clients, rivals and allies, leagues of small neighbours, the loyal overlord, forced
  relations as an input. Events `became_client`, `left_overlord`, `league_formed`;
  facts `overlord`, `member_of`.
- **Gate:** relations of chosen centuries against the prototype, given its kingdoms.
- **Leave out:** where forced relations come from (LW-E1); faith's part (LW-B6).

## LW-B4: Towns, courts and houses

- **After:** LW-A3, LW-B0.
- **Read:** [settlement gazetteer](../../../research/2026-11-10-settlement-gazetteer.md);
  [towns that recover](../../../research/2026-11-11-towns-that-recover.md);
  [former capitals](../../../research/2026-11-11-former-capitals.md);
  [steadier courts](../../../research/2026-11-11-steadier-courts.md);
  [ruling houses](../../../research/2026-11-11-ruling-houses.md).
  Prototype: `settle.py` (markets, freight, `interact`), `polity.py` (`orders`,
  `capitals`), the `feel`, `luck`, `seat`, `stay` and `house` rules of `t2_towns.py`.
- **Build:** `pipeline/markets.py`, `pipeline/towns.py` (sizes with lags, fortune,
  calamity, deserted sites resettled first), `pipeline/courts.py` (capital, standing,
  court arriving and leaving), `pipeline/houses.py`. Entities `town`, `house`; events
  `founded`, `abandoned`, `resettled`, `house_began`, `house_fell`, `court_moved`.
- **Gate:** towns and capitals of chosen centuries against the prototype, given its
  kingdoms and relations and no wars.
- **Leave out:** plunder (LW-B5); persons (track D).

## LW-B5: Wars, raids and strongholds

- **After:** LW-B3, LW-B4.
- **Read:** the reports from [costly wars](../../../research/2026-11-11-costly-wars.md)
  to [kingdoms that yield](../../../research/2026-11-18-kingdoms-that-yield.md) listed
  under wars in [rules](../rules.md#rule-groups). Prototype: `defence.py`,
  `march_raids`, `site_at` and the war blocks of `t2_towns.py`.
- **Build:** `pipeline/marches.py` (the army of a conquest, a kingdom that yields, the
  conqueror who moves in), `pipeline/raids.py` (ways, odds by strength, one prize),
  `pipeline/strongholds.py` (sited behind a barrier that is a pass, kept, abandoned),
  `pipeline/plunder.py` (the scar and unrest far from the court). Every plunder goes
  through the `town_damage` lever, so a ward can turn it away later.
- **Gate:** marches, raids, strongholds and plundered towns of chosen centuries
  against the prototype.
- **Leave out:** local siting of a stronghold on the ground (LW-I7).

## LW-B6: Faith

- **After:** LW-B3.
- **Read:** [faith and division](../../../research/2026-11-13-faith-and-division.md);
  [frontiers of faith](../../../research/2026-11-13-frontiers-of-faith-and-authored-situations.md).
  Prototype: `faith.py`.
- **Build:** `pipeline/faith.py`: founding, schisms, the creed of a court, spread of
  belief, high seats, the extra hours of rule between faiths, wars of faith. The
  generated faiths are written into the resolved scenario.
- **Gate:** belief and creeds of chosen centuries against the prototype.
- **Leave out:** the `self_rule` flag (gone); pins (LW-E1); deities (LW-J2).

## LW-B7: Unions and risings

- **After:** LW-B3.
- **Read:** [kingdoms that merge](../../../research/2026-11-13-kingdoms-that-merge.md);
  [annexation with a reach](../../../research/2026-11-14-annexation-with-a-reach.md);
  [provinces that break away](../../../research/2026-11-18-provinces-that-break-away.md);
  [clients that rise](../../../research/2026-11-18-clients-that-rise.md).
  Prototype: `unions.py`, the revolt block of `t2_towns.py`.
- **Build:** `pipeline/unions.py` (merge, break at the fall of the house, absorb a
  long-held client within reach), `pipeline/risings.py` (a far province, a client).
- **Gate:** unions, absorbed clients and risings of chosen centuries against the
  prototype.
- **Leave out:** unions set by hand (LW-E1).

## LW-B8: Division by river towns

- **After:** LW-B2, LW-B4.
- **Read:** [self-rule untied from faith](../../../research/2026-11-18-self-rule-by-river-towns.md).
  Prototype: the `PRONE_BY == "water"` block of `t2_towns.py`.
- **Build:** `pipeline/division.py`: land is disposed to division where river towns
  stand thick, and stays so.
- **Gate:** the mask of chosen centuries against the prototype.
- **Leave out:** self-rule of single towns apart from division (not researched).

## LW-B9: The whole history

- **After:** LW-B1 to LW-B8.
- **Carried over from the stage packages,** to settle here:
  - the stages each have their own copy of `event_identity`, of the helpers between
    a key and its number, and of a least-cost search: one copy each, in
    `history/domain/ids.py` and a shared pipeline module;
  - a kingdom that joins or leaves a league that goes on gets a `member_of` fact
    with no event, which the dating stage cannot date: give it an event kind or a
    rule;
  - `HOLY_LEAST` and `FREE_NEED` below 1 can make two crowns each other's overlord
    (the relations stage refuses the cycle): bound both at 1 or more;
  - a pestilence's `people` effect names a bare position, its reach being in freight
    hours, so no town lies in its extent and the residents of LW-D2 lose nobody to it:
    write the towns or cells it reached into the effect;
  - the town table needs each town's identity as a column, written by the rule that
    founds towns (LW-D2's command declares it meanwhile);
  - the snapshot does not store a client's bond; it is worked out in the step from
    last century's overlords, the lineage and the houses that fell.
- **Build:** `pipeline/step.py` joins the stages in the
  [order of a century](../rules.md#one-century-in-order);
  `map-maker history build SCENARIO --output DIR`; the Views row of the main plan and
  the planet guide's list of commands.
- **Gate:**
  - whole history on the reference world: every [figure to keep](../rules.md#figures-to-keep)
    within the stated band;
  - a second run has identical hashes; a run continued from 1500 has identical hashes;
  - a dated research report with the table, and the status in `docs/research/status.md`.
- **Leave out:** anything the prototype does not do.
