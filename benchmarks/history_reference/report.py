"""The figures report: two sources built on the same seeds, side by side (LW-R10).

    python -m benchmarks.history_reference.report sources OLD NEW --output DIR
           [--files PATH...] [--remove PATH...] [--scenario FILE] [--seeds 3] [--until YEAR]
    python -m benchmarks.history_reference.report seeded SCENARIO [--seeds 3]
    python -m benchmarks.history_reference.report measure BUILD --output FILE.json
    python -m benchmarks.history_reference.report compare --old X... --new X... --output FILE.md

``sources`` copies two commits (``.`` is HEAD with ``--files`` copied over it from the
checkout and ``--remove`` deleted) into ``DIR/old`` and ``DIR/new``, builds the scenario
(``REFERENCE_SCENARIO`` by default) on its seed and the next ones with each copy, one
build at a time through ``tools/heavy.py``, has each copy measure its own builds and
writes ``DIR/report.md`` and ``DIR/report.json``. Builds are kept under ``BUILDS`` by
source fingerprint, so the old side of the next report is usually built already.
``seeded`` writes a scenario's seeded files, ``measure`` one build's values, and
``compare`` pairs measures or builds by order and writes the report.

The report fails nothing by number. The command ends with status 1 when a pair is
refused (two seeds, two planets, two spans or one folder twice), when a build ran another
source than its copy, or when a pair of one source and one scenario has a file that
differs: a repeat that failed (in ``sources``, where both sides read one seeded file, a
pair of one source whose resolved scenarios differ fails too). The docstring of each
part, and the package in ``docs/strategy/living-world/work/r-rework.md`` ("LW-R10"), say
what each column holds.

``sources`` starts its builds through ``tools/heavy.py`` itself, so it is not started
through the guard. It holds ``LOCK`` for its whole run, removes only folders it made, and
removes nothing when the command does not end with status 0.
"""

import argparse
import contextlib
import functools
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tarfile
import time
from collections.abc import Callable, Generator, Mapping, Sequence
from dataclasses import asdict, dataclass
from hashlib import sha256
from pathlib import Path, PureWindowsPath
from typing import Any, cast

import numpy as np

from benchmarks.history_reference import figures, rows
from map_maker.history.adapters.build_files import MANIFEST, read_build, read_resolved
from map_maker.history.adapters.scenario_files import (
    planet_path,
    relative_planet,
    scenario_from_bytes,
)
from map_maker.history.application.build import HISTORY_SOURCES
from map_maker.terrain.adapters.available_memory import available_memory_bytes
from map_maker.terrain.adapters.build_identity import (
    canonical_json,
    file_sha256,
    runtime_identity,
    source_sha256,
)

if sys.platform == "win32":
    import msvcrt
else:
    import fcntl

REFERENCE_SCENARIO = Path(
    "artifacts/research-notes/living-world-port/b9c/reference.scenario.json")
FOLDER = Path("artifacts/history-figures")
BUILDS = FOLDER / "builds"  # <fingerprint>/<span>/seed-N, its measure in seed-N.json
SCENARIOS = FOLDER / "scenarios"  # <scenario>/seed-N.scenario.json
LAST_REPORT = FOLDER / "last-report.json"  # the two fingerprints of the last report
LOCK = FOLDER / "sources.lock"  # held by the one ``sources`` that runs; names it
LOCK_AT = 2**20  # the byte locked, past the holder's line, which others still read
MARKER = ".report-copy"  # in DIR/old and DIR/new: a copy this command made
FINGERPRINT = re.compile(r"[0-9a-f]{64}")
HEAVY = Path("tools/heavy.py")
GUARD_BUSY, TIMED_OUT = 75, 124  # statuses of tools/heavy.py
HARNESS = Path("benchmarks/history_reference")  # in a copy of a source
WRITING_S = 600  # a folder without a manifest written to this recently may be a build
FAILED_REPEAT = ".failed-repeat"  # in an ``again`` folder whose repeat failed
# Left out when a kept build's runtime is compared with this run's: the checkout's
# version, not the copy's; the source fingerprint covers the source.
REUSE_ASIDE = frozenset({"map_maker_version"})
MEASURE_FORMAT = 2  # raised when the keys of a measure change
SEEDS = 3
SHORT = 12  # hex digits that name a fingerprint or a scenario
MEMORY_MB = 8000  # available before a build starts
MEASURE_MINUTES = 15
WHOLE = (100, 3000)  # the span the constants in ``figures.FIGURES`` are of
DIFFERENCE = math.sqrt(2.0 / 3.0)  # the error of a difference of two means of three

# The two measures of the record (``rows.py``): key, label and decimals of each value.
RECORD: tuple[tuple[str, str, tuple[int, ...]], ...] = (
    ("sacks", "Sacks", (0,)),
    ("sacked_once", "Towns sacked once, %", (1,)),
    ("sack_years", "Years between sacks of one town (10th; 50th; 90th)", (0, 0, 0)),
    ("sacks_within_century", "Sacks within a century of the town's last, %", (1,)),
    ("dated_years", "Dated rows in a century's first year; last year; busiest year, %",
     (1, 1, 1)),
    ("century_rows", "Rows at the precision of a century, %", (1,)),
)


