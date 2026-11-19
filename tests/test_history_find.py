"""Search of a history build (LW-C3), on the small hand-written record of the pages."""

import json
import shutil
import sqlite3
from collections.abc import Callable
from contextlib import closing
from dataclasses import replace
from hashlib import sha256
from math import asin, cos, radians, sin, sqrt
from pathlib import Path

import pytest
from test_history_pages import Record, fixture_record, fixture_scenario, write_fixture

from map_maker.cli import main
from map_maker.history.adapters.build_files import MANIFEST, BuildFileError, read_build
from map_maker.history.adapters.index import INDEX, PENDING, Near, SearchIndex, last_year
from map_maker.history.adapters.scenario_files import scenario_from_bytes
from map_maker.history.application.find import Found, ensure_index, find, parse_near, question
from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.names import NAMES_STAGE, NameRow
from map_maker.history.domain.record import Predicate
from map_maker.history.domain.text import PAGES_STAGE
from map_maker.history.pipeline.pages import Book, CenturyRows, naming
from map_maker.terrain.domain.seeds import stage_seed

RADIUS = 6000.0


@pytest.fixture(scope="module")
def built(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, Record]:
    build, record = write_fixture(tmp_path_factory.mktemp("find") / "fixture.history")
    ensure_index(build, radius_km=RADIUS)
    return build, record


def _ask(build: Path, words: str = "", *, kind: str | None = None, since: int | None = None,
         until: int | None = None, near: Near | None = None, linked: Identity | None = None,
         at: int | None = None) -> Found:
    return find(build, words, kind=kind, since=since, until=until, near=near, linked=linked,
                at=at, radius_km=RADIUS)


def _ids(found: Found) -> list[Identity]:
    return [hit.id for hit in found.rows]


def _named(record: Record, *names: str) -> set[Identity]:
    return {record.ids[name] for name in names}


def _in_order(found: Found) -> None:
    keys = [(hit.date.sort_key(), str(hit.id)) for hit in found.rows]
    assert keys == sorted(keys)


def _facts(found: Found) -> set[tuple[str, str, str]]:
    return {(str(f.s), f.p.value, str(f.o) if f.o is not None else json.dumps(f.v))
            for f in found.facts}


def _hashes(build: Path) -> dict[str, str]:
    return {path.relative_to(build).as_posix(): sha256(path.read_bytes()).hexdigest()
            for path in sorted(build.rglob("*")) if path.is_file()}


# Questions


def test_words_find_names_titles_places_and_the_owners_text(built: tuple[Path, Record]) -> None:
    build, record = built
    found = _ask(build, "Silverford")
    # The town, the events it takes part in, and those that happened at or near it.
    assert set(_ids(found)) == _named(record, "t2", "f2", "hb3", "bc", "cr", "lo", "cq", "sk",
                                      "cm2", "pe")
    _in_order(found)
    assert [hit.id for hit in _ask(build, "SILVER").rows] == _ids(found)  # starts of words
    town = next(hit for hit in found.rows if hit.id == record.ids["t2"])
    assert (town.kind, town.name, town.date) == ("town", "Silverford",
                                                 StandardDate(25, None, Precision.CENTURY))
    titles = {hit.id: hit.name for hit in found.rows}
    assert titles[record.ids["sk"]] == "Sack of Silverford"
    assert titles[record.ids["pe"]] == "Pestilence near Silverford"
    assert _ids(_ask(build, "tolls river")) == [record.ids["b"]]  # the owner's text
    assert _ids(_ask(build, "burned")) == [record.ids["sk"]]
    assert _ids(_ask(build, "silverford sack")) == [record.ids["sk"]]  # every word
    assert _ids(_ask(build, "court moved")) == [record.ids["cm1"], record.ids["cm2"]]
    assert _ids(_ask(build, '"pestilence" OR NEAR(x)')) == []  # no query language
    assert set(_ids(_ask(build, "Silverford", kind="event"))) == set(_ids(found)) - {
        record.ids["t2"]}


