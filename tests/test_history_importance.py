"""One importance (LW-R2): a generated row writes 0 and the knowledge tables give its
importance at a date; an authored row keeps the owner's above 0; the scenario's
``knowledge.rows`` wins over both. Pages, ``know`` and the player export read it from
``Knowledge.importance``; the search index stores none; no other code reads a row's own
value."""

import ast
import re
import sqlite3
from contextlib import closing
from dataclasses import replace
from pathlib import Path
from typing import Any, cast

import pytest
from history_ground import synthetic_ground
from history_knowledge_world import TOWNS, World, make_world, write_planet, write_world

from map_maker.cli import main
from map_maker.history.adapters.pages import PAGES, page_path
from map_maker.history.application.find import ensure_index
from map_maker.history.application.knowledge import export_player, open_knowledge
from map_maker.history.application.pages import write_build_pages
from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.knowledge import people_importance
from map_maker.history.domain.record import Entity, EntityKind, Event, Origin
from map_maker.history.domain.scenario import Scenario
from map_maker.history.domain.state import Snapshot, Table
from map_maker.history.pipeline import step, town_records
from map_maker.history.pipeline.knowledge import Observer
from map_maker.history.pipeline.world import World as StepWorld

ROOT = Path(__file__).resolve().parents[1]
HISTORY = ROOT / "src/map_maker/history"
SECRET = "3c" * 32
YEAR = StandardDate(200, None, Precision.YEAR)
IMPORTANCE = re.compile(r"^  importance ([0-9.]+), as it is now$", re.MULTILINE)
LINK = re.compile(r"\]\(([^)]+)\)")

# The files that may read a row's own ``.importance``: they serialize rows, copy the
# owner's value onto its row, take the precedence, read the formula's own values or check
# a row's or a scenario entry's own field.
READERS = frozenset({
    "adapters/record_files.py", "adapters/scenario_files.py", "pipeline/authored.py",
    "pipeline/knowledge.py", "domain/knowledge.py", "application/knowledge.py",
    "pipeline/player.py", "domain/record.py", "domain/scenario.py",
})


@pytest.fixture(scope="module")
def world() -> World:
    return make_world()


@pytest.fixture(scope="module")
def planet(world: World, tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, str]:
    """A folder holding the planet build every build of these tests names."""
    folder = tmp_path_factory.mktemp("importance")
    return folder, write_planet(world, folder / "planet")


def _build(world: World, planet: tuple[Path, str], name: str,
           years: tuple[int, ...] = (100, 200)) -> Path:
    return write_world(world, planet[0] / f"{name}.history", planet[1], years)


def _grown_home(world: World) -> World:
    """The world with its home town of 300 people at 100 (6,000 at 200): it grows past
    the small town n2 (2,800 and 3,000)."""
    snap = world.snapshots[100]
    town = snap.tables["town"]
    size = town["size"].copy()
    size[list(TOWNS).index("h")] = 300.0
    snapshots = {**world.snapshots, 100: Snapshot(100, {**snap.tables, "town": Table(
        {**town.columns, "size": size})})}
    return replace(world, snapshots=snapshots)


def _know(build: Path, world: World, row: Identity, date: str,
          capsys: pytest.CaptureFixture[str]) -> float:
    assert main(["history", "know", str(build), str(row), "--home", str(world.ids["n1"]),
                 "--date", date]) == 0
    found = IMPORTANCE.search(capsys.readouterr().out)
    assert found is not None
    return float(found[1])


def _holds(build: Path, world: World) -> set[str]:
    page = (build / PAGES / page_path(world.ids["a"])).read_text(encoding="utf-8")
    line = next(line for line in page.splitlines() if line.startswith("| Holds |"))
    return set(LINK.findall(line))


