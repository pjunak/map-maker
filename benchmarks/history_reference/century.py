# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false
# pyright: reportUnknownArgumentType=false
"""One whole century of the product held against a dumped century of the prototype
(LW-B9a).

The world is made from the reference planet and held against the dump's ``start``; the
step runs the century from the prototype's carried state with each stage's prototype
draws and the prototype's people (and, by default, its potentials); each stage's owned
arrays and lists are held against the boundary its case names, the roads against the
reference run's ``roads-YYYY.npz`` and the snapshot against the prototype's carried state
at the century's end.
"""

from collections.abc import Mapping
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

from benchmarks.history_reference.cases import division as division_case
from benchmarks.history_reference.cases import (
    faith_common,
    towns_common,
    unions_common,
    wars_common,
)
from benchmarks.history_reference.cases import kingdoms as kingdoms_case
from benchmarks.history_reference.compare import Difference, Rule, compare_arrays
from benchmarks.history_reference.dumps import Boundary
from map_maker.history.domain.scenario import Scenario
from map_maker.history.domain.settings import SETTINGS, Settings, SettingValue
from map_maker.history.pipeline import markets, towns
from map_maker.history.pipeline.world import World

PLANET = Path("artifacts") / "aethelara" / "planet-3200k-v32"


def reference_settings(given: Mapping[str, str], people: Boundary) -> Settings:
    """The settings of the dumped run as the stage cases read them, joined: every value
    a case reads from the dump that differs from the product's default. Two cases that
    read one setting must agree."""
    doc = faith_common.document(people)
    towns_common.settings_check(given)
    parts = (
        wars_common.settings_of(given, people),
        unions_common.settings_of(given, doc.get("defaults", {})),
        division_case.settings_of(given),
        faith_common.settings_of(doc),
        Settings(kingdoms=kingdoms_case.settings_of(given)),
    )
    base = Settings()
    values: dict[str, SettingValue] = {}
    for part in parts:
        for name in SETTINGS:
            value = part.value(name)
            if value == base.value(name):
                continue
            if name in values and values[name] != value:
                raise ValueError(f"The cases read {name} as {values[name]!r} and {value!r}.")
            values[name] = value
    return base.with_values(values)


def reference_scenario(given: Mapping[str, str], people: Boundary) -> Scenario:
    """The dumped run as a product scenario: its settings and the faiths of its faith
    document, in their order."""
    doc = faith_common.document(people)
    return Scenario(PLANET.name, settings=reference_settings(given, people),
                    faiths=faith_common.faiths_of(doc))


# -- the world --------------------------------------------------------------------------------


def world_arrays(world: World) -> dict[str, NDArray[Any]]:
    """The world's arrays under the names of the dump's ``start``."""
    return {
        "w.walk": world.walk_h, "w.travel": world.travel_h, "w.freight": world.freight_h,
        "w.rule": world.rule_h, "w.bonus": world.site_bonus, "w.ok": world.capacity.habitable,
        "w.k": world.capacity.k, "w.area": world.area_km2,
        "hours.indptr": world.plain.ptr, "hours.indices": world.plain.nbr,
        "hours.data": world.plain.hours, "barrier.0": world.barriers.extra,
        "barrier.1": world.barriers.kind, "ground.march_h": world.barriers.march_h,
        "ground.unit": world.unit32, "d.q": world.discharge_m3_s, "d.land": world.land,
    }


def world_differences(world: World, start: Boundary) -> list[Difference]:
    """The world against the prototype's ``start``, and the sailable water of its trade
    ground against the prototype's formula on the planet's fields."""
    got = world_arrays(world)
    expected = {name: start[name] for name in got}
    found = [Difference(f"start.{d.name}", d.what) for d in compare_arrays(expected, got)]
    with np.load(PLANET / "planet.npz", allow_pickle=False) as data:
        warm, coast = data["warm_season_c"], data["coast_distance_m"]
    sailable = ~start["d.land"] & (warm > 0) & (coast <= towns_common.SEAFARING_KM * 500.0)
    if not np.array_equal(sailable, world.trade.sailable):
        count = int(np.count_nonzero(sailable != world.trade.sailable))
        found.append(Difference("world.sailable", f"{count} places differ"))
    return found


# -- the roads --------------------------------------------------------------------------------


def roads_arrays(roads: towns.Roads) -> dict[str, NDArray[Any]]:
    """The roads under the names of the reference run's ``roads-YYYY.npz``."""
    return {
        "nodes": roads.nodes, "ptr": np.append(roads.first, len(roads.nodes)),
        "klass": roads.klass[roads.link], "kind": roads.kind,
    }


def roads_differences(roads: towns.Roads, history: Path, year: int) -> list[Difference]:
    """The roads against the reference run's roads of ``year``; values as integers."""
    with np.load(history / f"roads-{year:04d}.npz", allow_pickle=False) as data:
        expected = {name: data[name].astype(np.int64) for name in data.files}
    got = {name: value.astype(np.int64) for name, value in roads_arrays(roads).items()}
    rules = dict.fromkeys(expected, Rule.EXACT)
    return [Difference(f"roads.{d.name}", d.what) for d in compare_arrays(expected, got, rules)]


def orders_of(courts: Boundary) -> markets.Orders:
    """The orders of towns the prototype held at the end of the century."""
    got = tuple(courts[f"o.got.{i}"] for i in range(4) if f"o.got.{i}" in courts)
    parent = tuple(courts[f"o.parent.{i}"].astype(np.int64) for i in range(3)
                   if f"o.parent.{i}" in courts)
    return markets.Orders(got, parent, tuple(int(s) for s in np.atleast_1d(courts["o.steps"])))
