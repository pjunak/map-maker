# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false
# pyright: reportUnknownArgumentType=false, reportMissingTypeStubs=false
"""Relations between kingdoms: borders, overlords and clients, rivals, allies and leagues.

Ported from the research prototype (``polity.borders`` and ``polity.relations``), package
LW-B3 of the living-world plan; the rules and their reports are listed in
``docs/strategy/living-world/rules.md``.

- **Borders:** every pair of neighbouring kingdoms, how long its border is and how much
  of it is open, and the cheapest way of rule between their seats.
- **Overlords:** a neighbour that presses across open border with ``CLIENT`` times a
  kingdom's people is its overlord; a crown with its clients is a bloc, and a bloc of
  ``EMPIRE_REALMS`` kingdoms and ``EMPIRE_PEOPLE`` people is an empire. A bloc presses
  with all its weight for ``CASCADE`` rounds, within ``REACH_E`` hours of its crown.
- **The loyal overlord:** an overlord keeps a client he had while his house stands, down
  to ``KEEP`` of what makes an overlord and until another presses ``SWITCH`` times harder.
- **Leagues:** small neighbours (under ``PACT_PEOPLE``) stand together; a league that
  resists an overlord frees its members, and members are never rivals of each other.
- **Rivals and allies:** a bloc's rival is the peer bloc across the longest open, peopled
  border; blocs that share a rival are allies.
- **Faith and strength:** a court of another faith is subjected with less strength, by
  its zeal; courts of two faiths are no allies and form no league; a kingdom whose house
  fell counts for ``STRIFE`` of its people.
- **Forced relations** come from outside the rules and hold for the century.

Relations are worked out twice in a century: plainly when kingdoms are settled (the
faith of courts reads that crown) and finally with bonds, faith, strength and forced
relations. ``relate`` serves both. Only the final pass writes rows (``record``) and
columns (``columns``). Relations never move a border. The rule draws no chance, and its
rows are written undated: the last stage of the step dates them (data model, dates).
"""

from collections.abc import Mapping, Sequence, Set
from dataclasses import dataclass, field
from enum import IntEnum, StrEnum
from math import asin, atan2, degrees, sqrt
from typing import Any, cast

import numpy as np
from numpy.typing import NDArray
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components, dijkstra

from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ground import Ground
from map_maker.history.domain.ids import (
    Cell,
    Identity,
    cell_of,
    event_identity,
    generated,
    generated_of,
    key_number,
)
from map_maker.history.domain.record import (
    Effect,
    Entity,
    EntityKind,
    Event,
    EventKind,
    Fact,
    FactOp,
    Lever,
    Origin,
    Participant,
    Place,
    Predicate,
)
from map_maker.history.domain.settings import Settings
from map_maker.history.domain.state import KINGDOM, Column, Snapshot
from map_maker.history.pipeline.capacity import mesh_relief
from map_maker.history.pipeline.graphs import drain_target

type B = NDArray[np.bool_]
type I8 = NDArray[np.int8]
type I64 = NDArray[np.int64]
type U64 = NDArray[np.uint64]
type F32 = NDArray[np.float32]
type F64 = NDArray[np.float64]

STAGE = "history.relations"
ALGORITHM = "history-relations@2"

# Columns of the final relations, one row per kingdom of the century.
POWER = Column(KINGDOM, "power", np.dtype(np.float64))  # people of the kingdom
LORD = Column(KINGDOM, "lord", np.dtype(np.int64))  # its overlord, -1 none
CROWN = Column(KINGDOM, "crown", np.dtype(np.int64))  # the head of its bloc, itself if none
EMPIRE = Column(KINGDOM, "empire", np.dtype(np.bool_))  # it heads an empire
LEAGUE = Column(KINGDOM, "league", np.dtype(np.int64))  # first member of its league, -1 none
CODE = Column(KINGDOM, "code", np.dtype(np.int8), ndim=2)  # bloc to bloc, by crown: ``Code``
# One row per league of the century.
LEAGUE_TABLE = "league"
LEAGUE_FIRST = Column(LEAGUE_TABLE, "first", np.dtype(np.int64))  # its first member
LEAGUE_KEY = Column(LEAGUE_TABLE, "key", np.dtype(np.uint64))  # its generated key as a number

_EVENT_DOMAIN = b"map-maker.history-event@1\x00"
_CYCLE_ROUNDS = 64  # rounds of pointer doubling that follow any chain of overlords


class Code(IntEnum):
    """What one bloc is to another; per border also whether both share a bloc."""

    NEUTRAL = 0
    HOSTILE = 1
    ALLIED = 2
    SAME_BLOC = 3


class Forcing(StrEnum):
    """What a forced relation sets."""

    HOSTILE = "hostile"
    ALLIED = "allied"
    NEUTRAL = "neutral"
    CLIENT = "client"  # ``b`` is the client of ``a``
    CROWN = "crown"  # ``a`` has no overlord; ``b`` is ``a``
    WAR = "war"  # hostile, and never in one bloc: a war set by hand (LW-E1)