def test_names_and_titles_are_those_of_the_pages(built: tuple[Path, Record]) -> None:
    build, record = built
    history = read_build(build)
    scenario = scenario_from_bytes((build / "scenario.resolved.json").read_bytes())
    centuries = [CenturyRows(year, tuple(e), tuple(v), tuple(f))
                 for year, (e, v, f) in sorted(record.centuries.items())]
    names = naming(scenario, (e for c in centuries for e in c.entities),
                   (f for c in centuries for f in c.facts),
                   stage_seed(history.seed, NAMES_STAGE), RADIUS)
    book = Book(centuries, names, named=(row.id for row in scenario.names),
                texts={row.id: row.text for row in scenario.text},
                seed=stage_seed(history.seed, PAGES_STAGE),
                days_per_year=scenario.calendar.days_per_year, radius_km=RADIUS)
    with closing(sqlite3.connect(build / INDEX)) as db:
        indexed = dict(db.execute("SELECT id, name FROM text").fetchall())
    assert len(indexed) == 30
    assert indexed == {str(identity): book.name(identity) for identity in record.ids.values()}


def test_kinds(built: tuple[Path, Record]) -> None:
    build, record = built
    assert _ids(_ask(build, kind="town")) == [record.ids[t] for t in ("t1", "t2", "t3", "t4",
                                                                        "t5")]
    assert _ids(_ask(build, kind="founded")) == [record.ids[f] for f in ("f1", "f2", "f3", "f4",
                                                                          "f5")]
    assert set(_ids(_ask(build, kind="house"))) == _named(record, "h1", "h2", "h3")
    events = _ask(build, kind="event")
    assert len(events.rows) == 20 and {hit.id.kind for hit in events.rows} == {"event"}
    _in_order(events)
    assert _ids(_ask(build, kind="eruption")) == []


def test_time(built: tuple[Path, Record]) -> None:
    build, record = built
    assert set(_ids(_ask(build, until=30))) == _named(record, "t1", "t2", "a", "f1", "f2",
                                                      "kb_a")
    # A house that fell in 230 is gone by 300; a town abandoned in 450 is still there.
    assert set(_ids(_ask(build, since=300, until=400))) == _named(
        record, "t1", "t2", "t3", "t4", "t5", "a", "b", "h2", "h3", "cq", "sk", "cm2")
    assert set(_ids(_ask(build, kind="town", since=451))) == _named(record, "t1", "t2", "t3",
                                                                    "t5")
    abandoned = next(hit for hit in _ask(build, kind="town").rows if hit.id == record.ids["t4"])
    assert abandoned.ended == StandardDate(450, None, Precision.CENTURY)
    # A pestilence of two years from 470 lasts into 471, not 472.
    assert _ids(_ask(build, kind="pestilence", since=471)) == [record.ids["pe"]]
    assert _ids(_ask(build, kind="pestilence", since=472)) == []
    assert last_year(StandardDate(340, 128, Precision.DAY),
                     StandardDate(340, 131, Precision.DAY)) == 340
    assert last_year(StandardDate(340, 300, Precision.DAY),
                     StandardDate(341, 1, Precision.DAY)) == 340


def _km(a: tuple[float, float], b: tuple[float, float]) -> float:
    (lon1, lat1), (lon2, lat2) = (map(radians, a), map(radians, b))
    h = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return 2 * RADIUS * asin(sqrt(h))


def test_near_a_place_on_the_planets_radius(built: tuple[Path, Record]) -> None:
    build, record = built
    town = (60.1, 26.1)
    # The sack and the conquest happened at the town, so they take its position.
    assert set(_ids(_ask(build, near=parse_near("60.1,26.1,5")))) == _named(
        record, "t2", "f2", "cq", "sk")
    gap = _km(town, (60.0, 26.0))  # the smaller kingdom's seat, 14 km away
    assert 13 < gap < 15
    at_kingdom = _named(record, "b", "h3", "kb_b", "hb3", "bc", "cr", "lo", "pe")
    inside = set(_ids(_ask(build, near=parse_near(f"60.1,26.1,{gap + 0.01}"))))
    outside = set(_ids(_ask(build, near=parse_near(f"60.1,26.1,{gap - 0.01}"))))
    assert at_kingdom <= inside and not at_kingdom & outside
    assert set(_ids(_ask(build, near=parse_near("60.1,26.1,20"), kind="kingdom"))) == {
        record.ids["b"]}


