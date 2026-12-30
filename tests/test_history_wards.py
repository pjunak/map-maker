"""Wards (LW-E2): the worked example of the scenario document on the small synthetic world,
and each rule that turns a harm away from a warded town."""

import json
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from history_ground import synthetic_ground
from numpy.typing import NDArray
from test_history_authored import BASE, build, scenario
from test_history_towns import FixedDraws as TownDraws
from test_history_towns import line, people_at, two_kingdoms
from test_history_wars import (
    R_KM,
    RAID_TOWNS,
    SETTINGS,
    FixedDraws,
    fight,
    kingdom,
    peace_of,
    raid,
    raid_ground,
    realm_now,
    row,
    shock_of,
    town_ids,
    unit_of,
    war_world,
)

from map_maker.history.adapters.build_files import read_build, read_century
from map_maker.history.application.build import check_scenario
from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ids import Identity, cell_of, generated, generated_of, key_number
from map_maker.history.domain.record import EventKind, Lever, Origin, Participant
from map_maker.history.domain.scenario import AuthoredEffect, Where
from map_maker.history.domain.selectors import Point, Role
from map_maker.history.pipeline import (
    courts,
    levers,
    marches,
    plunder,
    raids,
    strongholds,
    towns,
    wards,
)
from map_maker.history.pipeline.authored import AuthoredError
from map_maker.history.pipeline.levers import LeverError
from map_maker.history.pipeline.troubles import Trouble
from map_maker.history.pipeline.wards import MarketArea, Turned, Ward, WardError, Wards

type F64 = NDArray[np.float64]

TOWN = Identity.parse("town-0000000000ab")
OTHER = Identity.parse("town-0000000000ac")
WARD = Identity.parse("event-the-quiet-ward")
D = 360  # days of a standard year
ALL = ("raid", "sack", "conquest", "unrest", "pestilence", "drought", "cold_spell", "flood")


# -- the levers --------------------------------------------------------------------------------


@pytest.mark.parametrize(("made", "match"), [
    (AuthoredEffect(Lever.PROTECT, Where(Point(1.0, 2.0), km=10.0), {"harms": ("raid",)}),
     "a place or a selector"),
    (AuthoredEffect(Lever.PROTECT, Role("a"), {"harms": ("raid",)}), "a place or a selector"),
    (AuthoredEffect(Lever.PROTECT, Identity.parse("kingdom-0000000000ab"),
                    {"harms": ("raid",)}), "acts on a town"),
    (AuthoredEffect(Lever.PROTECT, Identity.parse("town-silverford"), {"harms": ("raid",)}),
     "LW-E4"),
    (AuthoredEffect(Lever.PROTECT, TOWN, {"harms": ("raid",), "least": 3}), "takes"),
    (AuthoredEffect(Lever.SIZE_BAND, TOWN, {"least": 1, "most": 2, "share": 0.5}), "takes"),
])
def test_a_ward_acts_on_a_town_named_by_identity(made: AuthoredEffect, match: str) -> None:
    with pytest.raises(LeverError, match=match):
        levers.check(made, {}, lasting=True)


def test_a_ward_on_a_generated_town_passes() -> None:
    levers.check(AuthoredEffect(Lever.PROTECT, TOWN, {"harms": ALL}), {}, lasting=True)
    levers.check(AuthoredEffect(Lever.SIZE_BAND, TOWN, {"least": 8000, "most": 20000}), {},
                 lasting=False)


