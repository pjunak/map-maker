"""The player export against a twin world (LW-R9).

Each pair is two builds of the small written history of the knowledge tests that differ
only in rows the observer (the home ``h``) does not get, and in nothing that follows
from them for the observer. Their player exports, made with one secret, must be the same
bytes: the manifest, rows, names, calendars, map data, pages and the search index. A scan
for named strings cannot see a leak by a count, an order, a place made coarse or a
statistic of the index; a byte comparison of twins does.

Before the exports are compared, every pair is checked to be twins: each row and fact in
which the two records differ is one this observer's export withholds in both builds, and
so is every scenario row or snapshot entry the pair names as changed; the rows the export
gets have the same levels in both; the snapshots agree on every kingdom, town and road
players get and on the land of those kingdoms; the scenarios agree on every row of
something players get; and every exported row has the same game master's names (formula
and owner's). A pair of what the levels cut away names the rows the export gets and the
level that cuts the changed part. A difference that reaches something the home knows is
not a twin, and the check, not the byte comparison, refuses it.
"""

import json
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass, fields, replace
from math import cos
from pathlib import Path
from typing import Any, cast

import numpy as np
import pytest
from history_campaign_world import make_campaign_world
from history_knowledge_world import (
    PEOPLE,
    RADIUS_KM,
    World,
    make_world,
    write_planet,
    write_world,
)

from map_maker.cli import main
from map_maker.history.adapters.player_export import MANIFEST
from map_maker.history.application.knowledge import (
    export_campaign,
    export_player,
    observer_of,
    open_knowledge,
)
from map_maker.history.domain.calendars import Month
from map_maker.history.domain.dates import Duration, DurationUnit, Precision, StandardDate
from map_maker.history.domain.ids import Identity, generated, generated_of, key_number
from map_maker.history.domain.knowledge import Level, opaque
from map_maker.history.domain.names import NAMES_STAGE, NameRow
from map_maker.history.domain.record import (
    Effect,
    Entity,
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
from map_maker.history.domain.scenario import Deity, Local, Scenario, TextRow
from map_maker.history.domain.state import Snapshot, Table
from map_maker.history.pipeline.knowledge import unit
from map_maker.history.pipeline.pages import naming
from map_maker.history.pipeline.player import select
from map_maker.terrain.domain.seeds import stage_seed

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


def _hide(world: World, identity: Identity) -> None:
    """The scenario's knowledge row that keeps ``identity`` from the home."""
    assert world.scenario is not None
    rows = world.scenario.knowledge["rows"]
    assert isinstance(rows, tuple)
    _scenario(world, knowledge={"rows": (*rows, {"id": str(identity), "importance": 0.0,
                                                  "secrecy": 0.99})})


def _entity(world: World, name: str, kind: EntityKind, year: int, where: Place) -> Identity:
    cell = where.cell if where.cell is not None else world.place("h").cell
    assert cell is not None
    identity = generated(kind, year, cell, len(world.ids))
    world.ids[name] = identity
    world.rows[(year + 99) // 100 * 100][0].append(Entity(
        identity, kind, _year(year), where, Origin.GENERATED, 0.3, 0.0, {}, ()))
    return identity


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


def hidden_village_and_stronghold(world: World) -> list[Identity]:
    """A village and a stronghold by the far eastern town, from 150."""
    world.thing("hamlet", EntityKind.VILLAGE, 150, "f3")
    world.thing("keep", EntityKind.STRONGHOLD, 150, "f3")
    return []


def hidden_person(world: World) -> list[Identity]:
    """A person of A's house who lives in the far eastern town."""
    world.thing("spy", EntityKind.PERSON, 150, "f3")
    world.fact("spy", Predicate.MEMBER_OF, "ha", 150)
    return []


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


def a_plot(world: World) -> None:
    """In both twins: the detailed raid of 120 was caused by a hidden plot of B's in 110."""
    world.event("plot", EventKind.CUSTOM, _year(110), "f3", (("b", "plotter"),))
    _hide(world, world.ids["plot"])
    _replace_row(world, "raid", caused_by=(world.ids["plot"],))


