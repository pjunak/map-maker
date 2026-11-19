"""Spans of wars (LW-F0) on small synthetic grounds, with their days worked out by hand.

With 360 days a year the northern season runs from day 79 to day 276: the day numbers
``360 * y + 78`` up to ``360 * y + 276``. The calm settings draw nothing that matters:
a campaign sets out on the opening, a battle lasts a day, a siege its median and no
battle is lost on the way unless a fixture asks for it.
"""

from dataclasses import replace
from hashlib import sha256
from math import cos, radians, sin

import numpy as np
import pytest
from numpy.typing import NDArray

from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ids import BASE32, Cell, Identity, cell_of, child, child_key
from map_maker.history.domain.record import EventKind
from map_maker.history.domain.settings import Settings
from map_maker.history.pipeline import spans
from map_maker.history.pipeline.spans import (
    Act,
    Authored,
    Barrier,
    Fit,
    Ground,
    How,
    March,
    MarchGround,
    Met,
    Plan,
    Sack,
    SackKind,
    Seasons,
    Shortening,
    Side,
    SpanError,
    SpanSettings,
    Spot,
    War,
)

type F64 = NDArray[np.float64]

R_KM = 6000.0
D = 360
S = 2000
SEED = 20261119
WAR = Identity.parse("event-the-long-war")
NORTH, SOUTH = Identity.parse("kingdom-north"), Identity.parse("kingdom-south")
CALM = Settings().with_values({
    "SET_OUT": 0.0, "BATTLE_LONG": 0.0, "SIEGE_SPREAD": 0.0, "RAID_SIEGE_SPREAD": 0.0,
    "P_BARRIER": 0.0, "P_BORDER": 0.0, "P_FIELD": 0.0, "P_HOLD_BARRIER": 0.0,
    "P_HOLD_FIELD": 0.0,
})


def opening(year: int) -> int:
    return year * D + 78


def terms(**values: float | int) -> SpanSettings:
    return SpanSettings(CALM.with_values(values), D)


def unit(lon: float, lat: float) -> F64:
    phi, lam = radians(lat), radians(lon)
    return np.array([cos(phi) * cos(lam), cos(phi) * sin(lam), sin(phi)])


def chain(
    kms: list[float], *, sea: frozenset[int] = frozenset(),
    barriers: dict[int, tuple[float, Barrier]] | None = None,
    discharge: dict[int, float] | None = None, lat: float = 0.0,
) -> MarchGround:
    """Nodes along a parallel (a great circle on the equator) ``kms`` apart, each linked
    to the next both ways; ``sea`` nodes lie off land; ``barriers`` by link from node
    ``i`` to ``i + 1``."""
    lons = np.degrees(np.concatenate(([0.0], np.cumsum(kms))) / R_KM)
    n = len(lons)
    xyz = np.stack([unit(float(lon), lat) for lon in lons])
    nbr: list[int] = []
    ptr = [0]
    hours: list[float] = []
    added: list[float] = []
    kinds: list[int] = []
    for i in range(n):
        for j in (i - 1, i + 1):
            if 0 <= j < n:
                nbr.append(j)
                hours.append(kms[min(i, j)] / 5.0)
                extra, kind = (barriers or {}).get(min(i, j), (0.0, Barrier.OPEN))
                added.append(extra)
                kinds.append(int(kind))
        ptr.append(len(nbr))
    q = np.zeros(n)
    for node, value in (discharge or {}).items():
        q[node] = value
    return MarchGround(R_KM, xyz, np.array(ptr), np.array(nbr), np.array(hours),
                       np.array(added), np.array(kinds, dtype=np.int8),
                       np.array([i not in sea for i in range(n)]), q)


def town(node: int, name: str = "town") -> Spot:
    return Spot(Identity.parse(f"{name}-at-{node}"), node)