@dataclass(frozen=True)
class Forced:
    """A relation between kingdoms ``a`` and ``b`` forced from outside the rules for the
    century, with the event that forces it, if any."""

    a: int
    b: int
    what: Forcing
    by: Event | None = None


def _array[S: np.generic](value: NDArray[Any], dtype: type[S], name: str) -> NDArray[S]:
    array = np.asarray(value)
    if array.dtype.kind not in "biuf":
        raise TypeError(f"{name} must be numbers, not {array.dtype}.")
    return array.astype(dtype, copy=False)


def _rows(name: str, array: NDArray[Any], rows: int) -> None:
    if array.shape[:1] != (rows,):
        raise ValueError(f"{name} has {array.shape[:1]} rows, not {rows}.")


@dataclass(frozen=True, eq=False)
class Borders:
    """Every pair of neighbouring kingdoms ``a`` < ``b``: border length, its open part,
    the potential along the open part (``contact``, people per km2 times km), the shares
    of its crossings at sea, over a rough divide, across a great river and through thin
    land, and the fewest hours of rule from seat to seat across it."""

    a: I64
    b: I64
    length_km: F64
    open_km: F64
    contact: F64
    sea_share: F64
    divide_share: F64
    river_share: F64
    thin_share: F64
    hours: F64

    def __post_init__(self) -> None:
        values: dict[str, NDArray[Any]] = dict(vars(self))
        for name, value in values.items():
            kind = np.int64 if name in ("a", "b") else np.float64
            array = _array(value, kind, f"Border {name}")
            if array.ndim != 1:
                raise ValueError(f"Border {name} must have one value per pair.")
            _rows(f"Border {name}", array, len(values["a"]))
            object.__setattr__(self, name, array)
        if (self.a < 0).any() or (self.a >= self.b).any():
            raise ValueError("A border joins kingdoms a < b, both 0 or more.")

    @property
    def size(self) -> int:
        return len(self.a)


@dataclass(frozen=True, eq=False)
class BorderGround:
    """The planet's part in borders, per mesh node: water, the first water downstream
    (``basin``), relief among its neighbours, the node it drains to and discharge; and
    the length a crossing link adds to a border."""

    water: B
    basin: I64
    relief_m: F64
    receiver: I64
    discharge_m3_s: F64
    segment_km: float


def border_ground(ground: Ground) -> BorderGround:
    """What borders read from the ground of a planet build."""
    mesh = ground.mesh
    height = np.where(ground.land, ground.elevation_m, 0.0).astype(np.float64)
    relief = mesh_relief(ground, height)
    receiver = ground.water.receiver.astype(np.int64)
    spacing_m = sqrt(float(mesh.area_m2.sum()) / mesh.size)
    return BorderGround(
        water=~ground.land, basin=drain_target(receiver, ~ground.land), relief_m=relief,
        receiver=receiver, discharge_m3_s=ground.water.discharge_m3_s.astype(np.float64),
        segment_km=spacing_m / 1000.0 / sqrt(3.0),
    )


def borders(
    ptr: I64, nbr: I64, hours: F64, own: I64, potential: F64, seat_hours: F64,
    ground: BorderGround, settings: Settings,
) -> Borders:
    """The borders between the kingdoms of ``own`` (per node, -1 nobody's).

    ``ptr``, ``nbr`` and ``hours`` are the links of rule (CSR); ``potential`` is the
    potential of people per km2 and ``seat_hours`` the hours of rule from each node to
    its kingdom's seat. A crossing is natural at sea, over a divide between two basins
    with ``ROUGH_M`` of relief, across a river of ``RIVER_M3_S`` it does not flow along,
    or through land under ``THIN_BORDER``; the rest of a border is open.
    """
    rules = settings.relations
    ptr, nbr = _array(ptr, np.int64, "ptr"), _array(nbr, np.int64, "nbr")
    source = np.repeat(np.arange(len(ptr) - 1), np.diff(ptr))
    count = int(own.max(initial=-1)) + 1
    cross = (own[source] >= 0) & (own[nbr] >= 0) & (own[source] < own[nbr])
    i, j = source[cross], nbr[cross]
    key = own[i].astype(np.int64) * count + own[j]
    low = np.minimum(potential[i], potential[j])
    sea = ground.water[i] | ground.water[j]
    divide = (ground.basin[i] != ground.basin[j]) & (
        0.5 * (ground.relief_m[i] + ground.relief_m[j]) >= rules.rough_m
    )
    along = (ground.receiver[i] == j) | (ground.receiver[j] == i)
    river = ~along & (
        np.maximum(ground.discharge_m3_s[i], ground.discharge_m3_s[j]) >= rules.river_m3_s
    )
    thin = low < rules.thin_border
    natural = sea | divide | river | thin
    through = seat_hours[i] + seat_hours[j] + hours[cross]
    ids, inverse = np.unique(key, return_inverse=True)
    crossings = np.bincount(inverse)
    best = np.full(len(ids), np.inf)
    np.minimum.at(best, inverse, through)
    segment = ground.segment_km
    return Borders(
        a=ids // count, b=ids % count, length_km=crossings.astype(np.float64) * segment,
        open_km=np.bincount(inverse, weights=~natural) * segment,
        contact=np.bincount(inverse, weights=low * ~natural) * segment,
        sea_share=np.bincount(inverse, weights=sea) / crossings,
        divide_share=np.bincount(inverse, weights=divide) / crossings,
        river_share=np.bincount(inverse, weights=river) / crossings,
        thin_share=np.bincount(inverse, weights=thin) / crossings, hours=best,
    )