def hidden_cause(world: World) -> list[Identity]:
    """The hidden plot that caused the raid began on another day and lasted two years."""
    _replace_row(world, "plot", start=_year(110, 90), lasts=Duration(2, DurationUnit.YEARS))
    return []


def a_war(world: World) -> None:
    """In both twins: the detailed raid of 120 is a part of a hidden war of B's."""
    world.event("war", EventKind.CUSTOM, _year(118), "f3", (("b", "attacker"),),
                lasts=Duration(5, DurationUnit.YEARS))
    _hide(world, world.ids["war"])
    _replace_row(world, "raid", part_of=world.ids["war"])


def hidden_whole(world: World) -> list[Identity]:
    """The hidden war that the raid is a part of lasted longer and took its toll of B."""
    _replace_row(world, "war", lasts=Duration(9, DurationUnit.YEARS),
                 effects=(Effect(Lever.PEOPLE, world.ids["b"], {"share": 0.1}),))
    return []


def a_cellar(world: World) -> None:
    """In both twins: a hidden cellar at the home, and a meeting of A's held there in
    175, placed only by the cellar."""
    cellar = _entity(world, "cellar", EntityKind.SITE, 160, Place(at=world.ids["h"]))
    _hide(world, cellar)
    place = world.place("h")
    assert place.cell is not None
    meeting = generated("event", 175, place.cell, len(world.ids))
    world.ids["meeting"] = meeting
    world.rows[200][1].append(Event(
        meeting, EventKind.CUSTOM, _year(175), None, Place(at=cellar),
        (Participant(world.ids["a"], "host"),), (), None, (), Origin.GENERATED, 0.2, 0.0))


def place_through_a_hidden_site(world: World) -> list[Identity]:
    """The hidden cellar lies at the nearby village town, not at the home."""
    _replace_row(world, "cellar", where=Place(at=world.ids["n1"]))
    return []


def fact_of_a_hidden_row(world: World) -> list[Identity]:
    """The far eastern town lies in ruins from 170."""
    world.fact("f3", Predicate.STATE, None, 170, v="ruined")
    return []


def fact_on_a_hidden_object(world: World) -> list[Identity]:
    """A known town of A joins the hidden cult."""
    world.fact("n2", Predicate.MEMBER_OF, "cult", 165)
    return []


def known_fact_after_a_hidden_one(world: World) -> list[Identity]:
    """A known town of A belongs to the hidden cult from 165: a fact the home does not get,
    so it does not end the town's belonging to A that the home knows."""
    world.fact("n2", Predicate.BELONGS_TO, "cult", 165)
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


def hidden_renaming(world: World) -> list[Identity]:
    """The game master's secret: a known town of A was renamed in 170, by a renaming the
    home does not get (its own secrecy, written by the owner, keeps it hidden)."""
    world.rows[200][2].append(Fact(FactOp.SET, world.ids["n1"], Predicate.NAMED, None,
                                   "Gallowmere", _year(170), None, Origin.AUTHORED, 0.0, 0.99))
    return []


def renaming_of_a_hidden_town(world: World) -> list[Identity]:
    """The far eastern town was renamed in 170."""
    world.fact("f3", Predicate.NAMED, None, 170, v="Cinderhold")
    return []


def scenario_row(world: World) -> list[Identity]:
    """A second deity no one in the world serves."""
    assert world.scenario is not None
    other = Identity("deity", "the-hidden-one")
    _scenario(world, deities=(*world.scenario.deities, Deity(other)))
    return [other]


def hidden_name(world: World) -> list[Identity]:
    """The far eastern town is called Thornwick, not Ashgrove as the people's era and the
    crown's feast are, and the island city Frostmere, not Thaw as the crown's first month
    is: a calendar players get is shown as written, whatever hidden thing bears its
    names."""
    scenario = world.scenario
    assert scenario is not None
    renamed = {world.ids["f3"]: "Thornwick", world.ids["i1"]: "Frostmere"}
    _scenario(world, names=tuple(replace(row, name=renamed[row.id]) if row.id in renamed
                                 else row for row in scenario.names))
    return [world.ids["f3"], world.ids["i1"]]


