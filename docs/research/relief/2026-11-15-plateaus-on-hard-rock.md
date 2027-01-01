# Plateaus on hard rock — 2026-11-15

Catalog entry: D11 in the [decision catalog](../../decisions/relief.md).
Revises [ADR-0144](../../adr/0144-swells-and-plateaus-rise-late-shields-slowly.md); follows
[uniform relief](2026-11-14-uniform-relief.md).

## Finding

Another session building Aethelara with seed 1337 (3.2M nodes, volcanic islands) found a
9,216 m massif at 92.0° E 29.7° N under `sphere-mesh-stream-power-v41`, where v39 stood
7,702 m. The cell lies in a flood-basalt province across a fold belt, with erodibility
2.6e-7 (the default is 3.2e-6). Under v41 it rose 0.22 mm/yr steadily and 1.27 mm/yr in
the late window, about 7.6 km in the last 6 Myr; under v39 it rose 0.48 mm/yr for the
whole run and erosion held it at steady state. ADR-0144 had raised procedural plateaus
(behind great ranges, 0.3 mm/yr) late along with swells (0.03 mm/yr), and on rock that
hard a late rise is not eroded back. The default seed has no plateau over flood basalt:
its trap provinces went slightly down (median 1,450 → 1,310 m).

## Change

Plateaus rise steadily again; only swells rise late (`sphere-mesh-stream-power-v42`).

| 3.2M build | Highest cell | Land above 4 km | Trap provinces median / p95 | Flat land |
|---|---:|---:|---|---:|
| Seed 1337, v39 | 7,702 m | 0.50 % | 2,390 / 5,963 m | |
| Seed 1337, v41 | 9,216 m | 0.80 % | 2,159 / 6,331 m | |
| Seed 1337, v42 | 7,216 m | 0.37 % | 2,147 / 5,505 m | 27.8 % |
| Default seed, v40 | 6,080 m | 0.11 % | 1,310 / 3,567 m | 24.2 % |
| Default seed, v42 | 6,081 m | 0.07 % | 1,306 / 3,535 m | 24.5 % |

On the default seed land above 1 / 2 km is 13.9 / 1.4 % (14.3 / 1.7 % under v40; Earth
without its plateaus 17.8 / 3.2 %). At 200,000 nodes the late plateau pulse had added
none of the flat land: seed 1337 is 35.3 % flat with the fix and 35.2 % without it, the
default seed 31.9 and 31.8 %.

## What remains

- **Trap provinces** still stand high where they cross fold belts: on seed 1337 their 95th
  percentile is 5.5 km, where Earth's flood-basalt plateaus mostly stand 0.5–2.5 km.
- **High ground** on the default seed is a little lower than Earth's.

Scripts are kept locally in `artifacts/research-notes/uniform-relief/` (`seed_check.py`,
`spread.py`), not tracked in the repository.