def test_bands_meet_and_bands_that_do_not_are_refused_with_the_scenario() -> None:
    made = Wards((Ward(WARD, 800 * D, 1000 * D, TOWN, least=8000.0, most=20000.0),
                  Ward(WARD, 900 * D, 1000 * D, TOWN, least=10000.0),
                  Ward(WARD, 900 * D, 1000 * D, OTHER, frozenset({"raid"}))))
    spares = made.spares("raid", (TOWN, OTHER))  # the bands are the claims' (LW-R5)
    assert spares is not None and spares.tolist() == [False, True]
    assert made.spares("sack", (TOWN, OTHER)) is None
    doc = BASE | {"events": [
        {"id": "event-a", "kind": "custom", "start": {"year": 300}, "lasts": {"years": 10},
         "effects": [{"lever": "size_band", "target": str(TOWN), "least": 9000, "most": 9500}]},
        {"id": "event-b", "kind": "custom", "start": {"year": 300}, "lasts": {"years": 10},
         "effects": [{"lever": "size_band", "target": str(TOWN), "least": 10000,
                      "most": 20000}]}]}
    with pytest.raises(AuthoredError, match=r"event-a.*event-b.* contradict.*the size of"):
        check_scenario(scenario(doc))  # refused with the scenario (LW-R5)


def test_a_band_scales_trade_court_and_garrison_alike() -> None:
    trade, court, size = np.array([30.0, 5.0, 0.0, 7.0]), np.array([10.0, 1.0, 0.0, 2.0]), \
        np.array([50.0, 6.0, 0.0, 9.0])
    band = (np.array([0.0, 12.0, 4.0, 0.0]), np.array([25.0, np.inf, 8.0, np.inf]))
    held = wards.hold(trade, court, size, band)
    assert held.size.tolist() == [25.0, 12.0, 4.0, 9.0]
    assert held.trade.tolist() == [15.0, 10.0, 4.0, 7.0]  # a town of no size starts at least
    assert held.court.tolist() == [5.0, 2.0, 0.0, 2.0]
    assert held.was is size


# -- each rule -------------------------------------------------------------------------------------


def test_a_raid_turned_away_from_its_prize_takes_the_next() -> None:
    ids = town_ids(RAID_TOWNS)
    plain = raid()
    assert plain.prize.tolist() == [False, False, False, True, False]  # 27, behind 23
    spared = np.array([False, False, False, True, False])
    got = raids_with(spared)
    # The capital at 34, the next prize by the rule's score, is taken instead.
    assert got.prize.tolist() == [False, False, False, False, True]
    assert not got.taken[3]
    (one,) = got.raids
    assert one.path.tolist() == [*plain.raids[0].path.tolist(), 28, 29, 30, 31, 32, 33, 34]
    assert got.spared == (Turned(ids[3], "raid", got.events[0].id, kingdom(100, 5)),)
    assert got.events[0].id == plain.events[0].id  # the same raid
    # Draws of everything else stay: its stronghold fell all the same.
    assert got.fell.tolist() == plain.fell.tolist() and got.held.tolist() == plain.held.tolist()


def test_a_warded_town_keeps_its_stronghold_and_the_raid_is_turned_back() -> None:
    ids = town_ids(RAID_TOWNS)
    got = raids_with(np.array([False, False, True, False, False]))
    (one,) = got.raids
    assert one.turned_back and one.path.tolist()[-1] == 23
    assert got.held.tolist() == [False, False, True, False, False] and not got.taken.any()
    assert got.events[0].kind is EventKind.RAID_TURNED_BACK
    assert got.spared == (Turned(ids[2], "raid", got.events[0].id, kingdom(100, 5)),)
    plain = raid().events[0]
    assert plain.kind is EventKind.RAID and got.events[0].id == plain.id  # the same raid
    (draft,) = got.drafts
    assert draft.met is not None and draft.met.held and not draft.met.sacked


def raids_with(spared: NDArray[np.bool_]) -> raids.Raided:
    realm, neighbours = realm_now(100)
    _, _, lon, lat = row()
    nodes = np.array(RAID_TOWNS, np.int64)
    return raids.raids(100, SETTINGS, FixedDraws(0.9), raid_ground(), realm, neighbours, nodes,
                       town_ids(RAID_TOWNS), np.array([0, 4]), np.ones(len(nodes)),
                       strongholds.Strongholds.none(), realm.own, lon, lat, spared=spared)


