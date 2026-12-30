"""The plunder stage (LW-B5) fed the prototype's arrays.

Inputs: the chance of plunder the armies gave, the sacked capitals and each town's
weight and kingdom (``wars``); the towns plundered for certain, those whose stronghold
fell and the prizes, and each kingdom's court town (``raids``); the court each kingdom
brings (``house-seat``), the crowns (``relations``) and the unit vectors (``start``).
The wars that caused each harm are the dump's, so the rows name no cause here.

The rows are held against the arrays once ``charged`` gave them their effects: every town
of last century that the stage plundered has a lasting ``town_damage``, every sacked
capital a blow, and nothing else.
"""

from collections.abc import Iterable, Mapping
from typing import Any

import numpy as np
from numpy.typing import NDArray

from benchmarks.history_reference.cases import towns_common as common
from benchmarks.history_reference.cases import wars_common as wc
from benchmarks.history_reference.dumps import Boundary
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.record import Event
from map_maker.history.pipeline import plunder, raids, towns

OWNS = frozenset({"chance", "sure", "plundered", "why"})


def run(reads: Mapping[str, Boundary], settings: Mapping[str, str], year: int
        ) -> Mapping[str, NDArray[Any]]:
    start, people, kingdoms, sites = (
        reads["start"], reads["people"], reads["kingdoms"], reads["towns-sites"])
    wars, raided = reads["wars"], reads["raids"]
    lon, lat = common.lonlat(start)
    rules = wc.settings_of(settings, people)
    realm = common.realm(people, kingdoms, year, lon, lat)
    nodes = sites["seats"].astype(np.int64)
    count = len(nodes)
    none: tuple[None, ...] = (None,) * count
    sacked = (wars["flags"] & towns.SACKED) > 0
    struck = plunder.Struck(
        wars["chance"], none, sacked, none, raided["sure"], raided["fell"], raided["prize"],
        ((),) * count,
    )
    court = raids.court_towns(reads["house-seat"]["before_cap"].astype(np.int64), nodes)
    peace = plunder.Peace(
        wars["now_own"].astype(np.int64), wars["grow"],
        reads["relations"]["rel.crown"].astype(np.int64), court,
        raided["cap_town"].astype(np.int64),
    )
    ids = wc.town_ids(reads)
    old = np.isin(nodes, people["prev.seats"])
    got = plunder.plunder(
        year, rules, wc.Draws(), nodes, ids, old, struck, peace, realm.ids, (),
        start["ground.unit"], float(start["ground.radius_km"]), lon, lat,
    )
    shock = towns.scar_shock(rules, wc.Draws(), nodes, year)
    check_lever(got, plunder.charged(got.events, got.acts, ids, shock, rules.wars.sack), ids,
                old, sacked)
    return arrays(got)


def check_lever(got: plunder.Plundered, charged: Iterable[Event], ids: tuple[Identity, ...],
                old: NDArray[np.bool_], sacked: NDArray[np.bool_]) -> None:
    """In the rows as ``charged``, every town of last century that the stage plundered has a
    lasting ``town_damage``, every sacked capital a blow, and nothing else."""
    hurt, robbed = plunder.damage(charged, ids)
    wc.same_list(np.flatnonzero(robbed).tolist(), np.flatnonzero(got.plundered & old).tolist(),
                 "Towns plundered through the lever")
    wc.same_list(np.flatnonzero(hurt).tolist(), np.flatnonzero(sacked & old).tolist(),
                 "Capitals sacked through the lever")


def arrays(got: plunder.Plundered) -> dict[str, NDArray[Any]]:
    """The plunder under the dump's names."""
    return {"chance": got.chance, "sure": got.sure, "plundered": got.plundered, "why": got.why}
