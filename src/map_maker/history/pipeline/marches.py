# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false
# pyright: reportUnknownArgumentType=false, reportMissingTypeStubs=false
"""Wars: conquests, kingdoms that yield, sacked capitals and the marches of armies (LW-B5).

Ported from the research prototype (the war block of ``t2_towns.py``), after the reports
on [costly wars](../../../../docs/research/2026-11-11-costly-wars.md),
[capitals and plunder](../../../../docs/research/2026-11-13-capitals-and-plunder.md),
[a conqueror moves in](../../../../docs/research/2026-11-13-a-conqueror-moves-in.md) and
[kingdoms that yield](../../../../docs/research/2026-11-18-kingdoms-that-yield.md):

- **Wars.** A kingdom taken by a rival or a neighbour, a share of a partition taken by
  one (by any taker without ``PART_FORCE``), and land taken by one are wars of conquest.
  Wars of faith and of unification and clients and provinces that rise come from their
  own rules (LW-B6, LW-B7) and march the same way.
- **Yielding.** A kingdom taken by a crown with ``YIELD`` times its people, or whose
  heart lies in land disposed to division (``YIELD_FREE``), yields: its capital is not
  sacked and the army plunders nothing. With ``YIELD_FAITH`` a war against a crown of
  another faith is fought out.
- **Sacks.** The capital of a kingdom that ended by force, was partitioned or fell into
  chaos is sacked; that of one taken in a war of unification or subjected by arms with
  the chance ``FAITH_HOLY_SACK``.
- **Marches.** An army marches from the taker's capital to the loser's by the cheapest
  way between towns. The loser's towns on the way are plundered with the chance
  ``WAR_MARCH``, its other towns that changed hands with ``WAR_LAND``, both for a town
  of 20,000 people, growing with its people to the power ``WAR_SIZE``; land taken by a
  crown of another faith counts ``HOLY_LAND`` times.
- **The conqueror moves in** to the largest town he took (``courts.move_in``, read by
  the towns stage from ``Wars.armies``).
- **Wards** (LW-E2). A capital a ward spares conquest is not sacked; the war says so
  (``Wars.spared``) and its march goes on.

Rows are written undated with their causes. Each war is kept as a ``WarDraft`` that the
step's dating stage plans with ``spans.plan`` (LW-F0) once its causes are dated. Kingdom
indices are last century's unless a name says ``now``.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, replace
from enum import StrEnum
from typing import Any

import numpy as np
from numpy.typing import NDArray
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

from map_maker.history.domain import chance
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.overrides import Local
from map_maker.history.domain.record import Event, EventKind
from map_maker.history.domain.settings import Settings
from map_maker.history.pipeline import town_records as rows
from map_maker.history.pipeline.courts import Realm, War, WarKind
from map_maker.history.pipeline.draws import Draws
from map_maker.history.pipeline.lineage import Change, ChangeKind
from map_maker.history.pipeline.markets import Freight
from map_maker.history.pipeline.relations import Code
from map_maker.history.pipeline.spans import March, Met, Sack, SackKind, Side, Spot
from map_maker.history.pipeline.spans import War as SpanWar
from map_maker.history.pipeline.wards import CONQUEST, Turned

type B = NDArray[np.bool_]
type I8 = NDArray[np.int8]
type I64 = NDArray[np.int64]
type F64 = NDArray[np.float64]

STAGE = "history.wars"
ALGORITHM = "wars@2"

SACK = chance.salt("history.wars.sack")  # the capital of a court taken in a holy or a union war

LEAST_TOWN = 300.0  # a town counts for at least this many people in a war
TOWN_PEOPLE = 20_000.0  # people of the town the chances of plunder are quoted for
UNION_SACK = 0.5  # chance a capital taken in a war of unification is sacked without faiths
PROVINCE_PUT_DOWN = 5  # march kinds of a province that rose (the prototype's numbers)
PROVINCE_BROKE_AWAY = 6
CONQUEST_IMPORTANCE = 0.6
YIELDED_IMPORTANCE = 0.5


class Stand(StrEnum):
    """How one kingdom stood to another last century."""

    OVERLORD = "overlord"
    CLIENT = "client"
    SAME_BLOC = "same bloc"
    RIVAL = "rival"
    ALLY = "ally"
    NEIGHBOUR = "neighbour"


FORCE = frozenset({Stand.RIVAL, Stand.NEIGHBOUR})  # taken by one of these, a capital is sacked


@dataclass(frozen=True, eq=False)
class Before:
    """Last century's kingdoms as the wars read them: the kingdom of each place (-1
    nobody), each kingdom's heart, people, crown and overlord (-1 none), the code between
    crowns (``relations.Code``), the node of its court's town (-1 none) and the faith of
    its court (0 none; empty without faiths)."""

    own: I64
    hearts: I64
    power: F64
    crown: I64
    lord: I64
    code: I8
    capital: I64
    creed: I64

    def stand(self, a: int, c: int) -> Stand:
        """How ``c`` stood to ``a``."""
        ca, cc = int(self.crown[a]), int(self.crown[c])
        if ca == cc:
            if self.lord[a] == c or ca == c:
                return Stand.OVERLORD
            if self.lord[c] == a or cc == a:
                return Stand.CLIENT
            return Stand.SAME_BLOC
        code = int(self.code[ca, cc])
        if code == Code.HOSTILE:
            return Stand.RIVAL
        return Stand.ALLY if code == Code.ALLIED else Stand.NEIGHBOUR

    def by_force(self, a: int, c: int) -> bool:
        """``c`` took from ``a`` as an enemy."""
        return self.stand(a, c) in FORCE


@dataclass(frozen=True, eq=False)
class Towns:
    """This century's towns as the wars read them: their nodes and identities, each
    one's people last century (0 for a new town), the town whose market holds every
    node, and the graph between towns."""

    node: I64
    ids: tuple[Identity, ...]
    size_before: F64
    owner: I64
    freight: Freight

    def __post_init__(self) -> None:
        if len(self.ids) != len(self.node) or len(self.size_before) != len(self.node):
            raise ValueError("A town has an identity and a size last century.")

    def slot(self, size: int) -> I64:
        """The town at every node (-1 none)."""
        at = np.full(size, -1, dtype=np.int64)
        at[self.node] = np.arange(len(self.node))
        return at


@dataclass(frozen=True)
class Subjected:
    """A court subjected by arms this century (LW-B6: by a court of another faith; LW-B7:
    in a war of unification): this century's overlord and client, and the event."""

    lord: int
    client: int
    kind: WarKind
    cause: Identity