def war(ground: MarchGround, way: tuple[int, ...], land: list[int], **fields: object) -> War:
    values: dict[str, object] = {
        "parent": WAR, "march": March.KINGDOM_TAKEN, "attacker": NORTH, "defender": SOUTH,
        "winner": Side.ATTACKER, "year": S, "placed": 1950, "after": 0, "depth": 0,
        "way": way, "land": np.array(land, dtype=np.int64), "target": town(way[-1]),
    }
    values.update(fields)
    if values["march"] is March.RAID:
        values["target"] = None
    return War(**values)  # pyright: ignore[reportArgumentType]


def lonlat(u: F64) -> tuple[float, float]:
    x, y, z = (float(value) for value in u / np.linalg.norm(u))
    return float(np.degrees(np.arctan2(y, x))), float(np.degrees(np.arcsin(z)))


def cell(ground: MarchGround, node: int) -> Cell:
    return cell_of(*lonlat(ground.xyz[node]))


def days(act: Act) -> tuple[EventKind, Ground, int, int, Side]:
    return act.kind, act.ground, act.start, act.end, act.winner


def plan(w: War, ground: MarchGround, settings: SpanSettings) -> Plan:
    return spans.plan(w, ground, settings, SEED)


# Identities, days and seasons


def test_a_child_key_hashes_its_kind_war_cell_and_counter() -> None:
    place = Cell(12, 0, 2047, 2048)
    payload = b"map-maker.history-child@1\x00" + f"battle\x00{WAR}\x00{place}\x001".encode()
    number = int.from_bytes(sha256(payload).digest()[:8], "big") >> 4
    expected = "".join(BASE32[(number >> (5 * k)) & 31] for k in reversed(range(12)))
    assert child_key("battle", WAR, place, 1) == expected
    assert child("battle", WAR, place, 1) == Identity("event", expected)
    assert len({child_key(kind, WAR, place, n) for kind in ("battle", "siege", "campaign")
                for n in range(3)}) == 9


def test_seasons_open_and_close_on_the_stated_days() -> None:
    refine = Settings().refine
    north, south = Seasons.of(True, refine, D), Seasons.of(False, refine, D)
    assert spans.date_of(north.opening(1950), D) == StandardDate(1950, 79, Precision.DAY)
    assert spans.date_of(north.closing(1950) - 1, D) == StandardDate(1950, 276, Precision.DAY)
    assert spans.date_of(south.opening(1950), D) == StandardDate(1950, 259, Precision.DAY)
    assert spans.date_of(south.closing(1950) - 1, D) == StandardDate(1951, 96, Precision.DAY)
    assert north.close_of(opening(1950)) == north.closing(1950)
    assert north.close_of(north.closing(1950)) is None
    assert north.next_opening(north.closing(1950)) == opening(1951)
    assert north.next_opening(opening(1951)) == opening(1951)
    assert north.campaign_close(north.closing(1950) + 5) == north.closing(1951)
    assert spans.day_number(StandardDate(1950, 79, Precision.DAY), D) == opening(1950)


def test_the_latest_end_leaves_a_day_for_each_war_that_may_follow() -> None:
    settings = SpanSettings(Settings(), D)
    assert spans.latest_end(S, 0, settings) == (S + 1) * D - 10
    assert spans.latest_end(S, 9, settings) == (S + 1) * D - 1
    with pytest.raises(SpanError, match="ROOM_DAYS"):
        spans.latest_end(S, 10, settings)


def test_the_refine_settings_check_their_season() -> None:
    assert Settings().refine.siege_days == 47.0 and Settings().refine.room_days == 10
    with pytest.raises(ValueError, match="SEASON_OPENS"):
        Settings().with_values({"SEASON_OPENS": 0.6, "SEASON_CLOSES": 0.5})
    with pytest.raises(ValueError, match="SIEGE_MIN"):
        Settings().with_values({"SIEGE_MIN": 40, "SIEGE_MAX": 30})
    with pytest.raises(ValueError, match="SACK_DAYS"):
        Settings().with_values({"SACK_DAYS": 0})


# The gate's fixtures


