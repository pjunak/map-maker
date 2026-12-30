"""A small written history to play a campaign on (LW-G0): the one of
``history_knowledge_world.py`` and, in the campaign's first year 132 of 360 days,

- a war of B on A from day 98 to 104 that takes the town n2: B's men sack it on day 101,
  and when the war ends the town passes to B and B's court moves there. Mill was A's capital
  since 120; A's court moves back to Silverford only on day 200, so for a while the record has
  the capital of two kingdoms there;
- the house of A falls and another follows it, neither with a day;
- in 135 the town w1 is founded at a place no snapshot before 200 knows, and B is parted: the
  partition names the kingdom g, which begins in 137 with its first house. In 140 it raids
  Hollow from day 50, and the town f3 rises on day 30 already, because of that raid;
- n1 passes from A to B in the course of the century, and no event says why;
- three hundred small troubles from 128 to 137, three in four without a day.

Kingdom A is a client of B and its court holds to a faith, the Old Way. About Hollow it has
been dry since 95, in the century before, for sixty years; Wick is deserted in 150.
"""

from collections.abc import Sequence
from dataclasses import replace

import numpy as np
from history_knowledge_world import TOWNS, World, make_world

from map_maker.history.domain.calendars import LocalCalendar, Month
from map_maker.history.domain.dates import Duration, DurationUnit, Precision, StandardDate
from map_maker.history.domain.ids import Identity, key_number
from map_maker.history.domain.names import NameRow
from map_maker.history.domain.record import (
    EntityKind,
    EventKind,
    Fact,
    FactOp,
    Origin,
    Predicate,
)
from map_maker.history.domain.scenario import Calendar, Local
from map_maker.history.domain.state import Snapshot, Table

NAMES = {"h": "Hollow", "n1": "Nettle", "n2": "Mill", "w1": "Wick", "a": "Asterland",
         "b": "Brann", "g": "Gorm", "ha": "House Aster", "hc": "House Corvin",
         "hg": "House Gorm", "way": "the Old Way", "e": "Eld"}
W1 = (12.0, 29.0)


def on(year: int, day: int | None = None) -> StandardDate:
    """A date of a build: known to the day, or only about when."""
    if day is not None:
        return StandardDate(year, day, Precision.DAY)
    return StandardDate(year, None, Precision.CENTURY)


def days(count: int) -> Duration:
    return Duration(count, DurationUnit.DAYS)


def _caused(world: World, name: str, *causes: str) -> None:
    """The causes of the event written last."""
    events = world.rows[200][1]
    assert events[-1].id == world.ids[name]
    events[-1] = replace(events[-1], caused_by=tuple(world.ids[cause] for cause in causes))


def _fact(world: World, s: str, p: Predicate, o: str, at: StandardDate, by: str | None,
          op: FactOp = FactOp.SET) -> None:
    world.rows[(at.year + 99) // 100 * 100][2].append(Fact(
        op, world.ids[s], p, world.ids[o], None, at, None if by is None else world.ids[by],
        Origin.GENERATED, 0.0, 0.0))


