"""Many small towns close together, to ask tests of and to offer cards in (LW-G6): the world
of ``history_campaign_world.py`` and, about Hollow, 120 villages nine kilometres apart.

Those in the west are A's, those in the east B's and the last column nobody's. Every
seventeenth is given up in 125 and every twentieth founded in 131. On day 50 of 132 one in
thirteen of A's passes to B, half of them by an end and a set of the fact and half by the set
alone. Two faiths of the scenario divide the country; B's court takes the one in 90 and turns
to the other on day 20 of 131. A drought lies on the land within 30 km of Hollow for three years
from day 100 of 131.
"""

from dataclasses import replace

import numpy as np
from history_campaign_world import make_campaign_world, on
from history_knowledge_world import RADIUS_KM, World

from map_maker.history.domain.dates import Duration, DurationUnit, StandardDate
from map_maker.history.domain.ids import Identity, cell_of, generated, key_number
from map_maker.history.domain.names import NameRow
from map_maker.history.domain.record import (
    Entity,
    EntityKind,
    Event,
    EventKind,
    Fact,
    FactOp,
    Origin,
    Participant,
    Place,
    Predicate,
    Value,
)
from map_maker.history.domain.scenario import FaithEntry
from map_maker.history.domain.selectors import Point
from map_maker.history.domain.state import Snapshot, Table

COLUMNS, LINES, APART_KM = 12, 10, 9.0
SUN, MOON = Identity("faith", "the-sun"), Identity("faith", "the-moon")