def test_a_two_node_way_ends_with_the_sack_of_its_target() -> None:
    ground = chain([40.0])
    w = war(ground, (0, 1), [1], stormed=True)
    p = plan(w, ground, terms(P_FIELD=1.0))
    t0 = opening(1950)
    # 40 km in 2 days; the field battle at the target's node, its siege of 47 days, a
    # sack of 3.
    assert [days(act) for act in p.acts] == [
        (EventKind.BATTLE, Ground.FIELD, t0 + 2, t0 + 3, Side.ATTACKER),
        (EventKind.SIEGE, Ground.TARGET, t0 + 3, t0 + 50, Side.ATTACKER),
    ]
    assert p.acts[1].how is How.STORMED
    assert (p.start, p.end) == (t0, t0 + 53)
    target = spans.sack_dates(p, Sack(Identity.parse("event-sack-of-the-capital"), town(1)),
                              SackKind.TARGET, SEED)
    assert (target.start, target.end) == (t0 + 50, p.end)
    assert p.span.start_date == StandardDate(1950, 79, Precision.DAY)
    assert p.span.lasts.amount == 53
    assert [(c.start, c.end) for c in p.campaigns] == [(t0, t0 + 53)]
    assert p.campaigns[0].id == child("campaign", WAR, cell(ground, 0), 0)
    assert p.acts[0].id == child("battle", WAR, cell(ground, 1), 0)
    assert p.acts[1].id == child("siege", WAR, cell(ground, 1), 0)
    assert p.shortened is Shortening.NONE and p.authored is None


def test_a_landing_is_fought_at_the_landfall() -> None:
    # Capital, a node at sea, the landfall 160 km on, two more nodes to the target.
    ground = chain([80.0, 160.0, 40.0, 40.0], sea=frozenset({1}))
    w = war(ground, (0, 4), [2, 3, 4])
    p = plan(w, ground, terms(P_BARRIER=1.0))
    t0 = opening(1950)
    # By sea 80 km a day: 1 + 2 days to the landfall, then 2 + 2 days on land.
    assert [days(act) for act in p.acts] == [
        (EventKind.BATTLE, Ground.LANDING, t0 + 3, t0 + 4, Side.ATTACKER),
        (EventKind.SIEGE, Ground.TARGET, t0 + 8, t0 + 55, Side.ATTACKER),
    ]
    assert p.acts[0].index == 2 and p.acts[0].where.cell == cell(ground, 2)
    assert p.acts[1].how is How.SURRENDERED and p.end == t0 + 55
    assert p.way == (0, 1, 2, 3, 4) and p.arrival(3) == t0 + 6


def test_a_setback_is_fought_again_in_the_next_campaign() -> None:
    ground = chain([40.0, 40.0, 40.0])
    w = war(ground, (0, 3), [1, 2, 3])
    p = plan(w, ground, terms(P_BORDER=1.0, P_HOLD_FIELD=1.0))
    t0, t1 = opening(1950), opening(1951)
    assert [days(act) for act in p.acts] == [
        (EventKind.BATTLE, Ground.BORDER, t0 + 2, t0 + 3, Side.DEFENDER),
        (EventKind.BATTLE, Ground.BORDER, t1, t1 + 1, Side.ATTACKER),
        (EventKind.SIEGE, Ground.TARGET, t1 + 5, t1 + 52, Side.ATTACKER),
    ]
    assert p.acts[0].setback and not p.acts[1].setback
    assert p.acts[0].id == child("battle", WAR, cell(ground, 1), 0)
    assert p.acts[1].id == child("battle", WAR, cell(ground, 1), 1)
    assert [(c.start, c.end) for c in p.campaigns] == [(t0, t0 + 3), (t1, t1 + 52)]
    assert p.campaigns[1].where == p.acts[0].where
    assert [act.campaign for act in p.acts] == [0, 1, 1]


@pytest.mark.parametrize(("siege", "next_start"),
                         [(250, opening(1951)), (400, opening(1950) + 402)])
