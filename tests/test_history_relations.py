"""Relations between kingdoms (LW-B3): borders, overlords, leagues, rivals and their rows."""

import hashlib
from typing import Any, cast

import numpy as np
import pytest
from numpy.typing import NDArray

from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ids import Identity, cell_of, generated
from map_maker.history.domain.record import (
    EVENT_KIND,
    Event,
    EventKind,
    FactOp,
    Origin,
    Place,
    Predicate,
)
from map_maker.history.domain.settings import Settings
from map_maker.history.domain.state import Snapshot
from map_maker.history.pipeline.relations import (
    LEAGUE,
    LORD,
    Before,
    BorderGround,
    Borders,
    Code,
    CourtFaith,
    Forced,
    Forcing,
    Standing,
    bonds,
    borders,
    columns,
    crowns,
    kingdom_power,
    record,
    relate,
)

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]

NO_LEAGUES = Settings().with_values({"PACT": 0.0})
M = 1_000_000.0


def chain(count: int, open_km: float = 100.0, hours: float = 50.0) -> Borders:
    """Kingdoms 0, 1, ... in a row, each bordering the next across open land."""
    a = np.arange(count - 1, dtype=np.int64)
    ones = np.ones(count - 1)
    return Borders(a, a + 1, ones * open_km, ones * open_km, ones * open_km * 20.0,
                   ones * 0, ones * 0, ones * 0, ones * 0, ones * hours)


def pairs(edges: list[tuple[int, int]], open_km: float = 100.0) -> Borders:
    a = np.array([min(e) for e in edges], dtype=np.int64)
    b = np.array([max(e) for e in edges], dtype=np.int64)
    ones = np.ones(len(edges))
    return Borders(a, b, ones * open_km, ones * open_km, ones * open_km * 20.0,
                   ones * 0, ones * 0, ones * 0, ones * 0, ones * 50.0)


def people(*millions: float) -> F64:
    return np.array(millions) * M


def random_world(seed: int, count: int = 40) -> tuple[F64, Borders]:
    """Kingdoms on a 8-wide grid with random people and random open shares."""
    rng = np.random.default_rng(seed)
    edges = [(i, i + 1) for i in range(count - 1) if (i + 1) % 8]
    edges += [(i, i + 8) for i in range(count - 8)]
    a = np.array([e[0] for e in edges], dtype=np.int64)
    b = np.array([e[1] for e in edges], dtype=np.int64)
    length = rng.uniform(20, 200, len(edges))
    open_km = length * rng.uniform(0, 1, len(edges))
    ones = np.ones(len(edges))
    found = Borders(a, b, length, open_km, open_km * rng.uniform(1, 50, len(edges)), ones * 0,
                    ones * 0, ones * 0, ones * 0, rng.uniform(20, 300, len(edges)))
    return np.exp(rng.normal(14, 1.3, count)), found


def check_invariants(standing: Standing, found: Borders) -> None:
    n = len(standing.power)
    crown, lord = standing.crown, standing.lord
    assert (lord != np.arange(n)).all()
    assert (lord[crown] == -1).all()  # the head of a bloc is nobody's client
    assert (crown[crown] == crown).all()
    assert (crown[lord[lord >= 0]] == crown[lord >= 0]).all()
    assert standing.members.sum() == n
    assert (standing.code == standing.code.T).all()
    assert (np.diag(standing.code) == 0).all()
    same = crown[found.a] == crown[found.b]
    assert ((standing.pair_code == Code.SAME_BLOC) == same).all()
    blocs = standing.blocs
    league = standing.league
    together = (league[blocs.a] >= 0) & (league[blocs.a] == league[blocs.b])
    assert not (blocs.rival & together).any()  # members of a league are no rivals
    assert (standing.friction.diagonal() == 1.0).all()


def test_no_court_presses_with_less_than_its_neighbours_people() -> None:
    # Under 1 an overlord and its client could each be the other's: a cycle.
    for name in ("HOLY_LEAST", "FREE_NEED"):
        with pytest.raises(ValueError, match="at least 1"):
            Settings().with_values({name: 0.9})
        assert Settings().with_values({name: 1.0}).value(name) == 1.0


def test_a_crown_with_enough_people_makes_a_client_of_a_weak_neighbour() -> None:
    strong = relate(people(10, 2), chain(2), NO_LEAGUES)
    assert strong.lord.tolist() == [-1, 0]
    assert strong.crown.tolist() == [0, 0]
    even = relate(people(3, 2), chain(2), NO_LEAGUES)
    assert even.lord.tolist() == [-1, -1]
    # Through a border that is mostly natural the neighbour presses with less weight.
    closed = relate(people(10, 2), chain(2, open_km=10.0), NO_LEAGUES)
    assert closed.lord.tolist() == [-1, -1]


