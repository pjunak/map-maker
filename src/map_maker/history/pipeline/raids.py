# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false
# pyright: reportUnknownArgumentType=false, reportMissingTypeStubs=false
"""Raids: ways of march, the odds of a raid, its stronghold and its one prize (LW-B5).

Ported from the research prototype (``march_raids`` in ``t2_towns.py``), after the
reports on [raids and strongholds](../../../../docs/research/2026-11-11-raids-and-strongholds.md),
[sited strongholds](../../../../docs/research/2026-11-12-sited-strongholds.md),
[capitals and plunder](../../../../docs/research/2026-11-13-capitals-and-plunder.md) and
[raids in a divided world](../../../../docs/research/2026-11-13-raids-in-a-divided-world.md):

- **Ways.** One search of rule hours from every capital splits the land into regions;
  a way of march between two neighbouring kingdoms crosses at the cheapest link between
  their regions, ways over one border ``RAID_WAY_KM`` apart.
- **Who raids.** A kingdom stands against every neighbour outside its bloc
  (``FORT_ALL``) and is raided by its rivals with ``RAID_RIVAL`` and by other neighbours
  that are no allies with ``RAID_NEUTRAL``; a court of another faith raids with the zeal
  of both faiths. A raid needs strength: its chance falls with (the raider's people /
  what the raided stands with, its league's people)^``RAID_MATCH``. With ``RAID_HOST`` a
  kingdom sends a raid for every ``RAID_HOST`` people, shared among its borders by their
  length (or the neighbours' people), at most ``RAID_MOST`` over one border; with
  ``RAID_DEEP`` the raids a border has no room for take more towns.
- **The stronghold.** Every way into a kingdom has its stronghold (``strongholds.py``):
  one that stands near the way, else behind the strongest barrier, else the first town
  on the way, else the first node of the kingdom's land. It holds with ``HOLD_SITE``
  behind a barrier, ``HOLD_OPEN`` in the open and ``CAPITAL_HOLD`` in the capital; the
  draw belongs to the place and the century. A raid that meets one that holds is turned
  back or takes a prize in front of it; one that takes it plunders its town.
- **The prize.** A raid that gets through takes ``WAR_PRIZES`` towns within ``SIDE_KM``
  of its way, the worthiest by people^``PRIZE_SIZE``, counting less the further behind
  the border (``MARCH_REACH`` hours, an hour off the way ``WAR_SIDE`` times), a capital
  ``PRIZE_CAPITAL`` times, with ``PRIZE_LUCK`` of chance in the choice.
- **Wards** (LW-E2). A town a ward spares raids is never a prize, and its stronghold holds:
  the raid takes the next prize by its rule. Each raid says which towns it was turned away
  from (``Raided.spared``).

Raids never change the political history; they change towns only.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain import chance
from map_maker.history.domain.ids import MAX_LEVEL, Identity, cell_of, way_identity
from map_maker.history.domain.record import Entity, Event, EventKind
from map_maker.history.domain.settings import RaidShare, Settings
from map_maker.history.domain.state import TOWN, Column
from map_maker.history.pipeline import town_records as rows
from map_maker.history.pipeline.courts import Realm
from map_maker.history.pipeline.draws import Draws
from map_maker.history.pipeline.graphs import least_cost
from map_maker.history.pipeline.marches import Blame, WarDraft
from map_maker.history.pipeline.potential import RuleGraph
from map_maker.history.pipeline.relations import Code
from map_maker.history.pipeline.spans import March, Met, SackKind, Spot
from map_maker.history.pipeline.strongholds import (
    Barriers,
    Standing,
    Strongholds,
    keep,
    run_of,
    site_at,
    stronghold_identity,
)
from map_maker.history.pipeline.wards import RAID, Turned

type B = NDArray[np.bool_]
type I8 = NDArray[np.int8]
type I64 = NDArray[np.int64]
type F32 = NDArray[np.float32]
type F64 = NDArray[np.float64]

STAGE = "history.raids"
ALGORITHM = "raids@3"

COUNT = chance.salt("history.raids.count")  # the raids over a border beyond the whole ones
TAKES = chance.salt("history.raids.takes")  # the towns a raid takes beyond the whole ones
GOES = chance.salt("history.raids.goes")  # a raid goes (without RAID_HOST)
HOLDS = chance.salt("history.raids.holds")  # a stronghold holds
PRIZE = chance.salt("history.raids.prize")  # the lot of a prize

PAIR_KEY = 31  # a pair of kingdoms is keyed by its raider's heart times this plus the raided's
WAY_KEY = 7919  # each further way over one border adds this times its number to the key
SIDE_SCALE = 4.0  # km off the way per hour of march when a prize is weighed
STRETCH = 3.0  # a stronghold defends a way within this many DEPTH_H of march of the border
LEAST_VALUE = 1e-12  # a prize's worth is never taken below this in its logarithm

GATE = Column(TOWN, "gate", np.dtype(np.bool_))  # a stronghold of a way stands at the town
HELD = Column(TOWN, "held", np.dtype(np.bool_))  # it held against a raid


@dataclass(frozen=True, eq=False)
class RaidGround:
    """The graph of rule as raids march it: links (``ptr``, ``nbr``, the source of each),
    plain hours of rule, the barriers, the dry land, the unit vector of every node (32-bit,
    as the distances of the rule are worked out) and the planet's radius."""

    ptr: I64
    nbr: I64
    src: I64
    hours: F64
    barriers: Barriers
    land: B
    unit: F32
    radius_km: float

    @classmethod
    def of(cls, graph: RuleGraph, barriers: Barriers, land: B, unit: F32, radius_km: float
           ) -> RaidGround:
        """The raid ground of the plain graph of rule, with the world's 32-bit unit vectors."""
        return cls(graph.ptr, graph.nbr, graph.sources(), graph.hours, barriers, land, unit,
                   radius_km)