def test_a_siege_over_two_seasons_ends_its_campaign(siege: int, next_start: int) -> None:
    ground = chain([40.0, 40.0])
    w = war(ground, (0, 2), [1, 2], strongholds=(town(1, "stronghold"),))
    p = plan(w, ground, terms(SIEGE_DAYS=float(siege)))
    t0 = opening(1950)
    first_end = t0 + 2 + siege
    # 250 days end in winter: the next campaign sets out on the next opening. 400 days
    # end on day 121 of 1951, inside its season: the next campaign starts then.
    assert [days(act) for act in p.acts] == [
        (EventKind.SIEGE, Ground.STRONGHOLD, t0 + 2, first_end, Side.ATTACKER),
        (EventKind.SIEGE, Ground.TARGET, next_start + 2, next_start + 2 + siege, Side.ATTACKER),
    ]
    assert [(c.start, c.end) for c in p.campaigns] == [
        (t0, first_end), (next_start, next_start + 2 + siege)]
    assert p.acts[0].where.at == town(1, "stronghold").id


def test_a_war_placed_in_the_last_year_is_shortened_in_order() -> None:
    latest = spans.latest_end(S, 0, SpanSettings(CALM, D))
    t0 = opening(S)
    ground = chain([40.0, 40.0, 40.0])
    # A setback would carry the war into the next century: it is won instead.
    p = plan(war(ground, (0, 3), [1, 2, 3], placed=S), ground,
             terms(P_BORDER=1.0, P_HOLD_FIELD=1.0))
    assert p.shortened is Shortening.SETBACKS and not any(act.setback for act in p.acts)
    assert p.end == t0 + 2 + 1 + 4 + 47 <= latest
    # Sieges of 250 days winter over; at 0.8 ** 3 of their days (128) the war fits.
    ground = chain([40.0, 40.0])
    w = war(ground, (0, 2), [1, 2], placed=S, strongholds=(town(1, "stronghold"),))
    p = plan(w, ground, terms(SIEGE_DAYS=250.0))
    assert p.shortened is Shortening.SIEGES
    assert [act.end - act.start for act in p.acts] == [128, 128]
    assert p.end == t0 + 2 + 128 + 2 + 128 <= latest
    # A march of 5,000 km in 50 steps does not fit in a season: marches take no time.
    ground = chain([100.0] * 50)
    p = plan(war(ground, (0, 50), [50], march=March.YIELDED, placed=S), ground, terms())
    assert p.shortened is Shortening.MARCHES and (p.start, p.end) == (t0, t0 + 1)
    # With room for wars caused by wars that reaches past the last opening, the war sets
    # out earlier: a battle, a siege and a sack of a day, a day and 3 days.
    ground = chain([40.0])
    room = terms(P_FIELD=1.0, ROOM_DAYS=300)
    latest = spans.latest_end(S, 0, room)
    p = plan(war(ground, (0, 1), [1], placed=S, stormed=True), ground, room)
    assert p.shortened is Shortening.EARLIER and (p.start, p.end) == (latest - 5, latest)
    with pytest.raises(SpanError, match=str(WAR)):
        plan(war(ground, (0, 1), [1], placed=S, stormed=True, after=latest - 4), ground, room)


def test_a_yielding_ends_on_arrival() -> None:
    ground = chain([40.0, 40.0])
    p = plan(war(ground, (0, 2), [1, 2], march=March.YIELDED), ground, terms())
    t0 = opening(1950)
    assert p.acts == () and p.campaigns == ()
    assert (p.start, p.end) == (t0, t0 + 4) and p.arrival(2) == t0 + 4


