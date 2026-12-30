"""Harm on its day (LW-R8) on the small synthetic world: what entries, wards and troubles do
on the days they hold and on no other. Each promise is a pair: the same century without the
entry, or with it a day earlier or later."""

from typing import Any

import numpy as np
import pytest
from history_ground import synthetic_ground
from test_history_authored import BASE, FAMINE, km, scenario

from map_maker.history.application.build import check_scenario
from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ground import Ground
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.record import EventKind, Lever
from map_maker.history.domain.settings import Settings
from map_maker.history.domain.state import Century, Snapshot
from map_maker.history.pipeline import people, step, wards
from map_maker.history.pipeline.troubles import Trouble
from map_maker.history.pipeline.world import World

AREA = {"lon": FAMINE[0], "lat": FAMINE[1], "km": FAMINE[2]}


@pytest.fixture(scope="module")
def ground() -> Ground:
    return synthetic_ground()


def stepped(ground: Ground, events: list[dict[str, Any]], previous: Snapshot, last: int
            ) -> dict[int, Century]:
    """The centuries of a scenario with ``events`` from ``previous`` to ``last``, by year."""
    made = scenario(BASE | {"events": events})
    check_scenario(made)
    stepper = step.Step(World.of(ground, made))
    out: dict[int, Century] = {}
    for year in range(previous.year + 100, last + 1, 100):
        out[year] = stepper(previous, ground, made, year)
        previous = out[year].snapshot
    return out


@pytest.fixture(scope="module")
def plain(ground: Ground) -> dict[int, Century]:
    return stepped(ground, [], Snapshot.empty(0), 400)


def in_area(ground: Ground, century: Century) -> tuple[float, float]:
    """The people inside and outside ``AREA``."""
    inside = np.array([km(ground, n, *FAMINE[:2]) <= FAMINE[2] for n in range(ground.size)])
    held = century.snapshot[people.PEOPLE]
    return float(held[inside].sum()), float(held[~inside].sum())


def killed(century: Century, name: str) -> float:
    row = next(e for e in century.events if e.id == Identity.parse(name))
    return next(float(f.numbers["killed"]) for f in row.effects if f.lever is Lever.PEOPLE)


# -- people and harvest on their days ----------------------------------------------------------


def test_a_cut_of_people_on_the_last_day_of_a_century_kills_in_that_century(
        ground: Ground, plain: dict[int, Century]) -> None:
    def cut(year: int, day: int) -> list[dict[str, Any]]:
        return [{"id": "event-the-massacre", "kind": "custom",
                 "start": {"year": year, "day": day},
                 "effects": [{"lever": "people", "share": 0.5, "target": AREA}]}]

    last_day = stepped(ground, cut(200, 360), plain[100].snapshot, 200)[200]
    before, elsewhere = in_area(ground, plain[200])
    assert before > 1e5
    # It falls on the century's last day, so nobody was born after it.
    assert in_area(ground, last_day) == pytest.approx((before / 2, elsewhere))
    assert killed(last_day, "event-the-massacre") == pytest.approx(before / 2)
    # A day later it is the next century's: the snapshot of 200 is the plain one's.
    day_after = stepped(ground, cut(201, 1), plain[100].snapshot, 300)
    assert day_after[200].snapshot.tables.keys() == plain[200].snapshot.tables.keys()
    np.testing.assert_array_equal(day_after[200].snapshot[people.PEOPLE],
                                  plain[200].snapshot[people.PEOPLE])
    assert killed(day_after[300], "event-the-massacre") > 0


def test_a_harvest_counts_in_the_century_that_holds_its_days(
        ground: Ground, plain: dict[int, Century]) -> None:
    def dearth(year: int) -> list[dict[str, Any]]:
        return [{"id": "event-the-dearth", "kind": "custom", "start": {"year": year},
                 "lasts": {"years": 1},
                 "effects": [{"lever": "harvest", "factor": 0.0, "target": AREA}]}]

    before, elsewhere = in_area(ground, plain[200])
    last_year = in_area(ground, stepped(ground, dearth(200), plain[100].snapshot, 200)[200])
    assert last_year[0] < before and last_year[1] == pytest.approx(elsewhere)
    year_after = stepped(ground, dearth(201), plain[100].snapshot, 200)[200]
    assert in_area(ground, year_after) == (before, elsewhere)


# -- a ward's days in a lean spell --------------------------------------------------------------


# A drought from the start of the year 104 to the end of 237. How far it has set in at the
# middle of each decade: it sets in over 20 years, lasts until 207 and lifts over 30 years.
SET_IN = {100: 0.1, 110: 0.6, **dict.fromkeys(range(120, 210, 10), 1.0), 210: 22 / 30,
          220: 12 / 30, 230: 2 / 30}


