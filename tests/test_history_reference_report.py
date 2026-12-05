"""The figures report (LW-R10): the two measures of the record on builds written by hand,
pairs of measures and builds, and ``sources`` with a stand-in for ``history build`` on
the synthetic world."""

import io
import json
import os
import tarfile
import time
from collections.abc import Callable, Iterator, Mapping, Sequence
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from history_ground import synthetic_ground, write_planet

from benchmarks.history_reference import report, rows
from map_maker.history.adapters.build_files import BuildWriter, read_build
from map_maker.history.adapters.scenario_files import encode_scenario
from map_maker.history.application import build as history_build
from map_maker.history.application.build import HISTORY_SOURCES, build_history
from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ids import Identity, cell_of, generated
from map_maker.history.domain.record import EntityKind, Event, EventKind, Origin, Place
from map_maker.history.domain.scenario import SCHEMA as SCENARIO_SCHEMA
from map_maker.history.domain.scenario import Scenario
from map_maker.history.domain.state import Century, Snapshot
from map_maker.history.pipeline import people as hpeople
from map_maker.history.pipeline import town_records, towns
from map_maker.terrain.adapters.build_identity import source_sha256

pytestmark = pytest.mark.slow

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "a" * 64
GROUND = synthetic_ground(300)


# Builds written by hand


def town(n: int) -> Identity:
    return generated(EntityKind.TOWN, 100, cell_of(10.0, 20.0), n)