class ReportError(ValueError):
    """A report that cannot be made; the command ends with status 1."""


class PairRefused(ReportError):
    """Two measures that are not of one seed, one planet and one span."""


# Sources


def _archive(commit: str) -> bytes:
    """A tar of ``src`` and ``benchmarks`` at ``commit`` of the checkout."""
    done = subprocess.run(["git", "archive", "--format=tar", commit, "src", "benchmarks"],
                          capture_output=True, check=False)
    if done.returncode != 0:
        raise ReportError(f"git archive {commit} failed: {done.stderr.decode(errors='replace')}")
    return done.stdout


def _inside(name: str, folder: Path) -> Path:
    """``name`` in ``folder``; refused with a drive, a root or a ``..`` part, or when it
    resolves outside ``folder``."""
    path = PureWindowsPath(name)
    if path.drive or path.root or ".." in path.parts or not path.parts:
        raise ReportError(f"{name} is not a path inside the repository.")
    target = folder / path.as_posix()
    if not target.resolve().is_relative_to(folder.resolve()):
        raise ReportError(f"{name} lies outside the copy {folder}.")
    return target


def _names(files: Sequence[str], removed: Sequence[str], folder: Path) -> None:
    """Refuse a path of ``--files`` or ``--remove`` before any file is touched."""
    for name in (*files, *removed):
        _inside(name, folder)
    for name in files:
        if not Path(name).is_file():
            raise ReportError(f"{name} given to --files is not a file of the checkout.")


def _clearable(folder: Path) -> None:
    """Refuse a ``folder`` that exists and was not made by ``copy_source``."""
    if folder.exists() and not (folder / MARKER).is_file():
        raise ReportError(f"{folder} exists and is no copy this command made (it has no "
                          f"{MARKER}); move it away or give another --output.")


def copy_source(commit: str, files: Sequence[str], removed: Sequence[str], folder: Path) -> str:
    """Copy ``src`` and ``benchmarks`` of ``commit`` into the new ``folder`` and give the
    copy's fingerprint. ``.`` is HEAD with ``files`` copied over it from the checkout and
    ``removed`` deleted from it. A ``folder`` that exists is made again only when it holds
    the ``MARKER`` this function writes."""
    if commit != "." and (files or removed):
        raise ReportError(f"--files and --remove apply to '.', not to {commit}.")
    _names(files, removed, folder)
    _clearable(folder)
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    (folder / MARKER).write_text(f"A copy of {commit} made by report sources.\n",
                                 encoding="utf-8")
    with tarfile.open(fileobj=io.BytesIO(_archive("HEAD" if commit == "." else commit))) as tar:
        tar.extractall(folder, filter="data")
    for name in files:
        target = _inside(name, folder)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(name, target)
    for name in removed:
        target = _inside(name, folder)
        if target.is_dir():
            shutil.rmtree(target)
        elif target.exists():
            target.unlink()
        else:
            raise ReportError(f"{name} given to --remove is not in the copy of HEAD.")
    return source_sha256(folder / "src" / "map_maker", HISTORY_SOURCES)


def harness_sha256(folder: Path) -> str:
    """One hash of the ``*.py`` files of the harness ``folder``: the fingerprint of a
    build does not cover the harness that measures it."""
    hashes = {path.relative_to(folder).as_posix(): file_sha256(path)
              for path in sorted(folder.rglob("*.py"))}
    return sha256(canonical_json(hashes)).hexdigest()


def scenario_key(scenario: Path) -> str:
    """The name of a scenario's folder of seeded files: its sha256, shortened."""
    return sha256(scenario.read_bytes()).hexdigest()[:SHORT]


