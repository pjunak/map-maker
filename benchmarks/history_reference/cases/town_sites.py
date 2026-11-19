"""The town sites stage (LW-B4) fed the prototype's arrays.

The stage reads last century's towns and deserted sites, the century's people, and the
trade ground: the planet's mesh (read from the reference planet build, which the dump
does not hold) with the prototype's walk and freight hours, habitable land and site
bonus from ``start``.

``OWNS`` leaves out what the prototype's base only copies from the ground and the people
(``b.xyz``, ``b.lon``, ``b.lat``, ``b.coast``, ``b.q``, ``b.bonus``, ``b.arrived``,
``b.k``, ``b.people``, ``b.seeds``, ``b.radius_m``, ``b.total``). The prototype's log of
lost towns (``lost_rows``, ``last_row_*``) is rebuilt from the stage's sites; its rows
are the ``abandoned`` and ``resettled`` events, which are counted against it.
"""

from collections.abc import Mapping
from typing import Any

import numpy as np
from numpy.typing import NDArray

from benchmarks.history_reference.cases import towns_common as common
from benchmarks.history_reference.dumps import Boundary
from map_maker.history.domain.record import EventKind
from map_maker.history.pipeline import towns

OWNS = frozenset({
    "kept", "new", "held", "back", "resettled", "back_founded", "back_peak", "was_ruin",
    "carried_peak", "seats", "founded", "ruins", "ruin_founded", "ruin_peak", "lost_rows",
    "last_row_node", "last_row_row", "b.seats", "b.served", "b.served_all", "b.ptr", "b.nbr",
    "b.hours", "b.a", "b.b", "b.u", "b.v", "b.link_hours", "b.kind", "b.roadsteads", "b.size",
    "b.port", "b.entry_link", "b.land_prev", "b.sea_prev", "b.owner",
})


def run(
    reads: Mapping[str, Boundary], settings: Mapping[str, str], year: int
) -> Mapping[str, NDArray[Any]]:
    people, start = reads["people"], reads["start"]
    sites = towns.place_sites(year, people["people"], common.trade_ground(start),
                              common.town_table(people), common.deserted(people))
    return arrays(sites, people, year)


def arrays(sites: towns.Sites, people: Boundary, year: int) -> dict[str, NDArray[Any]]:
    """The town sites under the dump's names, with the prototype's log of lost towns
    rebuilt from the one the century received (``people``); the rows are counted
    against the sites."""
    before = common.town_table(people)
    deserted = common.deserted(people)
    count = {kind: sum(1 for e in sites.events if e.kind == kind) for kind in EventKind}
    made = (count[EventKind.ABANDONED], count[EventKind.RESETTLED], count[EventKind.FOUNDED])
    if made != (int((~sites.held).sum()), int(sites.taken_again.sum()), len(sites.new)):
        raise AssertionError(f"The town rows {made} do not match the sites.")
    lost: list[list[float]] = [list(row) for row in people["lost_rows"].tolist()]
    last = dict(zip(people["last_row_node"].tolist(), people["last_row_row"].tolist(), strict=True))
    for node in deserted.node[sites.taken_again].tolist():
        lost[last[node]][5] = year
    for i in np.flatnonzero(~sites.held).tolist():
        last[int(before.node[i])] = len(lost)
        lost.append([
            float(before.node[i]), float(before.founded[i]), year, float(before.size[i]),
            float(before.peak[i]), 0.0,
        ])
    f, m = sites.freight, sites.markets
    back = sites.taken_again
    return {
        "kept": sites.kept, "new": sites.new, "held": sites.held, "back": back,
        "resettled": np.array(int(back.sum())),
        "back_founded": deserted.founded[back].astype(np.float64), "back_peak": deserted.peak[back],
        "was_ruin": sites.resettled, "carried_peak": sites.deserted_peak, "seats": sites.node,
        "founded": sites.founded.astype(np.float64), "ruins": sites.deserted.node,
        "ruin_founded": sites.deserted.founded.astype(np.float64),
        "ruin_peak": sites.deserted.peak,
        "lost_rows": np.array(lost, dtype=np.float64).reshape(-1, 6),
        "last_row_node": np.array(list(last), dtype=np.int64),
        "last_row_row": np.array(list(last.values()), dtype=np.int64),
        "b.seats": sites.node, "b.served": m.served, "b.served_all": m.served_all,
        "b.ptr": f.ptr, "b.nbr": f.nbr, "b.hours": f.hours, "b.a": f.a, "b.b": f.b, "b.u": f.u,
        "b.v": f.v, "b.link_hours": f.link_hours, "b.kind": f.kind, "b.roadsteads": f.roadsteads,
        "b.size": np.array(f.size), "b.port": f.port, "b.entry_link": f.entry_link,
        "b.land_prev": f.land_prev, "b.sea_prev": f.sea_prev, "b.owner": m.owner,
    }