def kingdom_power(own: I64, people: F64, count: int) -> F64:
    """The people of each of ``count`` kingdoms, from the kingdom of each node."""
    ruled = own >= 0
    return np.bincount(own[ruled], weights=people[ruled], minlength=count)


def bonds(
    pred: I64, succ: I64, lord_before: I64, house_falls: I64, settings: Settings,
) -> I64 | None:
    """The overlord who keeps each kingdom while his house stands (-1 none), or None
    when overlords are not loyal.

    ``pred`` names each kingdom's predecessor of the last century (-1 new), ``succ``
    each old kingdom's heir (-1 ended), ``lord_before`` the old overlords and
    ``house_falls`` the houses that fell this century in each kingdom.
    """
    if not settings.relations.loyal:
        return None
    bond = np.full(len(pred), -1, dtype=np.int64)
    had = pred >= 0
    was = np.where(had, lord_before[np.maximum(pred, 0)], -1)
    lord = np.where(was >= 0, succ[np.maximum(was, 0)], -1)
    keeps = had & (lord >= 0) & (house_falls[np.maximum(lord, 0)] == 0)
    bond[keeps] = lord[keeps]
    return bond


@dataclass(frozen=True, eq=False)
class CourtFaith:
    """The faith of each court (0: none) and the zeal of each faith, indexed by faith."""

    creed: I64
    zeal: F64


@dataclass(frozen=True, eq=False)
class BlocPairs:
    """Every pair of blocs that touch, ``a`` < ``b`` by crown: open border, contact, the
    ratio of their people, the tension between them and whether they are rivals."""

    a: I64
    b: I64
    open_km: F64
    contact: F64
    parity: F64
    tension: F64
    rival: B


@dataclass(frozen=True, eq=False)
class Standing:
    """How the kingdoms of a century stand to each other.

    ``code`` and ``friction`` are kingdom by kingdom; ``code`` holds values only between
    crowns, ``friction`` has a last row and column for land that nobody rules.
    ``pair_code`` is per border; ``apart`` the fewest hours of rule between seats.
    """

    power: F64
    lord: I64
    crown: I64
    bloc_power: F64
    members: I64
    empire: B
    code: I8
    league: I64
    friction: F32
    pair_code: I8
    blocs: BlocPairs
    apart: F64


def crowns(lord: I64) -> I64:
    """The head of each kingdom's bloc: the end of its chain of overlords."""
    up = np.where(lord >= 0, lord, np.arange(len(lord)))
    for _ in range(_CYCLE_ROUNDS):
        following = up[up]
        if np.array_equal(following, up):
            break
        up = following
    if (lord[up] >= 0).any():  # a chain that never ends in a kingdom without overlord
        raise ValueError("Overlords form a cycle: kingdoms are each other's overlords.")
    return up


def _check_kingdoms(count: int, borders: Borders, **per_kingdom: NDArray[Any] | None) -> None:
    if borders.size and int(borders.b.max()) >= count:
        raise ValueError(f"A border names a kingdom beyond the {count} kingdoms.")
    for name, value in per_kingdom.items():
        if value is not None:
            _rows(name, value, count)


