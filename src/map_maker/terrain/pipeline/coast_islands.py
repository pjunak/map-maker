# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Islands for the coast step, made one by one from the statistics of Earth's (ADR-0192).

Earth supplies numbers only, never an outline. They were measured on its islands of 150 to
50,000 km² within 300 km of its 25 km line, on a mesh of 12 km
(docs/research/sea-and-coast/2026-12-31-coast-step-second-version.md).
"""

import heapq
from collections.abc import Sequence

import numpy as np
from scipy.spatial import KDTree

from map_maker.terrain.pipeline.control import CancellationToken, check_cancelled
from map_maker.terrain.pipeline.planet_mesh import F64, I64, B, SphereMesh
from map_maker.terrain.pipeline.planet_noise import random_rotation, value_noise3

PER_1000_KM = 1.09  # islands to 1,000 km of the line the step measures against
SMALLEST_KM2, LARGEST_KM2 = 150.0, 12_000.0
SIZE_EXPONENT = 0.48  # with the cut at LARGEST_KM2 it gives Earth's 0.64 below 2,000 km²
CLASSES_KM2 = (SMALLEST_KM2, 500.0, 2000.0, LARGEST_KM2)
MAINLAND_KM2 = 50_000.0
GAP_KM, GAP_SPREAD, FURTHEST_KM = 50.0, 0.8, 300.0  # water between an island and the shore
CLEARANCE = 0.4  # of the half length, for a shape that reaches out of its ellipse
LENGTH_TO_WIDTH, LENGTH_SPREAD = 2.4, 0.45
BEND, ROUGHNESS = 0.25, 0.8
CHAINED = 0.38  # share of islands that follow another along its axis
STEP_KM, STEP_SPREAD, ASIDE_KM = 170.0, 0.7, 20.0
TURN = np.radians(15.0)
STRIKE_KM = 2500.0
DISTRICT_WAVES_KM, DISTRICT_SPREAD = (3000.0, 1200.0, 500.0), 0.9
VOLCANO_KM = 30.0  # water kept about the planet's own volcanic islands
TRIES, CHOICES = 24, 16
GOLDEN = 0.6180339887498949


def wave_noise(mesh: SphereMesh, p: F64, seed: int, waves: Sequence[float], hurst: float) -> F64:
    field = np.zeros(len(p))
    for i, wave in enumerate(waves):
        turned = (p @ random_rotation(seed + i)) * (0.002 * mesh.radius_m / wave)
        field += (wave / waves[0]) ** hurst * value_noise3(turned, seed + 50 + i)
    return field


def island_sizes(count: int, start: float) -> F64:
    """``count`` areas in km². Any first part of them covers the size law evenly."""
    u = (start + np.arange(count) * GOLDEN) % 1
    kept = 1 - u * (1 - (LARGEST_KM2 / SMALLEST_KM2) ** -SIZE_EXPONENT)
    return SMALLEST_KM2 * kept ** (-1 / SIZE_EXPONENT)


def long_islands(mesh: SphereMesh, labels: I64, areas_km2: F64) -> list[tuple[F64, F64]]:
    """Middle and long axis of each drawn island that is clearly longer than wide."""
    node_km2 = float(mesh.area_m2.mean()) / 1e6
    wanted = (areas_km2 >= 8 * node_km2) & (areas_km2 < MAINLAND_KM2)
    nodes = np.flatnonzero(labels >= 0)
    nodes = nodes[wanted[labels[nodes]]]
    nodes = nodes[np.argsort(labels[nodes], kind="stable")]
    found: list[tuple[F64, F64]] = []
    if not nodes.size:
        return found
    for own in np.split(nodes, np.flatnonzero(np.diff(labels[nodes])) + 1):
        middle = mesh.xyz[own].mean(axis=0)
        middle /= np.linalg.norm(middle)
        flat = mesh.xyz[own] - (mesh.xyz[own] @ middle)[:, None] * middle
        # Two of the three axes lie in the tangent plane; the third has no spread.
        spread, axes = np.linalg.eigh(flat.T @ flat / len(own) * (mesh.radius_m / 1e3) ** 2)
        if spread[2] + node_km2 / 12 > 1.5**2 * (spread[1] + node_km2 / 12):
            found.append((middle, axes[:, 2]))
    return found


def _likely_gap(gap: F64, least: float) -> F64:
    """Density of Earth's distances to the shore, 0 where an island would reach it."""
    wide = np.maximum(gap, least)
    density = np.exp(-0.5 * (np.log(wide / GAP_KM) / GAP_SPREAD) ** 2) / wide
    return np.where(gap > least, density, 0.0)


