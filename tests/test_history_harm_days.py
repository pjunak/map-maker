"""Harm on its day (LW-R8) on the small synthetic world: what entries, wards and troubles do
on the days they hold and on no other. Each promise is a pair: the same century without the
entry, or with it a day earlier or later."""

from dataclasses import replace
from typing import Any, cast

import numpy as np
import pytest
from history_ground import synthetic_ground
from test_history_authored import BASE, FAMINE, km, scenario
from test_history_wars import R_KM, SETTINGS, FixedDraws, kingdom, row, share_of, shock_of, unit_of

from map_maker.history.application.build import check_scenario
from map_maker.history.domain.dates import (
    Duration,
    DurationUnit,
    Precision,
    StandardDate,
    date_of,
    first_day,
)
from map_maker.history.domain.fates import Code, Fate
from map_maker.history.domain.ground import Ground
from map_maker.history.domain.ids import (
    Identity,
    act_identity,
    cell_of,
    generated,
    generated_of,
)
from map_maker.history.domain.record import Event, EventKind, Lever, Origin, Predicate
from map_maker.history.domain.settings import Settings
from map_maker.history.domain.state import Century, Snapshot
from map_maker.history.pipeline import harm as harms
from map_maker.history.pipeline import people, plunder, spans, step, wards
from map_maker.history.pipeline.dating import Dated, Rows
from map_maker.history.pipeline.marches import Blame, WarDraft
from map_maker.history.pipeline.spans import SackKind
from map_maker.history.pipeline.troubles import Trouble
from map_maker.history.pipeline.wards import Turned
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


# -- a state inside one century ------------------------------------------------------------------


def a_kingdom(name: str) -> Identity:
    return Identity.parse(f"kingdom-{name}")


def relation(target: str, start: dict[str, int], lasts: dict[str, int], kind: str,
             other: str | None = None) -> dict[str, Any]:
    return {"id": "event-the-short-bond", "kind": "custom", "start": start, "lasts": lasts,
            "effects": [{"lever": "relation", "target": str(a_kingdom(target)), "relation": kind}
                        | ({} if other is None else {"with": str(a_kingdom(other))})]}


def told(century: Century, subject: Identity, predicate: Predicate
         ) -> list[tuple[str, str, int, int | None, bool]]:
    """The century's facts on a subject by date: what is set or ended, when, and whether
    by the entry."""
    return [(fact.op.value, str(fact.o).split("-", 1)[1], fact.at.year, fact.at.day,
             str(fact.by) == "event-the-short-bond")
            for fact in sorted(century.facts, key=lambda f: f.at.sort_key())
            if fact.s == subject and fact.p is predicate]


def same_snapshot(a: Snapshot, b: Snapshot) -> bool:
    return a.tables.keys() == b.tables.keys() and all(
        a.tables[t].columns.keys() == b.tables[t].columns.keys() and all(
            np.array_equal(column, b.tables[t].columns[name])
            for name, column in a.tables[t].columns.items()) for t in a.tables)


# Found on the synthetic world's century of 200: the rules free the first kingdom of its
# overlord 0j23 in 188, give the second its first overlord gc0n in 148, and leave the third
# under bpgh. The test asserts these premises on the century without the entry.
@pytest.mark.parametrize("event, facts, without", [
    (relation("qcm7kvbej4tk", {"year": 120, "day": 31}, {"days": 14000}, "client",
              "jwjv9c4vha27"),
     [("set", "jwjv9c4vha27", 120, 31, True), ("set", "0j23vjep4634", 158, 351, True),
      ("end", "0j23vjep4634", 188, None, False)],
     [("end", "0j23vjep4634", 188, None, False)]),
    (relation("a4f9cg7t35sk", {"year": 120}, {"years": 40}, "client", "3gxmk61v7a9f"),
     [("set", "3gxmk61v7a9f", 120, None, True), ("end", "3gxmk61v7a9f", 160, None, True),
      ("set", "gc0nj4ska8gx", 180, None, False)],
     [("set", "gc0nj4ska8gx", 148, None, False)]),
    # It ends in the century's last year: the rules' own overlord follows it at once.
    (relation("a4f9cg7t35sk", {"year": 180}, {"days": 7300}, "client", "3gxmk61v7a9f"),
     [("set", "3gxmk61v7a9f", 180, None, True), ("set", "gc0nj4ska8gx", 200, None, False)],
     [("set", "gc0nj4ska8gx", 148, None, False)]),
    # The rules free it of the overlord it had, in that same year: the entry's goes too.
    (relation("qcm7kvbej4tk", {"year": 180}, {"years": 20}, "client", "jwjv9c4vha27"),
     [("set", "jwjv9c4vha27", 180, None, True), ("end", "0j23vjep4634", 200, None, False),
      ("end", "jwjv9c4vha27", 200, None, True)],
     [("end", "0j23vjep4634", 188, None, False)]),
    (relation("xwfryczf52sm", {"year": 120}, {"years": 40}, "free"),
     [("end", "bpgh1mgczkqf", 120, None, True), ("set", "bpgh1mgczkqf", 160, None, True)], []),
    # It names the overlord it had: nothing changes hands.
    (relation("xwfryczf52sm", {"year": 120}, {"years": 40}, "client", "bpgh1mgczkqf"), [], []),
])
def test_an_overlord_inside_one_century_is_told_by_its_days_and_leaves_the_snapshot(
        ground: Ground, plain: dict[int, Century], event: dict[str, Any], facts: list[Any],
        without: list[Any]) -> None:
    century = stepped(ground, [event], plain[100].snapshot, 200)[200]
    client = Identity.parse(event["effects"][0]["target"])
    assert told(plain[200], client, Predicate.OVERLORD) == without
    assert told(century, client, Predicate.OVERLORD) == facts
    assert same_snapshot(century.snapshot, plain[200].snapshot)
    [fate] = century.fates
    assert (fate.fate, fate.notes) == (Fate.HONOURED, ())
    row = next(e for e in century.events if str(e.id) == "event-the-short-bond")
    assert row.start.year == event["start"]["year"] and row.lasts is not None
    # Only the rows that change its overlord wait for the entry's end.
    moved = {e.id for e in plain[200].events} - {e.id for e in century.events if e in
                                                 plain[200].events}
    assert all(e.kind in (EventKind.BECAME_CLIENT, EventKind.LEFT_OVERLORD)
               and e.who[0].id == client for e in plain[200].events if e.id in moved)


