# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""ADR-0192. Propose a new coast from a completed planet, without changing its land."""

from dataclasses import dataclass

import numpy as np
from scipy.spatial import KDTree
from scipy.special import ndtr

from map_maker.terrain.domain.seeds import stage_seed
from map_maker.terrain.pipeline.control import CancellationToken, check_cancelled
from map_maker.terrain.pipeline.planet_mesh import F64, I64, B, SphereMesh, fibonacci_nodes
from map_maker.terrain.pipeline.planet_noise import random_rotation, value_noise3
from map_maker.terrain.pipeline.planet_sea_features import mesh_components

COAST_ALGORITHM = "river-inlets-and-islands-v1"
COAST_STAGE = "planet.coast-step"
# Counts per 1,000 km of the 25 km line, measured on Earth and its smoothed coast.
# Each population responds only to existing islands in its own size class.
ISLAND_BANDS = ((150.0, 2000.0, 1.1919388285, 0.0), (2000.0, 50000.0, 0.3204136636, 0.0738465626))
MIN_RIVER_M2 = 1500e6
MAX_REACH_KM = 150 * 1.25


@dataclass(frozen=True, slots=True)
class CoastSettings:
    strength: float = 1.0
    inlets: bool = True
    islands: bool = True
    ice: bool = True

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
        half = 40 * (strength - 1) * (1 - along[nearest] / np.maximum(reach[nearest], 1e-9))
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
    _, areas = _areas(mesh, land)
    bodies = int(np.count_nonzero(areas >= 150))
    total = float(before.sum())
    if not total or not settings.strength or not (settings.inlets or settings.islands):
        return CoastChange(land.copy(), total, total, 0.0, 0.0, bodies, bodies)
    reference = _lengths(mesh, _reference(mesh, land, token), cell)
    valid = reference > 100
    ratio = np.where(valid, before / np.maximum(reference, 1.0), 1.0)
    local = np.clip(1 - (ratio - 1) / 0.6, 0, 1)[cell]

    def strength(missing: float) -> F64:
        multiplier = float(np.clip(missing, 0.0, 1.0)) * local
        return min(settings.strength, 1.0) * multiplier + max(settings.strength - 1.0, 0.0)

    district = _noise(mesh, seed + 900, (1500.0, 600.0), (1.0, 0.6), token)
    district -= district.mean()
    strip = land & (data.coast_km < 100)
    if settings.ice and data.former_ice is not None and strip.any():
        n = np.bincount(cell[strip], minlength=count)
        ice = np.bincount(cell[strip], weights=data.former_ice[strip], minlength=count)
        ice /= np.maximum(n, 1)
        district += 0.5 * (ice - ice[n > 0].mean())[cell]
    result = land.copy()
    if settings.inlets:
        whole = float(before[valid].sum() / reference[valid].sum()) if valid.any() else 1.0
        s = np.minimum(strength((1.64 - whole) / 0.6), 1.25)
        result &= ~_inlets(
            data, s * np.minimum(10 * np.exp(1.5 * district), 150), settings.strength
        )
    if settings.islands:
        narrow = np.maximum(ndtr(data.coast_km / 50) - _smooth(mesh, ~land, 50, token), 0)
        for i, (lo, hi, earth, smooth) in enumerate(ISLAND_BANDS):
            existing = np.count_nonzero((areas >= lo) & (areas < hi))
            density = existing * 1000 / max(float(reference.sum()), 1.0)
            s = strength((earth - density) / (earth - smooth))
            if not s.any():
                continue
            waves = (300.0, 150.0, 75.0) if i else (300.0, 150.0, 75.0, 37.0, 25.0)
            weights = tuple((w / 300) ** (0.8 if i else 0.3) for w in waves)
            noise = _noise(mesh, seed + 7300 + i * 200, waves, weights, token)
            off = data.coast_km / ((300 if i else 100) * np.sqrt(np.maximum(s, 1e-9)))
            score = noise + 0.5 * district - (1.9 + 0.5 * (1 - s)) - off - 8 * narrow
            result |= ~land & (s > 0) & (data.coast_km >= (30 if i else 0)) & (score > 0)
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
