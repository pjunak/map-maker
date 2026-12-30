"""The state of a campaign's world at its present (ADR-0173, LW-G0): a snapshot in the
tables the maps read, between two of the build's.

What stands and who holds it is what the campaign's facts say: the towns and strongholds,
their holders, and the capital, overlord, league, faith and house of each kingdom. The rest
is that of the snapshot before the campaign began: the people, the faith of the land, the
roads, the size of the towns.

**Land** has no facts. A mesh node whose holder differs between two snapshots changes hands
once in that century: with the first town or stronghold that passes between the same two
kingdoms, else with the beginning of the new holder, else with the end of the old one, else on
the century's last day. It changes on the day the campaign gives that event, and never when
the campaign has cancelled it. A century's snapshot holds after its last day. The node of a
standing town or stronghold is its holder's.

The snapshots after the first are read for this alone. No row is made from them. The snapshot
bears the year of the build's last at or before the present, as knowledge asks for it.
"""

from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ids import Identity, cell_of, generated_of, key_number
from map_maker.history.domain.knowledge import century_of, holds_at
from map_maker.history.domain.record import (
    ENDS,
    Entity,
    EntityKind,
    Fact,
    FactOp,
    Predicate,
)
from map_maker.history.domain.selectors import Point
from map_maker.history.domain.state import CENTURY_YEARS, Snapshot, Table
from map_maker.history.pipeline.forecast import fact_order
from map_maker.history.pipeline.pages import CenturyRows

type I64 = NDArray[np.int64]
type _Columns = dict[str, NDArray[Any]]

SETTLED = frozenset({EntityKind.TOWN, EntityKind.STRONGHOLD})
_STATE = frozenset({Predicate.BELONGS_TO, Predicate.STATE, Predicate.CAPITAL_OF,
                    Predicate.OVERLORD, Predicate.MEMBER_OF, Predicate.CREED,
                    Predicate.RULED_BY})
NOBODY = -1


@dataclass(frozen=True, eq=False)
class Dates:
    """The rows of a campaign as the present needs them: ``built`` without an edit and
    ``edited`` with them, both with what is ahead, and ``rows`` up to the present."""

    built: Sequence[CenturyRows]
    edited: Sequence[CenturyRows]
    rows: Sequence[CenturyRows]
    began: StandardDate
    present: StandardDate
    days_per_year: int