@pytest.mark.parametrize("kind", ["hostile", "allied", "neutral"])
def test_another_relation_inside_one_century_is_only_its_own_row(
        ground: Ground, plain: dict[int, Century], kind: str) -> None:
    event = relation("qcm7kvbej4tk", {"year": 120}, {"years": 40}, kind, "jwjv9c4vha27")
    century = stepped(ground, [event], plain[100].snapshot, 200)[200]
    assert same_snapshot(century.snapshot, plain[200].snapshot)
    assert century.facts == plain[200].facts
    assert [e for e in century.events if e not in plain[200].events] == [
        next(e for e in century.events if str(e.id) == "event-the-short-bond")]
    assert [(f.fate, f.notes) for f in century.fates] == [(Fate.HONOURED, ())]


def test_a_kingdom_that_begins_after_an_entry_s_years_leaves_it_nothing_to_act_on(
        ground: Ground, plain: dict[int, Century]) -> None:
    young = a_kingdom("srbjdh4mjy3k")
    [born] = [e.born for e in plain[300].entities if e.id == young]
    assert born.year == 245
    early = relation(young.key, {"year": 220}, {"years": 20}, "client", "jw8z3n6d54mv")
    across = relation(young.key, {"year": 240}, {"years": 10}, "client", "jw8z3n6d54mv")
    centuries = {name: stepped(ground, [event], plain[200].snapshot, 300)[300]
                 for name, event in (("early", early), ("across", across))}
    rule = told(plain[300], young, Predicate.OVERLORD)
    assert [(op, year >= 245) for op, _, year, _, _ in rule] == [("set", True)]
    assert not any(by for *_, by in told(centuries["early"], young, Predicate.OVERLORD))
    [fate] = centuries["early"].fates
    assert fate.fate is Fate.NOT_REACHED
    assert [note.code for note in fate.notes] == [Code.FOUND_NOTHING]
    # One that reaches past its beginning holds it from then on.
    assert told(centuries["across"], young, Predicate.OVERLORD)[:2] == [
        ("set", "jw8z3n6d54mv", 245, None, True), ("end", "jw8z3n6d54mv", 250, None, True)]
    assert centuries["across"].fates[0].fate is Fate.HONOURED


def test_a_creed_inside_one_century_is_told_by_its_days_and_leaves_the_snapshot(
        ground: Ground) -> None:
    """Two faiths; a court of the old ways and one that holds a faith are both held to the
    other for twenty years of the century of 300."""
    dusk = {"id": "faith-the-dusk", "founded": 150,
            "place": {"lon": FAMINE[0], "lat": FAMINE[1]}}
    base = BASE | {"faiths": [*BASE["faiths"], dusk]}
    before = stepped(ground, [], Snapshot.empty(0), 300, base)
    kingdoms = {year: before[year].snapshot.tables["kingdom"].columns for year in (200, 300)}
    held = {generated_of("kingdom", int(k)): int(c) for k, c in zip(
        kingdoms[200]["identity"], kingdoms[200]["creed"], strict=True)}
    going = {generated_of("kingdom", int(k)) for k in kingdoms[300]["identity"]}
    old_ways = next(k for k, c in held.items() if c == 0 and k in going)
    dawn = next(k for k, c in held.items() if c == 1 and k in going)
    for court, was in ((old_ways, None), (dawn, "the-dawn")):
        event = {"id": "event-the-short-bond", "kind": "court_converted",
                 "start": {"year": 220, "day": 11}, "lasts": {"years": 20},
                 "who": [{"role": "court", "id": str(court)},
                         {"role": "faith", "id": "faith-the-dusk"}]}
        century = stepped(ground, [event], before[200].snapshot, 300, base)[300]
        rule = told(before[300], court, Predicate.CREED)
        assert told(century, court, Predicate.CREED)[:2] == [
            ("set", "the-dusk", 220, 11, True),
            ("end", "the-dusk", 240, 11, True) if was is None else ("set", was, 240, 11, True)]
        after = told(century, court, Predicate.CREED)[2:]
        assert [(op, o) for op, o, *_ in after] == [(op, o) for op, o, *_ in rule]
        assert all(year > 240 for _, _, year, _, _ in after)
        assert same_snapshot(century.snapshot, before[300].snapshot)
        assert [(f.fate, f.notes) for f in century.fates] == [(Fate.HONOURED, ())]


def test_a_size_band_inside_one_century_finds_no_size_to_hold(
        ground: Ground, plain: dict[int, Century]) -> None:
    town = "town-em189w269m6n"
    band = {"lever": "size_band", "target": town, "least": 1, "most": 2000}
    ward = {"lever": "protect", "target": town, "harms": ["pestilence"]}
    for effects, fate, fit in (([band], Fate.NOT_REACHED, False), ([ward, band], Fate.IN_PART,
                                                                   True)):
        event = {"id": "event-the-short-band", "kind": "custom", "start": {"year": 330},
                 "lasts": {"years": 10}, "effects": effects}
        century = stepped(ground, [event], plain[300].snapshot, 400)[400]
        assert same_snapshot(century.snapshot, plain[400].snapshot)
        [row] = century.fates
        assert (row.fate, [n.code for n in row.notes]) == (fate, [Code.FOUND_NOTHING])
        assert row.notes[0].part == len(effects) - 1 and (row.fit is not None) == fit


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


