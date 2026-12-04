"""The player export against a twin world (LW-R9).

Each pair is two builds of the small written history of the knowledge tests that differ
only in rows the observer (the home ``h``) does not get, and in nothing that follows
from them for the observer. Their player exports, made with one secret, must be the same
bytes: rows, names, calendars, map data, pages and the search index. Only the manifest's
``build_sha256``, the hash of the game master's build, and ``knowledge_sha256``, the hash of
the knowledge settings (whose ``rows`` name hidden rows by their true identities), may
differ: they identify the game master's inputs and can be checked only by whoever holds
them. A scan for named
strings cannot see a leak by a count, an order, a place made coarse or a statistic of the
index; a byte comparison of twins does.

Before the exports are compared, every pair is checked: each row in which the two records
differ is one this observer's export withholds in both builds, and so is every scenario
row or snapshot entry the pair names as changed; a pair of what the levels cut away names
the rows the export gets and the level that cuts the changed part.
"""

import json
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from history_knowledge_world import World, make_world, write_world

from map_maker.history.adapters.player_export import MANIFEST
from map_maker.history.application.knowledge import (
    export_player,
    observer_of,
    open_knowledge,
)
from map_maker.history.domain.calendars import Festival, Month
from map_maker.history.domain.dates import Duration, DurationUnit, Precision, StandardDate
from map_maker.history.domain.ids import Identity, generated, key_number
from map_maker.history.domain.knowledge import Level
from map_maker.history.domain.names import NameRow
from map_maker.history.domain.record import (
    Effect,
    EntityKind,
    Event,
    EventKind,
    Fact,
    FactOp,
    Lever,
    Origin,
    Participant,
    Place,
    Predicate,
)
from map_maker.history.domain.scenario import Deity, Local, TextRow
from map_maker.history.domain.state import Snapshot, Table
from map_maker.history.pipeline.player import select

SECRET = "3c" * 32


def _year(year: int, day: int | None = None) -> StandardDate:
    return StandardDate(year, day, Precision.DAY if day is not None else Precision.YEAR)


def _node(world: World, lon: float, lat: float) -> int:
    """The land node nearest a point that holds no town of the world."""
    phi, lam = np.radians(lat), np.radians(lon)
    target = np.array([np.cos(phi) * np.cos(lam), np.cos(phi) * np.sin(lam), np.sin(phi)])
    used = set(world.nodes.values())
    order = np.argsort(-(world.planet.xyz @ target))
    return next(int(n) for n in order if world.planet.land[n] and int(n) not in used)


def _place_at(world: World, name: str, lon: float, lat: float) -> Place:
    world.nodes[name] = _node(world, lon, lat)
    return world.place(name)


def _replace_row(world: World, name: str, **changes: Any) -> None:
    identity = world.ids[name]
    for entities, events, _facts in world.rows.values():
        for n, entity in enumerate(entities):
            if entity.id == identity:
                entities[n] = replace(entity, **changes)
                return
        for n, event in enumerate(events):
            if event.id == identity:
                events[n] = replace(event, **changes)
                return
    raise AssertionError(f"no row {name}")


def _snapshot(world: World, year: int, change: Callable[[dict[str, dict[str, Any]]], None]
              ) -> None:
    tables = {name: dict(table.columns) for name, table in world.snapshots[year].tables.items()}
    change(tables)
    world.snapshots[year] = Snapshot(year, {name: Table(columns)
                                            for name, columns in tables.items()})


def _scenario(world: World, **changes: Any) -> None:
    assert world.scenario is not None
    world.scenario = replace(world.scenario, **changes)


# The changes, one kind of withheld row each. Each returns the identities of the scenario
# rows or snapshot entries it changed, which must be withheld as well.


def hidden_entity(world: World) -> list[Identity]:
    """An order far in the east that no road reaches."""
    world.thing("guild", EntityKind.ORDER, 170, "f3", attrs={"sub_kind": "guild"})
    return []