def test_a_conquest_leaves_a_warded_capital_unsacked() -> None:
    plain, _, _, _ = fight((4.5e6, 3e6))
    _, _, lon, lat = row()
    realm, before, town, changes = war_world((4.5e6, 3e6))
    got = marches.wars(200, SETTINGS, FixedDraws(), realm, before, changes, town,
                       np.ones(len(lon), bool), marches.Others(), (), lon, lat,
                       spared=np.array([False, False, False, False, True]))
    assert plain.sacked[4] and not got.sacked.any()
    (conquest,) = got.events
    assert got.spared == (Turned(town.ids[4], "conquest", conquest.id, realm.ids_before[0]),)
    (draft,) = got.drafts
    assert not draft.stormed  # the march goes on, and its towns are plundered as before
    assert got.chance.tolist() == plain.chance.tolist()


def test_armies_and_unrest_pass_a_warded_town_by() -> None:
    got, town, realm, _ = fight((4.5e6, 3e6))
    struck = plunder.Struck.of(got, empty_raids(len(town.node)))
    _, _, lon, lat = row()
    unit = unit_of(lon, lat).astype(np.float32)
    spared = np.array([False, False, True, False, False])
    done = plunder.plunder(200, SETTINGS, FixedDraws(0.5), town.node, town.ids,
                           np.ones(5, bool), struck, peace_of(got, 0), realm.ids, got.drafts,
                           unit, R_KM, lon, lat, shock=shock_of(town.node, 200),
                           spared_sack=spared)
    assert done.plundered.tolist() == [False, False, False, True, True]
    assert all(e.who[0].id != town.ids[2] for e in done.events)
    (war,) = got.events
    assert done.spared == (Turned(town.ids[2], "sack", war.id, realm.ids_before[0]),)
    # Unrest: the far town is warded and nothing else changes.
    _, _, lon, lat = row(10, 1.0)
    nodes = np.array([0, 3, 7], np.int64)
    ids = tuple(generated("town", 100, cell_of(float(n), 0.0)) for n in nodes)
    none: tuple[None, ...] = (None,) * 3
    calm = plunder.Struck(np.zeros(3), none, np.zeros(3, bool), none, np.zeros(3, bool),
                          np.zeros(3, bool), np.zeros(3, bool), ((),) * 3)
    peace = plunder.Peace(np.zeros(3, np.int64), np.ones(3), np.array([0]), np.array([0]),
                          np.array([0]))
    quiet = plunder.plunder(100, SETTINGS, FixedDraws(0.1), nodes, ids, np.ones(3, bool), calm,
                            peace, (kingdom(100, 0),), (), unit_of(lon, lat).astype(np.float32),
                            R_KM, lon, lat, shock=shock_of(nodes, 100),
                            spared_unrest=np.array([False, False, True]))
    assert not quiet.plundered.any() and not quiet.events
    assert quiet.spared == (Turned(ids[2], "unrest", None),)


def empty_raids(count: int) -> Any:
    class Calm:
        taken = fell = prize = np.zeros(count, bool)
        by: tuple[tuple[()], ...] = ((),) * count
    return Calm()


def test_a_conqueror_moves_into_a_warded_town_without_storming_it(
        monkeypatch: pytest.MonkeyPatch) -> None:
    ground = line()
    world = two_kingdoms(ground, people_at(30, n5=20000, n25=6000))
    sites: towns.Sites = world["sites"]
    t = int(np.flatnonzero(sites.node == 25)[0])
    taking = Identity.parse("event-0000000000ab")

    def storm(*_: Any) -> courts.MovedIn:
        capital = np.array([sites.node.tolist().index(5), t], np.int64)
        return courts.MovedIn(capital, np.array([True, False]), np.array([t, -1], np.int64),
                              (taking, None))

    monkeypatch.setattr(courts, "move_in", storm)
    plain = towns.grow_towns(100, SETTINGS, TownDraws(), ground, before=None, **world)
    assert plain.plundered[t] and plain.stormed.tolist() == [t, -1]
    spared = np.zeros(len(sites.node), bool)
    spared[t] = True
    got = towns.grow_towns(100, SETTINGS, TownDraws(), ground, before=None, spared=spared,
                           **world)
    assert not got.plundered.any() and got.stormed.tolist() == [-1, -1]
    assert got.capital.tolist() == plain.capital.tolist()  # he moves in all the same
    conqueror: Identity = world["realm"].ids[0]
    town: Identity = towns.town_ids(ground, sites.node, sites.founded)[t]
    assert got.spared == (Turned(town, "conquest", taking, conqueror),)


