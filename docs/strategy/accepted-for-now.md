# Accepted for now

Misses that are known, measured where it mattered, and left as they are until every gate
passes. The owner's rule of 2026-11-25: then each is taken up again and gets a solution or
a patch. So this is a list of work, not of things given up.

Each item stands with its figures, its bound, what was tried and what would reopen it on
the decision page of its area. This page is the overview.

| Area | Items |
|---|---|
| [Land relief](../decisions/relief.md#accepted-for-now) | [Steep ground](../decisions/relief.md#steep-ground); [rough land below 500 m](../decisions/relief.md#rough-land-below-500-m); [the coastal belt](../decisions/relief.md#the-coastal-belt-25-to-100-km-inland); [very large river basins](../decisions/relief.md#water-through-very-large-river-basins); [height of coastal crests](../decisions/relief.md#range-continuity-and-the-height-of-coastal-crests); [slopes on the 225k screen](../decisions/relief.md#steep-slopes-and-rough-land-on-the-225k-screen); [broad high ground](../decisions/relief.md#broad-high-ground-lower-with-the-highlands); [one fine Earth ground](../decisions/relief.md#one-fine-earth-ground-short-of-upland); [items without a gate](../decisions/relief.md#smaller-items-without-a-gate) |
| [Sea and coast](../decisions/sea-and-coast.md#accepted-for-now) | Shelf share (S1); far sea at 200 to 3,000 m (FS1); the first 50 km past the shelf edge (FS4, FS5); depth by age |
| [Climate and water](../decisions/climate-and-water.md#accepted-for-now) | Deserts too wet; winter rain; subtropical coasts and basins; rain shadows; wet tropics |
| [Regional maps](../decisions/regional-maps.md#accepted-for-now) | Raw tiles on steep ground; river heads and ponds that follow the window; rivers below some lakes |
| [Authoring](../decisions/authoring.md#accepted-for-now) | What mesh size allows; limits of drawn rivers, lakes, ranges and sea areas |
| [Engineering](../decisions/engineering.md#accepted-for-now) | Unnamed constants; memory of large maps |
| [Blocked checks](../decisions/relief.md#blocked-checks) | Temperature and mountain ice: they wait for recorded sources, then the owner sets the bound |

## Rules

- **Accepted is a bound, not a drop.** An item has a figure it may not cross; a build that
  crosses it fails the scorecard as a gate would. The bound is today's worst value made
  one tenth of Earth's value worse.
- **Gates** use a band: Earth's own figure, recomputed with each large continent or ocean
  left out in turn and widened by a tenth of Earth's value at both ends. Each landmass of
  at least 17.4 million km² must also lie inside the range of Earth's large continents.
  The bands are in
  [`reference.toml`](../../benchmarks/planet/scorecard/reference.toml), the reasons in
  [ADR-0180](../adr/0180-accept-the-planet-against-an-earth-scorecard.md).
- **New entries are one line** on the area's page: what is left, where it shows and what
  would reopen it. They are not measured further before the return.
- **Each batch of relief or climate changes reads all of them again.**
- **Where to start on the return:** the
  [outside view](../research/reviews/2026-12-03-outside-view-on-geography.md#6-ideas-ranked)
  names a mechanism for most of them, none built: sediment that spreads sideways with room
  to subside, a late high base level for the coast, basin size for great rivers, and rain
  that dries the air it leaves for rain shadows.