def hidden_town(world: World) -> list[Identity]:
    """A second town on the island of C, founded in 150, on the map of 200."""
    place = _place_at(world, "i2", 40.0, -82.0)
    assert place.cell is not None
    town = generated(EntityKind.TOWN, 150, place.cell, len(world.ids))
    world.ids["i2"] = town
    world.rows[200][0].append(replace(next(e for e in world.rows[100][0]
                                           if e.id == world.ids["i1"]),
                                      id=town, born=_year(150), where=place))
    world.event("fd_i2", EventKind.FOUNDED, _year(150), "i2", (("i2", "town"),),
                effects=(Effect(Lever.SITE, town, {"found": True}),))
    world.fact("i2", Predicate.STATE, None, 150, "fd_i2", v="standing")
    world.fact("i2", Predicate.BELONGS_TO, "c", 150, "fd_i2")

    def add(tables: dict[str, dict[str, Any]]) -> None:
        towns = tables["town"]
        towns["identity"] = np.append(towns["identity"], np.uint64(key_number(town)))
        towns["node"] = np.append(towns["node"], np.int64(world.nodes["i2"]))
        towns["size"] = np.append(towns["size"], 9_000.0)
        towns["kingdom"] = np.append(towns["kingdom"], towns["kingdom"][-1])

    _snapshot(world, 200, add)
    return [town]


def hidden_event(world: World) -> list[Identity]:
    """A pestilence in the far eastern town in 175."""
    world.event("plague", EventKind.PESTILENCE, _year(175), "f3", (("f3", "town"),),
                effects=(Effect(Lever.PEOPLE, world.ids["f3"], {"share": 0.2}),))
    return []


def hidden_event_content(world: World) -> list[Identity]:
    """The hidden sack takes more, later in its year, for longer."""
    _replace_row(world, "sack", start=_year(188, 140), lasts=Duration(6, DurationUnit.DAYS),
                 effects=(Effect(Lever.TOWN_DAMAGE, world.ids["f1"], {"share": 0.6}),))
    return []


def hidden_participant(world: World) -> list[Identity]:
    """The secret kingdom that A ended began five years later, so it is another row."""
    d = next(e for e in world.rows[200][0] if e.id == world.ids["d"])
    assert d.where.cell is not None
    later = generated(EntityKind.KINGDOM, 115, d.where.cell, 999)
    _replace_row(world, "d", id=later, born=_year(115))
    _replace_row(world, "end_d", who=(Participant(later, "kingdom"),
                                      Participant(world.ids["a"], "taker")))
    world.ids["d"] = later
    _scenario(world, knowledge={"rows": ({"id": str(later), "importance": 0.7,
                                          "secrecy": 0.9},)})
    return [later]


def fact_of_a_hidden_row(world: World) -> list[Identity]:
    """The far eastern town lies in ruins from 170."""
    world.fact("f3", Predicate.STATE, None, 170, v="ruined")
    return []


def fact_on_a_hidden_object(world: World) -> list[Identity]:
    """A known town of A joins the hidden cult."""
    world.fact("n2", Predicate.MEMBER_OF, "cult", 165)
    return []


def fact_no_longer_holding(world: World) -> list[Identity]:
    """B, known but not in detail, was a client of the empire from 60 to 140."""
    world.fact("b", Predicate.OVERLORD, "e", 60)
    world.fact("b", Predicate.OVERLORD, "e", 140, op=FactOp.END)
    return []


def fact_of_a_rumour(world: World) -> list[Identity]:
    """The empire, which the home knows by rumour, was golden from 90."""
    world.fact("e", Predicate.STATE, None, 90, v="golden")
    return []


def scenario_row(world: World) -> list[Identity]:
    """A second deity no one in the world serves."""
    assert world.scenario is not None
    other = Identity("deity", "the-hidden-one")
    _scenario(world, deities=(*world.scenario.deities, Deity(other)))
    return [other]


def hidden_name(world: World) -> list[Identity]:
    """The far eastern town is called Thornwick, also where the calendars name it."""
    scenario = world.scenario
    assert scenario is not None
    names = tuple(replace(row, name="Thornwick") if row.id == world.ids["f3"] else row
                  for row in scenario.names)
    lowlands, crown = scenario.calendar.local
    calendar = replace(scenario.calendar, local=(
        replace(lowlands, calendar=replace(lowlands.calendar, era="Thornwick")),
        replace(crown, calendar=replace(crown.calendar, festivals=(
            Festival("Feast of Thornwick", 2, 1),)))))
    _scenario(world, names=names, calendar=calendar)
    return [world.ids["f3"]]


def owner_text(world: World) -> list[Identity]:
    """Another note of the game master's on the home, and a text for players on the far
    eastern town."""
    scenario = world.scenario
    assert scenario is not None
    text = tuple(replace(row, text="The home hides a smugglers' cellar.")
                 if row.id == world.ids["h"] else row for row in scenario.text)
    assert not next(row for row in text if row.id == world.ids["h"]).players
    _scenario(world, text=(*text, TextRow(world.ids["f3"], "Its walls are black stone.",
                                          players=True)))
    return [world.ids["f3"]]