@dataclass(frozen=True, eq=False)
class Neighbours:
    """This century's kingdoms as raids read them: each border (``a`` < ``b``, its length
    and its code, ``relations.Code``), each kingdom's people and league (its first
    member, -1 none), and the faith of its court (0 none) with each faith's zeal, or None
    without faiths."""

    a: I64
    b: I64
    length_km: F64
    code: I8
    power: F64
    league: I64
    creed: I64 | None = None
    zeal: F64 | None = None


@dataclass(frozen=True, eq=False)
class Raid:
    """A raid of this century's kingdom ``by`` on ``on``: turned back without a prize, and
    the mesh nodes of its way as far as it went."""

    by: int
    on: int
    turned_back: bool
    path: I64


@dataclass(frozen=True, eq=False)
class Sites:
    """The strongholds of the century's ways, in the order met: the node, the barrier it
    stands behind and its hours, its town's node (-1 none), the kingdom it defends and
    what came (0 no raid, 1 it held, 2 it fell)."""

    node: I64
    kind: I8
    hours: F64
    town: I64
    on: I64
    state: I8


@dataclass(frozen=True)
class Pass:
    """A barrier newly stood behind: the stronghold's node, the barrier's kind, the
    raider and the raided, the nodes of the barrier's strongest link, where the barrier
    begins and ends in ``nodes``, and the nodes of the way around it."""

    place: int
    kind: int
    by: int
    on: int
    a: int
    b: int
    begin: int
    at: int
    nodes: tuple[int, ...]


@dataclass(frozen=True, eq=False)
class Raided:
    """What the century's raids did (per town where an array is): plundered for
    certain, a stronghold of a way stands at it, it held, it fell, it was a prize, and
    the raid that took it; the raids, their strongholds, the ways (raider, raided, the
    stronghold's node, the nodes before and after it on the way and its own), the
    passes, the plan (raids wanted, sent, towns they were to take), the ways counted
    (all, across a river, a divide, a landing strong enough), the strongholds that stand
    after the century, and the rows."""

    taken: B
    gate: B
    held: B
    fell: B
    prize: B
    by: tuple[Blame | None, ...]
    raids: tuple[Raid, ...]
    sites: Sites
    ways: I64
    passes: tuple[Pass, ...]
    plan: tuple[float, int, int]
    met: tuple[int, int, int, int]
    strongholds: Strongholds
    entities: tuple[Entity, ...]
    events: tuple[Event, ...]
    drafts: tuple[WarDraft, ...]
    spared: tuple[Turned, ...] = ()

    def columns(self) -> dict[Column[Any], NDArray[Any]]:
        """The towns' strongholds of the century and the strongholds that stand after it."""
        return {GATE: self.gate, HELD: self.held, **self.strongholds.columns()}