@dataclass(frozen=True)
class ClientRising:
    """A client that rose against its crown (LW-B7): last century's crown and client,
    whether it broke free, and the event."""

    crown: int
    client: int
    won: bool
    cause: Identity


@dataclass(frozen=True, eq=False)
class ProvinceRising:
    """A province that rose (LW-B7): this century's kingdom it rose in, the node of its
    seat, its land (per node), whether it broke away, and the event."""

    kingdom: int
    seat: int
    land: B
    won: bool
    cause: Identity


@dataclass(frozen=True, eq=False)
class Others:
    """What other rules decided this century: kingdoms taken in a war of unification
    (last century's index to the union's event), courts subjected by arms, clients and
    provinces that rose; and the event that ended each kingdom that fell into chaos or
    was partitioned (LW-B2), by last century's index."""

    unified: Mapping[int, Identity] = field(default_factory=dict[int, Identity])
    subjected: tuple[Subjected, ...] = ()
    clients: tuple[ClientRising, ...] = ()
    provinces: tuple[ProvinceRising, ...] = ()
    ended: Mapping[int, Identity] = field(default_factory=dict[int, Identity])


@dataclass(frozen=True)
class Blame:
    """Who harmed a town: the event of the war (or of the end of its kingdom), its
    attacker, and how the war came to sack the town."""

    cause: Identity
    attacker: Identity | None
    kind: SackKind


