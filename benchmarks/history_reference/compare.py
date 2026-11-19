"""Compare arrays of a ported stage, or of a second prototype run, with a prototype dump.

    python -m benchmarks.history_reference.compare self HISTORY_A HISTORY_B YEAR
    python -m benchmarks.history_reference.compare stage STAGE HISTORY YEAR
    python -m benchmarks.history_reference.compare century HISTORY YEAR
        [--draws prototype|product] [--potentials dump|product]

``self`` holds two prototype histories against each other at every boundary of a
dumped century. ``stage`` feeds the ported stage registered in ``cases`` every boundary
the prototype reached before that stage and compares what it returns with the arrays the
prototype had after it. ``century`` runs the product's whole century from the prototype's
carried state (``century.py``). All end with status 1 when anything differs.
"""

import argparse
import contextlib
import importlib
import sys
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

from benchmarks.history_reference.dumps import Arrays, Boundary, Dump, open_dump
from benchmarks.history_reference.stages import STAGES

StageRun = Callable[[Mapping[str, Boundary], Mapping[str, str], int], Mapping[str, NDArray[Any]]]


class Rule(Enum):
    """How two arrays of the same name are held against each other."""

    EXACT = "exact"  # the same shape and every value equal (NaN equals NaN)
    CLOSE = "close"  # the same shape and every value within the relative tolerance
    SAME_SET = "same set"  # the same values, in any order
    SKIP = "skip"  # not compared


@dataclass(frozen=True)
class Difference:
    """One array that does not agree."""

    name: str
    what: str


def _close(expected: NDArray[Any], got: NDArray[Any], tolerance: float) -> str | None:
    a = np.asarray(expected, dtype=np.float64)
    b = np.asarray(got, dtype=np.float64)
    both_nan = np.isnan(a) & np.isnan(b)
    scale = np.maximum(np.abs(a), np.abs(b))
    finite = scale[np.isfinite(scale)]
    floor = tolerance * float(finite.max()) if finite.size else 0.0
    error = np.abs(a - b)
    bad = ~both_nan & ~(error <= tolerance * scale + floor)
    count = int(np.count_nonzero(bad))
    if count == 0:
        return None
    relative = error[bad] / np.maximum(scale[bad], 1e-300)
    worst = float(np.nanmax(relative)) if np.isfinite(relative).any() else float("nan")
    return f"{count} of {a.size} values differ; largest relative error {worst:.3g}"


def compare_arrays(
    expected: Mapping[str, NDArray[Any]],
    got: Mapping[str, NDArray[Any]],
    rules: Mapping[str, Rule] | None = None,
    *,
    default: Rule = Rule.EXACT,
    tolerance: float = 1e-6,
) -> list[Difference]:
    """Every way in which ``got`` does not agree with ``expected``."""
    rules = rules or {}
    found: list[Difference] = []
    for name in sorted(expected):
        rule = rules.get(name, default)
        if rule is Rule.SKIP:
            continue
        if name not in got:
            found.append(Difference(name, "missing"))
            continue
        a, b = np.asarray(expected[name]), np.asarray(got[name])
        if rule is Rule.SAME_SET:
            first, second = np.unique(a), np.unique(b)
            if not np.array_equal(first, second):
                what = f"sets differ: {first.size} and {second.size} values"
                found.append(Difference(name, what))
            continue
        if a.shape != b.shape:
            found.append(Difference(name, f"shape {b.shape}, expected {a.shape}"))
            continue
        if rule is Rule.CLOSE:
            message = _close(a, b, tolerance)
            if message is not None:
                found.append(Difference(name, message))
            continue
        floats = a.dtype.kind in "fc" and b.dtype.kind in "fc"
        same = np.array_equal(a, b, equal_nan=True) if floats else np.array_equal(a, b)
        if not same:
            count = int(np.count_nonzero(a != b))
            found.append(Difference(name, f"{count} of {a.size} values differ"))
    for name in sorted(set(got) - set(expected)):
        if rules.get(name, default) is not Rule.SKIP:
            found.append(Difference(name, "not in the prototype's dump"))
    return found