def grow(
    mesh: SphereMesh, score: F64, start: int, area_km2: float, least: int = 2
) -> list[int]:
    """The best connected ground about ``start`` until it has the area and ``least`` nodes.

    Empty when it cannot.
    """
    seen, heap, island, held = {start}, [(-score[start], start)], [], 0.0
    while heap:
        node = heapq.heappop(heap)[1]
        island.append(node)
        own = float(mesh.area_m2[node]) / 1e6
        held += own
        if len(island) >= least and held + own / 2 >= area_km2:
            return island
        for near in mesh.nbr[mesh.ptr[node] : mesh.ptr[node + 1]].tolist():
            if near not in seen and score[near] > -np.inf:
                seen.add(near)
                heapq.heappush(heap, (-score[near], near))
    return []


def make_islands(
    mesh: SphereMesh,
    land: B,
    labels: I64,
    areas_km2: F64,
    line_km: float,
    plain: F64,
    volcanic: B | None,
    strength: float,
    seed: int,
    token: CancellationToken | None = None,
) -> B:
    """New land in open water: ``strength`` times Earth's number of islands for the coast.

    The islands stand in one fixed order and each has its own random stream, so a higher
    strength only adds. Within the first Earth's number the islands already drawn take the
    first places of their size class. ``plain`` (0..1 per node) says how much a stretch still
    lacks detail; the excess over strength 1 comes everywhere.
    """
    made = np.zeros(mesh.size, dtype=bool)
    earth = round(PER_1000_KM * line_km / 1e3)
    count = round(strength * earth)
    if not count or not land.any() or land.all():
        return made
    radius_km, spacing_km = mesh.radius_m / 1e3, mesh.spacing_m / 1e3
    node_km2 = float(mesh.area_m2.mean()) / 1e6
    least_gap = 1.2 * spacing_km

    # Open water from the shore outward, and what keeps an island off a place.
    sea = np.flatnonzero(~land)
    away = KDTree(mesh.xyz[land]).query(mesh.xyz[sea])[0] * radius_km
    order = np.argsort(away, kind="stable")
    order = order[away[order] < FURTHEST_KM + 10 * spacing_km]
    sea, away = sea[order], away[order]
    places = mesh.xyz[sea]
    tree = KDTree(places)
    shore = np.logical_or.reduceat(land[mesh.nbr], mesh.ptr[:-1])
    free = ~land & ~shore
    if volcanic is not None and volcanic.any():
        near = KDTree(mesh.xyz[volcanic]).query(places)[0] * radius_km < VOLCANO_KM
        free[sea[near]] = False

    check_cancelled(token)
    district = wave_noise(mesh, places, seed + 900, DISTRICT_WAVES_KM, 0.3)
    district = (district - district.mean()) / max(float(district.std()), 1e-12)
    everywhere = np.exp(DISTRICT_SPREAD * district)
    lacking = plain[sea]
    summed = [np.r_[0.0, np.cumsum(w)] for w in (everywhere * lacking, everywhere)]
    strike = np.stack(
        [wave_noise(mesh, places, seed + 300 + 40 * k, (STRIKE_KM,), 1.0) for k in range(3)], axis=1
    )

    drawn = np.histogram(areas_km2, CLASSES_KM2)[0]
    middles = long_islands(mesh, labels, areas_km2)
    followers = [0] * len(middles)
    score = np.full(mesh.size, -np.inf)
    sizes = island_sizes(count, float(np.random.default_rng(seed).random()))
    for i, area in enumerate(sizes.tolist()):
        check_cancelled(token)
        if i < earth:
            band = int(np.searchsorted(CLASSES_KM2, area, side="right")) - 1
            if drawn[band] > 0:
                drawn[band] -= 1
                continue
        if area < node_km2:
            continue  # the mesh cannot hold it
        rng = np.random.default_rng((seed, i))
        ratio = np.exp(rng.normal(np.log(LENGTH_TO_WIDTH), LENGTH_SPREAD))
        half_width = float(np.sqrt(area / np.pi / np.clip(ratio, 1, 6)))
        half_length = float(area / np.pi / half_width)
        reach = half_width + CLEARANCE * half_length
        chained = rng.random() < CHAINED and len(middles) > 3
        for _ in range(TRIES):
            parent = -1
            if chained:
                weight = 1 / (1 + 2.0 * np.array(followers))
                of = rng.choice(len(middles), CHOICES, p=weight / weight.sum())
                centre = np.array([middles[k][0] for k in of])
                axes = np.array([middles[k][1] for k in of])
                along = np.exp(rng.normal(np.log(STEP_KM), STEP_SPREAD, CHOICES))
                along *= rng.choice((-1, 1), CHOICES)
                aside = rng.normal(0, ASIDE_KM, CHOICES)
                step = axes * along[:, None] + np.cross(centre, axes) * aside[:, None]
                goal = centre + step / radius_km
                off, nearest = tree.query(goal / np.linalg.norm(goal, axis=1, keepdims=True))
                at = np.asarray(nearest, dtype=np.int64)
                likely = _likely_gap(away[at] - reach, least_gap)
                likely *= (off * radius_km < 1.25 * spacing_km) & (away[at] < FURTHEST_KM)
                likely *= free[sea[at]] * (lacking[at] if i < earth else 1.0)
                if not likely.sum():
                    continue
                pick = int(rng.choice(CHOICES, p=likely / likely.sum()))
                place, parent = int(at[pick]), int(of[pick])
                axis = axes[pick]
            else:
                gap = float(np.exp(rng.normal(np.log(GAP_KM), GAP_SPREAD)))
                gap = max(rng.uniform(20, FURTHEST_KM) if gap > FURTHEST_KM else gap, least_gap)
                ring = gap + reach + np.array((-0.8, 0.8)) * spacing_km
                sums = summed[int(i >= earth)]
                low, high = sums[np.searchsorted(away, ring)].tolist()
                if high <= low:
                    continue
                place = int(np.searchsorted(sums, rng.uniform(low, high), side="right")) - 1
                place = min(place, len(sea) - 1)
                axis = strike[place]
            if not free[sea[place]]:
                continue
            middle = places[place]
            axis = axis - (axis @ middle) * middle
            axis = axis / np.linalg.norm(axis)
            turn = rng.normal(0, TURN)
            axis = np.cos(turn) * axis + np.sin(turn) * np.cross(middle, axis)

            # An ellipse, bent like an arc and roughened, filled from its middle.
            about = tree.query_ball_point(
                middle, (2.2 * half_length + 2.5 * spacing_km) / radius_km, return_sorted=True
            )
            x = places[about] @ axis * radius_km
            y = places[about] @ np.cross(middle, axis) * radius_km
            y = y - rng.normal(0, BEND) * (x * x / half_length - half_length / 3)
            waves = (max(1.6 * half_length, 60.0), max(0.8 * half_length, 40.0), 30.0)
            rough = wave_noise(mesh, places[about], seed + 5000 + i * 13, waves, 0.6)
            nodes = sea[about]
            value = ROUGHNESS * rough - np.hypot(x / half_length, y / half_width)
            score[nodes] = np.where(free[nodes], value, -np.inf)
            island = grow(mesh, score, int(sea[place]), area)
            score[nodes] = -np.inf
            if not island:
                continue
            made[island] = True
            free[island] = False
            for node in island:
                free[mesh.nbr[mesh.ptr[node] : mesh.ptr[node + 1]]] = False
            middles.append((middle, axis))
            followers.append(int(parent >= 0))
            if parent >= 0:
                followers[parent] += 1
            break
    return made
