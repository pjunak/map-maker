# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Sea gates: depth shares and depths by distance past the shelf edge.

The sea is every node off land with a finite depth above 0 m. *Past the shelf edge* is
the great-circle distance to the nearest node that is land or sea shallower than the
shelf depth (``fields.distance_past_shelf_edge``), on Earth and planet alike; the *far
sea* lies at least ``far_km`` past it. Depth quantiles by distance band count only sea
at least as deep as the shelf, so the shelf itself (at distance 0) stays out.
"""

from collections.abc import Mapping
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from benchmarks.planet.scorecard.fields import (
    Surface,
    distance_past_shelf_edge,
    share,
    weighted_quantile,
)

type F64 = NDArray[np.float64]
type B = NDArray[np.bool_]


@dataclass(frozen=True)
class SeaFields:
    surface: Surface
    past_m: F64


def sea_fields(surface: Surface, settings: Mapping[str, float]) -> SeaFields:
    shallow = surface.land | (surface.depth_m < settings["shelf_depth_m"])
    return SeaFields(surface, distance_past_shelf_edge(surface.mesh, shallow))


def sea_figure(
    kind: str,
    params: Mapping[str, float],
    fields: SeaFields,
    settings: Mapping[str, float],
    region: B,
) -> float:
    """One sea figure over ``sea & region``."""
    s = fields.surface
    w, depth, past_km = s.area_m2, s.depth_m, fields.past_m / 1e3
    sea = s.sea & region
    match kind:
        case "sea_share":
            within = sea & (past_km >= params["far_km"]) if "far_km" in params else sea
            where = np.ones(len(depth), dtype=bool)
            if "depth_min_m" in params:
                where &= depth >= params["depth_min_m"]
            if "depth_max_m" in params:
                where &= depth < params["depth_max_m"]
            return share(where, w, within)
        case "depth_quantile":
            m = (
                sea
                & (past_km >= params["past_min_km"])
                & (past_km < params["past_max_km"])
                & (depth >= settings["shelf_depth_m"])
            )
            return weighted_quantile(depth[m], w[m], params["q"])
        case _:
            raise ValueError(f"unknown sea measure {kind!r}")
