# Track E: authored history

Points the owner sets, and disasters
([ADR-0159](../../../adr/0159-one-scenario-document-with-overrides-and-authored-events.md),
[ADR-0162](../../../adr/0162-events-act-through-shared-levers.md)).
[Board](README.md#board)

## LW-E1: Authored events

- **Status:** done (2026-11-20, commits 9ad1303, d4a2b06, 6b0cb10, 309d579, 6210b21 and
  8e2a78d; the gate's numbers are in 8e2a78d's message).
- **As built:**
  - built-in kinds `union` (outcome `merge`, `outlasts`), `client_rose` and
    `province_rose` (outcome `winner`; named, or every one in the area of `where`) and
    `court_converted`; `custom` events act through `relation` (hostile is a war kept
    out of one bloc; `free` takes an overlord away), `strength`, `belief`, `people` and
    `harvest`; every other kind and lever is refused by name, with the package that
    will build it;
  - overrides with a scope reach the settings a rule reads per place or per kingdom
    (`SCOPED_SETTINGS`, with the new setting `DIVISION`); any other setting in a
    narrower scope is refused;
  - selectors resolve anew in every century an event acts in; a kingdom scope found by
    a selector is resolved once and carried (`authored_scope`);
  - an authored event keeps its date, acts from its start to its end where its rule
    has dates and on whole centuries elsewhere (LW-R6), and is written once; what
    became of it, with its fit, is its fate in every century it acts in (LW-R5).
    Centuries before its start are unchanged byte for byte;
  - two events that claim one thing with values that do not agree stop the build:
    before it starts where the scenario names the thing, else in the century that
    shows it (LW-R5);
  - towns and facts set by hand are refused: placing an authored town is LW-E4.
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

- **Rework:** [LW-R8](r-rework.md#lw-r8-harm-checked-on-its-day).
- **Status:** done (2026-11-21, commits 67a8bb8 and 74cd69d; the gate's numbers are in
  the first message).
- **As built:**
  - both levers act on a town named by the identity a build gave it; a place, a
    selector or a town set by hand is refused by name (the last waits for LW-E4). A
    ward acts in whole centuries, every century its years touch, and its town must
    stand in each: a warded town that is not there stops the build. A ward does not
    hold the town's site;
  - a harm is turned away inside the rule that makes it: `raid` (a prize, and the
    stronghold at the town, which holds; the raid takes the next prize by its score),
    `sack` (armies' plunder on the march and in land taken), `conquest` (the capital's
    sack at its kingdom's fall and the conqueror's storm; he moves in all the same and
    the kingdom still falls), `unrest`, and `pestilence`, `drought`, `cold_spell` (the
    town's market area at the century's start is taken out of the trouble). `flood`,
    `eruption`, `earthquake` and `sea_wave` may be listed and wait for LW-E3; the
    town's own calamity is no listed harm;
  - a war picks no prize: turned away, it leaves the town unsacked, and its march and
    every other town's draws are unchanged;
  - one `spared` event per town and cause, with a `protect` effect per harm, caused by
    the cause and the ward and dated after the cause's end and the ward's start; a
    lean spell that starts in the ward's years is turned away whole, also past the
    ward's end; one under way at its start is not (LW-R6);
  - a size band scales the town's size (trade, court and garrison alike) into its
    band after it grows;
  - the ward's fit: 1 / (1 + harms turned away + sizes its band moved), worked out in
    every century it acts in (LW-R5);
  - `wards@1` (stage `history.wards`) is recorded only in centuries a ward acts in, so
    a scenario without wards builds the same files and no other identifier changed.
    Dating: a drought or cold spell bounds the rows it causes by its start;
  - on the reference world (ward on Breastead from 301, band 8,000 to 20,000, built
    to 1000): seven harms turned away (four pestilences, two cold spells, one raid
    that took a town 84 km away in its place), the size inside the band in every
    century, 15 event rows changed and no entity or fact.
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

- **Status:** design first: a short pass that brings the text below in step with the
  direction. **After:** LW-B1, LW-R8.
- **Direction:** durations in a few classes, not in days per kind; one owner per
  consequence (deaths from hunger come from the food supply only); a sea wave only
  from its earthquake; diagnostics in place of gates on death totals; harm checked on
  its day (LW-R8). First fixture: a late eruption destroys a named town, spares a
  warded neighbour and resumes from the snapshot. A disaster's page answers what the
  party can find, use or be told there because it happened
  ([outside view](../../../research/2026-12-03-outside-view-on-the-living-world.md#disasters)).
- **Read:** [disasters for the living world](../../../research/2026-11-19-disasters-for-the-living-world.md);
  [troubles and falls](../../../research/2026-11-11-troubles-and-falls.md);
  [data model: dates and levers](../data-model.md#levers). Prototype:
  `artifacts/research-notes/living-world-disasters/disasters.py` (`schedule`,
  `footprint`) beside the living-world prototype's `troubles.py`.
- **Build:**
  - `pipeline/hazards.py`: where each kind can happen, worked out once per history
    from the planet build.
    - Plates: `plate_tectonics` on a 400,000-node mesh with the planet build's
      `planet.forcing` stage seed; the planet archive stores no plate field. A boundary
      node is a transform where the plates slide within 20° of its strike, else
      converging (closing) or diverging. Every land node keeps the distance to its
      nearest boundary node and that node's kind, in the bands 0 to 100, 100 to 250,
      250 to 500, 500 to 1,000 and over 1,000 km.
    - Volcanoes: the active ones (`volcano_active`) with their setting.
    - Large rivers: the least discharge `Q_L` for which the land within 100 km of nodes
      of discharge `Q_L` or more is 17.3 % of the land (1,076 m³/s on the reference
      world). Flood centres are those nodes whose slope to their receiver is 1 m/km or
      less.
    - Wave sources: sea boundary nodes within 300 km of land; each stands for half the
      coarse mesh's spacing of boundary.
  - `pipeline/troubles.py`: the four kinds in the schedule, drawn per century by hash
    of the century and the salts `quake`, `eruption`, `wave` and `flood`. Classes are
    what an event does on Earth's catalogues: 1 badly damages a town (101 to 1,000
    dead or houses destroyed), 2 destroys a town (over 1,000), 3 wrecks a region (over
    10,000 dead); floods take their class from their area.
    - Earthquakes: in each band and kind a Poisson count of mean `D × A`, with `A` the
      band's land in million km² and `D` per century:

      | Band | Converging | Transform | Diverging |
      |---|---:|---:|---:|
      | 0 to 100 km | 19.5 | 10.0 | 8.2 |
      | 100 to 250 km | 10.7 | 5.0 | 4.0 |
      | 250 to 500 km | 4.4 | 3.2 | 2.6 |
      | 500 to 1,000 km | 2.1 | 0.22 | 0.88 |
      | over 1,000 km | 0.31 | 0.10 | 0.04 |

      Each falls on a habitable node of its band (capacity above zero), with a strike
      drawn from 0 to 180°, a class drawn 235 : 97 : 16 and a magnitude normal by class
      (6.5 ± 0.95, 6.6 ± 0.9, 7.45 ± 0.6; held between 5.5 and 9.2).
    - Eruptions: each active volcano erupts with the chance `1 − exp(−r)`, `r` per
      century 0.058 in an arc, 0.0068 in a rift, 0.017 on a hotspot. Class 76 : 21 : 4 %;
      VEI by class: class 1 VEI 1 to 5 as 6 : 29 : 33 : 25 : 5, class 2 VEI 2 to 5 as
      2 : 15 : 19 : 5, class 3 VEI 2 to 4 alike. Great eruptions besides: 0.0019 per arc
      volcano and century, VEI 7 (class 3) one time in eight, else VEI 6 (class 2).
    - Sea waves: each source node with the chance `1 − exp(−r)`, `r` its length in
      thousands of km times 0.40 (converging), 0.40 (transform) or 0.56 (diverging).
      Class 69 : 22 : 9 %; magnitude normal by class (7.6 ± 0.6, 7.9 ± 0.5,
      8.5 ± 0.5); the reach of 5 m runup log-uniform between 22 and 86 km (class 1), 86
      and 227 km (class 2), 227 and 615 km (class 3); the reach of 2 m 1.15 times it.
    - Floods: a Poisson count of mean 18.8 per million km² of land within 100 km of
      large rivers, each at a flood centre. Area log-normal with quartiles 17,600,
      57,000 and 170,000 km², radius `√(area / π)`; class 1 below 57,000 km², class 2
      below 170,000, class 3 above.
    - Dates: a year uniform in the century and a day uniform in the year, precision
      `day`. Lasts one day for an earthquake and a sea wave; for a flood days
      log-normal with quartiles 4, 9 and 18; for an eruption days log-normal with
      quartiles 12, 62, 224 (VEI 2 and less), 25, 118, 508 (VEI 3), 15, 83, 490 (VEI 4)
      and 81, 168, 497 (VEI 5 and more).
    - The schedule is written beside the resolved scenario as `disasters.jsonl`, one
      row per event with `kind`, `start`, `lasts`, `where`, `extent` and `severity`
      (class and magnitude, VEI or area); the scenario's `disasters` key names the
      file. An entry is edited, deleted or added there like a trouble. It is a file
      of its own because the reference world has 22,677 events in 3,000 years.
  - `pipeline/disasters.py`: what an event reaches and does. People feel it in the
    decade of its start, kingdoms at the next century
    ([ADR-0160](../../../adr/0160-centuries-decades-refined-time-and-one-standard-calendar.md)).
    - Earthquake: intensity `I = 1.64 + 1.41 M − 0.00526 h − 2.63 log10 h`,
      `h = √(r² + 10²)` km, `r` the distance to a straight rupture of
      `10^(−2.44 + 0.59 M)` km through the epicentre at the strike; zones by `⌊I⌋`
      from VII.
    - Eruption: the core (2, 3, 5, 10, 20, 40, 60 km for VEI 1 to 7), ash (3, 5, 10, 30,
      80, 200, 500 km) and a mudflow down the receivers from the vent's node (5, 10, 20,
      40, 60, 100, 120 km).
    - Sea wave: coast cells (coast distance under 0.75 of the node spacing) within the
      2 m reach whose straight way to the source runs over sea beyond its first 15 km;
      those within the 5 m reach form the 5 m zone. Both reaches are counted from the
      coast nearest the source, so the distance from the source is the source's distance
      to the coast plus the reach.
    - Flood: cells within the radius with at least a tenth of the centre's discharge
      and a slope under 2 m/km.
    - Each zone acts through the levers with the numbers below: `people`, the share
      killed; `harvest`, a factor for the year of the start and, where given, the next;
      `town_damage`, a blow lost at once and regained over the town's lag as a calamity
      is, with nothing lasting. The share of houses destroyed is written into the
      event for the notes.

      | Kind | Zone | Killed | Houses destroyed | Blow | Harvest |
      |---|---|---:|---:|---:|---|
      | Earthquake | VII | 0.001 | 0.05 | 0 | 1 |
      | | VIII | 0.005 | 0.25 | 0.05 | 1 |
      | | IX | 0.03 | 0.6 | 0.15 | 1 |
      | | X and more | 0.10 | 0.9 | 0.3 | 1 |
      | Eruption | core | 0.25 | 0.9 | 0.9 | 0 |
      | | mudflow | 0.2 | 0.5 | 0.3 | 0.3 |
      | | ash | 0.005 | 0.1 | 0.05 | 0.3, then 0.7 |
      | Sea wave | 5 m | 0.10 | 0.5 | 0.3 | 0.6 |
      | | 2 m | 0.01 | 0.1 | 0.05 | 0.9 |
      | Flood | class 1 | 0.001 | 0.05 | 0.02 | 0.5 |
      | | class 2 | 0.0025 | 0.15 | 0.05 | 0.4, then 0.85 |
      | | class 3 | 0.005 | 0.3 | 0.1 | 0.3, then 0.85 |

    - `site`: a town in an eruption's core is buried (state `ruin`, a site of kind
      `buried town`); VEI 6 and 7 leave a `crater` at the volcano.
    - VEI 6 and 7 also set the harvest of the volcano's hemisphere for two years, from
      the cold spell's capacity rule with summers 0.4 and 0.75 °C colder.
  - Settings under `disasters` in the scenario, with defaults: `level` 1 (times every
    rate; 0 turns the four kinds off), `rate` 1 for each kind, `place` `habitable`
    (`land` puts earthquakes on any land), `depth_km` 10, and the table of effects.
- **Gate:**
  - On the reference world over 3,000 years, the mean per century of each kind is
    within 5 % of its rate for earthquakes and floods (380 and 345) and within 15 % for
    eruptions and sea waves (27 and 10). Draws by hash give other events than the
    prototype, so counts are compared, not lists.
  - In the last thousand years of the reference history, 95 to 120 earthquakes a
    century reach class 2 and 10 to 20 class 3 by deaths and houses (report: 107 and
    15); a blow of 15 % or more falls on 1.3 to 2 % of town-centuries (report: 1.6).
  - A disaster set by hand happens at its date, lasts its duration and changes people
    after it.
  - With `level` 0 the history is the reference.
- **Leave out:** any change of relief, rivers or climate (the cooling is a harvest
  factor); aftershocks; the shaking of a sea wave's own earthquake; waves raised by
  eruptions or landslides; storm surges and floods of small rivers (the calamity stays
  as it is); effects at a town's own position finer than the mesh.

## LW-E4: Authored places

- **Status:** design first.
- **After:** LW-E1.
- **Read:** LW-E1 above ("As built"); [scenario](../scenario.md) (entities);
  `history/pipeline/towns.py`, `markets.py` (how sites are placed and served),
  `state_facts.py`; LW-E2 above.

The owner wants places set by hand as well as events: a town that must stand at a place
from a year, a stronghold, a site. LW-E1 refuses towns and facts set by hand: no rule
places an authored town, and the town table keys towns by generated identities. The pass
must settle:

- how an authored town enters the site rule (a fixed site that the markets serve from
  its year) and what an entry that cannot be honoured means (in the sea, on ice, before
  its land is settled);
- how its identity, a slug, is kept where the snapshot stores key numbers;
- how it grows and ends: like any town, unless a ward or a size band (LW-E2) holds it;
- which facts and events it gets (`founded`, `belongs_to`, `state`) and how they are
  dated;
- authored strongholds and sites by the same rule, or left to LW-I7;
- zones: an area nobody settles (a haunted forest, a waste), and an area left blank
  for the owner's own notes, which the history leaves empty and the pages mark.

Until then a ward or an event names a generated town by its identity, taken from a first
build. It ends by completing this section and setting the status to `ready`.