def a_guild(world: World) -> None:
    """In both twins: the hidden guild of ``hidden_entity``."""
    hidden_entity(world)


def hidden_name_in_players_text(world: World) -> list[Identity]:
    """The hidden guild is called Tolls, a word of the owner's text for players."""
    assert world.scenario is not None
    _scenario(world, names=(*world.scenario.names, NameRow(world.ids["guild"], "Tolls")))
    return [world.ids["guild"]]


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
    """C, which the home does not know, keeps a calendar of its own."""
    scenario = world.scenario
    assert scenario is not None
    lowlands, crown = scenario.calendar.local
    island = Local(Identity("calendar", "of-the-ice"), replace(
        crown.calendar, months=(Month("Long Night", 360),), week=(), festivals=(),
        era="IC"), (world.ids["c"],))
    _scenario(world, calendar=replace(scenario.calendar, local=(lowlands, crown, island)))
    return [world.ids["c"], island.id]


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


def hidden_kingdom_ahead(world: World) -> list[Identity]:
    """A kingdom far in the east, founded in 160, which the home does not know, stands
    first in the kingdom table of 200, ahead of those it knows, and holds land no one
    else does."""
    kingdom = world.thing("g", EntityKind.KINGDOM, 160, "f3", attrs={"began": "founded"})
    _hide(world, kingdom)
    columns = world.snapshots[200].tables["place"].columns
    free = world.planet.land & (np.asarray(columns["kingdom"]) < 0) \
        & (world.planet.xyz @ unit(120.0, 20.0) > cos(600 / RADIUS_KM))
    assert free.any()

    def ahead(tables: dict[str, dict[str, Any]]) -> None:
        for name, column in tables["kingdom"].items():
            first = key_number(kingdom) if name == "identity" else (
                -1 if name in ("lord", "league", "capital") else 0)
            tables["kingdom"][name] = np.concatenate(
                (np.array([first], dtype=column.dtype), column))
        held = np.asarray(tables["place"]["kingdom"])
        held = np.where(held >= 0, held + 1, -1)
        held[free] = 0
        tables["place"]["kingdom"] = held.astype(np.int32)
        towns = np.asarray(tables["town"]["kingdom"])
        tables["town"]["kingdom"] = np.where(towns >= 0, towns + 1, -1).astype(np.int32)

    _snapshot(world, 200, ahead)
    return [kingdom]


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
    world.fact("h", Predicate.NAMED, None, 191, v="Highwater")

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


def hidden_site_on_open_ground(world: World) -> list[Identity]:
    """A hidden site, a place of the kinds whose cells are told exactly, where the
    skirmish was fought."""
    site = _entity(world, "site", EntityKind.SITE, 160, world.place("field"))
    _hide(world, site)
    return [site]


@dataclass(frozen=True)
class Pair:
    change: Callable[[World], list[Identity]]
    date: str = "200"
    common: Callable[[World], None] | None = None
    cut: tuple[tuple[str, Level], ...] = ()
    """Rows the export gets whose changed part their level cuts away, with that level."""
    shown: tuple[tuple[str, Level], ...] = ()
    """Rows the export gets that the pair is about, with their level in both twins."""


