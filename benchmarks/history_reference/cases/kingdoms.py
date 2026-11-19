# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false
# pyright: reportUnknownArgumentType=false
"""The kingdoms stage (LW-B2) fed the prototype's arrays.

The case builds what the stage reads from the dump: the plain hours of rule (``start``),
the kingdom hours with the frontiers of faith counted in (``border_h`` where the belief
of the century before differs), the century's people, the fewest people and the land
disposed to division, and the kingdom seats' candidates, the market sites placed from the
people alone. Those come from LW-B4's market rule on the planet's mesh, which the dump
does not hold, so the case reads the mesh from the reference planet build.

The potentials are solved here as the product does, from nothing (``CLOSE``). The
prototype read them from a cache that ``t1_steps.py`` made on 2026-11-11, before
``planet_mesh.py`` changed (commit 5771c41), while the dump's hours are those of the
current mesh: in the year 300 the cached potentials lie a median 0.5 % (at most 12 %)
from a tight solve of the dump's own hours and people, and the product's within 3e-5.
Seats ranked by the one or the other may differ; given the prototype's potentials the
stage repeats the dump exactly (LW-B2 commit).

Unions are LW-B7's: the dump's kingdoms come after a merge, which changes ``k.own``,
``k.seats``, ``step.own``, ``step.hearts``, ``step.n``, ``n`` and, through them,
``step.fell``, ``lawless`` and ``ln.*``; ``k.u_p``, ``k.u_k``, ``k.dist`` and ``k.kept``
come before it. Until LW-B7 is ported the case stands in for the merge with what that
stage made, from the stage's own boundary: each union's land (``unions.live_land.*``),
its place (``unions.live``) and the provinces that rose and won (``unions.risings``),
merged as ``unions.Unions.merge`` does without pins. The borders and plain relations of
the boundary (``bd.*``, ``rel.*`` and the relations in ``step.*``) are LW-B3's.
"""

from collections.abc import Mapping
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

from benchmarks.history_reference.dumps import Boundary
from map_maker.history.domain.settings import Kingdoms
from map_maker.history.pipeline import falls, kingdoms, lineage, potential
from map_maker.history.pipeline.lineage import Merged
from map_maker.history.pipeline.markets import TradeGround, market_sites
from map_maker.history.pipeline.potential import RuleGraph

OWNS = frozenset({
    "k.own", "k.seats", "k.kept", "k.u_p", "k.u_k", "k.dist",
    "step.own", "step.hearts", "step.n", "step.fell",
    "ln.pred", "ln.succ", "ln.parent", "ln.kept", "lawless", "n",
})
CLOSE = frozenset({"k.u_p", "k.u_k"})

# The world the shared dump was made on; the harness runs from the repository root.
PLANET = Path("artifacts") / "aethelara" / "planet-3200k-v32"