def test_raids_end_with_their_siege_or_the_day_after_reaching_land() -> None:
    ground = chain([40.0, 40.0, 40.0])
    t0 = opening(1950)
    stronghold = town(2, "stronghold")
    held = war(ground, (0, 1, 2, 3), [1, 2, 3], march=March.RAID, winner=Side.DEFENDER,
               met=Met(stronghold, held=True), prizes=(town(1),))
    p = plan(held, ground, terms())
    assert [days(act) for act in p.acts] == [
        (EventKind.SIEGE, Ground.STRONGHOLD, t0 + 4, t0 + 11, Side.DEFENDER)]
    assert p.acts[0].how is How.HELD and p.campaigns == ()
    prize = spans.sack_dates(p, Sack(Identity.parse("event-sack-of-the-prize"), town(1)),
                             SackKind.PRIZE, SEED)
    assert (prize.start, prize.end) == (t0 + 2, t0 + 5)
    assert (p.start, p.end) == (t0, t0 + 11)
    # The rule took a prize before the stronghold that held, though the prize lies nearer a
    # later node (it measures the way from where the raid entered the land): it is taken at
    # the siege's node.
    behind = war(ground, (0, 1, 2, 3), [1, 2, 3], march=March.RAID, winner=Side.DEFENDER,
                 met=Met(town(1, "stronghold"), held=True), prizes=(town(2),))
    p = plan(behind, ground, terms())
    assert [days(act) for act in p.acts] == [
        (EventKind.SIEGE, Ground.STRONGHOLD, t0 + 2, t0 + 9, Side.DEFENDER)]
    assert p.prizes == ((town(2).id, t0 + 2),) and (p.start, p.end) == (t0, t0 + 9)
    turned = war(ground, (0, 1, 2, 3), [2, 3], march=March.RAID, winner=Side.DEFENDER)
    p = plan(turned, ground, terms())
    assert p.acts == () and (p.start, p.end) == (t0, t0 + 4 + 1)


def test_a_result_of_a_partition_is_dated_at_the_later_end() -> None:
    ground = chain([40.0, 40.0, 40.0, 40.0])
    short = plan(war(ground, (2, 3), [3, 4], march=March.LAND_TAKEN), ground, terms())
    long = plan(war(ground, (0, 3), [3, 4], march=March.LAND_TAKEN, attacker=Identity.parse(
        "kingdom-west")), ground, terms())
    assert short.end < long.end
    assert spans.result_date((short, long)) == spans.date_of(long.end, D)
    assert spans.result_date((long, short)) == spans.result_date((short, long))


def test_a_war_caused_by_a_war_follows_it_and_a_deep_chain_stops() -> None:
    ground = chain([40.0])
    cause = plan(war(ground, (0, 1), [1], stormed=True), ground, terms(P_FIELD=1.0))
    effect = plan(war(ground, (0, 1), [1], after=cause.end, depth=1), ground, terms())
    assert effect.start == cause.end
    # One-day wars at the end of the century: each ends on its own latest end.
    single = chain([40.0])
    settings = terms()
    after = spans.latest_end(S, 0, settings) - 1
    for depth in range(10):
        p = plan(war(single, (1,), [1], march=March.YIELDED, placed=S, after=after,
                     depth=depth), single, settings)
        assert p.start == after and p.end == spans.latest_end(S, depth, settings)
        after = p.end
    with pytest.raises(SpanError, match="ROOM_DAYS"):
        plan(war(single, (1,), [1], march=March.YIELDED, placed=S, after=after, depth=10),
             single, settings)


def authored(lon: float, year: int, day: int, winner: Side) -> Authored:
    return Authored(Identity.parse("event-the-battle-of-the-ford"), EventKind.BATTLE,
                    StandardDate(year, day, Precision.DAY), 1, lon, 0.0, winner)


