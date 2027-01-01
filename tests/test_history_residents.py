"""Residents of a town by formula: the life table, size by year, the list and fates (LW-D2).

Synthetic towns: a village of 300 standing 1,000 years; a town growing from 300 to
30,000; a town of 20,000 that halves and regrows; a city of 200,000 with three sacks and
two pestilences; the same with three peoples, one of lifespan 2.5, whose shares drift.
"""

from dataclasses import dataclass, replace
from math import sqrt

import numpy as np
import pytest
from numpy.typing import NDArray

from map_maker.history.domain import chance
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.persons import (
    STAGE,
    Fate,
    Leaving,
    family_number,
    family_numbers,
    name_number,
    person_identity,
    person_number,
    person_numbers,
)
from map_maker.history.domain.settings import Persons
from map_maker.history.pipeline.lifetable import LifeTable
from map_maker.history.pipeline.residents import (
    LEFT,
    Blow,
    Listing,
    PeopleOf,
    TownHistory,
    births_threshold,
    fate,
    residents,
    size_path,
    traits,
)
from map_maker.history.pipeline.trades import notables_of, occupations, trades_of
from map_maker.terrain.domain.seeds import stage_seed

SEED = stage_seed(20261118, STAGE)
PERSONS = Persons()
TRADES, NOTABLES = trades_of({}), notables_of({})
YEARS = np.arange(100, 1100, 100)
ONE = (PeopleOf(Identity.parse("people-lowlanders")),)
THREE = (PeopleOf(Identity.parse("people-lowlanders")), PeopleOf(Identity.parse("people-hillfolk")),
         PeopleOf(Identity.parse("people-elders"), lifespan=2.5))


def town(name: str, sizes: list[float], peoples: tuple[PeopleOf, ...] = ONE,
         shares: NDArray[np.float64] | None = None, blows: tuple[Blow, ...] = (),
         years: NDArray[np.int64] = YEARS) -> TownHistory:
    n = len(sizes)
    given = np.ones((n, len(peoples))) if shares is None else shares
    return TownHistory(Identity.parse(f"town-{name}"), years[:n], np.array(sizes, dtype=float),
                       peoples, given, np.zeros(n, dtype=bool), np.zeros(n, dtype=bool),
                       founded=1, blows=blows)


def blow(name: str, kind: str, year: int, q: float) -> Blow:
    return Blow(Identity.parse(f"event-{name}"), kind, year, q)


def drift(years: NDArray[np.int64]) -> NDArray[np.float64]:
    f = (years - years[0]) / (years[-1] - years[0])
    return np.stack([0.7 - 0.3 * f, 0.2 + 0.1 * f, 0.1 + 0.2 * f], axis=1)


VILLAGE = town("village", [300.0] * 10)
GROWING = town("growing", (300 * 100 ** (np.arange(10) / 9)).tolist())
HALVING = town("halving", [20000, 20000, 17000, 13000, 10000, 10000, 13000, 17000, 20000, 20000])
BLOWS = (blow("sack-one", "sack", 230, 0.15), blow("plague-one", "pestilence", 350, 0.3),
         blow("sack-two", "sack", 470, 0.15), blow("plague-two", "pestilence", 640, 0.25),
         blow("sack-three", "sack", 810, 0.15))
CITY = town("city", [200000.0] * 10, blows=BLOWS)
MIXED = town("mixed", [200000.0] * 10, THREE, drift(YEARS), BLOWS)


def listed(subject: TownHistory, year: int, count: int | None = None) -> Listing:
    return residents(subject, year, count, persons=PERSONS, seed=SEED)


# Numbers and chance


def test_array_draws_equal_the_draws_of_one_key() -> None:
    keys = person_numbers(chance.key_number(VILLAGE.id), np.arange(-5, 5, dtype=np.int64),
                          np.arange(40, dtype=np.int64)).ravel()
    salt = chance.salt("test.history.residents.many")
    uniform = chance.uniform_many(keys, -7, salt, SEED)
    normal = chance.normal_many(keys, 1340, salt, SEED)
    for n, key in enumerate(keys.tolist()):
        assert uniform[n] == chance.uniform(key, -7, salt, SEED)
        assert normal[n] == chance.normal(key, 1340, salt, SEED)
    assert chance.mix_many(keys[:9]).tolist() == [chance.mix(k) for k in keys[:9].tolist()]