def relate(
    power: F64,
    borders: Borders,
    settings: Settings,
    *,
    bond: I64 | None = None,
    house_falls: I64 | None = None,
    faith: CourtFaith | None = None,
    disposed: B | None = None,
    forced: Sequence[Forced] = (),
    factor: F64 | None = None,
) -> Standing:
    """The relations of kingdoms of ``power`` people with ``borders`` between them.

    The plain pass gives only power and borders. The final pass adds ``bond`` (the
    overlord who keeps each kingdom, -1 none: ``bonds``), ``house_falls`` (a kingdom
    whose house fell counts for ``STRIFE`` of its people), ``faith``, ``disposed``
    (kingdoms whose heart lies in land disposed to division, which an overlord must
    press ``FREE_NEED`` times harder), ``forced`` relations and ``factor``, what each
    kingdom counts for beside its people (the ``strength`` lever of authored events).
    """
    rules = settings.relations
    n = len(power)
    _check_kingdoms(n, borders, bond=bond, house_falls=house_falls, disposed=disposed,
                    creed=None if faith is None else faith.creed, factor=factor)
    for pin in forced:
        if not (0 <= pin.a < n and 0 <= pin.b < n):
            raise ValueError(f"A forced relation names kingdom {pin.a} or {pin.b} of {n}.")
    strength = None if house_falls is None else np.where(
        house_falls > 0, settings.towns.strife, 1.0)
    might = power if strength is None else power * strength
    if factor is not None:
        might = might * factor
    stiff = np.ones(n) if disposed is None else np.where(
        disposed, settings.division.free_need, 1.0)
    creed = None if faith is None else faith.creed
    zeal = None if faith is None else faith.zeal
    holy = settings.faith.faith_holy
    a, b = borders.a, borders.b
    press = np.minimum(1.0, borders.open_km / rules.open_km)
    graph = coo_matrix((borders.hours, (a, b)), shape=(n, n)).tocsr()
    apart = cast(F64, dijkstra(graph, directed=False))

    def need(x: I64, y: I64) -> F64:
        """How many times ``y``'s people ``x`` must press with to be its overlord."""
        if creed is None or zeal is None or holy <= 0:
            return np.full(len(x), rules.client) * stiff[y]
        other = (creed[x] > 0) & (creed[x] != creed[y])
        with np.errstate(divide="ignore"):
            eased = np.maximum(rules.client / zeal[creed[x]] ** holy, rules.holy_least)
        return np.where(other, eased, rules.client) * stiff[y]

    # Clients: the neighbour that presses hardest, if it presses with CLIENT times enough.
    lord = np.full(n, -1, dtype=np.int64)
    weight = np.zeros(n)
    for x, y in ((a, b), (b, a)):
        push = might[x] * press
        better = (push >= need(x, y) * might[y]) & (push > weight[y])
        for t in np.flatnonzero(better).tolist():
            if push[t] > weight[y[t]]:
                weight[y[t]], lord[y[t]] = push[t], x[t]
    if bond is not None:  # the loyal overlord keeps his client
        for x, y in ((a, b), (b, a)):
            push = might[x] * press
            for t in np.flatnonzero(bond[y] == x).tolist():
                kept = rules.keep * need(x[t:t + 1], y[t:t + 1])[0] * might[y[t]]
                if push[t] >= kept and weight[y[t]] < rules.switch * push[t]:
                    lord[y[t]], weight[y[t]] = x[t], max(push[t], weight[y[t]])
    shield, league = _leagues(power, might, lord, weight, borders, creed, settings)
    pinned_pairs: dict[tuple[int, int], Forcing] = {}
    for pin in forced:
        x, y = pin.a, pin.b
        pinned_pairs[(min(x, y), max(x, y))] = pin.what
        if pin.what is Forcing.CROWN:
            lord[x] = -1
        elif pin.what is Forcing.CLIENT:
            lord[y] = x
            if lord[x] == y:
                lord[x] = -1
        elif lord[x] == y:
            lord[x] = -1
        elif lord[y] == x:
            lord[y] = -1
    _break_rings(lord, might, {pin.b for pin in forced if pin.what is Forcing.CLIENT})
    wars = [(pin.a, pin.b) for pin in forced if pin.what is Forcing.WAR]
    crown = _apart(lord, wars)
    free = np.ones(n, dtype=bool)  # kingdoms a forced relation has not settled
    for pin in forced:
        free[pin.a] = free[pin.b] = False
    for _ in range(settings.kingdoms.cascade):  # a bloc presses with all its weight
        weight_of = np.bincount(crown, weights=might, minlength=n)
        ca, cb = crown[a], crown[b]
        best = np.zeros(n)
        new = np.full(n, -1, dtype=np.int64)
        for x, y in ((ca, cb), (cb, ca)):
            push = weight_of[x] * press * (x != y)
            ok = (
                (push >= need(x, y) * np.maximum(weight_of[y], shield[y]))
                & (apart[x, y] <= rules.reach_e) & free[y]
            )
            for t in np.flatnonzero(ok).tolist():
                if push[t] > best[y[t]]:
                    best[y[t]], new[y[t]] = push[t], x[t]
        if (new < 0).all():
            break
        lord[new >= 0] = new[new >= 0]
        crown = crowns(lord)
    here = np.arange(n)
    for _ in range(8):  # beyond reach a client's own overlord becomes a crown
        far = (crown != here) & (apart[crown, here] > rules.reach_e)
        if not far.any():
            break
        heads = np.flatnonzero(far & ~far[np.maximum(lord, 0)])
        lord[heads] = -1
        crown = crowns(lord)
    crown = _apart(lord, wars)
    bloc_power = np.bincount(crown, weights=power, minlength=n)
    members = np.bincount(crown, minlength=n)
    empire = (members >= rules.empire_realms) & (bloc_power >= rules.empire_people)
    blocs = _bloc_pairs(crown, bloc_power, league, borders, creed, zeal, settings)
    code = _codes(n, crown, league, blocs, pinned_pairs, creed, rules.pact > 0)
    bloc_code = code[crown][:, crown]
    friction = np.full((n + 1, n + 1), rules.friction_neutral, dtype=np.float32)
    friction[:n, :n][bloc_code == Code.HOSTILE] = rules.friction_hostile
    friction[:n, :n][bloc_code == Code.ALLIED] = rules.friction_allied
    friction[:n, :n][crown[:, None] == crown[None, :]] = rules.friction_bloc
    np.fill_diagonal(friction, rules.friction_same)
    pair_code = np.where(crown[a] == crown[b], Code.SAME_BLOC, bloc_code[a, b]).astype(np.int8)
    return Standing(
        power=power, lord=lord, crown=crown, bloc_power=bloc_power, members=members,
        empire=empire, code=code, league=league, friction=friction, pair_code=pair_code,
        blocs=blocs, apart=apart,
    )


