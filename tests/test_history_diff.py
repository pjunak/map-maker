"""What changed between two builds (LW-K2): on the synthetic world, a build against itself
and one with a ward (LW-E2) against one without."""

import json
from collections import Counter
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from shutil import copytree
from typing import Any

import pytest
from history_ground import synthetic_ground, write_planet
from test_history_authored import BASE
from test_history_pages import fixture_record, write_fixture
from test_history_wards import warded as warded  # the ward of LW-E2's test, on ``base``

from map_maker.cli import main
from map_maker.history.adapters.build_files import MANIFEST, read_build, read_century
from map_maker.history.adapters.record_files import encode_rows
from map_maker.history.application.build import build_history
from map_maker.history.application.diff import diff
from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.record import FactOp, Predicate
from map_maker.terrain.adapters.build_identity import canonical_json

CENTURIES = range(100, 700, 100)


def made(folder: Path, planet: Path, name: str, doc: dict[str, Any]) -> Path:
    scenario = folder / f"{name}.scenario.json"
    scenario.write_text(json.dumps(doc | {"planet": str(planet)}), encoding="utf-8")
    return build_history(scenario, folder / f"{name}.history", until=600)


@pytest.fixture(scope="module")
def folder(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return tmp_path_factory.mktemp("diff")


@pytest.fixture(scope="module")
def planet(folder: Path) -> Path:
    return write_planet(folder / "planet", synthetic_ground())


@pytest.fixture(scope="module")
def base(folder: Path, planet: Path) -> Path:
    return made(folder, planet, "base", BASE)


@pytest.fixture(scope="module")
def ward_build(folder: Path, planet: Path,
               warded: tuple[Identity, dict[str, Any]]) -> Path:
    doc = BASE | {"deities": [{"id": "deity-the-quiet-lady"}], "events": [warded[1]]}
    return made(folder, planet, "ward", doc)


def told(first: Path, second: Path, **options: Any) -> list[str]:
    lines: list[str] = []
    diff(first, second, lines.append, **options)
    return lines


def independent(first: Path, second: Path) -> set[tuple[int, str, str, str]]:
    """The entities and events that differ, worked out from whole centuries."""
    found: set[tuple[int, str, str, str]] = set()
    for year in CENTURIES:
        a, b = (read_century(read_build(path), year) for path in (first, second))
        for shape, x, y in (("entity", a.entities, b.entities), ("event", a.events, b.events)):
            old = {row.id: encode_rows((row,)) for row in x}
            new = {row.id: encode_rows((row,)) for row in y}
            for identity in old.keys() | new.keys():
                if old.get(identity) != new.get(identity):
                    change = ("added" if identity not in old else
                              "removed" if identity not in new else "changed")
                    found.add((year, shape, str(identity), change))
    return found


def test_a_build_against_itself_says_nothing_and_reads_no_row(base: Path,
                                                              tmp_path: Path) -> None:
    for name in ("one", "two"):  # manifests alone: there is no row to read
        (tmp_path / name).mkdir()
        (tmp_path / name / MANIFEST).write_bytes((base / MANIFEST).read_bytes())
    assert told(tmp_path / "one", tmp_path / "two", output=tmp_path / "rows.jsonl") == []
    assert (tmp_path / "rows.jsonl").read_bytes() == b""


def test_a_ward_gives_its_rows_and_no_other(base: Path, ward_build: Path,
                                            warded: tuple[Identity, dict[str, Any]],
                                            tmp_path: Path) -> None:
    town = str(warded[0])
    out = tmp_path / "rows.jsonl"
    lines = told(base, ward_build, output=out)
    rows = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines()]
    assert {(r["century"], r["shape"], r["id"], r["change"])
            for r in rows if r["shape"] != "fact"} == independent(base, ward_build)
    assert min(r["century"] for r in rows) == 300  # nothing before the ward's century
    assert {r["shape"] for r in rows} == {"event"}  # no entity and no fact
    spared = [r for r in rows if r["kind"] == "spared"]
    assert spared and all(r["change"] == "added" for r in spared)
    assert any(r["id"] == "event-the-quiet-ward" and r["change"] == "added" for r in rows)
    assert any(r["kind"] == "sack" and r["change"] == "removed" for r in rows)
    assert lines[:3] == ["Scenario entries that differ:",
                         "  added	deities deity-the-quiet-lady",
                         "  added	events event-the-quiet-ward"]
    assert "By distance from the places of the differing entries:" in lines
    listed = Counter(line.split("	")[0].strip() for line in lines
                     if line.startswith("    "))
    assert listed == Counter(r["change"] for r in rows)
    print("rows", sorted(Counter((r["shape"], r["kind"], r["change"]) for r in rows).items()))
    near = tmp_path / "near.jsonl"
    close = told(base, ward_build, near=f"{town},1", output=near)
    kept = [json.loads(line) for line in near.read_text(encoding="utf-8").splitlines()]
    assert kept and len(kept) < len(rows) and all(r["km"] <= 1 for r in kept)
    assert any(line.startswith("By distance from ") for line in close)


