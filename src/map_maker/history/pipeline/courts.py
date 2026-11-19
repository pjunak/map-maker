"""Courts: where every kingdom's court sits, and what a court does to its town (LW-B4).

Ported from the research prototype (``polity.capitals``, ``polity.seats_of``,
``polity.depth`` and the ``seat`` and ``stay`` rules of ``t2_towns.py``), after the
reports on [former capitals](../../../../docs/research/2026-11-11-former-capitals.md),
[steadier courts](../../../../docs/research/2026-11-11-steadier-courts.md) and
[a conqueror moves in](../../../../docs/research/2026-11-13-a-conqueror-moves-in.md):

- **Carried over.** A kingdom keeps its predecessor's capital; one that begins takes
  the capital of the kingdom most of its people lived in, if it lies in its land; one
  with no capital in its land sits in its greatest old seat (standing ``OLD_SEAT`` or
  more, by standing times people).
- **Chosen.** The capital is the kingdom's largest town well inside its borders, by
  lasting trade; a sitting capital stays while it lies in its kingdom unless a town
  well inside is ``SEAT_HOLD`` times its size (``CAPITAL_STAYS``).
- **The conqueror moves in** to the largest town he took if its lasting trade is
  ``MOVE_IN`` times his capital's; with ``MOVE_SACK`` the town was stormed.
- **Standing.** A court's town draws trade ``SEAT_PULL`` times a site's; a former
  capital keeps ``STANDING_KEEP`` of its standing a century and loses
  ``COURT_DAMAGE`` of its place among towns.
- **The court** holds ``COURT_SHARE`` of the rule shares of its kingdom and empire; its
  people come over ``SEAT_IN`` years and leave over ``SEAT_OUT``.

The court's town changes in five places in a century: carried over, an old seat, a new
house's seat (``houses.py``), chosen anew, and a conqueror's; raids and standing read
the value before it is chosen anew.
"""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from enum import IntEnum

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain.ids import Identity
from map_maker.history.domain.record import Event, EventKind
from map_maker.history.domain.settings import Settings
from map_maker.history.domain.state import KINGDOM, Column
from map_maker.history.pipeline import town_records as rows
from map_maker.history.pipeline.markets import least_cost

type B = NDArray[np.bool_]
type I8 = NDArray[np.int8]
type I64 = NDArray[np.int64]
type F32 = NDArray[np.float32]
type F64 = NDArray[np.float64]

# A royal court holds this share of its kingdom's people, an imperial one of its empire's.
COURT_SHARES = (0.01, 0.007)

CAPITAL = Column(KINGDOM, "capital", np.dtype(np.int64))  # the node of the court's town, -1 none
MOVED_IN = Column(KINGDOM, "moved_in", np.dtype(np.bool_))  # a conqueror moved his court in


@dataclass(frozen=True, eq=False)
class Realm:
    """This century's kingdoms as the town rules read them (LW-B2): the kingdom of each
    node (-1 nobody), each kingdom's heart and hours of rule to its seat, and the link
    to last century's kingdoms (``pred`` per kingdom, -1 if it begins; ``parent`` the
    one most of its people lived in; ``succ`` per old kingdom, -1 if it ended)."""

    own: I64
    hearts: I64
    dist_h: F64
    pred: I64
    parent: I64
    succ: I64
    ids: tuple[Identity, ...]
    ids_before: tuple[Identity, ...]

    def __post_init__(self) -> None:
        count = len(self.hearts)
        if len(self.pred) != count or len(self.parent) != count or len(self.ids) != count:
            raise ValueError("A realm has a heart, a link and an identity per kingdom.")
        if len(self.succ) != len(self.ids_before):
            raise ValueError("A realm has an heir and an identity per kingdom of the last century.")

    @property
    def count(self) -> int:
        return len(self.hearts)


@dataclass(frozen=True, eq=False)
class Blocs:
    """Relations as the towns read them (LW-B3): each kingdom's crown, whether its bloc
    is an empire, the code between blocs (1 hostile), its people, and the friction of
    trade between kingdoms with a last row and column for land nobody rules."""

    crown: I64
    empire: B
    code: I8
    power: F64
    friction: F32


