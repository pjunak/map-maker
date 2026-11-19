"""Kingdoms that fall into chaos (LW-B2).

A kingdom of the century before falls into chaos when it does not go on and its land
lost ``FALL`` of its people at the century's worst moment and ends the century with
fewer than it began: a growing kingdom that has one bad decade and is then reshaped has
not fallen. A kingdom that a union took has not fallen. Rule moves into fallen land no
further than one reach in the century, so the land of a fallen kingdom beyond a reach
of every seat that stands is nobody's for a century (troubles-and-falls report).
"""

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain.settings import Kingdoms
from map_maker.history.pipeline import lineage
from map_maker.history.pipeline.lineage import ChangeKind, Merged

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]
type B = NDArray[np.bool_]

STAGE = "history.kingdoms.falls"
ALGORITHM = "kingdoms-falls@1"


@dataclass(frozen=True, eq=False)
class Fallen:
    """The old kingdoms that fell into chaos, the land left to nobody, and the kingdom
    of each place once that land is cut away."""

    fell: I64
    lawless: B
    own: I64


def fall(
    previous_own: I64,
    previous_count: int,
    own: I64,
    count: int,
    dist: F64,
    people: F64,
    before: F64,
    low: F64,
    settings: Kingdoms,
    merged: Merged | None = None,
) -> Fallen:
    """Falls among the kingdoms of the century before (``previous_own``), given this
    century's ``count`` kingdoms (``own``, after unions merged them) with the weighted
    hours of rule from their hearts (``dist``), the people of this century and of the one before,
    and the fewest people each place held in the century (``low``)."""
    nobody = np.zeros(len(own), dtype=bool)
    if previous_count == 0:
        return Fallen(np.zeros(0, dtype=np.int64), nobody, own.copy())
    raw = lineage.link(previous_own, previous_count, own, count, people, before, merged=merged)
    a = previous_own
    had = a >= 0
    was = np.bincount(a[had], weights=before[had], minlength=previous_count)
    worst = np.bincount(a[had], weights=np.minimum(low, people)[had], minlength=previous_count)
    end = np.bincount(a[had], weights=people[had], minlength=previous_count)
    down = (raw.succ < 0) & (was > 0) & (worst <= (1 - settings.fall) * was) & (end < was)
    for change in raw.changes:
        if change.kind is ChangeKind.TAKEN and change.union:
            down[change.old] = False
    fell = np.flatnonzero(down).astype(np.int64)
    if len(fell) == 0:
        return Fallen(fell, nobody, own.copy())
    lawless = had & down[np.maximum(a, 0)] & ~(dist <= settings.reach_k)
    return Fallen(fell, lawless, np.where(lawless, -1, own))