def test_persons_and_families_are_numbers_of_town_year_and_rank() -> None:
    k = chance.key_number(VILLAGE.id)
    numbers = person_numbers(k, np.array([-3, 0, 412], dtype=np.int64), np.arange(5))
    assert numbers[2, 4] == person_number(k, 412, 4)
    assert numbers[0, 1] == person_number(k, -3, 1)
    assert len({int(n) for n in numbers.ravel()}) == numbers.size
    identity = person_identity(person_number(k, 412, 4))
    assert identity.kind == "person" and identity.generated
    people = chance.key_number(ONE[0].id)
    lines = np.array([name_number("smith")], dtype=np.uint64)
    assert family_numbers(k, np.array([people], dtype=np.uint64), lines, np.array([3]))[0] == (
        family_number(k, people, "smith", 3))
    assert family_number(k, people, "smith", 0) != family_number(k, people, "smith", 1)


def test_the_life_table_has_the_figures_of_its_specification() -> None:
    table = LifeTable.of(PERSONS)
    assert table.e == pytest.approx(30.41, abs=0.01)
    assert table.adult_share(PERSONS.adult_age) == pytest.approx(0.658, abs=0.001)
    alive = np.interp([1, 5, 20, 90], table.ages, table.alive)
    assert alive[:3] == pytest.approx([0.77, 0.64, 0.53], abs=0.005)
    assert 1 / alive[3] == pytest.approx(2000, rel=0.01)
    assert np.trapezoid(table.alive, table.ages) == pytest.approx(29.9, abs=0.05)
    living = table.whole / table.whole.sum()
    ages = np.arange(len(living))
    assert living[ages < 5].sum() == pytest.approx(0.125, abs=0.001)
    assert living[ages >= 60].sum() == pytest.approx(0.074, abs=0.001)
    u = np.linspace(0, 1, 1001)[:-1]
    deaths = table.age_at_death(u)
    assert deaths.max() <= 100 and np.all(np.diff(deaths) <= 0)
    later = table.age_at_death_after(u, np.full(len(u), 20.0))
    assert later.min() >= 20 - 1e-9


# Size by year


def test_a_town_standing_at_both_snapshots_meets_them_and_drops_in_its_events() -> None:
    subject = town("both", [1000.0, 2000.0], blows=(blow("raid-a", "sack", 150, 0.4),))
    n = size_path(subject, np.arange(100, 201))
    assert n[0] == pytest.approx(1000) and n[-1] == pytest.approx(2000)
    assert n[50] / n[49] == pytest.approx(0.6 * (2000 / 1000 / 0.6) ** 0.01)
    assert size_path(subject, np.array([-50, 0])).tolist() == [0.0, 0.0]
    with pytest.raises(ValueError, match="after the build's last year"):
        size_path(subject, np.array([201]))


def test_what_a_campaign_changes_leaves_the_years_before_as_they_were() -> None:
    plague, raid = blow("plague", "pestilence", 150, 0.5), blow("raid", "sack", 120, 0.2)
    later = replace(plague, year=170)
    built = town("both", [1000.0, 2000.0], blows=(raid, plague))
    years = np.arange(100, 201)
    n = size_path(built, years)
    assert np.array_equal(size_path(replace(built, built=built.blows), years), n)
    for blows, changed in (((raid,), 150), ((raid, later), 150), ((raid, plague, later), 170)):
        now = size_path(replace(built, blows=blows, built=built.blows), years)
        assert np.array_equal(now[:changed - 100], n[:changed - 100])
        assert now[-1] == pytest.approx(2000) and not np.allclose(now, n)
    spared = size_path(replace(built, blows=(raid,), built=built.blows), years)
    assert spared[50] == pytest.approx(2 * n[50]) and (np.diff(spared[49:52]) < 60).all()


def test_founding_abandoning_and_resettling_set_where_a_town_stands() -> None:
    founded = TownHistory(Identity.parse("town-new"), YEARS[:3], np.array([0.0, 500.0, 600.0]),
                          ONE, np.array([[0.0], [1.0], [1.0]]), np.zeros(3, dtype=bool),
                          np.zeros(3, dtype=bool), founded=140)
    n = size_path(founded, np.arange(100, 301))
    assert (n[:40] == 0).all() and n[40] == pytest.approx(500) and n[100] == pytest.approx(500)
    left = TownHistory(Identity.parse("town-old"), YEARS[:3], np.array([500.0, 0.0, 400.0]),
                       ONE, np.array([[1.0], [0.0], [1.0]]), np.zeros(3, dtype=bool),
                       np.zeros(3, dtype=bool), founded=1, abandoned=(160,), resettled=(250,))
    n = size_path(left, np.arange(101, 301))
    assert (n[:59] == 500).all() and (n[59:149] == 0).all() and n[149] == pytest.approx(400)
    gap = TownHistory(Identity.parse("town-gap"), YEARS[:2], np.array([500.0, 500.0]), ONE,
                      np.ones((2, 1)), np.zeros(2, dtype=bool), np.zeros(2, dtype=bool),
                      founded=1, abandoned=(130,), resettled=(170,))
    n = size_path(gap, np.arange(101, 201))
    assert (n[29:69] == 0).all() and n[28] > 0 and n[69] > 0
    births = births_threshold(gap, np.array([150, 190]), LifeTable.of(PERSONS))
    assert births[0] == 0 and births[1] == pytest.approx(500 / LifeTable.of(PERSONS).e)