def taken(event: Event) -> list[float]:
    """The shares the harms of an event take from its town."""
    return [float(cast(float, f.numbers["share"])) for f in event.effects
            if f.lever is Lever.TOWN_DAMAGE]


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
        (kingdom(100, 7),), (), unit_of(lon, lat).astype(np.float32), R_KM, lon, lat)


def test_an_act_s_key_hashes_its_kind_cause_and_subject_alone() -> None:
    town = Identity.parse("town-7k2m9qx4hd3f")
    assert str(act_identity("sack", WARS[0], town)) == "event-7pnyhmk9673p"
    assert str(act_identity("sack", WARS[1], town)) == "event-es4845epbneq"
    assert str(act_identity("raid", WARS[0], town)) == "event-j8b8kwxgy6c5"


def test_every_cause_has_a_sack_of_its_own() -> None:
    done = harmed()
    assert all(e.kind is EventKind.SACK and not e.effects for e in done.events)
    found = [(e.who[0].id, e.caused_by) for e in done.events]
    assert found == [(TOWNS[0], (WARS[0],)), (TOWNS[0], (RAIDS[0],)), (TOWNS[0], (RAIDS[1],)),
                     (TOWNS[0], (WARS[1],)), (TOWNS[1], (WARS[0],)), (TOWNS[2], (WARS[0],))]
    for event in done.events:
        assert event.id == act_identity("sack", event.caused_by[0], event.who[0].id)
    assert [(a.row, a.cause) for a in done.acts] == [
        (e.id, e.caused_by[0]) for e in done.events]
    march, fell, prize = plunder.ON_MARCH, plunder.STRONGHOLD_FELL, plunder.PRIZE
    assert [(a.town, set(a.harms), a.why) for a in done.acts] == [
        (0, {"conquest"}, 0), (0, {"raid"}, fell | prize), (0, {"raid"}, prize),
        (0, {"sack"}, march), (1, {"conquest"}, 0),
        # A war's march and its sack of the capital are one act.
        (2, {"conquest", "sack"}, march)]


def test_each_harm_of_a_town_takes_half_of_what_the_one_before_took() -> None:
    done = harmed()
    capital, first, second, march, other, third = done.events
    shock = shock_of(NODES, 200)
    s = [share_of(v) for v in shock.tolist()]
    blow = SETTINGS.wars.sack

    def dated(days: dict[Identity, int], without: tuple[Event, ...] = ()
              ) -> tuple[dict[Identity, list[float]], list[list[Any]]]:
        """The rows on ``days`` of the year 150, the others on its last, once charged, but
        for those a ward turned away: the shares each row takes, the blow first, and what
        the towns stage applies."""
        away = {e.id for e in without}
        rows = [replace(e, start=StandardDate(150, days.get(e.id, 360), Precision.DAY))
                for e in done.events if e.id not in away]
        acts = [a for a in done.acts if a.row not in away]
        out = plunder.charged(rows, acts, TOWNS, shock, SETTINGS.wars.sack)
        assert [replace(e, effects=()) for e in out] == rows
        assert all(lasting(e) == [w != blow for w in taken(e)] for e in out)
        scars = plunder.Scars.of(out, TOWNS, shock)
        assert scars.shock.tolist() == pytest.approx(
            [-sum(np.log1p(-w) for e in out for w in taken(e)
                  if w != blow and e.who[0].id == town) for town in TOWNS])
        return {e.id: taken(e) for e in out}, [
            values.tolist() for values in plunder.felt(out, acts, TOWNS)]

    # The sack of the capital comes first of all, but alone it is no harm that counts.
    days = {capital.id: 1, march.id: 20, second.id: 30, first.id: 40, other.id: 1}
    got, felt = dated(days)
    assert got == {capital.id: [blow], march.id: [s[0]], second.id: [s[0] / 2],
                   first.id: [s[0] / 4], other.id: [blow], third.id: [blow, s[2]]}
    bits = plunder.ON_MARCH | plunder.STRONGHOLD_FELL | plunder.PRIZE
    assert felt == [[True] * 3, [True, False, True], [bits, 0, plunder.ON_MARCH]]
    # With the earliest turned away, each later one is a harm earlier.
    got, felt = dated(days, (march,))
    assert (got[second.id], got[first.id]) == ([s[0]], [s[0] / 2])
    assert felt[2] == [plunder.STRONGHOLD_FELL | plunder.PRIZE, 0, plunder.ON_MARCH]
    # On one day the identity decides.
    got, _ = dated({})
    for n, tie in enumerate(sorted((first, second, march), key=lambda e: str(e.id))):
        assert got[tie.id] == [s[0] / 2**n]
    # Towns founded in the century have no rows: only a sack of the capital is felt.
    young = [replace(a, row=None) for a in done.acts]
    assert [v.tolist() for v in plunder.felt((), young, TOWNS)[:2]] == [[True] * 3, [False] * 3]
    # With every sack by arms turned away, only the blow of the capital is left.
    got, felt = dated(days, (first, second, march))
    assert got[capital.id] == [blow] and felt[1:] == [[False, False, True],
                                                      [0, 0, plunder.ON_MARCH]]


@pytest.mark.slow
@pytest.mark.parametrize(("seed", "town", "harm", "start"), [
    (1, "town-256d2cy67pxa", "raid", 150), (1, "town-k53952gj1rdz", "raid", 471),
    (5, "town-zrd29n4treh7", "sack", 1190)])