def test_a_band_holds_the_size_of_a_grown_town() -> None:
    ground = line()
    world = two_kingdoms(ground, people_at(30, n5=20000, n25=6000))
    plain = towns.grow_towns(100, SETTINGS, TownDraws(), ground, before=None, **world)
    least = np.zeros(2)
    most = np.array([plain.size[0] / 2, np.inf])
    got = towns.grow_towns(100, SETTINGS, TownDraws(), ground, before=None,
                           band=(least, most), **world)
    assert got.size[0] == pytest.approx(plain.size[0] / 2) and got.size[1] == plain.size[1]
    assert got.unbanded is not None and got.unbanded[0] == plain.size[0]
    assert got.peak[0] == got.size[0]


def test_a_ward_takes_its_days_out_of_the_troubles_of_its_town_s_market_area() -> None:
    nodes = np.arange(6, dtype=np.int64)
    cut = np.full(6, 0.3, np.float32)

    def trouble(name: str, kind: EventKind, start: float, end: float) -> Trouble:
        return Trouble(Identity.parse(f"event-0000000000{name}"), kind, start, end,
                       (1.0, 0.0, 0.0), 500.0, 0.3, 50.0, nodes, cut)

    # The time 229 is the end of the year 229: the last day before the ward's; the time
    # 259 the last day of the ward's last year.
    before = trouble("p0", EventKind.PESTILENCE, 229.0, 229.0)
    pest = trouble("p1", EventKind.PESTILENCE, 259.0, 259.0)
    after = trouble("p2", EventKind.PESTILENCE, 259.001, 259.001)
    under = trouble("d0", EventKind.DROUGHT, 210.0, 225.0)  # lifts by the end of 255
    old = trouble("d1", EventKind.DROUGHT, 120.0, 150.0)
    whole = trouble("d2", EventKind.DROUGHT, 250.0, 290.0)  # outlasts the ward
    cold = trouble("c1", EventKind.COLD_SPELL, 240.0, 400.0)
    assert [t.days(D)[0] for t in (before, pest, after)] == [
        230 * D - 1, 260 * D - 1, 260 * D]
    assert (under.days(D)[1], whole.days(D)[0]) == (256 * D, 251 * D - 1)
    made = Wards((Ward(WARD, 230 * D, 260 * D, TOWN, frozenset({"pestilence", "drought"})),))
    areas = {TOWN: MarketArea(np.array([2, 3, 9], np.int64), 100)}
    found = (before, pest, after, under, old, whole, cold)
    out, turned = wards.spare_troubles(found, made, areas, 300)
    # A pestilence before or after the ward's years, a drought ended before them and a cold
    # spell it does not list keep their places.
    assert [t for t in out if t in found] == [before, after, old, cold]
    parts = {name: [t for t in out if t.id == t0.id]
             for name, t0 in (("pest", pest), ("under", under), ("whole", whole))}
    [spared] = parts["pest"]
    assert spared.nodes.tolist() == [0, 1, 4, 5]
    assert spared.cut.tolist() == pytest.approx([0.3] * 4)
    # A drought is parted: in the market area it loses the ward's days.
    for name, away in (("under", (230 * D, 256 * D)), ("whole", (251 * D - 1, 260 * D))):
        rest, parted = parts[name]
        assert (rest.nodes.tolist(), rest.turned) == ([0, 1, 4, 5], ())
        assert (parted.nodes.tolist(), parted.turned) == ([2, 3], (away,))
    assert turned == (
        Turned(TOWN, "pestilence", pest.id, by=(WARD,), day=260 * D - 1),
        Turned(TOWN, "drought", under.id, by=(WARD,), day=230 * D),
        Turned(TOWN, "drought", whole.id, by=(WARD,), day=251 * D - 1))
    assert made.towns_at("pestilence", 260 * D - 1) == {TOWN}
    assert not made.towns_at("pestilence", 260 * D)
    assert wards.unreached(((TOWN, 0.1), (OTHER, 0.2)), frozenset({TOWN})) == ((OTHER, 0.2),)


