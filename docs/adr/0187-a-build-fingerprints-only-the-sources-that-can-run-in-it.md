# ADR-0187: A build fingerprints only the sources that can run in it

- Status: accepted
- Date: 2026-12-01
- Refines: the package-source fingerprint that ADR-0024 introduced and the shared build
  identity has carried since ADR-0179 (`adapters/build_identity.py`).

## Context

Every build records a runtime identity and compares it at its start and its finish: a
planet build, a geographic context, a history build and the benchmark comparisons. One
part of that identity is `package_source_sha256`, a hash of the installed Python
sources. A build whose sources change while it runs is refused ("Software changed
during ..."), and a saved build tells whether today's code is the code that made it.

The hash covered every Python file of the package: 223 files, of which 82 belong to the
generated history and 20 to the desktop app. So an edit to a dialog or to a history rule
changed the identity of every planet build and stopped any terrain build or test in
progress, although neither can run in a planet build.

- Of the 103 commits that changed package sources between 2026-11-18 and 2026-12-01, 62
  touched none of the four terrain layers, and still changed the identity of every
  planet build.
- Two tracks work in the one checkout. Because either one's edit failed the other's
  runs, every verification was made on a frozen copy of the repository.
- Regional tile stores are keyed by their planet build, so a planet rebuilt after an
  unrelated edit started an empty tile store.

## Decision

1. **A fingerprint covers the sources that can run in the build, and no more.**
   - Terrain products (planet builds, geographic contexts, regional maps through their
     planet, and the benchmark comparisons) hash `TERRAIN_SOURCES`: the package's and
     the terrain package's `__init__.py`, the four layers `terrain/domain`,
     `terrain/pipeline`, `terrain/adapters` and `terrain/application`, and
     `terrain/viewport.py`.
   - A history build hashes `HISTORY_SOURCES`: the terrain sources and `history/`,
     because history runs terrain code.
   - The desktop app (`terrain/*.py` other than the viewport) and `cli.py` are in
     neither.
2. **The scope is checked, not trusted.** `tests/test_build_identity.py` fails when a
   file under a scope imports a package file outside it, also inside a function. A new
   dependency therefore either joins the scope or is refused.
3. **The viewport is an exception with an end.** Three renderers in `adapters` take the
   `MapViewport` type from the desktop app. It is listed by name until it leaves the
   interface (the plan's step "Tidy the planet path"); then the entry goes.
4. **Nothing else about the identity changes.** The field keeps its name and form, the
   versions of Python, the platform and the libraries stay in the identity, and no
   schema or build format changes.

## Consequences

- An edit to the desktop app, the command line or (for terrain) the history no longer
  changes a planet build's identity, no longer empties its tile store on the next
  build, and no longer fails a terrain build or test that is running.
- An edit to a terrain layer still changes the identity of terrain and history builds
  alike, and an edit to `history/` that of history builds.
- Builds made before this change report another producer, as they do after any change
  of their sources. They stay readable.
- Sessions that edit different parts need no frozen copy on each other's account. A
  frozen copy is still the way to test while another session edits the same part.
- The fingerprint says less than before about the installed package as a whole. What
  wrote a build is still told by the package version and the fingerprint together.

## Alternatives

- **The files a build imported, read from the running process.** Exact, but the set
  depends on the path a run took, so two equal builds could differ, and a file edited
  before its first import would be missed.
- **A fingerprint per stage.** Finer, and the way to reuse a stage's output; it is left
  for the work that keeps the eroded ground between runs.
- **Separate packages.** The same effect through packaging, at the cost of moving 220
  files; the import check above gives the boundary without the move.

## Refinement 2026-12-15 — Map navigation and inspection

The three world renderers and the desktop now share `adapters/viewport.py`.
Cursor queries use `application/map_probes.py`, including the planet lookup tree
that the history overlay reuses. The four layer directories cover both modules.
The separate desktop viewport entry leaves the fingerprint. The source hash
changes once with the move. Generated terrain, the ground cache inputs and the
regional tile algorithm are unchanged.