def compare_self(first: Path, second: Path, year: int) -> list[Difference]:
    """Two prototype histories at every boundary of one dumped century."""
    a, b = open_dump(first, year), open_dump(second, year)
    found: list[Difference] = []
    for boundary in a.boundaries():
        if boundary not in b.boundaries():
            found.append(Difference(boundary, "boundary missing in the second history"))
            continue
        for difference in compare_arrays(a.boundary(boundary), b.boundary(boundary)):
            found.append(Difference(f"{boundary}.{difference.name}", difference.what))
    return found


def _earlier(dump: Dump, writes: str) -> dict[str, Boundary]:
    """Every boundary the prototype reached up to ``writes``, and the run's start.

    The stage's own boundary is handed too: a case may take from it what a stage not
    yet ported made (its lists, arrays it does not own), never an array it owns.
    """
    order = dump.boundaries()
    names = [name for name in order[: order.index(writes) + 1] if name != "start"]
    reads = {name: dump.boundary(name) for name in names}
    with contextlib.suppress(FileNotFoundError):
        reads["start"] = dump.boundary("start")
    return reads


def compare_stage(
    name: str, history: Path, year: int, run: StageRun | None = None
) -> list[Difference]:
    """A ported stage against the prototype's arrays after that stage.

    A case module may narrow what its stage owns with ``OWNS`` and list the sums of
    floats with ``CLOSE`` (both sets of array names); they replace the stage table's.
    """
    stage = STAGES[name]
    dump = open_dump(history, year)
    reads = _earlier(dump, stage.writes)
    owns: frozenset[str] | None = stage.owns
    close: frozenset[str] = stage.close
    if run is None:
        module = importlib.import_module(f"benchmarks.history_reference.cases.{name}")
        case: StageRun = module.run
        owns = getattr(module, "OWNS", owns)
        close = getattr(module, "CLOSE", close)
    else:
        case = run
    got = case(reads, dump.settings(), year)
    expected: Arrays = dump.boundary(stage.writes)
    found: list[Difference] = []
    if owns is not None:
        absent = sorted(owns - set(expected))
        found = [Difference(key, "owned, but not in the prototype's dump") for key in absent]
        expected = {key: expected[key] for key in sorted(owns) if key in expected}
    rules = {key: Rule.CLOSE for key in close}
    return found + compare_arrays(expected, got, rules, tolerance=stage.tolerance)


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compare with a dump of the prototype.")
    commands = parser.add_subparsers(dest="command", required=True)
    own = commands.add_parser("self", help="Two prototype histories against each other.")
    own.add_argument("first", type=Path)
    own.add_argument("second", type=Path)
    own.add_argument("year", type=int)
    stage = commands.add_parser("stage", help="A ported stage against the prototype.")
    stage.add_argument("stage", choices=sorted(STAGES))
    stage.add_argument("history", type=Path)
    stage.add_argument("year", type=int)
    whole = commands.add_parser("century", help="A whole century of the product.")
    whole.add_argument("history", type=Path)
    whole.add_argument("year", type=int)
    whole.add_argument("--draws", choices=("prototype", "product"), default="prototype",
                       help="each stage's prototype draws, or the product's (only runs)")
    whole.add_argument("--potentials", choices=("dump", "product"), default="dump",
                       help="the dump's potentials, or the product's own solve")
    options = parser.parse_args(arguments)
    if options.command == "century":
        from benchmarks.history_reference import century  # it imports the cases

        return century.main(options.history, options.year, options.draws, options.potentials)
    if options.command == "self":
        found = compare_self(options.first, options.second, options.year)
    else:
        found = compare_stage(options.stage, options.history, options.year)
    for difference in found:
        print(f"{difference.name}: {difference.what}")
    print("same" if not found else f"{len(found)} differences")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
