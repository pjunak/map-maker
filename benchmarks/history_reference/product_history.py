"""Read a product history build into a ``HistoryView`` (LW-B9c).

A history build (``map-maker history build``) holds one folder per century with the
snapshot at its end and the rows of what happened in it. The build is read one century
at a time and each is dropped before the next. Towns stand on nodes of the planet mesh;
their positions are read, as ``prototype_history`` reads them, from the planet build the
build's resolved scenario names, after checking that it is the build's planet.
"""

from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

from benchmarks.history_reference.history_view import Century, HistoryView
from benchmarks.history_reference.prototype_history import positions
from map_maker.history.adapters.build_files import (
    SCENARIO,
    read_build,
    read_century,
    read_resolved,
)
from map_maker.history.adapters.scenario_files import planet_path, scenario_from_bytes
from map_maker.history.domain.record import EventKind
from map_maker.history.domain.state import Century as BuildCentury
from map_maker.history.domain.state import Column, Snapshot
from map_maker.history.pipeline import faith, people, relations, towns, unions
from map_maker.terrain.adapters.planet_load import verified_build

RAIDS = frozenset({EventKind.RAID, EventKind.RAID_TURNED_BACK})


def read(build: Path) -> HistoryView:
    """The history of the build at ``build`` (its folder or its manifest)."""
    made = read_build(build)
    source = made.path / SCENARIO
    planet = planet_path(scenario_from_bytes(read_resolved(made), str(source)), source)
    folder, manifest = verified_build(planet, ("planet.npz",))
    if manifest["build_sha256"] != made.planet_sha256:
        raise ValueError(f"{planet} is not the planet build the history at {made.path} "
                         "stands on.")
    nodes_by_year: list[NDArray[np.int64]] = []
    rows: list[dict[str, Any]] = []
    for record in made.centuries:
        century = read_century(made, record.year)
        nodes, row = _century(century)
        del century
        nodes_by_year.append(nodes)
        rows.append(row)
    nodes = np.unique(np.concatenate(nodes_by_year))
    centuries = tuple(
        Century(town_place=np.searchsorted(nodes, seats).astype(np.int64), **row)
        for seats, row in zip(nodes_by_year, rows, strict=True)
    )
    radius_km, xyz = positions(folder, nodes)
    return HistoryView(radius_km=radius_km, place_xyz_km=radius_km * xyz, centuries=centuries)


def _column[S: np.generic](snapshot: Snapshot, column: Column[S], fill: float) -> NDArray[S]:
    """The column, or ``fill`` per row of its table when the build has none."""
    if snapshot.has(column):
        return snapshot[column]
    return np.full(snapshot.table(column.table).rows, fill, dtype=column.dtype)


def _century(century: BuildCentury) -> tuple[NDArray[np.int64], dict[str, Any]]:
    """The town nodes of a century and every other field of its ``Century``."""
    snapshot = century.snapshot
    events = century.events
    risen = [e for e in events if e.kind is EventKind.PROVINCE_ROSE]
    sacked = (_column(snapshot, towns.FLAGS, 0) & towns.SACKED) > 0
    return _column(snapshot, towns.NODE, 0).astype(np.int64), {
        "year": snapshot.year,
        "town_people": _column(snapshot, towns.SIZE, 0).astype(np.float64),
        "town_capital": _column(snapshot, towns.SEAT, 0) >= 1,
        "town_plundered": _column(snapshot, towns.PLUNDERED, 0).astype(bool) | sacked,
        "town_kingdom": _column(snapshot, towns.KINGDOM_OF, -1).astype(np.int64),
        "kingdom_people": _column(snapshot, relations.POWER, 0).astype(np.float64),
        "kingdom_crown": _column(snapshot, relations.CROWN, 0).astype(np.int64),
        "kingdom_creed": _column(snapshot, faith.CREED, 0).astype(np.int64),
        "kingdom_league": _column(snapshot, relations.LEAGUE, -1).astype(np.int64),
        "people": float(_column(snapshot, people.PEOPLE, 0).sum()),
        "raids": sum(e.kind in RAIDS for e in events),
        "unions_standing": snapshot.table(unions.UNION_TABLE).rows,
        "unions_broken": sum(e.kind is EventKind.UNION_BROKE for e in events),
        "provinces_risen": len(risen),
        "provinces_freed": sum(any(p.role == "kingdom" for p in e.who) for e in risen),
    }
