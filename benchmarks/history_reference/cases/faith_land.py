"""Faith in the land (LW-B6) fed the prototype's arrays.

Belief spreads over the century and the seats follow the towns' final sizes. Inputs: the
faith state and creeds after the faith of courts (``faith-court``), the kingdom of every
place (``kingdoms``), the century's towns (``towns-sites``) and their sizes at the end of
the century (``towns-courts``).

The case also works out the wars of faith from the final relations and checks them
against the courts the prototype subjected (``subjected`` of ``house-seat``, kind 3; kind
4, a war of unification, is LW-B7's), and writes the rows of both; the comparison reads
neither. The boundary's ``faith.*`` arrays that the faith of courts made (founding places,
parents, counts, the faiths' numbers) are not owned here.
"""

from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np
from numpy.typing import NDArray

from benchmarks.history_reference.cases import faith_common as common
from benchmarks.history_reference.cases.faith_court import kingdom_ids, town_ids
from benchmarks.history_reference.dumps import Boundary
from map_maker.history.pipeline import faith

OWNS = frozenset({
    "faith.belief", "faith.seat_node", "faith.seat_faith", "faith.seat_since",
    "faith.high_node", "faith.high_faith", "faith.high_since", "moved.took_court",
    "moved.converted", "moved.reached", "moved.won", "moved.changed",
})


def check_subjected(wars: Sequence[faith.HolyWar], seated: Boundary) -> None:
    """The wars of faith against the courts the prototype subjected by arms (its
    ``subjected`` of ``house-seat``, kind 3)."""
    listed = seated["subjected"].reshape(-1, 3)
    expected = {(int(x), int(y)) for x, y, kind in listed.tolist() if kind == 3}
    if any(kind != 3 for kind in listed[:, 2].tolist()):
        raise AssertionError("The dump holds wars of unification, which are LW-B7's.")
    mine = {(w.overlord, w.client) for w in wars}
    if mine != expected:
        raise AssertionError(f"Wars of faith differ: {sorted(mine ^ expected)[:10]}")


def check_wars(reads: Mapping[str, Boundary], ground: faith.FaithGround, creed: NDArray[Any],
               year: int, rules: Any) -> int:
    """The wars of faith against the prototype's courts subjected by arms; their count."""
    kingdoms, relations = reads["kingdoms"], reads["relations"]
    pred = kingdoms["ln.pred"].astype(np.int64)
    wars = faith.holy_wars(rules, relations["rel.lord"].astype(np.int64), pred,
                           reads["people"]["prev_step.lord"].astype(np.int64),
                           creed.astype(np.int64))
    check_subjected(wars, reads["house-seat"])
    hearts = kingdoms["k.seats"].astype(np.int64)
    record = faith.war_record(year, ground, wars, hearts, kingdom_ids(ground, hearts, year), {})
    if len(record.events) != len(wars):
        raise AssertionError("One war_of_faith event per war of faith.")
    return len(wars)


def run(
    reads: Mapping[str, Boundary], settings: Mapping[str, str], year: int
) -> Mapping[str, NDArray[Any]]:
    court, kingdoms, sites = reads["faith-court"], reads["kingdoms"], reads["towns-sites"]
    doc = common.document(reads["people"])
    rules = common.settings_of(doc)
    book = faith.FaithBook.of(common.faiths_of(doc))
    ground = common.ground(reads["start"])
    draws = common.PrototypeDraws(int(doc["defaults"]["seed"]))
    creed = court["creed"].astype(np.int64)
    towns = sites["seats"].astype(np.int64)
    got = faith.faith_land(
        year, rules, book, draws, ground, common.state_of(court, book),
        kingdoms["k.own"].astype(np.int64), creed, towns,
        reads["towns-courts"]["actual"].astype(np.float64),
    )
    record = faith.land_record(year, book, got, towns, town_ids(ground, towns, sites["founded"]))
    if len(record.facts) != len(got.new_high):
        raise AssertionError("One high_seat_of fact per new high seat.")
    if "relations" in reads and "house-seat" in reads:
        check_wars(reads, ground, creed, year, rules)
    return arrays(got, book)


def arrays(got: faith.LandFaiths, book: faith.FaithBook) -> dict[str, NDArray[Any]]:
    """Belief and seats at the end of the century under the dump's names."""
    state = common.state_arrays(got.state, book)
    return {
        **{name: state[name] for name in OWNS if name in state},
        "moved.took_court": np.array(got.took_court), "moved.converted": np.array(got.converted),
        "moved.reached": np.array(got.reached), "moved.won": np.array(got.won),
        "moved.changed": np.array(got.changed),
    }
