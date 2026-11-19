"""The house seat stage (LW-B4) fed the prototype's arrays.

A house that took the throne in the century may move the court, among this century's
towns (``towns-sites``). ``subjected`` (courts subjected by arms) lies in the same
boundary and belongs to the wars of faith and unification.
"""

from collections.abc import Mapping
from typing import Any

import numpy as np
from numpy.typing import NDArray

from benchmarks.history_reference.cases import towns_common as common
from benchmarks.history_reference.dumps import Boundary
from map_maker.history.domain.settings import Settings
from map_maker.history.pipeline import houses

OWNS = frozenset({"before_cap", "house_moved"})


def run(
    reads: Mapping[str, Boundary], settings: Mapping[str, str], year: int
) -> Mapping[str, NDArray[Any]]:
    common.settings_check(settings)
    people, kingdoms, ruled = reads["people"], reads["kingdoms"], reads["houses"]
    town_nodes = reads["towns-sites"]["seats"].astype(np.int64)
    size = len(kingdoms["k.own"])
    zero = np.zeros(size)
    realm = common.realm(people, kingdoms, year, zero, zero)
    n = realm.count
    empty = np.zeros(n, dtype=np.int32)
    state = houses.Houses(
        ruled["before_cap"].astype(np.int64), int(ruled["old_seats"]), ruled["deep"],
        houses.HouseTable(np.zeros(n, np.uint64), np.zeros(n, np.int64), empty, empty, empty),
        ruled["house_falls"].astype(np.int64), np.zeros(len(realm.succ), bool), (None,) * n,
        (), (), {},
    )
    seated = houses.house_seat(
        year, Settings(), common.PrototypeDraws(), realm, state, town_nodes,
        common.town_table(people),
    )
    return arrays(seated)


def arrays(seated: houses.HouseSeat) -> dict[str, NDArray[Any]]:
    """The courts after new houses chose their seats, under the dump's names."""
    return {"before_cap": seated.court, "house_moved": seated.moved}