def test_a_ward_leaves_the_sacks_dated_before_it(
        ground: Ground, seed: int, town: str, harm: str, start: int) -> None:
    """Pairs of the development review: the ward turns a later cause's harm away, and every row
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


# -- the judge on a toy century -----------------------------------------------------------------

LOSS = 0.4
"""The share of a town's trade the toy's sacks take."""
SITES = np.array([3, 7, 12, 16, 21], np.int64)
A, B, C, E, F = TOY = tuple(generated("town", 100, cell_of(n * 0.1, 0.0)) for n in SITES.tolist())
RAIDER, RAIDED = kingdom(100, 30), kingdom(100, 7)


class Toy:
    """The century of days 0 to 99, a day a year (so day d is the day number d + 1): raids
    that each took one town, with the towns ahead of them by their scores and the day each
    would be reached; a sack lasts a day. ``old``: the towns that stood before it."""

    settings = spans.SpanSettings(
        replace(SETTINGS, refine=replace(SETTINGS.refine, room_days=1, sack_days=1)), 1)

    def __init__(self, *raids: tuple[Identity, int, tuple[tuple[Identity, int], ...]],
                 fell: bool = False, old: tuple[Identity, ...] = TOY) -> None:
        self.old = np.array([town in old for town in TOY])
        _, _, self.lon, self.lat = row()
        marches: list[Event] = []
        sacks: list[Event] = []
        drafts: list[WarDraft] = []
        acts: list[plunder.Act] = []
        wars: dict[Identity, spans.War] = {}
        plans: dict[Identity, spans.Plan] = {}
        for raid, (town, day, ahead) in zip(RAIDS, raids, strict=False):
            node = int(SITES[TOY.index(town)])
            sack = plunder.sack_row(100, town, node, raid, RAIDER, self.lon, self.lat)
            kind = SackKind.STRONGHOLD_TOWN if fell else SackKind.PRIZE
            stops = sorted(((town, day), *ahead), key=lambda stop: stop[1])
            road = tuple((int(SITES[TOY.index(t)]), at + 1) for t, at in stops)
            way = tuple(n for n, _ in road[:stops.index((town, day)) + 1])
            draft = WarDraft(
                raid, spans.March.RAID, RAIDER, RAIDED, 100, way, SITES,
                prizes=() if fell else (spans.Spot(town, node),), road=tuple(n for n, _ in road),
                ahead=tuple(spans.Spot(t, int(SITES[TOY.index(t)])) for t, _ in ahead),
                sacks=((spans.Sack(sack.id, spans.Spot(town, node)), kind),))
            siege = spans.Act(
                WARS[0], EventKind.SIEGE, spans.Ground.STRONGHOLD, len(way) - 1, sack.where, day,
                day + 1, spans.Side.ATTACKER, spans.How.TAKEN, False, True, None, False)
            plans[raid] = spans.Plan(
                raid, 100, 1, 1, 1, day + 2, (siege,) if fell else (), (), way,
                tuple(at for _, at in road[:len(way)]), () if fell else ((town, day + 1),),
                spans.Shortening.NONE, None, road,
                tuple((t, stops.index((t, at))) for t, at in ahead))
            wars[raid] = draft.war(placed=100, after=1, depth=0)
            drafts.append(draft)
            acts.append(plunder.Act(TOY.index(town), raid, RAIDER, frozenset({"raid"}),
                                    plunder.PRIZE, sack.id))
            sacks.append(replace(sack, start=date_of(day + 1, 1),
                                 lasts=Duration(1, DurationUnit.DAYS)))
            marches.append(Event(raid, EventKind.RAID, date_of(1, 1), plans[raid].span.lasts,
                                 sack.where, (), (), None, (), Origin.GENERATED, 0.0, 0.0))
        self.dated = Dated({"history.raids": Rows(events=tuple(marches)),
                            plunder.STAGE: Rows(events=tuple(sacks))}, wars, plans, ())
        none = np.zeros(len(SITES))
        self.plundered = plunder.Plundered(
            none, none > 0, none > 0, none.astype(np.uint8), tuple(sacks), tuple(drafts),
            tuple(acts))

    def judge(self, *held: tuple[Identity, int, int], harm: str = "raid"
              ) -> tuple[harms.Judged, tuple[Event, ...]]:
        """The century judged with a ward for each of ``held`` (its town, its first day and
        the day after its last), and its ``spared`` rows."""
        made = wards.Wards(tuple(
            wards.Ward(Identity.parse(f"event-the-ward-{n}"), first + 1, after + 1, town,
                       frozenset({harm})) for n, (town, first, after) in enumerate(held)), 1)
        done = harms.judge(100, self.settings, self.dated, self.plundered, made, self.old, SITES,
                           TOY, self.lon, self.lat)
        spared, late = wards.spared(100, done.turned, made, dict(zip(TOY, SITES, strict=True)),
                                    self.lon, self.lat)
        assert late == ()
        return done, spared

    @staticmethod
    def rows(events: tuple[Event, ...]) -> set[tuple[Identity, Identity, int]]:
        """The town, the raid and the day of each row."""
        return {(e.who[0].id, e.caused_by[0], e.start.year - 1) for e in events}

    def sacks(self, done: harms.Judged) -> set[tuple[Identity, Identity, int]]:
        return self.rows(done.dated.rows[plunder.STAGE].events)


@pytest.mark.parametrize(("held", "sacked", "spared"), [
    ((0, 0), {40, 99}, set[int]()),
    ((99, 100), {40}, {99}),
    ((98, 99), {40, 99}, set[int]()), ((41, 99), {40, 99}, set[int]()),  # not on a day of harm
    ((40, 41), {99}, {40}),
    ((40, 100), set[int](), {40, 99}),
])
def test_the_toy_century(held: tuple[int, int], sacked: set[int], spared: set[int]) -> None:
    """Raid 0 reaches the town on day 40, raid 1 on day 99; what a ward from the first day of
    ``held`` until the second leaves of them."""
    toy = Toy((A, 40, ()), (A, 99, ()))
    day_of = {40: RAIDS[0], 99: RAIDS[1]}
    done, away = toy.judge((A, *held))
    before = {e.id: e for e in toy.plundered.events}
    left = done.dated.rows[plunder.STAGE].events
    assert all(before[e.id] == e for e in left)  # each row that stands is the same row
    assert toy.sacks(done) == {(A, day_of[d], d) for d in sacked}
    assert toy.rows(away) == {(A, day_of[d], d) for d in spared}
    assert {e.caused_by[1:] for e in away} <= {(Identity.parse("event-the-ward-0"),)}
    # The raids spend their days, whatever became of them.
    assert done.dated.rows["history.raids"] == toy.dated.rows["history.raids"]
    # The first sack that stands takes the whole share, the second half of it.
    shock = np.full(len(SITES), -np.log(1 - LOSS))
    rows = plunder.charged(left, done.acts, TOY, shock, SETTINGS.wars.sack)
    losses = {e.start.year - 1: [float(f.numbers["share"]) for f in e.effects] for e in rows}
    assert losses == {d: [pytest.approx(LOSS / 2**n)] for n, d in enumerate(sorted(sacked))}
    kept, felt = {0: (1.0, 0.0), 1: (0.8, 0.511), 2: (0.72, 0.734)}[len(sacked)]
    assert np.prod([1 - share / 2 for (share,) in losses.values()]) == pytest.approx(kept)
    assert plunder.Scars.of(rows, TOY, shock).shock.tolist() == pytest.approx(
        [felt, 0, 0, 0, 0], abs=1e-3)
    robbed = plunder.felt(rows, done.acts, TOY)[1]
    assert robbed.tolist() == [bool(sacked), False, False, False, False]


def test_a_raid_turned_away_goes_on_to_the_next_town_ahead() -> None:
    """The raid takes A on day 10. By its scores C comes next, which it passed on day 8,
    then E, which it reaches on day 15, and B, on day 12."""
    toy = Toy((A, 10, ((C, 8), (E, 15), (B, 12))))
    raid = RAIDS[0]

    def lasts(done: harms.Judged) -> int:
        (march,) = done.dated.rows["history.raids"].events
        assert march.lasts is not None and march.start == date_of(1, 1)
        assert march.lasts.amount == done.dated.plans[raid].end - 1
        return march.lasts.amount

    plain, _ = toy.judge()
    assert (toy.sacks(plain), lasts(plain)) == ({(A, raid, 10)}, 11)
    # A ward of another day, or against another harm, leaves it where it is.
    for done, away in (toy.judge((A, 11, 90)), toy.judge((A, 0, 10)),
                       toy.judge((A, 10, 11), harm="sack")):
        assert (toy.sacks(done), lasts(done), away) == ({(A, raid, 10)}, 11, ())
    done, away = toy.judge((A, 10, 11))
    assert (toy.sacks(done), lasts(done)) == ({(E, raid, 15)}, 16)
    assert toy.rows(away) == {(A, raid, 10)}
    (sack,) = done.dated.rows[plunder.STAGE].events
    assert sack.id == act_identity("sack", raid, E)
    assert sack.lasts == Duration(1, DurationUnit.DAYS)
    assert [(p.role, p.id) for p in sack.who] == [("town", E), ("attacker", RAIDER)]
    plan = done.dated.plans[raid]
    assert plan.prizes[-1] == (E, 16) and plan.arrival(int(SITES[TOY.index(E)])) == 16
    (act,) = done.acts
    assert (act.town, act.harms, act.why) == (TOY.index(E), {"raid"}, plunder.PRIZE)
    # Two refusals in a row: from E on day 15 nothing lies ahead, since B was passed.
    done, away = toy.judge((A, 10, 11), (E, 15, 16))
    assert (toy.sacks(done), done.acts) == (set(), ())
    assert toy.rows(away) == {(A, raid, 10), (E, raid, 15)}
    assert lasts(done) == 16  # the days are spent
    # A ward of E that does not hold the day of the visit is no refusal.
    assert toy.sacks(toy.judge((A, 10, 11), (E, 16, 90))[0]) == {(E, raid, 15)}


def test_a_raid_visits_no_town_twice_and_none_it_cannot() -> None:
    raid = RAIDS[0]
    # Two refusals in a row, then a town that takes it.
    toy = Toy((A, 10, ((B, 12), (C, 15))))
    done, away = toy.judge((A, 10, 11), (B, 12, 13))
    assert toy.sacks(done) == {(C, raid, 15)}
    assert toy.rows(away) == {(A, raid, 10), (B, raid, 12)}
    # A town reached on the day of the refusal is visited.
    toy = Toy((A, 10, ((B, 10),)))
    assert toy.sacks(toy.judge((A, 10, 11))[0]) == {(B, raid, 10)}
    # One whose sack would end after the latest end of a war of the century is not, ...
    for day, visited in ((98, {(B, raid, 98)}), (99, set[Any]())):
        toy = Toy((A, 10, ((B, day),)))
        assert toy.sacks(toy.judge((A, 10, 11))[0]) == visited
    # ... nor one founded in the century, ...
    toy = Toy((A, 10, ((B, 12), (C, 15))), old=(A, C, E, F))
    assert toy.sacks(toy.judge((A, 10, 11))[0]) == {(C, raid, 15)}
    # ... and with none ahead it goes home and keeps its days.
    toy = Toy((A, 10, ()))
    done, _ = toy.judge((A, 10, 11))
    assert not toy.sacks(done)
    assert done.dated.rows["history.raids"] == toy.dated.rows["history.raids"]


def test_a_stronghold_falls_and_its_town_is_spared() -> None:
    toy = Toy((A, 10, ((B, 12),)), fell=True)
    done, away = toy.judge((A, 10, 11))
    assert toy.rows(away) == {(A, RAIDS[0], 10)}
    (siege,) = done.dated.plans[RAIDS[0]].acts
    assert (siege.winner, siege.how, siege.sacked) == (
        spans.Side.ATTACKER, spans.How.TAKEN, False)
    assert toy.sacks(done) == {(B, RAIDS[0], 12)}  # and the raid goes on


@pytest.mark.parametrize("start, reached", [
    (date_of(13, 1), set[Any]()),  # with B it would end on the 14th day of the calendar
    (date_of(14, 1), {(B, RAIDS[0], 12)}),
    (date_of(9, 1), {(B, RAIDS[0], 12)}),  # it came in the course of the raid
    (date_of(400, 1), {(B, RAIDS[0], 12)}),
])
def test_a_raid_sent_on_ends_before_what_follows_from_it(
        start: StandardDate, reached: set[Any]) -> None:
    """What an owner's entry says a raid caused stays after the raid."""
    toy = Toy((A, 10, ((B, 12),)))
    raids = toy.dated.rows["history.raids"]
    after = replace(raids.events[0], id=WARS[1], kind=EventKind.CUSTOM, start=start,
                    caused_by=(RAIDS[0],))
    toy.dated = replace(toy.dated, rows=toy.dated.rows | {"history.other": Rows(events=(after,))})
    assert toy.sacks(toy.judge((A, 11, 12))[0]) == {(A, RAIDS[0], 10)}
    done = toy.judge((A, 10, 11))[0]
    assert toy.sacks(done) == reached
    assert done.dated.rows["history.other"].events == (after,)