def test_wards_that_overlap_take_a_day_once_and_a_town_has_no_market_before_its_century() -> None:
    long = Trouble(Identity.parse("event-0000000000d4"), EventKind.DROUGHT, 150.0, 450.0,
                   (1.0, 0.0, 0.0), 500.0, 0.3, 50.0, np.arange(6, dtype=np.int64),
                   np.full(6, 0.3, np.float32))
    second, instant = Identity.parse("event-second"), Identity.parse("event-instant")
    drought = frozenset({"drought"})
    made = Wards((Ward(WARD, 230 * D, 260 * D, TOWN, drought),
                  Ward(second, 250 * D, 320 * D, TOWN, drought),
                  Ward(instant, 350 * D + 7, 350 * D + 8, TOWN, drought)))
    areas = {TOWN: MarketArea(np.array([2, 3], np.int64), 200)}
    away = ((230 * D, 320 * D), (350 * D + 7, 350 * D + 8))
    for year, by in ((300, (second, WARD)), (400, (instant, second))):
        out, turned = wards.spare_troubles((long,), made, areas, year)
        assert out[1].turned == away
        # In every century the first day turned away is the same: there the row is.
        assert turned == (Turned(TOWN, "drought", long.id, by=by, day=230 * D),)
    # Between two wards, and in a century that no ward touches, the spell is left alone.
    assert wards.spare_troubles((long,), made, areas, 500) == ((long,), ())
    # The open share of a decade: nine years and 359 days of the ten from 350 on.
    assert out[1].left(341 * D, 351 * D, D) == pytest.approx(1 - 1 / 3600)
    assert out[1].left(311 * D, 321 * D, D) == pytest.approx(0.1)
    assert out[1].left(231 * D, 241 * D, D) == 0.0 and long.left(231 * D, 241 * D, D) == 1.0
    # A town founded in the century to 300 has a market area from 301 on.
    young = {TOWN: MarketArea(np.array([2, 3], np.int64), 300)}
    out, turned = wards.spare_troubles((long,), made, young, 400)
    assert out[1].turned == ((301 * D, 320 * D), away[1])
    assert turned[0].day == 301 * D


def test_one_spared_event_per_town_and_cause() -> None:
    raid_id, war = Identity.parse("event-00000000000r"), Identity.parse("event-00000000000w")
    attacker = Identity.parse("kingdom-0000000000ab")
    made = Wards((Ward(WARD, 250 * D, 400 * D, TOWN, frozenset(ALL)),))
    turned = [Turned(TOWN, "sack", war, attacker), Turned(TOWN, "conquest", war, attacker),
              Turned(TOWN, "raid", raid_id, attacker), Turned(TOWN, "unrest", None)]
    lon, lat = np.array([10.0]), np.array([5.0])
    events, fixed = wards.spared(300, turned, made, {TOWN: 0}, lon, lat)
    assert len(events) == 3 and len({e.id for e in events}) == 3
    by_cause = {e.caused_by[0] if len(e.caused_by) > 1 else None: e for e in events}
    assert [f.numbers["harms"] for f in by_cause[war].effects] == ["sack", "conquest"]
    assert by_cause[war].caused_by == (war, WARD)
    assert by_cause[None].caused_by == (WARD,)
    for event in events:
        assert event.kind is EventKind.SPARED and event.origin is Origin.GENERATED
        assert event.who[0].id == TOWN and event.who[0].role == "target"
        assert all(f.lever is Lever.PROTECT and f.target == TOWN for f in event.effects)
    assert fixed == {by_cause[war].id: 250, by_cause[raid_id].id: 250}
    # A trouble's row is on the first day turned away, by the wards of that day, in the
    # century that holds it.
    later = Identity.parse("event-the-later-ward")
    two = Wards((*made.wards, Ward(later, 270 * D, 400 * D, TOWN, frozenset(ALL))))
    spell = Turned(TOWN, "drought", raid_id, by=(later, WARD), day=250 * D + 9)
    [event], fixed = wards.spared(300, [spell], two, {TOWN: 0}, lon, lat)
    assert event.start == StandardDate(250, 10, Precision.DAY) and fixed == {}
    assert event.caused_by == (raid_id, WARD)
    assert wards.spared(400, [spell], two, {TOWN: 0}, lon, lat) == ((), {})
    with pytest.raises(WardError, match="by no ward"):
        wards.spared(300, [Turned(OTHER, "raid", raid_id)], made, {OTHER: 0}, lon, lat)