# The list


def test_a_shorter_list_is_a_part_of_a_longer_one() -> None:
    year = next(y for y in range(700, 800) if size_path(HALVING, np.array([y]))[0] >= 16000)
    whole = listed(HALVING, year)
    before: set[int] = set()
    for count in (20, 200, 2000, 10000):
        part = listed(HALVING, year, count)
        assert np.array_equal(part.number, whole.number[:part.count])
        assert before <= set(part.number.tolist())
        before = set(part.number.tolist())
    assert listed(HALVING, year, 10**9).count == whole.count
    assert listed(HALVING, year, 0).count == 0


@dataclass(frozen=True)
class _Seen:
    year: int
    number: NDArray[np.uint64]
    values: NDArray[np.float64]  # born, rank, people, woman, age at death, family, line, traits
    trade: NDArray[np.int64]
    removed: NDArray[np.uint64]
    removed_year: NDArray[np.int64]
    removed_code: NDArray[np.int32]


def _seen(subject: TownHistory, year: int) -> _Seen:
    found = listed(subject, year)
    jobs = occupations(found, TRADES, NOTABLES, PERSONS, SEED)
    order = np.argsort(found.number)
    values = np.column_stack([
        found.born, found.rank, found.people, found.woman, found.age_at_death,
        jobs.family.astype(np.float64), jobs.line, traits(found, PERSONS, SEED),
    ]).astype(np.float64)
    gone = found.removed
    return _Seen(year, found.number[order], values[order], jobs.trade[order], gone.number,
                 gone.year, gone.code)


def _same_person(subject: TownHistory, years: range) -> dict[str, int]:
    figures = {"pairs": 0, "both": 0, "differ": 0, "missing": 0, "back": 0, "removed": 0}
    removed = np.zeros(0, dtype=np.uint64)
    before = _seen(subject, years[0])
    for year in years[1:]:
        now = _seen(subject, year)
        _, a, b = np.intersect1d(before.number, now.number, return_indices=True)
        figures["pairs"] += 1
        figures["both"] += len(a)
        trades = (before.trade[a] >= 0) & (now.trade[b] >= 0)
        figures["differ"] += int((before.values[a] != now.values[b]).any(axis=1).sum())
        figures["differ"] += int((before.trade[a][trades] != now.trade[b][trades]).sum())
        gone = np.setdiff1d(np.arange(len(before.number)), a)
        alive = before.values[gone, 0] + before.values[gone, 4] > year
        for n in gone[alive].tolist():
            number = before.number[n]
            at = np.flatnonzero(now.removed == number)
            if len(at) and before.year < now.removed_year[at[0]] <= year:
                figures["removed"] += 1
                continue
            told = fate(subject, int(before.values[n, 0]), int(before.values[n, 1]),
                        persons=PERSONS, seed=SEED)
            if told.left is not None and before.year < told.left <= year and (
                    told.how is not Leaving.OLD_AGE):
                figures["removed"] += 1
            else:
                figures["missing"] += 1
        removed = np.union1d(removed, now.removed)
        figures["back"] += len(np.intersect1d(removed, now.number))
        before = now
    return figures


@pytest.mark.parametrize(("subject", "years"), [
    (VILLAGE, range(10, 1001, 10)),
    (GROWING, range(10, 1001, 10)),
    (HALVING, range(10, 1001, 10)),
    (CITY, range(200, 521, 10)),
    (MIXED, range(600, 701, 10)),
], ids=["village", "growing", "halving", "city", "three-peoples"])
def test_a_person_listed_twice_is_the_same_person(subject: TownHistory, years: range) -> None:
    figures = _same_person(subject, years)
    assert figures["both"] > 0
    assert figures["differ"] == 0 and figures["missing"] == 0 and figures["back"] == 0, figures
    if subject in (HALVING, CITY, MIXED):
        assert figures["removed"] > 0


