# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
"""People of a dumped century, stepped by the product from the year 0 (LW-B1).

The prototype read its people from a file of another run (``t0_people.py quick``), so
its stage reads nothing a century hands on. This case works the people out again with
the product's rules: it reads the planet build the prototype ran on (as ``figures.py``),
builds the land's fields, capacity, travel hours and settlement front, and steps every
century from an empty snapshot to the dumped year, handing each step its own snapshot.

Two inputs of the prototype came from elsewhere and are fed as the prototype had them:

* the homelands, from another run's file (``w.seeds`` of the boundary ``start``);
* the schedule of troubles, drawn by a seeded generator per century
  (``troubles.schedule``: ``default_rng([20261111, century, 1 or 2])``). The product
  draws its own schedule by hash, so the case redraws the prototype's numbers in the
  prototype's order and builds each trouble with the product's footprint rules.

The prototype's file holds float32, so people and the fewest people of the century are
returned rounded to float32; the product keeps float64 to continue exactly.
"""

from collections.abc import Mapping
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

from benchmarks.history_reference.dumps import Boundary
from map_maker.history.adapters.ground import read_ground
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.record import EventKind
from map_maker.history.domain.settings import Settings
from map_maker.history.domain.state import CENTURY_YEARS, Snapshot
from map_maker.history.pipeline import capacity as cap
from map_maker.history.pipeline import people as pp
from map_maker.history.pipeline import travel as tr
from map_maker.history.pipeline import troubles as tb

OWNS = frozenset({"people", "low"})
PLANET = Path("artifacts/aethelara/planet-3200k-v32")
PROTOTYPE_SEED = 20261111  # troubles.SEED
LEVEL = 1.0  # the level "quick"

type F64 = NDArray[np.float64]


def _unit(rng: np.random.Generator) -> F64:
    v = rng.normal(size=3)
    return v / np.linalg.norm(v)


def _between(rng: np.random.Generator, band: tuple[float, float]) -> float:
    lo, hi = band
    return float(np.exp(rng.uniform(np.log(lo), np.log(hi))))


def prototype_troubles(
    tg: tb.TroubleGround, settings: Settings, century: int
) -> list[tb.Trouble]:
    """The troubles the prototype drew for the hundred years from ``century``."""
    t = settings.troubles
    found: list[tb.Trouble] = []
    rng = np.random.default_rng([PROTOTYPE_SEED, century, 1])
    for n in range(rng.poisson(t.lean_per_century * LEVEL)):
        centre = _unit(rng)
        radius = _between(rng, t.lean_km)
        kind = EventKind.DROUGHT if rng.random() < tb.DROUGHT_SHARE else EventKind.COLD_SPELL
        years = _between(rng, t.lean_years)
        strength = float(rng.uniform(*t.lean_strength))
        start = century + float(rng.uniform(0, 100))
        spell = tb.lean_spell(tg, Identity("event", f"lean-{century}-{n}"), kind, start, years,
                              centre, radius, strength)
        if spell is not None:
            found.append(spell)
    rng = np.random.default_rng([PROTOTYPE_SEED, century, 2])
    for n in range(rng.poisson(t.pest_per_century * LEVEL)):
        centre = _unit(rng)
        reach = _between(rng, t.pest_hours)
        deaths = float(rng.uniform(*t.pest_deaths))
        start = century + float(rng.uniform(0, 100))
        waves = [(_unit(rng), float(rng.uniform(0, 2 * np.pi))) for _ in range(tb.PEST_WAVES)]
        plague = tb.pestilence(tg, Identity("event", f"pest-{century}-{n}"), start, centre,
                               reach, deaths, waves)
        if plague is not None:
            found.append(plague)
    return found


def run(reads: Mapping[str, Boundary], settings: Mapping[str, str],
        year: int) -> Mapping[str, NDArray[Any]]:
    del settings  # the people's settings are not read from the environment
    chosen = Settings()
    people = chosen.people
    ground = read_ground(PLANET)
    fields = cap.land_fields(ground, people)
    carrying = cap.capacity(ground, fields, cap.LOWLANDERS, people)
    walk = tr.walk_hours(ground, fields, cap.LOWLANDERS, people)
    travel = tr.travel_hours(ground, fields, cap.LOWLANDERS, people)
    seeds = np.asarray(reads["start"]["w.seeds"], dtype=np.int64)
    settlement = pp.settle(ground, carrying, travel, seeds, cap.LOWLANDERS, people)
    del travel
    tg = tb.prepare(ground, fields, carrying, walk, cap.LOWLANDERS, chosen)
    del walk, fields
    snapshot, acting = Snapshot.empty(0), list[tb.Trouble]()
    century = None
    for end in range(CENTURY_YEARS, year + 1, CENTURY_YEARS):
        acting += prototype_troubles(tg, chosen, end - CENTURY_YEARS)
        century = pp.step(snapshot, settlement, acting, end, people)
        snapshot = Snapshot.of(end, century.columns())
        acting = [t for t in acting if t.lean and t.end + tb.LIFT_YEARS > end]
    assert century is not None
    return arrays(century)


def arrays(century: pp.Century) -> dict[str, NDArray[Any]]:
    """The people of a century under the dump's names, rounded as the prototype's file."""
    return {
        "people": century.people.astype(np.float32).astype(np.float64),
        "low": century.low.astype(np.float32).astype(np.float64),
    }