@dataclass(frozen=True, eq=False)
class RuleGraph:
    """Hours of rule per directed link of the land's graph (CSR)."""

    ptr: I64
    nbr: I64
    hours: F64


def depth(graph: RuleGraph, own: I64, reach: float) -> F64:
    """Hours of rule from every node to the nearest border between kingdoms; ``reach``
    where none is reached."""
    src = np.repeat(np.arange(len(own)), np.diff(graph.ptr))
    edge = (own[src] >= 0) & (own[graph.nbr] >= 0) & (own[src] != own[graph.nbr])
    rim = np.unique(src[edge])
    out, _, _ = least_cost(graph.ptr, graph.nbr, graph.hours, rim, np.zeros(len(rim)), reach)
    return np.where(np.isfinite(out), out, reach)


def _slots(nodes: I64, size: int) -> I64:
    """The town at each node (-1 none), for nodes below ``size``."""
    slot = np.full(size, -1, dtype=np.int64)
    slot[nodes] = np.arange(len(nodes))
    return slot


def carried_capital(
    settings: Settings, realm: Realm, capitals_before: I64, towns: I64, towns_before: I64,
    standing_before: F64, size_before: F64,
) -> tuple[I64, int]:
    """The court each kingdom brings into the century (a node per kingdom, -1 none) and
    how many sat in an old seat.

    ``capitals_before`` are last century's capitals (nodes); ``towns`` this century's
    town nodes; the rest are last century's towns with their standing and size.
    """
    n = realm.count
    before = np.full(n, -1, dtype=np.int64)
    if len(capitals_before) and len(realm.succ):
        pred, parent = realm.pred, realm.parent
        before = np.where(pred >= 0, capitals_before[np.maximum(pred, 0)], -1)
        old = np.where((pred < 0) & (parent >= 0), capitals_before[np.maximum(parent, 0)], -1)
        mine = (old >= 0) & (realm.own[np.maximum(old, 0)] == np.arange(n))
        before = np.where(before >= 0, before, np.where(mine, old, -1))
    least = settings.towns.old_seat
    if least <= 0 or not len(towns_before):
        return before, 0
    slot = _slots(towns_before, len(realm.own))
    j = slot[towns]
    had = np.where(j >= 0, standing_before[np.maximum(j, 0)], 0.0)
    weight = np.where(had >= least, had * np.where(j >= 0, size_before[np.maximum(j, 0)], 0.0), 0.0)
    tk = realm.own[towns]
    sits = (before >= 0) & (realm.own[np.maximum(before, 0)] == np.arange(n))
    has = (tk >= 0) & (weight > 0)
    best = np.flatnonzero(has)[np.lexsort((-weight[has], tk[has]))]
    first = np.concatenate(([True], tk[best][1:] != tk[best][:-1])) if len(best) else best > 0
    old_seat = np.full(n, -1, dtype=np.int64)
    old_seat[tk[best[first]]] = towns[best[first]]
    take = ~sits & (old_seat >= 0)
    return np.where(take, old_seat, before), int(take.sum())


def court_towns(before: I64, towns: I64, owner: NDArray[np.int32], hearts: I64) -> I64:
    """1 for each town a court sits in at the century's start: the court each kingdom
    brought, else the town whose market holds its heart."""
    slot = _slots(towns, len(owner))
    at = np.where(before >= 0, slot[np.maximum(before, 0)], -1)
    at = np.where(at >= 0, at, owner[hearts])
    royal = np.zeros(len(towns), dtype=np.int64)
    royal[at[at >= 0]] = 1
    return royal


