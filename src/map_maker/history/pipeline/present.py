# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false
# pyright: reportUnknownArgumentType=false, reportMissingTypeStubs=false
"""The state of a campaign's world at its present (ADR-0173, LW-G0): a snapshot in the
tables the maps read, between two of the build's.

What stands and who holds it is what the campaign's facts say: the towns and strongholds,
their holders, and the capital, overlord, league, faith and house of each kingdom. The rest
is that of the snapshot before the campaign began: the people, the faith of the land, the
roads, the size of the towns. A town or kingdom begun since has that of the first snapshot up
to the present that holds it. One that none holds yet is taken as a middling one of its kind:
what it will have grown to by the end of the century lies ahead.

**Land** has no facts. In the land a kingdom held by that snapshot each mesh node goes with the
nearest town or stronghold that stands there now: when the town passes to another kingdom, so
does the land about it, on the day the campaign has it. Land without any stays with its kingdom
while that holds a town. The node of a standing town or stronghold is its holder's.

Nothing here tells of the time after the present. A later snapshot is read only for the node and
the kind of a stronghold built since. The snapshot bears the year of the build's last at or
before the present, as knowledge asks for it.
"""

from collections.abc import Callable, Collection, Iterable, Mapping, Sequence
from typing import Any

import numpy as np
from numpy.typing import NDArray
from scipy.spatial import KDTree

from map_maker.history.domain.dates import StandardDate
from map_maker.history.domain.ids import Identity, cell_of, generated_of, key_number
from map_maker.history.domain.knowledge import century_of, holds_at
from map_maker.history.domain.record import Entity, EntityKind, Predicate
from map_maker.history.domain.selectors import Point
from map_maker.history.domain.state import CENTURY_YEARS, Snapshot, Table
from map_maker.history.pipeline.pages import CenturyRows

type I64 = NDArray[np.int64]
type _Columns = dict[str, NDArray[Any]]

_STATE = frozenset({Predicate.BELONGS_TO, Predicate.STATE, Predicate.CAPITAL_OF,
                    Predicate.OVERLORD, Predicate.MEMBER_OF, Predicate.CREED,
                    Predicate.RULED_BY})
NOBODY = -1


