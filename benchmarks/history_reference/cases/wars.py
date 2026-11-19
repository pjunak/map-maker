"""The wars stage (LW-B5) fed the prototype's arrays.

Inputs: last century's kingdoms, relations, capitals and faiths of courts, the
strongholds and the towns it had (``people``); this century's town sites (``towns-sites``),
the land disposed to division (``division``), kingdoms and lineage (``kingdoms``); the
wars of other rules as ``wars_common`` lists them.

The boundary also holds the first ``st.*``, ``pull_at`` and ``royal``: the courts' towns
before they are chosen anew, which the towns stage (LW-B4, ``courts.court_towns`` and
``courts.seats_of``) works out; they are not owned. ``flags`` holds the town's
``RESETTLED`` bit of the town sites with the war's ``SACKED`` and ``NOBODYS``; ``sure`` is
empty here (raids fill it). The lists of wars and marches are held against the
boundary's ``wars`` and ``marches``.
"""

from collections.abc import Mapping
from typing import Any

import numpy as np
from numpy.typing import NDArray

from benchmarks.history_reference.cases import towns_common as common
from benchmarks.history_reference.cases import wars_common as wc
from benchmarks.history_reference.dumps import Boundary
from map_maker.history.pipeline import marches, towns

OWNS = frozenset({
    "flags", "yielded", "crusade", "nobody", "chance", "sure", "size_was", "grow", "was_own",
    "now_own",
})


def stage(reads: Mapping[str, Boundary], settings: Mapping[str, str], year: int
          ) -> tuple[marches.Wars, NDArray[np.bool_]]:
    """The wars of the dumped century, and the towns resettled this century."""
    start, people, kingdoms = reads["start"], reads["people"], reads["kingdoms"]
    sites = reads["towns-sites"]
    lon, lat = common.lonlat(start)
    rules = wc.settings_of(settings, people)
    realm = common.realm(people, kingdoms, year, lon, lat)
    nodes = sites["seats"].astype(np.int64)
    town = marches.Towns(
        nodes, wc.town_ids(reads), wc.size_before(people, nodes),
        sites["b.owner"].astype(np.int64), common.sites(sites).freight,
    )
    standing = wc.strongholds(people)
    got = marches.wars(
        year, rules, wc.Draws(), realm, wc.before(people), wc.changes(kingdoms), town,
        people["ever"], wc.others(reads, year, lon, lat, realm.ids_before, realm.ids),
        wc.spots(standing, lon, lat), lon, lat, reads["division"]["prone"],
    )
    return got, sites["was_ruin"]


def run(reads: Mapping[str, Boundary], settings: Mapping[str, str], year: int
        ) -> Mapping[str, NDArray[Any]]:
    got, resettled = stage(reads, settings, year)
    check_lists(got, reads["wars"])
    return arrays(got, resettled)


def check_lists(got: marches.Wars, written: Boundary) -> None:
    """The wars and marches against the lists beside the prototype's ``wars`` boundary:
    every war of last century's kingdoms and every march, of conquests, wars of faith
    and risings (kinds 5 to 8) alike."""
    listed = written.lists()
    theirs: dict[str, list[list[int]]] = listed.get("wars") or {}
    mine: dict[str, list[list[int]]] = {}
    for army in got.armies:
        mine.setdefault(str(army.by), []).append([army.on, int(army.kind)])
    wc.same_list(list(mine.items()), list(theirs.items()), "Wars")
    wc.same_list(
        [[m.by, m.on, m.kind, m.towns.tolist()] for m in got.marched],
        listed.get("marches") or [], "Marches",
    )


def arrays(got: marches.Wars, resettled: NDArray[np.bool_]) -> dict[str, NDArray[Any]]:
    """The wars under the dump's names; ``flags`` holds the town sites' ``RESETTLED``."""
    flags = np.zeros(len(got.sacked), dtype=np.uint8)
    flags[resettled] |= towns.RESETTLED
    flags[got.sacked] |= towns.SACKED
    flags[got.nobody] |= towns.NOBODYS
    return {
        "flags": flags, "yielded": np.array(sorted(got.yielded), dtype=np.int64),
        "crusade": np.array(sorted(got.crusade), dtype=np.int64), "nobody": got.nobody,
        "chance": got.chance, "sure": np.zeros(len(got.sacked), dtype=bool),
        "size_was": got.size_was, "grow": got.grow, "was_own": got.was_own,
        "now_own": got.now_own,
    }