def judged(done: plunder.Plundered, days: dict[Identity, int], town: Identity, against: str,
           first: int, after: int) -> harms.Judged:
    """The harms of ``harmed`` on the days of the year 150 in ``days`` (the others on its
    last), with a ward of ``town`` from the day ``first`` of that year until ``after``."""
    rows = tuple(replace(e, start=StandardDate(150, days.get(e.id, 360), Precision.DAY))
                 for e in done.events)
    made = wards.Wards((wards.Ward(Identity.parse("event-the-ward"), 150 * 360 + first - 1,
                                   150 * 360 + after - 1, town, frozenset({against})),))
    _, _, lon, lat = row()
    return harms.judge(200, spans.SpanSettings(SETTINGS, 360),
                       Dated({plunder.STAGE: Rows(events=rows)}, {}, {}, ()), done, made,
                       np.ones(3, bool), NODES, TOWNS, lon, lat)


def test_of_two_wars_at_one_town_a_ward_turns_away_the_one_on_its_day() -> None:
    """One war sacks the town as a capital on day 5, another plunders it on its march on
    day 9; the third town's capital and plunder are one act of the first war."""
    done = harmed()
    capital, _, _, march, _, third = done.events
    days = {capital.id: 5, march.id: 9, third.id: 5}

    def left(got: harms.Judged) -> set[Identity]:
        return {e.id for e in got.dated.rows[plunder.STAGE].events}

    every = {e.id for e in done.events}
    for against, first, after, gone in (
            ("conquest", 5, 6, capital), ("sack", 9, 10, march), ("conquest", 9, 10, None),
            ("sack", 5, 6, None), ("conquest", 1, 5, None), ("sack", 10, 361, None)):
        got = judged(done, days, TOWNS[0], against, first, after)
        assert left(got) == every - ({gone.id} if gone else set()), (against, first)
        assert [(t.town, t.harm, t.cause) for t in got.turned] == (
            [(TOWNS[0], against, gone.caused_by[0])] if gone else [])
    # A ward against one harm of an act leaves the other, and the row.
    got = judged(done, days, TOWNS[2], "conquest", 5, 6)
    assert left(got) == every and [t.harm for t in got.turned] == ["conquest"]
    (act,) = (a for a in got.acts if a.row == third.id)
    assert (act.harms, act.why) == ({"sack"}, plunder.ON_MARCH)
    got = judged(done, days, TOWNS[2], "sack", 5, 6)
    (act,) = (a for a in got.acts if a.row == third.id)
    assert (act.harms, act.why) == ({"conquest"}, 0)