def at_present(dates: Dates, snapshots: Callable[[int], Snapshot], faiths: Sequence[Identity],
               xyz: NDArray[np.float64]) -> Snapshot:
    """The snapshot at the present. ``snapshots`` reads one of the build's by its year,
    ``faiths`` are the scenario's in its order and ``xyz`` the unit vectors of the nodes."""
    present = dates.present
    first, last = century_of(dates.began.year), century_of(present.year)
    base = snapshots(first - CENTURY_YEARS)
    later = {year: snapshots(year) for year in range(first, last + 1, CENTURY_YEARS)}
    held = holds_at([fact for rows in dates.rows for fact in rows.facts if fact.p in _STATE],
                    present)
    of = {p: {fact.s: fact.o for fact in held if fact.p is p and fact.o is not None}
          for p in _STATE}
    standing = {fact.s for fact in held if fact.p is Predicate.STATE and fact.v == "standing"}
    things = [e for rows in dates.rows for e in rows.entities]

    # Kingdoms: those of the first snapshot in their places, then those begun since.
    kingdoms = _identities(base, EntityKind.KINGDOM)
    known = set(kingdoms)
    kingdoms += sorted((e.id for e in things if e.kind is EntityKind.KINGDOM
                        and e.id.generated and e.id not in known and (
                            e.born.year > base.year or e.id in of[Predicate.BELONGS_TO].values())),
                       key=str)
    index = {identity: k for k, identity in enumerate(kingdoms)}
    for snapshot in later.values():
        for identity in _identities(snapshot, EntityKind.KINGDOM):
            index.setdefault(identity, len(index))  # one ahead or cancelled holds no land now

    region = _region(base, index)
    changes: list[tuple[StandardDate, I64, int]] = []
    before, names = region, list(index)
    passed = _Passed(dates)
    for year, snapshot in later.items():
        after = _region(snapshot, index)
        nodes = np.flatnonzero(before != after)
        size = len(names) + 1
        pairs, which = np.unique((before[nodes] + 1) * size + after[nodes] + 1,
                                 return_inverse=True)
        for n, pair in enumerate(int(pair) for pair in pairs):
            old, new = pair // size - 1, pair % size - 1
            date = passed.day(year, None if old < 0 else names[old],
                              None if new < 0 else names[new])
            if date is not None and date <= present:
                changes.append((date, nodes[which == n], new))
        before = after
    region = region.copy()
    for _, nodes, new in sorted(changes, key=lambda change: change[0]):
        region[nodes] = new

    # Towns and strongholds.
    tables = {name: dict(table.columns) for name, table in base.tables.items()}
    towns = {e.id: e for e in things if e.kind is EntityKind.TOWN and e.id in standing
             and e.id.generated}
    tables["town"], moved = _towns(base, later.values(), towns, xyz)
    town_ids = [generated_of(EntityKind.TOWN, int(n)) for n in tables["town"]["identity"]]
    node_of = dict(zip(town_ids, tables["town"]["node"].tolist(), strict=True))
    holder = {thing: index.get(k, NOBODY) for thing, k in of[Predicate.BELONGS_TO].items()}
    if "road" in tables:
        for end in ("a", "b"):
            rows = tables["road"][end]
            at = rows.astype(np.int64)
            ends = at + len(town_ids)  # what is no town comes after them all
            ends[at < len(moved)] = moved[at[at < len(moved)]]
            tables["road"][end] = ends.astype(rows.dtype)
    guarded = {str(e.where.cell): e.id for e in things if e.kind is EntityKind.STRONGHOLD
               and e.id in standing}
    tables["stronghold"], held_by = _strongholds((base, *later.values()), guarded, xyz)
    for node, stronghold in held_by.items():
        region[node] = holder.get(stronghold, NOBODY)
    for town, node in node_of.items():
        region[node] = holder.get(town, NOBODY)

    # The kingdoms' own columns.
    count = len(kingdoms)
    table = _rows_of(base, later.values(), "kingdom", kingdoms)
    capital = np.full(count, NOBODY, dtype=np.int64)
    for town, kingdom in of[Predicate.CAPITAL_OF].items():
        if kingdom in index and index[kingdom] < count and town in node_of:
            capital[index[kingdom]] = node_of[town]
    lords = of[Predicate.OVERLORD]
    lord = np.array([index[lords[k]] if k in lords else NOBODY for k in kingdoms],
                    dtype=np.int64)
    crown = np.arange(count, dtype=np.int64)
    for _ in range(count):
        up = np.where(lord[crown] >= 0, lord[crown], crown)
        if np.array_equal(up, crown):
            break
        crown = up
    member = of[Predicate.MEMBER_OF]
    league = np.full(count, NOBODY, dtype=np.int64)
    firsts: dict[Identity, int] = {}
    for k, kingdom in enumerate(kingdoms):
        if (found := member.get(kingdom)) is not None and found.kind == EntityKind.LEAGUE:
            league[k] = firsts.setdefault(found, k)
    creed = [of[Predicate.CREED].get(k) for k in kingdoms]
    house = [of[Predicate.RULED_BY].get(k) for k in kingdoms]
    table |= {
        "capital": capital, "lord": lord, "crown": crown, "league": league,
        "creed": np.array([faiths.index(f) + 1 if f in faiths else 0 for f in creed], np.int16),
        "house": np.array([key_number(h) if h is not None and h.generated else 0 for h in house],
                          np.uint64)}
    tables["kingdom"] = table
    tables["league"] = {
        "first": np.array(list(firsts.values()), np.int64),
        "key": np.array([key_number(of_league) for of_league in firsts], np.uint64)}
    tables["town"]["kingdom"] = np.array([holder.get(t, NOBODY) for t in town_ids], np.int32)
    if "seat" in tables["town"]:
        seat = np.zeros(len(town_ids), dtype=np.int8)
        rows = {node: n for n, node in enumerate(node_of.values())}
        for k in np.flatnonzero(capital >= 0).tolist():
            seat[rows[int(capital[k])]] = 2 if "empire" in table and table["empire"][k] else 1
        tables["town"]["seat"] = seat
    tables["place"]["kingdom"] = np.where(region < count, region, NOBODY).astype(np.int32)
    year = present.year // CENTURY_YEARS * CENTURY_YEARS
    return Snapshot(year, {name: Table(columns) for name, columns in tables.items()})


def _identities(snapshot: Snapshot, kind: EntityKind) -> list[Identity]:
    columns = snapshot.table(kind.value).columns
    return [generated_of(kind, int(n)) for n in columns["identity"]] if columns else []


def _region(snapshot: Snapshot, index: dict[Identity, int]) -> I64:
    """The holder of every node of a snapshot by the index of the kingdoms."""
    own = np.array([*(index[k] for k in _identities(snapshot, EntityKind.KINGDOM)), NOBODY],
                   dtype=np.int64)
    return own[np.maximum(snapshot.table("place")["kingdom"].astype(np.int64), NOBODY)]


