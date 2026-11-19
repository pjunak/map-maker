"""History identities, standard dates and chance by hash (LW-A1)."""

from math import pi
from statistics import fmean, pvariance

import numpy as np
import pytest

from map_maker.history.domain import chance
from map_maker.history.domain.calendars import (
    LocalCalendar,
    LocalDate,
    Month,
    from_local,
    to_local,
)
from map_maker.history.domain.dates import Duration, DurationUnit, Precision, StandardDate
from map_maker.history.domain.ids import (
    BASE32,
    IDENTITY_LEVEL,
    Cell,
    Identity,
    authored,
    cell_of,
    event_identity,
    generated,
    generated_of,
    key_number,
)
from map_maker.history.pipeline.draws import HashDraws
from map_maker.terrain.pipeline.planet_grid import WorldGrid

# Identities


def test_the_same_origin_gives_the_same_identity_and_a_neighbour_cell_another() -> None:
    cell = cell_of(58.384, 24.983)
    assert str(cell) == "12/2/609/3353"  # the example of the data model
    town = generated("town", 412, cell)
    assert town == generated("town", 412, cell_of(58.384, 24.983))
    assert str(town) == f"town-{town.key}" and town.generated
    assert len(town.key) == 12 and set(town.key) <= set(BASE32)
    # Changing this key renames every generated thing: bump the algorithm identifiers.
    assert str(generated("town", 412, Cell(12, 2, 609, 3353))) == "town-3ydkbm4r0wgc"
    neighbours = [Cell(cell.level, cell.face, cell.i + di, cell.j + dj)
                  for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    others = {generated("town", 412, n) for n in neighbours}
    others |= {generated("town", 413, cell), generated("town", 412, cell, counter=1),
               generated("stronghold", 412, cell)}
    assert town not in others and len(others) == 7


def test_identities_parse_and_authored_keys_cannot_look_generated() -> None:
    assert Identity.parse("town-silverford") == authored("town", "silverford")
    assert Identity.parse("event-b81t0c5rwe2k") == Identity("event", "b81t0c5rwe2k")
    assert Identity.parse("calendar-of-the-rivers").key == "of-the-rivers"
    assert not authored("people", "lowlanders").generated
    assert authored("town", "silverfordxy").key == "silverfordxy"  # 12, but i, l and o
    assert authored("town", "thewatchtowr").key == "thewatchtowr"  # 12, but o
    with pytest.raises(ValueError, match="could be a generated key"):
        authored("town", "thewatchtwer")  # 12 characters, all in the alphabet
    for text in ("town", "Town-x", "town-", "town-x--y", "9town-x"):
        with pytest.raises(ValueError):
            Identity.parse(text)


def test_generated_keys_are_numbers_and_events_hash_their_first_participant() -> None:
    cell = cell_of(12.5, -3.25)
    house = generated("house", 700, cell, 2)
    assert key_number(house) == 872315378025362987  # pinned: snapshots keep these numbers
    assert generated_of("house", key_number(house)) == house
    with pytest.raises(ValueError, match="authored"):
        key_number(authored("town", "silverford"))
    with pytest.raises(ValueError, match="not the number"):
        generated_of("house", 32**12)
    first = Identity.parse("kingdom-7k2m9qx4hd3f")
    sack = event_identity("sack", 1300, cell, first)
    assert sack == Identity("event", "ysmr67tnkcp7")  # pinned: no event's identity changed
    assert event_identity("sack", 1400, cell, first) != sack


def test_cells_agree_with_the_planets_world_fixed_grid() -> None:
    rng = np.random.default_rng(7)
    lon = rng.uniform(-180, 180, 20_000)
    lat = np.degrees(np.arcsin(rng.uniform(-1, 1, 20_000)))
    lam, phi = np.radians(lon), np.radians(lat)
    xyz = np.column_stack([np.cos(phi) * np.cos(lam), np.cos(phi) * np.sin(lam), np.sin(phi)])
    edge = 2**IDENTITY_LEVEL
    ids = WorldGrid(edge, 6.0e6, 0).locate(xyz)
    for k in range(len(lon)):
        cell = cell_of(float(lon[k]), float(lat[k]))
        assert (cell.face * edge + cell.i) * edge + cell.j == int(ids[k])
    assert cell_of(0.0, 90.0).face == 4 and cell_of(0.0, -90.0).face == 5
    assert cell_of(179.99, 10.0) == cell_of(-180.01, 10.0)
    assert pi / 2 * 6000 / edge == pytest.approx(2.3, abs=0.01)  # km at a face's centre


def test_cells_print_and_parse() -> None:
    cell = cell_of(-71.25, 44.5)
    assert Cell.parse(str(cell)) == cell and str(cell).startswith("12/")
    for text in ("12/6/0/0", "12/0/4096/0", "1/0/0", "x/0/0/0", "12/0/01/0"):
        with pytest.raises(ValueError):
            Cell.parse(text)


# Dates


RIVERS = LocalCalendar(
    epoch_year=412, new_year_day=81,
    months=(Month("Thaw", 31), Month("Sowing", 29), Month("Long Days", 92),
            Month("Harvest", 61), Month("Dark", 147)),
)


def test_every_day_survives_a_round_trip_through_a_local_calendar() -> None:
    assert RIVERS.days_per_year == 360
    seen: set[LocalDate] = set()
    for year in (-3, 0, 411, 412, 413, 1340):
        for day in range(1, 361):
            date = StandardDate(year, day, Precision.DAY)
            local = to_local(date, RIVERS)
            assert from_local(local, RIVERS) == date
            seen.add(local)
    assert len(seen) == 6 * 360
    assert to_local(StandardDate(412, 81, Precision.DAY), RIVERS) == LocalDate(1, 1, 1)
    assert to_local(StandardDate(412, 80, Precision.DAY), RIVERS) == LocalDate(0, 5, 147)
    assert to_local(StandardDate(413, 111, Precision.DAY), RIVERS) == LocalDate(2, 1, 31)
    for local in (LocalDate(1, 1, 1), LocalDate(-40, 3, 92), LocalDate(929, 5, 1)):
        assert to_local(from_local(local, RIVERS), RIVERS) == local


def test_local_conversion_refuses_dates_it_cannot_place() -> None:
    with pytest.raises(ValueError, match="known to the day"):
        to_local(StandardDate(1340, None, Precision.CENTURY), RIVERS)
    with pytest.raises(ValueError, match="outside a year"):
        to_local(StandardDate(1340, 361, Precision.DAY), RIVERS)
    with pytest.raises(ValueError):
        from_local(LocalDate(3, 2, 30), RIVERS)
    with pytest.raises(ValueError):
        LocalCalendar(0, 361, RIVERS.months)


def test_standard_dates_order_and_check_their_precision() -> None:
    dates = [
        StandardDate(1340, 187, Precision.DAY), StandardDate(412, None, Precision.CENTURY),
        StandardDate(1340, None, Precision.YEAR), StandardDate(1340, None, Precision.CENTURY),
        StandardDate(-5, 2, Precision.DAY), StandardDate(1340, 1, Precision.DAY),
    ]
    assert sorted(dates) == [dates[4], dates[1], dates[3], dates[2], dates[5], dates[0]]
    assert StandardDate(1340, None, Precision.YEAR) <= StandardDate(1340, 1, Precision.DAY)
    with pytest.raises(ValueError):
        StandardDate(1340, 5, Precision.YEAR)
    with pytest.raises(ValueError):
        StandardDate(1340, None, Precision.DAY)
    with pytest.raises(ValueError):
        StandardDate(1340, 0, Precision.DAY)
    assert Duration(3, DurationUnit.YEARS) != Duration(3, DurationUnit.DAYS)
    with pytest.raises(ValueError):
        Duration(0, DurationUnit.DAYS)


# Chance

UNIFORM = chance.salt("test.history.uniform")
OTHER = chance.salt("test.history.other")
SEED = 2_960_721_413


def test_a_salt_is_registered_once() -> None:
    assert {"test.history.uniform", "test.history.other"} <= set(chance.registered_salts())
    with pytest.raises(ValueError, match="already registered"):
        chance.salt("test.history.uniform")
    with pytest.raises(ValueError, match="not registered"):
        chance.uniform(1, 1340, chance.Salt("test.history.unregistered", 7), SEED)
    with pytest.raises(ValueError):
        chance.salt("Test salt")


def test_draws_repeat_and_are_pinned() -> None:
    town = Identity.parse("town-7k2m9qx4hd3f")
    first = [chance.uniform(town, 1340, UNIFORM, SEED), chance.normal(17, 1340, UNIFORM, SEED),
             chance.gumbel(17, 1340, UNIFORM, SEED)]
    again = [chance.uniform(town, 1340, UNIFORM, SEED), chance.normal(17, 1340, UNIFORM, SEED),
             chance.gumbel(17, 1340, UNIFORM, SEED)]
    assert first == again
    # Changing these values changes every history: bump the algorithm identifiers.
    assert first == pytest.approx(PINNED, rel=0, abs=1e-12)
    varied = {chance.uniform(town, 1341, UNIFORM, SEED), chance.uniform(town, 1340, OTHER, SEED),
              chance.uniform(town, 1340, UNIFORM, SEED + 1),
              chance.uniform(Identity.parse("town-7k2m9qx4hd3g"), 1340, UNIFORM, SEED)}
    assert first[0] not in varied and len(varied) == 4


PINNED = [0.05960647090699811, 0.37400814562990276, -0.9116918905045996]


def test_uniform_draws_are_uniform_on_a_million_keys() -> None:
    """Stated tolerance: 100 equal bins pass a chi-square test at the 0.1 % level
    (99 degrees of freedom, below 148.2) and the mean is within 0.001 of 1/2."""
    count = 1_000_000
    draws = np.fromiter((chance.uniform(k, 1340, UNIFORM, SEED) for k in range(count)),
                        np.float64, count)
    assert draws.min() >= 0 and draws.max() < 1
    bins = np.bincount((draws * 100).astype(np.int64), minlength=100)
    expected = count / 100
    assert float(((bins - expected) ** 2 / expected).sum()) < 148.2
    assert abs(float(draws.mean()) - 0.5) < 0.001
    # The next year and another salt draw independently of this year's.
    keys = range(0, count, 5)
    later = np.array([chance.uniform(k, 1341, UNIFORM, SEED) for k in keys])
    other = np.array([chance.uniform(k, 1340, OTHER, SEED) for k in keys])
    assert abs(float(np.corrcoef(draws[::5], later)[0, 1])) < 0.01
    assert abs(float(np.corrcoef(draws[::5], other)[0, 1])) < 0.01


def test_normal_and_gumbel_draws_have_their_moments() -> None:
    keys = range(200_000)
    normal = [chance.normal(k, 1340, UNIFORM, SEED) for k in keys]
    assert abs(fmean(normal)) < 0.01 and abs(pvariance(normal) - 1) < 0.015
    gumbel = [chance.gumbel(k, 1340, UNIFORM, SEED) for k in keys]
    assert abs(fmean(gumbel) - 0.5772157) < 0.015
    assert abs(pvariance(gumbel) - pi**2 / 6) < 0.04


def test_hash_draws_of_an_array_equal_the_draws_of_one_key() -> None:
    draws = HashDraws(SEED)
    keys = np.concatenate((np.arange(2000), np.array([2**40 + 3, 2**62 + 11])))
    for year in (-7, 0, 1340):
        uniform = draws.uniform(keys, year, UNIFORM)
        normal = draws.normal(keys, year, UNIFORM)
        gumbel = draws.gumbel(keys, year, UNIFORM)
        for n, key in enumerate(keys.tolist()):
            assert uniform[n] == chance.uniform(key, year, UNIFORM, SEED)
            assert normal[n] == chance.normal(key, year, UNIFORM, SEED)
            assert gumbel[n] == chance.gumbel(key, year, UNIFORM, SEED)
    with pytest.raises(ValueError, match="negative"):
        draws.uniform(np.array([3, -1]), 1340, UNIFORM)