def test_the_same_command_twice_gives_the_same_bytes(
        base: Path, ward_build: Path, tmp_path: Path,
        capsys: pytest.CaptureFixture[str]) -> None:
    said: list[str] = []
    for name in ("first", "second"):
        out = tmp_path / f"{name}.jsonl"
        assert main(["history", "diff", str(base), str(ward_build), "--output", str(out)]) == 0
        said.append(capsys.readouterr().out + sha256(out.read_bytes()).hexdigest())
    assert said[0] == said[1] and "Century 300" in said[0]


def test_the_years_choose_the_centuries(base: Path, ward_build: Path) -> None:
    lines = told(base, ward_build, since=401, until=500)
    assert [line for line in lines if line.startswith("Century")] == ["Century 500"]


def test_facts_are_matched_by_what_they_say(tmp_path: Path) -> None:
    before, _ = write_fixture(tmp_path / "before.history")
    record = fixture_record()
    facts = record.centuries[500][2]
    deserted = next(f for f in facts if f.p is Predicate.STATE and f.v == "deserted")
    at = StandardDate(460, None, Precision.CENTURY)
    facts[facts.index(deserted)] = replace(deserted, at=at)  # another date: a change
    moved = next(f for f in record.centuries[400][2]
                 if f.p is Predicate.CAPITAL_OF and f.op is FactOp.END)
    record.centuries[400][2].remove(moved)
    record.centuries[400][2].append(replace(moved, op=FactOp.SET))  # an end is not a set
    after, _ = write_fixture(tmp_path / "after.history", record=record)
    out = tmp_path / "rows.jsonl"
    lines = told(before, after, output=out, radius_km=6000.0)
    rows = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines()]
    assert [(r["century"], r["change"], r["p"], r["op"], r["fields"]) for r in rows] == [
        (400, "removed", "capital_of", "end", []),
        (400, "added", "capital_of", "set", []),
        (500, "changed", "state", "set", ["at"]),
    ]
    assert [line for line in lines if line.startswith("Century")] == [
        "Century 400", "Century 500"]
    assert "No differing entry has a place, so the rows are not told by distance." in lines


def test_what_cannot_be_compared_is_refused(base: Path, ward_build: Path, tmp_path: Path,
                                            capsys: pytest.CaptureFixture[str]) -> None:
    other = tmp_path / "other.history"
    copytree(base, other)
    manifest = json.loads((other / MANIFEST).read_bytes())
    del manifest["build_sha256"]
    manifest["planet_sha256"] = "c" * 64
    manifest["build_sha256"] = sha256(canonical_json(manifest)).hexdigest()
    (other / MANIFEST).write_bytes(canonical_json(manifest))
    taken = tmp_path / "taken.jsonl"
    taken.write_text("mine", encoding="utf-8")
    for arguments, said in (
        ((str(base), str(other)), "different planet builds"),
        ((str(base), str(tmp_path / "none")), "not a history build"),
        ((str(base), str(ward_build), "--near", "town-0000000000zz,5"), "not a row"),
        ((str(base), str(base), "--near", "town-0000000000zz,5"), "not a row"),
        ((str(base), str(ward_build), "--from", "500", "--until", "400"), "later"),
        ((str(base), str(ward_build), "--output", str(taken)), "already exists"),
    ):
        assert main(["history", "diff", *arguments]) == 1, arguments
        assert said in capsys.readouterr().err, arguments
    assert taken.read_text(encoding="utf-8") == "mine"