PAIRS = {pair.change.__name__: pair for pair in (
    Pair(hidden_entity), Pair(hidden_town), Pair(hidden_village_and_stronghold),
    Pair(hidden_person), Pair(hidden_event), Pair(hidden_event_content),
    Pair(hidden_participant, cut=(("end_d", Level.DETAILED),)),
    Pair(hidden_cause, common=a_plot, shown=(("raid", Level.DETAILED),)),
    Pair(hidden_whole, common=a_war, shown=(("raid", Level.DETAILED),)),
    Pair(place_through_a_hidden_site, common=a_cellar, shown=(("meeting", Level.DETAILED),)),
    Pair(fact_of_a_hidden_row), Pair(fact_on_a_hidden_object),
    Pair(known_fact_after_a_hidden_one, shown=(("n2", Level.KNOWN),)),
    Pair(fact_no_longer_holding), Pair(fact_of_a_rumour),
    Pair(hidden_renaming, shown=(("n1", Level.KNOWN),)), Pair(renaming_of_a_hidden_town),
    Pair(scenario_row), Pair(hidden_name),
    Pair(hidden_name_in_players_text, common=a_guild,
         shown=(("c1", Level.KNOWN),)),
    Pair(owner_text), Pair(hidden_calendar), Pair(hidden_map),
    Pair(hidden_kingdom_ahead, shown=(("a", Level.DETAILED), ("b", Level.KNOWN))),
    Pair(cut_detail, cut=(("gate", Level.KNOWN), ("e", Level.RUMOUR), ("fd_c1", Level.RUMOUR))),
    Pair(the_future, date="185"),
    Pair(hidden_thing_on_open_ground, common=open_ground_event),
    Pair(hidden_site_on_open_ground, common=open_ground_event,
         shown=(("skirmish", Level.DETAILED),)),
)}


@dataclass(frozen=True)
class Twin:
    build: Path
    world: World
    export: Path | None


def _twin(world: World, folder: Path, date: str, *, export: bool = True) -> Twin:
    folder.mkdir(parents=True)
    build = write_world(world, folder / "world.history")  # the planet is given to the export
    if not export:
        return Twin(build, world, None)
    found = export_player(build, [str(world.ids["h"])], date, folder / "out" / "party.player",
                          secret=SECRET, planet=world.planet).folder
    return Twin(build, world, found)


def _worlds(pair: Pair) -> tuple[World, World, list[Identity]]:
    first, second = make_world(), make_world()
    if pair.common is not None:
        pair.common(first)
        pair.common(second)
    return first, second, pair.change(second)


@pytest.fixture(scope="module", params=sorted(PAIRS))
def pair(request: pytest.FixtureRequest, tmp_path_factory: pytest.TempPathFactory
         ) -> tuple[Pair, Twin, Twin, list[Identity]]:
    found = PAIRS[request.param]
    first, second, changed = _worlds(found)
    folder = tmp_path_factory.mktemp(request.param)
    return (found, _twin(first, folder / "first", found.date),
            _twin(second, folder / "second", found.date), changed)


# The check that a pair is twins


@dataclass(frozen=True)
class Gets:
    """What this observer's export gets from a twin's build: rows with their levels,
    facts, and renamings."""

    levels: dict[Identity, Level]
    facts: list[Fact]
    named: list[Fact]


def _gets(twin: Twin, date: str) -> Gets:
    opened = open_knowledge(twin.build, planet=twin.world.planet)
    assessment = opened.knowledge.assess(observer_of(opened, [str(twin.world.ids["h"])], date))
    selection = select(assessment, bytes.fromhex(SECRET))
    return Gets(dict(selection.levels), [fact for fact, _ in selection.facts],
                list(selection.named))


def _rows(world: World) -> tuple[dict[Identity, object], Counter[Fact]]:
    rows: dict[Identity, object] = {}
    facts: Counter[Fact] = Counter()
    for entities, events, found in world.rows.values():
        rows.update((row.id, row) for row in (*entities, *events))
        facts.update(found)
    return rows, facts


