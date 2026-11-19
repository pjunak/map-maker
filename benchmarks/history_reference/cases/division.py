"""Land disposed to division by river towns (LW-B8) against the prototype's ``division``
boundary.

Inputs: discharge, unit vectors and the planet's radius (``start``), last century's
towns and sizes and the mask carried from it (``people``), this century's town sites and
the town whose market area each place lies in (``towns-sites``).

The boundary also holds the people stage's ``low``, which is not owned. ``prone`` is the
mask after the authored regions of LW-E1; the case refuses a dump whose scenario has such
regions, so without them it is the rule's mask.
"""

from collections.abc import Mapping
from typing import Any

import numpy as np
from numpy.typing import NDArray

from benchmarks.history_reference.cases import towns_common as common
from benchmarks.history_reference.dumps import Boundary
from map_maker.history.domain.settings import Division, Settings, SettingValue
from map_maker.history.pipeline.division import RiverGround, divided

OWNS = frozenset({"base", "water_was", "prone"})

_NUMBERS = ("WATER_Q", "WATER_KM", "WATER_PEOPLE", "WATER_TOWN")


def settings_of(given: Mapping[str, str]) -> Settings:
    """The product's settings with the prototype's values for this stage."""
    if given["PRONE_BY"] != "water" or not int(given["FAITH"]):
        raise ValueError("The dump's land disposed to division does not come from river towns.")
    values: dict[str, SettingValue] = {name: float(given[name]) for name in _NUMBERS}
    values["WATER_KEEP"] = bool(int(given["WATER_KEEP"]))
    values["WATER_FROM"] = int(given["WATER_FROM"])
    return Settings().with_values(values)


def run(reads: Mapping[str, Boundary], settings: Mapping[str, str], year: int
        ) -> Mapping[str, NDArray[Any]]:
    start, people, sites = reads["start"], reads["people"], reads["towns-sites"]
    rules = settings_of(settings).division
    doc: dict[str, Any] = people.lists().get("faith.doc") or {}
    if any(pin.get("kind") == "region" for pin in doc.get("pins", [])):
        raise ValueError("The dump has authored regions (LW-E1), which this stage does not apply.")
    ground = RiverGround(float(start["ground.radius_km"]), start["ground.unit"], start["d.q"])
    before = common.town_table(people) if "prev.seats" in people else None
    was = people["water_was"].astype(bool) if "water_was" in people else None
    mask = divided(year, ground, sites["seats"].astype(np.int64), sites["b.owner"], before, was,
                   rules)
    return arrays(mask, rules)


def arrays(mask: NDArray[np.bool_], rules: Division) -> dict[str, NDArray[Any]]:
    """The land disposed to division under the dump's names."""
    out: dict[str, NDArray[Any]] = {"base": mask, "prone": mask}
    if rules.water_keep:  # the prototype carries the mask only to keep it
        out["water_was"] = mask
    return out