def test_a_storm_is_judged_on_the_last_day() -> None:
    done = harmed()
    capital = done.events[0]
    war, other = WARS[0], Identity.parse("event-0000000000w9")
    conqueror = kingdom(100, 20)
    made = wards.Wards((wards.Ward(Identity.parse("event-the-late-ward"), 201 * 360 - 1,
                                   201 * 360, TOWNS[0], frozenset({"conquest"})),))
    stands = judged(done, {}, TOWNS[0], "conquest", 1, 2)
    storms = harms.Storms(stands, made, TOWNS, 201 * 360 - 1)
    assert not storms.stands(0, other) and not storms.stands(0, None)
    assert storms.stands(1, other)  # another town
    assert storms.stands(0, war)  # its war's sack of the town stands: they are one act
    assert replace(storms, last_day=201 * 360 - 2).stands(0, other)
    assert storms.turned([(0, other, conqueror)]) == (
        Turned(TOWNS[0], "conquest", other, conqueror, (made.wards[0].event,), None),)
    # The war whose sack was turned away storms nothing either, with no second row.
    gone = judged(done, {capital.id: 5}, TOWNS[0], "conquest", 5, 6)
    storms = harms.Storms(gone, wards.Wards(()), TOWNS, 201 * 360 - 1)
    assert not storms.stands(0, war) and storms.stands(0, other)
    assert storms.turned([(0, war, conqueror)]) == ()


