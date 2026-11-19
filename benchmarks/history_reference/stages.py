"""The stages of one century in the research prototype, as its dump boundaries delimit them.

A stage needs at least the boundaries named in ``reads`` (a case is handed every
boundary reached before the one it writes) and owns arrays of the boundary ``writes``.
The boundary ``people`` also holds the state the century received from the one before,
so a single dumped century can feed every stage. The order is the prototype's
``run()``; it is the order the product's step keeps.
"""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Stage:
    """One stage of a century and the dump boundaries around it."""

    package: str
    reads: tuple[str, ...]
    writes: str
    # The arrays of ``writes`` this stage owns; None means all of them.
    owns: frozenset[str] | None = None
    # Owned arrays that are sums of floats, compared within ``tolerance``; others exactly.
    close: frozenset[str] = field(default_factory=frozenset[str])
    tolerance: float = 1e-6


STAGES: dict[str, Stage] = {
    "people": Stage("LW-B1", ("start",), "people", owns=frozenset({"people", "low"})),
    "town_sites": Stage("LW-B4", ("start", "people"), "towns-sites"),
    "division": Stage("LW-B8", ("people", "towns-sites"), "division"),
    "kingdoms": Stage("LW-B2", ("start", "people", "towns-sites", "division"), "kingdoms"),
    "faith_court": Stage("LW-B6", ("people", "towns-sites", "kingdoms"), "faith-court"),
    "houses": Stage(
        "LW-B4", ("start", "people", "towns-sites", "kingdoms", "faith-court"), "houses"
    ),
    "relations": Stage("LW-B3", ("people", "kingdoms", "faith-court", "houses"), "relations"),
    "house_seat": Stage(
        "LW-B4", ("people", "towns-sites", "kingdoms", "houses", "relations"), "house-seat"
    ),
    "wars": Stage(
        "LW-B5",
        ("start", "people", "towns-sites", "kingdoms", "faith-court", "relations", "house-seat"),
        "wars",
    ),
    "raids": Stage(
        "LW-B5",
        ("start", "people", "towns-sites", "kingdoms", "relations", "house-seat", "wars"),
        "raids",
    ),
    "plunder": Stage("LW-B5", ("towns-sites", "kingdoms", "relations", "wars", "raids"), "plunder"),
    "towns_courts": Stage(
        "LW-B4",
        ("people", "towns-sites", "kingdoms", "relations", "house-seat", "wars", "plunder"),
        "towns-courts",
    ),
    "unions": Stage(
        "LW-B7", ("people", "kingdoms", "houses", "relations", "towns-courts"), "unions"
    ),
    "faith_land": Stage(
        "LW-B6", ("people", "kingdoms", "faith-court", "towns-courts", "unions"), "faith-land"
    ),
}