def _break_rings(lord: I64, might: F64, held: Set[int]) -> None:
    """Free the strongest kingdom of each ring of overlords (``lord`` is changed in place).
    A court of another faith is subjected with fewer people than an overlord needs to keep
    it, so a client that outgrew its overlord can press him while he keeps it: they change
    places. A kingdom of ``held``, a client by hand, stays one."""
    seen = np.full(len(lord), -1, dtype=np.int64)
    for start in range(len(lord)):
        path: list[int] = []
        at = start
        while at >= 0 and seen[at] < 0:
            seen[at] = start
            path.append(at)
            at = int(lord[at])
        if at >= 0 and seen[at] == start:  # the walk came back to itself
            ring = [x for x in path[path.index(at):] if x not in held]
            if ring:
                lord[max(ring, key=lambda x: (might[x], -x))] = -1


def _apart(lord: I64, wars: Sequence[tuple[int, int]]) -> I64:
    """The crowns once every pair at war set by hand stands in two blocs: where the two
    share a crown, the first leaves its overlord, else the second (``lord`` is changed in
    place)."""
    crown = crowns(lord)
    for _ in range(2 * len(wars) + 1):
        joined = [(x, y) for x, y in wars if crown[x] == crown[y]]
        if not joined:
            return crown
        for x, y in joined:
            if lord[x] >= 0:
                lord[x] = -1
            elif lord[y] >= 0:
                lord[y] = -1
        crown = crowns(lord)
    raise ValueError("Kingdoms at war set by hand stay in one bloc.")


def _leagues(
    power: F64, might: F64, lord: I64, weight: F64, borders: Borders, creed: I64 | None,
    settings: Settings,
) -> tuple[F64, I64]:
    """Leagues of small neighbours, freeing members from overlords they resist (changes
    ``lord``). Returns the weight each kingdom's league resists with and each kingdom's
    league, named by its first member (-1 none)."""
    rules = settings.relations
    n = len(power)
    shield = np.zeros(n)
    league = np.full(n, -1, dtype=np.int64)
    if rules.pact <= 0:
        return shield, league
    a, b = borders.a, borders.b
    resists = rules.client * rules.pact

    def band(mine: I64) -> None:
        if len(mine) < 2:
            return
        inside = np.zeros(n, dtype=bool)
        inside[mine] = True
        both = inside[a] & inside[b]
        if creed is not None:  # a league is a pact of courts of one faith
            both &= creed[a] == creed[b]
        links = coo_matrix((np.ones(int(both.sum())), (a[both], b[both])), shape=(n, n))
        _, label = connected_components(links, directed=False)
        first = np.full(n, n, dtype=np.int64)
        np.minimum.at(first, label[mine], mine)
        root = first[label]
        for g in np.unique(root[mine]).tolist():
            group = mine[root[mine] == g]
            if len(group) < 2:
                continue
            joined = float(might[group].sum())
            if rules.pact_all:  # every member is freed if the league resists its overlord
                league[group] = g
                shield[group] = rules.pact * joined
                lord[group[(lord[group] >= 0) & (weight[group] < resists * joined)]] = -1
            elif weight[group].max() < resists * joined:  # the league resists: none is taken
                lord[group] = -1
                league[group] = g
                shield[group] = rules.pact * joined

    if rules.pact_all:
        band(np.flatnonzero((power > 0) & (power < rules.pact_people)))
    else:
        for x in np.unique(lord[lord >= 0]).tolist():
            band(np.flatnonzero((lord == x) & (power < rules.pact_people)))
    return shield, league