def hidden_calendar(world: World) -> list[Identity]:
    """The people's calendar, which counts from a hidden town, has other months, and C
    keeps a calendar of its own."""
    scenario = world.scenario
    assert scenario is not None
    lowlands, crown = scenario.calendar.local
    lowlands = replace(lowlands, calendar=replace(lowlands.calendar, months=(
        Month("Bloom", 120), Month("Fall", 240))))
    island = Local(Identity("calendar", "of-the-ice"), replace(
        crown.calendar, months=(Month("Long Night", 360),), week=(), festivals=(),
        era="IC"), (world.ids["c"],))
    _scenario(world, calendar=replace(scenario.calendar, local=(lowlands, crown, island)))
    return [world.ids["c"]]


def hidden_map(world: World) -> list[Identity]:
    """C holds less of its island and its city is smaller."""
    island = world.planet.xyz[:, 2] < -0.97
    towns = list(world.nodes)

    def change(tables: dict[str, dict[str, Any]]) -> None:
        kingdom = np.array(tables["place"]["kingdom"])
        kingdom[island] = -1
        tables["place"]["kingdom"] = kingdom
        people = np.array(tables["place"]["people"])
        people[island] = 0.0
        tables["place"]["people"] = people
        size = np.array(tables["town"]["size"])
        size[towns.index("i1")] = 15_000.0
        tables["town"]["size"] = size

    _snapshot(world, 100, change)
    _snapshot(world, 200, change)
    return [world.ids["c"], world.ids["i1"]]


def cut_detail(world: World) -> list[Identity]:
    """What the levels cut away: the day of a known raid, how the empire, a rumour,
    began, and the effect of the founding of the capital, also a rumour."""
    _replace_row(world, "gate", start=_year(190, 200))
    empire = next(e for e in world.rows[100][0] if e.id == world.ids["e"])
    _replace_row(world, "e", attrs={**empire.attrs, "began": "seized"})
    _replace_row(world, "fd_c1", effects=(Effect(Lever.SITE, world.ids["c1"],
                                                 {"found": True, "walls": 2}),))
    return []


def the_future(world: World) -> list[Identity]:
    """For an export of 185: the raid at the gate falls later in 190, the home is
    renamed in 190, a known town burns in 192, and the great city is larger in 200."""
    _replace_row(world, "gate", start=_year(190, 200))
    _scenario(world, names=(*world.scenario.names,  # pyright: ignore[reportOptionalMemberAccess]
                            NameRow(world.ids["n1"], "Newbrook", start=190)))
    world.fact("n1", Predicate.STATE, None, 192, v="burned")

    def larger(tables: dict[str, dict[str, Any]]) -> None:
        size = np.array(tables["town"]["size"])
        size[list(world.nodes).index("f2")] = 350_000.0
        tables["town"]["size"] = size

    _snapshot(world, 200, larger)
    return []


def open_ground_event(world: World) -> None:
    """In both twins: a skirmish of B against A on open ground near the home in 185."""
    place = _place_at(world, "field", 10.6, 30.9)
    assert place.cell is not None
    identity = generated("event", 185, place.cell, len(world.ids))
    world.ids["skirmish"] = identity
    world.rows[200][1].append(Event(
        identity, EventKind.BATTLE, _year(185, 50), Duration(1, DurationUnit.DAYS), place,
        (Participant(world.ids["b"], "attacker"), Participant(world.ids["a"], "defender")),
        (), None, (), Origin.GENERATED, 0.2, 0.0))


def hidden_thing_on_open_ground(world: World) -> list[Identity]:
    """A cult has its hidden shrine where the skirmish was fought."""
    place = world.place("field")
    assert place.cell is not None
    shrine = generated(EntityKind.ORDER, 160, place.cell, len(world.ids))
    world.ids["shrine"] = shrine
    cult = next(e for e in world.rows[200][0] if e.id == world.ids["cult"])
    world.rows[200][0].append(replace(cult, id=shrine, where=place))
    return []


@dataclass(frozen=True)
class Pair:
    change: Callable[[World], list[Identity]]
    date: str = "200"
    common: Callable[[World], None] | None = None
    cut: tuple[tuple[str, Level], ...] = ()
    """Rows the export gets whose changed part their level cuts away, with that level."""