def test_everything_linked_to_an_identity(built: tuple[Path, Record]) -> None:
    build, record = built
    # Its founding, the events that set and ended its facts, those it took part in, and
    # the kingdoms its facts name.
    assert set(_ids(_ask(build, linked=record.ids["t2"]))) == _named(
        record, "f2", "kb_b", "hb3", "cq", "sk", "cm2", "a", "b")
    assert set(_ids(_ask(build, linked=record.ids["b"], kind="town"))) == _named(
        record, "t2", "t4", "t5")
    assert set(_ids(_ask(build, linked=record.ids["cq"]))) == _named(
        record, "t2", "a", "b", "sk", "cm2")  # what it names, changed and caused
    assert _ids(_ask(build, linked=Identity("town", "nowhere"))) == []


def test_what_held_at_a_date(built: tuple[Path, Record]) -> None:
    build, record = built
    ids = {name: str(identity) for name, identity in record.ids.items()}
    found = _ask(build, linked=record.ids["a"], at=300)
    assert found.rows == ()
    assert _facts(found) == {(ids["t1"], "belongs_to", ids["a"]),
                             (ids["t3"], "belongs_to", ids["a"]),
                             (ids["t3"], "capital_of", ids["a"]),
                             (ids["a"], "ruled_by", ids["h2"])}
    # Facts that changed in a year held in it, both the old and the new.
    changed = _facts(_ask(build, linked=record.ids["a"], at=232))
    assert (ids["t1"], "capital_of", ids["a"]) in changed
    assert (ids["t3"], "capital_of", ids["a"]) in changed
    town = _ask(build, linked=record.ids["t2"], at=340)
    assert _facts(town) == {(ids["t2"], "state", '"standing"'),
                            (ids["t2"], "belongs_to", ids["b"]),
                            (ids["t2"], "belongs_to", ids["a"]),
                            (ids["t2"], "capital_of", ids["b"])}
    since = {(f.p, f.o): (f.since, f.until) for f in town.facts}
    assert since[Predicate.BELONGS_TO, record.ids["b"]] == (
        StandardDate(45, None, Precision.CENTURY), StandardDate(340, 140, Precision.DAY))
    assert since[Predicate.BELONGS_TO, record.ids["a"]] == (
        StandardDate(340, 140, Precision.DAY), None)
    late = _ask(build, kind="town", at=500)
    assert len(late.facts) == 12
    assert (ids["t4"], "state", '"deserted"') in _facts(late)
    assert (ids["t4"], "state", '"standing"') not in _facts(late)
    assert _facts(_ask(build, "Silverford", at=500)) == {
        (ids["t2"], "state", '"standing"'), (ids["t2"], "belongs_to", ids["a"])}
    names = {(f.s_name, f.o_name) for f in _ask(build, "Silverford", at=500).facts}
    assert ("Silverford", None) in names


# The index as a cache


def test_a_deleted_index_is_written_again_with_the_same_answers(tmp_path: Path) -> None:
    build, record = write_fixture(tmp_path / "fixture.history")
    questions: list[Callable[[], Found]] = [
        lambda: _ask(build, "Silverford"), lambda: _ask(build, kind="town"),
        lambda: _ask(build, since=300, until=400),
        lambda: _ask(build, near=parse_near("60.1,26.1,5")),
        lambda: _ask(build, linked=record.ids["t2"]),
        lambda: _ask(build, linked=record.ids["a"], at=300)]
    first = [ask() for ask in questions]
    assert first[0].written and not any(found.written for found in first[1:])
    (build / INDEX).unlink()
    again = [ask() for ask in questions]
    assert again[0].written
    assert [(f.rows, f.facts) for f in again] == [(f.rows, f.facts) for f in first]


def test_the_index_is_not_in_the_manifest_and_changes_no_hashed_file(tmp_path: Path) -> None:
    build, _ = write_fixture(tmp_path / "fixture.history")
    before = _hashes(build)
    manifest = (build / MANIFEST).read_text(encoding="utf-8")
    path, written = ensure_index(build, radius_km=RADIUS)
    assert written and path == build / INDEX and path.is_file()
    assert not (build / PENDING).exists()
    after = _hashes(build)
    assert set(after) - set(before) == {INDEX}
    assert {name: after[name] for name in before} == before
    assert INDEX not in manifest and "index" not in json.loads(manifest)["files"]
    history = read_build(build)
    for century in history.centuries:
        for name, file in century.files.items():
            assert after[f"{century.folder}/{name}"] == file.sha256
    with SearchIndex(path) as index:
        assert index.build_sha256 == history.build_sha256 and index.radius_km == RADIUS
    assert ensure_index(build, radius_km=RADIUS) == (path, False)