def _bloc_pairs(
    crown: I64, bloc_power: F64, league: I64, borders: Borders, creed: I64 | None,
    zeal: F64 | None, settings: Settings,
) -> BlocPairs:
    """Blocs against each other, with the rival each bloc picks."""
    rules = settings.relations
    n = len(crown)
    ca, cb = crown[borders.a], crown[borders.b]
    between = ca != cb
    lo, hi = np.minimum(ca, cb)[between], np.maximum(ca, cb)[between]
    ids, inverse = np.unique(lo * n + hi, return_inverse=True)
    pa, pb = ids // n, ids % n
    open_km = np.bincount(inverse, weights=borders.open_km[between], minlength=len(ids))
    contact = np.bincount(inverse, weights=borders.contact[between], minlength=len(ids))
    least = np.minimum(bloc_power[pa], bloc_power[pb])
    most = np.maximum(bloc_power[pa], bloc_power[pb])
    parity = np.divide(least, most, out=np.zeros(len(ids)), where=most > 0)
    tension = contact * parity * (parity >= rules.peer) * (open_km >= rules.open_km)
    if rules.pact > 0 and rules.pact_peace:  # the members of a league are no rivals
        tension = np.where((league[pa] >= 0) & (league[pa] == league[pb]), 0.0, tension)
    if creed is not None and zeal is not None:  # courts of two faiths, by the zeal of both
        fa, fb = creed[pa], creed[pb]
        two = (fa != fb) & (fa > 0) & (fb > 0)
        tension = np.where(two, tension * np.sqrt(zeal[fa] * zeal[fb]), tension)
    # Each bloc picks the pair of most tension it heads; a bloc that heads none, the
    # pair of most tension where it is the second.
    order = np.argsort(-tension, kind="stable")
    order = order[tension[order] > 0]
    picked = np.zeros(n, dtype=bool)
    rival = np.zeros(len(ids), dtype=bool)
    for side in (pa, pb):
        blocs, first = np.unique(side[order], return_index=True)
        new = ~picked[blocs]
        rival[order[first[new]]] = True
        picked[blocs[new]] = True
    return BlocPairs(pa, pb, open_km, contact, parity, tension, rival)


def _codes(
    n: int, crown: I64, league: I64, blocs: BlocPairs, pinned: Mapping[tuple[int, int], Forcing],
    creed: I64 | None, pacts: bool,
) -> I8:
    """Bloc against bloc: rivals are hostile, forced relations hold, blocs that share a
    rival are allies unless of two faiths, and members of one league are allies."""
    code = np.zeros((n, n), dtype=np.int8)
    pa, pb, rival = blocs.a, blocs.b, blocs.rival
    code[pa[rival], pb[rival]] = Code.HOSTILE
    code[pb[rival], pa[rival]] = Code.HOSTILE
    given = {Forcing.HOSTILE: Code.HOSTILE, Forcing.WAR: Code.HOSTILE,
             Forcing.ALLIED: Code.ALLIED, Forcing.NEUTRAL: Code.NEUTRAL}
    for (x, y), what in pinned.items():
        cx, cy = crown[x], crown[y]
        if cx != cy and what in given:
            code[cx, cy] = code[cy, cx] = given[what]
    hostile = (code == Code.HOSTILE).astype(np.int32)
    shared = (hostile @ hostile) > 0
    held = np.zeros((n, n), dtype=bool)
    for x, y in pinned:
        held[crown[x], crown[y]] = held[crown[y], crown[x]] = True
    ally = shared & (code == Code.NEUTRAL) & ~held
    if creed is not None:  # no alliance across faiths
        ally &= ~((creed[:, None] != creed[None, :]) & (creed[:, None] > 0) & (creed[None, :] > 0))
    np.fill_diagonal(ally, False)
    code[ally] = Code.ALLIED
    if pacts:  # members of a league that still stand alone are allies
        heads = league >= 0
        heads &= crown == np.arange(n)
        for g in np.unique(league[league >= 0]).tolist():
            group = np.flatnonzero(heads & (league == g))
            within = code[np.ix_(group, group)]
            within[(within == Code.NEUTRAL) & ~np.eye(len(group), dtype=bool)] = Code.ALLIED
            code[np.ix_(group, group)] = within
    return code


# -- the record -----------------------------------------------------------------------------