def test_a_town_follows_its_people_across_snapshots(
        world: World, planet: tuple[Path, str], tmp_path: Path,
        capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> None:
    """The home town's row writes no importance of its own; in ``know`` and on the pages
    it weighs the people of the snapshot of the date."""
    from map_maker.history.pipeline import pages

    grown = _grown_home(world)
    home = grown.ids["h"]
    (row,) = [e for e in grown.rows[100][0] if e.id == home]
    whole = _build(grown, planet, "grown")
    first = _build(grown, planet, "grown-first", (100,))
    assert _know(whole, grown, home, "150", capsys) == pytest.approx(
        people_importance(300.0), abs=5e-4)
    assert _know(whole, grown, home, "200", capsys) == pytest.approx(
        people_importance(6_000.0), abs=5e-4)
    assert row.importance not in (people_importance(300.0), people_importance(6_000.0))
    monkeypatch.setattr(pages, "MAX_LISTED", 2)  # the two greatest towns of kingdom A
    write_build_pages(first, planet=grown.planet)
    write_build_pages(whole, planet=grown.planet)
    town = {name: f"../{page_path(grown.ids[name])}" for name in ("c1", "n2", "h")}
    assert {town["c1"], town["n2"]} <= _holds(first, grown) and town["h"] not in _holds(
        first, grown)
    assert {town["c1"], town["h"]} <= _holds(whole, grown) and town["n2"] not in _holds(
        whole, grown)


def _ward(world: World, *, importance: float, origin: Origin = Origin.AUTHORED,
          given: float | None = None) -> World:
    """The world with the owner's ward written with ``importance`` and ``origin``, and
    ``knowledge.rows`` giving it ``given``."""
    ward = world.ids["ward"]
    entities, events, facts = world.rows[200]
    rows = {**world.rows, 200: (entities, [replace(e, importance=importance, origin=origin)
                                           if e.id == ward else e for e in events], facts)}
    scenario = world.scenario
    assert scenario is not None
    if given is not None:
        knowledge = cast(dict[str, Any], scenario.knowledge)
        scenario = replace(scenario, knowledge={**knowledge, "rows": (
            *knowledge["rows"], {"id": str(ward), "importance": given})})
    return replace(world, rows=rows, scenario=scenario)


def _ward_importance(build: Path, world: World, capsys: pytest.CaptureFixture[str]
                     ) -> tuple[float, float, float]:
    """The ward's importance at 200 as the pages take it (``values``), as ``know`` prints
    it and as the player export takes it (the assessment)."""
    ward = world.ids["ward"]
    opened = open_knowledge(build, planet=world.planet)
    values = opened.knowledge.importance(YEAR).values()[ward]
    assessed = opened.knowledge.assess(Observer((world.ids["h"],), YEAR))
    return values, _know(build, world, ward, "200", capsys), float(
        assessed.importance[assessed.of(ward)])


def test_an_authored_importance_is_the_owners(
        world: World, planet: tuple[Path, str], capsys: pytest.CaptureFixture[str]) -> None:
    owned = _build(_ward(world, importance=0.7), planet, "owned")
    values, known, assessed = _ward_importance(owned, world, capsys)
    assert values == assessed == 0.7 and known == pytest.approx(0.7)
    ward_page = Path(page_path(world.ids["ward"])).name
    capital = owned / PAGES / page_path(world.ids["c1"])
    write_build_pages(owned, planet=world.planet, least_importance=0.69)
    assert ward_page in capital.read_text(encoding="utf-8")
    write_build_pages(owned, planet=world.planet, least_importance=0.71)
    assert ward_page not in capital.read_text(encoding="utf-8")
    export_player(owned, [str(world.ids["h"])], "200", planet[0] / "owned.player",
                  secret=SECRET, planet=world.planet)

    # Written as 0 it is not set: the tables give it, as they give a generated row.
    unset = _ward_importance(_build(_ward(world, importance=0.0), planet, "unset"), world,
                             capsys)
    table = _ward_importance(_build(_ward(world, importance=0.0, origin=Origin.GENERATED),
                                    planet, "table"), world, capsys)
    assert unset == table and unset[0] != 0.7

    # The scenario's knowledge.rows wins over both.
    given = _ward_importance(_build(_ward(world, importance=0.7, given=0.4), planet,
                                    "given"), world, capsys)
    assert given[0] == given[2] == 0.4 and given[1] == pytest.approx(0.4)


def test_the_step_writes_no_importance_and_refuses_one(monkeypatch: pytest.MonkeyPatch
                                                        ) -> None:
    scenario = Scenario("synthetic")
    world = StepWorld.of(synthetic_ground(), scenario)
    work = step.century(Snapshot.empty(0), world, scenario, 100)
    rows = [row for written in work.dated.values()
            for row in (*written.entities, *written.events, *written.facts)]
    assert rows and {row.importance for row in rows if row.origin is Origin.GENERATED} == {0.0}
    entity = town_records.entity

    def important(kind: EntityKind, identity: Identity, born: Event) -> Entity:
        return replace(entity(kind, identity, born), importance=0.3)

    monkeypatch.setattr(town_records, "entity", important)
    with pytest.raises(ValueError, match=r"Stage history\.(town-sites|houses) wrote the "
                                         r"generated row (town|house)-\S+ with importance 0\.3"):
        step.century(Snapshot.empty(0), world, scenario, 100)


def _columns(index: Path) -> dict[str, set[str]]:
    with closing(sqlite3.connect(index)) as connection:
        return {table: {str(row[1]) for row in connection.execute(f"PRAGMA table_info({table})")}
                for table in ("entity", "event")}


def test_the_index_stores_no_importance(world: World, planet: tuple[Path, str]) -> None:
    build = _build(world, planet, "indexed")
    index, written = ensure_index(build, radius_km=world.planet.radius_km)
    exported = export_player(build, [str(world.ids["h"])], "200",
                             planet[0] / "indexed.player", secret=SECRET, planet=world.planet)
    assert written
    for columns in (_columns(index), _columns(exported.folder / "index.sqlite")):
        assert all("secrecy" in found and "importance" not in found
                   for found in columns.values())


def _reads(path: Path) -> list[int]:
    """The lines of ``path`` that read an attribute ``importance``, not as a call (a call
    is ``Knowledge.importance``, the one function)."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    called = {id(node.func) for node in ast.walk(tree) if isinstance(node, ast.Call)}
    return [node.lineno for node in ast.walk(tree)
            if isinstance(node, ast.Attribute) and node.attr == "importance"
            and isinstance(node.ctx, ast.Load) and id(node) not in called]


def test_no_code_reads_a_rows_own_importance_but_the_precedence() -> None:
    found = {path.relative_to(HISTORY).as_posix(): _reads(path)
             for path in sorted(HISTORY.rglob("*.py"))}
    assert {name: lines for name, lines in found.items()
            if lines and name not in READERS} == {}
    assert {name for name in READERS if not found.get(name)} == set()  # no stale entry
