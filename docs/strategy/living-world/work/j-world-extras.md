# Track J: world extras

Additions for play. Each attaches to identities of the record and can be added to a
finished build ([ADR-0167](../../../adr/0167-a-campaign-freezes-what-was-shown.md),
decision 4). None is needed by tracks A to I. A `design first` package starts with a
pass that completes its section; none needs an Earth fit unless it says so.
[Board](README.md#board)

## LW-J1: Orders

- **Direction:** written as facts and sites after the century step; nothing here
  feeds back into it ([outside view](../../../research/living-world/2026-12-03-outside-view-on-the-living-world.md#shaping-tools-and-extras)).
- **Status:** design first. **After:** LW-B9.
- **Settle:** kinds (guild, knightly order, merchant league, college, cult); when
  one is founded (after a war of faith, among river towns, at a high seat); its
  seats, reach and aims; what a secret order hides.
- **Build:** entities of kind `order`, facts `member_of` and seats, offices of an
  order through LW-D3.

## LW-J2: Deities

- **After:** LW-B6, LW-E1.
- **Build:** entities of kind `deity` with domains, generated per faith or set by
  hand; a divine cause names its deity; temples and holy sites as sites; a patron of
  a town as a fact.

## LW-J3: Monsters and danger

- **Direction:** written as facts and sites after the century step; nothing here
  feeds back into it ([outside view](../../../research/living-world/2026-12-03-outside-view-on-the-living-world.md#shaping-tools-and-extras)).
- **Status:** design first. **After:** LW-B9.
- **Settle:** creature kinds with habitats like a people's; ranges and lairs as
  sites; a danger level of wild land from distance to towns and strongholds; a great
  beast as an event with a duration and levers; a lair whose beast or band raids a
  district for a span, generated or set by hand: a threat without a kingdom;
  encounter tables per region.

## LW-J4: Custom fields

- **After:** LW-A2.
- **Read:** [scenario, custom fields](../scenario.md#custom-fields).
- **Build:** a named number over the world, generated from the seed or painted as
  circles; readable by habitats, overrides and site scores; shown as a theme.
- **Gate:** the same field on every build; an override scoped by a field's range
  applies only there.

## LW-J5: Items

- **Direction:** written as facts and sites after the century step; nothing here
  feeds back into it ([outside view](../../../research/living-world/2026-12-03-outside-view-on-the-living-world.md#shaping-tools-and-extras)).
- **Status:** design first. **After:** LW-D1.
- **Settle:** which houses, faiths and great persons have an item; how it passes on
  (inherited, taken at a sack, lost at a site); what its page says.

## LW-J6: Resources

- **Status:** postponed; research first when taken up. A package that needs a resource
  at a place may tag the place meanwhile. **After:** nothing.
- **Settle, in a dated report:** ores, stone, salt, timber and gems placed from the
  planet's geology (belts, basins, volcanic provinces), against where Earth has them;
  what they change: mining towns, trades, goods a region sells, a motive in a war's
  note.

## LW-J7: Itineraries

- **After:** LW-B4.
- **Build:** `map-maker history route BUILD FROM TO --date D --by foot|horse|ship`:
  days of travel from the travel cost model and the roads, and what lies on the way
  (towns, borders, strongholds, crossings, passes), with the danger of LW-J3 when it
  exists.
  Once LW-G0 is built, a route may start at the party's place, and `campaign travel
  DIR TO` takes the party there and advances the present by the route's days.
- **Gate:** the way is the cheapest on the road graph; a closed route (lever) is
  avoided; the same request gives the same answer.

## LW-J8: Heraldry

- **Status:** postponed; design first when taken up. **After:** LW-C1.
- **Settle:** arms by formula for houses, kingdoms and towns (colours, charges from
  land and trade), kept through a house's cadet lines; output as SVG.

## LW-J9: Languages

- **Status:** postponed; research first when taken up. The owner thinks it may be too
  much for the table.
- **After:** LW-C1.
- **Settle:** whether families of languages that follow the peoples' history, names
  other peoples use, and who understands whom are worth their cost at the table. The
  name table already carries a people per name.

## LW-J10: Moons

- **Status:** folded into [LW-C6](c-names-notes-search.md#lw-c6-ages-and-festivals):
  what this section asks is settled in that package's design pass and built with it.
- **Settle:** moons and their periods in the standard calendar; the phase on a date,
  for pages and the campaign's present. What a place is like in a season is LW-I12;
  no daily weather is made (ADR-0173).

## LW-J11: Handouts

- **Status:** design first. **After:** LW-G2.
- **Settle:** a map as one kingdom knew it at a date (blank and wrong regions from
  the knowledge formula, drawn in the parchment theme); a chronicle page written
  from one side.

## LW-J12: Exports for play

- **Direction:** an extension of the player export (LW-G1), not a tool of its own
  ([outside view](../../../research/living-world/2026-12-03-outside-view-on-the-living-world.md#shaping-tools-and-extras)).
- **Status:** design first. **After:** LW-G1.
- **Settle:** files for the owner's campaign sites and the table screen: pages, map
  tiles with the player's mask, GeoJSON with a hex overlay. Files only; no service.