@dataclass(frozen=True, eq=False)
class Before:
    """What the last century's relations were: its kingdoms' identities, overlords and
    leagues (first member, -1 none), and the identity of each league by first member."""

    kingdoms: tuple[Identity, ...]
    lord: I64
    league: I64
    leagues: Mapping[int, Identity] = field(default_factory=dict[int, Identity])

    @classmethod
    def of(cls, snapshot: Snapshot, kingdoms: Sequence[Identity]) -> Before | None:
        """The relations stored in ``snapshot``, whose kingdoms are ``kingdoms``; None
        before the first century with kingdoms."""
        if not snapshot.has(LORD):
            return None
        lord, league = snapshot[LORD], snapshot[LEAGUE]
        _rows("The kingdoms of the snapshot", lord, len(kingdoms))
        first = snapshot[LEAGUE_FIRST] if snapshot.has(LEAGUE_FIRST) else np.zeros(0, np.int64)
        keys = snapshot[LEAGUE_KEY] if snapshot.has(LEAGUE_KEY) else np.zeros(0, np.uint64)
        leagues = {
            int(g): generated_of(EntityKind.LEAGUE, int(k))
            for g, k in zip(first.tolist(), keys.tolist(), strict=True)
        }
        return cls(tuple(kingdoms), lord.copy(), league.copy(), leagues)


@dataclass(frozen=True)
class Leagues:
    """The leagues of a century: first member and identity."""

    first: tuple[int, ...]
    ids: tuple[Identity, ...]


@dataclass(frozen=True)
class Record:
    """The rows the final relations of a century cause, and the leagues they name."""

    entities: tuple[Entity, ...]
    events: tuple[Event, ...]
    facts: tuple[Fact, ...]
    leagues: Leagues


def _lon_lat(xyz: F64) -> tuple[float, float]:
    x, y, z = (float(v) for v in xyz)
    return degrees(atan2(y, x)), degrees(asin(min(max(z, -1.0), 1.0)))


def _place(xyz: F64) -> tuple[Place, Cell]:
    lon, lat = _lon_lat(xyz)
    cell = cell_of(lon, lat)
    return Place(lon=lon, lat=lat, cell=cell), cell


def record(
    standing: Standing,
    kingdoms: Sequence[Identity],
    hearts: F64,
    before: Before | None,
    year: int,
    *,
    forced: Sequence[Forced] = (),
    house_fell: Mapping[int, Event] | None = None,
    rose: Mapping[int, Event] | None = None,
) -> Record:
    """The undated events, facts and leagues of the final relations of the century
    ``year``: every row carries that year at precision ``century``.

    ``kingdoms`` are the identities of this century's kingdoms and ``hearts`` the unit
    vectors of their hearts. A kingdom with the identity of one of ``before`` goes on
    from it. Causes that other stages decide: ``house_fell`` (by kingdom, the fall of
    its house this century, which ends the bonds of its clients), ``rose`` (by kingdom,
    the rising of a client) and the events of ``forced`` relations. Facts about a
    kingdom that ended are closed by its end; this stage writes nothing for it. A
    kingdom that joins or leaves a league that goes on does so without an event.
    """
    n = len(standing.power)
    if len(kingdoms) != n:
        raise ValueError(f"{len(kingdoms)} identities for {n} kingdoms.")
    _rows("Hearts", hearts, n)
    house_fell = house_fell or {}
    rose = rose or {}
    places = [_place(hearts[y]) for y in range(n)]
    was: dict[Identity, int] = {} if before is None else {
        ident: x for x, ident in enumerate(before.kingdoms)}
    now: dict[Identity, int] = {ident: y for y, ident in enumerate(kingdoms)}
    x_of = [was.get(ident, -1) for ident in kingdoms]
    entities: list[Entity] = []
    events: list[Event] = []
    facts: list[Fact] = []
    date = StandardDate(year, None, Precision.CENTURY)

    # Leagues: one goes on from the league most of its members belonged to.
    leagues = _follow_leagues(standing, kingdoms, before, x_of)
    league_of: dict[int, Identity] = {}
    formed: dict[Identity, Event] = {}
    counters: dict[Cell, int] = {}
    for g, (members, ident) in leagues.items():
        if ident is None:
            founder = max(
                members.tolist(), key=lambda y: (float(standing.power[y]), str(kingdoms[y])))
            where, cell = places[founder]
            counter = counters.get(cell, 0)
            counters[cell] = counter + 1
            ident = generated(EntityKind.LEAGUE.value, year, cell, counter)
            event_id = event_identity(EventKind.LEAGUE_FORMED, year, cell, ident)
            entities.append(Entity(ident, EntityKind.LEAGUE, date, where, Origin.GENERATED,
                                   0.0, 0.0, {}, ()))
            event = Event(
                event_id, EventKind.LEAGUE_FORMED, date, None, where,
                (Participant(ident, "league"),
                 *(Participant(kingdoms[y], "member") for y in members.tolist())),
                (), None, (Effect(Lever.RELATION, ident, {"relation": "allied"}),),
                Origin.GENERATED, 0.0, 0.0,
            )
            events.append(event)
            formed[ident] = event
        league_of[g] = ident

    for y in range(n):
        x = x_of[y]
        old = None
        if before is not None and x >= 0 and before.league[x] >= 0:
            old = before.leagues.get(int(before.league[x]))
        g = int(standing.league[y])
        new = league_of[g] if g >= 0 else None
        if old == new:
            continue
        by = None if new is None else formed.get(new)
        if old is not None:
            facts.append(Fact(FactOp.END, kingdoms[y], Predicate.MEMBER_OF, old, None, date,
                              None, Origin.GENERATED, 0.0, 0.0))
        if new is not None:
            facts.append(Fact(FactOp.SET, kingdoms[y], Predicate.MEMBER_OF, new, None, date,
                              None if by is None else by.id, Origin.GENERATED, 0.0, 0.0))

    # Overlords.
    for y in range(n):
        x = x_of[y]
        former = None
        if before is not None and x >= 0 and before.lord[x] >= 0:
            former = before.kingdoms[int(before.lord[x])]
        lord = int(standing.lord[y])
        current = kingdoms[lord] if lord >= 0 else None
        if former == current:
            continue
        causes: list[Event] = []
        if former is not None and former in now and now[former] in house_fell:
            causes.append(house_fell[now[former]])
        if y in rose:
            causes.append(rose[y])
        others = {lord} if former is None or former not in now else {lord, now[former]}
        for pin in forced:
            if pin.by is not None and (
                (pin.a == y and pin.b in others) or (pin.b == y and pin.a in others)
                or (pin.what is Forcing.CROWN and pin.a == y)
                or (pin.what is Forcing.WAR and y in (pin.a, pin.b))
            ) and pin.by not in causes:
                causes.append(pin.by)
        client = kingdoms[y]
        where, cell = places[y]
        if current is not None:
            kind, relation, target = EventKind.BECAME_CLIENT, "client", current
            who = [Participant(client, "client"), Participant(current, "overlord")]
        else:
            assert former is not None
            kind, relation, target = EventKind.LEFT_OVERLORD, "neutral", former
            who = [Participant(client, "client")]
        if former is not None:
            who.append(Participant(former, "former_overlord"))
        event_id = event_identity(kind, year, cell, client)
        events.append(Event(
            event_id, kind, date, None, where, tuple(who),
            tuple(cause.id for cause in causes), None,
            (Effect(Lever.RELATION, client, {"relation": relation, "with": str(target)}),),
            Origin.GENERATED, 0.0, 0.0,
        ))
        if current is not None:
            facts.append(Fact(FactOp.SET, client, Predicate.OVERLORD, current, None, date,
                              event_id, Origin.GENERATED, 0.0, 0.0))
        else:
            facts.append(Fact(FactOp.END, client, Predicate.OVERLORD, former, None, date,
                              event_id, Origin.GENERATED, 0.0, 0.0))
    first = tuple(sorted(league_of))
    return Record(tuple(entities), tuple(events), tuple(facts),
                  Leagues(first, tuple(league_of[g] for g in first)))