def test_an_index_of_another_build_is_written_again(tmp_path: Path) -> None:
    first, _ = write_fixture(tmp_path / "first.history")
    record = fixture_record()
    renamed = replace(fixture_scenario(record), names=(NameRow(record.ids["t2"], "Goldford"),))
    second, _ = write_fixture(tmp_path / "second.history", renamed)
    ensure_index(first, radius_km=RADIUS)
    shutil.copyfile(first / INDEX, second / INDEX)
    found = _ask(second, "Goldford")
    assert found.written and _ids(found)[:1] == [record.ids["f2"]]
    assert _ids(_ask(second, "Silverford")) == []
    with SearchIndex(second / INDEX) as index:
        assert index.build_sha256 == read_build(second).build_sha256
    (second / INDEX).write_bytes(b"not a database")
    assert ensure_index(second, radius_km=RADIUS)[1]
    assert ensure_index(second, radius_km=RADIUS + 1)[1]  # another planet radius


def test_a_failed_index_leaves_none(tmp_path: Path) -> None:
    build, _ = write_fixture(tmp_path / "fixture.history")
    events = build / "centuries" / "0400" / "events.jsonl"
    events.write_bytes(events.read_bytes().replace(b"sack", b"raid"))
    with pytest.raises(BuildFileError, match="missing or changed"):
        ensure_index(build, radius_km=RADIUS)
    assert not (build / INDEX).exists() and not (build / PENDING).exists()


# Checks and the command


def test_questions_are_checked() -> None:
    with pytest.raises(ValueError, match="Give words"):
        question()
    with pytest.raises(ValueError, match="holds no word"):
        question("?!")
    with pytest.raises(ValueError, match="not a kind"):
        question(kind="castle")
    with pytest.raises(ValueError, match="the first is later"):
        question(since=500, until=400)
    with pytest.raises(ValueError, match="does not go with a span"):
        question(at=300, since=200)
    for text in ("60,26", "a,b,c", "60,26,0", "60,95,10"):
        with pytest.raises(ValueError):
            parse_near(text)
    assert question("Silver-ford's", kind="event").words == ("Silver", "ford", "s")


def test_the_command(built: tuple[Path, Record], tmp_path: Path,
                     capsys: pytest.CaptureFixture[str]) -> None:
    build, record = built
    assert main(["history", "find", str(build), "sack", "--kind", "sack"]) == 0
    out = capsys.readouterr().out.splitlines()
    assert out == [f"{record.ids['sk']}\tsack\tSack of Silverford\t340, day 128", "1 found."]
    assert main(["history", "find", str(build), "--kind", "town", "--from", "451",
                 "--near", "58.1,25.1,1"]) == 0
    assert capsys.readouterr().out.splitlines()[1:] == ["1 found."]
    assert main(["history", "find", str(build), "--linked", str(record.ids["t4"]),
                 "--at", "500"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[-1] == "2 found."
    assert any(line.startswith(f"{record.ids['t4']}\tstate\tdeserted\t")
               and line.endswith("\tfrom about 450") for line in lines)
    belongs = next(line for line in lines if "\tbelongs_to\t" in line).split("\t")
    assert belongs[2] == str(record.ids["b"]) and belongs[3].endswith("Belongs to: " + next(
        hit.name for hit in _ask(build, kind="kingdom").rows if hit.id == record.ids["b"]))
    for arguments in (["--kind", "castle"], [], ["--near", "60,26"], ["--linked", "x"],
                      ["--at", "300", "--from", "200"]):
        assert main(["history", "find", str(build), *arguments]) == 1
        assert "Search failed" in capsys.readouterr().err
    assert main(["history", "find", str(tmp_path), "x"]) == 1
    assert "Search failed" in capsys.readouterr().err
    other, _ = write_fixture(tmp_path / "other.history")
    assert main(["history", "find", str(other), "x"]) == 1  # no planet build for the radius
    assert "Search failed" in capsys.readouterr().err
