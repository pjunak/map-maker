"""The tests asked of the towns of a day (LW-K1), on the many small towns of
``history_cards_world.py``: against a slow answer worked out town by town from the rows, and
against what the written history says of single towns."""

import math
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from history_cards_world import MOON, SUN, make_cards_world
from history_knowledge_world import World, write_planet, write_world

from map_maker.history.adapters.build_files import read_snapshot
from map_maker.history.adapters.ground import read_land
from map_maker.history.application.campaign import new_campaign
from map_maker.history.application.places import read_places
from map_maker.history.application.reading import Reading, open_campaign, read
from map_maker.history.domain.dates import first_day
from map_maker.history.domain.ids import Identity, key_number
from map_maker.history.domain.record import EventKind, Predicate
from map_maker.history.domain.selectors import Point
from map_maker.history.pipeline import towns
from map_maker.history.pipeline.places import NONE, TESTS, Answer, Places, ask, binds, check
from map_maker.history.pipeline.places import in_kingdom as holds_in_kingdom

DAYS = 360


@dataclass
class Opened:
    world: World
    build: Path
    folder: Path
    reading: Reading
    places: Places

    def ask(self, **tests: object) -> Answer:
        check(tests)
        return ask(self.places, tests, np.full(len(self.places.on), self.places.day))

    def names(self, answer: Answer) -> set[str]:
        known = {identity: name for name, identity in self.world.ids.items()}
        return {known[self.places.towns[n]] for n in self.places.on[answer.ok]}

    def found(self, answer: Answer, slot: str, town: str, things: tuple[Identity, ...]) -> str:
        """What a test found for a town, by its name in the world."""
        row = int(np.flatnonzero(
            self.places.on == self.places.town_index[self.world.ids[town]])[0])
        assert answer.ok[row]
        thing = things[int(answer.found[slot][row])]
        return next((name for name, of in self.world.ids.items() if of == thing), str(thing))


def _open(world: World, build: Path, folder: Path, date: str) -> Opened:
    new_campaign(build, folder, date, world.ids["h"])
    campaign, opened, scenario = open_campaign(folder)
    reading = read(campaign, {}, opened, scenario)
    return Opened(world, build, folder, reading, read_places(reading, scenario))


@pytest.fixture(scope="module")
def there(tmp_path_factory: pytest.TempPathFactory) -> Callable[[str], Opened]:
    """The world as a campaign begun on a day has it."""
    world, folder = make_cards_world(), tmp_path_factory.mktemp("places")
    build = write_world(world, folder / "vale.history", write_planet(world, folder / "planet"))
    kept: dict[str, Opened] = {}

    def opened(date: str) -> Opened:
        if date not in kept:
            kept[date] = _open(world, build, folder / date.replace("/", "-"), date)
        return kept[date]

    return opened