def _follow_leagues(
    standing: Standing, kingdoms: Sequence[Identity], before: Before | None, x_of: Sequence[int],
) -> dict[int, tuple[I64, Identity | None]]:
    """Each league of the century by first member: its members and the identity of the
    league of the last century it goes on from (None: a new league). A league goes on
    from the old league most of its members (then most of their people) belonged to;
    each old league goes on in one league at most."""
    found: dict[int, tuple[I64, Identity | None]] = {}
    candidates: list[tuple[int, float, str, int, Identity]] = []
    for g in np.unique(standing.league[standing.league >= 0]).tolist():
        members = np.flatnonzero(standing.league == g)
        found[g] = (members, None)
        if before is None:
            continue
        shares: dict[Identity, tuple[int, float]] = {}
        for y in members.tolist():
            x = x_of[y]
            if x < 0 or before.league[x] < 0:
                continue
            old = before.leagues.get(int(before.league[x]))
            if old is None:
                continue
            count, people = shares.get(old, (0, 0.0))
            shares[old] = (count + 1, people + float(standing.power[y]))
        founder = str(min(str(kingdoms[y]) for y in members.tolist()))
        for old, (count, people) in shares.items():
            candidates.append((count, people, founder, g, old))
    candidates.sort(key=lambda c: (-c[0], -c[1], c[2], str(c[4])))
    taken: set[Identity] = set()
    for _, _, _, g, old in candidates:
        if found[g][1] is None and old not in taken:
            found[g] = (found[g][0], old)
            taken.add(old)
    return found


def columns(standing: Standing, leagues: Leagues) -> dict[Column[Any], NDArray[Any]]:
    """The snapshot columns of the final relations."""
    return {
        POWER: standing.power.astype(np.float64), LORD: standing.lord.astype(np.int64),
        CROWN: standing.crown.astype(np.int64), EMPIRE: standing.empire.astype(np.bool_),
        LEAGUE: standing.league.astype(np.int64), CODE: standing.code.astype(np.int8),
        LEAGUE_FIRST: np.array(leagues.first, dtype=np.int64),
        LEAGUE_KEY: np.array([key_number(ident) for ident in leagues.ids], dtype=np.uint64),
    }
