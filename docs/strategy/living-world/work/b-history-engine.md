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
    history, for reading; `report` sets two sources built on the same seeds side by
    side, with the sacks of one town and the dated rows by year of the century
    ([LW-R10](r-rework.md#lw-r10-figures-as-a-report)).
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
  [civilization on the planet mesh](../../../research/living-world/2026-11-10-civilization-on-the-planet-mesh.md);
  [troubles and falls](../../../research/living-world/2026-11-11-troubles-and-falls.md);
  [towns that recover](../../../research/living-world/2026-11-11-towns-that-recover.md).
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
- **Read:** [realms first](../../../research/living-world/2026-11-10-realms-first.md);
  [wars and unions](../../../research/living-world/2026-11-11-wars-and-unions.md);
  [small states and pacts](../../../research/living-world/2026-11-13-small-states-and-pacts.md).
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
- **Read:** [realms first](../../../research/living-world/2026-11-10-realms-first.md);
  [house falls](../../../research/living-world/2026-11-11-house-falls.md);
  [raids in a divided world](../../../research/living-world/2026-11-13-raids-in-a-divided-world.md).
  Prototype: `polity.py` (`relations`, `borders`, `need`).
- **Build:** `pipeline/relations.py`: borders between kingdoms, overlords and
  clients, rivals and allies, leagues of small neighbours, the loyal overlord, forced
  relations as an input. Events `became_client`, `left_overlord`, `league_formed`;
  facts `overlord`, `member_of`.
- **Gate:** relations of chosen centuries against the prototype, given its kingdoms.
- **Leave out:** where forced relations come from (LW-E1); faith's part (LW-B6).

## LW-B4: Towns, courts and houses

- **After:** LW-A3, LW-B0.
- **Read:** [settlement gazetteer](../../../research/living-world/2026-11-10-settlement-gazetteer.md);
  [towns that recover](../../../research/living-world/2026-11-11-towns-that-recover.md);
  [former capitals](../../../research/living-world/2026-11-11-former-capitals.md);
  [steadier courts](../../../research/living-world/2026-11-11-steadier-courts.md);
  [ruling houses](../../../research/living-world/2026-11-11-ruling-houses.md).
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

- **After:** LW-B3, LW-B4, LW-F0.
- **Read:** the reports from [costly wars](../../../research/living-world/2026-11-11-costly-wars.md)
  to [kingdoms that yield](../../../research/living-world/2026-11-18-kingdoms-that-yield.md) listed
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

- **After:** LW-B3, LW-F0.
- **Read:** [faith and division](../../../research/living-world/2026-11-13-faith-and-division.md);
  [frontiers of faith](../../../research/living-world/2026-11-13-frontiers-of-faith-and-authored-situations.md).
  Prototype: `faith.py`.
- **Build:** `pipeline/faith.py`: founding, schisms, the creed of a court, spread of
  belief, high seats, the extra hours of rule between faiths, wars of faith. The
  generated faiths are written into the resolved scenario.
- **Gate:** belief and creeds of chosen centuries against the prototype.
- **Leave out:** the `self_rule` flag (gone); pins (LW-E1); deities (LW-J2).

## LW-B7: Unions and risings

- **After:** LW-B3, LW-F0.
- **Read:** [kingdoms that merge](../../../research/living-world/2026-11-13-kingdoms-that-merge.md);
  [annexation with a reach](../../../research/living-world/2026-11-14-annexation-with-a-reach.md);
  [provinces that break away](../../../research/living-world/2026-11-18-provinces-that-break-away.md);
  [clients that rise](../../../research/living-world/2026-11-18-clients-that-rise.md).
  Prototype: `unions.py`, the revolt block of `t2_towns.py`.
- **Build:** `pipeline/unions.py` (merge, break at the fall of the house, absorb a
  long-held client within reach), `pipeline/risings.py` (a far province, a client).
- **Gate:** unions, absorbed clients and risings of chosen centuries against the
  prototype.
- **Leave out:** unions set by hand (LW-E1).

## LW-B8: Division by river towns

- **After:** LW-B2, LW-B4.
- **Read:** [self-rule untied from faith](../../../research/living-world/2026-11-18-self-rule-by-river-towns.md).
  Prototype: the `PRONE_BY == "water"` block of `t2_towns.py`.
- **Build:** `pipeline/division.py`: land is disposed to division where river towns
  stand thick, and stays so.
- **Gate:** the mask of chosen centuries against the prototype.
- **Leave out:** self-rule of single towns apart from division (not researched).

## LW-B9: The whole history

- **Status:** designed (2026-11-19). Built in four packages, one after another:
  [LW-B9a](#lw-b9a-the-step-and-the-snapshot) (the step and the snapshot),
  [LW-B9b](#lw-b9b-dating-the-century) (dating the century),
  [LW-B10](#lw-b10-facts-of-state) (facts of state) and
  [LW-B9c](#lw-b9c-the-command-the-reader-and-the-whole-history) (the command, the
  reader and the whole history). This section is what they share; each package says
  what it builds and its gate. Where another track's "After" names LW-B9, it means
  LW-B9c.
- **After:** LW-B1 to LW-B8.
- **Read:** [rules](../rules.md) (the order of a century, traps, figures to keep);
  [data model](../data-model.md) (dates, snapshots, the build on disk); LW-F0 in
  [time](f-time.md); `history/domain/state.py`, `placement.py`, `application/build.py`;
  the stage modules named below and their cases in `benchmarks/history_reference/cases/`;
  the prototype's `artifacts/research-notes/living-world/STAGES.md` (sections 1, 2, 5).

### Words

- `Y`: the century's year. `P`: the snapshot of `Y − 100` (`Snapshot.empty` before the
  first century). `N`: mesh nodes. `K`: kingdoms of the century.
- `S`: the century's settings, `settings_at(scenario, Y)`: the scenario's settings with
  every world-wide override active in the year `Y` (`Override.active(Y)`, the later
  entry winning), through `Resolver.resolve(name, None, None, None, Y)`. The prototype
  tested its pins the same way, at the century's year.
- `D(stage)`: the draws of a stage, `HashDraws(stage_seed(scenario.seed, stage))`, the
  stage being the module's `STAGE` (`history.people`, `history.town-sites`, ...). The
  harness may hand in others (LW-B9a).
- `W`: the world, `prev`: the century before, both below.

### The world

`pipeline/world.py`: `World.of(ground, scenario) -> World`, made once per build and
held by the step. Settings it reads are fixed for a build: `WORLD_SETTINGS` lists them
(the `people` group, the settings `potential.rule_graph`, `strongholds.barriers` and
`troubles.prepare` read, among them `DRY`, `COLD_C` and `SEA_H_PER_KM`, and `FAITH`),
and a scenario with an override of one, or of a trait (until LW-H1), is refused; in the table `S` is therefore `scenario.settings`. Arrays are read-only and
shared; no stage copies them. `World.of` checks once that the mesh's `xyz` are unit
vectors (within 1e-12; the reference mesh's lie within 2e-16), since
`relations._lon_lat` and the identity cells read them without normalising.

| Field | Made by | Read by |
|---|---|---|
| `xyz` (float64), `lon`, `lat` (degrees of `xyz`), `radius_km`, `area_km2` (`mesh.area_m2 / 1e6`) | the ground | identities and places of rows (`lon`, `lat`); `lineage.record`, `relations.record`, spans (`xyz`); potentials (`area_km2`) |
| `unit32` | `faith.unit_vectors(lon, lat)` | division, faith, raids, unions, risings, plunder: every rule that read the prototype's float32 `ground.unit` |
| `fields`, `capacity` | `capacity.land_fields(ground, S.people)`, `capacity.capacity(ground, fields, LOWLANDERS, S.people)` | people, troubles, markets |
| `walk_h`, `travel_h`, `freight_h` | `travel.walk_hours`, `travel_hours`, `freight_hours` | markets, people, troubles, barriers |
| `rule_h` | `travel.rule_hours(ground, fields, walk_h, S.people)`, **new**: the prototype's `settle.rule_hours` (walk, plus `8·√(q/1000)` hours on a link that crosses a stream of `STREAM_M3_S`, plus `0.3 ×` the mean relief of a link across a divide) | the plain graph, barriers |
| `site_bonus` | `capacity.site_bonus(ground, fields)`, **new**: the prototype's `e5_growth.site_bonus` (`1 + 0.3·river + 0.2·coast + 0.4·mouth`) | markets, kingdoms |
| `settlement` | `people.settle(ground, capacity, travel_h, people.homelands(ground, capacity), LOWLANDERS, S.people)` | people |
| `trade` | `markets.TradeGround(mesh ptr, nbr, walk_h, freight_h, capacity.habitable, site_bonus, land, travel.sailable(ground, fields, LOWLANDERS.seafaring_km), lon, lat)` | town sites, seat candidates, towns |
| `plain` | `potential.rule_graph(mesh ptr, nbr, rule_h, travel_h, S.kingdoms)` | potentials, kingdoms (with faith), houses (`depth`), faith, raids, spans |
| `barriers`, `raid`, `march` | `strongholds.barriers(mesh ptr, nbr, walk_h, rule_h, travel_h, plain, land, receiver, discharge, S)`; `raids.RaidGround.of(plain, barriers, land, unit32, radius_km)` (it now takes `unit32` instead of making its own float32 vectors from `xyz`, so there is one source); `spans.MarchGround(radius_km, xyz, plain.ptr, plain.nbr, barriers.march_h, barriers.extra, barriers.kind, land, discharge)` | raids, spans |
| `river`, `border`, `faith`, `book` | `division.RiverGround(radius_km, unit32 as float64, discharge)`; `relations.border_ground(ground)`; `faith.FaithGround(plain, unit32, radius_km)`; `faith.FaithBook.of(scenario.faiths)` | division, borders, faith |
| `troubles`, `schedule(c)` | `troubles.prepare(ground, fields, capacity, walk_h, LOWLANDERS, S)`; `troubles.century(troubles, settings_at(scenario, c), stage_seed(seed, troubles.STAGE), c)`, empty when `SCHEDULE` is false. The world keeps the schedules of the last four centuries; they are drawn again by hash after a restart. | people, the rows of troubles |

### The century before

`Previous.of(P, W)` in `pipeline/step.py`: what the stages read of `P`, by name. Before
the first century every per-place array is −1, 0 or false, every per-kingdom array is
empty, and each `of` below returns its own "none".

| Name | From `P` |
|---|---|
| `own`, `people`, `ever`, `divided`, `count` | `place.kingdom`, `place.people`, `place.ever_ruled`, `division.carried(P)`, rows of `kingdom` |
| `ids`, `identity`, `hearts`, `power`, `lord`, `crown`, `code`, `capital`, `creed`, `held` | `kingdom.identity` (as identities and as numbers), `heart`, `power`, `lord`, `crown`, `code`, `capital`, `faith.creeds_of(P)`, `held` |
| `towns`, `deserted` | `towns.TownTable.of(P)`, `towns.DesertedSites.of(P)` |
| `houses`, `unions`, `strongholds`, `faith`, `before` | `houses.HouseTable.of(P)`, `unions.UnionTable.of(P)`, `strongholds.Strongholds.of(P)`, `faith.FaithState.of(P, N, W.book)` (else `.start`), `relations.Before.of(P, ids)` |
| `march_before`, `stronghold_spots` | `marches.Before(own, hearts, power, crown, lord, code, capital, creed)`; each standing stronghold as `Spot(stronghold_identity(lon, lat, built), node)` |

### One century, in order

`pipeline/step.py`: `century(P, W, scenario, Y, *, draws=None, given=None,
cancellation=None) -> Work` runs the calls below in this order and checks cancellation
between them; `Work` holds every call's result, the rows of each stage and the columns.
`step(P, ground, scenario, Y) -> Century` is the `Step` of `application/build.py`: a
callable object holding `W`, which runs `century`, links causes between stages, dates
the rows (LW-B9b) and returns the snapshot and rows. A number is the prototype's order
in STAGES.md section 1 (a to r).

| # | Stage | Call | Inputs and where they come from |
|---|---|---|---|
| 1 (a) | `history.people` | `C = people.step(P, W.settlement, acting, Y, S.people)` | `acting`: every trouble of `W.schedule(c)` that `acts(Y − 100, Y)`, for every century `c` from the first to `Y` whose spells can still act: `c > Y − 100 − (the longest LEAN_YEARS + SET_IN_YEARS + LIFT_YEARS)`, so from `Y − 300` with the defaults |
| 2 (c) | `history.town-sites` | `sites = towns.place_sites(Y, C.people, W.trade, prev.towns, prev.deserted)`; `town_ids = towns.town_ids(W.trade, sites.node, sites.founded)`; `old = prev.towns.index(sites.node, N) >= 0` | people of 1 |
| 2b | `history.troubles` | `troubles.events(W.schedule(Y), C.killed, reached)` | `reached`: per pestilence of the century, `troubles.reached(trouble, sites.markets.owner, town_ids, W.capacity.k)` (below) |
| 3 (d) | `history.division` | `divided = division.divided(Y, W.river, sites.node, sites.markets.owner, prev.towns, prev.divided, S.division)` | |
| 4 (b, e) | `history.kingdoms.potential` | `pot = potential.potentials(W.plain, C.people, W.area_km2, S.kingdoms)` | people of 1; solved from nothing (no warm start: nothing carried) |
| 4 | `history.kingdoms` | `ruled = faith.rule_hours(W.plain, prev.faith.belief, S.faith.faith_border_h)` (`W.plain` without faith); `candidates = markets.market_sites(W.trade, C.people, empty)[1]`; `settled = kingdoms.settle(ruled, C.people, candidates, W.site_bonus, pot, divided, S.kingdoms)` | belief of `P` (trap 7: kingdoms and borders read the faith hours, everything else the plain ones); the second placing of sites, without memory (trap 2) |
| 4 | `history.unions` | `merger = unions.merge(Y, S, D(history.unions), prev.unions, settled.own, settled.hearts, C.people, previous_own=prev.own, courts_before=prev.capital, unit=W.unit32, radius_km=W.radius_km)` (both `None` before the first kingdoms) | the union merge inside settling; it also decides the provinces that rise (trap 4) |
| 4 | `history.kingdoms.falls` | `fallen = falls.fall(prev.own, prev.count, merger.own, K, settled.dist, C.people, prev.people, C.low, S.kingdoms, merged=merger.merged)` | `K = len(merger.hearts)` |
| 4 | `history.kingdoms.lineage` | `link = lineage.link(prev.own, prev.count, fallen.own, K, C.people, prev.people, fell=fallen.fell, ruined=prev.ever & (prev.own < 0), merged=merger.merged)`; `kingdoms_rec = lineage.record(Y, link, prev.identity, prev.hearts, merger.hearts, W.xyz)`; `ids` from its identities; `ever = lineage.ever_ruled(prev.ever, fallen.own)` for the snapshot | the wars below keep reading `prev.ever`, the land ruled up to last century (trap 11) |
| 4 | | `realm = courts.Realm(fallen.own, merger.hearts, settled.dist, link.pred, link.parent, link.succ, ids, prev.ids)` | |
| 4 | `history.relations` (plain pass) | `borders = relations.borders(W.plain.ptr, W.plain.nbr, ruled.hours, fallen.own, pot.near, settled.dist, W.border, S)`; `power = relations.kingdom_power(fallen.own, C.people, K)`; `plain = relations.relate(power, borders, S)` | relations twice (trap 1): the plain pass only gives the crowns faith reads |
| 5 (f) | `history.faith-court` | `frealm = faith.Realm(fallen.own, merger.hearts, link.pred, plain.crown)`; `court = faith.faith_court(Y, S, W.book, D(..), W.faith, prev.faith, sites.node, sites.markets.served_all, frealm, C.people, prev.creed)`; `court_rec = faith.court_record(Y, W.book, W.faith, prev.faith, court, frealm, prev.creed, ids, sites.node, town_ids)` | belief changes at a founding before the courts choose (trap 6) |
| 6 (g, h) | `history.houses` | `ruling = houses.rule_houses(Y, S, D(..), realm, W.plain, prev.houses, prev.capital, sites.node, prev.towns, W.lon, W.lat)` | the court carried over (court 1 below) |
| 7 (g, i) | `history.risings` | `prov = risings.record_provinces(Y, S, merger.provinces, ids, town_spots, W.unit32)` | `town_spots = risings.TownSpots(sites.node, town_ids, sites.markets.owner)`; the enmities of provinces that broke away are the forced relations (`prov.foes`; pins join them with LW-E1) |
| 7 (i) | `history.relations` | `bond = relations.bonds(link.pred, link.succ, prev.lord, ruling.fell, S)` | the bond is not stored: last century's overlords, the lineage and the houses that fell |
| 7 (i) | `history.risings` | `risen = risings.rise_clients(Y, S, D(history.risings), bond=bond, pred=link.pred, succ=link.succ, crown_before=prev.crown, courts_before=prev.capital, hearts_before=prev.hearts, hearts=merger.hearts, creed=court.creed, disposed=divided, unit=W.unit32, radius_km=W.radius_km)` | clients rise inside relations (trap 4) |
| 7 (i) | `history.relations` (final pass) | `final(pins) = relations.relate(power, borders, S, bond=risen.bond, house_falls=ruling.fell, faith=CourtFaith(court.creed, W.book.zeal), disposed=divided[merger.hearts], forced=pins)`; `clients = risings.settle_clients(risen.risings, final, prov.foes, S)`; `standing = clients.standing` | |
| 7 | `history.risings` | `client_rows = risings.record_clients(Y, clients, ids, merger.hearts, W.unit32)` | |
| 7 | `history.relations` | `relations_rec = relations.record(standing, ids, W.xyz[merger.hearts], prev.before, Y, forced=(*prov.foes, *client_rows.foes), house_fell=fell, rose=client_rows.rose)` | `fell`: by kingdom, the last `house_fell` of `ruling.events` that names it |
| 8 (j) | `history.house-seat` | `seat = houses.house_seat(Y, S, D(..), realm, ruling, sites.node, prev.towns)` | court 2 below |
| 8 (k) | `history.faith-court` | `holy = faith.holy_wars(S, standing.lord, link.pred, prev.lord, court.creed)`; `holy_rec = faith.war_record(Y, W.faith, holy, merger.hearts, ids, court_rec.converted)` | `subjected`: `marches.Subjected(h.overlord, h.client, WarKind.FAITH, event.id)` per holy war and its event, in order |
| 9 (k) | `history.wars` | `wars = marches.wars(Y, S, D(..), realm, prev.march_before, link.changes, marches.Towns(sites.node, town_ids, size_before, sites.markets.owner, sites.freight), prev.ever, others, prev.stronghold_spots, W.lon, W.lat, prone=divided)` | `size_before`: each town's `prev.towns.size`, 0 for a new one (trap 10); `others` below |
| 10 (l) | `history.raids` | `raided = raids.raids(Y, S, D(..), W.raid, realm, raids.Neighbours(borders.a, borders.b, borders.length_km, standing.pair_code, standing.power, standing.league, court.creed, W.book.zeal), sites.node, town_ids, cap_town, worth, prev.strongholds, prev.own, W.lon, W.lat)` | `cap_town = raids.capital_towns(seat.court, sites.node, sites.markets.owner, merger.hearts)`; `worth = marches.weight(wars.size_was, S.raids.prize_size)` |
| 11 (k, l) | `history.plunder` | `plundered = plunder.plunder(Y, S, D(..), sites.node, town_ids, old, plunder.Struck.of(wars, raided), peace, ids, (*wars.drafts, *raided.drafts), W.unit32, W.radius_km, W.lon, W.lat, shock=shock)` | `peace = plunder.Peace(wars.now_own, wars.grow, standing.crown, raids.court_towns(seat.court, sites.node), cap_town)`; `shock = towns.scar_shock(S, D(history.towns-courts), sites.node, Y)` |
| 12 (m, n) | `history.towns-courts` | `grown = towns.grow_towns(Y, S, D(..), W.trade, sites, prev.towns, realm, courts.Blocs(standing.crown, standing.empire, standing.code, standing.power, standing.friction), towns.CourtPlan(seat.court, ruling.deep, prev.capital, seat.moved_by), harm)` | `harm` below; courts 2 to 4 below; then the conqueror's storm |
| 12b | `history.roads` | `roads = towns.roads(sites.freight, grown.orders)` | new, below |
| 13 (p) | `history.unions` | `done = unions.after(Y, S, D(history.unions), merger.unions, fallen.own, merger.hearts, standing.crown, ruling.fell, pred=link.pred, held_before=prev.held, crown_before=prev.crown, disposed=divided, unit=W.unit32, radius_km=W.radius_km)`; `unions_rows = unions.record_after(Y, merger.unions, done, ids, merger.hearts, W.unit32, house_fell=fell)` | final crowns (trap: a kingdom whose union broke absorbs nobody, kept inside `after`) |
| 14 (q) | `history.faith-land` | `land = faith.faith_land(Y, S, W.book, D(..), W.faith, court.state, fallen.own, court.creed, sites.node, grown.size)`; `faith.land_record(Y, W.book, land, sites.node, town_ids)` | final sizes |
| 15 | `history.step` | causes between stages (below) | |
| 15b | `history.state-facts` | `state_facts.facts(...)` (LW-B10) | |
| 16 | `history.dating` | `dating.date(...)` (LW-B9b) | |
| 17 (r) | | the snapshot: every stage's columns (below), `Snapshot.of(Y, ...)` | |

`others = marches.Others(unified={}, subjected, clients, provinces, ended)`:

- `clients`: per `r` of `clients.risings`, `marches.ClientRising(r.crown_before,
  r.client_before, r.won, client_rows.rose[r.client].id)`;
- `provinces`: per `p` of `merger.provinces` with its `province_rose` event of
  `prov.events`, `marches.ProvinceRising(p.crown, p.seat, mask of p.land, p.won, event.id)`;
- `ended`: per old kingdom that fell into chaos or was partitioned, the
  `fell_into_chaos` or `partitioned` event of `kingdoms_rec` that names it first;
- `unified` stays empty: a kingdom taken into a union by arms comes only from unions set
  by hand (LW-E1); the step stops with an error if `merger.merged.by_arms` holds one.

Without `FAITH`, stage 5 and the wars of faith do not run, `ruled` is `W.plain`, `court.creed`
and the zeal are `None` where a call takes them, and `place.belief`, `kingdom.creed` and
the faith tables are not written.

**A century without kingdoms.** When stage 2 places no site or stage 4 settles no
kingdom, no later stage runs and the snapshot is `P.with_columns(Y, ...)` with the
people columns of stage 1. Every other table of `P` stands as it was (kingdoms, towns,
faiths, unions, strongholds, deserted sites, `divided`, `ever_ruled`), as the prototype
kept its carried state, so the next century links from them. Of the columns that tell
what happened in a century, the towns' `flags`, `why`, `plundered`, `gate` and `held` and
the kingdoms' `moved_in` are reset to 0 and false (nothing happened); the roads and the
towns' other uncarried columns stand as in `P`. The century's rows are those of troubles,
whose pestilences then name no town (only the effect at their place). The town sites of
stage 2 and their rows are dropped. (The prototype skipped such a century after changing
its sites, which only happened before any town had a size; the reference world has
kingdoms from the year 100.)

### The court's town

The court's town of a kingdom takes four values in a century (trap 3); each reader takes
the one named here.

| # | Value | Made by | Read by |
|---|---|---|---|
| 1 | `ruling.court` (a node per kingdom, −1 none) | `rule_houses`: carried over, the parent's, or the greatest old seat | `house_seat` |
| 2 | `seat.court` | `house_seat`: a new house may move it | raids (`cap_town`), plunder (`Peace.court` and `.capital`), towns (`CourtPlan.before`: standing of the court's town, the court that stays) |
| 3 | `capital` | `courts.capitals` inside `grow_towns`, from the trade before fortune and scar (trap 9) | `courts.move_in` |
| 4 | `grown.capital_node` | `courts.move_in`: a conqueror moves in | `kingdom.capital` of the snapshot: next century's `prev.capital` (houses, merge, risings, wars) |

### What wars do to towns

Harm reaches the towns through the `town_damage` lever. A ward (LW-E2) turns a harm
away inside the rule that makes it (the `spared` arguments of raids, wars, plunder and
the towns stage), so no row of it is written:

- `sacked, robbed = plunder.damage(events, town_ids)` over the `sack` and `unrest` rows of
  stage 11;
- `harm = towns.Harm(sacked | (wars.sacked & ~old), wars.nobody, robbed |
  (plundered.plundered & ~old), np.where(old & ~robbed, 0, plundered.why),
  wars.armies, prev.own)`: towns new this century have no rows, and the towns stage
  drops their plunder anyway (trap 5);
- without a ward this equals the arrays exactly (the plunder case checks it).

**The conqueror's storm.** `grow_towns` keeps what `courts.move_in` decided: `Grown`
gains `stormed` (per kingdom, the town index, −1 none) and `stormed_by` (the event of
the taking). Then `plunder.storm(Y, grown, sites.node, town_ids, shock, plundered.events,
plundered.drafts, W.lon, W.lat) -> (events, drafts)`: for each stormed town, the
town's `sack` row of the century, when it is laid to this taking or to nothing, gains
the taking as its cause and, if it has none, a lasting `town_damage` with
`1 − exp(−shock)`. Any other storm is a `sack` row of its own, caused by the taking
alone, with the identity of a child of the taking in the town's cell, and the other army's
row keeps its causes, effects and draft. (Since LW-R8 a war's storm and its other harms to
the town are one row, and the storm brings the town's next lasting loss, unless that row
has one; the [data model](../data-model.md) says how the losses add up.) The storm's sack
joins the sacks of the taking's draft: `TARGET` when the draft's target is that town and `stormed`, `ON_WAY` when the
town is on its way, else `OTHER`.

### Causes between stages

The rows of one stage often follow from another stage's. After stage 14,
`pipeline/step.py` adds these causes (`dataclasses.replace` of the row; an event's
identity does not depend on its causes) and records the results for the dating stage:

- **Results of wars** (LW-F0's table), by the wars of the century (`wars.armies`, the
  provinces, the holy wars). Each result gains its wars in `caused_by` and is entered in
  `results` (result row → its wars):

  | War | Results |
  |---|---|
  | `TAKEN` | the loser's `kingdom_ended`; the taker's `court_moved` (already caused by it through `move_in`) |
  | `PARTITIONED` (march `partition` or `land_taken`) | the loser's `partitioned` and `kingdom_ended` |
  | `FAITH` | the client's `became_client` |
  | `UNION` | the loser's `kingdom_ended` (unions set by hand only) |
  | `BROKE_FREE` (8) | the client's `left_overlord` (already caused by its `client_rose`) |
  | a province that broke away (6) | the new kingdom's `kingdom_began`, if the lineage judges it new |
  | `YIELDED` | the loser's `kingdom_ended`, else its `became_client` |
  | `LAND`, `PUT_DOWN` (5, 7), raids | none |

- **Houses.**
  - A `house_fell` gains its house's `house_began` in `caused_by` when that lies in the
    century: no event of a house precedes its beginning.
  - A house that ends with its kingdom: `same_date[house_fell] = kingdom_ended` of that
    kingdom, and the `house_fell` gains the end in `caused_by`.
  - A new kingdom and its first house begin together: `same_date[house_began] =
    kingdom_began` of the kingdom, whose fixed year is the house's (below).
- **Kingdoms a union took:** the `kingdom_ended` of a kingdom whose land came to a union
  (`Change.union`) gains the `absorbed` event that brought it in:
  `unions.absorbed_identity(a, prev.ids[x], prev.hearts[x], W.unit32)`, `a` the land's
  `absorbed` century (the last century with kingdoms before this one), the one
  formula `record_after` also uses, for each kingdom `x` of `P`'s `union_land` that is not
  its union's own kingdom. A cause from an earlier century is earlier than every row of
  this one; the dating stage does not look for it.
- **Fixed years** (`fixed`, event → year): years a rule drew, each clamped to
  `Y − 99 … Y` (the house rule's `round(begun)` can give `Y − 100`):
  - each `house_began` but a new kingdom's first (which copies its kingdom's date), and
    each `house_fell` of a house another followed in the century, at the year
    `rule_houses` drew (`Houses.years`, new: event → year);
  - the `kingdom_began` of a kingdom new in the century, at its first house's year;
  - each `faith_founded` and `schism` at its faith's `founded`.

  A fixed year gives way to a later end of the row's causes (LW-B9b). The snapshot keeps
  the drawn years: they are the house rule's state; the record holds the dates.

### Seams settled

Changes to finished stages are marked **(change)**; each is LW-B9a's.

- **One copy of the shared helpers.**
  - `domain/ids.py`: `event_identity(kind, year, cell, first)` (the domain bytes
    `map-maker.history-event@1` as now, so no identity changes), `key_number(identity)`
    (a generated identity's 60-bit number; refuses an authored one) and
    `generated_of(kind, number)`. **(change)** Remove the copies in `lineage.py`
    (`event_identity`, `key_number`, `key_of`, `kingdom_identity`), `relations.py`
    (`event_identity`, `_key_text`, `_key_number`) and `town_records.py`
    (`event_identity`, `key_number`, `generated_of`); callers import from `ids`.
    (`persons.key_of` keeps another contract, the top 60 bits of 64, and stays.)
  - `pipeline/graphs.py`: `least_cost` (travel's numba copy) and `drain_target`
    (relations', which refuses a cycle). **(change)** Remove `least_cost` from
    `travel.py`, `markets.py`, `kingdoms.py` and `drain_target` from `capacity.py`,
    `relations.py`.
  - **(change)** One `RuleGraph`: `potential.RuleGraph`; `courts.RuleGraph` goes and
    `courts.depth`, `houses.rule_houses` take the potential's.
  - **(change)** `HashDraws` draws whole arrays with `chance.uniform_many`,
    `normal_many` and a new `gumbel_many` (the same numbers as the single draws; a test
    holds them equal): `faith_land` draws one number per place a century.
  - **(change)** `relations` names its stage `STAGE` and its algorithm `ALGORITHM`, as
    every other stage module (now `STAGE_ID`, `ALGORITHM_ID`).
  - **(change)** `raids.RaidGround.of` takes the world's `unit32`; the raids comparison
    stays `same`.
- **One description of a rising's war:** marches' `ClientRising` and `ProvinceRising`
  in `Others`, filled by the step from LW-B7's results (above): marches knows the way,
  the sacks and the plunder of a province without a seat town. **(change)** Remove
  `risings.RisingWar` and the `wars` of `ProvinceRows` and `ClientRows`; the unions
  case's check of the risings' wars moves to the century comparison of LW-B9a, which
  holds the marches of kinds 5 to 8 against the prototype.
- **The causes `lineage` needs** from unions and risings: added by the step (above), so
  `lineage.record` does not change. **(change)** `unions.absorbed_identity(...)`, used
  by `record_after` and the step.
- **The conqueror's storm:** a `sack` row written by `plunder.storm` (above).
  **(change)** `Grown.stormed`, `Grown.stormed_by`; `plunder.storm`.
- **The scar draw.** `plunder` draws the towns' scar salt with its own stage's draws, so
  with a seed per stage its lasting share differs from the scar the towns apply.
  **(change)** `towns.scar_shock(settings, draws, towns, year)`, which `grow_towns` uses
  and the step passes to `plunder.plunder(..., shock=)` drawn with the towns' draws.
  Under the harness's prototype draws the numbers stay equal.
- **House years.** **(change)** `Houses.years`: the year `rule_houses` drew for each
  `house_began` and for each `house_fell` of a house another followed (the fixed years of
  the causes between stages).
- **Years of planned faiths.** `faith.planned` spreads founding years on multiples of
  100, so every generated faith is founded in its century's last year and the
  conversions and wars of faith that follow are squeezed into it. **(change)** The plan
  (`faith.resolve`) draws each generated faith's year inside its century by hash (salt
  `history.faith.year`, `faiths@2`); the founding stage founds a faith whose year lies in
  `Y − 99 … Y`, as now. No rule's result changes: a faith is founded in the same century
  and stays young as many centuries (`year − founded ≥ 100 × young` holds at the same
  century years). An authored faith keeps its year.
- **Harm through the `town_damage` lever:** `towns.Harm` built from the rows (above), so
  a ward can bite later.
- **A pestilence's effect.** **(change)** `troubles.reached(trouble, owner, town_ids, k)`:
  the towns of the century whose market area the pestilence touched, with the share it
  killed there (`Σ cut·k / Σ k` over the town's market places, `k` the capacity);
  `troubles.events(troubles, killed, reached)` writes one `people` effect per town
  (`target` the town, `share`) besides the effect at its place. LW-D2's residents read
  effects that name their town already.
- **League facts without an event:** a rule of the dating stage (LW-B9b), no new kind.
- **The town identity column.** **(change)** `towns.IDENTITY = Column(town, "identity",
  uint64)`, the key number of `towns.town_ids`, written by `Grown.columns`;
  `application/people.py` imports it instead of declaring it.
- **The two setting bounds.** **(change)** `HOLY_LEAST` and `FREE_NEED` take a bound of 1
  (`Bounds(1.0)`) in `settings.py` and `minimum: 1` in `scenario-v1.schema.json`; the
  relations stage keeps refusing a cycle as a guard.
- **Rule hours and site bonus.** No stage ported the prototype's `settle.rule_hours` or
  `e5_growth.site_bonus`: every case read them (`w.rule`, `w.bonus`) from the dump.
  **(change)** `travel.rule_hours`, `capacity.site_bonus`. Sailable water is ported
  (`travel.sailable` is the prototype's `d3_seafaring.sailable`) but `start` holds none;
  the town-sites cases build it with the prototype's formula from the planet's fields.
- **Roads.** The data model's snapshot holds the roads and LW-I3 draws them, but no stage
  ported the prototype's `s4_types.routes`. New `towns.roads(freight, orders) -> Roads`:
  the class of every freight link by the flows of orders 2 to 4 within
  `4 × RANGES_H` (the prototype's `carry`), and the mesh nodes of every link of class 2
  and more, traced with `land_prev` and `sea_prev` (its `save_roads`).
- **Facts of state** (`belongs_to`, `capital_of`, `ruled_by`, a town's or stronghold's
  `state`): the data model lists them, the pages and LW-F1's reigns read them, and no
  stage writes them. LW-B10 does.

### The snapshot

The step writes these tables; **carried** marks what the next century reads. Checked
against STAGES.md section 2: every carried name of the prototype has its column, except
`lost_rows` and `last_row` (a log, now the `abandoned` and `resettled` rows), the
houses' list (only the houses of standing kingdoms are read: their columns), the union
log, `revolt_log` and `rows` (outputs), the module globals (`polity.HOLD` is a setting,
`p1.PRONE_MASK` is `place.divided`, `fall.MERGE` a call) and `slot` (scratch).

| Table | Columns (dtype) | Writer | Carried |
|---|---|---|---|
| `place` | `people`, `people_peak`, `people_low` (f8) | people | `people`, `people_peak` |
| | `divided` (b1: river-town land, before authored regions) | division | yes |
| | `kingdom` (i4), `ever_ruled` (b1) | kingdoms, lineage | yes |
| | `belief` (i2) | faith | yes |
| `kingdom` | `heart` (i8), `identity` (u8) | kingdoms, lineage | yes |
| | `power` (f8), `lord`, `crown` (i8), `empire` (b1), `league` (i8), `code` (i1, K × K) | relations | `power`, `lord`, `crown`, `code`, `league` |
| | `creed` (i2) | faith | yes |
| | `house` (u8), `house_heart` (i8), `house_since`, `house_falls`, `house_number` (i4) | houses | yes |
| | `capital` (i8), `moved_in` (b1) | courts | `capital` |
| | `held` (i4) | unions | yes |
| `league` | `first` (i8), `key` (u8) | relations | yes |
| `town` | `node` (i8), `founded` (i4), `size`, `peak`, `trade`, `court`, `served`, `standing`, `fortune`, `scar`, `scar_due` (f8), `got` (f8, T × 3) | towns | yes |
| | `identity` (u8), `level`, `seat` (i1), `kingdom` (i4), `flags` (u1), `why` (u1), `plundered`, `fort` (b1) | towns | no |
| | `gate`, `held` (b1) | raids | no |
| `deserted` | `node` (i8), `founded` (i4), `peak` (f8), in the order they were left | towns | yes |
| `stronghold` | `node` (i8), `kind` (i1), `hours` (f8), `built`, `used` (i4), in the order built | raids, strongholds | yes |
| `faith` | `holy`, `parent` (i8), one row per scenario faith | faith | yes |
| `faith_seat`, `faith_high` | `node` (i8), `faith` (i2), `since` (i4) | faith | yes |
| `union` | `place` (i8), `since` (i4), `kingdom` (i8) | unions | yes |
| `union_land` | `union`, `kingdom` (i8), `absorbed` (i4: the century of its `absorbed` event, 0 for the union's own kingdom) | unions | yes |
| `road` | `a`, `b` (i8: nodes of the freight graph: a town, or the number of towns plus a roadstead's number), `hours` (f8), `class`, `kind` (i1), `first` (i8: row in `road_node`); one row per freight link of class 2 and more | roads | no |
| `road_node` | `node` (i8) | roads | no |

Not stored, worked out each century: the bond (above), the potentials (solved from
nothing), the kingdom hours (from `place.belief`), the lineage, the court's town before
it is chosen, the schedule of troubles (drawn again by hash), and the ground.

**A run stopped and continued equals one that ran through.** The build loop already
reads every snapshot back as stored before the next step (`application/build.py`), and
the step reads nothing but `P`, `W` and the scenario. The test (LW-B9a, on a synthetic
world): a build from 100 to 600; a build from 100 to 300 continued from 300 to 600 with
`continue_from`; every file of every century has the same hash.

### Memory and time

- **Held at once:** the ground and the world (about 3 GB on the reference world of 3.2
  million nodes: per-link hours of walk, travel, freight, rule and march, the plain
  graph, the barriers, the land fields, the trees of troubles), one snapshot read back
  (about 0.2 GB in memory at 3000), and one century's work (1.5 to 2.5 GB at its peak, in
  the potentials' solve and the town sites). Never two snapshots or two centuries' rows:
  a century's work is dropped before the next begins, and the build loop drops the
  century it wrote (LW-B9c). Estimated peak about 6 GB: start a
  build on the reference world with 8,000 MB available, one at a time.
- **Time:** measured on the reference world from 100 to 600: the ground is read in 8 s,
  the world takes 11 s, a century 40 to 60 s (the two sparse solves of the potentials
  three quarters of it, dating under a second), at a peak working set of 5.6 GB. That
  makes about half an hour for 3,000 years; the whole-history run of LW-B9c records it.

## LW-B9a: The step and the snapshot

- **Status:** done (2026-11-19, commits b2cd748 to eb8404f; the gate's numbers are in
  the last one's message).
- **After:** LW-B1 to LW-B8.
- **Read:** LW-B9 above; every module of `history/pipeline/` it names; the cases of
  `benchmarks/history_reference/cases/` and `compare.py`; the prototype's `settle.py`
  (`rule_hours`), `e5_growth.py` (`site_bonus`, `crossing`), `s4_types.py` (`routes`,
  `carry`) and `t2_towns.py` (`save_roads`).
- **Build:**
  - Every **(change)** of "Seams settled", with the tests of the stages it touches
    updated.
  - `pipeline/world.py` (`World`, `WORLD_SETTINGS`); `pipeline/step.py` (`settings_at`,
    `Previous`, `Work`, `century`, the causes between stages with `results`,
    `same_date` and `fixed`, `step`); the stages `history.roads` and `history.step`,
    each with its algorithm identifier (`roads@1`, `step@1`). The century's rows stay at
    the snapshot's year, precision `century`, until LW-B9b dates them. `century` reports
    each stage's seconds to an optional `timings` callback; nothing of it enters the
    build.
  - Bump the algorithm identifiers whose outputs change: `history-troubles-v2`
    (effects per town), `towns-courts@2` (identity column, `stormed`), `plunder@2`
    (shock, storm), `faiths@2` (years of planned faiths). The others change no output.
  - `benchmarks/history_reference`:
    - each case module splits into `arrays(...)` (the stage's result under the dump's
      names) and `run(...)` (inputs from the dump), so both the stage comparison and the
      century comparison use one naming; the checks of lists (houses, revolts, forced
      relations, unions, wars, marches, raids, passes) likewise;
    - `cases/carried.py`: `snapshot_of(boundary, start, year)`, the prototype's carried
      state (`people` or `carry` boundary) as a product snapshot (kingdom identities
      made up from hearts, town identities from places and founding years, the union
      land from `unions.live_land.*`, houses from the houses list, no leagues);
    - `python -m benchmarks.history_reference.compare century HISTORY YEAR [--draws
      prototype|product] [--potentials dump|product]`:
      - builds `W` from the reference planet and holds it against `start` (`w.walk`,
        `w.travel`, `w.freight`, `w.rule`, `w.bonus`, `w.ok`, `w.k`, `w.area`,
        `hours.*`, `barrier.0`, `barrier.1`, `ground.march_h`, `ground.unit`, `d.q`,
        `d.land`), and `W.trade.sailable` against the prototype's formula
        (`~d.land & (warm_season_c > 0) & (coast_distance_m <= 100 km)` from the
        planet's fields, as `towns_common.trade_ground` builds it), then drops the
        dump's `start`;
      - runs `century` from `snapshot_of(people)` with the dump's people and fewest
        people (`given.people`: the prototype read them from another run, with its own
        homelands and a seeded schedule of troubles), with each stage's prototype draws
        (the cases' `PrototypeDraws`; settings from the dump as the cases read them),
        and with the dump's potentials `k.u_p`, `k.u_k` (`given.potentials`, the
        default) or the product's own solve (`--potentials product`);
      - compares each stage's owned arrays (`OWNS`, `CLOSE`) and lists with its
        boundary, and the step's snapshot with `snapshot_of(carry)` column by column
        (leaving out identities, `league` and `people_peak`);
      - compares the roads with the reference run's `roads-YYYY.npz` (keys `nodes`,
        `ptr`, `klass`, `kind`; the dump has no roads boundary);
      - with `--potentials product`, prints the largest difference of each potential
        from the dump's and the places whose kingdom differs, instead of failing on
        them; `--draws product` runs the century with the product's draws and only
        checks that it runs.
  - `tests/test_history_step.py` on a synthetic world (the 3,000-node ground of
    `tests/test_history_people.py`, its builder moved to a shared fixture module),
    stepped from 100 to 600: kingdoms, towns and relations appear (the test asserts
    the century they first do); a repeat gives the same bytes; a run stopped and
    continued equals one that ran through; the empty century; a non-world override and
    an override of a world setting are refused.
- **Gate,** on the reference made at one source,
  `artifacts/research-notes/living-world-port/out/t/towns-siteport-quick-100` (source
  78959c2; dumps at 300, 500, 1000, 1800 and 2000; faiths are founded in 500 and 1800).
  The dump under `living-world/` mixes mesh versions and is not used.
  - `compare century` at the five years: the world, every stage, the roads and the
    snapshot `same`;
  - `compare century --potentials product` at the five years: each potential within 1e-3
    of the dump's, and the places whose kingdom differs counted and reported (a
    handful: at 300, 70 of 3.2 million places lie within 6e-4 and one changes hands);
  - `--draws product` runs at each;
  - every `compare stage` `same` at the five years (kingdoms through its `main`, with
    the dump's potentials); a case that is `same` on the old dump and differs here is a
    finding to report, not a tolerance to widen;
  - the synthetic tests; ruff and pyright clean.
- **Leave out:** dating (LW-B9b); facts of state (LW-B10); the command (LW-B9c); pins
  and authored events (LW-E1).

## LW-B9b: Dating the century

- **Status:** done (2026-11-19, commits efe6aae, 40120bc and 4bbbb23; the gate's numbers
  are in 40120bc's message); refined in eafc388 (`dating@2`).
- **As built,** beyond the rule below:
  - the order also runs from a row's other causes to its `same_date` partner, and from
    the beginning event of an entity of the century to every event that sets a fact on
    it, so a fact is at its event and never before its subject's birth;
  - `depth` counts the planned wars on the longest chain; a war without a draft takes
    no days;
  - a result or a drawn year has precision `day` when a date known to the day decides
    it, else `century` (an authored faith's founding `year`);
  - a sack lies inside its war's span, and no earlier than the end of its other causes
    (a town another war stormed);
  - an entity's beginning event is found by its kind and first participant; none or two
    stop the build; of several dated facts of a subject and predicate the earliest
    dates the one without an event;
  - no `reference_scenario.py`: `benchmarks/history_reference/century.reference_scenario`
    makes the reference scenario from a dump;
  - `Work.century` records the algorithms of the stages that ran (the faith stages only
    with `FAITH`);
  - `dating@2`: an event follows the beginning of every entity of the century it names
    (participants and the targets of its effects), unless the event causes that
    beginning or shares its date. An entity named by a row a schedule dated (a
    pestilence that reached a town) begins no later than that row's year when its own
    causes allow;
  - `dating@3` (LW-E1): an authored row keeps its date and bounds the rows it causes by
    its start;
  - `dating@4` (0a3f1bf): a sack of a planned war is dated by its war's plan alone and
    always lies inside the war's span; a row the sack would wait for and its war does
    not (the founding of a town it names) comes no later than the sack.
- **After:** LW-B9a.
- **Read:** LW-B9 above; LW-F0 in [time](f-time.md) ("Dating the war's rows", "Causes
  precede effects"); [data model, dates](../data-model.md#dates);
  `history/domain/placement.py`, `history/pipeline/spans.py`.

The last stage of the step, `history.dating`, dates every row of the century once, in
causal order. Nothing is dated again afterwards.

**What it needs** (`dating.Undated`, made by the step):

- the century's rows, each tagged with the stage that wrote it (its seed places it);
- the drafts of wars with their sacks: `plunder`'s drafts (marches and raids, with the
  sacks plunder and the storm wrote), each with the stage seed of the rule that wrote it
  (`history.wars` or `history.raids`);
- `results`, `same_date` and `fixed` from the causes between stages (LW-B9a);
- `W.march`, `spans.SpanSettings(S, scenario.calendar.days_per_year)`; the present of a
  campaign (none until LW-G3).

**The rule** (`dating.date(undated) -> Dated`):

1. **Order.** The century's events and their causes inside the century make a graph, with
   an edge from each `same_date` partner to the row that copies it; events are taken in
   topological order, ties by identity. A cycle stops the build, naming its rows. A cause
   outside the century is earlier than all of them.
2. **The end of a cause** is a day: an event with a `day` ends at its start plus
   `lasts`; one with a year only ends on day 1 of its year plus `lasts` (so a row may
   follow its cause in the same year, as `placement` allows).
3. **Each event:**
   - already dated (a schedule: troubles, at precision `year`): kept;
   - a war with a draft: `after` the latest end of its causes; `depth` the number of
     wars in its longest chain of causes in the century; `placed =
     placement.place(war, Y, seed, ends of its causes)`; `plan = spans.plan(draft.war(
     placed.year, after, depth), W.march, span_settings, seed)`; the row's start is the
     plan's start at precision `day` and `lasts` its days; the plan is kept;
   - `same_date`: the date of its partner;
   - a result, or a row with a fixed year: the latest of its fixed year (day 1) and the
     ends of all its causes, the wars' plans among them (`spans.result_date`); precision
     `day` when a war's end decides it, else `century` (an authored faith's founding at
     `year`). A row with no fixed year and no planned war among its causes is placed
     like any other;
   - a sack of a draft: `spans.sack_dates(plan, sack, kind, seed)`, `seed` the stage
     seed of the war's rule;
   - any other: `placement.place(event, Y, seed of its stage, ends of its causes)`, at
     precision `century`.
4. **Entities** are born at the start of the event that begins them: `kingdom` ←
   `kingdom_began`, `town` and `stronghold` ← `founded`, `house` ← `house_began`,
   `league` ← `league_formed`, `faith` ← `faith_founded` or `schism`. An entity of the
   century without one stops the build.
5. **Facts** are `at` the date of their `by` (for a war with a plan, its end). A fact
   without `by` (a kingdom that joins or leaves a league that goes on, the creed of a new
   kingdom, a new high seat): the date of a fact of the same subject and predicate of
   the century that has a `by`; else the later of the births of its subject and object
   if born in the century; else `placement.place(subject, Y, seed of its stage)`. In
   every case no earlier than its subject's birth.
6. A war without a draft (no way, or no target) is placed like any event; so are its
   results.

A new kingdom and its first house thus begin on one date: the house's drawn year, or
when the kingdom's causes end if that is later. A house falls no earlier than it began.
The house years in the snapshot stay those the rule drew. The plans stay in
`Work.plans` for LW-F1's refinement.

- **Build:** `pipeline/dating.py` (`Undated`, `Dated`, `date`); the stage in `step.py`
  with `dating@1`; `tests/test_history_dating.py`;
  `benchmarks/history_reference/reference_scenario.py`: the reference scenario as a
  product scenario, from the prototype's `reference-scenario.json` (its faiths, as
  `faith_common.faiths_of` reads them, authored with their years) and its document's
  defaults, written into a run's folder (not committed: it describes a private world).
- **Gate:**
  - synthetic rows: a war and its results at its end; a partition's two takers, the
    `partitioned` and `kingdom_ended` at the later end; a war caused by a war (depth 1,
    setting out after its cause's end); a house's fixed years clamped into the century,
    a new kingdom and its first house on one date, a house that falls in the century it
    began; a faith at its founding year; the conqueror's storm as the target's sack and
    as a sack on the way; a league joined without an event; a war with no draft; a cycle
    refused; the same rows give the same dates twice;
  - the reference world, with the product's draws from `snapshot_of(people)` at the five
    years of LW-B9a's reference, and a build from 100 to 600 of the reference scenario
    through the real step with `run(...)` of `application/build.py` (the command is
    LW-B9c's): every row dated inside its century; every event starts no earlier than
    the end of each cause (a war no earlier than `after`); every entity born at its
    beginning event; every fact at its event and no earlier than its subject's birth;
    LW-F0's invariants on every plan; wars shortened under 1 %, counting apart the wars
    that follow an authored faith founded in a century's last year (the reference
    scenario's faiths are authored at multiples of 100); counts of wars, results and
    sacks per century in the commit message.
- **Leave out:** child events (LW-F1); the present of a campaign (LW-G3).

## LW-B10: Facts of state

- **Status:** done (2026-11-20, commits 7db0933, 49e5d88 and 32044d5; the gate's numbers
  are in 32044d5's message).
- **As built,** beyond the table below:
  - `by` is the first listed event that concerns the fact: a town or stronghold new or
    resettled in the century names its `founded` or `resettled`; a change of hands into
    a kingdom begun in the century that kingdom's `kingdom_began`, into one that goes
    on the war or rising that took the old kingdom or its land, else the old kingdom's
    `kingdom_ended`, else none;
  - `state-facts@2`: a fact is no earlier than its object's beginning when the object
    began in the century. A town or stronghold founded or resettled in that century
    under that kingdom, and a new kingdom's first capital in a town of the century,
    name no event; dating puts them at the later of the two beginnings;
  - the end of `state` is written as a set of `deserted` (a town) or `ruin` (a
    stronghold); `ruled_by` is set at every `house_began`, the next set ending the one
    before;
  - wars of faith take no land and explain no change of hands; land absorbed into a
    union names the old kingdom's `kingdom_ended`;
  - two changes one century made apart can overlap in the record (a town the capital
    of one kingdom until 396 and of another from 390): each century's end is right.
    The record keeps both. In the rows a campaign gives, the change that begins later
    wins from its date on: the end of the other moves to that date, and likewise when
    a kingdom's new capital is dated before the end of its old one (`_in_turn` in
    `pipeline/forecast.py`, LW-G0);
  - `state-facts@4` (LW-R1): a fact of state ends with its subject or object. Before
    a century is written the build loop closes every open fact that names a thing
    an event of the century ended (`kingdom_ended`, `house_fell`, `abandoned`,
    `died_out`: its first participant), on that event's date and by it; a town's
    `state` and a renaming stay. On the whole history 1,898 such facts were open at
    3000 before and none after. Inside a century a rule may still date a change
    after its thing's end (LW-R6).
- **After:** LW-B9b. It touches `step.py`, so it is not built beside LW-B9b; LW-B9c's
  whole-history run waits for it.
- **Read:** LW-B9 above; [data model, the record](../data-model.md#the-record) and its
  predicates; `history/domain/text.py` (the templates of these facts);
  `history/pipeline/pages.py` (how pages read facts); LW-F1's `reign` rows in
  [time](f-time.md).

The record says who holds what through facts written as changes. No stage writes the
facts that follow from the state of a century, so the step does, from the century before
and the century after, in a module of its own.

- **The facts:**

  | Predicate | Subject → object | Set | Ended |
  |---|---|---|---|
  | `belongs_to` (single) | a town or stronghold → the kingdom of its place | when its kingdom's identity differs from last century's, or it is new | when its place falls to nobody, or it is abandoned |
  | `capital_of` (many) | a town → a kingdom | when a kingdom's court town (`kingdom.capital`) is not the one it had | when the court leaves it, or the kingdom ends |
  | `ruled_by` (single) | a kingdom → its house | at every `house_began` | when the kingdom ends (a new `set` ends the one before) |
  | `state` (single, value) | a town: `standing`, `deserted`; a stronghold: `standing`, `ruin` | at `founded`, `resettled` | at `abandoned` (`deserted` for a town, `ruin` for a stronghold) |

- **`by`,** the event that explains the change, where one exists: `founded`,
  `resettled`, `abandoned`; `court_moved`; `kingdom_began`, `kingdom_ended`;
  `house_began`, `house_fell`; for a town that changed hands, the war of the century
  that took its old kingdom or its land (a `conquest` of kind taken, land or partition,
  a `yielded`, a `province_rose` or `client_rose`, a `union`), else its old kingdom's
  `kingdom_ended`, else its new kingdom's `kingdom_began`; else none. Facts are dated by
  LW-B9b's rule 5.
- **Inputs** (all in `Work` and `Previous`): last century's towns (identity, kingdom),
  strongholds, kingdoms (identity, capital, house); this century's towns and their
  kingdoms, strongholds after the raids, kingdoms, capitals, houses; the century's
  events after the causes between stages; `wars.armies`, the provinces, `link.changes`.
- **Build:** `pipeline/state_facts.py`, stage `history.state-facts`
  (`state-facts@1`), `facts(...)` called by the step after the causes between stages and
  before dating; `tests/test_history_state_facts.py`.
- **Gate:**
  - synthetic: a town founded, taken in a conquest, then abandoned: its facts and their
    `by`; a court that moves; a house that falls and the next; a kingdom that ends with
    its capital and house; a stronghold abandoned; every `by` names an event of the
    century;
  - replaying the facts of a build gives, at every century, the kingdom of every town
    and stronghold, the capital and the house of every kingdom and the state of every
    town and stronghold as the snapshot holds them: on the synthetic world and on a
    build of the reference world from 100 to 600 (LW-B9b's), with the facts' rows and
    disk per century in the commit message;
  - LW-C2's pages of that build name each town's kingdom and each kingdom's capital and
    house.
- **Leave out:** `holds` and `stays_in` of persons (track D); `named` (LW-C1).

## LW-B9c: The command, the reader and the whole history

- **Status:** done (2026-11-20, [report](../../../research/living-world/2026-11-20-the-whole-history.md),
  commits 7748fc7, 50e14ee, 78242c9 and 9d0cda0). The first whole history of the
  reference world builds in 27 minutes at 5.6 GB and repeats and continues to the same
  files. As run:
  - the product's century equals the prototype's at seven years from 300 to 3000, with
    the dump's and with the product's own potentials, so histories differ by their
    draws and their people alone;
  - the first band came from three prototype histories with stale homelands, the
    people of an older mesh and one set of seeds. Three new references at the current
    source, with the product's homelands and seeds of their own, leave that band
    themselves on the figures the product left it on;
  - against the new references no figure of the builds of two seeds lies beyond three
    errors (the rule is with the [figures to keep](../rules.md#figures-to-keep));
  - risings of provinces are as many as their rule expects, in the product and in the
    prototype; the prototype's few breakaways in its late centuries are the chance of
    its one seed (1 in 2,000 seeds), so LW-B7 stands unchanged;
  - when a rule is changed on purpose, the prototype does not follow it: the
    [figures report](r-rework.md#lw-r10-figures-as-a-report) builds three seeds at the
    commit before the change and at the change.

  The command, the use case
  (`build_history`, `continue_history`, `check_scenario`), the reader
  `product_history.py` and the guide are built (2026-11-19, commits 0e19cc0, f954807).
  As built: a habitat (LW-H1) and homelands set by hand (LW-H2) are refused too; every
  century records the plan of faiths among its algorithms, a continued build its
  parent's; the history commands have a guide of their own, `docs/world-history.md`,
  linked from the planet guide; a build from the resolved file equals the first when
  the two lie side by side.
- **After:** LW-B9b, LW-B10. The command and the reader touch no file of LW-B9b or
  LW-B10 and may be built beside them; the whole-history run waits for both.
- **Read:** LW-B9 above; `application/build.py`, `adapters/build_files.py`,
  `adapters/scenario_files.py`; `benchmarks/history_reference/figures.py`,
  `history_view.py`, `prototype_history.py`; [rules, figures to keep](../rules.md#figures-to-keep).
- **Build:**
  - `application/build.py`: `build_history(scenario_file, output, *, until=None,
    cancellation=None, progress=None) -> Path`:
    - read the scenario and refuse what the step does not do, naming the package:
      overrides with a scope other than the world (LW-E1), an override of a setting of
      `WORLD_SETTINGS`, authored events, entities and facts (LW-E1), more than one people or
      a trait other than 1 (LW-H1, LW-H2), `span.population` or `span.age` (LW-B11,
      world fullness);
    - the resolved scenario: `trades.with_tables(faith.resolve(scenario,
      stage_seed(seed, faith.PLAN_STAGE)))`, written, then read back and used, so a build
      from the resolved file is the same;
    - the ground from the scenario's planet (`read_ground`), the world, and `run(...)`
      from `span.first` to `until` (at most `span.last`; default `span.last`);
    - `continue_history(build, year, output, ...)`: a build continued from one of its
      centuries with its own resolved scenario (`continue_from`); LW-F3 builds the
      command on it.
  - `map-maker history build SCENARIO --output DIR [--until YEAR]` (`YEAR` a century from
    `span.first` to `span.last`): progress per century on stderr as `world planet` does;
    Ctrl-C ends the build and the command prints that the folder has no manifest, so it is
    not a build and may be deleted (exit 130); errors as the other history commands. The
    use case's `cancellation` is checked between centuries and, through the step, between
    stages (for the desktop app later).
  - `benchmarks/history_reference/product_history.py`: `read(build) -> HistoryView`, one
    century at a time (`read_century`):
    - `town_place`: `town.node` mapped to places; positions from the planet build the
      resolved scenario names (checked against the manifest's planet hash), as
      `prototype_history` reads them;
    - `town_people` `town.size`; `town_capital` `town.seat >= 1`; `town_plundered`
      `town.plundered | (town.flags & SACKED)`; `town_kingdom` `town.kingdom`;
    - `kingdom_people` `kingdom.power`; `kingdom_crown` `kingdom.crown`; `kingdom_creed`
      `kingdom.creed` (0 without it); `kingdom_league` `kingdom.league` (−1 without it);
    - `people` the sum of `place.people`; `raids` the `raid` and `raid_turned_back`
      events; `unions_standing` the rows of `union`; `unions_broken` the `union_broke`
      events; `provinces_risen` the `province_rose` events and `provinces_freed` those
      with a `kingdom` participant.
    `figures.py` reads a folder whose `manifest.json` is a history build with it (no
    `--planet`) and a prototype folder as now; its test gains a small written build.
  - **(change)** `application/build.py` `_advance` drops the century it wrote right after
    `write_century`, so a step never runs while the last century's rows and snapshot are
    still held.
  - The planet guide gains the history commands (`history new`, `build`, `pages`,
    `people`); `tests/test_history_build.py` for the use case on a synthetic world
    (refusals, the resolved file, a build from it with the same hashes, cancellation
    leaving no manifest).
- **Gate** (a recorded run, one heavy run at a time, 8,000 MB available before each):
  - build A of the reference world from 100 to 3000 with the reference scenario of
    `reference_scenario.py`: no figure to keep beyond three errors of the reference
    histories (`figures.py A` exits 0);
  - build B continued from A's 1500 to 3000: every file of 1600 to 3000 has A's hash
    (continuation and repeat of the second half); build C from 100 to 1500: every file has
    A's hash (repeat of the first half);
  - a dated research report `docs/research/YYYY-MM-DD-the-whole-history.md`: the figures
    beside Earth and the three reference histories with their error; the century
    comparison of LW-B9a at its five years, with the dump's and the product's
    potentials; seconds per stage and century, the
    world's minutes, the whole run's time and peak working set; rows by kind at 1000,
    2000, 3000 and disk per century; wars shortened; the hash checks;
  - the lines for the board, the Views row of the main plan and
    `docs/research/status.md` in the report to the orchestrator.
- **Leave out:** `history continue` with an edited scenario (LW-F3); child events
  (LW-F1); the desktop app.

## LW-B11: World fullness

- **Direction:** fullness acts where people begin, as a setting of the start of
  population, not as a rule of its own ([outside view](../../../research/living-world/2026-12-03-outside-view-on-the-living-world.md#shaping-tools-and-extras)).
- **Status:** design first.
- **After:** LW-B9c.
- **Read:** LW-B1 above and `history/pipeline/people.py`, `capacity.py`; `Span` in
  `history/domain/scenario.py`; [scenario](../scenario.md).

The scenario's `span.population` (the world's people in the last year) and `span.age`
(the years settled before the first snapshot) are read and carried, and no rule uses
them: LW-B9c refuses a scenario that sets either. The pass must settle:

- what a target population changes (the growth per century, the capacity, or both), how
  the value that reaches the target is found from the people rule alone, without
  whole builds, and what then stays fitted to Earth;
- how settlement runs for `age` years before the first snapshot, and what the first
  century then reads;
- what the [figures report](r-rework.md#lw-r10-figures-as-a-report) shows for a fuller
  and an emptier world against the default on the same seeds, and the gate.

It ends by completing this section and setting the status to `ready`.

## LW-B12: The potential solve

- **After:** LW-B9c.
- **Read:** `history/pipeline/potential.py`, and `history/pipeline/step.py` where the
  potentials are solved; the [outside view](../../../research/living-world/2026-12-03-outside-view-on-the-living-world.md#speed).
- **Why:** the solve is reported as about 85 % of a build of 27 minutes. It assembles
  its matrix and preconditioner on every call and starts from zero, though the matrix
  depends only on the graph and the range.
- **Build, in this order:**
  1. a measuring script under the guard on one saved century: iterations, set-up time
     and time per iteration for each range, early in a history, late and after a
     shock; the numbers go into a dated report;
  2. the assembled matrices and the preconditioner kept for the life of a build.
     Outputs do not change;
  3. a log to which every build appends its stage times, solver iterations and peak
     memory, outside the files the manifest hashes. No test asserts a time.
- **Gate:** the reference build is byte-identical before and after step 2; its time
  before and after, under the same guard, is in the commit message.
- **Leave out,** until step 1's numbers say which: a start from the last century's
  field (kept in the snapshot so that a continued build stays identical; outputs
  change, so an `ALGORITHM` bump and new reference runs); multigrid (`pyamg`, MIT: a
  new dependency, recorded as the root file asks). Not planned: a direct factorisation
  (memory, a copyleft dependency), builds limited to a region, a coarser mesh.
- **Goal it serves:** one century of an edit previewed at full resolution in under a
  minute in nine cases of ten, reusing the potentials whose inputs did not change.
