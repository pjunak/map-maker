"""The band rule and each gate's result.

A gate passes only if (a) the planet-wide figure lies in its band (Earth with each large
region left out in turn, widened by the allowance) and (b) for land gates, every large
landmass lies in the regional band (Earth's large continents, widened alike). An item
accepted for now passes as a gate would, or stays within its bound; crossing the bound
breaks the scorecard. Informational items never fail.
"""

import math
from dataclasses import dataclass

from benchmarks.planet.scorecard.reference import ACCEPTED, GATE, INFORMATIONAL, Gate

PASS, FAIL = "pass", "fail"
WITHIN_BOUND, BOUND_BROKEN = "within bound", "bound broken"
INFO, NOT_SCORED = "info", "not yet scored"
FAILING = (FAIL, BOUND_BROKEN)


def inside(value: float, band: tuple[float, float]) -> bool:
    return not math.isnan(value) and band[0] <= value <= band[1]


def holds(value: float, side: str, bound: float | None) -> bool:
    if bound is None:
        return True
    if math.isnan(value):
        return False
    return value >= bound if side == "min" else value <= bound


@dataclass(frozen=True)
class Outcome:
    gate: Gate
    value: float | None
    landmass_values: list[float]
    in_band: bool | None
    landmass_in_band: list[bool]
    result: str
    detail: str


def evaluate(gate: Gate, value: float | None, landmass_values: list[float]) -> Outcome:
    """The result of one gate for one build (``value`` None: not scored here)."""
    if not gate.scored or value is None:
        return Outcome(gate, None, [], None, [], NOT_SCORED, f"work package {gate.package}")
    assert gate.band is not None
    in_band = inside(value, gate.band)
    regional = gate.regional_band if gate.land else None
    lm_in = [inside(v, regional) for v in landmass_values] if regional else []
    misses = [] if in_band else ["(a)"]
    lm_miss = [f"L{i + 1}" for i, ok in enumerate(lm_in) if not ok]
    if lm_miss:
        misses.append("(b) " + " ".join(lm_miss))
    passed = not misses
    if gate.klass == INFORMATIONAL:
        return Outcome(gate, value, landmass_values, in_band, lm_in, INFO,
                       "in band" if passed else "outside " + ", ".join(misses))
    if passed:
        return Outcome(gate, value, landmass_values, in_band, lm_in, PASS, "")
    if gate.klass == GATE:
        return Outcome(gate, value, landmass_values, in_band, lm_in, FAIL, ", ".join(misses))
    assert gate.klass == ACCEPTED and gate.bound is not None
    bound = gate.bound
    broken = [] if holds(value, bound.side, bound.planet) else ["planet-wide"]
    broken += [f"L{i + 1}" for i, v in enumerate(landmass_values)
               if gate.land and not holds(v, bound.side, bound.landmass)]
    if broken:
        return Outcome(gate, value, landmass_values, in_band, lm_in, BOUND_BROKEN,
                       "beyond the bound: " + " ".join(broken))
    return Outcome(gate, value, landmass_values, in_band, lm_in, WITHIN_BOUND,
                   "misses " + ", ".join(misses))


def exit_status(outcomes: list[Outcome]) -> int:
    """1 when a gate fails or a bound is broken, else 0."""
    return 1 if any(o.result in FAILING for o in outcomes) else 0
