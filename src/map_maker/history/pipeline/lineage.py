"""A kingdom followed from century to century by its land, not its seat (LW-B2).

A kingdom of one century goes on as a kingdom of the next when most of its people
live in that one and that one's largest part came from it; it keeps its identity.
Everything else is a change: a kingdom that ends was taken by the one that holds most
of its land, merged into a new kingdom, partitioned, lost, or fell into chaos; a
kingdom that begins was founded on new land, broke away from one that goes on, rose
from a fall, or formed from several. Kingdoms that go on may take land from each other
(wars-and-unions report).

The rows written here are undated: they carry the century's year at precision
``century`` and their causes, and the last stage of the step dates them.
"""

import math
from collections.abc import Collection
from dataclasses import dataclass
from enum import StrEnum
from hashlib import sha256

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ids import BASE32, KEY_LENGTH, Cell, Identity, cell_of, generated
from map_maker.history.domain.record import (
    EVENT_KIND,
    Entity,
    EntityKind,
    Event,
    EventKind,
    Origin,
    Participant,
    Place,
)
from map_maker.history.domain.state import KINGDOM, PLACE, Column

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]
type U64 = NDArray[np.uint64]
type B = NDArray[np.bool_]

STAGE = "history.kingdoms.lineage"
ALGORITHM = "kingdoms-lineage@1"

GOES_ON = 0.5  # share of a kingdom's people that must live in its heir
TAKEN = 0.6  # share of an ended kingdom's people in one heir for it to count as taken whole
PART = 0.2  # an heir with this share has a part in a partition
LAND = 0.05  # land with this share of a kingdom's people changing hands is a change
NEW = 0.5  # share of a new kingdom's people on land that was empty or nobody's
CHAOS = 0.2  # share of a fallen kingdom's people left to nobody for its end to be a fall into chaos
LEAST_PEOPLE = 1e-9  # people are never taken below this in a share

# The identity of each kingdom (the 60-bit number of its key) and whether a place was
# ever under a kingdom.
IDENTITY = Column(KINGDOM, "identity", np.dtype(np.uint64))
EVER_RULED = Column(PLACE, "ever_ruled", np.dtype(np.bool_))

_EVENT_DOMAIN = b"map-maker.history-event@1\x00"
_CENTURY = Precision.CENTURY


class ChangeKind(StrEnum):
    TAKEN = "taken"
    FELL_INTO_CHAOS = "fell_into_chaos"
    LOST = "lost"
    MERGED = "merged"
    PARTITIONED = "partitioned"
    FOUNDED = "founded"
    ROSE_FROM_A_FALL = "rose_from_a_fall"
    BROKE_AWAY = "broke_away"
    FORMED = "formed"
    LAND = "land"


ENDS = frozenset({
    ChangeKind.TAKEN, ChangeKind.FELL_INTO_CHAOS, ChangeKind.LOST, ChangeKind.MERGED,
    ChangeKind.PARTITIONED,
})
BEGINS = frozenset({
    ChangeKind.FOUNDED, ChangeKind.ROSE_FROM_A_FALL, ChangeKind.BROKE_AWAY, ChangeKind.FORMED,
})


@dataclass(frozen=True)
class Change:
    """One change between two centuries. ``old`` is a kingdom of the century before (the
    one that ends, or that gives up land), ``new`` one of this century (the one that
    begins, or the heir of a merger); ``by`` the old kingdom that took it or its land;
    ``of`` the old kingdom a new one rose from; ``among`` the heirs of a partition with
    their shares. ``people`` and ``share`` are the people and the share it concerns."""

    kind: ChangeKind
    old: int = -1
    new: int = -1
    by: int = -1
    of: int = -1
    people: float = 0.0
    share: float = 0.0
    union: bool = False
    among: tuple[tuple[int, float], ...] = ()


@dataclass(frozen=True, eq=False)
class Merged:
    """Kingdoms a union made one this century (LW-B7): the kingdom of each union, the
    kingdom of the century before at the union's place (-1 none) and whether it grew by
    arms. The union's kingdom goes on from that one, whoever was the greatest."""

    heads: I64
    founders: I64
    by_arms: B


@dataclass(frozen=True, eq=False)
class Link:
    """From one century's kingdoms to the next: the heir of each old kingdom (-1 if it
    ends), the kingdom each new one goes on from (-1 if it begins), the old kingdom most
    of each new one's people lived in (-1 none), the share of people that stayed with
    their kingdom, and the changes in order: ends, beginnings, land."""

    succ: I64
    pred: I64
    parent: I64
    kept: float
    changes: tuple[Change, ...]


