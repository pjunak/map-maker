"""The end of a century's unions (LW-B7) against the prototype's ``unions`` boundary.

Inputs: the unions after the merge (``kingdoms``: each union's place, year and kingdom
of the century), how long each kingdom of the century before was held and its crown
(``people``), the kingdoms with their lineage (``kingdoms``), the houses that fell
(``houses``), the final crowns (``relations``) and the land disposed to division.

The stage owns the counts of its log row and how long each kingdom has been held. The
unions it carries, with each union's land, are a list the comparison does not read: the
case checks them against the prototype's ``unions.live`` and ``unions.live_land.*``.
``union_row.wars`` counts kingdoms taken into unions by arms, which only unions set by
hand do (LW-E1); ``unions.crown`` is the relations' crown, which the product keeps there.

The wars of the century's risings are marched by the wars stage; the century comparison
holds the marches of kinds 5 to 8 against the prototype's.
"""

from collections.abc import Mapping
from typing import Any

import numpy as np
from numpy.typing import NDArray

from benchmarks.history_reference.cases import relations
from benchmarks.history_reference.cases import unions_common as common
from benchmarks.history_reference.dumps import Boundary
from map_maker.history.pipeline import unions

OWNS = frozenset({"union_row.unions", "union_row.broke_up", "union_row.absorbed", "unions.held"})


def run(reads: Mapping[str, Boundary], settings: Mapping[str, str], year: int
        ) -> Mapping[str, NDArray[Any]]:
    people, kingdoms, start = reads["people"], reads["kingdoms"], reads["start"]
    rules = relations.rules_of(reads, settings)
    unit, radius_km = common.ground(start)
    own = kingdoms["k.own"].astype(np.int64)
    hearts = kingdoms["k.seats"].astype(np.int64)
    merged = common.union_table(kingdoms, people["prev_step.own"].astype(np.int64), year - 100)
    held_before = people["unions.held"]
    done = unions.after(
        year, rules, common.PrototypeDraws(), merged, own, hearts,
        reads["relations"]["rel.crown"].astype(np.int64),
        reads["houses"]["house_falls"].astype(np.int64),
        pred=kingdoms["ln.pred"].astype(np.int64),
        held_before=held_before.astype(np.int32) if len(held_before) else None,
        crown_before=people["unions.crown"].astype(np.int64),
        disposed=reads["division"]["prone"].astype(bool), unit=unit, radius_km=radius_km,
    )
    if "unions" in reads:
        found = common.check_unions("unions", done.unions, own, reads["unions"])
        if found:
            raise AssertionError("; ".join(found))
    lon, lat = common.lonlat(unit)
    unions.record_after(year, merged, done, common.kingdom_ids(hearts, year, lon, lat), hearts,
                        unit)  # the rows are written without fault
    return arrays(done)


def arrays(done: unions.After) -> dict[str, NDArray[Any]]:
    """The end of the century's unions under the dump's names."""
    return {
        "union_row.unions": np.array(done.unions.count),
        "union_row.broke_up": np.array(len(done.broke)),
        "union_row.absorbed": np.array(len(done.absorbed)),
        "unions.held": done.held,
    }