class _Passed:
    """The day land passed between two holders in a century of the build, as the campaign
    has it."""

    def __init__(self, dates: Dates) -> None:
        self._days = dates.days_per_year
        self._passes: dict[tuple[int, Identity, Identity], Fact] = {}
        last: dict[Identity, Identity] = {}
        for rows in dates.built:
            for fact in sorted((f for f in rows.facts if f.p is Predicate.BELONGS_TO and f.op is
                                FactOp.SET and f.s.kind in SETTLED), key=fact_order):
                assert fact.o is not None
                if (old := last.get(fact.s)) is not None and old != fact.o:
                    self._passes.setdefault((rows.year, old, fact.o), fact)
                last[fact.s] = fact.o
        self._born = {e.id: century_of(e.born.year) for rows in dates.built for e in rows.entities
                      if e.kind is EntityKind.KINGDOM}
        self._ends = {(rows.year, e.who[0].id): e.id for rows in dates.built for e in rows.events
                      if e.kind in ENDS and e.who and e.who[0].id.kind == EntityKind.KINGDOM}
        self._now_born = {e.id: e.born for rows in dates.edited for e in rows.entities
                          if e.kind is EntityKind.KINGDOM}
        self._now_start = {e.id: e.start for rows in dates.edited for e in rows.events}
        self._now_fact: dict[tuple[object, ...], list[StandardDate]] = {}
        for rows in dates.edited:
            for fact in rows.facts:
                if fact.p is Predicate.BELONGS_TO and fact.op is FactOp.SET:
                    self._now_fact.setdefault((fact.s, fact.o, fact.by), []).append(fact.at)

    def day(self, year: int, old: Identity | None, new: Identity | None) -> StandardDate | None:
        """The day land passed from one holder to another in the century of ``year``; None: it
        never does."""
        if old is not None and new is not None and (fact := self._passes.get((year, old, new))):
            found = self._now_fact.get((fact.s, fact.o, fact.by), ())
            return min(found, key=lambda at: abs(at.year - fact.at.year), default=None)
        if new is not None and self._born.get(new) == year:
            return self._now_born.get(new)
        if old is not None and (end := self._ends.get((year, old))) is not None:
            return self._now_start.get(end)
        return StandardDate(year, self._days, Precision.DAY)


def _rows_of(base: Snapshot, later: Iterable[Snapshot], table: str, wanted: Sequence[Identity]
             ) -> _Columns:
    """The rows of ``wanted`` things of a table with identities, each from the first snapshot
    that holds it; one that none holds has a row of nothing. Columns between the rows of a
    table (the relations of the kingdoms) are left out."""
    columns = base.table(table).columns
    held = [found for snapshot in (base, *later) if (found := snapshot.table(table).columns)]
    place: dict[int, tuple[int, int]] = {}
    for n, found in enumerate(held):
        for row, number in enumerate(found["identity"].tolist()):
            place.setdefault(number, (n, row))
    at = [place.get(key_number(identity)) for identity in wanted]
    out: _Columns = {}
    for name, own in columns.items():
        if name == "code":
            continue
        values = np.full((len(wanted), *own.shape[1:]),
                         NOBODY if own.dtype.kind == "i" else 0, dtype=own.dtype)
        for n, found in enumerate(held):
            here = [(k, where[1]) for k, where in enumerate(at) if where and where[0] == n]
            if here and name in found:
                rows, sources = np.array(here).T
                values[rows] = found[name][sources]
        out[name] = values
    out["identity"] = np.array([key_number(identity) for identity in wanted], np.uint64)
    return out


def _towns(base: Snapshot, later: Iterable[Snapshot], towns: dict[Identity, Entity],
           xyz: NDArray[np.float64]) -> tuple[_Columns, I64]:
    """The table of the towns that stand, those of the first snapshot in their order before
    the later ones; and the new row of each of its towns, by which the roads name them: a town
    that is no more comes after all that stand."""
    old = _identities(base, EntityKind.TOWN)
    stay = [town for town in old if town in towns]
    wanted = [*stay, *sorted(set(towns) - set(old), key=str)]
    table = _rows_of(base, later, "town", wanted)
    for n in np.flatnonzero(table["node"] < 0).tolist():  # in no snapshot
        where = towns[wanted[n]].where
        assert where.lon is not None and where.lat is not None
        table["node"][n] = int(np.argmax(xyz @ np.array(Point(where.lon, where.lat).unit())))
        table["size"][n] = 0
    row = {town: n for n, town in enumerate(wanted)}
    gone = iter(range(len(wanted), len(wanted) + len(old)))
    return table, np.array([row[town] if town in row else next(gone) for town in old],
                           dtype=np.int64)


def _strongholds(snapshots: Iterable[Snapshot], by_cell: dict[str, Identity],
                 xyz: NDArray[np.float64]) -> tuple[_Columns, dict[int, Identity]]:
    """The table of the strongholds that stand, each from the first snapshot that holds it,
    and which stands at a node. A row names its node only, so it is told by its cell."""
    parts: list[_Columns] = []
    at: dict[int, Identity] = {}
    for snapshot in snapshots:
        columns = snapshot.table("stronghold").columns
        if not columns:
            continue
        points = xyz[columns["node"].astype(np.int64)]
        lon = np.degrees(np.arctan2(points[:, 1], points[:, 0])).tolist()
        lat = np.degrees(np.arcsin(np.clip(points[:, 2], -1.0, 1.0))).tolist()
        rows: list[int] = []
        for n, node in enumerate(columns["node"].tolist()):
            stronghold = by_cell.get(str(cell_of(lon[n], lat[n])))
            if stronghold is not None and node not in at:
                at[node] = stronghold
                rows.append(n)
        parts.append({name: values[rows] for name, values in columns.items()})
    return {name: np.concatenate([part[name] for part in parts]) for name in parts[0]} \
        if parts else {}, at