@dataclass(frozen=True)
class _Job:
    """A way a kingdom sends against a neighbour: the crossing link, whether a raid goes
    (None: drawn at the stronghold), its odds and the towns it takes."""

    by: int
    on: int
    link: int
    want: bool | None
    odds: float
    take: int


def _trace(back: I64, node: int) -> list[int]:
    """Nodes from ``node`` back to its source."""
    path = [int(node)]
    while back[path[-1]] >= 0:
        path.append(int(back[path[-1]]))
    return path


def _km(ground: RaidGround, dots: F32) -> NDArray[np.floating[Any]]:
    """Great-circle km from the dot product of unit vectors, in their own precision."""
    return ground.radius_km * np.arccos(np.clip(dots, -1.0, 1.0))


def raids(
    year: int, settings: Settings, draws: Draws, ground: RaidGround, realm: Realm,
    neighbours: Neighbours, towns: I64, town_ids: Sequence[Identity], cap_town: I64,
    worth: F64, before: Strongholds, own_before: I64, lon: F64, lat: F64,
    spared: B | None = None,
) -> Raided:
    """The raids of the century ending in ``year`` between this century's kingdoms
    (``realm``), with the strongholds standing at its start (``before``).

    ``towns`` are the nodes of this century's towns and ``town_ids`` their identities,
    ``cap_town`` the town each kingdom's court sits in (before it is chosen anew),
    ``worth`` each town's worth as a prize, ``own_before`` last century's kingdom of
    every node, ``spared`` the towns a ward spares raids (LW-E2).
    """
    cfg = settings.raids
    own, hearts = realm.own, realm.hearts
    n = len(hearts)
    ptr, nbr, e_src, unit = ground.ptr, ground.nbr, ground.src, ground.unit
    now_own = own[towns]
    kk = np.flatnonzero(cap_town >= 0)
    dist, owner, back = least_cost(ptr, nbr, ground.hours, towns[cap_town[kk]], np.zeros(len(kk)),
                                   np.inf)
    reg = np.where(owner >= 0, kk[np.maximum(owner, 0)], -1)
    ra, rb = reg[e_src], reg[nbr]
    cross = np.flatnonzero((ra >= 0) & (rb >= 0) & (ra != rb))
    cost = dist[e_src[cross]] + ground.hours[cross] + dist[nbr[cross]]
    key = ra[cross].astype(np.int64) * n + rb[cross]
    order = np.lexsort((cost, key))
    ks = key[order]
    first = np.concatenate(([True], ks[1:] != ks[:-1])) if len(ks) else np.zeros(0, dtype=bool)
    best = dict(zip(ks[first].tolist(), cross[order[first]].tolist(), strict=True))
    starts = np.flatnonzero(first)
    span = {int(ks[a]): (int(a), int(b)) for a, b in zip(
        starts.tolist(), np.append(starts[1:], len(ks)).tolist(), strict=True)}
    foes, rivals, plain = _foes(neighbours, cfg.fort_all)
    length: dict[tuple[int, int], float] = {}
    for x, y, km in zip(neighbours.a.tolist(), neighbours.b.tolist(),
                        np.asarray(neighbours.length_km).tolist(), strict=True):
        length[(x, y)] = length[(y, x)] = float(km)
    people = np.asarray(neighbours.power, dtype=np.float64)
    stands = people.copy()  # what a kingdom stands with: its own people or its league's
    league = np.asarray(neighbours.league, dtype=np.int64)
    if (league >= 0).any():
        joined = np.bincount(league[league >= 0], weights=people[league >= 0], minlength=n)
        stands[league >= 0] = joined[league[league >= 0]]
    apart = np.cos(cfg.raid_way_km / ground.radius_km)

    def spaced_ways(pair: int, count: int) -> list[int]:
        lo, hi = span[pair]
        cand = cross[order[lo:hi]]
        return spaced(cand, unit[e_src[cand]], count, apart)

    jobs: list[_Job] = []
    plan = [0.0, 0, 0]
    for by in sorted(foes):
        odds_of: dict[int, float] = {}
        for on in sorted(foes[by]):
            if by * n + on not in span:
                continue
            odds = cfg.raid_rival if (by, on) in rivals else (
                cfg.raid_neutral if (by, on) in plain else 0.0)
            creed, zeal = neighbours.creed, neighbours.zeal
            if creed is not None and zeal is not None and creed[by] != creed[on] and (
                    creed[by] > 0 and creed[on] > 0):  # against a court of another faith
                odds = min(1.0, odds * float(np.sqrt(zeal[creed[by]] * zeal[creed[on]])))
            if cfg.raid_match > 0:  # a raid needs the strength for it
                odds *= min(1.0, people[by] / max(stands[on], 1.0)) ** cfg.raid_match
            if cfg.raid_people > 0 and cfg.raid_host <= 0:  # a small kingdom sends fewer hosts
                odds *= min(1.0, people[by] / cfg.raid_people)
            odds_of[on] = odds
        if cfg.raid_host > 0:
            share_by = {
                on: float(people[on]) if cfg.raid_share is RaidShare.PEOPLE
                else length.get((by, on), 0.0)
                for on, odds in odds_of.items() if odds > 0
            }
            faced = sum(share_by.values())
            for on, odds in odds_of.items():
                share = share_by[on] / faced if faced > 0 and odds > 0 else 0.0
                x = odds * share * people[by] / cfg.raid_host
                pair = np.array([hearts[by] * PAIR_KEY + hearts[on]], dtype=np.int64)
                draw = float(draws.uniform(pair, year, COUNT)[0])
                room = max(1, int(length.get((by, on), 0.0) / cfg.raid_way_km)
                           ) if cfg.raid_way_km > 0 else cfg.raid_most
                count = min(int(x) + (draw < x - int(x)), room, cfg.raid_most)
                ways = spaced_ways(by * n + on, max(count, 1))
                count = min(count, len(ways))
                each = max(1.0, x / count) if cfg.raid_deep and count else 1.0
                plan[0] += x
                plan[1] += count
                for j, e in enumerate(ways):
                    lot_key = np.array([hearts[by] * PAIR_KEY + hearts[on] + WAY_KEY * (j + 1)],
                                       dtype=np.int64)
                    lot = float(draws.uniform(lot_key, year, TAKES)[0])
                    take = int(each) + (lot < each - int(each))
                    plan[2] += take if j < count else 0
                    jobs.append(_Job(by, on, e, j < count, odds, take))
        else:
            for on, odds in odds_of.items():
                jobs.append(_Job(by, on, best[by * n + on], None, odds, cfg.war_prizes))
    return _march(year, settings, draws, ground, realm, towns, town_ids, cap_town, worth,
                  before, own_before, lon, lat, jobs, dist, back, now_own,
                  (plan[0], int(plan[1]), int(plan[2])), spared)