def test_a_bloc_presses_with_its_weight_within_reach() -> None:
    world = people(10, 4, 6)  # 0 takes 1; then the bloc of 14 presses on 2
    near = relate(world, chain(3), NO_LEAGUES)
    assert near.crown.tolist() == [0, 0, 0]
    far = relate(world, chain(3, hours=600.0), NO_LEAGUES)  # 2 lies 1,200 hours away
    assert far.crown.tolist() == [0, 0, 2]


@pytest.mark.parametrize("seed", range(8))
def test_invariants_hold_on_random_worlds(seed: int) -> None:
    power, found = random_world(seed)
    plain = relate(power, found, Settings())
    check_invariants(plain, found)
    house_falls = (np.arange(len(power)) % 5 == 0).astype(np.int64)
    bond = np.where(plain.lord >= 0, plain.lord, -1)
    zeal = np.array([1.0, 1.5, 2.0])
    creed = np.arange(len(power), dtype=np.int64) % 3
    final = relate(power, found, Settings(), bond=bond, house_falls=house_falls,
                   faith=CourtFaith(creed, zeal))
    check_invariants(final, found)


def test_members_of_a_league_are_not_rivals() -> None:
    world = people(1, 1, 1, 1)
    alone = relate(world, chain(4), NO_LEAGUES)
    assert alone.blocs.rival.any()
    assert (alone.league == -1).all()
    leagued = relate(world, chain(4), Settings())
    assert (leagued.league == 0).all()
    assert not leagued.blocs.rival.any()
    assert (leagued.code[np.ix_(range(4), range(4))] == Code.ALLIED * (1 - np.eye(4))).all()


def test_a_league_frees_members_from_an_overlord_it_resists() -> None:
    world = people(3, 1, 1)  # alone, 0 takes 1 and its bloc then 2; together they resist
    found = pairs([(0, 1), (1, 2)])
    assert relate(world, found, NO_LEAGUES).lord.tolist() == [-1, 0, 0]
    assert relate(world, found, Settings()).lord.tolist() == [-1, -1, -1]


def test_an_overlord_keeps_a_client_he_had_while_his_house_stands() -> None:
    world = people(3, 2)  # 1.5 times: too weak to take, strong enough to keep
    assert relate(world, chain(2), NO_LEAGUES).lord.tolist() == [-1, -1]
    lord_before = np.array([-1, 0], dtype=np.int64)
    same = np.arange(2, dtype=np.int64)
    stands = np.zeros(2, dtype=np.int64)
    bond = bonds(same, same, lord_before, stands, NO_LEAGUES)
    assert bond is not None and bond.tolist() == [-1, 0]
    assert relate(world, chain(2), NO_LEAGUES, bond=bond).lord.tolist() == [-1, 0]
    fell = np.array([1, 0], dtype=np.int64)
    broken = bonds(same, same, lord_before, fell, NO_LEAGUES)
    assert broken is not None and broken.tolist() == [-1, -1]
    assert relate(world, chain(2), NO_LEAGUES, bond=broken).lord.tolist() == [-1, -1]
    disloyal = NO_LEAGUES.with_values({"LOYAL": False})
    assert bonds(same, same, lord_before, stands, disloyal) is None


def test_a_kingdom_whose_house_fell_counts_for_less() -> None:
    world = people(5, 2)
    weak = NO_LEAGUES.with_values({"STRIFE": 0.5})
    assert relate(world, chain(2), weak).lord.tolist() == [-1, 0]
    fell = np.array([1, 0], dtype=np.int64)
    assert relate(world, chain(2), weak, house_falls=fell).lord.tolist() == [-1, -1]


def test_a_court_of_another_faith_is_subjected_with_less() -> None:
    world = people(3, 2)
    zeal = np.array([1.0, 2.0, 2.0])
    same = CourtFaith(np.array([1, 1], dtype=np.int64), zeal)
    other = CourtFaith(np.array([1, 2], dtype=np.int64), zeal)
    assert relate(world, chain(2), NO_LEAGUES, faith=same).lord.tolist() == [-1, -1]
    assert relate(world, chain(2), NO_LEAGUES, faith=other).lord.tolist() == [-1, 0]


def test_forced_relations_hold() -> None:
    world = people(10, 2, 10)
    found = chain(3)
    plain = relate(world, found, NO_LEAGUES)
    assert plain.lord.tolist() == [-1, 0, -1]
    crown = relate(world, found, NO_LEAGUES, forced=[Forced(1, 1, Forcing.CROWN)])
    assert crown.lord[1] == -1
    client = relate(world, found, NO_LEAGUES, forced=[Forced(1, 0, Forcing.CLIENT)])
    assert client.lord.tolist() == [1, -1, -1]
    hostile = relate(world, found, NO_LEAGUES, forced=[Forced(0, 2, Forcing.HOSTILE)])
    assert hostile.code[0, 2] == Code.HOSTILE == hostile.code[2, 0]
    allied = relate(world, found, NO_LEAGUES, forced=[Forced(0, 2, Forcing.ALLIED)])
    assert allied.code[0, 2] == Code.ALLIED


