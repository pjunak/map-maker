# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""ADR-0192. Propose a new coast from a completed planet, without changing its land."""

from dataclasses import dataclass

import numpy as np
from scipy.spatial import KDTree

from map_maker.terrain.domain.seeds import stage_seed
from map_maker.terrain.pipeline.coast_islands import VOLCANO_KM, make_islands
from map_maker.terrain.pipeline.coast_spurs import COVES, HEADLANDS, make_spurs
from map_maker.terrain.pipeline.control import CancellationToken, check_cancelled
from map_maker.terrain.pipeline.planet_mesh import F64, I64, B, SphereMesh, fibonacci_nodes
from map_maker.terrain.pipeline.planet_noise import random_rotation, value_noise3
from map_maker.terrain.pipeline.planet_sea_features import mesh_components

COAST_ALGORITHM = "inlets-headlands-coves-and-islands-v3"
COAST_STAGE = "planet.coast-step"
MIN_RIVER_M2 = 1500e6
REACH_KM = 2.0  # of an inlet in a middling district at strength 1
REACH_SPREAD = 2.5  # from district to district: most have hardly any, a few have long ones
MAX_REACH_KM = 150 * 1.25
FUNNEL_KM = 15.0  # half width of an inlet's mouth at strength 2
BULGE_KM = 40.0  # smoothing that tells a shore that stands out from one that falls back


@dataclass(frozen=True, slots=True)
class CoastSettings:
    strength: float = 1.0
    inlets: bool = True
    islands: bool = True
    ice: bool = True
    headlands: bool = True  # and the coves that mirror them

    def __post_init__(self) -> None:
        if not 0 <= self.strength <= 2:
            raise ValueError("Choose a coast strength from 0 to 2.")


@dataclass(frozen=True, slots=True)
class CoastInput:
    mesh: SphereMesh
    land: B
    receiver: I64
    drainage_m2: F64
    coast_km: F64
    former_ice: B | None
    master_seed: int
    volcanic: B | None = None  # islands the planet makes itself, not part of ``land``


@dataclass(frozen=True, slots=True)
class CoastChange:
    land: B
    before_km: float
    after_km: float
    drowned_km2: float
    raised_km2: float
    bodies_before: int
    bodies_after: int


def _lengths(mesh: SphereMesh, land: B, cell: I64) -> F64:
    """Dual length of each land-to-water edge, counted once in its land district."""
    shore = np.flatnonzero(land & np.logical_or.reduceat(~land[mesh.nbr], mesh.ptr[:-1]))
    length = np.zeros(len(shore))
    for k in range(int(np.diff(mesh.ptr).max())):
        valid = mesh.ptr[shore] + k < mesh.ptr[shore + 1]
        e = mesh.ptr[shore[valid]] + k
        length[valid] += mesh.length_m[e] * mesh.weight[e] * ~land[mesh.nbr[e]]
    return np.bincount(cell[shore], weights=length / 1e3, minlength=int(cell.max()) + 1)


def _smooth(mesh: SphereMesh, mask: B, km: float, token: CancellationToken | None) -> F64:
    degree = np.diff(mesh.ptr) + 1
    step2 = np.mean(np.add.reduceat(mesh.length_m**2, mesh.ptr[:-1]) / degree) / 2
    field = mask.astype(np.float64)
    # Sub-kilometre meshes can otherwise require millions of passes on small worlds.
    passes = max(1, round((km * 1e3) ** 2 / step2))
    for _ in range(min(passes, 256)):
        check_cancelled(token)
        field = (field + np.add.reduceat(field[mesh.nbr], mesh.ptr[:-1])) / degree
    return field


def _areas(mesh: SphereMesh, mask: B) -> tuple[I64, F64]:
    labels = mesh_components(mesh, mask)
    return labels, np.bincount(labels[mask], weights=mesh.area_m2[mask]) / 1e6


def _reference(mesh: SphereMesh, land: B, token: CancellationToken | None) -> B:
    """Smooth for measurement only. Discard small islands and holes in that reference."""
    line = _smooth(mesh, land, 25, token) > 0.5
    for side in (True, False):
        mask = line == side
        labels, area = _areas(mesh, mask)
        line[mask] = np.where(area[labels[mask]] < np.pi * 50**2, not side, side)
    return line


def _noise(
    mesh: SphereMesh,
    seed: int,
    waves: tuple[float, ...],
    weights: tuple[float, ...],
    token: CancellationToken | None,
) -> F64:
    field = np.zeros(mesh.size)
    for i, (wave, weight) in enumerate(zip(waves, weights, strict=True)):
        check_cancelled(token)
        p = (mesh.xyz @ random_rotation(seed + i)) * (0.002 * mesh.radius_m / wave)
        field += weight * value_noise3(p, seed + 100 + i)
    return field / max(float(field.std()), 1e-12)