# -- the worked example on the synthetic world -----------------------------------------------------


HARMED = (EventKind.SACK, EventKind.UNREST)
FIRST_WARDED = 300  # the ward starts in 201: its first century


def town_harms(century: Any, town: Identity) -> list[str]:
    """What befell ``town`` in a century, as the harms of a ward: a sack laid to a raid is a
    raid, to a war a sack, to nothing a conquest; unrest; a pestilence that reached it."""
    found: list[str] = []
    causes = {e.id: e for e in century.events}
    for event in century.events:
        if event.kind in HARMED and event.who[0].id == town:
            if event.kind is EventKind.UNREST:
                found.append("unrest")
                continue
            kinds = {causes[c].kind for c in event.caused_by if c in causes}
            found.append("raid" if kinds & {EventKind.RAID, EventKind.RAID_TURNED_BACK}
                         else "sack" if kinds else "conquest")
        elif event.kind is EventKind.PESTILENCE and any(
                f.lever is Lever.PEOPLE and f.target == town for f in event.effects):
            found.append("pestilence")
    return found


@pytest.fixture(scope="module")
def ground() -> Any:
    return synthetic_ground()


@pytest.fixture(scope="module")
def base(ground: Any, tmp_path_factory: pytest.TempPathFactory) -> Path:
    return build(ground, BASE, tmp_path_factory.mktemp("wards") / "base.history")


def sizes(path: Path, town: Identity) -> dict[int, float]:
    built = read_build(path)
    out: dict[int, float] = {}
    for year in range(100, 700, 100):
        snapshot = read_century(built, year).snapshot
        keys = snapshot[towns.IDENTITY].tolist()
        if key_number(town) in keys:
            out[year] = float(snapshot[towns.SIZE][keys.index(key_number(town))])
    return out


@pytest.fixture(scope="module")
def warded(base: Path) -> tuple[Identity, dict[str, Any]]:
    """The town of the base build with the most kinds of harm a century from 300 to 600 among
    those standing by 200 that raids took, and the worked example's ward on it from 201, its
    band about its sizes then."""
    built = read_build(base)
    harmed: Counter[Identity] = Counter()
    raided: set[Identity] = set()
    standing: set[Identity] = set()
    for year in range(100, 700, 100):
        century = read_century(built, year)
        if year == 200:
            standing = {generated_of("town", int(k))
                        for k in century.snapshot[towns.IDENTITY].tolist()}
        if year >= FIRST_WARDED:
            for town in standing:
                found = town_harms(century, town)
                harmed[town] += len(set(found))
                if "raid" in found:
                    raided.add(town)
    town, _ = max(harmed.items(), key=lambda kv: (kv[0] in raided, kv[1], str(kv[0])))
    seen = [s for y, s in sizes(base, town).items() if y >= FIRST_WARDED]
    least, most = round(min(seen) * 1.01), round(max(seen) * 0.99)
    ward = {"id": "event-the-quiet-ward", "kind": "custom",
            "start": {"year": 201}, "lasts": {"years": 2200}, "where": {"at": str(town)},
            "cause": {"kind": "divine", "by": "deity-the-quiet-lady"},
            "effects": [{"lever": "protect", "target": str(town), "harms": list(ALL)},
                        {"lever": "size_band", "target": str(town), "least": least,
                         "most": most}]}
    return town, ward