def _known_snapshot(snapshot: Snapshot, known: set[Identity]) -> dict[str, object]:
    """What a snapshot holds of what players get: the rows of known kingdoms and towns
    (a kingdom by identity, never by its place in the table), the roads between known
    towns, the kingdom of every node and every value of a node a known kingdom holds."""
    tables = snapshot.tables
    kingdom_columns = tables["kingdom"].columns
    kingdoms = [generated_of(EntityKind.KINGDOM, int(n)) for n in kingdom_columns["identity"]]

    def kingdom(k: int) -> Identity | None:
        return kingdoms[k] if k >= 0 and kingdoms[k] in known else None

    found: dict[str, object] = {"kingdom": {
        kingdoms[k]: {name: np.asarray(column)[k].item()
                      for name, column in sorted(kingdom_columns.items())}
        for k in range(len(kingdoms)) if kingdoms[k] in known}}
    town_columns = tables["town"].columns
    towns = [generated_of(EntityKind.TOWN, int(n)) for n in town_columns["identity"]]
    found["town"] = {towns[t]: (int(town_columns["node"][t]), float(town_columns["size"][t]),
                                kingdom(int(town_columns["kingdom"][t])))
                     for t in range(len(towns)) if towns[t] in known}
    road = tables["road"].columns
    found["road"] = sorted((str(towns[int(a)]), str(towns[int(b)]), float(hours))
                           for a, b, hours in zip(road["a"], road["b"], road["hours"],
                                                  strict=True)
                           if towns[int(a)] in known and towns[int(b)] in known)
    held = [kingdom(int(k)) for k in tables["place"].columns["kingdom"]]
    found["place.kingdom"] = held
    nodes = [n for n, k in enumerate(held) if k is not None]
    found["place"] = {name: np.asarray(column)[nodes].tolist()
                      for name, column in sorted(tables["place"].columns.items())
                      if name != "kingdom"}
    assert set(tables) == {"place", "kingdom", "town", "road"}
    return found


def _known_scenario(scenario: Scenario, known: set[Identity], year: int) -> dict[str, object]:
    """What a scenario holds of what players get: every row of something they get (a
    calendar by its users; text only when marked for players; a name only from a year up
    to the date), and every value that is no row."""
    found: dict[str, object] = {}
    for field in fields(scenario):
        value: Any = getattr(scenario, field.name)
        if field.name == "calendar":
            value = replace(value, local=tuple(local for local in value.local
                                               if known & set(local.used_by)))
        elif field.name == "text":
            value = tuple(row for row in value if row.players and row.id in known)
        elif field.name == "names":
            value = tuple(row for row in value if row.id in known
                          and (row.start is None or row.start <= year))
        elif field.name == "knowledge":
            value = {key: tuple(row for row in rows if Identity.parse(row["id"]) in known)
                     if key == "rows" else rows for key, rows in value.items()}
        elif isinstance(value, tuple):
            rows = cast(tuple[Any, ...], value)
            if rows and hasattr(rows[0], "id"):
                value = tuple(row for row in rows if row.id in known)
        found[field.name] = value
    return found


def _names(world: World, known: set[Identity], year: int
           ) -> dict[Identity, tuple[str | None, ...]]:
    """The game master's names of the rows players get, by every people and by none: the
    formula's and the owner's (a renaming inside history is a fact, compared as a row)."""
    scenario = world.scenario
    assert scenario is not None
    entities = [entity for found, _, _ in world.rows.values() for entity in found]
    facts = [fact for _, _, found in world.rows.values() for fact in found]
    names = naming(scenario, entities, facts, stage_seed(scenario.seed, NAMES_STAGE), RADIUS_KM)

    def name(identity: Identity, reader: Identity | None) -> str | None:
        try:
            return names.lookup(identity, reader, year)
        except (LookupError, ValueError):
            return None

    return {identity: (name(identity, PEOPLE), name(identity, None)) for identity in known}