def _founded_all(own: I64, count: int, people: F64) -> Link:
    ruled = own >= 0
    pb = np.bincount(own[ruled], weights=people[ruled], minlength=count)
    changes = tuple(Change(ChangeKind.FOUNDED, new=y, people=float(pb[y])) for y in range(count))
    none = np.full(count, -1, dtype=np.int64)
    return Link(np.zeros(0, dtype=np.int64), none, none.copy(), 0.0, changes)


def link(
    previous_own: I64,
    previous_count: int,
    own: I64,
    count: int,
    people: F64,
    before: F64,
    *,
    fell: Collection[int] = (),
    ruined: B | None = None,
    merged: Merged | None = None,
) -> Link:
    """The link from the kingdoms of the century before (``previous_own``, one per place,
    -1 nobody's) to this century's (``own``).

    ``people`` are this century's people and ``before`` those of the century before;
    ``fell`` the old kingdoms that fell into chaos; ``ruined`` the land that had a
    kingdom once and had none a century ago, where a new kingdom rises from a fall.
    With no kingdom before, every kingdom is founded.
    """
    a, b = previous_own, own
    na, nb = previous_count, count
    if na == 0:
        return _founded_all(own, count, people)
    both = (a >= 0) & (b >= 0)
    o = np.bincount(a[both] * nb + b[both], weights=people[both], minlength=na * nb)
    o = o.reshape(na, nb)
    pb = np.bincount(b[b >= 0], weights=people[b >= 0], minlength=nb)
    fresh = (b >= 0) & ((a < 0) | (before <= 0))
    ruin_land = np.zeros(nb)
    if ruined is not None:
        on_ruins = (b >= 0) & (a < 0) & ruined & (before > 0)
        fresh &= ~on_ruins
        ruin_land = np.bincount(b[on_ruins], weights=people[on_ruins], minlength=nb)
    new_land = np.bincount(b[fresh], weights=people[fresh], minlength=nb)
    on_old = np.bincount(a[a >= 0], weights=people[a >= 0], minlength=na)
    pa = o.sum(axis=1)
    succ = np.full(na, -1, dtype=np.int64)
    if nb == 0:
        heir = np.full(na, -1, dtype=np.int64)
        heir_share = np.zeros(na)
        parent = np.zeros(0, dtype=np.int64)
        parent_share = np.zeros(0)
        pred = np.zeros(0, dtype=np.int64)
    else:
        parent = o.argmax(axis=0)
        heir = o.argmax(axis=1)
        heir_share = o.max(axis=1) / np.maximum(pa, LEAST_PEOPLE)
        parent_share = o.max(axis=0) / np.maximum(pb, LEAST_PEOPLE)
        idx = np.arange(nb)
        goes = (o.max(axis=0) > 0) & (heir[parent] == idx) & (heir_share[parent] >= GOES_ON)
        pred = np.where(goes, parent, -1)
        succ[pred[goes]] = idx[goes]
    united: dict[int, tuple[int, bool]] = {}
    if merged is not None:
        heads = merged.heads.tolist()
        founders = merged.founders.tolist()
        arms = merged.by_arms.tolist()
        for m, x0, war in zip(heads, founders, arms, strict=True):
            if x0 < 0 or x0 >= na or pa[x0] <= 0 or o[x0, m] <= 0:
                continue
            if pred[m] != x0:
                if pred[m] >= 0:
                    succ[pred[m]] = -1
                if succ[x0] >= 0:
                    pred[succ[x0]] = -1
                pred[m], succ[x0] = x0, m
            for x in np.flatnonzero((heir == m) & (heir_share >= TAKEN) & (succ < 0)).tolist():
                united[x] = (x0, bool(war))
    has_parent = np.where(o.max(axis=0) > 0, parent, -1) if nb else parent
    same = both & (succ[np.maximum(a, 0)] == b)
    kept = float(people[same].sum() / max(float(people[both].sum()), LEAST_PEOPLE))
    fallen = {int(x) for x in fell}
    changes: list[Change] = []
    for x in np.flatnonzero(succ < 0).tolist():
        if x in united:
            by, _ = united[x]
            changes.append(Change(ChangeKind.TAKEN, old=x, by=by, people=float(pa[x]), union=True))
            continue
        lawless = 1 - pa[x] / max(float(on_old[x]), LEAST_PEOPLE)
        if x in fallen and lawless >= CHAOS:
            changes.append(Change(
                ChangeKind.FELL_INTO_CHAOS, old=x, people=float(on_old[x]), share=float(lawless),
            ))
            continue
        if pa[x] <= 0:
            changes.append(Change(ChangeKind.LOST, old=x))
            continue
        top, share = int(heir[x]), float(heir_share[x])
        if share >= TAKEN:
            c = int(pred[top])
            if c >= 0:
                changes.append(Change(ChangeKind.TAKEN, old=x, by=c, people=float(pa[x])))
            else:
                changes.append(Change(ChangeKind.MERGED, old=x, new=top, people=float(pa[x])))
        else:
            among = tuple(
                (int(j), float(o[x, j] / pa[x])) for j in np.flatnonzero(o[x] / pa[x] >= PART)
            )
            changes.append(Change(
                ChangeKind.PARTITIONED, old=x, people=float(pa[x]), among=among,
            ))
    for y in np.flatnonzero(pred < 0).tolist():
        if pb[y] <= 0:
            continue
        people_y = float(pb[y])
        if new_land[y] / pb[y] >= NEW:
            changes.append(Change(ChangeKind.FOUNDED, new=y, people=people_y))
        elif (ruin_land[y] + new_land[y]) / pb[y] >= NEW:
            changes.append(Change(ChangeKind.ROSE_FROM_A_FALL, new=y, people=people_y))
        elif parent_share[y] >= TAKEN:
            src = int(parent[y])
            kind = ChangeKind.BROKE_AWAY if succ[src] >= 0 else ChangeKind.ROSE_FROM_A_FALL
            changes.append(Change(kind, new=y, of=src, people=people_y))
        else:
            changes.append(Change(ChangeKind.FORMED, new=y, people=people_y))
    for y in np.flatnonzero(pred >= 0).tolist():
        mine = int(pred[y])
        taken = (o[:, y] >= LAND * np.maximum(pa, LEAST_PEOPLE)) & (succ >= 0)
        for x in np.flatnonzero(taken).tolist():
            if x != mine:
                changes.append(Change(
                    ChangeKind.LAND, old=x, by=mine, people=float(o[x, y]),
                    share=float(o[x, y] / pa[x]),
                ))
    return Link(succ, pred.astype(np.int64), has_parent.astype(np.int64), kept, tuple(changes))