# -- the strength of a rising's year --------------------------------------------------------------


@pytest.mark.parametrize(("year", "name", "blessed", "free"), [
    (300, "event-1q733mtq410e", "kingdom-cm0erane11q2", False),  # the client that rises
    (400, "event-g4f4f30mf8et", "kingdom-84n3z8r496d2", True),  # the crown it rises against
])
def test_a_blessing_turns_a_rising_of_its_years_and_none_before_it(
        ground: Ground, year: int, name: str, blessed: str, free: bool) -> None:
    base = world_of(1, year)
    before = stepped(ground, [], Snapshot.empty(0), year - 100, base)[year - 100].snapshot

    def told(events: list[dict[str, Any]]) -> tuple[Event, list[Event]]:
        """The rising, which is its war, and what followed from it."""
        century = stepped(ground, events, before, year, base)[year]
        (rising,) = (e for e in century.events if str(e.id) == name)
        return rising, [e for e in century.events if rising.id in e.caused_by]

    def broke_free(rising: Event) -> bool:  # it and its crown are enemies then
        return any(f.numbers.get("relation") == "hostile" for f in rising.effects)

    def blessing(first: int, day: int = 1) -> list[dict[str, Any]]:
        return [{"id": "event-the-blessing", "kind": "custom",
                 "start": {"year": first, "day": day}, "lasts": {"years": year - first + 50},
                 "effects": [{"lever": "strength", "target": blessed, "factor": 3.0}]}]

    rising, after = told([])
    placed = rising.start.year
    assert broke_free(rising) is free and rising.lasts is not None and bool(after) is free
    # By the share of the century it holds, the blessing would turn the rising in each case.
    for late in (blessing(placed + 1), blessing(placed, 2)):
        assert told(late) == (rising, after)
    turned, _ = told(blessing(placed))
    assert broke_free(turned) is not free and turned.start.year == placed


# -- wards on real harms of the synthetic world -------------------------------------------------

THE_WARD = Identity.parse("event-the-ward")


def warded(town: Identity, first: int, after: int, harms: list[str]) -> list[dict[str, Any]]:
    """A ward of ``town`` on the day numbers from ``first`` until ``after``."""
    start = date_of(first, 360)
    return [{"id": str(THE_WARD), "kind": "custom",
             "start": {"year": start.year, "day": start.day}, "lasts": {"days": after - first},
             "effects": [{"lever": "protect", "target": str(town), "harms": harms}]}]


def world_of(seed: int, last: int) -> dict[str, Any]:
    return {k: v for k, v in BASE.items() if k != "faiths"} | {
        "seed": seed, "span": {"first": 100, "last": last}}


def last_day(date: StandardDate) -> int:
    """The last day a row of ``date`` can lie on."""
    return date.year * 360 + (360 if date.day is None else date.day) - 1


def same_state(one: Century, two: Century) -> bool:
    a, b = one.snapshot.tables, two.snapshot.tables
    return a.keys() == b.keys() and all(
        table.columns.keys() == b[name].columns.keys() and all(
            np.array_equal(values, b[name].columns[column])
            for column, values in table.columns.items()) for name, table in a.items())


def own(century: Century) -> list[Event]:
    """The rows of a century but the ward's own."""
    return [e for e in century.events if e.id != THE_WARD]


def of_town(century: Century, kind: EventKind, town: Identity) -> list[Event]:
    return [e for e in century.events if e.kind is kind and e.who[0].id == town]


@pytest.mark.parametrize(("seed", "year", "name", "harms"), [
    (2, 300, "town-4p2120k59068", ["conquest", "sack"]),  # a capital sacked and plundered
    (1, 200, "town-vgxmrfwdgcf0", ["sack"]),  # an army on its march
    (1, 200, "town-qqh305htnykr", ["raid"]),  # a prize of a raid with a town ahead
    (1, 200, "town-vz7bp9xrndfs", ["unrest"]),  # known to its year
])
def test_a_ward_turns_a_harm_away_on_its_day_and_on_no_other(
        ground: Ground, seed: int, year: int, name: str, harms: list[str]) -> None:
    town, base = Identity.parse(name), world_of(seed, year)
    before = stepped(ground, [], Snapshot.empty(0), year - 100, base)[year - 100].snapshot
    plain = stepped(ground, [], before, year, base)[year]
    kind = EventKind.UNREST if harms == ["unrest"] else EventKind.SACK
    (harm,) = of_town(plain, kind, town)
    # A harm known only to its year counts on the year's first day.
    day = first_day(harm.start, 360)
    assert (harm.start.day is None) == (kind is EventKind.UNREST)
    long = 360 if kind is EventKind.UNREST else 1  # wards of a year, else of a day

    def with_ward(first: int) -> Century:
        return stepped(ground, warded(town, first, first + long, harms), before, year, base)[year]

    held = with_ward(day)
    assert harm.id not in {e.id for e in held.events} and not same_state(held, plain)
    (spared,) = of_town(held, EventKind.SPARED, town)
    assert spared.start == harm.start and spared.caused_by == (*harm.caused_by, THE_WARD)
    assert {f.numbers["harms"] for f in spared.effects} == {*harms}
    # Nothing dated before the ward's first day changes but the length of a raid sent on.
    raids = {e.id for e in plain.events if e.kind is EventKind.RAID}

    def early(century: Century) -> list[Any]:
        return [replace(e, lasts=None) if e.id in raids else e for e in own(century)
                if last_day(e.start) < day] + [f for f in century.facts if last_day(f.at) < day]

    assert early(held) == early(plain) and early(plain)
    for other in (with_ward(day - long), with_ward(day + long)):
        assert own(other) == list(plain.events)
        assert (other.facts, other.entities) == (plain.facts, plain.entities)
        assert same_state(other, plain)
        (fate,) = other.fates
        assert (fate.fate, fate.notes) == (Fate.HONOURED, ())


