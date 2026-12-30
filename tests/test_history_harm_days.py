"""Harm on its day (LW-R8) on the small synthetic world: what entries, wards and troubles do
on the days they hold and on no other. Each promise is a pair: the same century without the
entry, or with it a day earlier or later."""

from dataclasses import replace
from typing import Any

import numpy as np
import pytest
from history_ground import synthetic_ground
from test_history_authored import BASE, FAMINE, km, scenario
from test_history_wars import R_KM, SETTINGS, FixedDraws, kingdom, row, shock_of, unit_of

from map_maker.history.application.build import check_scenario
from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ground import Ground
from map_maker.history.domain.ids import Identity, act_identity, cell_of, generated
from map_maker.history.domain.record import Event, EventKind, Lever
from map_maker.history.domain.settings import Settings
from map_maker.history.domain.state import Century, Snapshot
from map_maker.history.pipeline import people, plunder, step, wards
from map_maker.history.pipeline.marches import Blame
from map_maker.history.pipeline.spans import SackKind
from map_maker.history.pipeline.troubles import Trouble
from map_maker.history.pipeline.world import World

AREA = {"lon": FAMINE[0], "lat": FAMINE[1], "km": FAMINE[2]}


@pytest.fixture(scope="module")
def ground() -> Ground:
    return synthetic_ground()


def stepped(ground: Ground, events: list[dict[str, Any]], previous: Snapshot, last: int,
            base: dict[str, Any] = BASE) -> dict[int, Century]:
    """The centuries of ``base`` with ``events`` from ``previous`` to ``last``, by year."""
    made = scenario(base | {"events": events})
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


# -- a sack for each cause ----------------------------------------------------------------------


def lasting(event: Event) -> list[bool]:
    """The harms of an event to its town: whether each lasts."""
    return [f.numbers["lasting"] is True for f in event.effects if f.lever is Lever.TOWN_DAMAGE]


WARS = tuple(Identity.parse(f"event-0000000000w{n}") for n in range(2))
RAIDS = tuple(Identity.parse(f"event-0000000000r{n}") for n in range(2))
NODES = np.array([3, 7, 12], np.int64)
TOWNS = tuple(generated("town", 100, cell_of(n * 0.1, 0.0)) for n in NODES.tolist())


def harmed() -> plunder.Plundered:
    """The first town: a capital the first war sacked, a prize of both raids (the first of
    which its stronghold fell to as well) and on the second war's march. The second: a
    capital the first war sacked. The third: on the first war's march, and its capital."""
    raider = kingdom(100, 30)
    first, second = (Blame(war, kingdom(100, 20 + n), SackKind.OTHER)
                     for n, war in enumerate(WARS))
    raids = (Blame(RAIDS[0], raider, SackKind.STRONGHOLD_TOWN),
             Blame(RAIDS[0], raider, SackKind.PRIZE), Blame(RAIDS[1], raider, SackKind.PRIZE))
    struck = plunder.Struck(
        np.array([1.0, 0.0, 1.0]), (second, None, first), np.ones(3, bool), (first,) * 3,
        np.array([True, False, False]), np.array([True, False, False]),
        np.array([True, False, False]), (raids, (), ()))
    peace = plunder.Peace(np.zeros(3, np.int64), np.ones(3), np.array([0]), np.array([-1]),
                          np.array([1]))
    _, _, lon, lat = row()
    return plunder.plunder(
        200, SETTINGS, FixedDraws(0.5), NODES, TOWNS, np.ones(3, bool), struck, peace,
        (kingdom(100, 7),), (), unit_of(lon, lat).astype(np.float32), R_KM, lon, lat,
        shock=shock_of(NODES, 200))


def test_an_act_s_key_hashes_its_kind_cause_and_subject_alone() -> None:
    town = Identity.parse("town-7k2m9qx4hd3f")
    assert str(act_identity("sack", WARS[0], town)) == "event-7pnyhmk9673p"
    assert str(act_identity("sack", WARS[1], town)) == "event-es4845epbneq"
    assert str(act_identity("raid", WARS[0], town)) == "event-j8b8kwxgy6c5"


