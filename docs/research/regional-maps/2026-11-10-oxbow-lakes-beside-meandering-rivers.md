# Oxbow lakes beside meandering rivers — 2026-11-10

Decision: [ADR-0127](../../adr/0127-oxbow-lakes-beside-meandering-rivers.md).
Catalog entry: D28 in the [decision catalog](../../decisions/maps-and-app.md).
Follows the plan's "oxbow lakes along meandering floodplain rivers" item.

## Question

Regional maps wind big rivers into meanders on gentle ground (D28, ADR-0112) but
drew no oxbow lakes. How many oxbows lie beside Earth's meandering rivers, how
large, how far from the channel and in which climates, and how can every map
that draws a river's bends draw the same oxbows?

## Method

- **Earth's oxbows.** ESA WorldCover 2021 v200 permanent water (class 80), read
  by HTTP range requests onto square pixels of 10-25 m over windows 30-100 km
  across a meandering reach of ten rivers. The main channel is the water body
  that spans the window as a ribbon; its width is the width most of its water
  has (ridge of the distance transform). Other water bodies get their width,
  length (area over width), extent (Feret diameter) and distance to the
  channel. Oxbows are ribbons (area at most 0.3 extent², widest at most four
  times their median width) at least four widths long and three channel widths
  long, curved (extent at most 0.8 of length) and 0.2-1.5 channel widths wide.
  Thermokarst ponds, round floodplain lakes and creeks narrower than a fifth of
  the channel are excluded. Densities count oxbows within 1.5 meander
  wavelengths (11 channel widths each) of the channel per wavelength of channel
  length, the channel measured without tributaries narrower than half of it.
- **Drawn oxbows.** The same measures on a synthetic meandering river drawn at
  11 pixels a wavelength from the oxbows' vector paths, and counts on Aethelara
  (`planet-3200k-v33`) province and local windows from cached tiles.

## Earth's oxbows

| River | Climate | Channel width | Oxbows per wavelength | Distance, wavelengths | Length, widths | Width, widths | Extent / length |
|---|---|---:|---:|---:|---:|---:|---:|
| Juruá, 6.6° S | tropical wet | 285 m | 0.31 | 0.28 | 13.4 | 0.68 | 0.57 |
| Purus, 7.3° S | tropical wet | 340 m | 0.24 | 0.32 | 7.5 | 0.41 | 0.62 |
| Madre de Dios, 12.5° S | tropical wet | 310 m | 0.18 | 0.17 | 6.5 | 0.32 | 0.66 |
| Manu, 12.0° S | tropical wet | 131 m | 0.07 | 0.32 | 15.4 | 0.68 | 0.71 |
| Koyukuk, 65.7° N | subarctic | 262 m | 0.59 | 1.14 | 8.1 | 0.36 | 0.55 |
| Mississippi, 33.4° N | humid subtropical | 875 m | 0.27 | 0.24 | 15.3 | 0.60 | 0.54 |
| Irtysh, 59.3° N | humid continental | 465 m | 0.24 | 0.27 | 9.0 | 0.39 | 0.53 |
| Ural, 50.4° N | semi-arid steppe | 135 m | 0.19 | 1.88 | 7.5 | 0.36 | 0.60 |
| Brazos, 29.4° N | humid subtropical | 90 m | 0.20 | 3.0 | 9.2 | 0.56 | 0.55 |
| Murray, 34.6° S | semi-arid | 118 m | 0.03 | 1.8 | (2 oxbows) | | |

Medians over the oxbows of each reach.

- **Density.** A median 0.22 oxbows per wavelength of channel, from 0.03 on the
  semi-arid Murray, whose billabongs are mostly dry, to 0.59 on the subarctic
  Koyukuk. The Ural and Brazos counts include creek fragments across their
  floodplains, which also raise their median distance.
- **Place.** Where the floodplain holds no other water, oxbows lie a median
  0.17-0.32 wavelengths from the channel; on the four Amazonian reaches 90 %
  lie within 0.6-0.9.
- **Size and shape.** A median 9.0 channel widths long (10-90 %: about 4-25),
  0.41 widths wide, extent 0.57 of length: loops and crescents, most partly
  filled at their ends.