def test_authored_battles_are_placed_moved_lost_or_left_alone() -> None:
    ground = chain([60.0, 60.0, 60.0])
    lon = float(np.degrees(60.0 / R_KM))  # the place of node 1
    settings = terms(P_FIELD=1.0)
    base = war(ground, (0, 3), [1, 2, 3])
    t0 = opening(1950)
    alone = plan(base, ground, settings)
    # Placed: the army reaches node 1 on day 3 and waits for the date.
    p = plan(replace(base, authored=authored(lon, 1950, 150, Side.ATTACKER)), ground, settings)
    when = t0 + 150 - 79
    assert p.authored is Fit.HELD and p.start == t0
    assert [days(act) for act in p.acts] == [
        (EventKind.BATTLE, Ground.AUTHORED, when, when + 1, Side.ATTACKER),
        (EventKind.BATTLE, Ground.FIELD, when + 4, when + 5, Side.ATTACKER),
        (EventKind.SIEGE, Ground.TARGET, when + 8, when + 55, Side.ATTACKER),
    ]
    assert p.acts[0].authored and p.acts[0].id == Identity.parse("event-the-battle-of-the-ford")
    assert [act.id for act in p.acts[1:]] == [act.id for act in alone.acts]
    # Moved: a battle three years before the placed year starts the war in that year.
    p = plan(replace(base, authored=authored(lon, 1947, 150, Side.ATTACKER)), ground, settings)
    assert p.authored is Fit.HELD and (p.start, p.acts[0].start) == (
        opening(1947), opening(1947) + 150 - 79)
    # A setback: won by the defender, fought again on the next opening.
    p = plan(replace(base, authored=authored(lon, 1950, 150, Side.DEFENDER)), ground, settings)
    t1 = opening(1951)
    assert [days(act)[2:] for act in p.acts[:2]] == [
        (when, when + 1, Side.DEFENDER), (t1, t1 + 1, Side.ATTACKER)]
    place = p.acts[0].where.cell
    assert place is not None and p.acts[0].setback
    assert p.acts[1].id == child("battle", WAR, place, 0)
    assert (p.campaigns[0].start, p.campaigns[0].end) == (t0, when + 1)
    # Alone: a defeat in the autumn of the last year leaves no time to fight again.
    p = plan(replace(base, placed=S, authored=authored(lon, S, 300, Side.DEFENDER)), ground,
             settings)
    assert p.authored is Fit.BEYOND
    assert replace(p, authored=None) == plan(replace(base, placed=S), ground, settings)
    # Too far from the way, or before the war can set out.
    far = authored(lon + 10.0, 1950, 150, Side.ATTACKER)
    assert plan(replace(base, authored=far), ground, settings).authored is Fit.NOT_HELD
    early = replace(base, after=opening(1950), authored=authored(lon, 1949, 150, Side.ATTACKER))
    assert plan(early, ground, settings).authored is Fit.LATE


def test_an_authored_battle_out_of_season_waits_in_winter_quarters() -> None:
    ground = chain([60.0, 60.0, 60.0])
    lon = float(np.degrees(60.0 / R_KM))
    w = war(ground, (0, 3), [1, 2, 3], authored=authored(lon, 1950, 350, Side.ATTACKER))
    p = plan(w, ground, terms(P_FIELD=1.0))
    fixed = 1950 * D + 349
    # The season closes on day 277 while the army waits at node 1; the next campaign
    # starts on the battle's date, before the next opening.
    assert [(c.start, c.end) for c in p.campaigns][:1] == [(opening(1950), 1950 * D + 276)]
    assert p.campaigns[1].start == fixed and p.acts[0].start == fixed
    assert p.acts[0].campaign == 1


def test_a_continued_build_fights_its_first_new_act_after_the_present() -> None:
    ground = chain([40.0])
    t0 = opening(1950)
    present = t0 + 22
    p = plan(war(ground, (0, 1), [1], stormed=True, present=present), ground,
             terms(P_FIELD=1.0))
    assert [act.start for act in p.acts] == [present + 1, present + 2]
    assert p.start == t0 and p.end == present + 2 + 47 + 3
    kept = plan(war(ground, (0, 1), [1], stormed=True), ground, terms(P_FIELD=1.0))
    p = plan(war(ground, (0, 1), [1], stormed=True, present=present,
                 kept=frozenset({kept.acts[0].id})), ground, terms(P_FIELD=1.0))
    assert [act.start for act in p.acts] == [t0 + 2, present + 1]


