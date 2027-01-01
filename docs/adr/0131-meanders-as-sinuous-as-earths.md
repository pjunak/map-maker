# ADR-0131: Meanders as sinuous as Earth's

- Status: accepted (experimental product path)
- Date: 2026-11-11
- Refines the bends' swings of the regional meanders (decision catalog D28,
  [ADR-0112](0112-regional-waters-on-sphere-cells.md) decision 7,
  [ADR-0128](0128-meanders-that-agree-between-overlapping-windows.md)).
- Evidence: [meander sinuosity](../research/regional-maps/2026-11-11-meander-sinuosity.md).

## Context

Regional maps wind big rivers on gentle ground along the sine-generated curve,
each bend's swing drawn from 0.7-1.8 radians and scaled by its reach's factor
of 0.55-1.05, a range chosen by eye. Measured alike, drawn rivers ran 1.27 times
their valley line, eight of Earth's meandering reaches (ESA WorldCover) 1.28-1.75
times, a median 1.52, and Earth's tightest bends (90th percentile of half-bends'
arc over chord) reach 1.6-2.3 against 1.55 drawn.

## Decision

1. **Swings.** Each bend's swing is drawn from 0.85-2.0 radians and its reach's
   factor from 0.7-1.05: drawn rivers run 1.52 times their valley, reaches of ten
   wavelengths 1.3-1.8 times (10-90 %), and the tightest tenth of half-bends 2.0.
2. **A ceiling.** No point swings more than 1.95 radians, where a bend is four
   times longer than the valley it spans and separate loops of the channel stay
   1.35 widths apart; at 2.1 they come within 0.14.
3. **Identity.** Window outputs change: `planet-blended-tiles-v31`.

## Alternatives considered

- **Swings skewed towards open bends** (a power of the draw), to match Earth's
  median half-bend (arc over chord 1.18): drawn rivers ran only 1.23-1.31 times
  their valley. Earth's tight bends are longer than its open ones, and its
  centre lines carry small wiggles that count as half-bends.
- **Swings up to 2.1 with the reach factor of 0.55-1.05:** loops met in 1-2 of 40
  synthetic rivers.

## Consequences

- Aethelara's big rivers run 1.44-1.62 times their valley on province and local
  maps of the basin plain and the dry interior, against 1.29-1.40 before.
- Drawn half-bends are tighter in the middle than Earth's (arc over chord 1.38
  against 1.06-1.30) while matching its channel sinuosity and tightest bends.
- River ink grows by 13-23 % where rivers meander, and oxbows by 17-18 %; oxbows
  stay at Earth's density per wavelength of channel.
- Province maps 12 km apart agree on 0.982 of their meanders within a pixel
  (0.987 before) and 0.978 of their river ink (0.986), but on 0.88 of their
  oxbow pixels (1.00): wider bends turn the few per cent by which the windows'
  drainage differs into larger offsets.