@dataclass(frozen=True, eq=False)
class WarDraft:
    """A war as its rule wrote it, waiting for its dates: what ``spans.War`` holds but the
    year it is placed in, the end of its causes and its depth in the century's chain of
    wars; and the sacks written for it."""

    parent: Identity
    march: March
    attacker: Identity
    defender: Identity
    year: int
    way: tuple[int, ...]
    land: I64
    strongholds: tuple[Spot, ...] = ()
    target: Spot | None = None
    stormed: bool = False
    met: Met | None = None
    prizes: tuple[Spot, ...] = ()
    sacks: tuple[tuple[Sack, SackKind], ...] = ()

    @property
    def winner(self) -> Side:
        fixed = self.march.winner
        if fixed is not None:
            return fixed
        return Side.DEFENDER if self.met is not None and self.met.held else Side.ATTACKER

    def war(self, placed: int, after: int, depth: int, **more: Any) -> SpanWar:
        """The war to plan, once the dating stage knows its year, the end of its causes and
        its depth; ``more`` passes an authored act, the present and kept acts."""
        return SpanWar(
            self.parent, self.march, self.attacker, self.defender, self.winner, self.year,
            placed, after, depth, self.way, self.land, self.strongholds, self.target,
            self.stormed, self.met, self.prizes, **more,
        )


def with_sacks(draft: WarDraft, sacks: Sequence[tuple[Sack, SackKind]]) -> WarDraft:
    """The draft with the sacks the plunder wrote for its war."""
    return replace(draft, sacks=draft.sacks + tuple(sacks))


@dataclass(frozen=True)
class Marched:
    """An army's march: last century's kingdom it set out from and the one it marched on
    (itself for a province), the prototype's number of its kind, and its towns' nodes."""

    by: int
    on: int
    kind: int
    towns: I64


@dataclass(frozen=True, eq=False)
class Wars:
    """What the century's wars did before raids and plunder (per town where an array is):
    sacked capitals and the war that sacked each, towns in land nobody rules where a
    kingdom was, the kingdoms that yielded and those taken by a crown of another faith,
    the wars of last century's kingdoms and their marches, the chance of plunder on
    marches and in land that changed hands and the war that set it, each town's people
    last century and the weight they give it, its kingdom then and now, and the rows."""

    sacked: B
    sacked_by: tuple[Blame | None, ...]
    nobody: B
    yielded: frozenset[int]
    crusade: frozenset[int]
    armies: tuple[War, ...]
    marched: tuple[Marched, ...]
    chance: F64
    chance_by: tuple[Blame | None, ...]
    size_was: F64
    grow: F64
    was_own: I64
    now_own: I64
    events: tuple[Event, ...]
    drafts: tuple[WarDraft, ...]
    spared: tuple[Turned, ...] = ()


def weight(size_was: F64, power: float) -> F64:
    """A town's people last century against ``TOWN_PEOPLE``, to ``power``."""
    return (np.maximum(size_was, LEAST_TOWN) / TOWN_PEOPLE) ** power


def _yielding(
    settings: Settings, before: Before, changes: Sequence[Change], others: Others, pred: I64,
    prone: B | None, local: Local | None = None,
) -> tuple[set[int], set[int]]:
    """Kingdoms taken without a fight, and kingdoms taken by a crown of another faith.
    ``local`` holds ``YIELD``, ``YIELD_FREE`` and ``YIELD_FAITH`` by last century's
    kingdom where a scoped override sets them (LW-E1)."""
    cfg = settings.wars
    yielded: set[int] = set()
    crusade: set[int] = set()
    if local is None and not (cfg.yield_ > 0 or cfg.yield_free or cfg.holy_land != 1.0):
        return yielded, crusade
    bloc = np.bincount(before.crown, weights=before.power, minlength=len(before.crown))
    for change in changes:
        who = change.old
        if change.kind is ChangeKind.TAKEN:
            if who in others.unified or not before.by_force(who, change.by):
                continue
            takers = [change.by]
        elif change.kind is ChangeKind.PARTITIONED:
            takers = [int(pred[j]) for j, _ in change.among if pred[j] >= 0]
        else:
            continue
        top = -1
        for t in takers:  # the strongest crown among the takers, the first of equals
            crown = int(before.crown[t])
            if top < 0 or bloc[crown] > bloc[top]:
                top = crown
        times, free, fought_out = cfg.yield_, cfg.yield_free, cfg.yield_faith
        if local is not None:
            times = local.number("YIELD", who, times)
            free = local.flag("YIELD_FREE", who, free)
            fought_out = local.flag("YIELD_FAITH", who, fought_out)
        faith = len(before.creed) > max(top, who) and before.creed[top] != before.creed[who]
        if top >= 0 and faith:
            crusade.add(who)
            if fought_out:
                continue
        least = times * max(float(before.power[who]), 1.0)
        strong = times > 0 and top >= 0 and float(bloc[top]) >= least
        terms = free and prone is not None and bool(prone[before.hearts[who]])
        if strong or terms:
            yielded.add(who)
    return yielded, crusade