def spaced(cand: I64, at: F32, count: int, apart: float) -> list[int]:
    """The first ``count`` of the links ``cand``, cheapest first, that lie apart: the near
    end of each (``at``, a unit vector a link) farther from every one taken before than
    the angle whose cosine is ``apart``. No link is taken twice."""
    if count <= 1:
        return [int(cand[0])]
    free = np.ones(len(cand), dtype=bool)
    took: list[int] = []
    while len(took) < count and free.any():
        q = int(np.argmax(free))
        took.append(int(cand[q]))
        free &= at @ at[q] < apart
        free[q] = False  # a float32 vector's product with itself can fall short of ``apart``
    return took


def _foes(neighbours: Neighbours, fort_all: bool
          ) -> tuple[dict[int, set[int]], set[tuple[int, int]], set[tuple[int, int]]]:
    """Whom each kingdom stands against (its rivals, or every neighbour outside its bloc),
    the pairs of rivals and the pairs that are neither rivals nor allies nor one bloc."""
    foes: dict[int, set[int]] = {}
    rivals: set[tuple[int, int]] = set()
    plain: set[tuple[int, int]] = set()
    for x, y, code in zip(neighbours.a.tolist(), neighbours.b.tolist(),
                          neighbours.code.tolist(), strict=True):
        if code == Code.HOSTILE:
            rivals.update(((x, y), (y, x)))
        elif code == Code.NEUTRAL:
            plain.update(((x, y), (y, x)))
        if code == Code.HOSTILE or (fort_all and code != Code.SAME_BLOC):
            foes.setdefault(x, set()).add(y)
            foes.setdefault(y, set()).add(x)
    return foes, rivals, plain