def make_cards_world() -> World:
    world, rng = make_campaign_world(), np.random.default_rng(3)
    degree = np.radians(1) * RADIUS_KM
    sizes = np.exp(rng.normal(5.7, 0.9, COLUMNS * LINES))
    new: dict[int, list[dict[str, float]]] = {100: [], 200: []}
    centre = world.place("h")
    assert centre.lon is not None and centre.lat is not None

    def century(date: StandardDate) -> int:
        return (date.year + 99) // 100 * 100

    def event(name: str, kind: EventKind, date: StandardDate, where: Place,
              *who: tuple[Identity, str]) -> None:
        assert where.cell is not None
        world.ids[name] = generated("event", date.year, where.cell, len(world.ids))
        world.rows[century(date)][1].append(Event(
            world.ids[name], kind, date, None, where, tuple(Participant(*one) for one in who),
            (), None, (), Origin.GENERATED, 0.0, 0.0))

    def fact(s: str, p: Predicate, o: Identity | None, date: StandardDate, by: str,
             v: Value | None = None, op: FactOp = FactOp.SET) -> None:
        world.rows[century(date)][2].append(Fact(
            op, world.ids[s], p, o, v, date, world.ids[by], Origin.GENERATED, 0.0, 0.0))

    for n in range(COLUMNS * LINES):
        column, line = n % COLUMNS, n // COLUMNS
        x, y = (np.array([column - 5.5, line - 4.5]) + rng.uniform(-0.3, 0.3, 2)) * APART_KM
        lat = float(centre.lat + y / degree)
        lon = float(centre.lon + x / degree / np.cos(np.radians(lat)))
        name, place = f"v{n}", Place(lon, lat, cell_of(lon, lat))
        born = on(131, 5) if n % 20 == 7 else on(20 + n % 75)
        kingdom = "a" if column < 6 else "b" if column < COLUMNS - 1 else None
        assert place.cell is not None
        world.ids[name] = generated(EntityKind.TOWN, born.year, place.cell, len(world.ids))
        world.rows[century(born)][0].append(Entity(
            world.ids[name], EntityKind.TOWN, born, place, Origin.GENERATED, 0.0, 0.0, {}, ()))
        event(f"fd_{name}", EventKind.FOUNDED, born, place, (world.ids[name], "town"))
        fact(name, Predicate.STATE, None, born, f"fd_{name}", v="standing")
        if kingdom is not None:
            fact(name, Predicate.BELONGS_TO, world.ids[kingdom], born, f"fd_{name}")
        left = n % 17 == 5
        if left:
            event(f"left_{name}", EventKind.ABANDONED, on(125), place, (world.ids[name], "town"))
            fact(name, Predicate.STATE, None, on(125), f"left_{name}", v="deserted")
            if kingdom is not None:
                fact(name, Predicate.BELONGS_TO, world.ids[kingdom], on(125), f"left_{name}",
                     op=FactOp.END)
        elif kingdom == "a" and n % 13 == 3:
            event(f"won_{name}", EventKind.CONQUEST, on(132, 50), place,
                  (world.ids["b"], "attacker"), (world.ids["a"], "defender"))
            if n % 2:
                fact(name, Predicate.BELONGS_TO, world.ids["a"], on(132, 50), f"won_{name}",
                     op=FactOp.END)
            fact(name, Predicate.BELONGS_TO, world.ids["b"], on(132, 50), f"won_{name}")
        lam, phi = np.radians([lon, lat])
        near = world.planet.xyz @ [np.cos(phi) * np.cos(lam), np.cos(phi) * np.sin(lam),
                                   np.sin(phi)]
        row = {"identity": key_number(world.ids[name]), "size": float(sizes[n]),
               "node": int(np.argmax(np.where(world.planet.land, near, -2))),
               "kingdom": -1 if kingdom is None else "ab".index(kingdom), "fort": n % 9 == 0,
               "seat": 0}
        if born.year <= 100:
            new[100].append(row)
        if not left:
            new[200].append(row)

    event("parched", EventKind.DROUGHT, on(131, 100), replace(centre, km=30.0))
    events = world.rows[200][1]
    events[-1] = replace(events[-1], lasts=Duration(3, DurationUnit.YEARS))
    for faith, year, day in ((SUN, 90, None), (MOON, 131, 20)):
        event(f"creed_{year}", EventKind.COURT_CONVERTED, on(year, day), world.place("f2"),
              (world.ids["b"], "kingdom"))
        fact("b", Predicate.CREED, faith, on(year, day), f"creed_{year}")
    for year, rows in new.items():
        tables = dict(world.snapshots[year].tables)
        seats = np.isin(tables["town"].columns["identity"],
                        [key_number(world.ids[town]) for town in ("c1", "f2")])
        columns = {key: np.append(values, np.array([row[key] for row in rows], values.dtype))
                   for key, values in {**tables["town"].columns, "fort": seats,
                                       "seat": seats.astype(np.int8)}.items()}
        foe = np.isin(tables["kingdom"].columns["identity"],
                      [key_number(world.ids[kingdom]) for kingdom in "ab"])
        kingdom_columns = {**tables["kingdom"].columns,
                           "code": (foe[:, None] & foe & ~np.eye(len(foe), dtype=bool)
                                    ).astype(np.int8)}  # A and B are hostile
        first = tables["town"].rows
        road = {key: np.append(values, np.array(
            [first + n + (key == "b") if key in "ab" else 2.0 for n in range(40)], values.dtype))
            for key, values in tables["road"].columns.items()}
        belief = np.where(world.planet.xyz[:, 1] > np.sin(np.radians(centre.lon))
                          * np.cos(np.radians(centre.lat)), 1, 2)
        belief[(world.planet.xyz[:, 2] > np.sin(np.radians(30.6))) & (belief == 2)] = 0
        if year == 100:
            belief = np.where(world.planet.xyz[:, 2] > np.sin(np.radians(30.0)), belief, 0)
        place = {**tables["place"].columns, "belief": belief.astype(np.int16)}
        world.snapshots[year] = Snapshot(year, {
            **tables, "town": Table(columns), "kingdom": Table(kingdom_columns),
            "road": Table(road), "place": Table(place)})
    assert world.scenario is not None
    world.scenario = replace(world.scenario, faiths=tuple(
        FaithEntry(faith, 1, Point(centre.lon, centre.lat), None, 1.0, 100.0, 0.1, 0, 0.5, 0.5,
                   10.0, 10.0, 0.1) for faith in (SUN, MOON)),
        names=(*world.scenario.names, NameRow(SUN, "the Sun"), NameRow(MOON, "the Moon")))
    return world
