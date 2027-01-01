# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false
"""Land disposed to division by the towns on its rivers (LW-B8).

After the report on
[self-rule untied from faith](docs/research/living-world/2026-11-18-self-rule-by-river-towns.md):
a river town is a town of ``WATER_TOWN`` people or more, last century, on a river of more
than ``WATER_Q`` m³/s. The market area of a town is disposed to division when the river
towns within ``WATER_KM`` of it held ``WATER_PEOPLE`` people or more. With ``WATER_KEEP``
land once disposed stays so. Nothing is disposed in the first century, which has no
towns of the century before, or before the year ``WATER_FROM``.

Seats stand closer in such land (``kingdoms.spacing``), and later rules read it. Authored
regions that force land united or divided (LW-E1) apply to the century's mask after this
rule and are not carried. The rule draws no chance and writes no rows.
"""

from dataclasses import dataclass
from math import isfinite

import numpy as np
from numpy.typing import NDArray
from scipy.spatial import KDTree

from map_maker.history.domain.settings import Division
from map_maker.history.domain.state import PLACE, Column, Snapshot, check_century
from map_maker.history.pipeline.towns import TownTable

type B = NDArray[np.bool_]
type I32 = NDArray[np.int32]
type I64 = NDArray[np.int64]
type F64 = NDArray[np.float64]

STAGE = "history.division"
ALGORITHM = "division@1"

# Land disposed to division by its river towns this century, before authored regions;
# carried so that with WATER_KEEP it stays so.
DIVIDED = Column(PLACE, "divided", np.dtype(np.bool_))


@dataclass(frozen=True, eq=False)
class RiverGround:
    """What the rule reads of the ground: the planet's radius, the unit vector and the
    river discharge (m³/s) of each place."""

    radius_km: float
    xyz: F64
    discharge_m3_s: F64

    def __post_init__(self) -> None:
        if not (isfinite(self.radius_km) and self.radius_km > 0):
            raise ValueError(f"A planet's radius must be positive, not {self.radius_km} km.")
        for name in ("xyz", "discharge_m3_s"):
            object.__setattr__(self, name, np.asarray(getattr(self, name), dtype=np.float64))
        nodes = len(self.xyz)
        if self.xyz.shape != (nodes, 3) or self.discharge_m3_s.shape != (nodes,):
            raise ValueError(f"River ground has unit vectors of shape {self.xyz.shape} and "
                             f"discharge of shape {self.discharge_m3_s.shape} for {nodes} places.")

    @property
    def size(self) -> int:
        return len(self.xyz)


def carried(snapshot: Snapshot) -> B | None:
    """The land disposed to division the century before; None before the first century."""
    return snapshot[DIVIDED] if snapshot.has(DIVIDED) else None


def thick(ground: RiverGround, towns: I64, size_before: F64, settings: Division) -> B:
    """Per town at ``towns``: the river towns within ``WATER_KM`` held ``WATER_PEOPLE``
    people or more, by ``size_before``, each town's people last century (0 for a town new
    this century)."""
    boats = np.flatnonzero(
        (ground.discharge_m3_s[towns] > settings.water_q) & (size_before >= settings.water_town)
    )
    if len(boats) == 0:
        return np.zeros(len(towns), dtype=bool)
    chord = float(2.0 * np.sin(settings.water_km / (2.0 * ground.radius_km)))
    near = KDTree(ground.xyz[towns[boats]]).query_ball_point(ground.xyz[towns], r=chord)
    # Summed town by town in the order the tree returns them, as the prototype sums.
    held = np.array([size_before[boats[v]].sum() if v else 0.0 for v in near])
    return held >= settings.water_people


def divided(
    year: int,
    ground: RiverGround,
    towns: I64,
    owner: I32 | I64,
    before: TownTable | None,
    was: B | None,
    settings: Division,
) -> B:
    """The land disposed to division in the century ``year``.

    ``towns`` are this century's town sites and ``owner`` the town whose market area each
    place lies in (an index into ``towns``, -1 none); ``before`` holds last century's towns
    and their sizes (None in the first century); ``was`` is the land disposed the century
    before (``carried``).
    """
    check_century(year)
    if len(owner) != ground.size:
        raise ValueError(f"Market owners are given for {len(owner)} places, not {ground.size}.")
    if was is not None and was.shape != (ground.size,):
        raise ValueError(f"The carried mask has shape {was.shape}, not ({ground.size},).")
    if len(owner) and owner.max(initial=-1) >= len(towns):
        raise ValueError("A market owner names a town that is not among this century's towns.")
    mask = np.zeros(ground.size, dtype=bool)
    if before is not None and year >= settings.water_from:
        row = before.index(towns, ground.size)
        size_before = np.where(row >= 0, before.size[np.maximum(row, 0)], 0.0)
        disposed = thick(ground, towns, size_before, settings)
        if disposed.any():
            mask = (owner >= 0) & disposed[np.maximum(owner, 0)]
    if settings.water_keep and was is not None:
        mask |= was
    return mask


def columns(mask: B) -> dict[Column[np.bool_], B]:
    """The snapshot column of this rule."""
    return {DIVIDED: mask}