def ever_ruled(previous: B | None, own: I64) -> B:
    """Land that has been under a kingdom up to the end of this century."""
    now = own >= 0
    return now if previous is None else previous | now


def key_number(key: str) -> int:
    """The 60-bit number of a generated key, as a snapshot keeps an identity."""
    if len(key) != KEY_LENGTH or any(c not in BASE32 for c in key):
        raise ValueError(f"Key {key!r} is not a generated key.")
    number = 0
    for c in key:
        number = number * 32 + BASE32.index(c)
    return number


def key_of(number: int) -> str:
    """The generated key of a 60-bit number."""
    if not 0 <= number < 32**KEY_LENGTH:
        raise ValueError(f"{number} is not the number of a generated key.")
    return "".join(BASE32[(number >> (5 * k)) & 31] for k in reversed(range(KEY_LENGTH)))


def kingdom_identity(number: int) -> Identity:
    return Identity(EntityKind.KINGDOM, key_of(number))


def event_identity(kind: EventKind, year: int, cell: Cell, first: Identity) -> Identity:
    """An event's identity: a hash of its kind, its century, its place and its first
    participant (data model, identities)."""
    payload = _EVENT_DOMAIN + f"{kind}\x00{year}\x00{cell}\x00{first}".encode("ascii")
    number = int.from_bytes(sha256(payload).digest()[:8], "big") >> (64 - 5 * KEY_LENGTH)
    return Identity(EVENT_KIND, key_of(number))


def _position(xyz: F64, node: int) -> tuple[float, float]:
    x, y, z = (float(v) for v in xyz[node].tolist())
    norm = math.sqrt(x * x + y * y + z * z)
    x, y, z = x / norm, y / norm, z / norm
    return math.degrees(math.atan2(y, x)), math.degrees(math.asin(min(max(z, -1.0), 1.0)))


@dataclass(frozen=True, eq=False)
class Record:
    """The identity of each kingdom of this century and the rows the changes caused."""

    identities: U64
    entities: tuple[Entity, ...]
    events: tuple[Event, ...]