def test_a_raid_a_ward_sent_on_takes_the_next_town(ground: Ground) -> None:
    town, base = Identity.parse("town-qqh305htnykr"), world_of(1, 200)
    before = stepped(ground, [], Snapshot.empty(0), 100, base)[100].snapshot
    plain = stepped(ground, [], before, 200, base)[200]
    (harm,) = of_town(plain, EventKind.SACK, town)
    (raid,) = harm.caused_by
    day = first_day(harm.start, 360)

    def by_raid(century: Century) -> list[Event]:
        return [e for e in century.events if e.kind is EventKind.SACK and raid in e.caused_by]

    def length(century: Century) -> tuple[int, int]:
        (march,) = (e for e in century.events if e.id == raid)
        assert march.lasts is not None
        return first_day(march.start, 360), march.lasts.amount

    held = stepped(ground, warded(town, day, day + 1, ["raid"]), before, 200, base)[200]
    (added,) = {e.id for e in by_raid(held)} - {e.id for e in by_raid(plain)}
    (visit,) = (e for e in by_raid(held) if e.id == added)
    then = first_day(visit.start, 360)
    start, lasts = length(held)
    assert then >= day and start == length(plain)[0]
    assert start + lasts >= then + 3 and lasts >= length(plain)[1]
    # Warded against there as well, on its own day, it goes home.
    second = warded(visit.who[0].id, then, then + 1, ["raid"])[0] | {"id": "event-the-next-ward"}
    both = stepped(ground, [*warded(town, day, day + 1, ["raid"]), second], before, 200,
                   base)[200]
    assert {e.id for e in by_raid(both)} == {e.id for e in by_raid(plain)} - {harm.id}
    assert {(e.who[0].id, e.start) for e in both.events if e.kind is EventKind.SPARED} == {
        (town, harm.start), (visit.who[0].id, visit.start)}


def test_a_ward_of_the_last_day_turns_away_the_storm_of_a_conqueror(ground: Ground) -> None:
    """A conqueror moves his court into this town at the end of 700 and storms it."""
    town, base = Identity.parse("town-fyw6ysnfb4hk"), world_of(3, 800)
    before = stepped(ground, [], Snapshot.empty(0), 600, base)[600].snapshot
    plain = stepped(ground, [], before, 800, base)
    (storm,) = of_town(plain[700], EventKind.SACK, town)
    assert storm.start == StandardDate(700, None, Precision.CENTURY) and lasting(storm) == [True]
    end = 701 * 360

    def moved(century: Century) -> list[Event]:
        return [e for e in century.events if e.kind is EventKind.COURT_MOVED
                and town in {w.id for w in e.who}]

    held = stepped(ground, warded(town, end - 1, end, ["conquest"]), before, 800, base)
    assert not of_town(held[700], EventKind.SACK, town)
    (spared,) = of_town(held[700], EventKind.SPARED, town)
    # The storm is known to the last year, the ward that turns it away to its last day.
    assert (spared.start, spared.caused_by) == (
        StandardDate(700, 360, Precision.DAY), (*storm.caused_by, THE_WARD))
    assert moved(held[700]) == moved(plain[700]) != []  # he moves in either way
    assert [e for e in own(held[700]) if e != spared] == [
        e for e in plain[700].events if e != storm]
    assert not of_town(held[800], EventKind.SPARED, town)  # once
    until = stepped(ground, warded(town, end - 100, end - 1, ["conquest"]), before, 700, base)
    assert own(until[700]) == list(plain[700].events) and same_state(until[700], plain[700])


def test_a_warded_century_stepped_alone_is_the_same(ground: Ground) -> None:
    """A ward of the day of a real sack in 143, in a build from the start and in the century
    stepped alone from the snapshot before; the town's raid of 181 stands."""
    town, base = Identity.parse("town-256d2cy67pxa"), world_of(1, 200)
    first = stepped(ground, [], Snapshot.empty(0), 200, base)
    sack, raid = of_town(first[200], EventKind.SACK, town)
    if sack.start.year > raid.start.year:
        sack, raid = raid, sack
    assert (sack.start.year, raid.start.year) == (143, 181)
    day = first_day(sack.start, 360)
    entry = warded(town, day, day + 1, ["sack", "conquest"])
    whole = stepped(ground, entry, Snapshot.empty(0), 200, base)
    alone = stepped(ground, entry, whole[100].snapshot, 200, base)[200]
    assert same_state(alone, whole[200])
    assert (alone.events, alone.facts, alone.entities, alone.fates) == (
        whole[200].events, whole[200].facts, whole[200].entities, whole[200].fates)
    (left,) = of_town(alone, EventKind.SACK, town)
    assert replace(left, effects=()) == replace(raid, effects=())
    (spared,) = of_town(alone, EventKind.SPARED, town)
    assert spared.start == sack.start and spared.caused_by == (*sack.caused_by, THE_WARD)
    # Unrest between the two hurt the town as well: each harm left counts for one before it.

    def losses(century: Century) -> list[list[float]]:
        harms = [e for e in century.events if e.kind in (EventKind.SACK, EventKind.UNREST)
                 and e.who[0].id == town]
        return [taken(e) for e in sorted(harms, key=lambda e: e.start.sort_key())]

    (s,) = taken(sack)
    assert losses(first[200]) == [[s], [s / 2], [s / 4]] and losses(alone) == [[s], [s / 2]]