@dataclass
class _Fought:
    """One war of a kingdom of last century against another, as the prototype lists it,
    with the event that is its cause (given by other rules, written here otherwise)."""

    by: int
    on: int
    kind: WarKind
    cause: Identity | None = None


def _fought(
    before: Before, changes: Sequence[Change], others: Others, yielded: set[int], pred: I64,
    part_force: bool,
) -> list[_Fought]:
    """The wars of last century's kingdoms in the prototype's order."""
    out: list[_Fought] = []
    for change in changes:
        who = change.old
        if change.kind is ChangeKind.TAKEN and who in others.unified:
            out.append(_Fought(change.by, who, WarKind.UNION, others.unified[who]))
        elif change.kind is ChangeKind.TAKEN and before.by_force(who, change.by):
            kind = WarKind.YIELDED if who in yielded else WarKind.TAKEN
            out.append(_Fought(change.by, who, kind))
        elif change.kind is ChangeKind.PARTITIONED:
            for j, _ in change.among:
                taker = int(pred[j])
                if taker < 0 or (part_force and not before.by_force(who, taker)):
                    continue
                kind = WarKind.YIELDED if who in yielded else WarKind.PARTITIONED
                out.append(_Fought(taker, who, kind))
        elif change.kind is ChangeKind.LAND and before.by_force(who, change.by):
            out.append(_Fought(change.by, who, WarKind.LAND))
    for s in others.subjected:
        out.append(_Fought(int(pred[s.lord]), int(pred[s.client]), s.kind, s.cause))
    for v in others.clients:
        kind = WarKind.BROKE_FREE if v.won else WarKind.PUT_DOWN
        out.append(_Fought(v.crown, v.client, kind, v.cause))
    return out


def _by_taker(fought: Sequence[_Fought]) -> list[list[_Fought]]:
    """The wars grouped by taker, takers in the order of their first war."""
    groups: dict[int, list[_Fought]] = {}
    for f in fought:
        groups.setdefault(f.by, []).append(f)
    return list(groups.values())


def _cause(f: _Fought) -> Identity:
    if f.cause is None:
        raise ValueError(f"The war of {f.by} on {f.on} has no event.")
    return f.cause


@dataclass(frozen=True, eq=False)
class _Plan:
    """A war as marched: its event, what it is, its attacker (last century's index) and
    defender, the towns of its way (None: no way), the town it marched on (-1 none), the
    towns it took and the defender's land."""

    cause: Identity
    march: March
    by: int
    defender: Identity
    path: I64 | None
    dst: int
    lost: B
    land: I64


_MARCH = {
    WarKind.TAKEN: March.KINGDOM_TAKEN, WarKind.LAND: March.LAND_TAKEN,
    WarKind.FAITH: March.FAITH, WarKind.UNION: March.UNIFICATION,
    WarKind.PUT_DOWN: March.CLIENT_PUT_DOWN, WarKind.BROKE_FREE: March.BROKE_FREE,
    WarKind.YIELDED: March.YIELDED,
}