def twin_problems(pair: Pair, first: Twin, second: Twin, changed: list[Identity]) -> list[str]:
    """Why two builds are not twins for the export of ``pair``: empty when every
    difference is withheld and reaches nothing the home gets."""
    labels = {identity: name for twin in (first, second) for name, identity in
              twin.world.ids.items()}

    def label(identity: Identity) -> str:
        return labels.get(identity, str(identity))

    problems: list[str] = []
    gets = _gets(first, pair.date), _gets(second, pair.date)
    if gets[0].levels != gets[1].levels:
        problems.append("levels: " + ", ".join(sorted(
            label(i) for i in {*gets[0].levels, *gets[1].levels}
            if gets[0].levels.get(i) != gets[1].levels.get(i))))
    known = {*gets[0].levels, *gets[1].levels}
    rows_a, facts_a = _rows(first.world)
    rows_b, facts_b = _rows(second.world)
    differing = {i for i in {*rows_a, *rows_b} if rows_a.get(i) != rows_b.get(i)}
    facts = list((facts_a - facts_b) + (facts_b - facts_a))
    cut = {first.world.ids[name]: level for name, level in pair.cut}
    problems += [f"row {label(i)}" for i in sorted(known & ((differing - set(cut))
                                                            | set(changed)), key=label)]
    problems += [f"fact {label(f.s)} {f.p.value}" for f in facts
                 if any(f in found.facts or f in found.named for found in gets)]
    year = int(pair.date)
    for snapshot in sorted(first.world.snapshots):
        if snapshot > year:
            continue  # the state at the end of a century after the date is the future
        a = _known_snapshot(first.world.snapshots[snapshot], known)
        b = _known_snapshot(second.world.snapshots[snapshot], known)
        problems += [f"snapshot {snapshot} {key}" for key in a if a[key] != b[key]]
    assert first.world.scenario is not None and second.world.scenario is not None
    a = _known_scenario(first.world.scenario, known, year)
    b = _known_scenario(second.world.scenario, known, year)
    problems += [f"scenario {key}" for key in a if a[key] != b[key]]
    a_names, b_names = _names(first.world, known, year), _names(second.world, known, year)
    problems += [f"name of {label(i)}" for i in sorted(known, key=label)
                 if a_names[i] != b_names[i]]
    return problems


def test_every_difference_of_a_pair_is_withheld(
        pair: tuple[Pair, Twin, Twin, list[Identity]]) -> None:
    found, first, second, changed = pair
    rows_a, facts_a = _rows(first.world)
    rows_b, facts_b = _rows(second.world)
    assert rows_a != rows_b or facts_a != facts_b or changed \
        or first.world.scenario != second.world.scenario
    for twin in (first, second):
        gets = _gets(twin, found.date)
        for name, level in (*found.cut, *found.shown):
            assert gets.levels.get(twin.world.ids[name]) == level, name
    assert {first.world.ids[name] for name, _ in found.cut} <= {
        i for i in {*rows_a, *rows_b} if rows_a.get(i) != rows_b.get(i)}
    assert twin_problems(found, first, second, changed) == []


def _files(folder: Path) -> dict[str, bytes]:
    return {path.relative_to(folder).as_posix(): path.read_bytes()
            for path in sorted(folder.rglob("*")) if path.is_file()}


def test_twins_give_the_same_export(pair: tuple[Pair, Twin, Twin, list[Identity]]) -> None:
    _, first, second, _ = pair
    assert first.export is not None and second.export is not None
    files_a, files_b = _files(first.export), _files(second.export)
    assert MANIFEST in files_a
    assert sorted(files_a) == sorted(files_b)
    assert [name for name in files_a if files_a[name] != files_b[name]] == []


# Pairs that are not twins: their difference reaches something the home knows.


def hidden_town_takes_a_known_name(world: World) -> list[Identity]:
    """A hidden town of year 1 whose formula name is that of the great city f2, which the
    home knows: the older town keeps the name, so f2's formula gives it another. A known
    entity's formula name is its own (the one exception to the rule), so the city's name
    differs between the builds and they are not twins."""
    world.nodes["x"] = 7781  # found by searching the formula's draws for f2's name
    place = world.place("x")
    assert place.cell is not None
    town = generated(EntityKind.TOWN, 1, place.cell, 13238)
    world.ids["x"] = town
    template = next(e for e in world.rows[100][0] if e.id == world.ids["i1"])
    world.rows[100][0].append(replace(template, id=town, born=_year(1), where=place))
    _hide(world, town)
    return [town]


def hidden_map_grows_a_known_town(world: World) -> list[Identity]:
    """C holds less of its island, and the great city f2, which the home knows, grows."""
    changed = hidden_map(world)

    def bigger(tables: dict[str, dict[str, Any]]) -> None:
        size = np.array(tables["town"]["size"])
        size[list(world.nodes).index("f2")] = 900_000.0
        tables["town"]["size"] = size

    _snapshot(world, 200, bigger)
    return changed