class Slow:
    """The tests answered for one town at a time, from what holds in the campaign's world."""

    def __init__(self, opened: Opened) -> None:
        build = opened.reading.build
        self.snapshots = [read_snapshot(build, record.year) for record in build.centuries]
        base = sorted(self.snapshots[0][towns.SIZE].tolist())
        middle = base[len(base) // 2]
        self.world, self.day = opened.reading.world, opened.places.day
        self.at = {entity.id: Point(entity.where.lon or 0.0, entity.where.lat or 0.0)
                   for rows in opened.reading.rows for entity in rows.entities
                   if entity.id.kind == "town"}
        self.towns = [town for town in self.at if self.world.stands(town) and any(
            key_number(town) in snapshot[towns.IDENTITY].tolist() for snapshot in self.snapshots)]
        self.size = {town: self.world.size(town) or middle for town in self.towns}
        self.belief = {town: opened.places.belief[opened.places.town_index[town]]
                       for town in self.at}
        self.before = {town: opened.places.belief_before[opened.places.town_index[town]]
                       for town in self.at}
        self.events = opened.reading.recent
        self.faiths = opened.places.faiths

    def held(self, town: Identity) -> Identity | None:
        return self.world.held(town, Predicate.BELONGS_TO)

    def creed(self, town: Identity) -> int | None:
        held = self.held(town)
        faith = None if held is None else self.world.held(held, Predicate.CREED)
        return None if faith is None else self.faiths.index(faith)

    def crown(self, kingdom: Identity) -> Identity:
        lord = self.world.held(kingdom, Predicate.OVERLORD)
        return kingdom if lord is None else self.crown(lord)

    def nearest(self, town: Identity, towns: list[Identity]) -> tuple[Identity | None, float]:
        away = [(self.world.km(self.at[town], self.at[other]), other) for other in towns
                if other != town]
        km, other = min(away, key=lambda one: one[0], default=(math.inf, None))
        return other, km


def _agree(opened: Opened, answer: Answer, slow: Callable[[Identity], bool],
           slot: str = "", thing: Callable[[Identity], Identity | None] | None = None) -> int:
    """How many towns pass; the slow answer must be the same for each, with what it finds."""
    places = opened.places
    for row, n in enumerate(places.on.tolist()):
        town = places.towns[n]
        assert answer.ok[row] == slow(town), town
        if thing is not None and answer.ok[row]:
            assert places.towns[answer.found[slot][row]] == thing(town)
    assert 0 < answer.ok.sum() < len(answer.ok)  # it tells towns apart
    return int(answer.ok.sum())


def test_tests_agree_with_a_slow_answer(there: Callable[[str], Opened]) -> None:
    opened = there("132/110")
    slow, places = Slow(opened), opened.places
    assert {places.towns[n] for n in places.on} == set(slow.towns)
    deserted = [town for town in slow.at if not slow.world.stands(town)]
    _agree(opened, opened.ask(size=[200, 900]), lambda town: 200 <= slow.size[town] < 900)
    _agree(opened, opened.ask(next=7), lambda town: slow.nearest(town, slow.towns)[1] <= 7,
           "next", lambda town: slow.nearest(town, slow.towns)[0])
    _agree(opened, opened.ask(ruin=12), lambda town: slow.nearest(town, deserted)[1] <= 12,
           "ruin", lambda town: slow.nearest(town, deserted)[0])

    def over(town: Identity) -> tuple[Identity | None, float]:
        held = slow.held(town)
        return slow.nearest(town, [] if held is None else [
            other for other in slow.towns if slow.held(other) not in (None, held)])

    _agree(opened, opened.ask(border=20), lambda town: over(town)[1] <= 20,
           "over", lambda town: over(town)[0])

    def other_faith(town: Identity) -> tuple[Identity | None, float]:
        own = slow.belief[town]
        return slow.nearest(town, [] if own == NONE else [
            other for other in slow.towns if slow.belief[other] not in (NONE, own)])

    _agree(opened, opened.ask(faith_border=25), lambda town: other_faith(town)[1] <= 25,
           "over_faith", lambda town: other_faith(town)[0])

    def grown(town: Identity) -> float:
        other, _ = other_faith(town)
        if other is None:
            return 0
        now, then = (sum(belief[near] == slow.belief[other] and slow.world.km(
            slow.at[town], slow.at[near]) <= 300 for near in slow.towns)
            for belief in (slow.belief, slow.before))
        return now / max(then, 1)

    middle = float(np.median([grown(town) for town in slow.towns if grown(town)]))
    _agree(opened, opened.ask(faith_grows=[middle]), lambda town: grown(town) >= middle)

    def share(town: Identity) -> float:
        if slow.creed(town) is None:
            return -1
        same = [other for other in slow.towns if slow.held(other) == slow.held(town)]
        return sum(slow.size[other] for other in same if slow.belief[other] == slow.creed(town)
                   ) / sum(slow.size[other] for other in same)

    _agree(opened, opened.ask(faith_share=[0.0]), lambda town: share(town) >= 0)
    _agree(opened, opened.ask(faith="court"),
           lambda town: slow.belief[town] == slow.creed(town))
    _agree(opened, opened.ask(faith="other"),
           lambda town: slow.creed(town) not in (None, slow.belief[town]))
    _agree(opened, opened.ask(faith="old"), lambda town: slow.belief[town] == NONE)
    _agree(opened, opened.ask(faith="book"), lambda town: slow.belief[town] != NONE)
    marks = ("founded", "abandoned")

    def event(town: Identity) -> tuple[Any, float]:
        away = [(slow.world.km(slow.at[town], Point(event.where.lon or 0, event.where.lat or 0)),
                 event.id) for event in slow.events if event.kind.value in marks
                and 1 <= (slow.day - first_day(event.start, DAYS)) / DAYS < 60]
        km, found = min(away, key=lambda one: one[0], default=(math.inf, None))
        return found, km

    answer = opened.ask(event={"kinds": list(marks), "km": 15, "years": [1, 60]}, size=[0, 900])
    _agree(opened, answer, lambda town: event(town)[1] <= 15 and slow.size[town] < 900)


def test_what_the_record_says_of_a_town(there: Callable[[str], Opened]) -> None:
    before, after = there("132/40"), there("132/210")
    won = {f"v{n}" for n in range(120) if n % 13 == 3 and n % 12 < 6 and n % 17 != 5}
    assert not before.ask(taken=[0]).ok.any()
    taken = after.ask(taken=[0, 1])
    assert after.names(taken) == {*won, "n2"}  # by an end and a set, and by a set alone
    assert after.found(taken, "former", "n2", after.places.kingdoms) == "a"
    assert not after.ask(taken=[5]).ok.any()
    # Mill was A's capital, then B's: A's court has gone home, B's is there.
    middle = there("132/110")
    assert before.names(before.ask(capital=True)) == {"n2", "f2", "i1"} - {"i1"}
    assert after.names(after.ask(capital=True)) == {"n2", "c1"}
    old = after.ask(old_capital=True)
    assert after.names(old) == {"f2"}
    assert after.found(old, "old_kingdom", "f2", after.places.kingdoms) == "b"
    client = middle.ask(client=True)
    assert {"h", "c1"} <= middle.names(client) and "f1" not in middle.names(client)
    assert middle.found(client, "overlord", "h", middle.places.kingdoms) == "b"
    assert "f1" in middle.names(middle.ask(client=False))
    # Hostile are B and A, but A is B's client, so of one bloc: nobody is an enemy.
    assert not middle.ask(enemy=60).ok.any()
    early = there("105/9")
    enemy, border = early.ask(enemy=15), early.ask(border=15)
    assert enemy.ok.any() and (enemy.ok == border.ok).all()
    assert (enemy.found["over"][enemy.ok] == border.found["over"][enemy.ok]).all()
    creed = middle.ask(creed=[1, 2])
    assert middle.found(creed, "old_faith", "f1", middle.places.faiths) == str(SUN)
    assert middle.places.faiths[:2] == (SUN, MOON)
    assert not middle.ask(creed=[2]).ok.any()  # the Old Way of A's court follows nothing
    assert middle.names(middle.ask(age=[0, 2])) == {
        f"v{n}" for n in range(120) if n % 20 == 7 and n % 17 != 5}
    assert middle.names(middle.ask(stronghold=True)) == {
        "c1", "f2", *(f"v{n}" for n in range(0, 120, 9) if n % 17 != 5 and n % 20 != 7)}
    assert "h" in middle.names(middle.ask(roads=[1, 2]))
    assert {"n1", "n2"} <= middle.names(middle.ask(roads=[2, 3]))
    # The drought about Hollow has a circle; the longer one names none.
    dry, slow = middle.ask(under=["drought"]), Slow(middle)
    _agree(middle, dry, lambda town: slow.world.km(slow.at[town], slow.world.here) <= 30)
    assert middle.found(dry, "under", "h", tuple(
        event.id for event in middle.places.events)) == "parched"
    assert not middle.ask(under=["cold_spell"]).ok.any()
    assert not there("135/1").ask(under=["drought"]).ok.any()


def test_a_house_that_follows_another(there: Callable[[str], Opened]) -> None:
    opened = there("133/1")  # A's house fell in 132
    answer = opened.ask(house=[0, 2])
    assert "h" in opened.names(answer) and "f1" not in opened.names(answer)
    assert opened.found(answer, "old_house", "h", opened.places.houses) == "ha"


def test_the_land_at_a_town(there: Callable[[str], Opened]) -> None:
    opened = there("132/40")
    planet, places = opened.world.planet, opened.places
    nodes = np.array([opened.world.nodes[name] for name in ("h", "c1", "h", "f3")])
    land = read_land(opened.folder.parent / "planet", nodes)
    x, y, z = planet.xyz[nodes].T
    beside = [np.unique(opened.world.triangles[(opened.world.triangles == node).any(axis=1)])
              for node in nodes]
    height = 400 + 300 * np.sin(40 * planet.xyz[:, 0])
    assert land.relief_m == pytest.approx([np.ptp(height[near]) for near in beside], abs=0.01)
    lake = np.sin(90 * planet.xyz[:, 1]) > 0.9
    assert land.lake.tolist() == [bool(lake[near].any()) for near in beside]
    assert land.river_m3_s == pytest.approx(10 ** (1 + 2 * np.sin(35 * y)), rel=1e-5)
    assert land.coast_km == pytest.approx(3000 * (z + 0.2), rel=1e-5)
    assert land.wet == pytest.approx((700 + 400 * np.sin(30 * x)) / (1000 - 300 * z), rel=1e-5)
    assert (land.wetter_half > 2).all() and land.rains_in_summer.all()
    # The volcano at n1 is active, the one at f3 is not.
    away = opened.reading.world.km(Point(*_lonlat(planet.xyz[nodes[0]])),
                                   Point(*_lonlat(planet.xyz[opened.world.nodes["n1"]])))
    assert land.volcano_km[0] == pytest.approx(away, rel=1e-6) and land.volcano_km[3] > 3000
    for name, value in (("river", places.land.river_m3_s), ("warm", places.land.warm_c),
                        ("cold", places.land.cold_c), ("rain", places.land.rain_mm),
                        ("coast", places.land.coast_km), ("relief", places.land.relief_m),
                        ("volcano", places.land.volcano_km), ("wet", places.land.wet),
                        ("rains", places.land.wetter_half)):
        low, high = float(value.min()), float(value[np.isfinite(value)].max())
        assert (opened.ask(**{name: [low, high]}).ok == (value >= low) & (value < high)).all()
    assert (opened.ask(**{"not": {"lake": True}}).ok == ~places.land.lake).all()


def _lonlat(xyz: Any) -> tuple[float, float]:
    return math.degrees(math.atan2(xyz[1], xyz[0])), math.degrees(math.asin(xyz[2]))


def test_any_and_not(there: Callable[[str], Opened]) -> None:
    opened = there("132/110")
    small, near = opened.ask(size=[0, 200]), opened.ask(border=10)
    either = opened.ask(any=[{"size": [0, 200]}, {"border": 10}])
    assert (either.ok == small.ok | near.ok).all() and not either.found
    both = opened.ask(any=[{"border": 10}, {"border": 30, "size": [300]}])
    far = opened.ask(border=30, size=[300])
    assert set(both.found) == {"over", "neighbour"}
    assert (both.ok == near.ok | far.ok).all()
    assert (both.found["over"][both.ok]
            == np.where(near.ok, near.found["over"], far.found["over"])[both.ok]).all()
    none = opened.ask(**{"not": {"border": 10, "size": [0, 200]}})
    assert (none.ok == ~(near.ok & small.ok)).all() and not none.found


def test_what_binds_and_what_holds_in_a_kingdom_only() -> None:
    tests: dict[str, object] = {"client": True, "not": {"next": 5}, "any": [
        {"border": 30, "ruin": 9}, {"enemy": 20}]}
    assert binds(tests) == {"overlord", "over", "neighbour"}
    assert binds({"client": False}) == binds({"faith": "old"}) == frozenset()
    assert holds_in_kingdom(tests) and holds_in_kingdom({"client": False})
    assert holds_in_kingdom({"any": [{"faith": "court"}, {"taken": [0]}]})
    for open_to_all in ({"held": False}, {"faith": "book"}, {"not": {"held": True}},
                        {"any": [{"held": True}, {"size": [5]}]}, {}):
        assert not holds_in_kingdom(open_to_all)


@pytest.mark.parametrize(("tests", "said"), [
    ({"sise": [3]}, "tests.sise is no test"), ({"size": 3}, "a range"),
    ({"size": [9, 3]}, "a range"), ({"size": [1, 2, 3]}, "a range"), ({"next": 90}, "60 km"),
    ({"next": True}, "60 km"), ({"ruin": -1}, "a distance"), ({"held": 1}, "true or false"),
    ({"old_capital": False}, "expected true"), ({"faith": "new"}, "court, other, old"),
    ({"under": ["dryness"]}, "event kinds"), ({"under": []}, "event kinds"),
    ({"event": {"kinds": ["sack"], "km": 3}}, "kinds, km and years"),
    ({"any": []}, "a list of tables"), ({"any": [{"size": [1]}, {"x": 1}]}, r"any\[1\].x"),
    ({"not": {"y": 1}}, "tests.not.y"), ([], "a table of tests")])
def test_a_table_that_cannot_be_asked_is_refused(tests: object, said: str) -> None:
    with pytest.raises(ValueError, match=said):
        check(tests)


def test_the_events_of_a_hundred_years(there: Callable[[str], Opened]) -> None:
    opened = there("132/40")
    recent = {event.id: event for event in opened.reading.recent}
    ids = opened.world.ids
    assert ids["fd_v11"] not in recent  # founded in 31
    assert ids["fd_v40"] in recent and recent[ids["fd_v40"]].start.day is not None
    assert ids["dry"] in recent and ids["left_v5"] in recent and ids["war"] not in recent
    later = {event.id: event for event in there("133/1").reading.recent}
    assert later[ids["fd_v40"]] == recent[ids["fd_v40"]]  # the day is always the same


def test_every_test_names_event_kinds_and_forms() -> None:
    assert len(TESTS) == 31 and "sack" in {kind.value for kind in EventKind}
