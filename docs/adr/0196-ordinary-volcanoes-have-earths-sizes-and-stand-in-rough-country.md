# ADR-0196: Ordinary volcanoes have Earth's sizes and stand in rough country

- Status: accepted 2026-12-30
- Date: 2026-12-30
- Builds on: ADR-0193 and ADR-0194 (stitched relief and its regional levels) and ADR-0097
  (volcanoes stand on the ground before the wonders). Holds for eroded and stitched relief alike.

## Context

Volcanoes are cones set on the finished relief. In a blind quiz on stitched relief they were
the surest sign of a generated map: judges had 24 of 24 with them and, on inland views, 17 of 24 without.
The reasons are sizes and places, measured on Aethelara (first seed, 3.2M nodes, 613 volcanoes on land):

- **Too high.** Arc volcanoes rose 2.3 km in the median and 96 of 443 more than 3.1 km. Of the 759
  composite volcanoes that Grosse et al. (2014) measured on Earth the median rises 1.02 km and
  none more than 3.1 km.
- **In the wrong country.** 239 of 613 stood where the ground 35 to 60 km about them spreads by less than
  200 m (tenth to ninetieth percentile). Of 48 well-known volcanoes on Earth's mesh one does, and nine of ten
  rise at most five times that spread.
- **Too many old ones over plumes.** A track left a cone every 140 km for up to 70 million years. On
  Earth's continents the older volcanoes of a track are not hills: Yellowstone's lie buried in
  a plain that sank.
- **Round.** Earth's are 1.7 times as long as wide on average, lobed and cut by valleys.

Lone round hills over 200 m on gentle ground, counted alike on both meshes, per million km²
of inland land: Earth 0.16, the stitched planet without its volcanoes 0.09, with them 2.67. By this
decision it is 0.12. On the second seed: 0.08 without volcanoes, 2.05 before, 0.10 after.

## Decision

1. **Sizes are Earth's.** Heights on arcs and rifts are lognormal: 1,020 m in the median with a spread
   of 0.46 for stratovolcanoes and calderas, 810 m and 0.55 for shields, none over 3,100 m. Flank slopes
   stay. A caldera's depth is a share of its volcano's height.
2. **High volcanoes stand in rough country.** A volcano rises at most five times the spread of the
   ground within 60 km, so on a plain it is a small cone, 150 m at least.
3. **Each stands on the highest ground within 28 km** of the place the plates give it, which
   is less than half the spacing of arcs, so no two meet.
4. **Over a plume on land** heights fall by a factor e every 8 million years of the track, and
   those under 500 m are left out.
5. **Shape.** Ordinary volcanoes on land are elongated and lobed, and valleys run down their flanks,
   both in proportion to their size. The planet's mesh, which widens cones to its spacing at equal
   volume, carries the outline without the valleys.
6. **One rule for both reliefs.** Wonder volcanoes, volcanic islands and seamounts keep their places,
   sizes and shapes, to the bit where they are placed.

## Consequences

- Most volcanoes are too small for the world map and appear on regional maps. The planet shows
  the great ones, in ranges and rough uplands.
- `volcanoes.geojson` and the volcano map list as many arc and rift volcanoes as before. Fewer are
  over 1,500 m, the height from which an extinct volcano is a named feature, and over 2,000 m, from which
  the parchment map draws a symbol. Active ones stay features at any height.
- Eroded relief changes in the same way. Its heights without volcanoes do not change.
- Lakes and rivers find their way round other cones, on both reliefs. So lakes, river courses, the deltas on
  the shelf and the regional tiles they reach change in places, and the sea floor also where
  the foot of a volcano on land reached it. The volcanoes at sea do not change.
- A volcano that was a landmark of a world built earlier is lower and up to 28 km away. A
  higher one is a wonder placed by hand.
- Earth's own volcanoes come with the patches besides, without being listed.

## Alternatives

- **Fewer rules.** Tried on the same heights: Earth's sizes alone leave 0.36 lone hills per million km²,
  high volcanoes on plains that are not found on Earth. With the limit by rough country it is 0.12. The
  move to high ground removes no more of them, but without it cones stand in valleys: they dam 166,000 km²
  of new hollows, against 35,000 km² with the move (466,000 km² before).
- **Leaving ordinary volcanoes to the regional levels.** The mesh's widening at equal volume does this by
  itself once the sizes are right, and keeps the great ones on the world map.
- **Clusters and chains.** Volcanoes along arcs are spaced like random points (de Bremond d'Ars et al.
  1995; 35 to 170 km between the main ones of the Cascades, Hildreth 2007), not evenly as our code said. The
  spacing no longer shows at the planet's scale, and new places would have moved every volcanic
  island, which share their random numbers.
- **Dropping volcanoes from gentle ground.** Whole arcs would lose their volcanoes, and small fields of cones on plains
  exist (Eifel, Auckland).
