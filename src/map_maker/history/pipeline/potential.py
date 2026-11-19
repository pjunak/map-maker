# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false
# pyright: reportUnknownArgumentType=false, reportMissingTypeStubs=false
"""The hours of rule and the potential of people within reach of rule (LW-B2).

Rule travels over the mesh in hours: over land as the rule hours of each link, over
sailable water as travel hours plus a landing. The potential of a place is the people
within about a range of hours of rule, discounted by the hours: a screened diffusion
over the graph of rule, solved as one sparse system, so mountains, rivers and seas
shade it. Kingdoms read two of them: a narrow one that slows rule in thin land and a
wide one that ranks the seats.

The prototype read the potentials from a cache warm-started from the century before;
here they are solved from nothing each century, so a century depends only on its own
people.
"""

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray
from scipy.sparse import coo_array, csr_array, diags_array
from scipy.sparse.linalg import cg

from map_maker.history.domain.settings import Kingdoms

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]

STAGE = "history.kingdoms.potential"
ALGORITHM = "kingdoms-potential@1"

SHORE_STEP_H = 4.0  # travel hours of a step onto the shore; such steps carry the port hours
TOLERANCE = 1e-5  # relative residual at which the solve stops
MOST_ITERATIONS = 4000
LEAST_AREA_KM2 = 1e-9  # a place's area is never taken below this when people become a density


@dataclass(frozen=True, eq=False)
class RuleGraph:
    """Hours of rule between neighbouring places: symmetric CSR rows of links with
    their columns sorted, and the hours of each link (positive and finite)."""

    ptr: I64
    nbr: I64
    hours: F64

    def __post_init__(self) -> None:
        ptr, nbr, hours = (np.ascontiguousarray(a) for a in (self.ptr, self.nbr, self.hours))
        if ptr.dtype != np.int64 or nbr.dtype != np.int64 or hours.dtype != np.float64:
            raise ValueError("A rule graph holds int64 offsets and neighbours and float64 hours.")
        if ptr.ndim != 1 or len(ptr) < 1 or ptr[0] != 0 or (np.diff(ptr) < 0).any():
            raise ValueError("Rule graph offsets must rise from 0.")
        if nbr.shape != (int(ptr[-1]),) or hours.shape != nbr.shape:
            raise ValueError("A rule graph has one neighbour and one value of hours per link.")
        size = len(ptr) - 1
        if len(nbr) and (nbr.min() < 0 or nbr.max() >= size):
            raise ValueError("Every neighbour of a rule graph must be one of its places.")
        if not (np.isfinite(hours).all() and (hours > 0).all()):
            raise ValueError("Hours of rule must be positive and finite.")
        for name, array in (("ptr", ptr), ("nbr", nbr), ("hours", hours)):
            frozen = np.array(array, copy=True)
            frozen.flags.writeable = False
            object.__setattr__(self, name, frozen)

    @property
    def size(self) -> int:
        return len(self.ptr) - 1

    def sources(self) -> I64:
        """The place each link leaves from."""
        return np.repeat(np.arange(self.size, dtype=np.int64), np.diff(self.ptr))

    def with_hours(self, hours: F64) -> RuleGraph:
        """The same links with other hours."""
        return RuleGraph(self.ptr, self.nbr, hours)


def rule_graph(
    ptr: I64, nbr: I64, rule_h: F64, travel_h: F64, settings: Kingdoms
) -> RuleGraph:
    """The graph of rule from the mesh's directed links (``ptr``, ``nbr``).

    ``rule_h`` holds the hours of rule of each link over land and ``travel_h`` its travel
    hours (both infinite where impassable). A link over water that people sail carries
    its travel hours, and a step onto the shore a landing of ``PORT_RULE_H``. A link
    counts only when it can be crossed both ways; it costs the mean of the two ways.
    """
    size = len(ptr) - 1
    src = np.repeat(np.arange(size, dtype=np.int64), np.diff(ptr))
    hours = np.array(rule_h, dtype=np.float64, copy=True)
    wet = ~np.isfinite(hours) & np.isfinite(travel_h)
    port = travel_h >= SHORE_STEP_H
    hours[wet] = travel_h[wet] + np.where(port[wet], settings.port_rule_h - SHORE_STEP_H, 0.0)
    ok = np.isfinite(hours)
    there = coo_array((hours[ok], (src[ok], nbr[ok])), shape=(size, size)).tocsr()
    back = there.T.tocsr()
    both = there.multiply(back > 0) + back.multiply(there > 0)
    both = csr_array(both)
    both.data *= 0.5
    both.sort_indices()
    return RuleGraph(
        both.indptr.astype(np.int64), both.indices.astype(np.int64),
        both.data.astype(np.float64),
    )


def potential(graph: RuleGraph, density: F64, range_h: float) -> F64:
    """Solve (1 - R² Laplacian) u = density in hour coordinates: about the people per km²
    within ``range_h`` hours of rule. Places without a link keep their own density."""
    size = graph.size
    live = np.flatnonzero(np.diff(graph.ptr) > 0)
    index = np.full(size, -1, dtype=np.int64)
    index[live] = np.arange(len(live))
    ptr = np.concatenate((graph.ptr[live], graph.ptr[-1:]))
    weight = (2.0 / 3.0) * range_h**2 / graph.hours**2
    sub = csr_array((weight, index[graph.nbr], ptr), shape=(len(live), len(live)))
    degree = np.asarray(sub.sum(axis=1)).ravel()
    system = (diags_array(1.0 + degree) - sub).tocsr()
    solved, info = cg(
        system, density[live], rtol=TOLERANCE, maxiter=MOST_ITERATIONS,
        M=diags_array(1.0 / (1.0 + degree)),
    )
    if info != 0:
        raise RuntimeError(f"The potential of {range_h:g} hours did not converge ({info}).")
    u = np.array(density, dtype=np.float64, copy=True)
    u[live] = solved
    return np.maximum(u, 0.0)


@dataclass(frozen=True, eq=False)
class Potentials:
    """People per km² within reach of rule: ``near`` over ``RANGE_P`` hours slows rule in
    thin land, ``wide`` over ``RANGE_K`` hours ranks the seats."""

    near: F64
    wide: F64


def potentials(graph: RuleGraph, people: F64, area_km2: F64, settings: Kingdoms) -> Potentials:
    """Both potentials of a century's ``people`` on the plain graph of rule."""
    density = people / np.maximum(area_km2, LEAST_AREA_KM2)
    return Potentials(
        near=potential(graph, density, settings.range_p),
        wide=potential(graph, density, settings.range_k),
    )