def test_every_cause_has_a_sack_of_its_own() -> None:
    done = harmed()
    assert all(e.kind is EventKind.SACK for e in done.events)
    found = [(e.who[0].id, e.caused_by, lasting(e)) for e in done.events]
    assert found == [
        # The capital's blow on the war that sacked it; the lasting loss on the first by arms.
        (TOWNS[0], (WARS[0],), [False]), (TOWNS[0], (RAIDS[0],), [True]),
        (TOWNS[0], (RAIDS[1],), []), (TOWNS[0], (WARS[1],), []),
        (TOWNS[1], (WARS[0],), [False]),
        # A war's march and its sack of the capital are one act.
        (TOWNS[2], (WARS[0],), [False, True])]
    for event in done.events:
        assert event.id == act_identity("sack", event.caused_by[0], event.who[0].id)
        assert (event.id in done.by_arms) == (
            event.who[0].id == TOWNS[2] or event.caused_by[0] != WARS[0])


def test_the_lasting_loss_is_on_the_earliest_sack_that_earned_it() -> None:
    done = harmed()
    capital, first, second, march, other, third = done.events

    def dated(days: dict[Identity, int]) -> dict[Identity, Event]:
        """The rows on ``days`` of the year 150, the others on its last, once charged."""
        rows = [replace(e, start=StandardDate(150, days.get(e.id, 360), Precision.DAY))
                for e in done.events]
        out = plunder.charged(rows, done.by_arms)
        assert [e.id for e in out] == [e.id for e in rows]
        for now, then in zip(plunder.damage(out, TOWNS), plunder.damage(rows, TOWNS),
                             strict=True):
            assert now.tolist() == then.tolist()  # the towns bear what they bore
        return {e.id: e for e in out}

    # The sack of the capital comes first of all and bears no loss it did not earn.
    got = dated({capital.id: 1, march.id: 20, second.id: 30, first.id: 40, other.id: 1})
    assert {i: lasting(e) for i, e in got.items()} == {
        capital.id: [False], march.id: [True], second.id: [], first.id: [], other.id: [False],
        third.id: [False, True]}
    assert got[march.id].effects == first.effects  # moved whole
    # On one day the identity decides.
    tie = min((first, second, march), key=lambda e: str(e.id))
    got = dated({})
    assert [i for i, e in got.items() if True in lasting(e)] == [tie.id, third.id]
    # A loss no sack by arms can bear, or two of one town, is a fault of a rule.
    with pytest.raises(plunder.PlunderError, match="can bear"):
        plunder.charged(done.events, done.by_arms - {e.id for e in (first, second, march)})
    with pytest.raises(plunder.PlunderError, match="2 lasting losses"):
        plunder.charged((*done.events, replace(march, id=WARS[0], effects=first.effects)),
                        done.by_arms)


@pytest.mark.slow
@pytest.mark.parametrize(("seed", "town", "harm", "start"), [
    (1, "town-256d2cy67pxa", "raid", 150), (1, "town-k53952gj1rdz", "raid", 471),
    (5, "town-zrd29n4treh7", "sack", 1190)])
def test_a_ward_leaves_the_sacks_dated_before_it(
        ground: Ground, seed: int, town: str, harm: str, start: int) -> None:
    """Pairs of the eleventh reading: the ward turns a later cause's harm away, and every row
    dated before it is the same as without it, the lasting loss included."""
    last = (start + 99) // 100 * 100
    plain = {k: v for k, v in BASE.items() if k != "faiths"} | {
        "seed": seed, "span": {"first": 100, "last": last}}
    entry = {"id": "event-the-ward", "kind": "custom", "start": {"year": start},
             "lasts": {"years": 100},
             "effects": [{"lever": "protect", "target": town, "harms": [harm]}]}
    before = stepped(ground, [], Snapshot.empty(0), last - 100, plain)[last - 100].snapshot
    without, warded = (stepped(ground, events, before, last, plain)[last].events
                       for events in ([], [entry]))
    assert [e for e in without if e.start.year < start] == [
        e for e in warded if e.start.year < start]
    target = Identity.parse(town)

    def sacks(rows: tuple[Event, ...]) -> int:
        return sum(e.kind is EventKind.SACK and e.who[0].id == target for e in rows)

    assert sacks(warded) < sacks(without)