def test_sacks_on_the_way_and_off_it() -> None:
    ground = chain([40.0, 40.0, 40.0])
    w = war(ground, (0, 3), [1, 2, 3], stormed=True)
    p = plan(w, ground, terms(P_FIELD=1.0))
    on_way = Sack(Identity.parse("event-sack-of-the-ford"), town(1))
    span = spans.sack_dates(p, on_way, SackKind.ON_WAY, SEED)
    reached = p.arrival(1)
    assert reached is not None and reached < p.acts[-1].start
    assert (span.start, span.end) == (reached + 1, reached + 4)
    off = Sack(Identity.parse("event-sack-of-the-hills"), town(9))
    drawn = spans.sack_dates(p, off, SackKind.OTHER, SEED)
    assert p.start <= drawn.start < drawn.end <= p.end
    assert drawn == spans.sack_dates(p, off, SackKind.OTHER, SEED)
    assert drawn != spans.sack_dates(p, off, SackKind.OTHER, SEED + 1)
    # A town reached after the last act started is sacked on a drawn day.
    late = Sack(on_way.id, town(3))
    assert spans.sack_dates(p, late, SackKind.ON_WAY, SEED) == spans.sack_dates(
        p, late, SackKind.OTHER, SEED)


def test_a_pass_and_a_crossing_are_fought_at_their_strongest_link() -> None:
    barriers = {1: (80.0, Barrier.DIVIDE), 2: (90.0, Barrier.DIVIDE), 4: (3.0, Barrier.RIVER)}
    ground = chain([40.0] * 7, barriers=barriers, discharge={4: 500.0})
    p = plan(war(ground, (0, 7), [2, 3, 4, 5, 6, 7]), ground, terms(P_BARRIER=1.0))
    battles = [(act.ground, act.index) for act in p.acts if act.kind is EventKind.BATTLE]
    assert battles == [(Ground.PASS, 2), (Ground.CROSSING, 4)]
    assert p.acts[0].where.cell == cell_of(*lonlat(ground.xyz[2] + ground.xyz[3]))
    # A divide whose links add less than PASS_H is no pass; a small river no crossing.
    weak = chain([40.0] * 7, barriers={2: (60.0, Barrier.DIVIDE), 4: (3.0, Barrier.RIVER)},
                 discharge={4: 200.0})
    p = plan(war(weak, (0, 7), [2, 3, 4, 5, 6, 7]), weak, terms(P_BARRIER=1.0))
    assert not any(act.kind is EventKind.BATTLE for act in p.acts)


# On many random wars


def grid() -> MarchGround:
    """Nodes 0.5 degrees apart from 6 degrees south to 6 degrees north, a strait of sea
    down the middle, random rivers and divides."""
    rng = np.random.default_rng(7)
    lons, lats = np.arange(0.0, 12.0, 0.5), np.arange(-6.0, 6.5, 0.5)
    nx, ny = len(lons), len(lats)
    xyz = np.stack([unit(float(lon), float(lat)) for lat in lats for lon in lons])
    land = np.array([not 5.0 <= lon <= 6.0 for _ in lats for lon in lons])
    nbr: list[int] = []
    ptr = [0]
    hours: list[float] = []
    for j in range(ny):
        for i in range(nx):
            a = j * nx + i
            for di, dj in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if 0 <= i + di < nx and 0 <= j + dj < ny:
                    b = (j + dj) * nx + i + di
                    km = R_KM * float(np.arccos(np.clip(xyz[a] @ xyz[b], -1, 1)))
                    nbr.append(b)
                    hours.append(km / (5.0 if land[a] and land[b] else 10.0))
            ptr.append(len(nbr))
    links = len(nbr)
    kinds = rng.choice([0, 0, 0, 1, 2], size=links).astype(np.int8)
    added = np.where(kinds > 0, rng.uniform(0.0, 150.0, size=links), 0.0)
    return MarchGround(R_KM, xyz, np.array(ptr), np.array(nbr), np.array(hours) + added,
                       added, kinds, land, rng.uniform(0.0, 800.0, size=len(xyz)))


