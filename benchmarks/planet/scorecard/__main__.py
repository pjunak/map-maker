"""Score planet builds against Earth.

    python -m benchmarks.planet.scorecard BUILD [BUILD ...] [--earth DIR] [--json OUT]
        [--only GATE,...]

Exit status: 0 when every scored gate passes and no bound is broken; 1 when a gate fails
or an item accepted for now crosses its bound; 2 when an input is missing, a mesh is
refused, the reference file is inconsistent, or Earth's caches no longer give the
reference file's figures.
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

from benchmarks.planet.scorecard.earth import drift, earth_figures
from benchmarks.planet.scorecard.gates import evaluate, exit_status
from benchmarks.planet.scorecard.planet import build_figures, check_spacing
from benchmarks.planet.scorecard.reference import (
    REFERENCE,
    InputError,
    ReferenceFileError,
    load_reference,
)
from benchmarks.planet.scorecard.report import PACKAGE, build_record, build_table

OK, FAILED, BROKEN_INPUT = 0, 1, 2
DEFAULT_EARTH = Path("artifacts/earth")


def parse(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="python -m benchmarks.planet.scorecard",
                                     description="Score planet builds against Earth.")
    parser.add_argument("builds", nargs="+", type=Path, metavar="BUILD")
    parser.add_argument("--earth", type=Path, default=DEFAULT_EARTH,
                        help="folder holding Earth's caches (default %(default)s)")
    parser.add_argument("--json", type=Path, metavar="OUT", help="write the JSON record here")
    parser.add_argument("--only", metavar="GATE,...", help="score only these gate IDs")
    parser.add_argument("--reference", type=Path, default=REFERENCE, help=argparse.SUPPRESS)
    return parser.parse_args(argv)


def run(argv: list[str] | None = None) -> int:
    args = parse(argv)
    try:
        ref = load_reference(args.reference)
    except (ReferenceFileError, OSError) as problem:
        print(f"error: {problem}", file=sys.stderr)
        return BROKEN_INPUT
    gates = ref.gates
    if args.only:
        wanted = [g.strip() for g in args.only.split(",") if g.strip()]
        unknown = [g for g in wanted if g not in {gate.id for gate in ref.gates}]
        if unknown:
            print(f"error: unknown gate {', '.join(unknown)}", file=sys.stderr)
            return BROKEN_INPUT
        gates = [g for g in ref.gates if g.id in wanted]
    problems: list[str] = []
    for build in args.builds:
        try:
            check_spacing(build, ref)
        except InputError as problem:
            problems.append(str(problem))
    if problems:
        for problem in problems:
            print(f"error: {problem}", file=sys.stderr)
        return BROKEN_INPUT
    scored = [g for g in gates if g.scored]
    record: dict[str, object] = {
        "package": PACKAGE,
        "reference": {"path": str(args.reference),
                      "sha256": hashlib.sha256(args.reference.read_bytes()).hexdigest()},
        "earth_dir": str(args.earth),
    }
    if scored:
        try:
            earth = earth_figures(args.earth, ref, scored)
        except InputError as problem:
            print(f"error: {problem}", file=sys.stderr)
            return BROKEN_INPUT
        drifted = drift(earth, ref, scored)
        record["earth"] = {"figures": earth.figures, "continent_land_Mkm2":
                           earth.continent_land_Mkm2, "ocean_sea_Mkm2": earth.ocean_sea_Mkm2,
                           "spacing_km": earth.spacing_km, "caches": earth.caches,
                           "drift": drifted}
        if drifted:
            print("error: Earth's caches no longer give the reference file's figures:",
                  file=sys.stderr)
            for line in drifted:
                print(f"  {line}", file=sys.stderr)
            _write(args.json, record | {"exit_status": BROKEN_INPUT})
            return BROKEN_INPUT
        print(f"Earth: {len(scored)} gates recomputed from the caches in {args.earth}; "
              "every figure matches the reference file.")
    status = OK
    builds: list[dict[str, object]] = []
    for path in args.builds:
        try:
            result = build_figures(path, ref, scored)
        except InputError as problem:
            print(f"error: {problem}", file=sys.stderr)
            return BROKEN_INPUT
        outcomes = [
            evaluate(g, result.figures.get(g.id),
                     [lm.figures[g.id] for lm in result.landmasses] if g.land and g.scored
                     else [])
            for g in gates
        ]
        build_status = exit_status(outcomes)
        status = max(status, build_status)
        print()
        print(build_table(result, outcomes, ref))
        builds.append(build_record(result, outcomes, build_status))
    record["builds"] = builds
    record["exit_status"] = status
    _write(args.json, record)
    print()
    print(f"exit status {status}: " + ("every scored gate passes and no bound is broken"
                                      if status == OK else
                                      "a gate fails or a bound is broken"))
    return status


def _write(path: Path | None, record: dict[str, object]) -> None:
    if path is not None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(record, indent=1), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(run())