def test_the_count_follows_the_size_of_the_town() -> None:
    rng = np.random.default_rng(1292)  # a fixture of varied towns, not a rule's chance
    ratios: list[float] = []
    inside: list[bool] = []
    for n in range(100):
        start = float(np.exp(rng.uniform(np.log(80), np.log(20000))))
        steps = np.exp(np.cumsum(rng.normal(0, 0.3, 10)))
        blows = tuple(blow(f"trouble-{n}-{m}", "pestilence", int(y), float(q))
                      for m, (y, q) in enumerate(zip(rng.integers(101, 1001, 3),
                                                     rng.uniform(0.05, 0.4, 3), strict=True)))
        subject = town(f"varied-{n}", (start * steps).tolist(), blows=blows)
        for year in rng.integers(150, 1001, 4).tolist():
            size = float(size_path(subject, np.array([year]))[0])
            count = listed(subject, year).count
            ratios.append(count / size)
            inside.append(abs(count - size) <= 2 * sqrt(size) + 2)
    assert len(ratios) >= 400
    assert np.mean(ratios) == pytest.approx(1.0, abs=0.01)
    assert np.mean(inside) >= 0.95


@pytest.mark.parametrize("size", [2000.0, 20000.0])
def test_the_peoples_of_a_list_follow_the_shares_of_the_town(size: float) -> None:
    years = np.arange(100, 3100, 100)
    subject = town(f"peoples-{int(size)}", [size] * 30, THREE, drift(years), years=years)
    for year in (900, 2000, 2950):
        found = listed(subject, year)
        want = subject.shares[int(np.searchsorted(years, year))]
        got = np.bincount(found.people, minlength=3) / found.count
        error = np.sqrt(want * (1 - want) / found.count)
        assert np.abs(got - want).max() <= 3 * error.max(), (year, got, want)


def test_a_sack_takes_persons_from_all_over_the_order() -> None:
    sack = blow("sack-of-the-town", "sack", 555, 0.15)
    subject = town("sacked", [7200.0] * 10, blows=(sack,))
    before, after = listed(subject, 554), listed(subject, 555)
    lost = np.setdiff1d(before.number, after.number)
    gone = np.isin(after.removed.number, lost) & (after.removed.code >= 2) & (
        after.removed.year == 555)
    victims = np.isin(before.number, after.removed.number[gone])
    assert victims.sum() == pytest.approx(0.15 * before.count, rel=0.1)
    bound = births_threshold(subject, np.array([554]), LifeTable.of(PERSONS))[0]
    assert 0.35 <= np.median(before.position[victims]) / bound <= 0.65


def test_a_fate_tells_when_a_listed_person_came_and_left() -> None:
    found = listed(CITY, 500)
    for n in range(0, found.count, max(1, found.count // 25)):
        told = fate(CITY, int(found.born[n]), int(found.rank[n]), persons=PERSONS, seed=SEED)
        assert told.came is not None and told.came <= 500
        assert told.left is None or told.left > 500
    gone = found.removed
    told_by_event = 0
    young = gone.year - gone.born < 15  # mostly still alive when the event took them
    for n in np.flatnonzero((gone.code >= 2) & (gone.year >= 470) & young)[:40].tolist():
        told = fate(CITY, int(gone.born[n]), int(gone.rank[n]), persons=PERSONS, seed=SEED)
        if told.how in (Leaving.DIED, Leaving.FLED):  # else it died of age before
            told_by_event += 1
            assert told.left == int(gone.year[n])
            assert told.event == CITY.blows[int(gone.code[n]) - 2].id
            assert (told.how is Leaving.DIED) == bool(gone.died[n])
    assert told_by_event > 0
    shrinking = listed(HALVING, 450).removed
    told_left = 0
    for n in np.flatnonzero(shrinking.code == LEFT)[:40].tolist():
        told = fate(HALVING, int(shrinking.born[n]), int(shrinking.rank[n]), persons=PERSONS,
                    seed=SEED)
        assert told.how in (Leaving.LEFT, Leaving.OLD_AGE, None)
        if told.how is Leaving.LEFT:
            told_left += 1
            assert told.left == int(shrinking.year[n])
    assert told_left > 0
    with pytest.raises(ValueError, match="after the build's last year"):
        fate(VILLAGE, 1001, 0, persons=PERSONS, seed=SEED)
    assert fate(VILLAGE, -500, 0, persons=PERSONS, seed=SEED) == Fate(None, None, None)


def test_lists_repeat_and_traits_average_their_peoples() -> None:
    first, again = listed(MIXED, 700), listed(MIXED, 700)
    for name in ("number", "born", "rank", "position", "people", "woman", "age_at_death"):
        assert np.array_equal(getattr(first, name), getattr(again, name)), name
    values = traits(first, PERSONS, SEED)
    assert values.mean(axis=0) == pytest.approx([1.0] * 4, abs=0.01)
    assert first.woman.mean() == pytest.approx(0.5, abs=0.01)
    elders = first.people == 2
    assert first.age_at_death[elders].max() > 100 >= first.age_at_death[~elders].max()