def random_war(ground: MarchGround, rng: np.random.Generator, k: int) -> War:
    n = len(ground.xyz)
    target = int(rng.integers(n))
    near = ground.xyz @ ground.xyz[target]
    land = np.flatnonzero((near > np.cos(np.radians(2.0))) & ground.land)
    land = np.union1d(land, [target])
    march = March(rng.choice([m.value for m in March]))
    towns = [int(t) for t in rng.integers(n, size=int(rng.integers(0, 3)))]
    capital = int(rng.integers(n))
    way = (capital, *towns, target)
    forts = tuple(town(int(node), "stronghold") for node in rng.choice(land, size=3))
    year = int(rng.choice([1000, 2000, 3000]))
    placed = year - int(rng.integers(100))
    after = (year - 100 - int(rng.integers(5))) * D + int(rng.integers(D))
    if rng.random() < 0.3:
        after = min((placed - int(rng.integers(3))) * D + int(rng.integers(D)), (year - 1) * D)
    fields: dict[str, object] = {
        "parent": child("campaign", WAR, Cell(3, 0, 0, 0), k), "year": year, "placed": placed,
        "after": after, "depth": int(rng.integers(4)), "strongholds": forts,
        "winner": march.winner or Side.ATTACKER, "march": march,
    }
    if march is March.RAID:
        path = tuple(int(x) for x in rng.integers(n, size=int(rng.integers(2, 8))))
        met = Met(forts[0], bool(rng.random() < 0.5)) if rng.random() < 0.6 else None
        way = path
        fields |= {"strongholds": (), "met": met,
                   "winner": Side.DEFENDER if met is None or met.held else Side.ATTACKER,
                   "prizes": () if met is not None and met.held else (town(path[-1]),)}
    else:
        fields |= {"stormed": march.takes_target and bool(rng.random() < 0.5)}
    w = war(ground, way, land.tolist(), **fields)
    if rng.random() < 0.3 and march is not March.RAID:
        lon, lat = lonlat(ground.xyz[int(rng.choice(land))])
        when = StandardDate(year - int(rng.integers(100)), int(rng.integers(1, D + 1)),
                            Precision.DAY)
        side = Side.ATTACKER if rng.random() < 0.6 else Side.DEFENDER
        w = replace(w, authored=Authored(Identity.parse(f"event-authored-{k}"),
                                         EventKind.BATTLE, when, 1, lon, lat, side))
    return w


def check(w: War, p: Plan, settings: SpanSettings) -> None:
    first = (w.year - 99) * D
    assert max(w.after, first) <= p.start < p.end <= spans.latest_end(w.year, w.depth, settings)
    for act in p.acts:
        assert p.start <= act.start < act.end <= p.end
    if p.acts:
        assert p.acts[-1].winner is w.winner
    for before, after in zip(p.campaigns, p.campaigns[1:], strict=False):
        assert before.start < before.end <= after.start < after.end
    for act in p.acts:
        if act.campaign is not None:
            held = p.campaigns[act.campaign]
            assert held.start <= act.start and act.end <= held.end
    assert (w.march is March.RAID or not p.acts) == (p.campaigns == ())


def test_a_thousand_random_wars_keep_the_invariants() -> None:
    ground = grid()
    settings = SpanSettings(Settings(), D)
    rng = np.random.default_rng(11)
    wars = [random_war(ground, rng, k) for k in range(1000)]
    plans = [spans.plan(w, ground, settings, SEED) for w in wars]
    for w, p in zip(wars, plans, strict=True):
        check(w, p, settings)
    # The same war gives the same plan, whatever other wars were planned between.
    for w, p in zip(wars[::-1][:100], plans[::-1][:100], strict=True):
        assert spans.plan(w, ground, settings, SEED) == p
    held = [(w, p) for w, p in zip(wars, plans, strict=True) if p.authored is Fit.HELD]
    assert len(held) > 20
    shortened = sum(p.shortened is not Shortening.NONE for p in plans)
    assert shortened < 100
    # An authored act moves no draw of another act: every generated act keeps its days.
    for w, p in held:
        bare = spans.plan(replace(w, authored=None), ground, settings, SEED)
        if Shortening.NONE is not p.shortened or Shortening.NONE is not bare.shortened:
            continue
        lengths = {act.id: act.end - act.start for act in bare.acts}
        for act in p.acts:
            if act.id in lengths:
                assert act.end - act.start == lengths[act.id]
