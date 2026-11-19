# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false
# pyright: reportUnknownArgumentType=false
"""What the cases of LW-B6's stages (faith at court, faith in the land) build from a dump.

The prototype draws faith's chances with ``faith.hash01`` under the seed of its faith
document (20261114) and a number per rule; ``PrototypeDraws`` gives the product rules the
same numbers under their salts, except the lot of the town a faith with no place is
founded in, which the product keys by the faith's identity (every faith of the reference
scenario has its place). The faiths of the prototype's document become a
scenario's faiths in their order, so faith number ``k`` is the prototype's faith ``k``;
their identities are made up (``faith-nK``) and name only the participants of rows.
"""

import math
from collections.abc import Mapping
from typing import Any

import numpy as np
from numpy.typing import NDArray

from benchmarks.history_reference.dumps import Boundary
from map_maker.history.domain.chance import Salt
from map_maker.history.domain.ids import Identity, authored
from map_maker.history.domain.scenario import FaithEntry
from map_maker.history.domain.selectors import Point
from map_maker.history.domain.settings import Settings, SettingValue
from map_maker.history.pipeline import faith
from map_maker.history.pipeline.potential import RuleGraph

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]

# The prototype's number of each rule's draws.
SALTS = {
    faith.ZEAL.name: 2, faith.MISSION.name: 3, faith.CONVERT.name: 4, faith.PLACE_DRAW.name: 5,
    faith.ADOPT.name: 6, faith.LORD.name: 7, faith.SPLIT.name: 8,
}
# The numbers of the prototype's faith document the stages read, by setting.
_DEFAULTS = {
    "adopt": "FAITH_ADOPT", "court_turns": "FAITH_COURT_TURNS", "far_h": "FAITH_FAR_H",
    "holy": "FAITH_HOLY", "border_h": "FAITH_BORDER_H", "seat_km": "FAITH_SEAT_KM",
    "high_km": "FAITH_HIGH_KM", "seat_people": "FAITH_SEAT_PEOPLE",
}


def hash01(keys: I64, year: int, salt: int, seed: int) -> F64:
    """The prototype's number in [0, 1) fixed by a key, a year and a salt."""
    x = keys.astype(np.uint64) * np.uint64(0x9E3779B97F4A7C15) + np.uint64(
        (year * 1000003 + salt * 7919 + seed) & 0xFFFFFFFF
    )
    x ^= x >> np.uint64(30)
    x *= np.uint64(0xBF58476D1CE4E5B9)
    x ^= x >> np.uint64(27)
    x *= np.uint64(0x94D049BB133111EB)
    x ^= x >> np.uint64(31)
    return (x >> np.uint64(11)).astype(np.float64) / float(1 << 53)


class PrototypeDraws:
    """The prototype's faith draws (``faith.hash01`` and its Gumbel lot)."""

    def __init__(self, seed: int) -> None:
        self.seed = seed

    def uniform(self, keys: I64, year: int, salt: Salt) -> F64:
        return hash01(keys, year, SALTS[salt.name], self.seed)

    def normal(self, keys: I64, year: int, salt: Salt) -> F64:
        raise NotImplementedError("Faith draws no normal number.")

    def gumbel(self, keys: I64, year: int, salt: Salt) -> F64:
        u = np.clip(hash01(keys, year, SALTS[salt.name], self.seed), 1e-12, 1 - 1e-12)
        return -np.log(-np.log(u))


def document(people: Boundary) -> dict[str, Any]:
    doc: dict[str, Any] = people.lists()["faith.doc"]
    return doc


def faith_id(number: int) -> Identity:
    return authored("faith", f"n{number}")


def faiths_of(doc: Mapping[str, Any]) -> tuple[FaithEntry, ...]:
    """The faiths of the prototype's document as a scenario's, in the order of their
    numbers; places and integer parents as given ("auto" for a schism of the place)."""
    listed: list[dict[str, Any]] = list(doc["faiths"])
    if [int(f["id"]) for f in listed] != list(range(1, len(listed) + 1)):
        raise ValueError("The prototype's faiths are not numbered 1, 2, ...")
    out: list[FaithEntry] = []
    for f in listed:
        parent = f.get("parent")
        place = f.get("place")
        out.append(FaithEntry(
            faith_id(int(f["id"])), int(f["founded"]),
            None if place is None else Point(float(place["lon"]), float(place["lat"])),
            faith_id(int(parent)) if isinstance(parent, int) else None,
            zeal=float(f["zeal"]), mission_h=float(f["mission_h"]), convert=float(f["convert"]),
            young=int(f["young"]), rival_mission=float(f["rival_mission"]),
            lord_turns=float(f["lord_turns"]), found_h=float(f["found_h"]),
            schism_h=float(f["schism_h"]), schism_share=float(f["schism_share"]),
            schism=parent is not None,
        ))
    return tuple(out)


def settings_of(doc: Mapping[str, Any]) -> Settings:
    """The product's settings with the faith numbers of the prototype's document."""
    given: Mapping[str, Any] = doc["defaults"]
    values: dict[str, SettingValue] = {name: float(given[key]) for key, name in _DEFAULTS.items()}
    return Settings().with_values(values)


def ground(start: Boundary) -> faith.FaithGround:
    graph = RuleGraph(start["hours.indptr"].astype(np.int64),
                      start["hours.indices"].astype(np.int64), start["hours.data"])
    return faith.FaithGround(graph, start["ground.unit"], float(start["ground.radius_km"]))


def state_of(boundary: Boundary, book: faith.FaithBook) -> faith.FaithState:
    """The faith state the prototype held at ``boundary`` (prefix ``faith.``)."""
    holy = np.full(book.count + 1, -1, dtype=np.int64)
    holy[boundary["faith.holy_faith"].astype(np.int64)] = boundary["faith.holy_node"]

    def seats(kind: str) -> faith.Seats:
        return faith.Seats(boundary[f"faith.{kind}_node"].astype(np.int64),
                           boundary[f"faith.{kind}_faith"].astype(np.int64),
                           boundary[f"faith.{kind}_since"].astype(np.int32))

    return faith.FaithState(boundary["faith.belief"].astype(np.int16), holy,
                            boundary["faith.parent"].astype(np.int64), seats("seat"),
                            seats("high"))


def state_arrays(state: faith.FaithState, book: faith.FaithBook) -> dict[str, NDArray[Any]]:
    """The state under the prototype's names; founding places in the order of founding."""
    done = [g for g in range(1, book.count + 1) if state.holy[g] >= 0]
    done.sort(key=lambda g: (math.ceil(int(book.founded[g]) / 100), g))
    return {
        "faith.belief": state.belief, "faith.parent": state.parent,
        "faith.holy_faith": np.array(done, dtype=np.int64),
        "faith.holy_node": state.holy[np.array(done, dtype=np.int64)],
        "faith.seat_node": state.seats.node, "faith.seat_faith": state.seats.faith,
        "faith.seat_since": state.seats.since, "faith.high_node": state.high.node,
        "faith.high_faith": state.high.faith, "faith.high_since": state.high.since,
    }


def book_arrays(book: faith.FaithBook) -> dict[str, NDArray[Any]]:
    """The faiths' own numbers under the prototype's names."""
    return {"faith.zeal": book.zeal, "faith.mission": book.mission_h,
            "faith.convert": book.convert, "faith.lord_turns": book.lord_turns}
