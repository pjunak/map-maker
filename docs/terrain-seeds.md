# Reproducible terrain seeds

Every stochastic stage derives its seed with `named-stage-sha256@1` from one
numeric master seed: the planet build's `--seed` (the Generate step's seed in the
app) and a history scenario's seed. There is no seed-policy selector or
direct-master mode.

Only the current formats in the [schema index](../schemas/README.md) are supported.
Builds record the master seed, the seed policy and the resolved stage seeds; the
planet build's manifest keeps them under `seed`, `seed_policy` and `stage_seeds`
([planet build schema](../schemas/world/planet-build-v2.schema.json)). Future changes
may replace this behaviour without compatibility modes or migrations.

The master must be an unsigned 32-bit integer; booleans and floating-point
values are rejected. Python callers use `stage_seed(master_seed, stage_id)`
from `map_maker.terrain.domain.seeds`.

## Stable stage identity

Each stage has its own name, such as `planet.mesh`, `planet.forcing`,
`planet.volcanism` or `history.kingdoms`. Derivation takes no stage index,
execution order, resolution, mutable random generator, time or process
environment. Inserting or reordering an unrelated stage cannot change an existing
derived seed. This does not promise unchanged output if a new process deliberately
modifies that stage's inputs.

Names use 1-128 ASCII characters matching
`[a-z][a-z0-9]*(?:[._-][a-z0-9]+)*`. These identify processes in build records, not
translated display names. Record algorithm changes when renaming a stage or
changing seed encoding; update current tests and examples together.

The optional coast proposal uses `planet.coast-step` with the completed build's
master seed. Its districts, the islands' places and directions have independent offsets, and
every island draws from a stream of its own, the seed with the island's number; headlands and
coves do the same, with the number of their kind between the two. Strength
and switches leave the draws fixed. The stage runs outside planet generation
and its algorithm is `inlets-headlands-coves-and-islands-v3`.

## Byte contract for another implementation

For `named-stage-sha256@1`, concatenate:

1. ASCII `dmtools.terrain-stage-seed@1`, followed by one zero byte;
2. the unsigned master seed in exactly four bytes, most significant byte first;
3. the ASCII stage name, without a trailing terminator.

Calculate SHA-256, take its first four digest bytes, and interpret them as an
unsigned integer, most significant byte first. No Python `hash()` or RNG is
involved. The result has 32 bits; collisions are possible, so this is deterministic
stream separation rather than a guarantee that every name has a unique seed.

The `dmtools.` prefix is the project's former name, kept as literal hashed bytes;
renaming it would change derived seeds and generated terrain.

These reference values were independently calculated with .NET SHA256:

| Master seed | `terrain.relief` | `test.rainfall` (test identifier only) |
|---:|---:|---:|
| 0 | 1845932015 | 1509020038 |
| 42 | 2355644248 | 3354607557 |
| 20260902 | 3486507418 | 3681552239 |
| 4294967295 | 380401938 | 377551747 |

`terrain.relief` was the retired local generator's stage; it stays as a reference
vector for the byte contract.

Exact reproduction still depends on algorithms, settings, geometry and the recorded
runtime. Portable seed derivation alone does not guarantee identical floating-point
terrain across platforms. See the
[current development policy](adr/0027-develop-current-behavior-without-legacy-support.md).