def row(kind: EventKind, year: int, n: int, *, day: int | None = None,
        precision: Precision = Precision.DAY, origin: Origin = Origin.GENERATED,
        who: Sequence[tuple[Identity, str]] = ()) -> Event:
    """An event dated ``year`` (and ``day``) at a place of its own (``n``)."""
    lon = -170.0 + 3.0 * (n % 100)
    lat = -60.0 + 3.0 * (n // 100)
    made = town_records.event(kind, -(-year // 100) * 100, Place(lon, lat, cell_of(lon, lat)),
                              who or [(town(999), "raider")])
    day = day if day is not None else (1 if precision is Precision.DAY else None)
    return replace(made, start=StandardDate(year, day, precision), origin=origin)


def sack(year: int, n: int, of: int, **kw: Any) -> Event:
    return row(EventKind.SACK, year, n, who=[(town(of), "town")], **kw)


def write_build(folder: Path, events: Mapping[int, Sequence[Event]], *, seed: int = 1,
                runtime: Mapping[str, object] | None = None,
                scenario: Scenario | None = None,
                algorithms: Mapping[str, str] | None = None) -> Path:
    """A build of the centuries ``events`` names, beside a planet ``planet`` there."""
    planet = folder / "planet"
    if not planet.exists():
        write_planet(planet, GROUND)
    planet_sha256 = json.loads((planet / "manifest.json").read_bytes())["build_sha256"]
    count = len(list(folder.glob("*.history")))
    resolved = Scenario("../planet") if scenario is None else scenario
    writer = BuildWriter(folder / f"b{count}.history", planet_sha256=planet_sha256, seed=seed,
                         resolved=encode_scenario(resolved), parent=None,
                         runtime={"package_source_sha256": SOURCE} if runtime is None
                         else runtime)
    for year, made in sorted(events.items()):
        snapshot = Snapshot.of(year, {towns.NODE: np.array([7]),
                                      towns.SIZE: np.array([6000.0]),
                                      hpeople.PEOPLE: np.zeros(GROUND.size)})
        writer.write_century(Century(snapshot, (), tuple(made), (), dict(algorithms or {})))
    return writer.publish(lambda: None)


def test_the_sacks_of_one_town(tmp_path: Path) -> None:
    built = read_build(write_build(tmp_path, {
        1200: [sack(1150, 0, 1)],  # before the years read
        1300: [sack(1210, 1, 1), sack(1230, 2, 1), sack(1250, 3, 2),
               sack(1201, 4, 2, precision=Precision.CENTURY),
               row(EventKind.SACK, 1260, 5, origin=Origin.AUTHORED, who=[(town(2), "target")])],
        1400: [sack(1390, 6, 1, day=300), row(EventKind.RAID, 1395, 7)],
    }))
    found = rows.sacks(built, 1200, 1400)
    assert (found.sacks, found.towns, found.once, found.gaps, found.within) == (4, 2, 50.0, 2,
                                                                                 50.0)
    assert all(np.isnan(found.years))  # under 20 gaps
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(rows, "MIN_GAPS", 2)  # the gaps 20 and 160
        assert rows.sacks(built, 1200, 1400).years == pytest.approx((34.0, 90.0, 146.0))
    assert rows.sacks(built, 1100, 1400).gaps == 3  # 1150 to 1210 as well


def test_twenty_one_gaps_give_their_percentiles(tmp_path: Path) -> None:
    years = [1201]
    for gap in range(1, 22):
        years.append(years[-1] + gap)  # gaps 1 to 21, the last sack in 1432
    by_century: dict[int, list[Event]] = {1200: [], 1300: [], 1400: [], 1500: []}
    for n, year in enumerate(years):
        by_century[-(-year // 100) * 100].append(sack(year, n, 1, precision=Precision.YEAR))
    found = rows.sacks(read_build(write_build(tmp_path, by_century)), 1200, 1500)
    assert (found.sacks, found.gaps, found.once, found.within) == (22, 21, 0.0, 100.0)
    assert found.years == pytest.approx((3.0, 11.0, 19.0))


@pytest.mark.parametrize("count", [19, 20])
def test_twenty_gaps_are_needed_for_percentiles(tmp_path: Path, count: int) -> None:
    years = [1201]
    for gap in range(1, count + 1):
        years.append(years[-1] + gap)  # gaps 1 to count
    by_century: dict[int, list[Event]] = {1200: [], 1300: [], 1400: [], 1500: []}
    for n, year in enumerate(years):
        by_century[-(-year // 100) * 100].append(sack(year, n, 1, precision=Precision.YEAR))
    found = rows.sacks(read_build(write_build(tmp_path, by_century)), 1200, 1500)
    assert found.gaps == count
    if count == 19:
        assert all(np.isnan(found.years))
    else:  # 1 to 20 at the positions 1.9, 9.5 and 17.1 of 19
        assert found.years == pytest.approx((2.9, 10.5, 18.1))


def test_a_gap_of_a_hundred_years_is_not_within_a_century(tmp_path: Path) -> None:
    built = read_build(write_build(tmp_path, {
        1300: [sack(1210, 0, 1), sack(1220, 1, 2)],
        1400: [sack(1310, 2, 1), sack(1319, 3, 2)],  # gaps of 100 and 99 years
    }))
    found = rows.sacks(built, 1200, 1400)
    assert (found.gaps, found.within) == (2, 50.0)


def test_a_generated_sack_names_one_town(tmp_path: Path) -> None:
    built = read_build(write_build(tmp_path, {
        100: [row(EventKind.SACK, 50, 0, who=[(town(1), "town"), (town(2), "town")])]}))
    with pytest.raises(ValueError, match="names 2 towns"):
        rows.sacks(built, 0, 100)


def test_dated_rows_by_year_of_the_century(tmp_path: Path) -> None:
    built = read_build(write_build(tmp_path, {
        1200: [row(EventKind.RAID, 1150, 0)],  # before the years read
        1300: [row(EventKind.RAID, 1201, 1, precision=Precision.YEAR),
               row(EventKind.RAID, 1300, 2, day=360), row(EventKind.RAID, 1300, 3, day=1),
               row(EventKind.RAID, 1250, 4, precision=Precision.YEAR),
               row(EventKind.RAID, 1201, 5, precision=Precision.CENTURY),
               row(EventKind.RAID, 1201, 6, origin=Origin.AUTHORED)],
    }))
    found = rows.dated(built, 1200, 1300)
    assert (found.rows, found.dated) == (5, 4)
    assert (found.first, found.last, found.busiest, found.busiest_year) == (25.0, 50.0, 50.0,
                                                                            100)
    assert found.century == 20.0
    expected = [0.0] * 100
    expected[0], expected[49], expected[99] = 25.0, 25.0, 50.0  # years 1, 50 and 100
    assert list(found.shares) == expected
    empty = rows.dated(built, 1300, 1300)
    assert empty.dated == 0 and np.isnan(empty.busiest) and empty.busiest_year == 0


# Pairs


def compare(tmp_path: Path, old: Sequence[Path], new: Sequence[Path],
            name: str = "report.md") -> tuple[int, Path]:
    out = tmp_path / name
    status = report.main(["compare", "--old", *map(str, old), "--new", *map(str, new),
                          "--output", str(out)])
    return status, out


def table(text: str, title: str) -> list[list[str]]:
    """The body rows of the Markdown table under ``## title``."""
    lines = text.split(f"## {title}\n\n", 1)[1].split("\n\n", 1)[0].splitlines()[2:]
    return [[cell.strip() for cell in line.strip("|").split(" | ")] for line in lines]


def test_one_event_changed_in_a_repeat_fails(tmp_path: Path) -> None:
    first = {100: [row(EventKind.RAID, 50, 0)], 200: [row(EventKind.RAID, 150, 1)]}
    second = {100: first[100], 200: [row(EventKind.RAID, 151, 1)]}
    old, new = write_build(tmp_path, first), write_build(tmp_path, second)
    status, out = compare(tmp_path, [old], [new])
    assert status == 1
    files = table(out.read_text(encoding="utf-8"), "Files")
    assert files == [["1", f"{SOURCE[:12]}; {SOURCE[:12]}", "same", "200, events.jsonl",
                      "none", "same"]]
    assert "A repeat that failed: seed 1" in out.read_text(encoding="utf-8")
    assert json.loads(out.with_suffix(".json").read_bytes())["pairs"][0]["differs"] == {
        "century": 200, "file": "events.jsonl"}
    # The same pair of two sources is a change, not a failed repeat.
    other = write_build(tmp_path, second, runtime={"package_source_sha256": "b" * 64})
    assert compare(tmp_path, [old], [other], "change.md")[0] == 0


def test_the_first_of_two_centuries_that_differ_is_named(tmp_path: Path) -> None:
    first = {100: [row(EventKind.RAID, 50, 0)], 200: [row(EventKind.RAID, 150, 1)]}
    second = {100: [row(EventKind.RAID, 51, 0)], 200: [row(EventKind.RAID, 151, 1)]}
    status, out = compare(tmp_path, [write_build(tmp_path, first)],
                          [write_build(tmp_path, second)])
    assert status == 1
    assert table(out.read_text(encoding="utf-8"), "Files")[0][3] == "100, events.jsonl"


def test_every_algorithm_that_differs_is_named(tmp_path: Path) -> None:
    events = {100: [row(EventKind.RAID, 50, 0)], 200: [row(EventKind.RAID, 150, 1)]}
    old = write_build(tmp_path, events, algorithms={
        "history.plunder": "plunder@2", "history.raids": "raids@1", "history.towns": "towns@4"})
    new = write_build(tmp_path, events, algorithms={
        "history.plunder": "plunder@3", "history.raids": "raids@2", "history.towns": "towns@4"},
        runtime={"package_source_sha256": "b" * 64})
    status, out = compare(tmp_path, [old], [new])
    assert status == 0
    assert table(out.read_text(encoding="utf-8"), "Files")[0][4] == (
        "history.plunder: plunder@2 → plunder@3; history.raids: raids@1 → raids@2")


def test_the_runtime_keys_that_differ_are_named(tmp_path: Path) -> None:
    events = {100: [row(EventKind.RAID, 50, 0)], 200: [row(EventKind.RAID, 150, 1)]}
    runtime = {"package_source_sha256": SOURCE, "python": "3.14.0", "numpy": "2.3.0",
               "gdal": "3.11", "map_maker_version": "0.1.0"}
    old = write_build(tmp_path, events, runtime=runtime)
    new = write_build(tmp_path, events, runtime={**runtime, "python": "3.14.1", "gdal": "3.12",
                                                 "map_maker_version": "0.2.0"})
    same = write_build(tmp_path, events, runtime=runtime)
    status, out = compare(tmp_path, [old, old], [new, same])
    assert status == 0
    assert [cells[5] for cells in table(out.read_text(encoding="utf-8"), "Files")] == [
        "gdal, map_maker_version, python", "same"]


def test_two_scenarios_by_hand_differ_and_fail_nothing(tmp_path: Path) -> None:
    first = {100: [row(EventKind.RAID, 50, 0)], 200: [row(EventKind.RAID, 150, 1)]}
    second = {100: first[100], 200: [row(EventKind.RAID, 151, 1)]}
    old = write_build(tmp_path, first)
    new = write_build(tmp_path, second, scenario=Scenario("../planet", seed=5))
    status, out = compare(tmp_path, [old], [new])
    assert status == 0
    assert table(out.read_text(encoding="utf-8"), "Files")[0][2:4] == ["differs",
                                                                       "200, events.jsonl"]


def test_one_folder_on_both_sides_is_refused(
        tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    one = write_build(tmp_path, {100: [row(EventKind.RAID, 50, 0)]})
    assert compare(tmp_path, [one], [one])[0] == 1
    assert "on both sides" in capsys.readouterr().err
    assert compare(tmp_path, [one / "manifest.json"], [one])[0] == 1
    assert not (tmp_path / "report.md").exists()


def test_compare_refuses_a_report_whose_json_exists(
        tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    events = {100: [row(EventKind.RAID, 50, 0)]}
    old, new = write_build(tmp_path, events), write_build(tmp_path, events)
    (tmp_path / "report.json").write_text("{}", encoding="utf-8")
    assert compare(tmp_path, [old], [new]) == (1, tmp_path / "report.md")
    assert "report.json exists" in capsys.readouterr().err
    assert not (tmp_path / "report.md").exists()
    assert (tmp_path / "report.json").read_text(encoding="utf-8") == "{}"


def hand(seed: int = 1, planet: str = "p" * 64, *, values: Mapping[str, list[float]],
         build: str = "x") -> dict[str, Any]:
    """A measure written by hand, of the whole span 100 to 3000."""
    return {"format": report.MEASURE_FORMAT, "build": build, "seed": seed,
            "planet_sha256": planet, "scenario_without_planet_sha256": "s" * 64,
            "package_source_sha256": SOURCE, "runtime": {},
            "centuries": [{"year": year, "algorithms": {}, "files": {}}
                          for year in range(100, 3001, 100)],
            "values": dict(values), "dated": {"shares": [None] * 100}}


def test_a_shift_is_in_errors_of_a_difference(tmp_path: Path) -> None:
    old, new = tmp_path / "old.json", tmp_path / "new.json"
    old.write_text(json.dumps(hand(values={"plundered": [5.0]})), encoding="utf-8")
    new.write_text(json.dumps(hand(values={"plundered": [5.5]})), encoding="utf-8")
    status, out = compare(tmp_path, [old], [new])
    assert status == 0
    lines = {cells[0]: cells for cells in table(out.read_text(encoding="utf-8"), "Figures")}
    # 0.5 / (0.223 * sqrt(2/3)) = 2.746: the spread of the figure is 0.223.
    assert lines["Towns plundered, %"][3:8] == ["5.0", "5.5", "+0.5", "+0.5", "+2.7"]


def test_two_planets_are_refused(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    old, new = tmp_path / "old.json", tmp_path / "new.json"
    old.write_text(json.dumps(hand(values={}, build="one")), encoding="utf-8")
    new.write_text(json.dumps(hand(planet="q" * 64, values={}, build="two")),
                   encoding="utf-8")
    assert compare(tmp_path, [old], [new])[0] == 1
    refused = capsys.readouterr().err
    assert "two planets" in refused and "one and two" in refused
    assert not (tmp_path / "report.md").exists()


def test_measure_reads_the_ten_century_files_of_eleven_ends(tmp_path: Path) -> None:
    # One dated raid in every century file 100 to 1200; the window is the ends 200 to
    # 1200, so the rows of the centuries ending 300 to 1200 are read.
    built = write_build(tmp_path, {year: [row(EventKind.RAID, year - 50, year // 100)]
                                   for year in range(100, 1201, 100)})
    measured = report.measure(built)
    assert measured["dated"]["rows"] == 10
    assert measured["dated"]["dated"] == 10


def test_two_seeds_or_two_spans_are_refused(
        tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    events = {100: [row(EventKind.RAID, 50, 0)], 200: [row(EventKind.RAID, 150, 1)]}
    one = write_build(tmp_path, events)
    seed = write_build(tmp_path, events, seed=2)
    longer = write_build(tmp_path, {**events, 300: [row(EventKind.RAID, 250, 2)]})
    assert compare(tmp_path, [one], [seed]) == (1, tmp_path / "report.md")
    assert "two seeds" in capsys.readouterr().err
    assert compare(tmp_path, [one], [longer])[0] == 1
    refused = capsys.readouterr().err
    assert "other centuries" in refused and one.as_posix() in refused
    assert longer.as_posix() in refused
    assert not (tmp_path / "report.md").exists()


def test_measures_of_two_formats_pair_their_common_keys(tmp_path: Path) -> None:
    events = {100: [row(EventKind.RAID, 50, 0)], 200: [row(EventKind.RAID, 150, 1)]}
    measured = report.measure(write_build(tmp_path, events))
    assert measured["format"] == report.MEASURE_FORMAT
    assert measured["package_source_sha256"] == SOURCE
    later = json.loads(json.dumps(measured))
    later["format"] = report.MEASURE_FORMAT + 1
    del later["values"]["raids"]
    later["values"]["towns_rebuilt"] = [3.0]
    old, new = tmp_path / "old.json", tmp_path / "new.json"
    old.write_text(json.dumps(measured), encoding="utf-8")
    new.write_text(json.dumps(later), encoding="utf-8")
    status, out = compare(tmp_path, [old], [new])
    assert status == 0
    text = out.read_text(encoding="utf-8")
    assert f"Measure formats: old {report.MEASURE_FORMAT}; new {report.MEASURE_FORMAT + 1}" in text
    lines = {cells[0]: cells for cells in table(text, "Figures")}
    assert lines["Raids a century"][3:7] == ["1.0", "n/a", "n/a", "n/a"]
    assert lines["Sacks"][3:7] == ["0", "0", "+0", "+0"]
    assert lines["towns_rebuilt"][3:7] == ["n/a", "3.000", "n/a", "n/a"]


# Builds of the synthetic world


def scenario(folder: Path, last: int) -> Path:
    path = folder / "synthetic.scenario.json"
    path.write_text(json.dumps({"schema": SCENARIO_SCHEMA, "planet": "planet", "seed": 7,
                                "span": {"first": 100, "last": last}}), encoding="utf-8")
    return path


def test_a_source_built_twice_differs_by_nothing(tmp_path: Path) -> None:
    write_planet(tmp_path / "planet", synthetic_ground())
    path = scenario(tmp_path, 400)
    old = build_history(path, tmp_path / "one.history")
    new = build_history(path, tmp_path / "two.history")
    status, out = compare(tmp_path, [old], [new])
    assert status == 0
    text = out.read_text(encoding="utf-8")
    seed, sources, same, differs, algorithms, runtime = table(text, "Files")[0]
    assert (seed, same, differs, algorithms, runtime) == ("7", "same", "none", "none", "same")
    assert sources.split("; ")[0] == sources.split("; ")[1]
    figures = table(text, "Figures")
    assert len(figures) == 15 + len(report.RECORD)
    for label, _, _, olds, news, change, by_seed, shift in figures:
        assert shift == "", label  # the span is not that of the constants
        for a, b, d, s in zip(olds.split("; "), news.split("; "), change.split("; "),
                              by_seed.split("; "), strict=True):
            assert d == s and (d == a == b == "n/a" or (a == b and float(d) == 0.0)), label


# Sources, with a stand-in for history build


def _tar(extra: Mapping[str, str]) -> bytes:
    data = io.BytesIO()
    with tarfile.open(fileobj=data, mode="w") as tar:
        for top in ("src", "benchmarks"):
            for path in sorted((ROOT / top).rglob("*")):
                if path.is_file() and "__pycache__" not in path.parts:
                    tar.add(path, path.relative_to(ROOT).as_posix())
        for name, text in extra.items():
            raw = text.encode("utf-8")
            info = tarfile.TarInfo(name)
            info.size = len(raw)
            tar.addfile(info, io.BytesIO(raw))
    return data.getvalue()


@pytest.fixture(scope="module")
def archives() -> dict[str, bytes]:
    """Commits: HEAD and A the tree under test, B and C with a marker of their own in
    ``history/``, so each has a fingerprint of its own."""
    base = _tar({})
    marker = "src/map_maker/history/r10_marker.py"
    return {"HEAD": base, "A": base, "B": _tar({marker: "B = 1\n"}),
            "C": _tar({marker: "C = 1\n"})}


class StandIn:
    """``history build`` and ``measure`` in this process, each as the copy named in
    ``PYTHONPATH``; ``wrong`` builds with another source than the copy's. Builds write
    ``runtime``, which is also what the report takes a build made now to write; each
    build ends with the next of ``statuses`` (0 when none is left), and only a build of
    status 0 is made. ``again`` edits the measures of the ``again`` builds."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch) -> None:
        self.monkeypatch = monkeypatch
        self.built: list[Path] = []
        self.measured: list[Path] = []  # the builds measured
        self.wrong = False
        self.runtime: dict[str, object] = {"python": "3.14.0"}
        self.statuses: list[int] = []
        self.again: Callable[[dict[str, Any]], None] | None = None

    def __call__(self, command: Sequence[str], env: Mapping[str, str]) -> int:
        inner = list(command[command.index("--") + 1:])
        copy = Path(env["PYTHONPATH"].split(os.pathsep)[0])
        assert env["PYTHONSAFEPATH"] == "1" and inner[0] == command[0]
        if inner[1:5] == ["-m", "map_maker", "history", "build"]:
            output = Path(inner[inner.index("--output") + 1])
            status = self.statuses.pop(0) if self.statuses else 0
            if status != 0:
                return status
            source = "f" * 64 if self.wrong else source_sha256(copy / "map_maker",
                                                               HISTORY_SOURCES)
            with self.monkeypatch.context() as patch:
                def identity(sources: tuple[str, ...]) -> dict[str, object]:
                    return {"package_source_sha256": source, **self.runtime}

                patch.setattr(history_build, "runtime_identity", identity)
                build_history(Path(inner[5]), output,
                              until=int(inner[inner.index("--until") + 1]))
            self.built.append(output)
            return 0
        assert inner[1:4] == ["-m", "benchmarks.history_reference.report", "measure"]
        output = Path(inner[inner.index("--output") + 1])
        build = Path(inner[4])
        measured = report.measure(build)
        measured["harness_sha256"] = report.harness_sha256(copy / report.HARNESS)
        if self.again is not None and build.parent.name == "again":
            self.again(measured)
        output.write_text(json.dumps(measured), encoding="utf-8")
        self.measured.append(build)
        return 0


@pytest.fixture
def checkout(tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
             archives: dict[str, bytes]) -> Iterator[StandIn]:
    """A checkout in ``tmp_path`` with the synthetic planet and its scenario (100 to 200,
    seed 7), its commits from ``archives`` and builds by the stand-in."""
    monkeypatch.chdir(tmp_path)
    write_planet(tmp_path / "planet", synthetic_ground())
    scenario(tmp_path, 200)
    monkeypatch.setattr(report, "_archive", archives.__getitem__)
    monkeypatch.setattr(report, "available_memory_bytes", lambda: None)
    stand_in = StandIn(monkeypatch)
    monkeypatch.setattr(report, "_run", stand_in)
    monkeypatch.setattr(report, "_runtime_now", lambda: dict(stand_in.runtime), raising=False)
    yield stand_in


def sources(old: str, new: str, output: str) -> int:
    return report.main(["sources", old, new, "--output", output, "--seeds", "1",
                        "--scenario", "synthetic.scenario.json"])


def place(commit: str, folder: str) -> Path:
    """The folder of the builds of ``commit``'s source."""
    source = report.copy_source(commit, (), (), Path(folder))
    key = report.scenario_key(Path("synthetic.scenario.json"))
    return (report.BUILDS / source[:12] / f"100-200-{key}").absolute()


@pytest.mark.usefixtures("checkout")
def test_a_path_given_to_remove_is_absent_from_the_copy(tmp_path: Path) -> None:
    head = report.copy_source("HEAD", (), (), tmp_path / "head")
    new = tmp_path / "src/map_maker/history/r10_new.py"
    new.parent.mkdir(parents=True)
    new.write_text("NEW = 1\n", encoding="utf-8")
    readme = "benchmarks/history_reference/README.md"
    changed = report.copy_source(".", ["src/map_maker/history/r10_new.py"], [readme],
                                 tmp_path / "copy")
    assert (tmp_path / "head" / readme).is_file() and not (tmp_path / "copy" / readme).exists()
    assert (tmp_path / "copy/src/map_maker/history/r10_new.py").read_text() == "NEW = 1\n"
    assert changed != head
    with pytest.raises(report.ReportError, match="not in the copy"):
        report.copy_source(".", (), ["benchmarks/none.py"], tmp_path / "copy")


def test_one_source_is_built_twice_and_kept(checkout: StandIn, tmp_path: Path) -> None:
    builds = place("HEAD", "probe")
    (builds / "seed-7").mkdir(parents=True)
    (builds / "seed-7" / "left.txt").write_text("a stopped build", encoding="utf-8")
    eleven = time.time() - 11 * 60  # older than a build still being written
    os.utime(builds / "seed-7" / "left.txt", (eleven, eleven))

    assert sources("HEAD", "HEAD", "first") == 0
    assert not (builds / "seed-7" / "left.txt").exists()  # removed and built again
    assert checkout.built == [builds / "seed-7", builds / "again" / "seed-7"]
    assert not (builds / "again").exists()  # removed once the report was written
    text = (tmp_path / "first" / "report.md").read_text(encoding="utf-8")
    assert table(text, "Files")[0][2:4] == ["same", "none"]
    assert json.loads(report.LAST_REPORT.read_bytes())["old"][:12] == builds.parent.name

    # A kept measure of another harness is made again; the old side's build is kept.
    measure = builds / "seed-7.json"
    kept = json.loads(measure.read_bytes())
    measure.write_text(json.dumps({**kept, "harness_sha256": "0" * 64}), encoding="utf-8")
    checkout.measured.clear()
    assert sources("HEAD", "HEAD", "second") == 0
    assert checkout.built[2:] == [builds / "again" / "seed-7"]
    assert builds / "seed-7" in checkout.measured
    assert json.loads(measure.read_bytes())["harness_sha256"] == kept["harness_sha256"]

    # A report that exists is refused before anything is built.
    assert sources("HEAD", "HEAD", "second") == 1
    assert len(checkout.built) == 3

    # seeded writes the same bytes as sources did.
    key = report.scenario_key(Path("synthetic.scenario.json"))
    seed_file = report.SCENARIOS / key / "seed-7.scenario.json"
    written = seed_file.read_bytes()
    assert json.loads(written)["planet"] == "../../../../planet"
    seed_file.unlink()
    assert report.main(["seeded", "synthetic.scenario.json", "--seeds", "1"]) == 0
    assert seed_file.read_bytes() == written


def test_a_report_removes_the_last_reports_other_sides(checkout: StandIn) -> None:
    a, b, c = place("A", "pa"), place("B", "pb"), place("C", "pc")
    assert len({a, b, c}) == 3
    assert sources("A", "B", "first") == 0
    other = report.BUILDS / "left-by-another"
    other.mkdir()
    assert sources("B", "C", "second") == 0
    assert not a.parent.exists()  # the last report's side that is not this one's
    assert (b / "seed-7" / "manifest.json").is_file()  # the old side both share
    assert checkout.built == [a / "seed-7", b / "seed-7", c / "seed-7"]
    assert checkout.measured == [a / "seed-7", b / "seed-7", c / "seed-7"]  # B's kept
    assert other.is_dir()
    last = json.loads(report.LAST_REPORT.read_bytes())
    assert (last["old"][:12], last["new"][:12]) == (b.parent.name, c.parent.name)


def test_a_build_of_another_source_fails(
        checkout: StandIn, capsys: pytest.CaptureFixture[str]) -> None:
    checkout.wrong = True
    assert sources("HEAD", "A", "first") == 1
    assert "ran source ffffffffffff" in capsys.readouterr().err
    assert not Path("first/report.md").exists()


BAD_NAMES = ("L:src", "L:", "C:foo", "/x", "a/../b", "src/../../x")


@pytest.mark.usefixtures("checkout")
@pytest.mark.parametrize("name", BAD_NAMES)
def test_a_path_outside_the_copy_is_refused_before_anything_is_touched(
        tmp_path: Path, name: str) -> None:
    copy = tmp_path / "copy"
    report.copy_source("HEAD", (), (), copy)
    (copy / "mine.txt").write_text("kept", encoding="utf-8")
    for files, removed in (([name], []), ([], [name])):
        with pytest.raises(report.ReportError, match="not a path inside the repository"):
            report.copy_source(".", files, removed, copy)
        assert (copy / "mine.txt").read_text(encoding="utf-8") == "kept"


def test_a_folder_the_command_did_not_make_is_refused(
        checkout: StandIn, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    mine = tmp_path / "out" / "new"
    mine.mkdir(parents=True)
    (mine / "mine.txt").write_text("kept", encoding="utf-8")
    assert sources("HEAD", "A", "out") == 1
    refused = capsys.readouterr().err
    assert str(Path("out") / "new") in refused and "no copy this command made" in refused
    assert (mine / "mine.txt").read_text(encoding="utf-8") == "kept"
    assert checkout.built == [] and not (tmp_path / "out" / "old").exists()
    # A copy the command made is made again.
    report.copy_source("HEAD", (), (), tmp_path / "made")
    (tmp_path / "made" / "left.txt").write_text("left", encoding="utf-8")
    report.copy_source("HEAD", (), (), tmp_path / "made")
    assert not (tmp_path / "made" / "left.txt").exists()


def test_a_last_report_of_another_shape_removes_nothing(
        checkout: StandIn, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    # BUILDS / "../../../src" is the folder src of the checkout, and BUILDS / "" BUILDS.
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "keep.txt").write_text("kept", encoding="utf-8")
    report.LAST_REPORT.parent.mkdir(parents=True)
    report.LAST_REPORT.write_text(json.dumps({"old": "../../../src", "new": ""}),
                                  encoding="utf-8")
    assert sources("A", "B", "first") == 0
    assert "does not name two fingerprints" in capsys.readouterr().out
    assert (tmp_path / "src" / "keep.txt").is_file()
    # A fingerprint must be the whole value, not found in it.
    report.LAST_REPORT.write_text(json.dumps({"old": "../../../src" + "a" * 64,
                                              "new": "b" * 64}), encoding="utf-8")
    assert sources("A", "B", "again") == 0
    assert "does not name two fingerprints" in capsys.readouterr().out
    assert (tmp_path / "src" / "keep.txt").is_file()
    builds = place("A", "pa")
    assert (builds / "seed-7" / "manifest.json").is_file()
    last = json.loads(report.LAST_REPORT.read_bytes())
    assert last["old"][:12] == builds.parent.name
    assert not list(report.FOLDER.rglob("*.part"))

    # A measure that cannot be read is made again; JSON that is no JSON removes nothing.
    (builds / "seed-7.json").write_text('{"harness', encoding="utf-8")
    report.LAST_REPORT.write_text("{", encoding="utf-8")
    checkout.measured.clear()
    assert sources("A", "C", "second") == 0
    out = capsys.readouterr().out
    assert "does not name two fingerprints" in out and "cannot be read" in out
    assert checkout.measured == [builds / "seed-7", place("C", "pc") / "seed-7"]
    assert place("B", "pb").parent.is_dir()  # the last report was not read


def test_a_second_sources_is_refused_while_one_runs(
        checkout: StandIn, capsys: pytest.CaptureFixture[str]) -> None:
    with report.locked(report.LOCK, "process 4242 since 2026-12-05: report sources A B"):
        assert sources("A", "B", "first") == 1
    assert "process 4242 since 2026-12-05: report sources A B" in capsys.readouterr().err
    assert checkout.built == []
    # The lock of a run that has ended is taken over.
    assert report.LOCK.read_text(encoding="utf-8").startswith("process 4242")
    assert sources("A", "B", "first") == 0
    assert report.LOCK.read_text(encoding="utf-8").startswith(f"process {os.getpid()} ")


def test_a_failed_repeat_removes_nothing(checkout: StandIn) -> None:
    a, b, c = place("A", "pa"), place("B", "pb"), place("C", "pc")
    assert sources("A", "B", "first") == 0
    last = report.LAST_REPORT.read_bytes()

    def changed(measured: dict[str, Any]) -> None:
        measured["centuries"][0]["files"]["events.jsonl"] = "0" * 64

    checkout.again = changed
    assert sources("C", "C", "second") == 1
    assert (a / "seed-7" / "manifest.json").is_file()  # the last report's sides
    assert (b / "seed-7" / "manifest.json").is_file()
    assert (c / "again" / "seed-7" / "manifest.json").is_file()
    assert report.LAST_REPORT.read_bytes() == last


def test_sources_refuses_a_report_whose_json_exists(
        checkout: StandIn, capsys: pytest.CaptureFixture[str]) -> None:
    Path("first").mkdir()
    Path("first/report.json").write_text("{}", encoding="utf-8")
    assert sources("A", "B", "first") == 1
    assert "report.json exists" in capsys.readouterr().err
    assert checkout.built == [] and not Path("first/old").exists()


def test_a_repeat_of_one_seeded_file_with_two_resolved_scenarios_fails(
        checkout: StandIn, tmp_path: Path) -> None:
    def other(measured: dict[str, Any]) -> None:
        measured["scenario_without_planet_sha256"] = "0" * 64

    checkout.again = other
    assert sources("HEAD", "HEAD", "first") == 1
    text = (tmp_path / "first" / "report.md").read_text(encoding="utf-8")
    assert table(text, "Files")[0][2:4] == ["differs", "none"]
    assert ("A repeat that failed: seed 7, one source and one seeded file, the resolved "
            "scenarios differ.") in text


def test_a_kept_build_of_another_runtime_is_built_again(
        checkout: StandIn, capsys: pytest.CaptureFixture[str]) -> None:
    a, b = place("A", "pa"), place("B", "pb")
    assert sources("A", "B", "first") == 0
    checkout.runtime = {"python": "3.14.1"}
    assert sources("A", "B", "second") == 0
    assert "differs in python" in capsys.readouterr().out
    assert checkout.built == [a / "seed-7", b / "seed-7", a / "seed-7", b / "seed-7"]
    text = Path("second/report.md").read_text(encoding="utf-8")
    assert table(text, "Files")[0][5] == "same"


def test_files_without_a_side_of_dot_are_refused(
        checkout: StandIn, capsys: pytest.CaptureFixture[str]) -> None:
    Path("x.py").write_text("X = 1\n", encoding="utf-8")
    for option in ("--files", "--remove"):
        assert report.main(["sources", "A", "B", "--output", "first", option, "x.py",
                            "--seeds", "1", "--scenario", "synthetic.scenario.json"]) == 1
        assert "neither side is '.'" in capsys.readouterr().err
    assert checkout.built == [] and not Path("first").exists()


@pytest.mark.parametrize(("status", "said"), [
    (75, "the guard gave up waiting; run the command again to go on"),
    (124, "its time ran out (6 minutes)")])
def test_a_build_the_guard_ended_keeps_what_was_built(
        checkout: StandIn, capsys: pytest.CaptureFixture[str], status: int,
        said: str) -> None:
    a, b = place("A", "pa"), place("B", "pb")
    checkout.statuses = [0, status]
    assert sources("A", "B", "first") == 1
    refused = capsys.readouterr().err
    assert said in refused and str((b / "seed-7").relative_to(Path.cwd())) in refused
    assert (a / "seed-7" / "manifest.json").is_file()
    assert not Path("first/report.md").exists()


def test_a_build_needs_eight_thousand_megabytes(
        checkout: StandIn, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setattr(report, "available_memory_bytes", lambda: 7999 * 2**20)
    assert sources("A", "B", "first") == 1
    assert "7999 MB available; a build needs 8000 MB" in capsys.readouterr().err
    assert checkout.built == []
    monkeypatch.setattr(report, "available_memory_bytes", lambda: 8000 * 2**20)
    assert sources("A", "B", "first") == 0


def test_a_folder_without_a_manifest_written_lately_is_left_alone(
        checkout: StandIn, capsys: pytest.CaptureFixture[str]) -> None:
    a = place("A", "pa")
    (a / "seed-7").mkdir(parents=True)
    written = a / "seed-7" / "century-0100.part"
    written.write_text("being written", encoding="utf-8")
    assert sources("A", "B", "first") == 1
    refused = capsys.readouterr().err
    assert str((a / "seed-7").relative_to(Path.cwd())) in refused
    assert "Run the command again later" in refused
    assert written.is_file() and checkout.built == []
    eleven = time.time() - 11 * 60
    os.utime(written, (eleven, eleven))
    assert sources("A", "B", "first") == 0
    assert not written.exists() and checkout.built == [a / "seed-7", place("B", "pb") / "seed-7"]


def test_a_measure_beside_a_build_made_again_is_made_again(checkout: StandIn) -> None:
    a, b = place("A", "pa"), place("B", "pb")
    stale = {"seed": 999, "harness_sha256": report.harness_sha256(Path("pa") / report.HARNESS)}
    (a / "seed-7").mkdir(parents=True)
    left = a / "seed-7" / "left.txt"
    left.write_text("a stopped build", encoding="utf-8")
    eleven = time.time() - 11 * 60
    os.utime(left, (eleven, eleven))
    b.mkdir(parents=True)
    for folder in (a, b):  # beside a folder without a manifest, and beside no folder
        (folder / "seed-7.json").write_text(json.dumps(stale), encoding="utf-8")
    assert sources("A", "B", "first") == 0
    assert checkout.measured == [a / "seed-7", b / "seed-7"]
    for folder in (a, b):
        assert json.loads((folder / "seed-7.json").read_bytes())["seed"] == 7


def test_a_failed_repeat_is_not_repeated_on_its_kept_builds(
        checkout: StandIn, capsys: pytest.CaptureFixture[str]) -> None:
    c = place("C", "pc")

    def changed(measured: dict[str, Any]) -> None:
        measured["centuries"][0]["files"]["events.jsonl"] = "0" * 64

    checkout.again = changed
    assert sources("C", "C", "first") == 1
    assert (c / "again" / report.FAILED_REPEAT).is_file()
    built = len(checkout.built)
    capsys.readouterr()
    assert sources("C", "C", "second") == 1
    refused = capsys.readouterr().err
    assert str((c / "again").relative_to(Path.cwd())) in refused
    assert "move or delete it to repeat anew" in refused
    assert len(checkout.built) == built and not Path("second/report.md").exists()
    # Moved away, the repeat is made anew and holds.
    (c / "again").rename(c.parent / "failed")
    checkout.again = None
    assert sources("C", "C", "second") == 0
    assert checkout.built[built:] == [c / "again" / "seed-7"]


def test_a_stopped_repeat_goes_on(checkout: StandIn) -> None:
    c = place("C", "pc")
    checkout.statuses = [0, 75]
    assert sources("C", "C", "first") == 1
    assert not (c / "again" / report.FAILED_REPEAT).exists()
    assert sources("C", "C", "first") == 0
    assert checkout.built == [c / "seed-7", c / "again" / "seed-7"]


def test_another_map_maker_version_alone_does_not_build_again(checkout: StandIn) -> None:
    checkout.runtime = {"python": "3.14.0", "map_maker_version": "0.1.0"}
    assert sources("A", "B", "first") == 0
    checkout.runtime = {"python": "3.14.0", "map_maker_version": "0.2.0"}
    assert sources("A", "B", "second") == 0
    assert len(checkout.built) == 2
    text = Path("second/report.md").read_text(encoding="utf-8")
    assert table(text, "Files")[0][5] == "same"