class _Ways:
    """Cheapest ways between towns from a town, each searched once."""

    def __init__(self, freight: Freight, count: int) -> None:
        size = int(freight.size)
        self.graph = csr_matrix((freight.hours, freight.nbr, freight.ptr), shape=(size, size))
        self.count = count
        self.found: dict[int, tuple[F64, I64]] = {}

    def towns(self, home: int, dst: int) -> I64 | None:
        """The towns of the cheapest way from ``home`` to ``dst``, harbours left out."""
        if home not in self.found:
            dist, back = dijkstra(self.graph, directed=False, indices=home,
                                  return_predecessors=True)
            self.found[home] = (dist, back)
        dist, back = self.found[home]
        if not np.isfinite(dist[dst]):
            return None
        path, at = [], dst
        while at != home and at >= 0:
            path.append(at)
            at = int(back[at])
        path.append(home)
        out = np.array(path[::-1], dtype=np.int64)
        return out[out < self.count]


class _Plunder:
    """The chance of plunder of every town and the war that set it."""

    def __init__(self, count: int) -> None:
        self.chance = np.zeros(count)
        self.by: list[Blame | None] = [None] * count

    def raise_to(self, values: F64, where: I64, blame: Blame) -> None:
        higher = values > self.chance[where]
        self.chance[where[higher]] = values[higher]
        for t in where[higher].tolist():
            self.by[t] = blame


