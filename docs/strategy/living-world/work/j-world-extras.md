# Track J: world extras

Additions for play. Each attaches to identities of the record and can be added to a
finished build ([ADR-0167](../../../adr/0167-a-campaign-freezes-what-was-shown.md),
decision 4). None is needed by another track. A `design first` package starts with a
pass that completes its section; none needs an Earth fit unless it says so.
[Board](README.md#board)

## LW-J1: Orders

- **Checked 2027-01-01:** right; no row of kind `order` exists.
- **Direction:** written as facts and sites after the century step; nothing here feeds back
  into it
  ([outside view](../../../research/living-world/2026-12-03-outside-view-on-the-living-world.md#shaping-tools-and-extras)).
- **Status:** design first. **After:** nothing open.
- **Settle:** kinds (guild, knightly order, merchant league, college, cult); when
  one is founded (after a war of faith, among river towns, at a high seat); its
  seats, reach and aims; what a secret order hides.
- **Build:** entities of kind `order`, facts `member_of` and seats, offices of an
  order through LW-D3.

## LW-J2: Deities

- **Checked 2027-01-01:** right. The scenario takes deities by hand, and a divine cause names one.
- **After:** nothing open.
- **Build:** entities of kind `deity` with domains, generated per faith or set by
  hand; a divine cause names its deity; temples and holy sites as sites; a patron of
  a town as a fact.

## LW-J3: Monsters and danger

- **Checked 2027-01-01:** right; no row of kind `creature` exists.
- **Direction:** written as facts and sites after the century step; nothing here feeds back
  into it
  ([outside view](../../../research/living-world/2026-12-03-outside-view-on-the-living-world.md#shaping-tools-and-extras)).
- **Status:** design first. **After:** nothing open.
- **Settle:** creature kinds with habitats like a people's; ranges and lairs as
  sites; a danger level of wild land from distance to towns and strongholds; a great
  beast as an event with a duration and levers; a lair whose beast or band raids a
  district for a span, generated or set by hand: a threat without a kingdom;
  encounter tables per region.

## LW-J4: Custom fields

- **Checked 2027-01-01:** right; `fields` is read and checked, and no rule uses it.
- **After:** nothing open.
- **Read:** [scenario, custom fields](../scenario.md#custom-fields).
- **Build:** a named number over the world, generated from the seed or painted as
  circles; readable by habitats, overrides and site scores; shown as a theme.
- **Gate:** the same field on every build; an override scoped by a field's range
  applies only there.

## LW-J5: Items

- **Checked 2027-01-01:** right; no row of kind `item` exists.
- **Direction:** written as facts and sites after the century step; nothing here feeds back
  into it
  ([outside view](../../../research/living-world/2026-12-03-outside-view-on-the-living-world.md#shaping-tools-and-extras)).
- **Status:** design first. **After:** LW-D1.
- **Settle:** which houses, faiths and great persons have an item; how it passes on
  (inherited, taken at a sack, lost at a site); what its page says.

## LW-J6: Resources

- **Checked 2027-01-01:** right, and waits.
- **Status:** postponed; research first when taken up. A package that needs a resource
  at a place may tag the place meanwhile. **After:** nothing.
- **Settle, in a dated report:** ores, stone, salt, timber and gems placed from the
  planet's geology (belts, basins, volcanic provinces), against where Earth has them;
  what they change: mining towns, trades, goods a region sells, a motive in a war's
  note.

## LW-J7: Itineraries

- **Checked 2027-01-01:** right. Hours and roads are there (`pipeline/travel.py`, `graphs.py`), but
  the lever `route` is read by no rule, so "closed routes" need it or go. `campaign place --left`
  already takes the days of a journey.
- **After:** nothing open.
- **Build:** `map-maker history route BUILD FROM TO --date D --by foot|horse|ship`:
  days of travel from the travel cost model and the roads, and what lies on the way
  (towns, borders, strongholds, crossings, passes), with the danger of LW-J3 when it
  exists.
  A route may start at the party's place, and `campaign travel
  DIR TO` takes the party there and advances the present by the route's days.
- **Gate:** the way is the cheapest on the road graph; a closed route (lever) is
  avoided; the same request gives the same answer.

## LW-J8: Heraldry

- **Checked 2027-01-01:** right, and waits.
- **Status:** postponed; design first when taken up. **After:** nothing open.
- **Settle:** arms by formula for houses, kingdoms and towns (colours, charges from
  land and trade), kept through a house's cadet lines; output as SVG.

## LW-J9: Languages

- **Checked 2027-01-01:** right, and waits.
- **Status:** postponed; research first when taken up. The owner thinks it may be too
  much for the table.
- **After:** nothing open.
- **Settle:** whether families of languages that follow the peoples' history, names
  other peoples use, and who understands whom are worth their cost at the table. The
  name table already carries a people per name.

## LW-J11: Handouts

- **Checked 2027-01-01:** right; the parchment theme and the player version it builds on exist.
- **Status:** design first. **After:** LW-G2.
- **Settle:** a map as one kingdom knew it at a date (blank and wrong regions from
  the knowledge formula, drawn in the parchment theme); a chronicle page written
  from one side.

## LW-J12: Exports for play

- **Checked 2027-01-01:** right; the player version is the folder it would hand on.
- **Direction:** an extension of the player export, not a tool of its own
  ([outside view](../../../research/living-world/2026-12-03-outside-view-on-the-living-world.md#shaping-tools-and-extras)).
- **Status:** design first. **After:** nothing open.
- **Settle:** files for the owner's campaign sites and the table screen: pages, map
  tiles with the player's mask, GeoJSON with a hex overlay. Files only; no service.