PAIRS = {pair.change.__name__: pair for pair in (
    Pair(hidden_entity), Pair(hidden_town), Pair(hidden_event), Pair(hidden_event_content),
    Pair(hidden_participant, cut=(("end_d", Level.DETAILED),)),
    Pair(fact_of_a_hidden_row), Pair(fact_on_a_hidden_object), Pair(fact_no_longer_holding),
    Pair(fact_of_a_rumour), Pair(scenario_row), Pair(hidden_name), Pair(owner_text),
    Pair(hidden_calendar), Pair(hidden_map),
    Pair(cut_detail, cut=(("gate", Level.KNOWN), ("e", Level.RUMOUR), ("fd_c1", Level.RUMOUR))),
    Pair(the_future, date="185"),
    Pair(hidden_thing_on_open_ground, common=open_ground_event),
)}


@dataclass(frozen=True)
class Twin:
    build: Path
    world: World
    export: Path


def _twin(world: World, folder: Path, date: str) -> Twin:
    folder.mkdir(parents=True)
    build = write_world(world, folder / "world.history")  # the planet is given to the export
    export = export_player(build, [str(world.ids["h"])], date, folder / "out" / "party.player",
                           secret=SECRET, planet=world.planet).folder
    return Twin(build, world, export)


@pytest.fixture(scope="module", params=sorted(PAIRS))
def pair(request: pytest.FixtureRequest, tmp_path_factory: pytest.TempPathFactory
         ) -> tuple[Pair, Twin, Twin, list[Identity]]:
    found = PAIRS[request.param]
    first, second = make_world(), make_world()
    if found.common is not None:
        found.common(first)
        found.common(second)
    changed = found.change(second)
    folder = tmp_path_factory.mktemp(request.param)
    return (found, _twin(first, folder / "first", found.date),
            _twin(second, folder / "second", found.date), changed)


def _exported(twin: Twin, date: str) -> tuple[dict[Identity, Level], list[Fact]]:
    """The rows, with their levels, and the facts this observer's export gets from a
    twin's build."""
    opened = open_knowledge(twin.build, planet=twin.world.planet)
    assessment = opened.knowledge.assess(observer_of(opened, [str(twin.world.ids["h"])], date))
    selection = select(assessment, bytes.fromhex(SECRET))
    return dict(selection.levels), [fact for fact, _ in selection.facts]


def _rows(world: World) -> tuple[dict[Identity, object], Counter[Fact]]:
    rows: dict[Identity, object] = {}
    facts: Counter[Fact] = Counter()
    for entities, events, found in world.rows.values():
        rows.update((row.id, row) for row in (*entities, *events))
        facts.update(found)
    return rows, facts


def test_every_difference_of_a_pair_is_withheld(
        pair: tuple[Pair, Twin, Twin, list[Identity]]) -> None:
    found, first, second, changed = pair
    rows_a, facts_a = _rows(first.world)
    rows_b, facts_b = _rows(second.world)
    differing = {i for i in {*rows_a, *rows_b} if rows_a.get(i) != rows_b.get(i)}
    facts = list((facts_a - facts_b) + (facts_b - facts_a))
    assert differing or facts or changed or first.world.scenario != second.world.scenario
    cut = {first.world.ids[name]: level for name, level in found.cut}
    assert set(cut) <= differing
    for twin in (first, second):
        exported, exported_facts = _exported(twin, found.date)
        assert {i: exported.get(i) for i in cut} == cut
        shown = set(exported) & ((differing - set(cut)) | set(changed))
        assert not shown, shown
        assert not [fact for fact in facts if fact in exported_facts]


def _files(folder: Path) -> dict[str, bytes]:
    return {path.relative_to(folder).as_posix(): path.read_bytes()
            for path in sorted(folder.rglob("*")) if path.is_file()}


def test_twins_give_the_same_export(pair: tuple[Pair, Twin, Twin, list[Identity]]) -> None:
    _, first, second, _ = pair
    files_a, files_b = _files(first.export), _files(second.export)
    manifest_a = json.loads(files_a.pop(MANIFEST))
    manifest_b = json.loads(files_b.pop(MANIFEST))
    assert manifest_a.pop("build_sha256") != manifest_b.pop("build_sha256")
    del manifest_a["knowledge_sha256"], manifest_b["knowledge_sha256"]
    assert sorted(files_a) == sorted(files_b)
    assert [name for name in files_a if files_a[name] != files_b[name]] == []
    assert manifest_a == manifest_b
