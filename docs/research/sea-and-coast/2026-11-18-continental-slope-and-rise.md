# Continental slope and rise — 2026-11-18

Catalog entry: D21 in the [decision catalog](../../decisions/sea-and-coast.md).
Decision: [ADR-0153](../../adr/0153-continental-slopes-vary-and-rise-to-the-plates-floor.md).

## Question

A review of the seed-1337 planet found every coast ringed by a pale shelf with a sharp
edge. The shelf itself was right, 7.8 % of the sea against Earth's 7.6 %, but depths of
200–3,000 m covered 6.4 % of the sea. How does Earth's floor fall away past the shelf?

## Earth

ETOPO 2022 at 60 arc-seconds (NOAA NCEI; 466 MB, fetched 2026-11-18 and deleted after
the item): depths averaged over 3 × 3 pixels and given to the nearest sea node of the
planet's 3.6M-node mesh ([hypsometry](../relief/2026-11-12-hypsometry.md)). Distances are
measured past the shelf edge: the outer edge of land and sea shallower than 200 m
together, so a coast without a shelf counts from the shore.

**Depth shares of the sea.**

| Depth | Earth | v48 | v50 |
|---|---:|---:|---:|
| 0–200 m | 7.1 % | 7.9 % | 7.7 % |
| 200–1,000 m | 4.5 % | 1.6 % | 2.7 % |
| 1,000–2,000 m | 4.4 % | 1.2 % | 3.7 % |
| 2,000–3,000 m | 8.5 % | 3.6 % | 7.7 % |
| 3,000–4,000 m | 22.4 % | 25.5 % | 20.5 % |
| 4,000–5,000 m | 32.1 % | 30.6 % | 33.3 % |
| 5,000–6,000 m | 20.2 % | 29.2 % | 24.2 % |
| Deeper | 0.9 % | 0.3 % | 0.2 % |
| **200–3,000 m** | **17.4 %** | **6.4 %** | **14.2 %** |
| Mean depth | 3,698 m | 4,006 m | 3,813 m |

**By distance past the shelf edge**, depth at the 10th / 50th / 90th percentile (m):

| Past the edge | Earth | v48 | v50 |
|---|---|---|---|
| 0–25 km | 232 / 542 / 1,965 | 262 / 775 / 2,435 | 272 / 695 / 2,572 |
| 25–50 km | 407 / 1,708 / 3,838 | 1,392 / 2,823 / 3,836 | 627 / 1,893 / 3,869 |
| 50–75 km | 589 / 2,482 / 4,492 | 2,668 / 3,343 / 4,671 | 889 / 2,629 / 4,326 |
| 75–100 km | 873 / 2,991 / 4,828 | 3,279 / 3,374 / 4,917 | 1,125 / 3,012 / 4,533 |
| 100–150 km | 1,392 / 3,454 / 5,054 | 3,340 / 3,458 / 4,794 | 1,439 / 3,343 / 4,611 |
| 150–200 km | 1,872 / 3,780 / 5,173 | 3,343 / 3,595 / 4,750 | 1,848 / 3,624 / 4,710 |
| 200–300 km | 2,440 / 4,049 / 5,291 | 3,345 / 3,849 / 4,886 | 2,348 / 3,848 / 4,831 |
| 300–500 km | 2,949 / 4,320 / 5,443 | 3,415 / 4,312 / 5,188 | 2,910 / 4,174 / 5,014 |
| 500–800 km | 3,242 / 4,519 / 5,525 | 3,590 / 4,688 / 5,387 | 3,326 / 4,496 / 5,198 |
| 800–1,200 km | 3,341 / 4,608 / 5,505 | 3,665 / 4,953 / 5,482 | 3,549 / 4,821 / 5,388 |

- **Earth's margins differ.** At 50–75 km past the edge a tenth of the floor is still
  shallower than 0.6 km (borderlands, marginal plateaus) and a tenth is deeper than
  4.5 km (walls and trenches). The median falls to 2.5 km there, 3.5 km at
  100–150 km and 4.3 km at 300–500 km.
- **The planet had one wall.** Its slope fell 3,200 m over a fixed 90 km on every
  coast to a bench at 3,340 m: at 75–150 km past the edge two fifths of the floor
  lay between 3,280 and 3,460 m.
- **Where Earth's 200–3,000 m sea lies.** 64 % of it lies within 200 km of the shelf
  edge (11.2 % of the sea). The rest (6.2 % of the sea) is ridge crests, plateaus and
  marginal seas. Under v48 the two parts were 4.3 % and 2.1 % of the sea.

## Trials