def seeded(scenario: Path, seed: int, folder: Path) -> Path:
    """The scenario's JSON with ``seed`` set and ``planet`` made relative to ``folder``,
    nothing else changed, written once to ``folder/seed-N.scenario.json``."""
    raw = scenario.read_bytes()
    document = cast(dict[str, Any], json.loads(raw))
    document["seed"] = seed
    planet = planet_path(scenario_from_bytes(raw, str(scenario)), scenario)
    document["planet"] = relative_planet(planet, folder)
    data = (json.dumps(document, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    path = folder / f"seed-{seed}.scenario.json"
    if path.exists():
        if path.read_bytes() != data:
            raise ReportError(f"{path} is not the seeded file of {scenario}; remove it.")
        return path
    folder.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as out:
        out.write(data)
    return path


def _seeds(scenario: Path, count: int) -> list[int]:
    first = scenario_from_bytes(scenario.read_bytes(), str(scenario)).seed
    return [first + k for k in range(count)]


# Measures


def _plain(value: Any) -> Any:
    """``value`` for JSON: ``None`` for NaN, lists for tuples."""
    if isinstance(value, float):
        return None if math.isnan(value) else value
    if isinstance(value, (tuple, list)):
        return [_plain(v) for v in cast(Sequence[Any], value)]
    if isinstance(value, dict):
        return {k: _plain(v) for k, v in cast(dict[str, Any], value).items()}
    return value


def measure(build: Path) -> dict[str, Any]:
    """One build's values: the figures by key and the two measures of the record over
    the years the figures read, with the manifest's seed, planet, scenario, source
    fingerprint, the rest of its runtime and every century's files and algorithm
    identifiers."""
    made = read_build(build)
    years = [record.year for record in made.centuries]
    window = years[-figures.WINDOW:]
    view = figures.read(made.path, figures.PLANET)
    values: dict[str, Any] = {f.measure.__name__: f.measure(view) for f in figures.FIGURES}
    del view
    sacks = rows.sacks(made, window[0], window[-1])
    dated = rows.dated(made, window[0], window[-1])
    values |= {
        "sacks": (float(sacks.sacks),),
        "sacked_once": (sacks.once,),
        "sack_years": sacks.years,
        "sacks_within_century": (sacks.within,),
        "dated_years": (dated.first, dated.last, dated.busiest),
        "century_rows": (dated.century,),
    }
    resolved = cast(dict[str, Any], json.loads(read_resolved(made)))
    resolved.pop("planet", None)  # a build names its planet from its own folder
    return cast(dict[str, Any], _plain({
        "format": MEASURE_FORMAT,
        "harness_sha256": harness_sha256(Path(__file__).parent),
        "build": made.path.as_posix(),
        "seed": made.seed,
        "planet_sha256": made.planet_sha256,
        "scenario_sha256": made.scenario.sha256,
        "scenario_without_planet_sha256": sha256(canonical_json(resolved)).hexdigest(),
        "package_source_sha256": made.runtime.get("package_source_sha256"),
        "runtime": _environment(made.runtime),
        "centuries": [{"year": record.year, "algorithms": dict(record.algorithms),
                       "files": {name: f.sha256 for name, f in record.files.items()}}
                      for record in made.centuries],
        "values": values,
        "sacks": asdict(sacks),
        "dated": asdict(dated),
    }))


def _environment(runtime: Mapping[str, object]) -> dict[str, object]:
    """A manifest's ``runtime`` apart from the source fingerprint."""
    return {key: value for key, value in runtime.items() if key != "package_source_sha256"}


def _runtime_differs(a: Mapping[str, object], b: Mapping[str, object],
                     aside: frozenset[str] = frozenset()) -> list[str]:
    """The keys of two runtimes, the source fingerprint and ``aside`` left out, whose
    values differ."""
    keys = (a.keys() | b.keys()) - {"package_source_sha256", *aside}
    return sorted(key for key in keys if a.get(key) != b.get(key))


def _load(path: Path) -> dict[str, Any]:
    """A measure file, or the measure of a build (a folder with a manifest, or it)."""
    if path.name == MANIFEST or (path / MANIFEST).is_file():
        return measure(path)
    return cast(dict[str, Any], json.loads(path.read_text(encoding="utf-8")))


def _place(path: Path) -> Path:
    """The folder or file ``path`` names, its manifest standing for its build."""
    return (path.parent if path.name == MANIFEST else path).resolve()


# Pairs


@dataclass(frozen=True)
class Pair:
    """Two measures of one seed: the Files row of the report."""

    old: Mapping[str, Any]
    new: Mapping[str, Any]
    scenario_same: bool  # one resolved scenario, the planet's path from the build aside
    differs: tuple[int, str] | None  # the first century with a file that differs, the file
    algorithms: tuple[str, ...]  # identifiers that differ, as "stage: old → new"
    runtime: tuple[str, ...] | None  # runtime keys that differ; None when one has none
    seeded: bool = False  # both sides read one seeded file (``sources``)

    @property
    def seed(self) -> int:
        return int(self.old["seed"])

    @property
    def failure(self) -> str | None:
        """Why a pair of one source is a repeat that failed; None when it is none. With
        one source the two builds must be the same; with one seeded file, so must their
        resolved scenarios. Of two scenarios given by hand, ``differs`` is a change."""
        source = self.old.get("package_source_sha256")
        if source is None or source != self.new.get("package_source_sha256"):
            return None
        if not self.scenario_same:
            return "the resolved scenarios differ" if self.seeded else None
        if self.differs is not None:
            return f"differs from century {self.differs[0]} in {self.differs[1]}"
        return None

    @property
    def failed(self) -> bool:
        return self.failure is not None


def _years(measured: Mapping[str, Any]) -> list[int]:
    return [int(c["year"]) for c in measured["centuries"]]


def pair(old: Mapping[str, Any], new: Mapping[str, Any], seeded: bool = False) -> Pair:
    """The Files row of two measures; refused unless they have one seed, one planet and
    the same century years. ``seeded``: both builds read one seeded file."""
    names = f"{old.get('build')} and {new.get('build')}"
    if old["seed"] != new["seed"]:
        raise PairRefused(f"{names} have two seeds ({old['seed']}, {new['seed']}).")
    if old["planet_sha256"] != new["planet_sha256"]:
        raise PairRefused(f"{names} stand on two planets.")
    if _years(old) != _years(new):
        raise PairRefused(f"{names} have other centuries ({_years(old)[0]} to "
                          f"{_years(old)[-1]}, {_years(new)[0]} to {_years(new)[-1]}).")
    differs: tuple[int, str] | None = None
    algorithms: list[str] = []
    for before, after in zip(old["centuries"], new["centuries"], strict=True):
        files = cast(dict[str, str], before["files"]), cast(dict[str, str], after["files"])
        for name in sorted(files[0].keys() | files[1].keys()):
            if differs is None and files[0].get(name) != files[1].get(name):
                differs = (int(before["year"]), name)
        stages = cast(dict[str, str], before["algorithms"]), \
            cast(dict[str, str], after["algorithms"])
        for stage in sorted(stages[0].keys() | stages[1].keys()):
            a, b = stages[0].get(stage, "none"), stages[1].get(stage, "none")
            line = f"{stage}: {a} → {b}"
            if a != b and line not in algorithms:
                algorithms.append(line)
    same = old.get("scenario_without_planet_sha256") == new.get("scenario_without_planet_sha256")
    a, b = old.get("runtime"), new.get("runtime")
    runtime = tuple(_runtime_differs(cast(dict[str, object], a), cast(dict[str, object], b))) \
        if isinstance(a, dict) and isinstance(b, dict) else None
    return Pair(old, new, same, differs, tuple(algorithms), runtime, seeded)


# The report


@dataclass(frozen=True)
class _Line:
    key: str
    label: str
    digits: tuple[int, ...]
    earth: tuple[float, ...] | None
    references: str
    spread: tuple[float, ...] | None


_LINES = tuple(
    [_Line(f.measure.__name__, f.label, f.digits, f.earth, figures.references(f), f.spread)
     for f in figures.FIGURES]
    + [_Line(key, label, digits, None, "", None) for key, label, digits in RECORD])


def _values(measured: Mapping[str, Any], line: _Line) -> tuple[float, ...]:
    """The values of ``line`` in a measure; NaN where it has none of that width."""
    found = cast(dict[str, Any], measured.get("values", {})).get(line.key)
    if not isinstance(found, list) or len(cast(list[Any], found)) != len(line.digits):
        return (math.nan,) * len(line.digits)
    return tuple(math.nan if v is None else float(v) for v in cast(list[Any], found))


def _number(value: float, digits: int, sign: bool = False) -> str:
    if math.isnan(value):
        return "n/a"
    return f"{value:+.{digits}f}" if sign else f"{value:.{digits}f}"


def _whole(pairs: Sequence[Pair]) -> bool:
    return all((_years(p.old)[0], _years(p.old)[-1]) == WHOLE for p in pairs)


def _figure_rows(pairs: Sequence[Pair]) -> list[list[str]]:
    keys = {key for p in pairs for side in (p.old, p.new)
            for key in cast(dict[str, Any], side.get("values", {}))}
    known = {line.key for line in _LINES}
    lines = list(_LINES)
    for key in sorted(keys - known):  # a key of another format
        width = max(len(cast(list[Any], side["values"][key])) for p in pairs
                    for side in (p.old, p.new) if key in side.get("values", {}))
        lines.append(_Line(key, key, (3,) * width, None, "", None))
    whole = _whole(pairs)
    table: list[list[str]] = []
    for line in lines:
        old = np.array([_values(p.old, line) for p in pairs])
        new = np.array([_values(p.new, line) for p in pairs])
        change = new - old  # NaN where either side cannot be measured
        mean_change = change.mean(axis=0)
        by_seed = "; ".join(", ".join(_number(float(v), d, True) for v in change[:, j])
                            for j, d in enumerate(line.digits))
        shift = ""
        if line.spread is not None and whole:
            shift = "; ".join(_number(float(c) / (s * DIFFERENCE), 1, True)
                              for c, s in zip(mean_change, line.spread, strict=True))
        table.append([line.label, _joined(line.earth, line.digits) if line.earth else "",
                      line.references, _joined(old.mean(axis=0), line.digits),
                      _joined(new.mean(axis=0), line.digits),
                      _joined(mean_change, line.digits, True), by_seed, shift])
    return table


def _joined(values: Sequence[float] | np.ndarray, digits: Sequence[int],
            sign: bool = False) -> str:
    return "; ".join(_number(float(v), d, sign) for v, d in zip(values, digits, strict=True))


def _busiest(pairs: Sequence[Pair], side: str) -> str:
    """The busiest year of the century in the mean shares of dated rows over the seeds."""
    shares = np.array([[math.nan if v is None else float(v)
                        for v in cast(list[Any], getattr(p, side)["dated"]["shares"])]
                       for p in pairs])
    mean = shares.mean(axis=0)
    if np.isnan(mean).all():
        return "n/a"
    year = int(np.nanargmax(mean))
    return f"year {year + 1} with {mean[year]:.1f} %"


def _table(header: Sequence[str], body: Sequence[Sequence[str]]) -> list[str]:
    return ["| " + " | ".join(header) + " |", "|" + "---|" * len(header),
            *("| " + " | ".join(row) + " |" for row in body)]


def _short(value: object) -> str:
    return value[:SHORT] if isinstance(value, str) else "n/a"


def _new(path: Path) -> None:
    """Refuse a report whose Markdown or JSON file exists."""
    for made in (path, path.with_suffix(".json")):
        if made.exists():
            raise ReportError(f"{made} exists; give another report.")


def _runtime_cell(p: Pair) -> str:
    if p.runtime is None:
        return "n/a"
    return ", ".join(p.runtime) or "same"


def write(pairs: Sequence[Pair], path: Path, head: Sequence[str] = ()) -> None:
    """Write the report of ``pairs`` to the new files ``path`` (Markdown) and ``path``
    with the suffix ``.json``; refused before writing when either exists."""
    _new(path)
    formats = [sorted({int(getattr(p, side)["format"]) for p in pairs}) for side in ("old", "new")]
    files = [[str(p.seed), f"{_short(p.old.get('package_source_sha256'))}; "
              f"{_short(p.new.get('package_source_sha256'))}",
              "same" if p.scenario_same else "differs",
              "none" if p.differs is None else f"{p.differs[0]}, {p.differs[1]}",
              "; ".join(p.algorithms) or "none", _runtime_cell(p)] for p in pairs]
    text = ["# Figures report", "", *(f"- {line}" for line in head),
            f"- Measure formats: old {', '.join(map(str, formats[0]))}; "
            f"new {', '.join(map(str, formats[1]))}", "", "## Files", "",
            *_table(("Seed", "Old; new source", "Scenario", "First century that differs",
                     "Algorithms", "Runtime"), files),
            "", "## Figures", "",
            *_table(("Figure", "Earth", "References", "Old", "New",
                     "New − old", "By seed", "Shift"), _figure_rows(pairs)),  # noqa: RUF001
            "", f"Dated rows, busiest year of the century, mean over the seeds: old "
            f"{_busiest(pairs, 'old')}; new {_busiest(pairs, 'new')}."]
    for p in pairs:
        if p.failure is not None:
            text += ["", f"A repeat that failed: seed {p.seed}, one source and one "
                     f"{'seeded file' if p.seeded else 'scenario'}, {p.failure}."]
    report = {"head": list(head), "formats": {"old": formats[0], "new": formats[1]},
              "pairs": [{"seed": p.seed, "scenario": "same" if p.scenario_same else "differs",
                         "differs": None if p.differs is None else {
                             "century": p.differs[0], "file": p.differs[1]},
                         "algorithms": list(p.algorithms),
                         "runtime": None if p.runtime is None else list(p.runtime),
                         "failed": p.failed, "failure": p.failure,
                         "old": p.old, "new": p.new} for p in pairs]}
    with path.open("x", encoding="utf-8", newline="\n") as out:
        out.write("\n".join(text) + "\n")
    with path.with_suffix(".json").open("x", encoding="utf-8") as out:
        json.dump(report, out, indent=1, ensure_ascii=False)


# Builds of a source


def _run(command: Sequence[str], env: Mapping[str, str]) -> int:
    """Run a command to its end; its output goes to this one's."""
    return subprocess.run(list(command), env=dict(env), check=False).returncode


def _env(*paths: Path) -> dict[str, str]:
    """This environment with ``PYTHONPATH`` the given folders (absolute, ``C:/...``) and
    the current folder kept off the import path."""
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join(p.absolute().as_posix() for p in paths)
    env["PYTHONSAFEPATH"] = "1"
    return env


def _guarded(timeout: int, *command: str) -> list[str]:
    return [sys.executable, str(HEAVY), "--timeout", str(timeout), "--", sys.executable,
            *command]


def _manifest(build: Path) -> dict[str, Any]:
    """A build's manifest, read without the build reader, which refuses builds of another
    format."""
    return cast(dict[str, Any], json.loads((build / MANIFEST).read_text(encoding="utf-8")))


def _fingerprint(build: Path) -> object:
    """The source fingerprint a build's manifest names."""
    return cast(dict[str, Any], _manifest(build).get("runtime", {})).get("package_source_sha256")


def _runtime_now() -> dict[str, object]:
    """The runtime a history build made now writes, apart from its source fingerprint."""
    return _environment(runtime_identity(HISTORY_SOURCES))


def _ended(status: int, what: str, folder: Path, minutes: int) -> None:
    """Refuse to go on after a guarded run that did not end with status 0."""
    if status == GUARD_BUSY:
        raise ReportError(f"{what} {folder}: the guard gave up waiting; run the command "
                          "again to go on. The builds made so far are kept.")
    if status == TIMED_OUT:
        raise ReportError(f"{what} {folder}: its time ran out ({minutes} minutes). The "
                          "builds made so far are kept.")
    if status != 0:
        raise ReportError(f"{what} {folder} ended with status {status}.")


def _replace(path: Path, text: str) -> None:
    """Write ``path`` whole or not at all: a temporary file, then ``os.replace``."""
    part = path.with_name(path.name + ".part")
    part.write_text(text, encoding="utf-8")
    os.replace(part, path)


def _readable(path: Path) -> dict[str, Any] | None:
    """A JSON object from ``path``; None when it cannot be read as one."""
    try:
        found = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return cast(dict[str, Any], found) if isinstance(found, dict) else None


def _newest(folder: Path) -> float:
    """The time the newest file in ``folder``, or the folder itself, was written."""
    return max((p.stat().st_mtime for p in folder.rglob("*")), default=folder.stat().st_mtime)


def _drop(measured: Path) -> None:
    """Remove a measure and its temporary file: they are of a build that is removed."""
    measured.unlink(missing_ok=True)
    measured.with_name(measured.name + ".part").unlink(missing_ok=True)


@dataclass(frozen=True)
class _Copy:
    commit: str
    folder: Path
    source: str  # the fingerprint
    harness: str


def _made(copy: _Copy, scenario: Path, build: Path, until: int, minutes: int,
          runtime: Callable[[], Mapping[str, object]]) -> Path:
    """The measure of ``build``, built and measured by ``copy`` unless it is kept. A kept
    build is reused when its manifest's runtime, the source fingerprint aside, is
    ``runtime()``."""
    measured = build.parent / f"{build.name}.json"
    if build.exists() and not (build / MANIFEST).is_file():
        age = time.time() - _newest(build)
        if age < WRITING_S:
            raise ReportError(f"{build} has no manifest and was written {age / 60:.0f} "
                              "minutes ago: a build may still be writing it. Run the command "
                              "again later.")
        print(f"Removing {build}: it has no manifest, so it was never finished.", flush=True)
        _drop(measured)
        shutil.rmtree(build)
    if build.exists():
        kept = cast(Mapping[str, object], _manifest(build).get("runtime", {}))
        differ = _runtime_differs(_environment(kept), runtime(), REUSE_ASIDE)
        if differ:
            print(f"Building {build} again: its runtime differs in {', '.join(differ)}.",
                  flush=True)
            _drop(measured)
            shutil.rmtree(build)
    if not build.exists():
        _drop(measured)
        available = available_memory_bytes()
        if available is not None and available < MEMORY_MB * 2**20:
            raise ReportError(f"{available / 2**20:.0f} MB available; a build needs "
                              f"{MEMORY_MB} MB. The builds made so far are kept.")
        print(f"Building {build} ({copy.commit})", flush=True)
        status = _run(_guarded(minutes, "-m", "map_maker", "history", "build",
                               str(scenario.absolute()), "--output", str(build.absolute()),
                               "--until", str(until)), _env(copy.folder / "src"))
        _ended(status, "The build of", build, minutes)
        if not (build / MANIFEST).is_file():
            raise ReportError(f"The build of {build} wrote no manifest.")
    ran = _fingerprint(build)
    if ran != copy.source:
        raise ReportError(f"The build at {build} ran source {ran}, not its copy's "
                          f"{copy.source} ({copy.commit}).")
    if measured.exists():
        kept_measure = _readable(measured)
        if kept_measure is None:
            print(f"Measuring {build} again: its measure cannot be read.", flush=True)
            measured.unlink()
        elif kept_measure.get("harness_sha256") != copy.harness:
            print(f"Measuring {build} again: its measure is of another harness.", flush=True)
            measured.unlink()
    if not measured.exists():
        part = measured.with_name(measured.name + ".part")
        part.unlink(missing_ok=True)
        status = _run(_guarded(MEASURE_MINUTES, "-m", "benchmarks.history_reference.report",
                               "measure", str(build.absolute()), "--output",
                               str(part.absolute())),
                      _env(copy.folder, copy.folder / "src"))
        _ended(status, "The measure of", build, MEASURE_MINUTES)
        if not part.is_file():
            raise ReportError(f"The measure of {build} wrote no file.")
        os.replace(part, measured)
    return measured


def _size(path: Path) -> float:
    files = [path] if path.is_file() else [p for p in path.rglob("*") if p.is_file()]
    return sum(p.stat().st_size for p in files) / 2**30


def _last_report() -> tuple[str, str] | None:
    """The two fingerprints ``LAST_REPORT`` names; None, said in one line, when it is
    missing, cannot be read or is of another shape."""
    found = _readable(LAST_REPORT) if LAST_REPORT.is_file() else None
    sides = None if found is None else (found.get("old"), found.get("new"))
    if sides is None or not all(isinstance(s, str) and FINGERPRINT.fullmatch(s)
                                for s in sides):
        what = "is missing" if not LAST_REPORT.exists() else \
            "does not name two fingerprints of 64 hex digits"
        print(f"{LAST_REPORT.as_posix()} {what}; no builds of a last report removed.")
        return None
    return str(sides[0]), str(sides[1])


def _keep(old: str, new: str, span: str) -> None:
    """After a report of status 0: remove the builds of the last report's sources that
    are not this one's, and this one's ``again`` builds; name this one's sources as the
    last report's."""
    own = {old[:SHORT], new[:SHORT]}
    last = _last_report()
    for source in last or ():
        folder = BUILDS / source[:SHORT]
        if source[:SHORT] not in own and folder.is_dir():
            shutil.rmtree(folder)
    again = BUILDS / old[:SHORT] / span / "again"
    if old == new and again.is_dir():
        shutil.rmtree(again)
    LAST_REPORT.parent.mkdir(parents=True, exist_ok=True)
    _replace(LAST_REPORT, json.dumps({"old": old, "new": new}, indent=1) + "\n")


def _left(old: str, new: str, span: str) -> list[str]:
    """Every ``<fingerprint>/<span>`` folder of ``BUILDS`` that is not of this report,
    and an ``again`` left in this report's, each with its size."""
    own = {BUILDS / old[:SHORT] / span, BUILDS / new[:SHORT] / span}
    found: list[Path] = []
    for source in sorted(BUILDS.iterdir()) if BUILDS.is_dir() else ():
        spans = sorted(p for p in source.iterdir() if p.is_dir()) if source.is_dir() else []
        if not spans:
            found.append(source)
        for folder in spans:
            if folder not in own:
                found.append(folder)
            elif (folder / "again").is_dir():
                found.append(folder / "again")
    return [f"{p.as_posix()} ({_size(p):.1f} GiB)" for p in found]


@contextlib.contextmanager
def locked(path: Path, holder: str) -> Generator[None]:
    """Hold ``path`` while the block runs, its first line naming ``holder``; refused,
    naming the holder, while another holds it. The system lets go of a lock when its
    process ends, so the lock of a process that is gone is taken over."""
    path.parent.mkdir(parents=True, exist_ok=True)
    handle = os.open(path, os.O_RDWR | os.O_CREAT)
    try:
        if not _lock(handle, True):
            os.lseek(handle, 0, os.SEEK_SET)
            named = os.read(handle, 4096).decode("utf-8", errors="replace").strip()
            raise ReportError(f"Another sources run holds {path.as_posix()}: "
                              f"{named or 'unknown'}.")
        try:
            os.ftruncate(handle, 0)
            os.lseek(handle, 0, os.SEEK_SET)
            os.write(handle, (holder + "\n").encode("utf-8"))
            yield
        finally:
            _lock(handle, False)
    finally:
        os.close(handle)


def _lock(handle: int, take: bool) -> bool:
    """Take or let go of the lock on the open file ``handle``; False when another holds
    it. The lock is the file's, per open handle, as one process's two handles see it."""
    if sys.platform == "win32":
        os.lseek(handle, LOCK_AT, os.SEEK_SET)
        try:
            msvcrt.locking(handle, msvcrt.LK_NBLCK if take else msvcrt.LK_UNLCK, 1)
        except OSError:
            return False
        return True
    try:
        fcntl.flock(handle, (fcntl.LOCK_EX | fcntl.LOCK_NB) if take else fcntl.LOCK_UN)
    except OSError:
        return False
    return True


def sources(old: str, new: str, output: Path, *, files: Sequence[str] = (),
            removed: Sequence[str] = (), scenario: Path = REFERENCE_SCENARIO,
            seeds: int = SEEDS, until: int | None = None, command: str = "") -> int:
    """Build ``scenario`` on ``seeds`` seeds at the sources ``old`` and ``new`` and write
    the report into ``output``; the status of the command. Refused before anything is
    touched when the report exists, a path of ``files`` or ``removed`` is not inside the
    repository, neither side is ``.`` while they are given, ``output/old`` or
    ``output/new`` is no copy this command made, or another ``sources`` runs."""
    if (files or removed) and "." not in (old, new):
        raise ReportError("--files and --remove apply to '.', and neither side is '.'.")
    _new(output / "report.md")
    if seeds < 1:
        raise ReportError("Give at least one seed.")
    for side, commit in (("old", old), ("new", new)):
        if commit == ".":
            _names(files, removed, output / side)
        _clearable(output / side)
    holder = f"process {os.getpid()} since {time.strftime('%Y-%m-%d %H:%M:%S')}: " \
        f"{command or 'report sources'}"
    with locked(LOCK, holder):
        return _sources(old, new, output, files, removed, scenario, seeds, until, command)


def _sources(old: str, new: str, output: Path, files: Sequence[str],
             removed: Sequence[str], scenario: Path, seeds: int, until: int | None,
             command: str) -> int:
    span_of = scenario_from_bytes(scenario.read_bytes(), str(scenario)).span
    last = span_of.last if until is None else until
    if not span_of.first <= last <= span_of.last:
        raise ReportError(f"--until {last} lies outside the scenario's span "
                          f"({span_of.first} to {span_of.last}).")
    key = scenario_key(scenario)
    span = f"{span_of.first}-{last}-{key}"
    minutes = 2 * ((last - span_of.first) // 100 + 1) + 2  # 60 for 100 to 3000
    numbers = _seeds(scenario, seeds)
    seed_files = [seeded(scenario, seed, SCENARIOS / key) for seed in numbers]
    copies: list[_Copy] = []
    for side, commit in (("old", old), ("new", new)):
        folder = output / side
        source = copy_source(commit, files if commit == "." else (),
                             removed if commit == "." else (), folder)
        copies.append(_Copy(commit, folder, source, harness_sha256(folder / HARNESS)))
    old_copy, new_copy = copies
    same = old_copy.source == new_copy.source
    new_place = BUILDS / new_copy.source[:SHORT] / span
    places = (BUILDS / old_copy.source[:SHORT] / span, new_place / "again" if same else new_place)
    if same and (places[1] / FAILED_REPEAT).is_file():
        raise ReportError(f"{places[1]} holds the builds of a repeat that failed; move or "
                          "delete it to repeat anew.")
    runtime = functools.cache(_runtime_now)
    measured: list[list[Path]] = [[], []]
    for side, (copy, place) in enumerate(zip(copies, places, strict=True)):
        for seed, seed_file in zip(numbers, seed_files, strict=True):
            measured[side].append(_made(copy, seed_file, place / f"seed-{seed}", last, minutes,
                                        runtime))
    pairs = [pair(_load(a), _load(b), seeded=True) for a, b in zip(*measured, strict=True)]
    head = [f"Command: `{command}`" if command else "Command: `report sources`",
            f"Old: {old}, source {old_copy.source[:SHORT]}",
            f"New: {new}, source {new_copy.source[:SHORT]}"
            + (" (the same source, built again)" if same else ""),
            f"Scenario: {scenario.as_posix()} ({key})",
            f"Seeds: {', '.join(map(str, numbers))}",
            f"Span: {span_of.first} to {last}"]
    write(pairs, output / "report.md", head)
    status = _status(pairs)
    if status == 0:
        _keep(old_copy.source, new_copy.source, span)
    else:
        if same:
            (places[1] / FAILED_REPEAT).write_text(
                f"The repeat of report {output / 'report.md'} failed.\n", encoding="utf-8")
        print("A repeat failed, so no build is removed: they are its evidence.")
    left = _left(old_copy.source, new_copy.source, span)
    print(f"Report written: {output / 'report.md'} (status {status})")
    print("Left in the builds: " + ("; ".join(left) if left else "nothing"))
    return status


def _status(pairs: Sequence[Pair]) -> int:
    for p in pairs:
        if p.failure is not None:
            print(f"Seed {p.seed}: a repeat that failed: {p.failure}.")
    return 1 if any(p.failed for p in pairs) else 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0] if __doc__ else None)
    commands = parser.add_subparsers(dest="command", required=True)
    made = commands.add_parser("sources", help="Build and compare two sources.")
    made.add_argument("old", help="the commit before the change")
    made.add_argument("new", help="the change: a commit, or '.' for HEAD with --files")
    made.add_argument("--output", type=Path, required=True, help="the report's folder")
    made.add_argument("--files", nargs="+", default=[], help="files copied over HEAD for '.'")
    made.add_argument("--remove", nargs="+", default=[], help="paths deleted for '.'")
    made.add_argument("--scenario", type=Path, default=REFERENCE_SCENARIO)
    made.add_argument("--seeds", type=int, default=SEEDS)
    made.add_argument("--until", type=int, help="the last century (a first look only)")
    seed_files = commands.add_parser("seeded", help="Write a scenario's seeded files.")
    seed_files.add_argument("scenario", type=Path)
    seed_files.add_argument("--seeds", type=int, default=SEEDS)
    one = commands.add_parser("measure", help="Measure one build.")
    one.add_argument("build", type=Path)
    one.add_argument("--output", type=Path, required=True, help="a new JSON file")
    pairs = commands.add_parser("compare", help="Compare measures or builds by order.")
    pairs.add_argument("--old", type=Path, nargs="+", required=True)
    pairs.add_argument("--new", type=Path, nargs="+", required=True)
    pairs.add_argument("--output", type=Path, required=True, help="a new Markdown file")
    args = parser.parse_args(argv)
    words = ["report", *(sys.argv[1:] if argv is None else argv)]
    try:
        if args.command == "sources":
            return sources(args.old, args.new, args.output, files=args.files,
                           removed=args.remove, scenario=args.scenario, seeds=args.seeds,
                           until=args.until, command=" ".join(words))
        if args.command == "seeded":
            key = scenario_key(args.scenario)
            for seed in _seeds(args.scenario, args.seeds):
                print(seeded(args.scenario, seed, SCENARIOS / key).as_posix())
            return 0
        if args.command == "measure":
            output: Path = args.output
            if output.exists():
                raise ReportError(f"{output} exists; give a new file.")
            data = measure(args.build)
            with output.open("x", encoding="utf-8") as out:
                json.dump(data, out, indent=1, ensure_ascii=False)
            return 0
        if len(args.old) != len(args.new):
            raise ReportError("Give as many --old as --new.")
        for a, b in zip(args.old, args.new, strict=True):
            if _place(a) == _place(b):
                raise ReportError(f"{a} is on both sides of a pair; a pair is two builds.")
        _new(args.output)
        compared = [pair(_load(a), _load(b)) for a, b in zip(args.old, args.new, strict=True)]
        write(compared, args.output, [f"Command: `{' '.join(words)}`"])
        return _status(compared)
    except ReportError as error:
        print(f"Report: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