def capitals(
    settings: Settings, realm: Realm, owner: NDArray[np.int32], towns: I64, town_kingdom: I64,
    size: F64, deep: F64, before: I64,
) -> I64:
    """The court's town of every kingdom (a town index): its largest town well inside
    its borders, or the town whose market holds its heart; the court it brought stays
    unless a town well inside is ``SEAT_HOLD`` times its size."""
    n = realm.count
    hold = settings.towns.seat_hold
    well = settings.kingdoms.depth * settings.kingdoms.reach_k
    heart = owner[realm.hearts].astype(np.int64)
    score = size * np.minimum(1.0, deep[towns] / well)
    has = town_kingdom >= 0
    ranked = np.flatnonzero(has)[np.lexsort((-score[has], town_kingdom[has]))]
    out = heart.copy()
    if len(ranked):
        first = np.concatenate(([True], town_kingdom[ranked][1:] != town_kingdom[ranked][:-1]))
        out[town_kingdom[ranked[first]]] = ranked[first]
    slot = _slots(towns, int(max(towns.max(initial=0), before.max(initial=0))) + 2)
    was = np.where(before >= 0, slot[np.maximum(before, 0)], -1)
    mine = (size if settings.towns.capital_stays else score)[np.maximum(was, 0)]
    inside = town_kingdom[np.maximum(was, 0)] == np.arange(n)
    stay = (was >= 0) & inside & (hold * mine >= score[out])
    out[stay] = was[stay]
    return out


class WarKind(IntEnum):
    """How a kingdom of last century came to an army (LW-B5)."""

    TAKEN = 0  # taken by force
    PARTITIONED = 1
    LAND = 2  # lost land to a rival or a neighbour
    FAITH = 3  # subjected by a court of another faith
    UNION = 4  # taken in a war of unification
    PUT_DOWN = 7  # a client that rose and was put down
    BROKE_FREE = 8  # a client that rose and broke free
    YIELDED = 9  # taken, it yielded


@dataclass(frozen=True)
class War:
    """An army of last century's kingdom ``by`` against last century's ``on``."""

    by: int
    on: int
    kind: WarKind
    cause: Identity | None = None  # the event of the taking, if the war's rule wrote one


@dataclass(frozen=True, eq=False)
class MovedIn:
    """Capitals after conquerors moved in: who moved, the town each stormed (-1 none,
    or it yielded), and the event of the taking that moved each court."""

    capital: I64
    moved: B
    stormed: I64
    cause: tuple[Identity | None, ...]


def move_in(
    settings: Settings, realm: Realm, capital: I64, towns: I64, size: F64, wars: Sequence[War],
    own_before: I64, capitals_before: I64,
) -> MovedIn:
    """The conqueror moves his court into the largest town he took from a kingdom he
    fought (not a client that rose) if its lasting trade (``size``) is ``MOVE_IN`` times
    his capital's."""
    capital = capital.copy()
    n = realm.count
    moved = np.zeros(n, dtype=bool)
    stormed = np.full(n, -1, dtype=np.int64)
    cause: list[Identity | None] = [None] * n
    share = settings.wars.move_in
    if share <= 0 or not wars:
        return MovedIn(capital, moved, stormed, tuple(cause))
    was_own, now_own = own_before[towns], realm.own[towns]
    slot = _slots(towns, len(realm.own))
    targets: dict[int, list[War]] = {}
    for war in wars:
        targets.setdefault(war.by, []).append(war)
    for by, fought in targets.items():
        heir = int(realm.succ[by])
        if heir < 0 or capital[heir] < 0:
            continue
        best, by_storm, why = -1, True, None
        for war in fought:
            if war.kind in (WarKind.PUT_DOWN, WarKind.BROKE_FREE):
                continue
            took = np.flatnonzero((was_own == war.on) & (now_own == heir))
            if settings.wars.move_capital:
                at = int(slot[capitals_before[war.on]]) if capitals_before[war.on] >= 0 else -1
                took = took[took == at]
            if len(took):
                q = int(took[np.argmax(size[took])])
                if best < 0 or size[q] > size[best]:
                    best, by_storm, why = q, war.kind != WarKind.YIELDED, war.cause
        if best >= 0 and best != capital[heir] and size[best] >= share * size[capital[heir]]:
            capital[heir] = best
            moved[heir] = True
            cause[heir] = why
            if settings.wars.move_sack and by_storm:
                stormed[heir] = best
    return MovedIn(capital, moved, stormed, tuple(cause))


