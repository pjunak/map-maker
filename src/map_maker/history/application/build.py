"""Build a history century by century, or continue a build from one of its centuries.

A century is one step, ``step(previous, ground, scenario, year)``, which returns the
snapshot at the century's end and the rows it caused (ADR-0161). Before a century is
written, every open fact of state that names a thing it ended is closed by that end
(``state_facts.OpenFacts``, LW-R1): the loop is the one place every century's facts and
ends pass. Each century is written and dropped before the next begins, and the next
step reads the snapshot back as it is stored, so a build continued from a century equals
one that ran through and never two centuries are held at once. Cancellation is checked
between centuries; a cancelled or failed build has no manifest.

``build_history`` builds a scenario file on the planet build it names: it refuses what
the step does not do yet, resolves the scenario (its planned faiths and the tables of
trades written in full), writes that document into the build and reads it back, so a
build from the resolved file is the same, then makes the world once and runs the
centuries. ``continue_history`` continues a build from one of its centuries with the
build's own resolved scenario. ``run`` and ``continue_from`` take any step.

Every century records, beside its stages' algorithm identifiers, the identifier of the
rule that resolved the scenario (the plan of faiths, ``RESOLVING``), since every century
reads what it made: the resolving build's own, or in a continued build its parent's.
"""

from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from pathlib import Path

from map_maker.history.adapters.build_files import (
    SCENARIO,
    BuildWriter,
    Parent,
    read_build,
    read_century,
    read_resolved,
)
from map_maker.history.adapters.ground import read_ground
from map_maker.history.adapters.scenario_files import (
    encode_scenario,
    planet_path,
    read_scenario,
    rebased,
    scenario_from_bytes,
)
from map_maker.history.domain.ground import Ground
from map_maker.history.domain.scenario import Scenario
from map_maker.history.domain.state import (
    CENTURY_YEARS,
    PLACE,
    Century,
    Snapshot,
    check_century,
)
from map_maker.history.pipeline import authored, faith, state_facts, trades
from map_maker.history.pipeline import step as steps
from map_maker.history.pipeline.authored import check_areas
from map_maker.history.pipeline.world import World, check_overrides
from map_maker.terrain.adapters.build_identity import TERRAIN_SOURCES, runtime_identity
from map_maker.terrain.domain.seeds import stage_seed
from map_maker.terrain.pipeline.control import (
    CancellationToken,
    ProgressCallback,
    check_cancelled,
)

type Step[S] = Callable[[Snapshot, Ground, S, int], Century]

# A history build runs terrain code as well as its own, so both shape its identity; the
# desktop app and the command line shape neither (ADR-0187).
HISTORY_SOURCES = (*TERRAIN_SOURCES, "history/")


def _advance[S](
    writer: BuildWriter,
    ground: Ground,
    scenario: S,
    step: Step[S],
    previous: Snapshot,
    last: int,
    cancellation: CancellationToken | None,
    progress: ProgressCallback | None,
    held: state_facts.OpenFacts,
) -> Path:
    """Step from ``previous`` to ``last``, then publish the build.

    The century before is dropped once its step is done and each century once it is
    written, so a step never runs beside a second snapshot or another century's rows.
    ``held`` are the open facts of state of the centuries before; each century's ends
    close those that name what they ended. Progress names the century being built, with
    the share of centuries done.
    """
    start, runtime = previous.year, writer.runtime
    year = start
    while year < last:
        check_cancelled(cancellation)
        if progress is not None:
            progress((year - start) / (last - start), f"Century {year + CENTURY_YEARS}")
        year += CENTURY_YEARS
        century = step(previous, ground, scenario, year)
        del previous
        if century.snapshot.year != year:
            raise ValueError(
                f"The step of century {year} returned the snapshot of {century.snapshot.year}."
            )
        places = century.snapshot.table(PLACE).rows
        if places not in (0, ground.size):
            raise ValueError(f"The place table has {places} rows for {ground.size} mesh nodes.")
        writer.write_century(held.closed(century))
        del century
        previous = writer.snapshot(year)
    if progress is not None:
        progress(1.0, "Writing the manifest")

    def check() -> None:
        check_cancelled(cancellation)
        if runtime_identity(HISTORY_SOURCES) != runtime:
            raise ValueError("Software changed during the history build; start a new build.")

    return writer.publish(check)


