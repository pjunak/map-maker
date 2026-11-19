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

Unions merge the settled kingdoms (LW-B7, ``unions.merge``), which changes ``k.own``,
``k.seats``, ``step.own``, ``step.hearts``, ``step.n``, ``n`` and, through them,
``step.fell``, ``lawless`` and ``ln.*``; ``k.u_p``, ``k.u_k``, ``k.dist`` and ``k.kept``
come before it. The merge reads the unions the century received (``people``: each
union's place, year, kingdom and land) and the courts of the century before. The
borders and plain relations of the boundary (``bd.*``, ``rel.*`` and the relations in
``step.*``) are LW-B3's.

``python -m benchmarks.history_reference.cases.kingdoms HISTORY YEAR`` runs the stage
with the prototype's potentials (its own ``k.u_p`` and ``k.u_k``, in place of the stale
cache) and holds the merge's lists against the prototype's too: the unions with their
kingdom of the century, the heads, founders and wars of ``step.union_*`` and the
provinces that rose with their land.
"""

import sys
from collections.abc import Mapping
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

from benchmarks.history_reference.cases import unions_common as common
from benchmarks.history_reference.compare import compare_stage
from benchmarks.history_reference.dumps import Boundary
from map_maker.history.domain.settings import Kingdoms
from map_maker.history.pipeline import falls, kingdoms, lineage, potential, unions
from map_maker.history.pipeline.markets import TradeGround, market_sites
from map_maker.history.pipeline.potential import Potentials, RuleGraph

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


@dataclass(frozen=True, eq=False)
class Stage:
    """What the stage made: its owned arrays and the merge."""

    arrays: dict[str, Any]
    merger: unions.Merger


def stage(reads: Mapping[str, Boundary], settings: Mapping[str, str], year: int,
          prototype_potentials: bool = False) -> Stage:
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
    if prototype_potentials:  # owned arrays: only the diagnostic of ``main`` reads them
        made = reads["kingdoms"]
        found = Potentials(made["k.u_p"].astype(np.float64), made["k.u_k"].astype(np.float64))
    else:
        found = potential.potentials(plain, people, start["w.area"].astype(np.float64), rules)
    settled = kingdoms.settle(
        ruled, people, candidates(start, people), start["w.bonus"].astype(np.float64), found,
        division["prone"].astype(bool), rules,
    )
    old = entered["prev_step.own"].astype(np.int64)
    old_count = int(entered["prev_step.n"])
    unit, radius_km = common.ground(start)
    merger = unions.merge(
        year, common.settings_of(settings), common.PrototypeDraws(),
        common.union_table(entered, old, year - 100), settled.own, settled.hearts, people,
        previous_own=old if old_count else None,
        courts_before=entered["cap_node"].astype(np.int64), unit=unit, radius_km=radius_km,
    )
    count = len(merger.hearts)
    fallen = falls.fall(old, old_count, merger.own, count, settled.dist, people, before, low,
                        rules, merged=merger.merged)
    ruined = entered["ever"].astype(bool) & (old < 0)
    link = lineage.link(old, old_count, fallen.own, count, people, before, fell=fallen.fell,
                        ruined=ruined, merged=merger.merged)
    return Stage(arrays(found, settled, merger, fallen, link), merger)


def arrays(found: Potentials, settled: kingdoms.Settled, merger: unions.Merger,
           fallen: falls.Fallen, link: lineage.Link) -> dict[str, Any]:
    """The kingdoms of a century under the dump's names."""
    count = len(merger.hearts)
    return {
        "k.own": fallen.own, "k.seats": merger.hearts, "k.kept": np.array(0),
        "k.u_p": found.near, "k.u_k": found.wide, "k.dist": settled.dist,
        "step.own": fallen.own, "step.hearts": merger.hearts, "step.n": np.array(count),
        "step.fell": fallen.fell, "n": np.array(count), "lawless": fallen.lawless,
        "ln.pred": link.pred, "ln.succ": link.succ, "ln.parent": link.parent,
        "ln.kept": np.array(link.kept),
    }


def run(reads: Mapping[str, Boundary], settings: Mapping[str, str], year: int) -> dict[str, Any]:
    return stage(reads, settings, year).arrays


def merge_differences(merger: unions.Merger, made: Boundary, previous_own: Any) -> list[str]:
    """How the merge differs from the prototype's lists at its ``kingdoms`` boundary,
    where each union still holds the land of the century before (``previous_own``)."""
    found = common.check_unions("kingdoms", merger.unions, previous_own, made)
    found += common.check_provinces(merger.provinces, made)
    merged = merger.merged
    for key, mine in (
        ("step.union_head", None if merged is None else merged.heads),
        ("step.union_from", None if merged is None else merged.founders),
        ("step.union_war", None if merged is None else merged.by_arms),
    ):
        theirs = made.get(key)
        same = (mine is None and theirs is None) or (
            mine is not None and theirs is not None and np.array_equal(mine, theirs))
        if not same:
            found.append(f"{key}: {mine} against {theirs}")
    return found


def main(arguments: list[str]) -> int:
    """The stage with the prototype's potentials, and the merge's lists."""
    history, year = Path(arguments[0]), int(arguments[1])
    notes: list[str] = []

    def with_their_potentials(reads: Mapping[str, Boundary], settings: Mapping[str, str],
                              year: int) -> dict[str, Any]:
        done = stage(reads, settings, year, prototype_potentials=True)
        notes.extend(merge_differences(done.merger, reads["kingdoms"],
                                       reads["people"]["prev_step.own"].astype(np.int64)))
        return done.arrays

    # A run handed in directly is held against every array of the boundary: keep ours.
    found = [d for d in compare_stage("kingdoms", history, year, run=with_their_potentials)
             if d.name in OWNS]
    for difference in found:
        print(f"{difference.name}: {difference.what}")
    for note in notes:
        print(note)
    count = len(found) + len(notes)
    print("same" if not count else f"{count} differences")
    return 1 if count else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