Variants of the margin on the 3.2M seed-1337 planet, a few seconds each. Median depth
by distance past the shelf edge (m):

| Margin | 0–25 | 25–50 | 50–75 | 75–100 | 100–150 km | 200–3,000 m |
|---|---:|---:|---:|---:|---:|---:|
| v48: 3,200 m over 90 km, then blended to the plate floor | 775 | 2,823 | 3,343 | 3,374 | 3,458 | 6.4 % |
| Falls to 4,000 m over an e-folding 70 km, lengths spread by a factor of 3.5 | 947 | 2,548 | 3,213 | 3,507 | 3,762 | 9.7 % |
| The same over 140 km | 618 | 1,730 | 2,471 | 2,923 | 3,307 | 12.3 % |
| Falls to a 3,500 m foot over 120 km, then rises to the plate floor over 350 km | 712 | 1,916 | 2,648 | 3,038 | 3,371 | 13.5 % |
| Foot 3,800 m over 135 km, rise over 450 km | 669 | 1,829 | 2,558 | 2,966 | 3,305 | 14.3 % |
| Foot 3,500 m over 125 km, lengths spread by a factor of 4, rise over 350 km (adopted) | 695 | 1,899 | 2,637 | 3,017 | 3,342 | 14.3 % |
| Earth | 542 | 1,708 | 2,482 | 2,991 | 3,454 | 17.4 % |

- **One fall to a fixed depth** fits the first 100 km but leaves steep margins too
  shallow beyond it: at 100–150 km its 90th percentile is 4,678 m against Earth's
  5,054 m, as the floor waits for the blend to the plate's depth.
- **A foot and a rise** fit throughout: the slope falls towards a foot and a rise
  carries on down to the plate-age floor, so no blend is needed.
- **Lengths on the map are shorter.** The shelf edge wanders with the shelf-width
  noise, so a slope length of 125 km in the rule measures about 80 km past the 200 m
  line on the map. The rule was fitted to the measured table.

## Result

The 3.2M seed-1337 build under `sphere-mesh-stream-power-v50` is the last column of
the tables above.

- **Depths of 200–3,000 m** cover 14.2 % of the sea (6.4 % under v48; Earth 17.4 %):
  8.9 % within 200 km past a shelf edge (4.3 %; Earth 11.2 %) and 5.3 % beyond
  (2.1 %; Earth 6.2 %).
- **The median floor** is 0.7 / 1.9 / 2.6 / 3.3 / 4.2 km deep at 0–25 / 25–50 / 50–75 /
  100–150 / 300–500 km past the edge (Earth 0.5 / 1.7 / 2.5 / 3.5 / 4.3 km).
- **Margins differ.** At 50–75 km the 10th and 90th percentiles are 0.9 and 4.3 km
  (2.7 and 4.7 km; Earth 0.6 and 4.5 km).
- **The shelf** is unchanged, 7.7 % of the sea (Earth 7.1 % on these cells), and the
  mean depth is 3,813 m (4,006 m; Earth 3,698 m).
- **Seed 20261006.** Depths of 200–3,000 m cover 14.4 % of the sea (6.5 %), the median
  floor is 0.7 / 2.1 / 2.8 / 3.4 / 4.0 km deep at the same distances, and the mean
  depth is 3,772 m (3,969 m).

On the world map the pale shelf now grades into the deep over a width that changes
along the coast, where it ended at one edge.

## What remains

- **Less margin.** Sea within 200 km past a shelf edge is 20.8 % of Earth's sea and
  16.4 % of Aethelara's, whose coasts are simpler and islands fewer. That is most of
  the remaining gap in depths of 200–3,000 m.
- **The open ocean's shallow ground.** Beyond 200 km from a shelf edge Earth's is
  ridge crests, plateaus and marginal seas. The planet's is the long rise of its
  borderlands; it has ridges, seamounts and island arcs but no ocean plateaus or
  marginal basins.
- **Old floor too deep.** Beyond 800 km from a shelf edge the median floor is 4.8–5.1 km
  deep against Earth's 4.5–4.6 km, and 24 % of the sea lies at 5–6 km against Earth's
  20 %. The plate-age depth has no sediment or swells, and crust far from a ridge is
  older than Earth's oceans allow.
- **The bathymetry product** of the world context is still not consumed.

Scripts are kept locally in `artifacts/research-notes/continental-slope/`
(`earth_sea.py` for ETOPO on the mesh, `sea_lib.py` and `sea_profile.py` for the
tables, `sea_trial.py` for variants on the pickled ground of
`glacial-lakes/ground.py`), not tracked in the repository.