def known_town_renamed(world: World) -> list[Identity]:
    """The owner calls the capital, which the home knows, Goldford."""
    assert world.scenario is not None
    _scenario(world, names=tuple(replace(row, name="Goldford") if row.id == world.ids["c1"]
                                 else row for row in world.scenario.names))
    return []


@pytest.mark.parametrize(("change", "problems"), [
    (hidden_town_takes_a_known_name, ["name of f2"]),
    (hidden_map_grows_a_known_town, ["levels: fd_f2", "snapshot 200 town"]),
    (known_town_renamed, ["scenario names", "name of c1"]),
])
def test_a_difference_that_reaches_the_known_is_no_twin(
        change: Callable[[World], list[Identity]], problems: list[str], tmp_path: Path) -> None:
    pair = Pair(change)
    first, second, changed = _worlds(pair)
    assert twin_problems(pair, _twin(first, tmp_path / "first", pair.date, export=False),
                         _twin(second, tmp_path / "second", pair.date, export=False),
                         changed) == problems


# Renamings inside history


def test_a_renaming_players_get_is_shown_from_its_date(tmp_path: Path) -> None:
    """The home was renamed Highwater in 170 by a renaming it gets: an export of 200 calls
    it so, with the year the name holds from; an export of 165 holds the name nowhere."""
    world = make_world()
    world.fact("h", Predicate.NAMED, None, 170, v="Highwater")
    build = write_world(world, tmp_path / "world.history")
    home = [str(world.ids["h"])]
    later = export_player(build, home, "200", tmp_path / "later.player", secret=SECRET,
                          planet=world.planet).folder
    earlier = export_player(build, home, "165", tmp_path / "earlier.player", secret=SECRET,
                            planet=world.planet).folder
    key = bytes.fromhex(SECRET)
    me, reader = str(opaque(world.ids["h"], key)), str(opaque(PEOPLE, key))
    names = [json.loads(line) for line in
             (later / "names.jsonl").read_text(encoding="utf-8").splitlines()]
    assert {"id": me, "name": "Highwater", "by": reader} in names
    assert {"id": me, "name": "Highwater", "from": 170} in names
    page = later / "pages" / "town" / f"{me.partition('-')[2]}.md"
    assert "Highwater" in page.read_text(encoding="utf-8")
    assert [name for name, data in _files(earlier).items() if b"Highwater" in data] == []


def test_players_notice_nothing_ahead(tmp_path: Path) -> None:
    """Two campaigns, one with the war of the next days put off: their player versions are
    the same files until the day it breaks out in one of them. Then the war is all that
    differs in the rows."""
    world = make_campaign_world()
    build = write_world(world, tmp_path / "vale.history", write_planet(world, tmp_path / "planet"))
    ids = {name: str(identity) for name, identity in world.ids.items()}

    def run(*words: object) -> None:
        assert main(["history", "campaign", *map(str, words)]) == 0

    folders = [tmp_path / name for name in ("as-built", "put-off")]
    for folder in folders:
        run("new", build, "--output", folder, "--date", "132/81", "--place", ids["h"],
            "--secret", "5a" * 32)
    run("forecast", folders[1], "--shift", ids["war"], "+20")

    def exported(date: str) -> list[dict[str, bytes]]:
        found: list[dict[str, bytes]] = []
        for folder in folders:
            run("advance", folder, date)
            output = tmp_path / date.replace("/", "-") / folder.name
            output.parent.mkdir(exist_ok=True)
            export_campaign(folder, output, planet=world.planet)
            found.append({path.relative_to(output).as_posix(): path.read_bytes()
                          for path in output.rglob("*") if path.is_file()})
        return found

    first, second = exported("132/97")
    assert first == second and len(first) > 10
    first, second = exported("132/98")
    rows = [{line for name, data in files.items() if name.endswith("events.jsonl")
             for line in data.decode("utf-8").splitlines()} for files in (first, second)]
    more, = rows[0] - rows[1]
    assert rows[1] < rows[0] and json.loads(more)["kind"] == "conquest"
    assert all(first[name] == second[name] for name in second
               if name.endswith(("facts.jsonl", "entities.jsonl", "state.npz")))
