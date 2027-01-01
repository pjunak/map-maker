# Decisions: Source maps and authored geography

## D01 — spherical coverage, water-piece topology, SciPy unit-sphere queries, GDAL/PROJ

**Disposition and conclusion**

**Used:** retained geography, context and bounded custom-radius world-to-metric handoff.
**Experimental M1 use:** immutable samples carry conservative spherical shoreline bounds into
rough terrain; the vector coast/mask remains authoritative. Numeric-context, producer-runtime
and sampled-binding identities are separate.

**Evidence / reason to revisit**

[Context](../research/authoring/2026-09-25-geographic-world-context.md), M1
evidence,
[ADR-0084](../adr/README.md#superseded),
[T14/T18](retired.md#t14---treat-semantic-continent-pieces-as-separate-physical-terrain).
**M2:** consume retained latitude/exposure only through declared climate/runoff semantics.
