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

The case also holds the wars of the century's risings against the prototype's: every
army the prototype marched on a province that rose or a client that rose (march kinds 5
to 8) is a war of the risings with the same crown, kind and target, and every client
war is one the prototype counted.
"""

from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np
from numpy.typing import NDArray

from benchmarks.history_reference.cases import relations
from benchmarks.history_reference.cases import unions_common as common
from benchmarks.history_reference.dumps import Boundary
from map_maker.history.pipeline import risings, unions
from map_maker.history.pipeline.spans import March

OWNS = frozenset({"union_row.unions", "union_row.broke_up", "union_row.absorbed", "unions.held"})

# The prototype's march kinds of the wars of risings.
KINDS = {
    March.RISING_PUT_DOWN: 5, March.BROKE_AWAY: 6, March.CLIENT_PUT_DOWN: 7,
    March.BROKE_FREE: 8,
}


def check_wars(reads: Mapping[str, Boundary], settings: Mapping[str, str], year: int) -> None:
    """The wars of the risings against the prototype's marches and wars."""
    if "wars" not in reads:
        return  # the prototype's war block did not run this century
    kingdoms, start = reads["kingdoms"], reads["start"]
    unit, _ = common.ground(start)
    lon, lat = common.lonlat(unit)
    hearts = kingdoms["k.seats"].astype(np.int64)
    rules = relations.rules_of(reads, settings)
    provinces = risings.record_provinces(
        year, rules, common.provinces_listed(kingdoms), common.kingdom_ids(hearts, year, lon, lat),
        kingdoms["ln.pred"].astype(np.int64), common.town_spots(reads["towns-sites"], lon, lat),
        unit,
    )
    _, settled = relations.clients(reads, settings, year)
    made = relations.client_rows(reads, settled, year)
    wars = [*provinces.wars, *made.wars]
    mine = {(w.attacker_before, w.defender_before if w.defender_before >= 0
             else w.attacker_before, KINDS[w.march],
             -1 if w.target is None else w.target.node) for w in wars}
    listed: list[Sequence[Any]] = reads["wars"].lists().get("marches") or []
    missing = [(int(m[0]), int(m[1]), int(m[2]), int(m[3][-1])) for m in listed
               if int(m[2]) in KINDS.values()
               and (int(m[0]), int(m[1]), int(m[2]), int(m[3][-1])) not in mine]
    counted: dict[str, list[Sequence[int]]] = reads["wars"].lists().get("wars") or {}
    theirs = {(int(by), int(on), int(kind)) for by, against in counted.items()
              for on, kind in against if int(kind) in (7, 8)}
    ours = {(w.attacker_before, w.defender_before, KINDS[w.march]) for w in made.wars}
    if missing or theirs != ours:
        raise AssertionError(
            f"Wars of risings: marches {missing} have no war; client wars {sorted(ours)}, "
            f"the prototype's {sorted(theirs)}"
        )


def run(reads: Mapping[str, Boundary], settings: Mapping[str, str], year: int
        ) -> Mapping[str, NDArray[Any]]:
    people, kingdoms, start = reads["people"], reads["kingdoms"], reads["start"]
    rules = relations.rules_of(reads, settings)
    unit, radius_km = common.ground(start)
    own = kingdoms["k.own"].astype(np.int64)
    hearts = kingdoms["k.seats"].astype(np.int64)
    merged = common.union_table(kingdoms, people["prev_step.own"].astype(np.int64))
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
    check_wars(reads, settings, year)
    return {
        "union_row.unions": np.array(done.unions.count),
        "union_row.broke_up": np.array(len(done.broke)),
        "union_row.absorbed": np.array(len(done.absorbed)),
        "unions.held": done.held,
    }