def mesh_links() -> tuple[NDArray[np.int64], NDArray[np.int64]]:
    """The neighbours of the reference planet's mesh in the order ``mesh_from_triangles``
    gives them (each place's neighbours sorted), without the rest of the mesh."""
    with np.load(PLANET / "planet.npz", allow_pickle=False) as data:
        size = len(data["xyz"])
        triangles = data["triangles"].astype(np.int64)
    a, b, c = triangles[:, 0], triangles[:, 1], triangles[:, 2]
    keys = np.unique(np.concatenate((a * size + b, b * size + c, c * size + a,
                                     b * size + a, c * size + b, a * size + c)))
    ptr = np.zeros(size + 1, dtype=np.int64)
    ptr[1:] = np.cumsum(np.bincount(keys // size, minlength=size))
    return ptr, (keys % size).astype(np.int64)


def settings_of(given: Mapping[str, str]) -> Kingdoms:
    """The prototype's seat settings; its other numbers are the product's defaults."""
    return replace(
        Kingdoms(),
        seat_dense=float(given["SEAT_DENSE"]), seat_u0=float(given["SEAT_U0"]),
        seat_min=float(given["SEAT_MIN"]), seat_need=float(given["SEAT_NEED"]),
    )


def candidates(start: Boundary, people: NDArray[np.float64]) -> NDArray[np.int64]:
    ptr, nbr = mesh_links()
    walk = start["w.walk"].astype(np.float64)
    if len(walk) != len(nbr):
        raise ValueError("The planet's mesh is not the one the dump was made on.")
    size = len(ptr) - 1
    nothing = np.zeros(size, dtype=bool)
    ground = TradeGround(
        ptr, nbr, walk, walk, start["w.ok"].astype(bool), start["w.bonus"].astype(np.float64),
        nothing, nothing, np.zeros(size), np.zeros(size),
    )
    return market_sites(ground, people, np.zeros(0, dtype=np.int64))[1]


def merge(
    done: Boundary, own: NDArray[np.int64], hearts: NDArray[np.int64],
    people: NDArray[np.float64], old: NDArray[np.int64],
) -> tuple[NDArray[np.int64], NDArray[np.int64], Merged | None]:
    """The stand-in for LW-B7's merge: every settled kingdom whose heart lies in a
    union's land (and the one at its place) is made one with its head, unless it rose
    and won; the head is the kingdom at the union's place, else the most populous."""
    found = done.lists()
    live = found.get("unions.live") or []
    if not live:
        return own, hearts, None
    risen = {int(r["seat"]) for r in found.get("unions.risings") or [] if r["won"]}
    count = len(hearts)
    ruled = own >= 0
    power = np.bincount(own[ruled], weights=people[ruled], minlength=count)
    into = np.arange(count)
    taken = np.zeros(count, dtype=bool)
    heads: list[tuple[int, int]] = []
    for i, union in enumerate(live):
        inside = np.array(done[f"unions.live_land.{i}"][hearts], dtype=bool)
        place = int(union["place"])
        head = int(own[place])
        if head >= 0:
            inside[head] = True
        members = np.flatnonzero(inside & ~taken)
        if len(members) == 0:
            continue
        if head < 0 or taken[head]:
            head = int(members[np.argmax(power[members])])
        gone = [y for y in members.tolist() if y != head and int(hearts[y]) in risen]
        taken[gone] = True
        members = members[~np.isin(members, gone)]
        into[members] = head
        taken[members] = True
        heads.append((head, place))
    if not heads:
        return own, hearts, None
    keep = np.flatnonzero(into == np.arange(count))
    index = np.full(count, -1, dtype=np.int64)
    index[keep] = np.arange(len(keep))
    relabel = index[into]
    merged = np.where(ruled, relabel[np.maximum(own, 0)], -1)
    union = Merged(
        np.array([index[h] for h, _ in heads], dtype=np.int64),
        np.array([old[p] for _, p in heads], dtype=np.int64),
        np.zeros(len(heads), dtype=bool),
    )
    return merged, hearts[keep], union


def run(reads: Mapping[str, Boundary], settings: Mapping[str, str], year: int) -> dict[str, Any]:
    start, entered, division = reads["start"], reads["people"], reads["division"]
    rules = settings_of(settings)
    plain = RuleGraph(
        start["hours.indptr"].astype(np.int64), start["hours.indices"].astype(np.int64),
        start["hours.data"].astype(np.float64),
    )
    belief = entered["faith.belief"]
    border_h = float(entered.lists()["faith.doc"]["defaults"]["border_h"])
    a, b = belief[plain.sources()], belief[plain.nbr]
    frontier = (a != b) & (a > 0) & (b > 0)
    ruled = plain.with_hours(plain.hours + np.where(frontier, border_h, 0.0))

    people = entered["people"].astype(np.float64)
    before = entered["before_people"].astype(np.float64)
    low = division["low"].astype(np.float64)
    found = potential.potentials(plain, people, start["w.area"].astype(np.float64), rules)
    settled = kingdoms.settle(
        ruled, people, candidates(start, people), start["w.bonus"].astype(np.float64), found,
        division["prone"].astype(bool), rules,
    )
    old = entered["prev_step.own"].astype(np.int64)
    old_count = int(entered["prev_step.n"])
    own, hearts, union = merge(reads["kingdoms"], settled.own, settled.hearts, people, old)
    count = len(hearts)
    fallen = falls.fall(old, old_count, own, count, settled.dist, people, before, low, rules,
                        merged=union)
    ruined = entered["ever"].astype(bool) & (old < 0)
    link = lineage.link(old, old_count, fallen.own, count, people, before, fell=fallen.fell,
                        ruined=ruined, merged=union)
    return {
        "k.own": fallen.own, "k.seats": hearts, "k.kept": np.array(0),
        "k.u_p": found.near, "k.u_k": found.wide, "k.dist": settled.dist,
        "step.own": fallen.own, "step.hearts": hearts, "step.n": np.array(count),
        "step.fell": fallen.fell, "n": np.array(count), "lawless": fallen.lawless,
        "ln.pred": link.pred, "ln.succ": link.succ, "ln.parent": link.parent,
        "ln.kept": np.array(link.kept),
    }