def _march(
    year: int, settings: Settings, draws: Draws, ground: RaidGround, realm: Realm, towns: I64,
    town_ids: Sequence[Identity], cap_town: I64, worth: F64, before: Strongholds,
    own_before: I64, lon: F64, lat: F64, jobs: Sequence[_Job], dist: F64, back: I64,
    now_own: I64, plan: tuple[float, int, int], spared: B | None = None,
) -> Raided:
    """Every way sent: its stronghold, and the raid on it if one goes; a town ``spared``
    by a ward is no prize and its stronghold holds."""
    cfg = settings.raids
    ptr, nbr, unit = ground.ptr, ground.nbr, ground.unit
    own = realm.own
    nt = len(towns)
    sure, gate, held = (np.zeros(nt, dtype=bool) for _ in range(3))
    fell, prize = np.zeros(nt, dtype=bool), np.zeros(nt, dtype=bool)
    by_raid: list[Blame | None] = [None] * nt
    standing = before.items()
    sites: dict[int, tuple[int, float, int, int, int]] = {}
    builder: dict[int, Identity] = {}
    raids: list[Raid] = []
    ways: list[tuple[int, int, int, int, int, int]] = []
    passes: list[Pass] = []
    met = [0, 0, 0, 0]
    events: list[Event] = []
    drafts: list[WarDraft] = []
    used: set[Identity] = set()
    lands: dict[int, I64] = {}
    turned: list[Turned] = []

    def land_of(on: int) -> I64:
        if on not in lands:
            was = int(realm.pred[on])
            mask = own_before == was if was >= 0 else own == on
            lands[on] = np.flatnonzero(mask).astype(np.int64)
        return lands[on]

    for job in jobs:
        by, on, e = job.by, job.on, job.link
        x, y = int(ground.src[e]), int(nbr[e])
        near_side = _trace(back, x)[::-1]
        path = np.array(near_side + _trace(back, y), dtype=np.int64)
        total = dist[x] + ground.hours[e] + dist[y]
        cum = np.concatenate((dist[path[: len(near_side)]], total - dist[path[len(near_side):]]))
        mine = (own[path] == on) & ground.land[path]
        theirs = np.flatnonzero(now_own == on)
        if not mine.any() or len(theirs) == 0:
            continue
        i0 = int(np.argmax(mine))
        site = site_at(path, mine, ptr, nbr, ground.barriers, settings)
        at, strength, kd = site.at, site.hours, site.kind
        for q in range(1, 4):
            met[q] += (site.seen >> q) & 1
        met[0] += 1
        old, old_at = -1, -1
        if standing and cfg.fort_abandon > 0:
            theirs_old = np.array([q for q in standing if own[q] == on], dtype=np.int64)
            if len(theirs_old):
                stretch = path[i0:][cum[i0:] - cum[i0] <= STRETCH * cfg.depth_h]
                dd = unit[theirs_old] @ unit[stretch].T
                near = _km(ground, dd.max(axis=1)) <= cfg.fort_way_km
                if near.any():
                    pick = np.flatnonzero(near)
                    first_met = dd.argmax(axis=1)
                    pick_one = int(pick[np.argmin(first_met[pick])])  # the first met on the way
                    old, old_at = int(theirs_old[pick_one]), int(first_met[pick_one]) + i0
        dots = unit[towns[theirs]] @ unit[path[i0:]].T
        km = _km(ground, dots.max(axis=1))
        close = km <= cfg.side_km
        tb, pos, off = theirs[close], dots.argmax(axis=1)[close] + i0, km[close]
        along = cum[pos] - cum[i0]
        capital = int(cap_town[on])
        fort = -1

        if old >= 0:
            kept = standing[old]
            at, kd, strength = old_at, kept.kind, kept.hours
            place, place_at = old, old_at
            fort = _town_at(ground, towns, tb, place, cfg.site_town_km)
            at = at if kd > 0 else -1
        elif at >= 0:
            place, place_at = int(path[at]), at
            begin, top = run_of(path, at, ptr, nbr, ground.barriers.extra, cfg.part_h)
            lo = max(begin - 3, 0)
            passes.append(Pass(place, kd, by, on, int(path[top]), int(path[top + 1]), begin - lo,
                               at - lo, tuple(int(q) for q in path[lo: min(at + 4, len(path))])))
            fort = _town_at(ground, towns, tb, place, cfg.site_town_km)
        elif len(tb):  # no barrier: the first town on the way
            q = int(np.lexsort((off, pos))[0])
            fort, place, place_at = int(tb[q]), int(towns[tb[q]]), int(pos[q])
        else:
            place, place_at = int(path[i0]), i0
        ways.append((by, on, place, int(path[max(place_at - 1, 0)]),
                     int(path[min(place_at + 1, len(path) - 1)]), int(path[place_at])))
        here = np.array([place], dtype=np.int64)
        if job.want is not None:
            raided = job.want
        else:
            raided = job.odds >= 1.0 or (
                job.odds > 0 and bool(draws.uniform(here, year, GOES)[0] < job.odds))
        stood = True
        if fort >= 0:
            gate[fort] = True
        built = standing[place].built if place in standing else year
        if raided:
            hold = cfg.capital_hold if fort == capital and fort >= 0 else (
                cfg.hold_site if at >= 0 else cfg.hold_open)
            stood = bool(draws.uniform(here, year, HOLDS)[0] < hold) and not cfg.fort_none
            away: list[int] = []  # towns a ward turned this raid away from
            if not stood and not cfg.fort_none and fort >= 0 and (
                    spared is not None and spared[fort]):
                stood = True
                away.append(fort)
            can = tb != fort if not cfg.fort_none else np.ones(len(tb), dtype=bool)
            if stood:
                can &= pos < place_at
            elif fort >= 0 and not cfg.fort_none:
                sure[fort] = True
                fell[fort] = True
            prize_at = -1
            chosen: list[int] = []
            if can.any():
                value = worth[tb] * np.exp(
                    -(along + cfg.war_side * off / SIDE_SCALE) / cfg.march_reach
                ) * np.where(tb == capital, cfg.prize_capital, 1.0)
                lot = draws.gumbel(towns[tb], year, PRIZE)
                score = np.where(can, np.log(np.maximum(value, LEAST_VALUE)) + cfg.prize_luck * lot,
                                 -np.inf)
                top = np.argsort(-score)[: job.take]
                if spared is not None:
                    warded = spared[tb]
                    hit = [q for q in top.tolist() if np.isfinite(score[q]) and warded[q]]
                    if hit:  # the next prize by the rule
                        away += [int(tb[q]) for q in hit]
                        score = np.where(warded, -np.inf, score)
                        top = np.argsort(-score)[: job.take]
                for q in top.tolist():
                    if np.isfinite(score[q]):
                        sure[tb[q]] = True
                        prize[tb[q]] = True
                        prize_at = max(prize_at, int(pos[q]))
                        chosen.append(q)
            if fort >= 0:
                held[fort] |= stood
            end = place_at if stood else max(place_at, prize_at)
            raid = Raid(by, on, stood and prize_at < 0, path[: end + 1])
            raids.append(raid)
            event, draft = _rows(year, realm, raid, (x, y), int(path[i0]), place, built, stood,
                                 fort, tb, pos, chosen, towns, town_ids, land_of(on), lon, lat,
                                 used, settings)
            events.append(event)
            drafts.append(draft)
            turned += (Turned(town_ids[t], RAID, event.id, realm.ids[by]) for t in away)
            if fort >= 0 and not stood and not cfg.fort_none and by_raid[fort] is None:
                by_raid[fort] = Blame(event.id, realm.ids[by], SackKind.STRONGHOLD_TOWN)
            for q in chosen:
                if by_raid[tb[q]] is None:
                    by_raid[tb[q]] = Blame(event.id, realm.ids[by], SackKind.PRIZE)
        was = sites.get(place)
        state = (2 if not stood else 1) if raided else 0
        if was is not None:
            state = max(state, was[4])
        sites[place] = (kd if at >= 0 else 0, float(strength) if at >= 0 else 0.0,
                        int(towns[fort]) if fort >= 0 else -1, on, state)
        if place not in standing:
            builder[place] = realm.ids[on]
        standing[place] = Standing(sites[place][0], sites[place][1], built, year)
    kept = keep(year, settings, before, standing, lon, lat, builder)
    return Raided(
        sure, gate, held, fell, prize, tuple(by_raid), tuple(raids), _sites(sites),
        np.array(ways, dtype=np.int64).reshape(-1, 6), tuple(passes), plan,
        (met[0], met[1], met[2], met[3]), kept.strongholds, kept.entities,
        tuple(events) + kept.events, tuple(drafts), tuple(turned),
    )


