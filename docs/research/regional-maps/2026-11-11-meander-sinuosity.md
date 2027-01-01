# Meander sinuosity — 2026-11-11

Decision: [ADR-0131](../../adr/0131-meanders-as-sinuous-as-earths.md).
Catalog entry: D28 in the [decision catalog](../../decisions/maps-and-app.md).
Follows the plan's "meanders as sinuous as Earth's" item, found in the
[meander report](2026-11-10-meanders-that-agree-between-overlapping-windows.md#earths-bend-lengths).

## Question

Regional meanders take each bend's swing from 0.7-1.8 radians times a reach
factor of 0.55-1.05, a range chosen by eye. The meander report found Earth's
meandering reaches far more sinuous than drawn ones, measured over whole
windows, valley wandering included. How sinuous are Earth's channels about their
valley, and which swings draw rivers alike?

## Method

- **Earth.** ESA WorldCover 2021 water around the eight meandering reaches of the
  meander report (10-25 m pixels). The main channel's centre line (the cheapest
  path through it, cost 1/depth²) is resampled at a quarter channel width and
  smoothed over 1.5 widths. Inflections are sign changes of its curvature, half-
  bends shorter than two widths merged into their neighbours; the wavelength is
  twice the median half-bend chord.
- **Channel sinuosity** is the channel's length over its valley line's, the valley
  line being the centre line smoothed over a wavelength; reaches are ten
  wavelengths of valley, away from the ends. **Bend sinuosity** is each
  half-bend's arc over its chord.
- **Drawn rivers.** The same measures on 20 synthetic rivers 4,000 pixels long at
  40 and 12 pixels a wavelength (both give the same figures), and on Aethelara's
  biggest meandering rivers (`planet-3200k-v33`, 1,024-pixel windows on cached
  tiles). Loops are counted as meeting where stretches more than three widths
  apart along the channel come within a width (40 rivers per wavelength).

## Earth's channels

| River | Channel width | Wavelength, widths | Channel sinuosity | Reaches | Half-bend arc / chord, 50 % and 90 % |
|---|---:|---:|---:|---|---:|
| Mississippi, 33.4° N | 1,030 m | 11.3 | 1.28 | | 1.06, 1.60 |
| Madre de Dios, 12.5° S | 298 m | 8.7 | 1.37 | 1.39-1.44 | 1.20, 1.82 |
| Brazos, 29.4° N | 79 m | 14.5 | 1.41 | 1.26-1.54 | 1.11, 1.81 |
| Purus, 7.3° S | 319 m | 8.5 | 1.46 | 1.35-1.53 | 1.24, 1.97 |
| Irtysh, 59.3° N | 465 m | 14.2 | 1.57 | | 1.12, 1.60 |
| Koyukuk, 65.7° N | 270 m | 13.0 | 1.59 | 1.61-1.69 | 1.30, 2.32 |
| Ural, 50.4° N | 112 m | 18.0 | 1.59 | 1.54-1.62 | 1.17, 1.75 |
| Juruá, 6.6° S | 282 m | 14.3 | 1.75 | 1.79 | 1.22, 2.02 |

A median 1.52 (1.28-1.75); the 15 reaches of ten wavelengths lie between 1.26
and 1.79. Half-bends are mostly open (median arc over chord
1.06-1.30) with a tail of tight ones (90th percentile 1.6-2.3).

## Swings

| Bends' swing (rad) | Reach factor | Channel sinuosity | Reaches 10-50-90 % | Half-bends 50 %, 90 % | Loops meeting |
|---|---|---:|---|---:|---:|
| 0.7-1.8 (before) | 0.55-1.05 | 1.27 | 1.12 · 1.24 · 1.43 | 1.17, 1.55 | 0 |
| 0.8-2.0 | 0.55-1.05 | 1.40 | 1.16 · 1.36 · 1.65 | 1.25, 1.86 | 0 |
| 0.8-2.0 | 0.65-1.05 | 1.46 | 1.24 · 1.43 · 1.71 | 1.32, 1.95 | 0 |
| 0.9-2.0 | 0.65-1.0 | 1.44 | 1.24 · 1.41 · 1.65 | 1.32, 1.85 | 0 |
| **0.85-2.0, at most 1.95 (adopted)** | **0.7-1.05** | **1.52** | **1.28 · 1.49 · 1.77** | **1.38, 2.04** | **0** |
| 0.9-2.0 | 0.7-1.05 | 1.54 | 1.30 · 1.51 · 1.80 | 1.40, 2.08 | 0 |
| 0.9-2.1 | 0.55-1.05 | 1.49 | 1.21 · 1.45 · 1.83 | 1.31, 2.11 | 1-2 / 40 |
| 1.0-2.2 | 0.6-1.0 | 1.57 | 1.29 · 1.53 · 1.89 | 1.40, 2.23 | 1-3 / 40 |
| 0.6-2.1, skewed (u²) | 0.6-1.0 | 1.23 | 1.10 · 1.21 · 1.40 | 1.13, 1.48 | 0 |
| 0.7-2.1, skewed (u^1.5) | 0.6-1.0 | 1.31 | 1.15 · 1.29 · 1.50 | 1.19, 1.65 | 0 |

- At a constant swing, separate loops of the channel come within 1.63 widths at
  1.89 radians (the former largest), 1.35 at 1.95, 1.05 at 2.0 and 0.14 at 2.1;
  the adopted swings stop at 1.95, which leaves the measures unchanged.
- Swings skewed towards open bends matched Earth's median half-bend but not its
  channel sinuosity: Earth's tight bends are longer than its open ones, and its
  centre lines carry small wiggles that count as half-bends. The adopted swings
  match the length-weighted measures, channel sinuosity and the tightest bends,
  and draw the median half-bend tighter than Earth's.
- Oxbows keep Earth's density: 0.202 per wavelength of channel over ten
  synthetic rivers (0.199 before).

## Aethelara

| Biggest meandering river | Channel sinuosity, before → after | Reaches, median |
|---|---:|---:|
| Basin plain province | 1.29 → 1.44 | 1.27 → 1.46 |
| Basin plain local map | 1.40 → 1.62 | 1.38 → 1.62 |
| Dry interior province | 1.37 → 1.56 | 1.37 → 1.58 |

River ink grows by 13 % on the basin plain province, 23 % on its local map and
15 % on the dry interior province; oxbows by 17-18 %. Local maps show tight bends
with necks close to cutting off, as on Earth's floodplains.

Province maps 12 km apart (on the same tiles) agree on 0.982 of their meanders
within a pixel (0.987 before), 0.978 of their river ink (0.986) and 0.88 of their
oxbow pixels (1.00): wider bends turn the few per cent by which the windows'
drainage differs into larger offsets.

## What remains

- Earth's half-bends are more open in the middle and its tight bends longer; a
  swing that grows with the bend's length would draw both.
- Overlapping maps' oxbows agree less where bends are wider; they follow the
  windows' remaining drainage differences.

## Disposition

Adopted as ADR-0131 (`planet-blended-tiles-v31`). Scripts are kept locally in
`artifacts/research-notes/sinuosity/` (`sinuosity.py`, `touch.py`, the variant
modules `swing.py`, `skew.py`, `cap.py`, `windows.py`, `run.sh`), not tracked in
the repository; the WorldCover windows were deleted after the measurements.