@dataclass(frozen=True, eq=False)
class Seats:
    """Which towns are seats, and each town's kingdom and empire, as seat towns: the
    kingdom of each town, 1 for a royal and an imperial seat, the seat town of its
    kingdom and empire (-1 none), and the people a royal and an imperial seat rule."""

    town_kingdom: I64
    royal: I64
    imperial: I64
    kingdom: I64
    empire: I64
    ruled: tuple[F64, F64]

    @property
    def seat(self) -> I64:
        return self.royal + self.imperial


def seats_of(realm: Realm, blocs: Blocs, towns: I64, served_all: F64, capital: I64) -> Seats:
    count = len(towns)
    town_kingdom = realm.own[towns]
    royal = np.zeros(count, dtype=np.int64)
    royal[capital[capital >= 0]] = 1
    imperial = np.zeros(count, dtype=np.int64)
    imperial[capital[np.flatnonzero(blocs.empire)]] = 1
    mine = np.maximum(town_kingdom, 0)
    kingdom = np.where(town_kingdom >= 0, capital[mine], -1)
    in_empire = (town_kingdom >= 0) & blocs.empire[blocs.crown[mine]]
    empire = np.where(in_empire, capital[blocs.crown[mine]], -1)
    people = served_all.astype(np.float64)
    ruled = (
        np.bincount(kingdom[kingdom >= 0], weights=people[kingdom >= 0], minlength=count)
        * (royal > 0),
        np.bincount(empire[empire >= 0], weights=people[empire >= 0], minlength=count)
        * (imperial > 0),
    )
    return Seats(town_kingdom, royal, imperial, kingdom, empire, ruled)


def court_target(settings: Settings, seats: Seats) -> F64:
    """The people a court calls for in its town."""
    target = COURT_SHARES[0] * seats.ruled[0] + COURT_SHARES[1] * seats.ruled[1]
    return settings.towns.court_share * target


def court_lag(settings: Settings, target: F64, was: F64, years: float) -> F64:
    """A court's people after ``years``: they come over ``SEAT_IN`` and leave over
    ``SEAT_OUT`` years."""
    more = target - was
    rate = np.full(more.shape, float(1 - np.exp(-years / settings.towns.seat_out)))
    rate[more > 0] = float(1 - np.exp(-years / settings.towns.seat_in))
    return was + more * rate


def standing(settings: Settings, royal: I64, standing_before: F64 | None) -> F64:
    """1 for a court's town; a former one keeps ``STANDING_KEEP`` of what it had."""
    now = royal.astype(np.float64)
    if standing_before is None:
        return now
    return np.maximum(now, settings.towns.standing_keep * standing_before)


def court_moves(
    century: int, realm: Realm, capitals_before: I64, capitals_now: I64,
    town_id: Callable[[int], Identity | None], lon: F64, lat: F64,
    causes: Sequence[Identity | None],
) -> tuple[Event, ...]:
    """A ``court_moved`` event for every kingdom that goes on with its court in another
    place than its predecessor's; ``causes`` per kingdom is the event that moved it, if
    one did (a new house, or a war whose conqueror moved in)."""
    out: list[Event] = []
    for y in range(realm.count):
        x = int(realm.pred[y])
        if x < 0 or not len(capitals_before):
            continue
        old, new = int(capitals_before[x]), int(capitals_now[y])
        if new < 0 or old == new:
            continue
        who: list[tuple[Identity, str]] = [(realm.ids[y], "kingdom")]
        for node, role in ((new, "to"), (old, "from")):
            town = town_id(node) if node >= 0 else None
            if town is not None:
                who.append((town, role))
        cause = causes[y]
        out.append(rows.event(
            EventKind.COURT_MOVED, century, rows.place_of(float(lon[new]), float(lat[new])),
            who, caused_by=() if cause is None else (cause,), importance=rows.COURT_IMPORTANCE,
        ))
    return tuple(out)