- **Climate.** Wet tropical and subarctic reaches hold the most; the semi-arid
  Murray a tenth of the median and the steppe Ural somewhat fewer, though both
  are fed from wetter headwaters.

## Drawing them

Oxbows are drawn from each meandering river's bends (ADR-0127): each bend,
identified by its landmark and count, holds one with chance 0.2 times its channel
length in wavelengths, a loop of the sine-generated curve placed beside the
valley line; the first of its candidates that clears the rivers and earlier
oxbows is drawn.

| Synthetic river, 155 oxbows | Per wavelength | Distance, wavelengths (median, 90 %) | Length, widths | Width, widths | Extent / length |
|---|---:|---:|---:|---:|---:|
| Loops turning 1.0-1.9 rad, 5 candidates within 1.0 wavelength beyond the amplitude (adopted) | 0.20 | 0.35, 0.70 | 8.6 | 0.41 | 0.55 |
| Loops turning 0.8-1.6 rad, 5 candidates within 0.8 wavelength | 0.20 | 0.28, 0.53 | 8.3 | 0.43 | 0.68 |
| The adopted loops within 0.8 wavelength | 0.20 | 0.28, 0.53 | 8.6 | 0.41 | 0.55 |
| Earth | 0.22 | 0.17-0.32, 0.6-0.9 (Amazonian reaches) | 9.0 | 0.41 | 0.57 |

- Loops of the first trial turned 1.6-2.4 radians, extent 0.38-0.49 of their
  length; three candidates within 0.6 wavelengths beyond the amplitude drew
  0.13-0.17 oxbows per wavelength, 90 % within 0.4 wavelengths of the channel.

On Aethelara (1,024-pixel windows):

| Window | Meandering channel, wavelengths | Oxbows drawn | Per wavelength |
|---|---:|---:|---:|
| Basin plain province, 56.9° E 30.7° N (40 km) | 260 | 60 | 0.23 |
| The same, local map (10 km) | 66 | 11 | 0.17 |
| Temperate lowland province, 27.1° E 41.8° S | 73 | 9 | 0.12 |
| Southern lake district province, 64.8° E 62.1° S | 22 | 3 | 0.13 |
| Dry interior province, 135.1° E 10.9° S | 173 | 0 | 0 |
| Lake district province, 80.7° E 61.4° N; cold mountains, 137.6° E 51.3° N | none meander | | |

- The basin plain's big river draws crescents and loops along its meander belt
  and along its tributaries; the region map (150 km) draws none, its meanders
  being a few pixels long.
- Oxbow sites in the dry interior lie at P/PET of about 0.2, where 2 % hold
  water: one of 41 was expected and none was drawn.
- Overlapping province maps 12 km apart share 73 % of oxbow pixels: 33 of 49
  oxbows are identical, 8 partly and 8 differ. The disagreement comes from the
  meanders: the big river's drawn path coincides over 70 % of its length, as its
  discharge, and so its meander wavelength (9.6 against 11.1 pixels over one
  reach), differs between the windows; on the same bends the same oxbows are
  drawn.
- Drawing oxbows takes about 0.1 s per window.

## What remains

- Meanders of one river differ between overlapping windows where the windows
  route different discharge to it; oxbows inherit this.
- Oxbows are drawn, not routed: they hold no water balance and leave the relief
  and lake masks unchanged. Meander scrolls and filled scars are not drawn.

## Disposition

Adopted as ADR-0127 (`planet-blended-tiles-v27`). Scripts are kept locally in
`artifacts/research-notes/oxbows/` (`earth_water.py`, `measure_earth.py`,
`windows.py`, `overlap.py`, `diagnose.py`, `compare_bends.py`, `wetcheck.py`),
not tracked in the repository; the WorldCover windows were deleted after the
measurements.

## References

- Zanaga, D. et al. (2022). ESA WorldCover 10 m 2021 v200. Zenodo,
  doi:10.5281/zenodo.7254221.
- Leopold, L. B. and Wolman, M. G. (1960). River meanders. *Geological Society of
  America Bulletin* 71, 769-794.
- Langbein, W. B. and Leopold, L. B. (1966). River meanders: theory of minimum
  variance. *USGS Professional Paper* 422-H.
- Constantine, J. A. and Dunne, T. (2008). Meander cutoff and the controls on
  the production of oxbow lakes. *Geology* 36, 23-26.