def _inlets(data: CoastInput, reach: F64, strength: float) -> B:
    """Walk upstream from actual outlets. Closed basins and cycles never have a mouth."""
    mesh, land = data.mesh, data.land
    r = np.maximum(0, data.receiver)
    river = land & (data.receiver >= 0) & (data.drainage_m2 >= MIN_RIVER_M2)
    along = np.full(mesh.size, np.inf)
    nodes = np.flatnonzero(land & (data.receiver >= 0) & (data.coast_km <= MAX_REACH_KM + 80))
    step = np.linalg.norm(mesh.xyz[nodes] - mesh.xyz[r[nodes]], axis=1) * mesh.radius_m / 1e3
    along[~land] = 0.0
    while nodes.size:
        distance = along[r[nodes]] + step
        ready = np.isfinite(distance)
        if not ready.any():
            break
        along[nodes[ready]] = np.where(
            distance[ready] <= MAX_REACH_KM + 80, distance[ready], np.inf
        )
        nodes, step = nodes[~ready], step[~ready]
    inlet = river & (along <= reach)
    if strength > 1 and inlet.any():
        # Keep the nearest river fixed across strengths, even when it is still dry.
        candidates = np.flatnonzero(river & (along <= MAX_REACH_KM + 80))
        d, idx = KDTree(mesh.xyz[candidates]).query(mesh.xyz[land])
        nearest = candidates[idx]
        half = FUNNEL_KM * (strength - 1) * (1 - along[nearest] / np.maximum(reach[nearest], 1e-9))
        inlet[land] |= inlet[nearest] & (d * mesh.radius_m / 1e3 <= half)
    return inlet


def improve_coast(
    data: CoastInput, settings: CoastSettings, token: CancellationToken | None = None
) -> CoastChange:
    check_cancelled(token)
    mesh, land = data.mesh, data.land
    seed = stage_seed(data.master_seed, COAST_STAGE)
    count = min(mesh.size, max(1, round(4 * np.pi * (mesh.radius_m / 300e3) ** 2)))
    cells = fibonacci_nodes(count, 0, jitter=0.0)
    cell = np.asarray(KDTree(cells).query(mesh.xyz)[1], dtype=np.int64)
    before = _lengths(mesh, land, cell)
    labels, areas = _areas(mesh, land)
    bodies = int(np.count_nonzero(areas >= 150))
    total = float(before.sum())
    wanted = settings.inlets or settings.islands or settings.headlands
    if not total or not settings.strength or not wanted:
        return CoastChange(land.copy(), total, total, 0.0, 0.0, bodies, bodies)
    reference = _lengths(mesh, _reference(mesh, land, token), cell)
    valid = reference > 100
    ratio = np.where(valid, before / np.maximum(reference, 1.0), 1.0)
    local = np.clip(1 - (ratio - 1) / 0.6, 0, 1)[cell]

    district = _noise(mesh, seed + 900, (1500.0, 600.0), (1.0, 0.6), token)
    district -= district.mean()
    strip = land & (data.coast_km < 100)
    if settings.ice and data.former_ice is not None and strip.any():
        n = np.bincount(cell[strip], minlength=count)
        ice = np.bincount(cell[strip], weights=data.former_ice[strip], minlength=count)
        ice /= np.maximum(n, 1)
        district += 0.5 * (ice - ice[n > 0].mean())[cell]
    result = land.copy()
    line_km = float(reference.sum())
    whole = float(before[valid].sum() / reference[valid].sum()) if valid.any() else 1.0
    missing = float(np.clip((1.64 - whole) / 0.6, 0.0, 1.0)) * local
    s = min(settings.strength, 1.0) * missing + max(settings.strength - 1.0, 0.0)
    if settings.inlets:
        reach = np.minimum(REACH_KM * np.exp(REACH_SPREAD * district), 150)
        result &= ~_inlets(data, np.minimum(s, 1.25) * reach, settings.strength)
    if settings.headlands:
        share = _smooth(mesh, land, BULGE_KM, token)
        closed = np.zeros(mesh.size, dtype=bool)
        if data.volcanic is not None and data.volcanic.any():
            d = KDTree(mesh.xyz[data.volcanic]).query(mesh.xyz)[0]
            closed = d * mesh.radius_m / 1e3 < VOLCANO_KM
        capes, feet = make_spurs(mesh, land, share, closed, line_km, s, HEADLANDS, seed, token)
        # A cove must not cut a headland off, at this strength or another.
        coves, _ = make_spurs(mesh, ~land, 1 - share, feet, line_km, s, COVES, seed, token)
        result = (result & ~coves) | capes
    if settings.islands:
        result |= make_islands(
            mesh,
            land,
            labels,
            areas,
            line_km,
            local,
            data.volcanic,
            settings.strength,
            seed,
            token,
        )
    check_cancelled(token)
    return measure_change(data, result, total, bodies)


def measure_change(data: CoastInput, result: B, before_km: float, bodies: int) -> CoastChange:
    """Measure either the proposed mask or the mask after SVG import and polar processing."""
    mesh, land = data.mesh, data.land
    _, final = _areas(mesh, result)
    return CoastChange(
        result,
        before_km,
        float(_lengths(mesh, result, np.zeros(mesh.size, np.int64)).sum()),
        float(mesh.area_m2[land & ~result].sum() / 1e6),
        float(mesh.area_m2[~land & result].sum() / 1e6),
        bodies,
        int(np.count_nonzero(final >= 150)),
    )