def _thing(world: World, name: str, kind: EntityKind, born: StandardDate, at: str) -> None:
    world.thing(name, kind, born.year, at)
    entities = world.rows[(born.year + 99) // 100 * 100][0]
    entities[-1] = replace(entities[-1], born=born)


def make_campaign_world() -> World:
    world = make_world()
    _thing(world, "way", EntityKind.FAITH, on(60), "c1")
    _fact(world, "a", Predicate.CREED, "way", on(60), None)
    world.event("client", EventKind.BECAME_CLIENT, on(110), "c1",
                (("a", "client"), ("b", "overlord")))
    _fact(world, "a", Predicate.OVERLORD, "b", on(110), "client")

    world.event("dry", EventKind.DROUGHT, StandardDate(95, None, Precision.YEAR), "h", (),
                lasts=Duration(60, DurationUnit.YEARS))
    world.event("away", EventKind.COURT_MOVED, on(120), "n2", (("a", "kingdom"), ("n2", "to")))
    _fact(world, "c1", Predicate.CAPITAL_OF, "a", on(120), "away", FactOp.END)
    _fact(world, "n2", Predicate.CAPITAL_OF, "a", on(120), "away")
    world.event("war", EventKind.CONQUEST, on(132, 98), "c1",
                (("b", "attacker"), ("a", "defender")), lasts=days(6))
    world.event("mill_sack", EventKind.SACK, on(132, 101), "n2",
                (("n2", "town"), ("b", "attacker")), lasts=days(1))
    _caused(world, "mill_sack", "war")
    world.event("court", EventKind.COURT_MOVED, on(132, 104), "n2", (("b", "kingdom"),
                                                                     ("n2", "to")))
    _caused(world, "court", "war")
    _fact(world, "n2", Predicate.BELONGS_TO, "b", on(132, 104), "war")
    _fact(world, "f2", Predicate.CAPITAL_OF, "b", on(132, 104), "court", FactOp.END)
    _fact(world, "n2", Predicate.CAPITAL_OF, "b", on(132, 104), "court")
    world.event("home", EventKind.COURT_MOVED, on(132, 200), "c1", (("a", "kingdom"),
                                                                    ("c1", "to")))
    _caused(world, "home", "war")
    _fact(world, "n2", Predicate.CAPITAL_OF, "a", on(132, 200), "home", FactOp.END)
    _fact(world, "c1", Predicate.CAPITAL_OF, "a", on(132, 200), "home")

    world.event("fall", EventKind.HOUSE_FELL, on(132), "c1", (("ha", "house"), ("a", "kingdom")))
    _thing(world, "hc", EntityKind.HOUSE, on(132), "c1")
    world.event("heir", EventKind.HOUSE_BEGAN, on(132), "c1", (("hc", "house"),
                                                               ("a", "kingdom")))
    _caused(world, "heir", "fall")
    _fact(world, "a", Predicate.RULED_BY, "hc", on(132), "heir")

    _town(world, "w1", W1, on(135))
    world.event("left", EventKind.ABANDONED, on(150), "w1", (("w1", "town"),))
    world.fact("w1", Predicate.STATE, None, 150, "left", v="deserted")
    facts = world.rows[200][2]
    facts[-1] = replace(facts[-1], at=on(150))
    _fact(world, "w1", Predicate.BELONGS_TO, "a", on(150), "left", FactOp.END)
    _thing(world, "g", EntityKind.KINGDOM, on(137), "f1")
    world.event("parted", EventKind.PARTITIONED, on(135, 200), "f2",
                (("b", "kingdom"), ("g", "heir")))
    world.event("rise", EventKind.KINGDOM_BEGAN, on(137), "f1", (("g", "kingdom"),))
    _thing(world, "hg", EntityKind.HOUSE, on(137), "f1")
    world.event("first", EventKind.HOUSE_BEGAN, on(137), "f1", (("hg", "house"),
                                                                ("g", "kingdom")))
    _fact(world, "g", Predicate.RULED_BY, "hg", on(137), "first")
    world.event("gorm_raid", EventKind.RAID, on(140, 50), "h", (("h", "target"), ("g", "attacker"),
                                                                ("a", "defender")), lasts=days(10))
    world.event("early", EventKind.UNREST, on(140, 30), "f3", (("f3", "town"),))
    _caused(world, "early", "gorm_raid")
    _fact(world, "n1", Predicate.BELONGS_TO, "b", on(120), None)

    towns = [name for name in TOWNS if name != "i1"]
    for number in range(300):
        year, day = 128 + number // 30, None if number % 4 else 1 + 37 * number % 360
        world.event(f"unrest{number}", EventKind.UNREST, on(year, day),
                    towns[number % len(towns)], ((towns[number % len(towns)], "town"),))
    # What the offers of local events read beside: no town is walled, no kingdom hostile.
    for year, snapshot in world.snapshots.items():
        town, kingdom = snapshot.tables["town"], snapshot.tables["kingdom"]
        world.snapshots[year] = Snapshot(year, {
            **snapshot.tables,
            "town": Table({**town.columns, "fort": np.zeros(town.rows, dtype=bool),
                           "seat": np.zeros(town.rows, dtype=np.int8)}),
            "kingdom": Table({**kingdom.columns, "code": np.zeros(
                (kingdom.rows, kingdom.rows), dtype=np.int8)})})
    named = {world.ids[name]: shown for name, shown in NAMES.items()}
    assert world.scenario is not None
    world.scenario = replace(world.scenario, names=(
        *(row for row in world.scenario.names if row.id not in named),
        *(NameRow(identity, shown) for identity, shown in named.items())))
    return world


def make_long_world() -> World:
    """The same history in years of 400 days and with a third century: in 139 a war of B on
    A that A yields to, a raid on Hollow of one day that is turned back and, far from any
    other town, the town Fen, founded between two earthquakes at its place; a raid over the
    new year of 199, turned back too; a trouble without a day on either side of 200."""
    world = make_campaign_world()
    world.rows[300] = ([], [], [])
    world.snapshots[300] = Snapshot(300, world.snapshots[200].tables)
    raid = (("h", "target"), ("b", "attacker"), ("a", "defender"))
    _town(world, "fen", (40.0, 20.0), on(139, 50))
    world.event("quake", EventKind.EARTHQUAKE, on(139, 40), "fen", ())
    world.event("again", EventKind.EARTHQUAKE, on(139, 60), "fen", ())
    world.event("bent", EventKind.YIELDED, on(139, 100), "c1",
                (("b", "attacker"), ("a", "defender")), lasts=days(10))
    world.event("brief", EventKind.RAID_TURNED_BACK, on(139, 200), "h", raid, lasts=days(1))
    world.event("held", EventKind.RAID_TURNED_BACK, on(198, 390), "h", raid, lasts=days(20))
    for year in (200, 201):
        world.event(f"unrest_{year}", EventKind.UNREST, on(year), "h", (("h", "town"),))
    assert world.scenario is not None
    half = (Month("Thaw", 200), Month("Harvest", 200))
    world.scenario = replace(
        world.scenario, names=(*world.scenario.names, NameRow(world.ids["fen"], "Fen")),
        calendar=Calendar(400, (Local(Identity("calendar", "of-the-crown"), LocalCalendar(
            20, 1, half, era="AR"), (world.ids["a"],)),)))
    return world


def _town(world: World, name: str, at: Sequence[float], born: StandardDate) -> None:
    """A town founded in the second century, of 900 people at its end."""
    lon, lat = np.radians(at)
    target = np.array([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])
    order = np.argsort(-(world.planet.xyz @ target))
    node = next(int(n) for n in order
                if world.planet.land[n] and int(n) not in world.nodes.values())
    world.nodes[name] = node
    _thing(world, name, EntityKind.TOWN, born, name)
    world.event(f"fd_{name}", EventKind.FOUNDED, born, name, ((name, "town"),))
    world.fact(name, Predicate.STATE, None, born.year, f"fd_{name}", v="standing")
    facts = world.rows[200][2]
    facts[-1] = replace(facts[-1], at=born)
    _fact(world, name, Predicate.BELONGS_TO, "a", born, f"fd_{name}")
    snapshot = world.snapshots[200]
    town = snapshot.tables["town"].columns
    more = {"identity": key_number(world.ids[name]), "node": node, "size": 900.0, "kingdom": 0,
            "fort": False, "seat": 0}
    columns = {key: np.append(values, np.asarray([more[key]], values.dtype))
               for key, values in town.items()}
    world.snapshots[200] = Snapshot(200, {**snapshot.tables, "town": Table(columns)})