def run[S](
    ground: Ground,
    scenario: S,
    step: Step[S],
    first: int,
    last: int,
    *,
    resolved: bytes,
    seed: int,
    destination: Path,
    cancellation: CancellationToken | None = None,
    progress: ProgressCallback | None = None,
) -> Path:
    """Build the centuries ``first`` to ``last`` into the new directory ``destination``."""
    check_century(first)
    check_century(last)
    if last < first:
        raise ValueError(f"The last century ({last}) comes before the first ({first}).")
    check_cancelled(cancellation)
    writer = BuildWriter(
        destination, planet_sha256=ground.planet_sha256, seed=seed, resolved=resolved,
        parent=None, runtime=runtime_identity(HISTORY_SOURCES),
    )
    return _advance(writer, ground, scenario, step, Snapshot.empty(first - CENTURY_YEARS), last,
                    cancellation, progress, state_facts.OpenFacts())


def continue_from[S](
    parent: Path,
    year: int,
    ground: Ground,
    scenario: S,
    step: Step[S],
    last: int,
    *,
    resolved: bytes,
    seed: int,
    destination: Path,
    cancellation: CancellationToken | None = None,
    progress: ProgressCallback | None = None,
) -> Path:
    """A new build that copies the centuries of ``parent`` up to ``year``, checking
    every file, then steps from the snapshot of ``year`` to ``last``."""
    build = read_build(parent)
    record = build.century(year)
    if build.planet_sha256 != ground.planet_sha256:
        raise ValueError(f"The build at {build.path} belongs to another planet build.")
    if last < year:
        raise ValueError(f"The last century ({last}) comes before century {year}.")
    check_century(last)
    check_cancelled(cancellation)
    writer = BuildWriter(
        destination, planet_sha256=ground.planet_sha256, seed=seed, resolved=resolved,
        parent=Parent(build.build_sha256, record.year), runtime=runtime_identity(HISTORY_SOURCES),
    )
    held = state_facts.OpenFacts()
    for taken in build.centuries:
        if taken.year <= year:
            check_cancelled(cancellation)
            writer.copy_century(build, taken.year)
            held.apply(read_century(build, taken.year).facts)
    # The snapshot is handed over unbound, so that ``_advance`` can drop it.
    return _advance(writer, ground, scenario, step, writer.snapshot(year), last, cancellation,
                    progress, held)


# Building a scenario

RESOLVING = (faith.PLAN_STAGE,)
"""Stages that resolve a scenario before its centuries; the tables of trades have no rule
of their own (they are written out as they are)."""


@dataclass(frozen=True, eq=False)
class _Recorded:
    """A step whose centuries also record the algorithms that resolved the scenario."""

    step: Step[Scenario]
    algorithms: Mapping[str, str]

    def __call__(self, previous: Snapshot, ground: Ground, scenario: Scenario,
                 year: int) -> Century:
        made = self.step(previous, ground, scenario, year)
        clash = sorted(s for s, a in self.algorithms.items() if made.algorithms.get(s, a) != a)
        if clash:
            raise ValueError(f"The step of {year} records its own algorithms of {clash}.")
        return replace(made, algorithms={**made.algorithms, **self.algorithms})


def check_scenario(scenario: Scenario) -> None:
    """Refuse what the step does not do yet, naming why or the package that adds it.
    Authored events, overrides and entities are checked by ``authored.check``; what can be
    known only during the build stops the build when it is met."""
    check_overrides(scenario)
    authored.check(scenario)
    peoples = [(race, people) for race in scenario.races for people in race.peoples]
    if len(peoples) > 1:
        raise ValueError(f"The scenario has {len(peoples)} peoples; a build has one people "
                         "until LW-H2.")
    for people, traits in scenario.peoples.items():
        moved = sorted(name for name, value in traits.items() if value != 1.0)
        if moved:
            raise ValueError(f"{people} has the traits {moved} other than 1; a build applies "
                             "no traits until LW-H1.")
    for race in scenario.races:
        if race.habitat is not None or any(p.habitat is not None for p in race.peoples):
            raise ValueError(f"{race.id} sets a habitat; a build keeps the fitted one until "
                             "LW-H1.")
        if any(p.homelands for p in race.peoples):
            raise ValueError(f"{race.id} places homelands; a build finds its own until LW-H2.")
    span = scenario.span
    if span.population is not None or span.age is not None:
        raise ValueError("The scenario sets span.population or span.age; a build follows "
                         "neither until LW-B11 (world fullness).")