def _town_at(ground: RaidGround, towns: I64, near: I64, place: int, within_km: float) -> int:
    """The town of ``near`` nearest a stronghold's place if it lies within ``within_km``."""
    if not len(near):
        return -1
    away = _km(ground, ground.unit[towns[near]] @ ground.unit[place])
    return int(near[int(away.argmin())]) if away.min() <= within_km else -1


def _sites(sites: dict[int, tuple[int, float, int, int, int]]) -> Sites:
    values = list(sites.values())
    return Sites(
        np.fromiter(sites, dtype=np.int64, count=len(sites)),
        np.array([v[0] for v in values], dtype=np.int8),
        np.array([v[1] for v in values], dtype=np.float64),
        np.array([v[2] for v in values], dtype=np.int64),
        np.array([v[3] for v in values], dtype=np.int64),
        np.array([v[4] for v in values], dtype=np.int8),
    )


def _rows(
    year: int, realm: Realm, raid: Raid, link: tuple[int, int], entry: int, place: int,
    built: int, stood: bool, fort: int, tb: I64, pos: I64, chosen: Sequence[int], towns: I64,
    town_ids: Sequence[Identity], land: I64, lon: F64, lat: F64, used: set[Identity],
    settings: Settings,
) -> tuple[Event, WarDraft]:
    """The raid's event, placed at ``entry``, the node where it entered the raided
    kingdom's land, and its draft. Its identity is that of the way it was sent
    (``link``, the two nodes of the link it crossed between the two kingdoms), which no
    other raid of the century goes; how the raid ended is no part of it."""
    stronghold = stronghold_identity(float(lon[place]), float(lat[place]), built)
    kind = EventKind.RAID_TURNED_BACK if raid.turned_back else EventKind.RAID
    who = [(realm.ids[raid.by], "attacker"), (realm.ids[raid.on], "defender"),
           (stronghold, "stronghold")]
    near, far = (cell_of(float(lon[q]), float(lat[q]), MAX_LEVEL) for q in link)
    identity = way_identity(EventKind.RAID.value, year, realm.ids[raid.by], near, far)
    if identity in used:
        raise ValueError(f"Two raids of {raid.by} on {raid.on} were sent the same way.")
    used.add(identity)
    event = rows.event(kind, year, rows.place_of(float(lon[entry]), float(lat[entry])), who,
                       identity=identity)
    sacked = fort >= 0 and not stood and not settings.raids.fort_none
    prizes = tuple(
        Spot(town_ids[tb[q]], int(towns[tb[q]]))
        for q in sorted(chosen, key=lambda q: (int(pos[q]), q))
    )
    draft = WarDraft(
        event.id, March.RAID, realm.ids[raid.by], realm.ids[raid.on], year,
        tuple(int(n) for n in raid.path), land,
        met=Met(Spot(stronghold, place), stood, sacked), prizes=prizes,
    )
    return event, draft


def court_towns(courts: I64, towns: I64) -> I64:
    """The town each kingdom's court sits in (``courts``, a node per kingdom), -1 where
    none is a town."""
    slot = np.full(int(max(courts.max(initial=0), towns.max(initial=0))) + 1, -1, np.int64)
    slot[towns] = np.arange(len(towns))
    return np.where(courts >= 0, slot[np.maximum(courts, 0)], -1)


def capital_towns(courts: I64, towns: I64, owner: I64, hearts: I64) -> I64:
    """The town each kingdom's court sits in, else the town whose market holds its
    heart."""
    at = court_towns(courts, towns)
    return np.where(at >= 0, at, owner[hearts].astype(np.int64))