def test_a_client_that_outgrew_its_overlord_changes_places_with_him() -> None:
    """The client is of another faith and presses him hard enough to subject him (1.2
    times his people), while he is strong enough to keep it (0.72 times its people)."""
    world = people(10, 13, 1)
    faiths = CourtFaith(np.array([1, 2, 2], dtype=np.int64), np.array([1.0, 2.0, 2.0]))
    bond = np.array([-1, 0, -1], dtype=np.int64)
    assert relate(world, chain(3), NO_LEAGUES, faith=faiths).lord.tolist() == [1, -1, 1]
    found = relate(world, chain(3), NO_LEAGUES, faith=faiths, bond=bond)
    assert found.lord.tolist() == [1, -1, 1]
    # A client by hand stays one: the other of the ring goes free.
    held = relate(world, chain(3), NO_LEAGUES, faith=faiths, bond=bond,
                  forced=[Forced(0, 1, Forcing.CLIENT)])
    assert held.lord.tolist() == [-1, 0, 1]


def test_overlords_in_a_cycle_are_refused() -> None:
    with pytest.raises(ValueError, match="cycle"):
        crowns(np.array([1, 0, -1], dtype=np.int64))
    with pytest.raises(ValueError, match="cycle"):
        crowns(np.array([1, 2, 0, 0], dtype=np.int64))
    assert crowns(np.array([-1, 0, 1, -1], dtype=np.int64)).tolist() == [0, 0, 0, 3]


def test_borders_tell_open_from_natural_crossings() -> None:
    # Places 0-5 in a row and 6 beside 3: kingdom 0 holds 0-2, kingdom 1 the rest, so
    # the one crossing is the link 2-3.
    ptr = np.array([0, 1, 3, 5, 8, 10, 11, 12], dtype=np.int64)
    nbr = np.array([1, 0, 2, 1, 3, 2, 4, 6, 3, 5, 4, 3], dtype=np.int64)
    hours = np.full(len(nbr), 2.0)
    own = np.array([0, 0, 0, 1, 1, 1, 1], dtype=np.int64)
    ground = BorderGround(
        water=np.array([0, 0, 0, 0, 0, 0, 1], dtype=bool), basin=np.zeros(7, dtype=np.int64),
        relief_m=np.zeros(7), receiver=np.full(7, -1, dtype=np.int64),
        discharge_m3_s=np.zeros(7), segment_km=10.0,
    )
    potential = np.full(7, 30.0)
    seat_hours = np.array([4.0, 2.0, 0.0, 0.0, 2.0, 4.0, 1.0])
    found = borders(ptr, nbr, hours, own, potential, seat_hours, ground, Settings())
    assert found.a.tolist() == [0] and found.b.tolist() == [1]
    assert found.length_km.tolist() == [10.0]  # the crossing 2-3 only: 6 borders 3 alone
    assert found.open_km.tolist() == [10.0]
    assert found.hours.tolist() == [2.0]
    thin = borders(ptr, nbr, hours, own, np.full(7, 1.0), seat_hours, ground, Settings())
    assert thin.open_km.tolist() == [0.0] and thin.thin_share.tolist() == [1.0]
    river = BorderGround(ground.water, ground.basin, ground.relief_m, ground.receiver,
                         np.full(7, 500.0), 10.0)
    crossed = borders(ptr, nbr, hours, own, potential, seat_hours, river, Settings())
    assert crossed.river_share.tolist() == [1.0] and crossed.open_km.tolist() == [0.0]
    coast = BorderGround(np.arange(7) == 3, ground.basin, ground.relief_m, ground.receiver,
                         ground.discharge_m3_s, 10.0)
    sea = borders(ptr, nbr, hours, own, potential, seat_hours, coast, Settings())
    assert sea.sea_share.tolist() == [1.0] and sea.open_km.tolist() == [0.0]


def test_power_sums_the_people_of_each_kingdom() -> None:
    own = np.array([0, 1, -1, 1], dtype=np.int64)
    assert kingdom_power(own, np.array([1.0, 2.0, 4.0, 8.0]), 3).tolist() == [1.0, 10.0, 0.0]


def identities(year: int, count: int) -> tuple[Identity, ...]:
    return tuple(generated("kingdom", year, cell_of(10.0 * i, 5.0)) for i in range(count))


def hearts(count: int) -> F64:
    lon = np.radians(10.0 * np.arange(count))
    lat = np.radians(5.0)
    return np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon),
                     np.full(count, np.sin(lat))], axis=1)


