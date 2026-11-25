# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Relief gates: heights, slopes, local relief, the coastal belt and range continuity.

Every figure is area-weighted over land without ice sheets (``Surface.keep``), heights
at the surface. Definitions:

- slope: steepest descent to any neighbour, sea neighbours at 0 m;
- local relief: highest minus lowest ground within ``relief_radius_km`` (sea at 0 m);
- continuity: from rough ground with a coherent strike, a step of ``step_km`` along
  strike both ways; the share of steps landing on such ground again.
"""

from collections.abc import Mapping
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from benchmarks.planet.scorecard.fields import (
    Surface,
    continuity,
    local_relief,
    share,
    steepest_slope,
    strike,
    weighted_quantile,
)

type F64 = NDArray[np.float64]
type B = NDArray[np.bool_]


@dataclass(frozen=True)
class ReliefFields:
    surface: Surface
    slope: F64
    relief_m: F64
    along: F64 | None = None
    coherence: F64 | None = None


def relief_fields(
    surface: Surface, settings: Mapping[str, float], with_strike: bool
) -> ReliefFields:
    mesh, height, land = surface.mesh, surface.height_m, surface.land
    slope = steepest_slope(mesh, height, land)
    relief = local_relief(mesh, height, land, settings["relief_radius_km"] * 1e3)
    if not with_strike:
        return ReliefFields(surface, slope, relief)
    along, coherence = strike(
        mesh, height, land, settings["strike_smooth_km"] * 1e3, settings["strike_tensor_km"] * 1e3
    )
    return ReliefFields(surface, slope, relief, along, coherence)


def _within(values: F64, params: Mapping[str, float], low: str, high: str) -> B:
    inside = np.ones(len(values), dtype=bool)
    if low in params:
        inside &= values >= params[low]
    if high in params:
        inside &= values < params[high]
    return inside


def relief_figure(
    kind: str,
    params: Mapping[str, float],
    fields: ReliefFields,
    settings: Mapping[str, float],
    region: B,
    landing: B,
) -> float:
    """One relief figure over ``keep & region``. ``landing`` limits where continuity
    steps may land (Earth with a continent left out); elsewhere it is all True."""
    s = fields.surface
    w, h = s.area_m2, s.height_m
    mask = s.keep & region
    match kind:
        case "height_quantile":
            return weighted_quantile(h[mask], w[mask], params["q"])
        case "share_above":
            return share(h > params["height_m"], w, mask)
        case "flat_share":
            return share(fields.slope < settings["flat_slope"], w, mask)
        case "slope_quantile":
            m = mask & _within(fields.relief_m, params, "relief_min_m", "relief_max_m")
            return weighted_quantile(fields.slope[m], w[m], params["q"])
        case "share_where":
            where = _within(fields.relief_m, params, "relief_min_m", "relief_max_m")
            where &= _within(h, params, "height_min_m", "height_max_m")
            return share(where, w, mask)
        case "coastal_flat":
            km = s.coast_distance_m / 1e3
            belt = mask & (km >= params["coast_min_km"]) & (km < params["coast_max_km"])
            return share(fields.slope < settings["flat_slope"], w, belt)
        case "continuity":
            if fields.along is None or fields.coherence is None:
                raise ValueError("continuity needs the strike field")
            strong = (
                s.keep
                & (fields.relief_m >= params["relief_min_m"])
                & (fields.coherence > settings["coherence_min"])
            )
            return continuity(
                s.mesh, w, strong & landing, fields.along, strong & region, params["step_km"] * 1e3
            )
        case _:
            raise ValueError(f"unknown relief measure {kind!r}")