def record(
    year: int,
    lineage: Link,
    previous_identities: U64,
    previous_hearts: I64,
    hearts: I64,
    xyz: F64,
) -> Record:
    """Identities and rows of this century's kingdoms.

    A kingdom that goes on keeps its identity; a new one takes an identity from the
    year and the cell of its heart. Every new kingdom is an entity with a
    ``kingdom_began`` event; every kingdom that ends has a ``kingdom_ended`` event,
    caused by its ``fell_into_chaos`` or ``partitioned`` event when it ended so.
    ``xyz`` holds the unit vector of each place.
    """
    when = StandardDate(year, None, _CENTURY)

    def place(node: int, at: Identity) -> tuple[Place, Cell]:
        lon, lat = _position(xyz, node)
        cell = cell_of(lon, lat)
        return Place(lon=lon, lat=lat, cell=cell, at=at), cell

    count = len(hearts)
    numbers = np.zeros(count, dtype=np.uint64)
    born = [y for y in range(count) if lineage.pred[y] < 0]
    for y in range(count):
        if lineage.pred[y] >= 0:
            numbers[y] = previous_identities[lineage.pred[y]]
    cells = {y: cell_of(*_position(xyz, int(hearts[y]))) for y in born}
    counters: dict[Cell, int] = {}
    for y in sorted(born, key=lambda y: (_position(xyz, int(hearts[y])), y)):
        counter = counters.get(cells[y], 0)
        counters[cells[y]] = counter + 1
        numbers[y] = key_number(generated(EntityKind.KINGDOM, year, cells[y], counter).key)

    def old_id(x: int) -> Identity:
        return kingdom_identity(int(previous_identities[x]))

    def new_id(y: int) -> Identity:
        return kingdom_identity(int(numbers[y]))

    def event(
        kind: EventKind,
        spot: tuple[Place, Cell],
        who: list[tuple[Identity, str]],
        causes: tuple[Identity, ...] = (),
    ) -> Event:
        at, cell = spot
        return Event(
            id=event_identity(kind, year, cell, who[0][0]), kind=kind, start=when, lasts=None,
            where=at, who=tuple(Participant(i, role) for i, role in who), caused_by=causes,
            part_of=None, effects=(), origin=Origin.GENERATED, importance=0.0, secrecy=0.0,
        )

    events: list[Event] = []
    ended: dict[int, Identity] = {}
    began: dict[int, ChangeKind] = {}
    for change in lineage.changes:
        if change.kind in ENDS:
            x = change.old
            spot = place(int(previous_hearts[x]), old_id(x))
            who = [(old_id(x), "kingdom")]
            causes: tuple[Identity, ...] = ()
            if change.kind is ChangeKind.FELL_INTO_CHAOS:
                fall = event(EventKind.FELL_INTO_CHAOS, spot, who)
                events.append(fall)
                causes = (fall.id,)
            elif change.kind is ChangeKind.PARTITIONED:
                takers = [(new_id(j), "taker") for j, _ in change.among]
                partition = event(EventKind.PARTITIONED, spot, who + takers)
                events.append(partition)
                causes = (partition.id,)
            elif change.kind is ChangeKind.TAKEN:
                who.append((old_id(change.by), "taker"))
            elif change.kind is ChangeKind.MERGED:
                who.append((new_id(change.new), "heir"))
            end = event(EventKind.KINGDOM_ENDED, spot, who, causes)
            events.append(end)
            ended[x] = end.id
        elif change.kind in BEGINS:
            began[change.new] = change.kind
            y = change.new
            who = [(new_id(y), "kingdom")]
            causes = ()
            if change.of >= 0:
                who.append((old_id(change.of), "parent"))
                if change.of in ended:
                    causes = (ended[change.of],)
            spot = place(int(hearts[y]), new_id(y))
            events.append(event(EventKind.KINGDOM_BEGAN, spot, who, causes))
    entities: list[Entity] = []
    for y in born:
        kind = began.get(y)
        if kind is None:  # a kingdom with no people on its land begins all the same
            kind = ChangeKind.FOUNDED
            spot = place(int(hearts[y]), new_id(y))
            events.append(event(EventKind.KINGDOM_BEGAN, spot, [(new_id(y), "kingdom")]))
        lon, lat = _position(xyz, int(hearts[y]))
        entities.append(Entity(
            id=new_id(y), kind=EntityKind.KINGDOM, born=when,
            where=Place(lon=lon, lat=lat, cell=cells[y]), origin=Origin.GENERATED,
            importance=0.0, secrecy=0.0, attrs={"began": kind.value}, tags=(),
        ))
    return Record(numbers, tuple(entities), tuple(events))
