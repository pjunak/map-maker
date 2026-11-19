"""Build a history century by century, or continue a build from one of its centuries.

A century is one step, ``step(previous, ground, scenario, year)``, which returns the
snapshot at the century's end and the rows it caused (ADR-0161). Each century is
written before the next begins, and the next step reads the snapshot back as it is
stored, so a build continued from a century equals one that ran through. Cancellation
is checked between centuries; a cancelled or failed build has no manifest.

The scenario is passed to the step as it is; the build stores and hashes its resolved
document, ``resolved``. The master seed is recorded in the manifest.
"""

from collections.abc import Callable
from pathlib import Path

from map_maker.history.adapters.build_files import BuildWriter, Parent, read_build
from map_maker.history.domain.ground import Ground
from map_maker.history.domain.state import (
    CENTURY_YEARS,
    PLACE,
    Century,
    Snapshot,
    check_century,
)
from map_maker.terrain.adapters.build import runtime_identity
from map_maker.terrain.pipeline.control import (
    CancellationToken,
    ProgressCallback,
    check_cancelled,
)

type Step[S] = Callable[[Snapshot, Ground, S, int], Century]


def _advance[S](
    writer: BuildWriter,
    ground: Ground,
    scenario: S,
    step: Step[S],
    previous: Snapshot,
    last: int,
    cancellation: CancellationToken | None,
    progress: ProgressCallback | None,
) -> Path:
    """Step from ``previous`` to ``last``, then publish the build."""
    start, runtime = previous.year, writer.runtime
    while previous.year < last:
        check_cancelled(cancellation)
        year = previous.year + CENTURY_YEARS
        century = step(previous, ground, scenario, year)
        if century.snapshot.year != year:
            raise ValueError(
                f"The step of century {year} returned the snapshot of {century.snapshot.year}."
            )
        places = century.snapshot.table(PLACE).rows
        if places not in (0, ground.size):
            raise ValueError(f"The place table has {places} rows for {ground.size} mesh nodes.")
        writer.write_century(century)
        previous = writer.snapshot(year)
        if progress is not None:
            progress((year - start) / (last - start), f"Century {year}")

    def check() -> None:
        check_cancelled(cancellation)
        if runtime_identity() != runtime:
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
        parent=None, runtime=runtime_identity(),
    )
    previous = Snapshot.empty(first - CENTURY_YEARS)
    return _advance(writer, ground, scenario, step, previous, last, cancellation, progress)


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
        parent=Parent(build.build_sha256, record.year), runtime=runtime_identity(),
    )
    for taken in build.centuries:
        if taken.year <= year:
            check_cancelled(cancellation)
            writer.copy_century(build, taken.year)
    previous = writer.snapshot(year)
    return _advance(writer, ground, scenario, step, previous, last, cancellation, progress)
