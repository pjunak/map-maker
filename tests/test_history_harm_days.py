"""Harm on its day (LW-R8) on the small synthetic world: what entries, wards and troubles do
on the days they hold and on no other. Each promise is a pair: the same century without the
entry, or with it a day earlier or later."""

from typing import Any

import numpy as np
import pytest
from history_ground import synthetic_ground
from test_history_authored import BASE, FAMINE, km, scenario

from map_maker.history.application.build import check_scenario
from map_maker.history.domain.ground import Ground
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.record import Lever
from map_maker.history.domain.state import Century, Snapshot
from map_maker.history.pipeline import people, step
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
    return stepped(ground, [], Snapshot.empty(0), 200)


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