@pytest.fixture(scope="module")
def ward_build(ground: Any, warded: tuple[Identity, dict[str, Any]],
               tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, list[str]]:
    _, ward = warded
    doc = BASE | {"deities": [{"id": "deity-the-quiet-lady"}], "events": [ward]}
    checked: list[str] = []
    path = build(ground, doc, tmp_path_factory.mktemp("wards") / "ward.history",
                 checked=checked)
    return path, checked


def test_the_city_is_never_harmed_and_stays_in_its_band(
        base: Path, warded: tuple[Identity, dict[str, Any]],
        ward_build: tuple[Path, list[str]]) -> None:
    town, ward = warded
    path, checked = ward_build
    assert checked == []  # every row dated by the rules of dating
    built, plain = read_build(path), read_build(base)
    before = sum(len(town_harms(read_century(plain, y), town)) for y in range(300, 700, 100))
    assert before >= 4  # the town the ward was set on was harmed often without it
    band = ward["effects"][1]
    for year in range(FIRST_WARDED, 700, 100):
        assert town_harms(read_century(built, year), town) == [], year
    for year, size in sizes(path, town).items():
        if year >= FIRST_WARDED:
            assert band["least"] - 1e-6 <= size <= band["most"] + 1e-6, year
    # Imposed forward: the centuries before the ward's are the same files.
    for year in (100, 200):
        assert plain.centuries[year // 100 - 1].files == built.centuries[year // 100 - 1].files
    assert "history.wards" not in built.centuries[1].algorithms
    assert built.centuries[2].algorithms["history.wards"] == wards.ALGORITHM


def test_one_spared_event_per_harm_turned_away(
        base: Path, warded: tuple[Identity, dict[str, Any]],
        ward_build: tuple[Path, list[str]]) -> None:
    town, _ = warded
    path, _ = ward_build
    built, plain = read_build(path), read_build(base)
    seen: Counter[str] = Counter()
    for year in range(FIRST_WARDED, 700, 100):
        century = read_century(built, year)
        spared = [e for e in century.events if e.kind is EventKind.SPARED]
        assert len({(e.who[0].id, e.caused_by[:-1]) for e in spared}) == len(spared)
        for event in spared:
            assert event.who[0] == Participant(town, "target")
            assert event.caused_by[-1] == WARD
            assert event.effects and all(f.lever is Lever.PROTECT for f in event.effects)
            assert year - 99 <= event.start.year <= year and event.start.year >= 201
        if year == FIRST_WARDED:  # before the ward's changes spread: one per harm of the base
            harms = Counter(str(f.numbers["harms"]) for e in spared for f in e.effects)
            lean = Counter({h: harms.pop(h) for h in ("drought", "cold_spell") if h in harms})
            assert harms == Counter(town_harms(read_century(plain, year), town))
            seen += lean  # a lean spell names no town: its rows are checked below
    assert seen  # the synthetic town was spared a drought or cold spell
    for year in range(FIRST_WARDED, 700, 100):
        century = read_century(built, year)
        events = {e.id: e for e in century.events}
        for event in century.events:
            if event.kind is not EventKind.SPARED:
                continue
            harms = {f.numbers["harms"] for f in event.effects}
            if harms & {"drought", "cold_spell"} and event.caused_by[0] in events:
                assert events[event.caused_by[0]].kind.value in harms
    first = read_century(built, FIRST_WARDED)
    authored = next(e for e in first.events if e.id == WARD)
    fate = next(f for f in first.fates if f.entry.id == WARD)  # the fit is in its fate
    assert fate.fit is not None and "the ward turned" in fate.fit.text
    protect = next(f for f in authored.effects if f.lever is Lever.PROTECT)
    assert protect.numbers["harms"] == ", ".join(ALL)


def test_a_turned_away_raid_takes_another_prize_or_none(
        base: Path, warded: tuple[Identity, dict[str, Any]],
        ward_build: tuple[Path, list[str]]) -> None:
    town, _ = warded
    path, _ = ward_build
    built, plain = read_build(path), read_build(base)
    turned = 0
    for year in range(FIRST_WARDED, 700, 100):
        century, was = read_century(built, year), read_century(plain, year)
        events = {e.id: e for e in century.events}
        for event in century.events:
            if event.kind is not EventKind.SPARED:
                continue
            cause = events.get(event.caused_by[0])
            if cause is None or cause.kind not in (EventKind.RAID, EventKind.RAID_TURNED_BACK):
                continue
            turned += 1
            took = {e.who[0].id for e in century.events
                    if e.kind is EventKind.SACK and cause.id in e.caused_by}
            had = {e.who[0].id for e in was.events
                   if e.kind is EventKind.SACK and cause.id in e.caused_by}
            assert town not in took
            assert took >= had - {town}  # its other prizes stand
    assert turned >= 1


def test_a_build_with_a_ward_is_repeated_byte_for_byte(
        ground: Any, warded: tuple[Identity, dict[str, Any]],
        ward_build: tuple[Path, list[str]], tmp_path: Path) -> None:
    _, ward = warded
    doc = BASE | {"deities": [{"id": "deity-the-quiet-lady"}], "events": [ward]}
    again = build(ground, doc, tmp_path / "again.history", last=400)
    first, second = read_build(ward_build[0]), read_build(again)
    assert [c.files for c in first.centuries[:4]] == [c.files for c in second.centuries]
    assert json.loads((ward_build[0] / "manifest.json").read_text(encoding="utf-8"))


def raids_on(century: Any, town: Identity) -> list[Any]:
    """The raids a sack of ``town`` in the century is laid to."""
    rows = {e.id: e for e in century.events}
    return [rows[c] for e in century.events
            if e.kind is EventKind.SACK and e.who[0].id == town
            for c in e.caused_by
            if c in rows and rows[c].kind in (EventKind.RAID, EventKind.RAID_TURNED_BACK)]


def test_a_ward_from_late_in_a_century_names_the_raid_it_turned_away_before_it(
        ground: Any, base: Path, warded: tuple[Identity, dict[str, Any]],
        tmp_path_factory: pytest.TempPathFactory) -> None:
    """Harms are decided once a century: a ward from the year after a raid took the town
    turns that raid away, and its fate names the raid with the date it began, before the
    ward (LW-R5), and no raid of the ward's own years."""
    town, ward = warded
    plain = read_build(base)
    raided, raid = next(
        (y, raid) for y in range(FIRST_WARDED, 700, 100)
        for raid in raids_on(read_century(plain, y), town) if raid.start.year < y)
    late = ward | {"start": {"year": raid.start.year + 1}}
    doc = BASE | {"deities": [{"id": "deity-the-quiet-lady"}], "events": [late]}
    path = build(ground, doc, tmp_path_factory.mktemp("wards") / "late.history",
                 last=raided + 100)
    built = read_build(path)
    century = read_century(built, raided)
    rows = {e.id: e for e in century.events}
    raids_away = [rows[e.caused_by[0]] for e in century.events
                  if e.kind is EventKind.SPARED and e.caused_by[0] in rows
                  and rows[e.caused_by[0]].kind in (EventKind.RAID, EventKind.RAID_TURNED_BACK)]
    before = {e.id: e for e in raids_away if e.start.year <= raid.start.year}
    assert raid.id in before  # the raid of the plain build was turned away
    fate = next(f for f in century.fates if f.entry.id == WARD)
    assert fate.fate.value == "in_part"
    notes = [n for n in fate.notes if n.code.value == "whole_century"
             and "raid turned away" in n.text]
    assert Counter(n.when for n in notes) == Counter(e.start for e in before.values())
    for note in notes:
        assert note.where == town and note.when is not None
        assert f"began in {note.when.year}," in note.text
    later = next(f for f in read_century(built, raided + 100).fates if f.entry.id == WARD)
    assert not [n for n in later.notes if n.code.value == "whole_century"]