def resolved_scenario(scenario: Scenario) -> Scenario:
    """The scenario with its planned faiths and the tables of trades and notables in
    full: what a build writes and runs."""
    planned = faith.resolve(scenario, stage_seed(scenario.seed, faith.PLAN_STAGE))
    return trades.with_tables(planned)


def _last(scenario: Scenario, until: int | None) -> int:
    span = scenario.span
    if until is None:
        return span.last
    check_century(until)
    if not span.first <= until <= span.last:
        raise ValueError(f"Build until a century from {span.first} to {span.last}, not {until}.")
    return until


def _new(output: Path) -> None:
    """Refuse an output that exists before the world is made, not after."""
    if output.exists() or output.is_symlink():
        raise FileExistsError(f"History destination already exists: {output}")


def _world(ground: Ground, scenario: Scenario, progress: ProgressCallback | None) -> World:
    if progress is not None:
        progress(0.0, "Making the world")
    return World.of(ground, scenario)


def _ground(planet: Path, progress: ProgressCallback | None) -> Ground:
    if progress is not None:
        progress(0.0, "Reading the planet build")
    return read_ground(planet)


def build_history(
    scenario_file: Path,
    output: Path,
    *,
    until: int | None = None,
    cancellation: CancellationToken | None = None,
    progress: ProgressCallback | None = None,
) -> Path:
    """Build the history of ``scenario_file`` into the new directory ``output``, from
    ``span.first`` to ``until`` (by default ``span.last``).

    The resolved scenario is written into the build with its planet named from there,
    read back, and what is read is what the build runs, so a build from the resolved
    file gives the same files.
    """
    authored = read_scenario(scenario_file)
    check_scenario(authored)
    last = _last(authored, until)
    _new(output)
    target = output / SCENARIO
    resolved = encode_scenario(rebased(resolved_scenario(authored), scenario_file, target))
    scenario = scenario_from_bytes(resolved, str(target))
    if encode_scenario(scenario) != resolved:
        raise ValueError("The resolved scenario does not read back as it was written.")
    check_cancelled(cancellation)
    ground = _ground(planet_path(authored, scenario_file), progress)
    world = _world(ground, scenario, progress)
    check_areas(scenario, world.xyz, world.radius_km)
    check_cancelled(cancellation)
    step = _Recorded(steps.Step(world, cancellation), {faith.PLAN_STAGE: faith.PLAN_ALGORITHM})
    return run(ground, scenario, step, scenario.span.first, last, resolved=resolved,
               seed=scenario.seed, destination=output, cancellation=cancellation,
               progress=progress)


def continue_history(
    build: Path,
    year: int,
    output: Path,
    *,
    until: int | None = None,
    cancellation: CancellationToken | None = None,
    progress: ProgressCallback | None = None,
) -> Path:
    """A new build in ``output`` that takes the centuries of ``build`` up to ``year`` and
    steps on with the build's own resolved scenario to ``until`` (by default
    ``span.last``)."""
    parent = read_build(build)
    taken_by = parent.century(year).algorithms
    source = parent.path / SCENARIO
    taken = scenario_from_bytes(read_resolved(parent), str(source))
    check_scenario(taken)
    last = _last(taken, until)
    _new(output)
    resolved = encode_scenario(rebased(taken, source, output / SCENARIO))
    scenario = scenario_from_bytes(resolved, str(output / SCENARIO))
    check_cancelled(cancellation)
    ground = _ground(planet_path(taken, source), progress)
    if ground.planet_sha256 != parent.planet_sha256:
        raise ValueError(f"The build at {parent.path} belongs to another planet build than "
                         "the one its scenario names.")
    world = _world(ground, scenario, progress)
    check_areas(scenario, world.xyz, world.radius_km)
    check_cancelled(cancellation)
    step = _Recorded(steps.Step(world, cancellation),
                     {stage: taken_by[stage] for stage in RESOLVING if stage in taken_by})
    return continue_from(parent.path, year, ground, scenario, step, last, resolved=resolved,
                         seed=scenario.seed, destination=output, cancellation=cancellation,
                         progress=progress)