def test_rows_of_a_new_client_and_a_new_league_are_undated() -> None:
    world = people(10, 2, 1, 1, 1)
    found = pairs([(0, 1), (2, 3), (3, 4)])
    standing = relate(world, found, Settings())
    kingdoms = identities(100, 5)
    rows = record(standing, kingdoms, hearts(5), None, 300)
    kinds = sorted(event.kind for event in rows.events)
    assert kinds == [EventKind.BECAME_CLIENT, EventKind.LEAGUE_FORMED]
    dates = [e.start for e in rows.events] + [e.born for e in rows.entities]
    dates += [f.at for f in rows.facts]
    assert {(d.year, d.day, d.precision) for d in dates} == {(300, None, Precision.CENTURY)}
    client = next(e for e in rows.events if e.kind is EventKind.BECAME_CLIENT)
    assert [(p.id, p.role) for p in client.who] == [(kingdoms[1], "client"),
                                                     (kingdoms[0], "overlord")]
    overlord = [f for f in rows.facts if f.p is Predicate.OVERLORD]
    assert [(f.op, f.s, f.o, f.by) for f in overlord] == [
        (FactOp.SET, kingdoms[1], kingdoms[0], client.id)]
    league = rows.entities[0]
    members = [f.s for f in rows.facts if f.p is Predicate.MEMBER_OF]
    assert members == list(kingdoms[2:])
    assert rows.leagues.ids == (league.id,)


def test_a_league_that_goes_on_keeps_its_identity() -> None:
    world = people(10, 2, 1, 1, 1)
    found = pairs([(0, 1), (2, 3), (3, 4)])
    kingdoms = identities(100, 5)
    first = relate(world, found, Settings())
    rows = record(first, kingdoms, hearts(5), None, 300)
    stored = Snapshot.of(300, columns(first, rows.leagues))
    before = Before.of(stored, kingdoms)
    assert before is not None
    # A century later kingdom 4 has grown out of the league and 1 has left its overlord.
    later = relate(people(10, 6, 1, 1, 2), found, Settings())
    again = record(later, kingdoms, hearts(5), before, 400)
    assert again.leagues.ids == rows.leagues.ids
    assert EventKind.LEAGUE_FORMED not in {event.kind for event in again.events}
    left = [f for f in again.facts if f.p is Predicate.MEMBER_OF]
    assert [(f.op, f.s) for f in left] == [(FactOp.END, kingdoms[4])]
    gone = next(e for e in again.events if e.kind is EventKind.LEFT_OVERLORD)
    assert [(p.id, p.role) for p in gone.who] == [(kingdoms[1], "client"),
                                                   (kingdoms[0], "former_overlord")]


def test_causes_are_named() -> None:
    world = people(3, 2)
    kingdoms = identities(100, 2)
    first = relate(world, chain(2), NO_LEAGUES, bond=np.array([-1, 0], dtype=np.int64))
    stored = Snapshot.of(300, columns(first, record(first, kingdoms, hearts(2), None, 300).leagues))
    before = Before.of(stored, kingdoms)
    assert before is not None and before.lord.tolist() == [-1, 0]
    later = relate(world, chain(2), NO_LEAGUES)  # the bond is gone: the house fell
    fall = Event(Identity(EVENT_KIND, "house0fell00"), EventKind.HOUSE_FELL,
                 StandardDate(400, None, Precision.CENTURY), None, Place(at=kingdoms[0]), (),
                 (), None, (), Origin.GENERATED, 0.0, 0.0)
    rows = record(later, kingdoms, hearts(2), before, 400, house_fell={0: fall})
    assert rows.events[0].kind is EventKind.LEFT_OVERLORD
    assert rows.events[0].caused_by == (fall.id,)


def digest(standing: Standing, rows: Any) -> str:
    hashed = hashlib.sha256()
    found: dict[str, object] = {**vars(standing), **vars(standing.blocs)}
    for name, value in sorted(found.items()):
        if isinstance(value, np.ndarray):
            array = cast(NDArray[Any], value)
            hashed.update(name.encode() + np.ascontiguousarray(array).tobytes())
    hashed.update(repr(rows).encode())
    return hashed.hexdigest()


def test_a_repeat_run_gives_identical_hashes() -> None:
    power, found = random_world(3)
    kingdoms = identities(100, len(power))
    where = hearts(len(power))

    def once() -> str:
        standing = relate(power, found, Settings())
        return digest(standing, record(standing, kingdoms, where, None, 500))

    assert once() == once()


def test_the_relations_of_a_snapshot_must_match_its_kingdoms() -> None:
    assert Before.of(Snapshot.empty(0), ()) is None
    two = np.array([-1, 0], dtype=np.int64)
    stored = Snapshot.of(300, {LORD: two, LEAGUE: np.full(2, -1, dtype=np.int64)})
    with pytest.raises(ValueError, match="rows"):
        Before.of(stored, identities(100, 3))
