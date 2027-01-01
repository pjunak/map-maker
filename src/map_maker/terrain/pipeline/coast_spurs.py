# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Headlands and coves for the coast step, from the statistics of Earth's (ADR-0192).

Against its own line smoothed over 25 km, Earth's shore stands out and falls back alike:
as often, by the same areas, in the same wide low shapes. So one maker does both. It lets
one side of the shore grow into the other; coves are headlands of the sea
(docs/research/sea-and-coast/2026-12-31-headlands-and-deltas.md).
"""

from dataclasses import dataclass

import numpy as np
from scipy.spatial import KDTree

from map_maker.terrain.pipeline.coast_islands import GOLDEN, grow, wave_noise
from map_maker.terrain.pipeline.control import CancellationToken, check_cancelled
from map_maker.terrain.pipeline.planet_mesh import F64, B, SphereMesh

SMALLEST_KM2 = 72.0  # half a node of the 12 km mesh, one node when made
SIZE_KM = 6.94  # the root of the area falls off exponentially over this length
MOST = 2.0  # times Earth's number: the list stands for every strength
OUT_TO_SIDE, OUT_GROWS, OUT_SPREAD = 0.5, 0.8, 0.35  # reach over half width at 500 km²
TURN = np.radians(25.0)
ROUGHNESS = 0.25
HUG, NOTCH = 1.0, 8.0  # pull of the shore on a spur's nodes, and on where it starts
OPEN_KM = 15.0  # of the other side left beyond the tip
BAND_KM = 200.0  # from the shore, beyond any spur
CHOICES = 64


@dataclass(frozen=True, slots=True)
class SpurKind:
    """What differs between the two sides."""

    stream: int
    per_1000_km: float  # of the line the step measures against, from SMALLEST_KM2 up
    bulge_km2: float  # the larger the spur, the more it keeps to a shore that already bulges
    largest_km2: float


HEADLANDS = SpurKind(1, 9.5, 40.0, 4000.0)
COVES = SpurKind(2, 6.5, 55.0, 1000.0)  # inlets are the larger bays


def spur_sizes(count: int, start: float, largest_km2: float) -> F64:
    """``count`` areas in km². Any first part of them covers the size law evenly."""
    low, high = np.sqrt(SMALLEST_KM2), np.sqrt(largest_km2)
    u = (start + np.arange(count) * GOLDEN) % 1
    u *= 1 - np.exp(-(high - low) / SIZE_KM)
    return (low - SIZE_KM * np.log(1 - u)) ** 2


def _one_shore(mesh: SphereMesh, side: B, spur: list[int]) -> bool:
    """Whether a spur hangs on one stretch of shore, or would close a strait or a neck."""

    def on_side(nodes: set[int]) -> set[int]:
        near = {n for v in nodes for n in mesh.nbr[mesh.ptr[v] : mesh.ptr[v + 1]].tolist()}
        return {n for n in near if side[n]}

    foot = on_side(set(spur))
    stretch = foot | on_side(foot)
    reached, last = set[int](), {min(foot)}
    while last:
        reached |= last
        last = (on_side(last) & stretch) - reached
    return foot <= reached


def make_spurs(
    mesh: SphereMesh,
    side: B,
    share: F64,
    closed: B,
    line_km: float,
    wanted: F64,
    kind: SpurKind,
    seed: int,
    token: CancellationToken | None = None,
) -> tuple[B, B]:
    """Nodes that ``side`` (land for headlands, sea for coves) gains, and where they hang on.

    ``share`` is the part of ``side`` in the wide surroundings of each node, ``closed`` keeps
    spurs off a place, and ``wanted`` is the strength at each node. The whole list for
    strength 2 is laid out first and the strength only picks from it, so more strength adds.
    The second mask holds the nodes of ``side`` at every root of the list, at any strength.
    """
    made, feet = np.zeros(mesh.size, dtype=bool), np.zeros(mesh.size, dtype=bool)
    earth = kind.per_1000_km * line_km / 1e3
    count = round(MOST * earth)
    if not count or not side.any() or side.all() or not wanted.any():
        return made, feet
    radius_km, spacing_km = mesh.radius_m / 1e3, mesh.spacing_m / 1e3
    node_km2 = float(mesh.area_m2.mean()) / 1e6
    other = np.flatnonzero(~side)
    away = np.zeros(mesh.size)
    shore = KDTree(mesh.xyz[side])
    away[other] = shore.query(mesh.xyz[other], distance_upper_bound=BAND_KM / radius_km)[0]
    away *= radius_km
    band = other[away[other] < BAND_KM]
    tree = KDTree(mesh.xyz[band])
    rough = np.zeros(mesh.size)
    rough[band] = wave_noise(mesh, mesh.xyz[band], seed + 700 + 50 * kind.stream, (60.0, 30.0), 0.6)
    held = np.add.reduceat(side[mesh.nbr].astype(float), mesh.ptr[:-1]) / np.diff(mesh.ptr)
    free = ~side & ~closed
    roots = np.flatnonzero(free & np.logical_or.reduceat(side[mesh.nbr], mesh.ptr[:-1]))
    if not roots.size:
        return made, feet
    check_cancelled(token)
    score = np.full(mesh.size, -np.inf)
    start = float(np.random.default_rng((seed, kind.stream)).random())
    sizes = spur_sizes(count, start, kind.largest_km2)
    for i, area in enumerate(sizes.tolist()):
        if i % 256 == 0:
            check_cancelled(token)
        if area < node_km2 / 2:
            continue  # the mesh cannot hold it
        rng = np.random.default_rng((seed, kind.stream, i))
        of = roots[rng.integers(len(roots), size=CHOICES)]
        slope = min(area / kind.bulge_km2, 40.0)
        weight = np.exp(NOTCH * held[of] - slope * share[of]) * free[of]
        if not weight.sum():
            continue
        root = int(rng.choice(of, p=weight / weight.sum()))
        middle = mesh.xyz[root]
        near = mesh.nbr[mesh.ptr[root] : mesh.ptr[root + 1]]
        out = (share[root] - share[near]) @ (mesh.xyz[near] - middle)
        out -= (out @ middle) * middle
        length = float(np.linalg.norm(out))
        if not length:
            continue
        out /= length
        turn = rng.normal(0, TURN)
        out = np.cos(turn) * out + np.sin(turn) * np.cross(middle, out)
        ratio = OUT_TO_SIDE * (area / 500) ** OUT_GROWS * np.exp(rng.normal(0, OUT_SPREAD))
        half = float(np.sqrt(2 * area / np.pi / ratio))
        reach = ratio * half
        clear = reach + OPEN_KM
        tip = middle + out * clear / radius_km
        if away[band[int(tree.query(tip / np.linalg.norm(tip))[1])]] < 0.6 * clear:
            continue  # a narrow water, or neck
        about = band[
            tree.query_ball_point(
                middle, (1.6 * max(half, reach) + 2 * spacing_km) / radius_km, return_sorted=True
            )
        ]
        x = mesh.xyz[about] @ out * radius_km
        y = mesh.xyz[about] @ np.cross(middle, out) * radius_km
        value = ROUGHNESS * rough[about] + HUG * held[about] - np.hypot(x / reach, y / half)
        score[about] = np.where(free[about], value, -np.inf)
        spur = grow(mesh, score, root, area, 1)
        score[about] = -np.inf
        if not spur or not _one_shore(mesh, side, spur):
            continue
        free[spur] = False
        for node in spur:
            free[mesh.nbr[mesh.ptr[node] : mesh.ptr[node + 1]]] = False
        feet[near[side[near]]] = True
        made[spur] = (i + 0.5) / earth <= wanted[root]
    return made, feet
