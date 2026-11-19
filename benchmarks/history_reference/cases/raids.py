"""The raids stage (LW-B5) fed the prototype's arrays.

Inputs: the graph of rule with its barriers and hours of march, the dry land and the
unit vectors (``start``); last century's land, towns and strongholds (``people``); this
century's town sites, kingdoms, borders and final relations with the faith of courts
(``towns-sites``, ``kingdoms``, ``relations``); the court each kingdom brings
(``house-seat``) and each town's people last century (``wars``).

The boundary's ``castles_in`` is the stronghold table as it entered the stage, an input.
``sure`` is the wars' (none) with the raids'. The raids and passes are held against the
boundary's lists.

``python -m benchmarks.history_reference.cases.raids barriers HISTORY YEAR`` works the
barriers out from the prototype's hours of walking, rule and travel and holds them
against the ``start`` boundary.
"""

import sys
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

from benchmarks.history_reference.cases import towns_common as common
from benchmarks.history_reference.cases import wars_common as wc
from benchmarks.history_reference.dumps import Boundary, open_dump
from map_maker.history.pipeline import marches, raids, strongholds
from map_maker.history.pipeline.potential import RuleGraph
from map_maker.terrain.pipeline.planet_mesh import mesh_from_triangles

OWNS = frozenset({
    "cap_town", "worth", "castles.node", "castles.kind", "castles.hours", "castles.built",
    "castles.used", "sites.node", "sites.kind", "sites.hours", "sites.town", "sites.on",
    "sites.state", "taken", "gate", "held", "met", "sure", "ways", "plan", "fell", "prize",
})


def ground(start: Boundary) -> raids.RaidGround:
    barriers = strongholds.Barriers(start["barrier.0"], start["barrier.1"].astype(np.int8),
                                    start["ground.march_h"])
    return raids.RaidGround(
        start["ground.ptr"].astype(np.int64), start["ground.nbr"].astype(np.int64),
        start["ground.src"].astype(np.int64), start["hours.data"], barriers, start["d.land"],
        start["ground.unit"], float(start["ground.radius_km"]),
    )


def neighbours(kingdoms: Boundary, relations: Boundary) -> raids.Neighbours:
    return raids.Neighbours(
        kingdoms["bd.a"].astype(np.int64), kingdoms["bd.b"].astype(np.int64),
        kingdoms["bd.length_km"], relations["rel.pair_code"].astype(np.int8),
        relations["rel.power"], relations["rel.league"].astype(np.int64),
        relations["rel.creed"].astype(np.int64) if "rel.creed" in relations else None,
        relations.get("rel.zeal"),
    )


def stage(reads: Mapping[str, Boundary], settings: Mapping[str, str], year: int
          ) -> tuple[raids.Raided, NDArray[np.int64], NDArray[np.float64]]:
    """The raids of the dumped century, each kingdom's court town and each town's worth."""
    start, people, kingdoms, sites = (
        reads["start"], reads["people"], reads["kingdoms"], reads["towns-sites"])
    lon, lat = common.lonlat(start)
    rules = wc.settings_of(settings, people)
    realm = common.realm(people, kingdoms, year, lon, lat)
    nodes = sites["seats"].astype(np.int64)
    cap_town = raids.capital_towns(
        reads["house-seat"]["before_cap"].astype(np.int64), nodes,
        sites["b.owner"].astype(np.int64), realm.hearts,
    )
    worth = marches.weight(reads["wars"]["size_was"], rules.raids.prize_size)
    got = raids.raids(
        year, rules, wc.Draws(), ground(start), realm, neighbours(kingdoms, reads["relations"]),
        nodes, wc.town_ids(reads), cap_town, worth, wc.strongholds(people),
        people["prev_step.own"].astype(np.int64), lon, lat,
    )
    return got, cap_town, worth


def run(reads: Mapping[str, Boundary], settings: Mapping[str, str], year: int
        ) -> Mapping[str, NDArray[Any]]:
    got, cap_town, worth = stage(reads, settings, year)
    check_lists(got, reads["raids"])
    return arrays(got, cap_town, worth, reads["wars"]["sure"])


def check_lists(got: raids.Raided, written: Boundary) -> None:
    """The raids and passes against the lists beside the prototype's ``raids`` boundary."""
    listed = written.lists()
    wc.same_list(
        [[r.by, r.on, r.turned_back, r.path.tolist()] for r in got.raids],
        listed.get("raids") or [], "Raids",
    )
    wc.same_list(
        [[p.place, p.kind, p.by, p.on, p.a, p.b, p.begin, p.at, list(p.nodes)]
         for p in got.passes],
        listed.get("passes") or [], "Passes",
    )


def arrays(got: raids.Raided, cap_town: NDArray[np.int64], worth: NDArray[np.float64],
           sure: NDArray[np.bool_]) -> dict[str, NDArray[Any]]:
    """The raids under the dump's names; ``sure`` holds the wars' (none) with the raids'."""
    castles, sites = got.strongholds, got.sites
    return {
        "cap_town": cap_town, "worth": worth, "castles.node": castles.node,
        "castles.kind": castles.kind, "castles.hours": castles.hours,
        "castles.built": castles.built, "castles.used": castles.used, "sites.node": sites.node,
        "sites.kind": sites.kind, "sites.hours": sites.hours, "sites.town": sites.town,
        "sites.on": sites.on, "sites.state": sites.state, "taken": got.taken, "gate": got.gate,
        "held": got.held, "met": np.array(got.met, dtype=np.int64),
        "sure": sure | got.taken, "ways": got.ways,
        "plan": np.array(got.plan, dtype=np.float64), "fell": got.fell, "prize": got.prize,
    }


def barriers(history: Path, year: int) -> int:
    """The barriers worked out anew against those of the ``start`` boundary."""
    start = open_dump(history, year).boundary("start")
    with np.load(common.PLANET / "planet.npz", allow_pickle=False) as data:
        mesh = mesh_from_triangles(
            data["xyz"].astype(np.float64), data["triangles"].astype(np.int64), 1.0
        )
        receiver = data["receiver"].astype(np.int64)
    graph = RuleGraph(start["hours.indptr"].astype(np.int64),
                      start["hours.indices"].astype(np.int64), start["hours.data"])
    rules = wc.settings_of(open_dump(history, year).settings(),
                           open_dump(history, year).boundary("people"))
    got = strongholds.barriers(
        mesh.ptr.astype(np.int64), mesh.nbr.astype(np.int64), start["w.walk"], start["w.rule"],
        start["w.travel"], graph, start["d.land"], receiver, start["d.q"], rules,
    )
    found = [
        name for name, a, b in (
            ("barrier.0", got.extra, start["barrier.0"]),
            ("barrier.1", got.kind, start["barrier.1"]),
            ("ground.march_h", got.march_h, start["ground.march_h"]),
        ) if not np.array_equal(a, b)
    ]
    for name in found:
        print(f"{name}: differs")
    print("same" if not found else f"{len(found)} differences")
    return 1 if found else 0


if __name__ == "__main__":
    if sys.argv[1:2] != ["barriers"] or len(sys.argv) != 4:
        raise SystemExit("usage: python -m benchmarks.history_reference.cases.raids "
                         "barriers HISTORY YEAR")
    sys.exit(barriers(Path(sys.argv[2]), int(sys.argv[3])))