@pytest.mark.parametrize("first, last, open_share", [
    (101, 103, {}),  # over before the spell begins
    (104, 105, {100: 5 / 7}),  # its first days; seven years of its first decade are its own
    (101, 113, {100: 0.0, 110: 0.7}),
    (128, 142, {120: 0.7, 130: 0.0, 140: 0.8}),
    (196, 205, {190: 0.5, 200: 0.5}),  # over a century's turn
    (235, 260, {230: 4 / 7}),  # its last days; it lifts in the seventh year of the decade
    (101, 300, dict.fromkeys(SET_IN, 0.0)),
])
def test_a_lean_spell_bites_until_a_ward_s_first_day_and_again_after_its_last(
        first: int, last: int, open_share: dict[int, float]) -> None:
    """One place that carries 1,000 people, under a spell that takes half, with a ward from
    the year ``first`` to ``last``: its people by the closed forms of growth and dying back,
    decade by decade. ``open_share`` is the share of the spell's own days in a decade that
    the ward leaves, where it is not all."""
    settings = Settings().with_values({"RECOVERY": 0.0}).people
    settlement = people.Settlement(np.full(1, 1000.0), np.full(1, -1e4), 0.007)
    spell = Trouble(Identity("event", "drought"), EventKind.DROUGHT, 103 + 1e-9, 207.0,
                    (1.0, 0.0, 0.0), 500.0, 0.5, 0.0, np.arange(1), np.full(1, 0.5, np.float32),
                    turned=((first * 360, (last + 1) * 360),))
    century = people.step(Snapshot.empty(0), settlement, [], 100, settings)
    n = float(century.people[0])
    for year in (200, 300):
        century = people.step(Snapshot.of(year - 100, century.columns()), settlement, [spell],
                              year, settings)
        for decade in range(year - 100, year, 10):
            bite = SET_IN.get(decade, 0.0) * open_share.get(decade, 1.0)
            carries = 1000 * (1 - bite / 2)
            n = (carries / (1 + (carries / n - 1) * np.exp(-0.007 * 10)) if n < carries else
                 carries + (n - carries) * np.exp(-10 / settings.die_back_years))
        assert float(century.people[0]) == pytest.approx(n, rel=1e-9), year


DRY_TOWN = Identity.parse("town-j8qkfpw8sezj")


def ward(first: int, last: int) -> list[dict[str, Any]]:
    """A ward of ``DRY_TOWN`` against droughts from the year ``first`` to ``last``."""
    return [{"id": "event-the-dry-ward", "kind": "custom", "start": {"year": first},
             "lasts": {"years": last - first + 1},
             "effects": [{"lever": "protect", "target": str(DRY_TOWN), "harms": ["drought"]}]}]


def turned_away(century: Century) -> list[tuple[StandardDate, tuple[Identity, ...]]]:
    return [(e.start, e.caused_by) for e in century.events if e.kind is EventKind.SPARED]


def test_a_drought_and_a_ward_over_a_century_s_turn(
        ground: Ground, plain: dict[int, Century]) -> None:
    """The drought of 347 lifts in 475. Wards on its town from 361, over the turn of 400."""
    before = plain[300].snapshot
    drought = next(e for e in plain[400].events
                   if e.kind is EventKind.DROUGHT and e.start.year == 347)
    assert drought.start.precision is Precision.DAY
    made = World.of(ground, scenario(BASE))
    spell = next(t for t in made.acting(400) if t.id == drought.id)
    area = wards.market_areas(made.trade, before[step.towns.NODE], before[step.towns.IDENTITY],
                              before[step.towns.FOUNDED], [DRY_TOWN])[DRY_TOWN]
    dry = np.intersect1d(spell.nodes, area.nodes)
    others = np.setdiff1d(np.arange(ground.size), dry)

    def living(century: Century) -> float:
        return float(century.snapshot[people.PEOPLE][dry].sum())

    short, long = (stepped(ground, ward(361, last), before, 500) for last in (430, 500))
    early = stepped(ground, ward(301, 500), before, 400)
    # It bites until the ward's first day, by the people of the market area alone ...
    assert living(plain[400]) < living(short[400]) < living(early[400])
    np.testing.assert_array_equal(short[400].snapshot[people.PEOPLE][others],
                                  plain[400].snapshot[people.PEOPLE][others])
    np.testing.assert_array_equal(short[400].snapshot[people.PEOPLE],
                                  long[400].snapshot[people.PEOPLE])
    # ... and again after its last.
    assert living(short[500]) < living(long[500])
    # One row for the spell and the town, on the ward's first day, in the century of 400.
    row = (StandardDate(361, 1, Precision.DAY), (drought.id, Identity.parse("event-the-dry-ward")))
    for built in (short, long):
        assert turned_away(built[400]) == [row]
        assert row[1] not in [causes for _, causes in turned_away(built[500])]
    # The century of 500 stepped alone from the snapshot of 400 is the same.
    alone = stepped(ground, ward(361, 430), short[400].snapshot, 500)[500]
    whole = short[500]
    assert alone.snapshot.tables.keys() == whole.snapshot.tables.keys()
    for name, table in whole.snapshot.tables.items():
        for column, values in table.columns.items():
            np.testing.assert_array_equal(alone.snapshot.tables[name].columns[column], values)
    assert (alone.events, alone.facts, alone.entities, alone.fates) == (
        whole.events, whole.facts, whole.entities, whole.fates)
