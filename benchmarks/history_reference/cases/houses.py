"""The houses stage (LW-B4) fed the prototype's arrays.

The stage brings each kingdom's court into the century (``before_cap``, ``old_seats``),
works out the hours from every place to a border (``deep``, from the plain hours of
rule in ``start``) and rules the houses. The prototype numbers houses by their place in
one growing list; the case rebuilds those numbers from the stage's houses and checks
every house's heart, years and number against the prototype's list in the stage's own
boundary, which the comparison does not read. It takes nothing else from that boundary.
"""

from collections.abc import Mapping
from typing import Any

import numpy as np
from numpy.typing import NDArray

from benchmarks.history_reference.cases import towns_common as common
from benchmarks.history_reference.dumps import Boundary
from map_maker.history.domain.settings import Settings
from map_maker.history.pipeline import houses

OWNS = frozenset({"before_cap", "old_seats", "deep", "house", "house_falls"})


def run(
    reads: Mapping[str, Boundary], settings: Mapping[str, str], year: int
) -> Mapping[str, NDArray[Any]]:
    common.settings_check(settings)
    people, kingdoms, start = reads["people"], reads["kingdoms"], reads["start"]
    lon, lat = common.lonlat(start)
    realm = common.realm(people, kingdoms, year, lon, lat)
    before = common.house_table(people)
    got = houses.rule_houses(
        year, Settings(), common.PrototypeDraws(), realm, common.rule_graph(start), before,
        people["cap_node"].astype(np.int64), reads["towns-sites"]["seats"].astype(np.int64),
        common.town_table(people), lon, lat,
    )
    written = reads["houses"].lists().get("houses") if "houses" in reads else None
    return arrays(got, realm.pred, before, people.lists().get("houses") or [], written)


def arrays(got: houses.Houses, pred: NDArray[np.int64], before: houses.HouseTable | None,
           listed: list[dict[str, Any]], expected: list[dict[str, int]] | None
           ) -> dict[str, NDArray[Any]]:
    """The houses under the dump's names. The prototype numbers houses by their place in
    one growing list (``listed``, as the century received it, whose numbers the houses
    of ``before`` carry as identities); every house's heart, years and number are held
    against the list it wrote (``expected``) when it is given."""
    hid = np.zeros(len(pred), dtype=np.int64)
    following = len(listed)
    for y in range(len(pred)):
        x = int(pred[y])
        if x >= 0 and before is not None:
            hid[y] = int(before.identity[x])
        else:
            hid[y], following = following, following + 1
        for _ in range(int(got.fell[y])):
            hid[y], following = following, following + 1
    if expected is not None:
        table = got.table
        keys = ("heart", "since", "falls", "number")
        wrong: list[int] = []
        for y, h in enumerate(hid.tolist()):
            mine = (
                int(table.heart[y]), int(table.since[y]), int(table.falls[y]), int(table.number[y])
            )
            if h >= len(expected) or tuple(int(expected[h][key]) for key in keys) != mine:
                wrong.append(y)
        if wrong or following != len(expected):
            raise AssertionError(f"Houses differ from the prototype's list: kingdoms {wrong[:10]}")
    return {
        "before_cap": got.court, "old_seats": np.array(got.old_seats), "deep": got.deep,
        "house": hid, "house_falls": got.fell,
    }