def wars(
    year: int, settings: Settings, draws: Draws, realm: Realm, before: Before,
    changes: Sequence[Change], towns: Towns, ever: B, others: Others,
    strongholds: tuple[Spot, ...], lon: F64, lat: F64, prone: B | None = None,
    local: Local | None = None, spared: B | None = None,
) -> Wars:
    """The wars of the century ending in ``year``.

    ``changes`` are the lineage's changes from last century's kingdoms to this
    century's (``realm``); ``ever`` the land under a kingdom up to last century;
    ``strongholds`` those standing at the century's start; ``lon``, ``lat`` the place of
    every node; ``prone`` the land disposed to division; ``local`` the settings of
    yielding by last century's kingdom where a scoped override sets them; ``spared`` the
    towns a ward spares conquest (LW-E2).
    """
    cfg, unions = settings.wars, settings.unions
    count = len(towns.node)
    slot = towns.slot(len(realm.own))
    pred, succ = realm.pred, realm.succ
    yielded, crusade = _yielding(settings, before, changes, others, pred, prone, local)
    fought = _fought(before, changes, others, yielded, pred, cfg.part_force)
    events: list[Event] = []
    for f in fought:
        if f.cause is not None:
            continue
        kind = EventKind.YIELDED if f.kind is WarKind.YIELDED else EventKind.CONQUEST
        heart = int(before.hearts[f.on])
        event = rows.event(
            kind, year, rows.place_of(float(lon[heart]), float(lat[heart])),
            [(realm.ids_before[f.by], "attacker"), (realm.ids_before[f.on], "defender")],
            importance=YIELDED_IMPORTANCE if kind is EventKind.YIELDED else CONQUEST_IMPORTANCE,
        )
        events.append(event)
        f.cause = event.id
    turned: list[Turned] = []
    sacked, sacked_by = _sacks(year, settings, draws, realm, before, changes, others, fought,
                               yielded, towns, slot, spared, turned)
    nobody = (realm.own[towns.node] < 0) & ever[towns.node]
    was_own = before.own[towns.node]
    now_own = realm.own[towns.node]
    grow = weight(towns.size_before, cfg.war_size)
    plunder = _Plunder(count)
    ways = _Ways(towns.freight, count)
    everyone = np.arange(count)
    marched: list[Marched] = []
    plans: list[_Plan] = []
    lands: dict[int, I64] = {}

    def land_of(who: int) -> I64:
        if who not in lands:
            lands[who] = np.flatnonzero(before.own == who).astype(np.int64)
        return lands[who]

    def capital(who: int) -> int:
        return int(slot[before.capital[who]]) if before.capital[who] >= 0 else -1

    if len(before.capital):
        for targets in _by_taker(fought):
            by = targets[0].by
            home, heir = capital(by), int(succ[by])
            attacker = realm.ids_before[by]
            for f in targets:
                who, kind, cause = f.on, f.kind, _cause(f)
                if kind is WarKind.LAND:
                    lost = (was_own == who) & (now_own == heir) & (heir >= 0)
                else:
                    lost = was_own == who
                dst = capital(who)
                holy = kind is WarKind.FAITH or (
                    kind in (WarKind.TAKEN, WarKind.PARTITIONED) and who in crusade)
                rising = kind in (WarKind.PUT_DOWN, WarKind.BROKE_FREE)
                share = unions.revolt_land if rising else (
                    0.0 if kind is WarKind.YIELDED else (cfg.holy_land if holy else 1.0))
                land = np.where(lost, share * cfg.war_land * grow, 0.0)
                if rising and dst >= 0:
                    land[dst] *= unions.revolt_capital
                plunder.raise_to(land, everyone, Blame(cause, attacker, SackKind.OTHER))
                path = ways.towns(home, dst) if home >= 0 and dst >= 0 else None
                march = _MARCH.get(kind, March.LAND_TAKEN)
                if kind is WarKind.PARTITIONED:
                    holder = int(now_own[dst]) if dst >= 0 else -1
                    if holder >= 0 and succ[by] == holder:
                        march = March.PARTITION
                plans.append(_Plan(cause, march, by, realm.ids_before[who], path, dst, lost,
                                   land_of(who)))
                if path is None:
                    continue
                on = path[lost[path]]
                reach = (0.0 if kind is WarKind.YIELDED else cfg.war_march) * grow[on]
                if rising:
                    reach = np.where(on == dst, unions.revolt_capital * reach, reach)
                plunder.raise_to(reach, on, Blame(cause, attacker, SackKind.ON_WAY))
                marched.append(Marched(by, who, int(kind), towns.node[path]))
        for p in others.provinces:
            by = int(pred[p.kingdom]) if p.kingdom >= 0 else -1
            if by < 0:
                continue
            rose = p.land[towns.node]
            attacker = realm.ids_before[by]
            plunder.raise_to(np.where(rose, cfg.war_land * grow, 0.0), everyone,
                             Blame(p.cause, attacker, SackKind.OTHER))
            home, dst = capital(by), int(towns.owner[p.seat])
            if dst >= count:
                dst = -1
            path = ways.towns(home, dst) if home >= 0 and dst >= 0 else None
            march = March.BROKE_AWAY if p.won else March.RISING_PUT_DOWN
            defender = towns.ids[dst] if dst >= 0 else attacker
            plans.append(_Plan(p.cause, march, by, defender, path, dst, rose,
                               np.flatnonzero(p.land).astype(np.int64)))
            if path is None:
                continue
            on = path[rose[path]]
            plunder.raise_to(cfg.war_march * grow[on], on,
                             Blame(p.cause, attacker, SackKind.ON_WAY))
            kind = PROVINCE_BROKE_AWAY if p.won else PROVINCE_PUT_DOWN
            marched.append(Marched(by, by, kind, towns.node[path]))
    armies = tuple(War(f.by, f.on, f.kind, f.cause) for group in _by_taker(fought) for f in group)
    drafts = tuple(
        draft for plan in plans
        if (draft := _draft(year, realm, towns, plan, strongholds, sacked, sacked_by)) is not None
    )
    return Wars(
        sacked, tuple(sacked_by), nobody, frozenset(yielded), frozenset(crusade), armies,
        tuple(marched), plunder.chance, tuple(plunder.by), towns.size_before, grow, was_own,
        now_own, tuple(events), drafts, tuple(turned),
    )