def at_present(rows: Sequence[CenturyRows], began: StandardDate, present: StandardDate,
               snapshots: Callable[[int], Snapshot], faiths: Sequence[Identity],
               xyz: NDArray[np.float64]) -> Snapshot:
    """The snapshot at the present of a campaign, by its ``rows`` up to it. ``snapshots`` reads
    one of the build's by its year, ``faiths`` are the scenario's in its order and ``xyz`` the
    unit vectors of the nodes."""
    first, last = century_of(began.year), century_of(present.year)
    base = snapshots(first - CENTURY_YEARS)
    later = {year: snapshots(year) for year in range(first, last + 1, CENTURY_YEARS)}
    past = [base, *(snapshot for year, snapshot in later.items() if year < last)]
    held = holds_at([fact for century in rows for fact in century.facts if fact.p in _STATE],
                    present)
    of = {p: {fact.s: fact.o for fact in held if fact.p is p and fact.o is not None}
          for p in _STATE}
    standing = {fact.s for fact in held if fact.p is Predicate.STATE and fact.v == "standing"}
    things = [e for century in rows for e in century.entities]

    # Kingdoms: those of the first snapshot in their places, then those begun since.
    kingdoms = _identities(base, EntityKind.KINGDOM)
    known = set(kingdoms)
    kingdoms += sorted((e.id for e in things if e.kind is EntityKind.KINGDOM
                        and e.id.generated and e.id not in known and (
                            e.born.year > base.year or e.id in of[Predicate.BELONGS_TO].values())),
                       key=str)
    index = {identity: k for k, identity in enumerate(kingdoms)}

    # Towns and strongholds.
    tables = {name: dict(table.columns) for name, table in base.tables.items()}
    towns = {e.id: e for e in things if e.kind is EntityKind.TOWN and e.id in standing
             and e.id.generated}
    tables["town"], moved = _towns(past, towns, xyz)
    town_ids = [generated_of(EntityKind.TOWN, int(n)) for n in tables["town"]["identity"]]
    node_of = dict(zip(town_ids, tables["town"]["node"].tolist(), strict=True))
    holder = {thing: index.get(k, NOBODY) for thing, k in of[Predicate.BELONGS_TO].items()}
    if "road" in tables:
        for end in ("a", "b"):
            ways = tables["road"][end]
            at = ways.astype(np.int64)
            ends = at + len(town_ids)  # what is no town comes after them all
            ends[at < len(moved)] = moved[at[at < len(moved)]]
            tables["road"][end] = ends.astype(ways.dtype)
    guarded = {str(e.where.cell): e.id for e in things if e.kind is EntityKind.STRONGHOLD
               and e.id in standing}
    tables["stronghold"], held_by = _strongholds((base, *later.values()), guarded, xyz)
    region = _land(base, {node: holder.get(thing, NOBODY) for node, thing in (
        *held_by.items(), *((node, town) for town, node in node_of.items()))},
        set(holder.values()), xyz)

    # The kingdoms' own columns.
    count = len(kingdoms)
    table = _rows_of(past, "kingdom", kingdoms)
    capital = np.full(count, NOBODY, dtype=np.int64)
    for town, kingdom in of[Predicate.CAPITAL_OF].items():
        if kingdom in index and town in node_of:
            capital[index[kingdom]] = node_of[town]
    lords = of[Predicate.OVERLORD]
    lord = np.array([index.get(lords[k], NOBODY) if k in lords else NOBODY for k in kingdoms],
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
        row_at = {node: n for n, node in enumerate(node_of.values())}
        for k in np.flatnonzero(capital >= 0).tolist():
            seat[row_at[int(capital[k])]] = 2 if "empire" in table and table["empire"][k] else 1
        tables["town"]["seat"] = seat
    tables["place"]["kingdom"] = region.astype(np.int32)
    year = present.year // CENTURY_YEARS * CENTURY_YEARS
    return Snapshot(year, {name: Table(columns) for name, columns in tables.items()})


def _identities(snapshot: Snapshot, kind: EntityKind) -> list[Identity]:
    columns = snapshot.table(kind.value).columns
    return [generated_of(kind, int(n)) for n in columns["identity"]] if columns else []


def _land(base: Snapshot, holder: Mapping[int, int], held: Collection[int],
          xyz: NDArray[np.float64]) -> I64:
    """The holder of every node, by the node of each standing town and stronghold with its
    ``holder`` and the kingdoms that hold a town (``held``)."""
    before = np.maximum(base.table("place")["kingdom"].astype(np.int64), NOBODY)
    seats = np.array(list(holder), dtype=np.int64)
    now = np.array(list(holder.values()), dtype=np.int64)
    land = before.copy()
    for k in np.unique(before[before >= 0]).tolist():
        own = before[seats] == k
        if own.any():
            if (now[own] != k).any():
                nodes = np.flatnonzero(before == k)
                _, nearest = KDTree(xyz[seats[own]]).query(xyz[nodes])
                land[nodes] = now[own][nearest]
        elif k not in held:
            land[before == k] = NOBODY
    land[seats] = now
    return land


_MIDDLING = frozenset({"size", "level", "power"})
"""Columns by which things of a table are ranked: how great each is."""


def _rows_of(past: Sequence[Snapshot], table: str, wanted: Sequence[Identity]) -> _Columns:
    """The rows of ``wanted`` things of a table with identities, each from the first of the
    ``past`` snapshots that holds it. One that none holds has a row of nothing, but is as great
    as the middle one of the first snapshot. Columns between the rows of a table (the relations
    of the kingdoms) are left out."""
    columns = past[0].table(table).columns
    held = [found for snapshot in past if (found := snapshot.table(table).columns)]
    place: dict[int, tuple[int, int]] = {}
    for n, found in enumerate(held):
        for row, number in enumerate(found["identity"].tolist()):
            place.setdefault(number, (n, row))
    at = [place.get(key_number(identity)) for identity in wanted]
    out: _Columns = {}
    for name, own in columns.items():
        if name == "code":
            continue
        nothing = NOBODY if own.dtype.kind == "i" else 0
        if name in _MIDDLING and len(own):
            nothing = np.sort(own)[len(own) // 2]
        values = np.full((len(wanted), *own.shape[1:]), nothing, dtype=own.dtype)
        for n, found in enumerate(held):
            here = [(k, where[1]) for k, where in enumerate(at) if where and where[0] == n]
            if here and name in found:
                rows, sources = np.array(here).T
                values[rows] = found[name][sources]
        out[name] = values
    out["identity"] = np.array([key_number(identity) for identity in wanted], np.uint64)
    return out


def _towns(past: Sequence[Snapshot], towns: dict[Identity, Entity], xyz: NDArray[np.float64]
           ) -> tuple[_Columns, I64]:
    """The table of the towns that stand, those of the first snapshot in their order before
    the later ones; and the new row of each of its towns, by which the roads name them: a town
    that is no more comes after all that stand."""
    old = _identities(past[0], EntityKind.TOWN)
    stay = [town for town in old if town in towns]
    wanted = [*stay, *sorted(set(towns) - set(old), key=str)]
    table = _rows_of(past, "town", wanted)
    for n in np.flatnonzero(table["node"] < 0).tolist():  # in no snapshot
        where = towns[wanted[n]].where
        assert where.lon is not None and where.lat is not None
        table["node"][n] = int(np.argmax(xyz @ np.array(Point(where.lon, where.lat).unit())))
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