def _sacks(
    year: int, settings: Settings, draws: Draws, realm: Realm, before: Before,
    changes: Sequence[Change], others: Others, fought: Sequence[_Fought], yielded: set[int],
    towns: Towns, slot: I64, spared: B | None = None, turned: list[Turned] | None = None,
) -> tuple[B, list[Blame | None]]:
    """Capitals sacked in the century and the war (or the end of a kingdom) to blame; a
    capital ``spared`` by a ward is not, and goes to ``turned``."""
    count = len(towns.node)
    sacked = np.zeros(count, dtype=bool)
    sacked_by: list[Blame | None] = [None] * count
    if not len(before.capital):
        return sacked, sacked_by
    holy_sack = settings.faith.faith_holy_sack if settings.faith.faith else UNION_SACK
    pred, succ = realm.pred, realm.succ

    def town_of(who: int) -> int:
        return int(slot[before.capital[who]]) if before.capital[who] >= 0 else -1

    def sack(who: int, blame: Blame | None) -> None:
        town = town_of(who)
        if town < 0:
            return
        if spared is not None and spared[town]:
            if turned is not None:
                turned.append(Turned(towns.ids[town], CONQUEST,
                                     None if blame is None else blame.cause,
                                     None if blame is None else blame.attacker))
            return
        if not sacked[town]:
            sacked_by[town] = blame
        sacked[town] = True

    def blame_of(f: _Fought | None, who: int) -> Blame | None:
        if f is not None:
            return Blame(_cause(f), realm.ids_before[f.by], SackKind.TARGET)
        ended = others.ended.get(who)
        return None if ended is None else Blame(ended, None, SackKind.OTHER)

    for change in changes:
        who = change.old
        if change.kind is ChangeKind.TAKEN:
            if who in others.unified:
                heart = np.array([before.hearts[who]], dtype=np.int64)
                forced = bool(draws.uniform(heart, year, SACK)[0] < holy_sack)
            else:
                forced = before.by_force(who, change.by)
            if forced and who not in yielded:
                war = next((f for f in fought if f.by == change.by and f.on == who), None)
                sack(who, blame_of(war, who))
        elif change.kind is ChangeKind.PARTITIONED:
            takers = [int(pred[j]) for j, _ in change.among if pred[j] >= 0]
            forced = not settings.wars.part_force or any(before.by_force(who, t) for t in takers)
            if forced and who not in yielded:
                town = town_of(who)
                holder = int(realm.own[towns.node[town]]) if town >= 0 else -1
                mine = [f for f in fought if f.on == who and f.kind is WarKind.PARTITIONED]
                war = next((f for f in mine if holder >= 0 and succ[f.by] == holder),
                           mine[0] if mine else None)
                sack(who, blame_of(war, who))
        elif change.kind is ChangeKind.FELL_INTO_CHAOS and who not in yielded:
            sack(who, blame_of(None, who))
    for s in others.subjected:
        who = int(pred[s.client])
        heart = np.array([realm.hearts[s.client]], dtype=np.int64)
        if town_of(who) >= 0 and draws.uniform(heart, year, SACK)[0] < holy_sack:
            sack(who, Blame(s.cause, realm.ids_before[int(pred[s.lord])], SackKind.TARGET))
    return sacked, sacked_by


def _draft(
    year: int, realm: Realm, towns: Towns, plan: _Plan, strongholds: tuple[Spot, ...],
    sacked: B, sacked_by: Sequence[Blame | None],
) -> WarDraft | None:
    """The draft of a war that has a target, the town its way ends at; a war with no way
    goes straight to its target."""
    if plan.dst < 0:
        return None
    way = plan.path if plan.path is not None else np.array([plan.dst], np.int64)
    target = plan.dst
    if plan.march is March.LAND_TAKEN:  # the last town on the way that went to the taker
        took = np.flatnonzero(plan.lost[way])
        if not len(took):
            return None
        target = int(way[took[-1]])
        way = way[: took[-1] + 1]
    blame = sacked_by[target]
    stormed = plan.march.takes_target and bool(sacked[target]) and (
        blame is not None and blame.cause == plan.cause)
    return WarDraft(
        plan.cause, plan.march, realm.ids_before[plan.by], plan.defender, year,
        tuple(int(n) for n in towns.node[way]), plan.land, strongholds,
        Spot(towns.ids[target], int(towns.node[target])), stormed,
    )
